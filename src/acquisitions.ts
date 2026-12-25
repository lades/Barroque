// Room 8, the new acquisitions: works that arrive from the museum's web site (ROOM8_URL, made by
// studio/barroque_studio/site.py) without a new version of the app.
//
// When the app starts and then once a night, the bar reads the list of the works that hang. It
// takes down those that are gone, and fetches what it lacks, one small file at a time, into the
// app's own folder. A work's card is written last, so a work half fetched is never shown, and the
// next visit goes on from there. Only pictures and words come this way, never code, and
// everything is checked before it is used or put into a path.

import { fetchText, storageFree, storageList, storageMkdir, storageRead, storageRemove, storageWrite } from "@shared/device";
import { ROOM8_URL, WORKS } from "./generated/data.ts";
import { L, language } from "./i18n.ts";
import type { ArtDef, Film, WorkWords } from "./model.ts";

/** The works hanging in room 8, their words in the language of the screens. */
export const ROOM8: ArtDef[] = [];

const ROOT = "/ext/data/room8";
const CARD = "work.json";
/** Limits, whatever the site says. */
const MAX_WORKS = 24;
const MAX_FILES = 130;
const MAX_FILE = 32768;
const MAX_CARD = 12000;
/** Room left free on the bar for everything else. */
const KEEP_FREE = 20_000_000;
const MINUTE = 60000;
/** An https answer takes the bar's processor over a second: some rest between two files. */
const REST_MS = 1500;
const REST_FILM_MS = 8000;

interface Card {
  kind: string;
  film: Film;
  files: number[];
  words: Record<string, WorkWords>;
}

export interface Host {
  /** Room 8 is open, and the app is running. */
  open(): boolean;
  /** A film is on screen: the network waits longer between two files. */
  filming(): boolean;
  /** A work has just been hung. */
  hung(art: ArtDef): void;
  log(msg: string): void;
  report(msg: string): void;
}

const isInt = (v: unknown, min: number, max: number): v is number =>
  typeof v === "number" && v >= min && v <= max && Math.floor(v) === v;
const isText = (v: unknown, max: number): v is string => typeof v === "string" && v !== "" && v.length <= max;

function readWords(v: unknown): WorkWords | undefined {
  const w = v as Partial<WorkWords> | null;
  if (w === null || typeof w !== "object" || !isText(w.title, 100) || !isText(w.by, 120)) return undefined;
  const jokes = Array.isArray(w.jokes) ? w.jokes.filter((j) => isText(j, 240)).slice(0, 4) : [];
  return { title: w.title, by: w.by, jokes };
}

/** A card as the site wrote it, or an error: nothing in it is taken on trust. */
function readCard(text: string, name: string): Card {
  const c = JSON.parse(text) as Record<string, unknown>;
  const bad = (what: string) => new Error(`${name}: ${what}`);
  if (c === null || typeof c !== "object" || c["v"] !== 1) throw bad("not a card this version can read");
  const files = c["files"] as number[];
  if (!Array.isArray(files) || files.length === 0 || files.length > MAX_FILES || !files.every((n) => isInt(n, 2, MAX_FILE))) throw bad("files");
  const tiles = c["tiles"] as Film["tiles"];
  if (!Array.isArray(tiles) || tiles.length === 0 || tiles.length > 8 || !tiles.every((t) =>
    Array.isArray(t) && t.length === 4 && isInt(t[0], 0, 71) && isInt(t[1], 0, 15) && isInt(t[2], 1, 72 - t[0]) && isInt(t[3], 1, 16 - t[1]))) throw bad("tiles");
  const shots = c["shots"] as Film["shots"];
  if (!Array.isArray(shots) || shots.length === 0 || shots.length > 16 || !shots.every((s) =>
    Array.isArray(s) && s.length === 3 && isInt(s[0], 1000, 120000) && isInt(s[1], 0, files.length - 1) && isInt(s[2], 1, files.length - s[1]))) throw bad("shots");
  const kind = c["kind"];
  if (typeof kind !== "string" || L.ui.cats[kind] === undefined) throw bad("kind");
  const words: Record<string, WorkWords> = {};
  const all = (c["words"] ?? {}) as Record<string, unknown>;
  for (const code of [language(), "en"]) {
    const w = readWords(all[code]);
    if (w) words[code] = w;
  }
  if (Object.keys(words).length === 0) throw bad("words");
  return { kind, files, words, film: { dir: `${ROOT}/${name}`, tiles, shots } };
}

