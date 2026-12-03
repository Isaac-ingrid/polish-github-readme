# Chrome DevTools & Local Browser QA Workflow

Load this guide only when browser inspection, live UI capture, or local DOM/SVG QA is in scope.

> [!IMPORTANT]
> **Trust boundary:** `render_github_preview.py` and `run_qa.py` (without `--skip-browser`) load local README HTML and SVG into a local browser document. **Use local browser previews only on trusted local repositories.** For untrusted or unfamiliar repositories, run static `audit_readme.py` (or `run_qa.py --skip-browser`) only.

## 1. Runtime Capability Detection (Never Assume Fixed Versions or Page IDs)

Browser capabilities depend on the user's host environment. Check what is available at runtime instead of assuming MCP is installed or authenticated:

1. **MCP channel (`chrome-devtools`):** check whether MCP tools (`new_page`, `emulate`, `take_screenshot`, `evaluate_script`, etc.) are exposed in the current session, and inspect each tool's actual parameter schema before calling (e.g., `emulate` viewport format may include DPR depending on version). Always capture and reuse the `pageId` returned by `new_page`—never hardcode page `1`.
2. **CLI channel (`chrome-devtools`):** if using the CLI, verify availability and exact flags for the installed version with `chrome-devtools --help` and `chrome-devtools <subcommand> --help` before running commands.
3. **Zero-MCP local fallback (`run_qa.py`):** when neither MCP nor CLI is configured, `scripts/run_qa.py` automatically drives local Chrome, Chromium, or Edge in isolated headless profiles—running the exact same `devtools_qa_probe.js` checks plus screenshots, or degrading honestly to `STATIC_ONLY` with `--skip-browser`.

Resolve `<SKILL_DIR>` from the directory containing the loaded `SKILL.md` file whenever invoking scripts.

## 2. Live Repository Fold Diagnosis (Optional, Before Rewriting)

When inspecting an existing public GitHub repository via `chrome-devtools-mcp`:

1. Call `new_page` with `https://github.com/<owner>/<repo>` and record the returned `pageId`.
2. Call `emulate` on that `pageId` for desktop width (`1280×800`, check schema for DPR/format) in `dark`, then call `take_screenshot` to a temporary directory outside the target repo.
3. Repeat with `colorScheme: "light"` and capture again.
4. Evaluate both screenshots against the 5-second fold test: does the visitor see what it does, real proof, and how to start—or only badge walls and jargon?

## 3. Extract Real Design Tokens from the Project's UI or Docs Site

When the repository ships a running web UI or docs site, prefer **computed styles on real rendered components** over scraping only `:root` rules (which misses `@media`, theme classes, `@layer`, and cross-origin stylesheets):

1. Open the local dev server (e.g., `http://127.0.0.1:5173`) or live showcase URL and record `pageId`.
2. Run `evaluate_script` in both `light` and `dark` color schemes to inspect computed styles on actual landmarks (`body`, `h1`, primary button, card/panel, `code`/`pre`) plus any custom properties readable on same-origin stylesheets:

```js
() => {
  const sample = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const cs = getComputedStyle(el);
    return {
      selector: sel,
      color: cs.color,
      backgroundColor: cs.backgroundColor,
      borderColor: cs.borderColor,
      fontFamily: cs.fontFamily,
      fontSize: cs.fontSize,
    };
  };
  const customProps = {};
  let unreadableSheets = 0;
  const rootStyle = getComputedStyle(document.documentElement);
  for (const sheet of document.styleSheets) {
    try {
      const walk = (rules) => {
        for (const r of rules) {
          if (r.style) {
            for (const p of r.style) {
              if (p.startsWith("--") && !(p in customProps)) {
                customProps[p] = rootStyle.getPropertyValue(p).trim();
              }
            }
          }
          if (r.cssRules) walk(r.cssRules);
        }
      };
      walk(sheet.cssRules);
    } catch {
      unreadableSheets += 1;
    }
  }
  return {
    scheme: matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light",
    components: ["body", "h1", "main", "article", "button", "a", "pre", "code"]
      .map(sample)
      .filter(Boolean),
    customPropCount: Object.keys(customProps).length,
    customProps,
    unreadableSheets,
  };
}
```

Record the source URL/theme and note if cross-origin sheets were unreadable.

