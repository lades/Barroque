#!/usr/bin/env node
// Simulator: runs the built app (dist/<locale>/<app id>) in Node against a fake BUSY Bar (HTTP API
// and BUSY's weather service), a fake Open-Meteo, a fake Home Assistant and a clock that runs fast.
//
//   node tools/build.mjs && node tools/simulate.mjs --all     the package, a week in each language
//   node tools/simulate.mjs --locale fr [--verbose]            the screens in French
//
// A week goes by in a few seconds. On the way, every element sent to the display is checked
// (types, files, XPM, characters the fonts can draw), and at the end nothing must be left
// running: no timer, no button listener.

import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import FakeTimers from "@sinonjs/fake-timers";
import { ROOT, fontMap, loadLocale, locales, settingsDefaults } from "./build.mjs";
import { APP_ID, ROOM8_URL, SETTINGS_VERSION } from "./model.mjs";
import { fold } from "./translit.mjs";

const args = process.argv.slice(2);
const verbose = args.includes("--verbose");

if (args.includes("--all")) {
  let failed = false;
  for (const code of locales()) {
    const run = spawnSync(process.execPath, [fileURLToPath(import.meta.url), "--locale", code], { stdio: "inherit" });
    if (run.status !== 0) failed = true;
  }
  process.exit(failed ? 1 : 0);
}

const code = args.includes("--locale") ? args[args.indexOf("--locale") + 1] : "en";
process.env.TZ = "Europe/Paris";
const PKG = join(ROOT, "dist", "app", APP_ID);
if (!existsSync(join(PKG, "scripts", "main.js"))) {
  console.error("Build first: node tools/build.mjs");
  process.exit(1);
}
const RUN = join(ROOT, "dist", `sim-${code}`);
rmSync(RUN, { recursive: true, force: true });
mkdirSync(RUN, { recursive: true });
cpSync(join(PKG, "scripts"), RUN, { recursive: true });
writeFileSync(join(RUN, "package.json"), '{"type":"module"}');

const loc = loadLocale(code);
const T = loc.app;
/** A text of the locale as the display shows it. */
const shown = (text) => fold(text, loc.table).replace(/\s{2,}/g, " ").trim();
/** The fixed part of a template, before its first placeholder. */
const head = (template) => shown(template.split("{")[0]);
const FONTS = { small: fontMap("small"), bold: fontMap("bold"), normal: fontMap("normal"), tiny: fontMap("tiny") };
const widthIn = (text, font) => [...text].reduce((w, ch) => w + (FONTS[font].get(ch.codePointAt(0)) ?? 4), 0);
const PLACE = { name: "Paris", lat: 48.857, lon: 2.352, timezone: "Europe/Paris" };

// ------------------------------------------------------------------ settings under test
const values = JSON.parse(JSON.stringify(settingsDefaults(loadLocale("en"))));
values.general.language = code;
const NAMES = ["Kim", "Sam", "Zoé"];
values.general.cuckoo = true;
values.household.names = NAMES.join(", ");
values.reminders.r5.on = true; // bins on Monday 19:30, nagging every 30 min until 22:00
values.reminders.r8 = { ...values.reminders.r8, on: true, time: "07:20", text: "Réunion à l'école, {ha:sensor.living_room_temperature}° au salon" };
const BINS = 4; // r5
values.dates.d1 = { name: "Lucie", date: "16/11/2015", kind: "birthday" };
values.dates.d2 = { name: "Noël", date: "25/12", kind: "event" };
values.dates.d3 = { name: "Paul", date: "09/11/1980", kind: "birthday" };
values.dates.d4 = { name: "Zoé – mariage “test”", date: "30/12", kind: "wedding" };
if (values.general.date_order === "mdy") for (const d of ["d1", "d2", "d3", "d4"]) values.dates[d].date = values.dates[d].date.replace(/^(\d+)\/(\d+)/, "$2/$1");
const HA_HOST = "homeassistant.test";
const TOKEN = "x".repeat(183);
values.ha.url = `http://${HA_HOST}:8123`;
values.ha.token = TOKEN;
values.ha.back = "input_datetime.back_home";
values.ha.board = "input_text.board";
values.ha.calendar = "calendar.family";
values.ha.todo = "todo.shopping_list";
values.ha.s1 = { ...values.ha.s1, entity: "input_boolean.on_a_call", who: "Sam" };
values.ha.s2 = { ...values.ha.s2, entity: "binary_sensor.living_room_window", if_entity: "climate.home", if_state: "heat" };
values.ha.s3 = { ...values.ha.s3, entity: "input_boolean.away", who: "Sam" };
values.quiet.night_brightness = "15";

// ------------------------------------------------------------------ a clock that runs fast
const start = new Date(2026, 10, 9, 7, 10, 30); // Monday 9 November 2026, 07:10
const clock = FakeTimers.install({ now: start, toFake: ["setTimeout", "clearTimeout", "setInterval", "clearInterval", "Date"] });

// ------------------------------------------------------------------ the fake BUSY Bar
const log = [];
const screen = new Map();
const problems = [];
let volume = 40;
let refuseFx = false;
const haStates = {
  "input_boolean.on_a_call": { state: "off", attributes: { friendly_name: "On a call" } },
  "binary_sensor.living_room_window": { state: "off", attributes: { friendly_name: "Fenêtre du salon" } },
  "climate.home": { state: "heat", attributes: { friendly_name: "Home" } },
  "input_boolean.away": { state: "off", attributes: { friendly_name: "Away" } },
  "input_datetime.back_home": { state: "2026-11-12 18:00:00", attributes: { friendly_name: "Back" } },
  "input_text.board": { state: "", attributes: { friendly_name: "Board" } },
  "sensor.living_room_temperature": { state: "19.5", attributes: { friendly_name: "Living room" } },
};

function ok(body = "{}", status = 200) {
  return new Response(body, { status, headers: { "Content-Type": "application/json" } });
}

