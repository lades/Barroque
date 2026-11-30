"""Room 6 - after dark: suggestive, never explicit. Off by default.

Three public-domain works (Fragonard, Rodin, Camille Claudel) and three bedroom-farce
gags where nothing is ever shown: it all happens behind a door, a folding screen or
the wall of a caravan. App setting: no / evenings only (9 pm - 6 am) / yes.
"""

from __future__ import annotations

import math

from ..draw import (Art, anime, canvas, disk, get, glow, lerp, line, poly, put, rect, sheet, speckle, sprite, stamp,
                    stars, vgrad)

HEART = ["k.k", "kkk", ".k."]


def heart(img, x, y, c=(235, 70, 100)):
    sprite(img, HEART, round(x), round(y), {"k": c})


# --------------------------------------------------------------------------- The Bolt (Fragonard)
BOLT = ["bas", "bas", "monte", "monte", "haut", "the_bolt", "coeur", "nuit"]
BOLT_HOLDS = [8, 1, 1, 1, 3, 2, 4, 10]


def the_bolt(f: int = 0):
    """He reaches for the bolt, she pretends to stop him... click."""
    step = BOLT[f]
    img, _ = canvas()
    vgrad(img, (70, 48, 30), (35, 22, 14))
    glow(img, 50, 5, 22, (190, 150, 90), 0.55, 0.7)
    poly(img, [(0, 0), (26, 0), (30, 6), (24, 16), (0, 16)], (140, 25, 28))  # the great red bed curtain
    for k in range(5):
        line(img, 4 + k * 5, 0, 2 + k * 5, 15, (185, 50, 45))
    poly(img, [(0, 11), (20, 9), (30, 12), (26, 16), (0, 16)], (225, 218, 200))  # rumpled sheets
    line(img, 4, 12, 22, 11, (190, 182, 165))
    rect(img, 4, 14, 9, 15, (95, 65, 40))  # the table and the apple
    put(img, 6, 13, (200, 40, 35))
    rect(img, 54, 0, 66, 15, (110, 78, 48))  # the door
    line(img, 54, 0, 54, 15, (80, 55, 32))
    bolt_x = 56 if step in ("the_bolt", "coeur", "nuit") else 59
    rect(img, bolt_x, 4, bolt_x + 3, 4, (210, 190, 120))  # the bolt
    rect(img, 55, 3, 56, 5, (150, 130, 80))
    gold, gold_hi = (220, 175, 80), (250, 220, 140)
    poly(img, [(36, 6), (40, 5), (44, 9), (46, 16), (32, 16), (34, 10)], gold)  # her, satin dress
    line(img, 39, 6, 43, 15, gold_hi)
    disk(img, 37, 4, 1.4, (230, 195, 160))
    put(img, 36, 3, (150, 110, 60))
    rect(img, 45, 4, 48, 11, (238, 234, 226))  # him, white shirt
    rect(img, 45, 12, 48, 15, (190, 168, 128))
    disk(img, 47, 2.5, 1.3, (225, 185, 150))
    hand = {"bas": (49, 8), "monte": (51, 6) if f == 2 else (52, 5), "haut": (54, 4)}.get(step, (55, 4))
    line(img, 48, 5, hand[0], hand[1], (238, 234, 226))  # his arm towards the bolt
    put(img, hand[0], hand[1], (225, 185, 150))
    line(img, 38, 5, min(hand[0] - 2, 46), max(hand[1], 3), (230, 195, 160))  # she holds his arm back
    if step == "the_bolt":
        for dx, dy in ((0, -2), (2, -1), (-1, -2)):
            put(img, 57 + dx, 4 + dy, (255, 240, 180))
    if step in ("coeur", "nuit"):
        heart(img, 41, 0)
    if step == "nuit":  # the lamp goes out
        for y in range(16):
            for x in range(72):
                put(img, x, y, lerp(get(img, x, y), (10, 6, 4), 0.55))
        heart(img, 41, 0, (200, 60, 90))
    return img


