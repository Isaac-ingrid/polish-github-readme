# Content Architecture & Progressive Disclosure

Weak READMEs rarely lack information—they bury the answer to "should I care and can I try this?" under internal trivia, configuration flags, and repeated promises.

## 1. The 5-Second Above-the-Fold Test

Without scrolling on a `1280×800` desktop viewport, a cold visitor should immediately grasp:

1. **What is this?** (Category + plain-language function, with a real Markdown `#` title accessible even without images)
2. **Why is it worth my attention?** (Core constraint solved or concrete architectural difference)
3. **What does it look like or output?** (Real proof or crisp command/specimen)
4. **Where do I jump next?** (Compact anchor nav or shortest first command)

## 2. Modular Building Blocks (Order by Reader Task)

Select only the modules the repository genuinely needs, and order them around how readers evaluate *this* project—never force every repo into a rigid 11-section boilerplate, and never force bilingual files into mechanical section-for-section isomorphism when a slightly cleaner native order works better (as long as facts and commands stay aligned).

| Module | Purpose | When to place early |
| --- | --- | --- |
| **Title, Hero & Lead** | Immediate identity + 2–3 sentence value prop + quick jump links | Always first |
| **Quick Start (with `Done when:`)** | Shortest safe command + observable success signal | Place **before** deep mechanics for CLIs, libraries, SDKs, and agent skills |
| **Real Proof** | Screenshot, CLI diff/output, or 10-line runnable snippet | Right after Lead (especially for UI apps and visual tools) |
| **Capabilities / Modes** | 4–6 scannable pillars or a compact mode/feature table | Early when readers must understand scope before installing |
| **How It Works** | Concise diagram (Mermaid or SVG) + 3 mechanism bullets | After Quick Start or Proof—only when architecture clarifies trade-offs |
| **When to Use / Non-Goals / Boundaries** | Explicit fit, security/trust boundaries, honest trade-offs | Always top-level (never bury critical limits in footnotes) |
| **Advanced Ops / Deep Reference** | Env vars, VPS deploy, internals, secondary options | Fold into `<details>` or link to `docs/` |
| **License & Credits** | Legal terms and upstream attributions | Footer |

## 3. What to Keep Visible vs Fold vs Delete

| Content type | Action |
| --- | --- |
| Value prop, shortest safe command + `Done when:`, real proof, key limits & trust boundaries | **Keep top-level and scannable** |
| Secondary deploy scripts, long env-var tables, mirror catalogs, troubleshooting details | **Move into `<details>` or link to `docs/`** |
| Repeated promises across sections, internal DB table/column names, marketing slogans, full auto-drifting file trees | **Delete or condense to 3–5 key entry points** |
| Local absolute paths, personal hostnames, private `.env` filenames, raw logs, unverified benchmarks | **Exclude unconditionally** |

## 4. Adapting to Project Archetypes

| Archetype | Strongest proof | Shortest first-use path |
| --- | --- | --- |
| **CLI / Dev tool** | Real terminal command + clean output or diff | Install + 1 safe read-only command (`--check` / `audit`) |
| **Self-hosted app / Web UI** | Real UI screenshot (via `chrome-devtools-mcp`) | Local 1–2 command trial before production deploy guide |
| **Library / SDK** | Minimal 10-line working input → output snippet | Package install + copy-paste runnable snippet |
| **Agent Skill / MCP server** | Real before/after output + clear mode/command table | Read-only local script check first, then host install path + 1 prompt |

## 5. High-Trust Decision Modules

### When to use / Non-goals
State both fit and explicit exclusions in 4–6 crisp bullets:

```markdown
- **Use this when:** you need X under constraint Y.
- **Not a fit for:** Z (prefer `<alternative>` instead).
```

### Honest comparison table
When readers naturally compare the repo against 1–2 alternatives, show concrete architectural trade-offs (runtime, storage, network/trust boundary)—never an "all green checks for us, all red X for everyone else" marketing chart.

## 6. Markdown vs Visual Boundary

Keep **all** of these in plain Markdown (never trapped inside images):

- Top-level `# Project Name` H1 title (for screen readers, plain-text viewers, and GitHub outline)
- Install commands, CLI flags, config snippets, and prompts people copy-paste
- Links to docs, live demos, issues, and licenses
- Compatibility matrices, version requirements, exit codes, and security caveats
- Section headings (`##`) so GitHub's native Table of Contents and URL anchors work
