"""Room 2 - great masters (2/2): public-domain paintings and one sculpture."""

from __future__ import annotations

import math
import random

from ..draw import (anime, Art, big, canvas, disk, ellipse, get, glow, lerp, line, poly, put, rect, scroll,
                    sheet, speckle, sprite, stamp, vgrad, W)


# --------------------------------------------------------------------------- The Kiss (Klimt)
def klimt_kiss():
    frames = []
    for f in range(3):
        img, _ = canvas((95, 72, 20))
        speckle(img, (0, 0, 71, 15), [(125, 95, 25), (80, 60, 15), (150, 115, 35)], 0.45, 21)
        speckle(img, (0, 0, 71, 15), [(240, 210, 90), (255, 230, 130)], 0.04, 30 + f)  # sequins
        poly(img, [(0, 11), (20, 10), (51, 11), (63, 12), (61, 16), (0, 16)], (35, 85, 40))  # flowery meadow
        speckle(img, (0, 11, 61, 15), [(220, 60, 60), (240, 200, 60), (90, 120, 220), (240, 240, 230)], 0.25, 22,
                mask=lambda x, y: get(img, x, y) == (35, 85, 40))
        fig = sheet()  # the subject, drawn apart and placed on a third
        poly(fig, [(27, 15), (29, 4), (33, 0), (40, 0), (45, 5), (47, 15)], (230, 190, 70))  # golden cloak
        poly(fig, [(28, 15), (30, 5), (34, 1), (37, 1), (37, 15)], (215, 175, 55))
        for y in range(2, 15, 2):  # rectangular patterns (him)
            for x in range(30, 37, 3):
                if get(fig, x, y) == (215, 175, 55):
                    put(fig, x, y, (20, 20, 20) if (x + y) % 4 else (235, 235, 225))
                    put(fig, x, y + 1, (20, 20, 20))
        rng = random.Random(5)
        for _ in range(16):  # round coloured patterns (her)
            x, y = rng.randint(38, 45), rng.randint(6, 14)
            if get(fig, x, y) == (230, 190, 70):
                put(fig, x, y, rng.choice([(200, 50, 60), (70, 100, 200), (60, 150, 80), (240, 150, 170)]))
        sprite(fig, [".kkkk", "kkkkk", "kkkks", ".kkss"], 31, 0, {"k": (35, 28, 18), "s": (225, 195, 160)})
        sprite(fig, [".yrs", "yssss", ".sss.", "..ss."], 37, 3, {"y": (240, 200, 60), "r": (210, 60, 60),
                                                             "s": (232, 202, 172)})
        put(fig, 38, 5, (60, 45, 35))
        rect(fig, 41, 13, 44, 14, (232, 202, 172))  # feet on the cliff edge
        stamp(img, fig, 11)
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- La Grande Jatte (Seurat)
def grande_jatte(f: int = 0):
    img, _ = canvas()
    speckle(img, (0, 0, 71, 15), [(90, 140, 50), (120, 160, 60), (70, 120, 45), (150, 170, 70)], 1.0, 41 + f % 3)
    speckle(img, (0, 9, 30, 15), [(30, 70, 40), (45, 85, 50), (25, 55, 45)], 0.9, 42)  # shade
    speckle(img, (40, 1, 71, 6), [(70, 130, 190), (90, 150, 200), (110, 160, 210)], 0.95, 43,
            mask=lambda x, y: y < 2 + (x - 40) / 10 + 4)  # the Seine
    speckle(img, (0, 0, 71, 1), [(170, 190, 150), (150, 175, 130)], 0.9, 44)
    for k, x0 in enumerate((44, 52, 61)):  # sailing boats gliding on the Seine
        x0 += (f + k * 3) % 8
        poly(img, [(x0, 4), (x0 + 1, 1), (x0 + 2, 4)], (240, 240, 230))
    for x in (8, 16, 27, 38):  # trunks
        line(img, x, 0, x, 9, (60, 50, 35))
    speckle(img, (0, 0, 40, 3), [(35, 80, 35), (50, 100, 40)], 0.7, 45)
    sprite(img, [  # couple in profile: lady with a parasol, gentleman in a top hat
        "........ooooo",
        "......ooooooo",
        ".k......k....",
        "kkk....kk....",
        ".s....kkk....",
        "kkk...kkkk...",
        "kkk..kkkkk...",
        "kkk..kkkkkkk.",
        "kkk..kkkkkkkk",
        "kkk..kkkkkkk.",
        "kkk..kkkkk...",
        ".k...kkkkk...",
        ".k...kkkkk...",
    ], 46, 3, {"k": (25, 25, 30), "s": (210, 180, 150), "o": (40, 40, 50)})
    line(img, 53, 5, 53, 9, (60, 60, 60))
    sprite(img, ["..r.", ".rrr", "rrrr", ".ww."], 20, 11, {"r": (200, 60, 50), "w": (230, 230, 220)})  # woman strolling
    sprite(img, ["kk", "kk", "k."], 36, 9, {"k": (40, 40, 45)})
    return img


