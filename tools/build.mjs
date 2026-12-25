#!/usr/bin/env node
// Builds the package. The screens speak every language in locales/ (chosen in the settings, at run
// time); the settings screen is in one language, fixed at build time, since the BUSY Bar shows an
// app's settings as they are written.
//
//   node tools/build.mjs                  settings in English          -> dist/com.canett.barroque.tgz
//   node tools/build.mjs --settings fr    settings in French           -> dist/com.canett.barroque-fr.tgz
//   node tools/build.mjs --all            one package per settings language
//   node tools/build.mjs --check          check every locale, build nothing
//   node tools/build.mjs --generate       only write the generated sources (English settings)
//   node tools/build.mjs --languages en,fr   ship only these languages (each costs about 20 KiB of heap)
//
// The generated sources (src/generated/, src/appmeta/settings.json and manifest.json) are
// committed, in their English-settings form: the Apps Catalog builds with a plain busy-cli build.
// A key missing from a locale falls back to English, and is reported.

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import {
  API_VERSION, APP_ID, APP_NAME, EVENT_ICONS, LANGUAGE_NAMES, MESSAGES, NAMED_ICONS, ROOM8_URL, SETTINGS_VERSION, WEATHER_ICONS,
  countFields, defaultsOf, labelKeys, labelPath, settingsTree,
} from "./model.mjs";
import { squeeze, unsqueeze } from "./squeeze.mjs";
import { GENERIC, fold } from "./translit.mjs";

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SRC = join(ROOT, "src");
const REFERENCE = "en";
const ALMANAC_SPECIAL = ["friday13", "monday", "friday", "full_moon"];

const readJson = (path) => JSON.parse(readFileSync(path, "utf8"));
const pkg = readJson(join(ROOT, "package.json"));
const catalog = readJson(join(ROOT, "studio", "catalog.json"));

export function locales() {
  return readdirSync(join(ROOT, "locales"), { withFileTypes: true })
    .filter((d) => d.isDirectory() && existsSync(join(ROOT, "locales", d.name, "app.json")))
    .map((d) => d.name)
    .sort((a, b) => (a === REFERENCE ? -1 : b === REFERENCE ? 1 : a.localeCompare(b)));
}

// --------------------------------------------------------------------------- fonts

function fontFile(name) {
  return readJson(join(ROOT, "node_modules/@busy-app/busy-lib/dist/Utils/font/maps", `${name}.json`)).fonts[name];
}

/** Character code -> advance in pixels, from the firmware font maps shipped with busy-lib. */
export function fontMap(name) {
  const raw = fontFile(name);
  const out = new Map();
  let prev = raw.firstCode;
  for (let k = 0; k < raw.runs.length; k += 5) {
    const first = prev + raw.runs[k];
    const last = first + raw.runs[k + 1];
    for (let c = first; c <= last; c++) out.set(c, raw.runs[k + 2]);
    prev = last;
  }
  return out;
}

const SMALL = fontMap("small");
const BOLD = fontMap("bold");
const NORMAL = fontMap("normal");
const TINY = fontMap("tiny");

function widthOf(text, map = SMALL) {
  let w = 0;
  for (const ch of text) w += map.get(ch.codePointAt(0)) ?? 4;
  return w;
}

// --------------------------------------------------------------------------- locales

const PLACEHOLDER = /\{([a-z_0-9]+)\}/g;

/** Placeholders a locale may use even where the reference does not ("19h30" needs {h}, not {hh}). */
const ALSO_ALLOWED = {
  "format.time24": ["h", "hh", "mm"],
  "format.time24_hour": ["h", "hh"],
  "format.time12": ["h", "hh", "mm", "ap"],
  "format.time12_hour": ["h", "hh", "ap"],
};

function placeholders(value) {
  const out = new Set();
  const visit = (v) => {
    if (typeof v === "string") for (const m of v.matchAll(PLACEHOLDER)) out.add(m[1]);
    else if (Array.isArray(v)) v.forEach(visit);
  };
  visit(value);
  return out;
}