function artOf(name: string, card: Card): ArtDef {
  const cat = WORKS.find((w) => w.kind === card.kind)?.cat ?? "";
  const words = card.words[language()] ?? card.words["en"]!;
  return { key: `room8/${name}`, room: 8, kind: card.kind, cat, path: "", shots: card.film.shots.map((s) => s[0]), film: card.film, ...words };
}

export class Acquisitions {
  private readonly host: Host;
  private busy = false;
  private stopped = false;
  /** This firmware does not let an app keep files (before 1.4.1): room 8 stays empty. */
  private barred = false;
  private failures = 0;
  private readonly spoiltOnce: string[] = [];
  /** When to visit the site next: soon after the start, then at night. */
  private next = Date.now() + MINUTE + Math.random() * 2 * MINUTE;
  private timer: ReturnType<typeof setTimeout> | undefined;

  constructor(host: Host) {
    this.host = host;
  }

  stop(): void {
    this.stopped = true;
    if (this.timer !== undefined) clearTimeout(this.timer);
    this.timer = undefined;
  }

  /** Hangs what is already on the bar, in the language of the screens. */
  async load(): Promise<void> {
    if (this.barred) return;
    try {
      await storageMkdir(ROOT);
      const found: ArtDef[] = [];
      for (const d of await storageList(ROOT)) {
        if (!d.dir || !/^[a-z0-9_]{1,32}-[0-9a-f]{8}$/.test(d.name) || found.length >= MAX_WORKS) continue;
        try {
          found.push(artOf(d.name, readCard(await storageRead(`${ROOT}/${d.name}/${CARD}`), d.name)));
        } catch {
          // half fetched, or spoilt: the next visit sees to it
        }
        if (this.stopped) return;
      }
      ROOM8.length = 0;
      for (const a of found) ROOM8.push(a);
      if (found.length > 0) this.host.log(`room 8: ${found.length} works on the bar`);
    } catch (err) {
      ROOM8.length = 0;
      const msg = err instanceof Error ? err.message : String(err);
      this.barred = /HTTP 40[345]/.test(msg);
      if (this.barred) this.host.log("room 8 stays empty: this firmware keeps no files for apps (1.4.1 does)");
      else this.host.report(`room 8: ${msg}`);
    }
  }

  /**
   * A work that cannot be played comes off the wall and off the bar, to be fetched afresh: soon the
   * first time, at night after that (the fault may be on the site).
   */
  spoilt(key: string): void {
    const i = ROOM8.findIndex((a) => a.key === key);
    if (i < 0) return;
    ROOM8.splice(i, 1);
    storageRemove(`/ext/data/${key}`).catch((err: unknown) => this.host.log(`room 8: ${String(err)}`));
    if (this.spoiltOnce.indexOf(key) >= 0) return;
    this.spoiltOnce.push(key);
    this.next = Math.min(this.next, Date.now() + 5 * MINUTE);
  }

  /** Room 8 has just been opened in the settings. */
  soon(): void {
    this.next = Math.min(this.next, Date.now());
  }

  /** Called every minute: visits the site when it is time. */
  tick(now: number): void {
    if (this.busy || this.stopped || this.barred || now < this.next || !this.host.open()) return;
    this.busy = true;
    this.visit().then(
      () => {
        this.failures = 0;
        this.next = tonight(now);
      },
      (err: unknown) => {
        this.failures++;
        this.next = Date.now() + Math.min(12, Math.pow(2, this.failures - 1)) * 60 * MINUTE + Math.random() * 10 * MINUTE;
        this.host.log(`room 8: ${err instanceof Error ? err.message : String(err)}; again later`);
      },
    ).then(() => {
      this.busy = false;
    });
  }

  private rest(): Promise<void> {
    return new Promise((resolve) => {
      this.timer = setTimeout(() => {
        this.timer = undefined;
        resolve();
      }, this.host.filming() ? REST_FILM_MS : REST_MS);
    });
  }

