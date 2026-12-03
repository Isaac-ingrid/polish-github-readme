#!/usr/bin/env python3
"""Regression & negative-control test suite for polish-github-readme scripts.

Zero external dependencies (Python 3.10+ stdlib unittest only).
Run with:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "polish-github-readme" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import run_qa  # noqa: E402

CHILD_ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


def run_py(script_name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script_name), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=CHILD_ENV,
        timeout=60,
    )


class TestAuditReadme(unittest.TestCase):
    def test_repo_readmes_pass_strict(self) -> None:
        for name in ("README.md", "README.zh-CN.md"):
            proc = run_py("audit_readme.py", str(REPO_ROOT / name), "--strict")
            self.assertEqual(proc.returncode, 0, msg=f"{name} failed:\n{proc.stdout}\n{proc.stderr}")
            self.assertIn("OK: all static, SVG, link, and copy-craft checks passed.", proc.stdout)

    def test_catches_broken_link_traversal_and_unsafe_svg(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            (Path(tmp) / "outside.svg").write_text("<svg viewBox='0 0 10 10'><title>x</title></svg>", encoding="utf-8")
            (root / "bad.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" onload="alert(1)">'
                "<title>bad</title><script>alert(1)</script></svg>",
                encoding="utf-8",
            )
            readme = root / "README.md"
            readme.write_text(
                "# Demo\n\n"
                "![Valid alt](./bad.svg)\n"
                "![Escape](../outside.svg)\n"
                "[Missing](./does-not-exist.md)\n",
                encoding="utf-8",
            )
            proc = run_py("audit_readme.py", str(readme), "--json")
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            joined = "\n".join(data["errors"])
            self.assertIn("GitHub-unsafe <script>", joined)
            self.assertIn("unsafe inline event handler", joined)
            self.assertIn("escapes repository directory", joined)
            self.assertIn("broken local link", joined)

    def test_ignores_fenced_code_images_but_catches_home_path_in_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme = root / "README.md"
            readme.write_text(
                "# Demo\n\n"
                "````markdown\n"
                "```sh\n"
                "![fictional](./missing-in-code.png)\n"
                "```\n"
                "````\n",
                encoding="utf-8",
                newline="\n",
            )
            ok_proc = run_py("audit_readme.py", str(readme), "--strict")
            self.assertEqual(ok_proc.returncode, 0, msg=ok_proc.stdout)

            readme.write_text(
                "# Demo\n\n"
                "```sh\n"
                "cat /Users/alice/private.key\n"
                "```\n",
                encoding="utf-8",
                newline="\n",
            )
            leak_proc = run_py("audit_readme.py", str(readme), "--json")
            self.assertEqual(leak_proc.returncode, 1)
            data = json.loads(leak_proc.stdout)
            self.assertTrue(any("personal home path" in e for e in data["errors"]))

    def test_scoped_polish_ignore_only_suppresses_requested_rule_on_same_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            readme = Path(tmp) / "README.md"
            long_words = "word " * 90
            readme.write_text(
                "# Demo\n\n"
                f"- Seamlessly {long_words} <!-- polish-ignore:hype -->\n"
                "- This next line seamlessly breaks if ignore leaks.\n",
                encoding="utf-8",
                newline="\n",
            )
            proc = run_py("audit_readme.py", str(readme), "--strict", "--json")
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            advs = data["advisories"]
            # Line 3 hype was suppressed, but line 3 dense bullet was NOT suppressed
            self.assertFalse(any("L3: hype" in a for a in advs))
            self.assertTrue(any("L3: dense list item" in a for a in advs))
            # Line 4 hype was NOT suppressed by line 3's ignore comment
            self.assertTrue(any("L4: hype" in a for a in advs))


class TestThemeSvg(unittest.TestCase):
    def test_all_four_repo_svg_pairs_have_zero_drift(self) -> None:
        pairs = [
            ("assets/readme/en/hero-light.svg", "assets/readme/en/hero-dark.svg"),
            ("assets/readme/en/pipeline-light.svg", "assets/readme/en/pipeline-dark.svg"),
            ("assets/readme/zh-CN/hero-light.svg", "assets/readme/zh-CN/hero-dark.svg"),
            ("assets/readme/zh-CN/pipeline-light.svg", "assets/readme/zh-CN/pipeline-dark.svg"),
        ]
        for light_rel, dark_rel in pairs:
            proc = run_py(
                "theme_svg.py",
                str(REPO_ROOT / light_rel),
                str(REPO_ROOT / dark_rel),
                "--preset",
                "swiss-vermilion",
                "--check",
            )
            self.assertEqual(proc.returncode, 0, msg=f"Drift on {dark_rel}:\n{proc.stdout}\n{proc.stderr}")
            self.assertEqual(proc.stderr.strip(), "", msg=f"Unexpected unmapped hex warnings: {proc.stderr}")

    def test_refuses_in_place_overwrite_and_detects_drift(self) -> None:
        src = REPO_ROOT / "assets/readme/en/hero-light.svg"
        same_proc = run_py("theme_svg.py", str(src), str(src), "--preset", "swiss-vermilion")
        self.assertEqual(same_proc.returncode, 2)

        with tempfile.TemporaryDirectory() as tmp:
            drifted = Path(tmp) / "hero-dark.svg"
            drifted.write_text("<svg viewBox='0 0 10 10'><title>drift</title></svg>", encoding="utf-8")
            drift_proc = run_py("theme_svg.py", str(src), str(drifted), "--preset", "swiss-vermilion", "--check")
            self.assertEqual(drift_proc.returncode, 1)


class TestRenderGithubPreview(unittest.TestCase):
    def test_sanitizes_active_content_blocks_traversal_and_renders_alerts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            (Path(tmp) / "secret.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>secret</title></svg>',
                encoding="utf-8",
            )
            (root / "evil.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                "<title>evil</title><script>window.pwned=1</script>"
                '<rect width="100" height="100" fill="#FFFFFF" onclick="alert(1)"/></svg>',
                encoding="utf-8",
            )
            readme = root / "README.md"
            readme.write_text(
                "# Preview Security\n\n"
                "> [!IMPORTANT]\n"
                "> Trusted repos only.\n\n"
                "| Expr | Value |\n"
                "| --- | --- |\n"
                "| `a | b` | escaped \\| pipe |\n\n"
                '<img src="./evil.svg" alt="Evil test" onerror="alert(1)">\n'
                "![Traversal](../secret.svg)\n"
                '<a href="javascript:alert(1)">bad</a>\n',
                encoding="utf-8",
            )
            out_html = Path(tmp) / "out.html"
            proc = run_py("render_github_preview.py", str(readme), "--out", str(out_html))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            rendered = out_html.read_text(encoding="utf-8")
            self.assertIn("markdown-alert-important", rendered)
            self.assertIn("<code>a | b</code>", rendered)
            self.assertIn("<td>escaped | pipe</td>", rendered)
            self.assertNotIn("<script>", rendered.lower())
            self.assertNotIn("onerror=", rendered.lower())
            self.assertNotIn("onclick=", rendered.lower())
            self.assertNotIn("javascript:alert", rendered.lower())
            self.assertNotIn("secret.svg</title>", rendered)
            self.assertNotIn('data-src="../secret.svg"', rendered)


class TestRunQaContract(unittest.TestCase):
    def test_invalid_explicit_browser_returns_exit_2_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_py(
                "run_qa.py",
                str(REPO_ROOT / "README.md"),
                "--out-dir",
                tmp,
                "--strict",
                "--browser",
                "nonexistent-browser-qa-binary",
            )
            self.assertEqual(proc.returncode, 2, msg=proc.stdout + proc.stderr)
            self.assertIn("RESULT: ERROR", proc.stdout)

    def test_skip_browser_returns_static_only_and_require_browser_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_py("run_qa.py", str(REPO_ROOT / "README.md"), "--out-dir", tmp, "--skip-browser", "--strict")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertIn("RESULT: STATIC_ONLY", proc.stdout)
            self.assertNotIn("RESULT: PASS", proc.stdout)

            req_proc = run_py(
                "run_qa.py",
                str(REPO_ROOT / "README.md"),
                "--out-dir",
                tmp,
                "--skip-browser",
                "--require-browser",
            )
            self.assertEqual(req_proc.returncode, 1, msg=req_proc.stdout + req_proc.stderr)
            self.assertIn("RESULT: FAIL", req_proc.stdout)


class TestBrowserProbeNegativeControls(unittest.TestCase):
    """Real Chrome/Edge negative controls verifying the probe catches actual defects."""

    @classmethod
    def setUpClass(cls) -> None:
        browser, _ = run_qa.find_browser()
        cls.browser = browser

    def setUp(self) -> None:
        if not self.browser:
            self.skipTest("No local Chrome/Chromium/Edge detected for browser negative controls")

    def test_catches_unrounded_wcag_aa_and_24px_large_text_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            out = Path(tmp) / "out"
            root.mkdir()
            # 1) #777777 on #FFFFFF = 4.48:1 (< 4.5:1 unrounded!) at 20 SVG units (15px rendered)
            # 2) #888888 on #FFFFFF = 3.54:1 at 28 SVG units (21px rendered regular: < 24px CSS px -> MUST FAIL 4.5:1!)
            (root / "low-contrast.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240" viewBox="0 0 1200 240">'
                "<title>Low contrast test</title><desc>Negative control for WCAG AA contrast.</desc>"
                '<rect x="0" y="0" width="1200" height="240" fill="#FFFFFF"/>'
                '<text x="40" y="90" fill="#777777" font-family="sans-serif" font-size="20">Borderline 4.48 contrast</text>'
                '<text x="40" y="160" fill="#888888" font-family="sans-serif" font-size="28">21px regular is NOT large</text>'
                "</svg>",
                encoding="utf-8",
            )
            readme = root / "README.md"
            readme.write_text("# Contrast Negative Control\n\n![Low contrast diagram](./low-contrast.svg)\n", encoding="utf-8")

            proc = run_py("run_qa.py", str(readme), "--out-dir", str(out), "--require-browser")
            self.assertEqual(proc.returncode, 1, msg=proc.stdout)
            self.assertIn("RESULT: FAIL", proc.stdout)
            report = json.loads((out / "README-qa-report.json").read_text(encoding="utf-8"))
            svg_errors = report["matrixCells"][0]["probe"]["svgs"][0]["errors"]
            self.assertTrue(any("Borderline 4.48 contrast" in e and "WCAG AA" in e for e in svg_errors), svg_errors)
            self.assertTrue(any("21px regular is NOT large" in e and "WCAG AA" in e for e in svg_errors), svg_errors)

    def test_gradient_text_is_marked_unmeasured_not_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            out = Path(tmp) / "out"
            root.mkdir()
            (root / "grad.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200">'
                "<title>Gradient text test</title><desc>Negative control for unmeasured contrast.</desc>"
                '<defs><linearGradient id="g"><stop offset="0%" stop-color="#111111"/><stop offset="100%" stop-color="#999999"/></linearGradient></defs>'
                '<rect x="0" y="0" width="1200" height="200" fill="#FFFFFF"/>'
                '<text x="40" y="110" fill="url(#g)" font-family="sans-serif" font-size="32">Gradient label</text>'
                "</svg>",
                encoding="utf-8",
                newline="\n",
            )
            readme = root / "README.md"
            readme.write_text(
                "# Gradient Control\n\n![Gradient diagram](./grad.svg)\n",
                encoding="utf-8",
                newline="\n",
            )

            proc = run_py("run_qa.py", str(readme), "--out-dir", str(out), "--require-browser")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout)
            self.assertIn("RESULT: INCONCLUSIVE", proc.stdout)
            report = json.loads((out / "README-qa-report.json").read_text(encoding="utf-8"))
            desktop_light = report["matrixCells"][0]
            self.assertEqual(desktop_light["probe"]["svgAuditStatus"], "partial")
            self.assertGreater(desktop_light["probe"]["summary"]["unmeasuredContrastCount"], 0)

    def test_repo_readme_switches_picture_sources_between_light_and_dark(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_py("run_qa.py", str(REPO_ROOT / "README.md"), "--out-dir", tmp, "--strict", "--require-browser")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            report = json.loads((Path(tmp) / "README-qa-report.json").read_text(encoding="utf-8"))
            by_id = {c["id"]: c for c in report["matrixCells"]}
            light_srcs = [Path(i["currentSrc"]).name for i in by_id["desktop-light"]["probe"]["images"]]
            dark_srcs = [Path(i["currentSrc"]).name for i in by_id["desktop-dark"]["probe"]["images"]]
            self.assertEqual(light_srcs, ["hero-light.svg", "pipeline-light.svg"])
            self.assertEqual(dark_srcs, ["hero-dark.svg", "pipeline-dark.svg"])
            self.assertEqual(by_id["desktop-light"]["status"], "PASS")
            self.assertEqual(by_id["desktop-dark"]["status"], "PASS")
            self.assertEqual(by_id["desktop-light"]["probe"]["summary"]["unmeasuredContrastCount"], 0)


if __name__ == "__main__":
    unittest.main()
