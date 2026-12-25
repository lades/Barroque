# The studio

Every picture and every sound of Barroque is made here, by code. Most works are guided tours of a
reproduction kept in `sources/` (free of conditions, see [sources/CREDITS.md](sources/CREDITS.md));
the rest are drawn LED by LED. Sounds are synthesised: no sample. The app ships what the studio
writes, and those files are committed, so you only need the studio to change a work or add one.

```sh
cd studio
pip install -r requirements.txt       # Pillow and NumPy
python -m barroque_studio lint          # composition of every work: rule of thirds, glare
python -m barroque_studio export        # write src/animations, src/sounds, the app icons, catalog.json
python -m barroque_studio preview       # refresh the pictures in docs/
python -m barroque_studio site ../site  # room 8: the web site the bars read, from acquisitions/
```

![Icons](../docs/icons.png)

## What is where

| File | What |
| --- | --- |
| `barroque_studio/draw.py` | The drawing helpers and `Art`, the description of a gallery work |
| `barroque_studio/rooms/` | The gallery, one file per room: `masters1`, `masters2`, `legends`, `views`, `world`, `after_dark`, `night_shift` |
| `barroque_studio/rooms/tours.py` | The points of interest of each guided tour |
| `barroque_studio/photo.py` | The guided tours: a camera over a reproduction, averaged down to the LEDs |
| `sources/` | The reproductions the tours are made from, and their credits |
| `barroque_studio/icons.py` | 16x16 animated icons (messages, weather) and the full-screen intros |
| `barroque_studio/cartel_icons.py` | The icon of each category, shown on the museum label |
| `barroque_studio/overlays.py` | Transitions: curtain, dissolve, iris (animations with transparency) |
| `barroque_studio/sounds.py` | Jingles and the 32 gallery beeps, synthesised |
| `barroque_studio/compose.py` | The composition check |
| `barroque_studio/anim.py` | The BUSY Bar animation format: writer, and a reader with the firmware's checks |
| `barroque_studio/export.py` | Writes everything, and `catalog.json`, which tells the build what exists |
| `barroque_studio/site.py` | Room 8, the new acquisitions: tours published as a web site rather than packaged |
| `site/index.html` | The page of that site: it plays the very files the bars play |
| `barroque_studio/preview.py` | The pictures of the documentation |

Texts are not here: titles and remarks live in `locales/*/gallery.json`.

## Guided tours

A painting reduced whole to 72 by 16 LEDs keeps little but its colours. So the tour moves a camera
over the reproduction, the way a visitor's eye does. A tour is a handful of shots, and every shot
opens on the whole width of the picture (at the height of the subject, held 2.5 s) and comes back
to it, so the app can play them in any order; it shuffles them, every shot before any comes back.
In between, a shot is one of:

- a **scan**: the whole width travels from the top of the picture to the bottom, or back up;
- a **dive** to one point of interest and back: straight there, or along the whole width first, or
  zooming in where it stands and sliding to the detail; out again directly or by the whole width;
- a **glide**: one detail, then a slow travel to the next, sometimes stepping back on the way.

Which movement goes with which detail is drawn once, at random, from the work's key: the same
picture always gets the same shots. The Mona Lisa: a scan, a glide from the eyes to the smile, a
dive to her hands.

```python
TOURS = {
    # (x, y, width of the window), as fractions of the picture
    "mona_lisa": {"pois": [(0.452, 0.233, 0.268), (0.447, 0.31, 0.268), (0.416, 0.796, 0.395),
                           (0.354, 0.871, 0.395)], "sat": 1.1},
}
```

