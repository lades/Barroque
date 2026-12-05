"""Animated 16x16 label icons: one per category of work.

They sit to the left of the title, just before the picture (``cat_<category>``).
"""

from __future__ import annotations

import math

from PIL import Image

from .icons import Anim
from .draw import disk, ellipse, line, put, rect, sprite

S = 16


def _c(bg=(0, 0, 0)) -> Image.Image:
    return Image.new("RGB", (S, S), bg)


def painting() -> list[Image.Image]:
    """A palette, and a brush reaching for colour."""
    out = []
    dabs = [(4, 6), (7, 4), (10, 5), (5, 10)]
    colors = [(230, 50, 40), (250, 210, 50), (60, 110, 220), (60, 170, 80)]
    for f in range(4):
        img = _c()
        ellipse(img, 7.5, 8, 6.5, 5, (210, 175, 120))
        disk(img, 9, 10.5, 1.2, (0, 0, 0))  # the thumb hole
        for (x, y), c in zip(dabs, colors):
            disk(img, x, y, 1, c)
        bx, by = dabs[f]
        line(img, bx + 1, by - 1, bx + 6, by - 6, (150, 95, 50))  # the brush
        put(img, bx + 1, by - 1, colors[f])
        put(img, bx, by, colors[f])
        out.append(img)
    return out


def woodblock() -> list[Image.Image]:
    """A small wave curling over."""
    out = []
    for f in range(4):
        img = _c((205, 190, 145))
        rect(img, 0, 11, 15, 15, (25, 55, 120))
        crest = [(2, 11), (3, 8), (5, 5), (8, 3), (11, 3), (13, 5), (13, 7), (11, 7), (10, 6)]
        for k in range(len(crest) - 1):
            line(img, crest[k][0], crest[k][1], crest[k + 1][0], crest[k + 1][1], (240, 238, 228))
        ellipse(img, 6, 9, 3, 2, (35, 75, 150))
        for k in range(3):  # claws of foam
            put(img, 12 - k + (f % 2), 8 + (k + f) % 2, (240, 238, 228))
        put(img, (f * 4) % 16, 12, (120, 160, 210))
        put(img, (f * 4 + 8) % 16, 13, (120, 160, 210))
        out.append(img)
    return out


def sculpture() -> list[Image.Image]:
    """A bust on its plinth, a passing glint."""
    out = []
    for f in range(5):
        img = _c()
        marble, shade = (225, 222, 212), (170, 166, 158)
        disk(img, 8, 4, 2.6, marble)
        rect(img, 7, 6, 9, 7, marble)
        ellipse(img, 8, 9.5, 4.5, 2, marble)
        rect(img, 5, 12, 11, 12, shade)
        rect(img, 4, 13, 12, 15, (140, 120, 90))
        put(img, 9, 4, shade)
        if f < 4:
            put(img, 5 + f * 2, 3 + f * 2, (255, 255, 255))
        out.append(img)
    return out


def drawing() -> list[Image.Image]:
    """A pencil drawing a line."""
    out = []
    pts = [(2, 12), (4, 9), (6, 11), (8, 7), (10, 9), (13, 5)]
    for f in range(len(pts)):
        img = _c((215, 195, 150))
        for k in range(f):
            line(img, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], (90, 50, 25))
        x, y = pts[f]
        line(img, x, y, x + 4, y - 4, (240, 190, 60))  # the pencil
        put(img, x, y, (60, 50, 40))
        put(img, x + 4, y - 4, (230, 120, 130))
        out.append(img)
    return out


def poster() -> list[Image.Image]:
    """A pinned poster whose corner lifts."""
    out = []
    for f in range(3):
        img = _c()
        rect(img, 3, 2, 12, 14, (240, 205, 70))
        disk(img, 7, 7, 2.5, (15, 12, 12))
        put(img, 6, 5, (15, 12, 12))
        put(img, 8, 5, (15, 12, 12))
        rect(img, 4, 11, 11, 12, (200, 60, 40))
        put(img, 7, 1, (220, 40, 40))  # the pin
        if f == 1:
            put(img, 12, 14, (0, 0, 0))
            put(img, 11, 13, (180, 150, 50))
        elif f == 2:
            rect(img, 11, 13, 12, 14, (0, 0, 0))
            put(img, 11, 12, (180, 150, 50))
            put(img, 10, 13, (180, 150, 50))
        out.append(img)
    return out


def cinema() -> list[Image.Image]:
    """A film reel turning."""
    out = []
    for f in range(4):
        img = _c()
        disk(img, 8, 7, 6.2, (150, 150, 160))
        disk(img, 8, 7, 1, (40, 40, 45))
        for k in range(4):
            a = k * math.pi / 2 + f * math.pi / 8
            disk(img, 8 + 3.4 * math.cos(a), 7 + 3.4 * math.sin(a), 1.1, (30, 30, 35))
        line(img, 8, 13, 15, 15, (70, 60, 50))  # the film unwinding
        put(img, 10 + f, 14, (200, 190, 150))
        out.append(img)
    return out