# --------------------------------------------------------------------------- Mondrian (playing Tetris)
MONDRIAN_DROP = [None, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11]
MONDRIAN_HOLDS = [24] + [1] * (len(MONDRIAN_DROP) - 3) + [2, 10]


def mondrian(f: int = 0):
    """The composition; then the blue square drops back into place like a falling block."""
    drop = MONDRIAN_DROP[f]
    img, _ = canvas((210, 210, 200))
    rect(img, 0, 0, 13, 9, (215, 35, 30))
    rect(img, 50, 0, 71, 3, (240, 205, 30))
    if drop is None or drop >= 11:
        rect(img, 15, 11, 27, 15, (30, 60, 165))
    rect(img, 62, 11, 71, 15, (20, 20, 20))
    rect(img, 29, 0, 48, 2, (130, 130, 130))
    k = (0, 0, 0)
    for x in (14, 28, 49, 61):
        line(img, x, 0, x, 15, k)
    line(img, 0, 10, 71, 10, k)
    line(img, 49, 4, 71, 4, k)
    line(img, 28, 3, 49, 3, k)
    line(img, 0, 13, 14, 13, k)
    if drop is not None and drop < 11:  # the block falls, over the lines
        rect(img, 15, drop, 27, drop + 4, (30, 60, 165))
    if f == len(MONDRIAN_DROP) - 2:  # full line: a small flash
        line(img, 15, 15, 27, 15, (250, 250, 240))
    return img


# --------------------------------------------------------------------------- Wanderer above the Sea of Fog
WANDERER_H = 30


def wanderer_canvas(v: int):
    """A vertical painting: we start on the rock with the wanderer and rise towards what he is looking at."""
    img = big(W, WANDERER_H)
    vgrad(img, (130, 148, 175), (205, 208, 205), 0, 15)
    vgrad(img, (205, 208, 205), (150, 150, 150), 16, WANDERER_H - 1)
    for cx, h, w in ((10, 9, 12), (60, 8, 14), (48, 11, 8), (22, 11, 7), (38, 13, 10)):  # peaks
        poly(img, [(cx - w, 18), (cx, h), (cx + w, 18)], (115, 122, 138))
        put(img, cx, h, (200, 205, 215))
    for y in range(13, 26):  # the sea of fog rolls slowly, denser lower down
        for x in range(W):
            n = math.sin(x / 4 + y + v * 0.7) + math.sin(x / 7 - y / 2 - v * 0.4)
            if n > 0.6 - (y - 13) * 0.2:
                put(img, x, y, lerp((175, 180, 190), (232, 233, 235), (n + 1) / 3))
    rect(img, 0, 27, 71, WANDERER_H - 1, (50, 50, 46))
    poly(img, [(18, 30), (23, 25), (27, 24), (31, 23), (35, 23), (40, 25), (46, 26), (52, 30)], (35, 35, 30))
    poly(img, [(8, 30), (14, 25), (19, 26), (24, 30)], (45, 45, 40))
    poly(img, [(50, 30), (56, 25), (60, 26), (66, 30)], (45, 45, 40))
    sprite(img, [
        "..o..",
        ".oho.",
        "..h..",
        ".kkk.",
        "kkkkk",
        "kkkkk",
        ".kkkc",
        ".kkkc",
        ".k.kc",
        ".k.k.",
    ], 30, 13, {"o": (170, 120, 70), "h": (190, 140, 90), "k": (25, 35, 30), "c": (70, 55, 35)})
    if v == 1:  # his hair in the wind
        put(img, 29, 14, (170, 120, 70))
    for k in range(3):  # three birds high above
        put(img, 50 + k * 6 + v, 2 + (k + v) % 2, (80, 88, 100))
    return img


