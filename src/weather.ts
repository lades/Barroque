// Hourly weather for the next 24 hours (Open-Meteo, no key), fetched by the BUSY Bar itself.
// Everything is kept in °C and km/h; units are converted when a number is shown.

import { fetchTimeout } from "@shared/device";
import { L, WEATHER } from "./i18n.ts";
import type { WeatherGroup } from "./model.ts";
import { pick, prefs, render, timeText } from "./texts.ts";
import { Bitmap, digitsWidth } from "./xpm.ts";

export interface Hour {
  /** Start of the hour, Unix milliseconds. */
  t: number;
  /** Local hour of the place, 0..23. */
  h: number;
  /** Local day of the place (days since 1970). */
  d: number;
  temp: number;
  code: number;
  precip: number;
  prob: number;
  wind: number;
  day: boolean;
}

export interface Forecast {
  offsetMs: number;
  now?: { temp: number; code: number; day: boolean };
  hours: Hour[];
  /** Sunrises and sunsets of the coming days, Unix milliseconds. */
  rises: number[];
  sets: number[];
  fetchedAt: number;
  /** IANA time zone of the place ("Europe/Paris"), "" if unknown: the local habits follow it. */
  timezone: string;
  /** Rain and wind guessed from the weather codes: no amounts, no wind speed. */
  estimated: boolean;
}

/** Where the BUSY Bar is, as BUSY's own service places it (by the bar's internet address). */
export interface BarPlace {
  lat: number;
  lon: number;
  name: string;
  timezone: string;
}

export interface Summary {
  group: string;
  def: WeatherGroup;
  /** In the units chosen in the settings. */
  now: number;
  min: number;
  max: number;
  text: string;
  hours: Hour[];
}

/** Units, set from the settings (Weather). */
export const units = { fahrenheit: false, mph: false };

/** What goes into the summary besides the forecast itself. */
export interface SummaryOptions {
  outfit: boolean;
  sun: boolean;
}

const DAY_MS = 86400000;
const HOUR_MS = 3600000;

/** A temperature in the chosen unit, rounded. */
export function shown(celsius: number): number {
  return Math.round(units.fahrenheit ? (celsius * 9) / 5 + 32 : celsius);
}

function speed(kmh: number): string {
  return units.mph ? render(L.weather.mph, { v: String(Math.round(kmh / 1.609344)) }) : render(L.weather.kmh, { v: String(Math.round(kmh)) });
}

/** WMO weather code -> one of our groups. */
export function groupOf(code: number): string {
  if (code === 0) return "sun";
  if (code === 1 || code === 2) return "partly";
  if (code === 3) return "cloudy";
  if (code === 45 || code === 48) return "fog";
  if (code >= 51 && code <= 67) return "rain";
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "snow";
  if (code >= 80 && code <= 82) return "showers";
  if (code === 96 || code === 99) return "hail";
  if (code >= 95) return "storm";
  return "cloudy";
}

function num(a: unknown, i: number, fallback = 0): number {
  const v = Array.isArray(a) ? a[i] : undefined;
  return typeof v === "number" && Number.isFinite(v) ? v : fallback;
}

function times(a: unknown): number[] {
  const out: number[] = [];
  if (Array.isArray(a)) for (const v of a) if (typeof v === "number" && Number.isFinite(v) && v > 0) out.push(v * 1000);
  return out;
}

export async function fetchForecast(lat: number, lon: number): Promise<Forecast> {
  const url =
    "https://api.open-meteo.com/v1/forecast" +
    `?latitude=${lat.toFixed(3)}&longitude=${lon.toFixed(3)}` +
    "&hourly=temperature_2m,precipitation_probability,precipitation,weather_code,wind_speed_10m,is_day" +
    "&current=temperature_2m,weather_code,is_day&daily=sunrise,sunset" +
    "&timezone=auto&forecast_days=2&timeformat=unixtime";
  const res = await fetchTimeout(url, {}, 20000);
  if (!res.ok) throw new Error(`Open-Meteo: HTTP ${res.status}`);
  const data = (await res.json()) as {
    utc_offset_seconds?: number;
    timezone?: string;
    current?: { temperature_2m?: number; weather_code?: number; is_day?: number };
    hourly?: Record<string, unknown[]>;
    daily?: Record<string, unknown[]>;
    error?: boolean;
    reason?: string;
  };
  if (data.error) throw new Error(`Open-Meteo: ${data.reason ?? "error"}`);
  const h = data.hourly;
  if (!h || !Array.isArray(h["time"])) throw new Error("Open-Meteo: unexpected answer");
  const offsetMs = (data.utc_offset_seconds ?? 0) * 1000;
  const hours: Hour[] = [];
  const stamps = h["time"]!;
  for (let i = 0; i < stamps.length; i++) {
    const t = num(stamps, i) * 1000;
    const local = t + offsetMs;
    hours.push({
      t,
      h: new Date(local).getUTCHours(),
      d: Math.floor(local / DAY_MS),
      temp: num(h["temperature_2m"], i),
      code: num(h["weather_code"], i),
      precip: num(h["precipitation"], i),
      prob: num(h["precipitation_probability"], i),
      wind: num(h["wind_speed_10m"], i),
      day: num(h["is_day"], i, 1) === 1,
    });
  }
  const c = data.current;
  const now = c && typeof c.temperature_2m === "number"
    ? { temp: c.temperature_2m, code: c.weather_code ?? 3, day: c.is_day !== 0 }
    : undefined;
  return {
    offsetMs, now, hours, rises: times(data.daily?.["sunrise"]), sets: times(data.daily?.["sunset"]), fetchedAt: Date.now(),
    timezone: typeof data.timezone === "string" ? data.timezone : "", estimated: false,
  };
}

