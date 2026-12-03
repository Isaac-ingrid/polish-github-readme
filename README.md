<p align="right">
  <strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a> · <a href="./skills/polish-github-readme/SKILL.md">SKILL.md</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/hero-light.svg">
    <img src="./assets/readme/en/hero-light.svg" width="100%" alt="polish-github-readme — Copy craft, project-native visuals, and local Chrome DevTools verification for GitHub READMEs.">
  </picture>
</p>

# polish-github-readme

**An agent skill that rewrites GitHub README prose, adds project-native visuals when useful, and verifies the rendered page locally.** It replaces vague claims with verifiable commands and boundaries, uses real screenshots or deterministic Light/Dark SVGs only when plain Markdown is not enough, and runs static and Chrome checks before handoff.

<p align="center">
  <a href="#quick-start">Quick Start</a> ·
  <a href="#four-execution-modes">Modes</a> ·
  <a href="#three-stage-workflow">Workflow</a> ·
  <a href="#verification-and-trust-boundaries">QA &amp; Trust Boundaries</a> ·
  <a href="#key-entry-points">Entry Points</a>
</p>

## Quick start

### 1. Run a read-only static audit first (Python 3.10+, zero dependencies)

Safe on any repository without launching a browser. Checks local links, SVG hygiene, `<video>`/`<source>` references, CRLF line endings, obvious local home-path leaks, and AI-cliché advisories:

```sh
python skills/polish-github-readme/scripts/audit_readme.py ./README.md --strict
```

*Done when:* the command exits `0` and prints `OK: all static, SVG, link, and copy-craft checks passed.`

### 2. Optional: local browser QA and dual-theme SVG check (trusted local repos only)

Requires local Chrome, Chromium, or Edge (`run_qa.py`) and Python 3.10+:

```sh
# Static audit + Light/Dark/Mobile browser probes & screenshots written outside git
python skills/polish-github-readme/scripts/run_qa.py ./README.md --out-dir ./tmp-qa --strict

# Verify Light -> Dark SVG pair has zero drift (read-only; never overwrites tracked files)
python skills/polish-github-readme/scripts/theme_svg.py assets/readme/en/hero-light.svg assets/readme/en/hero-dark.svg --preset swiss-vermilion --check
```