def wanderer():
    return scroll(wanderer_canvas, axis="y", pause=20, variants=3, every=4, start="end")


# --------------------------------------------------------------------------- The Gleaners (Millet)
def gleaners(f: int = 0):
    img, _ = canvas()
    vgrad(img, (190, 190, 165), (170, 165, 130), 0, 4)
    vgrad(img, (185, 160, 90), (150, 120, 60), 5, 15)
    speckle(img, (0, 5, 71, 15), [(200, 175, 100), (140, 110, 55), (170, 140, 75)], 0.3, 51)
    for x0 in (8, 14, 21):  # haystacks and a cart in the distance
        ellipse(img, x0, 4.5, 2.2, 1.5, (210, 180, 90))
    rect(img, 27, 4, 30, 5, (120, 95, 60))
    women = [
        (19, ["..rr..", ".rrss.", "rrbbb.", ".bbbbb", "..bbbbb", "..bbbb.", "..bb.b.", ".bb..b."],
         {"r": (190, 50, 40), "s": (205, 160, 120), "b": (60, 70, 110)}),
        (32, ["..yy...", ".yyss..", "yybbbb.", ".bbbbbb", "..bbbbb", "..bbbb.", "..b..b.", ".bb..bb"],
         {"y": (210, 170, 70), "s": (205, 160, 120), "b": (95, 70, 50)}),
        (46, ["..bb.", ".bbss", "..ccc", ".cccc", ".cccc", "cccc.", "c..c.", "c..c."],
         {"b": (60, 80, 130), "s": (205, 160, 120), "c": (110, 85, 60)}),
    ]
    for i, (x0, rows, pal) in enumerate(women):
        up = 1 if (i == 2 and f % 6 >= 3) else 0  # the third one straightens up for a moment
        sprite(img, [r.ljust(8, ".") for r in rows], x0, 7 - up, pal)
    for i, x in enumerate((22, 36, 48)):  # hands skimming the stubble
        if not (i == 2 and f % 6 >= 3):
            put(img, x + (f % 2 if i == 0 else 0), 14, (205, 160, 120))
    for k in range(4):  # a flight of starlings
        x = (8 + k * 5 + f * 3) % 72
        put(img, x, 1 + (k + f) % 2, (90, 85, 75))
    return img


