// Barroque, the museum of modest art: a pixel-art gallery with a household noticeboard, running
// on the BUSY Bar itself, with no server.
//
// What keeps it alive: the buttons, the minute timer (reminders, quiet hours, weather),
// the polling of Home Assistant, and the timer of the screen being shown.
// Between two messages: the gallery and the clock.

import { audioPlay, getVolume, setBrightness, setVolume } from "@shared/device";
import { Acquisitions } from "./acquisitions.ts";
import manifest from "./appmeta/manifest.json";
import {
  allowedArts, artByKey, artSteps, boardJob, browseSteps, clockStep, cuckooJob, datesJob, drawJob, factJob, infoJob,
  jokeJob, messageJob, streakJob, todoJob, tourJob, upcomingJob, volunteer, weatherJob, type Ctx, type Job, type Step,
} from "./content.ts";
import { Display } from "./display.ts";
import { Player } from "./film.ts";
import { BEEPS, ICONS } from "./generated/data.ts";
import { FALLBACK_PLACE, HABITS, L, language, MESSAGES, setLanguage } from "./i18n.ts";
import { HomeAssistant, type SensorEvent } from "./ha.ts";
import type { ArtDef } from "./model.ts";
import { dayMatches, inQuietHours, previousDay, repeatEnd } from "./schedule.ts";
import { noticeOverlay, transition, volumeOverlay } from "./screens.ts";
import {
  defaults, fingerprint, householdNames, loadSettings, placeOf, reminders, type Config, type Reminder,
} from "./settings.ts";
import { clean, dayKey, forgetChoices, minutesOf, prefs, render, shuffle, timeOf, type Params } from "./texts.ts";
import {
  fetchBarWeather, fetchForecast, isDark, nextHours, summarize, units, type BarPlace, type Forecast, type Summary,
} from "./weather.ts";

const APP = manifest.id;
const MINUTE = 60000;
/** The event Home Assistant receives when a chore is marked done. */
const DONE_EVENT = "barroque_done";
/** How long the bar's place (from BUSY's weather service) is trusted before asking again. */
const PLACE_MS = 6 * 60 * MINUTE;
const VOLUME_STEP = 5;
/** Streak lengths worth a trophy. */
const MILESTONES = [3, 5, 7, 10, 14, 21, 30, 50, 75, 100, 150, 200, 365];

function report(msg: string): void {
  console.error(`${APP}: ${msg}`);
}

function errText(err: unknown): string {
  return err instanceof Error ? err.message : String(err);
}

// --------------------------------------------------------------------------- state

let config: Config = defaults();
let configPrint = fingerprint(config);
let settingsWarning = "";
const display = new Display(APP, report);
const ha = new HomeAssistant();
/** Room 8: the works that come from the museum's web site, and what plays them. */
const player = new Player();
const room8 = new Acquisitions({
  open: () => !stopped && config.gallery.room8,
  filming: () => current?.steps[current.index]?.film !== undefined,
  // a new work is the next one shown
  hung: (art) => {
    artBag.push(art);
    wallFilled();
  },
  log: (msg) => console.log(`${APP}: ${msg}`),
  report,
});

let stopped = false;
let unbindInput: BusyUnbind | undefined;
let stepTimer: ReturnType<typeof setTimeout> | undefined;
let fxTimer: ReturnType<typeof setTimeout> | undefined;
let minuteTimer: ReturnType<typeof setTimeout> | undefined;
let haTimer: ReturnType<typeof setTimeout> | undefined;
let overlayTimer: ReturnType<typeof setTimeout> | undefined;
let backTimer: ReturnType<typeof setTimeout> | undefined;

interface Playing {
  job?: Job;
  steps: Step[];
  index: number;
}

let current: Playing | undefined;
let queue: Job[] = [];
let homePhase: "art" | "clock" = "clock";
/** No work to show: the clock is up instead. */
let bareWall = false;
let artBag: ArtDef[] = [];
let nightBag: ArtDef[] = [];
const NIGHT_EVERY = 3;
let sinceNight = NIGHT_EVERY;
let beepBag: string[] = [];
let lastArt = "";
/** Works shown, newest last, for the wheel to go back to. */
let seen: string[] = [];
let seenAt = -1;

let quiet = false;
let quietKnown = false;
let lastMinute = 0;

/** Reminders still nagging today: slot -> next nag, end, and the day it all started. */
const repeats = new Map<number, { next: number; until: number }>();
const started = new Map<number, Date>();

/** What survives a restart: today's "done", the streaks, and the welcome. One small write per "done". */
interface Stored {
  day: string;
  acks: number[];
  streaks: Record<string, { n: number; last: string; key: string }>;
  welcomed?: boolean;
}
let stored: Stored = { day: "", acks: [], streaks: {} };
let storedFound = false;

