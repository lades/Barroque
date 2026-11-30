"""16x16 icons and 72x16 intro scenes, drawn pixel by pixel.

Each function returns an `Anim` (RGB frames + fps + holds).
Black (0,0,0) is an LED switched off: it is the transparent background.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable

from PIL import Image

# --------------------------------------------------------------------------- palette
P: dict[str, tuple[int, int, int]] = {
    "W": (235, 235, 235), "w": (150, 150, 155), "g": (95, 95, 100), "G": (55, 55, 62),
    "R": (255, 40, 40), "r": (150, 15, 15),
    "O": (255, 140, 0), "o": (180, 80, 0),
    "Y": (255, 215, 0), "y": (170, 130, 0), "J": (255, 245, 170),
    "L": (40, 220, 70), "l": (10, 120, 40),
    "B": (40, 110, 255), "b": (15, 40, 140),
    "C": (70, 210, 255), "c": (160, 235, 255),
    "P": (255, 100, 175), "p": (190, 40, 120),
    "M": (170, 80, 255),
    "N": (150, 90, 40), "n": (95, 55, 25),
    "S": (255, 185, 135),
    "K": (0, 0, 0),
}

FRONT_W, FRONT_H = 72, 16


@dataclass
class Anim:
    name: str
    frames: list[Image.Image]
    fps: int = 6
    holds: list[int] = field(default_factory=list)
    kind: str = "icon"  # icon | intro | art | overlay

    def __post_init__(self) -> None:
        if not self.holds:
            self.holds = [1] * len(self.frames)

    @property
    def size(self) -> tuple[int, int]:
        return self.frames[0].size

    @property
    def duration_s(self) -> float:
        return sum(self.holds) / self.fps


# --------------------------------------------------------------------------- helpers
def canvas(w: int = 16, h: int = 16) -> Image.Image:
    return Image.new("RGB", (w, h), (0, 0, 0))


def px(img: Image.Image, x: int, y: int, c) -> None:
    if isinstance(c, str):
        c = P[c]
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), c)


def rect(img: Image.Image, x: int, y: int, w: int, h: int, c) -> None:
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(img, xx, yy, c)


def blit(img: Image.Image, rows: list[str], x: int = 0, y: int = 0, pal: dict | None = None) -> None:
    width = len(rows[0])
    assert all(len(r) == width for r in rows), f"rows of unequal length: {rows}"
    pal = {**P, **(pal or {})}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                px(img, x + i, y + j, pal[ch])


def dim(c: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(v * f))) for v in c)  # type: ignore[return-value]


# --------------------------------------------------------------------------- shared sprites
CLOUD = [
    "......WWW....",
    "..WW.WWWWW...",
    ".WWWWWWWWWWW.",
    "WWWWWWWWWWWWW",
    "WWWWWWWWWWWWW",
    ".wwwwwwwwwww.",
]
BOLT = [
    "..Y..",
    ".YY..",
    "YYYY.",
    "..YY.",
    "..Y..",
    ".Y...",
]
PLANE = [
    "W...W.....",
    "WW..WW....",
    "WWWWWWWWW.",
    ".WBWBWBWWW",
    "....WW....",
    "....W.....",
]

# Minimal 5x7 font for the scenes
FONT5 = {
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}
# 3x5 digits (+ degree, minus, slash)
DIGITS3 = {
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", ".##", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
    "-": ["...", "...", "###", "...", "..."],
    "°": ["##", "##", "..", "..", ".."],
    "/": ["..#", "..#", ".#.", "#..", "#.."],
    " ": [".", ".", ".", ".", "."],
}


def draw_text5(img: Image.Image, text: str, x: int, y: int, c, scale: int = 1, spacing: int = 1) -> int:
    for ch in text:
        glyph = FONT5.get(ch.upper(), FONT5[" "])
        for j, row in enumerate(glyph):
            for i, v in enumerate(row):
                if v == "#":
                    rect(img, x + i * scale, y + j * scale, scale, scale, c)
        x += (5 + spacing) * scale
    return x


def text3_width(text: str) -> int:
    return sum(len(DIGITS3.get(ch, DIGITS3[" "])[0]) + 1 for ch in text) - 1


def draw_text3(img: Image.Image, text: str, x: int, y: int, c) -> int:
    for ch in text:
        glyph = DIGITS3.get(ch, DIGITS3[" "])
        for j, row in enumerate(glyph):
            for i, v in enumerate(row):
                if v == "#":
                    px(img, x + i, y + j, c)
        x += len(glyph[0]) + 1
    return x


# =========================================================================== BINS
BIN_LID = [
    "......hhhh......",
    ".LLLLLLLLLLLLLL.",
    ".LLLLLLLLLLLLLL.",
]
BIN_BODY = [
    "..BBBBBBBBBBBB..",
    "..BBBdBBBBdBBB..",
    "..BBBdBBBBdBBB..",
    "..BBBdBBBBdBBB..",
    "..BBBdBBBBdBBB..",
    "..BBBdBBBBdBBB..",
    "...BBdBBBBdBB...",
    "...BBBBBBBBBB...",
    "..ww........ww..",
    "..ww........ww..",
]
BIN_PALETTES = {
    "black": {"h": (150, 150, 165), "L": (125, 125, 140), "B": (80, 80, 92), "d": (45, 45, 52), "w": (160, 160, 160)},
    "yellow": {"h": (255, 235, 120), "L": (255, 225, 60), "B": (240, 180, 0), "d": (170, 110, 0), "w": (160, 160, 160)},
}
RECYCLE = [".ll.", "l..l", "l..l", ".ll."]
BOTTLE = [".l.", ".l.", "lll", "lll", "lll"]


def _bin(kind: str) -> Anim:
    pal = BIN_PALETTES[kind]
    lifts = [0, 0, 1, 3, 3, 3, 1, 0]
    fly_path = [(13, 1), (14, 0), (15, 2), (13, 3), (11, 1), (12, 0), (14, 1), (15, 3)]
    frames = []
    for f, lift in enumerate(lifts):
        img = canvas()
        blit(img, BIN_BODY, 0, 5, pal)
        if kind == "yellow":
            blit(img, RECYCLE, 6, 7, {"l": (20, 150, 40)})
        if lift:
            rect(img, 2, 5 - lift, 12, lift, (35, 30, 25))  # inside of the bin
            if kind == "yellow":
                blit(img, BOTTLE, 7, 5 - lift - (1 if lift > 1 else 0), {"l": (60, 200, 90)})
            else:  # the smell
                for k, sx in enumerate((4, 8, 11)):
                    yy = 5 - lift - 2 - (f + k) % 2
                    px(img, sx + (f + k) % 2, yy, (90, 200, 60))
                    px(img, sx + (f + k + 1) % 2, yy - 1, (60, 150, 40))
        blit(img, BIN_LID, 0, 2 - lift, pal)
        if kind == "black":
            fx, fy = fly_path[f]
            px(img, fx, fy, (230, 230, 230))
            px(img, fx - 1 + 2 * (f % 2), fy - 1, (120, 120, 140))
        frames.append(img)
    return Anim(f"bin_{kind}", frames, fps=6)


def bin_black() -> Anim:
    return _bin("black")


def bin_yellow() -> Anim:
    return _bin("yellow")


def _truck(img: Image.Image, x0: int, y0: int, f: int, body=(0, 170, 70)) -> None:
    dark = dim(body, 0.55)
    light = tuple(min(255, v + 60) for v in body)
    # skip
    rect(img, x0 + 8, y0 + 1, 18, 8, body)
    rect(img, x0 + 8, y0 + 1, 18, 1, dark)
    for sx in range(x0 + 11, x0 + 25, 4):
        rect(img, sx, y0 + 2, 1, 6, light)
    rect(img, x0 + 25, y0 + 2, 1, 6, (255, 60, 60) if f % 2 else (240, 240, 240))
    # cab
    rect(img, x0 + 2, y0 + 2, 6, 1, P["W"])
    rect(img, x0 + 1, y0 + 3, 7, 6, P["W"])
    rect(img, x0 + 2, y0 + 3, 4, 3, P["C"])
    px(img, x0 + 1, y0 + 7, P["Y"])
    # beacon
    beacon = P["O"] if f % 2 == 0 else dim(P["O"], 0.3)
    rect(img, x0 + 4, y0 + 1, 2, 1, beacon)
    # chassis and wheels
    rect(img, x0, y0 + 9, 26, 1, P["g"])
    for wx in (x0 + 3, x0 + 18, x0 + 22):
        rect(img, wx, y0 + 10, 3, 3, P["w"])
        px(img, wx + 1, y0 + 11, P["G"] if f % 2 else P["W"])


def intro_truck(kind: str = "black") -> Anim:
    frames = []
    xs = list(range(FRONT_W, -28, -3))
    for f, x in enumerate(xs):
        img = canvas(FRONT_W, FRONT_H)
        for dx in range(0, FRONT_W, 8):  # road
            rect(img, dx + 1, 15, 4, 1, P["G"])
        _truck(img, x, 1, f, body=(0, 170, 70) if kind == "black" else (235, 175, 0))
        for k in range(3):  # smoke behind the truck
            sx = x + 27 + k * 3 + (f % 2)
            px(img, sx, 9 - k, dim(P["w"], 1 - k * 0.3))
        frames.append(img)
    return Anim(f"intro_truck_{kind}", frames, fps=15, kind="intro")


# =========================================================================== DISHES
PLATE = [
    "................",
    ".....WWWWWW.....",
    "...WWwwwwwwWW...",
    "..WwwWWWWWWwwW..",
    "..WwWWWWWWWWwW..",
    ".WwWWWWWWWWWWwW.",
    ".WwWWWWWWWWWWwW.",
    ".WwWWWWWWWWWWwW.",
    ".WwWWWWWWWWWWwW.",
    ".WwWWWWWWWWWWwW.",
    "..WwWWWWWWWWwW..",
    "..WwwWWWWWWwwW..",
    "...WWwwwwwwWW...",
    ".....WWWWWW.....",
    "................",
    "................",
]
SPONGE = ["lllll", "lllll", "YYYYY", "YYYYY"]
DIRT = [(6, 5), (7, 5), (9, 7), (5, 8), (10, 9), (8, 10), (6, 10)]


def dishes() -> Anim:
    frames, holds = [], []
    sponge_x = [-2, -2, 1, 4, 7, 10, 13, 16, 16, 16]
    rng = random.Random(3)
    for f, sx in enumerate(sponge_x):
        img = canvas()
        blit(img, PLATE)
        for dx, dy in DIRT:
            if dx > sx + 2 or f < 2:
                px(img, dx, dy, P["N"])
        if 2 <= f <= 7:
            for _ in range(4):
                bx, by = sx + rng.randint(-2, 4), rng.randint(2, 8)
                px(img, bx, by, P["c"])
        blit(img, SPONGE, sx, 9)
        if f >= 8:  # the "clean" sparkle
            s = P["Y"] if f == 8 else P["W"]
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                px(img, 11 + dx, 4 + dy, s)
            px(img, 4, 10, P["W"] if f == 8 else P["Y"])
        frames.append(img)
        holds.append(3 if f in (0, 9) else 1)
    return Anim("dishes", frames, fps=6, holds=holds)


def intro_bubbles() -> Anim:
    rng = random.Random(7)
    bubbles = [[rng.uniform(0, FRONT_W), rng.uniform(16, 40), rng.choice((1, 1, 2)), rng.uniform(0.5, 1.2), rng.uniform(0, 6)] for _ in range(22)]
    frames = []
    for f in range(30):
        img = canvas(FRONT_W, FRONT_H)
        for b in bubbles:
            x, y, r, v, ph = b
            cx = int(x + math.sin(f / 3 + ph) * 1.5)
            cy = int(y - f * v)
            if r == 1:
                px(img, cx, cy, P["c"])
                if f % 3 == 0:
                    px(img, cx + 1, cy - 1, P["W"])
            else:
                for dx, dy in ((0, -2), (1, -1), (2, 0), (1, 1), (0, 2), (-1, 1), (-2, 0), (-1, -1)):
                    px(img, cx + dx, cy + dy, P["C"])
                px(img, cx - 1, cy - 1, P["W"])
        frames.append(img)
    return Anim("intro_bubbles", frames, fps=12, kind="intro")


# =========================================================================== LAUNDRY
SHIRT = [
    "....BBBbbBBB....",
    "..BBBBBBBBBBBB..",
    ".BBBBBBBBBBBBBB.",
    "BBBBBBBBBBBBBBBB",
    "BBB.BBBBBBBB.BBB",
    ".B..BBBBBBBB..B.",
    "....BBBBBBBB....",
    "....BBBBBBBB....",
    "....BBBBBBBB....",
    "....BBBBBBBB....",
    "....BBBBBBBB....",
    "....BBBBBBBB....",
    "....bbbbbbbb....",
]
SHIRT_NO_SLEEVES = [
    "....BBBbbBBB....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bBBBBBBb....",
    "....bbbbbbbb....",
]
FOLDED = ["bbbbbbbb", "BBBBBBBB", "BBBBBBBB", "bbbbbbbb"]


def _pile(img: Image.Image) -> None:
    rect(img, 3, 12, 10, 2, P["R"]); rect(img, 3, 13, 10, 1, P["r"])
    rect(img, 3, 14, 10, 2, P["L"]); rect(img, 3, 15, 10, 1, P["l"])


def laundry() -> Anim:
    frames, holds = [], []
    img = canvas(); blit(img, SHIRT, 0, 1); frames.append(img); holds.append(4)
    img = canvas(); blit(img, SHIRT_NO_SLEEVES, 0, 1); frames.append(img); holds.append(2)
    img = canvas(); blit(img, ["....bbbbbbbb...."] + ["....BBBBBBBB...."] * 5 + ["....bbbbbbbb...."], 0, 7); frames.append(img); holds.append(2)
    for y in (2, 5, 8):
        img = canvas(); _pile(img); blit(img, FOLDED, 4, y); frames.append(img); holds.append(1)
    for k in range(4):
        img = canvas(); _pile(img); blit(img, FOLDED, 4, 8)
        s = P["Y"] if k % 2 == 0 else P["W"]
        cx, cy = (13, 4) if k < 2 else (2, 5)
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, cx + dx, cy + dy, s)
        frames.append(img); holds.append(2)
    return Anim("laundry", frames, fps=6, holds=holds)


def washer() -> Anim:
    frames = []
    for f in range(8):
        img = canvas()
        rect(img, 1, 0, 14, 16, P["W"])
        rect(img, 2, 1, 12, 2, P["w"])
        px(img, 3, 2, P["L"] if f % 2 else P["l"]); rect(img, 9, 2, 4, 1, P["g"])
        for y in range(4, 15):  # porthole
            for x in range(2, 14):
                d = (x - 7.5) ** 2 + (y - 9.0) ** 2
                if d <= 26:
                    px(img, x, y, P["g"] if d > 17 else P["b"])
        a = f * math.pi / 4
        for k, col in enumerate(("R", "Y", "L")):
            ang = a + k * 2.1
            px(img, int(7.5 + math.cos(ang) * 2.6), int(9 + math.sin(ang) * 2.6), P[col])
        px(img, 6, 7, P["c"])
        frames.append(img)
    return Anim("washer", frames, fps=8)


# =========================================================================== QUIET PLEASE (VIDEO CALL)
def video_call() -> Anim:
    hair = [P["N"], P["Y"], P["n"], P["O"]]
    shirt = [P["R"], P["L"], P["M"], P["C"]]
    tiles = [(2, 3), (8, 3), (2, 7), (8, 7)]
    frames = []
    for f in range(8):
        img = canvas()
        rect(img, 1, 2, 14, 9, P["g"])
        rect(img, 2, 3, 12, 7, P["b"])
        speaker = (f // 2) % 4
        for k, (tx, ty) in enumerate(tiles):
            if k == speaker:
                rect(img, tx, ty, 6, 3, (30, 80, 200))
            px(img, tx + 2, ty, hair[k]); px(img, tx + 3, ty, hair[k])
            px(img, tx + 2, ty + 1, P["S"]); px(img, tx + 3, ty + 1, P["S"])
            rect(img, tx + 1, ty + 2, 4, 1, shirt[k])
        rect(img, 2, 6, 12, 1, (10, 25, 90))
        rect(img, 0, 11, 16, 1, P["w"])
        rect(img, 1, 12, 14, 1, P["g"])
        if f % 2 == 0:
            px(img, 14, 2, P["R"])
        frames.append(img)
    return Anim("video_call", frames, fps=4)


def intro_hush() -> Anim:
    frames, holds = [], []
    word = "CHUT!"
    for n in range(1, len(word) + 1):
        img = canvas(FRONT_W, FRONT_H)
        draw_text5(img, word[:n], 6, 1, P["W"], scale=2, spacing=1)
        frames.append(img); holds.append(2)
    for k in range(6):
        img = canvas(FRONT_W, FRONT_H)
        draw_text5(img, word, 6, 1, P["R"] if k % 2 == 0 else P["W"], scale=2, spacing=1)
        frames.append(img); holds.append(2)
    return Anim("intro_hush", frames, fps=10, holds=holds, kind="intro")


# =========================================================================== HEATING
WINDOW = [
    "WWWWWW",
    "WccWcW",
    "WccWcW",
    "WccWcW",
    "WWWWWW",
    "WccWcW",
    "WccWcW",
    "WWWWWW",
]


def heating() -> Anim:
    frames = []
    for f in range(8):
        img = canvas()
        blit(img, WINDOW, 0, 2)
        for x in range(8, 16, 2):  # radiator
            rect(img, x, 10, 1, 6, P["w"])
        rect(img, 8, 11, 8, 1, P["g"]); rect(img, 8, 14, 8, 1, P["g"])
        for k in range(3):  # heat escaping, pushed by the wind
            hx = 9 + k * 2 + (f % 3)
            hy = 8 - (f + k) % 3
            px(img, hx, hy, P["O"] if (f + k) % 2 else P["R"])
        for k, row in enumerate((3, 6, 8)):  # draught
            sx = 6 + ((f * 2 + k * 3) % 10)
            for d in range(3):
                px(img, sx + d, row, dim(P["C"], 1 - d * 0.25))
        fx = 6 + (f * 2) % 10
        px(img, fx, 1 + f % 2, P["W"])
        frames.append(img)
    return Anim("heating", frames, fps=6)


def intro_draught() -> Anim:
    rng = random.Random(11)
    streaks = [[rng.uniform(-72, 0), rng.randint(0, 15), rng.uniform(3, 6), rng.randint(4, 10)] for _ in range(14)]
    flakes = [[rng.uniform(-60, 0), rng.uniform(0, 15), rng.uniform(2, 4), rng.uniform(0, 6)] for _ in range(10)]
    frames = []
    for f in range(32):
        img = canvas(FRONT_W, FRONT_H)
        for x, y, v, ln in streaks:
            hx = int(x + f * v)
            for d in range(ln):
                px(img, hx - d, y, dim(P["c"], max(0.15, 1 - d / ln)))
        for x, y, v, ph in flakes:
            fx, fy = int(x + f * v), int(y + math.sin(f / 2 + ph) * 1.5)
            px(img, fx, fy, P["W"])
            if f % 2:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    px(img, fx + dx, fy + dy, dim(P["W"], 0.5))
        frames.append(img)
    return Anim("intro_draught", frames, fps=14, kind="intro")


# =========================================================================== AWAY
def plane() -> Anim:
    frames = []
    clouds = [(2, 11), (11, 3), (16, 13)]
    for f in range(8):
        img = canvas()
        for cx, cy in clouds:
            x = (cx - f * 2) % 22 - 4
            rect(img, x, cy, 4, 1, P["w"]); rect(img, x + 1, cy - 1, 2, 1, P["w"])
        bob = (0, 0, 1, 1, 0, 0, -1, -1)[f]
        blit(img, PLANE, 3, 5 + bob)
        px(img, 2, 7 + bob, P["O"] if f % 2 else P["R"])
        frames.append(img)
    return Anim("plane", frames, fps=6)


def intro_plane() -> Anim:
    frames = []
    for f, x in enumerate(range(-12, FRONT_W + 4, 3)):
        img = canvas(FRONT_W, FRONT_H)
        for cx, cy in ((10, 12), (34, 3), (58, 11)):
            rect(img, cx - f // 3, cy, 6, 1, P["g"]); rect(img, cx + 1 - f // 3, cy - 1, 3, 1, P["g"])
        y = 6 - x // 20
        for d in range(1, 14):  # trail
            px(img, x - d, y + 2 + (d // 20), dim(P["w"], max(0.1, 1 - d / 14)))
        blit(img, PLANE, x, y)
        frames.append(img)
    return Anim("intro_plane", frames, fps=14, kind="intro")


# =========================================================================== WEATHER
def _sun(img: Image.Image, cx: float, cy: float, r: float, phase: float, rays: bool = True) -> None:
    for y in range(img.height):
        for x in range(img.width):
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                px(img, x, y, P["Y"] if d < r - 0.8 else P["O"])
    if rays:
        for k in range(8):
            a = phase + k * math.pi / 4
            for rr in (r + 1.6, r + 2.6):
                px(img, round(cx + math.cos(a) * rr), round(cy + math.sin(a) * rr), P["Y"] if rr < r + 2 else P["O"])


def sun() -> Anim:
    frames = []
    for f in range(4):
        img = canvas(); _sun(img, 7.5, 7.5, 3.3, f * math.pi / 16); frames.append(img)
    return Anim("sun", frames, fps=5)


def cloudy() -> Anim:
    frames = []
    for f in range(6):
        img = canvas()
        off = (0, 1, 1, 0, -1, -1)[f]
        blit(img, CLOUD, 4 - off, 2, {"W": P["w"], "w": P["g"]})
        blit(img, CLOUD, 1 + off, 7)
        frames.append(img)
    return Anim("cloudy", frames, fps=3)


def partly_cloudy() -> Anim:
    frames = []
    for f in range(6):
        img = canvas()
        _sun(img, 10.5, 5.0, 2.8, f * math.pi / 12)
        blit(img, CLOUD, (0, 1, 1, 0, -1, -1)[f], 8)
        frames.append(img)
    return Anim("partly_cloudy", frames, fps=4)


def rain() -> Anim:
    frames = []
    for f in range(6):
        img = canvas()
        blit(img, CLOUD, 1, 1, {"W": P["w"], "w": P["g"]})
        for k, x in enumerate((3, 6, 9, 12, 5, 10)):
            y = 8 + ((f * 2 + k * 3) % 8)
            px(img, x, y, P["C"]); px(img, x, y - 1, P["B"])
        frames.append(img)
    return Anim("rain", frames, fps=8)


def snow() -> Anim:
    frames = []
    for f in range(8):
        img = canvas()
        blit(img, CLOUD, 1, 1)
        for k, x in enumerate((3, 7, 11, 5, 13)):
            y = 8 + ((f + k * 2) % 8)
            xx = x + (1 if (f + k) % 4 < 2 else 0)
            px(img, xx, y, P["W"])
            if k % 2 == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    px(img, xx + dx, y + dy, dim(P["W"], 0.4))
        frames.append(img)
    return Anim("snow", frames, fps=4)


def storm() -> Anim:
    frames = []
    for f in range(8):
        img = canvas()
        flash = f in (3, 4)
        blit(img, CLOUD, 1, 1, {"W": P["W"] if flash else P["g"], "w": P["w"] if flash else P["G"]})
        if f in (3, 4, 5):
            blit(img, BOLT, 6, 8)
        for k, x in enumerate((3, 12)):
            y = 8 + ((f * 2 + k * 4) % 8)
            px(img, x, y, P["C"])
        frames.append(img)
    return Anim("storm", frames, fps=6)


def fog() -> Anim:
    frames = []
    for f in range(6):
        img = canvas()
        for k, y in enumerate((3, 6, 9, 12)):
            off = (f + k * 2) % 6 - 3 if k % 2 else 3 - (f + k * 2) % 6
            for x in range(1, 15):
                if (x + off) % 7 not in (0, 1):
                    px(img, x, y, P["w"] if k % 2 else P["g"])
        frames.append(img)
    return Anim("fog", frames, fps=4)


def wind() -> Anim:
    frames = []
    for f in range(8):
        img = canvas()
        for k, (y, ln) in enumerate(((4, 10), (8, 13), (12, 8))):
            x0 = (f * 2 + k * 5) % 16 - 6
            for d in range(ln):
                px(img, x0 + d, y + (1 if d == ln - 1 else 0), P["c"] if d > 2 else P["w"])
            px(img, x0 + ln, y + 1, P["c"]); px(img, x0 + ln, y + 2, P["c"])
        frames.append(img)
    return Anim("wind", frames, fps=8)


def night() -> Anim:
    frames = []
    stars = [(2, 3), (13, 2), (4, 12), (14, 11), (11, 14)]
    for f in range(6):
        img = canvas()
        for y in range(16):
            for x in range(16):
                if math.hypot(x - 7, y - 8) <= 5.2 and math.hypot(x - 9.5, y - 6.5) > 4.2:
                    px(img, x, y, P["J"])
        for k, (sx, sy) in enumerate(stars):
            px(img, sx, sy, P["W"] if (f + k) % 3 else P["G"])
        frames.append(img)
    return Anim("night", frames, fps=3)


# =========================================================================== FUN FACT
BULB = [
    "......YYYY......",
    ".....YYYYYY.....",
    "....YYWYYYYY....",
    "....YWYYYYYY....",
    "....YYYYYYYY....",
    "....YYYYYYYY....",
    ".....YYYYYY.....",
    "......YYYY......",
    "......wwww......",
    "......gggg......",
    "......wwww......",
    ".......gg.......",
]


def bulb() -> Anim:
    states = ["off", "off", "on", "off", "on", "rays", "rays2", "rays", "rays2"]
    frames = []
    for st in states:
        img = canvas()
        if st == "off":
            blit(img, BULB, 0, 2, {"Y": P["G"], "W": P["g"]})
            px(img, 7, 6, P["o"]); px(img, 8, 6, P["o"])
        else:
            blit(img, BULB, 0, 2)
            if st.startswith("rays"):
                pts = [(7, 0), (8, 0), (2, 3), (13, 3), (1, 7), (14, 7), (2, 11), (13, 11)] if st == "rays" else \
                      [(7, 1), (8, 1), (3, 2), (12, 2), (2, 7), (13, 7), (3, 10), (12, 10)]
                for x, y in pts:
                    px(img, x, y, P["Y"])
        frames.append(img)
    return Anim("bulb", frames, fps=4)


# =========================================================================== BIRTHDAY
CAKE = [
    "..WWWWWWWWWWWW..",
    ".WWPWWWPWWWPWWW.",
    ".PPPPPPPPPPPPPP.",
    ".PPPPPPPPPPPPPP.",
    ".WWWWWWWWWWWWWW.",
    ".NNNNNNNNNNNNNN.",
    ".NNNNNNNNNNNNNN.",
    "wwwwwwwwwwwwwwww",
]


def cake() -> Anim:
    rng = random.Random(5)
    frames = []
    for f in range(6):
        img = canvas()
        blit(img, CAKE, 0, 7)
        for c in (3, 8, 12):
            rect(img, c, 4, 1, 3, P["c"] if c != 8 else P["Y"])
            px(img, c, 5, P["W"])
            if f % 2 == 0:
                px(img, c, 3, P["Y"]); px(img, c, 2, P["O"])
            else:
                px(img, c, 3, P["O"]); px(img, c + (1 if c != 12 else -1), 2, P["Y"])
        for _ in range(5):
            px(img, rng.randint(2, 13), rng.randint(9, 10), P[rng.choice("YCLW")])
        frames.append(img)
    return Anim("cake", frames, fps=6)


def intro_fireworks() -> Anim:
    rng = random.Random(21)
    rockets = [(10, 0, 5, "R"), (36, 6, 4, "Y"), (60, 3, 6, "C"), (24, 14, 5, "M"), (50, 18, 4, "L")]
    confetti = [[rng.uniform(0, 72), rng.uniform(-30, 0), rng.choice("RYCLMP")] for _ in range(26)]
    frames = []
    for f in range(36):
        img = canvas(FRONT_W, FRONT_H)
        for x, y, col in confetti:
            px(img, int(x + math.sin(f / 2 + x) * 1), int(y + f * 0.8), P[col])
        for rx, start, peak, col in rockets:
            t = f - start
            if t < 0:
                continue
            if t < 5:  # rising
                px(img, rx, 15 - t * 2, P["W"]); px(img, rx, 16 - t * 2, P["O"])
            elif t < 14:  # burst
                rad = min(peak, (t - 4) * 1.3)
                fade = 1.0 if t < 10 else 0.5
                for k in range(10):
                    a = k * math.pi / 5
                    px(img, round(rx + math.cos(a) * rad), round(5 + math.sin(a) * rad * 0.8), dim(P[col], fade))
                if t < 7:
                    px(img, rx, 5, P["W"])
        frames.append(img)
    return Anim("intro_fireworks", frames, fps=12, kind="intro")


def gift() -> Anim:
    frames = []
    for f, lift in enumerate((0, 0, 1, 3, 2, 0, 0, 0)):
        img = canvas()
        rect(img, 2, 8, 12, 8, P["R"]); rect(img, 7, 8, 2, 8, P["Y"])
        rect(img, 1, 5 - lift, 14, 3, P["r"]); rect(img, 7, 5 - lift, 2, 3, P["Y"])
        blit(img, ["YY..YY", ".YYYY.", "..YY.."], 5, 2 - lift)
        if lift >= 2:
            for x, y in ((3, 1), (12, 0), (14, 3)):
                px(img, x, y - (lift - 2), P["W"] if f % 2 else P["Y"])
        frames.append(img)
    return Anim("gift", frames, fps=6)


HEART = [
    ".RR...RR.",
    "RRRR.RRRR",
    "RRRRRRRRR",
    "RRRRRRRRR",
    ".RRRRRRR.",
    "..RRRRR..",
    "...RRR...",
    "....R....",
]
HEART_BIG = [
    "..RRR...RRR..",
    ".RRRRR.RRRRR.",
    "RRRWRRRRRRRRR",
    "RRWRRRRRRRRRR",
    "RRRRRRRRRRRRR",
    ".RRRRRRRRRRR.",
    "..RRRRRRRRR..",
    "...RRRRRRR...",
    "....RRRRR....",
    ".....RRR.....",
    "......R......",
]


def heart() -> Anim:
    frames, holds = [], []
    img = canvas(); blit(img, HEART, 4, 4); frames.append(img); holds.append(3)
    img = canvas(); blit(img, HEART_BIG, 2, 2); frames.append(img); holds.append(1)
    img = canvas(); blit(img, HEART, 4, 4); frames.append(img); holds.append(1)
    img = canvas(); blit(img, HEART_BIG, 2, 2); frames.append(img); holds.append(2)
    return Anim("heart", frames, fps=6, holds=holds)


# =========================================================================== MISC
BELL = [
    "...YY...",
    "..YYYY..",
    ".YYYYYY.",
    ".YYYYYY.",
    ".YYYYYY.",
    "YYYYYYYY",
    "yyyyyyyy",
    "...OO...",
]


def bell() -> Anim:
    frames = []
    for f, tilt in enumerate((0, -1, -2, -1, 0, 1, 2, 1)):
        img = canvas()
        blit(img, BELL, 4 + tilt, 3)
        px(img, 8, 2, P["w"])
        if abs(tilt) == 2:
            side = 1 if tilt > 0 else -1
            for k in range(3):
                px(img, 8 + side * (6 + (k % 2)), 4 + k * 2, P["W"])
        frames.append(img)
    return Anim("bell", frames, fps=8)


BUBBLE = [
    ".WWWWWWWWWWWW.",
    "WWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWW",
    ".WWWWWWWWWWWW.",
    "...WWW........",
    "...WW.........",
    "...W..........",
]


def speech() -> Anim:
    frames = []
    for n in range(4):
        img = canvas()
        blit(img, BUBBLE, 1, 3)
        for k in range(n):
            rect(img, 4 + k * 3, 6, 2, 2, P["b"])
        frames.append(img)
    return Anim("speech", frames, fps=3)


# =========================================================================== MORE CHORES AND GAMES
BED = [
    "N...............",
    "N...............",
    "N.WWW...........",
    "NWWWWBBBBBBBBBB.",
    "NNNNBBBBBBBBBBBN",
    "NBBBBBBBBBBBBBBN",
    "NNNNNNNNNNNNNNNN",
    "N..............N",
    "N..............N",
]


def bed() -> Anim:
    """Bedtime: a bed, and the Zs drifting up from it."""
    frames = []
    z = ["CCC", "..C", ".C.", "C..", "CCC"]
    for f in range(6):
        img = canvas()
        blit(img, BED, 0, 7)
        for k in range(2):
            age = (f + k * 3) % 6
            x, y = 6 + k * 4 + age // 2, 5 - age
            blit(img, z if age < 4 else ["cc", ".c", "cc"], x, y)
        frames.append(img)
    return Anim("bed", frames, fps=3)


def pencil() -> Anim:
    """Homework: a pencil working its way across an exercise book."""
    frames = []
    for f in range(6):
        img = canvas()
        rect(img, 1, 3, 12, 12, P["W"])
        rect(img, 1, 3, 1, 12, P["R"])  # the margin
        for y in (6, 9, 12):
            rect(img, 3, y, 9, 1, P["c"])
        done = min(f, 4)
        rect(img, 3, 6, 2 * done, 1, P["b"])  # the line being written
        tip_x, tip_y = 3 + 2 * done, 6
        for k in range(7):  # the pencil, leaning to the right
            x, y = tip_x + k, tip_y - k
            px(img, x, y, P["G"] if k == 0 else P["J"] if k == 1 else P["P"] if k == 6 else P["Y"])
            px(img, x + 1, y, P["G"] if k == 0 else P["y"] if 1 < k < 6 else P["p"] if k == 6 else P["J"])
        if f == 5:
            for x, y in ((12, 13), (14, 12), (13, 10)):  # done: little sparks
                px(img, x, y, P["Y"])
        frames.append(img)
    return Anim("pencil", frames, fps=4, holds=[2, 1, 1, 1, 1, 4])


POT = ["OOOOOOOO", "oOOOOOOo", ".OOOOOO.", ".oOOOOo.", ".oooooo."]


def plant() -> Anim:
    """Water the plants: drops fall, the sprout grows, a flower opens."""
    frames = []
    for f in range(8):
        img = canvas()
        blit(img, POT, 4, 11)
        rect(img, 5, 10, 6, 1, P["n"])
        grow = min(f, 5)
        for k in range(1 + grow):
            px(img, 8, 9 - k, P["L"])
        if grow >= 2:
            rect(img, 9, 7, 2, 1, P["L"])
            px(img, 10, 6, P["l"])
        if grow >= 3:
            rect(img, 5, 6, 3, 1, P["L"])
            px(img, 5, 5, P["l"])
        if grow >= 5:
            for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)):
                px(img, 8 + dx, 3 + dy, P["P"])
            px(img, 8, 3, P["Y"])
        if f < 5:
            for k, x in enumerate((3, 12, 7)):
                y = (f * 2 + k * 3) % 9
                px(img, x, y, P["C"])
                px(img, x, y - 1, P["c"])
        frames.append(img)
    return Anim("plant", frames, fps=4, holds=[1, 1, 1, 1, 1, 2, 4, 4])


def paw() -> Anim:
    """Feed the pet: a bowl, and a paw print that insists."""
    frames = []
    for f in range(6):
        img = canvas()
        blit(img, ["RRRRRRRRRR", "rRRRRRRRRr", ".rrrrrrrr."], 3, 12)
        for k in range(4):  # kibble in the bowl
            px(img, 5 + k * 2, 11, P["N"])
        beat = 1 if f in (1, 4) else 0
        blit(img, [".NNNN.", "NNNNNN", "NNNNNN", ".NNNN."], 5, 5 - beat)  # the pad
        for k, (x, y) in enumerate(((4, 3), (6, 1), (9, 1), (11, 3))):  # four toes, one after the other
            if f >= min(k, 3) or f >= 3:
                rect(img, x, y - beat, 2, 2, P["N"])
        frames.append(img)
    return Anim("paw", frames, fps=4, holds=[1, 1, 1, 3, 1, 3])


def plate() -> Anim:
    """Lay the table / dinner's ready: a plate, a fork, a knife, and something hot."""
    frames = []
    for f in range(4):
        img = canvas()
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 10)
                if d <= 4.6:
                    px(img, x, y, P["W"] if d > 3 else P["w"] if d > 2.2 else P["O"])
        rect(img, 0, 5, 1, 3, P["w"])  # the fork
        rect(img, 2, 5, 1, 3, P["w"])
        rect(img, 0, 8, 3, 1, P["w"])
        rect(img, 1, 9, 1, 6, P["w"])
        rect(img, 14, 5, 1, 10, P["w"])  # the knife
        rect(img, 15, 5, 1, 5, P["W"])
        for k, x in enumerate((6, 8, 10)):  # steam
            y = 4 - (f + k) % 4
            px(img, x + (f + k) % 2, y, P["c"])
            px(img, x, y + 1, P["w"])
        frames.append(img)
    return Anim("plate", frames, fps=4)


