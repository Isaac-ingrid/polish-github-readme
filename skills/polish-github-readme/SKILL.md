---
name: polish-github-readme
description: Polish GitHub READMEs end-to-end—combining senior-engineer copywriting and expression upgrades, clear information architecture, project-native visuals (real screenshots, pure SVG, or optional hybrid PNG/WebP), and live browser verification via chrome-devtools-mcp. Use when a user wants to rewrite, sharpen, simplify, translate/localize, audit, or visually upgrade a GitHub README, capture clean product screenshots from a running app, or verify SVG and Markdown rendering across GitHub light/dark and desktop/mobile widths.
---

# Polish GitHub README

Turn a noisy, jargon-heavy, or generic repository homepage into a sharp, verifiable engineering document that earns trust in the first five seconds.

Three pillars work together—never visuals bolted onto weak copy:

1. **Copy & expression craft** — lead with concrete outcomes, replace vague hype and AI clichés with verifiable mechanisms, tighten structure, and write natively in each language (no translationese).
2. **Project-native visual proof** — prefer real product screenshots and outputs first; use deterministic pure SVG for diagrams, workflows, and identity boards derived from the repo's own design tokens.
3. **Closed-loop Chrome DevTools verification** — use `chrome-devtools-mcp` (MCP tools or `chrome-devtools` CLI) to inspect the live GitHub fold, extract real CSS tokens, capture clean product screenshots, and mathematically verify rendered SVG bounds, font legibility, and Light/Dark + Desktop/Mobile layouts.

## Default Voice

Unless the user specifies another voice, write in a **calm, restrained senior-engineer register**:

- Conclusion first; state what the project does and why it exists before how it is built internally.
- Prefer concrete mechanisms, verifiable boundaries, and working commands over adjectives or slogans.
- Cut AI clichés, marketing fluff, and repeated promises (see `references/copywriting-craft.md`).
- When maintaining bilingual READMEs (e.g., `README.md` + `README.zh-CN.md`), rewrite idiomatically in each language while keeping facts, links, and section logic aligned.

## Workflow

### 1. Confirm the execution mode before editing

Choose exactly one execution mode:

- **Full polish (`full`)** — upgrade everything: structure, prose/expression, proof, project-native visuals, and browser-verified QA.
- **Copy polish (`copy`)** — upgrade only reading order, prose clarity, expression, bilingual idioms, tables, and onboarding flow; do not generate new visual assets unless asked.
- **Visual & capture (`visual`)** — create or refresh only requested visuals (pure SVG diagrams/heroes, live-app screenshots, or opt-in GIF demos) under `assets/readme/` without rewriting existing README prose unless embedding is approved.
- **Read-only audit (`audit`)** — score the README against `references/quality-rubric.md`, diagnose copy/structure/visual defects (including live GitHub fold check when available), and output an actionable rewrite plan without editing files.

If the user's request is ambiguous (e.g., "polish this repo" without specifying scope), ask one compact question covering:

1. Scope (`full` / `copy` / `visual` / `audit`) and language coverage (e.g., EN only, ZH-CN only, or bilingual sync).
2. Only when creating a hero or large visual board where multiple approaches fit: **Real screenshot** vs **Pure SVG** (default for diagrams/developer tools) vs **Hybrid SVG composition** (SVG layout + generated raster exported as PNG/WebP), and whether motion stays **static** (default) or adds an **opt-in GitHub-safe GIF**.

Read-only inspection is allowed before asking so the question is grounded in the repository's real assets. Do not commit, push, or open PRs without explicit authorization.

### 2. Inspect repository facts and live surfaces

Before proposing edits:

- Read existing README(s), `package.json` / manifest, `LICENSE`, `docs/`, design tokens (`*.css`, brand SVGs), CLI help / commands, and tests or CI workflows that might reference README files.
- If the repository has a live GitHub URL, showcase site, or runnable local dev server and `chrome-devtools-mcp` is available, read `references/chrome-devtools-workflow.md` to:
  - inspect the current README above the fold (`1280×800`);
  - extract authentic design tokens (`get_css_styles` / `evaluate_script`);
  - capture clean real product screenshots (`take_screenshot --uid ...`) when real UI is stronger proof than a drawn diagram.
- **Honesty & privacy boundary**: never invent stars, benchmarks, users, testimonials, or unverified compatibility. Keep private material out of public READMEs and assets (local absolute paths, private hostnames/repos, raw logs, transcripts, credentials). Report anything intentionally excluded.

### 3. Lock the editorial brief

Draft this compact brief before editing copy or drawing visuals:

