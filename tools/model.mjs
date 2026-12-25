// Everything about the app that does not depend on the language: how each message looks and
// sounds, and the shape of the Settings screen. Words live in locales/<code>/*.json.

/** Bump to wipe stored settings on the device (an incompatible change of the schema). */
export const SETTINGS_VERSION = 1;

export const APP_ID = "com.canett.barroque";
export const APP_NAME = "Barroque";
export const API_VERSION = "27.9.0";
/** Where room 8 gets its works (studio/barroque_studio/site.py). BARROQUE_ROOM8: another place, for tests. */
export const ROOM8_URL = process.env.BARROQUE_ROOM8 ?? "https://lades.github.io/Barroque/v1/";

const WHITE = "#FFFFFF";

/**
 * icon / intro / sound are keys of studio/catalog.json (icons, intros, jingles).
 * `chore`: a task somebody has to do; such reminders may name a volunteer and keep a streak.
 */
export const MESSAGES = {
  weather:   { icon: "sun",        accent: "#FFD700", priority: 50, duration: 20 },
  fact:      { icon: "bulb",       accent: "#FFD700", priority: 45, duration: 30 },
  joke:      { icon: "laugh",      accent: "#FFB43C", priority: 45, duration: 25 },
  dates:     { icon: "cake",       intro: "fireworks", accent: "#FF64AF", led: "#FF64AF", sound: "fanfare", priority: 55, duration: 25 },
  trash:     { icon: "bin_black",  intro: "truck_black", accent: "#B4B4C8", led: "#6E6E8C", sound: "beep", priority: 55, duration: 25, chore: true },
  recycling: { icon: "bin_yellow", intro: "truck_yellow", accent: "#FFD700", led: "#FFC800", sound: "beep", priority: 55, duration: 25, chore: true },
  dishes:    { icon: "dishes",     intro: "bubbles", accent: "#46D2FF", led: "#46D2FF", sound: "bubbles", priority: 50, duration: 20, chore: true },
  laundry:   { icon: "laundry",    accent: "#46A0FF", led: "#2864FF", priority: 50, duration: 20, chore: true },
  washer:    { icon: "washer",     accent: "#46A0FF", led: "#2864FF", sound: "ding", priority: 50, duration: 20, chore: true },
  quiet:     { icon: "video_call", intro: "hush", accent: "#FF2828", led: "#FF2828", sound: "hush", priority: 60, duration: 20 },
  heating:   { icon: "heating",    intro: "draught", accent: "#FF8C00", led: "#46D2FF", sound: "siren", priority: 60, duration: 20 },
  away:      { icon: "plane",      intro: "plane", accent: "#46D2FF", sound: "liftoff", priority: 50, duration: 20 },
  bedtime:   { icon: "bed",        accent: "#7896FF", led: "#7896FF", priority: 50, duration: 20 },
  homework:  { icon: "pencil",     accent: "#FFD700", led: "#FFD700", priority: 50, duration: 20 },
  plants:    { icon: "plant",      accent: "#50DC78", led: "#50DC78", priority: 50, duration: 20, chore: true },
  pet:       { icon: "paw",        accent: "#FFA050", led: "#FFA050", priority: 50, duration: 20, chore: true },
  table:     { icon: "plate",      accent: "#FFB43C", led: "#FFB43C", sound: "ding", priority: 55, duration: 20, chore: true },
  custom:    { icon: "speech",     accent: WHITE, led: WHITE, sound: "ding", priority: 50, duration: 20 },
};

/** Messages a Home Assistant sensor may trigger (the others need a clock or a text). */
export const SENSOR_MESSAGES = ["quiet", "heating", "washer", "away", "trash", "recycling", "dishes", "laundry",
  "bedtime", "homework", "plants", "pet", "table"];

export const WEATHER_ICONS = {
  sun: "sun", night: "night", partly: "partly_cloudy", cloudy: "cloudy", rain: "rain", showers: "rain",
  storm: "storm", snow: "snow", fog: "fog", wind: "wind", hail: "storm",
};

export const EVENT_ICONS = { birthday: "cake", nameday: "gift", wedding: "heart", event: "bell" };

/** Icons the code asks for by name. */
export const NAMED_ICONS = ["bell", "speech", "bulb", "laugh", "dice", "trophy", "question", "cake", "sun", "pencil", "night"];

// --------------------------------------------------------------------------- settings

const bool = (def) => ({ type: "boolean", default: def });
const int = (def, min, max, step = 1) => ({ type: "integer", default: def, min, max, step });
const str = (def = "", max = 64, more = {}) => ({ type: "string", default: def, max_length: max, ...more });
const pick = (def, values, more = {}) => ({ type: "enum", default: def, options: values, ...more });
const time = (def) => ({ type: "time", default: def });
const group = (fields) => ({ type: "group", fields });

const DAYS = ["all", "weekdays", "weekend", "mon", "tue", "wed", "thu", "fri", "sat", "sun"];
const WEEKS = ["every", "even", "odd"];

// on, message, days, weeks, time, repeat every (min), until
const REMINDERS = [
  [true, "weather", "weekdays", "every", "07:15", 0, "07:15"],
  [true, "weather", "weekend", "every", "09:00", 0, "09:00"],
  [true, "fact", "all", "every", "12:30", 0, "12:30"],
  [true, "dates", "all", "every", "08:00", 0, "08:00"],
  [false, "trash", "mon", "every", "19:30", 30, "22:00"],
  [false, "recycling", "wed", "odd", "19:30", 30, "22:00"],
  [false, "dishes", "all", "every", "20:45", 20, "21:45"],
  [false, "custom", "all", "every", "18:00", 0, "18:00"],
];

