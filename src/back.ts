// The back display: 160x80 in grey, facing the person at the desk. The front faces the room and
// scrolls; the back has the room to say everything at once: the full museum label, the whole
// message, what is coming up, and what the buttons do. The firmware's status bar takes the
// right-hand 12 pixels.

import type { DisplayElement, TextElement } from "@shared/device";
import { lineHeight, textWidth, wrap, type MeasuredFont } from "./font.ts";
import { clean } from "./texts.ts";

const WIDTH = 146;
const LEFT = 1;
const BOTTOM = 80;
const KEYS_FONT: MeasuredFont = "small";
export const BRIGHT = "#FFFFFFFF";
export const DIM = "#9A9A9AFF";

export interface Block {
  text: string;
  font: MeasuredFont;
  color?: string;
  /** Lines at most (1 by default). */
  max?: number;
  /** Pixels left empty above the block. */
  gap?: number;
}

function line(id: string, value: string, font: MeasuredFont, color: string, y: number): TextElement {
  return {
    id, type: "text", text: value, font, color, x: LEFT, y, align: "top_left", width: WIDTH, z_index: 2, display: "back",
  };
}

/** The keys at the bottom: as many as fit, in order of importance. (The tiny font has too few letters.) */
function keysLine(keys: string[]): string {
  let out = "";
  for (const k of keys) {
    const next = out ? `${out}  ${clean(k)}` : clean(k);
    if (textWidth(next, KEYS_FONT) > WIDTH) break;
    out = next;
  }
  return out;
}

/** Blocks laid out from the top, wrapped; whatever does not fit above the keys is cut short. */
export function backScreen(blocks: Block[], keys: string[] = []): DisplayElement[] {
  const els: DisplayElement[] = [];
  const legend = keysLine(keys);
  const limit = legend ? BOTTOM - lineHeight(KEYS_FONT) - 1 : BOTTOM;
  let y = 0;
  let n = 0;
  for (const b of blocks) {
    const text = clean(b.text).replace(/\s{2,}/g, " ").trim();
    if (!text) continue;
    y += b.gap ?? 0;
    const h = lineHeight(b.font);
    const room = Math.floor((limit - y) / h);
    if (room <= 0) break;
    const lines = wrap(text, b.font, WIDTH, Math.min(room, b.max ?? 1));
    for (const l of lines) {
      els.push(line(`b_${n++}`, l, b.font, b.color ?? BRIGHT, y));
      y += h;
    }
  }
  if (legend) els.push(line("b_keys", legend, KEYS_FONT, DIM, BOTTOM - lineHeight(KEYS_FONT)));
  return els;
}
