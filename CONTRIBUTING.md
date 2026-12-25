# Contributing

Translations, jokes, works of art and bug reports are all welcome. Everything below can be checked
on a computer: no BUSY Bar is needed to contribute.

```sh
npm install
npm test          # locales, types, every package, and a simulated week on each
```

## The tone

Deadpan, kind, short. The joke is on bins, Mondays and the weather, never on people. Nothing about
politics, religion or anyone's body. The one tribute in the gallery carries no remark, and that is
on purpose. A reminder is read many times by the same household: a line should still be bearable
the twentieth time. When in doubt, cut.

## Adding a language

1. Copy `locales/en` to `locales/<code>` (`it`, `nl`, `pt`...).
2. Translate the three files:
   - `app.json`: messages, weather, facts, jokes, the almanac and how dates and times are written;
   - `gallery.json`: titles, artists and the remarks on the museum labels;
   - `settings.json`: the Settings screen.
3. Give the language its own name in `LANGUAGE_NAMES` (`tools/model.mjs`), in plain letters.
4. `npm run check` tells you what is missing, unknown or cannot be displayed.
5. `npm run build` then `node tools/simulate.mjs --locale <code> --verbose` shows the texts as the
   device will draw them. `node tools/build.mjs --settings <code>` builds a package whose settings
   screen is in your language.
6. Every language shipped costs about 20 KiB of heap: check the total in the emulator (below).

Rules of the road:

- **Translate the idea, not the words.** A pun that does not survive the trip is replaced by one
  that works in your language. The facts must be true; the jokes must be yours.
- **Placeholders** such as `{who}`, `{back}` or `{name}` may be moved or left out, never invented:
  a text may only use the placeholders its English counterpart uses. Offer at least one variant
  without `{who}` and `{back}`: it is the one shown when nobody filled them in.
- **`meta`** sets what goes with the language: the name of "current location", the city used when
  the bar cannot be placed, and the habits (12 or 24 hours, units, date order) used until the
  place is known.
- **`format`** holds the grammar of dates and times: `"time24": "{h}h{mm}"` gives *19h30*,
  `"on_weekday": "am {weekday}"` gives *am Donnerstag*.
- **The almanac is yours**: keys are `MM-DD`, plus `monday`, `friday`, `friday13` and `full_moon`.
  Put in the days your country smiles at, drop the others.
- **Write properly, with accents.** The display cannot draw them yet, so texts are folded to ASCII
  on the way out. If your language has a habit for that (German *ue*, *ss*), say so in `translit`.
  A replacement of several letters follows the case of its neighbours (*MÜLL* gives *MUELL*).
- **Titles** live in a box 54 pixels wide. The check warns when one will have to scroll.
- A key you leave out falls back to English, and the check says so.

## Adding or changing a message

- How a message looks and sounds (icon, intro, colours, jingle, priority) is in `tools/model.mjs`.
- What it says is in every `locales/*/app.json`, under `messages`.
- A new icon is drawn in `studio/barroque_studio/icons.py` (see below).
- Changing the shape of the settings means bumping `SETTINGS_VERSION` in `tools/model.mjs`: the
  device then forgets the stored values. Avoid it when a new optional field will do.

## Adding a work of art

The studio is described in [studio/README.md](studio/README.md). In short:

1. Give it a line in `ARTS` in one of `studio/barroque_studio/rooms/*.py`. Then either:
   - **a guided tour**: put a reproduction, about 1200 pixels on its long side, in
     `studio/sources/<key>.jpg`, add its file, licence and author to `studio/sources/CREDITS.md`,
     and list its points of interest in `studio/barroque_studio/rooms/tours.py`:
     ```python
     "red_fuji": {"pois": [(0.75, 0.28, 0.35), (0.6, 0.6, 0.4), (0.3, 0.12, 0.4)]},
     ```
   - or **a drawing**: a function that returns a 72x16 image for frame `f`, and where the eye
     should land:
     ```python
     Art("lighthouse", lighthouse, fps=6, cat="monument", focus=(24, 5)),
     ```
2. `python -m barroque_studio lint` checks the composition (rule of thirds, glare). A drawn subject
   belongs on a third (x = 24 or 48) unless the work is symmetrical (`centered=True`), has no
   single subject (`allover=True`) or is a pan (`pan=True`, as every tour is).
3. `python -m barroque_studio export` writes the assets and the catalogue; commit them.
4. Add its title, artist and two remarks to **every** `locales/*/gallery.json`.
5. `python -m barroque_studio preview` refreshes the pictures of the documentation.

A work can also go to **room 8** without a new version of the app: see
[acquisitions/README.md](acquisitions/README.md).

Only works in the public domain, or scenes of your own. No trademarks, no living artists. A
reproduction must itself be free of conditions: public domain, CC0 or given for any use (a faithful
photograph of a 2D work in the public domain is in the public domain).

## Code

- TypeScript, strict; `npm run typecheck`. Comments say why, not what.
- The app has 512 KiB of heap for everything, texts included. After adding texts or works, run it
  in the [BUSY Bar Emulator](https://github.com/busy-app/busybar-emulator): its state
  (`GET /_emu/state` on its address) gives the heap's peak. `tools/heap.mjs` does the same under a
  bare JerryScript build, for a whole simulated day, and complains above 70 %.
- The engine keeps every string of the script in memory. The languages are therefore shipped
  squeezed (`tools/squeeze.mjs`: a dictionary the languages share) and cut into pieces of 3 KB,
  opened one at a time by `src/i18n.ts`; only the language in use becomes objects.
- The runtime is JerryScript: no DOM, no `AbortController` to rely on, no dynamic `import()`;
  `fetch`, timers and `localStorage`. Keep allocations small and requests sequential.
- The back display is 160x80 in grey; its right-hand 12 pixels belong to the firmware's status
  bar. The tiny font lacks most letters: write on it in small, normal or bold.
- `src/generated/` and `src/appmeta/settings.json` / `manifest.json` are written by
  `node tools/build.mjs --generate` and committed: the Apps Catalog builds with a plain
  `busy-cli build`, without running any script. CI checks they are up to date.
- A change in behaviour comes with a check in `tools/simulate.mjs`.
- Flash memory wears: the app writes to storage only when someone presses OK on a reminder.

## Reporting a problem

Say which version (*Coming up*, OK held, shows it at the end of the line, e.g. `v1.0.0 en`),
the firmware version, and what *Coming up* says about the weather, Home Assistant and the settings.