# --------------------------------------------------------------------------- The Kiss (Rodin)
def rodin_kiss(f: int = 0):
    img, _ = canvas()
    vgrad(img, (55, 58, 66), (25, 26, 30))
    marble, shade, deep = (232, 228, 218), (178, 173, 163), (125, 121, 113)
    fig = sheet()  # the subject, drawn apart and placed on a third
    rect(fig, 22, 12, 50, 15, (150, 146, 138))  # the rough rock
    poly(fig, [(23, 12), (26, 10), (47, 10), (50, 12)], (165, 160, 152))
    # him: seated, back straight, head bent towards her
    rect(fig, 29, 4, 32, 10, marble)
    disk(fig, 32, 2.6, 1.6, marble)
    line(fig, 29, 5, 29, 10, shade)
    rect(fig, 30, 10, 39, 11, marble)  # his thigh
    line(fig, 38, 11, 39, 15, marble)  # his leg
    line(fig, 37, 12, 37, 15, shade)
    # her: on his knees, leaning in, arm around his neck
    poly(fig, [(35, 4), (38, 4), (41, 10), (36, 10)], marble)
    disk(fig, 35.2, 2.6, 1.5, marble)
    line(fig, 34, 3, 29, 3, marble)  # the arm embracing him
    line(fig, 37, 5, 40, 10, shade)
    poly(fig, [(39, 9), (46, 8), (47, 10), (41, 11)], marble)  # her folded legs
    line(fig, 41, 11, 47, 10, shade)
    line(fig, 33, 2, 33, 4, deep)  # the small gap between the two faces
    put(fig, 34, 5, deep)
    band = (f * 3) % 30 - 6  # a spotlight glides over the marble
    for y in range(16):
        for x in range(band + 24, band + 27):
            c = get(fig, x, y)
            if sum(c) > 450:
                put(fig, x, y, lerp(c, (255, 255, 255), 0.6))
    if f % 10 >= 6:  # a small heart escapes
        heart(fig, 32.5, 1 - (f % 10 - 6) * 0.8)
    stamp(img, fig, -12)
    return img


# --------------------------------------------------------------------------- The Waltz (Camille Claudel)
def the_waltz(f: int = 0):
    img, _ = canvas()
    vgrad(img, (40, 35, 45), (20, 18, 24))
    bronze, patina, light = (80, 120, 92), (120, 165, 125), (170, 205, 160)
    sway = round(1.5 * math.sin(f / 8 * 2 * math.pi))
    rect(img, 40, 14, 54, 15, (60, 70, 62))  # the base
    cx = 46 + sway
    poly(img, [(cx - 3, 2), (cx + 1, 1), (cx + 3, 6), (cx + 1, 13), (cx - 5, 13), (cx - 4, 7)], bronze)  # the couple
    line(img, cx - 2, 3, cx - 3, 12, patina)
    line(img, cx + 1, 3, cx + 2, 9, light)
    disk(img, cx - 2, 1.5, 1.1, patina)  # the two heads leaning together
    disk(img, cx + 0.5, 1, 1.1, bronze)
    for k in range(7):  # the dress swirling and flying
        t = k / 6
        x = cx + 2 + k * 2.2
        y = 8 + 5 * t - 2 * math.sin(t * math.pi + f * 0.8)
        put(img, x, y, patina)
        put(img, x, y + 1, bronze)
        put(img, x - 1, y + 1, bronze)
    line(img, cx - 3, 13, cx - 5, 15, bronze)
    line(img, cx, 13, cx + 1, 15, bronze)
    for k in range(3):  # three beats
        age = (f + k * 3) % 8
        if age < 6:
            x, y = 10 + k * 6 + age, 10 - age
            put(img, x, y, (220, 200, 140))
            put(img, x + 1, y - 1, (220, 200, 140))
            put(img, x + 1, y - 2, (220, 200, 140))
    return img


# --------------------------------------------------------------------------- The rocking caravan
PEEK = [0, 0, 0, 0, 0, 0, 1, 2, 2, 2, 1, 0]