def photo() -> list[Image.Image]:
    """A camera and its flash."""
    out = []
    for f in range(4):
        img = _c((255, 255, 240) if f == 2 else (0, 0, 0))
        rect(img, 1, 5, 14, 13, (60, 60, 65))
        rect(img, 4, 3, 7, 4, (60, 60, 65))
        disk(img, 8, 9, 3, (25, 25, 30))
        disk(img, 8, 9, 1.6, (90, 130, 190))
        put(img, 7, 8, (230, 240, 255))
        rect(img, 11, 6, 13, 7, (250, 245, 200) if f in (1, 2) else (140, 140, 120))
        out.append(img)
    return out


def prehistory() -> list[Image.Image]:
    """An ochre hand stencil, lit by the torch."""
    out = []
    for f in range(4):
        k = 0.75 + 0.25 * math.sin(f * 2.1)
        img = _c(tuple(int(v * k) for v in (150, 110, 70)))
        hand = [
            "..k.k.k..",
            "..k.k.k..",
            "k.k.k.k..",
            "k.kkkkk..",
            "kkkkkkk.k",
            "kkkkkkkkk",
            ".kkkkkkk.",
            "..kkkkk..",
            "..kkkkk..",
        ]
        sprite(img, hand, 3, 3, {"k": tuple(int(v * k) for v in (170, 60, 35))})
        for y in range(1, 15):  # blown ochre around it
            for x in (2, 13):
                if (x + y + f) % 3 == 0:
                    put(img, x, y, tuple(int(v * k) for v in (190, 90, 50)))
        out.append(img)
    return out


def embroidery() -> list[Image.Image]:
    """A needle stitching."""
    out = []
    for f in range(6):
        img = _c((215, 200, 165))
        for k in range(f):
            x = 1 + k * 2
            line(img, x, 10, x + 1, 8, (170, 80, 50))
        x = 1 + f * 2
        line(img, x + 1, 8, x + 5, 2, (200, 200, 210))  # the needle
        put(img, x + 5, 2, (120, 120, 130))
        line(img, x + 5, 2, x + 8, 4, (170, 80, 50))  # the thread
        out.append(img)
    return out


def monument() -> list[Image.Image]:
    """A Greek temple, a flag in the wind."""
    out = []
    for f in range(4):
        img = _c((70, 120, 190))
        stone, shade = (225, 215, 190), (170, 160, 140)
        for x in range(1, 15):  # pediment
            top = 5 - (7 - abs(x - 7.5))
            put(img, x, max(3, int(top + 4)), stone)
        rect(img, 1, 6, 14, 6, stone)
        for x in (2, 5, 8, 11, 13):
            rect(img, x, 7, x, 12, stone)
        rect(img, 0, 13, 15, 14, shade)
        line(img, 8, 0, 8, 3, (90, 80, 70))
        put(img, 9, 0 + f % 2, (220, 40, 40))
        put(img, 10, 0 + (f + 1) % 2, (220, 40, 40))
        out.append(img)
    return out


def nature() -> list[Image.Image]:
    """A mountain, a rising sun, a passing cloud."""
    out = []
    for f in range(6):
        img = _c((90, 140, 200))
        disk(img, 11, 7 - f * 0.5, 2.2, (255, 210, 80))
        line(img, 0, 15, 15, 15, (60, 120, 60))
        for x in range(16):
            top = 14 - (6 - abs(x - 6)) * 1.5 if x < 12 else 15 - (14 - x)
            for y in range(int(top), 15):
                put(img, x, y, (90, 95, 110))
        put(img, 6, 5, (240, 240, 245))
        put(img, 5, 6, (240, 240, 245))
        put(img, 7, 6, (240, 240, 245))
        ellipse(img, (f * 3) % 20 - 2, 3, 2.5, 0.8, (235, 240, 245))
        out.append(img)
    return out


def cosmos() -> list[Image.Image]:
    """A planet, a moon in orbit."""
    out = []
    for f in range(8):
        img = _c()
        for x, y in ((1, 2), (14, 1), (3, 13), (13, 12), (7, 1)):
            put(img, x, y, (160, 160, 180))
        a = f / 8 * 2 * math.pi
        mx, my = 8 + 6.5 * math.cos(a), 8 + 2.5 * math.sin(a)
        if math.sin(a) < 0:
            put(img, mx, my, (200, 200, 210))
        disk(img, 8, 8, 3.6, (220, 170, 100))
        line(img, 5, 7, 11, 7, (190, 130, 80))
        line(img, 1, 10, 15, 6, (230, 210, 160))
        if math.sin(a) >= 0:
            put(img, mx, my, (200, 200, 210))
        out.append(img)
    return out