function check(el) {
  const where = `${el.type} ${el.id}`;
  if (!el.id || typeof el.x !== "number" || typeof el.y !== "number") problems.push(`${where}: id/x/y`);
  if ((el.type === "animation" || el.type === "image") && !existsSync(join(PKG, el.path))) problems.push(`${where}: no such file ${el.path}`);
  if (el.type === "animation" && existsSync(join(PKG, el.path))) {
    // the header the firmware expects (lib/anim_file): "bicycle1", size = 34 + sections + frames
    const b = readFileSync(join(PKG, el.path));
    const good = b.subarray(0, 8).toString("latin1") === "bicycle1" && b.length === 34 + b.readUInt32LE(18) + b.readUInt32LE(22);
    if (!good) problems.push(`${where}: animation the firmware would refuse`);
    if ((b[11] === 2) !== (el.id === "fx")) problems.push(`${where}: only transitions carry transparency`);
  }
  const back = el.display === "back";
  if (back !== el.id.startsWith("b_")) problems.push(`${where}: on the ${back ? "back" : "front"} display by mistake`);
  if (back && el.type === "text") {
    // the back is 160x80, its right-hand 12 pixels belong to the firmware's status bar
    if (el.x < 0 || el.y < 0 || el.y + 6 > 80) problems.push(`${where}: off the back display (${el.x},${el.y})`);
    if (FONTS[el.font] && el.x + widthIn(el.text, el.font) > 148) problems.push(`${where}: runs into the status bar: "${el.text}"`);
  }
  if (el.type === "text") {
    // the BUSY Bar draws ASCII and the degree sign: the rest comes out as squares
    const missing = [...el.text].filter((ch) => {
      const c = ch.codePointAt(0);
      return !((c >= 32 && c < 127) || c === 176) || !FONTS[el.font]?.has(c);
    });
    if (missing.length > 0) problems.push(`${where}: not in the ${el.font} font: ${missing.join("")} in "${el.text}"`);
    if (/\{[a-z_:.|0-9]+\}/.test(el.text)) problems.push(`${where}: placeholder left in "${el.text}"`);
    if (el.text.trim() === "") problems.push(`${where}: empty text`);
  }
  if (el.type === "xpmbitmap") {
    const lines = el.data.split("\n");
    const [w, h, n] = lines[1].split(" ").map(Number);
    if (lines[0] !== "! XPM2" || n > 32 || lines.length !== 2 + n + h) problems.push(`${where}: malformed XPM`);
    for (const row of lines.slice(2 + n)) if (row.length !== w) problems.push(`${where}: XPM row of ${row.length} instead of ${w}`);
    if (!back && (el.x < 0 || el.y < 0 || el.x + w > 72 || el.y + h > 16)) problems.push(`${where}: XPM off screen (${el.x},${el.y} ${w}x${h})`);
  }
}

async function device(url, init) {
  const u = new URL(url);
  const method = (init?.method ?? "GET").toUpperCase();
  const p = u.pathname.replace(/^\/api/, "");
  if (p.startsWith("/storage/")) return appStorage(p.slice(9), method, u, init?.body);
  const body = init?.body ? JSON.parse(init.body) : undefined;
  if (p === "/apps/settings") {
    if (u.searchParams.get("app_id") !== APP_ID) problems.push(`settings asked for ${u.searchParams.get("app_id")}`);
    return ok(JSON.stringify({ version: SETTINGS_VERSION, values }));
  }
  if (p === "/display/draw" && method === "POST") {
    if (body.application_name !== APP_ID) problems.push(`application_name ${body.application_name}`);
    if (refuseFx && body.elements.some((e) => e.id === "fx")) return ok('{"error":"unsupported animation"}', 400);
    for (const el of body.elements) {
      check(el);
      screen.set(el.id, el);
    }
    log.push({ t: new Date(), kind: "draw", ids: body.elements.map((e) => e.id), led: body.led_notification_color,
      texts: body.elements.filter((e) => e.type === "text").map((e) => e.text).join(" | ") });
    return ok();
  }
  if (p === "/display/draw" && method === "DELETE") {
    if (body?.element_ids) for (const id of body.element_ids) screen.delete(id);
    else screen.clear();
    return ok();
  }
  if (p === "/audio/play") {
    if (!existsSync(join(PKG, body.path))) problems.push(`no such sound ${body.path}`);
    log.push({ t: new Date(), kind: "sound", path: body.path });
    return ok();
  }
  if (p === "/audio/volume" && method === "GET") return ok(JSON.stringify({ volume }));
  if (p === "/audio/volume" && method === "POST") {
    volume = Number(u.searchParams.get("volume"));
    if (u.searchParams.get("silent") !== "1") problems.push("volume without silent=1");
    log.push({ t: new Date(), kind: "volume", volume });
    return ok();
  }
  if (p === "/display/brightness") {
    log.push({ t: new Date(), kind: "brightness", value: u.searchParams.get("value") });
    return ok();
  }
  if (p === "/wifi/status") return ok('{"state":"connected"}');
  return ok('{"error":"not found"}', 404);
}

// the app's own files (firmware 1.4.1 and later): only under /ext/data
const kept = new Map();
const folders = new Set(["/ext/data"]);
function appStorage(what, method, u, body) {
  if (what === "status" && method === "GET") return ok('{"used_bytes":1,"free_bytes":900000000,"total_bytes":1000000000}');
  const path = u.searchParams.get("path") ?? "";
  if (!/^\/ext\/data(\/[a-zA-Z0-9._-]+)*$/.test(path) || path.includes("..")) {
    problems.push(`storage ${what}: ${path}`);
    return ok('{"error":"Bad Request"}', 400);
  }
  const under = (p) => p.startsWith(`${path}/`);
  if (what === "mkdir" && method === "POST") {
    const parts = path.split("/");
    for (let i = 3; i <= parts.length; i++) folders.add(parts.slice(0, i).join("/"));
    return ok();
  }
  if (what === "list" && method === "GET") {
    if (!folders.has(path)) return ok('{"error":"Bad Request"}', 400);
    const here = (p) => under(p) && !p.slice(path.length + 1).includes("/");
    return ok(JSON.stringify({ list: [
      ...[...folders].filter(here).map((p) => ({ type: "dir", name: p.slice(path.length + 1) })),
      ...[...kept].filter(([p]) => here(p)).map(([p, t]) => ({ type: "file", name: p.slice(path.length + 1), size: t.length })),
    ] }));
  }
  if (what === "read" && method === "GET") return kept.has(path) ? ok(kept.get(path)) : ok('{"error":"Bad Request"}', 400);
  if (what === "write" && method === "POST") {
    if (!folders.has(path.slice(0, path.lastIndexOf("/")))) return ok('{"error":"Bad Request"}', 400);
    kept.set(path, body);
    return ok();
  }
  if (what === "remove" && method === "DELETE") {
    for (const p of [...kept.keys()]) if (p === path || under(p)) kept.delete(p);
    for (const p of [...folders]) if (p === path || under(p)) folders.delete(p);
    return ok();
  }
  return ok('{"error":"Method Not Allowed"}', 405);
}

