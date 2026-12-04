---
name: polish-github-readme
description: Polish GitHub READMEs end-to-end—combining senior-engineer copywriting and expression upgrades, clear information architecture, project-native visuals (real screenshots, pure SVG, or optional hybrid PNG/WebP), and live browser verification via chrome-devtools-mcp. Use when a user wants full GitHub README restructuring, visual/SVG upgrades, product screenshots, bilingual localization, or light/dark browser rendering QA. Do not use for wording-only prose polish keeping technical facts and layout unchanged (use a prose-humanizing skill such as otto-humanize) or narrow setup/API accuracy updates without visual or homepage redesign (use a technical-docs skill such as otto-docs).
---

# Polish GitHub README

Upgrade a GitHub README into a clear, verifiable engineering document that earns trust in the first screen.

Three pillars work together—never visuals bolted onto weak copy:

1. **Copy & expression craft** — lead with concrete outcomes, back every claim with repository evidence, tighten reading order, and write idiomatically in each language.
2. **Project-native visual proof** — prefer real screenshots, CLI outputs, or native Markdown/Mermaid first; use deterministic pure SVG when custom hierarchy or branded system maps earn their keep.
3. **Verifiable QA** — run static audits (`audit_readme.py`), deterministic dual-theme checks (`theme_svg.py --check`), and on trusted local repos, real-browser DOM/SVG/WCAG probing (`run_qa.py` or `chrome-devtools-mcp`).

## 1. Execution Modes & Side-Effect Boundaries

Select exactly one mode before taking action. Honor its read/write/verification boundary strictly:

| Mode | Reads | Writes | Required verification | When to ask |
| --- | --- | --- | --- | --- |
| **`audit`** | Target README(s), manifests, docs; optional live GitHub URL if asked | **None in target repo.** Write any scratch artifacts only to OS temp dir | `audit_readme.py` (static only on unfamiliar repos); rubric scorecard | Never ask if user requested an audit |
| **`copy`** | Target README(s), manifests, docs, CLI help, tests | Requested README file(s) only. **Keep existing images and assets untouched** | `audit_readme.py --strict` (plus `run_qa.py --skip-browser` or trusted browser check if images were referenced) | Only if language coverage (e.g., EN vs EN+ZH) is ambiguous |
| **`visual`** | Repo UI/site/CSS tokens, existing assets, README image slots | New/updated assets under `assets/readme/`; edit README embed tags **only** if embedding was requested or approved | `theme_svg.py --check` (if dual-theme SVGs) + `run_qa.py` (trusted repo) | Only if visual medium, motion, or README embedding is ambiguous |
| **`full`** | Repo facts + optional live UI/showcase | Requested README file(s) + needed assets under `assets/readme/` | `audit_readme.py --strict`, `theme_svg.py --check` (if applicable), `run_qa.py` (trusted repo), optional `chrome-devtools-mcp` pass | Once, only when scope, language coverage, or major visual medium is ambiguous |

**Execution & permission rules:**

- **Clear intent proceeds directly.** If the user says "rewrite the Quick Start in English" or "replace the screenshot and embed it", execute without redundant confirmation prompts.
- **Separate authorization for external side effects.** Never commit, push, open PRs, or upload media to GitHub `user-attachments` without explicit user approval.
- **Language scope is independent of mode.** Do not create a second language README (e.g., `README.zh-CN.md`) unless the repository already maintains one or the user asks for it.
- **Trust boundary for local browser preview.** `render_github_preview.py` and `run_qa.py` (without `--skip-browser`) load local README HTML and SVG into a local browser document. Run local browser previews **only on trusted local repositories**. On untrusted or unfamiliar repositories, run static `audit_readme.py` (or `run_qa.py --skip-browser`) only.
- **Motion is always opt-in.** Static visuals (PNG/WebP/SVG/Markdown) are the default; any animated format (MP4 or GIF) requires user opt-in and must keep a static fallback.

## 2. Portable Script Execution

Never assume helper scripts live inside the target repository's working directory (`cwd`). Resolve `<SKILL_DIR>` from the directory containing this loaded `SKILL.md` file, and pass the target repository's README path explicitly:

```sh
# Static audit (safe on any repository, zero dependencies, Python 3.10+)
python "<SKILL_DIR>/scripts/audit_readme.py" "/path/to/target/README.md" --strict

# Trusted local repo QA (writes artifacts outside target repo, e.g. OS temp dir)
python "<SKILL_DIR>/scripts/run_qa.py" "/path/to/target/README.md" --out-dir "/tmp/readme-qa" --strict

# Deterministic Light -> Dark SVG derivation & zero-drift check
python "<SKILL_DIR>/scripts/theme_svg.py" "assets/readme/en/hero-light.svg" "assets/readme/en/hero-dark.svg" --preset swiss-vermilion --check
```

## 3. On-Demand Reference Loading

Load references only when the active mode actually needs them—do not pull visual or browser guides into a pure `copy` task:

