"""Composition check: where does the eye land, and is it on a rule-of-thirds line?

The screen is a 72x16 strip, 4.5 times wider than tall. A subject parked dead centre
leaves two equal, idle halves; on a third it gets room to look, walk or point into.
So the vertical thirds (x = 24 and x = 48) are what matters most here; the horizontal
ones (y = 5.3 and 10.7) are a bonus on sixteen rows.

Each work may declare `focus=(x, y)`. When it does not, the focus is estimated: pixels
that stand out from their own row (a strip is mostly horizontal bands of sky, sea and
ground) plus pixels that move during the animation. It is a heuristic, hence the
declaration. Works that are symmetrical on purpose say `centered=True`; pans are skipped.

    python -m barroque_studio lint
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median

from PIL import Image

from .draw import Art, H, W

THIRDS_X = (W / 3, 2 * W / 3)          # 24, 48
THIRDS_Y = (H / 3, 2 * H / 3)          # 5.3, 10.7
TOLERANCE = 5.0                         # pixels either side of a third line
GLARE_LEVEL = 165                       # mean luminance above which a pixel counts as bright
GLARE_SHARE = 0.55                      # share of bright pixels that makes a picture dazzle


def luminance(c: tuple[int, int, int]) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def saliency(frames: list[Image.Image]) -> list[list[float]]:
    """How much each pixel draws the eye: contrast with its row, plus motion."""
    first = frames[0].convert("RGB")
    px = first.load()
    out = [[0.0] * W for _ in range(H)]
    for y in range(H):
        row = [px[x, y] for x in range(W)]
        bg = tuple(median(c[k] for c in row) for k in range(3))
        for x in range(W):
            c = row[x]
            out[y][x] = sum(abs(c[k] - bg[k]) for k in range(3)) / 3
    if len(frames) > 1:
        moving = [[0] * W for _ in range(H)]
        step = max(1, len(frames) // 12)
        sample = frames[::step]
        for fr in sample[1:]:
            q = fr.convert("RGB").load()
            for y in range(H):
                for x in range(W):
                    if q[x, y] != px[x, y]:
                        moving[y][x] += 1
        for y in range(H):
            for x in range(W):
                out[y][x] += 60.0 * moving[y][x] / max(1, len(sample) - 1)
    return out


def centroid(sal: list[list[float]]) -> tuple[float, float]:
    """Weighted centre of the most salient pixels (the top quarter, so a busy background does not win)."""
    flat = sorted((v for row in sal for v in row), reverse=True)
    cut = flat[len(flat) // 4]
    sx = sy = total = 0.0
    for y in range(H):
        for x in range(W):
            v = sal[y][x]
            if v >= cut and v > 0:
                sx += x * v
                sy += y * v
                total += v
    return (sx / total, sy / total) if total else (W / 2, H / 2)


@dataclass
class Report:
    key: str
    focus: tuple[float, float]
    declared: bool
    off_third: float       # distance from the nearest vertical third, in pixels
    glare: float           # share of bright pixels
    verdict: str           # ok | centered | allover | pan | off | glare
    note: str = ""


def check(art: Art, frames: list[Image.Image]) -> Report:
    measured = centroid(saliency(frames))
    focus = art.focus or measured
    off = min(abs(focus[0] - t) for t in THIRDS_X)
    px = frames[0].convert("RGB").load()
    bright = sum(1 for y in range(H) for x in range(W) if luminance(px[x, y]) > GLARE_LEVEL) / (W * H)
    note = ""
    if art.pan:
        verdict = "pan"
    elif art.centered:
        verdict = "centered"
    elif art.allover:
        verdict = "allover"
    elif off <= TOLERANCE:
        verdict = "ok"
    else:
        verdict = "off"
        note = f"focus at x={focus[0]:.0f}: nearest third is {off:.0f} px away"
    if art.focus and not art.pan and abs(measured[0] - art.focus[0]) > 16:
        note = (note + "; " if note else "") + f"declared focus x={art.focus[0]:.0f} but the eye is pulled to x={measured[0]:.0f}"
    if bright > GLARE_SHARE and verdict in ("ok", "centered", "allover"):
        verdict = "glare"
        note = f"{bright:.0%} of the LEDs are bright: tone it down"
    return Report(art.key, focus, art.focus is not None, off, bright, verdict, note)


def lint(arts: list[tuple[int, Art]], render) -> list[Report]:
    return [check(art, render(art).frames) for _, art in arts]


def guides(img: Image.Image, scale: int, focus: tuple[float, float] | None = None) -> Image.Image:
    """An enlarged frame with the thirds grid (and the focus) drawn over it, for the docs."""
    big = img.convert("RGB").resize((W * scale, H * scale), Image.Resampling.NEAREST)
    q = big.load()
    for t in THIRDS_X:
        x = int(t * scale)
        for y in range(0, H * scale, 2):
            q[x, y] = (255, 255, 255)
    for t in THIRDS_Y:
        y = int(t * scale)
        for x in range(0, W * scale, 2):
            q[x, y] = (255, 255, 255)
    if focus:
        cx, cy = int((focus[0] + 0.5) * scale), int((focus[1] + 0.5) * scale)
        for d in range(-scale, scale + 1):
            for a, b in ((cx + d, cy), (cx, cy + d)):
                if 0 <= a < W * scale and 0 <= b < H * scale:
                    q[a, b] = (255, 60, 60)
    return big
