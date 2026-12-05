"""Room 7 - the night shift: eyes in the dark. These works hang only at night (`night=True`).

Black is an LED switched off, so a dark room costs nothing and the eyes do all the work.
"""

from __future__ import annotations

import math
import random

from ..draw import Art, canvas, dim, disk, get, glow, lerp, line, put, rect, sprite, W

RGB = tuple[int, int, int]

# --------------------------------------------------------------------------- the eyes

# A left eye (the right one is its mirror image), slanted down towards the nose: the outer corner
# is high, the inner one low, the lower lid curved. One sprite per opening: 3 wide open, 2 narrowed,
# 1 a slit, 0 shut. Around the pupil, a glowing core.
EYE = {
    3: ["rr.......",
        "rrrrrrr..",
        ".rrrrrrrr",
        "...rrrrr."],
    2: ["rrrrr....",
        ".rrrrrrrr",
        "...rrrrr."],
    1: ["rrrrrr...",
        "..rrrrrrr"],
    0: [".rrrrrrr."],
}
EYE_W = 9
CORE_ROWS = {3: (1, 2), 2: (1,)}


def eye(img, x: int, y: int, opening: int, look: int, colour: RGB, k: float = 1.0, right: bool = False,
        pupil: bool = True) -> None:
    """One eye at (x, y), the top left of its box. `look` moves the pupil: -1 left, 0 ahead, 1 right."""
    rows = EYE[opening]
    top = y + (4 - len(rows)) // 2 + (1 if opening <= 1 else 0)
    lit = set()
    for j, row in enumerate(rows):
        cells = row[::-1] if right else row
        for i, ch in enumerate(cells):
            if ch != ".":
                lit.add((i, j))
                put(img, x + i, top + j, dim(colour if opening else dim(colour, 0.55), k))
    if not pupil:
        return
    hot = lerp(colour, (255, 215, 120), 0.6)
    for j in CORE_ROWS.get(opening, ()):
        for i, c in ((3, hot), (5, hot), (4, (70, 0, 0))):
            if (i + look, j) in lit:
                put(img, x + i + look, top + j, dim(c, k))


