"""Room 3 - legends (public domain), all animated.

Frescoes, canvases, an embroidery, a cave, a drawing, two sculptures, a poster,
two films and a series of photographs, redrawn in 72x16 for this project.
"""

from __future__ import annotations

import math
import random

from PIL import Image

from ..draw import (anime, Art, big, canvas, needs_photo, disk, ellipse, get, glow, H, lerp, line, poly, put, rect,
                    scroll, sheet, speckle, sprite, stamp, stars, vgrad, W)


def _film(img: Image.Image, f: int, sepia: bool = True) -> Image.Image:
    """Period film stock: black and white (or sepia), grain, scratches, flicker."""
    rng = random.Random(1000 + f)
    flick = 0.9 + 0.12 * rng.random()
    out = Image.new("RGB", img.size)
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = img.getpixel((x, y))
            v = (0.3 * r + 0.59 * g + 0.11 * b) * flick + rng.uniform(-9, 9)
            v = max(0.0, min(255.0, v))
            out.putpixel((x, y), (int(v), int(v * 0.86), int(v * 0.66)) if sepia else (int(v),) * 3)
    if rng.random() < 0.7:  # vertical scratch
        x = rng.randrange(img.width)
        for y in range(img.height):
            if rng.random() < 0.8:
                c = out.getpixel((x, y))
                out.putpixel((x, y), tuple(min(255, v + 45) for v in c))
    return out


# --------------------------------------------------------------------------- The Creation of Adam
ADAM_GAP = [12, 12, 11, 9, 7, 5, 4, 3, 2, 1, 1, 1, 1, 1]
ADAM_HOLDS = [8, 2, 2, 2, 2, 2, 2, 3, 4, 3, 1, 1, 1, 8]


def creation_adam(f: int = 0):
    """The two index fingers draw closer... and the spark flies."""
    gap = ADAM_GAP[f]
    img, _ = canvas()
    vgrad(img, (150, 165, 175), (195, 192, 175))
    fig = sheet()  # the subject, drawn apart and placed on a third
    poly(fig, [(0, 16), (0, 9), (8, 8), (18, 10), (27, 13), (32, 16)], (95, 108, 68))
    speckle(fig, (0, 8, 31, 15), [(85, 96, 60), (112, 122, 82)], 0.3, 3,
            mask=lambda x, y: get(fig, x, y) == (95, 108, 68))
    skin, shade, hair = (228, 168, 118), (170, 118, 82), (95, 70, 45)
    disk(fig, 5, 6, 1.6, skin)  # Adam, lying on the hillside
    put(fig, 4, 5, hair)
    put(fig, 5, 4, hair)
    put(fig, 6, 6, shade)
    ellipse(fig, 11, 9.5, 5.5, 1.6, skin)
    line(fig, 9, 10, 15, 10, shade)
    line(fig, 15, 10, 21, 8, skin)  # raised knee
    line(fig, 21, 8, 23, 12, skin)
    line(fig, 15, 11, 26, 13, skin)  # outstretched leg
    line(fig, 8, 7, 27, 8, skin)  # arm extended, hand limp
    line(fig, 9, 8, 26, 9, shade)
    put(fig, 28, 9, skin)
    put(fig, 29, 9, skin)
    # God in his pink cloak, carried by angels
    ellipse(fig, 59, 8, 12.5, 6.8, (140, 62, 62))
    ellipse(fig, 59, 8, 11, 5.5, (188, 98, 92))
    poly(fig, [(50, 5), (66, 9), (66, 11), (51, 7)], (232, 226, 222))  # tunic
    disk(fig, 49, 4, 1.6, (240, 240, 236))  # white hair and beard
    put(fig, 48, 4, skin)
    for x, y in ((57, 3), (61, 4), (55, 10), (62, 11), (66, 6), (59, 12)):  # cherubs
        put(fig, x, y, skin)
        put(fig, x + 1, y, shade)
    tip = 29 + gap + 1
    line(fig, tip, 7, 48, 6, skin)  # God's arm reaches towards Adam
    line(fig, tip + 2, 8, 46, 7, (205, 150, 108))
    put(fig, tip, 7, (250, 205, 160))
    if gap == 1 and f in (10, 12):
        glow(fig, 30, 8, 5, (255, 240, 170), 0.9)
        put(fig, 30, 8, (255, 255, 230))
        for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0)):
            put(fig, 30 + dx, 8 + dy, (255, 235, 140))
    elif gap == 1 and f == 11:
        put(fig, 30, 8, (255, 230, 120))
    stamp(img, fig, -3)
    return img


# --------------------------------------------------------------------------- The Last Supper
def last_supper(f: int = 0):
    img, _ = canvas((55, 45, 35))
    vgrad(img, (100, 88, 70), (70, 60, 46), 0, 9)
    for x0, x1 in ((0, 12), (60, 71)):  # side walls in perspective, tapestries
        for x in range(x0, x1 + 1):
            for y in range(0, 10):
                if (x - x0) % 4 == 0:
                    put(img, x, y, (45, 40, 32))
    rect(img, 30, 1, 42, 7, (185, 198, 205))  # back windows
    rect(img, 22, 2, 27, 6, (160, 175, 185))
    rect(img, 45, 2, 50, 6, (160, 175, 185))
    line(img, 30, 1, 42, 1, (120, 100, 70))
    rect(img, 1, 10, 70, 12, (226, 220, 205))  # tablecloth
    rect(img, 1, 13, 70, 13, (180, 172, 155))
    rect(img, 1, 14, 70, 15, (40, 32, 26))
    for x in range(4, 70, 6):
        put(img, x, 10, (200, 190, 170))  # bread, cups
    # Christ in the centre, arms open on the table
    poly(img, [(32, 10), (36, 5), (40, 10)], (175, 40, 35))
    poly(img, [(36, 10), (39, 6), (41, 10)], (45, 70, 140))
    disk(img, 36, 4, 1.3, (205, 160, 120))
    put(img, 35, 3, (110, 75, 45))
    put(img, 37, 3, (110, 75, 45))
    groups = [(4, 8, 12), (17, 21, 25), (46, 50, 54), (59, 63, 67)]
    robes = [(60, 90, 140), (150, 60, 50), (90, 120, 70), (190, 150, 70), (110, 80, 120), (70, 110, 120)]
    for g, xs in enumerate(groups):
        agite = (f + g) % 4 < 2  # each group stirs in turn: "Is it I, Lord?"
        for i, x in enumerate(xs):
            lean = (1 if g < 2 else -1) * (1 if agite and i == 1 else 0)
            col = robes[(g * 3 + i) % len(robes)]
            rect(img, x - 1, 7, x + 1, 9, col)
            disk(img, x + lean, 5.5, 1, (200, 155, 115))
            if agite:
                put(img, x - 2 + 4 * (i % 2), 5 + (f % 2), (200, 155, 115))  # raised hands
    put(img, 26, 8, (60, 45, 30))  # Judas's purse
    return img