| Condition | Load these references |
| --- | --- |
| `audit` mode (or before/after scoring) | `references/quality-rubric.md`, `references/copywriting-craft.md` |
| `copy` or `full` mode | `references/copywriting-craft.md`, `references/content-architecture.md` |
| `visual` or `full` mode (Step 1: pick medium) | `references/github-showcase-formats.md` (single canonical media decision table) |
| Only after choosing custom SVGs or composed visual boards | `references/visual-direction.md`, `references/svg-and-media-craft.md`, `references/palette-presets.md` |
| Only when running `chrome-devtools-mcp` or local browser capture/QA | `references/chrome-devtools-workflow.md` |

## 4. Workflow

### Step 1: Inspect repository facts (read-only)

- Read existing README(s), package manifest, `LICENSE`, `docs/`, CLI help/commands, and tests or CI workflows referencing READMEs.
- Only when inspecting a web UI/live page is in scope and `chrome-devtools-mcp` is available at runtime, load `references/chrome-devtools-workflow.md` to capture the current fold, inspect computed CSS tokens, or capture clean screenshots.
- **Honesty & privacy boundary:** never invent stars, benchmarks, users, or unverified compatibility. Keep local absolute paths, private hostnames/repos, credentials, and raw logs out of public READMEs and assets.

### Step 2: Lock a compact brief (skip for narrow single-paragraph edits)

```text
Mode & files:        mode + exact files allowed to change
Audience & fit:      who evaluates this repo and who should look elsewhere
One-sentence value:  what it does + key constraint, in plain language
Strongest proof:     real screenshot, CLI output, architecture, or verified test
First working path:  shortest copy-paste command + explicit "Done when:" check
Visual plan:         none / real capture / Mermaid / pure SVG (only if in scope)
```

### Step 3: Upgrade copy & structure (`full`, `copy`)

Follow `references/copywriting-craft.md` and `references/content-architecture.md` in evidence priority order:

1. **Reader problem & fit** — answer what it does, who it is for, and key non-goals upfront.
2. **Evidence-backed claims** — trace every claim to code, docs, or tests; mark unexecuted commands or unverified items honestly.
3. **Runnable first path** — put the shortest safe command with an explicit `Done when:` verification signal before advanced deployment.
4. **Language alignment** — keep facts, commands, and limits aligned across bilingual READMEs while writing idiomatically in each language.
5. **Line editing** — cut AI clichés, hype, duplicated promises, and 80+ word bullet walls; keep commands, tables, headings (`##`), and links in plain Markdown.

### Step 4: Build project-native visuals (`full`, `visual`)

1. Choose the lowest-maintenance, highest-trust medium from `references/github-showcase-formats.md` (text/CLI output, real app capture, native Mermaid, or pure SVG).
2. If authoring pure SVGs, follow `references/visual-direction.md`, `references/svg-and-media-craft.md`, and `references/palette-presets.md`:
   - Derive colors from real project tokens first; use curated presets as starting points while preserving WCAG 2.1 AA contrast (`>= 4.5:1` regular text, `>= 3.0:1` large text `>= 24px` or `>= 18.67px` bold, unrounded).
   - For Light/Dark adaptive SVGs, maintain one Light master (`*-light.svg`) with theme-neutral `<desc>` and explicit `data-theme-role` overrides, derive `*-dark.svg` via `scripts/theme_svg.py`, and gate with `--check` (0 drift).

### Step 5: Verify honestly

- **All edit/audit modes:** run `audit_readme.py --strict` (using scoped `<!-- polish-ignore:hype -->` only on intentional bad-copy demo lines).
- **Dual-theme SVG pairs:** run `theme_svg.py <light> <dark> --preset <name> --check` and confirm exit `0`.
- **Trusted local repos with visuals or layout changes:** run `run_qa.py <README> --out-dir <TEMP_DIR> --strict` (pass `--require-browser` when browser QA is mandatory).
  - Understand the terminal statuses:
    - `PASS` (exit `0`): static + every browser matrix cell (`desktop-light`, `desktop-dark`, `mobile-dark`) passed with requested viewport width and measured WCAG AA contrast.
    - `STATIC_ONLY` (exit `0`): browser phase skipped or no browser found (only when `--require-browser` is NOT set).
    - `INCONCLUSIVE` (exit `0`, or `1` with `--strict-viewport`): zero hard errors, but a viewport was clamped by the OS (e.g., Windows headless minimum width) or some SVG contrast nodes were unmeasured (`gradient`, `opacity`, etc.).
    - `FAIL` (exit `1`): static errors, strict advisories, broken images, overflow, SVG clipping/collisions, WCAG AA failures, or missing required browser.
    - `ERROR` (exit `2`): invalid arguments (such as a nonexistent `--browser` path) or tool execution failure.
  - Visually inspect the generated Light and Dark screenshots before handoff, and never store scratch QA folders inside the target repository.

### Step 6: Hand off clearly

Report:

- Exact mode executed, files changed, and files intentionally left untouched.
- Key copy/structure improvements and visual assets created or refreshed.
- Exact verification commands run, terminal status (`PASS` / `STATIC_ONLY` / `INCONCLUSIVE` / `FAIL`), any unmeasured or clamped cells, and what remains unverified (e.g., live GitHub post-push rendering or mobile app rendering).
