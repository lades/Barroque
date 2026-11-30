// The Moon, computed: no network needed. Good to a few hours, which is plenty for a 7-pixel moon
// and for knowing which night is the full one.

import { Bitmap } from "./xpm.ts";

const SYNODIC_MS = 29.530588853 * 86400000;
/** A new moon: 6 January 2000, 18:14 UTC. */
const NEW_MOON = Date.UTC(2000, 0, 6, 18, 14);

/** 0 = new moon, 0.25 = first quarter, 0.5 = full moon, 0.75 = last quarter. */
export function moonPhase(t: number): number {
  const p = ((t - NEW_MOON) % SYNODIC_MS) / SYNODIC_MS;
  return p < 0 ? p + 1 : p;
}

/** True if the Moon is full at some point during the local day of `d`. */
export function isFullMoon(d: Date): boolean {
  const start = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  const end = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime();
  return moonPhase(start) <= 0.5 && moonPhase(end) > 0.5;
}

/** A 7x7 moon. Seen from the southern hemisphere, the lit side is the other one. */
export function moonXpm(phase: number, southern: boolean, lit = "#8C8C6E", dark = "#1C1C26"): string {
  const size = 7;
  const r = 3.5;
  const img = new Bitmap(size, size);
  const k = Math.cos(2 * Math.PI * phase);
  const waxing = phase < 0.5;
  for (let y = 0; y < size; y++) {
    const dy = y + 0.5 - r;
    const half = Math.sqrt(Math.max(0, r * r - dy * dy));
    for (let x = 0; x < size; x++) {
      let dx = x + 0.5 - r;
      if (Math.abs(dx) > half) continue;
      if (southern) dx = -dx;
      const on = waxing ? dx > half * k : dx < -half * k;
      img.set(x, y, on ? lit : dark);
    }
  }
  return img.toXpm();
}
