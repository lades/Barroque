"""Room 4 - views: a tribute, landscapes and places."""

from __future__ import annotations

import math
import random

from ..draw import (anime, Art, canvas, disk, ellipse, get, glow, H, lerp, line, poly, put, rect, sheet,
                    speckle, sprite, stamp, stars, vgrad, W)


# --------------------------------------------------------------------------- Tribute to Jean Moulin
def jean_moulin(f: int = 0):
    img, _ = canvas()
    vgrad(img, (18, 22, 40), (8, 10, 20))
    for y in range(H):  # tricolour bands, very subdued, rippling
        for x in range(54, 72):
            c = (25, 35, 80) if x < 60 else (55, 55, 60) if x < 66 else (80, 25, 25)
            k = 0.75 + 0.25 * math.sin((x - 54) / 3 + y / 5 - f * 1.1)
            put(img, x, y, tuple(int(v * k) for v in c))
    red = (190, 35, 35)  # cross of Lorraine
    line(img, 12, 1, 12, 14, red)
    line(img, 13, 1, 13, 14, red)
    line(img, 10, 4, 15, 4, red)
    line(img, 8, 7, 17, 7, red)
    sprite(img, [  # silhouette: felt hat, scarf, turned-up collar
        "....kkkkk....",
        "...kkkkkkk...",
        ".kkkkkkkkkkk.",
        "....sssss....",
        "....ssess....",
        "....sssss....",
        "...wwwwwww...",
        "..cwwwwwwwc..",
        ".cccwwwwcccc.",
        "ccccwwwccccc.",
        "cccccwwcccccc",
        "ccccccccccccc",
        "ccccccccccccc",
        "ccccccccccccc",
        "ccccccccccccc",
        "ccccccccccccc",
    ], 29, 0, {"k": (30, 30, 34), "s": (150, 125, 100), "e": (60, 45, 35), "w": (190, 190, 185),
               "c": (45, 42, 40)})
    put(img, 33, 4, (60, 45, 35))
    put(img, 36, 4, (60, 45, 35))
    tail = [[(39, 8), (40, 9)], [(39, 8), (40, 8), (41, 9)], [(39, 9), (40, 10)], [(39, 8), (40, 7)]][f % 4]
    for x, y in tail:  # the end of the scarf lifted by the wind
        put(img, x, y, (190, 190, 185))
    return img


# --------------------------------------------------------------------------- Geyser (Strokkur)
def geyser():
    frames, holds = [], []
    heights = [0, 1, 3, 7, 12, 15, 15, 13, 10, 7, 4, 2]
    for f, h in enumerate(heights):
        img, _ = canvas()
        vgrad(img, (110, 150, 200), (175, 195, 210), 0, 10)
        for x in range(W):  # mountains
            top = 7 + int(1.5 * math.sin(x / 9) + math.sin(x / 4))
            for y in range(top, 11):
                put(img, x, y, (85, 95, 105))
        vgrad(img, (80, 75, 60), (55, 50, 40), 11, 15)
        speckle(img, (0, 11, 71, 15), [(100, 90, 70), (60, 70, 50)], 0.3, 3)
        fig = sheet()  # the subject, drawn apart and placed on a third
        ellipse(fig, 36, 13, 6, 1.3, (60, 150, 170))
        if h == 0:
            ellipse(fig, 36, 12.5, 3, 1, (120, 200, 220))  # turquoise bubble swelling
        else:
            top = 13 - h
            for y in range(max(0, top), 13):
                w = 1 + (13 - y) // 4 + (1 if f >= 7 else 0)
                for x in range(36 - w, 37 + w):
                    put(fig, x, y, (235, 240, 245) if (x + y + f) % 3 else (200, 215, 225))
            if f >= 6:  # fallout and steam
                rng = random.Random(f)
                for _ in range(10 + f):
                    put(fig, 36 + rng.randint(-9, 9), rng.randint(max(0, top), 12), (215, 225, 230))
        stamp(img, fig, -12)
        frames.append(img)
        holds.append(4 if h == 0 else 1)
    return frames, holds


