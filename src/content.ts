// Builds what gets shown: a "job" is a sequence of screens (intro, message, chart...), each with
// its front (72x16, facing the room) and its back (160x80, facing the desk).

import type { DisplayElement } from "@shared/device";
import { backScreen, DIM, type Block } from "./back.ts";
import { BEEPS, CUCKOO, ICONS, OVERLAYS } from "./generated/data.ts";
import { ROOM8 } from "./acquisitions.ts";
import { ARTS, EVENTS, L, MESSAGES } from "./i18n.ts";
import type { CalendarEvent, EntityState } from "./ha.ts";
import type { ArtDef, Film, MessageDef, Overlay } from "./model.ts";
import { isFullMoon, moonPhase, moonXpm } from "./moon.ts";
import { nextOccurrence } from "./schedule.ts";
import {
  clockScreen, fullScreen, labelScreen, messageMs, messageScreen, scrollMs, weatherScreen, xpmScreen,
  type ClockWeather,
} from "./screens.ts";
import { dateSlots, type Config, type DateSlot, type Reminder } from "./settings.ts";
import {
  clean, dayNumber, dayPhrase, daysBetween, fromBag, pad2, parseIsoDate, pick, prefs, render, shortDate, shuffle, timeOf,
  usable, type Params,
} from "./texts.ts";
import { chartXpm, tempLineXpm, type Summary } from "./weather.ts";

export type StepKind = "intro" | "main" | "page" | "label" | "tease" | "art" | "clock";

export interface Step {
  kind: StepKind;
  els: DisplayElement[];
  ms: number;
  sound?: string;
  led?: string;
  /** A transition played once over the screen when the step starts. */
  fx?: Overlay;
  /** The work shown, for browsing the gallery with the wheel. */
  art?: string;
  /** A shot of a work of room 8, played on the front by the app; `els` is then the back alone. */
  film?: { film: Film; shot: number };
}

export interface Job {
  key: string;
  label: string;
  steps: Step[];
  priority: number;
  created: number;
  /** A job still waiting after this long is dropped (ms). */
  ttl: number;
  /** The scheduled reminder behind the job (for "done"). */
  slot?: number;
}

export interface Ctx {
  config: Config;
  weather(): Summary | undefined;
  ha(entity: string): EntityState | undefined;
  status(): string;
  /** First names of the household. */
  names(): string[];
  /** True south of the equator (the Moon is lit the other way round). */
  southern(): boolean;
  reminders(): Reminder[];
  /** Today's and tomorrow's events of the Home Assistant calendar. */
  calendar(): CalendarEvent[];
  /** What is left on the Home Assistant to-do list (undefined: no list, or not read yet). */
  todo(): string[] | undefined;
  /** Between sunset and sunrise (room 7 is open). */
  dark(): boolean;
}

const HOUR = 3600000;
const HA_REF = /\{ha:([a-z_]+\.[a-z0-9_]+)(?:\|([a-z_]+))?\}/g;

/** {ha:entity} in a custom text; filters: |name, |day, |time, |round. */
function haValue(ctx: Ctx, entity: string, filter: string | undefined): string {
  const st = ctx.ha(entity);
  if (!st) return "";
  if (filter === "name") return clean(st.name);
  if (filter === "day") {
    const d = parseIsoDate(st.state);
    return d ? dayPhrase(d) : clean(st.state);
  }
  if (filter === "time") {
    const d = parseIsoDate(st.state);
    return d ? timeOf(d) : clean(st.state);
  }
  if (filter === "round") {
    const n = Number(st.state);
    return Number.isFinite(n) ? String(Math.round(n)) : clean(st.state);
  }
  return clean(st.state);
}

function resolveHa(ctx: Ctx, template: string): string {
  return template.replace(HA_REF, (_m, entity: string, filter: string | undefined) => haValue(ctx, entity, filter));
}

function rate(ctx: Ctx): number {
  return ctx.config.general.scroll;
}

function wheelKey(ctx: Ctx): string {
  return ctx.config.general.wheel === "volume" ? L.ui.key_volume : L.ui.key_browse;
}

// --------------------------------------------------------------------------- messages

