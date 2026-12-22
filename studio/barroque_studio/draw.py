"""Drawing helpers for the gallery: 72x16 images, one LED per pixel.

Black is an LED switched off: the deepest colour the display has. Large bright
areas are deliberately toned down, otherwise the picture dazzles more than it shows.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable

from PIL import Image, ImageDraw

W, H = 72, 16
RGB = tuple[int, int, int]


# Categories pick the animated icon shown beside the title of a work.
CATS = ("painting", "print", "sculpture", "drawing", "poster", "cinema", "photo", "prehistory", "embroidery",
        "monument", "nature", "cosmos", "machine", "tribute", "mosaic", "after_dark", "night")


@dataclass
class Art:
    """One gallery work: a key, a drawing function, and how it should be played.

    `focus` is where the eye should land, in screen pixels (x, y). The composition
    check (`python -m barroque_studio lint`) wants it near a rule-of-thirds line.
    `centered=True` says the symmetry is the point (The Last Supper, a facade...),
    `allover=True` that there is no single subject (a bouquet, a frieze, a grid).
    Works that pan across a larger canvas set `pan=True`; none of these are checked.
    `night=True`: the work hangs only at night, from sunset to sunrise (room 7).
    `shots`, set on guided tours only, are the separate shots the app plays in a random order.

    `exposure` scales the brightness (1.0 leaves the picture alone). Left to None, a work
    whose first frame is very bright is toned down automatically: a wall of lit LEDs
    dazzles, and it is the picture that should be looked at, not the lamp.
    """
    key: str
    draw: Callable[[], list[Image.Image] | tuple[list[Image.Image], list[int]]]
    fps: int = 4
    holds: list[int] = field(default_factory=list)
    cat: str = "painting"
    focus: tuple[float, float] | None = None
    centered: bool = False
    allover: bool = False
    pan: bool = False
    exposure: float | None = None
    night: bool = False
    shots: list | None = None  # a guided tour: draws played in a random order (see rooms.toured)


def needs_photo(key: str) -> Callable[[], list[Image.Image]]:
    """The draw of a work that exists only as a guided tour (no drawing to fall back on)."""
    def draw() -> list[Image.Image]:
        raise SystemExit(f"{key}: shown only as a guided tour, from studio/sources/{key}.jpg")
    return draw


def canvas(bg: RGB = (0, 0, 0)) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img)


def lerp(c0: RGB, c1: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c0, c1))  # type: ignore[return-value]


def dim(c: RGB, f: float) -> RGB:
    return tuple(max(0, min(255, int(v * f))) for v in c)  # type: ignore[return-value]


def put(img: Image.Image, x: float, y: float, c: RGB) -> None:
    x, y = int(round(x)), int(round(y))
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def get(img: Image.Image, x: int, y: int) -> RGB:
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[:3]  # type: ignore[return-value]
    return (0, 0, 0)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGB) -> None:
    """Filled rectangle, bounds included."""
    x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), c)


def vgrad(img: Image.Image, c0: RGB, c1: RGB, y0: int = 0, y1: int | None = None, x0: int = 0,
          x1: int | None = None) -> None:
    y1 = img.height - 1 if y1 is None else y1
    x1 = img.width - 1 if x1 is None else x1
    for y in range(y0, y1 + 1):
        c = lerp(c0, c1, (y - y0) / max(1, y1 - y0))
        for x in range(x0, x1 + 1):
            put(img, x, y, c)


def hgrad(img: Image.Image, c0: RGB, c1: RGB, x0: int = 0, x1: int | None = None, y0: int = 0,
          y1: int | None = None) -> None:
    x1 = img.width - 1 if x1 is None else x1
    y1 = img.height - 1 if y1 is None else y1
    for x in range(x0, x1 + 1):
        c = lerp(c0, c1, (x - x0) / max(1, x1 - x0))
        for y in range(y0, y1 + 1):
            put(img, x, y, c)


def glow(img: Image.Image, cx: float, cy: float, r: float, c: RGB, strength: float = 1.0, sy: float = 1.0) -> None:
    """Radial glow blended into what is already there (low sun, horizon haze...)."""
    for y in range(max(0, int(cy - r * sy) - 1), min(img.height, int(cy + r * sy) + 2)):
        for x in range(max(0, int(cx - r) - 1), min(img.width, int(cx + r) + 2)):
            d = math.hypot(x - cx, (y - cy) / sy)
            if d < r:
                t = (1 - d / r) ** 1.6 * strength
                put(img, x, y, lerp(get(img, x, y), c, t))


def disk(img: Image.Image, cx: float, cy: float, r: float, c: RGB) -> None:
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if math.hypot(x - cx, y - cy) <= r:
                put(img, x, y, c)


def ellipse(img: Image.Image, cx: float, cy: float, rx: float, ry: float, c: RGB) -> None:
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / max(rx, 0.1)) ** 2 + ((y - cy) / max(ry, 0.1)) ** 2 <= 1:
                put(img, x, y, c)


def poly(img: Image.Image, points: list[tuple[float, float]], c: RGB) -> None:
    ImageDraw.Draw(img).polygon(points, fill=c)


def line(img: Image.Image, x0: float, y0: float, x1: float, y1: float, c: RGB) -> None:
    ImageDraw.Draw(img).line([(x0, y0), (x1, y1)], fill=c)


def sprite(img: Image.Image, rows: list[str], x: int, y: int, pal: dict[str, RGB]) -> None:
    """Character art: '.' is transparent, every other character maps to a colour."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != "." and ch != " ":
                put(img, x + i, y + j, pal[ch])