def rocking_caravan(f: int = 0):
    img, _ = canvas((8, 12, 32))
    vgrad(img, (8, 12, 34), (20, 28, 60), 0, 11)
    stars(img, 22, 4, 7)
    disk(img, 64, 2.5, 2, (240, 235, 200))
    disk(img, 65.2, 2, 1.6, (8, 12, 34))
    rect(img, 0, 12, 71, 15, (20, 45, 25))
    speckle(img, (0, 12, 71, 15), [(30, 60, 32), (15, 35, 18)], 0.4, 3)
    fig = sheet()  # the subject, drawn apart and placed on a third
    tilt = [0, 1, 0, -1][f % 4]  # the caravan rocks (the wind has nothing to do with it)
    cream, brown = (232, 222, 190), (150, 95, 55)
    for y in range(4, 12):
        dx = round(tilt * (12 - y) / 8)
        line(fig, 17 + dx, y, 43 + dx, y, cream)
    line(fig, 17 + tilt, 4, 43 + tilt, 4, (205, 195, 165))
    for y in (8, 9):
        line(fig, 17, y, 43, y, brown)
    rect(fig, 22 + tilt, 5, 27 + tilt, 7, (250, 160, 120) if f % 2 else (240, 120, 110))  # pink window
    rect(fig, 36, 6, 39, 11, (200, 185, 150))  # the door
    disk(fig, 29, 12, 1.5, (30, 30, 30))  # the wheel
    line(fig, 44, 11, 49, 12, (120, 120, 120))  # the drawbar
    rect(fig, 30 + tilt, 3, 32 + tilt, 3, (180, 170, 140))  # vent
    for k in range(3):  # hearts escape through the vent
        age = (f + k * 4) % 12
        if age < 9:
            heart(fig, 30 + tilt + (k - 1) * 2 + math.sin(age) * 1.2, 1 - age, lerp((240, 90, 120), (120, 40, 70), age / 9))
    stamp(img, fig, -5)
    poly(img, [(54, 12), (61, 5), (68, 12)], (225, 120, 40))  # the neighbour's tent
    line(img, 61, 5, 61, 12, (170, 80, 30))
    head = PEEK[f % len(PEEK)]
    if head:  # the neighbour pokes his head out
        put(img, 61, 11 - head, (225, 185, 150))
        put(img, 61, 10 - head, (90, 60, 40))
        if head == 2:
            sprite(img, [".kk", "..k", ".k.", "...", ".k."], 62, 3, {"k": (240, 240, 240)})
    return img


# --------------------------------------------------------------------------- The folding screen
GARMENTS = ["hat", "tie", "shirt", "sock", "hearts"]


def folding_screen(f: int = 0):
    img, _ = canvas()
    vgrad(img, (70, 40, 35), (40, 22, 20))
    glow(img, 27, 6, 12, (240, 180, 90), 0.6)
    rect(img, 27, 7, 28, 12, (240, 235, 220))  # the candle
    put(img, 27, 6, (255, 200, 80) if f % 2 else (255, 170, 60))
    rect(img, 0, 14, 71, 15, (90, 55, 35))  # the floorboards
    for k, x0 in enumerate((36, 44, 52)):  # the screen, three panels
        rect(img, x0, 3, x0 + 7, 14, (120, 28, 30))
        rect(img, x0 + 1, 4, x0 + 6, 13, (232, 220, 195))
        put(img, x0 + 2 + k, 6 + k, (230, 140, 160))
        put(img, x0 + 4, 9, (230, 140, 160))
        line(img, x0 + 1, 12, x0 + 5, 8, (90, 70, 50))
    glow(img, 47, 9, 6, (60, 40, 40), 0.25)  # two shadows behind the cloth
    piles = {"hat": [(10, 13, ["kkk", ".k."], (25, 25, 30))], "tie": [(14, 13, ["r", "r", "r"], (200, 40, 40))],
             "shirt": [(16, 13, ["www", "www"], (240, 240, 235))], "sock": [(20, 14, ["s", "ss"], (230, 230, 60))]}
    item = f // 3  # a garment comes over the screen every three frames
    phase = f % 3
    for k, name in enumerate(GARMENTS[:-1]):  # those already on the floor
        if k < item:
            x, y, rows, c = piles[name][0]
            sprite(img, rows, x, y - len(rows) + 1, {"k": c, "r": c, "w": c, "s": c})
    if item < 4:
        name = GARMENTS[item]
        x, y, rows, c = piles[name][0]
        t = (phase + 1) / 3
        fx = 47 + (x - 47) * t
        fy = 2 - 6 * math.sin(t * math.pi) + (y - 2) * t * t
        sprite(img, rows, round(fx), round(fy) - len(rows) + 1, {"k": c, "r": c, "w": c, "s": c})
    else:
        heart(img, 45, 1 - phase)
        heart(img, 50, 2 - phase, (250, 120, 150))
    return img


