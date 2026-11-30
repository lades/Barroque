// Scheduled reminders: days, even or odd weeks, time, nagging until a given time.

import type { Reminder } from "./settings.ts";
import { isoWeek, minutesOf } from "./texts.ts";

const DAY_INDEX: Record<string, number> = { sun: 0, mon: 1, tue: 2, wed: 3, thu: 4, fri: 5, sat: 6 };

export function dayMatches(r: Reminder, d: Date): boolean {
  const day = d.getDay();
  let ok: boolean;
  if (r.days === "all") ok = true;
  else if (r.days === "weekdays") ok = day >= 1 && day <= 5;
  else if (r.days === "weekend") ok = day === 0 || day === 6;
  else ok = DAY_INDEX[r.days] === day;
  if (!ok) return false;
  if (r.weeks === "every") return true;
  const even = isoWeek(d) % 2 === 0;
  return r.weeks === "even" ? even : !even;
}

/** Next occurrence (within 15 days), from the next minute on. */
export function nextOccurrence(r: Reminder, now: Date): Date | undefined {
  const at = minutesOf(r.time);
  if (!r.on || at < 0) return undefined;
  const nowMin = now.getHours() * 60 + now.getMinutes();
  for (let k = 0; k < 15; k++) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + k, Math.floor(at / 60), at % 60);
    if (k === 0 && at <= nowMin) continue;
    if (dayMatches(r, d)) return d;
  }
  return undefined;
}

/** The scheduled day before `day` (within 31 days): what a streak must not have skipped. */
export function previousDay(r: Reminder, day: Date): Date | undefined {
  for (let k = 1; k <= 31; k++) {
    const d = new Date(day.getFullYear(), day.getMonth(), day.getDate() - k);
    if (dayMatches(r, d)) return d;
  }
  return undefined;
}

/** When the nagging stops for an occurrence started at `start` (the next day if that time has passed). */
export function repeatEnd(r: Reminder, start: Date): number {
  const until = minutesOf(r.until);
  if (r.repeat <= 0 || until < 0) return 0;
  const end = new Date(start.getFullYear(), start.getMonth(), start.getDate(), Math.floor(until / 60), until % 60);
  if (end.getTime() <= start.getTime()) end.setDate(end.getDate() + 1);
  return end.getTime();
}

/** Quiet hours: between start and end, possibly across midnight. */
export function inQuietHours(enabled: boolean, start: string, end: string, d: Date): boolean {
  if (!enabled) return false;
  const a = minutesOf(start);
  const b = minutesOf(end);
  if (a < 0 || b < 0 || a === b) return false;
  const m = d.getHours() * 60 + d.getMinutes();
  return a < b ? m >= a && m < b : m >= a || m < b;
}