/** The museum's web site: made-up works, in the files studio/barroque_studio/site.py writes. */
const site = new Map([["index.json", '{"v":1,"works":[]}']]);
const siteCalls = [];
let siteBroken = "";
const museumTiles = [[0, 0, 36, 8], [36, 0, 36, 8], [0, 8, 36, 8], [36, 8, 36, 8]];
function publish(works) {
  site.clear();
  for (const { id, rev, shots } of works) {
    const files = [];
    const list = shots.map((count, s) => {
      const first = files.length;
      for (let f = 0; f < count; f++) {
        const rows = Array.from({ length: 8 }, (_x, k) => [f === 0 && k === 0 ? 2500 : 125, ...museumTiles.map(([, , w, h], t) =>
          (k > 0 && t === 3 ? 0 : ["! XPM2", `${w} ${h} 2 1`, "a c #102030", `b c #${(s * 16 + f + 16).toString(16)}${(k + 16).toString(16)}80`,
            ...Array.from({ length: h }, (_y, y) => (y % 2 ? "ab" : "ba").repeat(w / 2))].join("\n")))]);
        files.push(JSON.stringify(rows));
      }
      return [2500 + (count * 8 - 1) * 125, first, count];
    });
    files.forEach((t, i) => site.set(`${id}-${rev}/${i}.json`, t));
    site.set(`${id}-${rev}/work.json`, JSON.stringify({
      v: 1, id, kind: "painting", date: "2026-11-17", licence: "Public domain", credit: "-", source: "", tiles: museumTiles, shots: list,
      files: files.map((t) => t.length),
      words: { en: { title: `The ${id}`, by: "Nobody, 1900", jokes: ["Ha."] }, fr: { title: `Le ${id}`, by: "Personne, 1900", jokes: ["Hé."] } },
    }));
  }
  site.set("index.json", JSON.stringify({ v: 1, works: works.map(({ id, rev }) => ({ id, rev, kb: 1 })) }));
}
function museum(path) {
  siteCalls.push({ t: Date.now(), path });
  if (siteBroken && path.includes(siteBroken)) return ok("oops", 503);
  return site.has(path) ? ok(site.get(path)) : ok("not found", 404);
}

let openMeteoDown = false;
let zone = PLACE.timezone;
function openMeteo(u) {
  const now = new Date(Date.now());
  const t0 = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime() / 1000;
  const time = [], temp = [], wcode = [], precip = [], prob = [], wind = [], day = [];
  for (let i = 0; i < 48; i++) {
    const h = i % 24;
    time.push(t0 + i * 3600);
    temp.push(Math.round((6 + 7 * Math.sin(((h - 9) / 24) * 2 * Math.PI)) * 10) / 10);
    const rain = h >= 15 && h <= 18 && i < 24;
    wcode.push(rain ? 61 : h < 12 ? 2 : 3);
    precip.push(rain ? 0.8 : 0);
    prob.push(rain ? 80 : 10);
    wind.push(h === 16 ? 45 : 15);
    day.push(h >= 8 && h < 18 ? 1 : 0);
  }
  if (!u.searchParams.get("latitude") || !/sunrise/.test(u.searchParams.get("daily") ?? "")) return ok('{"error":true,"reason":"latitude"}', 400);
  if (Math.abs(Number(u.searchParams.get("latitude")) - PLACE.lat) > 0.01) problems.push(`weather asked for ${u.searchParams.get("latitude")}`);
  return ok(JSON.stringify({
    utc_offset_seconds: 3600,
    timezone: zone,
    current: { temperature_2m: 5.4, weather_code: 2, is_day: 1 },
    hourly: { time, temperature_2m: temp, weather_code: wcode, precipitation: precip, precipitation_probability: prob, wind_speed_10m: wind, is_day: day },
    daily: { time: [t0, t0 + 86400], sunrise: [t0 + 7 * 3600 + 50 * 60, t0 + 86400 + 7 * 3600 + 52 * 60], sunset: [t0 + 17 * 3600 + 15 * 60, t0 + 86400 + 17 * 3600 + 14 * 60] },
  }));
}