# --------------------------------------------------------------------------- The Hunters in the Snow
def hunters_snow(f: int = 0):
    img, _ = canvas()
    vgrad(img, (135, 160, 152), (180, 192, 182), 0, 8)
    poly(img, [(34, 9), (42, 4), (47, 6), (53, 1), (58, 4), (63, 2), (69, 5), (72, 4), (72, 9)], (198, 206, 208))
    for x, y in ((42, 4), (53, 1), (63, 2)):  # grey rock of the peaks
        put(img, x, y + 1, (110, 120, 122))
        put(img, x + 1, y + 2, (110, 120, 122))
    rect(img, 20, 9, 71, 15, (140, 165, 158))  # valley
    for cx, cy, rx in ((42, 12, 10), (63, 14, 9), (55, 10, 6)):  # frozen ponds
        ellipse(img, cx, cy, rx, 1.6, (176, 200, 198))
    for x, h in ((30, 2), (36, 3), (49, 2), (60, 2), (68, 3)):  # the village: snowy roofs
        rect(img, x, 10 - h, x + 2, 10, (110, 75, 55))
        line(img, x, 9 - h, x + 2, 9 - h, (236, 238, 240))
    rect(img, 58, 7, 59, 10, (110, 75, 55))  # the steeple
    put(img, 58, 6, (236, 238, 240))
    poly(img, [(0, 16), (0, 6), (10, 7), (24, 11), (36, 16)], (234, 236, 238))  # the snowy hill
    trunk, twig = (50, 38, 32), (95, 80, 70)
    for x0, top in ((4, 0), (11, 1), (18, 2), (25, 5)):  # tall bare trees along the slope
        base = 7 + x0 // 4
        line(img, x0, top, x0, base, trunk)
        for k, y in enumerate(range(top + 1, base - 2, 2)):
            d = 1 if k % 2 else -1
            put(img, x0 + d, y, twig)
            put(img, x0 + 2 * d, y - 1, twig)
    put(img, 12, 2, (25, 20, 20))  # a perched crow
    for k, x in enumerate((7, 13, 19)):  # the hunters come home empty-handed, with their dogs
        y = 8 + (x - 4) // 3
        rect(img, x, y, x, y + 2, (35, 28, 25))
        put(img, x, y - 1, (120, 80, 60))
        put(img, x + 1, y - 1, (60, 45, 35))  # spear on the shoulder
        put(img, x + 2, y - 2, (60, 45, 35))
        put(img, x + 2 + (k + f) % 2, y + 2, (70, 55, 48))  # dog
    for k, (x0, y, sp) in enumerate(((32, 12, 2), (44, 13, 3), (56, 14, 2), (50, 11, 1), (64, 14, 2))):
        x = 32 + (x0 - 32 + f * sp) % 38  # skaters on the ice
        put(img, x, y, (40, 35, 40))
        put(img, x, y - 1, (150, 60, 50) if k % 2 else (40, 50, 80))
    bx = 70 - f * 4  # the bird gliding over the valley
    put(img, bx, 4, (30, 30, 35))
    put(img, bx - 1, 3 + f % 2, (30, 30, 35))
    put(img, bx + 1, 3 + f % 2, (30, 30, 35))
    rng = random.Random(7)
    for _ in range(10):  # snowflakes
        x0, y0 = rng.randrange(72), rng.randrange(16)
        put(img, (x0 + f // 2) % 72, (y0 + f) % 16, (250, 251, 253))
    return img


# --------------------------------------------------------------------------- The Night Watch
WATCH_W = 100


def night_watch_canvas(v: int):
    img = big(WATCH_W, H)
    vgrad(img, (48, 38, 24), (22, 16, 10))
    glow(img, 52, 8, 34, (130, 95, 45), 0.55 + 0.1 * v, 0.6)
    poly(img, [(40, 16), (40, 4), (50, 0), (60, 4), (60, 16)], (60, 48, 30))  # arch in the background
    for x0 in range(4, WATCH_W, 7):  # pikes and halberds
        line(img, x0, 15, x0 + 6, 0, (75, 60, 40))
    rect(img, 72, 0, 77, 4, (70, 80, 110))  # flag
    line(img, 72, 0, 72, 9, (60, 45, 30))
    rng = random.Random(5)
    for x in range(2, WATCH_W - 2, 4):  # the company: hats, faces, ruffs
        if 33 <= x <= 58:
            continue
        y = rng.randint(3, 6)
        rect(img, x - 1, y - 1, x + 1, y - 1, (25, 20, 15))
        put(img, x, y, lerp((150, 115, 80), (215, 170, 120), rng.random()))
        rect(img, x - 1, y + 1, x + 1, 15, rng.choice([(35, 28, 20), (55, 40, 25), (45, 35, 30)]))
    # the little girl in gold, glowing
    disk(img, 36, 8, 1.4, (240, 215, 140))
    rect(img, 35, 9, 37, 13, (230, 200, 110))
    put(img, 38, 11, (250, 245, 230))  # the chicken at her belt
    # the captain in black, red sash
    rect(img, 45, 3, 48, 3, (15, 12, 10))
    disk(img, 46.5, 5, 1.3, (215, 170, 125))
    rect(img, 45, 6, 48, 15, (20, 16, 12))
    rect(img, 45, 6, 48, 6, (235, 230, 215))
    line(img, 45, 8, 48, 11, (190, 40, 30))
    line(img, 49, 8, 51, 9, (215, 170, 125))  # his outstretched hand
    # the lieutenant in yellow
    rect(img, 53, 4, 56, 4, (30, 25, 15))
    disk(img, 54.5, 5.6, 1.2, (215, 170, 125))
    rect(img, 53, 7, 56, 15, (230, 200, 120))
    line(img, 57, 9, 63, 6, (90, 75, 50))  # his partisan
    put(img, 55, 8, (250, 235, 180))
    put(img, 88, 7 + v, (150, 130, 90))  # the drummer drums
    put(img, 89, 7 + (1 - v), (150, 130, 90))
    return img


def night_watch():
    return scroll(night_watch_canvas, axis="x", pause=16, variants=2, every=2)


# --------------------------------------------------------------------------- The Garden of Earthly Delights (triptych)
PANEL = 44


def garden_canvas(v: int):
    img = big(PANEL * 3, H)
    # left panel: Eden
    vgrad(img, (150, 185, 200), (110, 160, 95), 0, 15, 0, PANEL - 1)
    speckle(img, (0, 6, PANEL - 1, 15), [(80, 140, 70), (120, 170, 90), (60, 120, 60)], 0.6, 1)
    ellipse(img, 22, 12, 9, 1.5, (90, 140, 180))
    poly(img, [(20, 11), (22, 1), (24, 11)], (235, 160, 180))
    for x, y in ((8, 9), (14, 13), (32, 10), (36, 13), (28, 8)):
        put(img, x, y, (245, 245, 240))  # unicorn, giraffe, white animals
    # centre panel: the garden
    o = PANEL
    vgrad(img, (175, 200, 210), (140, 175, 120), 0, 15, o, o + PANEL - 1)
    for cx in (o + 8, o + 22, o + 36):  # fountains and spheres in the background
        poly(img, [(cx - 2, 6), (cx, 0), (cx + 2, 6)], (235, 165, 190) if cx != o + 22 else (110, 150, 210))
        disk(img, cx, 6, 1.6, (120, 160, 215))
    ellipse(img, o + 22, 8, 12, 1.4, (100, 150, 190))
    speckle(img, (o, 9, o + PANEL - 1, 15), [(110, 160, 90), (90, 145, 75)], 0.8, 2)
    speckle(img, (o, 8, o + PANEL - 1, 15), [(238, 210, 190), (225, 195, 175)], 0.28, 3 + v)  # the crowd
    for cx, cy in ((o + 6, 12), (o + 18, 13), (o + 31, 12), (o + 40, 14)):  # giant strawberries
        disk(img, cx, cy, 1.6, (215, 40, 45))
        put(img, cx, cy - 2, (60, 140, 50))
        put(img, cx - 1, cy, (250, 210, 120))
    for k in range(6):  # giant birds
        put(img, o + 4 + k * 7, 9 + k % 3, [(240, 160, 40), (60, 120, 200), (230, 230, 230)][k % 3])
    # right panel: hell
    o = 2 * PANEL
    rect(img, o, 0, o + PANEL - 1, 15, (18, 14, 16))
    for cx in (o + 6, o + 20, o + 34):  # cities on fire
        glow(img, cx, 2, 9, (220, 90, 30), 0.85 if (cx + v) % 2 else 0.6, 0.5)
        for k in range(3):
            put(img, cx - 2 + k * 2, 3, (30, 22, 20))
    rect(img, o, 11, o + PANEL - 1, 15, (45, 55, 75))  # frozen lake
    ellipse(img, o + 22, 8, 3.5, 2.3, (225, 222, 210))  # the tree-man
    line(img, o + 20, 10, o + 19, 14, (190, 180, 165))
    line(img, o + 24, 10, o + 25, 14, (190, 180, 165))
    put(img, o + 23, 6, (200, 120, 120))
    speckle(img, (o, 9, o + PANEL - 1, 15), [(220, 190, 170)], 0.12, 4)
    for x in (PANEL - 1, 2 * PANEL - 1):  # frames of the triptych
        line(img, x, 0, x, 15, (70, 50, 25))
    return img


def earthly_delights():
    return scroll(garden_canvas, axis="x", step=2, pause=14, variants=2, every=3)


# --------------------------------------------------------------------------- Wheatfield with Crows
def wheatfield_crows(f: int = 0):
    img, _ = canvas()
    for y in range(0, 8):  # troubled sky
        for x in range(W):
            n = math.sin(x / 5 + y * 0.9 + f * 0.4) + math.sin(x / 2.3 - y)
            put(img, x, y, (25, 40, 110) if n > 0.6 else (45, 75, 160) if n > -0.4 else (20, 30, 80))
    for cx in (20, 55):
        ellipse(img, cx + f % 2, 2, 4, 0.8, (120, 150, 200))
    for y in range(7, 16):  # the wheat, in thick rippling strokes
        for x in range(W):
            n = math.sin(x / 1.7 + y * 2 + f * 0.8)
            put(img, x, y, (235, 195, 55) if n > 0.3 else (205, 150, 30) if n > -0.5 else (175, 120, 25))
    for y in range(8, 16):  # the three paths
        w = (y - 7) * 0.9
        for x in range(int(36 - w), int(36 + w) + 1):
            put(img, x, y, (170, 70, 40) if abs(x - 36) < w - 1 else (60, 140, 60))
        put(img, 4 + (y - 8) * 2, y, (60, 140, 60))
        put(img, 68 - (y - 8) * 2, y, (60, 140, 60))
    crows = [(10, 8), (19, 6), (27, 9), (41, 5), (49, 8), (58, 10), (63, 6), (33, 3)]
    for k, (x0, y0) in enumerate(crows):  # the crows flap their wings
        x = (x0 + f * 2 + k) % 76 - 2
        y = y0 + round(math.sin((f + k) * 1.3))
        up = (f + k) % 2
        put(img, x, y, (10, 10, 15))
        put(img, x - 1, y - up, (10, 10, 15))
        put(img, x + 1, y - up, (10, 10, 15))
    return img


# --------------------------------------------------------------------------- Cafe Terrace at Night
def cafe_terrace(f: int = 0):
    img, _ = canvas((22, 35, 95))
    vgrad(img, (20, 30, 90), (40, 60, 130), 0, 7, 28, 71)
    stars_pos = [(34, 1), (41, 4), (47, 1), (53, 3), (59, 1), (66, 4), (70, 2)]
    for i, (x, y) in enumerate(stars_pos):  # stars like flowers
        big_star = (i + f) % 3 == 0
        put(img, x, y, (255, 245, 170))
        if big_star:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(img, x + dx, y + dy, (200, 190, 120))
    poly(img, [(0, 0), (30, 0), (27, 5), (0, 6)], (240, 200, 60))  # yellow awning
    rect(img, 0, 6, 26, 9, (230, 165, 55))
    poly(img, [(0, 9), (30, 8), (38, 16), (0, 16)], (215, 150, 60))  # terrace
    for x, y in ((6, 11), (13, 12), (21, 11), (9, 14), (18, 14)):  # round tables
        ellipse(img, x, y, 1.6, 0.6, (235, 225, 190))
        put(img, x, y + 1, (60, 50, 40))
    for x in range(30, 72):  # cobbled street
        for y in range(8, 16):
            if x - 30 > (16 - y) * 0.6:
                put(img, x, y, (70, 75, 125) if (x + y * 2) % 4 else (120, 120, 160))
    for x0 in (44, 58):  # dark houses, lit windows
        rect(img, x0, 3, x0 + 10, 9, (30, 40, 80))
        for k in range(3):
            put(img, x0 + 2 + k * 3, 5, (235, 175, 70) if (k + f) % 5 else (150, 110, 50))
            put(img, x0 + 2 + k * 3, 7, (235, 175, 70))
    wx = 10 + round(5 * math.sin(f / 8 * 2 * math.pi))  # the waiter, white apron
    rect(img, wx, 8, wx, 11, (240, 240, 235))
    put(img, wx, 7, (205, 160, 120))
    for x in (34, 51):  # passers-by
        rect(img, x + f % 2, 9, x + f % 2, 12, (30, 30, 50))
    return img


# --------------------------------------------------------------------------- The Gare Saint-Lazare
def gare_saint_lazare(f: int = 0):
    img, _ = canvas()
    vgrad(img, (160, 170, 185), (120, 125, 140))
    for x in range(W):  # the glass roof, an inverted V
        top = abs(x - 36) / 9
        for y in range(0, int(top) + 1):
            put(img, x, y, (70, 75, 88))
        put(img, x, int(top) + 1, (50, 55, 65))
    for x0 in (14, 24, 46, 56):
        rect(img, x0, 5, x0 + 6, 9, (200, 195, 185))  # buildings beyond, in the sun
        put(img, x0 + 2, 7, (150, 140, 130))
    for k in range(5):  # rails
        line(img, 36 + (k - 2) * 2, 10, 36 + (k - 2) * 12, 15, (75, 65, 60))
    rect(img, 31, 8, 41, 13, (25, 25, 30))  # the locomotive
    rect(img, 34, 6, 35, 8, (25, 25, 30))
    put(img, 33, 12, (240, 200, 80))
    put(img, 39, 12, (220, 70, 50))
    for x in (8, 12, 62, 66):  # travellers on the platforms
        rect(img, x, 10, x, 13, (40, 40, 55))
        put(img, x, 9, (60, 55, 60))
    for k in range(5):  # steam rises and thins out under the glass roof
        age = (f + k * 2) % 10
        cx = 34 + (k - 2) * 3 + age * (1 if k % 2 else -1)
        cy = 6 - age * 0.6
        ellipse(img, cx, cy, 1.4 + age * 0.4, 0.8 + age * 0.15,
                lerp((240, 242, 248), (160, 170, 190), age / 10))
    return img


# --------------------------------------------------------------------------- Haystacks (series)
HAYSTACK_STATES = [  # (high sky, low sky, field, stack, shadow, snow, sun)
    ((230, 175, 175), (245, 215, 180), (170, 175, 120), (215, 170, 120), (150, 120, 140), False, (230, 200, 190)),
    ((120, 165, 215), (230, 215, 160), (200, 175, 80), (235, 190, 90), (160, 120, 60), False, (255, 245, 200)),
    ((200, 90, 70), (250, 170, 70), (190, 110, 60), (230, 110, 50), (120, 50, 60), False, (255, 210, 120)),
    ((170, 180, 200), (225, 225, 230), (235, 238, 242), (200, 160, 120), (130, 130, 170), True, (240, 240, 245)),
    ((40, 50, 100), (120, 110, 160), (80, 80, 120), (120, 95, 120), (50, 45, 80), False, (200, 180, 200)),
]
MEULES_TL: list[tuple[int, float]] = []
for _i in range(5):
    MEULES_TL += [(_i, 0.0), (_i, 0.33), (_i, 0.66)]
HAYSTACK_HOLDS = [8, 1, 1] * 5


def haystacks(f: int = 0):
    """Monet painted these stacks at every hour of the day: we speed things up a little."""
    i, t = MEULES_TL[f]
    a, b = HAYSTACK_STATES[i], HAYSTACK_STATES[(i + 1) % 5]
    c = [lerp(a[k], b[k], t) for k in range(5)] + [a[5] if t < 0.5 else b[5], lerp(a[6], b[6], t)]
    img, _ = canvas()
    vgrad(img, c[0], c[1], 0, 9)
    glow(img, 58, 7, 9, c[6], 0.6)
    for x in range(W):  # hedges and poplars in the distance
        top = 8 + int(math.sin(x / 4) + 0.5 * math.sin(x / 1.6))
        for y in range(top, 10):
            put(img, x, y, lerp(c[2], (40, 50, 50), 0.5))
    vgrad(img, c[2], lerp(c[2], (30, 30, 40), 0.25), 10, 15)
    for cx, cy, rx, ry in ((24, 9, 7, 5), (46, 11, 4, 3)):
        poly(img, [(cx - rx, cy + ry), (cx - rx + 1, cy), (cx, cy - ry), (cx + rx - 1, cy), (cx + rx, cy + ry)], c[3])
        ellipse(img, cx, cy - ry + 1.5, rx * 0.55, 1.6, lerp(c[3], (255, 255, 255), 0.15))
        poly(img, [(cx + 1, cy - ry + 1), (cx + rx - 1, cy), (cx + rx, cy + ry), (cx + 1, cy + ry)], c[4])
        line(img, cx + rx, cy + ry, cx + rx + 6, cy + ry, lerp(c[4], c[2], 0.4))  # cast shadow
        if c[5]:
            ellipse(img, cx, cy - ry + 1, rx * 0.7, 1.2, (245, 247, 250))
    return img


# --------------------------------------------------------------------------- The Fifer
def fifer(f: int = 0):
    img, _ = canvas((150, 145, 130))
    vgrad(img, (160, 155, 140), (140, 134, 120), 0, 15)
    fig = sheet()  # the subject, drawn apart and placed on a third
    ellipse(fig, 36, 15, 7, 1, (120, 114, 100))  # shadow on the ground
    sprite(fig, [
        "...kkkk...",
        "...kyyk...",
        "...ssss...",
        "...ssss...",
        "....ss....",
        "..kkkkkk..",
        ".kkwkkkkk.",
        ".kkkwykkk.",
        "..kkkwkk..",
        "..kkkkwk..",
        "..rrrrrr..",
        "..rrkrrr..",
        "..rrkrrr..",
        "..rr.rkr..",
        "..ww..ww..",
        "..kk..kk..",
    ], 32, 0, {"k": (25, 25, 30), "y": (220, 180, 60), "s": (225, 185, 150), "w": (240, 238, 230),
               "r": (200, 45, 40)})
    line(fig, 24, 3, 34, 3, (220, 205, 170))  # the fife
    put(fig, 30 + f % 2, 3, (225, 185, 150))  # the fingers dance
    put(fig, 27 + (f // 2) % 2, 3, (225, 185, 150))
    notes = [".n", "nn", "n.", "n."]  # notes drifting away
    for k in range(3):
        age = (f + k * 3) % 9
        x, y = 22 - age * 2, 2 - age // 2 + (k % 2)
        if age < 7:
            sprite(fig, notes, x, y, {"n": (40, 40, 50)})
    stamp(img, fig, 12)
    return img


# --------------------------------------------------------------------------- The Swing
SWING_N = 12


def swing(f: int = 0):
    img, _ = canvas((30, 55, 30))
    speckle(img, (0, 0, 71, 15), [(40, 75, 40), (60, 100, 50), (25, 45, 25), (90, 120, 60)], 0.7, 1)
    glow(img, 58, 3, 14, (210, 220, 190), 0.7)  # gap of light
    speckle(img, (0, 11, 34, 15), [(230, 140, 160), (240, 180, 190)], 0.35, 2)  # rose bushes
    sprite(img, ["..s.", ".bbb", "bbbb"], 20, 11, {"s": (225, 185, 150), "b": (150, 160, 120)})  # the hidden lover
    put(img, 18, 11, (225, 185, 150))  # his outstretched arm
    sprite(img, ["s", "w", "w", "w"], 69, 10, {"s": (225, 185, 150), "w": (200, 195, 185)})  # the husband, in the shade
    a = 0.65 * math.sin(f / SWING_N * 2 * math.pi)  # the swing: a pendulum
    px, py, length = 48, -8, 19
    sx, sy = px + length * math.sin(a), py + length * math.cos(a)
    line(img, px - 2, py, sx - 1, sy - 1, (210, 190, 140))
    line(img, px + 2, py, sx + 1, sy - 1, (210, 190, 140))
    disk(img, sx, sy - 2, 1, (225, 185, 150))  # the lady in pink
    put(img, sx - 1, sy - 3, (230, 210, 120))  # straw hat
    put(img, sx, sy - 3, (230, 210, 120))
    poly(img, [(sx - 2, sy - 1), (sx + 2, sy - 1), (sx + 4 * math.cos(a) + 1, sy + 2), (sx - 3, sy + 2)],
         (245, 160, 180))
    shoe_phase = (f - 2) % SWING_N  # at the top of the swing, the slipper flies off towards the lover
    if shoe_phase < 6:
        t = shoe_phase / 5
        put(img, sx + 4 - t * (sx - 16), sy + 1 - math.sin(t * math.pi) * 6 + t * 9, (250, 150, 175))
    else:
        put(img, sx + 3, sy + 2, (250, 150, 175))
    return img


# --------------------------------------------------------------------------- Napoleon Crossing the Alps
def napoleon_alps(f: int = 0):
    img, _ = canvas()
    vgrad(img, (55, 65, 85), (150, 150, 145), 0, 15)
    for cx, cy in ((10, 3), (60, 2), (30, 1)):  # storm clouds
        ellipse(img, cx - f, cy, 9, 1.6, (85, 90, 100))
    poly(img, [(0, 16), (0, 11), (30, 14), (72, 2), (72, 16)], (95, 85, 70))  # the slope
    speckle(img, (0, 6, 71, 15), [(115, 100, 80), (75, 68, 58)], 0.3, 5,
            mask=lambda x, y: get(img, x, y) == (95, 85, 70))
    fig = sheet()  # the subject, drawn apart and placed on a third
    horse = (225, 220, 210)
    poly(fig, [(24, 10), (31, 8), (37, 4), (40, 4), (38, 9), (30, 12), (25, 12)], horse)  # the rearing horse
    poly(fig, [(37, 4), (39, 1), (41, 2), (41, 4)], horse)
    put(fig, 40, 2, (40, 35, 30))
    line(fig, 38, 5, 43, 4, horse)  # forelegs raised
    line(fig, 37, 7, 42, 7, horse)
    line(fig, 26, 12, 24, 15, horse)  # hind legs
    line(fig, 29, 12, 30, 15, horse)
    tail = [(23, 11), (21, 12 + f % 2), (19, 12)]
    for x, y in tail:
        put(fig, x, y, (90, 85, 80))
    for k in range(4):  # mane
        put(fig, 36 - k, 3 + k + (f + k) % 2, (110, 100, 90))
    rect(fig, 31, 3, 34, 7, (35, 55, 120))  # the First Consul
    put(fig, 33, 2, (220, 180, 140))
    rect(fig, 31, 1, 35, 1, (25, 22, 20))
    put(fig, 33, 0, (210, 170, 50))
    line(fig, 35, 3, 40, 0, (35, 55, 120))  # arm pointing to the summit
    flap = [  # the great cloak snaps in the wind
        [(31, 3), (24, 0), (18, 2), (22, 5), (30, 7)],
        [(31, 3), (23, 1), (17, 4), (23, 6), (30, 7)],
        [(31, 3), (25, 0), (19, 1), (21, 4), (30, 7)],
        [(31, 3), (24, 2), (16, 3), (22, 6), (30, 7)],
    ][f % 4]
    poly(fig, flap, (235, 155, 40))
    line(fig, flap[1][0], flap[1][1], flap[2][0], flap[2][1], (190, 60, 40))
    stamp(img, fig, -8)
    for x in (52, 56, 60):  # soldiers hauling a cannon
        rect(img, x, 9 - (x - 52) // 3, x, 11 - (x - 52) // 3, (40, 45, 70))
    return img


# --------------------------------------------------------------------------- A Trip to the Moon (Melies)
MOON = [None, 0, 1, 2, 3, 4, "touche", "touche", "larme", None]
MOON_HOLDS = [10, 1, 1, 1, 1, 1, 3, 8, 8, 3]


def trip_moon(f: int = 0):
    step = MOON[f]
    img, _ = canvas((25, 25, 30))
    stars(img, 22, 31, 15, [(200, 200, 200), (140, 140, 140)])
    for cx, cy in ((12, 13), (66, 14)):  # stage clouds
        ellipse(img, cx, cy, 8, 2, (120, 120, 120))
    disk(img, 52, 8, 7.2, (205, 200, 185))  # the Moon
    glow(img, 52, 8, 10, (90, 90, 90), 0.3)
    hit = step in ("touche", "larme")
    put(img, 49, 6, (40, 40, 40))  # left eye
    if not hit:
        put(img, 55, 6, (40, 40, 40))
    line(img, 48, 5, 50, 5, (120, 115, 105))
    line(img, 54, 5, 56, 5 if not hit else 4, (120, 115, 105))
    put(img, 52, 8, (150, 145, 130))  # nose
    if hit:  # grimace
        line(img, 49, 11, 55, 11, (60, 55, 50))
        put(img, 49, 10, (60, 55, 50))
        put(img, 55, 10, (60, 55, 50))
    else:  # smile
        line(img, 50, 11, 54, 11, (80, 75, 65))
        put(img, 49, 10, (80, 75, 65))
        put(img, 55, 10, (80, 75, 65))
    if isinstance(step, int):  # the shell heads for the right eye
        x = 4 + step * 10
        y = 9 - step * 0.6
        rect(img, x - 4, y, x, y + 1, (215, 215, 215))
        put(img, x + 1, y, (180, 180, 180))
        for k in range(1, 4):
            put(img, x - 4 - k * 2, y + (k % 2), (110, 110, 110))
    if hit:  # stuck in the eye
        rect(img, 56, 5, 59, 6, (215, 215, 215))
        put(img, 60, 5, (180, 180, 180))
        if step == "touche":
            for dx, dy in ((-1, -2), (1, -2), (2, 1), (-1, 2)):
                put(img, 56 + dx, 6 + dy, (240, 240, 240))
    if step == "larme":
        put(img, 56, 8, (220, 230, 240))
        put(img, 56, 9, (200, 210, 225))
    return _film(img, f)


# --------------------------------------------------------------------------- Arrival of a Train at La Ciotat
TRAIN_T = [0.0, 0.0, 0.08, 0.16, 0.25, 0.35, 0.46, 0.58, 0.7, 0.82, 0.93, 1.0, 1.0, None, None]
TRAIN_HOLDS = [6, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 4, 4]


def train_arrival(f: int = 0):
    t = TRAIN_T[f]
    img, _ = canvas()
    vgrad(img, (200, 200, 198), (175, 175, 172), 0, 5)
    vx, vy = 40, 5  # vanishing point
    poly(img, [(0, 6), (vx, vy), (24, 16), (0, 16)], (150, 150, 146))  # ballast
    poly(img, [(vx, vy), (72, 6), (72, 16), (24, 16)], (190, 188, 182))  # the platform
    line(img, vx, vy, 3, 16, (85, 85, 85))  # rails
    line(img, vx, vy, 16, 16, (85, 85, 85))
    line(img, vx, vy, 24, 16, (225, 222, 215))  # platform edge
    rect(img, 46, 1, 62, 4, (120, 120, 118))  # the station shelter
    line(img, 46, 5, 46, 7, (100, 100, 100))
    line(img, 61, 5, 61, 8, (100, 100, 100))
    for x, y, h in ((44, 7, 2), (50, 8, 3), (56, 9, 4), (63, 10, 4), (68, 11, 4)):  # waiting passengers
        rect(img, x, y, x, y + h, (50, 50, 52))
        put(img, x, y - 1, (90, 88, 85))
    if t is not None:  # the train approaches and grows: a line of carriages, the locomotive leading
        for j in range(5, -1, -1):
            tj = t - j * 0.13
            if tj < -0.01:
                continue
            tj = max(0.0, tj)
            fx, fy = vx + (-8 - vx) * tj, vy + (15 - vy) * tj
            h, w = 1 + 11 * tj, 1 + 8 * tj
            col = (40, 40, 42) if j == 0 else (95, 95, 98)
            rect(img, fx - w, fy - h, fx, fy, col)
            rect(img, fx - w, fy - h, fx, fy - h, (150, 150, 150))
            if j == 0:
                put(img, fx - w / 2, fy - h / 3, (245, 245, 240))  # the headlamp
                for k in range(3):  # the smoke
                    ellipse(img, fx - w / 2 + k * 3 * tj, fy - h - 1 - k * 1.5 * tj, 0.8 + 1.6 * tj,
                            0.5 + 0.8 * tj, (225, 225, 222))
    return _film(img, f)


# --------------------------------------------------------------------------- The Horse in Motion (Muybridge)
GALLOP = [  # feet (dx, dy) from the hip: left fore, right fore, left hind, right hind
    [(5, 4), (6, 3), (-5, 4), (-6, 3)],
    [(3, 5), (5, 4), (-4, 4), (-6, 2)],
    [(0, 5), (2, 5), (-2, 4), (-4, 3)],
    [(-1, 3), (0, 3), (1, 3), (2, 3)],
    [(2, 3), (1, 3), (2, 5), (1, 5)],
    [(4, 3), (3, 3), (0, 5), (-1, 5)],
    [(6, 2), (5, 3), (-2, 5), (-3, 5)],
    [(6, 3), (6, 4), (-4, 5), (-5, 4)],
]


def horse_motion(f: int = 0):
    img, _ = canvas((200, 190, 160))
    for x in range(-f * 3 % 9, W, 9):  # the graduated fence scrolls past
        line(img, x, 0, x, 13, (235, 228, 205))
    line(img, 0, 15, 71, 15, (150, 140, 115))
    dark = (40, 35, 30)
    by = 8 + (1 if f in (3, 4) else 0) * -1
    fig = sheet()  # the subject, drawn apart and placed on a third
    ellipse(fig, 35, by, 6.5, 2.2, dark)  # body
    poly(fig, [(40, by - 1), (44, by - 5), (47, by - 4), (43, by)], dark)  # neck and head
    put(fig, 46, by - 5, dark)
    line(fig, 29, by - 1, 26, by + 2 - f % 2, dark)  # tail
    sprite(fig, [".k.", "kkk", ".kk"], 33, by - 5, {"k": (60, 50, 40)})  # jockey
    hips = [(40, by + 1), (39, by + 1), (30, by + 1), (31, by + 1)]
    for (hx, hy), (dx, dy) in zip(hips, GALLOP[f]):
        fx, fy = hx + dx, min(15, hy + dy + 1)
        kx = (hx + fx) / 2 + (-1 if hx > 35 else 1)
        ky = (hy + fy) / 2
        line(fig, hx, hy, kx, ky, dark)
        line(fig, kx, ky, fx, fy, dark)
    stamp(img, fig, -9)
    return img


# --------------------------------------------------------------------------- Surprised! (Tiger in a Tropical Storm)
TIGER_FLASH = [0, 0, 0, 2, 1, 0, 0, 0]


def tiger_surprised(f: int = 0):
    flash = TIGER_FLASH[f]
    img, _ = canvas()
    vgrad(img, (95, 110, 95) if not flash else (215, 220, 205), (140, 150, 120), 0, 6)
    vgrad(img, (35, 70, 35), (15, 40, 20), 6, 15)
    if flash == 2:  # lightning
        pts = [(22, 0), (19, 2), (23, 3), (20, 6)]
        for a, b in zip(pts, pts[1:]):
            line(img, a[0], a[1], b[0], b[1], (255, 255, 240))
    rng = random.Random(2)
    for _ in range(46):  # jungle of leaves
        x, y = rng.randint(-2, 73), rng.randint(3, 16)
        col = rng.choice([(30, 80, 40), (60, 120, 50), (90, 140, 60), (40, 100, 70), (120, 150, 70)])
        sway = round(math.sin(f * 0.9 + x / 6))
        ellipse(img, x + sway, y, rng.uniform(1.5, 3.5), rng.uniform(0.6, 1.4), col)
    fig = sheet()  # the subject, drawn apart and placed on a third
    tiger = (225, 125, 35)
    ellipse(fig, 37, 11, 6, 1.8, tiger)  # the tiger, crouching, ears back
    disk(fig, 30, 10, 2, tiger)
    put(fig, 29, 9, (250, 250, 240))
    put(fig, 30, 9, (20, 20, 20))
    put(fig, 28, 11, (250, 250, 240))
    for x in range(32, 43, 2):
        put(fig, x, 10 + x % 3 // 2, (20, 15, 10))
    line(fig, 43, 11, 46, 7 + f % 2, tiger)  # the tail lashes
    put(fig, 32, 8, tiger)
    stamp(img, fig, 11)
    for k in range(30):  # slanting rain
        x, y = (k * 13 + f * 3) % 76 - 2, (k * 7 + f * 4) % 16
        put(img, x, y, (190, 200, 190) if not flash else (240, 240, 240))
    if flash:
        for y in range(H):
            for x in range(W):
                put(img, x, y, lerp(get(img, x, y), (255, 255, 255), 0.25 * flash))
    return img


# --------------------------------------------------------------------------- The Bayeux Tapestry
BAYEUX_W = 112


def bayeux_canvas(v: int):
    img = big(BAYEUX_W, H, (215, 200, 165))
    speckle(img, (0, 0, BAYEUX_W - 1, 15), [(205, 190, 155), (222, 210, 178)], 0.25, 1)
    terra, olive, blue, mustard, ink = (170, 80, 50), (85, 100, 55), (70, 90, 120), (200, 160, 70), (40, 50, 80)
    line(img, 0, 2, BAYEUX_W - 1, 2, terra)  # top and bottom borders
    line(img, 0, 13, BAYEUX_W - 1, 13, terra)
    for x in range(0, BAYEUX_W, 6):
        line(img, x, 1, x + 2, 0, olive)
        line(img, x + 3, 14, x + 5, 15, blue)
        put(img, x + 4, 0, mustard)
    rng = random.Random(3)
    for x in range(1, BAYEUX_W, 4):  # Latin inscription (illegible, as it should be)
        if rng.random() < 0.55:
            put(img, x, 3, ink)
            put(img, x + 1, 3 + rng.randint(0, 1), ink)
    # scene 1: William's ship
    for x in range(4, 31):
        y = 11 - (1 if x < 8 or x > 27 else 0)
        put(img, x, y, olive)
        put(img, x, y - 1, terra if x % 2 else mustard)  # shields
    sprite(img, ["kk.", "kkk", ".k.", ".k."], 30, 6, {"k": olive})  # dragon-head prow
    line(img, 17, 4, 17, 9, ink)
    poly(img, [(12, 5), (22, 5), (20, 8), (14, 8)], terra)
    line(img, 13, 6, 21, 6, mustard)
    for x in range(2, 34, 3):
        put(img, x, 12, blue)  # waves
    # scene 2: the horsemen
    for k, x0 in enumerate((42, 58)):
        col = blue if k == 0 else terra
        rect(img, x0, 8, x0 + 6, 9, col)  # horse
        line(img, x0 + 6, 8, x0 + 8, 6, col)
        for dx in (0, 2, 5, 6):
            put(img, x0 + dx, 10 + (dx + v) % 2, col)
        rect(img, x0 + 2, 5, x0 + 3, 7, olive)  # rider
        put(img, x0 + 2, 4, ink)
        line(img, x0 + 4, 7, x0 + 10, 3, ink)  # lance
        put(img, x0 + 1, 6, mustard)  # kite shield
    # scene 3: Halley's comet, and the people pointing at it
    put(img, 86, 4, (240, 210, 90))
    for k in range(1, 7):
        put(img, 86 + k, 4 + (k % 2 if v else 0), mustard if k < 4 else terra)
    for x in (80, 84, 88):
        rect(img, x, 9, x, 11, olive)
        put(img, x, 8, ink)
        put(img, x + 1, 7, ink)  # pointing finger
    rect(img, 96, 6, 108, 11, terra)  # arcaded palace
    for x in range(97, 108, 2):
        put(img, x, 10, (215, 200, 165))
    rect(img, 100, 4, 103, 5, olive)
    return img


def bayeux():
    return scroll(bayeux_canvas, axis="x", wrap=True, variants=2, every=4)


# --------------------------------------------------------------------------- Lascaux cave
_LASCAUX: list[Image.Image] = []


def _lascaux_wall() -> Image.Image:
    if _LASCAUX:
        return _LASCAUX[0]
    img, _ = canvas((175, 135, 85))
    speckle(img, (0, 0, 71, 15), [(160, 120, 75), (190, 150, 100), (150, 110, 70)], 0.5, 1)
    for x0, y0 in ((5, 0), (60, 15), (40, 0)):  # cracks
        line(img, x0, y0, x0 + 6, y0 + (8 if y0 == 0 else -6), (110, 80, 50))
    black, red, ochre = (30, 22, 18), (150, 55, 30), (205, 150, 60)
    poly(img, [(10, 9), (14, 6), (26, 5), (32, 7), (33, 10), (28, 11), (14, 11)], red)  # aurochs
    line(img, 10, 9, 14, 6, black)
    line(img, 14, 6, 26, 5, black)
    line(img, 26, 5, 32, 7, black)
    line(img, 32, 7, 34, 9, black)
    for x in (14, 17, 26, 29):
        line(img, x, 11, x, 14, black)
    line(img, 32, 6, 30, 3, black)  # horns
    line(img, 33, 6, 35, 3, black)
    put(img, 32, 8, black)
    poly(img, [(40, 8), (44, 6), (52, 6), (55, 4), (57, 5), (55, 8), (51, 10), (42, 10)], ochre)  # horse
    line(img, 51, 5, 55, 3, black)  # mane
    for x in (43, 45, 50, 52):
        line(img, x, 10, x, 13, black)
    line(img, 40, 8, 38, 11, black)
    poly(img, [(61, 9), (64, 8), (67, 8), (68, 9), (65, 10)], red)  # small stag
    line(img, 67, 8, 66, 5, black)
    line(img, 67, 8, 69, 5, black)
    for x, y in ((4, 4), (5, 4), (6, 5), (36, 13), (37, 12), (66, 2)):  # signs and dots
        put(img, x, y, red)
    _LASCAUX.append(img)
    return img


def lascaux(f: int = 0):
    """The torch flame brings the animals on the wall to life."""
    base = _lascaux_wall()
    rng = random.Random(f)
    cx = 36 + 14 * math.sin(f / 8 * 2 * math.pi)
    flick = 0.85 + 0.25 * rng.random()
    img = Image.new("RGB", (W, H))
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - cx, (y - 9) * 2.2) / 40
            k = max(0.18, (1 - d) * flick)
            r, g, b = base.getpixel((x, y))
            img.putpixel((x, y), (min(255, int(r * k * 1.1)), int(g * k * 0.95), int(b * k * 0.8)))
    return img


# --------------------------------------------------------------------------- Vitruvian Man
VITRUVIAN_POSES = [0, 1, 2, 1]


def vitruvian_man(f: int = 0):
    """The canon of proportions... in the middle of a jumping-jack session."""
    pose = VITRUVIAN_POSES[f]
    img, _ = canvas((215, 195, 150))
    speckle(img, (0, 0, 71, 15), [(205, 185, 140), (222, 205, 165)], 0.3, 4)
    faded, ink = (175, 140, 100), (85, 42, 22)
    rng = random.Random(8)
    for y in (1, 14):  # mirror writing
        for x in range(4, 68):
            if rng.random() < 0.45 and not 26 <= x <= 46:
                put(img, x, y, faded)
    for k in range(72):  # the circle
        a = k / 72 * 2 * math.pi
        put(img, 36 + 7.6 * math.cos(a), 7.6 + 7.4 * math.sin(a), faded)
    for x in range(29, 44):  # the square
        put(img, x, 2, faded)
        put(img, x, 15, faded)
    for y in range(2, 16):
        put(img, 29, y, faded)
        put(img, 43, y, faded)
    rect(img, 36, 3, 37, 4, ink)  # the head
    rect(img, 36, 5, 37, 9, ink)  # the body
    arms = [((36, 6), (30, 6), (43, 6)), ((36, 6), (31, 4), (42, 4)), ((36, 6), (31, 2), (42, 2))][pose]
    line(img, arms[0][0], arms[0][1], arms[1][0], arms[1][1], ink)
    line(img, arms[0][0] + 1, arms[0][1], arms[2][0], arms[2][1], ink)
    legs = [((35, 14), (38, 14)), ((34, 14), (39, 14)), ((32, 14), (41, 14))][pose]
    line(img, 36, 10, legs[0][0], legs[0][1], ink)
    line(img, 37, 10, legs[1][0], legs[1][1], ink)
    return img


# --------------------------------------------------------------------------- Winged Victory of Samothrace
VICTORY_H = 34


def victory_canvas(v: int):
    img = big(W, VICTORY_H)
    vgrad(img, (95, 95, 92), (60, 58, 55))
    poly(img, [(22, 10), (22, 3), (36, 0), (50, 3), (50, 10)], (150, 155, 160))  # arched glass roof
    marble, shade = (228, 225, 215), (190, 186, 176)
    poly(img, [(36, 9), (30, 6), (24, 2), (21, 3), (27, 8), (34, 12)], marble)  # left wing
    poly(img, [(36, 9), (41, 5), (46, 1), (49, 2), (44, 7), (38, 12)], marble)  # right wing
    for k in range(4):
        line(img, 26 + k * 2, 4 + k, 30 + k, 7 + k // 2, shade)
        line(img, 46 - k * 2, 3 + k, 42 - k, 7 + k // 2, shade)
    poly(img, [(34, 9), (38, 9), (40, 15), (41, 20), (31, 20), (32, 15)], marble)  # the draped body
    for x in (33, 35, 37, 39):
        line(img, x, 12, x - 1 + (x > 36) * 2, 20, shade)
    poly(img, [(24, 20), (47, 20), (52, 22), (47, 25), (26, 25)], (150, 146, 138))  # the ship's prow
    line(img, 26, 23, 50, 23, (120, 116, 108))
    for k, y in enumerate(range(25, VICTORY_H)):  # the Daru staircase
        half = 14 + k * 3
        line(img, 36 - half, y, 36 + half, y, (165, 160, 150) if k % 2 == 0 else (130, 126, 120))
    for k, (x0, y0) in enumerate(((20, 31), (52, 29), (30, 27), (60, 33), (12, 32))):  # visitors
        x = x0 + (v + k) % 2
        put(img, x, y0 - 1, (215, 175, 140))
        put(img, x, y0, [(180, 50, 50), (60, 90, 160), (230, 200, 70), (80, 140, 80), (200, 200, 200)][k])
    return img


def winged_victory():
    return scroll(victory_canvas, axis="y", pause=20, variants=2, every=4, start="end")


# --------------------------------------------------------------------------- Liberty Enlightening the World
STATUE_H = 36


def statue_canvas(v: int):
    img = big(W, STATUE_H)
    vgrad(img, (80, 130, 200), (175, 205, 230), 0, 30)
    rect(img, 0, 31, 71, STATUE_H - 1, (40, 80, 130))  # the harbour
    for x in range(0, 72, 4):
        put(img, x + v, 32 + (x // 4) % 3, (120, 160, 200))
    poly(img, [(18, 31), (24, 28), (48, 28), (54, 31)], (120, 110, 95))  # the island and the star-shaped fort
    poly(img, [(28, 29), (31, 21), (41, 21), (44, 29)], (175, 165, 145))  # the pedestal
    rect(img, 30, 19, 42, 21, (160, 150, 130))
    for y in (23, 26):
        line(img, 30, y, 42, y, (145, 135, 118))
    copper, dark = (100, 170, 150), (65, 125, 110)
    poly(img, [(32, 19), (33, 11), (35, 8), (38, 8), (40, 11), (41, 19)], copper)  # the robe
    for x in (34, 36, 38):
        line(img, x, 11, x - 1, 19, dark)
    disk(img, 36.5, 6.5, 1.4, copper)  # the head
    for dx in (-3, -1, 1, 3):  # the crown
        put(img, 36.5 + dx, 4.5 - (abs(dx) < 2), copper)
    line(img, 39, 9, 41, 3, copper)  # the raised arm
    rect(img, 33, 11, 34, 14, dark)  # the tablet
    put(img, 41, 2, (200, 170, 60))  # the torch
    flame = [[(41, 1), (41, 0)], [(41, 1), (42, 0)], [(41, 1), (40, 0), (41, 0)]][v % 3]
    for k, (x, y) in enumerate(flame):
        put(img, x, y, (255, 230, 120) if k == 0 else (255, 170, 50))
    return img


def statue_liberty():
    return scroll(statue_canvas, axis="y", pause=20, variants=3, every=3, start="end")


# --------------------------------------------------------------------------- Le Chat Noir (Steinlen)
POSTER_LETTERS = {  # small 3x5 font for the poster title
    "C": ["kkk", "k..", "k..", "k..", "kkk"], "H": ["k.k", "k.k", "kkk", "k.k", "k.k"],
    "A": ["kkk", "k.k", "kkk", "k.k", "k.k"], "T": ["kkk", ".k.", ".k.", ".k.", ".k."],
    "N": ["k.k", "kkk", "kkk", "k.k", "k.k"], "O": ["kkk", "k.k", "k.k", "k.k", "kkk"],
    "I": ["k", "k", "k", "k", "k"], "R": ["kk.", "k.k", "kk.", "k.k", "k.k"], " ": ["..", "..", "..", "..", ".."],
}
CAT_EYES = [1, 1, 1, 0, 1, 1, 2, 2, 1, 1]  # 0 = blink, 2 = sideways glance


def chat_noir(f: int = 0):
    img, _ = canvas((240, 205, 70))
    disk(img, 15, 5, 6, (215, 70, 40))  # the red halo
    disk(img, 15, 5, 4.6, (240, 140, 50))
    black = (15, 12, 12)
    sprite(img, [
        ".k...k...",
        ".kk.kk...",
        ".kkkkk...",
        ".kkkkk...",
        "..kkk....",
        "..kkkk...",
        ".kkkkkk..",
        "kkkkkkkk.",
        "kkkkkkkk.",
        "kkkkkkkkk",
        "kkkkkkkkk",
    ], 11, 2, {"k": black})
    eyes = CAT_EYES[f]
    if eyes:
        put(img, 13 + (eyes == 2), 5, (180, 220, 60))
        put(img, 16 + (eyes == 2), 5, (180, 220, 60))
    else:
        put(img, 13, 5, (60, 60, 40))
        put(img, 16, 5, (60, 60, 40))
    tail = [[(20, 12), (21, 11), (22, 10), (22, 9)], [(20, 12), (21, 12), (22, 11), (23, 10)],
            [(20, 12), (21, 11), (21, 10), (22, 9)], [(20, 12), (21, 12), (22, 12), (23, 11)]][f % 4]
    for x, y in tail:  # the tail sways
        put(img, x, y, black)
    x = 28
    for word, y in (("CHAT", 3), ("NOIR", 9)):
        for ch in word:
            sprite(img, POSTER_LETTERS[ch], x, y, {"k": black})
            x += len(POSTER_LETTERS[ch][0]) + 1
        x = 28
    rect(img, 50, 2, 69, 13, (215, 70, 40))  # the cabaret, all in red
    for k in range(4):
        put(img, 53 + k * 4, 6, (250, 225, 120) if (k + f) % 3 else (180, 120, 60))
        put(img, 53 + k * 4, 10, (250, 225, 120))
    return img


ARTS = [
    Art("creation_adam", anime(creation_adam, len(ADAM_GAP), ADAM_HOLDS), fps=4, focus=(27, 8)),
    Art("last_supper", anime(last_supper, 8), fps=3, centered=True),
    Art("hunters_snow", anime(hunters_snow, 16), fps=4, focus=(22, 10)),
    Art("night_watch", night_watch, fps=6, pan=True),
    Art("earthly_delights", earthly_delights, fps=6, pan=True),
    Art("wheatfield_crows", anime(wheatfield_crows, 12), fps=4, centered=True),
    Art("cafe_terrace", anime(cafe_terrace, 8), fps=3, focus=(24, 8)),
    Art("gare_saint_lazare", anime(gare_saint_lazare, 10), fps=4, centered=True),
    Art("haystacks", anime(haystacks, len(MEULES_TL), HAYSTACK_HOLDS), fps=3, focus=(24, 8)),
    Art("fifer", anime(fifer, 9), fps=4, focus=(48, 7)),
    Art("swing", anime(swing, SWING_N), fps=5, focus=(48, 8)),
    Art("napoleon_alps", anime(napoleon_alps, 8), fps=4, focus=(25, 4)),
    Art("trip_moon", anime(trip_moon, len(MOON), MOON_HOLDS), fps=5, cat="cinema", focus=(52, 8)),
    Art("train_arrival", anime(train_arrival, len(TRAIN_T), TRAIN_HOLDS), fps=6, cat="cinema", focus=(24, 9)),
    Art("horse_motion", anime(horse_motion, len(GALLOP)), fps=8, cat="photo", focus=(27, 8)),
    Art("einstein", needs_photo("einstein"), cat="photo", pan=True),
    Art("tiger_surprised", anime(tiger_surprised, len(TIGER_FLASH)), fps=4, focus=(46, 10)),
    Art("bayeux", bayeux, fps=7, cat="embroidery", pan=True),
    Art("lascaux", anime(lascaux, 8), fps=5, cat="prehistory", allover=True),
    Art("vitruvian_man", anime(vitruvian_man, len(VITRUVIAN_POSES), [4, 1, 4, 1]), fps=4, cat="drawing", centered=True),
    Art("winged_victory", winged_victory, fps=6, cat="sculpture", pan=True),
    Art("statue_liberty", statue_liberty, fps=6, cat="sculpture", pan=True),
    Art("chat_noir", anime(chat_noir, len(CAT_EYES)), fps=3, cat="poster", allover=True),
]
