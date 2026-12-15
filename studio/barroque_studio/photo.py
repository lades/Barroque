"""Guided tours of real pictures: a camera moves over a photograph of the work, from the whole to
its details and back, and each frame is the photograph averaged down to 72x16.

Nothing is redrawn: the averaging is done in linear light (LEDs add light, so a pixel shows the
mean of the light it covers), then the tones are mapped for LEDs: the darkest go out, the
brightest reach full brightness, colours keep their hue without clipping.

Sources live in studio/sources/ (credits in studio/sources/CREDITS.md). Keyframes are given in
pixels of the stored source: (centre x, centre y, width, frames held). Between two keyframes the
camera travels with an easing, and zooms at an even pace (the width changes geometrically).
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 72, 16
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


def tour(source: str, keys: list[tuple[float, float, float, int]], *, gamma: float = 1.15, sat: float = 0.85,
         pct: tuple[float, float] = (1.0, 99.8), sharp: float = 0.45, pace: float = 1.0,
         inserts: dict[int, list[tuple[float, float, float]]] | None = None):
    """An Art.draw for a guided tour: returns (frames, holds). The tour loops: after the last
    keyframe the camera goes back to the first. `inserts[i]` are windows shown one frame each
    right after keyframe i is held: a film made of the picture's own frames."""

    def draw():
        src = linear(source)
        stats = [levels(crop(src, cx, cy, wd), pct) for cx, cy, wd, _ in keys]
        frames: list[Image.Image] = []
        holds: list[int] = []

        def shot(cx, cy, wd, lo, hi, hold):
            x = tone(sharpen(crop(src, cx, cy, wd), sharp), lo, hi, gamma, sat)
            rgb = (to_srgb(x) * 255 + 0.5).astype(np.uint8)
            frames.append(Image.fromarray(rgb, "RGB"))
            holds.append(hold)

        for i, (cx, cy, wd, hold) in enumerate(keys):
            lo, hi = stats[i]
            shot(cx, cy, wd, lo, hi, hold)
            for fx, fy, fw in (inserts or {}).get(i, []):
                shot(fx, fy, fw, lo, hi, 1)
            j = (i + 1) % len(keys)
            nx, ny, nw, _ = keys[j]
            nlo, nhi = stats[j]
            dist = math.hypot(nx - cx, ny - cy) / min(wd, nw) + abs(math.log(nw / wd))
            n = max(10, min(28, int((10 + 9 * dist) * pace)))
            for k in range(1, n):
                t = ease(k / n)
                w = math.exp(math.log(wd) + (math.log(nw) - math.log(wd)) * t)
                shot(cx + (nx - cx) * t, cy + (ny - cy) * t, w, lo + (nlo - lo) * t, hi + (nhi - hi) * t, 1)
        return frames, holds

    return draw


def visit(source: str, pois: list[tuple[float, float, float]], film: dict | None = None,
          start: float | None = None, **opts):
    """A standard guided tour: first the whole width of the picture at the height of the first
    point of interest (or a pan from left to right when the picture is wider than the strip),
    then each point of interest in turn, reached from the whole width at its height and held.

    Points of interest are fractions of the picture: (x, y, window width), so a source can be
    replaced by a larger or smaller copy of the same image. `film` plays frames that the picture
    holds side by side (a chronophotograph) right after the first point of interest:
    {"cells": [(x, y), ...], "w": window width, "repeat": n}. `start` sets the height of the
    opening view, when the first point of interest is not where the picture is best seen whole."""

    def draw():
        sh, sw = linear(source).shape[:2]
        keys: list[tuple[float, float, float, int]] = []
        band = sw * H / W
        if band >= sh:  # wider than the strip: a pan at full height
            win = sh * W / H
            keys += [(win / 2, sh / 2, win, 14), (sw - win / 2, sh / 2, win, 8)]

            def context(x, y):
                return (min(max(x, win / 2), sw - win / 2), sh / 2, win, 3)
        else:  # the whole width, at the height of the first point of interest

            def context(x, y):
                return (sw / 2, min(max(y, band / 2), sh - band / 2), sw, 3)

            first = context(pois[0][0] * sw, (pois[0][1] if start is None else start) * sh)
            keys.append(first[:3] + (12,))
        for i, (fx, fy, fw) in enumerate(pois):
            x, y, w = fx * sw, fy * sh, fw * sw
            if i > 0 or band >= sh:
                keys.append(context(x, y))
            keys.append((x, y, w, 16))
        inserts = None
        if film:
            first_poi = next(i for i, k in enumerate(keys) if k[3] == 16)
            cells = [(fx * sw, fy * sh, film["w"] * sw) for fx, fy in film["cells"]]
            inserts = {first_poi: cells * film.get("repeat", 4) + [cells[0]]}
        return tour(source, keys, inserts=inserts, **opts)()

    return draw