/** BUSY's weather service: places the bar by its address, when asked with the bar's own key. */
let barCalls = 0;
function busyWeather(init) {
  barCalls++;
  if (init?.dispatcher?.connect?.useDeviceKey !== true) return ok("{}", 403);
  const now = new Date(Date.now());
  const stamp = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}T${String(d.getHours()).padStart(2, "0")}:00`;
  const hourly = [];
  for (let i = 0; i < 24; i++) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate(), now.getHours() + i);
    hourly.push({ time: stamp(d), temperature: 6 + (i % 7), weather_code: d.getHours() >= 15 && d.getHours() <= 18 ? 61 : 2, is_day: d.getHours() >= 8 && d.getHours() < 18 });
  }
  return ok(JSON.stringify({
    location: { latitude: PLACE.lat, longitude: PLACE.lon, name: PLACE.name, timezone: PLACE.timezone, utc_offset_seconds: 3600, source: "geoip" },
    current: { time: stamp(now), temperature: 7.2, weather_code: 2, is_day: true }, hourly, daily: [],
  }));
}

const haEvents = [];
function homeAssistant(u, init) {
  if (init?.headers?.Authorization !== `Bearer ${TOKEN}`) return ok("{}", 401);
  if (u.pathname === "/api/calendars/calendar.family") {
    const d = new Date(Date.now());
    const iso = (h, m, day = 0) => {
      const x = new Date(d.getFullYear(), d.getMonth(), d.getDate() + day, h, m);
      return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}T${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:00+01:00`;
    };
    const tomorrow = iso(0, 0, 1).slice(0, 10);
    if (!u.searchParams.get("start") || !u.searchParams.get("end")) return ok("[]", 400);
    return ok(JSON.stringify([
      { summary: "Dentist", start: { dateTime: iso(14, 30) }, end: { dateTime: iso(15, 0) } },
      { summary: "School trip", start: { date: tomorrow }, end: { date: tomorrow } },
    ]));
  }
  if (u.pathname === "/api/services/todo/get_items" && init?.method === "POST") {
    const body = JSON.parse(init.body);
    if (!u.search.includes("return_response") || body.entity_id !== "todo.shopping_list") return ok("{}", 400);
    return ok(JSON.stringify({ changed_states: [], service_response: { "todo.shopping_list": { items: [{ summary: "Milk", uid: "1", status: "needs_action" }, { summary: "Batteries", uid: "2", status: "needs_action" }] } } }));
  }
  if (u.pathname.startsWith("/api/events/") && init?.method === "POST") {
    haEvents.push({ type: u.pathname.slice(12), data: JSON.parse(init.body) });
    return ok('{"message":"Event fired."}');
  }
  const id = u.pathname.replace("/api/states/", "");
  const st = haStates[id];
  return st ? ok(JSON.stringify({ entity_id: id, ...st })) : ok('{"message":"Entity not found."}', 404);
}

let weatherCalls = 0;
globalThis.fetch = async (url, init) => {
  const u = new URL(url);
  if (u.hostname === "localhost") return device(url, init);
  if (u.hostname === "api.open-meteo.com") {
    weatherCalls++;
    if (openMeteoDown) throw new TypeError("Failed to connect to server");
    return openMeteo(u);
  }
  if (u.hostname === "apps-api.busy.app" && u.pathname === "/weather/v1/forecast") return busyWeather(init);
  if (u.hostname === HA_HOST) return homeAssistant(u, init);
  if (url.startsWith(ROOM8_URL)) return museum(url.slice(ROOM8_URL.length));
  throw new Error(`unexpected network access: ${url}`);
};

// ------------------------------------------------------------------ buttons, storage
let handler;
let unbound = false;
globalThis.listen = (type, fn) => {
  if (type !== "input" || handler) throw new TypeError("listen");
  handler = fn;
  return () => {
    handler = undefined;
    unbound = true;
  };
};
const storage = new Map();
let storageWrites = 0;
globalThis.localStorage = {
  getItem: (k) => storage.get(k) ?? null,
  setItem: (k, v) => {
    storageWrites++;
    storage.set(k, String(v));
  },
  removeItem: (k) => storage.delete(k),
};
const consoleLines = [];
const realLog = console.log;
const stamp = () => new Date().toTimeString().slice(0, 5);
console.log = (...a) => consoleLines.push(`${stamp()} ${a.join(" ")}`);
console.error = (...a) => consoleLines.push(`${stamp()} ERR ${a.join(" ")}`);

function press(key, action = "short") {
  handler?.({ key, action });
}
function turn(delta) {
  handler?.({ key: "encoder", action: delta > 0 ? "clockwise" : "counterclockwise", delta });
}
function view() {
  return [...screen.values()].map((e) => (e.type === "text" ? `${e.id}:"${e.text}"` : `${e.id}:${e.type}${e.path ? `(${e.path.split("/")[1]})` : ""}`)).join("  ");
}
const title = () => screen.get("title")?.text ?? "";
const text = () => screen.get("text")?.text ?? "";
async function until(h, m, days = 0) {
  const target = new Date(Date.now());
  target.setHours(h, m, 0, 0);
  if (target.getTime() <= Date.now()) target.setDate(target.getDate() + 1);
  target.setDate(target.getDate() + days);
  await clock.tickAsync(target.getTime() - Date.now());
}
/** Lets time pass, a second at a time, until something is true (or the patience runs out). */
async function waitFor(cond, seconds) {
  for (let i = 0; i < seconds && !cond(); i++) await clock.tickAsync(1000);
  return cond();
}
const drawsSince = (t) => log.filter((x) => x.kind === "draw" && x.t.getTime() >= t);
const soundsSince = (t) => log.filter((x) => x.kind === "sound" && x.t.getTime() >= t).map((x) => x.path);
const results = [];
function expect(name, cond, detail = "") {
  results.push([cond ? "ok  " : "FAIL", name, detail]);
}

// ------------------------------------------------------------------ the scenario
const backText = () => [...screen.values()].filter((e) => e.display === "back" && e.type === "text").map((e) => e.text).join(" ");
await import(pathToFileURL(join(RUN, "main.js")).href);
await clock.tickAsync(2000);
expect("listens to the buttons", typeof handler === "function");
expect("first start: a welcome", text() === shown(T.ui.welcome), view());
expect("the welcome on the back too, with the keys", backText().includes(shown(T.ui.welcome).slice(0, 20)) && screen.has("b_keys"), backText());
expect("weather: the bar placed by BUSY's service, then Open-Meteo", barCalls === 1 && weatherCalls === 1, `${barCalls} + ${weatherCalls} calls`);
expect("then the clock, with the temperature", await waitFor(() => screen.has("clock") && screen.has("temp") && screen.has("range"), 60), view());
expect("behind the clock: what is coming up", backText().includes(shown(T.ui.upcoming)) && backText().includes(shown(T.messages.dates.title)), backText());

