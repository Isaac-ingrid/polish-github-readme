#!/usr/bin/env python3
"""One-command local README QA runner (static + browser DOM/SVG/WCAG + screenshots).

Zero external dependencies (Python 3.10+ stdlib + local Chrome/Chromium/Edge).

Security & Result Contract:
  - Browser mode is intended for **trusted** local repositories only. For untrusted
    repositories, run with `--skip-browser` or use `audit_readme.py` directly.
  - Each matrix cell (desktop-light 1280x900, desktop-dark 1280x900, mobile-dark
    390x844) runs BOTH `devtools_qa_probe.js` AND screenshot capture against the
    **exact same themed HTML** without hiding horizontal overflow.
  - Terminal statuses (never misleads CI):
      PASS         (exit 0): static + all browser matrix cells matched viewport & passed
      STATIC_ONLY  (exit 0): static passed; browser skipped or unavailable (without --require-browser)
      INCONCLUSIVE (exit 0, or exit 1 with --strict-viewport): all runnable checks passed,
                             but >= 1 cell had OS-clamped viewport width or unmeasured contrast
      FAIL         (exit 1): static errors, browser/SVG/overflow errors, --strict advisories,
                             or --require-browser missing
      ERROR        (exit 2): invalid arguments, missing README, explicit invalid --browser,
                             or browser subprocess crash/timeout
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
import tempfile
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
BROWSER_TIMEOUT_S = 30
VIEWPORT_TOLERANCE_PX = 20

MATRIX = [
    {"id": "desktop-light", "theme": "light", "width": 1280, "height": 900},
    {"id": "desktop-dark", "theme": "dark", "width": 1280, "height": 900},
    {"id": "mobile-dark", "theme": "dark", "width": 390, "height": 844},
]


def find_browser(explicit: str | None = None) -> tuple[str | None, str | None]:
    """Return (browser_path, error_message). Explicit invalid path returns an error."""
    if explicit:
        p = Path(explicit).expanduser()
        if p.is_file():
            return str(p.resolve()), None
        found = shutil.which(explicit)
        if found and Path(found).is_file():
            return found, None
        return None, f"Explicit --browser path is not an executable file: {explicit}"

    local_app_data = os.environ.get("LOCALAPPDATA", "")
    home = str(Path.home())
    candidates = [
        # Windows system & per-user installs
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(local_app_data, r"Google\Chrome\Application\chrome.exe") if local_app_data else "",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        os.path.join(local_app_data, r"Microsoft\Edge\Application\msedge.exe") if local_app_data else "",
        # macOS system & user installs
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        os.path.join(home, "Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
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
        if not cand:
            continue
        if os.path.isabs(cand):
            if Path(cand).is_file():
                return cand, None
        else:
            found = shutil.which(cand)
            if found and Path(found).is_file():
                return found, None
    return None, None


def make_themed_html(base_html: str, theme: str) -> str:
    """Apply Light or Dark theme tokens and <picture> media matching without masking overflow."""
    if theme == "light":
        css = (
            ":root{--bg:#ffffff;--bg-subtle:#f6f8fa;--border:#d0d7de;--fg:#1f2328;"
            "--fg-muted:#656d76;--accent:#0969da;--code-bg:rgba(175,184,193,0.2);}"
            ".markdown-alert-note{--alert-color:#0969da;}.markdown-alert-tip{--alert-color:#1a7f37;}"
            ".markdown-alert-important{--alert-color:#8250df;}.markdown-alert-warning{--alert-color:#9a6700;}"
            ".markdown-alert-caution{--alert-color:#cf222e;}"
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
    )
    return (
        base_html
        .replace('media="(prefers-color-scheme: light)"', 'media="not all"')
        .replace('media="(prefers-color-scheme: dark)"', 'media="all"')
        .replace("</style>", f"\n{css}\n</style>")
    )


def run_cell(
    browser: str,
    themed_html: str,
    probe_js: str,
    cell: dict[str, Any],
    work_dir: Path,
    screenshot_out: Path,
) -> dict[str, Any]:
    """Run probe AND screenshot on the exact same HTML inside an isolated Chrome profile."""
    cell_id = cell["id"]
    req_w, req_h = cell["width"], cell["height"]
    profile_dir = work_dir / f"profile-{cell_id}"
    profile_dir.mkdir(parents=True, exist_ok=True)

    # 1. Exact HTML file for screenshot
    page_file = work_dir / f"{cell_id}.html"
    page_file.write_text(themed_html, encoding="utf-8")

    # 2. Same HTML with non-visual QA probe script appended for DOM dump
    probe_html = themed_html.replace(
        "</body>",
        f"""<script>
