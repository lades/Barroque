// Sending to the screen: only what changed is sent, what disappeared is removed, and one request
// is in flight at a time (the most recent state wins).

import { displayClear, displayDraw, type DisplayElement } from "@shared/device";

const RETRY_MS = [1000, 2000, 5000, 10000, 30000];
/** After this many refused requests that carried an effect, effects are given up for good. */
const FX_STRIKES = 2;

export class Display {
  /** What is on the display, by element: the element as it was given, and its JSON. */
  private sent = new Map<string, { el: DisplayElement; json: string }>();
  private screen: DisplayElement[] = [];
  /** Decoration drawn with the screen (a transition): dropped, not retried, if the device refuses it. */
  private fx: DisplayElement[] = [];
  private overlay: DisplayElement[] = [];
  private led = "";
  private busy = false;
  private dirty = false;
  private wipe = true;
  private failures = 0;
  private fxFailures = 0;
  private retryTimer: ReturnType<typeof setTimeout> | undefined;
  private stopped = false;
  lastError = "";

  private readonly app: string;
  private readonly report: (msg: string) => void;

  constructor(app: string, report: (msg: string) => void) {
    this.app = app;
    this.report = report;
  }

  /** Replaces the screen; `led` lights the notification light (once); `fx` is optional decoration. */
  show(elements: DisplayElement[], led = "", fx: DisplayElement[] = []): void {
    this.screen = elements;
    this.fx = this.fxFailures >= FX_STRIKES ? [] : fx;
    if (led) this.led = led;
    this.kick();
  }

  setOverlay(elements: DisplayElement[]): void {
    this.overlay = elements;
    this.kick();
  }

  hasOverlay(): boolean {
    return this.overlay.length > 0;
  }

  /** Send everything again next time (after an error, or if something else took the screen). */
  invalidate(): void {
    this.wipe = true;
    this.kick();
  }

  stop(): void {
    this.stopped = true;
    if (this.retryTimer !== undefined) clearTimeout(this.retryTimer);
    this.retryTimer = undefined;
  }

  private kick(): void {
    this.dirty = true;
    if (!this.busy && this.retryTimer === undefined) void this.pump();
  }

  private async pump(): Promise<void> {
    if (this.busy || this.stopped) return;
    this.busy = true;
    let withFx = false;
    try {
      while (this.dirty && !this.stopped) {
        this.dirty = false;
        const elements = this.screen.concat(this.fx, this.overlay);
        withFx = this.fx.length > 0;
        if (this.wipe) {
          this.sent.clear();
          try {
            await displayClear(this.app);
          } catch {
            // nothing to clear: the app had not drawn anything yet
          }
          this.wipe = false;
        }
        const ids = new Set<string>();
        for (const e of elements) ids.add(e.id);
        const stale: string[] = [];
        this.sent.forEach((_v, id) => {
          if (!ids.has(id)) stale.push(id);
        });
        const changed: DisplayElement[] = [];
        const encoded: string[] = [];
        for (const e of elements) {
          const was = this.sent.get(e.id);
          if (was?.el === e) continue; // the very same object: the label behind a film, eight times a second
          const json = JSON.stringify(e);
          if (was?.json !== json) {
            changed.push(e);
            encoded.push(json);
          } else {
            was.el = e;
          }
        }
        if (stale.length > 0) {
          await displayClear(this.app, stale);
          for (const id of stale) this.sent.delete(id);
        }
        if (changed.length > 0) {
          const led = this.led;
          await displayDraw(this.app, 50, encoded, led);
          if (led === this.led) this.led = "";
          changed.forEach((e, i) => this.sent.set(e.id, { el: e, json: encoded[i]! }));
        }
      }
      this.failures = 0;
      this.lastError = "";
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      this.wipe = true;
      this.dirty = true;
      if (withFx) {
        // maybe the effect is what the device refused: try once more without it, at once
        this.fxFailures++;
        this.fx = [];
        this.report(`display (with an effect): ${msg}`);
        if (!this.stopped) {
          this.retryTimer = setTimeout(() => {
            this.retryTimer = undefined;
            void this.pump();
          }, 50);
        }
      } else {
        this.lastError = msg;
        this.report(`display: ${msg}`);
        const wait = RETRY_MS[Math.min(this.failures, RETRY_MS.length - 1)]!;
        this.failures++;
        if (!this.stopped) {
          this.retryTimer = setTimeout(() => {
            this.retryTimer = undefined;
            void this.pump();
          }, wait);
        }
      }
    } finally {
      this.busy = false;
    }
  }
}
