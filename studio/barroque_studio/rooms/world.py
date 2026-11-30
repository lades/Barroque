"""Room 5 - world tour: works and places from beyond Europe, all public domain or original scenes.

Handscrolls from Japan and China (made to be unrolled sideways: a 72x16 strip is their natural
format), an Egyptian frieze, prints, a mosaic, two NASA photographs, and a few places.
"""

from __future__ import annotations

import math
import random

from ..draw import (Art, anime, big, canvas, disk, ellipse, get, glow, lerp, line, poly, put, rect, scroll, speckle,
                    sprite, stars, vgrad, W, H)

INK = (48, 40, 32)
PAPER = (188, 170, 132)


def _paper(img, seed: int, base=PAPER) -> None:
    """Old paper or silk: a warm ground with a little grain."""
    rect(img, 0, 0, img.width - 1, img.height - 1, base)
    speckle(img, (0, 0, img.width - 1, img.height - 1), [lerp(base, (255, 255, 255), 0.08), lerp(base, (0, 0, 0), 0.08)],
            0.25, seed)


# --------------------------------------------------------------------------- Scrolls of Frolicking Animals (Japan)
RABBIT = [".k.k....", ".k.k....", ".k.k....", ".kkk....", "kkkkk...", "kkwkk...", ".kkkkkk.", "..kkkkkk", "..kkkkk.",
          "..kkkk..", "..k..k..", ".kk..kk."]
RABBIT_FALL = ["kk..kk..", ".k..k...", ".kkkk...", "kkkkkk..", "kkkkkkk.", ".kkkkkk.", "...kkwkk", "...kkkkk", "....kkk.",
               "....k.k.", "....k.k.", "....k.k."]
FROG_WIN = ["k......k", ".k....k.", ".kw..wk.", ".kkkkkk.", "kkkkkkkk", ".kkkkkk.", "..kkkk..", "..kkkk..", ".kkkkkk.",
            ".kk..kk.", "kk....kk"]
FROG_LAUGH = ["k.k..k.k", ".k....k.", ".kkkkkk.", "kkkkkkkk", "kwkkkkwk", ".kkkkkk.", "..k..k.."]
MONKEY = ["..kkk..", ".kksk..", ".kkkk..", "kkkkkk.", ".kkkk.k", ".k..k.k", "k...kk."]