interface Look {
  icon?: string;
  title: string;
  text: string;
}

interface Options {
  /** The full-screen intro first (once), with the jingle on it. Default: yes. */
  intro?: boolean;
  /** The message's jingle and light. Default: yes. */
  sound?: boolean;
  /** A reminder that OK marks as done. */
  done?: boolean;
  /** Shortest time on screen, seconds (default: the message's own). */
  seconds?: number;
}

/** The back of a message: the whole text at once, and what the buttons do. */
function messageBack(ctx: Ctx, look: Look, done: boolean): DisplayElement[] {
  return backScreen([
    { text: look.title, font: "normal", max: 2 },
    { text: look.text, font: "small", max: 7, gap: 2 },
  ], [done ? L.ui.key_done : L.ui.key_next, L.ui.key_skip, wheelKey(ctx)]);
}

/** A full-screen intro (once), then the message itself. */
function messageSteps(ctx: Ctx, def: MessageDef, look: Look, o: Options = {}): Step[] {
  const g = ctx.config.general;
  const steps: Step[] = [];
  const sound = o.sound !== false;
  const led = g.led && sound ? def.led : "";
  let jingle = sound ? def.sound : "";
  const back = messageBack(ctx, look, o.done === true);
  if (o.intro !== false && g.intros && def.intro) {
    steps.push({ kind: "intro", els: fullScreen(def.intro, false).concat(back), ms: Math.min(def.intro_ms || 3000, 4500), sound: jingle, led });
    jingle = "";
  }
  const m = { icon: look.icon ?? def.icon, title: look.title, text: look.text, accent: def.accent, color: def.color };
  steps.push({
    kind: "main", els: messageScreen(m, rate(ctx)).concat(back), ms: messageMs(m, rate(ctx), o.seconds ?? def.duration),
    sound: jingle, led: steps.length === 0 ? led : "",
  });
  return steps;
}

/** The same look without intro, jingle or light: for information rather than reminders. */
function plain(def: MessageDef, duration = def.duration): MessageDef {
  return { ...def, intro: "", sound: "", led: "", duration };
}

function job(key: string, steps: Step[], priority: number, label: string, slot?: number, ttl = HOUR): Job {
  return { key, label, steps, priority, created: Date.now(), ttl, slot };
}

/** Whose turn it is: one name per day, shifted for each reminder so that chores get shared out. */
export function volunteer(ctx: Ctx, slot: number, day: Date): string {
  const names = ctx.names();
  if (names.length === 0) return "";
  return names[(dayNumber(day) + slot) % names.length]!;
}

/** A plain message (bins, dishes, a Home Assistant sensor...), with its placeholders. */
export function messageJob(ctx: Ctx, key: string, params: Params, slot?: number, day: Date = new Date()): Job | undefined {
  const def = MESSAGES[key];
  if (!def) return undefined;
  const all: Params = { ...params };
  if (key === "away" && !all["back"]) {
    const entity = ctx.config.ha.back.trim();
    all["back"] = entity ? haValue(ctx, entity, "day") : "";
  }
  let template: string;
  if (key === "custom") {
    if (!all["text"]) return undefined;
    template = all["text"]!;
  } else {
    template = pick(key, usable(def.variants, all));
  }
  let text = render(resolveHa(ctx, template), all) || def.title;
  if (def.chore && slot !== undefined && ctx.config.household.volunteer) {
    const name = volunteer(ctx, slot, day);
    if (name) text = `${text} ${render(pick("volunteer", L.ui.volunteer), { name })}`;
  }
  const look = { title: render(def.title, all), text };
  return job(key, messageSteps(ctx, def, look, { done: slot !== undefined }), def.priority, def.title, slot);
}

/** Something written on the Home Assistant message board: "text", or "Title | text". */
export function boardJob(ctx: Ctx, raw: string): Job | undefined {
  const cut = raw.indexOf("|");
  const title = cut > 0 ? raw.slice(0, cut).trim() : "";
  const text = (cut > 0 ? raw.slice(cut + 1) : raw).trim();
  if (!text) return undefined;
  const def = MESSAGES["custom"]!;
  return job("board", messageSteps(ctx, def, { title: title || L.ui.board, text }), def.priority + 5, L.ui.board);
}

