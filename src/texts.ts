// Small text tools: {placeholders}, picking a variant without repeating it, dates and times
// in the language of the package.

import { hasAccented } from "./font.ts";
import { L, TRANSLIT } from "./i18n.ts";

export type Params = Record<string, string | undefined>;

const PLACEHOLDER = /\{([a-z_0-9]+)\}/g;

/** Display habits, set from the settings (General). */
export const prefs = { clock12: false, mdy: false, accents: false };

/** Replaces {name} by its value; an unknown name disappears. */
export function render(template: string, params: Params): string {
  return template
    .replace(PLACEHOLDER, (_m, key: string) => params[key] ?? "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

/** The variants whose placeholders all have a value (or all of them, when none qualifies). */
export function usable(variants: string[], params: Params): string[] {
  const ok = variants.filter((v) => {
    PLACEHOLDER.lastIndex = 0;
    let m: RegExpExecArray | null;
    while ((m = PLACEHOLDER.exec(v)) !== null) {
      const value = params[m[1]!];
      if (value === undefined || value === "") return false;
    }
    return true;
  });
  PLACEHOLDER.lastIndex = 0;
  return ok.length > 0 ? ok : variants;
}

const lastChoice = new Map<string, string>();

/** A random variant, never the same twice in a row. */
export function pick(key: string, variants: string[]): string {
  const list = variants.filter((v) => v.trim() !== "");
  if (list.length === 0) return "";
  const previous = lastChoice.get(key);
  const fresh = list.length > 1 ? list.filter((v) => v !== previous) : list;
  const v = fresh[Math.floor(Math.random() * fresh.length)]!;
  lastChoice.set(key, v);
  return v;
}

/** Fisher-Yates shuffle, in place. */
export function shuffle<T>(items: T[]): T[] {
  for (let i = items.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    const t = items[i]!;
    items[i] = items[j]!;
    items[j] = t;
  }
  return items;
}

const bags = new Map<string, number[]>();

/** Forgets the bags and the last choices: after a change of language. */
export function forgetChoices(): void {
  bags.clear();
  lastChoice.clear();
}

/** Draws from a shuffled bag: every item comes up once before any comes back. */
export function fromBag(key: string, items: string[]): string {
  if (items.length === 0) return "";
  let bag = bags.get(key);
  if (!bag || bag.length === 0) {
    bag = shuffle(items.map((_x, i) => i));
    bags.set(key, bag);
  }
  return items[bag.pop()!] ?? items[0]!;
}

/** Accented letters missing from the table: Unicode decomposition, if the runtime knows it. */
function strip(ch: string): string {
  try {
    const d = ch.normalize("NFD");
    let out = "";
    for (let i = 0; i < d.length; i++) {
      const c = d.charCodeAt(i);
      if (c >= 32 && c < 127) out += d[i];
    }
    return out;
  } catch {
    return "";
  }
}

function isUpper(ch: string | undefined): boolean {
  return ch !== undefined && ch.toLowerCase() !== ch && ch.toUpperCase() === ch;
}

/** "Ü" becomes "Ue" in "Über" but "UE" in "MÜLL": a replacement of several letters follows its neighbours. */
function inCase(replacement: string, before: string | undefined, after: string | undefined): string {
  if (replacement.length < 2) return replacement;
  return isUpper(after) || (after === undefined && isUpper(before)) ? replacement.toUpperCase() : replacement;
}

/**
 * A text ready for the display. Today the BUSY Bar draws ASCII and the degree sign; accented
 * letters come out as squares, so they are transliterated unless the "accents" setting is on.
 */
export function clean(text: string): string {
  let out = "";
  for (let i = 0; i < text.length; i++) {
    const ch = text[i]!;
    const code = text.charCodeAt(i);
    if ((code >= 32 && code < 127) || code === 176) out += ch;
    else if (prefs.accents && hasAccented(code)) out += ch;
    else if (TRANSLIT[ch] !== undefined) out += inCase(TRANSLIT[ch]!, text[i - 1], text[i + 1]);
    else if (code === 9 || code === 10) out += " ";
    else if (code > 127) out += strip(ch);
  }
  return out;
}

export function pad2(n: number): string {
  return n < 10 ? `0${n}` : String(n);
}

/** Local date as YYYY-MM-DD. */
export function dayKey(d: Date): string {
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
}

/** Local midnight of the day of `d`. */
export function midnight(d: Date): Date {
  return new Date(d.getFullYear(), d.getMonth(), d.getDate());
}

export function daysBetween(a: Date, b: Date): number {
  return Math.round((midnight(b).getTime() - midnight(a).getTime()) / 86400000);
}

/** Days since 1970 of the local day of `d`: a number that goes up by one every midnight. */
export function dayNumber(d: Date): number {
  return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
}

/** "19:30", "7:30pm", "19h30"... as the locale and the clock setting want it. */
export function timeText(h: number, m: number): string {
  const f = L.format;
  if (prefs.clock12) {
    const h12 = h % 12 === 0 ? 12 : h % 12;
    return render(m === 0 ? f.time12_hour : f.time12, { h: String(h12), hh: pad2(h12), mm: pad2(m), ap: h < 12 ? f.am : f.pm });
  }
  return render(m === 0 ? f.time24_hour : f.time24, { h: String(h), hh: pad2(h), mm: pad2(m) });
}

export function timeOf(d: Date): string {
  return timeText(d.getHours(), d.getMinutes());
}

/** The big digits of the clock: "07:15", or "7:15" on a 12-hour clock. */
export function clockFace(d: Date): string {
  if (!prefs.clock12) return `${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
  const h = d.getHours() % 12;
  return `${h === 0 ? 12 : h}:${pad2(d.getMinutes())}`;
}

/** "Sat 22 Mar", or "Sat Mar 22". */
export function shortDate(d: Date, withMonth = true): string {
  const f = L.format;
  return render(prefs.mdy ? f.date_mdy : f.date, {
    wd: f.days_short[d.getDay()],
    d: String(d.getDate()),
    mon: withMonth ? f.months_short[d.getMonth()] : "",
  });
}

/** "today", "tomorrow", "on Thursday", "on Thursday 12 November". */
export function dayPhrase(d: Date, now: Date = new Date()): string {
  const f = L.format;
  const delta = daysBetween(now, d);
  if (delta === 0) return f.today;
  if (delta === 1) return f.tomorrow;
  const weekday = f.days[d.getDay()];
  if (delta > 1 && delta < 7) return render(f.on_weekday, { weekday });
  return render(prefs.mdy ? f.on_date_mdy : f.on_date, { weekday, d: String(d.getDate()), month: f.months[d.getMonth()] });
}

/** "2026-11-12", "2026-11-12 18:00:00", "2026-11-12T18:00:00+01:00" -> local Date. */
export function parseIsoDate(value: string): Date | undefined {
  const m = /^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?/.exec(value);
  if (!m) return undefined;
  return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]), Number(m[4] ?? 0), Number(m[5] ?? 0));
}

/** ISO 8601 week number. */
export function isoWeek(d: Date): number {
  const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = t.getUTCDay() || 7;
  t.setUTCDate(t.getUTCDate() + 4 - day);
  const yearStart = Date.UTC(t.getUTCFullYear(), 0, 1);
  return Math.ceil(((t.getTime() - yearStart) / 86400000 + 1) / 7);
}

/** "HH:MM" or "HH:MM:SS" -> minutes since midnight (or -1). */
export function minutesOf(value: string): number {
  const m = /^(\d{1,2}):(\d{2})/.exec(value);
  if (!m) return -1;
  const h = Number(m[1]);
  const min = Number(m[2]);
  return h < 24 && min < 60 ? h * 60 + min : -1;
}

export function capitalize(s: string): string {
  return s.length > 0 ? s[0]!.toUpperCase() + s.slice(1) : s;
}
