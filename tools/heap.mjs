#!/usr/bin/env node
// How much of its heap does the app need? A BUSY Bar app gets 512 KiB at most, texts included,
// and a JavaScript engine in Node says nothing about it. This runs the app under the engine the
// firmware uses (JerryScript), built with that same heap, for a simulated day and more, and
// prints the engine's own statistics.
//
//   git clone https://github.com/jerryscript-project/jerryscript && cd jerryscript
//   python3 tools/build.py --mem-heap=512 --mem-stats=ON --error-messages=ON --logging=ON --lto=OFF
//
//   JERRY=/path/to/jerryscript/build/bin/jerry node tools/heap.mjs [--locale fr] [--hours 26]
//
// It is an estimate (a desktop build of the engine, canned answers instead of a network), good
// enough to tell "plenty of room" from "one more joke and it falls over". Run it after adding
// texts or works of art.

import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { ROOT, generate, loadLocale, locales, settingsDefaults } from "./build.mjs";
import { APP_ID, SETTINGS_VERSION } from "./model.mjs";

const args = process.argv.slice(2);
const option = (name, fallback) => (args.includes(name) ? args[args.indexOf(name) + 1] : fallback);
const code = option("--locale", "en");
const hours = Number(option("--hours", "26"));
const jerry = process.env.JERRY;
const HEAP = 512 * 1024;
const WARN_AT = 0.7;

if (!jerry || !existsSync(jerry)) {
  console.error("Set JERRY to a jerry binary built with --mem-heap=512 --mem-stats=ON (see the top of tools/heap.mjs).");
  process.exit(2);
}
if (!locales().includes(code)) {
  console.error(`No such locale: ${code}`);
  process.exit(2);
}

// one script file: the command-line engine does not load modules the way the device does
const loc = loadLocale("en");
generate(loc);
const cli = join(ROOT, "node_modules", ".bin", process.platform === "win32" ? "busy-cli.cmd" : "busy-cli");
execFileSync(cli, ["build", "--bundle", "--out", join("dist", "heap"), "--emit", "dir"],
  { cwd: ROOT, stdio: ["ignore", "ignore", "inherit"], shell: process.platform === "win32" });
const bundle = readFileSync(join(ROOT, "dist", "heap", APP_ID, "scripts", "main.js"), "utf8");

// a busy household: reminders, dates, names, Home Assistant with sensors and a message board
const values = JSON.parse(JSON.stringify(settingsDefaults(loc)));
values.general.language = code;
values.general.cuckoo = true;
values.household.names = "Kim, Sam, Robin";
values.reminders.r5.on = true;
values.reminders.r7.on = true;
values.reminders.r8 = { ...values.reminders.r8, on: true, time: "07:20", text: "School meeting, {ha:sensor.living_room_temperature} in the living room" };
values.dates.d1 = { name: "Lucy", date: "16/11/2015", kind: "birthday" };
values.dates.d3 = { name: "Paul", date: "09/11/1980", kind: "birthday" };
values.ha.url = "http://homeassistant.test:8123";
values.ha.token = "x".repeat(183);
values.ha.back = "input_datetime.back_home";
values.ha.board = "input_text.board";
values.ha.calendar = "calendar.family";
values.ha.todo = "todo.shopping_list";
values.ha.s1 = { ...values.ha.s1, entity: "input_boolean.on_a_call", who: "Sam" };
values.ha.s2 = { ...values.ha.s2, entity: "binary_sensor.living_room_window", if_entity: "climate.home", if_state: "heat" };
values.ha.s3 = { ...values.ha.s3, entity: "input_boolean.away", who: "Sam" };