# --------------------------------------------------------------------------- Northern lights
def aurora():
    frames = []
    for f in range(8):
        img, _ = canvas((5, 8, 25))
        stars(img, 24, 7, 9)
        for x in range(W):
            base = 5 + 2.5 * math.sin(x / 9 + f * 0.5) + math.sin(x / 4 - f * 0.3)
            for k in range(6):
                y = base - k
                c = lerp((60, 230, 140), (120, 60, 200), k / 6)
                put(img, x, y, lerp(get(img, x, y), c, 0.85 - k * 0.12))
        for x in range(W):
            top = 10 + int(1.3 * math.sin(x / 6) + math.sin(x / 2.6))
            for y in range(top, 13):
                put(img, x, y, (200, 210, 225) if y == top else (60, 70, 90))
        vgrad(img, (10, 20, 35), (5, 10, 20), 13, 15)
        for x in range(W):  # reflection in the lake
            if get(img, x, 6)[1] > 120 and x % 2:
                put(img, x, 14, (40, 140, 90))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- Eiffel Tower at sunset
def eiffel_tower(f: int = 0):
    img, _ = canvas()
    vgrad(img, (60, 50, 110), (240, 130, 60), 0, 13)
    glow(img, 50, 12, 10, (255, 180, 80), 0.8, 0.6)
    rect(img, 0, 13, 71, 15, (25, 25, 35))
    for x in range(0, 72, 3):  # Paris rooftops
        rect(img, x, 12 - (x * 7) % 3, x + 2, 13, (30, 30, 42))
    fig = sheet()  # the subject, drawn apart and placed on a third
    k = (35, 30, 40)
    line(fig, 36, 0, 36, 2, k)
    poly(fig, [(35, 2), (37, 2), (38, 6), (34, 6)], k)
    poly(fig, [(33, 6), (39, 6), (42, 11), (30, 11)], k)
    poly(fig, [(29, 11), (43, 11), (46, 15), (26, 15)], k)
    poly(fig, [(31, 15), (36, 12), (41, 15)], lerp((240, 130, 60), (25, 25, 35), 0.6))  # arch
    for y in (6, 11):
        line(fig, 29 if y == 11 else 33, y, 43 if y == 11 else 39, y, (70, 60, 70))
    if f >= 2:  # on the hour, it sparkles
        rng = random.Random(f)
        for _ in range(14):
            y = rng.randint(1, 14)
            half = 0.5 + y * 0.6
            x = 36 + rng.uniform(-half, half)
            if fig.getpixel((round(x), y))[3]:  # only on the tower itself
                put(fig, x, y, (255, 250, 220))
    put(fig, 36, 0, (255, 230, 120) if f % 2 else (120, 100, 80))  # the beacon at the top
    stamp(img, fig, -12)
    return img


# --------------------------------------------------------------------------- Mont-Saint-Michel
TIDE = [0, 0, 1, 2, 3, 4, 5, 5, 4, 3, 2, 1]
TIDE_HOLDS = [10, 4, 2, 2, 2, 2, 12, 4, 2, 2, 2, 2]


