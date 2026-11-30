"""Transitions played over a work as it comes on: 72x16 animations with transparency.

They are drawn in BGRA with all-or-nothing alpha (a pixel hides the picture or lets it
through), so they look the same whether or not the display blends partial transparency.
Each one starts fully opaque and ends fully transparent.
"""

from __future__ import annotations

import math

from PIL import Image

from .draw import H, W
from .icons import Anim

CLEAR = (0, 0, 0, 0)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def _sheet() -> Image.Image:
    return Image.new("RGBA", (W, H), CLEAR)


def curtain() -> Anim:
    """Red velvet, drawn aside from the middle."""
    frames, holds = [], []
    steps = 14
    for f in range(steps + 1):
        p = (1 - math.cos(math.pi * f / steps)) / 2  # ease in and out
        img = _sheet()
        edge = round((W / 2) * (1 - p))  # how much of each half is still hanging
        for side in (0, 1):
            for k in range(edge):
                # the cloth bunches up as it opens: folds are counted on the full width
                fold = int(k * (W / 2) / max(1, edge)) % 6
                c = (188, 44, 52) if fold == 0 else (108, 14, 26) if fold in (3, 4) else (150, 24, 36)
                x = k if side == 0 else W - 1 - k
                for y in range(H):
                    img.putpixel((x, y), c + (255,))
                img.putpixel((x, H - 1), (214, 170, 70, 255))  # gold braid along the hem
        frames.append(img)
        holds.append(8 if f == 0 else 1)
    return Anim("overlay_curtain", frames, fps=12, holds=holds, kind="overlay")


def dissolve() -> Anim:
    """Out of the dark, LED by LED."""
    frames, holds = [], []
    for step in range(17):
        img = _sheet()
        for y in range(H):
            for x in range(W):
                if BAYER[y % 4][x % 4] >= step:
                    img.putpixel((x, y), (0, 0, 0, 255))
        frames.append(img)
        holds.append(4 if step == 0 else 1)
    return Anim("overlay_dissolve", frames, fps=12, holds=holds, kind="overlay")


def iris() -> Anim:
    """A silent-film iris, opening from the middle."""
    frames, holds = [], []
    for f in range(13):
        r = f * 3.2
        img = _sheet()
        for y in range(H):
            for x in range(W):
                if math.hypot(x - (W - 1) / 2, (y - (H - 1) / 2) * 1.0) > r or f == 0:
                    img.putpixel((x, y), (0, 0, 0, 255))
        frames.append(img)
        holds.append(4 if f == 0 else 1)
    frames.append(_sheet())
    holds.append(1)
    return Anim("overlay_iris", frames, fps=12, holds=holds, kind="overlay")


def build() -> dict[str, Anim]:
    return {a.name: a for a in (curtain(), dissolve(), iris())}
