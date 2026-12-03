# Chrome DevTools MCP Workflow

`chrome-devtools-mcp` turns README polishing from guesswork into a closed-loop visual engineering workflow. It works through either:

- **MCP tools** (when `chrome-devtools` MCP server is configured in your agent client), or
- **`chrome-devtools` CLI** (`npm i -g chrome-devtools-mcp@latest`, driving the exact same commands from shell).

Always check which channel is available first; if neither is installed, follow the graceful fallback in Section 5.

## 1. Live Repository Fold Diagnosis (Before Rewriting)

When polishing an existing public GitHub repository, inspect how visitors *actually* see it today:

**MCP flow:**
1. `new_page` → `https://github.com/<owner>/<repo>`
2. `emulate` → `viewport: "1280x800"`, `colorScheme: "dark"`
3. `take_screenshot` → capture above-the-fold view (save to scratch path)
4. Repeat `emulate` with `colorScheme: "light"` and capture again.

**CLI equivalent:**
```bash
chrome-devtools new_page "https://github.com/<owner>/<repo>"
chrome-devtools emulate 1 --viewport "1280x800" --colorScheme "dark"
chrome-devtools take_screenshot 1 --filePath ".preview/before-dark-fold.png"
chrome-devtools emulate 1 --viewport "1280x800" --colorScheme "light"
chrome-devtools take_screenshot 1 --filePath ".preview/before-light-fold.png"
```

Evaluate the fold screenshot against the 5-second test: Does the visitor see what it does, real proof, and how to start—or only badges and a text wall?

## 2. Extract Real Design Tokens from the Project's Own UI or Site

Never guess colors when the repository already ships a web UI, docs site, or showcase page:

1. Open the local dev server (e.g., `http://127.0.0.1:5173`) or live showcase URL with `navigate_page`.
2. Call `take_snapshot` to inspect landmark elements and grab root/card/button `uid`s.
3. Call `get_css_styles` on key elements (or `evaluate_script` to dump `:root` CSS custom properties):

```bash
chrome-devtools evaluate_script "() => {
  const s = getComputedStyle(document.documentElement);
  const vars = {};
  for (const sheet of document.styleSheets) {
    try {
      for (const r of sheet.cssRules) {
        if (r.selectorText === ':root') {
          for (const p of r.style) if (p.startsWith('--')) vars[p] = s.getPropertyValue(p).trim();
        }
      }
    } catch {}
  }
  return { bg: getComputedStyle(document.body).backgroundColor, color: getComputedStyle(document.body).color, font: getComputedStyle(document.body).fontFamily, vars };
}" --pageId 1
```

Freeze your SVG palette directly from these real tokens so the README feels native to the product.

## 3. Capture Clean Real Product Screenshots (and Optional Screencasts)

When the project has a working UI, a **real screenshot beats a hand-drawn mockup**:

1. Navigate to the running app or showcase and put it in a realistic, non-empty, privacy-safe state (use clean fixture data—never personal accounts, tokens, or private repos).
2. Set a clean viewport (typically `1280×800` or `1200×720`) and target color scheme with `emulate`.
3. Take a snapshot (`take_snapshot`) to locate the exact component container `uid` (or hide noisy dev banners/toolbars temporarily via `evaluate_script`).
4. Capture pixel-sharp PNG/WebP via element screenshot:

```bash
chrome-devtools take_screenshot 1 --uid "<container_uid>" --filePath "assets/readme/app-preview.png"
```

5. **Opt-in demo recording only** (when the user explicitly wants an animated showcase):

```bash
chrome-devtools screencast_start 1 --filePath ".preview/demo.mp4"
# perform 2-3 clean interactions via click / fill / wait_for
chrome-devtools screencast_stop 1
```

Convert a short 4–8 second segment to a clean GitHub-safe GIF only if motion adds real comprehension, and keep a static PNG/SVG fallback.

## 4. Closed-Loop README Preview & Automated SVG Geometry QA

After editing the README and generating SVGs, verify every visual in a real browser—**never ship an uninspected SVG**:

### Step A: Build the local GitHub-fidelity dual-theme preview

```bash
python skills/polish-github-readme/scripts/render_github_preview.py /path/to/repo/README.md --out .preview/readme-preview.html
```