// --------------------------------------------------------------------------- weather

function weatherBack(ctx: Ctx, sm: Summary): DisplayElement[] {
  return backScreen([
    { text: `${MESSAGES["weather"]!.title}: ${sm.now}° ${sm.min}°/${sm.max}°`, font: "normal" },
    { text: sm.text, font: "small", max: 7, gap: 2 },
  ], [L.ui.key_next, L.ui.key_skip, wheelKey(ctx)]);
}

export function weatherJob(ctx: Ctx, slot?: number): Job | undefined {
  const sm = ctx.weather();
  if (!sm) return undefined;
  const def = MESSAGES["weather"]!;
  const temps = tempLineXpm(sm.now, sm.min, sm.max);
  const back = weatherBack(ctx, sm);
  const steps: Step[] = [];
  if (ctx.config.weather.chart) steps.push({ kind: "page", els: xpmScreen(chartXpm(sm.hours)).concat(back), ms: 10000 });
  const need = scrollMs(sm.text, "small", rate(ctx));
  steps.push({
    kind: "main", els: weatherScreen(sm.def.icon, temps, sm.text, def.color, rate(ctx)).concat(back),
    ms: Math.max(def.duration * 1000, Math.min(need + 2000, 180000)),
  });
  return job("weather", steps, def.priority, def.title, slot);
}

export function clockWeather(sm: Summary | undefined): ClockWeather | undefined {
  return sm ? { icon: sm.def.icon, now: sm.now, min: sm.min, max: sm.max } : undefined;
}

/** The back of the clock: what is coming up, at a glance. */
function clockBack(ctx: Ctx): DisplayElement[] {
  const blocks: Block[] = [{ text: L.ui.upcoming, font: "normal" }];
  const sm = ctx.weather();
  if (sm) blocks.push({ text: `${sm.now}° ${sm.def.label}, ${sm.min}°/${sm.max}°`, font: "small", gap: 2 });
  upcomingParts(ctx, 5).forEach((p, i) => blocks.push({ text: p, font: "small", color: i % 2 === 0 ? undefined : DIM, gap: i === 0 && !sm ? 2 : 0 }));
  return backScreen(blocks, [L.ui.key_info, L.ui.key_tour, wheelKey(ctx)]);
}

export function clockStep(ctx: Ctx, ms: number, dim: boolean): Step {
  const w = ctx.config.home.temperature ? clockWeather(ctx.weather()) : undefined;
  const moon = dim && ctx.config.quiet.moon ? moonXpm(moonPhase(Date.now()), ctx.southern()) : "";
  const els = clockScreen(new Date(), w, dim, moon);
  return { kind: "clock", els: dim ? els : els.concat(clockBack(ctx)), ms };
}

// --------------------------------------------------------------------------- facts, jokes, the draw, the list

export function factJob(ctx: Ctx, slot?: number): Job {
  const def = MESSAGES["fact"]!;
  const text = render(pick("fact_intro", L.fact_intros), { fact: fromBag("facts", L.facts) });
  return job("fact", messageSteps(ctx, def, { title: def.title, text }), def.priority, def.title, slot);
}

export function jokeJob(ctx: Ctx, slot?: number): Job {
  const def = MESSAGES["joke"]!;
  return job("joke", messageSteps(ctx, def, { title: def.title, text: fromBag("jokes", L.jokes) }), def.priority, def.title, slot);
}

function beepNamed(name: string): string {
  for (const path of BEEPS) if (path.indexOf(name) >= 0) return path;
  return "";
}

const QUIET: Options = { intro: false, sound: false };

