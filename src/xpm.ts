// Small pictures computed on the device (weather chart, temperatures, moon), sent as XPM2 text.

/** 3x5 digits (plus degree, minus, slash). */
const DIGITS: Record<string, string[]> = {
  "0": ["###", "#.#", "#.#", "#.#", "###"],
  "1": [".#.", "##.", ".#.", ".#.", "###"],
  "2": ["###", "..#", "###", "#..", "###"],
  "3": ["###", "..#", ".##", "..#", "###"],
  "4": ["#.#", "#.#", "###", "..#", "..#"],
  "5": ["###", "#..", "###", "..#", "###"],
  "6": ["###", "#..", "###", "#.#", "###"],
  "7": ["###", "..#", ".#.", ".#.", ".#."],
  "8": ["###", "#.#", "###", "#.#", "###"],
  "9": ["###", "#.#", "###", "..#", "###"],
  "-": ["...", "...", "###", "...", "..."],
  "°": ["##", "##", "..", "..", ".."],
  "/": ["..#", "..#", ".#.", "#..", "#.."],
  " ": [".", ".", ".", ".", "."],
};

const SYMBOLS = "abcdefghijklmnopqrstuvwxyzABCDEF";

/** A picture in #RRGGBB colours ("" = transparent), 31 colours at most. */
export class Bitmap {
  readonly px: string[];
  readonly width: number;
  readonly height: number;

  constructor(width: number, height: number, bg = "") {
    this.width = width;
    this.height = height;
    this.px = new Array<string>(width * height).fill(bg);
  }

  set(x: number, y: number, color: string): void {
    x = Math.round(x);
    y = Math.round(y);
    if (x >= 0 && y >= 0 && x < this.width && y < this.height) this.px[y * this.width + x] = color;
  }

  /** Writes a text in 3x5 digits; returns the x position after it. */
  digits(text: string, x: number, y: number, color: string): number {
    for (const ch of text) {
      const glyph = DIGITS[ch] ?? DIGITS[" "]!;
      for (let j = 0; j < glyph.length; j++) {
        const row = glyph[j]!;
        for (let i = 0; i < row.length; i++) if (row[i] === "#") this.set(x + i, y + j, color);
      }
      x += glyph[0]!.length + 1;
    }
    return x;
  }

  toXpm(): string {
    const symbols = new Map<string, string>();
    const rows: string[] = [];
    for (let y = 0; y < this.height; y++) {
      let row = "";
      for (let x = 0; x < this.width; x++) {
        const c = this.px[y * this.width + x]!;
        let sym = symbols.get(c);
        if (sym === undefined) {
          sym = c === "" ? "." : SYMBOLS[symbols.size] ?? ".";
          symbols.set(c, sym);
        }
        row += sym;
      }
      rows.push(row);
    }
    const lines = ["! XPM2", `${this.width} ${this.height} ${symbols.size} 1`];
    symbols.forEach((sym, color) => lines.push(`${sym} c ${color === "" ? "None" : color}`));
    return lines.concat(rows).join("\n");
  }
}

export function digitsWidth(text: string): number {
  let w = 0;
  for (const ch of text) w += (DIGITS[ch] ?? DIGITS[" "]!)[0]!.length + 1;
  return Math.max(0, w - 1);
}
