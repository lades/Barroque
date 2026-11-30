// Layout on 72x16 pixels: every screen is a list of elements with stable ids, so that only what
// changes is sent again.

import type { Align, DeviceFont, DisplayElement, TextElement } from "@shared/device";
import { textWidth, type MeasuredFont } from "./font.ts";
import { L } from "./i18n.ts";
import { clean, clockFace, render, shortDate } from "./texts.ts";
import { Bitmap, digitsWidth } from "./xpm.ts";

export const TEXT_X = 18;
export const TEXT_W = 54;
const START_DELAY_MS = 1500;
const REPEAT_DELAY_MS = 1000;
const GOLD = "#F0C850FF";

export function text(
  id: string,
  value: string,
  font: DeviceFont,
  color: string,
  x: number,
  y: number,
  align: Align,
  rate: number,
  width = TEXT_W,
  z = 2,
): TextElement {
  return {
    id, type: "text", text: clean(value), font, color, x, y, align, width, z_index: z,
    scroll_rate: rate, scroll_start_delay: START_DELAY_MS, scroll_repeat_delay: REPEAT_DELAY_MS,
  };
}

/** An icon or a picture: animated when it is an .anim file. */
export function picture(id: string, path: string, x = 0, y = 0, z = 1, loop = true): DisplayElement {
  return path.endsWith(".anim")
    ? { id, type: "animation", path, x, y, z_index: z, loop }
    : { id, type: "image", path, x, y, z_index: z };
}

/** Time a scrolling text needs to go by once (ms); 0 if it fits. */
export function scrollMs(value: string, font: MeasuredFont, rate: number, box = TEXT_W): number {
  const w = textWidth(clean(value), font);
  if (w <= box) return 0;
  return START_DELAY_MS + ((w + box) / Math.max(60, rate)) * 60000;
}

export interface MessageLook {
  icon: string;
  title: string;
  text: string;
  accent: string;
  color: string;
}

/** Icon on the left, title on top, text below (or the text alone, in the middle). */
export function messageScreen(m: MessageLook, rate: number): DisplayElement[] {
  const els: DisplayElement[] = [];
  if (m.icon) els.push(picture("icon", m.icon));
  if (m.title) {
    els.push(text("title", m.title, "small", m.accent, TEXT_X, 0, "top_left", rate));
    els.push(text("text", m.text, "small", m.color, TEXT_X, 16, "bottom_left", rate));
  } else {
    els.push(text("text", m.text, "small", m.color, TEXT_X, 8, "mid_left", rate));
  }
  return els;
}

/** How long a message screen needs to be read (ms). */
export function messageMs(m: MessageLook, rate: number, seconds: number, cap = 180000): number {
  const need = Math.max(scrollMs(m.text, "small", rate), scrollMs(m.title, "small", rate));
  return Math.max(seconds * 1000, Math.min(need + 2000, cap));
}

/** Weather: icon, the line of temperatures on top, the scrolling text below. */
export function weatherScreen(icon: string, temps: { data: string; width: number }, value: string, color: string,
  rate: number): DisplayElement[] {
  return [
    picture("icon", icon),
    { id: "temps", type: "xpmbitmap", data: temps.data, x: TEXT_X + Math.max(0, Math.floor((TEXT_W - temps.width) / 2)), y: 1, z_index: 2 },
    text("text", value, "small", color, TEXT_X, 16, "bottom_left", rate),
  ];
}

export function fullScreen(path: string, loop = true): DisplayElement[] {
  return [picture("full", path, 0, 0, 1, loop)];
}

/** A transition played once over the picture: it starts opaque and ends fully transparent. */
export function transition(path: string): DisplayElement[] {
  return [picture("fx", path, 0, 0, 5, false)];
}

export function xpmScreen(data: string): DisplayElement[] {
  return [{ id: "page", type: "xpmbitmap", data, x: 0, y: 0, z_index: 1 }];
}

/** The museum label: icon of the category, title in gold, artist and remark. */
export function labelScreen(icon: string, title: string, sub: string, rate: number): DisplayElement[] {
  const els: DisplayElement[] = [];
  if (icon) els.push(picture("icon", icon));
  els.push(text("title", title, "small", GOLD, TEXT_X, 0, "top_left", rate));
  els.push(text("text", sub, "small", "#D2D2C8FF", TEXT_X, 16, "bottom_left", rate));
  return els;
}

export interface ClockWeather {
  icon: string;
  now: number;
  min: number;
  max: number;
}

/**
 * The clock. By day: the time in bold with the date under it, the weather icon and temperatures
 * on the right. Dimmed (quiet hours): time and date on one line, and the Moon if asked for.
 */