const BUSY_WEATHER = "https://apps-api.busy.app/weather/v1/forecast";
const WET = ["rain", "showers", "snow", "storm", "hail"];

/** "2026-11-30T23:00", a local time of the place, to Unix milliseconds. */
function localStamp(value: unknown, offsetMs: number): number {
  const m = typeof value === "string" ? /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(value) : null;
  return m ? Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]), Number(m[4]), Number(m[5])) - offsetMs : NaN;
}

/**
 * BUSY's own weather service, which the official weather app uses: asked with the bar's own key,
 * it places the bar by its internet address, so nothing has to be filled in. It says where the
 * bar is, and gives a lighter forecast (no rain amounts, no wind), used when Open-Meteo cannot be reached.
 */
export async function fetchBarWeather(): Promise<{ place: BarPlace; forecast: Forecast }> {
  const init = { dispatcher: { connect: { useDeviceKey: true } } } as unknown as RequestInit;
  const res = await fetchTimeout(BUSY_WEATHER, init, 20000);
  if (!res.ok) throw new Error(`BUSY weather: HTTP ${res.status}`);
  const data = (await res.json()) as {
    location?: { latitude?: unknown; longitude?: unknown; name?: unknown; timezone?: unknown; utc_offset_seconds?: unknown };
    current?: { temperature?: unknown; weather_code?: unknown; is_day?: unknown };
    hourly?: { time?: unknown; temperature?: unknown; weather_code?: unknown; is_day?: unknown }[];
  };
  const loc = data.location;
  const lat = typeof loc?.latitude === "number" ? loc.latitude : NaN;
  const lon = typeof loc?.longitude === "number" ? loc.longitude : NaN;
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) throw new Error("BUSY weather: no location");
  const offsetMs = (typeof loc?.utc_offset_seconds === "number" ? loc.utc_offset_seconds : 0) * 1000;
  const timezone = typeof loc?.timezone === "string" ? loc.timezone : "";
  const place: BarPlace = { lat, lon, name: typeof loc?.name === "string" ? loc.name : "", timezone };
  const hours: Hour[] = [];
  for (const x of Array.isArray(data.hourly) ? data.hourly : []) {
    const t = localStamp(x.time, offsetMs);
    if (!Number.isFinite(t) || typeof x.temperature !== "number") continue;
    const code = typeof x.weather_code === "number" ? x.weather_code : 3;
    const wet = WET.indexOf(groupOf(code)) >= 0;
    const local = t + offsetMs;
    hours.push({
      t, h: new Date(local).getUTCHours(), d: Math.floor(local / DAY_MS), temp: x.temperature, code,
      precip: wet ? 0.3 : 0, prob: wet ? 70 : 0, wind: 0, day: x.is_day !== false,
    });
  }
  if (hours.length === 0) throw new Error("BUSY weather: no forecast");
  const c = data.current;
  const now = c && typeof c.temperature === "number"
    ? { temp: c.temperature, code: typeof c.weather_code === "number" ? c.weather_code : 3, day: c.is_day !== false }
    : undefined;
  return { place, forecast: { offsetMs, now, hours, rises: [], sets: [], fetchedAt: Date.now(), timezone, estimated: true } };
}

export function nextHours(f: Forecast, now = Date.now(), n = 24): Hour[] {
  const start = Math.floor(now / HOUR_MS) * HOUR_MS;
  return f.hours.filter((x) => x.t >= start).slice(0, n);
}

function moment(x: Hour, today: number): string {
  const time = timeText(x.h, 0);
  return render(x.d > today && x.h >= 7 ? L.weather.at_tomorrow : L.weather.at, { time });
}

function ranges(hours: Hour[], pred: (x: Hour) => boolean): Hour[][] {
  const out: Hour[][] = [];
  let cur: Hour[] = [];
  for (const x of hours) {
    if (pred(x)) cur.push(x);
    else if (cur.length > 0) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length > 0) out.push(cur);
  return out;
}

