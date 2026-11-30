// The settings of the BUSY Bar Settings screen (appmeta/settings.json), read at start-up and
// again every few minutes: a change applies without restarting the app.

import { getAppSettings } from "@shared/device";
import manifest from "./appmeta/manifest.json";
import { DEFAULTS, SETTINGS_VERSION } from "./generated/settings_defaults.ts";

type Widen<T> = T extends boolean
  ? boolean
  : T extends number
    ? number
    : T extends string
      ? string
      : T extends object
        ? { -readonly [K in keyof T]: Widen<T[K]> }
        : T;

export type Config = Widen<typeof DEFAULTS>;
export type Reminder = Config["reminders"]["r1"];
export type Sensor = Config["ha"]["s1"];
export type DateSlot = Config["dates"]["d1"];

/** Stored values laid over the defaults, keeping the type of each default. */
function merge(def: unknown, value: unknown): unknown {
  // a place ({mode, name}): its coordinates exist only in "fixed" mode, so the default cannot list them
  if (def !== null && typeof def === "object" && Object.keys(def).length === 2 && "mode" in def && "name" in def) {
    const v = value as { mode?: unknown; name?: unknown } | null;
    return v !== null && typeof v === "object" && typeof v.mode === "string" && typeof v.name === "string" ? v : def;
  }
  if (def !== null && typeof def === "object") {
    const src = value !== null && typeof value === "object" ? (value as Record<string, unknown>) : {};
    const out: Record<string, unknown> = {};
    for (const key of Object.keys(def as Record<string, unknown>)) {
      out[key] = merge((def as Record<string, unknown>)[key], src[key]);
    }
    return out;
  }
  if (typeof def === "number") return typeof value === "number" && Number.isFinite(value) ? value : def;
  return typeof value === typeof def ? value : def;
}

/** Should the BUSY Bar return flat "a.b.c" keys, they are put back into a tree. */
function nest(values: Record<string, unknown>): Record<string, unknown> {
  const flat = Object.keys(values).some((k) => k.indexOf(".") > 0 || k.indexOf("/") > 0);
  if (!flat) return values;
  const out: Record<string, unknown> = {};
  for (const key of Object.keys(values)) {
    const parts = key.split(/[./]/);
    let node = out;
    for (let i = 0; i < parts.length - 1; i++) {
      const p = parts[i]!;
      if (node[p] === undefined || typeof node[p] !== "object") node[p] = {};
      node = node[p] as Record<string, unknown>;
    }
    node[parts[parts.length - 1]!] = values[key];
  }
  return out;
}

export function defaults(): Config {
  return merge(DEFAULTS, {}) as Config;
}

export interface Loaded {
  config: Config;
  /** Empty when all is well, otherwise why the defaults are being used. */
  warning: string;
}

export async function loadSettings(): Promise<Loaded> {
  try {
    const doc = await getAppSettings(manifest.id);
    if (doc.version !== SETTINGS_VERSION) {
      return { config: defaults(), warning: `settings v${doc.version}, expected v${SETTINGS_VERSION}` };
    }
    return { config: merge(DEFAULTS, nest(doc.values ?? {})) as Config, warning: "" };
  } catch (err) {
    return { config: defaults(), warning: err instanceof Error ? err.message : String(err) };
  }
}

/** A fingerprint of the settings, to know whether they changed. */
export function fingerprint(c: Config): string {
  return JSON.stringify(c);
}

/** The numbered slots of a group (r1, r2...), in order. */
function slots<T>(group: object, letter: string): T[] {
  const out: T[] = [];
  for (let i = 1; ; i++) {
    const v = (group as Record<string, T | undefined>)[`${letter}${i}`];
    if (v === undefined) return out;
    out.push(v);
  }
}

export function reminders(c: Config): Reminder[] {
  return slots<Reminder>(c.reminders, "r");
}

export function sensors(c: Config): Sensor[] {
  return slots<Sensor>(c.ha, "s");
}

export function dateSlots(c: Config): DateSlot[] {
  return slots<DateSlot>(c.dates, "d");
}

/** The place for the weather: "auto" (placed by the bar's address), or fixed coordinates. */
export interface Place {
  auto: boolean;
  name: string;
  lat: number;
  lon: number;
}

export function placeOf(c: Config): Place {
  const g = c.weather.place as { mode: string; name: string; lat?: unknown; lon?: unknown };
  const lat = typeof g.lat === "number" ? g.lat : NaN;
  const lon = typeof g.lon === "number" ? g.lon : NaN;
  const fixed = g.mode === "fixed" && Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 90 && Math.abs(lon) <= 180;
  return { auto: !fixed, name: fixed ? g.name : "", lat, lon };
}

/** The first names of the household, as typed: "Kim, Sam; Robin". */
export function householdNames(c: Config): string[] {
  return c.household.names.split(/[,;]/).map((n) => n.trim()).filter((n) => n !== "").slice(0, 12);
}
