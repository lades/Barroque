// The words on screen, in the language chosen in the settings. Every language is shipped as one
// JSON text (src/generated/lang_*.ts), squeezed with a dictionary the languages share
// (tools/squeeze.mjs); only the one in use is opened and turned into objects. The objects below
// are filled in place: modules import them once and always see the current language.

import { EVENT_ICONS, LOOKS, TRANSLIT_COMMON, WEATHER_ICONS, WORKS } from "./generated/data.ts";
import { FIRST, PACKS, TOKEN, WORDS } from "./generated/languages.ts";
import type { ArtDef, EventBank, Habits, LocaleData, MessageDef, Pack, WeatherGroup } from "./model.ts";

export const L = {} as LocaleData;
/** How characters the display cannot draw are written instead. */
export const TRANSLIT: Record<string, string> = {};
export const MESSAGES: Record<string, MessageDef> = {};
export const WEATHER: Record<string, WeatherGroup> = {};
export const EVENTS: Record<string, EventBank> = {};
export const ARTS: ArtDef[] = [];
/** Where the weather is taken when the bar cannot be placed. */
export const FALLBACK_PLACE = { name: "", lat: 0, lon: 0 };
/** The habits of the language, until the place of the bar says otherwise. */
export const HABITS: Habits = { clock: "24", units: "c_kmh", date_order: "dmy" };

let current = "";

function refill<T extends object>(target: T, source: T): void {
  for (const key of Object.keys(target)) delete (target as Record<string, unknown>)[key];
  Object.assign(target, source);
}

/**
 * Opens a squeezed pack (tools/build.mjs, tools/squeeze.mjs): lines "path<TAB>JSON", one piece at
 * a time so that no long text is ever held twice. Each pass of the native replace() opens one
 * level of words within words.
 */
function unpack(pack: string): Pack {
  const words = WORDS.split("\n");
  const word = (t: string): string => words[t.charCodeAt(0) - FIRST] ?? "";
  const root: Record<string, unknown> = {};
  let at = 0;
  while (at < pack.length) {
    let end = pack.indexOf("\n", at);
    if (end < 0) end = pack.length;
    let line = pack.slice(at, end);
    at = end + 1;
    for (let i = 0; i < 16 && line.search(TOKEN) >= 0; i++) line = line.replace(TOKEN, word);
    const tab = line.indexOf("\t");
    const append = line.charAt(tab - 1) === "+";
    const keys = line.slice(0, append ? tab - 1 : tab).split(".");
    let node = root;
    for (let k = 0; k < keys.length - 1; k++) {
      const key = keys[k]!;
      if (node[key] === undefined) node[key] = {};
      node = node[key] as Record<string, unknown>;
    }
    const last = keys[keys.length - 1]!;
    const value: unknown = JSON.parse(line.slice(tab + 1));
    if (append) {
      if (node[last] === undefined) node[last] = [];
      const list = node[last] as unknown[];
      for (const item of value as unknown[]) list.push(item);
    } else {
      node[last] = value;
    }
  }
  return root as unknown as Pack;
}

/** The language in use. */
export function language(): string {
  return current;
}

/** Switches the screens to another language; false if it already was (or there is no such language). */
export function setLanguage(code: string): boolean {
  const wanted = PACKS[code] !== undefined ? code : "en";
  if (wanted === current) return false;
  // the words of the previous language go first, so that two languages never sit in memory at once
  for (const target of [L, TRANSLIT, MESSAGES, WEATHER, EVENTS] as object[]) refill(target, {});
  ARTS.length = 0;
  const p = unpack(PACKS[wanted]!);
  refill(L, p.locale);
  refill(TRANSLIT, { ...TRANSLIT_COMMON, ...p.translit });
  const messages: Record<string, MessageDef> = {};
  for (const key of Object.keys(LOOKS)) messages[key] = { ...LOOKS[key]!, ...p.messages[key]! };
  refill(MESSAGES, messages);
  const weather: Record<string, WeatherGroup> = {};
  for (const group of Object.keys(WEATHER_ICONS)) weather[group] = { icon: WEATHER_ICONS[group]!, ...p.weather[group]! };
  refill(WEATHER, weather);
  const events: Record<string, EventBank> = {};
  for (const kind of Object.keys(EVENT_ICONS)) events[kind] = { icon: EVENT_ICONS[kind]!, ...p.events[kind]! };
  refill(EVENTS, events);
  ARTS.length = 0;
  for (const w of WORKS) ARTS.push({ ...w, ...p.works[w.key]! });
  refill(FALLBACK_PLACE, p.place);
  refill(HABITS, p.habits);
  current = wanted;
  return true;
}

// No language is loaded until main.ts knows the settings: loading English first, only to swap it
// for another a second later, would cost memory for nothing.