/** "Who does it?": a little suspense, then a name. */
export function drawJob(ctx: Ctx): Job {
  const names = ctx.names();
  const def = plain(MESSAGES["custom"]!, 12);
  const icon = ICONS["dice"] ?? def.icon;
  if (names.length === 0) {
    return job("draw", messageSteps(ctx, def, { icon, title: L.ui.draw_title, text: L.ui.draw_empty }, QUIET), 40, L.ui.draw_title);
  }
  const name = names[Math.floor(Math.random() * names.length)]!;
  const wait = messageSteps(ctx, def, { icon, title: L.ui.draw_title, text: pick("draw_wait", L.ui.draw_wait) }, QUIET);
  wait[0]!.ms = 2500;
  wait[0]!.sound = beepNamed("b_slide");
  const result = messageSteps(ctx, def, { icon, title: L.ui.draw_title, text: render(pick("draw", L.ui.draw), { name }) }, QUIET);
  result[0]!.sound = beepNamed("b_tada");
  return job("draw", wait.concat(result), 40, L.ui.draw_title);
}

/** What is left on the Home Assistant to-do list. */
export function todoJob(ctx: Ctx): Job {
  const items = ctx.todo() ?? [];
  const def = plain(MESSAGES["custom"]!, 12);
  const text = items.length > 0 ? items.join(" - ") : L.ui.todo_empty;
  return job("todo", messageSteps(ctx, def, { icon: ICONS["pencil"], title: L.ui.todo_title, text }, QUIET), 40, L.ui.todo_title);
}

/** A round number of chores done in a row deserves a word. */
export function streakJob(ctx: Ctx, n: number): Job {
  const def = plain(MESSAGES["custom"]!, 8);
  const look = { icon: ICONS["trophy"] ?? def.icon, title: L.ui.streak_title, text: render(pick("streak", L.ui.streak), { n: String(n) }) };
  const steps = messageSteps(ctx, { ...def, accent: "#FFD700FF" }, look, QUIET);
  steps[0]!.sound = beepNamed("b_coin");
  return job("streak", steps, 40, L.ui.streak_title);
}

/** On the hour, if asked for. It does not wait: a cuckoo ten minutes late is just a bird. */
export function cuckooJob(ctx: Ctx, now: Date): Job {
  const def = plain(MESSAGES["custom"]!, 6);
  const steps = messageSteps(ctx, def, { icon: ICONS["bell"] ?? def.icon, title: "", text: render(L.ui.cuckoo, { time: timeOf(now) }) }, QUIET);
  steps[0]!.sound = CUCKOO;
  return job("cuckoo", steps, 30, "cuckoo", undefined, 2 * 60000);
}

// --------------------------------------------------------------------------- birthdays, dates, special days

interface DateEvent {
  slot: DateSlot;
  day: number;
  month: number;
  year: number;
}

/** "31/12", "31.12.2015", "12/31" when the month comes first, or "2015-12-31". */
function parseDate(slot: DateSlot): DateEvent | undefined {
  if (!slot.name.trim()) return undefined;
  let day: number;
  let month: number;
  let year = 0;
  const iso = /^\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*$/.exec(slot.date);
  if (iso) {
    year = Number(iso[1]);
    month = Number(iso[2]);
    day = Number(iso[3]);
  } else {
    const m = /^\s*(\d{1,2})[/.\- ](\d{1,2})(?:[/.\- ](\d{4}))?\s*$/.exec(slot.date);
    if (!m) return undefined;
    day = Number(prefs.mdy ? m[2] : m[1]);
    month = Number(prefs.mdy ? m[1] : m[2]);
    if (m[3]) year = Number(m[3]);
  }
  if (day < 1 || day > 31 || month < 1 || month > 12) return undefined;
  return { slot, day, month, year };
}

function nextDate(ev: DateEvent, today: Date): Date {
  for (let y = today.getFullYear(); y <= today.getFullYear() + 2; y++) {
    let d = new Date(y, ev.month - 1, ev.day);
    if (d.getMonth() !== ev.month - 1) d = new Date(y, 1, 28); // 29 February
    if (daysBetween(today, d) >= 0) return d;
  }
  return today;
}

function events(c: Config): DateEvent[] {
  const out: DateEvent[] = [];
  for (const s of dateSlots(c)) {
    const ev = parseDate(s);
    if (ev) out.push(ev);
  }
  return out;
}

