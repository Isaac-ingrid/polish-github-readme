#!/usr/bin/env python3
"""Render a constrained local Light/Dark HTML preview for trusted README files.

Zero external dependencies (Python 3.10+ stdlib only).

Scope & Security Notes:
  - Intended for **trusted** local repositories only. Do not open untrusted
    third-party READMEs in a local browser preview without review.
  - Rejects local asset references that escape the README's directory tree.
  - Strips active content (<script>, <foreignObject>, inline on* handlers,
    javascript: URIs) before writing preview HTML or mounting SVGs in the
    900px inspection stage.
  - This is a lightweight media & layout preview (not a full GFM parser:
    nested lists, footnotes, Mermaid rendering, and complex HTML tables
    should be verified on live GitHub).
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

RAW_HTML_BLOCK_PREFIXES = (
    "<p", "</p", "<div", "</div", "<details", "</details", "<summary", "</summary",
    "<table", "</table", "<thead", "</thead", "<tbody", "</tbody", "<tr", "</tr",
    "<td", "</td", "<th", "</th", "<img", "<picture", "</picture", "<source", "<video", "</video",
    "<hr", "<br", "<h1", "<h2", "<h3", "<h4", "<sub", "<sup", "<a ", "<strong", "<em", "<span", "</", "<!--",
)

LOCAL_SRC_RE = re.compile(r'(<(?:img|video)\b[^>]*\bsrc=)(["\'])([^"\']+)\2', re.I)
LOCAL_SRCSET_RE = re.compile(r'(<source\b[^>]*\bsrcset=)(["\'])([^"\']+)\2', re.I)
MD_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+[^)]*)?\)")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
INLINE_CODE_RE = re.compile(r"(`+)((?:[^`]|(?!(?<!`)\1(?!`))`)+?)\1")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
ALERT_HEADER_RE = re.compile(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$", re.I)

# Active-content sanitization patterns for local preview hygiene
SCRIPT_BLOCK_RE = re.compile(r"<(?:script|foreignObject)\b[^>]*>[\s\S]*?</(?:script|foreignObject)>", re.I)
SCRIPT_SELF_RE = re.compile(r"<(?:script|foreignObject)\b[^>]*/?>", re.I)
EVENT_ATTR_RE = re.compile(r"\s+on[a-z]+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", re.I)
JS_URI_RE = re.compile(r"(href|src|srcset)\s*=\s*([\"'])\s*javascript:[^\"']*\2", re.I)


def sanitize_fragment(fragment: str) -> str:
    fragment = SCRIPT_BLOCK_RE.sub("", fragment)
    fragment = SCRIPT_SELF_RE.sub("", fragment)
    fragment = EVENT_ATTR_RE.sub("", fragment)
    fragment = JS_URI_RE.sub(r'\1=\2#\2', fragment)
    return fragment


def resolve_local_file(src: str, base: Path) -> Path | None:
    """Resolve local file strictly within `base` (prevents ../ traversal)."""
    if not src or src.startswith(("http://", "https://", "data:", "#")):
        return None
    clean = src.split("#", 1)[0].split("?", 1)[0].strip("<>")
    if not clean:
        return None
    resolved = (base / clean).resolve()
    try:
        resolved.relative_to(base.resolve())
    except ValueError:
        return None
    return resolved if resolved.is_file() else None


def split_table_row(row_line: str) -> list[str]:
    """Split a Markdown table row on unescaped pipes outside backticks."""
    s = row_line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    cells: list[str] = []
    buf: list[str] = []
    in_code = False
    escaped = False
    for ch in s:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "`":
            in_code = not in_code
            buf.append(ch)
            continue
        if ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
            continue
        buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def render_inline(text: str, base: Path, seen_svgs: list[tuple[str, Path]]) -> str:
    placeholders: dict[str, str] = {}

    def stash(val: str) -> str:
        key = f"\x00PH{len(placeholders)}\x00"
        placeholders[key] = val
        return key

    # Preserve safe inline comments stripped cleanly
    text = re.sub(r"<!--[\s\S]*?-->", "", text)

    # Inline code first so characters inside backticks are escaped and never parsed
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(2))}</code>")

    text = INLINE_CODE_RE.sub(repl_code, text)

    # Markdown images
    def repl_img(m: re.Match[str]) -> str:
        alt, src = m.group(1), m.group(2)
        target = resolve_local_file(src, base)
        final_src = target.as_uri() if target else src
        if target and target.suffix.lower() == ".svg":
            seen_svgs.append((src, target))
        return stash(f'<img src="{html.escape(final_src)}" alt="{html.escape(alt)}" style="max-width:100%;">')

    text = MD_IMG_RE.sub(repl_img, text)

    # Markdown links
    def repl_link(m: re.Match[str]) -> str:
        label, href = m.group(1), m.group(2)
        safe_href = "#" if href.strip().lower().startswith("javascript:") else href
        return stash(f'<a href="{html.escape(safe_href)}">{html.escape(label)}</a>')

    text = MD_LINK_RE.sub(repl_link, text)

    # Escape remaining raw characters before bold/italic formatting
    text = html.escape(text)
    text = BOLD_RE.sub(r"<strong>\1</strong>", text)
    text = ITALIC_RE.sub(r"<em>\1</em>", text)

    for _ in range(2):
        for k, v in placeholders.items():
            text = text.replace(k, v)
    return text


def rewrite_html_media(line: str, base: Path, seen_svgs: list[tuple[str, Path]]) -> str:
    line = sanitize_fragment(line)

    def repl(m: re.Match[str]) -> str:
        prefix, quote, src = m.group(1), m.group(2), m.group(3)
        target = resolve_local_file(src, base)
        if target:
            if target.suffix.lower() == ".svg":
                seen_svgs.append((src, target))
            return f"{prefix}{quote}{target.as_uri()}{quote}"
        return m.group(0)

    line = LOCAL_SRC_RE.sub(repl, line)
    return LOCAL_SRCSET_RE.sub(repl, line)


def markdown_to_html(md_text: str, base: Path) -> tuple[str, list[tuple[str, Path]]]:
    lines = md_text.splitlines()
    out: list[str] = []
    seen_svgs: list[tuple[str, Path]] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block (matches exact closing fence length)
        fm = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fm:
            marker = fm.group(1)
            fchar = marker[0]
            flen = len(marker)
            lang = fm.group(2).strip()
            code_lines: list[str] = []
            i += 1
            while i < n:
                cm = re.match(r"^\s*(`{3,}|~{3,})\s*$", lines[i])
                if cm and cm.group(1)[0] == fchar and len(cm.group(1)) >= flen:
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Raw HTML block lines (sanitized)
        if stripped.lower().startswith(RAW_HTML_BLOCK_PREFIXES):
            out.append(rewrite_html_media(line, base, seen_svgs))
            i += 1
            continue

        # ATX Heading
        hm = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            content = render_inline(hm.group(2).strip(), base, seen_svgs)
            slug = re.sub(r"[^\w\u4e00-\u9fff\- ]+", "", hm.group(2).strip().lower()).replace(" ", "-")
            out.append(f'<h{lvl} id="{html.escape(slug)}">{content}</h{lvl}>')
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(?:-{3,}|\*{3,}|_{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1].strip()):
            headers = split_table_row(stripped)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{render_inline(h, base, seen_svgs)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                cells = "".join(f"<td>{render_inline(c, base, seen_svgs)}</td>" for c in r)
                tbody_rows.append(f"<tr>{cells}</tr>")
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{''.join(tbody_rows)}</tbody></table>")
            continue

        # Blockquote / GitHub Alert
        if stripped.startswith(">"):
            bq: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip().lstrip(">").strip())
                i += 1
            alert_m = ALERT_HEADER_RE.match(bq[0]) if bq else None
            if alert_m:
                kind = alert_m.group(1).lower()
                label = alert_m.group(1).capitalize()
                body_lines = [b for b in bq[1:] if b]
                inner = "<br>".join(render_inline(b, base, seen_svgs) for b in body_lines)
                out.append(
                    f'<div class="markdown-alert markdown-alert-{kind}">'
                    f'<p class="markdown-alert-title">{label}</p><p>{inner}</p></div>'
                )
            else:
                inner = "<br>".join(render_inline(b, base, seen_svgs) for b in bq if b)
                out.append(f"<blockquote><p>{inner}</p></blockquote>")
            continue

        # Unordered / ordered list
        if re.match(r"^(?:[-*+]|\d+\.)\s+", stripped):
            ordered = bool(re.match(r"^\d+\.\s+", stripped))
            tag = "ol" if ordered else "ul"
            items: list[str] = []
            while i < n:
                s = lines[i].strip()
                lm = re.match(r"^(?:\d+\.|[-*+])\s+(.*)$", s)
                if lm:
                    items.append(lm.group(1))
                    i += 1
                elif lines[i].startswith(("  ", "\t")) and items and s:
                    items[-1] += " " + s.lstrip(">").strip()
                    i += 1
                else:
                    break
            rendered = "".join(f"<li>{render_inline(it, base, seen_svgs)}</li>" for it in items)
            out.append(f"<{tag}>{rendered}</{tag}>")
            continue

        # Plain paragraph
        para: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "```", "~~~"))
                or nxt.lower().startswith(RAW_HTML_BLOCK_PREFIXES)
                or re.match(r"^(?:[-*+]|\d+\.)\s+", nxt)
            ):
                break
            para.append(nxt)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para), base, seen_svgs)}</p>")

    # Deduplicate seen SVGs preserving order
    dedup: list[tuple[str, Path]] = []
    seen_keys: set[str] = set()
    for src, p in seen_svgs:
        key = str(p)
        if key not in seen_keys:
            seen_keys.add(key)
            dedup.append((src, p))
    return "\n".join(out), dedup


def build_svg_stage(svgs: list[tuple[str, Path]]) -> str:
    blocks: list[str] = []
    for src, path in svgs:
        raw_svg = path.read_text(encoding="utf-8")
        raw_svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", raw_svg)
        raw_svg = sanitize_fragment(raw_svg)
        blocks.append(
            f'<div class="polish-svg-slot" data-src="{html.escape(src)}">{raw_svg}</div>'
        )
    return "\n".join(blocks)


PREVIEW_CSS = """
:root {
  color-scheme: light dark;
  --bg: #ffffff;
  --bg-subtle: #f6f8fa;
  --border: #d0d7de;
  --fg: #1f2328;
  --fg-muted: #656d76;
  --accent: #0969da;
  --code-bg: rgba(175, 184, 193, 0.2);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0d1117;
    --bg-subtle: #161b22;
    --border: #30363d;
    --fg: #e6edf3;
    --fg-muted: #848d97;
    --accent: #4493f8;
    --code-bg: rgba(110, 118, 129, 0.4);
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 24px 16px 64px;
  background: var(--bg);
  color: var(--fg);
  font: 16px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", "PingFang SC", "Microsoft YaHei", Helvetica, Arial, sans-serif;
}
.markdown-body {
  max-width: 896px;
  margin: 0 auto;
  word-wrap: break-word;
}
.markdown-body h1, .markdown-body h2, .markdown-body h3, .markdown-body h4 {
  margin: 24px 0 14px;
  font-weight: 600;
  line-height: 1.25;
}
.markdown-body h1, .markdown-body h2 {
  padding-bottom: 0.3em;
  border-bottom: 1px solid var(--border);
}
.markdown-body p { margin: 0 0 16px; }
.markdown-body a { color: var(--accent); text-decoration: none; }
.markdown-body a:hover { text-decoration: underline; }
.markdown-body img, .markdown-body video { max-width: 100%; height: auto; border-radius: 6px; }
.markdown-body ul, .markdown-body ol { padding-left: 1.8em; margin: 0 0 16px; }
.markdown-body li { margin: 4px 0; }
.markdown-body blockquote {
  margin: 0 0 16px;
  padding: 0 1em;
  color: var(--fg-muted);
  border-left: 0.25em solid var(--border);
}
.markdown-alert {
  padding: 10px 16px;
  margin: 0 0 16px;
  border-left: 0.25em solid var(--alert-color, var(--accent));
  border-radius: 0 6px 6px 0;
  background: var(--bg-subtle);
}
.markdown-alert-title {
  margin: 0 0 6px !important;
  font-weight: 600;
  font-size: 14px;
  color: var(--alert-color, var(--accent));
}
.markdown-alert p:last-child { margin-bottom: 0; }
.markdown-alert-note { --alert-color: #0969da; }
.markdown-alert-tip { --alert-color: #1a7f37; }
.markdown-alert-important { --alert-color: #8250df; }
.markdown-alert-warning { --alert-color: #9a6700; }
.markdown-alert-caution { --alert-color: #cf222e; }
@media (prefers-color-scheme: dark) {
  .markdown-alert-note { --alert-color: #4493f8; }
  .markdown-alert-tip { --alert-color: #3fb950; }
  .markdown-alert-important { --alert-color: #ab7df8; }
  .markdown-alert-warning { --alert-color: #d29922; }
  .markdown-alert-caution { --alert-color: #f85149; }
}
.markdown-body code {
  padding: 0.2em 0.4em;
  font-size: 85%;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  background: var(--code-bg);
  border-radius: 6px;
}
.markdown-body pre {
  padding: 16px;
  overflow: auto;
  font-size: 85%;
  line-height: 1.45;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 6px;
  margin: 0 0 16px;
}
.markdown-body pre code { padding: 0; background: transparent; font-size: 100%; }
.markdown-body table {
  border-collapse: collapse;
  width: 100%;
  margin: 0 0 16px;
  display: block;
  overflow-x: auto;
}
.markdown-body th, .markdown-body td {
  padding: 8px 13px;
  border: 1px solid var(--border);
  text-align: left;
}
.markdown-body th { background: var(--bg-subtle); font-weight: 600; }
.markdown-body details {
  padding: 10px 14px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg-subtle);
  margin: 0 0 12px;
}
.markdown-body summary { cursor: pointer; }
#__polish_svg_stage {
  position: fixed;
  left: -10000px;
  top: 0;
  width: 900px;
  visibility: hidden;
  pointer-events: none;
}
#__polish_svg_stage .polish-svg-slot svg {
  display: block;
  width: 900px;
  height: auto;
}
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a constrained local Light/Dark HTML preview for trusted README files."
    )
    parser.add_argument("readme", help="Path to README.md")
    parser.add_argument("--out", required=True, help="Output HTML path")
    args = parser.parse_args()

    readme_path = Path(args.readme).expanduser().resolve()
    if not readme_path.is_file():
        print(f"ERROR: README not found: {readme_path}", file=sys.stderr)
        return 2

    body_html, svgs = markdown_to_html(readme_path.read_text(encoding="utf-8"), readme_path.parent)
    stage_html = build_svg_stage(svgs)

    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>Local README Preview — {html.escape(readme_path.name)}</title>
  <style>{PREVIEW_CSS}</style>
</head>
<body>
  <article class="markdown-body">
{body_html}
  </article>
  <div id="__polish_svg_stage" aria-hidden="true">
{stage_html}
  </div>
</body>
</html>
"""
    out_path = Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    print(f"Preview written: {out_path} ({len(svgs)} local SVGs mounted in 900px QA stage)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
