"""The gallery: public-domain works and a few original scenes, for 72x16 LEDs.

A work with a reproduction in studio/sources is shown as a guided tour of it (rooms/tours.py,
photo.py): the whole, then its details, averaged down from the photograph. The others are drawn
LED by LED as an `Art` (see `draw.py`): a still, a short loop, or a slow pan.
Rooms are just lists; the app lets each one be switched on or off.
"""

from __future__ import annotations

from dataclasses import replace

from ..draw import Art
from ..icons import Anim
from ..photo import SOURCES, visit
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


def toured(art: Art) -> Art:
    """The work as a guided tour of its reproduction, when there is one. The camera goes from
    bright details to dark ones, so the glare check is made on every frame rather than the first."""
    spec = TOURS.get(art.key)
    if spec is None or not (SOURCES / f"{art.key}.jpg").exists():
        return art
    opts = {k: v for k, v in spec.items() if k != "pois"}
    tour = visit(f"{art.key}.jpg", spec["pois"], **opts)

    def draw():
        frames, holds = tour()
        out = []
        for f in frames:
            level = bright_level(f)
            k = max(AUTO_EXPOSURE_FLOOR, AUTO_EXPOSURE_LEVEL / level) if level > AUTO_EXPOSURE_LEVEL else 1.0
            out.append(f if k == 1.0 else f.point(lambda v, k=k: int(v * k)))
        return out, holds

    return replace(art, draw=draw, fps=10, holds=[], pan=True, exposure=1.0)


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


def render(art: Art) -> Anim:
    """Draws a work and wraps it as an animation named ``art_<key>``."""
    res = art.draw()
    frames, holds = res if isinstance(res, tuple) else (res, art.holds)
    k = exposure_of(art, frames)
    if k != 1.0:
        frames = [f.convert("RGB").point(lambda v: int(v * k)) for f in frames]
    return Anim(f"art_{art.key}", frames, fps=art.fps, holds=list(holds or []), kind="art")
