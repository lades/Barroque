// Home Assistant, asked by the BUSY Bar itself (REST API, long-lived token).
// An app cannot receive requests: it is the app that asks for the state of entities, regularly.

import { fetchTimeout } from "@shared/device";
import { reminders, sensors, type Config, type Sensor } from "./settings.ts";
import { parseIsoDate } from "./texts.ts";

export interface EntityState {
  state: string;
  name: string;
}

/** An event of the family calendar, in the local time of Home Assistant. */
export interface CalendarEvent {
  title: string;
  start: Date;
  allDay: boolean;
}

/** Calendar and to-do list are asked less often than the sensors. */
const EXTRAS_MS = 15 * 60000;
const MAX_ITEMS = 12;

/** '' = anything; 'on'; 'on,open'; '!off'; '!off,unavailable'. */
export function stateMatches(spec: string, value: string | undefined): boolean {
  if (!spec) return value !== undefined;
  if (value === undefined) return false;
  const v = value.toLowerCase();
  const neg = spec[0] === "!";
  const options = spec.replace(/^!/, "").split(",").map((o) => o.trim().toLowerCase()).filter((o) => o !== "");
  const inList = options.indexOf(v) >= 0;
  return neg ? !inList : inList;
}

export type SensorEvent =
  | { kind: "fire"; index: number; sensor: Sensor; entity: EntityState }
  | { kind: "on"; index: number; sensor: Sensor; entity: EntityState }
  | { kind: "off"; index: number; sensor: Sensor }
  | { kind: "board"; text: string };

const HA_REF = /\{ha:([a-z_]+\.[a-z0-9_]+)(?:\|[a-z_]+)?\}/g;
const NOTHING = ["", "unknown", "unavailable", "none"];

export class HomeAssistant {
  readonly states = new Map<string, EntityState>();
  /** Last verdict of each sensor (undefined: not known yet). */
  private matched: (boolean | undefined)[] = [];
  private lastFire: number[] = [];
  /** What the message board said last time (undefined: not read yet). */
  private boardText: string | undefined;
  lastError = "";
  lastOk = 0;
  private url = "";
  private token = "";
  private sensors: Sensor[] = [];
  private board = "";
  private extra: string[] = [];
  private calendar = "";
  private todo = "";
  private extrasAt = 0;
  /** The next events of the calendar (today and tomorrow), and what is left on the to-do list. */
  events: CalendarEvent[] = [];
  todoItems: string[] | undefined;
  extrasError = "";

  configure(c: Config): void {
    const url = c.ha.url.trim().replace(/\/+$/, "");
    const extra: string[] = [];
    if (c.ha.back.trim()) extra.push(c.ha.back.trim());
    for (const r of reminders(c)) {
      if (!r.on || !r.text) continue;
      HA_REF.lastIndex = 0;
      let m: RegExpExecArray | null;
      while ((m = HA_REF.exec(r.text)) !== null) extra.push(m[1]!);
    }
    const board = c.ha.board.trim();
    if (url !== this.url || c.ha.token.trim() !== this.token) {
      this.states.clear();
      this.matched = [];
      this.boardText = undefined;
      this.lastError = "";
    }
    if (board !== this.board) this.boardText = undefined;
    const calendar = c.ha.calendar.trim();
    const todo = c.ha.todo.trim();
    if (calendar !== this.calendar || todo !== this.todo || url !== this.url) {
      this.extrasAt = 0;
      this.events = [];
      this.todoItems = undefined;
    }
    this.calendar = calendar;
    this.todo = todo;
    this.url = url;
    this.token = c.ha.token.trim();
    this.sensors = sensors(c);
    this.board = board;
    this.extra = extra;
  }

  get configured(): boolean {
    return this.url !== "" && this.token !== "";
  }

  private entities(): string[] {
    const out: string[] = [];
    const add = (e: string) => {
      const id = e.trim();
      if (id && out.indexOf(id) < 0) out.push(id);
    };
    for (const s of this.sensors) {
      if (!s.on || !s.entity.trim()) continue;
      add(s.entity);
      if (s.if_entity.trim()) add(s.if_entity);
    }
    add(this.board);
    for (const e of this.extra) add(e);
    return out.slice(0, 14);
  }

  private headers(): Record<string, string> {
    return { Authorization: `Bearer ${this.token}`, "Content-Type": "application/json" };
  }

  get hasTodo(): boolean {
    return this.configured && this.todo !== "";
  }

  private async fetchState(entity: string): Promise<EntityState | undefined> {
    const res = await fetchTimeout(`${this.url}/api/states/${entity}`, { headers: this.headers() }, 10000);
    if (res.status === 404) return undefined;
    if (res.status === 401) throw new Error("token refused (401)");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = (await res.json()) as { state?: unknown; attributes?: { friendly_name?: unknown } };
    const name = typeof data.attributes?.friendly_name === "string" ? data.attributes.friendly_name : entity;
    return { state: String(data.state ?? ""), name };
  }

