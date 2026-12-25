"""Command line of the studio.

    python -m barroque_studio export     draw everything and write the assets
    python -m barroque_studio lint       check the composition of every work (rule of thirds, glare)
    python -m barroque_studio preview    write the pictures used by the documentation
    python -m barroque_studio site       room 8, the new acquisitions: the web site the bars read
"""

from __future__ import annotations

import sys


def lint() -> int:
    from . import compose
    from .rooms import all_arts, render

    reports = compose.lint(all_arts(), render)
    bad = [r for r in reports if r.verdict in ("off", "glare")]
    marks = {"ok": "on a third", "centered": "centred on purpose", "allover": "no single subject", "pan": "panning shot",
             "off": "OFF THE THIRDS", "glare": "TOO BRIGHT"}
    for r in reports:
        where = f"focus x={r.focus[0]:4.0f}{'' if r.declared else ' (estimated)'}"
        print(f"  {r.key:20s} {marks[r.verdict]:20s} {where if r.verdict in ('ok', 'off') else '':28s} {r.note}")
    counts = {v: sum(1 for r in reports if r.verdict == v) for v in marks}
    print(f"\n{len(reports)} works: {counts['ok']} on a third, {counts['centered']} centred on purpose, "
          f"{counts['allover']} without a single subject, {counts['pan']} panning, {len(bad)} to fix")
    return 1 if bad else 0


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "export":
        from .export import main as export
        export()
        return 0
    if cmd == "lint":
        return lint()
    if cmd == "preview":
        from .preview import main as preview
        preview()
        return 0
    if cmd == "site":
        from .site import main as site
        return site(*sys.argv[2:3])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