def machine() -> list[Image.Image]:
    """A turning cog."""
    out = []
    for f in range(4):
        img = _c()
        for k in range(8):
            a = k * math.pi / 4 + f * math.pi / 16
            disk(img, 8 + 5.5 * math.cos(a), 8 + 5.5 * math.sin(a), 1.2, (170, 175, 185))
        disk(img, 8, 8, 4.4, (170, 175, 185))
        disk(img, 8, 8, 1.6, (0, 0, 0))
        put(img, 6, 6, (230, 235, 240))
        out.append(img)
    return out


def tribute() -> list[Image.Image]:
    """A tricolour rosette, a glint."""
    out = []
    for f in range(5):
        img = _c()
        disk(img, 8, 7, 6.5, (200, 40, 40))
        disk(img, 8, 7, 4.3, (240, 240, 235))
        disk(img, 8, 7, 2.2, (40, 70, 170))
        line(img, 5, 12, 3, 15, (200, 40, 40))
        line(img, 11, 12, 13, 15, (40, 70, 170))
        if f < 4:
            put(img, 4 + f * 2, 3 + f, (255, 255, 255))
        out.append(img)
    return out


def after_dark() -> list[Image.Image]:
    """Lips blowing a kiss, a heart flying off."""
    out = []
    for f in range(5):
        img = _c()
        red, dark = (220, 40, 60), (140, 20, 35)
        pucker = f in (1, 2)
        if pucker:
            ellipse(img, 6, 9, 3, 2.4, red)
            line(img, 4, 9, 8, 9, dark)
        else:
            ellipse(img, 6.5, 9, 5, 2.2, red)
            line(img, 2, 9, 11, 9, dark)
            put(img, 6, 7, dark)
        if f >= 2:
            y = 7 - (f - 2) * 2.2
            sprite(img, ["k.k", "kkk", ".k."], 10 + f - 2, round(y), {"k": (250, 110, 150)})
        out.append(img)
    return out


def mosaic() -> list[Image.Image]:
    """Tesserae laid one by one."""
    out = []
    tiles = [(230, 224, 208), (40, 36, 36), (190, 60, 50), (210, 170, 80), (70, 120, 150), (230, 224, 208)]
    order = [(1, 1), (2, 2), (0, 2), (3, 0), (1, 3), (2, 0), (0, 0), (3, 3), (3, 1), (0, 3), (2, 1), (1, 0), (0, 1),
             (3, 2), (1, 2), (2, 3)]
    for f in range(4):
        img = _c()
        rect(img, 1, 1, 14, 14, (70, 62, 54))  # the mortar bed
        for k, (i, j) in enumerate(order[: 4 + f * 4]):
            x, y = 2 + i * 3, 2 + j * 3
            rect(img, x, y, x + 1, y + 1, tiles[(i * 2 + j * 3) % len(tiles)])
        out.append(img)
    return out


def night() -> list[Image.Image]:
    """Two red eyes in the dark, under a thin moon: they look, they blink."""
    out = []
    for f in range(6):
        img = _c()
        sprite(img, [".mm", "m..", "m..", ".mm"], 2, 1, {"m": (170, 170, 140)})
        put(img, 12, 2, (90, 90, 110))
        look = (0, 0, -1, 0, 1, 0)[f]
        shut = f == 3
        for x0, flip in ((1, False), (9, True)):
            rows = [".rrrrr"] if shut else ["rr....", "rrrrr.", ".rrrrr"]
            for j, row in enumerate(rows):
                for i, ch in enumerate(row[::-1] if flip else row):
                    if ch == "r":
                        put(img, x0 + i, (10 if shut else 8) + j, (140, 25, 15) if shut else (230, 35, 20))
            if not shut:  # the glowing core, looking around
                put(img, x0 + (2 if not flip else 3) + look, 9, (255, 200, 110))
        out.append(img)
    return out


CATEGORIES = {
    "painting": (painting, 3), "print": (woodblock, 4), "sculpture": (sculpture, 4), "drawing": (drawing, 4),
    "poster": (poster, 3), "cinema": (cinema, 6), "photo": (photo, 4), "prehistory": (prehistory, 4),
    "embroidery": (embroidery, 4), "monument": (monument, 4), "nature": (nature, 3), "cosmos": (cosmos, 6),
    "machine": (machine, 6), "tribute": (tribute, 3), "mosaic": (mosaic, 3), "after_dark": (after_dark, 4),
    "night": (night, 3),
}


def build() -> dict[str, Anim]:
    """Every label icon, named ``cat_<category>``."""
    out = {}
    for cat, (fn, fps) in CATEGORIES.items():
        name = f"cat_{cat}"
        out[name] = Anim(name, fn(), fps=fps, kind="icon")
    return out