/**
 * Whether it is dark at `now`: the last sunrise or sunset decides, otherwise the hour's own
 * day-or-night flag. Undefined when the forecast cannot tell.
 */
export function isDark(f: Forecast | undefined, now: number): boolean | undefined {
  if (!f) return undefined;
  let last = 0;
  let rose = false;
  for (const t of f.rises) if (t <= now && t > last) { last = t; rose = true; }
  for (const t of f.sets) if (t <= now && t > last) { last = t; rose = false; }
  if (last > 0 && now - last < DAY_MS) return !rose;
  for (const h of f.hours) if (h.t <= now && now < h.t + 3600000) return !h.day;
  return undefined;
}

/** The next sunrise or sunset, whichever comes first. */
function sunLine(f: Forecast, now: number): string {
  let best = 0;
  let rise = false;
  for (const t of f.rises) if (t > now && (best === 0 || t < best)) { best = t; rise = true; }
  for (const t of f.sets) if (t > now && (best === 0 || t < best)) { best = t; rise = false; }
  if (best === 0) return "";
  const local = new Date(best + f.offsetMs);
  return render(rise ? L.weather.sunrise : L.weather.sunset, { time: timeText(local.getUTCHours(), local.getUTCMinutes()) });
}

/** What to wear, going by the warmest of the next twelve hours. */
function outfitLine(hours: Hour[], wet: boolean, windy: boolean): string {
  const o = L.weather.outfit;
  let warmest = hours[0]!.temp;
  for (const x of hours.slice(0, 12)) if (x.temp > warmest) warmest = x.temp;
  const band = warmest < 0 ? o.freezing : warmest < 8 ? o.cold : warmest < 14 ? o.cool : warmest < 20 ? o.mild : warmest < 27 ? o.warm : o.hot;
  const bits = [pick("outfit", band)];
  if (wet) bits.push(pick("outfit_rain", o.rain));
  else if (windy) bits.push(pick("outfit_wind", o.wind));
  return bits.join(" ");
}

/** The next 24 hours in a few sentences, with a deadpan remark at the end. */
export function summarize(f: Forecast, place: string, options: SummaryOptions, now = Date.now()): Summary | undefined {
  const hours = nextHours(f, now);
  if (hours.length < 6) return undefined;
  const W = L.weather;
  const today = Math.floor((now + f.offsetMs) / DAY_MS);
  const nowHour = new Date(now + f.offsetMs).getUTCHours();
  const tNow = f.now ? f.now.temp : hours[0]!.temp;
  const codeNow = f.now ? f.now.code : hours[0]!.code;
  const dayNow = f.now ? f.now.day : hours[0]!.day;
  let group = groupOf(codeNow);
  if (hours[0]!.wind >= 50 && ["sun", "partly", "cloudy"].indexOf(group) >= 0) group = "wind";
  if (group === "sun" && !dayNow) group = "night";
  const def = WEATHER[group] ?? WEATHER["cloudy"]!;
  let comments = def.comments;

  let hi = hours[0]!;
  let lo = hours[0]!;
  for (const x of hours) {
    if (x.temp > hi.temp) hi = x;
    if (x.temp < lo.temp) lo = x;
  }
  const parts = [render(W.now, { place, time: timeText(nowHour, 0), temp: `${shown(tNow)}°`, label: def.label })];
  parts.push(render(W.range, {
    max: `${shown(hi.temp)}°`, max_at: moment(hi, today), min: `${shown(lo.temp)}°`, min_at: moment(lo, today),
  }));

  const rain = ranges(hours, (x) => x.precip >= 0.2 || x.prob >= 60);
  let snow = false;
  if (rain.length > 0) {
    const bits: string[] = [];
    for (const block of rain.slice(0, 2)) {
      const a = block[0]!;
      const b = block[block.length - 1]!;
      let mm = 0;
      for (const x of block) {
        mm += x.precip;
        if (groupOf(x.code) === "snow") snow = true;
      }
      let span = a !== b
        ? render(W.span, { from: timeText(a.h, 0), to: timeText((b.h + 1) % 24, 0) })
        : render(W.span_one, { time: timeText(a.h, 0) });
      if (a.d > today && a.h >= 7) span = render(W.span_tomorrow, { span });
      bits.push(mm >= 1 && !f.estimated ? render(W.mm, { span, mm: String(Math.round(mm)) }) : span);
    }
    parts.push(render(snow ? W.snow : W.rain, { spans: bits.join(W.then) }));
  } else {
    parts.push(W.dry);
  }
  let windy = hours[0]!;
  for (const x of hours) if (x.wind > windy.wind) windy = x;
  const gale = windy.wind >= 40;
  if (gale) parts.push(render(W.wind, { speed: speed(windy.wind), at: moment(windy, today) }));
  if (lo.temp <= 0) parts.push(render(W.frost_at, { at: moment(lo, today) }));
  if (options.sun) {
    const sun = sunLine(f, now);
    if (sun) parts.push(sun);
  }

  if (rain.length > 0 && ["rain", "showers", "storm", "snow", "hail"].indexOf(group) < 0) {
    comments = snow ? W.snow_later : W.rain_later;
  }
  const extra = lo.temp <= 0 ? W.frost : hi.temp >= 33 ? W.heat : hi.temp >= 28 ? W.warm : undefined;
  if (extra) comments = comments.concat(extra, extra);
  // one closing line: the dress code or the remark, turn and turn about
  const wetSoon = hours.slice(0, 12).some((x) => x.precip >= 0.2 || x.prob >= 60);
  parts.push(options.outfit && Math.random() < 0.5 ? outfitLine(hours, wetSoon, gale) : pick(`weather_${group}`, comments));

  return { group, def, now: shown(tNow), min: shown(lo.temp), max: shown(hi.temp), text: parts.join(" "), hours };
}