  /** Between two files: is there still a reason to go on? */
  private goOn(): void {
    if (this.stopped || !this.host.open()) throw new Error("the room was closed");
  }

  private async visit(): Promise<void> {
    const index = JSON.parse(await fetchText(`${ROOM8_URL}index.json`, 8000)) as { v?: unknown; works?: unknown };
    this.goOn();
    if (index === null || typeof index !== "object" || index.v !== 1 || !Array.isArray(index.works)) throw new Error("the list is not one this version can read");
    const wanted: string[] = [];
    for (const w of index.works as { id?: unknown; rev?: unknown }[]) {
      if (w && typeof w.id === "string" && typeof w.rev === "string" && /^[a-z0-9_]{1,32}$/.test(w.id) && /^[0-9a-f]{8}$/.test(w.rev) &&
        wanted.length < MAX_WORKS) wanted.push(`${w.id}-${w.rev}`);
    }
    // what the museum took down comes down here too, first
    for (const d of await storageList(ROOT)) {
      if (wanted.indexOf(d.name) >= 0) continue;
      const i = ROOM8.findIndex((a) => a.key === `room8/${d.name}`);
      if (i >= 0) ROOM8.splice(i, 1);
      await storageRemove(`${ROOT}/${d.name}`);
      this.host.log(`room 8: ${d.name} taken down`);
    }
    let failure: unknown;
    for (const name of wanted) {
      this.goOn();
      try {
        await this.fetchWork(name);
      } catch (err) {
        this.goOn();
        failure = err; // the others may still come
      }
    }
    if (failure !== undefined) throw failure;
  }

  private async fetchWork(name: string): Promise<void> {
    const dir = `${ROOT}/${name}`;
    await storageMkdir(dir);
    let sizes = await sizesIn(dir);
    let text = "";
    let card: Card | undefined;
    if (sizes[CARD] !== undefined) {
      try {
        card = readCard(await storageRead(`${dir}/${CARD}`), name);
      } catch {
        card = undefined;
      }
    }
    const complete = (c: Card) => c.files.every((size, i) => sizes[`${i}.json`] === size);
    if (card && complete(card)) {
      if (!ROOM8.some((a) => a.key === `room8/${name}`)) this.hang(name, card);
      return;
    }
    // the card goes first and comes back last
    if (sizes[CARD] !== undefined) await storageRemove(`${dir}/${CARD}`);
    text = await fetchText(`${ROOM8_URL}${name}/${CARD}`, MAX_CARD);
    card = readCard(text, name);
    const bytes = card.files.reduce((a, b) => a + b, 0);
    if ((await storageFree()) < bytes + KEEP_FREE) throw new Error(`no room left on the bar for ${name}`);
    for (let i = 0; i < card.files.length; i++) {
      if (sizes[`${i}.json`] === card.files[i]) continue;
      await this.rest();
      this.goOn();
      const frames = await fetchText(`${ROOM8_URL}${name}/${i}.json`, MAX_FILE);
      if (frames.length !== card.files[i]) throw new Error(`${name}/${i}.json: ${frames.length} characters, ${card.files[i]} expected`);
      await storageWrite(`${dir}/${i}.json`, frames);
    }
    sizes = await sizesIn(dir);
    if (!complete(card)) throw new Error(`${name}: not all of it was written`);
    await storageWrite(`${dir}/${CARD}`, text);
    this.goOn();
    this.hang(name, card);
    this.host.log(`room 8: ${name} hung (${Math.round(bytes / 1000)} KB)`);
  }

  private hang(name: string, card: Card): void {
    const art = artOf(name, card);
    ROOM8.push(art);
    this.host.hung(art);
  }
}

async function sizesIn(dir: string): Promise<Record<string, number>> {
  const out: Record<string, number> = {};
  for (const f of await storageList(dir)) if (!f.dir) out[f.name] = f.size;
  return out;
}

/** The next night, between 2 and 5 at a minute of the bar's own, so that they do not all come at once. */
function tonight(now: number): number {
  const d = new Date(now + 12 * 60 * MINUTE);
  const at = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 2, Math.floor(Math.random() * 180)).getTime();
  return at > now + 6 * 60 * MINUTE ? at : at + 24 * 60 * MINUTE;
}