/** The locale laid over the reference; `report` collects what is missing, extra or wrong. */
function overlay(ref, loc, path, report) {
  if (Array.isArray(ref)) {
    if (loc === undefined) {
      report.missing.push(path);
      return ref;
    }
    if (!Array.isArray(loc) || loc.some((x) => typeof x !== "string")) {
      report.errors.push(`${path}: expected a list of texts`);
      return ref;
    }
    if (ref.length > 0 && loc.length === 0) {
      report.errors.push(`${path}: empty list`);
      return ref;
    }
    const allowed = placeholders(ref);
    for (const p of placeholders(loc)) if (!allowed.has(p)) report.errors.push(`${path}: unknown placeholder {${p}}`);
    return loc;
  }
  if (ref !== null && typeof ref === "object") {
    if (loc === undefined) {
      report.missing.push(path);
      return ref;
    }
    if (loc === null || typeof loc !== "object" || Array.isArray(loc)) {
      report.errors.push(`${path}: expected an object`);
      return ref;
    }
    const out = {};
    for (const key of Object.keys(ref)) out[key] = overlay(ref[key], loc[key], path ? `${path}.${key}` : key, report);
    for (const key of Object.keys(loc)) if (!(key in ref)) report.errors.push(`${path ? `${path}.` : ""}${key}: unknown key`);
    return out;
  }
  if (loc === undefined) {
    report.missing.push(path);
    return ref;
  }
  if (typeof loc !== typeof ref) {
    report.errors.push(`${path}: expected a ${typeof ref}`);
    return ref;
  }
  if (typeof ref === "string") {
    const allowed = placeholders(ref);
    for (const p of ALSO_ALLOWED[path] ?? []) allowed.add(p);
    for (const p of placeholders(loc)) if (!allowed.has(p)) report.errors.push(`${path}: unknown placeholder {${p}}`);
  }
  return loc;
}

function everyString(node, path, visit) {
  if (typeof node === "string") visit(node, path);
  else if (Array.isArray(node)) node.forEach((x, i) => everyString(x, `${path}[${i}]`, visit));
  else if (node !== null && typeof node === "object") {
    for (const key of Object.keys(node)) everyString(node[key], path ? `${path}.${key}` : key, visit);
  }
}