def laugh() -> Anim:
    """A joke: a face laughing until it cries."""
    frames = []
    for f in range(6):
        img = canvas()
        up = 1 if f % 2 else 0
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 8.5 + up)
                if d <= 6.6:
                    px(img, x, y, P["Y"] if d < 5.8 else P["y"])
        for x0 in (4, 9):  # eyes screwed shut
            px(img, x0, 6 - up, P["n"])
            px(img, x0 + 1, 5 - up, P["n"])
            px(img, x0 + 2, 6 - up, P["n"])
        rect(img, 4, 9 - up, 8, 1, P["n"])  # a wide open mouth
        rect(img, 5, 10 - up, 6, 2, P["r"])
        rect(img, 6, 12 - up, 4, 1, P["R"])
        rect(img, 5, 10 - up, 6, 1, P["W"])
        if f in (2, 3, 4):  # tears of joy
            px(img, 2, 7 + (f - 2) * 2, P["C"])
            px(img, 13, 6 + (f - 2) * 2, P["C"])
        frames.append(img)
    return Anim("laugh", frames, fps=6)


DOTS = {1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (2, 0), (0, 2), (2, 2)],
        5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)], 6: [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2)]}


def dice() -> Anim:
    """Who does it? A die that rolls, and settles."""
    frames = []
    for f, face in enumerate((3, 6, 1, 5, 2, 4, 4)):
        img = canvas()
        hop = (2, 0, 1, 0, 1, 0, 0)[f]
        rect(img, 3, 3 - hop, 10, 10, P["W"])
        for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
            px(img, x, y - hop, P["K"])
        rect(img, 3, 13 - hop, 10, 1, P["w"])
        for dx, dy in DOTS[face]:
            rect(img, 4 + dx * 3, 4 + dy * 3 - hop, 2, 2, P["R"] if f == 6 else P["G"])
        if hop == 0 and f < 6:
            rect(img, 4, 14, 8, 1, P["g"])  # its shadow when it lands
        frames.append(img)
    return Anim("dice", frames, fps=6, holds=[1, 1, 1, 1, 1, 2, 8])