  /** Reads every entity of interest, then returns what the sensors have to say. */
  async poll(now = Date.now()): Promise<SensorEvent[]> {
    if (!this.configured) return [];
    for (const entity of this.entities()) {
      const st = await this.fetchState(entity);
      if (st) this.states.set(entity, st);
      else this.states.delete(entity);
    }
    if (now - this.extrasAt >= EXTRAS_MS && (this.calendar || this.todo)) {
      // a calendar or a list that fails must not silence the sensors: noted, tried again later
      this.extrasAt = now;
      this.extrasError = "";
      try {
        if (this.calendar) await this.fetchCalendar(now);
        if (this.todo) await this.fetchTodo();
      } catch (err) {
        this.extrasError = err instanceof Error ? err.message : String(err);
      }
    }
    this.lastOk = now;
    this.lastError = "";
    return this.evaluate(now);
  }

  /** Today's and tomorrow's events: GET /api/calendars/<entity>. */
  private async fetchCalendar(now: number): Promise<void> {
    const d = new Date(now);
    const from = new Date(d.getFullYear(), d.getMonth(), d.getDate()).toISOString();
    const to = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 2).toISOString();
    const res = await fetchTimeout(`${this.url}/api/calendars/${this.calendar}?start=${encodeURIComponent(from)}&end=${encodeURIComponent(to)}`,
      { headers: this.headers() }, 10000);
    if (!res.ok) throw new Error(`calendar: HTTP ${res.status}`);
    const list = (await res.json()) as { summary?: unknown; start?: { dateTime?: unknown; date?: unknown } }[];
    const out: CalendarEvent[] = [];
    for (const e of Array.isArray(list) ? list : []) {
      const when = typeof e.start?.dateTime === "string" ? e.start.dateTime : typeof e.start?.date === "string" ? e.start.date : "";
      const start = parseIsoDate(when);
      if (!start || typeof e.summary !== "string" || !e.summary.trim()) continue;
      out.push({ title: e.summary.trim().slice(0, 60), start, allDay: typeof e.start?.dateTime !== "string" });
      if (out.length >= MAX_ITEMS) break;
    }
    out.sort((a, b) => a.start.getTime() - b.start.getTime());
    this.events = out;
  }

  /** What is left on the list: the todo.get_items service, with its response. */
  private async fetchTodo(): Promise<void> {
    const res = await fetchTimeout(`${this.url}/api/services/todo/get_items?return_response`, {
      method: "POST", headers: this.headers(), body: JSON.stringify({ entity_id: this.todo, status: ["needs_action"] }),
    }, 10000);
    if (!res.ok) throw new Error(`to-do list: HTTP ${res.status}`);
    const data = (await res.json()) as { service_response?: Record<string, { items?: { summary?: unknown }[] }> };
    const items = data.service_response?.[this.todo]?.items;
    const out: string[] = [];
    for (const it of Array.isArray(items) ? items : []) {
      if (typeof it.summary === "string" && it.summary.trim()) out.push(it.summary.trim().slice(0, 40));
      if (out.length >= MAX_ITEMS) break;
    }
    this.todoItems = out;
  }

  /** Tells Home Assistant something happened: POST /api/events/<type>. Automations can listen to it. */
  async fire(type: string, data: Record<string, string | number>): Promise<void> {
    if (!this.configured) return;
    const res = await fetchTimeout(`${this.url}/api/events/${type}`, { method: "POST", headers: this.headers(), body: JSON.stringify(data) }, 10000);
    if (!res.ok) throw new Error(`event ${type}: HTTP ${res.status}`);
  }

  fail(err: unknown): void {
    this.lastError = err instanceof Error ? err.message : String(err);
  }

  private evaluate(now: number): SensorEvent[] {
    const out: SensorEvent[] = [];
    this.sensors.forEach((s, index) => {
      if (!s.on || !s.entity.trim()) {
        if (this.matched[index]) out.push({ kind: "off", index, sensor: s });
        this.matched[index] = undefined;
        return;
      }
      const entity = this.states.get(s.entity.trim());
      let ok = stateMatches(s.state.trim(), entity?.state);
      if (ok && s.if_entity.trim()) ok = stateMatches(s.if_state.trim(), this.states.get(s.if_entity.trim())?.state);
      const was = this.matched[index];
      this.matched[index] = ok;
      if (ok && entity && was !== true) {
        if (s.mode === "once") {
          // At start-up (state not known yet) a one-shot sensor stays silent.
          if (was === false && now - (this.lastFire[index] ?? 0) >= 15 * 60000) {
            this.lastFire[index] = now;
            out.push({ kind: "fire", index, sensor: s, entity });
          }
        } else {
          out.push({ kind: "on", index, sensor: s, entity });
        }
      } else if (!ok && was === true && s.mode !== "once") {
        out.push({ kind: "off", index, sensor: s });
      }
    });
    if (this.board) {
      // The message board: whatever gets written there is shown once. What was already
      // there when the app started is old news.
      const text = (this.states.get(this.board)?.state ?? "").trim();
      const fresh = this.boardText !== undefined && text !== this.boardText && NOTHING.indexOf(text.toLowerCase()) < 0;
      this.boardText = text;
      if (fresh) out.push({ kind: "board", text });
    }
    return out;
  }
}
