#!/usr/bin/env python3
"""Deterministically derive a paired Dark SVG from a single master Light SVG.

Zero external dependencies (Python 3.10+ stdlib only).
Operates strictly on SVG paint attributes (`fill`, `stroke`, `stop-color`) and
optional semantic `data-theme-role="..."` overrides—never mutating text nodes,
XML comments, IDs, or 8-digit hex prefixes.

Examples:
  python theme_svg.py assets/readme/en/hero-light.svg assets/readme/en/hero-dark.svg --preset swiss-vermilion
  python theme_svg.py hero-light.svg hero-dark.svg --preset swiss-vermilion --check
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Each preset defines:
#   - colors: exact 6-digit hex paint mapping for fill / stroke / stop-color attributes
#   - roles:  explicit per-element `data-theme-role="..."` paint overrides when Light and Dark
#             intentionally diverge (e.g., light carbon accent -> dark luminous vermilion)
PRESETS: dict[str, dict[str, Any]] = {
    "swiss-vermilion": {
        "colors": {
            "#F8F7F4": "#111110",
            "#E2DFD7": "#282725",
            "#E6E3DC": "#262523",
            "#ECEAE3": "#22211F",
            "#FFFFFF": "#181816",
            "#141413": "#F5F4F0",
            "#242321": "#DEDCD6",
            "#33322F": "#CCCAC4",
            "#464540": "#B5B2AA",
            "#57554E": "#A8A59E",
            "#595752": "#A3A098",
            "#62605A": "#9A9790",
            "#6B6963": "#9A9790",
            "#6F6D67": "#94918A",
            "#72706A": "#8F8C85",
            "#A43B28": "#E06B53",
            "#C24934": "#E06B53",
            "#FDF2F0": "#291815",
            "#8C3323": "#F2B8AC",
            "#F3F2EE": "#22211F",
        },
        "roles": {
            "focal-card": {"fill": "#181816", "stroke": "#3D3B37"},
            "focal-stage": {"fill": "#181816", "stroke": "#524F4A"},
            "reticle": {"fill": "#181816", "stroke": "#E06B53"},
            "accent-text": {"fill": "#E06B53"},
            "accent-arrow": {"fill": "#E06B53"},
        },
    },
    "prussian-indigo": {
        "colors": {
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
        "roles": {
            "focal-card": {"fill": "#161B24", "stroke": "#33415C"},
            "reticle": {"fill": "#161B24", "stroke": "#8BA8DE"},
            "accent-text": {"fill": "#8BA8DE"},
        },
    },
    "terracotta-studio": {
        "colors": {
            "#F7F4EE": "#161311",
            "#FFFDF9": "#201B18",
            "#E4DDD2": "#332B26",
            "#EDE6DC": "#29221E",
            "#1F1B18": "#F6F1EA",
            "#47403B": "#D1C7BE",
            "#655C55": "#A89C92",
            "#7A7068": "#9A8E84",
            "#9C4A2D": "#E28E6B",
            "#F7EAE4": "#2E201A",
        },
        "roles": {
            "focal-card": {"fill": "#201B18", "stroke": "#4D4039"},
            "reticle": {"fill": "#201B18", "stroke": "#E28E6B"},
            "accent-text": {"fill": "#E28E6B"},
        },
    },
}

TAG_RE = re.compile(r"<([a-zA-Z][\w:-]*)(\s+[^>]*?)(/?)>")
ATTR_PAINT_RE = re.compile(r'(\b(?:fill|stroke|stop-color)\s*=\s*)(["\'])(#[0-9a-fA-F]{3,8})\2')
ROLE_ATTR_RE = re.compile(r'\bdata-theme-role\s*=\s*(["\'])([^"\']+)\1')
ID_LIGHT_RE = re.compile(r'(\b(?:id|aria-labelledby)\s*=\s*["\'][^"\']*)-light-')


def derive_svg(
    src_text: str,
    color_map: dict[str, str],
    role_map: dict[str, dict[str, str]] | None = None,
    rewrite_ids: bool = True,
) -> tuple[str, list[str]]:
    norm_colors = {k.upper(): v for k, v in color_map.items()}
    roles = role_map or {}
    unmapped: list[str] = []

    def transform_tag(match: re.Match[str]) -> str:
        tag_name, attrs, self_close = match.group(1), match.group(2), match.group(3)
        role_m = ROLE_ATTR_RE.search(attrs)
        role_overrides = roles.get(role_m.group(2).strip(), {}) if role_m else {}

        def repl_paint(pm: re.Match[str]) -> str:
            prefix, quote, hex_val = pm.group(1), pm.group(2), pm.group(3)
            attr_name = prefix.split("=")[0].strip().lower()
            if attr_name in role_overrides:
                return f"{prefix}{quote}{role_overrides[attr_name]}{quote}"
            upper = hex_val.upper()
            if upper in norm_colors:
                return f"{prefix}{quote}{norm_colors[upper]}{quote}"
            if upper not in unmapped:
                unmapped.append(upper)
            return pm.group(0)

        new_attrs = ATTR_PAINT_RE.sub(repl_paint, attrs)
        if rewrite_ids:
            new_attrs = ID_LIGHT_RE.sub(r"\1-dark-", new_attrs)
            # Replace remaining `-light-` occurrences inside aria-labelledby (e.g., two IDs)
            if "aria-labelledby" in new_attrs:
                new_attrs = re.sub(
                    r'(aria-labelledby\s*=\s*["\'])([^"\']+)(["\'])',
                    lambda m: m.group(1) + m.group(2).replace("-light-", "-dark-") + m.group(3),
                    new_attrs,
                )
        return f"<{tag_name}{new_attrs}{self_close}>"

    out = TAG_RE.sub(transform_tag, src_text)
    return out, unmapped


def load_custom_map(map_path: Path) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    data = json.loads(map_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Custom theme map must be a JSON object")
    if "colors" in data and isinstance(data["colors"], dict):
        colors = data["colors"]
        roles = data.get("roles", {}) if isinstance(data.get("roles"), dict) else {}
        return colors, roles
    return data, {}


def main() -> int:
    parser = argparse.ArgumentParser(description="Derive a dark SVG deterministically from a light master SVG.")
    parser.add_argument("source", help="Input light master SVG path")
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
    if src_path == dst_path:
        print("ERROR: source and target must be different paths (refusing to overwrite master SVG).", file=sys.stderr)
        return 2

    try:
        if args.preset:
            color_map = PRESETS[args.preset]["colors"]
            role_map = PRESETS[args.preset]["roles"]
        else:
            color_map, role_map = load_custom_map(Path(args.map).expanduser().resolve())
    except Exception as exc:
        print(f"ERROR: invalid theme map: {exc}", file=sys.stderr)
        return 2

    src_text = src_path.read_text(encoding="utf-8")
    derived, unmapped = derive_svg(src_text, color_map, role_map, rewrite_ids=not args.no_id_rewrite)
    derived_lf = derived.replace("\r\n", "\n")

    if unmapped:
        print(f"NOTE: unmapped hex paint values kept as-is: {', '.join(unmapped)}", file=sys.stderr)

    if args.check:
        if not dst_path.is_file():
            print(f"DRIFT: target file missing: {dst_path}", file=sys.stderr)
            return 1
        current = dst_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        if current != derived_lf:
            print(f"DRIFT: {dst_path} differs from derived output of {src_path}", file=sys.stderr)
            return 1
        print(f"OK: {dst_path.name} matches {src_path.name}")
        return 0

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(derived_lf.encode("utf-8"))
    print(f"Derived dark SVG: {dst_path} (from {src_path.name}, preset={args.preset or 'custom'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