function eventSteps(ctx: Ctx, ev: DateEvent, j: number, when: Date, intro: boolean, seconds?: number): Step[] {
  const kind = EVENTS[ev.slot.kind] ? ev.slot.kind : "event";
  const bank = EVENTS[kind]!;
  const params: Params = { name: clean(ev.slot.name.trim()), j: String(j) };
  if (ev.year > 0) params["age"] = String(when.getFullYear() - ev.year);
  const variants = j === 0 ? bank.today : j === 1 ? bank.tomorrow : bank.later;
  const text = render(pick(`ev_${ev.slot.name}_${j}`, usable(variants, params)), params);
  const T = L.event_titles;
  const title = j > 1 ? render(T.countdown, { j: String(j) })
    : j === 1 ? L.format.tomorrow.toUpperCase()
      : kind === "birthday" ? T.birthday : kind === "nameday" ? T.nameday : T.today;
  return messageSteps(ctx, MESSAGES["dates"]!, { icon: bank.icon, title, text }, { intro: intro && j === 0, sound: j === 0, seconds });
}

/** The line of the day, if the day has one: a fixed date, Friday the 13th, a full moon, a Monday. */
export function almanacLine(d: Date): { text: string; moon: boolean } | undefined {
  const A = L.almanac;
  let lines = A[`${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`];
  let moon = false;
  if (!lines && d.getDay() === 5 && d.getDate() === 13) lines = A["friday13"];
  if (!lines && isFullMoon(d)) {
    lines = A["full_moon"];
    moon = lines !== undefined;
  }
  if (!lines && d.getDay() === 1) lines = A["monday"];
  if (!lines && d.getDay() === 5) lines = A["friday"];
  if (!lines || lines.length === 0) return undefined;
  return { text: pick("almanac", lines), moon };
}

/** "14:30 Dentist", or "Dentist" for a whole day. */
function eventText(e: CalendarEvent): string {
  return e.allDay ? clean(e.title) : `${timeOf(e.start)} ${clean(e.title)}`;
}

/**
 * Today's dates, tomorrow's and the coming ones (as "Give notice" says), today's calendar, then
 * the line of the day. The last two only in the morning, or when asked: once a day is enough.
 */
export function datesJob(ctx: Ctx, slot?: number, onDemand = false): Job | undefined {
  const today = new Date();
  const notify = ctx.config.dates.notify.split("_").map(Number);
  const def = MESSAGES["dates"]!;
  const steps: Step[] = [];
  const dated = events(ctx.config).map((ev) => {
    const when = nextDate(ev, today);
    return { ev, when, j: daysBetween(today, when) };
  }).sort((a, b) => a.j - b.j);
  for (const x of dated) {
    if (notify.indexOf(x.j) >= 0) steps.push(...eventSteps(ctx, x.ev, x.j, x.when, steps.length === 0));
  }
  const morning = onDemand || today.getHours() < 12;
  const agenda = ctx.calendar().filter((e) => daysBetween(today, e.start) === 0 && (e.allDay || e.start.getTime() >= today.getTime() - HOUR));
  if (morning && agenda.length > 0) {
    const text = agenda.map(eventText).join(" - ");
    steps.push(...messageSteps(ctx, plain(def), { icon: ICONS["bell"], title: L.ui.agenda_title, text }, QUIET));
  }
  if (ctx.config.dates.almanac && morning) {
    const line = almanacLine(today);
    if (line) {
      const icon = line.moon ? ICONS["night"] : ICONS["bell"];
      steps.push(...messageSteps(ctx, plain(def), { icon, title: shortDate(today).toUpperCase(), text: line.text }, QUIET));
    }
  }
  if (steps.length === 0 && onDemand) {
    const next = dated[0];
    if (next) steps.push(...eventSteps(ctx, next.ev, next.j, next.when, false));
    else steps.push(...messageSteps(ctx, plain(def), { title: def.title, text: L.ui.no_dates }, QUIET));
  }
  if (steps.length === 0) return undefined;
  return job("dates", steps, def.priority, def.title, slot);
}

// --------------------------------------------------------------------------- coming up

/** The first few words of a text, cut between words. */
function excerpt(value: string, max = 24): string {
  const t = value.replace(/\s{2,}/g, " ").trim();
  if (t.length <= max) return t;
  const cut = t.lastIndexOf(" ", max);
  return `${t.slice(0, cut > 8 ? cut : max).replace(/[\s,;:.-]+$/, "")}...`;
}