// the gallery: label with a beep, then the work behind a transition that goes away; the label stays on the back
expect("after the clock, a museum label", await waitFor(() => screen.has("title") && screen.get("title").color === "#F0C850FF", 40), view());
const work = title();
expect("a beep before the work", log.some((x) => x.kind === "sound" && x.path.startsWith("sounds/b_")));
expect("then the work, behind a transition", await waitFor(() => screen.has("full") && screen.has("fx"), 40), view());
await clock.tickAsync(3000);
expect("the transition goes away, the work stays", screen.has("full") && !screen.has("fx"), view());
expect("the label on the back while the work shows", backText().includes(work.split(" ")[0]) && backText().includes(shown(T.ui.room.replace("{n}", ""))), backText());

await until(7, 15);
await clock.tickAsync(1500);
expect("07:15 weather: the chart", screen.has("page"), view());
await clock.tickAsync(10500);
expect("07:15 weather: the text starts with the place", screen.has("temps") && text().startsWith(PLACE.name), text());
expect("weather: sunrise in the summary", text().includes(head(T.weather.sunrise)), text());
expect("weather: the whole text on the back", backText().includes(text().slice(0, 20)), backText());

await until(7, 20);
await clock.tickAsync(1500);
expect("07:20 custom text with a Home Assistant state, accents folded", text().includes("19.5") && text().includes("Reunion a l'ecole"), text());
await clock.tickAsync(30000);

// the wheel browses the gallery: on, on, and back
/** The work on the front (a guided tour shows it shot after shot: a_<key>_<i>.anim is a_<key>). */
const workShown = () => (screen.get("full")?.path ?? "").replace(/_\d+\.anim$/, ".anim");
turn(1);
await clock.tickAsync(300);
const w1 = workShown();
expect("wheel: a work straight away, its label on the back", w1 !== "" && !screen.has("title") && backText().includes(shown(T.ui.room.replace("{n}", ""))), view());
turn(1);
await clock.tickAsync(300);
const w2 = workShown();
turn(-1);
await clock.tickAsync(300);
expect("wheel: the next work, then back to the previous one", w2 !== "" && w2 !== w1 && workShown() === w1, `${w1} ${w2} ${workShown()}`);
expect("wheel: no volume change while browsing", !log.some((x) => x.kind === "volume"));

// a guided tour: shot after shot of the same work, in a random order, the label staying on the back
const catalog = JSON.parse(readFileSync(join(ROOT, "studio", "catalog.json"), "utf8"));
const tours = new Set(catalog.arts.filter((a) => (a.shots ?? []).length >= 3).map((a) => a.path));
for (let i = 0; i < 30 && !tours.has(workShown()); i++) {
  turn(1);
  await clock.tickAsync(300);
}
const tourWork = workShown();
const tourBack = backText();
const takes = new Set();
for (let i = 0; i < 14; i++) {
  takes.add(screen.get("full")?.path ?? "");
  await clock.tickAsync(9000);
}
expect("a guided tour: its shots one after another, on the same work",
  tours.has(tourWork) && workShown() === tourWork && takes.size >= 3 && backText() === tourBack &&
  [...takes].every((p) => existsSync(join(ROOT, "src", p))), `${tourWork}: ${[...takes].join(" ")}`);

// START goes round: weather, fact, joke, dates, the list, the draw, coming up
press("start");
await clock.tickAsync(500);
expect("START 1: weather", screen.has("page") || screen.has("temps"), view());
press("start");
await clock.tickAsync(500);
expect("START 2: a fact", title() === shown(T.messages.fact.title), view());
press("start");
await clock.tickAsync(500);
expect("START 3: a joke", title() === shown(T.messages.joke.title) && T.jokes.some((j) => text() === shown(j)), view());
press("start");
await clock.tickAsync(5000);
expect("START 4: dates (Paul's birthday is today)", title() === shown(T.events.titles.birthday) && text().includes("Paul"), view());
press("start");
await clock.tickAsync(500);
expect("START 5: the to-do list from Home Assistant", title() === shown(T.ui.todo_title) && text().includes("Milk") && text().includes("Batteries"), view());
press("start");
await clock.tickAsync(500);
expect("START 6: the draw keeps us waiting", title() === shown(T.ui.draw_title) && T.ui.draw_wait.some((w) => text() === shown(w)), view());
await clock.tickAsync(3000);
expect("the draw names someone", NAMES.some((n) => text().includes(shown(n))), text());
press("start");
await clock.tickAsync(500);
expect("START 7: coming up, with the calendar", title() === shown(T.ui.upcoming) && text().includes(shown(T.messages.dates.title)) && text().includes("Dentist"), text());
press("back");
await clock.tickAsync(500);

// the guided tour: START held; OK goes on
press("start", "long");
await clock.tickAsync(500);
expect("tour: it starts", title() === shown(T.ui.tour_title), view());
const tourTitles = new Set();
const ended = () => T.ui.tour_end.some((l) => text() === shown(l));
for (let i = 0; i < 40 && !ended(); i++) {
  press("ok");
  await clock.tickAsync(400);
  tourTitles.add(title());
}
expect("tour: it ends", ended(), view());
const seenAll = [T.messages.trash.title, T.events.titles.birthday, "Pizza", T.messages.quiet.title, T.ui.streak_title, T.ui.quiz_title, T.ui.answer, T.messages.joke.title]
  .map(shown).filter((t) => !tourTitles.has(t));
expect("tour: one of everything", seenAll.length === 0, `missing: ${seenAll.join(", ")} / seen: ${[...tourTitles].join(", ")}`);
await clock.tickAsync(30000);
expect("tour: back to the museum afterwards", title() !== shown(T.ui.tour_title) && !backText().includes(shown(T.ui.tour_title)), view());