## 4. Capture Clean Real Product Screenshots (and Opt-In Motion)

When the project has a working UI, a real screenshot beats a drawn mockup:

1. Put the app into a realistic, privacy-safe fixture state (never personal accounts, tokens, local paths, or private repos).
2. Set a clean desktop viewport (`1280×800` or `1200×720`) and target color scheme via `emulate`.
3. Use `take_snapshot` to find the target component container `uid` and capture it cleanly via `take_screenshot` into `assets/readme/`.
4. **Motion is strictly opt-in:** only record a screencast if the user explicitly requested animation, keep clips short (4–10s), and keep a static PNG/SVG fallback (see `references/github-showcase-formats.md`).

## 5. Automated Local QA Loop (`run_qa.py` + `devtools_qa_probe.js`)

For trusted local repositories, run the unified QA runner into a temporary directory outside the target repo:

```sh
python "<SKILL_DIR>/scripts/run_qa.py" "/path/to/repo/README.md" --out-dir "/tmp/readme-qa" --strict
```

### What `run_qa.py` guarantees (and what it does NOT)

- **Same HTML for probe and screenshot:** builds a sanitized local Light preview (`preview-light.html`) and Dark preview (`preview-dark.html`) via `render_github_preview.py` (blocking paths outside the README's base directory and stripping `<script>`, `<foreignObject>`, `on*=`, and `javascript:` URIs), then executes BOTH `devtools_qa_probe.js` AND screenshot capture on the **exact same themed HTML** for every matrix cell:
  - `desktop-light` (`1280×900`, light theme)
  - `desktop-dark` (`1280×900`, dark theme)
  - `mobile-dark` (`390×844`, dark theme)
- **Honest SVG 900px stage measurement:** `render_github_preview.py` mounts referenced local SVGs into `#__polish_svg_stage` at `900px` width so `devtools_qa_probe.js` can measure:
  - broken images (`!complete || naturalWidth === 0`) and actual `img.currentSrc`
  - horizontal overflow (`scrollWidth > clientWidth`) without hiding it behind `overflow-x: hidden`
  - SVG text clipping outside `viewBox` and 4-side container `<rect>` overflow
  - overlapping `<text>` bounding boxes
  - rendered font sizes on the `900px` stage (`< 12px` error; `< 13.5px` advisory)
  - **unrounded WCAG 2.1 AA contrast** using computed CSS styles and ancestor opacity (`>= 4.5:1` regular text; `>= 3.0:1` large text `>= 24px` or `>= 18.67px` bold)
  - **explicit `unmeasuredContrast` counts** for `<tspan>`, gradients/patterns, semi-transparent fills/backgrounds, or missing background `<rect>`—never silently passed as AA
  - **`svgAuditStatus`:** `"pass"`, `"partial"`, `"fail"`, or `"unmeasured_no_stage"` (so running the probe on live GitHub without a stage never pretends SVG checks passed).
- **Strict terminal statuses & exit codes:**
  - `PASS` (exit `0`): static + every browser matrix cell passed with requested viewport width and full SVG AA measurement.
  - `STATIC_ONLY` (exit `0`): browser phase skipped or no browser available (when `--require-browser` is NOT set).
  - `INCONCLUSIVE` (exit `0`, or exit `1` with `--strict-viewport`): zero hard errors, but the OS clamped headless viewport width (e.g., Windows headless Chrome enforces a ~`504px` minimum window width when `390px` is requested) or some SVG text contrast nodes were unmeasured.
  - `FAIL` (exit `1`): static errors, strict advisories, any matrix cell hard error (broken image, overflow, SVG clip/collision, WCAG AA failure), or missing browser when `--require-browser` is passed.
  - `ERROR` (exit `2`): invalid CLI arguments (such as a nonexistent explicit `--browser` path) or tool failure.
- **What remains unverified locally:** `render_github_preview.py` is a constrained local preview, not GitHub's production GFM sanitizer/CSS pipeline. Always note live GitHub post-push rendering (and real mobile width if Windows clamped `390px` to `504px`) as remaining verification items in the handoff report.

Inspect every generated screenshot (`desktop-light.png`, `desktop-dark.png`, `mobile-dark.png`) by eye before handoff, and keep temporary QA output folders out of the target repository.
