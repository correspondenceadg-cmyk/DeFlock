#!/usr/bin/env python3
"""DeFlock book-frame processor.

Reads the outlined source frames (deflock_01..18.png), strips the WHITE guide
outline (2px, used only to locate the cut) while KEEPING the black outline,
and writes processed frame_00..17.png plus manifest.json.

Pure PIL (no numpy). Read/write only; nothing else is touched.
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path

from PIL import Image

WHITE_MIN = 240  # r,g,b >= this counts as guide-white


def strip_white_guide(im: Image.Image) -> tuple[Image.Image, int]:
    """Flood the transparent background through white pixels and clear them."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()

    walk = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0 or (r >= WHITE_MIN and g >= WHITE_MIN and b >= WHITE_MIN):
                walk[row + x] = 1

    seen = bytearray(w * h)
    dq: deque[int] = deque()

    def push(i: int) -> None:
        if walk[i] and not seen[i]:
            seen[i] = 1
            dq.append(i)

    for x in range(w):
        push(x)
        push((h - 1) * w + x)
    for y in range(h):
        push(y * w)
        push(y * w + w - 1)

    while dq:
        i = dq.popleft()
        y, x = divmod(i, w)
        if x:
            push(i - 1)
        if x < w - 1:
            push(i + 1)
        if y:
            push(i - w)
        if y < h - 1:
            push(i + w)

    out = im.copy()
    opx = out.load()
    cleared = 0
    for i in range(w * h):
        if seen[i]:
            y, x = divmod(i, w)
            if opx[x, y][3] != 0:
                cleared += 1
            opx[x, y] = (0, 0, 0, 0)
    return out, cleared


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/storage/emulated/0/DeFlockBook/New/deflock_outlined")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    paths = sorted(src.glob("deflock_*.png"))
    if not paths:
        raise SystemExit(f"no source frames in {src}")

    frames = []
    for i, p in enumerate(paths):
        im = Image.open(p)
        cleaned, cleared = strip_white_guide(im)
        dst = out / f"frame_{i:02d}.png"
        cleaned.save(dst, optimize=True)
        a = cleaned.getchannel("A")
        bbox = a.getbbox() or (0, 0, 0, 0)
        frames.append({
            "file": dst.name,
            "src": p.name,
            "size": [cleaned.size[0], cleaned.size[1]],
            "bbox": list(bbox),
            "content_size": [bbox[2] - bbox[0], bbox[3] - bbox[1]],
            "guide_px_removed": cleared,
        })
        print(f"{p.name} -> {dst.name}  bbox={bbox}  removed={cleared}px")

    w, h = frames[0]["size"]
    manifest = {
        "frame_count": len(frames),
        "canvas": [w, h],
        "export_scale": 1.0,
        "anchor": [frames[0]["bbox"][2], frames[0]["bbox"][3]],
        "outline": {"black": "kept", "white_guide": "stripped"},
        "sequences": {
            "open": [0, 11],
            "page_turn_left": [12, 17],
            "page_turn_right": [17, 12],
        },
        "frames": frames,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("manifest ->", out / "manifest.json")


if __name__ == "__main__":
    main()