CUP = [
    "..YYYYYYYY..",
    "YYYYYYYYYYYY",
    "Y.YYYYYYYY.Y",
    "Y.YYYYYYYY.Y",
    ".YYYYYYYYYY.",
    "...YYYYYY...",
    "....YYYY....",
    ".....yy.....",
    ".....yy.....",
    "...yyyyyy...",
    "..NNNNNNNN..",
]


def trophy() -> Anim:
    """A streak: a cup, and a glint travelling across it."""
    frames = []
    for f in range(6):
        img = canvas()
        blit(img, CUP, 2, 3)
        x = 4 + f * 2
        for k in range(4):
            if 3 <= x - k <= 12:
                px(img, x - k, 4 + k, P["J"])
        if f in (1, 4):
            sx, sy = (13, 2) if f == 1 else (2, 5)
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                px(img, sx + dx, sy + dy, P["W"])
        frames.append(img)
    return Anim("trophy", frames, fps=5)


QUESTION = [
    ".MMMMMM.",
    "MMMMMMMM",
    "MM....MM",
    "......MM",
    ".....MM.",
    "....MM..",
    "...MM...",
    "...MM...",
    "........",
    "...MM...",
    "...MM...",
]


def question() -> Anim:
    """Quiz: a question mark that will not sit still."""
    frames = []
    for f, tilt in enumerate((0, 1, 0, -1)):
        img = canvas()
        blit(img, QUESTION, 4 + tilt, 2)
        if f % 2 == 0:
            px(img, 1, 3 + f, P["Y"])
            px(img, 14, 9 - f, P["C"])
        frames.append(img)
    return Anim("question", frames, fps=3)


