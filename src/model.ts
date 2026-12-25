// The shapes of what tools/build.mjs writes into src/generated/, and of what src/i18n.ts makes of it.

/** How a message looks and sounds, whatever the language. */
export interface MessageLook {
  key: string;
  icon: string;
  intro: string;
  intro_ms: number;
  accent: string;
  color: string;
  led: string;
  sound: string;
  priority: number;
  duration: number;
  /** A task somebody has to do: may name a volunteer, and keeps a streak. */
  chore: boolean;
}

export interface MessageDef extends MessageLook {
  title: string;
  variants: string[];
}

/** A work of the gallery, whatever the language. */
export interface Work {
  key: string;
  /** 1 to 5; 6 is the after-dark room, 7 the night shift, 8 the new acquisitions. */
  room: number;
  /** Hangs only at night, from sunset to sunrise. */
  night?: boolean;
  /** Category: painting, print, sculpture... */
  kind: string;
  /** Icon of the category, shown on the museum label. */
  cat: string;
  path: string;
  /** A guided tour: how long each of its shots lasts (ms). Shot 0 is `path`, shot i the same name with _i. */
  shots?: number[];
  /** A work of room 8, drawn by the app from its own files (`path` is empty). */
  film?: Film;
}

/** A guided tour that came from the network: where its files are, and what they hold. */
export interface Film {
  dir: string;
  /** Where each tile of a frame goes: x, y, width, height. */
  tiles: [number, number, number, number][];
  /** Each shot: how long it lasts (ms), its first file, how many files. */
  shots: [number, number, number][];
}

/** What a museum label says. */
export interface WorkWords {
  title: string;
  by: string;
  jokes: string[];
}

export interface ArtDef extends Work, WorkWords {}

export interface WeatherGroup {
  icon: string;
  label: string;
  comments: string[];
}

export interface EventBank {
  icon: string;
  today: string[];
  tomorrow: string[];
  later: string[];
}

export interface Habits {
  clock: string;
  units: string;
  date_order: string;
}

/** One language, as src/generated/lang_*.ts holds it (a JSON text). */
export interface Pack {
  locale: LocaleData;
  translit: Record<string, string>;
  messages: Record<string, { title: string; variants: string[] }>;
  weather: Record<string, { label: string; comments: string[] }>;
  events: Record<string, { today: string[]; tomorrow: string[]; later: string[] }>;
  works: Record<string, WorkWords>;
  place: { name: string; lat: number; lon: number };
  habits: Habits;
}

export interface Overlay {
  path: string;
  ms: number;
}

export interface LocaleData {
  code: string;
  format: {
    days: string[];
    days_short: string[];
    months: string[];
    months_short: string[];
    date: string;
    date_mdy: string;
    time24: string;
    time24_hour: string;
    time12: string;
    time12_hour: string;
    am: string;
    pm: string;
    today: string;
    tomorrow: string;
    on_weekday: string;
    on_date: string;
    on_date_mdy: string;
  };
  ui: {
    done: string;
    done_streak: string;
    quit: string;
    volume: string;
    muted: string;
    upcoming: string;
    nothing: string;
    today_short: string;
    tomorrow_short: string;
    in_days: string;
    cuckoo: string;
    board: string;
    quiz_title: string;
    quiz: string[];
    answer: string;
    draw_title: string;
    draw_wait: string[];
    draw: string[];
    draw_empty: string;
    volunteer: string[];
    streak_title: string;
    streak: string[];
    no_dates: string;
    weather_wait: string;
    weather_down: string;
    welcome: string;
    tour_title: string;
    tour_start: string[];
    tour_end: string[];
    demo_board: string;
    demo_name: string;
    demo_birthday: string;
    agenda_title: string;
    todo_title: string;
    todo_empty: string;
    room: string;
    rooms: Record<string, string>;
    cats: Record<string, string>;
    key_browse: string;
    key_volume: string;
    key_next: string;
    key_done: string;
    key_skip: string;
    key_info: string;
    key_tour: string;
  };
  status: {
    weather_at: string;
    weather_down: string;
    weather_wait: string;
    ha_off: string;
    ha_err: string;
    ha_ok: string;
    ha_wait: string;
    defaults: string;
    screen: string;
  };
  weather: {
    rain_later: string[];
    snow_later: string[];
    frost: string[];
    heat: string[];
    warm: string[];
    now: string;
    range: string;
    at: string;
    at_tomorrow: string;
    rain: string;
    snow: string;
    span: string;
    span_one: string;
    span_tomorrow: string;
    mm: string;
    then: string;
    dry: string;
    wind: string;
    frost_at: string;
    sunrise: string;
    sunset: string;
    kmh: string;
    mph: string;
    outfit: {
      freezing: string[];
      cold: string[];
      cool: string[];
      mild: string[];
      warm: string[];
      hot: string[];
      rain: string[];
      wind: string[];
    };
  };
  event_titles: { countdown: string; birthday: string; nameday: string; today: string };
  fact_intros: string[];
  facts: string[];
  jokes: string[];
  /** "MM-DD", or friday13, monday, friday, full_moon. */
  almanac: Record<string, string[]>;
}