// trigger state, message, mode: nothing happens until an entity is filled in
const SENSORS = [
  ["on", "quiet", "hold"],
  ["on", "heating", "once"],
  ["on", "away", "repeat"],
];

function reminder([on, message, days, weeks, at, repeat, until]) {
  return group({
    on: bool(on),
    message: pick(message, Object.keys(MESSAGES), { labels: "messages" }),
    days: pick(days, DAYS),
    weeks: pick(weeks, WEEKS),
    time: time(at),
    repeat: int(repeat, 0, 240, 5),
    until: time(until),
    text: str("", 200),
  });
}

function sensor([state, message, mode]) {
  return group({
    on: bool(true),
    entity: str("", 96),
    state: str(state, 64),
    if_entity: str("", 96),
    if_state: str("", 64),
    message: pick(message, SENSOR_MESSAGES, { labels: "messages" }),
    mode: pick(mode, ["once", "hold", "repeat"]),
    who: str("", 40),
  });
}

function dateSlot() {
  return group({
    name: str("", 40),
    date: str("", 10),
    kind: pick("birthday", Object.keys(EVENT_ICONS)),
  });
}

function numbered(prefix, items) {
  const out = {};
  items.forEach((item, i) => {
    out[`${prefix}${i + 1}`] = item;
  });
  return out;
}

/** The languages of the screens, by their own names (ASCII: the settings screen has no accents either). */
export const LANGUAGE_NAMES = { en: "English", fr: "Francais", de: "Deutsch", es: "Espanol" };

/**
 * The settings tree. Units, clock and date order follow the place by default ("auto").
 * `languages`: the codes of the screens' languages; `language`: the default one.
 */
export function settingsTree(meta, languages = ["en"], language = "en") {
  return {
    general: group({
      language: pick(language, languages, { labels: "languages" }),
      sounds: bool(true),
      intros: bool(true),
      led: bool(true),
      scroll: int(900, 300, 3000, 100),
      wheel: pick("browse", ["browse", "volume"]),
      clock: pick("auto", ["auto", "24", "12"]),
      date_order: pick("auto", ["auto", "dmy", "mdy"]),
      accents: bool(false),
      cuckoo: bool(false),
    }),
    quiet: group({
      on: bool(true),
      start: time("22:30"),
      end: time("07:00"),
      screen: pick("clock", ["clock", "black"]),
      moon: bool(true),
      night_brightness: pick("keep", ["keep", "5", "15", "30", "50"]),
      day_brightness: pick("auto", ["auto", "30", "60", "100"]),
    }),
    home: group({
      mode: pick("alternate", ["alternate", "gallery", "clock"]),
      clock_seconds: int(30, 5, 600, 5),
      temperature: bool(true),
    }),
    gallery: group({
      minutes: int(5, 1, 60),
      labels: pick("before", ["before", "quiz", "off"]),
      jokes: bool(true),
      beeps: bool(true),
      transition: pick("random", ["random", "curtain", "dissolve", "iris", "none"]),
      room1: bool(true),
      room2: bool(true),
      room3: bool(true),
      room4: bool(true),
      room5: bool(true),
      room7: bool(true),
      room8: bool(true),
      after_dark: pick("no", ["no", "evening", "yes"]),
    }),
    weather: group({
      // "auto": the BUSY Bar's own weather service places the bar by its address; no coordinates
      // may go with it (the firmware refuses such a default)
      place: { type: "geolocation", default: { mode: "auto", name: meta.place_auto } },
      units: pick("auto", ["auto", "c_kmh", "c_mph", "f_mph"]),
      chart: bool(true),
      outfit: bool(true),
      sun: bool(true),
    }),
    household: group({
      names: str("", 120),
      volunteer: bool(true),
      streaks: bool(true),
    }),
    reminders: group(numbered("r", REMINDERS.map(reminder))),
    dates: group({
      notify: pick("7_1_0", ["7_1_0", "1_0", "0", "14_7_1_0"]),
      almanac: bool(true),
      ...numbered("d", Array.from({ length: 8 }, dateSlot)),
    }),
    ha: group({
      url: str("", 120),
      token: str("", 255, { sensitive: true }),
      poll: int(30, 10, 600, 5),
      every: int(60, 5, 720, 5),
      board: str("", 96),
      calendar: str("", 96),
      todo: str("", 96),
      back: str("", 96),
      ...numbered("s", SENSORS.map(sensor)),
    }),
  };
}

/** "reminders.r3.days" -> ["reminders.r*.days", "3"]: numbered slots share their labels. */
export function labelPath(path) {
  let n = "";
  const wild = path.replace(/(^|\.)([rds])(\d+)(?=\.|$|=|\?)/, (_m, dot, letter, digits) => {
    n = digits;
    return `${dot}${letter}*`;
  });
  return [wild, n];
}

/** Every label key a locale must provide for the tree. */
export function labelKeys(tree, prefix = "", out = new Set()) {
  for (const [key, field] of Object.entries(tree)) {
    const [path] = labelPath(prefix ? `${prefix}.${key}` : key);
    out.add(path);
    if (field.type === "group") labelKeys(field.fields, prefix ? `${prefix}.${key}` : key, out);
    else if (field.type === "enum" && !field.labels) for (const v of field.options) out.add(`${path}=${v}`);
  }
  return out;
}

export function defaultsOf(tree) {
  const out = {};
  for (const [key, field] of Object.entries(tree)) out[key] = field.type === "group" ? defaultsOf(field.fields) : field.default;
  return out;
}

export function countFields(tree) {
  let n = 0;
  for (const field of Object.values(tree)) n += field.type === "group" ? countFields(field.fields) : 1;
  return n;
}
