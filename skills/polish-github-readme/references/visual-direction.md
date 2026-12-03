# Visual Direction (Project-Native, Never Template-Driven)

Good README visuals look like they came from the repository's own author—not from a reusable marketing kit.

## 1. Derivation Order

Choose visual decisions strictly in this order:

1. **Product semantics:** What concrete object does the tool work on? (Networks, SQLite ledgers, ASTs, DOM trees, audio tracks, CLI diffs, browser tabs.)
2. **Existing identity:** Inspect the repo's logo, CSS tokens (`get_css_styles` via `chrome-devtools-mcp`), terminal colors, or existing docs. Reuse real hex tokens rather than inventing a second brand.
3. **Reader expectation:** Infrastructure and security tools earn trust through precision and calm contrast; creative/UI tools earn trust through crisp specimens.
4. **Restrained visual finish:** Freeze the spec below before creating a single asset.

```text
Palette:      canvas / surface / primary-ink / muted-ink / 1-2 functional accents
Typography:   system sans + system mono (plus serif only when domain-native)
Shape:        consistent corner radius + 1px-1.5px stroke weight + spacing unit
Motif:        one small project-native cue (e.g., corner brackets, prompt glyph, diff rail)
Density:      calm technical / sparse editorial / structured diagram
```

## 2. Anti-Template Discipline

- **Never stamp one signature color/grid across unrelated repositories.** A database tool, a browser automation plugin, and a design-system library should never look like siblings.
- **Give every visual one clear communication job.** Prefer 2–4 high-signal modules (hero, real proof, architecture, core workflow) over 10 decorative section banners.
- **Keep section headings in Markdown `##` by default.** Real headings preserve GitHub anchors, Table of Contents, copyability, and accessibility.
- **Apply the "remove the repo name" test.** If deleting the project name from the hero leaves a generic graphic that fits any repo, redesign the right-hand/integrated visual around the project's actual mechanism.

## 3. Dual-Theme GitHub Survival (Light + Dark)

GitHub renders READMEs on both `#ffffff` (Light) and `#0d1117` (Dark). Choose the cleaner strategy per repository:

- **Adaptive `<picture>` pair (recommended for neutral / editorial / general-purpose repos):** ship matched `*-light.svg` (airy drafting-paper canvas `#F8FAFC`/`#FFFFFF`, deep ink `#0F172A`, high-contrast accents) and `*-dark.svg` (deep slate canvas, light ink) via `<source media="(prefers-color-scheme: light|dark)">` so the README blends naturally into both GitHub themes without dropping a dark brick onto a white page.
- **Single self-contained theme (for dark-only or brand-locked products):** when the product itself has a strictly single-theme identity (e.g., a dark terminal or dark-only instrument UI), supply a complete background `<rect>` with a crisp outer hairline so contrast holds cleanly on both GitHub backgrounds.
- Never ship transparent SVGs with dark text on GitHub Dark or light text on GitHub Light.

## 4. Restraint Rules & Elevated Light-Mode Craft

- **One focal point per board:** let one proof sheet or focal stage step forward while neighboring blocks step back via whitespace and hairlines; never let four boxes and four bright colors compete at once.
- **No box-in-box clutter:** never wrap a bordered card inside a bordered panel with bordered badges inside that. Where whitespace or a single `1px` rule already separates sections, remove the redundant border.
- **Do not disguise static metadata as buttons:** avoid putting 4–5 bordered rectangular "button" chips in a row for plain mode names or tags; use one anchor pill + quiet inline typography instead.
- **Prefer tactile, calibrated surfaces over generic Tailwind blue/gray:** for light-mode editorial boards, pair warm archival paper (`#F8F7F4`) with crisp white focal sheets (`#FFFFFF`), carbon ink (`#141413`), quiet stone hairlines (`#E2DFD7`), and one rationed functional accent (such as Swiss editorial vermilion `#C24934` or Prussian indigo `#2B4270`)—and mirror the exact tonal polarity in dark mode (`#111110` carbon + `#F5F4F0` chalk + `#E06B53` vermilion) so both themes belong to one cohesive system.
- Ration accent colors: use accents only for live state, verified pass, or active paths—never paint every box bright.
- Avoid heavy blur filters, glossy gradients, and generic "glowing AI brain / circuit board" stock tropes.
- If a real screenshot from the running app explains the product faster than an SVG mockup, capture the real screenshot via `chrome-devtools-mcp`.