export function loadLocale(code) {
  const dir = join(ROOT, "locales", code);
  const refDir = join(ROOT, "locales", REFERENCE);
  const report = { code, errors: [], warnings: [], missing: [] };
  const file = (name, d = dir) => {
    const path = join(d, name);
    if (!existsSync(path)) {
      report.errors.push(`${name}: file missing`);
      return {};
    }
    try {
      return readJson(path);
    } catch (err) {
      report.errors.push(`${name}: ${err.message}`);
      return {};
    }
  };

  // app.json: same keys as the reference, except the almanac (each country has its own days)
  const refApp = file("app.json", refDir);
  const locApp = file("app.json");
  const { almanac: refAlmanac, translit: _t, ...refRest } = refApp;
  const { almanac: locAlmanac, translit: locTranslit, ...locRest } = locApp;
  const app = overlay(refRest, locRest, "", report);
  app.translit = locTranslit ?? {};
  app.almanac = locAlmanac ?? refAlmanac;
  if (!locAlmanac) report.missing.push("almanac");
  for (const [key, lines] of Object.entries(app.almanac)) {
    if (!/^(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(key) && !ALMANAC_SPECIAL.includes(key)) {
      report.errors.push(`almanac.${key}: expected MM-DD or one of ${ALMANAC_SPECIAL.join(", ")}`);
    }
    if (!Array.isArray(lines) || lines.length === 0 || lines.some((x) => typeof x !== "string")) {
      report.errors.push(`almanac.${key}: expected a list of texts`);
    }
  }
  for (const key of ["days", "days_short"]) if (app.format[key].length !== 7) report.errors.push(`format.${key}: 7 entries, Sunday first`);
  for (const key of ["months", "months_short"]) if (app.format[key].length !== 12) report.errors.push(`format.${key}: 12 entries`);
  const m = app.meta;
  if (!["24", "12"].includes(m.clock)) report.errors.push("meta.clock: \"24\" or \"12\"");
  if (!["c_kmh", "c_mph", "f_mph"].includes(`${m.temp}_${m.wind}`)) report.errors.push("meta.temp / meta.wind: c+kmh, c+mph or f+mph");
  if (!["dmy", "mdy"].includes(m.date_order)) report.errors.push("meta.date_order: \"dmy\" or \"mdy\"");
  if (!(Math.abs(m.city.lat) <= 90 && Math.abs(m.city.lon) <= 180)) report.errors.push("meta.city: lat / lon out of range");
  for (const key of Object.keys(MESSAGES)) if (!app.messages[key]) report.errors.push(`messages.${key}: missing`);

  // gallery.json: one entry per work of the catalogue
  const refGallery = file("gallery.json", refDir);
  const locGallery = file("gallery.json");
  const gallery = {};
  for (const art of catalog.arts) {
    const ref = refGallery[art.key];
    if (!ref) {
      report.errors.push(`gallery.${art.key}: missing from the reference locale`);
      continue;
    }
    const loc = locGallery[art.key];
    if (!loc) {
      report.missing.push(`gallery.${art.key}`);
      gallery[art.key] = ref;
      continue;
    }
    if (typeof loc.title !== "string" || typeof loc.by !== "string" || !Array.isArray(loc.jokes)) {
      report.errors.push(`gallery.${art.key}: expected title, by and jokes`);
      gallery[art.key] = ref;
      continue;
    }
    gallery[art.key] = { title: loc.title, by: loc.by, jokes: loc.jokes };
  }
  for (const key of Object.keys(locGallery)) {
    if (!catalog.arts.some((a) => a.key === key)) report.errors.push(`gallery.${key}: no such work in studio/catalog.json`);
  }

  // settings.json: one label per field, option and group
  const tree = settingsTree(app.meta, locales(), code);
  const need = labelKeys(tree);
  const refLabels = file("settings.json", refDir);
  const locLabels = file("settings.json");
  const labels = {};
  for (const key of need) {
    if (typeof locLabels[key] === "string") labels[key] = locLabels[key];
    else {
      report.missing.push(`settings.${key}`);
      labels[key] = refLabels[key] ?? key;
    }
  }
  for (const key of Object.keys(refLabels)) if (key.endsWith("?")) labels[key] = locLabels[key] ?? refLabels[key];
  for (const key of Object.keys(locLabels)) {
    const base = key.endsWith("?") ? key.slice(0, -1) : key;
    if (!need.has(base)) report.errors.push(`settings.${key}: no such setting`);
    else if (key.endsWith("?")) labels[key] = locLabels[key];
  }

  // everything must survive the trip to an ASCII display; the table shipped to the device gets
  // an entry for every character the texts use, so that nothing depends on the runtime knowing Unicode
  const table = { ...GENERIC, ...app.translit };
  const learn = (node) => everyString(node, "", (text) => {
    for (const ch of text) {
      const c = ch.codePointAt(0);
      if (c > 126 && c !== 176 && table[ch] === undefined) {
        const plain = fold(ch, table);
        if (plain) table[ch] = plain;
      }
    }
  });
  learn(app);
  learn(gallery);
  learn(labels);
  const lostIn = (node, name) => everyString(node, name, (text, path) => {
    const lost = [];
    fold(text, table, lost);
    if (lost.length > 0) report.errors.push(`${path}: cannot be shown or transliterated: ${[...new Set(lost)].join(" ")}`);
  });
  lostIn(app, "");
  lostIn(gallery, "gallery");
  lostIn(labels, "settings");

  // titles that would have to scroll in their 54 pixels
  const fits = (text, path, box = 54) => {
    const w = widthOf(fold(text, table));
    if (w > box) report.warnings.push(`${path}: "${text}" is ${w} px wide, the box is ${box}: it will scroll`);
  };
  for (const [key, msg] of Object.entries(app.messages)) fits(msg.title, `messages.${key}.title`);
  for (const key of ["upcoming", "board", "quiz_title", "answer", "draw_title", "streak_title"]) fits(app.ui[key], `ui.${key}`);
  for (const key of ["birthday", "nameday", "today"]) fits(app.events.titles[key], `events.titles.${key}`);
  fits(app.events.titles.countdown.replace("{j}", "14"), "events.titles.countdown");
  for (const key of ["done", "quit", "muted"]) fits(app.ui[key], `ui.${key}`, 70);
  fits(app.ui.done_streak.replace("{n}", "12"), "ui.done_streak", 70);
  fits(app.ui.volume.replace("{v}", "100"), "ui.volume", 68);

  return { code, app, gallery, labels, tree, table, report };
}

function printReport(report, verbose) {
  const { code, errors, warnings, missing } = report;
  const state = errors.length > 0 ? "ERRORS" : missing.length > 0 ? "incomplete" : "ok";
  console.log(`[${code}] ${state}: ${errors.length} error(s), ${missing.length} missing (English used), ${warnings.length} warning(s)`);
  for (const e of errors) console.log(`  error    ${e}`);
  if (verbose || missing.length <= 12) for (const k of missing) console.log(`  missing  ${k}`);
  else console.log(`  missing  ${missing.slice(0, 12).join(", ")} ... (${missing.length})`);
  for (const w of warnings) console.log(`  warning  ${w}`);
}

// --------------------------------------------------------------------------- generated files

const HEADER = (code) => `// Generated by tools/build.mjs for the "${code}" locale. Do not edit: change locales/, tools/model.mjs or the studio.\n`;
const rgba = (c) => (c ? `${c}FF` : "");
const js = (v) => JSON.stringify(v);

/** `languages`: the codes of the languages shipped (all of locales/ unless --languages says otherwise). */
export function settingsDocument(loc, languages = locales()) {
  const text = (s) => fold(s, loc.table);
  const build = (fields, prefix) => {
    const out = {};
    for (const [key, field] of Object.entries(fields)) {
      const path = prefix ? `${prefix}.${key}` : key;
      const [wild, n] = labelPath(path);
      const { labels: _labels, fields: sub, options, ...rest } = field;
      const node = { type: rest.type, label: text(loc.labels[wild].replace("{n}", n)) };
      const help = loc.labels[`${wild}?`];
      if (help) node.description = text(help);
      if (field.type === "group") node.fields = build(sub, path);
      else {
        Object.assign(node, rest);
        if (typeof node.default === "object") node.default = { ...node.default, name: text(node.default.name) };
        if (options) {
          node.options = options.filter((value) => field.labels !== "languages" || languages.includes(value)).map((value) => ({
            value,
            label: text(field.labels === "messages" ? loc.app.messages[value].name
              : field.labels === "languages" ? LANGUAGE_NAMES[value] ?? value : loc.labels[`${wild}=${value}`]),
          }));
        }
      }
      out[key] = node;
    }
    return out;
  };
  return { format_version: 1, version: SETTINGS_VERSION, fields: build(loc.tree, "") };
}

/** What the app needs whatever the language: how messages look and sound, where the pictures are. */
function neutralSource() {
  const looks = {};
  for (const [key, look] of Object.entries(MESSAGES)) {
    const intro = look.intro ? catalog.intros[look.intro] : undefined;
    looks[key] = {
      key,
      icon: catalog.icons[look.icon],
      intro: intro?.path ?? "",
      intro_ms: intro?.ms ?? 0,
      accent: rgba(look.accent),
      color: rgba(look.color ?? "#FFFFFF"),
      led: rgba(look.led),
      sound: look.sound ? catalog.jingles[look.sound] : "",
      priority: look.priority,
      duration: look.duration,
      chore: look.chore === true,
    };
    if (!looks[key].icon || (look.intro && !intro) || (look.sound && !looks[key].sound)) {
      throw new Error(`tools/model.mjs: message "${key}" names an asset missing from studio/catalog.json`);
    }
  }
  const works = catalog.arts.map((a) => ({
    key: a.key, room: a.room, kind: a.cat, cat: catalog.cats[a.cat], path: a.path, ...(a.night ? { night: true } : {}),
    ...(a.shots ? { shots: a.shots } : {}),
  }));
  const weatherIcons = {};
  for (const [group, icon] of Object.entries(WEATHER_ICONS)) weatherIcons[group] = catalog.icons[icon];
  const eventIcons = {};
  for (const [kind, icon] of Object.entries(EVENT_ICONS)) eventIcons[kind] = catalog.icons[icon];
  const icons = {};
  for (const name of NAMED_ICONS) icons[name] = catalog.icons[name];
  const cuckoo = catalog.beeps.find((p) => p.endsWith("b_cuckoo.snd")) ?? catalog.beeps[0];
  return `// Generated by tools/build.mjs. Do not edit: change tools/model.mjs or the studio.
// Everything here is the same in every language; the words are in lang_*.ts.

import type { MessageLook, Overlay, Work } from "../model.ts";

export const LOOKS: Record<string, MessageLook> = ${js(looks)};

export const WORKS: Work[] = ${js(works)};

export const WEATHER_ICONS: Record<string, string> = ${js(weatherIcons)};

export const EVENT_ICONS: Record<string, string> = ${js(eventIcons)};

export const ICONS: Record<string, string> = ${js(icons)};

/** Where room 8 gets its works; the address ends with a slash. */
export const ROOM8_URL = ${js(ROOM8_URL)};

export const CUCKOO = ${js(cuckoo)};

export const BEEPS: string[] = ${js(catalog.beeps)};

export const OVERLAYS: Record<string, Overlay> = ${js(catalog.overlays)};

/** How characters the display cannot draw are written instead; each language adds its own habits. */
export const TRANSLIT_COMMON: Record<string, string> = ${js(GENERIC)};
`;
}

/** Every word of one language, as one JSON text: only the language in use is turned into objects. */
function languagePack(loc) {
  const { app, gallery } = loc;
  const messages = {};
  for (const key of Object.keys(MESSAGES)) messages[key] = { title: app.messages[key].title, variants: app.messages[key].variants };
  const weather = {};
  for (const group of Object.keys(WEATHER_ICONS)) weather[group] = { label: app.weather.groups[group].label, comments: app.weather.groups[group].comments };
  const events = {};
  for (const kind of Object.keys(EVENT_ICONS)) events[kind] = { today: app.events[kind].today, tomorrow: app.events[kind].tomorrow, later: app.events[kind].later };
  const works = {};
  for (const a of catalog.arts) works[a.key] = gallery[a.key];
  const { groups: _g, ...weatherWords } = app.weather;
  const m = app.meta;
  return {
    locale: {
      code: loc.code, format: app.format, ui: app.ui, status: app.status, weather: weatherWords, event_titles: app.events.titles,
      fact_intros: app.fact_intros, facts: app.facts, jokes: app.jokes, almanac: app.almanac,
    },
    // only what differs from the common table
    translit: Object.fromEntries(Object.entries(loc.table).filter(([ch, to]) => GENERIC[ch] !== to)),
    messages,
    weather,
    events,
    works,
    place: m.city,
    habits: { clock: m.clock, units: `${m.temp}_${m.wind}`, date_order: m.date_order },
  };
}

/** Pieces of a pack the device opens one at a time, so as never to hold a long text twice. */
const PIECE = 3000;

/**
 * A pack as lines "path<TAB>JSON": an object too long for one piece is cut along its keys, an
 * array into runs of items ("path+" means: add these items). src/i18n.ts puts them back.
 */
export function packLines(value, path = []) {
  const text = js(value);
  if (path.length > 0 && (text.length <= PIECE || typeof value !== "object" || value === null)) return [`${path.join(".")}\t${text}`];
  if (Array.isArray(value)) {
    const lines = [];
    let run = [];
    for (const item of value) {
      if (run.length > 0 && js([...run, item]).length > PIECE) {
        lines.push(`${path.join(".")}+\t${js(run)}`);
        run = [];
      }
      run.push(item);
    }
    lines.push(`${path.join(".")}+\t${js(run)}`);
    return lines;
  }
  return Object.entries(value).flatMap(([key, child]) => {
    if (/[.+\t\n]/.test(key)) throw new Error(`pack: a key may not hold ".", "+", a tab or a newline: ${key}`);
    return packLines(child, [...path, key]);
  });
}

/** What src/i18n.ts does with those lines. */
export function unpackLines(text) {
  const root = {};
  for (const line of text.split("\n")) {
    const tab = line.indexOf("\t");
    const append = line[tab - 1] === "+";
    const keys = line.slice(0, append ? tab - 1 : tab).split(".");
    let node = root;
    for (const k of keys.slice(0, -1)) node = node[k] ?? (node[k] = {});
    const last = keys[keys.length - 1];
    const value = JSON.parse(line.slice(tab + 1));
    if (append) node[last] = [...(node[last] ?? []), ...value];
    else node[last] = value;
  }
  return root;
}

/**
 * Every language in pieces, squeezed with a shared dictionary (tools/squeeze.mjs). It takes a few
 * seconds: the result is kept in dist/.cache, by the packs it was made from.
 */
function squeezedPacks(all) {
  const raw = {};
  for (const l of all) {
    const pack = languagePack(l);
    raw[l.code] = packLines(pack).join("\n");
    if (js(unpackLines(raw[l.code])) !== js(pack)) throw new Error(`pack: the ${l.code} pieces do not make the pack again`);
  }
  const hash = createHash("sha256").update(readFileSync(join(ROOT, "tools", "squeeze.mjs"))).update(js(raw)).digest("hex").slice(0, 16);
  const cache = join(ROOT, "dist", ".cache", `packs-${hash}.json`);
  if (existsSync(cache)) return readJson(cache);
  const out = squeeze(raw);
  for (const code of Object.keys(raw)) {
    if (unsqueeze(out.texts[code], out.first, out.words) !== raw[code]) throw new Error(`squeeze: the ${code} pack does not come back whole`);
  }
  mkdirSync(dirname(cache), { recursive: true });
  writeFileSync(cache, js(out));
  return out;
}

function langSource(code, text) {
  return `// Generated by tools/build.mjs from locales/${code}/. Do not edit: change the locale.
// Lines "path<TAB>JSON", squeezed (tools/squeeze.mjs); opened only when this language is chosen (src/i18n.ts).

export const PACK = ${js(text)};
`;
}

function languagesSource(codes, packs) {
  const name = (c) => `PACK_${c.toUpperCase()}`;
  const hex = (n) => `\\u${n.toString(16).padStart(4, "0")}`;
  const range = packs.words.length ? `${hex(packs.first)}-${hex(packs.first + packs.words.length - 1)}` : "";
  return `// Generated by tools/build.mjs. Do not edit.

${codes.map((c) => `import { PACK as ${name(c)} } from "./lang_${c}.ts";`).join("\n")}

/** The languages of the screens, each squeezed (see src/i18n.ts). */
export const PACKS: Record<string, string> = { ${codes.map((c) => `${c}: ${name(c)}`).join(", ")} };

/** The words the packs share, one per line; word k is written as the character FIRST + k. */
export const WORDS = ${js(packs.words.join("\n"))};
export const FIRST = ${packs.first};
/** Any of those characters. ${packs.passes} passes of replace() open the deepest word. */
export const TOKEN = /[${range}]/g;
`;
}

function fontSource() {
  const lo = 32;
  const hi = 383;
  const table = (map) => js(Array.from({ length: hi - lo + 1 }, (_x, i) => map.get(lo + i) ?? 0));
  const lines = { small: fontFile("small").lineHeight, bold: fontFile("bold").lineHeight, normal: fontFile("normal").lineHeight, tiny: fontFile("tiny").lineHeight };
  return `// Generated by tools/build.mjs from the firmware font maps (@busy-app/busy-lib). Do not edit.
// Advance of the characters ${lo} to ${hi} in four fonts: enough to know whether a text scrolls,
// how long it needs, and where to break it into lines. 0: the font has no such character.

export const FIRST = ${lo};
export const SMALL: number[] = ${table(SMALL)};
export const BOLD: number[] = ${table(BOLD)};
export const NORMAL: number[] = ${table(NORMAL)};
export const TINY: number[] = ${table(TINY)};
export const LINE_HEIGHT = ${js(lines)};
`;
}

/** The default values of the settings, as the device would hand them to the app. */
export function settingsDefaults(loc, languages = locales()) {
  return defaultsOf(settingsDocument(loc, languages).fields);
}

/**
 * Writes the generated sources: the words of every language (the screens switch at run time),
 * the settings screen in the language of `settingsLoc` (one language per package: the BUSY Bar
 * shows an app's settings as they are written), and the manifest.
 */
export function generate(settingsLoc, all = locales().map((c) => (c === settingsLoc.code ? settingsLoc : loadLocale(c)))) {
  const gen = join(SRC, "generated");
  mkdirSync(gen, { recursive: true });
  mkdirSync(join(SRC, "appmeta"), { recursive: true });
  for (const f of readdirSync(gen)) if (/^lang_.+\.ts$/.test(f)) rmSync(join(gen, f));
  writeFileSync(join(gen, "data.ts"), neutralSource());
  const packs = squeezedPacks(all);
  for (const loc of all) writeFileSync(join(gen, `lang_${loc.code}.ts`), langSource(loc.code, packs.texts[loc.code]));
  writeFileSync(join(gen, "languages.ts"), languagesSource(all.map((l) => l.code), packs));
  writeFileSync(join(gen, "font.ts"), fontSource());
  writeFileSync(join(gen, "settings_defaults.ts"), `${HEADER(settingsLoc.code)}
export const SETTINGS_VERSION = ${SETTINGS_VERSION};

export const DEFAULTS = ${JSON.stringify(settingsDefaults(settingsLoc, all.map((l) => l.code)), null, 2)} as const;
`);
  writeFileSync(join(SRC, "appmeta", "settings.json"), `${JSON.stringify(settingsDocument(settingsLoc, all.map((l) => l.code)))}\n`);
  writeFileSync(join(SRC, "appmeta", "manifest.json"), `${JSON.stringify({
    format_version: 1,
    id: APP_ID,
    name: APP_NAME,
    version: pkg.version,
    api_version: API_VERSION,
    description: fold(settingsLoc.app.meta.description, settingsLoc.table),
    author: "Barroque contributors",
    heap_size_kib: 512,
  }, null, 2)}\n`);
}

/** The package: English settings by default (what the Apps Catalog builds), or another language's. */
export function packageName(code) {
  return code === REFERENCE ? `${APP_ID}.tgz` : `${APP_ID}-${code}.tgz`;
}

function pack(loc, all, minify) {
  generate(loc, all);
  const out = join("dist", loc.code === REFERENCE ? "app" : `app-${loc.code}`);
  const name = packageName(loc.code);
  const cli = join(ROOT, "node_modules", ".bin", process.platform === "win32" ? "busy-cli.cmd" : "busy-cli");
  const args = ["build", "--out", out, "--emit", "both", "--tgz-name", name];
  if (!minify) args.push("--no-minify");
  execFileSync(cli, args, { cwd: ROOT, stdio: ["ignore", "ignore", "inherit"], shell: process.platform === "win32" });
  copyFileSync(join(ROOT, out, name), join(ROOT, "dist", name));
  for (const f of readdirSync(join(ROOT, out, APP_ID, "scripts"))) {
    const size = statSync(join(ROOT, out, APP_ID, "scripts", f)).size;
    if (size > SCRIPT_LIMIT) throw new Error(`scripts/${f} is ${size} bytes: the firmware does not load a script over ${SCRIPT_LIMIT}`);
  }
  console.log(`[${loc.code}] dist/${name} (settings in ${LANGUAGE_NAMES[loc.code] ?? loc.code}, screens in ${all.length} languages)`);
}

/** The firmware does not load a script file over 250 KiB (the Apps Catalog checks it too). */
const SCRIPT_LIMIT = 256000;

// --------------------------------------------------------------------------- command line

function main() {
  const args = process.argv.slice(2);
  const has = (flag) => args.includes(flag);
  const all = locales();
  const at = Math.max(args.indexOf("--settings"), args.indexOf("--locale"));
  const wanted = has("--all") || has("--check") ? all : [at >= 0 ? args[at + 1] : REFERENCE];
  for (const code of wanted) {
    if (!all.includes(code)) {
      console.error(`No such locale: ${code}. Available: ${all.join(", ")}`);
      process.exit(2);
    }
  }
  let failed = false;
  const loaded = all.map((code) => {
    const loc = loadLocale(code);
    if (wanted.includes(code)) printReport(loc.report, has("--verbose"));
    if (loc.report.errors.length > 0) failed = true;
    return loc;
  });
  if (failed) process.exit(1);
  const byCode = (c) => loaded.find((l) => l.code === c);
  const li = args.indexOf("--languages");
  const shipped = li >= 0 ? loaded.filter((l) => args[li + 1].split(",").includes(l.code)) : loaded;
  if (shipped.length === 0 || !shipped.some((l) => l.code === REFERENCE)) {
    console.error(`--languages must include ${REFERENCE}`);
    process.exit(2);
  }
  if (has("--check")) {
    console.log(`${countFields(byCode(REFERENCE).tree)} settings, ${catalog.arts.length} works, ${Object.keys(MESSAGES).length} messages, ${all.length} languages`);
    return;
  }
  if (has("--generate")) {
    generate(byCode(REFERENCE), shipped);
    console.log(`[${REFERENCE}] generated sources written (settings in English, screens in ${shipped.length} languages)`);
    return;
  }
  for (const code of wanted) pack(byCode(code), shipped, !has("--no-minify"));
  // leave the tree as a fresh clone has it, and as the Apps Catalog builds it: English settings, every language
  if (wanted[wanted.length - 1] !== REFERENCE || shipped.length !== loaded.length) generate(byCode(REFERENCE), loaded);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