window.addEventListener('load', () => {{
  const res = {probe_js.strip().rstrip(';')};
  const pre = document.createElement('pre');
  pre.id = '__qa_probe_result__';
  pre.style.display = 'none';
  pre.textContent = JSON.stringify(res);
  document.body.appendChild(pre);
}});
</script></body>""",
    )
    probe_file = work_dir / f"{cell_id}-probe.html"
    probe_file.write_text(probe_html, encoding="utf-8")

    common_flags = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={profile_dir}",
        f"--window-size={req_w},{req_h}",
    ]

    dump_proc = subprocess.run(
        [*common_flags, "--virtual-time-budget=2500", "--dump-dom", probe_file.as_uri()],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=BROWSER_TIMEOUT_S,
    )
    if dump_proc.returncode != 0:
        raise RuntimeError(f"Browser probe exited {dump_proc.returncode}: {dump_proc.stderr.strip()[:300]}")

    m = re.search(r'<pre id="__qa_probe_result__"[^>]*>([\s\S]*?)</pre>', dump_proc.stdout)
    if not m:
        raise RuntimeError(f"Browser probe did not emit __qa_probe_result__ for {cell_id}")
    probe_data = json.loads(html_mod.unescape(m.group(1)))

    # Capture screenshot from the exact same themed HTML
    shot_proc = subprocess.run(
        [
            *common_flags,
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--screenshot={screenshot_out}",
            page_file.as_uri(),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=BROWSER_TIMEOUT_S,
    )
    if shot_proc.returncode != 0 or not screenshot_out.is_file() or screenshot_out.stat().st_size == 0:
        raise RuntimeError(f"Screenshot failed for {cell_id}: {shot_proc.stderr.strip()[:300]}")

    actual_w = probe_data["viewport"]["width"]
    viewport_matched = abs(actual_w - req_w) <= VIEWPORT_TOLERANCE_PX
    inconclusive_reasons: list[str] = []
    if not viewport_matched:
        inconclusive_reasons.append(
            f"OS clamped headless viewport width to {actual_w}px (requested {req_w}px); "
            f"use chrome-devtools-mcp emulate for true {req_w}px verification"
        )
    if probe_data.get("svgAuditStatus") in {"unmeasured_no_stage", "partial"}:
        inconclusive_reasons.append(f"svgAuditStatus={probe_data['svgAuditStatus']}")

    hard_errors: list[str] = []
    if probe_data["horizontalOverflow"]:
        hard_errors.append(
            f"horizontal overflow ({probe_data['viewport']['scrollWidth']}px > {actual_w}px)"
        )
    if probe_data["summary"]["brokenImages"] > 0:
        hard_errors.append(f"{probe_data['summary']['brokenImages']} broken image(s)")
    if probe_data["summary"]["svgErrors"] > 0:
        hard_errors.append(f"{probe_data['summary']['svgErrors']} SVG error(s) on 900px stage")

    cell_status = "FAIL" if hard_errors else ("INCONCLUSIVE" if inconclusive_reasons else "PASS")
    return {
        "id": cell_id,
        "requestedTheme": cell["theme"],
        "requestedViewport": {"width": req_w, "height": req_h},
        "actualViewport": probe_data["viewport"],
        "viewportMatched": viewport_matched,
        "status": cell_status,
        "hardErrors": hard_errors,
        "inconclusiveReasons": inconclusive_reasons,
        "screenshot": str(screenshot_out),
        "probe": probe_data,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run static + real browser DOM/SVG/WCAG QA on a trusted README.")
    parser.add_argument("readme", help="Path to README.md")
    parser.add_argument("--out-dir", default=".preview", help="Directory for preview HTML, screenshots, and JSON report")
    parser.add_argument("--browser", help="Explicit Chrome/Chromium/Edge binary path")
    parser.add_argument("--require-browser", action="store_true", help="Fail if no local browser is available")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail on static copy/polish advisories (browser advisories are reported separately unless --strict-browser is set)",
    )
    parser.add_argument("--strict-browser", action="store_true", help="Fail on browser SVG advisories too")
    parser.add_argument("--strict-viewport", action="store_true", help="Treat INCONCLUSIVE viewport clamps as FAIL")
    parser.add_argument("--skip-browser", action="store_true", help="Run only static audit + preview generation")
    args = parser.parse_args()

    readme_path = Path(args.readme).expanduser().resolve()
    if not readme_path.is_file():
        print(f"ERROR: README not found: {readme_path}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = readme_path.stem.replace(".", "-")
    child_env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

    # Validate browser choice upfront before writing partial outputs
    browser: str | None = None
    if not args.skip_browser:
        browser, browser_err = find_browser(args.browser)
        if browser_err:
            print(f"ERROR: {browser_err}", file=sys.stderr)
            print("RESULT: ERROR")
            return 2

    # 1. Static audit
    audit_proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "audit_readme.py"), str(readme_path), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=child_env,
        timeout=30,
    )
    if audit_proc.returncode not in (0, 1) or not audit_proc.stdout.strip():
        print(f"ERROR: audit_readme.py failed: {audit_proc.stderr.strip()}", file=sys.stderr)
        print("RESULT: ERROR")
        return 2
    audit_report = json.loads(audit_proc.stdout)

    # 2. Preview HTML generation
    preview_html = out_dir / f"{stem}-preview.html"
    prev_proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "render_github_preview.py"), str(readme_path), "--out", str(preview_html)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=child_env,
        timeout=30,
    )
    if prev_proc.returncode != 0:
        print(f"ERROR: render_github_preview.py failed: {prev_proc.stderr.strip()}", file=sys.stderr)
        print("RESULT: ERROR")
        return 2

    cells: list[dict[str, Any]] = []
    browser_runtime_error: str | None = None

    if browser:
        probe_js = (SCRIPTS_DIR / "devtools_qa_probe.js").read_text(encoding="utf-8")
        base_html = preview_html.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory(prefix="polish-readme-qa-") as tmp:
            work_dir = Path(tmp)
            try:
                for cell in MATRIX:
                    themed = make_themed_html(base_html, cell["theme"])
                    shot_path = out_dir / f"{stem}-{cell['id']}-fold.png"
                    cells.append(run_cell(browser, themed, probe_js, cell, work_dir, shot_path))
            except Exception as exc:
                browser_runtime_error = str(exc)

    # Determine honest overall status & exit code
    static_fail = len(audit_report["errors"]) > 0 or (args.strict and len(audit_report["advisories"]) > 0)
    browser_missing_fail = args.require_browser and not browser
    any_cell_fail = any(c["status"] == "FAIL" for c in cells)
    any_browser_advisory_fail = args.strict_browser and any(
        c["probe"]["summary"]["svgAdvisories"] > 0 for c in cells
    )
    any_inconclusive = any(c["status"] == "INCONCLUSIVE" for c in cells)

    if browser_runtime_error:
        result = "ERROR"
        exit_code = 2
    elif static_fail or browser_missing_fail or any_cell_fail or any_browser_advisory_fail:
        result = "FAIL"
        exit_code = 1
    elif not browser:
        result = "STATIC_ONLY"
        exit_code = 0
    elif any_inconclusive:
        result = "FAIL" if args.strict_viewport else "INCONCLUSIVE"
        exit_code = 1 if args.strict_viewport else 0
    else:
        result = "PASS"
        exit_code = 0

    report = {
        "result": result,
        "readme": str(readme_path),
        "previewHtml": str(preview_html),
        "browserUsed": browser,
        "browserRuntimeError": browser_runtime_error,
        "staticAudit": audit_report,
        "matrixCells": cells,
    }
    report_path = out_dir / f"{stem}-qa-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # Structured console output
    print(f"QA Report: {readme_path.name}")
    print(f"  Static audit: errors={len(audit_report['errors'])}, advisories={len(audit_report['advisories'])}")
    for e in audit_report["errors"]:
        print(f"    [STATIC ERROR] {e}")
    for a in audit_report["advisories"]:
        print(f"    [STATIC WARN]  {a}")

    if browser_runtime_error:
        print(f"  Browser ERROR: {browser_runtime_error}")
    elif not browser:
        print("  Browser QA:   skipped (no local browser detected or --skip-browser passed)")
    else:
        for c in cells:
            vp = c["actualViewport"]
            s = c["probe"]["summary"]
            srcs = [Path(i["currentSrc"]).name for i in c["probe"]["images"] if i["currentSrc"]]
            print(
                f"  Cell {c['id']:13s} [{c['status']:12s}] actual={vp['width']}x{vp['height']} "
                f"images={s['imagesChecked']} (broken={s['brokenImages']}) "
                f"900pxStageSVGs={s['svgsCheckedOn900pxStage']} (err={s['svgErrors']}, adv={s['svgAdvisories']}, "
                f"unmeasuredAA={s['unmeasuredContrastCount']}) activeImgs={srcs}"
            )
            for err in c["hardErrors"]:
                print(f"    [ERROR] {err}")
            for reason in c["inconclusiveReasons"]:
                print(f"    [INCONCLUSIVE] {reason}")
        # Print per-SVG detail once from the first desktop cell (900px stage)
        if cells:
            print("  SVG 900px QA stage details:")
            for svg in cells[0]["probe"]["svgs"]:
                mc = f"{svg['minContrast']}:1" if svg.get("minContrast") is not None else "n/a"
                print(
                    f"    {svg['src']} ({svg['textCount']} texts, measuredAA={svg['measuredContrastCount']}, "
                    f"unmeasured={svg['unmeasuredContrastCount']}, minContrast={mc}) errors={len(svg['errors'])}"
                )
                for err in svg["errors"]:
                    print(f"      [SVG ERROR] {err}")

    print(f"  JSON report:  {report_path}")
    print(f"RESULT: {result}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