# =========================================================================== registry
ICONS: dict[str, Callable[[], Anim]] = {
    "bin_black": bin_black,
    "bin_yellow": bin_yellow,
    "dishes": dishes,
    "laundry": laundry,
    "washer": washer,
    "video_call": video_call,
    "heating": heating,
    "plane": plane,
    "sun": sun,
    "cloudy": cloudy,
    "partly_cloudy": partly_cloudy,
    "rain": rain,
    "snow": snow,
    "storm": storm,
    "fog": fog,
    "wind": wind,
    "night": night,
    "bulb": bulb,
    "cake": cake,
    "gift": gift,
    "heart": heart,
    "bell": bell,
    "speech": speech,
    "bed": bed,
    "pencil": pencil,
    "plant": plant,
    "paw": paw,
    "plate": plate,
    "laugh": laugh,
    "dice": dice,
    "trophy": trophy,
    "question": question,
}
INTROS: dict[str, Callable[[], Anim]] = {
    "truck_black": lambda: intro_truck("black"),
    "truck_yellow": lambda: intro_truck("yellow"),
    "bubbles": intro_bubbles,
    "hush": intro_hush,
    "draught": intro_draught,
    "plane": intro_plane,
    "fireworks": intro_fireworks,
}


def build() -> dict[str, Anim]:
    """Every message icon and intro scene, by name (intros are prefixed with ``intro_``)."""
    out: dict[str, Anim] = {}
    for name, fn in ICONS.items():
        a = fn()
        a.name = name
        out[name] = a
    for name, fn in INTROS.items():
        a = fn()
        a.name = f"intro_{name}"
        a.kind = "intro"
        out[a.name] = a
    return out


def to_gif(anim: Anim, scale: int = 8, grid: bool = True) -> bytes:
    """Enlarged GIF with an LED-matrix look, for previews."""
    import io

    frames = []
    for img in anim.frames:
        big = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        if grid and scale >= 4:
            pix = big.load()
            for y in range(big.height):
                for x in range(big.width):
                    if x % scale == scale - 1 or y % scale == scale - 1:
                        pix[x, y] = (12, 12, 14)
        frames.append(big)
    buf = io.BytesIO()
    durations = [int(1000 * h / anim.fps) for h in anim.holds]
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=1)
    return buf.getvalue()
