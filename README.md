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

Install via the Skills CLI or clone into any Agent Skills-compatible client (Antigravity, Claude Code, Codex, Cursor):

```bash
npx skills add Isaac-ingrid/polish-github-readme
# or clone manually and copy skills/polish-github-readme/ into your client's skills directory:
git clone https://github.com/Isaac-ingrid/polish-github-readme.git
```

### First prompts to try

```text
Use polish-github-readme in audit mode to score this README out of 100 and propose 3 concrete rewrites without editing any files.
```

```text
Use polish-github-readme in copy mode to cut AI clichés, tighten onboarding, and leave all existing images untouched.
```

```text
Use polish-github-readme to upgrade README.md: sharpen the engineering prose, add only visuals that earn their keep, and run local Light/Dark verification.
```

*Done when:* the agent confirms `polish-github-readme` is loaded, honors the selected mode's write boundary, and outputs its scorecard or QA status.

**Optional: connect [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp)** (`npx -y chrome-devtools-mcp@latest` in your host's MCP config, or `npm i -g chrome-devtools-mcp` and check `chrome-devtools --help`) for live GitHub fold checks, computed CSS token inspection, and element screenshots. Without it, the skill falls back automatically to local Chrome/Edge or static checks.

<details>
<summary>Manual host paths and local script / CI verification (optional)</summary>

#### Manual installation paths

Copy the full `skills/polish-github-readme/` directory so `references/` and `scripts/` stay alongside `SKILL.md`:

| Host | Project-level path | Global path (optional) | How to verify discovery |
| --- | --- | --- | --- |
| **Antigravity** | `.agents/skills/polish-github-readme/` | `~/.gemini/config/skills/polish-github-readme/` (or configure `skills.json`) | Ask the agent to list available skills and confirm `polish-github-readme` appears |
| **Claude Code** | `.claude/skills/polish-github-readme/` | `~/.claude/skills/polish-github-readme/` | Check `/skills` or ask the agent whether `polish-github-readme` is loaded |
| **Codex** | `.agents/skills/polish-github-readme/` | `~/.agents/skills/polish-github-readme/` | Invoke `$polish-github-readme` or inspect loaded skills |
| **Cursor** | `.cursor/skills/polish-github-readme/` (or `.agents/skills/polish-github-readme/`) | `~/.cursor/skills/polish-github-readme/` | Check Agent Skills settings or mention `polish-github-readme` in chat |

When running inside another repository, `SKILL.md` instructs the agent to resolve script paths relative to the **loaded `SKILL.md` directory** and pass the target repository's `README.md` as an explicit argument.

#### Local helper scripts and regression suite (contributors / CI, Python 3.10+)

```sh
# Read-only static audit (safe on any repository, zero dependencies)
python skills/polish-github-readme/scripts/audit_readme.py ./README.md --strict

# Regression and negative-control test suite
python -m unittest discover -s tests -v

# Read-only Light -> Dark SVG zero-drift check (never overwrites tracked assets)
python skills/polish-github-readme/scripts/theme_svg.py assets/readme/en/hero-light.svg assets/readme/en/hero-dark.svg --preset swiss-vermilion --check

# Trusted local repos only: static audit + local Chrome Light/Dark/Mobile probes & screenshots
python skills/polish-github-readme/scripts/run_qa.py ./README.md --out-dir ./tmp-qa --strict
```

*Done when:* `audit_readme.py --strict` prints `OK: all static, SVG, link, and copy-craft checks passed.`, `unittest` passes all tests, and `theme_svg.py --check` prints `OK: hero-dark.svg matches hero-light.svg`.

> [!IMPORTANT]
> **Trusted repos only for browser previews:** `run_qa.py` (without `--skip-browser`) mounts local README HTML and SVG into a local Chrome document. On unfamiliar or untrusted repositories, run `audit_readme.py` or `run_qa.py --skip-browser` only.

</details>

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
