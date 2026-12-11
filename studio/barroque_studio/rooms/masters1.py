"""Room 1 - great masters (1/2): public-domain paintings and prints."""

from __future__ import annotations

import math
import random

from ..draw import (anime, Art, big, canvas, disk, ellipse, get, glow, H, lerp, line, mirror, poly, put,
                    rect, scroll, sheet, speckle, sprite, stamp, vgrad, W)


# --------------------------------------------------------------------------- The Great Wave off Kanagawa
WAVE_H = 40


def great_wave_canvas(v: int):
    """A 72x40 canvas: the crest at the top, the boats and Mount Fuji below.
    The screen travels down it, the way the eye follows the wave."""
    img = big(W, WAVE_H)
    beige, blue, deep, light, foam = (200, 185, 140), (30, 60, 125), (18, 38, 92), (70, 120, 175), (236, 234, 222)
    vgrad(img, (70, 70, 82), beige, 0, 14)
    vgrad(img, beige, (210, 196, 155), 14, WAVE_H - 1)
    for x in range(44, 72, 3):  # grey clouds in the background
        put(img, x, 20 + (x // 3) % 2, (175, 165, 130))
    # Mount Fuji, tiny in the hollow of the wave
    poly(img, [(38, 35), (46, 29), (54, 35)], (60, 80, 125))
    poly(img, [(43.5, 31), (46, 29), (48.5, 31)], (238, 238, 238))
    put(img, 45, 31, (238, 238, 238))
    # far sea
    rect(img, 0, 35, 71, WAVE_H - 1, deep)
    # small wave on the right, in the foreground
    poly(img, [(42, 40), (50, 33), (57, 29), (64, 29), (70, 31), (72, 33), (72, 40)], blue)
    for x in range(50, 71):
        y = 29 if 57 <= x <= 64 else 30 if 54 <= x <= 67 else 31 if x >= 51 else 32
        put(img, x, y, foam)
        if (x + v) % 3 == 0:
            put(img, x, y + 2, light)
    # the great wave: body, hollow, crest curling to the right
    body = [(0, 40), (0, 12), (2, 7), (6, 3), (11, 1), (18, 0), (24, 1), (29, 3), (33, 6), (36, 10), (37, 13),
            (34, 11), (31, 9), (28, 8), (25, 9), (22, 12), (20, 17), (19, 23), (20, 29), (23, 35), (26, 40)]
    poly(img, body, deep)
    inner = [(3, 12), (6, 7), (10, 4), (16, 2.5), (22, 3), (27, 5), (31, 8), (27, 7), (23, 8), (19, 11), (16, 16),
             (15, 22), (15, 30), (17, 36), (12, 36), (10, 28), (9, 20), (6, 15)]
    poly(img, inner, light)
    for y in range(4, WAVE_H):  # streaks on the wave
        for x in range(0, 26):
            if (x * 2 + y * 3) % 11 == 0 and get(img, x, y) in (deep, light):
                put(img, x, y, (110, 160, 205))
    crest = [(2, 7), (3, 6), (4, 5), (5, 4), (6, 3), (7, 3), (8, 2), (9, 2), (10, 1), (11, 1)] + \
            [(x, 0) for x in range(12, 22)] + [(22, 1), (23, 1), (24, 1), (25, 2), (26, 2), (27, 2), (28, 3), (29, 3),
                                                (30, 4), (31, 5), (32, 5), (33, 6), (34, 7), (35, 8), (36, 9), (37, 10)]
    for x, y in crest:
        put(img, x, y, foam)
        put(img, x, y + 1, (190, 200, 210))
    rng = random.Random(v)
    claws = [(37, 12), (36, 11), (35, 13), (34, 12), (33, 13), (32, 11), (31, 12), (30, 11), (29, 12), (28, 10),
             (27, 11), (26, 10), (25, 11), (24, 10)]
    for x, y in claws:  # the "claws" of foam hanging under the crest
        if rng.random() < 0.85:
            put(img, x, y + rng.choice((0, 0, 1)), foam)
            if rng.random() < 0.4:
                put(img, x, y + 2, (200, 210, 215))
    for _ in range(14):  # spray falling like snow
        put(img, rng.randint(14, 44), rng.randint(0, 20), (225, 225, 212))
    # foam at the foot of the wave
    for x in range(18, 30):
        if (x + v) % 2:
            put(img, x, 37 + (x % 2), foam)
    # long boats on the water, rowers bent double (light dots), pitching
    for x0, y0, n, phase in ((21, 35, 16, 0), (49, 37, 15, 1)):
        dy = (v + phase) % 2
        line(img, x0, y0 + dy, x0 + n, y0 - 1 + dy, (215, 200, 160))
        line(img, x0 + 1, y0 + 1 + dy, x0 + n - 1, y0 + dy, (140, 125, 95))
        for k in range(2, n - 1, 3):
            put(img, x0 + k, y0 - 1 + dy - (k > n // 2), (240, 235, 220))
    return img


def great_wave():
    return scroll(great_wave_canvas, axis="y", pause=18, variants=3, every=3)


# --------------------------------------------------------------------------- Mona Lisa, up close
# (gaze, smile, ticks): she watches you, and the smile comes and goes. 9 = blink.
MONA_CLOSE = [(0, 1, 10), (-1, 1, 7), (0, 1, 3), (1, 1, 7), (1, 0, 6), (0, 0, 4), (9, 0, 1), (0, 0, 3),
              (0, 1, 8), (-1, 1, 5), (0, 1, 4)]
SKIN = (214, 170, 106)
SHADE = (186, 140, 84)
DEEP = (150, 108, 62)


def mona_lisa_closeup(f: int = 0):
    look, smile, _ = MONA_CLOSE[f]
    img, _ = canvas()
    # sfumato: a hazy green-blue distance above, warm earth below, both fading into the dark
    for y in range(16):
        for x in range(W):
            far = lerp((120, 140, 118), (92, 112, 98), y / 8) if y < 8 else lerp((112, 96, 60), (66, 52, 32), (y - 8) / 8)
            put(img, x, y, lerp(far, (40, 36, 24), abs(x - 48) < 12 and 0.0 or min(1, abs(x - 48) / 60)))
    for x in range(W):  # the far mountains and the river, as in the original
        h = 4 + int(1.2 * math.sin(x / 4.3) + math.sin(x / 1.9))
        for y in range(h, 8):
            put(img, x, y, lerp((96, 122, 118), (80, 100, 92), (y - h) / 4))
    for x in range(2, 30):
        put(img, x, 9 + int(1.5 * math.sin(x / 3)), (160, 138, 92))
    cx = 48
    hair = (48, 32, 20)
    veil = (34, 26, 18)
    for y in range(16):  # the hair, falling on both sides of the face
        spread = 7 + min(y, 10) * 0.25
        for x in range(int(cx - spread - 1.5), int(cx + spread + 2.5)):
            put(img, x, y, hair)
    for x in range(cx - 7, cx + 8):  # the veil over the top of the head
        put(img, x, 0, veil)
    for y in range(1, 16):  # the face: an oval, darker at its edges
        half = 5.6 * math.sqrt(max(0.0, 1 - ((y - 7.2) / 8.6) ** 2))
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            edge = abs(x - cx) / max(half, 1)
            put(img, x, y, lerp(SKIN, SHADE, max(0.0, edge - 0.45) * 1.6))
    for y in range(2, 13):  # turned a little: the far cheek in shadow
        put(img, cx - 5, y, SHADE)
    fx = cx - 1  # the features, a pixel towards the turn
    for dx in (-3, -2, 2, 3):  # the hollows of the eyes (and no eyebrows)
        put(img, fx + dx, 5, SHADE)
    for side in (-1, 1):
        ex = fx + side * 3 - (1 if side < 0 else 0)
        if look == 9:
            put(img, ex, 6, DEEP)
            put(img, ex + 1, 6, DEEP)
        else:
            iris = ex + (1 if side < 0 else 0) + max(0, look) - (1 if look < 0 and side > 0 else 0)
            put(img, ex, 6, (222, 205, 170))
            put(img, ex + 1, 6, (222, 205, 170))
            put(img, iris, 6, (62, 40, 24))
            put(img, ex, 7, SHADE)
            put(img, ex + 1, 7, SHADE)
    for y in (7, 8, 9):  # the nose, by its shadow
        put(img, fx + 1, y, SHADE)
    put(img, fx - 1, 10, DEEP)
    put(img, fx + 1, 10, DEEP)
    lips = (172, 104, 74)
    for dx in range(-2, 3):  # the mouth; with the smile, its corners rise
        put(img, fx + dx, 12, lips)
    if smile:
        put(img, fx - 3, 11, DEEP)
        put(img, fx + 3, 11, DEEP)
    else:
        put(img, fx - 3, 12, DEEP)
        put(img, fx + 3, 12, DEEP)
    put(img, fx, 13, SHADE)
    for dx in range(-2, 3):  # under the chin
        put(img, cx + dx, 15, SHADE)
    return img


# --------------------------------------------------------------------------- Mona Lisa
MONA_GAZE = [0, -1, 0, 1, 0, 9, 0]   # 9 = blink
MONA_HOLDS = [8, 7, 4, 7, 3, 1, 6]


def mona_lisa(f: int = 0):
    look = MONA_GAZE[f]
    img, _ = canvas()
    vgrad(img, (140, 160, 140), (120, 140, 125), 0, 3)
    vgrad(img, (95, 125, 120), (80, 100, 90), 3, 7)
    for x in range(W):  # distant mountains
        h = 3 + int(1.5 * math.sin(x / 5) + math.sin(x / 2.3))
        for y in range(h, 7):
            put(img, x, y, lerp((85, 115, 115), (70, 95, 90), (y - h) / 4))
    vgrad(img, (115, 100, 65), (70, 58, 38), 7, 15)
    for x in range(4, 26):  # winding path on the left
        put(img, x, 8 + int(2 * math.sin(x / 3.5)) + (x - 4) // 8, (165, 140, 90))
    for x in range(48, 70):  # river and bridge on the right
        put(img, x, 9 + int(math.sin(x / 4)), (120, 145, 140))
    for x, y in ((55, 9), (56, 8), (57, 8), (58, 8), (59, 9)):
        put(img, x, y, (140, 115, 75))
    fig = sheet()  # the subject, drawn apart and placed on a third
    # the sitter
    hair = (45, 30, 18)
    ellipse(fig, 36, 4.5, 5.2, 5.5, hair)
    ellipse(fig, 36, 3.6, 3.2, 3.4, (212, 168, 104))
    for x, y in ((38, 2), (38, 3), (38, 4), (38, 5), (37, 6)):
        put(fig, x, y, (185, 140, 85))
    if look == 9:  # blink
        put(fig, 35, 3, (190, 145, 90))
        put(fig, 37, 3, (190, 145, 90))
    else:  # her eyes follow the visitor
        put(fig, 35 + look, 3, (60, 40, 25))
        put(fig, 37 + look, 3, (60, 40, 25))
    put(fig, 36, 4, (195, 150, 92))
    for x in (35, 36, 37):
        put(fig, x, 5, (160, 100, 70))
    put(fig, 37, 5, (175, 120, 80))
    rect(fig, 35, 7, 37, 7, (200, 155, 98))
    dress = (45, 40, 25)
    for y in range(8, 16):
        half = 4 + (y - 8) * 1.4
        for x in range(int(36 - half), int(36 + half) + 1):
            put(fig, x, y, dress)
    for x in range(32, 41):
        put(fig, x, 8, (150, 115, 50))
    for y in range(11, 15):
        put(fig, 29 + (y - 11) // 2, y, (110, 85, 40))
        put(fig, 43 - (y - 11) // 2, y, (110, 85, 40))
    rect(fig, 33, 13, 39, 14, (212, 168, 104))
    for x in (34, 36, 38):
        put(fig, x, 14, (185, 140, 85))
    stamp(img, fig, -12)
    return img


# --------------------------------------------------------------------------- The Raft of the Medusa
def raft_medusa(f: int = 0):
    img, _ = canvas()
    vgrad(img, (35, 30, 28), (75, 62, 45), 0, 9)
    glow(img, 66, 8, 14, (195, 145, 65), 1.0, 0.5)
    vgrad(img, (35, 50, 42), (15, 25, 20), 9, 15)
    for i in range(14):  # swell
        x0 = (i * 11 + f) % 72
        line(img, x0, 11 + (i + f // 2) % 4, x0 + 4, 10 + (i + f // 2) % 4, (60, 85, 70))
    poly(img, [(0, 7), (4, 6), (9, 8), (11, 12), (0, 13)], (45, 65, 55))
    if f % 6 in (3, 4):  # the Argus, tiny on the horizon... or not
        put(img, 64, 8, (70, 70, 70))
        put(img, 65, 8, (70, 70, 70))
        put(img, 64, 7, (90, 90, 90))
    poly(img, [(5, 13), (50, 10), (53, 12), (8, 15)], (90, 65, 35))
    for x in range(8, 50, 4):
        put(img, x, 13 - (x - 8) // 14, (60, 45, 25))
    line(img, 14, 0, 14, 12, (55, 40, 25))
    line(img, 14, 1, 6, 13, (70, 55, 35))
    line(img, 14, 1, 24, 12, (70, 55, 35))
    poly(img, [(15, 1), (21, 3), (23, 6), (20, 9), (15, 9)], (150, 125, 85))
    poly(img, [(15, 2), (19, 4), (19, 8), (15, 8)], (125, 100, 65))
    pile = [
        ["..................ab", "...................a", "..................ba"][f % 3],
        "................sS..",
        "...............sSs..",
        "............s.sSS...",
        "..........sSSsSSs...",
        ".......s.sSSSSSSs...",
        ".....sSSsSSSSSSSSs..",
        "...sSSSSSSSSSSSSSSs.",
        ".sSSSSSSSSSSSSSSSSSs",
        "sSSSSSSSSSSSSSSSSSSs",
    ]
    sprite(img, pile, 29, 1, {"s": (180, 135, 85), "S": (100, 72, 45), "a": (200, 40, 30), "b": (230, 225, 215)})
    if f % 3 == 1:
        put(img, 48, 0, (230, 225, 215))
    for x, y in ((10, 12), (11, 12), (12, 12), (20, 11), (21, 11), (22, 11), (23, 11), (26, 11), (27, 11)):
        put(img, x, y, (170, 130, 85))
    return img


# --------------------------------------------------------------------------- The Starry Night
def starry_night():
    frames = []
    star_pos = [(18, 2), (24, 6), (36, 1), (52, 3), (58, 6), (44, 7), (28, 2), (62, 9)]
    for f in range(6):
        img, _ = canvas((14, 28, 85))
        for x in range(W):  # swirling bands
            y = 5 + 2 * math.sin((x + f) / 6)
            put(img, x, y, (55, 95, 175))
            put(img, x, y + 1, (35, 65, 140))
            y2 = 1.5 + math.sin((x - f) / 4)
            if x % 3:
                put(img, x, y2, (40, 75, 150))
        for cx, cy in ((32, 4), (46, 4)):  # spirals
            for k in range(14):
                a = k * 0.7 + f * 0.3
                r = 0.6 + k * 0.17
                put(img, cx + r * math.cos(a) * 1.4, cy + r * math.sin(a), (120, 160, 220) if k % 2 else (200, 210, 150))
        for i, (x, y) in enumerate(star_pos):
            big = (i + f) % 2 == 0
            if big:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    put(img, x + dx, y + dy, (150, 140, 70))
            put(img, x, y, (255, 235, 100))
        disk(img, 66, 2.5, 2.2, (255, 205, 50))
        disk(img, 67.3, 1.8, 1.6, (14, 28, 85))
        glow(img, 66, 2.5, 5, (120, 110, 50), 0.4)
        for x in range(W):  # hills
            h = 10 + int(1.5 * math.sin(x / 7) + 0.8 * math.sin(x / 3))
            for y in range(h, 16):
                put(img, x, y, (20, 35, 75) if y < 13 else (15, 25, 50))
        for i, x in enumerate(range(20, 64, 5)):  # village
            y = 12 + (i % 2)
            rect(img, x, y, x + 3, 15, (35, 45, 70))
            put(img, x + 1 + (i % 2), y + 1, (230, 190, 60))
        line(img, 48, 7, 48, 12, (30, 40, 65))
        put(img, 47, 11, (30, 40, 65))
        put(img, 49, 11, (30, 40, 65))
        cyp = [(6, 0, 1), (6, 1, 1), (5, 2, 2), (5, 3, 2), (5, 4, 3), (4, 5, 3), (4, 6, 4), (3, 7, 4), (3, 8, 5),
               (3, 9, 5), (2, 10, 6), (2, 11, 6), (2, 12, 7), (1, 13, 7), (1, 14, 8), (1, 15, 8)]
        for x0, y, w in cyp:
            for x in range(x0 + 17, x0 + 17 + w):
                put(img, x, y, (20, 40, 22) if (x + y + f) % 3 else (45, 75, 35))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- Sunflowers
def sunflowers(f: int = 0):
    img, _ = canvas()
    rect(img, 0, 0, 71, 11, (150, 128, 35))
    speckle(img, (0, 0, 71, 11), [(165, 140, 40), (140, 118, 30)], 0.25, 3)
    rect(img, 0, 12, 71, 15, (170, 102, 22))
    rect(img, 0, 12, 71, 12, (45, 75, 150))
    stems = (90, 120, 40)
    heads = [(36, 4, 2.6), (27, 3, 2.0), (45, 3, 2.0), (20, 7, 1.8), (52, 7, 1.8), (31, 8, 1.6), (41, 8, 1.6),
             (14, 4, 1.6), (58, 3, 1.6), (62, 9, 1.4), (10, 9, 1.4)]
    for cx, cy, _ in heads:
        line(img, cx, cy + 1, 36, 10, stems)
    for i, (cx, cy, r) in enumerate(heads):
        petal = (255, 205, 30) if i % 3 else (240, 140, 20)
        disk(img, cx, cy, r + 1.2, petal)
        for k in range(8):
            a = k * math.pi / 4 + i
            put(img, cx + (r + 1.6) * math.cos(a), cy + (r + 1.6) * math.sin(a), petal)
        disk(img, cx, cy, max(0.9, r - 0.6), (105, 65, 18))
        put(img, cx - 0.4, cy - 0.4, (150, 95, 30))
    poly(img, [(31, 11), (41, 11), (43, 13), (41, 15), (31, 15), (29, 13)], (235, 190, 60))  # vase
    rect(img, 29, 13, 43, 13, (40, 70, 160))
    rect(img, 31, 14, 41, 15, (205, 145, 40))
    rect(img, 33, 11, 39, 11, (250, 215, 90))
    a = f / 12 * 2 * math.pi  # a bee foraging in a figure of eight
    bx, by = 36 + 22 * math.sin(a), 5 + 3.5 * math.sin(2 * a)
    d = 1 if math.cos(a) > 0 else -1
    put(img, bx, by, (35, 25, 15))
    put(img, bx + d, by, (255, 225, 40))
    put(img, bx - d, by, (35, 25, 15))
    put(img, bx - (d if f % 2 else 0), by - 1, (235, 240, 250))
    return img


# --------------------------------------------------------------------------- The Scream
def scream(f: int = 0):
    img, _ = canvas()
    bands = [(240, 120, 30), (205, 55, 30), (240, 185, 60), (230, 95, 35)]
    for x in range(W):
        for y in range(0, 8):
            k = int((y + 1.2 * math.sin(x / 5 + y / 2 + f * 0.5)) // 2 + f // 3) % len(bands)
            put(img, x, y, bands[k])
    for x in range(W):
        top = 6 + int(1.2 * math.sin(x / 6))
        for y in range(top, 13):
            put(img, x, y, (30, 50, 110) if (y + int(math.sin(x / 3 + f * 0.6) * 2)) % 3 else (60, 90, 150))
    poly(img, [(0, 5), (12, 6), (18, 10), (0, 12)], (35, 80, 60))
    poly(img, [(0, 16), (0, 13), (72, 7), (72, 16)], (115, 72, 40))  # bridge deck
    for x in range(W):
        for y in range(H):
            if y > 13 - x / 12 + 1 and (x + 2 * y) % 5 == 0:
                put(img, x, y, (95, 58, 32))
    line(img, 0, 12, 72, 6, (190, 105, 50))  # railing
    line(img, 0, 13, 72, 7, (150, 80, 40))
    for x in range(4, 72, 7):
        put(img, x, 13 - x / 12 + 1, (150, 80, 40))
    for x0 in (60, 64):  # two walkers at the end of the bridge
        rect(img, x0, 4, x0 + 1, 7, (30, 30, 40))
        put(img, x0, 3, (30, 30, 40))
    img = mirror(img)  # the bridge runs away to the left, as in the painting
    fig = sheet()  # the subject, drawn apart and placed on a third
    body = [(29, 9, 4), (30, 10, 4), (30, 11, 4), (31, 12, 4), (31, 13, 4), (30, 14, 5), (29, 15, 6)]
    for x0, y, w in body:
        rect(fig, x0, y, x0 + w - 1, y, (35, 35, 45))
    ellipse(fig, 31.5, 5.5, 2.4, 3.2, (210, 200, 150))
    for y in range(4, 9):
        put(fig, 28, y, (190, 180, 135))
        put(fig, 35, y, (190, 180, 135))
    put(fig, 30, 5, (40, 40, 40))
    put(fig, 33, 5, (40, 40, 40))
    put(fig, 31, 7, (40, 40, 40))
    put(fig, 32, 7, (40, 40, 40))
    put(fig, 31, 8, (60, 55, 50))
    if f % 6 >= 3:  # the scream widens
        put(fig, 32, 8, (40, 40, 40))
        put(fig, 30, 7, (60, 55, 50))
    stamp(img, fig, 17)
    return img


# --------------------------------------------------------------------------- Girl with a Pearl Earring
PEARL_HOLDS = [10, 1, 1, 1, 8, 1, 6]


def pearl_earring(f: int = 0):
    img, _ = canvas((6, 6, 4))
    fig = sheet()  # the subject, drawn apart and placed on a third
    sprite(fig, [
        "....BBBBBB....",
        "...BBBBBBBBY..",
        "..BBBBBBBBBYY.",
        "..BBbbbbBBBYY.",
        "..Bsssss.BBYYY",
        "..sssssss.BYYy",
        ".wesssssssBYYy",
        ".ssssssssssYy.",
        "..sssssssss.Yy",
        "..ssllssssp.y.",
        "...sssssssq...",
        "....WWWWWW....",
        "..JJWWWWWWJJ..",
        ".JJJJJWWJJJJJ.",
        "JJJJJJJJJJJJJJ",
        "JJJJJJJJJJJJJJ",
    ], 29, 0, {
        "B": (40, 70, 170), "b": (25, 45, 120), "Y": (220, 180, 70), "y": (170, 130, 50),
        "s": (230, 200, 170), "e": (40, 30, 25), "w": (240, 240, 235), "l": (190, 60, 60),
        "p": (250, 250, 250), "q": (140, 140, 150), "W": (225, 225, 215), "J": (165, 125, 55),
    })
    for y in range(5, 11):  # shadow on the right cheek
        put(fig, 38, y, (195, 165, 135))
    put(fig, 33, 6, (40, 30, 25))
    put(fig, 32, 6, (240, 240, 235))
    put(fig, 36, 6, (60, 45, 35))
    put(fig, 34, 8, (200, 165, 135))
    if f in (1, 2, 3):  # the pearl catches the light
        put(fig, 39, 9, (255, 255, 255))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if f == 2 else ((1, -1), (-1, 1)):
            put(fig, 39 + dx, 9 + dy, (200, 200, 190))
    if f == 5:  # she blinks
        put(fig, 33, 6, (215, 185, 155))
        put(fig, 32, 6, (215, 185, 155))
    stamp(img, fig, 12)
    return img


# --------------------------------------------------------------------------- Impression, Sunrise
def impression_sunrise():
    frames = []
    for f in range(8):
        img, _ = canvas()
        vgrad(img, (55, 75, 95), (75, 85, 105), 0, 7)
        vgrad(img, (65, 80, 100), (40, 60, 85), 8, 15)
        for x in (4, 7, 9, 13, 16, 60, 63, 67):  # masts and cranes in the mist
            line(img, x, 2 + x % 3, x, 8, (85, 95, 115))
        line(img, 4, 3, 9, 3, (85, 95, 115))
        rect(img, 0, 6, 20, 8, (80, 90, 110))
        glow(img, 48, 4, 8, (160, 100, 80), 0.5)
        disk(img, 48, 4, 1.8, (255, 110, 30))
        rng = random.Random(f)
        for y in range(8, 16):
            for x in range(45, 52):
                if rng.random() < 0.35 - (y - 8) * 0.02:
                    put(img, x + rng.choice((-1, 0, 1)), y, (240, 110, 40) if rng.random() < 0.7 else (200, 80, 40))
            put(img, 48 + rng.choice((-1, 0, 1)), y, (255, 130, 50))
        for x in range(0, 72, 3):  # ripples
            put(img, (x + f) % 72, 10 + x % 5, (90, 105, 125))
        bx = 19 + (f // 2) - (2 if f >= 6 else 0)  # the fisherman's boat barely moves
        boat = [(bx, 12, 7), (bx + 1, 13, 5)]
        for x0, y, w in boat:
            rect(img, x0, y, x0 + w, y, (20, 25, 35))
        line(img, bx + 3, 9 + (f % 2), bx + 3, 11, (20, 25, 35))
        put(img, bx + 4, 10, (20, 25, 35))
        rect(img, 58, 10, 62, 10, (30, 35, 45))
        put(img, 60, 9, (30, 35, 45))
        rect(img, 66, 12, 68, 12, (35, 40, 50))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- The Japanese Footbridge
def japanese_bridge(f: int = 0):
    img, _ = canvas((12, 40, 18))
    speckle(img, (0, 0, 71, 15), [(25, 70, 30), (40, 95, 35), (20, 55, 25), (60, 115, 45)], 0.55, 7)
    for x in range(2, 72, 5):  # weeping willow
        for y in range(0, 3 + x % 3):
            put(img, x, y, (80, 130, 55))
    rect(img, 0, 10, 71, 15, (20, 60, 60))
    speckle(img, (0, 10, 71, 15), [(30, 80, 75), (25, 70, 70), (60, 120, 110)], 0.4, 8 + f)
    rng = random.Random(9)
    for _ in range(14):  # water lilies
        cx, cy = rng.randint(1, 70), rng.randint(11, 15)
        ellipse(img, cx, cy, 2, 0.6, (80, 150, 60))
        if rng.random() < 0.6:
            col = (240, 150, 170) if rng.random() < 0.6 else (240, 240, 225)
            put(img, cx, cy, col if (cx + f) % 4 else lerp(col, (255, 255, 255), 0.6))

    def arc(x):
        return 9 - 6 * math.sin(math.pi * (x - 4) / 64)

    for x in range(4, 69):
        y = arc(x)
        put(img, x, y, (185, 230, 150))
        put(img, x, y + 1, (150, 205, 120))
        put(img, x, y + 3, (175, 225, 140))
        put(img, x, y + 4, (120, 175, 95))
        if x % 4 == 0:
            put(img, x, y + 2, (150, 205, 120))
    for x in (4, 5, 67, 68):
        line(img, x, 9, x, 14, (130, 185, 105))
    return img


# --------------------------------------------------------------------------- Water Lilies (Orangerie)
NYMPH_W = 96  # the canvas runs right round the room: it joins up with itself


def water_lilies_canvas(v: int):
    img = big(NYMPH_W, H)
    tau = 2 * math.pi / NYMPH_W
    for y in range(H):
        for x in range(NYMPH_W):
            w = math.sin(x * tau * 3 + y / 3) + math.sin(x * tau * 5 - y / 2)
            put(img, x, y, lerp((35, 55, 110), (70, 90, 150), (w + 2) / 4 * 0.8 + y / H * 0.1))
    rng = random.Random(4)

    def wrap_ellipse(cx, cy, rx, ry, c):
        for dx in (-NYMPH_W, 0, NYMPH_W):
            ellipse(img, cx + dx, cy, rx, ry, c)

    for _ in range(9):  # pink and white cloud reflections
        wrap_ellipse(rng.randint(0, NYMPH_W), rng.randint(2, 12), rng.randint(4, 8), 1.2,
                     rng.choice([(120, 120, 175), (150, 130, 170), (110, 130, 175)]))
    for x in range(0, NYMPH_W, 8):  # willow reflections
        for y in range(0, rng.randint(5, 10)):
            if (x + y) % 2:
                put(img, x + (y % 3 == 0), y, (35, 75, 62))
    for k in range(10):
        cx, cy = k * NYMPH_W // 10 + rng.randint(0, 5), rng.randint(3, 13)
        for _ in range(4):
            ox, oy = rng.randint(-5, 5), rng.randint(-1, 1)
            wrap_ellipse(cx + ox, cy + oy, 2.2, 0.7, (60, 120, 60))
            put(img, (cx + ox + 1) % NYMPH_W, cy + oy, (110, 170, 80))
        flower = [(245, 170, 190), (250, 230, 240), (250, 220, 120)][k % 3]
        put(img, cx % NYMPH_W, cy, flower)
        put(img, (cx + 1) % NYMPH_W, cy, (255, 245, 250) if v == k % 2 else flower)
    return img


def water_lilies():
    return scroll(water_lilies_canvas, axis="x", wrap=True, variants=2, every=6)


# --------------------------------------------------------------------------- Liberty Leading the People
def liberty_leading(f: int = 0):
    img, _ = canvas()
    vgrad(img, (130, 110, 75), (85, 75, 55), 0, 15)
    speckle(img, (0, 0, 71, 12), [(150, 130, 90), (110, 95, 70), (165, 145, 105)], 0.25, 11 + f)
    for x0 in (60, 64):  # towers of Notre-Dame in the smoke
        rect(img, x0, 7, x0 + 2, 11, (115, 110, 95))
    fig = sheet()  # the subject, drawn apart and placed on a third
    for x in range(34, 44):  # the flag snaps in the wind
        c = (35, 60, 150) if x < 37 else (230, 225, 215) if x < 40 else (200, 40, 35)
        dy = round(0.9 * math.sin((x - 34) / 2.2 - f * 1.3) * (x - 33) / 9)
        for y in range(0, 5):
            put(fig, x, y + dy, c)
    line(fig, 33, 0, 35, 9, (60, 45, 30))
    put(fig, 36, 5, (200, 40, 35))  # Phrygian cap
    sprite(fig, [
        ".rr...",
        ".ss...",
        "yyyyy.",
        "ysyyyy",
        "yyyyyy",
        ".yyyyy",
        ".yyyy.",
        ".yy.yy",
        ".y...y",
    ], 35, 6, {"r": (200, 40, 35), "s": (225, 195, 160), "y": (215, 190, 120)})
    line(fig, 41, 8, 45, 11, (60, 50, 40))  # musket
    sprite(fig, [
        ".kk.",
        "kkkk",
        ".ss.",
        "wwww",
        "wkkw",
        "kkkk",
        "k..k",
        "k..k",
    ], 25, 7, {"k": (30, 28, 25), "s": (210, 180, 150), "w": (220, 215, 200)})
    sprite(fig, [
        ".s.",
        "bbb",
        "byb",
        "bbb",
        "b.b",
    ], 46, 10, {"s": (225, 195, 160), "b": (50, 60, 110), "y": (220, 190, 80)})
    rect(fig, 18, 14, 50, 15, (55, 45, 35))
    for x, c in ((22, (200, 190, 175)), (30, (150, 40, 35)), (42, (60, 70, 120)), (48, (200, 190, 175))):
        rect(fig, x, 14, x + 3, 14, c)
    stamp(img, fig, 9)
    return img


# --------------------------------------------------------------------------- The Birth of Venus
def birth_venus(f: int = 0):
    img, _ = canvas()
    vgrad(img, (150, 185, 180), (120, 165, 160), 0, 7)
    vgrad(img, (100, 160, 150), (70, 130, 125), 8, 15)
    for x in range((f % 3) * 2, 70, 6):  # small V-shaped waves
        y = 9 + (x * 7) % 6
        put(img, x, y, (190, 220, 210))
        put(img, x + 1, y + 1, (190, 220, 210))
        put(img, x + 2, y, (190, 220, 210))
    poly(img, [(62, 6), (72, 4), (72, 15), (64, 15)], (60, 100, 55))  # shore and trees
    speckle(img, (63, 3, 71, 9), [(40, 80, 40), (70, 110, 60)], 0.6, 2)
    poly(img, [(31, 15), (36, 11), (42, 15)], (225, 195, 170))  # shell
    for x in range(32, 42, 2):
        line(img, 36, 11, x, 15, (190, 150, 130))
    sprite(img, [
        "..gg..",
        ".gssg.",
        "gssssg",
        "gsssg.",
        "g.ssg.",
        "g.sss.",
        "gssss.",
        "g.ss..",
        "..ss..",
        "..s.s.",
    ], 34, 1, {"g": (215, 150, 55), "s": (240, 212, 185)})
    sprite(img, [  # Zephyr and Aura
        "...ss..ss..",
        "..bbbsssbb.",
        ".bbbbbbbbbb",
        "bbbbbbbbbb.",
        ".bbbbbbb...",
        "..bb.bb....",
    ], 10, 2, {"s": (225, 190, 160), "b": (70, 120, 120)})
    for k, (x, y) in enumerate(((22, 4), (24, 6), (26, 3), (28, 5))):  # roses carried by the wind
        t = (f + k * 2) % 8
        put(img, x + t, y + (t // 3), (230, 160, 170))
    sprite(img, [
        ".s..",
        "wwr.",
        "wwrr",
        "wwrr",
        "wwrr",
        "ww.r",
        "ww..",
        "ww..",
        "w.w.",
    ], 49, 5, {"s": (225, 195, 160), "w": (235, 235, 220), "r": (190, 60, 70)})
    return img


ARTS = [
    Art("great_wave", great_wave, fps=8, cat="print", pan=True),
    Art("mona_lisa", anime(mona_lisa, len(MONA_GAZE), MONA_HOLDS), fps=4, focus=(24, 4)),
    Art("mona_lisa_closeup", anime(mona_lisa_closeup, len(MONA_CLOSE), [t for _, _, t in MONA_CLOSE]), fps=4,
        focus=(48, 7)),
    Art("raft_medusa", anime(raft_medusa, 6),
        fps=3, focus=(47, 2)),
    Art("starry_night", starry_night, fps=3, focus=(24, 8)),
    Art("sunflowers", anime(sunflowers, 12), fps=6, allover=True),
    Art("scream", anime(scream, 6), fps=4, focus=(48, 6)),
    Art("pearl_earring", anime(pearl_earring, len(PEARL_HOLDS), PEARL_HOLDS), fps=4, focus=(48, 7)),
    Art("impression_sunrise", impression_sunrise, fps=3, focus=(48, 4)),
    Art("japanese_bridge", anime(japanese_bridge, 4), fps=3, centered=True),
    Art("water_lilies", water_lilies, fps=5, pan=True),
    Art("liberty_leading", anime(liberty_leading, 6), fps=4, focus=(47, 6)),
    Art("birth_venus", anime(birth_venus, 8),
        fps=4, centered=True),
]
