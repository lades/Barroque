"""Writes everything the app ships: animations, sounds, app icons, and the catalogue the build reads.

    python -m barroque_studio export

    src/animations/i_*.anim   message and weather icons        t_*.anim   full-screen intros
                   c_*.anim   label icons, one per category     a_*.anim   the gallery (a tour: one per shot)
                   o_*.anim   transitions (with transparency)
    src/sounds/j_*.snd        jingles                           b_*.snd    gallery beeps
    src/appmeta/icon_*.png    the app's own icons
    studio/catalog.json       what exists, for tools/build.mjs (texts live in locales/)

Every animation is read back with the firmware's own checks and compared frame by frame.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image

from . import anim, cartel_icons, icons, overlays, sounds
from .icons import Anim
from .rooms import all_arts, render, render_shots

REPO = Path(__file__).resolve().parent.parent.parent
SRC = REPO / "src"
PREFIX = {"icon": "i_", "intro": "t_", "cat": "c_", "art": "a_", "overlay": "o_"}


def _reset(d: Path) -> None:
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)


def _write(a: Anim, stem: str, alpha: bool = False) -> str:
    blob = anim.encode(a.frames, a.fps, a.holds, alpha=alpha)
    w, h, fps, shown = anim.decode(blob)
    expected = [anim.pack(img, alpha) for img, hold in zip(a.frames, a.holds) for _ in range(hold)]
    if (w, h) != a.frames[0].size or fps != a.fps or shown != expected:
        raise SystemExit(f"{a.name}: the animation does not read back as drawn")
    (SRC / "animations" / f"{stem}.anim").write_bytes(blob)
    return f"animations/{stem}.anim"


def _app_icons() -> None:
    """The Mona Lisa in a gilded frame: 8x8 in colour for the front display, 11x11 in grey for the
    back one. Drawn by hand (a photograph averaged down to 6x6 is only blobs), in colours sampled
    from the painting."""
    front = ["41222214",
             "1BBHHbb2",
             "2BHFFHb3",
             "2BHFfHb3",
             "2bHccHb3",
             "2DDccDD3",
             "2DhhhDD3",
             "43333334"]
    pal = {
        "1": (255, 220, 112), "2": (222, 160, 48), "3": (150, 92, 18), "4": (255, 240, 170),  # the gilding
        "B": (130, 134, 84), "b": (98, 110, 74),  # the landscape behind her
        "H": (72, 46, 28), "F": (222, 172, 86), "f": (176, 126, 58),  # veil and hair, face, its shadow
        "c": (204, 160, 80), "D": (58, 42, 32), "h": (196, 140, 62),  # neckline, dress, hands
    }
    img = Image.new("RGB", (8, 8))
    for y, row in enumerate(front):
        for x, ch in enumerate(row):
            img.putpixel((x, y), pal[ch])
    img.save(SRC / "appmeta" / "icon_front_8x8.png")
    back = ["WWWWWWWWWWW",
            "W...HHH...W",
            "W..HFFFH..W",
            "W..HFFFH..W",
            "W..HFFfH..W",
            "W...HcH...W",
            "W.DDcccDD.W",
            "WDDDcccDDDW",
            "WDDDDDDDDDW",
            "WDDhhhhDDDW",
            "WWWWWWWWWWW"]
    grey = {"W": 255, ".": 96, "H": 24, "F": 240, "f": 170, "c": 205, "D": 56, "h": 190}
    img = Image.new("L", (11, 11))
    for y, row in enumerate(back):
        for x, ch in enumerate(row):
            img.putpixel((x, y), grey[ch])
    img.save(SRC / "appmeta" / "icon_back_11x11.png")


def main() -> None:
    _reset(SRC / "animations")
    _reset(SRC / "sounds")
    (SRC / "appmeta").mkdir(parents=True, exist_ok=True)
    catalog: dict = {"icons": {}, "intros": {}, "cats": {}, "overlays": {}, "arts": [], "jingles": {}, "beeps": []}

    for name, a in icons.build().items():
        if a.kind == "intro":
            short = name[len("intro_"):]
            catalog["intros"][short] = {"path": _write(a, PREFIX["intro"] + short), "ms": round(a.duration_s * 1000)}
        else:
            catalog["icons"][name] = _write(a, PREFIX["icon"] + name)
    for name, a in cartel_icons.build().items():
        short = name[len("cat_"):]
        catalog["cats"][short] = _write(a, PREFIX["cat"] + short)
    for name, a in overlays.build().items():
        short = name[len("overlay_"):]
        catalog["overlays"][short] = {"path": _write(a, PREFIX["overlay"] + short, alpha=True),
                                      "ms": round(a.duration_s * 1000)}
    for room, art in all_arts():
        if art.cat not in catalog["cats"]:
            raise SystemExit(f"{art.key}: unknown category {art.cat}")
        if art.shots:  # a guided tour: one animation per shot, played by the app in a random order
            takes = render_shots(art)
            paths = [_write(t, PREFIX["art"] + art.key + (f"_{i}" if i else "")) for i, t in enumerate(takes)]
            entry = {"key": art.key, "room": room, "cat": art.cat, "path": paths[0],
                     "shots": [round(t.duration_s * 1000) for t in takes]}
        else:
            entry = {"key": art.key, "room": room, "cat": art.cat, "path": _write(render(art), PREFIX["art"] + art.key)}
        if art.night:
            entry["night"] = True
        catalog["arts"].append(entry)

    for name in sounds.SOUNDS:
        (SRC / "sounds" / f"j_{name}.snd").write_bytes(sounds.device_payload(name))
        catalog["jingles"][name] = f"sounds/j_{name}.snd"
    for name in sounds.BEEPS:
        (SRC / "sounds" / f"b_{name}.snd").write_bytes(sounds.beep_payload(name))
        catalog["beeps"].append(f"sounds/b_{name}.snd")
    _app_icons()

    (REPO / "studio" / "catalog.json").write_text(json.dumps(catalog, indent=1) + "\n", encoding="utf-8")
    size = sum(p.stat().st_size for d in ("animations", "sounds") for p in (SRC / d).iterdir())
    print(f"{len(catalog['arts'])} works, {len(catalog['icons'])} icons, {len(catalog['intros'])} intros, "
          f"{len(catalog['cats'])} label icons, {len(catalog['overlays'])} transitions, "
          f"{len(catalog['jingles'])} jingles, {len(catalog['beeps'])} beeps - {size / 1e6:.1f} MB")
