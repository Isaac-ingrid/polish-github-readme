# README Quality Rubric (100-Point Audit)

Use this rubric in **Audit mode (`audit`)** and as an honest before/after benchmark in `full` and `copy` modes. Score only from verified evidence—mark any uninspected item **`Unverified`** rather than awarding assumed points.

## Scoring Criteria

| Dimension | Weight | Full marks | Half marks | Zero / Fail |
| --- | ---: | --- | --- | --- |
| **1. First-Screen Clarity** | 25 | Cold visitor grasps category, value, differentiator, and next step in <= 5 seconds; real Markdown `#` H1 exists; no badge/jargon wall before value prop. | Core purpose is understandable after scrolling or parsing jargon; hero/title is present but next step is buried. | Cold visitor cannot tell what the project does or why it exists without reading deep docs. |
| **2. Copy Craft & Expression** | 25 | Calm, concrete, mechanism-first prose; zero unsupported hype or AI clichés; short scannable bullets/tables; bilingual versions (if present) align on all facts and read natively. | Readable overall, but contains dense bullet walls, repeated promises, mild marketing fluff, or minor EN/ZH drift. | Heavy AI clichés, vague claims unsupported by code, broken logic, or literal translationese throughout. |
| **3. Proof, Honesty & Boundaries** | 20 | Concrete proof (real screenshot, real CLI output, test, or accurate diagram) appears early; every claim traces to repo code/docs; non-goals, trust/security limits, and privacy hygiene are explicit. | Proof exists or claims mostly match code, but limits/non-goals are buried or minor overclaims remain. | Fabricated metrics/benchmarks, private local paths leaked, or unsupported compatibility/verification claims. |
| **4. Visual & Layout Quality** | 15 | Visuals fit the repo and survive Light + Dark with zero broken images, overflow, clipping, overlap, or WCAG AA failures. **Text-only / CLI repos earn full 15/15** with clean Markdown hierarchy, readable code/output blocks, and zero layout defects—never penalize skipping unnecessary SVGs. | Visuals exist and communicate value, but show contrast/sizing advisories, minor theme mismatch, or clamped/partial browser checks. | Broken images, unreadable text on Light or Dark GitHub, overlapping/clipped SVG labels, or cluttered box-in-box graphics. |
| **5. Onboarding & Maintainability** | 15 | Shortest safe command + prerequisites + explicit `Done when:` check appear before advanced ops; secondary details are folded/linked; local links resolve; clean LF endings; script paths are portable. | Commands exist and mostly work, but lack a `Done when:` check, bury Quick Start behind deep architecture, or have minor link/CRLF issues. | Broken install commands, destructive first-run snippet overwriting tracked assets, broken links, or missing prerequisites. |

## Verification Status Labels

Every dimension in the scorecard must carry an explicit verification status:

- **`Verified`** — directly observed in repo files, static `audit_readme.py`, or local/live browser inspection.
- **`Partial`** — static checks passed, or browser check ran with clamped viewport / `unmeasuredContrast > 0`.
- **`Unverified`** — not executed in this environment (e.g., live GitHub post-push rendering, unrun install command on another OS, or browser checks skipped on an untrusted repo).

## Audit Output Format

In `audit` mode (strictly read-only; zero writes inside target repo), return:

1. **Scorecard table** with columns: `Dimension | Score | Status (Verified/Partial/Unverified) | 1-line diagnosis` + total `/100`.
2. **Top 5 highest-leverage fixes** ordered by reader impact (starting with reader fit, factual accuracy, and runnable onboarding before cosmetics).
3. **Concrete Before / After rewrites** for 2–3 weak passages directly quoted from the current README.
4. **Automated check output** from `scripts/audit_readme.py` (and `run_qa.py` only if the user explicitly authorized local browser preview on a trusted repo).
5. **Recommended next mode** (`copy`, `visual`, or `full`), waiting for user approval before modifying files.