export function clockScreen(d: Date, weather: ClockWeather | undefined, dim: boolean, moon = ""): DisplayElement[] {
  const time = clockFace(d);
  const main = dim ? "#505050FF" : "#FFFFFFFF";
  const sub = dim ? "#303030FF" : "#A0A0A0FF";
  if (!weather || dim) {
    const tw = textWidth(time, "bold");
    const extra = moon ? 11 : 0;
    let date = shortDate(d);
    if (tw + 4 + textWidth(clean(date), "small") + extra > 72) date = shortDate(d, false);
    const dw = textWidth(clean(date), "small");
    const x0 = Math.max(0, Math.floor((72 - tw - 4 - dw - extra) / 2));
    const els: DisplayElement[] = [
      text("clock", time, "bold", main, x0, 8, "mid_left", 900, 40, 2),
      text("date", date, "small", sub, x0 + tw + 4, 8, "mid_left", 900, 72 - x0 - tw - 4 - extra, 2),
    ];
    if (moon) els.push({ id: "moon", type: "xpmbitmap", data: moon, x: Math.min(65, x0 + tw + 4 + dw + 4), y: 4, z_index: 2 });
    return els;
  }
  // left column: 41 px; the month goes if it does not fit ("Sat 22" instead of "Sat 22 Mar")
  const LEFT = 41;
  const full = shortDate(d);
  const date = textWidth(clean(full), "small") <= LEFT - 1 ? full : shortDate(d, false);
  const els: DisplayElement[] = [
    text("clock", time, "bold", main, 1 + Math.max(0, Math.floor((LEFT - 1 - textWidth(time, "bold")) / 2)), 0, "top_left", 900, LEFT - 1, 2),
    text("date", date, "small", sub, 1 + Math.max(0, Math.floor((LEFT - 1 - textWidth(clean(date), "small")) / 2)), 16, "bottom_left", 900, LEFT - 1, 2),
    picture("icon", weather.icon, LEFT, 0, 1),
  ];
  const RIGHT = LEFT + 16;
  const W = 72 - RIGHT;
  const temp = `${weather.now}°`;
  els.push(text("temp", temp, "small", "#FFFFFFFF", RIGHT + Math.max(0, Math.floor((W - textWidth(temp, "small")) / 2)),
    0, "top_left", 900, W, 2));
  // low/high in 3x5 digits; if there is no room, the high alone
  const both = digitsWidth(`${weather.min}/${weather.max}`);
  const w = both <= W ? both : Math.min(W, digitsWidth(`${weather.max}°`));
  const img = new Bitmap(w, 5);
  if (both <= W) {
    const x = img.digits(`${weather.min}`, 0, 0, "#46D2FF");
    const x2 = img.digits("/", x, 0, "#787882");
    img.digits(`${weather.max}`, x2, 0, "#FF8C00");
  } else {
    img.digits(`${weather.max}°`, 0, 0, "#FF8C00");
  }
  els.push({ id: "range", type: "xpmbitmap", data: img.toXpm(), x: RIGHT + Math.floor((W - w) / 2), y: 10, z_index: 2 });
  return els;
}

function backdrop(): DisplayElement {
  return { id: "ov_bg", type: "rectangle", x: 0, y: 0, width: 72, height: 16, fill: "solid", fill_colors: ["#000000FF"], border_width: 0, z_index: 90 };
}

/** The volume gauge, over whatever is on screen (never a sound). */
export function volumeOverlay(volume: number): DisplayElement[] {
  const w = Math.round((68 * volume) / 100);
  const label = volume === 0 ? L.ui.muted : render(L.ui.volume, { v: String(volume) });
  const els: DisplayElement[] = [
    backdrop(),
    text("ov_txt", label, "small", "#FFFFFFFF", 2, 0, "top_left", 900, 68, 91),
    { id: "ov_bar", type: "rectangle", x: 2, y: 10, width: 68, height: 4, fill: "solid", fill_colors: ["#202028FF"], border_width: 0, z_index: 91 },
  ];
  if (w > 0) {
    els.push({ id: "ov_fill", type: "rectangle", x: 2, y: 10, width: w, height: 4, fill: "solid", fill_colors: ["#46D2FFFF"], border_width: 0, z_index: 92 });
  }
  return els;
}

/** A one-line banner over the screen ("Done!", "Again = quit"). */
export function noticeOverlay(value: string, color = "#FFFFFFFF"): DisplayElement[] {
  return [
    backdrop(),
    text("ov_txt", value, "small", color, Math.max(1, Math.floor((72 - textWidth(clean(value), "small")) / 2)), 8, "mid_left",
      900, 70, 91),
  ];
}