/** Home Assistant sensors that are on: shown for as long as they are, or every so often. */
const held = new Map<number, { key: string; params: Params; priority: number }>();
const periodic = new Map<number, { key: string; params: Params; next: number }>();
let haFailures = 0;

let forecast: Forecast | undefined;
let forecastPlace = "";
let forecastName = "";
/** Where BUSY's weather service places the bar, and when it said so. */
let barPlace: (BarPlace & { at: number }) | undefined;
let weatherError = "";
let weatherBusy = false;
let weatherNextTry = 0;
let weatherFailures = 0;
let summaryCache: { at: number; sm: Summary | undefined } | undefined;

let volume: number | undefined;
let volumeDirty = false;
let volumeBusy = false;
let demandIndex = 0;
let demandAt = 0;
let backArmed = false;

// --------------------------------------------------------------------------- helpers

/** Where the weather is for: the place set, or where the bar is, or the language's capital. */
function place(): { lat: number; lon: number; name: string; auto: boolean } {
  const p = placeOf(config);
  if (!p.auto) return { lat: p.lat, lon: p.lon, name: clean(p.name).split(/[-,(]/)[0]!.trim(), auto: false };
  if (barPlace) return { lat: barPlace.lat, lon: barPlace.lon, name: clean(barPlace.name), auto: true };
  return { lat: FALLBACK_PLACE.lat, lon: FALLBACK_PLACE.lon, name: clean(FALLBACK_PLACE.name), auto: true };
}

const US_ZONES = /^(America\/(New_York|Chicago|Denver|Los_Angeles|Phoenix|Anchorage|Adak|Detroit|Boise|Juneau|Sitka|Yakutat|Nome|Metlakatla|Menominee|Indiana\/.+|Kentucky\/.+|North_Dakota\/.+)|Pacific\/Honolulu)$/;

/** Clock, dates and units: as set, or ("auto") as usual where the bar is. */
function applyHabits(): void {
  const g = config.general;
  const zone = forecast?.timezone ?? barPlace?.timezone ?? "";
  const us = US_ZONES.test(zone);
  const uk = zone === "Europe/London";
  const clock = g.clock !== "auto" ? g.clock : us ? "12" : zone ? "24" : HABITS.clock;
  const order = g.date_order !== "auto" ? g.date_order : us ? "mdy" : zone ? "dmy" : HABITS.date_order;
  const u = config.weather.units !== "auto" ? config.weather.units : us ? "f_mph" : uk ? "c_mph" : zone ? "c_kmh" : HABITS.units;
  prefs.clock12 = clock === "12";
  prefs.mdy = order === "mdy";
  prefs.accents = g.accents;
  units.fahrenheit = u === "f_mph";
  units.mph = u !== "c_kmh";
}

function summary(): Summary | undefined {
  if (!forecast) return undefined;
  const now = Date.now();
  if (!summaryCache || now - summaryCache.at > 5 * MINUTE) {
    summaryCache = { at: now, sm: summarize(forecast, forecastName, { outfit: config.weather.outfit, sun: config.weather.sun }, now) };
  }
  return summaryCache.sm;
}

/** One line on how things are going, shown at the end of "Coming up". */
function status(): string {
  const S = L.status;
  const why = (text: string, max = 40) => clean(text).slice(0, max);
  const bits: string[] = [];
  if (forecast) bits.push(render(S.weather_at, { time: timeOf(new Date(forecast.fetchedAt)) }));
  else bits.push(weatherError ? render(S.weather_down, { why: why(weatherError) }) : S.weather_wait);
  if (!ha.configured) bits.push(S.ha_off);
  else if (ha.lastError) bits.push(render(S.ha_err, { why: why(ha.lastError) }));
  else if (ha.extrasError) bits.push(render(S.ha_err, { why: why(ha.extrasError) }));
  else if (ha.lastOk) bits.push(render(S.ha_ok, { n: String(ha.states.size) }));
  else bits.push(S.ha_wait);
  if (settingsWarning) bits.push(render(S.defaults, { why: why(settingsWarning) }));
  if (display.lastError) bits.push(render(S.screen, { why: why(display.lastError, 30) }));
  bits.push(`v${manifest.version} ${L.code}`);
  return `${bits.join(". ")}.`;
}

const ctx: Ctx = {
  get config() {
    return config;
  },
  weather: summary,
  ha: (entity) => ha.states.get(entity),
  status,
  names: () => householdNames(config).map(clean).filter((n) => n !== ""),
  southern: () => place().lat < 0,
  reminders: () => reminders(config),
  calendar: () => (ha.configured ? ha.events : []),
  todo: () => (ha.hasTodo ? ha.todoItems : undefined),
  dark: () => dark(new Date()),
};

/** Between sunset and sunrise, going by the forecast; without one, from 9 pm to 6 am. */
function dark(now: Date): boolean {
  const known = isDark(forecast, now.getTime());
  if (known !== undefined) return known;
  const h = now.getHours();
  return h >= 21 || h < 6;
}

function soundAllowed(): boolean {
  return config.general.sounds && !quiet;
}

function play(path: string | undefined): void {
  if (!path || !soundAllowed() || stopped) return;
  audioPlay(APP, path).catch((err) => report(`sound ${path}: ${errText(err)}`));
}

// --------------------------------------------------------------------------- playing screens

function clearStepTimer(): void {
  if (stepTimer !== undefined) clearTimeout(stepTimer);
  if (fxTimer !== undefined) clearTimeout(fxTimer);
  stepTimer = fxTimer = undefined;
  player.stop();
}

/** A shot of room 8: the label stays on the back, the frames follow one another on the front. */
function startFilm(step: Step, led: string): void {
  const { film, shot } = step.film!;
  const began = Date.now();
  // the transition starts with the first frame, once it has been read
  const fx = step.fx ? transition(step.fx.path) : [];
  let fxUntil = 0;
  const roll = (): void => player.play(film, shot, (tiles) => {
    const now = Date.now();
    if (fxUntil === 0) {
      fxUntil = now + (step.fx ? step.fx.ms + 250 : 0);
      display.show(tiles.concat(step.els), led, fx);
    } else {
      display.show(tiles.concat(step.els), "", now < fxUntil ? fx : []);
    }
  }, (err) => {
    if (err !== undefined) {
      report(`room 8: ${step.art}: ${errText(err)}`);
      room8.spoilt(step.art ?? "");
      if (current?.job) advance();
      else goHome();
    } else if (Date.now() - began < step.ms - 1000) roll();
    else advance();
  });
  roll();
}

function startStep(): void {
  clearStepTimer();
  if (stopped || !current) return;
  const step = current.steps[current.index];
  if (!step) {
    next();
    return;
  }
  const led = step.led && !quiet ? step.led : "";
  if (step.art && step.art !== seen[seenAt]) {
    seen = seen.slice(0, seenAt + 1).concat(step.art).slice(-30);
    seenAt = seen.length - 1;
  }
  if (step.film) {
    startFilm(step, led);
  } else if (step.fx) {
    // the transition covers the picture, uncovers it, then goes away
    display.show(step.els, led, transition(step.fx.path));
    fxTimer = setTimeout(() => {
      fxTimer = undefined;
      if (!stopped && current?.steps[current.index] === step) display.show(step.els);
    }, step.fx.ms + 250);
  } else {
    display.show(step.els, led);
  }
  play(step.sound);
  // a film ends by itself; the timer is there in case it does not
  stepTimer = setTimeout(onStepTimer, step.film ? step.ms * 2 + 15000 : Math.max(1000, step.ms));
}

function onStepTimer(): void {
  stepTimer = undefined;
  advance();
}

/** On to the next screen: when its time is up, or at once (a button). A button cancels the pending timer. */
function advance(): void {
  clearStepTimer();
  if (stopped) return;
  if (current && current.index + 1 < current.steps.length) {
    current.index++;
    startStep();
    return;
  }
  next();
}

/** The next job in the queue, or the home screen. */
function next(): void {
  if (stopped) return;
  const now = Date.now();
  queue = queue.filter((j) => now - j.created < j.ttl);
  const job = queue.shift();
  if (job) {
    current = { job, steps: job.steps, index: 0 };
    console.log(`${APP}: showing ${job.key} (${job.label})`);
  } else {
    current = { steps: homeSteps(), index: 0 };
  }
  startStep();
}

function onHome(): boolean {
  return !current || current.job === undefined;
}

/** Every work once before any comes back; never the same one twice in a row. */
function fromBag(bag: ArtDef[], arts: ArtDef[]): ArtDef[] {
  bag = bag.filter((a) => arts.indexOf(a) >= 0);
  if (bag.length === 0) {
    bag = shuffle(arts.slice());
    if (bag.length > 1 && bag[bag.length - 1]!.key === lastArt) bag.unshift(bag.pop()!);
  }
  return bag;
}

/** At night, one work in NIGHT_EVERY comes from the night shift, starting with the first. */
function pickArt(arts: ArtDef[]): ArtDef {
  const night = arts.filter((a) => a.night === true);
  const rest = night.length > 0 ? arts.filter((a) => a.night !== true) : arts;
  let art: ArtDef;
  if (night.length > 0 && (sinceNight >= NIGHT_EVERY - 1 || rest.length === 0)) {
    nightBag = fromBag(nightBag, night);
    art = nightBag.pop()!;
    sinceNight = 0;
  } else {
    artBag = fromBag(artBag, rest);
    art = artBag.pop()!;
    sinceNight = night.length > 0 ? sinceNight + 1 : NIGHT_EVERY;
  }
  lastArt = art.key;
  return art;
}

function pickBeep(): string {
  if (!config.gallery.beeps || !soundAllowed() || BEEPS.length === 0) return "";
  if (beepBag.length === 0) beepBag = shuffle(BEEPS.slice());
  return beepBag.pop()!;
}

function heldSteps(): Step[] | undefined {
  let best: { key: string; params: Params; priority: number } | undefined;
  held.forEach((p) => {
    if (!best || p.priority > best.priority) best = p;
  });
  if (!best) return undefined;
  const b = best as { key: string; params: Params; priority: number };
  const job = messageJob(ctx, b.key, b.params);
  const main = job?.steps.find((s) => s.kind === "main");
  return main ? [{ ...main, sound: "", led: "", ms: 10 * MINUTE }] : undefined;
}

/** The home screen: a held message (Home Assistant), otherwise the gallery and the clock. */
function homeSteps(): Step[] {
  if (quiet) {
    if (config.quiet.screen === "black") return [{ kind: "clock", els: [], ms: 10 * MINUTE }];
    return [clockStep(ctx, 10 * MINUTE, true)];
  }
  const hold = heldSteps();
  if (hold) return hold;
  const mode = config.home.mode;
  const now = new Date();
  const arts = allowedArts(config, now, dark(now));
  bareWall = mode !== "clock" && arts.length === 0;
  if (mode === "clock" || arts.length === 0) return [clockStep(ctx, 10 * MINUTE, false)];
  if (mode === "alternate" && homePhase === "clock") {
    homePhase = "art";
    return [clockStep(ctx, config.home.clock_seconds * 1000, false)];
  }
  homePhase = "clock";
  return artSteps(ctx, pickArt(arts), pickBeep(), config.gallery.minutes);
}

/** The clock was standing in for an empty gallery (room 8 alone is open): the first work takes over. */
function wallFilled(): void {
  if (stopped || !bareWall || !onHome()) return;
  const now = new Date();
  if (allowedArts(config, now, dark(now)).length > 0) goHome();
}

/** Adds a job to the queue (by priority); the home screen gives way at once. */
function enqueue(job: Job | undefined): void {
  if (!job || stopped) return;
  if (quiet) {
    console.log(`${APP}: ${job.key} skipped (quiet hours)`);
    return;
  }
  if (current?.job?.key === job.key || queue.some((j) => j.key === job.key)) return;
  let i = queue.length;
  while (i > 0 && queue[i - 1]!.priority < job.priority) i--;
  queue.splice(i, 0, job);
  if (onHome()) next();
}

/** Shows at once (a button); an interrupted reminder resumes afterwards. */
function playNow(job: Job): void {
  if (current?.job && current.job.slot !== undefined) {
    const rest = current.steps.slice(current.index).filter((s) => s.kind === "main");
    if (rest.length > 0) queue.unshift({ ...current.job, steps: rest });
  }
  queue.unshift(job);
  next();
}

function refreshClock(): void {
  const step = current?.steps[current.index];
  if (!step || step.kind !== "clock" || step.els.length === 0) return;
  const fresh = clockStep(ctx, step.ms, quiet);
  step.els = fresh.els;
  display.show(step.els);
}

function goHome(): void {
  if (onHome()) {
    clearStepTimer();
    current = undefined;
    next();
  }
}

// --------------------------------------------------------------------------- scheduled reminders

function loadStored(): void {
  try {
    const raw = localStorage.getItem("state");
    if (!raw) return;
    const v = JSON.parse(raw) as Partial<Stored>;
    storedFound = true;
    if (typeof v.day === "string" && Array.isArray(v.acks)) {
      stored = { day: v.day, acks: v.acks.filter((x) => typeof x === "number"), streaks: {} };
    }
    if (v.welcomed === true) stored.welcomed = true;
    if (v.streaks && typeof v.streaks === "object") {
      for (const slot of Object.keys(v.streaks)) {
        const s = v.streaks[slot];
        if (s && typeof s.n === "number" && typeof s.last === "string" && typeof s.key === "string") stored.streaks[slot] = s;
      }
    }
  } catch {
    // no storage: "done" and the streaks will not survive a restart, and that is all
  }
}

function saveStored(): void {
  try {
    localStorage.setItem("state", JSON.stringify(stored));
  } catch {
    // no storage
  }
}

function isAcked(slot: number, now: Date): boolean {
  return stored.day === dayKey(now) && stored.acks.indexOf(slot) >= 0;
}

/** Chores done on consecutive scheduled days: returns the new length (0 if this reminder keeps none). */
function bumpStreak(slot: number, r: Reminder): number {
  if (!config.household.streaks || !MESSAGES[r.message]?.chore) return 0;
  const day = started.get(slot) ?? new Date();
  const today = dayKey(day);
  const s = stored.streaks[String(slot)];
  if (s && s.key === r.message && s.last === today) return s.n;
  const before = previousDay(r, day);
  const n = s && s.key === r.message && before && s.last === dayKey(before) ? s.n + 1 : 1;
  stored.streaks[String(slot)] = { n, last: today, key: r.message };
  return n;
}

/** "Done": no more nagging today. Returns the streak. */
function ack(slot: number): number {
  const today = dayKey(new Date());
  if (stored.day !== today) {
    stored.day = today;
    stored.acks = [];
  }
  if (stored.acks.indexOf(slot) < 0) stored.acks.push(slot);
  repeats.delete(slot);
  queue = queue.filter((j) => j.slot !== slot);
  const r = reminders(config)[slot];
  const n = r ? bumpStreak(slot, r) : 0;
  saveStored();
  if (r && ha.configured) {
    const def = MESSAGES[r.message];
    const who = def?.chore && config.household.volunteer ? volunteerName(slot) : "";
    ha.fire(DONE_EVENT, { message: r.message, title: clean(def?.title ?? r.message), who, streak: n, reminder: slot + 1 })
      .catch((err: unknown) => report(`Home Assistant: ${errText(err)}`));
  }
  return n;
}

/** Who was named for the chore of this reminder today. */
function volunteerName(slot: number): string {
  return volunteer(ctx, slot, started.get(slot) ?? new Date());
}

function reminderJob(r: Reminder, slot: number): Job | undefined {
  switch (r.message) {
    case "weather":
      return weatherJob(ctx, slot);
    case "fact":
      return factJob(ctx, slot);
    case "joke":
      return jokeJob(ctx, slot);
    case "dates":
      return datesJob(ctx, slot);
    case "custom":
      return messageJob(ctx, "custom", { text: clean(r.text) }, slot);
    default:
      return messageJob(ctx, r.message, {}, slot, started.get(slot));
  }
}

function fireReminder(r: Reminder, slot: number): void {
  if (quiet) return;
  if (r.message === "weather" && !summary()) {
    // no forecast yet: ask for one, and show it as soon as it comes
    void refreshWeather(true).then(() => enqueue(weatherJob(ctx, slot)));
    return;
  }
  enqueue(reminderJob(r, slot));
}

function checkReminders(at: Date): void {
  const minute = at.getHours() * 60 + at.getMinutes();
  const t = at.getTime();
  const list = reminders(config);
  list.forEach((r, slot) => {
    if (!r.on || minutesOf(r.time) !== minute || !dayMatches(r, at) || isAcked(slot, at)) return;
    started.set(slot, at);
    fireReminder(r, slot);
    const until = repeatEnd(r, at);
    if (until > 0) repeats.set(slot, { next: t + r.repeat * MINUTE, until });
  });
  repeats.forEach((st, slot) => {
    const r = list[slot];
    if (!r || !r.on || r.repeat <= 0 || t > st.until || isAcked(slot, at)) {
      repeats.delete(slot);
      return;
    }
    if (t >= st.next) {
      fireReminder(r, slot);
      st.next = t + r.repeat * MINUTE;
    }
  });
}

function checkPeriodic(now: number): void {
  if (quiet) return;
  periodic.forEach((p) => {
    if (now >= p.next) {
      p.next = now + config.ha.every * MINUTE;
      enqueue(messageJob(ctx, p.key, p.params));
    }
  });
}

// --------------------------------------------------------------------------- quiet hours, brightness

function applyBrightness(): void {
  const night = config.quiet.night_brightness;
  if (night === "keep") return;
  const value = quiet ? night : config.quiet.day_brightness;
  setBrightness(value).catch((err) => report(`brightness: ${errText(err)}`));
}

function updateQuiet(now: Date): void {
  const c = config.quiet;
  const q = inQuietHours(c.on, c.start, c.end, now);
  if (quietKnown && q === quiet) return;
  const changed = quietKnown;
  quiet = q;
  quietKnown = true;
  applyBrightness();
  if (changed) {
    console.log(`${APP}: quiet hours ${q ? "start" : "end"}`);
    if (q) {
      queue = [];
      repeats.clear();
      clearStepTimer();
      current = undefined;
      next();
    } else {
      goHome();
    }
  }
}

// --------------------------------------------------------------------------- weather

const WEATHER_RETRY = [MINUTE, 2 * MINUTE, 5 * MINUTE, 10 * MINUTE, 20 * MINUTE, 30 * MINUTE];

async function refreshWeather(force = false): Promise<boolean> {
  if (weatherBusy || stopped) return false;
  const now = Date.now();
  let p = place();
  if (!force && forecast && `${p.lat},${p.lon}` === forecastPlace && now - forecast.fetchedAt < 55 * MINUTE &&
    nextHours(forecast, now).length >= 20) return true;
  if (!force && now < weatherNextTry) return false;
  weatherBusy = true;
  try {
    // "current location": BUSY's own weather service says where the bar is
    let fromBar: Forecast | undefined;
    if (p.auto && (!barPlace || now - barPlace.at > PLACE_MS)) {
      try {
        const answer = await fetchBarWeather();
        barPlace = { ...answer.place, at: Date.now() };
        fromBar = answer.forecast;
        p = place();
      } catch (err) {
        report(`weather: where is the bar? ${errText(err)}`);
      }
    }
    try {
      forecast = await fetchForecast(p.lat, p.lon);
    } catch (err) {
      // Open-Meteo out of reach: BUSY's lighter forecast will do, when the bar is where it says
      if (!p.auto) throw err;
      if (!fromBar) fromBar = (await fetchBarWeather()).forecast;
      forecast = fromBar;
      console.log(`${APP}: weather: Open-Meteo out of reach (${errText(err)}), BUSY's forecast instead`);
    }
    forecastPlace = `${p.lat},${p.lon}`;
    forecastName = p.name;
    summaryCache = undefined;
    weatherError = "";
    weatherFailures = 0;
    applyHabits();
    console.log(`${APP}: weather updated (${forecast.hours.length} h)`);
    return true;
  } catch (err) {
    weatherError = errText(err);
    weatherNextTry = Date.now() + WEATHER_RETRY[Math.min(weatherFailures, WEATHER_RETRY.length - 1)]!;
    weatherFailures++;
    report(`weather: ${weatherError}`);
    return false;
  } finally {
    weatherBusy = false;
  }
}

// --------------------------------------------------------------------------- Home Assistant

function sensorParams(ev: SensorEvent): Params {
  if (ev.kind !== "fire" && ev.kind !== "on") return {};
  const name = clean(ev.entity.name);
  return { who: clean(ev.sensor.who.trim()), window: name, state: clean(ev.entity.state), entity: ev.sensor.entity, name };
}

function onSensor(ev: SensorEvent): void {
  if (ev.kind === "board") {
    console.log(`${APP}: message board`);
    queue = queue.filter((j) => j.key !== "board");
    enqueue(boardJob(ctx, ev.text));
    return;
  }
  const key = ev.sensor.message;
  if (ev.kind === "fire") {
    console.log(`${APP}: sensor ${ev.index + 1} -> ${key}`);
    enqueue(messageJob(ctx, key, sensorParams(ev)));
  } else if (ev.kind === "on") {
    if (ev.sensor.mode === "hold") {
      held.set(ev.index, { key, params: sensorParams(ev), priority: MESSAGES[key]?.priority ?? 50 });
      goHome();
    } else {
      periodic.set(ev.index, { key, params: sensorParams(ev), next: Date.now() + config.ha.every * MINUTE });
      enqueue(messageJob(ctx, key, sensorParams(ev)));
    }
  } else {
    const was = held.delete(ev.index);
    periodic.delete(ev.index);
    if (was) goHome();
  }
}

function scheduleHa(ms: number): void {
  if (stopped) return;
  if (haTimer !== undefined) clearTimeout(haTimer);
  haTimer = setTimeout(() => {
    haTimer = undefined;
    void pollHa();
  }, ms);
}

async function pollHa(): Promise<void> {
  if (stopped) return;
  if (!ha.configured) {
    scheduleHa(5 * MINUTE);
    return;
  }
  try {
    const events = await ha.poll();
    haFailures = 0;
    if (!stopped) events.forEach(onSensor);
  } catch (err) {
    ha.fail(err);
    haFailures++;
    if (haFailures === 1 || haFailures % 10 === 0) report(`Home Assistant: ${errText(err)}`);
  }
  const base = config.ha.poll * 1000;
  scheduleHa(haFailures > 0 ? Math.min(10 * MINUTE, base * Math.pow(2, Math.min(haFailures, 5))) : base);
}

// --------------------------------------------------------------------------- settings

function applyConfig(fresh: Config, first: boolean): void {
  const before = config;
  config = fresh;
  configPrint = fingerprint(fresh);
  if (setLanguage(fresh.general.language)) {
    // new words: the next picks, the bags of facts and jokes and the weather text start afresh
    forgetChoices();
    artBag = [];
    nightBag = [];
    if (!first) queue = queue.filter((j) => j.slot !== undefined);
    void room8.load().then(wallFilled);
  }
  applyHabits();
  summaryCache = undefined;
  const wasConfigured = ha.configured;
  ha.configure(fresh);
  if (!ha.configured) {
    held.clear();
    periodic.clear();
  } else if (!wasConfigured && !first) {
    scheduleHa(1000);
  }
  if (first) return;
  if (JSON.stringify(before.quiet) !== JSON.stringify(fresh.quiet)) {
    quietKnown = false;
    updateQuiet(new Date());
  }
  if (fresh.gallery.room8 && !before.gallery.room8) room8.soon();
  if (JSON.stringify(before.weather.place) !== JSON.stringify(fresh.weather.place)) void refreshWeather(true);
  artBag = [];
  nightBag = [];
  goHome();
}

async function reloadSettings(): Promise<void> {
  const loaded = await loadSettings();
  if (stopped) return;
  if (loaded.warning) {
    // a passing failure: keep the settings already read
    settingsWarning = loaded.warning;
    report(`settings: ${loaded.warning}`);
    return;
  }
  settingsWarning = "";
  if (fingerprint(loaded.config) !== configPrint) {
    console.log(`${APP}: settings changed`);
    applyConfig(loaded.config, false);
  }
}

// --------------------------------------------------------------------------- every minute

function onMinute(): void {
  minuteTimer = undefined;
  if (stopped) return;
  const now = new Date();
  const minute = Math.floor(now.getTime() / MINUTE);
  // skipped minutes (a busy device) are caught up, ten at most
  const from = lastMinute > 0 && minute - lastMinute <= 10 ? lastMinute + 1 : minute;
  for (let m = from; m <= minute; m++) {
    const at = new Date(m * MINUTE);
    updateQuiet(at);
    checkReminders(at);
  }
  lastMinute = minute;
  checkPeriodic(now.getTime());
  if (config.general.cuckoo && now.getMinutes() === 0 && !quiet) enqueue(cuckooJob(ctx, now));
  void refreshWeather().then((ok) => {
    if (ok) refreshClock();
  });
  if (now.getMinutes() % 5 === 0) void reloadSettings();
  room8.tick(now.getTime());
  refreshClock();
  scheduleMinute();
}

function scheduleMinute(): void {
  if (stopped) return;
  minuteTimer = setTimeout(onMinute, MINUTE - (Date.now() % MINUTE) + 250);
}

// --------------------------------------------------------------------------- buttons and knob

function overlay(els: ReturnType<typeof volumeOverlay>, ms: number): void {
  display.setOverlay(els);
  if (overlayTimer !== undefined) clearTimeout(overlayTimer);
  overlayTimer = setTimeout(() => {
    overlayTimer = undefined;
    display.setOverlay([]);
  }, ms);
}

async function pushVolume(): Promise<void> {
  if (volumeBusy) return;
  volumeBusy = true;
  try {
    while (volumeDirty && !stopped && volume !== undefined) {
      volumeDirty = false;
      await setVolume(volume, true);
    }
  } catch (err) {
    report(`volume: ${errText(err)}`);
  } finally {
    volumeBusy = false;
  }
}

function changeVolume(delta: number): void {
  volume = Math.max(0, Math.min(100, (volume ?? 50) + delta * VOLUME_STEP));
  volumeDirty = true;
  void pushVolume();
  overlay(volumeOverlay(volume), 1500);
}

/** The wheel, browsing: on the gallery, the next or the previous work; in a message, its screens. */
function browse(delta: number): void {
  if (current?.job) {
    if (delta > 0) advance();
    else if (current.index > 0) {
      current.index--;
      startStep();
    }
    return;
  }
  if (quiet) return;
  let key: string | undefined;
  if (delta < 0) {
    if (seenAt > 0) key = seen[--seenAt];
  } else if (seenAt >= 0 && seenAt < seen.length - 1) {
    key = seen[++seenAt];
  }
  let art = key ? artByKey(key) : undefined;
  if (!art && delta > 0) {
    const now = new Date();
    const arts = allowedArts(config, now, dark(now));
    if (arts.length > 0) art = pickArt(arts);
  }
  if (!art) return;
  clearStepTimer();
  homePhase = "clock";
  current = { steps: browseSteps(ctx, art, config.gallery.minutes), index: 0 };
  startStep();
}

function okPressed(): void {
  const job = current?.job;
  if (job && job.slot !== undefined) {
    const n = ack(job.slot);
    overlay(noticeOverlay(n >= 2 ? render(L.ui.done_streak, { n: String(n) }) : L.ui.done, "#5AF078FF"), 2000);
    if (MILESTONES.indexOf(n) >= 0) queue.unshift(streakJob(ctx, n));
    clearStepTimer();
    stepTimer = setTimeout(next, 2000);
    return;
  }
  if (job) {
    advance();
    return;
  }
  // home screen: on to the next thing (label -> work, quiz -> answer, work -> next work, clock -> work)
  const step = current?.steps[current.index];
  if (step?.kind === "label" || step?.kind === "tease") {
    advance();
    return;
  }
  homePhase = "art";
  goHome();
}

/** START goes round: weather, a fact, a joke, the dates, the list, the draw (if there are names), what is coming up. */
function startPressed(): void {
  const now = Date.now();
  if (now - demandAt > MINUTE) demandIndex = 0;
  demandAt = now;
  const demands = ["weather", "fact", "joke", "dates"];
  if (ha.hasTodo) demands.push("todo");
  if (ctx.names().length > 0) demands.push("draw");
  demands.push("upcoming");
  const what = demands[demandIndex % demands.length]!;
  demandIndex++;
  let job: Job | undefined;
  if (what === "weather") {
    job = weatherJob(ctx);
    if (!job) {
      void refreshWeather(true);
      const text = weatherError ? render(L.ui.weather_down, { why: clean(weatherError) }) : L.ui.weather_wait;
      job = infoJob(ctx, MESSAGES["weather"]!.title, text, MESSAGES["weather"]!.icon);
    }
  } else if (what === "fact") job = factJob(ctx);
  else if (what === "joke") job = jokeJob(ctx);
  else if (what === "dates") job = datesJob(ctx, undefined, true);
  else if (what === "draw") job = drawJob(ctx);
  else if (what === "todo") job = todoJob(ctx);
  else job = upcomingJob(ctx);
  if (job) playNow(job);
}

function backPressed(): void {
  if (current?.job) {
    next();
    return;
  }
  if (backArmed) {
    stop();
    return;
  }
  backArmed = true;
  overlay(noticeOverlay(L.ui.quit), 2500);
  if (backTimer !== undefined) clearTimeout(backTimer);
  backTimer = setTimeout(() => {
    backTimer = undefined;
    backArmed = false;
  }, 3000);
}

function onInput(event: BusyInputEvent): void {
  // nothing to say before the settings (and so the language) are known: a second at most
  if (stopped || !language()) return;
  try {
    if (event.key === "encoder") {
      if (config.general.wheel === "volume") changeVolume(event.delta);
      else browse(event.delta);
      return;
    }
    if (event.action === "long") {
      // START held: the guided tour; OK held: what is coming up
      if (event.key === "start") playNow(tourJob(ctx));
      else if (event.key === "ok") playNow(upcomingJob(ctx));
      return;
    }
    if (event.action !== "short") return;
    if (event.key === "ok") okPressed();
    else if (event.key === "start") startPressed();
    else backPressed();
  } catch (err) {
    report(`button: ${errText(err)}`);
  }
}

// --------------------------------------------------------------------------- life of the app

function stop(): void {
  if (stopped) return;
  stopped = true;
  for (const t of [stepTimer, fxTimer, minuteTimer, haTimer, overlayTimer, backTimer]) {
    if (t !== undefined) clearTimeout(t);
  }
  stepTimer = fxTimer = minuteTimer = haTimer = overlayTimer = backTimer = undefined;
  player.stop();
  room8.stop();
  display.stop();
  const unbind = unbindInput;
  unbindInput = undefined;
  if (unbind) setTimeout(unbind, 0);
  console.log(`${APP}: stopped`);
}

function main(): void {
  unbindInput = listen("input", onInput);
  loadStored();
  display.show([
    { id: "title", type: "text", text: manifest.name, font: "bold", color: "#FFD700FF", x: 36, y: 8, align: "center", z_index: 2 },
  ]);

  void (async () => {
    const loaded = await loadSettings();
    if (stopped) return;
    settingsWarning = loaded.warning;
    if (loaded.warning) report(`settings: ${loaded.warning}`);
    applyConfig(loaded.config, true);
    updateQuiet(new Date());
    lastMinute = Math.floor(Date.now() / MINUTE);
    try {
      volume = await getVolume();
    } catch (err) {
      report(`volume: ${errText(err)}`);
    }
    if (stopped) return;
    if (!stored.welcomed && !storedFound) {
      // the first start ever: say hello, and how to see everything
      stored.welcomed = true;
      saveStored();
      queue.push(infoJob(ctx, manifest.name.toUpperCase(), L.ui.welcome, ICONS["bell"], 12));
    }
    next();
    scheduleMinute();
    scheduleHa(3000);
    const ok = await refreshWeather(true);
    if (ok) refreshClock();
  })().catch((err) => {
    report(`start-up: ${errText(err)}`);
    if (!language()) setLanguage("en");
    if (!stopped && !current) {
      next();
      scheduleMinute();
    }
  });
}

main();
