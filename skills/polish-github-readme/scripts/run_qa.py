#!/usr/bin/env python3
"""One-command end-to-end README QA runner (static + Chrome DOM/SVG/WCAG + screenshots).

Zero external dependencies (Python 3.10+ stdlib + local Chrome/Chromium/Edge).
Runs:
  1. Static & copy-smell audit (`audit_readme.py`)
  2. Dual-theme GitHub HTML preview generation (`render_github_preview.py`)
  3. Real browser execution of `devtools_qa_probe.js` (broken images, SVG clipping,
     border overflow, text overlap, rendered font sizes, WCAG 2.1 contrast, mobile overflow)
  4. Desktop Light (1280x900), Desktop Dark (1280x900), and Mobile Dark (390x844) screenshots

Usage:
  python run_qa.py /path/to/README.md --out-dir .preview [--strict] [--skip-browser]
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent


def find_browser(explicit: str | None = None) -> str | None:
    if explicit:
        return explicit if Path(explicit).exists() else shutil.which(explicit)
    candidates = [
        # Windows
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        # macOS
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        # Linux / PATH
        "google-chrome",
        "chromium",
        "chromium-browser",
        "chrome",
        "msedge",
    ]
    for cand in candidates:
        if os.path.isabs(cand):
            if Path(cand).is_file():
                return cand
        else:
            found = shutil.which(cand)
            if found:
                return found
    return None


def make_themed_html(base_html: str, mode: str, mobile_width: int | None = None) -> str:
    mobile_css = (
        f"html,body{{width:{mobile_width}px;max-width:{mobile_width}px;overflow-x:hidden;margin:0;}}"
        f"body{{padding:14px 14px 40px;}}.markdown-body{{max-width:100%;}}"
        if mobile_width
        else ""
    )
    if mode == "light":
        css = (
            ":root{--bg:#ffffff;--bg-subtle:#f6f8fa;--border:#d0d7de;--fg:#1f2328;"
            "--fg-muted:#656d76;--accent:#0969da;--code-bg:rgba(175,184,193,0.2);}"
            + mobile_css
        )
        return (
            base_html
            .replace('media="(prefers-color-scheme: dark)"', 'media="not all"')
            .replace('media="(prefers-color-scheme: light)"', 'media="all"')
            .replace("</style>", f"\n{css}\n</style>")
        )
    css = (
        ":root{--bg:#0d1117;--bg-subtle:#161b22;--border:#30363d;--fg:#e6edf3;"
        "--fg-muted:#848d97;--accent:#4493f8;--code-bg:rgba(110,118,129,0.4);}"
        ".markdown-alert-note{--alert-color:#4493f8;}.markdown-alert-tip{--alert-color:#3fb950;}"
        ".markdown-alert-important{--alert-color:#ab7df8;}.markdown-alert-warning{--alert-color:#d29922;}"
        ".markdown-alert-caution{--alert-color:#f85149;}"
        + mobile_css
    )
    return (
        base_html
        .replace('media="(prefers-color-scheme: light)"', 'media="not all"')
        .replace('media="(prefers-color-scheme: dark)"', 'media="all"')
        .replace("</style>", f"\n{css}\n</style>")
    )


def run_probe(browser: str, html_path: Path, probe_js: str, width: int, height: int, work_dir: Path, tag: str) -> dict[str, Any]:
    base_html = html_path.read_text(encoding="utf-8")
    runner = base_html.replace(
        "</body>",
        f"""<script>
