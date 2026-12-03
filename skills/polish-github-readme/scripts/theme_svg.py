#!/usr/bin/env python3
"""Deterministically derive a paired Dark SVG from a single master Light SVG.

Zero external dependencies (Python 3.10+ stdlib only).
Uses single-pass case-insensitive hex substitution so inverse color pairs
(e.g., #141413 <-> #F8F7F4) never collide or double-replace.

Examples:
  python theme_svg.py assets/readme/en/hero-light.svg assets/readme/en/hero-dark.svg --preset swiss-vermilion
  python theme_svg.py hero-light.svg hero-dark.svg --map custom-theme.json --check
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PRESETS: dict[str, dict[str, str]] = {
    "swiss-vermilion": {
        "#F8F7F4": "#111110",
        "#E2DFD7": "#282725",
        "#E6E3DC": "#262523",
        "#ECEAE3": "#22211F",
        "#FFFFFF": "#181816",
        "#141413": "#F5F4F0",
        "#242321": "#DEDCD6",
        "#33322F": "#CCCAC4",
        "#464540": "#B5B2AA",
        "#57554E": "#E06B53",
        "#595752": "#A3A098",
        "#6B6963": "#94918A",
        "#6F6D67": "#94918A",
        "#72706A": "#8A8780",
        "#8C8982": "#94918A",
        "#C24934": "#E06B53",
        "#FDF2F0": "#291815",
        "#8C3323": "#F2B8AC",
        "#F3F2EE": "#22211F",
    },
    "prussian-indigo": {
        "#F7F7F5": "#0F1218",
        "#FFFFFF": "#161B24",
        "#DFDFE4": "#262E3D",
        "#E6E7EC": "#242C3B",
        "#ECEEF2": "#1D2432",
        "#131620": "#F0F2F7",
        "#383E4C": "#C3CAD8",
        "#676F82": "#8590A6",
        "#2B4270": "#8BA8DE",
        "#EDF1F8": "#1C2638",
    },
    "terracotta-studio": {
        "#F7F4EE": "#161311",
        "#FFFDF9": "#201B18",
        "#E4DDD2": "#332B26",
        "#EDE6DC": "#29221E",
        "#1F1B18": "#F6F1EA",
        "#47403B": "#D1C7BE",
        "#7A7068": "#9A8E84",
        "#9C4A2D": "#E28E6B",
        "#F7EAE4": "#2E201A",
    },
}


def derive_svg(src_text: str, color_map: dict[str, str], rewrite_ids: bool = True) -> str:
    norm_map = {k.upper(): v for k, v in color_map.items()}
    if not norm_map:
        return src_text

    pattern = re.compile(
        "|".join(re.escape(k) for k in sorted(norm_map, key=len, reverse=True)),
        re.IGNORECASE,
    )
    out = pattern.sub(lambda m: norm_map[m.group(0).upper()], src_text)

    if rewrite_ids:
        out = out.replace("-light-title", "-dark-title").replace("-light-desc", "-dark-desc")

    # Ensure dark focal card borders stay restrained rather than glaring white
    out = out.replace('fill="#181816" stroke="#F5F4F0"', 'fill="#181816" stroke="#3D3B37"')
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Derive a dark SVG deterministically from a light master SVG.")
    parser.add_argument("source", help="Input light SVG path")
    parser.add_argument("target", help="Output dark SVG path")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--preset", choices=sorted(PRESETS), help="Built-in palette preset")
    group.add_argument("--map", help="Path to custom JSON hex mapping file")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if target differs from derived output")
    parser.add_argument("--no-id-rewrite", action="store_true", help="Keep original title/desc element IDs")
    args = parser.parse_args()

    src_path = Path(args.source).expanduser().resolve()
    dst_path = Path(args.target).expanduser().resolve()
    if not src_path.is_file():
        print(f"ERROR: source SVG not found: {src_path}", file=sys.stderr)
        return 2

    if args.preset:
        color_map = PRESETS[args.preset]
    else:
        color_map = json.loads(Path(args.map).expanduser().read_text(encoding="utf-8"))

    src_text = src_path.read_text(encoding="utf-8")
    derived = derive_svg(src_text, color_map, rewrite_ids=not args.no_id_rewrite)

    if args.check:
        if not dst_path.is_file():
            print(f"DRIFT: target file missing: {dst_path}", file=sys.stderr)
            return 1
        current = dst_path.read_text(encoding="utf-8")
        if current != derived:
            print(f"DRIFT: {dst_path} differs from derived output of {src_path}", file=sys.stderr)
            return 1
        print(f"OK: {dst_path.name} matches {src_path.name}")
        return 0

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(derived.replace("\r\n", "\n").encode("utf-8"))
    print(f"Derived dark SVG: {dst_path} (from {src_path.name}, preset={args.preset or 'custom'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