def pair(img, cx: int, y: int, opening: int, look: int = 0, colour: RGB = (230, 30, 20), k: float = 1.0,
         gap: int = 4, halo: float = 0.25) -> None:
    """Two eyes centred on cx, with a faint halo of their own light."""
    if k <= 0:
        return
    if halo > 0 and opening > 0:
        glow(img, cx, y + 2, 13, dim(colour, 0.35), halo * k, sy=0.45)
    left = cx - gap // 2 - EYE_W
    eye(img, left, y, opening, look, colour, k)
    eye(img, cx + (gap + 1) // 2, y, opening, look, colour, k, right=True)


# --------------------------------------------------------------------------- 1. Devil Eyes
# (where, opening, look, brightness, ticks): they light up, look around, blink, go out... and
# open again somewhere else, narrowed.
DEVIL = [
    (48, 0, 0, 0.0, 10), (48, 0, 0, 0.3, 2), (48, 0, 0, 0.6, 2), (48, 1, 0, 0.8, 2), (48, 2, 0, 1.0, 2),
    (48, 3, 0, 1.0, 8), (48, 3, -1, 1.0, 6), (48, 3, 1, 1.0, 6), (48, 3, 0, 1.0, 4), (48, 0, 0, 1.0, 1),
    (48, 3, 0, 1.0, 6), (48, 2, 0, 1.0, 2), (48, 0, 0, 0.6, 2), (48, 0, 0, 0.0, 9),
    (24, 1, 0, 1.0, 4), (24, 2, 1, 1.0, 10), (24, 0, 0, 1.0, 1), (24, 2, 1, 1.0, 4), (24, 3, 0, 1.0, 6),
    (24, 2, 0, 0.8, 2), (24, 1, 0, 0.5, 2), (24, 0, 0, 0.25, 2),
]


def devil_eyes():
    frames, holds = [], []
    for cx, opening, look, k, ticks in DEVIL:
        img, _ = canvas()
        pair(img, cx, 5, opening, look, k=k, halo=0.3)
        frames.append(img)
        holds.append(ticks)
    return frames, holds


# --------------------------------------------------------------------------- 2. Eyes in the Woods
def _woods(img) -> None:
    """Trees as dark shapes on a barely lighter sky, a thin moon, the ground."""
    for y in range(16):
        sky = lerp((12, 16, 40), (3, 4, 12), y / 7)
        for x in range(W):
            put(img, x, y, sky)
    sprite(img, [".mm", "m..", "m..", ".mm"], 62, 1, {"m": (170, 170, 140)})  # a thin moon
    rng = random.Random(7)
    for x in range(W):  # the treetops
        top = 3 + int(2 * math.sin(x / 3.1) + 1.5 * math.sin(x / 7.3) + rng.random() * 1.5)
        for y in range(max(0, top), 16):
            put(img, x, y, (0, 0, 0))
    for x in (5, 19, 33, 46, 58, 69):  # trunks, a shade lighter than the undergrowth
        for y in range(9, 16):
            put(img, x, y, (10, 9, 8))
    for x, y in ((50, 1), (12, 0), (30, 1), (41, 0)):
        put(img, x, y, (90, 90, 110))


# small pairs: (x, y, colour, frames lit as [start, end) within a loop of 32)
CRITTERS = [
    (8, 10, (90, 220, 60), [(2, 9), (13, 18)]),
    (38, 12, (240, 170, 30), [(6, 12), (20, 29)]),
    (55, 9, (240, 170, 30), [(10, 15), (24, 31)]),
    (67, 12, (90, 220, 60), [(0, 4), (17, 23)]),
    (46, 13, (200, 60, 40), [(26, 31)]),
]


def _lit(spans, f: int) -> bool:
    return any(a <= f < b for a, b in spans)


def eyes_in_the_woods(f: int = 0):
    img, _ = canvas()
    _woods(img)
    for x, y, c, spans in CRITTERS:  # little eyes, two LEDs each, that come and go
        if _lit(spans, f) and f not in (spans[0][0] + 3,):
            put(img, x, y, c)
            put(img, x + 2, y, c)
    # the one that does not leave: narrowed, on the left third
    opening = 0 if f in (9, 21) else 1 if 14 <= f < 18 else 2
    pair(img, 24, 7, opening, look=(1 if 22 <= f < 28 else 0), colour=(220, 25, 15), halo=0.2)
    return img


# --------------------------------------------------------------------------- 3. Lights Out
CANDLE_X = 52


def _candle(img, flame: int, f: int) -> None:
    """A candle on the right third; flame: 0 out, 1 low, 2 normal, 3 tall."""
    if flame > 0:
        glow(img, CANDLE_X + 0.5, 9, 14 + 2 * flame + (f % 2), (120, 70, 20), 0.35 + 0.08 * flame, sy=0.6)
    k = 1.0 if flame > 0 else 0.22  # without its flame, the candle is barely there
    rect(img, CANDLE_X - 4, 15, CANDLE_X + 5, 15, dim((70, 55, 40), k))   # the saucer
    rect(img, CANDLE_X, 10, CANDLE_X + 1, 14, dim((215, 205, 175), k))    # the candle
    put(img, CANDLE_X, 10, dim((235, 225, 200), k))
    put(img, CANDLE_X + 1, 9, (40, 30, 20))                               # the wick
    if flame >= 1:
        sway = (0, 1, 0, -1)[f % 4] if flame >= 2 else 0
        put(img, CANDLE_X + 1, 8, (255, 150, 40))
        if flame >= 2:
            put(img, CANDLE_X + 1 + sway, 7, (255, 200, 90))
            put(img, CANDLE_X + 1, 8, (255, 240, 200))
        if flame >= 3:
            put(img, CANDLE_X + 1 + sway, 6, (255, 170, 60))


def _grin(img, width: int, k: float) -> None:
    """A row of pointed teeth, widening from the middle."""
    if width <= 0:
        return
    for dx in range(-width, width + 1):
        x = 24 + dx
        tooth = (dx + width) % 2 == 0
        put(img, x, 12, dim((235, 225, 200), k))
        if tooth and abs(dx) < width:
            put(img, x, 13, dim((200, 190, 165), k))
    put(img, 24 - width - 1, 11, dim((150, 20, 15), k))
    put(img, 24 + width + 1, 11, dim((150, 20, 15), k))


def _horns(img, k: float) -> None:
    red = dim((120, 18, 12), k)
    sprite(img, ["r....", ".r...", ".rr..", "..rr."], 12, 0, {"r": red})
    sprite(img, ["....r", "...r.", "..rr.", ".rr.."], 32, 0, {"r": red})


# (flame, opening, grin width, horns brightness, ticks)
LIGHTS_OUT = [
    (2, -1, 0, 0, 3), (3, -1, 0, 0, 2), (2, -1, 0, 0, 3), (3, -1, 0, 0, 2), (2, -1, 0, 0, 3), (1, -1, 0, 0, 2),
    (2, -1, 0, 0, 2), (1, -1, 0, 0, 2), (0, -1, 0, 0, 6),                   # the flame falters, goes out
    (0, 0, 0, 0, 3), (0, 2, 0, 0, 4), (0, 3, 0, 0, 6),                      # something opens its eyes
    (0, 3, 2, 0, 2), (0, 3, 4, 0, 2), (0, 3, 7, 0.4, 2), (0, 3, 9, 1.0, 10),  # and smiles
    (0, 0, 9, 1.0, 1), (0, 3, 9, 1.0, 6), (0, 2, 9, 0.6, 4),
    (3, -1, 0, 0, 2), (2, -1, 0, 0, 12),                                     # the candle catches again
]


def lights_out():
    frames, holds = [], []
    smoke_t = 0
    for n, (flame, opening, grin, horns, ticks) in enumerate(LIGHTS_OUT):
        img, _ = canvas()
        _candle(img, flame, n)
        if flame == 0 and opening < 0:  # a thread of smoke where the flame was
            put(img, CANDLE_X + 1, 7, (70, 70, 70))
            put(img, CANDLE_X + 2, 5, (45, 45, 45))
            smoke_t += 1
        if horns > 0:
            _horns(img, horns)
        if opening >= 0:
            pair(img, 24, 4, opening, colour=(235, 35, 20), halo=0.25)
        _grin(img, grin, 1.0 if flame == 0 else 0.0)
        frames.append(img)
        holds.append(ticks)
    return frames, holds


ARTS = [
    Art("devil_eyes", devil_eyes, fps=6, cat="night", focus=(48, 6), night=True),
    Art("eyes_in_the_woods", lambda: [eyes_in_the_woods(f) for f in range(32)], fps=4, cat="night",
        focus=(24, 8), night=True),
    Art("lights_out", lights_out, fps=6, cat="night", focus=(24, 6), night=True),
]
