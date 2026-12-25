"""The gallery: public-domain works and a few original scenes, for 72x16 LEDs.

A work with a reproduction in studio/sources is shown as a guided tour of it (rooms/tours.py,
photo.py): shots that start and end on the whole picture and go to its details in between,
averaged down from the photograph, which the app plays in a random order. The others are drawn
LED by LED as an `Art` (see `draw.py`): a still, a short loop, or a slow pan.
Rooms are just lists; the app lets each one be switched on or off.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
from PIL import Image

from ..draw import Art
from ..icons import Anim
from ..photo import FPS, SOURCES, shots
from . import after_dark, legends, masters1, masters2, night_shift, views, world
from .tours import TOURS

# (room number, module). Room 6 is the opt-in "after dark" room: suggestive, never explicit.
# Room 7, the night shift, opens only at night.
ROOMS: list[tuple[int, list[Art]]] = [
    (1, masters1.ARTS),
    (2, masters2.ARTS),
    (3, legends.ARTS),
    (4, views.ARTS),
    (5, world.ARTS),
    (6, after_dark.ARTS),
    (7, night_shift.ARTS),
]


def tour_takes(source: str, spec: dict, seed: str) -> list:
    """The shots of a guided tour of `source` (a file of studio/sources, or a full path), each an
    Art.draw. `spec`: its points of interest and tones, as in rooms/tours.py. The camera goes from
    bright details to dark ones, so the glare check is made on every frame rather than the first."""
    opts = {k: v for k, v in spec.items() if k != "pois"}

    def capped(shot):
        def draw():
            frames, holds = shot()
            out = []
            for f in frames:
                level = bright_level(f)
                k = max(AUTO_EXPOSURE_FLOOR, AUTO_EXPOSURE_LEVEL / level) if level > AUTO_EXPOSURE_LEVEL else 1.0
                out.append(f if k == 1.0 else f.point(lambda v, k=k: int(v * k)))
            return settle(out, holds), holds
        return draw

    return [capped(s) for s in shots(source, spec["pois"], seed=seed, **opts)]


def toured(art: Art) -> Art:
    """The work as a guided tour of its reproduction, when there is one: `shots` are played by the
    app in a random order, `draw` gives them one after another (for the checks and the previews)."""
    spec = TOURS.get(art.key)
    if spec is None or not (SOURCES / f"{art.key}.jpg").exists():
        return art
    takes = tour_takes(f"{art.key}.jpg", spec, art.key)

    def draw():
        frames, holds = [], []
        for take in takes:
            f, h = take()
            frames += f
            holds += h
        return frames, holds

    return replace(art, draw=draw, shots=takes, fps=FPS, holds=[], pan=True, exposure=1.0)


SETTLE = 8  # on the move, a LED that would change by this much or less (0-255) keeps its value


def settle(frames: list[Image.Image], holds: list[int]) -> list[Image.Image]:
    """While the camera moves, leave alone the LEDs that would barely change: the animation then
    carries only the pixels that do (about a third smaller), and nobody sees a step of 8 in 255.
    Every view the camera stops on is exact."""
    out: list[Image.Image] = []
    shown = None
    for f, hold in zip(frames, holds):
        a = np.asarray(f.convert("RGB")).astype(np.int16)
        if shown is None or hold > 1:
            shown = a.copy()
        else:
            moved = np.abs(a - shown).max(axis=2) > SETTLE
            shown[moved] = a[moved]
        out.append(Image.fromarray(shown.astype(np.uint8), "RGB"))
    return out


def all_arts() -> list[tuple[int, Art]]:
    return [(room, toured(art)) for room, arts in ROOMS for art in arts]


AUTO_EXPOSURE_LEVEL = 160      # luminance (0-255) the brightest 40% of the LEDs may not exceed
AUTO_EXPOSURE_FLOOR = 0.7


def bright_level(img) -> float:
    """Luminance of the 60th percentile pixel: above it sit the brightest 40% of the picture."""
    px = sorted(img.convert("L").tobytes())
    return float(px[int(len(px) * 0.6)])


def exposure_of(art: Art, frames) -> float:
    """The brightness factor applied to a work: its own, or an automatic one for dazzling pictures."""
    if art.exposure is not None:
        return art.exposure
    level = bright_level(frames[0])
    return max(AUTO_EXPOSURE_FLOOR, AUTO_EXPOSURE_LEVEL / level) if level > AUTO_EXPOSURE_LEVEL else 1.0


def render_shots(art: Art) -> list[Anim]:
    """The shots of a guided tour, each its own animation (``art_<key>``, ``art_<key>_1``...)."""
    out = []
    for i, take in enumerate(art.shots or []):
        frames, holds = take()
        out.append(Anim(f"art_{art.key}" + (f"_{i}" if i else ""), frames, fps=art.fps, holds=list(holds), kind="art"))
    return out


def render(art: Art) -> Anim:
    """Draws a work and wraps it as an animation named ``art_<key>``."""
    res = art.draw()
    frames, holds = res if isinstance(res, tuple) else (res, art.holds)
    k = exposure_of(art, frames)
    if k != 1.0:
        frames = [f.convert("RGB").point(lambda v: int(v * k)) for f in frames]
    return Anim(f"art_{art.key}", frames, fps=art.fps, holds=list(holds or []), kind="art")
