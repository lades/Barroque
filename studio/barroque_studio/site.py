"""Room 8, the new acquisitions: works that reach the BUSY Bars without a new version of the app.

    python -m barroque_studio site [folder]      (default: site/)

Every photograph of acquisitions/ (<id>.jpg) with its card (<id>.json) becomes a guided tour, made
like those of the package, and written as a static web site:

    index.html                       the room on the web, playing the very files the bars play
    v1/index.json                    {"v": 1, "works": [{"id", "rev", "kb"}, ...]}, newest first
    v1/<id>-<rev>/work.json          the label in each language, the credit, the shots, the files' sizes
    v1/<id>-<rev>/0.json, 1.json...  the frames: [[ms, tile, tile...], ...]

An app may keep files of its own, but the BUSY Bar plays animations from the installed package
only. So the app draws these works itself, one picture at a time, as XPM2 text. The firmware takes
32 colours at most per picture: the screen is cut into four tiles with 32 colours each, chosen
anew for every frame. A tile that did not change since the frame before is written 0.

A folder's name carries a fingerprint of the photograph and its card: what a bar has downloaded
never changes, and a work that is corrected is a new folder.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageOps

from .photo import FPS
from .rooms import tour_takes

REPO = Path(__file__).resolve().parent.parent.parent
ACQUISITIONS = REPO / "acquisitions"
PAGE = REPO / "studio" / "site" / "index.html"

FORMAT = 1            # of the files below; the app reads v1/ only
MAKING = "a"          # change it to have every bar download everything again
MAX_WORKS = 24        # the newest ones hang; src/acquisitions.ts has the same limit
MAX_BYTES = 2_000_000  # per work
CHUNK = 16_000        # characters per file of frames: under a second of film; the app holds two in memory
TILES = [(0, 0, 36, 8), (36, 0, 36, 8), (0, 8, 36, 8), (36, 8, 36, 8)]
COLOURS = 32
SYMBOLS = "abcdefghijklmnopqrstuvwxyzABCDEF"
LANGUAGES = ("en", "fr", "de", "es")
LICENCES = {
    "public-domain": "Public domain",
    "cc0": "CC0",
    "own": "Photograph by the museum",
    "permission": "Used with permission",
}
#: Where to look when a card does not say: the upper middle, then left and right of the centre.
POINTS = [[0.5, 0.35, 0.5], [0.3, 0.6, 0.4], [0.7, 0.6, 0.4]]


class CardError(Exception):
    pass


# --------------------------------------------------------------------------- the cards


def _kinds() -> set[str]:
    cats = json.loads((REPO / "studio" / "catalog.json").read_text(encoding="utf-8"))["cats"]
    return set(cats) - {"after_dark", "night"}


def _drawable() -> set[str]:
    """Characters the app can write in ASCII, from the table the package ships."""
    src = (REPO / "src" / "generated" / "data.ts").read_text(encoding="utf-8")
    m = re.search(r"TRANSLIT_COMMON: Record<string, string> = (\{.*\});", src)
    return set(json.loads(m.group(1))) if m else set()


def _text(value, what: str, longest: int, known: set[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CardError(f"{what}: a text is expected")
    if len(value) > longest:
        raise CardError(f"{what}: {len(value)} characters, {longest} at most")
    lost = sorted({c for c in value if not (32 <= ord(c) < 127 or ord(c) == 176 or c in known)})
    if lost:
        raise CardError(f"{what}: the bar cannot write {' '.join(lost)}")
    return value.strip()


def read_card(path: Path, kinds: set[str], known: set[str]) -> dict:
    """A card, checked. Says what is wrong in words, for someone who edits it on github.com."""
    if not re.fullmatch(r"[a-z0-9_]{1,32}", path.stem):
        raise CardError("the file name may hold small letters, digits and _ only, 32 at most")
    try:
        card = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise CardError(f"not valid JSON, line {e.lineno}: {e.msg}") from None
    if not isinstance(card, dict):
        raise CardError("not a card: { ... } is expected")
    unknown = set(card) - {"date", "kind", "licence", "credit", "source", "words", "points", "start", "sat", "gamma", "sharp", "pace"}
    if unknown:
        raise CardError(f"unknown: {', '.join(sorted(unknown))}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(card.get("date", ""))):
        raise CardError("date: when the work arrives, as 2026-12-25")
    if card.get("kind") not in kinds:
        raise CardError(f"kind: one of {', '.join(sorted(kinds))}")
    if card.get("licence") not in LICENCES:
        raise CardError(f"licence: one of {', '.join(LICENCES)}. Anything else may not hang here")
    _text(card.get("credit"), "credit", 200, known | set(map(chr, range(160, 0x250))))
    source = card.get("source", "")
    if card["licence"] in ("public-domain", "cc0") and not str(source).startswith("https://"):
        raise CardError("source: the https:// address of the page that gives the licence")
    words = card.get("words")
    if not isinstance(words, dict) or "en" not in words:
        raise CardError('words: at least "en", with title, by and jokes')
    out = {}
    for code, w in words.items():
        if code not in LANGUAGES:
            raise CardError(f"words.{code}: one of {', '.join(LANGUAGES)}")
        jokes = w.get("jokes", []) if isinstance(w, dict) else None
        if not isinstance(jokes, list) or len(jokes) > 4:
            raise CardError(f"words.{code}: title, by and up to 4 jokes")
        out[code] = {"title": _text(w.get("title"), f"words.{code}.title", 80, known),
                     "by": _text(w.get("by"), f"words.{code}.by", 100, known),
                     "jokes": [_text(j, f"words.{code}.jokes", 200, known) for j in jokes]}
    card["words"] = out
    points = card.setdefault("points", POINTS)
    good = isinstance(points, list) and 1 <= len(points) <= 6 and all(
        isinstance(p, list) and len(p) == 3 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in p) and p[2] >= 0.05
        for p in points)
    if not good:
        raise CardError("points: 1 to 6 of [x, y, width], each between 0 and 1 (width 0.05 at least)")
    return card


def _photograph(card: Path) -> Path:
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
        if card.with_suffix(ext).exists():
            return card.with_suffix(ext)
    raise CardError(f"no photograph beside it ({card.stem}.jpg)")


def upright(path: Path, to: Path) -> Path:
    """The photograph turned the right way up, in sRGB, 2000 pixels at most: phones store it lying
    on its side with a note, and many in a wider colour space."""
    img = Image.open(path)
    if img.getexif().get_ifd(0x8825):
        raise CardError(f"{path.name} carries the PLACE it was taken at, and this repository is public. Delete it here, "
                        "share the photograph again without its location, and add that copy")
    profile = img.info.get("icc_profile")
    img = ImageOps.exif_transpose(img)
    if profile and img.mode in ("RGB", "L", "CMYK"):
        img = ImageCms.profileToProfile(img, ImageCms.ImageCmsProfile(BytesIO(profile)), ImageCms.createProfile("sRGB"),
                                        outputMode="RGB")
    img = img.convert("RGB")
    if min(img.size) < 200 or img.width < 400:
        raise CardError(f"the photograph is {img.width} x {img.height}: 400 x 200 at least, 1200 wide is better")
    img.thumbnail((2000, 2000), Image.Resampling.LANCZOS)
    img.save(to)
    return to


# --------------------------------------------------------------------------- 32 colours


def palette(pixels: np.ndarray, n: int = COLOURS) -> tuple[np.ndarray, np.ndarray]:
    """The n colours that best stand for `pixels` (N, 3), and which one each pixel takes: boxes of
    colours split where the error is largest, then a few rounds of k-means."""
    u, back, count = np.unique(pixels.astype(np.uint8), axis=0, return_inverse=True, return_counts=True)
    back = back.ravel()
    if len(u) <= n:
        return u, back
    x = u.astype(np.float64)
    w = count.astype(np.float64)[:, None]

    def spread(i):
        mean = (x[i] * w[i]).sum(0) / w[i].sum()
        return ((x[i] - mean) ** 2 * w[i]).sum(0)

    boxes = [np.arange(len(x))]
    errors = [spread(boxes[0])]
    while len(boxes) < n:
        k = max(range(len(boxes)), key=lambda j: errors[j].sum())
        b, axis = boxes[k], int(errors[k].argmax())
        low = x[b, axis] <= (x[b, axis] * w[b, 0]).sum() / w[b].sum()
        boxes[k:k + 1] = [b[low], b[~low]]
        errors[k:k + 1] = [spread(b[low]), spread(b[~low])]
    c = np.array([(x[b] * w[b]).sum(0) / w[b].sum() for b in boxes])
    for _ in range(10):
        near = ((x[:, None] - c[None]) ** 2).sum(2).argmin(1)
        for k in range(n):
            mine = near == k
            if mine.any():
                c[k] = (x[mine] * w[mine]).sum(0) / w[mine].sum()
    c = np.round(c)
    near = ((x[:, None] - c[None]) ** 2).sum(2).argmin(1)
    return c.astype(np.uint8), near[back]


def xpm(tile: np.ndarray) -> str:
    """A tile (height, width, 3) as the XPM2 text the display takes."""
    h, w = tile.shape[:2]
    colours, index = palette(tile.reshape(-1, 3))
    used = sorted(set(index.tolist()))
    sign = {k: SYMBOLS[i] for i, k in enumerate(used)}
    rows = index.reshape(h, w)
    lines = ["! XPM2", f"{w} {h} {len(used)} 1"]
    lines += ["{} c #{:02x}{:02x}{:02x}".format(sign[k], *colours[k].tolist()) for k in used]
    lines += ["".join(sign[k] for k in row) for row in rows.tolist()]
    return "\n".join(lines)


def film(frames: list[Image.Image], holds: list[int]) -> list[list]:
    """A shot as the app plays it: [ms, tile, tile...] per frame, 0 for a tile that stays."""
    out = []
    before = [None] * len(TILES)
    for img, hold in zip(frames, holds):
        a = np.asarray(img.convert("RGB"))
        row: list = [round(hold * 1000 / FPS)]
        for i, (x, y, w, h) in enumerate(TILES):
            t = a[y:y + h, x:x + w]
            same = before[i] is not None and np.array_equal(before[i], t)
            row.append(0 if same else xpm(t))
            before[i] = t
        if out and all(v == 0 for v in row[1:]):
            out[-1][0] += row[0]
        else:
            out.append(row)
    return out


def chunks(rows: list[list]) -> list[str]:
    """The frames of a shot in files of CHUNK characters at most."""
    files, run, size = [], [], 2
    for row in rows:
        text = json.dumps(row, separators=(",", ":"))
        if run and size + len(text) + 1 > CHUNK:
            files.append("[" + ",".join(run) + "]")
            run, size = [], 2
        run.append(text)
        size += len(text) + 1
    files.append("[" + ",".join(run) + "]")
    return files


# --------------------------------------------------------------------------- the site


def build(card_path: Path, out: Path, kinds: set[str], known: set[str]) -> dict:
    card = read_card(card_path, kinds, known)
    photo = _photograph(card_path)
    rev = hashlib.sha256(f"{FORMAT}{MAKING}".encode() + photo.read_bytes()
                         + json.dumps(card, sort_keys=True).encode()).hexdigest()[:8]
    key = card_path.stem
    spec = {"pois": [tuple(p) for p in card["points"]],
            **{k: card[k] for k in ("start", "sat", "gamma", "sharp", "pace") if k in card}}
    folder = out / f"v{FORMAT}" / f"{key}-{rev}"
    folder.mkdir(parents=True)
    files: list[int] = []
    shots = []
    with tempfile.TemporaryDirectory() as tmp:
        source = upright(photo, Path(tmp) / f"{key}.png")
        for take in tour_takes(str(source), spec, key):
            frames, holds = take()
            first = len(files)
            for text in chunks(film(frames, holds)):
                (folder / f"{len(files)}.json").write_text(text, encoding="ascii", newline="")
                files.append(len(text))
            shots.append([round(sum(holds) * 1000 / FPS), first, len(files) - first])
    if sum(files) > MAX_BYTES:
        raise CardError(f"{sum(files) / 1e6:.1f} MB of frames, {MAX_BYTES / 1e6:.0f} at most: fewer points of interest")
    work = {"v": FORMAT, "id": key, "kind": card["kind"], "date": card["date"], "licence": LICENCES[card["licence"]],
            "credit": card["credit"], "source": card.get("source", ""), "tiles": [list(t) for t in TILES],
            "shots": shots, "files": files, "words": card["words"]}
    (folder / "work.json").write_text(json.dumps(work, separators=(",", ":")), encoding="ascii", newline="")
    print(f"  {key}-{rev}: {len(shots)} shots, {sum(s[0] for s in shots) / 1000:.0f} s, {len(files)} files, {sum(files) / 1000:.0f} KB")
    return {"id": key, "rev": rev, "kb": round(sum(files) / 1000)}


def main(folder: str = "site") -> int:
    out = Path(folder).resolve()
    if out.exists() and any(out.iterdir()) and not (out / f"v{FORMAT}").exists():
        print(f"{out} holds something else: give an empty folder", file=sys.stderr)
        return 2
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    kinds, known = _kinds(), _drawable()
    cards = sorted(ACQUISITIONS.glob("*.json"))
    problems = []
    dated = []
    for path in cards:
        try:
            _photograph(path)
            dated.append((read_card(path, kinds, known)["date"], path))
        except CardError as e:
            problems.append(f"acquisitions/{path.name}: {e}")
    for photo in ACQUISITIONS.iterdir():
        if photo.suffix.lower() in (".jpg", ".jpeg", ".png") and not photo.with_suffix(".json").exists():
            problems.append(f"acquisitions/{photo.name}: no card beside it ({photo.stem}.json)")
    dated.sort(key=lambda d: d[0], reverse=True)
    works = []
    for _, path in dated[:MAX_WORKS]:
        try:
            works.append(build(path, out, kinds, known))
        except CardError as e:
            problems.append(f"acquisitions/{path.name}: {e}")
    if problems:  # nothing is published: the bars keep what they have
        for p in problems:
            print(f"::error::{p}" if "GITHUB_ACTIONS" in os.environ else p, file=sys.stderr)
        return 1
    (out / f"v{FORMAT}").mkdir(exist_ok=True)
    (out / f"v{FORMAT}" / "index.json").write_text(json.dumps({"v": FORMAT, "works": works}, separators=(",", ":")), encoding="ascii")
    shutil.copy2(PAGE, out / "index.html")
    left = len(dated) - len(works)
    print(f"{len(works)} works hang in room 8{f', {left} older ones are in the storeroom' if left else ''}: {out}")
    return 0
