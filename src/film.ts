// Plays the works of room 8. The BUSY Bar plays animations from the installed package only, so a
// work that came from the network is drawn by the app, frame by frame: small files of about a
// second each, read one ahead of the one on screen, every frame a few XPM2 tiles.

import { storageRead, type DisplayElement } from "@shared/device";
import type { Film } from "./model.ts";

type Row = (number | string)[];

/** Further behind than this (ms), the film goes on from now instead of hurrying after the clock. */
const LATE_MS = 250;

export class Player {
  private run = 0;
  private timer: ReturnType<typeof setTimeout> | undefined;

  stop(): void {
    this.run++;
    if (this.timer !== undefined) clearTimeout(this.timer);
    this.timer = undefined;
  }

  /** Plays one shot; `onEnd` gets the error if a file is missing or spoilt. Neither is called after stop(). */
  play(film: Film, shot: number, onFrame: (tiles: DisplayElement[]) => void, onEnd: (err?: unknown) => void): void {
    this.stop();
    const run = this.run;
    this.roll(run, film, shot, onFrame).then(
      () => {
        if (run === this.run) onEnd();
      },
      (err: unknown) => {
        if (run === this.run) onEnd(err ?? new Error("film"));
      },
    );
  }

  private sleep(ms: number): Promise<void> {
    return new Promise((resolve) => {
      this.timer = setTimeout(() => {
        this.timer = undefined;
        resolve();
      }, Math.max(10, ms));
    });
  }

  private async roll(run: number, film: Film, shot: number, onFrame: (tiles: DisplayElement[]) => void): Promise<void> {
    const [, first, count] = film.shots[shot]!;
    const tiles: DisplayElement[] = [];
    let ahead: Promise<Row[]> | undefined = readRows(film, first);
    let due = 0;
    for (let k = 0; k < count; k++) {
      const rows: Row[] = await ahead!;
      if (run !== this.run) return;
      ahead = k + 1 < count ? readRows(film, first + k + 1) : undefined;
      // its failure is met above, at the next turn; until then nobody listens, and that is no fault
      ahead?.catch(() => undefined);
      for (const row of rows) {
        film.tiles.forEach((t, i) => {
          const data = row[i + 1];
          if (typeof data === "string") tiles[i] = { id: `f${i}`, type: "xpmbitmap", data, x: t[0], y: t[1], z_index: 1 };
        });
        onFrame(tiles.slice());
        const now = Date.now();
        if (due < now - LATE_MS) due = now;
        due += Number(row[0]);
        await this.sleep(due - now);
        if (run !== this.run) return;
      }
    }
  }
}

async function readRows(film: Film, n: number): Promise<Row[]> {
  const rows = JSON.parse(await storageRead(`${film.dir}/${n}.json`)) as Row[];
  const good = Array.isArray(rows) && rows.length > 0 && rows.every((r) =>
    Array.isArray(r) && r.length === film.tiles.length + 1 && typeof r[0] === "number" && r[0] > 0 && r[0] <= 60000);
  if (!good) throw new Error(`${film.dir}/${n}.json: not frames`);
  return rows;
}
