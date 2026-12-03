# README Quality Rubric (100-Point Audit)

Use this rubric in **Audit mode (`audit`)** and as a before/after benchmark in **Full (`full`)** and **Copy (`copy`)** modes. Score honestly from real evidence only.

## Scoring Breakdown

| Dimension | Weight | What a high score looks like |
| --- | ---: | --- |
| **1. First-Screen Clarity** | 25 | Within 5 seconds on `1280×800`, a cold visitor knows what the project does, who it is for, why it differs, and where to jump next. No badge clutter or internal jargon wall before the value prop. |
| **2. Copy Craft & Expression** | 25 | Calm, concrete, mechanism-first prose. Zero AI clichés or marketing hype. Short scannable bullets/tables, zero duplicated promises, and idiomatic language (if bilingual, both versions read natively and stay in sync). |
| **3. Proof, Honesty & Boundaries** | 20 | Real screenshot, real output, or accurate architecture appears early. Every claim traces to code/docs. Limits, non-goals, security/cost caveats, and privacy hygiene are visible and honest. |
| **4. Visual & Layout Quality** | 15 | Visuals feel native to the project, survive both GitHub Light and Dark modes, pass `devtools_qa_probe.js` with zero broken images/clipping/overlap, and keep text readable at `900px` desktop width. |
| **5. Onboarding & Maintainability** | 15 | Shortest working install + first command comes before advanced deployment; includes a clear "Done when:" check; advanced ops are folded or linked cleanly; all local links resolve and files use clean LF endings. |

## Audit Output Format

In `audit` mode, return:

1. **Scorecard table** (each dimension's score + 1-line diagnosis + total `/100`).
2. **Top 5 highest-leverage fixes** ordered by reader impact (copy, structure, proof, and visual).
3. **Concrete Before / After rewrites** for 2–3 weak passages directly quoted from the current README.
4. **Automated check output** from `scripts/audit_readme.py` (and `devtools_qa_probe.js` if browser inspection ran).
5. **Recommended next mode** (`copy`, `visual`, or `full`), waiting for user approval before editing anything.
