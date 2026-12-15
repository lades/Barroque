"""Pictures for the documentation, drawn from the same code as the assets.

    python -m barroque_studio preview

    docs/gallery.png     every work of the gallery, room by room
    docs/tour.png        the stops of a guided tour, the Mona Lisa's
    docs/thirds.png      a few drawn works with the rule-of-thirds grid and their focus
    docs/icons.png       message icons, weather icons and label icons
    docs/*.gif           a handful of animations, as the LED matrix shows them
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from . import cartel_icons, compose, icons, overlays
from .draw import H, W
from .icons import Anim, to_gif
from .rooms import ROOMS, all_arts, render, toured

DOCS = Path(__file__).resolve().parent.parent.parent / "docs"
BACKDROP = (18, 18, 22)
GIFS = ["mona_lisa", "great_wave", "horse_motion"]
THIRDS = ["lighthouse", "loire", "rocking_caravan", "devil_eyes"]
TOUR = "mona_lisa"


def leds(img: Image.Image, scale: int) -> Image.Image:
    """An enlarged frame with the dark grid of an LED matrix."""
    big = img.convert("RGB").resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    if scale >= 3:
        q = big.load()
        for y in range(big.height):
            for x in range(big.width):
                if x % scale == scale - 1 or y % scale == scale - 1:
                    q[x, y] = (10, 10, 12)
    return big


def still(a: Anim, pan: bool = False) -> Image.Image:
    """A frame that shows the work at its best: the opening view of a pan, otherwise one a third of the way in."""
    return a.frames[0] if pan else a.frames[min(len(a.frames) - 1, len(a.frames) // 3)]


def gallery() -> Image.Image:
    scale, gap, cols = 4, 10, 4
    cell_w, cell_h = W * scale, H * scale
    rows = sum((len(arts) + cols - 1) // cols for _, arts in ROOMS)
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * gap, rows * cell_h + (rows + len(ROOMS) + 1) * gap), BACKDROP)
    y = gap
    for _room, arts in ROOMS:
        for i, art in enumerate(map(toured, arts)):
            x = gap + (i % cols) * (cell_w + gap)
            sheet.paste(leds(still(render(art), art.pan), scale), (x, y + (i // cols) * (cell_h + gap)))
        y += ((len(arts) + cols - 1) // cols) * (cell_h + gap) + gap
    return sheet


def thirds() -> Image.Image:
    scale, gap, cols = 6, 12, 2
    by_key = {art.key: art for _, art in all_arts()}
    chosen = [by_key[k] for k in THIRDS if k in by_key]
    rows = (len(chosen) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W * scale + (cols + 1) * gap, rows * H * scale + (rows + 1) * gap), BACKDROP)
    for i, art in enumerate(chosen):
        a = render(art)
        report = compose.check(art, a.frames)
        focus = None if art.pan or art.allover else report.focus
        tile = compose.guides(still(a, art.pan), scale, focus)
        sheet.paste(tile, (gap + (i % cols) * (W * scale + gap), gap + (i // cols) * (H * scale + gap)))
    return sheet


def tour_sheet() -> Image.Image:
    """The views a tour holds longest (the whole, then each detail), one under the other."""
    scale, gap = 5, 10
    by_key = {art.key: art for _, art in all_arts()}
    a = render(by_key[TOUR])
    stops = [f for f, h in zip(a.frames, a.holds) if h >= 12]
    sheet = Image.new("RGB", (W * scale + 2 * gap, len(stops) * (H * scale + gap) + gap), BACKDROP)
    for i, f in enumerate(stops):
        sheet.paste(leds(f, scale), (gap, gap + i * (H * scale + gap)))
    return sheet


def icon_sheet() -> Image.Image:
    scale, gap, cols = 5, 8, 12
    tiles = [a.frames[0] for a in icons.build().values() if a.kind != "intro"]
    tiles += [a.frames[0] for a in cartel_icons.build().values()]
    rows = (len(tiles) + cols - 1) // cols
    side = 16 * scale
    sheet = Image.new("RGB", (cols * side + (cols + 1) * gap, rows * side + (rows + 1) * gap), BACKDROP)
    for i, img in enumerate(tiles):
        sheet.paste(leds(img, scale), (gap + (i % cols) * (side + gap), gap + (i // cols) * (side + gap)))
    return sheet


def transition_gif() -> bytes:
    """The curtain opening on a work: the overlay is composed over it, as the device does."""
    by_key = {art.key: art for _, art in all_arts()}
    art = render(by_key["sunflowers"]).frames[0].convert("RGBA")
    over = overlays.curtain()
    frames = [Image.alpha_composite(art, f.convert("RGBA")).convert("RGB") for f in over.frames]
    return to_gif(Anim("curtain", frames + [art.convert("RGB")] * 8, fps=over.fps, holds=list(over.holds) + [1] * 8), scale=6)


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    gallery().save(DOCS / "gallery.png", optimize=True)
    tour_sheet().save(DOCS / "tour.png", optimize=True)
    thirds().save(DOCS / "thirds.png", optimize=True)
    icon_sheet().save(DOCS / "icons.png", optimize=True)
    by_key = {art.key: art for _, art in all_arts()}
    for key in GIFS:
        a = render(by_key[key])
        if len(a.frames) > 320:  # a very long pan: one frame in two is enough for a preview
            a = Anim(a.name, a.frames[::2], fps=max(1, a.fps // 2), holds=a.holds[::2])
        (DOCS / f"{key}.gif").write_bytes(to_gif(a, scale=6))
    (DOCS / "intro_truck.gif").write_bytes(to_gif(icons.build()["intro_truck_black"], scale=6))
    (DOCS / "transition.gif").write_bytes(transition_gif())
    total = sum(p.stat().st_size for p in DOCS.iterdir() if p.suffix in (".png", ".gif"))
    print(f"docs/: gallery.png, tour.png, thirds.png, icons.png and {len(GIFS) + 2} GIFs - {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
