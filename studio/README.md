# The studio

Every picture and every sound of Barroque is made here, by code: no image file, no sample. The app
ships what the studio writes, and those files are committed, so you only need the studio to change
a drawing or add one.

```sh
cd studio
pip install -r requirements.txt       # Pillow, nothing else
python -m barroque_studio lint          # composition of every work: rule of thirds, glare
python -m barroque_studio export        # write src/animations, src/sounds, the app icons, catalog.json
python -m barroque_studio preview       # refresh the pictures in docs/
```

![Icons](../docs/icons.png)

## What is where

| File | What |
| --- | --- |
| `barroque_studio/draw.py` | The drawing helpers and `Art`, the description of a gallery work |
| `barroque_studio/rooms/` | The gallery, one file per room: `masters1`, `masters2`, `legends`, `views`, `world`, `after_dark` |
| `barroque_studio/icons.py` | 16x16 animated icons (messages, weather) and the full-screen intros |
| `barroque_studio/cartel_icons.py` | The icon of each category, shown on the museum label |
| `barroque_studio/overlays.py` | Transitions: curtain, dissolve, iris (animations with transparency) |
| `barroque_studio/sounds.py` | Jingles and the 32 gallery beeps, synthesised |
| `barroque_studio/compose.py` | The composition check |
| `barroque_studio/anim.py` | The BUSY Bar animation format: writer, and a reader with the firmware's checks |
| `barroque_studio/export.py` | Writes everything, and `catalog.json`, which tells the build what exists |
| `barroque_studio/preview.py` | The pictures of the documentation |

Texts are not here: titles and remarks live in `locales/*/gallery.json`.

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

The strip is 4.5 times wider than tall, so it is the vertical thirds that matter: x = 24 and x = 48.

![Works with the thirds grid](../docs/thirds.png)

Each `Art` declares its `focus`, the point the eye should land on. `lint` compares it with the
thirds (5 pixels of tolerance) and with where the eye is actually pulled: pixels that stand out
from their own row, since a strip is mostly bands of sky, sea and ground, plus pixels that move.
A declared focus far from the measured one is reported, as is a picture that is too bright.

Three ways out, to be used when they are true:

| Flag | Meaning | Example |
| --- | --- | --- |
| `centered=True` | The symmetry is the point | Taj Mahal, The Last Supper, Black Square |
| `allover=True` | No single subject | the aurora, a Mondrian grid |
| `pan=True` | The picture moves across the screen | Water Lilies, the Bayeux Tapestry, the Frolicking Animals |

Leave the subject room on the side it looks, walks or points towards.

## Formats

- **Animations** (`.anim`): the firmware's `bicycle1` container, 34-byte header, one section, frames
  stored as "everything", "nothing changed" or "a bitmap of the pixels that changed, then those
  pixels". BGR888, or BGRA8888 for transitions. Every file written is read back with the checks of
  the firmware's loader and compared frame by frame.
- **Sounds** (`.snd`): raw PCM, signed 16-bit little-endian, mono, 44.1 kHz.
- **App icons**: 8x8 in colour for the front display, 11x11 in grey for the back one.

The export is deterministic: running it twice gives identical files, which is what lets the CI check
that the committed assets match the drawings.