// Home Assistant: a window opens with the heating on; a call starts; somebody is away; the board
haStates["binary_sensor.living_room_window"].state = "on";
let t0 = Date.now();
await clock.tickAsync(35000);
expect("HA: window open + heating on", drawsSince(t0).some((d) => d.ids.includes("full") || d.texts.includes(shown(T.messages.heating.title))), view());
await clock.tickAsync(40000);
haStates["input_boolean.on_a_call"].state = "on";
await clock.tickAsync(120000);
expect("HA: a call holds the screen", title() === shown(T.messages.quiet.title), view());
haStates["input_boolean.on_a_call"].state = "off";
await clock.tickAsync(40000);
expect("HA: end of the call", title() !== shown(T.messages.quiet.title), view());
haStates["input_boolean.away"].state = "on";
t0 = Date.now();
await clock.tickAsync(60000);
const away = drawsSince(t0).filter((d) => d.texts.includes(shown(T.messages.away.title))).map((d) => d.texts).join(" / ");
const thursday = shown(T.format.on_weekday.replace("{weekday}", T.format.days[4]));
expect("HA: away, with the return day whenever the text mentions it",
  away !== "" && (!away.includes("Sam") || away.includes(thursday) || !/\{back\}/.test(T.messages.away.variants.join())), away);
haStates["input_boolean.away"].state = "off";
await clock.tickAsync(40000);
haStates["input_text.board"].state = "Pizza | Dîner à 20 h";
t0 = Date.now();
await clock.tickAsync(40000);
expect("HA: message board, title | text", drawsSince(t0).some((d) => d.texts.startsWith("Pizza | Diner a 20 h")), drawsSince(t0).map((d) => d.texts).join(" / "));

// 08:00: the cuckoo, then the dates of the day, today's calendar and the line of the day (a Monday)
await until(8, 0);
t0 = Date.now();
await clock.tickAsync(4 * 60000);
const morning = drawsSince(t0).map((d) => d.texts);
expect("08:00 cuckoo", soundsSince(t0).includes("sounds/b_cuckoo.snd") && morning.some((x) => x.includes(head(T.ui.cuckoo))), morning.join(" / "));
expect("08:00 birthday with fanfare", soundsSince(t0).includes("sounds/j_fanfare.snd") && morning.some((x) => x.includes("Paul")), morning.join(" / "));
expect("08:00 a week's notice for Lucie", morning.some((x) => x.includes("Lucie") && x.includes(shown(T.events.titles.countdown.replace("{j}", "7")))), morning.join(" / "));
expect("08:00 today's calendar", morning.some((x) => x.startsWith(shown(T.ui.agenda_title)) && x.includes("Dentist")), morning.join(" / "));
expect("08:00 the line of the day (Monday)", morning.some((x) => T.almanac.monday.some((l) => x.includes(shown(l)))), morning.join(" / "));

// the night shift (room 7) never works by day
const nightWork = (path) => /a_(devil_eyes|eyes_in_the_woods|lights_out)\.anim$/.test(path);
await until(12, 10);
const noon = [];
for (let i = 0; i < 15; i++) {
  turn(1);
  await clock.tickAsync(300);
  noon.push(workShown());
}
expect("by day: no work of the night shift", noon.every((p) => p !== "" && !nightWork(p)), noon.filter((p) => p === "" || nightWork(p)).length + " bad: " + noon.map((p) => p.split("/").pop()).join(" "));
press("back");
await clock.tickAsync(1000);

// bins: 19:30 then a nag at 20:00; OK = done, and Home Assistant hears of it
await until(19, 30);
await clock.tickAsync(1200);
expect("19:30 bins: the lorry drives in", screen.get("full")?.path?.includes("t_truck_black"), view());
expect("19:30 jingle", log.some((x) => x.kind === "sound" && x.path === "sounds/j_beep.snd" && x.t.getHours() === 19));
expect("19:30 notification light", log.some((x) => x.kind === "draw" && x.led && x.t.getHours() === 19));
await clock.tickAsync(4000);
expect("19:30 somebody is volunteered", title() === shown(T.messages.trash.title) && NAMES.some((n) => text().includes(shown(n))), text());
expect("19:30 the back says OK = done", backText().includes(shown(T.ui.key_done)), backText());
await until(20, 0);
await clock.tickAsync(5000);
expect("20:00 the bins again", title() === shown(T.messages.trash.title) || screen.get("full")?.path?.includes("truck"), view());
press("ok");
await clock.tickAsync(300);
expect("OK: done", (screen.get("ov_txt")?.text ?? "") === shown(T.ui.done), screen.get("ov_txt")?.text);
const saved = JSON.parse(storage.get("state") ?? "{}");
expect("done and streak saved", saved.acks?.includes(BINS) && saved.streaks?.[String(BINS)]?.n === 1, storage.get("state"));
await clock.tickAsync(2000);
expect("Home Assistant told: barroque_done", haEvents.some((e) => e.type === "barroque_done" && e.data.message === "trash" && NAMES.map(shown).includes(e.data.who)), JSON.stringify(haEvents));
await until(20, 31);
expect("no more nagging after OK", !log.some((x) => x.kind === "sound" && x.path === "sounds/j_beep.snd" && x.t.getHours() === 20 && x.t.getMinutes() >= 30));

// after sunset (17:15 here): one work in three comes from the night shift
await until(20, 40);
const evening = [];
for (let i = 0; i < 9; i++) {
  turn(1);
  await clock.tickAsync(300);
  evening.push(workShown());
}
expect("after sunset: the night shift, one work in three", evening.filter(nightWork).length === 3 && evening.every((p) => p !== ""), evening.join(" "));
expect("after sunset: its label names room 7", evening.some(nightWork) && T.ui.rooms["7"] !== undefined, T.ui.rooms["7"]);
press("back");
await clock.tickAsync(1000);

// quiet hours
await until(22, 31);
expect("22:30 quiet hours: dimmed clock with the Moon", screen.get("clock")?.color === "#505050FF" && screen.has("moon"), view());
expect("22:30 the back is left to the bar", !screen.has("b_keys"), view());
expect("22:30 night brightness", log.some((x) => x.kind === "brightness" && x.value === "15"));
await until(7, 1);
expect("no sound at night", !log.some((x) => x.kind === "sound" && (x.t.getHours() >= 23 || x.t.getHours() < 7)));
expect("07:00 day brightness", log.some((x) => x.kind === "brightness" && x.value === "auto"));
expect("weather refreshed every hour, the bar placed only now and then", weatherCalls >= 20 && barCalls <= 6, `${weatherCalls} + ${barCalls} calls`);

