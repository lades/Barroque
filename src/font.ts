// Text widths: whether a text scrolls, how long it needs to be read, where to break it into lines.

import { BOLD, FIRST, LINE_HEIGHT, NORMAL, SMALL, TINY } from "./generated/font.ts";

export type MeasuredFont = "small" | "bold" | "normal" | "tiny";

const TABLES: Record<MeasuredFont, number[]> = { small: SMALL, bold: BOLD, normal: NORMAL, tiny: TINY };
const FALLBACK: Record<MeasuredFont, number> = { small: 4, bold: 6, normal: 6, tiny: 4 };

export function textWidth(text: string, font: MeasuredFont): number {
  const table = TABLES[font];
  let w = 0;
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i) - FIRST;
    const a = c >= 0 && c < table.length ? table[c]! : 0;
    w += a > 0 ? a : FALLBACK[font];
  }
  return w;
}

export function lineHeight(font: MeasuredFont): number {
  return LINE_HEIGHT[font];
}

/**
 * A text broken into lines of at most `width` pixels, `max` lines at most; what does not fit
 * ends the last line with "...". A word longer than a line is cut.
 */
export function wrap(text: string, font: MeasuredFont, width: number, max: number): string[] {
  const words = text.split(/\s+/).filter((w) => w !== "");
  const lines: string[] = [];
  let line = "";
  let i = 0;
  for (; i < words.length; i++) {
    let word = words[i]!;
    while (textWidth(word, font) > width) {
      // cut a word that cannot fit on any line
      let k = word.length - 1;
      while (k > 1 && textWidth(word.slice(0, k), font) > width) k--;
      if (line) {
        lines.push(line);
        line = "";
      }
      lines.push(word.slice(0, k));
      word = word.slice(k);
      if (lines.length >= max) break;
    }
    if (lines.length >= max) break;
    const next = line ? `${line} ${word}` : word;
    if (textWidth(next, font) <= width) {
      line = next;
      continue;
    }
    lines.push(line);
    line = word;
    if (lines.length >= max) break;
  }
  if (line && lines.length < max) {
    lines.push(line);
    line = "";
  }
  const cut = i < words.length || line !== "";
  if (cut && lines.length > 0) {
    let last = lines[lines.length - 1]!;
    while (last.length > 0 && textWidth(`${last}...`, font) > width) last = last.slice(0, -1).trimEnd();
    lines[lines.length - 1] = `${last.replace(/[\s,;:.-]+$/, "")}...`;
  }
  return lines;
}

/** True for the Latin letters with accents that the font files say they have. */
export function hasAccented(code: number): boolean {
  const c = code - FIRST;
  return code >= 160 && c < SMALL.length && SMALL[c]! > 0;
}
