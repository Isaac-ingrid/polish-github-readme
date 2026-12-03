<p align="right">
  <strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a> · <a href="./skills/polish-github-readme/SKILL.md">SKILL.md</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/hero-light.svg">
    <img src="./assets/readme/en/hero-light.svg" width="100%" alt="polish-github-readme — Sharper engineering prose, project-native visuals, and real Chrome DevTools verification for GitHub READMEs.">
  </picture>
</p>

**`polish-github-readme` is an agent skill for upgrading GitHub READMEs end to end.** It treats prose quality, visual proof, and browser-verified layout as one engineering pipeline: rewrite jargon and AI clichés into concrete mechanisms, pair them with real app screenshots or hand-editable pure SVGs, and verify the rendered page in Chrome across GitHub Light and Dark themes.

<p align="center">
  <a href="#four-execution-modes">Modes</a> ·
  <a href="#workflow">Workflow</a> ·
  <a href="#chrome-devtools-mcp-integration">Chrome DevTools QA</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#repository-layout">Layout</a>
</p>

## Why it exists

Most README tools only generate decorative SVG banners while leaving dense, repetitive, or hype-filled prose untouched—and never verify whether SVG labels clip on Windows/macOS fonts or collapse on GitHub Light mode.

`polish-github-readme` enforces three disciplines together:

- **Senior-engineer prose first.** Leads with concrete outcomes and mechanisms, flags AI clichés and marketing fluff (`audit_readme.py`), cuts duplicated promises, and rewrites English and Chinese idiomatically rather than translating literally.
- **Real proof before drawn cards.** Uses `chrome-devtools-mcp` to capture real product screenshots and extract live CSS tokens (`get_css_styles`) whenever a web UI or showcase exists; uses lightweight deterministic SVG when diagrams or architecture maps explain the system better.
- **Automated real-browser QA.** Runs `run_qa.py` (or `chrome-devtools-mcp`) over a local GitHub Light/Dark preview to catch broken images, SVG text overflowing card borders, overlapping labels, undersized fonts at `900px`/`360px`, and **WCAG 2.1 contrast failures**—plus `theme_svg.py` derives Dark SVGs deterministically from a single Light master.

### Concrete copy upgrade example

| Before (typical draft) | After (`polish-github-readme`) |
| --- | --- |
| *Seamlessly revolutionizes multi-agent coding with a powerful, next-gen unified ecosystem.* <!-- polish-ignore --> | *Coordinate local coding agents across your computers from one web workspace. Code, keys, and session logs stay on local disk.* |
| *Supports dual-granularity `sh_agent_cooldown` on `error:rate_limited` with zero-LLM alarm wake.* | *Rate-limit windows pause the session in `idle` instead of failing it, then auto-resume with zero LLM calls when the quota resets.* |

## Four execution modes

Choose only the depth you need—never rewrite prose when you only asked for a diagram, and never draw decorative graphics when prose is the real bottleneck:

| Mode | What changes | What stays untouched |
| --- | --- | --- |
| **`full`** | Reading order, copy/expression, bilingual sync, real captures / native SVGs, and full browser QA | Never commits, pushes, or opens PRs without approval |
| **`copy`** | Structure, clarity, anti-hype prose rewrite, tables, and onboarding flow | Existing images and visual assets |
| **`visual`** | Real screenshots, pure SVGs, or opt-in GIF demos under `assets/readme/` | Existing README prose and links (unless embedding is approved) |
| **`audit`** | 100-point rubric scorecard + top fixes + sample before/after rewrites | Zero files modified (strictly read-only) |

## Workflow

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/pipeline-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/pipeline-light.svg">
    <img src="./assets/readme/en/pipeline-light.svg" width="100%" alt="Three-stage closed-loop workflow: Stage 1 upgrades copy and structure with audit_readme.py; Stage 2 captures real UI proof or authors pure SVGs; Stage 3 runs GitHub Light/Dark and SVG geometry QA via chrome-devtools-mcp and devtools_qa_probe.js.">
  </picture>
</p>

1. **Inspect & diagnose** — read repo manifests, docs, and design tokens; optionally inspect the live GitHub above-the-fold view (`1280×800`) via `chrome-devtools-mcp`.
2. **Polish copy & sequence** — reorder to `Value → Proof → Mechanism → First use → Boundaries → Reference`, remove AI clichés, and move secondary ops into `<details>` or linked docs.
3. **Build native proof** — capture clean product screenshots or author project-native `1200`-unit pure SVGs with light/dark-safe backgrounds and accessible `<title>`/`<desc>`.
4. **Verify in real Chrome** — run `audit_readme.py`, generate a dual-theme GitHub HTML preview, execute `devtools_qa_probe.js` inside Chrome, inspect desktop/mobile screenshots, and fix every defect before handoff.

## Chrome DevTools MCP integration

This skill pairs directly with [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) (both MCP server tools and the `chrome-devtools` CLI):

