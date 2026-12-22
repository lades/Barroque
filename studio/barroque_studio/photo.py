"""Guided tours of real pictures: a camera moves over a photograph of the work, from the whole to
its details and back, and each frame is the photograph averaged down to 72x16.

A tour is a handful of shots that the app plays in a random order. Every shot starts on the whole
width of the picture and comes back to it, so any shot can follow any other; in between it scans
the picture from top to bottom, dives to a detail, or glides from one detail to another.

Nothing is redrawn: the averaging is done in linear light (LEDs add light, so a pixel shows the
mean of the light it covers), then the tones are mapped for LEDs: the darkest go out, the
brightest reach full brightness, colours keep their hue without clipping.

Sources live in studio/sources/ (credits in studio/sources/CREDITS.md). Keyframes are given in
pixels of the stored source: (centre x, centre y, width, frames held[, frames to the next]).
Between two keyframes the camera travels with an easing, and zooms at an even pace (the width
changes geometrically).
"""

from __future__ import annotations

import math
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 72, 16
FPS = 8  # tours play at 8 frames a second: slow moves, no more frames than needed
HOME_HOLD = 20  # every shot opens on the whole width for 2.5 s
DETAIL_HOLD = 20  # and holds each detail as long
SOURCES = Path(__file__).resolve().parent.parent / "sources"
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


@lru_cache(maxsize=4)
def linear(name: str) -> np.ndarray:
    """The source in linear light, float32 (height, width, 3)."""
    s = np.asarray(Image.open(SOURCES / name).convert("RGB"), np.float32) / 255.0
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def crop(src: np.ndarray, cx: float, cy: float, width: float) -> np.ndarray:
    """What a 72x16 window `width` source pixels wide, centred on (cx, cy), sees: each LED is the
    mean of the light under it (sampled on a fine grid, bilinear, then averaged)."""
    height = width * H / W
    s = int(min(14, max(4, math.ceil(width / W / 1.5))))  # samples per LED and per axis
    xs = cx - width / 2 + (np.arange(W * s) + 0.5) * (width / (W * s))
    ys = cy - height / 2 + (np.arange(H * s) + 0.5) * (height / (H * s))
    sh, sw = src.shape[:2]
    xs = np.clip(xs - 0.5, 0, sw - 1.001)
    ys = np.clip(ys - 0.5, 0, sh - 1.001)
    x0 = xs.astype(int)
    y0 = ys.astype(int)
    fx = (xs - x0)[None, :, None]
    fy = (ys - y0)[:, None, None]
    a = src[y0][:, x0]
    b = src[y0][:, x0 + 1]
    c = src[y0 + 1][:, x0]
    d = src[y0 + 1][:, x0 + 1]
    fine = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return fine.reshape(H, s, W, s, 3).mean(axis=(1, 3))


def sharpen(x: np.ndarray, amount: float) -> np.ndarray:
    """A little unsharp masking at LED scale, so that eyes and edges survive the averaging."""
    if amount <= 0:
        return x
    p = np.pad(x, ((1, 1), (1, 1), (0, 0)), mode="edge")
    k = [(0, 0, 4), (-1, 0, 2), (1, 0, 2), (0, -1, 2), (0, 1, 2), (-1, -1, 1), (1, -1, 1), (-1, 1, 1), (1, 1, 1)]
    blur = sum(w * p[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dx, dy, w in k) / 16.0
    return np.clip(x + amount * (x - blur), 0, None)


def levels(x: np.ndarray, pct: tuple[float, float]) -> tuple[float, float]:
    lum = x @ LUMA
    return float(np.percentile(lum, pct[0])), float(np.percentile(lum, pct[1]))


def tone(x: np.ndarray, lo: float, hi: float, gamma: float, sat: float) -> np.ndarray:
    """Stretch the light between lo and hi (luminance only), keep each pixel's hue, reduce the
    saturation a little, never clip a colour."""
    lum = x @ LUMA
    ln = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1) ** gamma
    y = x * np.minimum(ln / np.maximum(lum, 4e-3), 25.0)[..., None]
    dark = np.clip(lum / 4e-3, 0, 1)[..., None]  # near black there is no hue to keep
    y = y * dark + ln[..., None] * (1 - dark)
    y = ln[..., None] * (1 - sat) + y * sat
    return y / np.maximum(y.max(axis=2, keepdims=True), 1.0)


def ease(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * t)


Key = tuple  # (cx, cy, width, hold) or (cx, cy, width, hold, frames to the next key)