function dayWord(now: Date, at: Date): string {
  const d = daysBetween(now, at);
  return d === 0 ? L.ui.today_short : d === 1 ? L.ui.tomorrow_short : L.format.days_short[at.getDay()]!;
}

/** The next reminders, calendar events and date, soonest first. */
function upcomingParts(ctx: Ctx, max: number): string[] {
  const now = new Date();
  const items: { at: number; label: string }[] = [];
  ctx.reminders().forEach((r) => {
    const at = nextOccurrence(r, now);
    if (!at) return;
    const name = r.message === "custom"
      ? excerpt(clean(resolveHa(ctx, r.text)).replace(/\{[^}]*\}/g, "")) || MESSAGES["custom"]!.title
      : MESSAGES[r.message]?.title ?? r.message;
    items.push({ at: at.getTime(), label: `${name} ${dayWord(now, at)} ${timeOf(at)}` });
  });
  for (const e of ctx.calendar()) {
    if (!e.allDay && e.start.getTime() < now.getTime()) continue;
    items.push({ at: e.allDay ? e.start.getTime() + 12 * HOUR : e.start.getTime(), label: `${excerpt(clean(e.title))} ${dayWord(now, e.start)}${e.allDay ? "" : ` ${timeOf(e.start)}`}` });
  }
  items.sort((a, b) => a.at - b.at);
  const parts = items.slice(0, max - 1).map((x) => x.label);
  let best: { ev: DateEvent; j: number } | undefined;
  for (const ev of events(ctx.config)) {
    const j = daysBetween(now, nextDate(ev, now));
    if (!best || j < best.j) best = { ev, j };
  }
  if (best) {
    const when = best.j === 0 ? L.format.today : best.j === 1 ? L.format.tomorrow : render(L.ui.in_days, { j: String(best.j) });
    parts.push(`${clean(best.ev.slot.name)} ${when}`);
  }
  return parts;
}

export function upcomingJob(ctx: Ctx): Job {
  const parts = upcomingParts(ctx, 5);
  const text = `${parts.length > 0 ? parts.join(" - ") : L.ui.nothing}. ${ctx.status()}`;
  return job("upcoming", messageSteps(ctx, plain(MESSAGES["custom"]!), { icon: ICONS["bell"], title: L.ui.upcoming, text }, QUIET),
    40, L.ui.upcoming);
}

/** A short piece of information ("No weather", the welcome...). */
export function infoJob(ctx: Ctx, title: string, text: string, icon = ICONS["speech"] ?? "", seconds = 8): Job {
  return job("info", messageSteps(ctx, plain(MESSAGES["custom"]!, seconds), { icon, title, text }, QUIET), 40, title);
}

// --------------------------------------------------------------------------- gallery

function pickTransition(c: Config): Overlay | undefined {
  const wanted = c.gallery.transition;
  if (wanted === "none") return undefined;
  const keys = Object.keys(OVERLAYS);
  if (keys.length === 0) return undefined;
  return OVERLAYS[wanted] ?? OVERLAYS[keys[Math.floor(Math.random() * keys.length)]!];
}

/** "ROOM 5 - Around the world - Print". */
function roomLine(art: ArtDef): string {
  const room = render(L.ui.room, { n: String(art.room) });
  const name = L.ui.rooms[String(art.room)] ?? "";
  const cat = L.ui.cats[art.kind] ?? "";
  return [room, name, cat].filter((x) => x !== "").join(" - ");
}

/** The museum label in full on the back: room, title, artist and the remark. */
function labelBack(ctx: Ctx, art: ArtDef, joke: string): DisplayElement[] {
  return backScreen([
    { text: roomLine(art), font: "small", color: DIM },
    { text: art.title, font: "normal", max: 2, gap: 2 },
    { text: art.by, font: "small", max: 2 },
    { text: joke, font: "small", color: DIM, max: 3, gap: 3 },
  ], [wheelKey(ctx), L.ui.key_next, L.ui.key_info]);
}

function jokeFor(ctx: Ctx, art: ArtDef): string {
  return ctx.config.gallery.jokes && art.jokes.length > 0 ? art.jokes[Math.floor(Math.random() * art.jokes.length)]! : "";
}

