#!/usr/bin/env python3
"""Compare two runs of shoot.py and write one HTML page with the differences."""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops


def changed_share(old: Image.Image, new: Image.Image, top: int, bottom: int, threshold: int = 24):
    """Return (percent of pixels that changed, bounding box), ignoring the system bars."""
    if old.size != new.size:
        return None, None
    box = (0, top, old.width, old.height - bottom)
    diff = ImageChops.difference(old.convert("RGB").crop(box), new.convert("RGB").crop(box)).convert("L")
    mask = diff.point(lambda v: 255 if v > threshold else 0)
    changed = mask.histogram()[255]
    area = mask.getbbox()
    if area:
        area = (area[0], area[1] + top, area[2], area[3] + top)
    return 100 * changed / (mask.width * mask.height), area


def load(run: Path) -> dict:
    rows = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    return {(r["screen"], r["device"]): r for r in rows}


def verdict(share, limit: float) -> str:
    if share is None:
        return "size changed"
    return "check" if share > limit else "ok"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("--top", type=int, default=80, help="pixels of status bar to ignore")
    ap.add_argument("--bottom", type=int, default=60, help="pixels of navigation bar to ignore")
    ap.add_argument("--limit", type=float, default=0.5, help="percent of changed pixels that needs a look")
    ap.add_argument("--out", type=Path, default=Path("report.html"))
    args = ap.parse_args(argv)

    old, new, cards, flagged = load(args.before), load(args.after), [], 0
    for key, row in sorted(new.items()):
        screen, device = key
        prev = old.get(key, {})
        if row.get("error") or not row.get("file"):
            state, detail = "no image", row.get("error", "")
        elif not prev.get("file"):
            state, detail = "new", "no earlier screenshot"
        else:
            with Image.open(args.before / prev["file"]) as a, Image.open(args.after / row["file"]) as b:
                share, area = changed_share(a, b, args.top, args.bottom)
            state = verdict(share, args.limit)
            detail = "different resolution" if share is None else f"{share:.2f}% changed" + (f", area {area}" if area else "")
        flagged += state != "ok"
        def img(run, r):
            return f'<img src="{html.escape((run / r["file"]).resolve().as_uri())}">' if r.get("file") else "<p>none</p>"
        cards.append(f'<section class="{state.replace(" ", "-")}"><h2>{html.escape(screen)} / {html.escape(device)}: {state}</h2>'
                     f"<p>{html.escape(detail)}</p><div>{img(args.before, prev)}{img(args.after, row)}</div></section>")
        print(f"{screen}/{device:<20} {state:<12} {detail}")
    style = ("body{font:16px system-ui;margin:2rem;background:#f6f7fb}section{background:#fff;padding:1rem;margin:0 0 1rem;"
             "border-left:6px solid #2c9f5b}section:not(.ok){border-color:#d9822b}img{max-height:480px;margin-right:1rem;border:1px solid #ccd}")
    args.out.write_text(f"<!doctype html><meta charset=utf-8><title>QA report</title><style>{style}</style>{''.join(cards)}", encoding="utf-8")
    print(f"{len(cards)} screens, {flagged} to look at, report: {args.out}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