// settings changed while the app runs: clock only, 12-hour, Fahrenheit, a wrong token, the wheel for the volume
await until(9, 0);
values.home.mode = "clock";
values.general.clock = "12";
values.general.wheel = "volume";
values.weather.units = "f_mph";
values.ha.token = "wrong";
await clock.tickAsync(6 * 60000);
const drawsBefore = log.filter((x) => x.kind === "draw").length;
t0 = Date.now();
await clock.tickAsync(8 * 60000);
expect("\"clock only\" applied without a restart", screen.has("clock") && !drawsSince(t0).some((d) => d.ids.includes("full")), view());
expect("12-hour clock, Fahrenheit", /^9:\d\d$/.test(screen.get("clock")?.text ?? "") && screen.get("temp")?.text === "42°", view());
expect("the clock: about one request a minute", log.filter((x) => x.kind === "draw").length - drawsBefore <= 12,
  `${log.filter((x) => x.kind === "draw").length - drawsBefore} requests in 8 min`);
const before = volume;
turn(1); turn(1); turn(-1);
await clock.tickAsync(300);
expect("wheel set to volume: volume changed silently", volume === before + 5, `${before} -> ${volume}`);
expect("volume gauge", screen.has("ov_bar"), view());
await clock.tickAsync(2000);
expect("gauge gone", !screen.has("ov_bar"));
press("ok", "long");
await clock.tickAsync(500);
expect("Home Assistant trouble shows in \"coming up\"", text().includes("401"), text());
press("back");
values.home.mode = "alternate";
values.general.clock = "auto";
values.general.wheel = "browse";
values.weather.units = "auto";
values.ha.token = TOKEN;

// "auto" habits follow the place: a bar in Chicago gets a 12-hour clock, month-first dates and Fahrenheit
zone = "America/Chicago";
await clock.tickAsync(61 * 60000);
values.home.mode = "clock";
await clock.tickAsync(6 * 60000);
const monthFirst = new RegExp(`^${shown(T.format.days_short[2])} ${shown(T.format.months_short[10])} \\d+$`);
expect("auto: Chicago gets 12 hours, month first, Fahrenheit", /^\d{1,2}:\d\d$/.test(screen.get("clock")?.text ?? "") && Number(screen.get("clock").text.split(":")[0]) <= 12 &&
  monthFirst.test(screen.get("date")?.text ?? "") && screen.get("temp")?.text === "42°", view());
zone = PLACE.timezone;
values.home.mode = "alternate";

// Open-Meteo out of reach: BUSY's own forecast stands in
openMeteoDown = true;
const barBefore = barCalls;
await clock.tickAsync(61 * 60000);
press("start");
await clock.tickAsync(12000);
expect("Open-Meteo down: BUSY's forecast instead, no rain amounts", barCalls > barBefore && text().startsWith(PLACE.name) && !/\d mm/.test(text()), text());
press("back");
openMeteoDown = false;

// the language changed in the settings: the screens follow, without a restart
const other = code === "fr" ? "de" : "fr";
const O = loadLocale(other).app;
values.general.language = other;
await clock.tickAsync(6 * 60000);
press("start");
await clock.tickAsync(1500);
press("start");
await clock.tickAsync(1500);
expect(`language switched to ${other} while running`, title() === fold(O.messages.fact.title, loadLocale(other).table), view());
press("back");
values.general.language = code;
await clock.tickAsync(6 * 60000);

// the gallery as a quiz, on a device that refuses transitions
values.gallery.labels = "quiz";
refuseFx = true;
await clock.tickAsync(6 * 60000);
expect("quiz: the question", await waitFor(() => title() === shown(T.ui.quiz_title), 400), view());
expect("quiz: the back keeps the secret", !backText().includes(shown(T.ui.room.replace("{n}", ""))), backText());
expect("quiz: the work, even though the transition is refused", await waitFor(() => screen.has("full"), 30), view());
expect("quiz: the answer", await waitFor(() => title() === shown(T.ui.answer), 60), view());
refuseFx = false;
values.gallery.labels = "before";

// a week later, the bins again: the streak grows
await until(19, 30, 6);
const monday = new Date(Date.now());
await clock.tickAsync(8000);
press("ok");
await clock.tickAsync(300);
expect("a week later: second time in a row", monday.getDay() === 1 && (screen.get("ov_txt")?.text ?? "") === shown(T.ui.done_streak.replace("{n}", "2")),
  `${monday.toDateString()} ${screen.get("ov_txt")?.text}`);

// room 8: a week of visits to an empty list, then two works arrive in the night, the second not whole
const visits = () => siteCalls.filter((c) => c.path === "index.json");
expect("room 8: the site read at the start, then once a night", visits().length >= 7 && visits().length <= 9 &&
  visits().slice(1).every((c) => new Date(c.t).getHours() >= 2 && new Date(c.t).getHours() < 5) && siteCalls.length === visits().length,
  visits().map((c) => new Date(c.t).toString().slice(4, 21)).join(", "));
const room8Dirs = () => [...folders].filter((p) => p.startsWith("/ext/data/room8/")).map((p) => p.slice(16));
publish([{ id: "blue_chair", rev: "0a1b2c3d", shots: [2, 3, 2] }, { id: "red_chair", rev: "11112222", shots: [2, 2] }]);
site.set("index.json", site.get("index.json").replace("[{", '[{"id":"../../evil","rev":"0a1b2c3d"},{"id":"x","rev":"../.."},{'));
siteBroken = "red_chair-11112222/2.json";
for (const r of ["room1", "room2", "room3", "room4", "room5", "room7"]) values.gallery[r] = false;
await until(1, 0);
let from = siteCalls.length;
await until(5, 5);
expect("room 8: a whole work is hung, half a work is not", kept.has("/ext/data/room8/blue_chair-0a1b2c3d/work.json") &&
  kept.has("/ext/data/room8/red_chair-11112222/1.json") && !kept.has("/ext/data/room8/red_chair-11112222/work.json"), [...kept.keys()].join(" "));
