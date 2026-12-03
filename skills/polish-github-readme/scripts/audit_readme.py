#!/usr/bin/env python3
"""Static and copy-smell auditor for GitHub READMEs and local visual assets.

Zero external dependencies (Python 3.10+ stdlib only).
Checks:
  - Local image/source/video references outside fenced code blocks, existence,
    size budgets, and meaningful alt text
  - Local Markdown & HTML link targets outside fenced code blocks
  - SVG XML validity, viewBox, <title>, <desc>, forbidden tags (<script>,
    <foreignObject>), and external/relative raster <image> references
  - CRLF line endings across README and referenced local SVGs
  - Copy-smell advisories (AI clichés / hype terms, dense bullets) with explicit
    inline suppression (`<!-- polish-ignore:hype -->` or `<!-- polish-ignore:bullet -->`
    or `<!-- polish-ignore -->`), plus basic local-home-path leak checks
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+[^)]*)?\)")
HTML_IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I)
HTML_SOURCE_TAG_RE = re.compile(r"<source\b[^>]*>", re.I)
HTML_VIDEO_TAG_RE = re.compile(r"<video\b[^>]*>", re.I)
HTML_SRC_RE = re.compile(r"\bsrc=[\"']([^\"']+)[\"']", re.I)
HTML_SRCSET_RE = re.compile(r"\bsrcset=[\"']([^\"']+)[\"']", re.I)
HTML_ALT_RE = re.compile(r"\balt=[\"']([^\"']*)[\"']", re.I)
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+[^)]*)?\)")
HTML_HREF_RE = re.compile(r"\bhref=[\"']([^\"']+)[\"']", re.I)
POLISH_IGNORE_RE = re.compile(r"<!--\s*polish-ignore(?:\s*:\s*([a-z0-9_,-]+))?\s*-->", re.I)
HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
INLINE_CODE_RE = re.compile(r"(`+)([^`]|(?!(?<!`)\1(?!`))`)*?\1")

UNSAFE_SVG_TAGS = {"script", "foreignObject"}
GENERIC_ALTS = {"image", "img", "banner", "hero", "screenshot", "logo", "diagram", "picture", "photo"}

EN_HYPE_PATTERNS = [
    r"\brevolutioniz(?:e|es|ed|ing)\b",
    r"\bgame[- ]chang(?:er|ing)\b",
    r"\bnext[- ]gen(?:eration)?\b",
    r"\bcutting[- ]edge\b",
    r"\bseamless(?:ly)?\b",
    r"\beffortless(?:ly)?\b",
    r"\bblazing[- ]fast\b",
    r"\bsupercharg(?:e|es|ed|ing)\b",
    r"\bdelv(?:e|es|ing)\s+into\b",
    r"\bempower(?:s|ed|ing)?\b",
    r"\bunlock(?:s|ed|ing)?\s+(?:the\s+)?(?:power|potential)\b",
]
ZH_HYPE_TERMS = [
    "赋能",
    "全面重塑",
    "革命性",
    "颠覆性",
    "降维打击",
    "一站式",
    "全链路闭环",
    "极致丝滑",
    "无缝衔接",
    "保驾护航",
]
# Basic pattern detector for common personal home directories (not a complete DLP scanner)
HOME_PATH_RE = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/)")

SVG_WARN_BYTES = 80 * 1024
RASTER_WARN_BYTES = 600 * 1024
VIDEO_WARN_BYTES = 10 * 1024 * 1024


def resolve_local(target: str, base: Path) -> tuple[Path | None, bool]:
    """Return (resolved_path, escapes_base) for local relative references."""
    if not target or target.startswith(("http://", "https://", "mailto:", "data:", "#")):
        return None, False
    clean = target.split("#", 1)[0].split("?", 1)[0].strip("<>")
    if not clean:
        return None, False
    resolved = (base / clean).resolve()
    try:
        resolved.relative_to(base.resolve())
        escapes = False
    except ValueError:
        escapes = True
    return resolved, escapes


def strip_fenced_code(lines: list[str]) -> list[tuple[int, str]]:
    """Return (1-based line_no, text) outside fenced code blocks (respects fence length)."""
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(lines, start=1):
        m = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if m:
            marker = m.group(1)
            rest = m.group(2).strip()
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            elif marker[0] == fence_char and len(marker) >= fence_len and not rest:
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue
        if not in_fence:
            out.append((idx, line))
    return out


def parse_inline_ignore_rules(line: str) -> set[str]:
    """Return rule scopes suppressed on THIS line via inline `<!-- polish-ignore[:rules] -->`."""
    rules: set[str] = set()
    for m in POLISH_IGNORE_RE.finditer(line):
        raw = m.group(1)
        if not raw:
            rules.add("all")
        else:
            for item in raw.split(","):
                item = item.strip().lower()
                if item:
                    rules.add(item)
    return rules


def audit_svg(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    advisories: list[str] = []
    raw = path.read_bytes()
    if b"\r\n" in raw:
        advisories.append("uses CRLF line endings (prefer LF)")
    if len(raw) > SVG_WARN_BYTES:
        advisories.append(f"large SVG ({len(raw) // 1024} KB > {SVG_WARN_BYTES // 1024} KB)")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"invalid SVG XML: {exc}"], advisories

    if "viewBox" not in root.attrib:
        errors.append("missing viewBox attribute")

    title_found = False
    desc_found = False
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag == "title" and (node.text or "").strip():
            title_found = True
        elif tag == "desc" and (node.text or "").strip():
            desc_found = True
        elif tag in UNSAFE_SVG_TAGS:
            errors.append(f"contains GitHub-unsafe <{tag}>")
        elif tag == "image":
            href = node.attrib.get("href") or node.attrib.get("{http://www.w3.org/1999/xlink}href", "")
            if href.startswith(("http://", "https://")) or (href and not href.startswith("data:")):
                errors.append(
                    f"SVG <image> references external/relative raster ({href[:60]}); publish composed PNG/WebP instead"
                )
        for attr in node.attrib:
            if attr.lower().startswith("on"):
                errors.append(f"contains unsafe inline event handler attribute '{attr}'")

    if not title_found:
        errors.append("missing non-empty <title>")
    if not desc_found:
        advisories.append("missing <desc> for accessibility")
    return errors, advisories


def audit_readme(readme_path: Path) -> dict[str, Any]:
    raw = readme_path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.splitlines()
    base = readme_path.parent.resolve()

    errors: list[str] = []
    advisories: list[str] = []

    if b"\r\n" in raw:
        advisories.append("README uses CRLF line endings (prefer LF)")

    # Scan personal home-path patterns across ALL lines (including code blocks)
    for line_no, line in enumerate(lines, start=1):
        priv = HOME_PATH_RE.search(line)
        if priv:
            errors.append(f"L{line_no}: possible personal home path leaked ({priv.group(0)})")

    prose_lines = strip_fenced_code(lines)
    prose_text = "\n".join(line for _, line in prose_lines)
    prose_no_comments = HTML_COMMENT_RE.sub("", prose_text)

    # 1. Inspect images & media outside fenced code blocks
    image_sources: list[str] = []
    for alt, src in MD_IMAGE_RE.findall(prose_no_comments):
        image_sources.append(src)
        alt_clean = alt.strip()
        if not alt_clean:
            errors.append(f"Markdown image missing alt text: {src}")
        elif alt_clean.lower() in GENERIC_ALTS:
            advisories.append(f"Generic image alt text '{alt_clean}' for {src}")

    for tag in HTML_IMG_TAG_RE.findall(prose_no_comments):
        src_m = HTML_SRC_RE.search(tag)
        alt_m = HTML_ALT_RE.search(tag)
        src = src_m.group(1) if src_m else ""
        if src:
            image_sources.append(src)
        alt_clean = alt_m.group(1).strip() if alt_m else ""
        if not alt_clean:
            errors.append(f"HTML <img> missing alt text: {tag[:100]}")
        elif alt_clean.lower() in GENERIC_ALTS:
            advisories.append(f"Generic HTML <img> alt text '{alt_clean}' for {src or tag[:60]}")

    for tag in HTML_SOURCE_TAG_RE.findall(prose_no_comments):
        srcset_m = HTML_SRCSET_RE.search(tag)
        if srcset_m:
            for item in srcset_m.group(1).split(","):
                candidate = item.strip().split()[0] if item.strip() else ""
                if candidate:
                    image_sources.append(candidate)
        src_m = HTML_SRC_RE.search(tag)
        if src_m:
            image_sources.append(src_m.group(1))

    local_images_checked = 0
    for src in dict.fromkeys(image_sources):
        target, escapes = resolve_local(src, base)
        if target is None:
            continue
        if escapes:
            errors.append(f"local asset path escapes repository directory: {src}")
            continue
        local_images_checked += 1
        if not target.is_file():
            errors.append(f"missing local asset: {src}")
            continue
        suffix = target.suffix.lower()
        if suffix == ".svg":
            svg_errs, svg_advs = audit_svg(target)
            errors.extend(f"{src}: {e}" for e in svg_errs)
            advisories.extend(f"{src}: {a}" for a in svg_advs)
        elif suffix in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
            size = target.stat().st_size
            if size == 0:
                errors.append(f"empty image file: {src}")
            elif size > RASTER_WARN_BYTES:
                advisories.append(f"large raster image ({size // 1024} KB > {RASTER_WARN_BYTES // 1024} KB): {src}")
        elif suffix in {".mp4", ".webm", ".mov"}:
            size = target.stat().st_size
            if size > VIDEO_WARN_BYTES:
                advisories.append(f"large local video ({size // (1024 * 1024)} MB > 10 MB): {src}")

    for tag in HTML_VIDEO_TAG_RE.findall(prose_no_comments):
        src_m = HTML_SRC_RE.search(tag)
        if src_m:
            vtarget, escapes = resolve_local(src_m.group(1), base)
            if vtarget is not None:
                if escapes:
                    errors.append(f"local video path escapes repository directory: {src_m.group(1)}")
                elif not vtarget.is_file():
                    errors.append(f"missing local video: {src_m.group(1)}")
                elif vtarget.stat().st_size > VIDEO_WARN_BYTES:
                    advisories.append(
                        f"large local video ({vtarget.stat().st_size // (1024 * 1024)} MB > 10 MB): {src_m.group(1)}"
                    )

    # 2. Inspect local links outside fenced code blocks
    links = MD_LINK_RE.findall(prose_no_comments) + HTML_HREF_RE.findall(prose_no_comments)
    local_links_checked = 0
    for href in dict.fromkeys(links):
        target, escapes = resolve_local(href, base)
        if target is None:
            continue
        if escapes:
            errors.append(f"local link escapes repository directory: {href}")
            continue
        local_links_checked += 1
        if not target.exists():
            errors.append(f"broken local link: {href}")

    # 3. Copy-smell heuristics outside fenced code blocks
    for line_no, line in prose_lines:
        suppressed = parse_inline_ignore_rules(line)
        # Strip HTML comments and inline code spans (supporting multi-backtick spans)
        clean_line = HTML_COMMENT_RE.sub("", line)
        clean_line = INLINE_CODE_RE.sub("", clean_line)

        if "all" not in suppressed and "hype" not in suppressed:
            for pat in EN_HYPE_PATTERNS:
                m = re.search(pat, clean_line, re.I)
                if m:
                    advisories.append(
                        f"L{line_no}: hype/AI-cliché phrase '{m.group(0)}' — replace with concrete mechanism"
                    )
            for term in ZH_HYPE_TERMS:
                if term in clean_line:
                    advisories.append(f"L{line_no}: 营销腔/AI腔词汇「{term}」— 建议替换为具体机制或事实")

        if "all" not in suppressed and "bullet" not in suppressed:
            if re.match(r"^\s*(?:[-*+]|\d+\.)\s+", line):
                cjk_count = len(re.findall(r"[\u4e00-\u9fff]", clean_line))
                is_cjk = cjk_count > 25
                limit = 185 if is_cjk else 380
                if len(clean_line) > limit:
                    advisories.append(
                        f"L{line_no}: dense list item ({len(clean_line)} chars > {limit}) — split or convert to table"
                    )

    return {
        "readme": str(readme_path),
        "bytes": len(raw),
        "lines": len(lines),
        "localImagesChecked": local_images_checked,
        "localLinksChecked": local_links_checked,
        "errors": errors,
        "advisories": advisories,
        "ok": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit README links, SVGs, hygiene, and copy smells.")
    parser.add_argument("readme", help="Path to README.md")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on copy/polish advisories too")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    readme_path = Path(args.readme).expanduser().resolve()
    if not readme_path.is_file():
        print(f"ERROR: README not found: {readme_path}", file=sys.stderr)
        return 2

    report = audit_readme(readme_path)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"README: {report['readme']} ({report['lines']} lines, {report['bytes']} bytes)")
        print(f"Checked: {report['localImagesChecked']} local assets, {report['localLinksChecked']} local links")
        if report["errors"]:
            print("\nErrors:")
            for item in report["errors"]:
                print(f"  [ERROR] {item}")
        if report["advisories"]:
            print("\nCopy & Polish Advisories:")
            for item in report["advisories"]:
                print(f"  [WARN]  {item}")
        if not report["errors"] and not report["advisories"]:
            print("OK: all static, SVG, link, and copy-craft checks passed.")
        elif not report["errors"]:
            print("\nOK (hard static checks passed; review advisories above).")

    if report["errors"]:
        return 1
    if args.strict and report["advisories"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