def mont_saint_michel(f: int = 0):
    img, _ = canvas()
    vgrad(img, (120, 140, 190), (230, 190, 150), 0, 10)
    vgrad(img, (150, 150, 160), (100, 110, 125), 11, 15)
    for x in range(0, 72, 4):  # reflections on the sand
        put(img, x + (x // 4) % 2, 12 + (x * 3) % 4, (190, 180, 175))
    level = 16 - TIDE[f]  # the sea comes in
    for y in range(level, 16):
        for x in range(W):
            put(img, x, y, (70, 100, 140) if (x + y + f) % 5 else (150, 175, 200))
    fig = sheet()  # the subject, drawn apart and placed on a third
    poly(fig, [(22, 12), (28, 9), (33, 7), (40, 7), (45, 9), (52, 12)], (95, 90, 85))  # rock and ramparts
    rect(fig, 22, 11, 52, 12, (110, 105, 95))
    for x in range(24, 51, 3):
        put(fig, x, 10, (130, 125, 115))
    rect(fig, 33, 4, 41, 7, (120, 115, 105))  # abbey
    rect(fig, 35, 2, 38, 4, (130, 125, 115))
    line(fig, 36, 0, 36, 2, (110, 105, 100))
    put(fig, 36, 0, (240, 200, 70))  # the golden archangel
    for x in range(34, 41, 2):
        put(fig, x, 5, (70, 70, 80))
    stamp(img, fig, 11)
    return img


# --------------------------------------------------------------------------- Lighthouse in the storm
def lighthouse():
    frames = []
    for f in range(8):
        img, _ = canvas((10, 14, 30))
        vgrad(img, (12, 16, 36), (25, 32, 55), 0, 11)
        poly(img, [(13, 16), (17, 12), (29, 11), (35, 16)], (40, 40, 45))  # rock
        rect(img, 22, 3, 25, 11, (220, 220, 215))  # tower
        for y in (4, 7, 10):
            rect(img, 22, y, 25, y, (200, 40, 40))
        rect(img, 21, 2, 26, 2, (60, 60, 60))
        rect(img, 22, 1, 25, 1, (250, 230, 120))
        put(img, 23, 0, (60, 60, 60))
        put(img, 24, 0, (60, 60, 60))
        dx = math.cos(f / 8 * 2 * math.pi)
        if abs(dx) > 0.2:  # sweeping beam (foreshortened when it points at us)
            side = 1 if dx > 0 else -1
            length = 48 * abs(dx)
            for d in range(2, int(length)):
                half = 0.5 + d * 0.11
                x = 24 + side * d if side > 0 else 23 - d
                for yy in range(int(round(1 - half)), int(round(1 + half)) + 1):
                    put(img, x, yy, lerp(get(img, x, yy), (250, 240, 160), 0.85 * (1 - d / length) + 0.1))
        for x in range(W):  # waves
            y = 12 + 1.5 * math.sin(x / 4 + f * 0.8)
            for yy in range(int(y), 16):
                if get(img, x, yy) != (40, 40, 45):
                    put(img, x, yy, (20, 50, 90) if yy > y + 1 else (220, 230, 240))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- Chateau de Chambord
def chambord(f: int = 0):
    img, _ = canvas()
    vgrad(img, (100, 150, 210), (170, 200, 225), 0, 9)
    for cx, cy, rx in ((8, 2, 5), (50, 1, 6), (68, 3, 4)):  # passing clouds
        ellipse(img, (cx + f) % 80 - 4, cy, rx, 0.9, (225, 232, 240))
    rect(img, 0, 10, 71, 11, (60, 110, 50))
    vgrad(img, (70, 110, 150), (45, 80, 115), 12, 15)
    wall = (220, 210, 185)
    rect(img, 10, 6, 62, 10, wall)
    for x0 in (8, 26, 44, 60):  # round towers
        rect(img, x0, 4, x0 + 4, 10, wall)
        poly(img, [(x0 - 1, 4), (x0 + 2, 1), (x0 + 5, 4)], (70, 75, 95))
    rect(img, 32, 2, 39, 6, wall)  # keep and lantern
    poly(img, [(31, 3), (35.5, 0), (40, 3)], (70, 75, 95))
    for x in (14, 19, 22, 49, 53, 56):  # chimneys and dormers
        rect(img, x, 4, x + 1, 6, (200, 190, 165))
        put(img, x, 3, (70, 75, 95))
    for x in range(12, 62, 3):
        put(img, x, 8, (80, 80, 95))
    put(img, 36, 0, (90, 80, 70))  # mast and flag on the lantern
    for k in range(3):
        put(img, 37 + k, 0 + (k + f) % 2 * (k > 0), (40, 60, 160) if k == 0 else (230, 230, 230) if k == 1 else (200, 40, 40))
    for y in range(12, 16):  # rippling reflection in the Cosson
        for x in range(10, 63):
            src = get(img, x + round(math.sin(y + f) * 0.6), 20 - y)
            if (x + y + f) % 2:
                put(img, x, y, lerp(src, (45, 80, 115), 0.55))
    return img


# --------------------------------------------------------------------------- Lavender field
def lavender(f: int = 0):
    img, _ = canvas()
    vgrad(img, (250, 190, 110), (230, 150, 120), 0, 6)
    for x in range(W):  # hills
        top = 5 + int(math.sin(x / 10) * 1.5)
        for y in range(top, 8):
            put(img, x, y, (120, 110, 130))
    rect(img, 50, 4, 56, 7, (215, 185, 140))  # Provencal farmhouse
    poly(img, [(49, 4), (53, 2), (57, 4)], (190, 90, 60))
    put(img, 52, 5, (90, 70, 60))
    ellipse(img, 20, 4, 3, 2.5, (60, 90, 50))  # tree
    line(img, 20, 6, 20, 8, (70, 55, 40))
    for y in range(8, 16):  # rows of lavender running to the horizon
        for x in range(W):
            u = (x - 36) / (y - 6.2)
            purple = math.floor(u * 1.4) % 2 == 0
            shade = (y - 8) / 7
            gust = 0.25 * (1 + math.sin(x / 6 - f * 1.0 + y / 3))  # the mistral blows through
            c = lerp((120, 80, 175), (150, 95, 205), shade) if purple else lerp((70, 95, 50), (90, 120, 60), shade)
            put(img, x, y, lerp(c, (200, 170, 230) if purple else c, gust * 0.5))
    a = f / 8 * 2 * math.pi  # a butterfly
    bx, by = 30 + 10 * math.cos(a), 8 + 2 * math.sin(2 * a)
    put(img, bx, by, (250, 240, 120))
    put(img, bx + (1 if f % 2 else -1), by - (f % 2), (250, 240, 120))
    return img


# --------------------------------------------------------------------------- Hot-air balloons
def balloons():
    frames = []
    balloons = [(12, 5, (230, 60, 50), (250, 210, 60)), (30, 2, (60, 120, 220), (240, 240, 240)),
                (47, 6, (240, 150, 40), (200, 50, 120)), (62, 3, (80, 190, 90), (250, 230, 80))]
    for f in range(8):
        img, _ = canvas()
        vgrad(img, (120, 170, 230), (190, 215, 235), 0, 12)
        for x in range(W):
            top = 12 + int(math.sin(x / 8) + 0.6 * math.sin(x / 3))
            for y in range(top, 16):
                put(img, x, y, (70, 120, 55) if (x // 6 + y) % 2 else (95, 140, 65))
        for i, (bx, by, c1, c2) in enumerate(balloons):
            y = by + round(math.sin((f + i * 2) / 8 * 2 * math.pi) * 1)
            x = bx + f // 4
            ellipse(img, x, y + 1.8, 2.6, 2.4, c1)
            for dy in range(0, 5):
                put(img, x, y + dy, c2)
            put(img, x - 1, y + 4.5, (90, 70, 50))
            put(img, x + 1, y + 4.5, (90, 70, 50))
            rect(img, x - 1, y + 5, x + 1, y + 6, (140, 100, 60))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- Rocket launch
def rocket():
    frames, holds = [], []
    for f in range(14):
        img, _ = canvas()
        vgrad(img, (20, 30, 70), (230, 140, 80), 0, 15)
        stars(img, 10, 3, 5)
        rect(img, 58, 4, 59, 15, (90, 90, 100))  # launch tower
        for y in range(5, 15, 2):
            line(img, 58, y, 61, y + 1, (90, 90, 100))
        rect(img, 38, 15, 68, 15, (60, 60, 70))
        lift = 0 if f < 3 else (f - 3) ** 2 // 2
        top = 3 - lift
        sprite(img, [
            "..w..",
            ".www.",
            ".wbw.",
            ".www.",
            ".www.",
            ".www.",
            ".www.",
            ".www.",
            "rwwwr",
            "r...r",
        ], 46, top, {"w": (235, 235, 235), "b": (60, 120, 220), "r": (200, 50, 40)})
        rng = random.Random(f)
        flame_top = top + 10
        for k in range(0, 3 + min(f, 8)):
            y = flame_top + k
            for dx in range(-1 - k // 3, 2 + k // 3):
                if y < 16 and rng.random() < 0.85:
                    put(img, 48 + dx, y, (255, 230, 120) if k < 2 else (255, 140, 40) if k < 4 else (220, 70, 30))
        if f >= 2:  # clouds of smoke on the ground
            for _ in range(20 + f * 3):
                x = 48 + rng.randint(-6 - f, 6 + f)
                put(img, x, rng.randint(12, 15), rng.choice([(220, 220, 220), (180, 180, 185), (200, 195, 190)]))
        frames.append(img)
        holds.append(4 if f == 0 else 1)
    return frames, holds


# --------------------------------------------------------------------------- Saturn
def saturn(f: int = 0):
    img, _ = canvas()
    stars(img, 40, 11, 15)
    for y in range(H):  # rings, far side
        for x in range(W):
            d = ((x - 46) / 22) ** 2 + ((y - 8) / 3.2) ** 2
            if 0.55 < d < 1.0 and y < 8:
                put(img, x, y, (170, 150, 110) if d < 0.8 else (130, 115, 90))
    for y in range(H):  # planet
        for x in range(W):
            d = math.hypot((x - 46) / 1.0, (y - 8) / 0.92)
            if d <= 6.2:
                band = int((y + 0.3 * math.sin(x / 2)) % 4)
                c = [(220, 190, 130), (200, 160, 100), (230, 205, 150), (185, 145, 95)][band]
                put(img, x, y, lerp(c, (60, 45, 30), max(0, (x - 46) / 9)))
    for y in range(H):  # rings, near side
        for x in range(W):
            d = ((x - 46) / 22) ** 2 + ((y - 8) / 3.2) ** 2
            if 0.55 < d < 1.0 and y >= 8:
                put(img, x, y, (190, 170, 125) if d < 0.8 else (140, 125, 95))
    for k, (r, speed, c) in enumerate(((28, 1, (200, 190, 170)), (33, -1, (170, 180, 200)))):  # Titan and Rhea
        a = (f * speed / 8 + k * 0.4) * 2 * math.pi
        x, y = 46 + r * math.cos(a), 8 + 4.5 * math.sin(a)
        if math.sin(a) > -0.3 or abs(x - 46) > 7:
            put(img, x, y, c)
    rng = random.Random(f)
    for _ in range(5):  # ring dust
        a = rng.uniform(0, 2 * math.pi)
        put(img, 46 + 19 * math.cos(a), 8 + 2.7 * math.sin(a), (235, 225, 190))
    return img


# --------------------------------------------------------------------------- Humpback whale
WHALE_TAIL = [9, 7, 4, 1, 0, 0, 1, 3, 6, 9, 9, 9]  # downward offset of the tail (9 = under water)
WHALE_HOLDS = [6, 2, 2, 2, 8, 2, 2, 2, 2, 2, 3, 6]


def whale(f: int = 0):
    img, _ = canvas()
    vgrad(img, (230, 160, 110), (120, 130, 170), 0, 8)
    glow(img, 15, 8, 10, (255, 200, 120), 0.7, 0.5)
    tail = [
        "bb..............bb",
        ".bbb..........bbb.",
        "..bbbbb....bbbbb..",
        "...bbbbbbbbbbbb...",
        ".....bbbbbbbb.....",
        ".......bbbb.......",
        "........bb........",
        "........bb........",
        ".......bbbb.......",
    ]
    dy = WHALE_TAIL[f]
    if dy < 9:  # the tail rises, then dives again
        sprite(img, tail, 40, 1 + dy, {"b": (35, 40, 55)})
    vgrad(img, (50, 80, 120), (20, 40, 70), 9, 15)
    for x in range(0, 72, 3):
        put(img, x + (x // 3 + f) % 2, 10 + (x * 5) % 5, (90, 120, 160))
    if dy <= 1:  # drops falling from the fluke
        for x, y in ((40, 2), (42, 4), (57, 2), (55, 5), (43, 6)):
            put(img, x, y + 1 + (f % 2) * 2, (200, 220, 240))
    if 0 < dy < 9 or f == 9:
        rect(img, 44 - (f % 3), 9, 54 + (f % 3), 9, (220, 230, 240))  # eddies
    if f in (10, 11):  # the blow, further off
        for k in range(4 if f == 10 else 6):
            put(img, 26 + (k % 3) - 1, 8 - k, (220, 230, 240))
    return img


# --------------------------------------------------------------------------- Pyramids of Giza
def pyramids(f: int = 0):
    img, _ = canvas()
    vgrad(img, (250, 170, 80), (250, 220, 150), 0, 15)
    disk(img, 58, 4, 2.2, (255, 240, 200))
    glow(img, 58, 4, 7, (255, 230, 170), 0.5)
    for cx, h, c in ((22, 3, (205, 155, 90)), (40, 5, (215, 165, 100)), (54, 8, (195, 145, 85))):
        half = 12 - h
        poly(img, [(cx - half, 12), (cx, h), (cx + half, 12)], c)
        poly(img, [(cx, h), (cx + half, 12), (cx, 12)], lerp(c, (120, 80, 50), 0.4))
    for x in range(W):
        top = 12 + int(math.sin(x / 7))
        for y in range(top, 16):
            put(img, x, y, (230, 190, 120) if y == top else (215, 170, 100))
    legs = ["k.k.k.k.", ".k.k.k.k", "k..kk..k", ".kk..kk."][f % 4]
    for i, x0 in enumerate((4, 13)):  # two camels walking (on the spot: they have time)
        sprite(img, [
            "......k.",
            ".kk..kk.",
            "kkkkkk..",
            "kkkkkk..",
            legs if i == 0 else legs[::-1],
        ], x0, 9 + (f + i) % 2 * 0, {"k": (70, 45, 30)})
    for y in range(10, 12):  # hot air shimmering above the sand
        for x in range(28, 70, 5):
            if (x + f) % 3 == 0:
                put(img, x + (f % 2), y, lerp(get(img, x, y), (255, 235, 190), 0.4))
    return img


# --------------------------------------------------------------------------- Icelandic volcano
def volcano():
    frames = []
    for f in range(6):
        img, _ = canvas((15, 10, 20))
        glow(img, 46, 6, 22, (120, 30, 20), 0.8, 0.5)
        stars(img, 10, 13, 4)
        poly(img, [(14, 16), (38, 7), (54, 7), (78, 16)], (35, 25, 25))
        rect(img, 39, 7, 53, 7, (255, 120, 30))
        rng = random.Random(f)
        for _ in range(40):  # lava fountain
            x = 46 + rng.gauss(0, 3)
            y = 6 - abs(rng.gauss(0, 3)) - (f % 3)
            put(img, x, y, rng.choice([(255, 200, 60), (255, 120, 30), (230, 60, 20)]))
        for k in range(10):  # lava flow
            x = 43 - k * 1.5 + math.sin(k + f) * 0.6
            put(img, x, 8 + k * 0.8, (255, 100 - k * 5, 20))
            put(img, x + 1, 8 + k * 0.8, (200, 50, 15))
        for x in range(40, 54, 2):  # smoke
            put(img, x + f % 2, 1, (70, 60, 65))
            put(img, x + 1, 0, (55, 50, 55))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- Steam train on the viaduct
def steam_train():
    frames = []
    for f in range(6):
        img, _ = canvas()
        vgrad(img, (130, 175, 220), (200, 215, 225), 0, 10)
        vgrad(img, (70, 120, 60), (50, 90, 45), 11, 15)
        rect(img, 0, 7, 71, 8, (150, 125, 100))  # viaduct
        for x0 in range(2, 72, 9):
            rect(img, x0, 9, x0 + 1, 15, (150, 125, 100))
            rect(img, x0 + 2, 9, x0 + 7, 9, (150, 125, 100))
        sprite(img, [  # locomotive and carriages
            "..k................................",
            ".kkk...kkkk.........................",
            ".kkk..kkkkk..rrrrrrr..ggggggg..ggggggg",
            "kkkkkkkkkkk..rrrrrrr..ggggggg..ggggggg",
            "kkkkkkkkkkkkkrrrrrrrkkgggggggkkggggggg",
            ".o.o..o.o.....o...o....o...o....o...o.",
        ], 8, 1, {"k": (30, 30, 35), "r": (150, 40, 35), "g": (40, 90, 60), "o": (90, 90, 95)})
        put(img, 18, 4, (250, 220, 120))
        for k in range(6):  # plume of smoke
            x = 10 + (k * 4 + f * 2) % 26
            y = 1 - (k % 3) + (1 if k > 3 else 0)
            for dx, dy in ((0, 0), (1, 0), (0, -1), (1, -1)):
                put(img, x + dx, y + dy, (235, 235, 235) if k < 3 else (200, 200, 205))
        frames.append(img)
    return frames


# --------------------------------------------------------------------------- The Loire at sunset
def loire(f: int = 0):
    img, _ = canvas()
    vgrad(img, (80, 70, 130), (250, 160, 90), 0, 6)
    disk(img, 44, 5, 1.6, (255, 225, 150))
    glow(img, 44, 5, 9, (255, 200, 120), 0.7, 0.6)
    for x in range(W):  # wooded bank
        top = 5 + int(math.sin(x / 5) + 0.5 * math.sin(x / 2))
        for y in range(top, 8):
            put(img, x, y, (35, 40, 45))
    vgrad(img, (215, 145, 105), (65, 60, 105), 8, 15)  # the water takes on the colours of the sky
    for x in range(0, 72, 5):
        put(img, x + (x // 5) % 3, 10 + (x * 3) % 5, (230, 170, 125))
    for y in range(8, 16, 1):  # glittering reflection of the sun
        for x in range(43 - (y - 8) // 3, 46 + (y - 8) // 3):
            if (x * 3 + y + f) % 4:
                put(img, x, y, (255, 205, 140))
    for cx, cy, rx in ((14, 11, 9), (61, 13, 7)):  # sandbanks
        ellipse(img, cx, cy, rx, 0.8, (205, 175, 130))
    sprite(img, ["....k.", "....k.", "kkkkkk", ".kkkk."], 26, 8, {"k": (30, 28, 35)})  # flat-bottomed boat
    for x in range(0, 72, 3):  # reeds
        put(img, x, 15, (40, 45, 35))
    hx = 70 - f * 5  # a heron crosses the sky
    if 0 <= hx < 72:
        line(img, hx, 2, hx + 3, 2, (40, 35, 45))
        put(img, hx + 1, 1 + f % 2, (40, 35, 45))
        put(img, hx + 2, 1 + f % 2, (40, 35, 45))
    return img


ARTS = [
    Art("jean_moulin", anime(jean_moulin, 8), fps=4, cat="tribute", centered=True),
    Art("geyser", geyser, fps=6, cat="nature", focus=(24, 7)),
    Art("aurora", aurora, fps=4, cat="nature", allover=True),
    Art("eiffel_tower", anime(eiffel_tower, 8), fps=5,
        cat="monument", focus=(24, 7)),
    Art("mont_saint_michel", anime(mont_saint_michel, len(TIDE), TIDE_HOLDS), fps=3, cat="monument", focus=(47, 6)),
    Art("lighthouse", lighthouse, fps=6, cat="monument", focus=(24, 5)),
    Art("chambord", anime(chambord, 8),
        fps=3, cat="monument", centered=True),
    Art("lavender", anime(lavender, 8),
        fps=4, cat="nature", focus=(52, 5)),
    Art("balloons", balloons, fps=3, cat="machine", allover=True),
    Art("rocket", rocket, fps=6, cat="machine", focus=(48, 8)),
    Art("saturn", anime(saturn, 8), fps=3,
        cat="cosmos", focus=(46, 8)),
    Art("whale", anime(whale, len(WHALE_TAIL), WHALE_HOLDS), fps=4, cat="nature", focus=(48, 5)),
    Art("pyramids", anime(pyramids, 4), fps=3, cat="monument", focus=(22, 5)),
    Art("volcano", volcano, fps=4, cat="nature", focus=(46, 5)),
    Art("steam_train", steam_train, fps=4, cat="machine", allover=True),
    Art("loire", anime(loire, 16), fps=4, cat="nature", focus=(46, 10)),
]