expect("room 8: nothing else is asked for or kept", room8Dirs().sort().join() === "blue_chair-0a1b2c3d,red_chair-11112222" &&
  siteCalls.every((c) => !/evil|\.\./.test(c.path)), room8Dirs().join());
siteBroken = "";
from = siteCalls.length;
await until(9, 0);
const again = siteCalls.slice(from).map((c) => c.path);
expect("room 8: the next visit fetches only what was missing", kept.has("/ext/data/room8/red_chair-11112222/work.json") &&
  !again.some((p) => p.startsWith("blue_chair")) && !again.includes("red_chair-11112222/0.json") && again.includes("red_chair-11112222/3.json"), again.join(" "));

const inFrench = code === "fr";
const chair = () => /(blue|red)_chair/.exec(backText())?.[0] ?? "";
expect("room 8: the label, in the language or in English", await waitFor(() => screen.has("title") && /_chair$/.test(title()), 900) &&
  title().startsWith(inFrench ? "Le " : "The ") && backText().includes(shown(T.ui.rooms["8"]).slice(0, 10)), `${title()} / ${backText()}`);
expect("room 8: the work on the front, tile by tile", await waitFor(() => screen.has("f0") && screen.has("f3"), 40) && !screen.has("full") && !screen.has("title"), view());
const chairShown = chair();
const looks = new Set();
t0 = Date.now();
for (let i = 0; i < 60; i++) {
  await clock.tickAsync(500);
  if (screen.has("f0")) looks.add(screen.get("f0").data);
}
const perSecond = drawsSince(t0).length / 30;
expect("room 8: it moves, shot after shot, the label staying on the back", looks.size > 10 && chair() === chairShown && screen.has("b_keys"), `${looks.size} views, ${chair()}`);
expect("room 8: eight frames a second at most, and only the front sent again", perSecond > 3 && perSecond <= 8.5 &&
  drawsSince(t0).every((d) => !d.ids.some((id) => id.startsWith("b_"))), `${perSecond.toFixed(1)} a second`);
turn(1);
await clock.tickAsync(500);
const chair2 = chair();
turn(-1);
await clock.tickAsync(500);
expect("room 8: the wheel goes to the other work and back", chair2 !== "" && chair2 !== chairShown && chair() === chairShown, `${chairShown} ${chair2} ${chair()}`);

// a spoilt file: the work comes down, the app goes on, the work is fetched again
for (const p of kept.keys()) if (/blue_chair.*\/\d+\.json$/.test(p)) kept.set(p, "x".repeat(kept.get(p).length));
for (let i = 0; i < 4; i++) {
  turn(1);
  await clock.tickAsync(500);
}
expect("room 8: a spoilt work comes down", !room8Dirs().includes("blue_chair-0a1b2c3d") && screen.size > 0, room8Dirs().join());
await clock.tickAsync(12 * 60000);
expect("room 8: and is fetched afresh", (kept.get("/ext/data/room8/blue_chair-0a1b2c3d/0.json") ?? "x")[0] === "[" &&
  kept.has("/ext/data/room8/blue_chair-0a1b2c3d/work.json"), room8Dirs().join());

// a work taken down by the museum, another corrected: the next night the bar follows
publish([{ id: "red_chair", rev: "33334444", shots: [2] }]);
await until(5, 5);
await clock.tickAsync(3 * 60000);
expect("room 8: what the museum takes down comes down", room8Dirs().join() === "red_chair-33334444" && kept.has("/ext/data/room8/red_chair-33334444/work.json"), room8Dirs().join());

// the room closed: no more requests, no more works
await until(12, 0);
values.gallery.room8 = false;
await clock.tickAsync(6 * 60000);
from = siteCalls.length;
await until(6, 0, 1);
expect("room 8 closed: the site is left alone", siteCalls.length === from, siteCalls.slice(from).map((c) => c.path).join(" "));
await until(9, 0);
expect("room 8 closed: nothing of it on the wall", !(await waitFor(() => screen.has("f0"), 600)), view());
values.gallery.room1 = true;
await clock.tickAsync(6 * 60000);
expect("the other rooms again", await waitFor(() => screen.has("full"), 400), view());

// stop: BACK twice on the home screen
await clock.tickAsync(10 * 60000);
press("back");
press("back");
await clock.tickAsync(10000);
expect("stop: listener released", unbound && handler === undefined);
expect("stop: no timer left", clock.countTimers() === 0, `${clock.countTimers()} left`);
expect("few writes to flash memory", storageWrites <= 4, `${storageWrites}`);
expect("every element valid", problems.length === 0, [...new Set(problems)].slice(0, 6).join(" | "));
const unexpected = consoleLines.filter((l) => / ERR /.test(l) && !/401|with an effect|instead|Failed to connect|room 8: room8.blue_chair/.test(l));
expect("no error reported by the app", unexpected.length === 0, unexpected.slice(0, 3).join(" | "));

clock.uninstall();
writeFileSync(join(ROOT, "dist", "sim-log.txt"), consoleLines.join("\n"));
console.log = realLog;
const failed = results.filter((r) => r[0] === "FAIL");
for (const [s, n, d] of verbose ? results : failed) realLog(`  ${s} ${n}${d ? `  -- ${String(d).slice(0, 220)}` : ""}`);
realLog(`[${code}] ${results.length - failed.length}/${results.length} checks passed, ${log.filter((x) => x.kind === "draw").length} display requests, ${log.filter((x) => x.kind === "sound").length} sounds`);
if (verbose) realLog(`App log (excerpt):\n  ${consoleLines.filter((l) => !/weather updated/.test(l)).slice(0, 60).join("\n  ")}`);
process.exit(failed.length > 0 ? 1 : 0);