*Done when:* `theme_svg.py --check` prints `OK: hero-dark.svg matches hero-light.svg` (exit `0`), and `run_qa.py` prints `RESULT: PASS` (or `RESULT: INCONCLUSIVE` if the OS clamps headless mobile width; see [Verification and trust boundaries](#verification-and-trust-boundaries)). Delete `./tmp-qa` after inspecting the screenshots.

> [!IMPORTANT]
> **Trusted repos only for browser previews:** `run_qa.py` (without `--skip-browser`) mounts local README HTML and SVG into a local Chrome document. On unfamiliar or untrusted repositories, run `audit_readme.py` or `run_qa.py --skip-browser` only.

### 3. Install the skill for your agent host

Copy the full `skills/polish-github-readme/` directory into your host's skills folder so `references/` and `scripts/` stay alongside `SKILL.md`:

| Host | Project-level path | Global path (optional) | How to verify discovery |
| --- | --- | --- | --- |
| **Antigravity** | `.agents/skills/polish-github-readme/` | `~/.gemini/config/skills/polish-github-readme/` (or configure `skills.json`) | Ask the agent to list available skills and confirm `polish-github-readme` appears |
| **Claude Code** | `.claude/skills/polish-github-readme/` | `~/.claude/skills/polish-github-readme/` | Check `/skills` or ask the agent whether `polish-github-readme` is loaded |
| **Codex** | `.agents/skills/polish-github-readme/` | `~/.agents/skills/polish-github-readme/` | Invoke `$polish-github-readme` or inspect loaded skills |
| **Cursor** | `.cursor/skills/polish-github-readme/` (or `.agents/skills/polish-github-readme/`) | `~/.cursor/skills/polish-github-readme/` | Check Agent Skills settings or mention `polish-github-readme` in chat |

When running inside another repository, `SKILL.md` instructs the agent to resolve script paths relative to the **loaded `SKILL.md` directory** and pass the target repository's `README.md` as an explicit argument, rather than assuming scripts live in the target repo's working directory.

### 4. Optional: connect `chrome-devtools-mcp`

For interactive live-page fold checks, computed CSS token inspection, and element screenshots, register [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) in your host's MCP configuration (command: `npx -y chrome-devtools-mcp@latest`; config format varies by host) or install the CLI (`npm i -g chrome-devtools-mcp`) and check supported flags with `chrome-devtools --help`. If absent, the workflow falls back to `run_qa.py` with local Chrome/Edge or static `audit_readme.py`.

### 5. Example prompts

- **Full polish:** `Use polish-github-readme to upgrade README.md: tighten the engineering prose, add only visuals that earn their keep, and run local Light/Dark verification.`
- **Copy only:** `Use polish-github-readme in copy mode to cut AI clichés, reorder Quick Start upfront, and leave all existing images untouched.`
- **Read-only audit:** `Use polish-github-readme in audit mode to score this README out of 100 and propose 3 concrete rewrites without editing any files.`

## Four execution modes

Each mode limits which files can change, so a diagram request will not alter existing prose and a copy pass will not generate new images:

| Mode | Allowed writes | Verification | Stays untouched |
| --- | --- | --- | --- |
| **`audit`** | **None in target repo** (temp dir only if needed) | `audit_readme.py` + 100-point rubric scorecard | Every file in the target repository |
| **`copy`** | Requested README file(s) only | `audit_readme.py --strict` | Existing image embeds and visual assets |
| **`visual`** | Assets under `assets/readme/` (and README embeds only if approved) | `theme_svg.py --check` + `run_qa.py` (trusted repo) | Existing README prose and links |
| **`full`** | Requested README file(s) + needed assets under `assets/readme/` | `audit_readme.py --strict`, `theme_svg.py --check`, `run_qa.py` | Git history (never commits, pushes, or uploads externally without approval) |

## Concrete copy upgrade

| Before (typical draft) | After (`polish-github-readme`) |
| --- | --- |
| *Seamlessly revolutionizes multi-agent coding with a powerful, next-gen unified ecosystem.* <!-- polish-ignore:hype --> | *Coordinate local coding agents across your computers from one web workspace. Code, keys, and session logs stay on local disk.* |
| *Supports dual-granularity `sh_agent_cooldown` on `error:rate_limited` with zero-LLM alarm wake.* | *Rate-limit windows pause the session in `idle` instead of failing it, free the repo queue for other work, and auto-resume with zero LLM calls once the quota resets.* |

> [!TIP]
> Use scoped `<!-- polish-ignore:hype -->` (or `:bullet` / `:all`) on intentional bad-copy demo lines so `audit_readme.py --strict` keeps enforcing every other check on the rest of the file.

## Three-stage workflow

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/pipeline-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/pipeline-light.svg">
    <img src="./assets/readme/en/pipeline-light.svg" width="100%" alt="Three-stage workflow: Stage 1 upgrades prose and structure with audit_readme.py; Stage 2 captures real UI proof or derives dual-theme pure SVGs with theme_svg.py; Stage 3 runs local browser probes and screenshots with devtools_qa_probe.js.">
  </picture>
</p>

1. **Inspect facts first:** read manifests, docs, CLI help, and tests so every claim matches repository evidence before editing.
2. **Upgrade copy and reading order:** check reader fit, runnable onboarding with `Done when:`, and bilingual factual alignment before line-editing sentences.
3. **Choose the right medium:** prefer plain Markdown, CLI output, real app captures, or native Mermaid before writing custom pure SVGs. For dual-theme SVGs, edit one `*-light.svg` master and derive `*-dark.svg` via `theme_svg.py` (`--check` = 0 drift).
4. **Run scoped verification:** run static checks on all repos and local browser probes on trusted repos, reporting exact terminal statuses, clamped viewports, and unmeasured items without overstating coverage.

## Verification and trust boundaries

`run_qa.py` runs `audit_readme.py`, renders sanitized local Light and Dark HTML previews (`render_github_preview.py`), and runs **both** `devtools_qa_probe.js` and screenshot capture on the **exact same HTML** across three cells: `desktop-light (1280×900)`, `desktop-dark (1280×900)`, and `mobile-dark (390×844)`.

- **900px SVG stage and WCAG 2.1 AA:** referenced local SVGs are measured on a `900px` stage for viewBox clipping, 4-side container `<rect>` overflow, text collisions, rendered font size, and unrounded WCAG 2.1 AA contrast (`>= 4.5:1` regular text; `>= 3.0:1` large text `>= 24px` or `>= 18.67px` bold). Gradient, translucent, or background-less nodes are counted in `unmeasuredContrast` instead of passing silently.
- **Terminal statuses and exit codes:**
  - `PASS` (`0`): static checks and all browser matrix cells passed with requested viewport widths and full SVG AA measurement.
  - `STATIC_ONLY` (`0`): browser phase skipped (`--skip-browser`) or no local browser found (exits `1` if `--require-browser` is set).
  - `INCONCLUSIVE` (`0`, or `1` with `--strict-viewport`): zero hard errors, but the OS clamped a headless viewport (for example, Windows headless Chrome clamps `390px` to `~504px`) or some SVG contrast nodes were unmeasured.
  - `FAIL` (`1`): static error, strict advisory, broken image, horizontal overflow, SVG clip/collision, WCAG AA failure, or missing required browser.
  - `ERROR` (`2`): invalid invocation (such as a nonexistent explicit `--browser` path) or tool failure.
- **Local preview boundary:** `render_github_preview.py` is a constrained local Light/Dark preview, not GitHub's production GFM renderer. Live GitHub rendering after push (and real mobile width when headless Chrome clamps `390px`) remains the final check.

## Key entry points

| Path | Role |
| --- | --- |
| [`skills/polish-github-readme/SKILL.md`](./skills/polish-github-readme/SKILL.md) | 4-mode workflow, permission gates, portable script contract, and on-demand reference map |
| [`skills/polish-github-readme/scripts/`](./skills/polish-github-readme/scripts/) | Zero-dependency QA & SVG tooling (`audit_readme.py`, `run_qa.py`, `theme_svg.py`, `render_github_preview.py`, `devtools_qa_probe.js`) |
| [`skills/polish-github-readme/references/`](./skills/polish-github-readme/references/) | On-demand guides for copy craft, architecture, media selection, presets, SVG craft, DevTools QA, and 100-point rubric |
| [`tests/test_scripts.py`](./tests/test_scripts.py) | Automated regression & negative-control suite run in GitHub Actions CI |

## When to use and boundaries

- **Use this skill when:** you want an open-source repo, CLI, library, or bilingual project README with clear onboarding, accurate technical prose, and browser-checked visuals.
- **Not a fit for:** personal GitHub profile stat-card walls, auto-generated API reference sites, or marketing landing pages with heavy motion/WebGL.
- **Factual scope:** does not fabricate stars, benchmarks, users, or compatibility claims, and flags basic local home-path patterns before publishing.
- **External approval gates:** commits, pushes, PRs, and GitHub `user-attachments` uploads always require separate user authorization.
- **Credits:** visual restraint principles inspired by MIT-licensed [`beautify-github-readme`](https://github.com/oil-oil/beautify-github-readme); live capture and probing designed to work with [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp).

## License

Released under the [MIT License](LICENSE).