/** At most this many shots are lined up for one showing; the last one then loops for the rest
 * (it starts and ends on the same view, so the loop does not show). */
const MAX_SHOTS = 24;

/** Shot i of a guided tour: shot 0 is the work's path, shot i the same name ending in _i. */
function shotPath(art: ArtDef, i: number): string {
  return i === 0 ? art.path : `${art.path.slice(0, -5)}_${i}.anim`;
}

/**
 * What the front shows for `ms`: a drawing loops; a guided tour plays its shots in a random order,
 * every one before any comes back and never the same twice running. Each shot starts and ends on
 * the whole picture, so any one can follow any other.
 */
function plays(art: ArtDef, ms: number): { shot: number; ms: number }[] {
  const shots = art.shots;
  if (!shots || shots.length < 2) return [{ shot: 0, ms }];
  const out: { shot: number; ms: number }[] = [];
  let bag: number[] = [];
  let last = -1;
  let left = ms;
  while (left > 0) {
    if (bag.length === 0) {
      bag = shuffle(shots.map((_, i) => i));
      if (bag[0] === last) bag.push(bag.shift()!);
    }
    const i = bag.shift()!;
    const take = out.length === MAX_SHOTS - 1 ? Math.max(left, shots[i]!) : shots[i]!; // a shot always ends on the whole
    out.push({ shot: i, ms: take });
    left -= take;
    last = i;
  }
  return out;
}

/** Shot `shot` of a work on the front, `back` behind. */
function shotStep(art: ArtDef, kind: StepKind, shot: number, ms: number, back: DisplayElement[]): Step {
  const step: Step = { kind, els: art.film ? back : fullScreen(shotPath(art, shot)).concat(back), ms, art: art.key };
  if (art.film) step.film = { film: art.film, shot };
  return step;
}

/** The work on the front for `ms`, shot after shot; the first step carries the beep and the transition. */
function artPlay(art: ArtDef, ms: number, back: DisplayElement[], first: Partial<Step> = {}): Step[] {
  return plays(art, ms).map((p, n) => ({ ...shotStep(art, "art", p.shot, p.ms, back), ...(n === 0 ? first : {}) }));
}

/**
 * One work of art. Label first (with the beep and the remark), then the work; or as a quiz:
 * the work, then the answer, then the work again; or the work alone. The back always has the label,
 * except while the quiz is still a question.
 */
export function artSteps(ctx: Ctx, art: ArtDef, beep: string, minutes: number): Step[] {
  const g = ctx.config.gallery;
  const total = minutes * 60000;
  const fx = pickTransition(ctx.config);
  const joke = jokeFor(ctx, art);
  const back = labelBack(ctx, art, joke);
  const readMs = (title: string, sub: string) =>
    Math.min(30000, Math.max(4500, Math.max(scrollMs(title, "small", rate(ctx)), scrollMs(sub, "small", rate(ctx))) + 1000));
  if (g.labels === "before") {
    const sub = joke ? `${art.by} - ${joke}` : art.by;
    return [
      { kind: "label", els: labelScreen(art.cat, art.title, sub, rate(ctx)).concat(back), ms: readMs(art.title, sub), sound: beep, art: art.key },
      ...artPlay(art, total, back, { fx }),
    ];
  }
  if (g.labels === "quiz") {
    const tease = Math.min(20000, Math.round(total / 3));
    const question = pick("quiz", L.ui.quiz);
    const ask = backScreen([{ text: L.ui.quiz_title, font: "normal" }, { text: question, font: "small", max: 4, gap: 2 }],
      [wheelKey(ctx), L.ui.key_next, L.ui.key_info]);
    const answer = joke ? `${art.title}, ${art.by} - ${joke}` : `${art.title}, ${art.by}`;
    return [
      { kind: "label", els: labelScreen(ICONS["question"] ?? "", L.ui.quiz_title, question, rate(ctx)).concat(ask), ms: 4500, sound: beep },
      { ...shotStep(art, "tease", plays(art, tease)[0]!.shot, tease, ask), fx },
      { kind: "label", els: labelScreen(art.cat, L.ui.answer, answer, rate(ctx)).concat(back), ms: readMs(L.ui.answer, answer), art: art.key },
      ...artPlay(art, Math.max(10000, total - tease), back),
    ];
  }
  return artPlay(art, total, back, { sound: beep, fx });
}