- **Live fold check:** open an existing GitHub repo at `1280×800` in Light and Dark schemes before rewriting.
- **Design token extraction:** run `get_css_styles` or `:root` token inspection on the project's live web app or docs site so SVG colors match the real product.
- **Element-level screenshots:** capture clean UI components (`take_screenshot --uid ...`) or short opt-in workflows (`screencast_start` / `screencast_stop`).
- **Automated DOM & SVG geometry audit:** run `scripts/render_github_preview.py` to mount referenced SVGs at exact `900px` rendered width, then execute `scripts/devtools_qa_probe.js` via `evaluate_script` to flag border clipping, text collisions, broken images, and sub-`12px` text.

If `chrome-devtools-mcp` is not configured in the current environment, the workflow degrades cleanly to `audit_readme.py` + local headless Chrome/Edge screenshots and reports what ran.

## Quick start

### 1. Make the skill available to your agent

Copy or symlink `skills/polish-github-readme` into your agent's skills directory (for example `~/.gemini/config/skills/polish-github-readme`, `~/.claude/skills/polish-github-readme`, or a project's `.agents/skills/polish-github-readme`), or point your agent directly to `skills/polish-github-readme/SKILL.md`.

### 2. Optional: enable `chrome-devtools-mcp`

Add the MCP server to your client config (or install the CLI globally with `npm i -g chrome-devtools-mcp@latest`):

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

### 3. Run one-command local QA & dual-theme SVG tools (Python 3.10+, zero dependencies)

```sh
# Full static + Chrome DOM/SVG/WCAG QA + Light/Dark/Mobile screenshots
python skills/polish-github-readme/scripts/run_qa.py ./README.md --out-dir .preview --strict

# Deterministically derive a paired Dark SVG from a single Light master SVG
python skills/polish-github-readme/scripts/theme_svg.py assets/readme/en/hero-light.svg assets/readme/en/hero-dark.svg --preset swiss-vermilion
```

> [!TIP]
> Add `<!-- polish-ignore -->` on intentional bad-copy demo lines so `run_qa.py --strict` or `audit_readme.py --strict` can gate your GitHub Actions CI with zero false positives.

### 4. Example prompts

- **Full polish:** `Use polish-github-readme to upgrade README.md and README.zh-CN.md: tighten the engineering copy, create native SVGs, and verify in Chrome Light/Dark mode.`
- **Copy-only polish:** `Use polish-github-readme in copy mode to cut AI fluff, improve first-screen clarity, and sync the Chinese README without generating new images.`
- **Read-only audit:** `Use polish-github-readme in audit mode to score this README out of 100 and show 3 concrete before/after rewrites. Do not edit files.`

## Repository layout

```text
polish-github-readme/
├── README.md
├── README.zh-CN.md
├── LICENSE
├── assets/readme/
│   ├── en/                              # hero-{light,dark}.svg, pipeline-{light,dark}.svg
│   └── zh-CN/                           # hero-{light,dark}.svg, pipeline-{light,dark}.svg
└── skills/polish-github-readme/
    ├── SKILL.md                         # Core 4-mode workflow & quality bar
    ├── agents/openai.yaml               # Cross-agent metadata
    ├── references/
    │   ├── copywriting-craft.md         # Senior-engineer voice, anti-hype list, EN/ZH craft
    │   ├── content-architecture.md      # Reading order, folding rules, Non-goals & comparisons
    │   ├── palette-presets.md           # 4 dual-theme palettes & asymmetric Light/Dark color lock
    │   ├── github-showcase-formats.md   # VHS/Freeze CLI demos, native MP4, Alerts, Mermaid & grids
    │   ├── chrome-devtools-workflow.md  # Live fold audit, token/screenshot capture, QA loop
    │   ├── visual-direction.md          # Project-native derivation & anti-SaaS restraint rules
    │   ├── svg-and-media-craft.md       # 1200 viewBox math, CJK width budgeting, safe SVG rules
    │   └── quality-rubric.md            # 100-point audit scorecard
    └── scripts/
        ├── run_qa.py                    # One-command static + Chrome DOM/SVG/WCAG QA & screenshots
        ├── audit_readme.py              # Links, SVGs, video, CRLF, private-path & AI-cliché check
        ├── theme_svg.py                 # Single-source Light -> Dark deterministic SVG deriver
        ├── render_github_preview.py     # Dual-theme GitHub HTML (with Alerts) + 900px SVG QA stage
        └── devtools_qa_probe.js         # Live Chrome DOM/SVG clip, overlap, font & WCAG contrast probe
```

## When to use & boundaries

- **Use this skill when:** you want an open-source repo, developer tool, or bilingual project README to read like a sharp engineering spec with real visual proof and browser-verified layout.
- **Not a fit for:** personal GitHub profile stat-card walls, auto-generated API reference sites, or marketing landing pages with heavy motion/WebGL.
- **No invented proof:** never fabricates stars, benchmarks, users, or compatibility claims; blocks obvious local absolute paths from leaking into public READMEs.
- **Explicit write gates:** read-only inspection precedes edits; commits, pushes, and PRs always require explicit authorization.
- **Credits:** inspired by the MIT-licensed [`beautify-github-readme`](https://github.com/oil-oil/beautify-github-readme) visual discipline and designed to pair with [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp).

## License

Released under the [MIT License](LICENSE).