This renders the Markdown with GitHub's exact `.markdown-body` column width (`896px` desktop) and responds to `prefers-color-scheme: dark` (`#0d1117`) and `light` (`#ffffff`), with zero external CDN dependencies.

### Step B: Run automated DOM + SVG geometry checks in Chrome

Open the generated `.preview/readme-preview.html` via `new_page` (or `navigate_page` with its `file://` URL), set desktop viewport (`1280×900`), and execute `scripts/devtools_qa_probe.js`:

**CLI:**
```bash
chrome-devtools new_page "file:///abs/path/to/.preview/readme-preview.html"
chrome-devtools emulate 1 --viewport "1280x900" --colorScheme "dark"
chrome-devtools evaluate_script --pageId 1 --sourcePath "skills/polish-github-readme/scripts/devtools_qa_probe.js" --format script
```

**MCP:** pass the contents of `scripts/devtools_qa_probe.js` (wrapped as an async arrow function) to `evaluate_script`.

The probe inspects every rendered `<img>` and inline/loaded `<svg>` and reports structured findings:
- **Broken images** (`!complete || naturalWidth === 0`)
- **SVG text clipping outside `viewBox`** (text right/bottom edge extends beyond `viewBox` width/height or safe inner margin)
- **SVG text overflowing its enclosing card `<rect>`** (catches CJK/Latin strings that touch or cross a card border!)
- **Overlapping SVG `<text>` bounding boxes** (catches collided labels and arrows!)
- **Rendered font size below legibility threshold** at `900px` desktop width (`< 12px` hard warning; essential text `< 13.5px` advisory)
- **WCAG 2.1 contrast ratio** of every `<text>` fill against its hosting background `<rect>` (`< 3.5:1` body or `< 3.0:1` large text hard error; `< 4.5:1` body advisory)
- **Horizontal page overflow** (`scrollWidth > clientWidth`)

### Step C: Capture visual sign-off across 3 viewports (or run one-command `run_qa.py`)

For a fast zero-MCP or CI pass that runs `audit_readme.py`, `render_github_preview.py`, `devtools_qa_probe.js`, and captures Desktop Light, Desktop Dark, and Mobile Dark screenshots automatically:

```bash
python skills/polish-github-readme/scripts/run_qa.py /path/to/repo/README.md --out-dir .preview --strict
```

Or drive the exact viewports interactively through `chrome-devtools` CLI:

```bash
# 1. Desktop Dark (above-the-fold + full page)
chrome-devtools emulate 1 --viewport "1280x900" --colorScheme "dark"
chrome-devtools take_screenshot 1 --filePath ".preview/desktop-dark-fold.png"
chrome-devtools take_screenshot 1 --fullPage true --filePath ".preview/desktop-dark-full.png"

# 2. Desktop Light (verify dark/light contrast & borders)
chrome-devtools emulate 1 --viewport "1280x900" --colorScheme "light"
chrome-devtools take_screenshot 1 --fullPage true --filePath ".preview/desktop-light-full.png"

# 3. Mobile (390px viewport / ~360px content column)
chrome-devtools emulate 1 --viewport "390x844" --colorScheme "dark"
chrome-devtools evaluate_script --pageId 1 --sourcePath "skills/polish-github-readme/scripts/devtools_qa_probe.js" --format script
chrome-devtools take_screenshot 1 --filePath ".preview/mobile-dark-fold.png"
```

Inspect every screenshot visually. Fix any issue reported by the probe or seen by eye, re-render, and re-verify until zero defects remain. Remove temporary `.preview/` artifacts from the target repo before handoff (or store them outside the repo).

## 5. Graceful Fallback (No Chrome DevTools MCP Installed)

If neither `chrome-devtools-mcp` nor the `chrome-devtools` CLI is available in the current environment:

1. Still run `scripts/audit_readme.py` and `scripts/render_github_preview.py`.
2. If local Chrome/Chromium/Edge exists, render screenshots via headless flags (`--headless=new --window-size=1280,900 --screenshot=...`) and visually inspect the PNGs.
3. Explicitly note in the handoff report which checks ran via headless browser vs full `chrome-devtools-mcp` DOM/SVG probing.