# --------------------------------------------------------------------------- Do not disturb
BELLBOY = [None, None, 70, 64, 58, 52, 46, 41, 41, 41, 41, 46, 52, 58, 64, 70, None, None]
BELLBOY_HOLDS = [6, 2, 1, 1, 1, 1, 1, 2, 3, 3, 2, 1, 1, 1, 1, 1, 2, 4]


def do_not_disturb(f: int = 0):
    img, _ = canvas()
    for x in range(72):  # striped wallpaper
        c = (140, 38, 48) if x % 4 < 2 else (120, 30, 40)
        for y in range(0, 12):
            put(img, x, y, c)
    line(img, 0, 11, 71, 11, (190, 160, 90))  # gilt skirting board
    rect(img, 0, 12, 71, 15, (70, 30, 35))  # carpet
    for x in range(0, 72, 6):
        put(img, x + 2, 14, (110, 50, 55))
    shake = [0, 1, 0, -1][f % 4] if f < 16 else 0  # the door trembles a little
    rect(img, 20 + shake, 1, 31 + shake, 11, (125, 85, 50))
    rect(img, 21 + shake, 2, 30 + shake, 10, (140, 98, 60))
    put(img, 29 + shake, 6, (220, 190, 100))  # handle
    sprite(img, ["kkk", "k.k", "kkk"], 24 + shake, 3, {"k": (220, 190, 100)})  # "12" plate
    swing = [0, 1, 0, -1][(f + 1) % 4]
    rect(img, 28 + shake + swing, 7, 30 + shake + swing, 10, (245, 245, 240))  # "Do not disturb"
    line(img, 28 + shake + swing, 8, 30 + shake + swing, 8, (200, 40, 40))
    for k in range(2):  # hearts slide under the door
        age = (f + k * 5) % 9
        heart(img, 24 + k * 3 + age * 0.4, 12 - age * 1.2, lerp((240, 90, 120), (150, 40, 60), age / 9))
    gx = BELLBOY[f]
    if gx is not None:  # the bellboy and his trolley
        rect(img, gx, 9, gx + 6, 9, (200, 200, 205))
        disk(img, gx + 3, 8, 1.6, (215, 215, 220))
        put(img, gx + 1, 10, (60, 60, 60))
        put(img, gx + 5, 10, (60, 60, 60))
        rect(img, gx + 8, 6, gx + 9, 10, (190, 40, 40))  # the bellboy in a red jacket
        put(img, gx + 8, 5, (225, 185, 150))
        put(img, gx + 8, 4, (190, 40, 40))  # his cap
        if f in (8, 9, 10):
            sprite(img, ["k", "k", ".", "k"], gx + 10, 0, {"k": (250, 250, 250)})  # "!"
    return img


ARTS = [
    Art("the_bolt", anime(the_bolt, len(BOLT), BOLT_HOLDS),
        fps=4, cat="after_dark", focus=(48, 8)),
    Art("rodin_kiss", anime(rodin_kiss, 10),
        fps=4, cat="after_dark", focus=(24, 6)),
    Art("the_waltz", anime(the_waltz, 8), fps=4, cat="after_dark", focus=(46, 7)),
    Art("rocking_caravan", anime(rocking_caravan, 12),
        fps=6, cat="after_dark", focus=(25, 8)),
    Art("folding_screen", anime(folding_screen, 15), fps=4,
        cat="after_dark", focus=(48, 8)),
    Art("do_not_disturb", anime(do_not_disturb, len(BELLBOY), BELLBOY_HOLDS), fps=5, cat="after_dark", focus=(26, 8)),
]