// an Open-Meteo answer the size of a real one (it carries more keys than the app reads)
const t0 = Math.floor(new Date(2026, 10, 9).getTime() / 1000);
const hourly = { time: [], temperature_2m: [], precipitation_probability: [], precipitation: [], weather_code: [], wind_speed_10m: [], is_day: [] };
for (let i = 0; i < 48; i++) {
  const h = i % 24;
  const rain = h >= 15 && h <= 18 && i < 24;
  hourly.time.push(t0 + i * 3600);
  hourly.temperature_2m.push(Math.round((6 + 7 * Math.sin(((h - 9) / 24) * 2 * Math.PI)) * 10) / 10);
  hourly.weather_code.push(rain ? 61 : h < 12 ? 2 : 3);
  hourly.precipitation.push(rain ? 0.8 : 0);
  hourly.precipitation_probability.push(rain ? 80 : 10);
  hourly.wind_speed_10m.push(h === 16 ? 45 : 15);
  hourly.is_day.push(h >= 8 && h < 18 ? 1 : 0);
}
const forecast = {
  latitude: 51.5, longitude: -0.12, generationtime_ms: 0.08, utc_offset_seconds: 3600, timezone: "Europe/Paris",
  timezone_abbreviation: "CET", elevation: 23,
  current_units: { time: "unixtime", interval: "seconds", temperature_2m: "°C", weather_code: "wmo code", is_day: "" },
  current: { time: t0 + 7 * 3600, interval: 900, temperature_2m: 5.4, weather_code: 2, is_day: 1 },
  hourly_units: { time: "unixtime", temperature_2m: "°C", precipitation_probability: "%", precipitation: "mm", weather_code: "wmo code", wind_speed_10m: "km/h", is_day: "" },
  hourly,
  daily_units: { time: "unixtime", sunrise: "unixtime", sunset: "unixtime" },
  daily: { time: [t0, t0 + 86400], sunrise: [t0 + 28200, t0 + 86400 + 28320], sunset: [t0 + 62100, t0 + 86400 + 62040] },
};

// BUSY's weather service, which places the bar (the default place is "current location")
const pad = (n) => String(n).padStart(2, "0");
const stamp = (h) => `2026-11-${pad(9 + Math.floor(h / 24))}T${pad(h % 24)}:00`;
const bar = {
  location: { latitude: 48.8566, longitude: 2.3522, name: "Paris", timezone: "Europe/Paris", utc_offset_seconds: 3600, source: "geoip" },
  current: { time: stamp(7), temperature: 5.4, weather_code: 2, is_day: true },
  hourly: Array.from({ length: 24 }, (_, i) => ({ time: stamp(7 + i), temperature: 6 + (i % 7), weather_code: 2, is_day: i < 10 })),
  daily: [],
};
const calendar = [
  { summary: "Dentist", start: { dateTime: "2026-11-09T14:30:00+01:00" }, end: { dateTime: "2026-11-09T15:00:00+01:00" } },
  { summary: "School trip", start: { date: "2026-11-10" }, end: { date: "2026-11-11" } },
];
const todo = { changed_states: [], service_response: { "todo.shopping_list": { items: ["Milk", "Batteries", "Bread", "Light bulbs"].map((summary, i) => ({ summary, uid: String(i), status: "needs_action" })) } } };

