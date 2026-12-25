// The BUSY Bar HTTP API as seen from an app: everything the app sends to the device goes through here.
// Endpoints an app may call: apps/settings, display/draw, display/brightness, audio/play,
// audio/volume, wifi/status, time, version... (see "JavaScript Applications" in the firmware docs).

export type DeviceFont =
  | "tiny"
  | "small"
  | "normal"
  | "condensed"
  | "bold"
  | "large"
  | "extra_large"
  | "global"
  | "superscript";

export type Align =
  | "top_left"
  | "top_mid"
  | "top_right"
  | "mid_left"
  | "center"
  | "mid_right"
  | "bottom_left"
  | "bottom_mid"
  | "bottom_right";

interface Placed {
  id: string;
  x: number;
  y: number;
  z_index?: number;
  align?: Align;
  display?: "front" | "back";
}

export interface TextElement extends Placed {
  type: "text";
  text: string;
  font: DeviceFont;
  color?: string;
  width?: number;
  scroll_rate?: number;
  scroll_start_delay?: number;
  scroll_repeat_delay?: number;
}

export interface ImageElement extends Placed {
  type: "image";
  path: string;
}

export interface AnimationElement extends Placed {
  type: "animation";
  path: string;
  loop?: boolean;
}

export interface RectangleElement extends Placed {
  type: "rectangle";
  width: number;
  height: number;
  fill?: "none" | "solid";
  fill_colors?: string[];
  border_width?: number;
}

export interface XpmBitmapElement extends Placed {
  type: "xpmbitmap";
  data: string;
}

export type DisplayElement = TextElement | ImageElement | AnimationElement | RectangleElement | XpmBitmapElement;

const addr = __BUSY_ADDR__;
const API = `${/^https?:\/\//i.test(addr) ? addr : `http://${addr}`}/api`;

/** After this long, a request is considered lost. */
const TIMEOUT_MS = 8000;

/** fetch with a deadline: the runtime has no dependable AbortController. */
export function fetchTimeout(url: string, init: RequestInit = {}, ms = TIMEOUT_MS): Promise<Response> {
  return new Promise((resolve, reject) => {
    let done = false;
    const timer = setTimeout(() => {
      if (done) return;
      done = true;
      reject(new Error(`no answer in ${ms} ms`));
    }, ms);
    fetch(url, init).then(
      (res) => {
        if (done) return;
        done = true;
        clearTimeout(timer);
        resolve(res);
      },
      (err) => {
        if (done) return;
        done = true;
        clearTimeout(timer);
        reject(err instanceof Error ? err : new Error(String(err)));
      },
    );
  });
}

/** A text from the network, headers and body within `ms`, and `max` characters at most. */
export function fetchText(url: string, max: number, ms = 30000): Promise<string> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`no answer in ${ms} ms`)), ms);
    fetch(url).then(async (res) => {
      if (res.status !== 200) throw new Error(`HTTP ${res.status}`);
      if (Number(res.headers.get("content-length") ?? 0) > max) throw new Error("too long an answer");
      const text = await res.text();
      if (text.length > max) throw new Error("too long an answer");
      return text;
    }).then(
      (text) => {
        clearTimeout(timer);
        resolve(text);
      },
      (err: unknown) => {
        clearTimeout(timer);
        reject(err instanceof Error ? err : new Error(String(err)));
      },
    );
  });
}

async function call(path: string, init: RequestInit = {}): Promise<Response> {
  const res = await fetchTimeout(`${API}${path}`, init);
  if (!res.ok) {
    let detail = "";
    try {
      detail = (await res.text()).slice(0, 120);
    } catch {
      // no detail to add
    }
    throw new Error(`${path}: HTTP ${res.status} ${detail}`.trim());
  }
  return res;
}

function json(method: string, body: unknown): RequestInit {
  return { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
}

/** Draws elements already written as JSON (the caller compares them, and a film has no time to write them twice). */
export async function displayDraw(app: string, priority: number, elements: string[], led = ""): Promise<void> {
  const light = led ? `"led_notification_color":${JSON.stringify(led)},` : "";
  const body = `{"application_name":${JSON.stringify(app)},"priority":${priority},${light}"elements":[${elements.join(",")}]}`;
  await call("/display/draw", { method: "POST", headers: { "Content-Type": "application/json" }, body });
}

/** Removes elements (or everything the app drew when `ids` is absent). */
export async function displayClear(app: string, ids?: string[]): Promise<void> {
  await call("/display/draw", json("DELETE", ids ? { application_name: app, element_ids: ids } : { application_name: app }));
}

/** Plays a sound of the app package (e.g. "sounds/b_boing.snd"). */
export async function audioPlay(app: string, path: string): Promise<void> {
  await call("/audio/play", json("POST", { application_name: app, path }));
}

export async function getVolume(): Promise<number | undefined> {
  const res = await call("/audio/volume");
  const v = ((await res.json()) as { volume?: number }).volume;
  return typeof v === "number" ? v : undefined;
}

/** silent: the BUSY Bar does not play its own volume-change sound. */
export async function setVolume(volume: number, silent = true): Promise<void> {
  const v = Math.max(0, Math.min(100, Math.round(volume)));
  await call(`/audio/volume?volume=${v}${silent ? "&silent=1" : ""}`, { method: "POST" });
}

/** "auto" or 0..100. */
export async function setBrightness(value: string): Promise<void> {
  await call(`/display/brightness?value=${encodeURIComponent(value)}`, { method: "POST" });
}

export type WifiState = "unknown" | "disconnected" | "connected" | "connecting" | "disconnecting" | "reconnecting";

export async function getWifiState(): Promise<WifiState> {
  const res = await call("/wifi/status");
  return ((await res.json()) as { state?: WifiState }).state ?? "unknown";
}

// The app's own files, under /ext/data (firmware 1.4.1 and later).

export interface StoredFile {
  name: string;
  dir: boolean;
  size: number;
}

const at = (what: string, path: string) => `/storage/${what}?path=${encodeURIComponent(path)}`;

export async function storageList(path: string): Promise<StoredFile[]> {
  const res = await call(at("list", path));
  const list = ((await res.json()) as { list?: { type?: string; name?: string; size?: number }[] }).list ?? [];
  return list.map((f) => ({ name: String(f.name), dir: f.type === "dir", size: Number(f.size ?? 0) }));
}

export async function storageRead(path: string): Promise<string> {
  return (await call(at("read", path))).text();
}

/** ASCII only: what is written is as long as the text. */
export async function storageWrite(path: string, text: string): Promise<void> {
  await call(at("write", path), { method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: text });
}

/** Every folder on the way; one that is there already is fine. */
export async function storageMkdir(path: string): Promise<void> {
  await call(at("mkdir", path), { method: "POST" });
}

/** A file, or a folder with all it holds. */
export async function storageRemove(path: string): Promise<void> {
  await call(at("remove", path), { method: "DELETE" });
}

export async function storageFree(): Promise<number> {
  const free = ((await (await call("/storage/status")).json()) as { free_bytes?: number }).free_bytes;
  return typeof free === "number" ? free : 0;
}

export interface AppSettingsDocument {
  version: number;
  values: Record<string, unknown>;
}

export async function getAppSettings(appId: string): Promise<AppSettingsDocument> {
  const res = await call(`/apps/settings?app_id=${encodeURIComponent(appId)}`);
  return (await res.json()) as AppSettingsDocument;
}
