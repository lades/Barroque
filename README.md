# Barroque

[![Free. Spend your money elsewhere](https://img.shields.io/badge/free-spend%20your%20money%20elsewhere-c8102e?style=for-the-badge)](#your-money)

**The museum of modest art.** 89 masterpieces on the 72 × 16 pixels of the BUSY Bar, most of them
as a guided tour: the whole, then the details, the way the eye goes over a painting. With a museum
label, a deadpan remark and a little beep for each. Between two works,
the museum staff makes announcements: the bins, the weather, birthdays, whose turn it is to do
the dishes. It runs on the BUSY Bar itself: no server, no account, nothing to install elsewhere.

![The Mona Lisa on 72x16 LEDs: the face, the eyes, the smile, the hands](docs/mona_lisa.gif)

Front for the room, back for you: while a work hangs on the front, the back display carries its
full label.

![Pale Blue Dot: the label on the front, the full label and remark on the back](docs/both-displays.png)

Hold **START** for the guided tour: one of everything, with made-up names, nothing to set up.

The screens speak **English, French, German or Spanish**: one setting, no reinstall.

Made with AI, from the first byte to the last joke: [details](#made-with-ai).

## The collection

![Every work of the gallery](docs/gallery.png)

| Room | What hangs there |
| --- | --- |
| 1, 2 | Paintings: Hokusai, Leonardo (the Mona Lisa, from her eyes to her hands), Van Gogh, Vermeer, Monet, Klimt, Bruegel, Mondrian... |
| 3 | Legends: sculpture, cinema, photography (Einstein sticks out his tongue), posters, Lascaux, the Bayeux Tapestry |
| 4 | Views: aurora, geyser, a lighthouse in a storm, Saturn, a whale at lunchtime... |
| 5 | Around the world: the Frolicking Animals scrolls, Five Oxen, the Meidum geese, the Taj Mahal, the moai, Catrina, a Pompeii mosaic, the Pale Blue Dot... |
| 6 | After dark: cheeky, never explicit. Closed unless you open it, and then possibly only in the evening |
| 7 | Night shift: Devil Eyes, Eyes in the Woods, Lights Out. Open from sunset to sunrise only, when one work in three is theirs |
| 8 | New acquisitions: works that arrive from [the museum's web site](https://lades.github.io/Barroque/), without a new version of the app |

A whole painting squeezed into 72 × 16 LEDs keeps little but its colours, so the gallery moves a
camera over a reproduction instead, in shots that the app shuffles: each one opens on the whole
width of the picture and comes back to it, and in between scans it from top to bottom, dives to a
detail, or glides slowly from one detail to the next. Each LED is the average of the photograph
beneath it, and the tones are stretched to keep the contrast of the original. A scroll or a panel
wider than the strip is panned; Muybridge's horse gallops through his plate, photograph after
photograph. The [studio](studio/README.md) does all this in Python.

![The stops of the Mona Lisa tour](docs/tour.png)

The reproductions are free of conditions: in the public domain, under CC0 or given away (photographs
of paintings, NASA and National Park Service pictures, photographers' gifts): the list, with authors
and links, is in [studio/sources/CREDITS.md](studio/sources/CREDITS.md). A few works without a free
photograph, and the scenes of our own, are drawn LED by LED. The gallery can also be played as a
**quiz**: the work first, the answer later.

### Room 8: new acquisitions

A photograph and a small card dropped into [acquisitions/](acquisitions/README.md) become a guided
tour on every BUSY Bar with room 8 open, by the next morning. GitHub makes the tour and publishes
it as a [static site](https://lades.github.io/Barroque/); the bar reads the list when the app
starts, then once a night, fetches what it lacks in small pieces, and takes down what is no longer
listed. It shows 24 works at most, the newest. It needs firmware 1.4.1; an older one leaves the
room empty.

The BUSY Bar plays animations from the installed package only, so the app draws these works
itself, eight frames a second, each made of four tiles of 32 colours. Only pictures and words come
from the site, never code.

### Composition: the rule of thirds on a strip

The screen is four and a half times wider than tall. A subject parked dead centre leaves two idle
halves; on a third it gets room to look, walk or point into. The drawn works declare where the eye
should land, and a linter measures where it actually does (contrast with the row, plus motion):

![Works with the thirds grid](docs/thirds.png)

```
$ python -m barroque_studio lint
89 works: 8 on a third, 2 centred on purpose, 0 without a single subject, 79 panning, 0 to fix
```

Symmetrical works (Chambord) say so and stay centred. The tours count as pans. The linter also
flags pictures that would dazzle: too many bright LEDs at once; on a tour, each frame is toned
down as needed.

## The announcements

- **Reminders** (8 slots): bins, recycling (every other week if need be), dishes, laundry,
  bedtime, homework, plants, the pet's dinner, laying the table, or your own text. Each has its
  icon, its jingle, sometimes a full-screen intro (the bin lorry drives in), and half a dozen ways
  of saying it: *"Bins don't take themselves out. We checked."* A reminder can nag every N minutes
  until a given time. **OK** means *done*, and the nagging stops for the day.
- **A volunteer and a streak.** Give it the first names of the household and chore reminders name
  whose turn it is. Chores done several scheduled days running earn a count, and now and then a trophy.
- **Weather**, with nothing to fill in: the bar is placed by BUSY's own weather service, then
  [Open-Meteo](https://open-meteo.com/) gives the detail. A 24-hour chart, then rain spans,
  wind, frost, sunrise or sunset, and a closing line: a remark or the dress code
  (*"Dress code: the big coat. Yes, that one."*). Clock, dates and units follow the place:
  a bar in Chicago gets 12 hours and °F without being told.
- **Birthdays and dates** (8 slots): a week before, the day before, on the day (with the age if
  the year is given), fireworks and a fanfare on the day itself.
- **The line of the day**: Friday the 13th, the full moon (computed), Pi Day, Mondays.
- **START** goes round: weather, a fun fact, a joke, the dates, the to-do list, *who does it?*
  (a name drawn at random, with suspense), what is coming up.
- **Quiet hours**: no message, no sound, a dimmed clock with the phase of the Moon.

![The clock: time, date and weather on the front, what is coming up on the back](docs/both-clock.png)

## Buttons

| Button | What it does |
| --- | --- |
| Wheel | Browses: the next or the previous work; in a message, its screens. Can be set to the volume instead |
| OK | During a reminder: *Done!* Otherwise: next |
| START | Round and round: weather, fact, joke, dates, to-do list, the draw, coming up |
| START, held | The guided tour |
| OK, held | *Coming up*: the next reminders and events, and how weather and Home Assistant are doing |
| BACK | Skips the current message. On the gallery, twice: leaves |

## What it changes on the bar

- **The notification light** (General > *Notification light*, on by default) flashes once, in the
  colour of the message: when a scheduled reminder comes up or nags again (not the weather, fun
  fact and joke), for a birthday or date on the day itself, when a Home Assistant sensor message is
  shown (not *Someone is away*, nor sensors displayed *For as long as it is true*), when something
  new appears on the message board, and during the guided tour. Never during quiet hours.
- **The brightness**, only if you ask (Quiet hours > *Brightness at night*, off by default): the
  night value during quiet hours, *Brightness by day* (automatic by default) the rest of the time.
  Set when the app starts, when quiet hours start or end, and when these settings change; the last
  value stays after you leave the app.
- **The volume**, if the wheel is set to *Sets the volume*: it stays as set after you leave the app.

## Home Assistant (optional)

1. In Home Assistant: your profile, Security, *Long-lived access tokens*, create one.
2. In the app's settings: the address (prefer the IP address, e.g. `http://192.0.2.10:8123`) and the token.
3. Then any of these:
   - **Sensors** (3): an entity, the state that triggers (`on`; several: `on,open`; all but: `!off`),
     an optional condition (*only if* `climate.home` *is* `heat`), a message, and how long it stays:
     once, for as long as it is true, or every so often. *"Who is it about?"* names the person in
     messages such as *Sam is on a call*.
   - **Message board**: an `input_text` entity. Whatever an automation writes there is shown once:
     `Dinner at 8`, or `Pizza | Dinner at 8` for a title of your own.
   - **Family calendar**: a `calendar` entity. Today's events join the morning announcements, and
     *Coming up* lists the next ones.
   - **To-do list**: a `todo` entity (the shopping list). START shows what is left on it.
   - **Your own texts** may quote a state: `{ha:sensor.living_room_temperature}`, with `|round`,
     `|name`, and for dates `|day` (*on Thursday*) or `|time`.
4. When a chore is marked done, Home Assistant receives the event `barroque_done`, with the
   message, who was named and the streak:

```yaml
automation:
  - alias: "Bins out: lights off in the garage"
    trigger:
      - platform: event
        event_type: barroque_done
        event_data:
          message: trash
    action:
      - service: light.turn_off
        target:
          entity_id: light.garage
```

The app asks Home Assistant every 30 seconds by default; a BUSY Bar app cannot be called.

## Privacy

Barroque keeps nothing about you anywhere but on the BUSY Bar.

- **Weather**: with *Current location*, the BUSY Bar asks BUSY's weather service, which places it
  by its internet address. The rounded coordinates then go to Open-Meteo for the forecast. With a
  place set in the settings, only Open-Meteo is asked.
- **Home Assistant**: the bar talks to your Home Assistant on your network, with your token,
  and to nothing else.
- **Room 8**: when the app starts and then once a night, the bar reads `lades.github.io`, a static
  site hosted by GitHub, which sees the bar's internet address as any web site does
  ([GitHub's privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)).
  Nothing else is sent: no identifier, no setting. *Gallery, Room 8* switched off, the bar no
  longer asks.
- **On the bar**: today's *done*, the streaks and whether the welcome was shown, and
  the works of room 8. That is all.

## Installing

From the BUSY Bar's Apps Catalog, or with the package of a [release](../../releases):

```sh
npx -p @busy-app/cli busy-cli app install com.canett.barroque.tgz                    # over USB
npx -p @busy-app/cli busy-cli app install com.canett.barroque.tgz --addr <ip> --password <password>
```

Then: selector on **APPS**, *Barroque*, OK. Settings are in the BUSY Bar web interface (Apps,
Barroque); the app reads them again every five minutes. *General, Language* sets the language of
the screens. The settings screen itself is in English, since the BUSY Bar shows it as the package
wrote it; `node tools/build.mjs --settings fr` builds a package with French settings.

The texts on screen are written with accents and folded to plain letters on the way: the fonts of
current firmware draw ASCII and the degree sign only. If a later firmware draws more, switch
*Accented letters* on.

## Building and testing

```sh
npm install
npm test                         # locales, types, the package, and a simulated week in each language
npm run build                    # dist/com.canett.barroque.tgz
npx busy-cli app install dist/com.canett.barroque.tgz --addr 127.0.0.1:8640   # the BUSY Bar Emulator
```

Node.js 22.6 or later. `src/generated/` and `src/appmeta/` are written by `tools/build.mjs` and
committed, so that a plain `busy-cli build` works, as the Apps Catalog does it. Python is only
needed to change the pictures and sounds (see [studio/README.md](studio/README.md)).

| Where | What |
| --- | --- |
| `src/` | The app (TypeScript). `main.ts` runs the show, `content.ts` builds each screen, `screens.ts` lays out the front, `back.ts` the back, `display.ts` sends only what changed, `i18n.ts` opens the language in use |
| `locales/<code>/` | Every word: `app.json` (messages, weather, facts, jokes, almanac), `gallery.json` (titles and remarks), `settings.json` (the settings screen) |
| `tools/model.mjs` | What does not depend on the language: how each message looks and sounds, the shape of the settings |
| `tools/build.mjs` | Checks the locales, writes the generated sources, runs `busy-cli` |
| `tools/squeeze.mjs` | Packs the four languages with a shared dictionary, so that they fit in memory |
| `tools/simulate.mjs` | A fake BUSY Bar, BUSY weather, Open-Meteo and Home Assistant, a web site for room 8, and more than a week in a few seconds: 96 checks |
| `tools/heap.mjs` | The same day under a bare JerryScript, with its memory statistics |
| `src/acquisitions.ts`, `src/film.ts` | Room 8: fetching its works, and playing them |
| `acquisitions/` | The works of room 8: a photograph and a card each |
| `studio/` | The drawing and sound studio: pictures, icons, jingles, the composition linter |
| `screenshots/` | Taken in the BUSY Bar Emulator, for the catalog |

Tested in the [BUSY Bar Emulator](https://github.com/busy-app/busybar-emulator) on firmware 1.5.1:
about 320 KiB of the 512 KiB an app may use, 410 KiB at most while a work of room 8 plays and
another arrives, four languages included (each costs about 20 KiB;
`node tools/build.mjs --languages en,fr` ships fewer).

## Made with AI

Barroque was vibe-coded, and says so. The author described what he wanted; Claude, Anthropic's
AI, wrote every line of code, the studio that turns free reproductions of the works into guided
tours (and chose what each tour stops on), drew the rest, composed the jingles and wrote the texts
in four languages. The author's share: the idea, the
choices, the name, the tone, and a great many "no, funnier".

Read the code accordingly: it was generated, then checked by machines (80 checks over a simulated
week in each language, the official BUSY Bar Emulator, a composition linter) rather than written
line by line by a human. Bug reports are welcome, especially from humans. The pull request to the
Apps Catalog declares the app fully AI-generated.

## Your money

Keep it. Barroque is free, will stay free, and offers no way to pay its author: he already owns a
BUSY Bar, and 89 masterpieces to put on it. Even the Sponsor button at the top of this page leads
elsewhere.

If you really must spend it, these will make better use of it than any museum gift shop:

- the [International Committee of the Red Cross](https://www.icrc.org/en/donate), for people caught up in war;
- [Médecins Sans Frontières](https://www.msf.org/donate), for medical care where it is most needed;
- the [Restos du Cœur](https://www.restosducoeur.org), in France: free meals, founded in 1985 by a comedian, Coluche.
  The right address for money a joke app made you feel like spending.

None of them has anything to do with this project, and not a cent passes through it.

## Credits and licence

Code, drawings, sounds and texts: [MIT](LICENSE). The guided tours are made from reproductions in
the public domain, under CC0 or given away for any use, listed with their authors in
[studio/sources/CREDITS.md](studio/sources/CREDITS.md). Weather data by
[Open-Meteo](https://open-meteo.com/) (CC BY 4.0). An independent project, not affiliated with
the makers of the BUSY Bar.