window.addEventListener('load', () => {{
  const res = {probe_js.strip().rstrip(';')};
  const pre = document.createElement('pre');
  pre.id = '__qa_probe_result__';
  pre.textContent = JSON.stringify(res);
  document.body.appendChild(pre);
}});
</script></body>""",
    )
    runner_file = work_dir / f".probe-{tag}.html"
    runner_file.write_text(runner, encoding="utf-8")
    try:
        proc = subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                f"--window-size={width},{height}",
                "--virtual-time-budget=2500",
                "--dump-dom",
                runner_file.as_uri(),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
    finally:
        runner_file.unlink(missing_ok=True)

    m = re.search(r'<pre id="__qa_probe_result__">([\s\S]*?)</pre>', proc.stdout)
    if not m:
        raise RuntimeError(f"Browser probe did not emit __qa_probe_result__ for {tag}")
    return json.loads(html_mod.unescape(m.group(1)))


def capture_shot(browser: str, html_text: str, out_png: Path, width: int, height: int, dpr: int = 2) -> None:
    tmp_html = out_png.with_suffix(".tmp.html")
    tmp_html.write_text(html_text, encoding="utf-8")
    try:
        subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--window-size={width},{height}",
                f"--force-device-scale-factor={dpr}",
                f"--screenshot={out_png}",
                tmp_html.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    finally:
        tmp_html.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full static + Chrome DOM/SVG/WCAG QA on a README.")
    parser.add_argument("readme", help="Path to README.md")
    parser.add_argument("--out-dir", default=".preview", help="Directory for preview HTML, screenshots, and JSON report")
    parser.add_argument("--browser", help="Explicit Chrome/Chromium/Edge binary path")
    parser.add_argument("--strict", action="store_true", help="Fail on copy/polish advisories as well as hard errors")
    parser.add_argument("--skip-browser", action="store_true", help="Run only static audit + preview generation")
    args = parser.parse_args()

    readme_path = Path(args.readme).expanduser().resolve()
    if not readme_path.is_file():
        print(f"ERROR: README not found: {readme_path}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = readme_path.stem.replace(".", "-")

    # 1. Static audit
    audit_proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "audit_readme.py"), str(readme_path), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    audit_report = json.loads(audit_proc.stdout)

    # 2. Preview build
    preview_html = out_dir / f"{stem}-preview.html"
    subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "render_github_preview.py"), str(readme_path), "--out", str(preview_html)],
        check=True,
        stdout=subprocess.DEVNULL,
    )

    desktop_probe: dict[str, Any] | None = None
    mobile_probe: dict[str, Any] | None = None
    screenshots: dict[str, str] = {}
    browser = None if args.skip_browser else find_browser(args.browser)

    if browser:
        probe_js = (SCRIPTS_DIR / "devtools_qa_probe.js").read_text(encoding="utf-8")
        base_html = preview_html.read_text(encoding="utf-8")

        desktop_probe = run_probe(browser, preview_html, probe_js, 1280, 900, out_dir, f"{stem}-desktop")
        mobile_probe = run_probe(browser, preview_html, probe_js, 390, 844, out_dir, f"{stem}-mobile")

        light_png = out_dir / f"{stem}-desktop-light-fold.png"
        dark_png = out_dir / f"{stem}-desktop-dark-fold.png"
        mobile_png = out_dir / f"{stem}-mobile-dark-fold.png"
        capture_shot(browser, make_themed_html(base_html, "light"), light_png, 1280, 900, dpr=2)
        capture_shot(browser, make_themed_html(base_html, "dark"), dark_png, 1280, 900, dpr=2)
        capture_shot(browser, make_themed_html(base_html, "dark", mobile_width=390), mobile_png, 390, 844, dpr=2)
        screenshots = {
            "desktopLightFold": str(light_png),
            "desktopDarkFold": str(dark_png),
            "mobileDarkFold": str(mobile_png),
        }

    report = {
        "readme": str(readme_path),
        "previewHtml": str(preview_html),
        "browserUsed": browser,
        "staticAudit": audit_report,
        "desktopProbe": desktop_probe,
        "mobileProbe": {
            "ok": mobile_probe["ok"],
            "horizontalOverflow": mobile_probe["horizontalOverflow"],
            "viewport": mobile_probe["viewport"],
        } if mobile_probe else None,
        "screenshots": screenshots,
    }
    report_path = out_dir / f"{stem}-qa-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # Human-readable summary
    print(f"QA Report: {readme_path.name}")
    print(f"  Static audit:  errors={len(audit_report['errors'])}, advisories={len(audit_report['advisories'])}")
    for e in audit_report["errors"]:
        print(f"    [STATIC ERROR] {e}")
    for a in audit_report["advisories"]:
        print(f"    [STATIC WARN]  {a}")

    hard_fail = len(audit_report["errors"]) > 0
    if args.strict and audit_report["advisories"]:
        hard_fail = True

    if desktop_probe:
        s = desktop_probe["summary"]
        print(
            f"  Chrome QA:     images={s['imagesChecked']} (broken={s['brokenImages']}), "
            f"svgs={s['svgsChecked']} (errors={s['svgErrors']}, advisories={s['svgAdvisories']}), "
            f"desktopOverflow={desktop_probe['horizontalOverflow']}, mobileOverflow={mobile_probe['horizontalOverflow']}"
        )
        for svg in desktop_probe["svgs"]:
            mc = f"minContrast={svg.get('minContrast')}:1" if svg.get("minContrast") else "minContrast=n/a"
            print(f"    SVG {svg['src']} ({svg['textCount']} texts, {mc}) errors={len(svg['errors'])}")
            for err in svg["errors"]:
                print(f"      [SVG ERROR] {err}")
        if not desktop_probe["ok"] or (mobile_probe and mobile_probe["horizontalOverflow"]):
            hard_fail = True
        print(f"  Screenshots:   {out_dir}")
    else:
        print("  Chrome QA:     skipped (no local Chrome/Chromium/Edge detected or --skip-browser passed)")

    print(f"  JSON report:   {report_path}")
    print("RESULT:", "PASS" if not hard_fail else "FAIL")
    return 1 if hard_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