# --------------------------------------------------------------------------- The Tower of Babel (Bruegel)
def tower_babel(f: int = 0):
    img, _ = canvas()
    vgrad(img, (120, 155, 195), (175, 190, 200), 0, 11)
    ellipse(img, 44 + f - 3, 1, 7, 1.4, (215, 220, 225))
    ellipse(img, (60 + f * 2) % 80 - 4, 3, 4, 0.9, (200, 210, 220))
    vgrad(img, (60, 95, 130), (40, 70, 100), 12, 15, 0, 28)  # harbour
    for x in (5, 11, 19):
        line(img, x, 9, x, 12, (80, 60, 40))
    rect(img, 29, 12, 71, 15, (115, 100, 78))
    speckle(img, (60, 11, 71, 15), [(170, 120, 90), (200, 190, 170), (90, 75, 60)], 0.5, 61)
    tiers = [(15, 30, 58), (12, 32, 56), (9, 34, 54), (6, 36, 52), (4, 38, 50), (2, 40, 48), (1, 42, 46)]
    for y0, x0, x1 in tiers:
        for y in range(y0, y0 + 3):
            for x in range(x0 + (y - y0) // 2, x1 - (y - y0) // 2 + 1):
                t = (x - x0) / max(1, x1 - x0)
                put(img, x, min(y, 15), lerp((205, 170, 125), (130, 90, 60), t))
        for x in range(x0 + 1, x1, 2):  # arcades
            put(img, x, y0 + 1, (80, 55, 40))
    for x in range(42, 46):
        put(img, x, 0, (150, 115, 85))
    rng = random.Random(f)
    for y0, x0, x1 in tiers[1:]:  # workers going up and down
        for _ in range(2):
            put(img, rng.randint(x0 + 2, x1 - 2), min(15, y0 + 2), (60, 45, 40))
    line(img, 45, 0, 47 + f % 2, 0, (90, 70, 50))  # crane at the top
    return img


# --------------------------------------------------------------------------- Poppy Field (Monet)
def poppy_field(f: int = 0):
    img, _ = canvas()
    vgrad(img, (110, 150, 205), (160, 185, 215), 0, 5)
    for cx, cy in ((12, 1), (30, 2), (55, 1)):
        ellipse(img, cx + f, cy, 5, 1.2, (225, 230, 235))
    for x in range(W):  # row of trees
        top = 5 + int(1.2 * math.sin(x / 3) + math.sin(x / 1.7))
        for y in range(top, 8):
            put(img, x, y, (40, 85, 45) if (x + y) % 3 else (60, 105, 55))
    vgrad(img, (110, 145, 70), (85, 125, 55), 8, 15)
    speckle(img, (0, 7, 40, 15), [(225, 45, 35), (200, 30, 30), (240, 70, 50)], 0.45, 71 + f % 3,
            mask=lambda x, y: y > 7 + x / 6)
    speckle(img, (40, 9, 71, 15), [(225, 45, 35)], 0.08, 72)
    sprite(img, ["..uuu", ".uuuuu", "...k.", "..kk.", "..kk.", ".kkk.", ".kkk."], 50, 8,
           {"u": (60, 110, 130), "k": (30, 35, 45)})
    sprite(img, ["s", "k", "w"], 47, 12, {"s": (220, 190, 160), "k": (40, 40, 50), "w": (230, 230, 220)})
    sprite(img, [".u.", "uuu", ".k.", ".k."], 18, 6, {"u": (60, 110, 130), "k": (30, 35, 45)})
    put(img, 16, 8, (40, 40, 50))
    return img


# --------------------------------------------------------------------------- Bedroom in Arles
def bedroom_arles(f: int = 0):
    img, _ = canvas()
    rect(img, 0, 0, 71, 9, (95, 110, 175))
    for y in range(10, 16):
        for x in range(W):
            put(img, x, y, (140, 145, 95) if (x + (y - 10) * (x - 36) // 12) % 6 else (110, 115, 75))
    rect(img, 2, 1, 8, 10, (70, 85, 150))  # door
    put(img, 7, 6, (40, 40, 60))
    rect(img, 33, 1, 41, 7, (90, 160, 90))  # window
    line(img, 37, 1, 37, 7, (60, 110, 60))
    line(img, 33, 4, 41, 4, (60, 110, 60))
    rect(img, 52, 2, 56, 5, (190, 150, 60))  # pictures
    rect(img, 53, 3, 55, 4, (120, 160, 120))
    rect(img, 60, 1, 64, 4, (190, 150, 60))
    rect(img, 61, 2, 63, 3, (200, 170, 140))
    rect(img, 22, 8, 29, 9, (160, 120, 60))  # table and jug
    line(img, 23, 10, 23, 13, (140, 100, 50))
    line(img, 28, 10, 28, 13, (140, 100, 50))
    rect(img, 25, 6, 26, 7, (90, 140, 200))
    for x0 in (11, 42):  # rush-seated chairs
        rect(img, x0, 7, x0, 13, (200, 160, 50))
        rect(img, x0 + 3, 7, x0 + 3, 13, (200, 160, 50))
        rect(img, x0, 10, x0 + 3, 10, (215, 185, 80))
    rect(img, 48, 3, 49, 14, (215, 165, 50))  # bed
    rect(img, 50, 9, 68, 11, (200, 50, 40))
    rect(img, 50, 7, 54, 8, (230, 230, 210))
    rect(img, 69, 6, 70, 14, (215, 165, 50))
    rect(img, 50, 12, 68, 12, (215, 165, 50))
    for y in range(10, 16):  # patch of sunlight sliding across the floor
        for x in range(26 + f * 2 + (y - 10), 31 + f * 2 + (y - 10)):
            put(img, x, y, lerp(get(img, x, y), (240, 225, 140), 0.45))
    a = f / 8 * 2 * math.pi  # Vincent's fly
    put(img, 20 + 6 * math.cos(a), 4 + 2 * math.sin(2 * a), (25, 25, 30))
    return img


# --------------------------------------------------------------------------- The Angelus (Millet)
def angelus(f: int = 0):
    img, _ = canvas()
    vgrad(img, (205, 155, 85), (125, 105, 75), 0, 8)
    glow(img, 20, 8, 18, (230, 180, 100), 0.5, 0.4)
    vgrad(img, (85, 65, 40), (60, 45, 28), 9, 15)
    speckle(img, (0, 9, 71, 15), [(100, 78, 48), (70, 52, 32)], 0.35, 81)
    line(img, 0, 9, 71, 9, (110, 95, 70))
    line(img, 50, 4, 50, 8, (70, 60, 50))  # steeple in the distance
    rect(img, 49, 7, 51, 8, (70, 60, 50))
    put(img, 50, 3, (70, 60, 50))
    if f % 4 < 2:  # dong... dong...
        r = 2 + f % 4 * 2
        for dy in (-1, 0, 1):
            put(img, 50 + r, 4 + dy, (200, 160, 110))
            put(img, 50 - r, 4 + dy, (200, 160, 110))
    sprite(img, [  # the man, hat in hand
        ".kk.",
        ".ss.",
        "bbbb",
        "bbbbh",
        "bbbbh",
        "bbbb",
        "pppp",
        "pppp",
        "p..p",
        "p..p",
        "k..k",
    ], 24, 4, {"k": (40, 32, 22), "s": (170, 120, 80), "b": (70, 60, 45), "h": (50, 40, 28), "p": (90, 75, 55)})
    sprite(img, [  # the woman, head bowed
        "..ww",
        ".wsw",
        "rrr.",
        "rrrr",
        "rrrr",
        "aaar",
        "aaaa",
        "dddd",
        "dddd",
        "dddd",
        "d..d",
    ], 33, 4, {"w": (190, 170, 140), "s": (170, 120, 80), "r": (130, 50, 40), "a": (160, 140, 110),
               "d": (60, 55, 60)})
    ellipse(img, 30, 13.5, 1.5, 1, (150, 120, 70))  # basket
    line(img, 20, 6, 21, 14, (90, 70, 45))  # pitchfork
    sprite(img, ["ccccc", "c...c", "c...c"], 41, 12, {"c": (110, 90, 60)})  # wheelbarrow
    for k in range(3):  # birds heading home
        x = (5 + k * 7 + f * 2) % 60
        put(img, x, 2 + k % 2, (60, 45, 35))
        put(img, x + 1, 1 + k % 2 + f % 2, (60, 45, 35))
    return img


# --------------------------------------------------------------------------- Paris Street, Rainy Day (Caillebotte)
def paris_rainy_day(f: int = 0):
    img, _ = canvas()
    vgrad(img, (150, 150, 150), (165, 160, 150), 0, 2)
    rect(img, 0, 2, 71, 9, (165, 155, 135))
    for x0, x1 in ((0, 14), (28, 44), (58, 71)):  # Haussmann facades
        rect(img, x0, 1, x1, 9, (175, 165, 140))
        for y in (3, 5, 7):
            for x in range(x0 + 1, x1, 2):
                put(img, x, y, (90, 90, 100))
        line(img, x0, 1, x1, 1, (110, 115, 130))
    vgrad(img, (120, 115, 108), (90, 88, 85), 10, 15)
    for y in range(10, 16):  # wet cobbles
        for x in range((y % 2) * 2, 72, 4):
            put(img, x, y, (140, 138, 135))
    line(img, 36, 1, 36, 15, (40, 60, 50))  # lamp post
    rect(img, 35, 1, 37, 2, (60, 80, 70))
    for x0 in (10, 18, 24):  # umbrellas in the distance
        rect(img, x0, 8, x0 + 2, 8, (35, 35, 40))
        put(img, x0 + 1, 9, (35, 35, 40))
    sprite(img, [  # the couple under the umbrella
        "....uuuuuuu....",
        "..uuuuuuuuuuu..",
        ".uuuuuuuuuuuuu.",
        "u......|......u",
        "...kk..|..hh...",
        "...ss.....ss...",
        "..kkkk...gggg..",
        "..kkkk...gggg..",
        "..kkkk..ggggg..",
        "..kkkk..gggggg.",
        "..k..k..gggggg.",
        "..k..k..g...g..",
    ], 44, 3, {"u": (40, 40, 45), "|": (90, 90, 90), "k": (30, 30, 35), "s": (215, 185, 155),
               "h": (35, 30, 30), "g": (45, 40, 45)})
    rng = random.Random(3)
    for _ in range(26):  # fine slanting rain
        x0, y0 = rng.randrange(80), rng.randrange(16)
        y = (y0 + f * 4) % 18 - 1
        x = (x0 - (f * 4) // 3) % 80 - 4
        if get(img, x, y) != (40, 40, 45):
            put(img, x, y, (185, 190, 200))
            put(img, x - 1, y - 1, (140, 145, 155))
    for k, x in enumerate((6, 22, 34)):  # rings in the puddles
        if (f + k) % 4 == 0:
            put(img, x - 1, 14, (175, 175, 180))
            put(img, x + 1, 14, (175, 175, 180))
    return img


# --------------------------------------------------------------------------- The Thinker (Rodin)
THINKER_IDEAS = ["", ".", "o", "oO", "oO?", "oO?", "oO!", "oO!", ""]
THINKER_HOLDS = [8, 3, 3, 3, 6, 4, 2, 8, 4]


def thinker(f: int = 0):
    img, _ = canvas()
    vgrad(img, (105, 120, 145), (170, 172, 170), 0, 13)
    rect(img, 0, 13, 71, 15, (30, 60, 30))
    speckle(img, (0, 12, 71, 15), [(40, 80, 40), (25, 55, 25)], 0.5, 91)
    for x0 in (4, 48, 58, 67):  # clipped yews in the garden
        ellipse(img, x0, 10, 2.5, 4, (25, 60, 30))
    fig = sheet()  # the subject, drawn apart and placed on a third
    rect(fig, 27, 13, 46, 15, (125, 122, 115))  # plinth
    rect(fig, 27, 13, 46, 13, (160, 158, 150))
    sprite(fig, [  # in profile, leaning forward, chin on hand
        ".......hhh...",
        "......hhhhh..",
        ".....HHhhhh..",
        "...HHbbbbhaa.",
        "..Hbbbbbbb.a.",
        "..Hbbbbbbb.a.",
        "..bbbbbbbb.a.",
        "..bbbbbbbbbaa",
        "..bbbbbbbbbbb",
        "..rrrrrbbbbbb",
        "..rrrrr...bb.",
        "..rrrrr...bb.",
        "..rrrrr..bbb.",
    ], 30, 0, {"h": (65, 78, 55), "H": (140, 155, 110), "a": (95, 110, 80), "b": (55, 66, 48),
               "r": (100, 98, 92)})
    idee = THINKER_IDEAS[f]  # the thought rises in bubbles
    white = (235, 235, 230)
    if len(idee) >= 1:
        put(fig, 44, 3, white)
    if len(idee) >= 2:
        disk(fig, 47, 1.5, 1, white)
    if len(idee) >= 3:
        rect(fig, 50, 0, 56, 6, white)
        put(fig, 50, 0, (130, 140, 160))
        put(fig, 56, 0, (130, 140, 160))
        ink = (40, 40, 60) if idee[-1] == "?" else (200, 40, 40)
        if idee[-1] == "?":
            sprite(fig, [".kk.", "k..k", "..k.", ".k..", "....", ".k.."], 51, 0, {"k": ink})
        else:
            sprite(fig, [".k.", ".k.", ".k.", ".k.", "...", ".k."], 52, 0, {"k": ink})
            put(fig, 55, 1, (240, 200, 60))  # eureka: a light bulb comes on
            put(fig, 55, 2, (240, 200, 60))
    stamp(img, fig, -9)
    return img


# --------------------------------------------------------------------------- The Milkmaid (Vermeer)
def milkmaid(f: int = 0):
    img, _ = canvas()
    rect(img, 0, 0, 71, 15, (165, 158, 130))
    speckle(img, (0, 0, 71, 15), [(175, 168, 140), (150, 145, 120)], 0.2, 101)
    rect(img, 4, 1, 15, 9, (215, 220, 210))  # window
    for x in (7, 10, 13):
        line(img, x, 1, x, 9, (130, 140, 135))
    for y in (4, 7):
        line(img, 4, y, 15, y, (130, 140, 135))
    glow(img, 10, 5, 16, (230, 225, 200), 0.35)
    put(img, 20, 3, (60, 55, 50))  # nail and basket
    ellipse(img, 21, 5, 2, 1.5, (120, 95, 60))
    rect(img, 0, 15, 71, 15, (120, 110, 90))
    fig = sheet()  # the subject, drawn apart and placed on a third
    sprite(fig, [
        "..www...",
        ".wwwww..",
        ".wsssw..",
        "..sss...",
        ".yyyyyss",
        "yyyyyyys",
        "yybbbyy.",
        ".bbbbb..",
        ".bbbbbr.",
        "rbbbbbr.",
        "rbbbbbrr",
        "rrrrrrrr",
    ], 26, 2, {"w": (235, 235, 225), "s": (225, 190, 150), "y": (225, 185, 60), "b": (40, 70, 155),
               "r": (155, 45, 35)})
    rect(fig, 34, 7, 36, 8, (150, 90, 60))  # jug and the thread of milk
    for y in range(8, 11):
        put(fig, 37, y, (245, 245, 240) if (y + f) % 3 else (205, 205, 200))
    rect(fig, 36, 10, 39, 11, (120, 80, 55))
    rect(fig, 35, 11, 58, 15, (60, 90, 60))  # table
    for x0 in (42, 47, 52):
        ellipse(fig, x0, 10.5, 2, 1, (170, 120, 60))
    if f % 4 == 3:  # a drop jumps
        put(fig, 38, 9, (245, 245, 240))
    stamp(img, fig, 14)
    return img


ARTS = [
    Art("klimt_kiss", klimt_kiss, fps=2, focus=(48, 6)),
    Art("grande_jatte", anime(grande_jatte, 8), fps=3, focus=(52, 8)),
    Art("mondrian", anime(mondrian, len(MONDRIAN_DROP), MONDRIAN_HOLDS), fps=8, allover=True),
    Art("wanderer", wanderer, fps=6, pan=True),
    Art("gleaners", anime(gleaners, 12), fps=3, focus=(48, 9)),
    Art("tower_babel", anime(tower_babel, 8),
        fps=3, focus=(44, 7)),
    Art("poppy_field", anime(poppy_field, 6), fps=2, focus=(52, 10)),
    Art("bedroom_arles", anime(bedroom_arles, 8), fps=3, focus=(50, 9)),
    Art("angelus", anime(angelus, 8), fps=3, focus=(28, 8)),
    Art("paris_rainy_day", anime(paris_rainy_day, 6), fps=6, focus=(51, 8)),
    Art("thinker", anime(thinker, len(THINKER_IDEAS), THINKER_HOLDS), fps=4, cat="sculpture", focus=(27, 6)),
    Art("milkmaid", anime(milkmaid, 6), fps=5, focus=(46, 7)),
]