// What the firmware gives an app, written for the bare engine: a clock that jumps from timer
// to timer, fetch with canned answers, buttons pressed now and then.
const harness = `
var __start = ${new Date(2026, 10, 9, 7, 10, 30).getTime()}, __now = __start, __timers = [], __tid = 0, __input = null, __draws = 0, __sounds = 0, __fired = 0;
var __RealDate = Date;
class __FakeDate extends __RealDate { constructor(a, b, c, d, e, f, g) { var n = arguments.length; if (n === 0) super(__now); else if (n === 1) super(a); else super(a, b, c === undefined ? 1 : c, d || 0, e || 0, f || 0, g || 0); } static now() { return __now; } }
Date = __FakeDate;
var setTimeout = function (fn, ms) { __timers.push({ id: ++__tid, at: __now + (ms || 0), fn: fn }); return __tid; };
var clearTimeout = function (id) { for (var i = 0; i < __timers.length; i++) if (__timers[i].id === id) { __timers.splice(i, 1); return; } };
var localStorage = { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} };
var listen = function (t, fn) { __input = fn; return function () { __input = null; }; };
var console = { log: function () {}, error: function (m) { print("APP ERROR " + m); }, warn: function () {} };
var __SETTINGS = ${JSON.stringify(JSON.stringify({ version: SETTINGS_VERSION, values }))};
var __FORECAST = ${JSON.stringify(JSON.stringify(forecast))};
var __BAR = ${JSON.stringify(JSON.stringify(bar))};
var __CALENDAR = ${JSON.stringify(JSON.stringify(calendar))};
var __TODO = ${JSON.stringify(JSON.stringify(todo))};
function __resp(status, body) { return { ok: status >= 200 && status < 300, status: status, text: function () { return Promise.resolve(body); }, json: function () { return Promise.resolve(JSON.parse(body)); } }; }
var fetch = function (url, init) {
  var body = "{}";
  var since = __now - __start;
  if (url.indexOf("/apps/settings") >= 0) body = __SETTINGS;
  else if (url.indexOf("open-meteo") >= 0) body = __FORECAST;
  else if (url.indexOf("apps-api.busy.app") >= 0) body = __BAR;
  else if (url.indexOf("/api/calendars/") >= 0) body = __CALENDAR;
  else if (url.indexOf("/api/services/todo/") >= 0) body = __TODO;
  else if (url.indexOf("/api/events/") >= 0) body = '{"message":"Event fired."}';
  else if (url.indexOf("/api/states/") >= 0) {
    var id = url.slice(url.indexOf("/api/states/") + 12);
    var st = id.indexOf("temperature") >= 0 ? "19.5" : id.indexOf("climate") === 0 ? "heat" : id.indexOf("datetime") >= 0 ? "2026-11-12 18:00:00"
      : id.indexOf("input_text") === 0 ? (since > 3600000 ? "Pizza | Dinner at 8" : "") : (since > 7200000 && since < 9000000 ? "on" : "off");
    body = JSON.stringify({ entity_id: id, state: st, attributes: { friendly_name: "Living room window", icon: "mdi:window", device_class: "window" },
      last_changed: "2026-11-09T06:00:00+00:00", last_updated: "2026-11-09T06:00:00+00:00", context: { id: "01HXYZ", parent_id: null, user_id: null } });
  } else if (url.indexOf("/audio/volume") >= 0 && !(init && init.method)) body = '{"volume":40}';
  else if (url.indexOf("/display/draw") >= 0) __draws++;
  else if (url.indexOf("/audio/play") >= 0) __sounds++;
  return Promise.resolve(__resp(200, body));
};
var __LIMIT = ${hours} * 3600000;
// let every pending promise settle before the clock moves on to the next timer
function __drain(n, cb) { if (n === 0) cb(); else Promise.resolve().then(function () { __drain(n - 1, cb); }); }
function __pump() {
  __drain(60, function () {
    if (__timers.length === 0) { print("STOPPED: no timer left"); return; }
    var best = 0;
    for (var i = 1; i < __timers.length; i++) if (__timers[i].at < __timers[best].at) best = i;
    var t = __timers.splice(best, 1)[0];
    if (t.at - __start > __LIMIT) { print("DONE " + __fired + " timers, " + __draws + " display requests, " + __sounds + " sounds"); return; }
    if (t.at > __now) __now = t.at;
    __fired++;
    try { t.fn(); } catch (e) { print("APP ERROR in a timer: " + e); }
    __pump();
  });
}
for (var __k = 0; __k < 7; __k++) (function (k) { setTimeout(function () { if (__input) __input({ key: "start", action: "short" }); }, 120000 + k * 9000); })(__k);
setTimeout(function () { if (__input) __input({ key: "encoder", action: "clockwise", delta: 1 }); }, 200000);
`;

const file = join(ROOT, "dist", "heap", "run.js");
writeFileSync(file, `${harness}\n${bundle}\n__pump();\n`);
const run = spawnSync(jerry, ["--mem-stats", file], { encoding: "utf8" });
const out = `${run.stdout}${run.stderr}`;
const stat = (label) => Number((new RegExp(`${label} = (\\d+) bytes`).exec(out) ?? [])[1] ?? NaN);
const peak = stat("Peak allocated");
const done = /^DONE (.*)$/m.exec(out);
for (const line of out.split("\n")) if (/APP ERROR|STOPPED|Error/.test(line)) console.log(line);

if (run.status !== 0 || !done || !Number.isFinite(peak)) {
  console.error(`[${code}] the app did not run to the end under JerryScript (exit ${run.status})`);
  console.error(out.split("\n").slice(-15).join("\n"));
  process.exit(1);
}
const kib = (n) => `${Math.round(n / 1024)} KiB`;
console.log(`[${code}] ${hours} simulated hours: ${done[1]}`);
console.log(`[${code}] script ${kib(bundle.length)}; peak heap ${kib(peak)} of ${kib(HEAP)} (${Math.round((100 * peak) / HEAP)} %)`
  + ` - byte code ${kib(stat("Peak allocated byte code data"))}, strings ${kib(stat("Peak allocated string data"))},`
  + ` objects ${kib(stat("Peak allocated object data") + stat("Peak allocated property data"))}`);
if (peak > WARN_AT * HEAP) {
  console.error(`[${code}] more than ${Math.round(WARN_AT * 100)} % of the heap: too close for comfort on the device`);
  process.exit(1);
}