// --------------------------------------------------------------------------- pictures

const STOPS: [number, string][] = [
  [-5, "#C8E6FF"], [0, "#5AB4FF"], [8, "#28C8A0"], [14, "#96DC28"], [20, "#FFC800"], [26, "#FF7800"], [32, "#FF281E"],
];

function tempColor(t: number): string {
  let best = STOPS[0]!;
  for (const s of STOPS) if (Math.abs(s[0] - t) < Math.abs(best[0] - t)) best = s;
  return best[1];
}

/** The 24-hour chart, 3 LED columns per hour: hours on top, the curve, rain as bars, night in blue. */
export function chartXpm(hours: Hour[]): string {
  const img = new Bitmap(72, 16, "#000000");
  const list = hours.slice(0, 24);
  if (list.length === 0) return img.toXpm();
  const temps = list.map((x) => x.temp);
  let lo = Math.min(...temps);
  let hi = Math.max(...temps);
  const span = Math.max(hi - lo, 4);
  const mid = (hi + lo) / 2;
  lo = mid - span / 2;
  hi = mid + span / 2;
  const top = 6;
  const bottom = 15;

  list.forEach((x, i) => {
    if (!x.day) for (let c = 0; c < 3; c++) for (let y = 5; y < 16; y++) img.set(3 * i + c, y, "#08081A");
  });
  list.forEach((x, i) => {
    if (x.precip > 0.05 || x.prob >= 60) {
      const height = x.precip < 0.5 ? 1 : x.precip < 1.5 ? 2 : x.precip < 4 ? 3 : 4;
      let col = groupOf(x.code) === "snow" ? "#E6E6FF" : "#286EFF";
      if (x.precip <= 0.05) col = "#143278";
      for (let c = 0; c < 3; c++) for (let y = 16 - height; y < 16; y++) img.set(3 * i + c, y, col);
    }
  });
  const yOf = (t: number) => Math.round(bottom - ((t - lo) / (hi - lo)) * (bottom - top));
  for (let col = 0; col < 72; col++) {
    const f = (col - 1) / 3;
    const i0 = Math.max(0, Math.min(list.length - 1, Math.floor(f)));
    const i1 = Math.min(list.length - 1, i0 + 1);
    const k = Math.min(1, Math.max(0, f - Math.floor(f)));
    const t = temps[i0]! + (temps[i1]! - temps[i0]!) * k;
    img.set(col, yOf(t), tempColor(t));
  }
  list.forEach((x, i) => {
    if (x.h % 6 === 0) {
      const label = String(prefs.clock12 ? x.h % 12 || 12 : x.h);
      const w = digitsWidth(label);
      const x0 = Math.max(0, Math.min(72 - w, 3 * i + 1 - Math.floor(w / 2)));
      img.digits(label, x0, 0, "#6E6E7D");
      img.set(3 * i + 1, 5, "#3C3C46");
    }
  });
  return img.toXpm();
}

/** "12° 4°/15°": now in white, the low in blue, the high in orange. */
export function tempLineXpm(now: number | undefined, min: number, max: number): { data: string; width: number } {
  const parts: [string, string][] = [];
  if (now !== undefined) parts.push([`${now}°`, "#EBEBEB"], [" ", "#000000"]);
  parts.push([`${min}°`, "#46D2FF"], ["/", "#787882"], [`${max}°`, "#FF8C00"]);
  let width = 0;
  for (const [t] of parts) width += digitsWidth(t) + 1;
  width = Math.max(1, width - 1);
  const img = new Bitmap(width, 5);
  let x = 0;
  for (const [t, c] of parts) x = img.digits(t, x, 0, c);
  return { data: img.toXpm(), width };
}