Each LED is the average of the part of the photograph beneath it (in linear light, from a few
dozen samples), sharpened at the scale of the LEDs. The tones are then stretched on luminance
only, between percentiles of what the window shows, so that the strip keeps the contrast of the
original whatever the camera looks at; hues are kept. The camera eases in and out, the zoom is
interpolated geometrically, and the tones follow the camera. Tours play at 8 frames a second, a
move taking 1.5 to 3.5 s and a scan up to 7 s. While the camera moves, a LED that would change by 8
or less (out of 255) keeps its value: the animations carry only the pixels that do change, a third
fewer, and every view the camera stops on stays exact. A picture more than 4.5 times wider than
tall (a scroll, a panel of the Water Lilies) has the whole height instead of the whole width, and
its scan is a pan. A plate of photographs side by side (Muybridge's horse) can also be played as a
film, frame after frame.

`sources/` holds each reproduction at about 1200 pixels: enough for the closest detail, small
enough to commit. A work whose key has an entry in `TOURS` and a picture in `sources/` is a tour;
any other is drawn. A work that exists only as a photograph (Einstein's tongue) is declared with
`needs_photo`, which says so if its picture is missing. Each shot is its own animation:
`a_<key>.anim`, then `a_<key>_1.anim` and so on; the catalogue lists their durations.

## Drawing for 72 by 16 LEDs

A work is a function that returns one image per frame, and a line that says how to play it:

```python
def red_fuji(f: int = 0):
    img, _ = canvas()
    vgrad(img, (36, 74, 150), (120, 160, 205), 0, 15)        # the sky
    ...
    return img

ARTS = [
    Art("red_fuji", anime(red_fuji, 9), fps=2, cat="print", focus=(48, 4)),
]
```

- `static(fn)` for a still, `anime(fn, n, holds)` for a loop of `n` frames, `scroll(...)` for a slow
  pan across a canvas larger than the screen.
- Helpers: `put`, `rect`, `line`, `poly`, `disk`, `ellipse`, `vgrad`, `hgrad`, `glow`, `sprite` (a
  drawing written as rows of letters), `speckle`, `stars`, and `sheet` / `stamp` to draw a subject
  on its own layer and place it where the composition wants it.
- **Black is an LED switched off**: the deepest colour there is, and the cheapest. Use it.
- **A wall of lit LEDs dazzles.** Works whose brightest 40 % of LEDs exceed a set level are toned
  down automatically at export (`exposure` overrides it).
- Few frames per second go a long way: most works run at 2 to 6.

## Composition

For the drawn works. (A guided tour is framed by its points of interest, and counts as a pan.)

The strip is 4.5 times wider than tall, so it is the vertical thirds that matter: x = 24 and x = 48.

![Works with the thirds grid](../docs/thirds.png)

Each `Art` declares its `focus`, the point the eye should land on. `lint` compares it with the
thirds (5 pixels of tolerance) and with where the eye is actually pulled: pixels that stand out
from their own row, since a strip is mostly bands of sky, sea and ground, plus pixels that move.
A declared focus far from the measured one is reported, as is a picture that is too bright.

Three ways out, to be used when they are true:

| Flag | Meaning | Example |
| --- | --- | --- |
| `centered=True` | The symmetry is the point | Chambord, the tribute to Jean Moulin |
| `allover=True` | No single subject | a field, a sky |
| `pan=True` | The picture moves across the screen | every guided tour |

Leave the subject room on the side it looks, walks or points towards.

## Formats

- **Animations** (`.anim`): the firmware's `bicycle1` container, 34-byte header, one section, frames
  stored as "everything", "nothing changed" or "a bitmap of the pixels that changed, then those
  pixels". BGR888, or BGRA8888 for transitions. Every file written is read back with the checks of
  the firmware's loader and compared frame by frame.
- **Sounds** (`.snd`): raw PCM, signed 16-bit little-endian, mono, 44.1 kHz.
- **App icons**: the Mona Lisa in a gilded frame, 8x8 in colour for the front display, 11x11 in grey for
  the back one. Drawn by hand: a photograph averaged down to 6x6 is only blobs.

The export is deterministic: running it twice gives identical files, which is what lets the CI check
that the committed assets match the drawings.