def speckle(img: Image.Image, box: tuple[int, int, int, int], colors: list[RGB], density: float, seed: int,
            mask: Callable[[int, int], bool] | None = None) -> None:
    """Random (but deterministic) dots of colour: texture, pointillism, stars."""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if rng.random() < density and (mask is None or mask(x, y)):
                put(img, x, y, rng.choice(colors))


def stars(img: Image.Image, n: int, seed: int, y_max: int = 8, colors: list[RGB] | None = None) -> list[tuple[int, int]]:
    rng = random.Random(seed)
    pts = []
    for _ in range(n):
        x, y = rng.randrange(img.width), rng.randrange(0, y_max + 1)
        if sum(get(img, x, y)) < 120:
            put(img, x, y, rng.choice(colors or [(200, 200, 210), (120, 120, 140), (230, 230, 180)]))
            pts.append((x, y))
    return pts


def sheet() -> Image.Image:
    """A transparent sheet the size of the screen: draw a subject on it, then `stamp` it where
    the composition wants it (on a third rather than dead centre, for instance)."""
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def stamp(img: Image.Image, layer: Image.Image, dx: int = 0, dy: int = 0) -> None:
    """Pastes a `sheet` onto the picture, shifted by (dx, dy)."""
    img.paste(layer, (dx, dy), layer)


def mirror(img: Image.Image) -> Image.Image:
    """The picture flipped left to right."""
    return img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def static(fn: Callable[[], Image.Image]) -> Callable[[], list[Image.Image]]:
    return lambda: [fn()]


def anime(fn: Callable[[int], Image.Image], n: int, holds: list[int] | None = None):
    """Frame-by-frame animation: fn(f) draws frame number f."""
    if holds:
        return lambda: ([fn(f) for f in range(n)], list(holds))
    return lambda: [fn(f) for f in range(n)]


def big(w: int, h: int, bg: RGB = (0, 0, 0)) -> Image.Image:
    """A canvas taller or wider than the screen, for panning shots."""
    return Image.new("RGB", (w, h), bg)


def view(img: Image.Image, x: int, y: int, wrap: bool = False) -> Image.Image:
    """The 72x16 window seen through the screen at (x, y) on a large canvas."""
    if not wrap:
        x = max(0, min(img.width - W, x))
        y = max(0, min(img.height - H, y))
        return img.crop((x, y, x + W, y + H))
    out = Image.new("RGB", (W, H))
    x %= img.width
    out.paste(img.crop((x, y, min(img.width, x + W), y + H)), (0, 0))
    if x + W > img.width:
        out.paste(img.crop((0, y, x + W - img.width, y + H)), (img.width - x, 0))
    return out


def scroll(make: Callable[[int], Image.Image], axis: str = "y", step: int = 1, pause: int = 12, variants: int = 1,
           every: int = 3, pingpong: bool = True, wrap: bool = False, start: str = "start"):
    """Pan across a large canvas: vertical (axis="y") or horizontal ("x").

    make(v) draws the whole canvas for variant v (foam, twinkling stars...);
    variants alternate every `every` frames.
    pingpong: there and back, with a pause at each end.
    wrap: endless scroll of a canvas that joins up with itself (frieze, tapestry).
    start="end" starts from the far end (e.g. from the ground up to the sky).
    Returns (frames, holds) for Art.draw.
    """
    cache: dict[int, Image.Image] = {}

    def canvas_v(k: int) -> Image.Image:
        v = (k // every) % max(1, variants)
        if v not in cache:
            cache[v] = make(v)
        return cache[v]

    first = canvas_v(0)
    length = (first.height - H) if axis == "y" else (first.width - (0 if wrap else W))
    pos = list(range(0, length + (0 if wrap else 1), step))
    if not wrap and pos[-1] != length:
        pos.append(length)
    if start == "end":
        pos = pos[::-1]

    out: list[Image.Image] = []
    holds: list[int] = []
    k = 0

    def emit(p: int, hold: int) -> None:
        nonlocal k
        img = canvas_v(k)
        out.append(view(img, p, 0, wrap) if axis == "x" else view(img, 0, p))
        holds.append(hold)
        k += 1

    def stay(p: int) -> None:
        for _ in range(max(1, pause // every) if variants > 1 else 1):
            emit(p, every if variants > 1 else pause)

    if wrap:
        for p in pos:
            emit(p, 1)
        return out, holds
    stay(pos[0])
    for p in pos[1:-1]:
        emit(p, 1)
    stay(pos[-1])
    if pingpong:
        for p in pos[-2:0:-1]:
            emit(p, 1)
    return out, holds