def _frolic_canvas(v: int):
    img = big(144, H)
    _paper(img, 7)
    pal = {"k": INK, "w": PAPER, "s": (150, 120, 90)}
    for x in range(0, 144, 9):  # tufts of autumn grass, in quick brush strokes
        sway = (x // 9 + v) % 2
        line(img, x + 2, 15, x + 1 + sway, 12, (95, 100, 70))
        line(img, x + 3, 15, x + 4 + sway, 13, (95, 100, 70))
    # scene 1: the frog has just thrown the rabbit, and lets everyone know
    sprite(img, FROG_WIN, 14, 4 - v % 2, pal)
    for k in range(3):  # his breath, drawn as it is in the scroll
        put(img, 24 + k * 2, 5 - k - v % 2, INK)
    sprite(img, RABBIT_FALL, 30, 4, pal)
    sprite(img, FROG_LAUGH, 44, 8 + v % 2, pal)  # two frogs on their backs, helpless with laughter
    sprite(img, FROG_LAUGH, 54, 8 + (v + 1) % 2, pal)
    # scene 2: a monkey makes off with something, a rabbit and a frog on his heels
    sprite(img, MONKEY, 76, 7 + v % 2, pal)
    line(img, 82, 7 + v % 2, 85, 5 + v % 2, (95, 100, 70))  # the stolen branch
    sprite(img, [r[::-1] for r in RABBIT], 90, 2 + (v + 1) % 2, pal)
    line(img, 90, 8, 87, 5, INK)  # a long stick, brandished
    sprite(img, FROG_WIN, 104, 4 + v % 2, pal)
    # scene 3: an archery contest, a lotus leaf for a target
    sprite(img, RABBIT, 122, 3, pal)
    line(img, 131, 8, 136, 8, INK)
    ellipse(img, 140, 9, 2.5, 3, (110, 125, 85))
    put(img, 140, 9, INK)
    return img


def frolicking_animals():
    return scroll(_frolic_canvas, axis="x", step=2, variants=2, every=3, wrap=True)


# --------------------------------------------------------------------------- Five Oxen (China)
def _ox(img, x: int, coat, dark, head_dx: int, head_dy: int, step: int, spots: bool = False) -> None:
    """One ox, 22 pixels long: heavy body, low head, the walk suggested by a single raised leg."""
    ellipse(img, x + 11, 8, 8.5, 3.6, coat)
    ellipse(img, x + 5, 7, 3.5, 3.2, coat)  # the hump of the withers
    for lx, lift in ((x + 5, step == 0), (x + 8, False), (x + 15, step == 1), (x + 18, False)):  # legs
        rect(img, lx, 10, lx + 1, 14 - (1 if lift else 0), dark)
        put(img, lx, 15 - (1 if lift else 0), (40, 32, 26))
    hx, hy = (x + 1 + head_dx, 8 + head_dy) if head_dx <= 0 else (x + 20 + head_dx, 8 + head_dy)
    ellipse(img, hx, hy, 2.6, 2.2, coat)  # the head
    put(img, hx - (1 if head_dx <= 0 else -1), hy, (30, 25, 20))  # the eye
    for s in (-1, 1):  # horns
        put(img, hx + s * 2, hy - 2, (225, 215, 190))
        put(img, hx + s * 3, hy - 3, (225, 215, 190))
    tx = x + 20 if head_dx <= 0 else x + 2  # tail, on the other end
    line(img, tx, 7, tx + (2 if head_dx <= 0 else -2), 12, dark)
    if spots:
        for sx, sy in ((x + 8, 7), (x + 12, 9), (x + 15, 6), (x + 10, 6)):
            ellipse(img, sx, sy, 1.6, 1.1, (228, 222, 205))


def _oxen_canvas(v: int):
    img = big(160, H)
    _paper(img, 11, (176, 156, 112))
    herd = [  # (coat, legs, head offset, head height, spotted) - five temperaments, as in the scroll
        ((176, 120, 60), (120, 80, 40), -1, 2, False),    # the tawny one, grazing
        ((60, 52, 46), (40, 34, 30), -1, -1, True),        # black with white patches, head high
        ((132, 62, 40), (90, 44, 30), -1, 0, False),       # dark red, facing us
        ((205, 170, 110), (150, 115, 70), -1, 1, False),   # pale yellow, licking its lips
        ((44, 40, 40), (28, 26, 26), -1, 1, False),        # black, with a rope through its nose
    ]
    for k, (coat, dark, hdx, hdy, spots) in enumerate(herd):
        _ox(img, 6 + k * 32, coat, dark, hdx, hdy, (v + k) % 2, spots)
    put(img, 6 + 3 * 32, 10, (225, 140, 130))  # the tongue of the fourth
    line(img, 6 + 4 * 32 - 1, 9, 6 + 4 * 32 - 4, 12, (190, 60, 50))  # the red rope of the fifth
    bush = (70, 96, 60)
    ellipse(img, 26 + 3, 13.5, 2.5, 1.5, bush)  # the scroll's one and only bush
    return img


def five_oxen():
    return scroll(_oxen_canvas, axis="x", step=2, variants=2, every=4, wrap=True)


# --------------------------------------------------------------------------- Meidum Geese (Egypt)
GOOSE = ["......kkk.", ".....kkwb.", ".....kk...", "..gggkk...", ".gwwwggg..", "kgwwwwggg.", ".rrrgggg..", "...o..o..."]
GOOSE_PECK = ["..........", "..........", "..gggkk...", ".gwwwgkk..", "kgwwwwgkk.", ".rrrgggkkk", ".......kwb", "...o..o..."]
GEESE_PECK = [0, 0, 0, 1, 1, 0, 0, 2, 2, 0]


def meidum_geese(f: int = 0):
    img, _ = canvas()
    rect(img, 0, 0, 71, 15, (150, 138, 118))
    speckle(img, (0, 0, 71, 15), [(160, 148, 128), (136, 124, 104)], 0.3, 4)  # painted plaster, 4,600 years on
    rect(img, 0, 14, 71, 15, (112, 98, 76))
    pal = {"k": (46, 40, 36), "w": (226, 220, 204), "g": (120, 116, 108), "r": (150, 84, 54), "o": (205, 125, 55),
           "b": (215, 150, 60)}
    who = GEESE_PECK[f]
    for k, x0 in enumerate((2, 13, 24)):  # three geese walking left...
        rows = GOOSE_PECK if (who == 1 and k == 0) else GOOSE
        sprite(img, [r[::-1] for r in rows], x0, 6, pal)
    for k, x0 in enumerate((38, 49, 60)):  # ...three walking right: the frieze is a mirror
        rows = GOOSE_PECK if (who == 2 and k == 2) else GOOSE
        sprite(img, rows, x0, 6, pal)
    for x0 in (10, 35, 36, 58):  # tufts of grass and small red flowers
        line(img, x0, 13, x0, 11, (86, 110, 70))
        put(img, x0, 10, (190, 70, 50))
    return img


# --------------------------------------------------------------------------- Sudden Shower over Shin-Ohashi Bridge
def sudden_shower(f: int = 0):
    img, _ = canvas()
    vgrad(img, (22, 24, 34), (110, 124, 140), 0, 5)  # the black cloud that gives the print its mood
    vgrad(img, (132, 146, 160), (150, 164, 176), 5, 7)
    rect(img, 0, 7, 71, 7, (58, 66, 76))  # the far bank, a grey silhouette
    for x in range(0, 72, 5):
        put(img, x + (x // 5) % 3, 6, (58, 66, 76))
    vgrad(img, (116, 150, 178), (70, 104, 140), 8, 15)
    for x in range(2, 72, 7):  # ripples
        put(img, (x + f) % 72, 9 + (x * 3) % 6, (150, 178, 198))
    raft = 52 + (f // 2) % 6  # a log raft, poled along the far side
    rect(img, raft, 9, raft + 6, 9, (120, 96, 60))
    line(img, raft + 3, 9, raft + 3, 7, (48, 44, 40))
    # the bridge crosses the picture on a slant, low on the left
    for x in range(0, 60):
        y = 13 - x * 0.09
        rect(img, x, y, x, y + 1, (196, 156, 84))
        put(img, x, y - 1, (150, 112, 60))  # handrail
    for x in range(4, 60, 9):  # piers
        y = 15 - x * 0.09
        rect(img, x, y, x + 1, 15, (88, 66, 40))
    walkers = [(8, 1, (214, 190, 110)), (20, 1, (60, 80, 130)), (26, 1, (214, 190, 110)), (44, -1, (180, 70, 60))]
    for x0, way, cloak in walkers:  # caught in the rain: straw hats, mats over the head, one umbrella
        x = (x0 + way * f) % 58
        y = 11 - x * 0.09
        rect(img, x, y - 1, x, y, (40, 36, 34))
        rect(img, x - 1, y - 3, x + 1, y - 2, cloak)
    rng = random.Random(9)
    for _ in range(34):  # the rain, in two directions, as Hiroshige cut it
        x0, y0, lean = rng.randrange(84), rng.randrange(16), rng.choice((2, 3))
        y = (y0 + f * 5) % 20 - 2
        x = x0 - (f * 5) // lean - 4
        for d in range(3):
            put(img, x - d // lean, y + d, (36, 40, 48))
    return img


# --------------------------------------------------------------------------- Fine Wind, Clear Morning (Red Fuji)
def red_fuji(f: int = 0):
    img, _ = canvas()
    vgrad(img, (36, 74, 150), (120, 160, 205), 0, 15)
    for row, y in enumerate((2, 4, 6, 8)):  # mackerel sky: rows of small white clouds, drifting
        for x in range(-6 + (row * 5 + f) % 9, 72, 9):
            rect(img, x, y, x + 3 + row % 2, y, (232, 236, 240))
            put(img, x + 1, y - 1, (214, 222, 232))
    peak = 48
    for y in range(1, 16):  # the cone: brick red, darker at the base
        half_l = (y - 1) * 2.7 + 0.5
        half_r = (y - 1) * 1.5 + 0.5
        for x in range(int(peak - half_l), int(peak + half_r) + 1):
            put(img, x, y, lerp((196, 78, 48), (132, 46, 34), (y - 1) / 14))
    for dx, length in ((-2, 4), (-1, 5), (0, 4), (1, 5), (2, 3), (-4, 2)):  # streaks of snow running down from the top
        for k in range(length):
            put(img, peak + dx + (k // 2) * (1 if dx > 0 else -1 if dx < 0 else 0), 1 + k, (240, 240, 235))
    rng = random.Random(3)
    for x in range(72):  # the forest at its foot: a stipple of blue-green
        top = 13 + int(1.2 * math.sin(x / 5))
        for y in range(top, 16):
            if rng.random() < 0.8:
                put(img, x, y, rng.choice([(30, 76, 70), (46, 96, 78), (24, 60, 62)]))
    return img


# --------------------------------------------------------------------------- The Great Wall
def great_wall(f: int = 0):
    img, _ = canvas()
    vgrad(img, (150, 190, 225), (225, 215, 195), 0, 9)
    for k, (base, amp, c) in enumerate(((9, 2.0, (150, 170, 175)), (11, 2.5, (110, 140, 125)), (13, 2.0, (72, 112, 78)))):
        for x in range(W):  # three ranges of hills, greener as they come closer
            top = base - int(amp * math.sin(x / (9 + k * 3) + k * 2) + 0.8 * math.sin(x / 3.1 + k))
            for y in range(max(0, top), 16):
                put(img, x, y, c)
    mist = 18 + (f * 2) % 90  # a bank of mist drifting through the valley
    for x in range(mist - 14, mist):
        if 0 <= x < W:
            put(img, x, 10, lerp(get(img, x, 10), (235, 235, 230), 0.5))
            put(img, x, 11, lerp(get(img, x, 11), (235, 235, 230), 0.3))
    wall, shade = (196, 178, 140), (140, 124, 96)
    path = []
    for x in range(0, 72):  # the wall rides the crests, from the foreground up to the tower on the right third
        t = x / 71
        y = 14 - 9 * t + 2.2 * math.sin(t * 9) * (1 - t)
        path.append((x, y))
    for x, y in path:
        rect(img, x, y, x, y + 1 + (1 if x < 30 else 0), wall)
        put(img, x, y + 2 + (1 if x < 30 else 0), shade)
        if x % 2 == 0:
            put(img, x, y - 1, wall)  # crenellations
    for tx in (14, 48, 66):  # watchtowers
        ty = path[tx][1]
        rect(img, tx - 2, ty - 4, tx + 2, ty + 1, wall)
        rect(img, tx - 2, ty - 4, tx + 2, ty - 4, shade)
        put(img, tx, ty - 2, (60, 50, 40))
        for cx in (tx - 2, tx, tx + 2):
            put(img, cx, ty - 5, wall)
    for k in range(3):  # swallows
        x = (10 + k * 9 + f * 3) % 80 - 4
        put(img, x, 2 + k + (f + k) % 2, (50, 50, 60))
        put(img, x + 1, 1 + k + (f + k) % 2, (50, 50, 60))
    return img


# --------------------------------------------------------------------------- Taj Mahal
def taj_mahal(f: int = 0):
    img, _ = canvas()
    vgrad(img, (96, 112, 170), (240, 176, 140), 0, 9)  # dawn
    glow(img, 60, 9, 12, (255, 214, 160), 0.6, 0.6)
    marble, shade, dark = (238, 232, 222), (176, 166, 168), (112, 96, 104)
    rect(img, 6, 10, 65, 10, (170, 120, 104))  # the red sandstone terrace
    rect(img, 23, 5, 48, 9, marble)  # the main block
    rect(img, 23, 5, 26, 9, shade)
    rect(img, 45, 5, 48, 9, shade)
    rect(img, 33, 6, 38, 9, dark)  # the great arch
    put(img, 33, 6, marble)
    put(img, 38, 6, marble)
    for x in (29, 42):
        rect(img, x, 7, x + 1, 8, dark)
    ellipse(img, 35.5, 3.2, 4.6, 3.2, marble)  # the dome
    for y in range(1, 6):
        put(img, 39, y, shade)
    put(img, 35, 0, (224, 190, 110))  # the finial
    for cx in (27, 44):  # the two smaller domes
        ellipse(img, cx, 4, 1.8, 1.3, marble)
    for x in (12, 18, 53, 59):  # four minarets
        rect(img, x, 2, x + 1, 9, marble)
        put(img, x + 1, 5, shade)
        put(img, x, 1, shade)
    building = (marble, shade, dark)
    vgrad(img, (86, 116, 150), (40, 62, 92), 11, 15)  # the long pool
    for y in range(11, 16):  # the reflection, upside down and broken by ripples
        sy = 10 - (y - 10)
        shift = round(0.8 * math.sin(y * 1.7 + f * 0.9))
        for x in range(6, 66):
            c = get(img, x, sy)
            if c in building and (x + y + f) % 4:
                put(img, x + shift, y, lerp(get(img, x + shift, y), c, 0.5))
    for x0 in (2, 5, 66, 69):  # cypresses along the water
        rect(img, x0, 6, x0, 10, (34, 72, 50))
    return img


# --------------------------------------------------------------------------- Mask of Tutankhamun
def tutankhamun(f: int = 0):
    img, _ = canvas((10, 8, 6))
    glow(img, 24, 7, 22, (70, 48, 14), 0.8, 0.7)
    gold, deep, lapis, face = (226, 172, 52), (150, 104, 30), (36, 62, 150), (246, 206, 96)
    for y in range(0, 16):  # the nemes: gold and lapis stripes, flaring out to the shoulders
        half = 5.5 + y * 0.8 if y < 11 else 14.5
        for x in range(int(24 - half), int(24 + half) + 1):
            put(img, x, y, lapis if (y + abs(x - 24) // 3) % 2 == 0 else gold)
    ellipse(img, 24, 7.2, 5.4, 6.6, deep)  # the face, set off by its own shadow
    ellipse(img, 24, 7.0, 4.4, 5.8, face)
    rect(img, 19, 0, 29, 1, gold)  # the brow band
    put(img, 24, 0, (200, 60, 50))  # the cobra and the vulture, side by side
    put(img, 23, 0, (70, 150, 170))
    for s in (-1, 1):  # eyes, lined with lapis and drawn out towards the temples
        x0 = 24 + s * 2
        rect(img, min(x0, x0 + s), 6, max(x0, x0 + s), 6, (24, 20, 18))
        rect(img, min(x0, x0 + s * 2), 5, max(x0, x0 + s * 2), 5, lapis)
        put(img, x0 + s * 2, 6, lapis)
    rect(img, 24, 7, 24, 9, deep)  # nose
    rect(img, 23, 11, 25, 11, (190, 110, 70))  # lips
    rect(img, 23, 13, 25, 15, lapis)  # the braided false beard
    put(img, 24, 13, gold)
    put(img, 24, 15, gold)
    signs = [[".#.", "#.#", ".#.", "###", ".#.", ".#."], [".#.", "###", ".#.", "...", "###", "..."],
             ["##.", "###", ".##", ".#.", ".#.", "##."], ["...", "#.#", ".#.", "#.#", ".#.", "..."],
             ["#..", "##.", "#..", "#..", "#..", "#.."], ["...", "###", "#.#", "###", ".#.", "#.."]]
    colours = [gold, (70, 150, 170), (200, 60, 50), gold, (70, 150, 170), gold]
    for k, (rows, c) in enumerate(zip(signs, colours)):  # a line of signs, in the colours of the inlays
        sprite(img, rows, 43 + k * 5, 5, {"#": c})
    for y in (2, 13):
        line(img, 42, y, 71, y, deep)
    band = (f * 4) % 44 - 6  # torchlight sliding across the gold
    for y in range(16):
        x = band + 8 - y // 3
        if get(img, x, y) in (gold, face):
            put(img, x, y, (255, 240, 170))
    return img


# --------------------------------------------------------------------------- Moai (Rapa Nui)
MOAI = ["kkkk.", "kkkk.", "kkkkk", "kkkk.", "kkkkk", ".kkk.", ".kkk.", "kkkkk", "kkkkk", "kkkkk"]


def moai(f: int = 0):
    img, _ = canvas()
    t = f / 8
    vgrad(img, lerp((70, 60, 120), (40, 36, 90), t), lerp((245, 150, 80), (230, 110, 70), t), 0, 11)
    sun_y = 8.5 + t * 2.5
    disk(img, 50, sun_y, 3, (255, 214, 130))  # the sun going down into the Pacific
    glow(img, 50, sun_y, 12, (255, 180, 100), 0.6, 0.6)
    rect(img, 0, 11, 71, 12, (60, 70, 110))  # the sea
    for x in range(44, 57):
        if (x + f) % 2:
            put(img, x, 11 + (x % 2), (250, 190, 120))
    stone = (36, 30, 34)
    poly(img, [(0, 16), (0, 12), (30, 11), (56, 13), (72, 14), (72, 16)], (30, 44, 32))  # the grassy slope
    for x0, top in ((8, 3), (16, 1), (24, 0), (32, 2), (39, 4)):  # their backs to the sea, as on the ahu
        sprite(img, MOAI, x0, top + 2, {"k": stone})
        put(img, x0 + 1, top + 4, (120, 96, 90))  # the heavy brow catches the last light
    rect(img, 6, 12, 45, 13, (46, 40, 42))  # the stone platform
    if f >= 5:  # first stars
        for x, y in ((6, 1), (58, 2), (66, 5), (14, 0))[: f - 4]:
            put(img, x, y, (230, 230, 210))
    return img


# --------------------------------------------------------------------------- Savanna at dusk
GIRAFFE = [".......kk", "......kkk", "......k..", ".....kk..", ".....k...", "....kk...", ".kkkkk...", "kkkkkk...",
           ".kkkkk...", ".k..k....", ".k..k....", ".k..k...."]
ELEPHANT = ["...kkkkk...", "..kkkkkkkk.", ".kkkkkkkkkk", "kkkkkkkkk.k", ".kkkkkkk..k", ".kk...kk...", ".kk...kk..."]


def savanna(f: int = 0):
    img, _ = canvas()
    vgrad(img, (120, 50, 70), (250, 150, 60), 0, 11)
    disk(img, 48, 9, 4.5, (255, 226, 150))  # a huge sun, sitting on the horizon at the right third
    glow(img, 48, 9, 13, (255, 190, 100), 0.5)
    rect(img, 0, 12, 71, 15, (24, 18, 16))
    k = (24, 18, 16)
    line(img, 20, 12, 20, 6, k)  # an umbrella acacia
    line(img, 20, 8, 16, 5, k)
    line(img, 20, 7, 25, 4, k)
    ellipse(img, 20, 3.5, 9, 1.6, k)
    ellipse(img, 15, 4.5, 4, 1, k)
    walk = f // 2
    sprite(img, GIRAFFE, 34 - walk % 3, 0, {"k": k})  # the giraffe ambles off, the elephants follow the sun
    sprite(img, ELEPHANT, 54 + walk % 4, 5 + (f % 2) * 0, {"k": k})
    sprite(img, [r[:8] for r in ELEPHANT[2:]], 46 + walk % 4, 8, {"k": k})  # a calf
    for n in range(3):  # birds going home
        x = (60 - n * 6 - f * 2) % 72
        put(img, x, 2 + n, (40, 26, 30))
        put(img, x + 1, 1 + n + f % 2, (40, 26, 30))
    return img


# --------------------------------------------------------------------------- American Gothic
GOTHIC_LOOK = [0, 0, 1, 1, 0, 2, 0, 0]


def american_gothic(f: int = 0):
    look = GOTHIC_LOOK[f]
    img, _ = canvas()
    vgrad(img, (150, 180, 205), (196, 208, 205), 0, 6)
    rect(img, 0, 7, 71, 15, (62, 96, 58))  # lawn
    for cx in (4, 12, 66):  # round trees
        disk(img, cx, 4.5, 3, (52, 88, 52))
    board, line_c = (214, 208, 190), (176, 170, 152)
    poly(img, [(34, 6), (51, 0), (68, 6), (68, 16), (34, 16)], board)  # the farmhouse gable
    for y in range(7, 16, 2):
        line(img, 34, y, 68, y, line_c)
    poly(img, [(33, 6), (51, -1), (69, 6), (69, 5), (51, -2), (33, 5)], (120, 110, 100))
    rect(img, 49, 4, 53, 10, (60, 62, 70))  # the pointed window that names the painting
    put(img, 49, 4, board)
    put(img, 53, 4, board)
    put(img, 51, 3, (60, 62, 70))
    line(img, 51, 4, 51, 10, board)
    line(img, 49, 7, 53, 7, board)
    skin, shade = (224, 184, 150), (176, 136, 108)
    # her: hair pulled back, a sideways glance, cameo at the collar
    rect(img, 13, 3, 17, 8, skin)
    rect(img, 13, 2, 17, 3, (120, 84, 50))
    put(img, 12, 4, (120, 84, 50))
    eye = 1 if look == 1 else 0
    put(img, 14 + eye, 5, (40, 32, 28))
    put(img, 16 + eye, 5, (40, 32, 28))
    put(img, 15, 7, shade)
    rect(img, 11, 9, 19, 15, (70, 52, 44))
    rect(img, 14, 9, 16, 9, (236, 232, 222))
    put(img, 15, 10, (190, 120, 70))
    speckle(img, (11, 11, 19, 15), [(110, 88, 70)], 0.3, 6)
    # him: bald, round glasses, and not one for small talk
    rect(img, 23, 2, 28, 8, skin)
    rect(img, 23, 1, 28, 1, shade)
    for x in (24, 27):
        put(img, x, 4, (236, 236, 230) if look != 2 else skin)
        put(img, x, 5, (40, 32, 28) if look != 2 else shade)
    put(img, 25, 4, (90, 80, 70))
    put(img, 26, 4, (90, 80, 70))
    rect(img, 25, 7, 26, 7, shade)
    rect(img, 21, 9, 30, 15, (40, 40, 46))  # dark jacket over dungarees
    rect(img, 24, 9, 27, 15, (70, 100, 150))
    rect(img, 25, 9, 26, 10, (232, 228, 218))
    fork = (120, 122, 128)  # the pitchfork, dead centre of the original, on the left third here
    line(img, 32, 3, 32, 15, (130, 100, 60))
    for x in (30, 32, 34):
        line(img, x, 1, x, 5, fork)
    line(img, 30, 5, 34, 5, fork)
    rect(img, 30, 11, 31, 12, skin)  # his fist on the handle
    return img


# --------------------------------------------------------------------------- La Calavera Catrina
def catrina(f: int = 0):
    img, _ = canvas()
    _paper(img, 13, (206, 190, 150))
    ink = (40, 34, 30)
    bone = (232, 226, 206)
    cx = 48
    ellipse(img, cx, 5.5, 15, 2.6, ink)  # the brim of a hat far too big, which is the whole point
    ellipse(img, cx, 3, 7, 3, ink)
    for k, (dx, dy) in enumerate(((-9, 2), (-4, 0), (2, -1), (8, 1), (12, 3))):  # feathers and flowers piled on top
        bob = (f + k) % 2
        disk(img, cx + dx, 2 + dy - bob, 1.6, (226, 120, 60) if k % 2 else (200, 70, 110))
        put(img, cx + dx, 2 + dy - bob, (250, 220, 120))
    line(img, cx - 13, 3, cx - 17, 0 + f % 2, ink)  # an ostrich plume
    line(img, cx - 14, 4, cx - 19, 2 + f % 2, ink)
    ellipse(img, cx, 9.5, 4.2, 3.4, bone)  # the skull
    for s in (-1, 1):
        disk(img, cx + s * 2, 9, 1.1, ink)
    put(img, cx, 11, ink)
    jaw = 1 if f % 4 in (1, 2) else 0  # she laughs: the jaw drops
    rect(img, cx - 2, 12 + jaw, cx + 2, 13 + jaw, bone)
    for x in range(cx - 2, cx + 3, 2):
        put(img, x, 12 + jaw, ink)
    rect(img, cx - 1, 14 + jaw, cx + 1, 15, bone)  # neck
    for s in (-1, 1):  # ribbons
        line(img, cx + s * 5, 12, cx + s * 8, 15, (200, 70, 110))
    rng = random.Random(5)
    for _ in range(9):  # marigold petals for the Day of the Dead
        x0, y0 = rng.randrange(0, 30), rng.randrange(16)
        put(img, x0 + round(math.sin((f + y0) / 2)), (y0 + f * 2) % 16, (240, 150, 40))
    return img


# --------------------------------------------------------------------------- Black Square
SQUARE_PIXEL = [None, None, None, (0, 0), (0, 0), (1, 0), (1, 1), (0, 1), (0, 0), None]
SQUARE_HOLDS = [24, 8, 8, 2, 6, 3, 3, 3, 6, 12]


def black_square(f: int = 0):
    img, _ = canvas()
    rect(img, 0, 0, 71, 15, (222, 216, 200))
    speckle(img, (0, 0, 71, 15), [(210, 204, 188), (230, 226, 212)], 0.2, 2)  # the white has yellowed since 1915
    rect(img, 29, 1, 42, 14, (14, 13, 12))
    for x, y in ((31, 3), (38, 6), (34, 11), (40, 12)):  # and the black has cracked
        put(img, x, y, (44, 40, 36))
    at = SQUARE_PIXEL[f]
    if at:  # one LED wakes up inside it, has a look round, and thinks better of it
        put(img, 35 + at[0], 7 + at[1], (255, 250, 230))
    return img


# --------------------------------------------------------------------------- The Sistine Madonna's cherubs
CHERUB_EYES = [0, 0, 1, 1, 0, 0, 2, 0]


def sistine_cherubs(f: int = 0):
    eyes = CHERUB_EYES[f]
    img, _ = canvas()
    vgrad(img, (150, 160, 170), (206, 196, 170), 0, 13)
    for cx, cy, r in ((8, 4, 5), (36, 2, 6), (62, 5, 5), (22, 9, 4), (50, 10, 4)):  # clouds, which are faces if you squint
        ellipse(img, cx, cy, r, r * 0.45, (222, 218, 204))
    rect(img, 0, 13, 71, 15, (92, 66, 44))  # the ledge they have been leaning on for five hundred years
    rect(img, 0, 13, 71, 13, (130, 98, 66))
    skin, shade, curl = (236, 196, 164), (196, 150, 120), (150, 100, 56)

    def cherub(cx: int, chin_on_hand: bool, flap: int) -> None:
        wing = (150, 96, 70) if chin_on_hand else (96, 118, 96)
        for s in (-1, 1):  # small wings, not much use
            poly(img, [(cx + s * 3, 8), (cx + s * 7, 5 - flap), (cx + s * 8, 9), (cx + s * 4, 11)], wing)
        ellipse(img, cx, 7.5, 3.2, 3.2, skin)  # a round head
        rect(img, cx - 3, 4, cx + 3, 5, curl)
        put(img, cx - 3, 6, curl)
        put(img, cx + 3, 6, curl)
        ey = 7 if eyes != 1 else 6  # eyes raised to heaven: is it nearly over?
        for s in (-1, 1):
            put(img, cx + s + (1 if eyes == 2 else 0), ey, (50, 40, 36))
        put(img, cx, 9, (190, 110, 100))
        rect(img, cx - 4, 11, cx + 4, 12, skin)  # arms folded on the ledge
        rect(img, cx - 4, 12, cx + 4, 12, shade)
        if chin_on_hand:
            rect(img, cx + 2, 9, cx + 3, 11, skin)
            put(img, cx + 3, 9, shade)

    cherub(24, True, f % 2)
    cherub(48, False, (f + 1) % 2)
    return img


# --------------------------------------------------------------------------- Cave canem (Pompeii)
LETTERS = {
    "C": ["###", "#..", "#..", "#..", "###"], "A": [".#.", "#.#", "###", "#.#", "#.#"], "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "E": ["###", "#..", "##.", "#..", "###"], "N": ["#.#", "###", "###", "#.#", "#.#"], "M": ["#.#", "###", "#.#", "#.#", "#.#"],
}
DOG = ["..........kk.", ".........kkkk", "k........kwkk", ".k......kkkkr", ".kkkkkkkkkk..", "..kkkkkkkkk..", "..kkkkkkkk...",
       "..kk....kk...", ".kk.....kk...", ".k......k...."]
BARK = [0, 0, 1, 0, 1, 0, 0, 0]


def cave_canem(f: int = 0):
    bark = BARK[f]
    img, _ = canvas()
    rng = random.Random(8)
    for y in range(16):  # tesserae: no two the same white
        for x in range(72):
            put(img, x, y, rng.choice([(226, 220, 204), (212, 206, 190), (234, 230, 216), (200, 194, 180)]))
    tile = (32, 30, 30)
    for x in range(0, 72, 2):  # a black border, stone by stone
        put(img, x, 0, tile)
        put(img, x + 1, 15, tile)
    pal = {"k": tile, "w": (236, 232, 220), "r": (190, 50, 44)}
    sprite(img, DOG, 14, 3 - bark, pal)  # the dog, on his chain, straining towards the visitor
    line(img, 15, 7 - bark, 15 - 2 - f % 2, 4, tile)  # tail
    rect(img, 22, 6 - bark, 23, 7 - bark, (190, 50, 44))  # red collar
    line(img, 22, 8 - bark, 6, 13, (120, 110, 100))  # the chain
    if bark:
        for dx, dy in ((2, -2), (3, 0), (2, 2)):
            put(img, 27 + dx, 5 + dy, (190, 50, 44))
    for word, x, y in (("CAVE", 48, 2), ("CANEM", 46, 9)):  # "beware of the dog": the oldest sign on a front door
        for ch in word:
            for j, row in enumerate(LETTERS[ch]):
                for i, v in enumerate(row):
                    if v == "#":
                        put(img, x + i, y + j, tile)
            x += 4
    return img


# --------------------------------------------------------------------------- Pale Blue Dot
def pale_blue_dot(f: int = 0):
    img, _ = canvas((6, 6, 8))
    rng = random.Random(1)
    for y in range(16):  # camera noise
        for x in range(72):
            if rng.random() < 0.18:
                put(img, x, y, (14, 13, 16))
    for x0, width, c in ((14, 5, (70, 50, 36)), (30, 4, (40, 56, 48)), (44, 7, (96, 66, 40)), (61, 3, (50, 44, 64))):
        for y in range(16):  # rays of sunlight scattered in the lens: Voyager 1 was looking back past the Sun
            for x in range(x0, x0 + width):
                xx = x + (15 - y) // 3
                edge = 0.5 if x in (x0, x0 + width - 1) else 1.0
                put(img, xx, y, lerp(get(img, xx, y), c, edge))
    twinkle = (150, 180, 235) if f % 6 else (190, 210, 250)
    put(img, 50, 5, twinkle)  # that's here. That's home. That's us. Six billion kilometres away.
    return img


# --------------------------------------------------------------------------- Earthrise
EARTH = ["...bwwbb...", ".bbwwwbbbb.", "bwwbbbgwwbb", "wwbbbggbwwb", "bbbwwbbbbwb", "dbbwwwbbbbd", ".ddddddddd."]


def earthrise(f: int = 0):
    img, _ = canvas((0, 0, 0))
    stars(img, 14, 21, 9, [(120, 120, 130), (80, 80, 90)])
    rise = [10, 9, 8, 7, 6, 5, 5, 5][f]  # the Earth clears the horizon as Apollo 8 comes round
    sprite(img, EARTH, 19, rise - 3, {"b": (36, 84, 190), "w": (236, 240, 244), "g": (84, 120, 70), "d": (14, 30, 70)})
    for x in range(72):  # the lunar horizon: grey, cratered, and very close
        top = 11 + int(1.4 * math.sin(x / 15) + 0.7 * math.sin(x / 4.3))
        for y in range(top, 16):
            put(img, x, y, lerp((168, 164, 156), (60, 58, 56), (y - top) / 5))
    for x, y in ((8, 13), (17, 15), (30, 14), (44, 13), (58, 14), (66, 13)):
        rect(img, x, y, x + 1, y, (48, 46, 46))
        put(img, x + 2, y, (190, 186, 178))
    return img


ARTS = [
    Art("frolicking_animals", frolicking_animals, fps=6, cat="drawing", pan=True),
    Art("five_oxen", five_oxen, fps=6, pan=True),
    Art("meidum_geese", anime(meidum_geese, len(GEESE_PECK), [6, 3, 6, 2, 4, 6, 3, 2, 4, 6]), fps=4, centered=True),
    Art("sudden_shower", anime(sudden_shower, 12), fps=6, cat="print", focus=(24, 10)),
    Art("red_fuji", anime(red_fuji, 9), fps=2, cat="print", focus=(48, 4)),
    Art("great_wall", anime(great_wall, 12), fps=3, cat="monument", focus=(48, 5)),
    Art("taj_mahal", anime(taj_mahal, 6), fps=3, cat="monument", centered=True),
    Art("tutankhamun", anime(tutankhamun, 11), fps=4, cat="sculpture", focus=(24, 7)),
    Art("moai", anime(moai, 9, [6, 4, 4, 4, 4, 4, 4, 4, 12]), fps=3, cat="monument", focus=(24, 6)),
    Art("savanna", anime(savanna, 12), fps=3, cat="nature", focus=(48, 9)),
    Art("american_gothic", anime(american_gothic, len(GOTHIC_LOOK), [8, 4, 3, 6, 8, 1, 6, 4]), fps=4, focus=(24, 6)),
    Art("catrina", anime(catrina, 8), fps=4, cat="print", focus=(48, 9)),
    Art("black_square", anime(black_square, len(SQUARE_PIXEL), SQUARE_HOLDS), fps=4, centered=True),
    Art("sistine_cherubs", anime(sistine_cherubs, len(CHERUB_EYES), [8, 4, 6, 6, 4, 4, 3, 6]), fps=4, focus=(24, 8)),
    Art("cave_canem", anime(cave_canem, len(BARK)), fps=4, cat="mosaic", focus=(24, 7)),
    Art("pale_blue_dot", anime(pale_blue_dot, 6, [6, 6, 6, 6, 6, 2]), fps=3, cat="photo", focus=(50, 5)),
    Art("earthrise", anime(earthrise, 8, [3, 3, 3, 3, 3, 10, 10, 10]), fps=3, cat="photo", focus=(24, 5)),
]
