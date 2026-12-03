# Content Architecture & Progressive Disclosure

Most weak READMEs do not lack information—they bury the answer to "should I care?" under architecture trivia, configuration flags, and contributor notes.

## 1. The 5-Second Above-the-Fold Test

Without scrolling on a `1280×800` desktop viewport, a first-time visitor must immediately grasp:

1. **What is this?** (Category + plain-language function)
2. **Why is it worth my attention?** (Core constraint solved or mechanism that separates it from alternatives)
3. **What does it look like or output?** (Real proof right below or integrated into the hero)
4. **Where do I jump next?** (Compact anchor nav or shortest command)

## 2. Default Reading Sequence

Use this sequence unless the project has a stronger domain convention (e.g., an academic benchmark repo):

```text
1. Language / Quick-Nav Bar (single quiet line, if multilingual or docs-rich)
2. Hero (identity + one-sentence value + native visual)
3. Plain-Language Lead (2-3 crisp sentences) + Jump Links
4. Real Proof (product screenshot, CLI output, or annotated specimen)
5. Why It Exists / Core Capabilities (4-5 scannable pillars + compatibility table)
6. How It Works (concise architecture or workflow diagram + 3 mechanism bullets)
7. Quick Start (shortest working path FIRST, with explicit "Done when:" check)
8. Real Examples (2-4 concrete prompts, snippets, or end-to-end usages)
9. Safety Boundaries, Limits & Non-Goals (honest trade-offs up front)
10. Collapsible <details> for Advanced Ops / Design Notes (zero clutter, zero lost info)
11. Documentation Index & License
```

## 3. What to Keep Visible vs Fold vs Delete

| Content type | Action |
| --- | --- |
| Value prop, real proof, shortest install + first run, key limits | **Keep top-level and scannable** |
| Secondary deploy scripts, legacy comparisons, long env-var tables, troubleshooting details | **Move into `<details>` or link to `docs/`** |
| Repeated promises across 3 sections, internal DB table/column names, marketing slogans, obsolete roadmap items | **Delete from README** |
| Local absolute paths, personal hostnames, private `.env` filenames, raw logs, unverified benchmarks | **Exclude unconditionally** |

## 4. Adapting to Project Archetypes

| Archetype | Strongest proof right after Hero | Shortest first-use path |
| --- | --- | --- |
| **CLI / Dev tool** | Real terminal command + clean output or diff | Global/npx install + 1 safe read-only command |
| **Self-hosted app / Web workspace** | Real UI screenshot (via `chrome-devtools-mcp`) or authentic dark/light interface specimen | Local 1–2 command trial (`docker compose up` / `pnpm local:up`) before production VPS guide |
| **Library / SDK** | Minimal 10-line working code snippet showing input → output | Package install + copy-paste runnable snippet |
| **Agent Skill / MCP server** | Real before/after output or workflow pipeline | One-line install or MCP config snippet + 1 concrete prompt |

## 5. High-Trust 30-Second Decision Modules

Top engineering repositories earn adoption quickly by answering the three questions skeptical developers ask before installing:

### A. When to use / Non-goals (Honest scope box)
State both fit and explicit exclusions in 4–6 crisp bullets:

```markdown
- **Use this when:** you need X under constraint Y.
- **Not a fit for:** Z (prefer `<alternative>` instead).
```

### B. Honest Comparison Table
When readers naturally compare the repo against 1–2 well-known alternatives, show **concrete architectural differences** (runtime, storage, network boundary, trade-offs)—never "all green checkmarks for us, all red X for everyone else."

## 6. Markdown vs Visual Boundary

Keep **all** of these in plain Markdown (never locked inside images):

- Install commands, CLI flags, config JSON/YAML, and prompts people copy-paste
- Links to docs, live demos, issues, and licenses
- Compatibility matrices, version requirements, and exact security caveats
- Section headings (`##`) so GitHub's native Table of Contents and URL anchors work