def path(source: str, keys: list[Key], *, gamma: float = 1.15, sat: float = 0.85,
         pct: tuple[float, float] = (1.0, 99.8), sharp: float = 0.45, pace: float = 1.0,
         inserts: dict[int, list[tuple[float, float, float]]] | None = None):
    """An Art.draw for one shot: the camera from keyframe to keyframe, ending on the last one;
    returns (frames, holds). `inserts[i]` are windows shown one frame each right after keyframe i
    is held: a film made of the picture's own frames."""

    def draw():
        src = linear(source)
        stats = [levels(crop(src, k[0], k[1], k[2]), pct) for k in keys]
        frames: list[Image.Image] = []
        holds: list[int] = []

        def shot(cx, cy, wd, lo, hi, hold):
            x = tone(sharpen(crop(src, cx, cy, wd), sharp), lo, hi, gamma, sat)
            rgb = (to_srgb(x) * 255 + 0.5).astype(np.uint8)
            frames.append(Image.fromarray(rgb, "RGB"))
            holds.append(hold)

        for i, key in enumerate(keys):
            cx, cy, wd, hold = key[:4]
            lo, hi = stats[i]
            shot(cx, cy, wd, lo, hi, hold)
            for fx, fy, fw in (inserts or {}).get(i, []):
                shot(fx, fy, fw, lo, hi, 1)
            if i + 1 == len(keys):
                break
            nx, ny, nw = keys[i + 1][:3]
            nlo, nhi = stats[i + 1]
            dist = math.hypot(nx - cx, ny - cy) / min(wd, nw) + abs(math.log(nw / wd))
            n = key[4] if len(key) > 4 else max(12, min(28, int((10 + 8 * dist) * pace)))
            for k in range(1, n):
                t = ease(k / n)
                w = math.exp(math.log(wd) + (math.log(nw) - math.log(wd)) * t)
                shot(cx + (nx - cx) * t, cy + (ny - cy) * t, w, lo + (nlo - lo) * t, hi + (nhi - hi) * t, 1)
        return frames, holds

    return draw


def shots(source: str, pois: list[tuple[float, float, float]], *, seed: str = "", film: dict | None = None,
          start: float | None = None, **opts) -> list:
    """The shots of a tour, each an Art.draw. All of them open on the whole width of the picture
    (at the height of `start`, or of the first point of interest) and come back to it:

    - a scan: the whole width travels from the top of the picture to its bottom, or the other way
      (a pan from end to end when the picture is wider than the strip);
    - a dive: down to one detail and back, straight, or along the whole width first, or zooming
      in where we stand and sliding to the detail;
    - a glide: one detail, then a slow travel to the next, sometimes stepping back on the way.

    Points of interest are fractions of the picture: (x, y, window width), so a source can be
    replaced by a larger or smaller copy of the same image. Which movement goes with which detail
    is drawn at random, once, from `seed` (the work's key): the same picture always gets the same
    shots, the app shuffles their order. `film` plays frames that the picture holds side by side
    (a chronophotograph) during the first dive: {"cells": [(x, y), ...], "w": window width,
    "repeat": n}."""
    sh, sw = linear(source).shape[:2]
    band = sw * H / W
    pano = band >= sh  # wider than the strip: the whole height, not the whole width
    win = sh * W / H
    rng = random.Random(seed)

    def wide(x: float, y: float) -> Key:
        """The whole width at height y (the whole height at x, for a panorama)."""
        if pano:
            return (min(max(x, win / 2), sw - win / 2), sh / 2, win)
        return (sw / 2, min(max(y, band / 2), sh - band / 2), sw)

    fx0, fy0 = pois[0][0], (pois[0][1] if start is None else start)
    home = wide(sw / 2 if pano else fx0 * sw, fy0 * sh)
    details = [(x * sw, y * sh, w * sw) for x, y, w in pois]
    plans: list[tuple[list[Key], dict | None]] = []

    # the scan, if there is somewhere to go
    travel = (sw - win) if pano else (sh - band)
    reach = win if pano else band
    if travel > 0.3 * reach:
        ends = [wide(0, 0), wide(sw, sh)]
        if rng.random() < 0.5:
            ends.reverse()
        sweep = max(20, min(56, int(travel / reach * 14)))
        plans.append(([home + (HOME_HOLD,), ends[0] + (6, sweep), ends[1] + (6,), home + (1,)], None))

    def dive(d: Key) -> tuple[list[Key], dict | None]:
        keys: list[Key] = [home + (HOME_HOLD,)]
        way = rng.choice(["straight", "along", "slide"])
        if way == "along":  # the whole width first, at the height of the detail
            keys.append(wide(d[0], d[1]) + (1,))
        elif way == "slide":  # zoom in where we stand, then slide to the detail
            keys.append(((d[0], home[1], d[2]) if not pano else (home[0], d[1], d[2])) + (1,))
        keys.append(d + (DETAIL_HOLD,))
        if rng.random() < 0.5:  # back out to the whole width at that height, then home
            keys.append(wide(d[0], d[1]) + (1,))
        keys.append(home + (1,))
        return keys, None

    def glide(a: Key, b: Key) -> tuple[list[Key], dict | None]:
        dist = math.hypot(b[0] - a[0], b[1] - a[1]) / min(a[2], b[2])
        slow = max(20, min(40, int(16 + 10 * dist)))
        keys: list[Key] = [home + (HOME_HOLD,), a + (DETAIL_HOLD, slow)]
        if rng.random() < 0.4:  # step back halfway
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, min(max(a[2], b[2]) * 1.8, sw if not pano else win))
            keys = [home + (HOME_HOLD,), a + (DETAIL_HOLD, slow // 2 + 2), mid + (1, slow // 2 + 2)]
        keys += [b + (DETAIL_HOLD,), home + (1,)]
        return keys, None

    i = 0
    while i < len(details):
        if film and i == 0:
            cells = [(x * sw, y * sh, film["w"] * sw) for x, y in film["cells"]]
            keys = [home + (HOME_HOLD,), details[0] + (DETAIL_HOLD,), home + (1,)]
            plans.append((keys, {1: cells * film.get("repeat", 4) + [cells[0]]}))
            i += 1
        elif i + 1 < len(details) and rng.random() < 0.45:
            plans.append(glide(details[i], details[i + 1]))
            i += 2
        else:
            plans.append(dive(details[i]))
            i += 1
    return [path(source, keys, inserts=ins, **opts) for keys, ins in plans]