/** A work straight away, label on the back only: what the wheel shows when browsing. */
export function browseSteps(ctx: Ctx, art: ArtDef, minutes: number): Step[] {
  return artPlay(art, minutes * 60000, labelBack(ctx, art, jokeFor(ctx, art)));
}

/**
 * The works allowed right now: the rooms ticked in the settings, the after-dark room by the hour,
 * the night shift (room 7) only when it is dark, and room 8 with whatever has arrived.
 */
export function allowedArts(c: Config, now: Date, dark: boolean): ArtDef[] {
  const g = c.gallery;
  const rooms = [false, g.room1, g.room2, g.room3, g.room4, g.room5, false, g.room7, g.room8];
  const h = now.getHours();
  const late = g.after_dark === "yes" || (g.after_dark === "evening" && (h >= 21 || h < 6));
  return ARTS.concat(ROOM8).filter((a) => (a.night ? dark && rooms[a.room] === true : a.room === 6 ? late : rooms[a.room] === true));
}

export function artByKey(key: string): ArtDef | undefined {
  for (const a of ARTS.concat(ROOM8)) if (a.key === key) return a;
  return undefined;
}

// --------------------------------------------------------------------------- the guided tour

/**
 * One of everything, with made-up names, so that the app can be seen without setting anything
 * up: hold START. OK goes on, BACK leaves.
 */
export function tourJob(ctx: Ctx): Job {
  const U = L.ui;
  const S = 7;
  const steps: Step[] = [];
  const card = (text: string) => messageSteps(ctx, plain(MESSAGES["custom"]!, S), { icon: ICONS["bell"], title: U.tour_title, text }, QUIET);
  steps.push(...card(pick("tour_start", U.tour_start)));
  // a chore: the lorry, the jingle, a volunteer
  const trash = MESSAGES["trash"]!;
  const chore = `${pick("trash", trash.variants)} ${render(pick("volunteer", U.volunteer), { name: U.demo_name })}`;
  steps.push(...messageSteps(ctx, trash, { title: trash.title, text: chore }, { done: true, seconds: S }));
  // a birthday today: fireworks and fanfare
  const now = new Date();
  const ada: DateEvent = { slot: { name: U.demo_birthday, date: "", kind: "birthday" }, day: now.getDate(), month: now.getMonth() + 1, year: now.getFullYear() - 36 };
  steps.push(...eventSteps(ctx, ada, 0, now, true, S));
  // the weather, if it is known
  const w = weatherJob(ctx);
  if (w) steps.push(...w.steps);
  // Home Assistant: the message board, and somebody on a call
  steps.push(...(boardJob(ctx, U.demo_board)?.steps ?? []));
  const call = MESSAGES["quiet"]!;
  steps.push(...messageSteps(ctx, call, { title: call.title, text: render(pick("quiet", usable(call.variants, { who: U.demo_name })), { who: U.demo_name }) }, { seconds: S }));
  // a streak worth a trophy
  steps.push(...streakJob(ctx, 7).steps);
  // the gallery, as a quiz
  const arts = allowedArts(ctx.config, now, ctx.dark()).filter((a) => a.room !== 6 && !a.film);
  if (arts.length > 0) {
    const art = arts[Math.floor(Math.random() * arts.length)]!;
    const quiz = artSteps({ ...ctx, config: { ...ctx.config, gallery: { ...ctx.config.gallery, labels: "quiz" } } }, art, beepNamed("b_tada"), 1);
    quiz[1]!.ms = 6000;
    quiz[3]!.ms = 8000;
    steps.push(...quiz.slice(0, 4));
  }
  steps.push(...jokeJob(ctx).steps);
  steps.push(...card(pick("tour_end", U.tour_end)));
  for (const s of steps) if (s.kind === "main" || s.kind === "page") s.ms = Math.min(s.ms, 45000);
  return job("tour", steps, 40, U.tour_title, undefined, 10 * 60000);
}