```text
Audience:            who evaluates this repo and what they already know
One-sentence value:  what it does + key constraint, in plain language
Strongest proof:     real screenshot, CLI output, architecture, or verified behavior
First working path:  shortest copy-paste command to reach a clear "done when" state
Key boundaries:      limits, non-goals, security/cost trade-offs readers need upfront
Visual direction:    real captures vs pure SVG; palette/type/motif from the project
```

### 4. Polish copy & structure (`full` and `copy` modes)

Read `references/copywriting-craft.md` and `references/content-architecture.md`.

- Sequence the README for a cold visitor: `Value → Proof → Mechanism → First use → Boundaries → Reference`.
- Move internal implementation detail, long env-var catalogs, and secondary ops into collapsible `<details>` blocks or linked `docs/` files so the core adoption path stays fast to scan.
- Apply the sentence-level upgrade pass:
  - replace abstract claims with concrete cause-and-effect;
  - eliminate AI-slop and hype words;
  - split 80+ word bullet walls into crisp single-idea bullets or structured tables;
  - ensure every code block has a verifiable "done when" outcome;
  - keep copyable commands, tables, links, and specs in Markdown—never trap them inside images.

### 5. Build project-native visuals (`full` and `visual` modes)

Read `references/visual-direction.md`, `references/palette-presets.md`, `references/svg-and-media-craft.md`, and `references/github-showcase-formats.md`.

- Derive palette, typography, shape, and one restrained recurring motif from the project itself (or select a calibrated preset from `references/palette-presets.md` honoring Light/Dark asymmetric color semantics). Never stamp one house template across unrelated projects.
- Pick the highest-trust medium for the project: real UI captures via `chrome-devtools-mcp`, reproducible CLI demos via `vhs`/`freeze`, native GitHub MP4 `<video>` or Mermaid where they fit best, or deterministic pure SVG (`1200`-unit `viewBox`, system fonts, explicit `<title>` and `<desc>`).
- For neutral or editorial repositories using pure SVG, maintain one master `*-light.svg` and derive its paired `*-dark.svg` deterministically via `scripts/theme_svg.py`, embedded in GitHub-native `<picture>` blocks. For strictly dark-only products, supply a single self-contained dark board.
- Respect rendered legibility at GitHub's `900px` desktop column (`>= 20` SVG units for essential labels, `>= 18` for supporting text, `>= 16` for nonessential metadata only) and `360px` mobile width.
- Every visual must have a distinct communication job. Keep section headings in native Markdown `##` by default so GitHub anchors and search keep working cleanly.

### 6. Run closed-loop verification (`scripts/` + `chrome-devtools-mcp`)

Read `references/chrome-devtools-workflow.md` and run the verification pipeline:

1. **One-command full local QA (recommended baseline, works even without MCP):**

   ```bash
   python scripts/run_qa.py /path/to/repo/README.md --out-dir .preview
   ```

   Automatically runs `audit_readme.py`, builds the GitHub Light/Dark HTML preview (`render_github_preview.py`), executes `devtools_qa_probe.js` inside local Chrome/Edge (checking broken images, SVG clipping, card border overflow, text collisions, rendered font sizes, and **WCAG contrast ratios**), and captures `desktop-light-fold.png`, `desktop-dark-fold.png`, and `mobile-dark-fold.png`.

2. **Interactive Chrome DevTools MCP / CLI deep pass** (when `chrome-devtools-mcp` is connected):
   - Open the live GitHub page, local app, or `.preview/readme-preview.html` via `new_page` / `navigate_page`.
   - Use `emulate --colorScheme dark|light` and `evaluate_script` with `scripts/devtools_qa_probe.js`, inspect every screenshot visually, fix any defect, and re-verify until zero errors remain.
   - Use `<!-- polish-ignore -->` on intentional before/after bad-copy examples so `audit_readme.py --strict` can gate CI cleanly.

### 7. Hand off cleanly

Present:

- Summary of copy & structural upgrades (including concrete before/after improvements).
- Visual assets created/captured and Chrome DevTools QA findings fixed.
- What was intentionally kept plain and which repository files remained untouched.
- Exact verification commands run, preview artifact paths, and anything still unverified (such as live GitHub post-push rendering).

Only commit, push, or open a PR after explicit user authorization.

## Quality Bar

- A cold visitor understands what the project does, why it matters, and how to try it within the first screen.
- Every sentence earns its place: zero marketing fluff, zero AI clichés, zero duplicated promises.
- Every claim matches real code, docs, or outputs in the repository.
- Visuals look native to this project and remain crisp on both GitHub Light and GitHub Dark themes.
- Chrome DevTools QA reports zero broken images, zero clipped or overlapping SVG text, and readable typography at `900px` desktop width.
- Copy-only mode leaves visual assets untouched; visual-only mode leaves README prose untouched unless approved; audit mode touches zero files.
