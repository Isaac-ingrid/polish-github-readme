# Visual Direction (Project-Native, Never Template-Driven)

Load this guide only after `references/github-showcase-formats.md` confirms that custom SVGs or composed visual boards earn their place. Good README visuals look like they came from the repository's own author—not from a reusable marketing kit.

## 1. Derivation Order

Make visual decisions strictly in this order:

1. **Product semantics:** What concrete object does the tool work on? (Networks, SQLite ledgers, ASTs, DOM trees, audio tracks, CLI diffs, browser tabs.)
2. **Existing identity:** Inspect the repo's logo, CSS tokens (via source stylesheets or `evaluate_script` computed styles in `chrome-devtools-mcp`), terminal colors, or existing docs. Reuse authentic hex tokens rather than inventing a second brand.
3. **Reader expectation:** Infrastructure and security tools earn trust through precision and calm contrast; creative/UI tools earn trust through crisp specimens.
4. **Restrained visual spec:** Freeze this 5-line spec before drawing a single asset:

```text
Palette:      canvas / surface / primary-ink / muted-ink / 1-2 functional accents
Typography:   system sans + system mono (plus serif only when domain-native)
Shape:        consistent corner radius + 1px-1.5px stroke weight + spacing unit
Motif:        one small project-native cue (e.g., corner brackets, prompt glyph, diff rail)
Density:      calm technical / sparse editorial / structured diagram
```

## 2. Anti-Template Discipline

- **Never stamp one signature color/grid across unrelated repositories.** A database engine, a browser automation plugin, and a design-system library should never look like siblings.
- **Give every visual one clear communication job.** Prefer 1–3 high-signal modules (hero, real proof, architecture/workflow) over decorative section banners.
- **Keep section headings in Markdown `##` by default.** Real headings preserve GitHub anchors, Table of Contents, copyability, and accessibility.
- **Apply the "remove the repo name" test.** If deleting the project name from the hero leaves a generic graphic that fits any repo, redesign the proof panel around the project's actual mechanism.

## 3. Dual-Theme GitHub Survival (Light + Dark)

GitHub renders READMEs on both `#ffffff` (Light) and `#0d1117` (Dark). Pick the cleanest strategy for the repository:

- **Adaptive `<picture>` pair (recommended for neutral / editorial / general-purpose repos):** maintain one master `*-light.svg` (e.g., warm archival paper `#F8F7F4` + pure white focal surface `#FFFFFF` + deep carbon ink `#141413`, or tokens extracted from the project's own light UI) and derive `*-dark.svg` deterministically via `scripts/theme_svg.py` so both themes share one coherent visual system and stay at zero drift (`--check`).
- **Single self-contained theme (for dark-only or brand-locked products):** when the product itself has a strictly dark identity (e.g., a terminal or dark-only instrument console), supply a complete background `<rect>` with a crisp outer hairline so contrast holds cleanly on both GitHub backgrounds.
- Never ship transparent SVGs whose text disappears on either GitHub Light or GitHub Dark.

## 4. Restraint Rules & Elevated Light-Mode Craft

- **One focal point per board:** let one proof sheet or focal stage step forward while neighboring blocks step back via whitespace and hairlines; never let four boxes and four bright colors compete at once.
- **No box-in-box clutter:** never wrap a bordered card inside a bordered panel with bordered badges inside that. Where whitespace or a single `1px` hairline already separates sections, remove the redundant border.
- **Do not disguise static metadata as buttons:** avoid putting 4–5 bordered rectangular "button" chips in a row for plain mode names or tags; use one anchor pill + quiet inline typography instead.
- **Prefer tactile, calibrated surfaces over generic Tailwind blue/gray:** when the repository has no existing palette, start from a calibrated preset in `references/palette-presets.md` and preserve WCAG 2.1 AA contrast on every text node.
- **Ration functional accents:** use accents for active paths, diff rails, or verified cues—never paint every box bright.
- **Avoid heavy blur filters, glossy gradients, and generic "glowing AI brain / circuit board" tropes.**
