# SVG & Media Production Craft

Load this guide only after `references/github-showcase-formats.md` confirms that pure SVG (or a user-approved hybrid raster) is the right medium. Never rasterize body prose, install commands, links, or tables into images.

## 1. SVG Canvas & 900px Desktop Stage Math

Use a **`1200`-unit-wide `viewBox`** for full-width README modules:

- Hero: `1200 × 360–420`
- Architecture / system map: `1200 × 400–520`
- Sequence / workflow strip: `1200 × 320–400`
- UI / annotated specimen: `1200 × 500–600`

GitHub scales full-width README images into an ~`896–900px` desktop column (`0.75×` scale). `devtools_qa_probe.js` measures SVGs on a **`900px` stage** (`rendered_px = svg_font_size × (900 / viewBox_width)`):

| Role | Min SVG units (`1200` viewBox) | Rendered at `900px` stage |
| --- | ---: | ---: |
| Hero / display title | `48–64` | `36–48px` |
| Card / panel heading | `22–26` | `16.5–19.5px` |
| Essential body / diagram text | `19–21` | `14.2–15.8px` |
| Supporting labels & chips | `18` | `13.5px` |
| Nonessential mono metadata only | `16` | `12px` |

Never drop text below `16` SVG units. If labels do not fit cleanly, shorten copy, increase height, or split the diagram—never shrink fonts below threshold. Remember that mobile screens (`~360px` column) shrink a `1200`-unit SVG to `0.30×`; verify mobile legibility visually in a real browser or live GitHub mobile view, and keep critical details in plain Markdown.

## 2. Deterministic Single-Source Dual-Theme SVGs (`theme_svg.py`)

When shipping matched `*-light.svg` + `*-dark.svg` pairs, make **`*-light.svg` the single hand-edited source** and derive `*-dark.svg` deterministically via `scripts/theme_svg.py`:

- Keep `<desc>` and XML comments **theme-neutral** (do not write `"light hero"` or `"亮色版"` in the master, because `theme_svg.py` preserves text and comments verbatim).
- Use **`data-theme-role="..."`** on elements whose Dark paint intentionally diverges from the base color map:
  - `focal-card` — proof sheet outer `<rect>` (`#141413` light stroke → `#3D3B37` dark stroke)
  - `focal-stage` — highlighted workflow stage `<rect>` (`#141413` light stroke → `#524F4A` dark stroke)
  - `reticle` — corner selection reticles (`#141413` light stroke → `#E06B53` dark stroke)
  - `accent-text` — eyebrows, section kickers, or key metrics (`#57554E`/`#141413` light → `#E06B53` dark)
  - `accent-arrow` — arrow pointing into the focal stage (`#141413` light → `#E06B53` dark)
- Gate every pair in CI with:
  ```sh
  python "<SKILL_DIR>/scripts/theme_svg.py" assets/readme/en/hero-light.svg assets/readme/en/hero-dark.svg --preset swiss-vermilion --check
  ```
- Avoid putting raw text over gradients or translucent `<rect>` layers when you want automated WCAG 2.1 AA verification (`devtools_qa_probe.js` explicitly flags gradient/translucent pairs as `unmeasuredContrast` rather than passing them blindly).

## 3. CJK & Typography Pitfalls

- Use system font stacks only (no web fonts or external `@import`):
  - Sans: `-apple-system, BlinkMacSystemFont, Segoe UI, PingFang SC, Microsoft YaHei, sans-serif`
  - Mono: `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`
- Budget width separately for English and Chinese:
  - Latin sans averages `~0.54 × fontSize` per character (`~0.60` in bold/mono).
  - CJK characters are full square ems (`~1.0 × fontSize`). A 14-character Chinese line at `19px` needs `~266px` + padding—never squeeze a long Chinese translation into an English card box.
- Split lines explicitly with separate `<text>` elements; SVG does not auto-wrap.

## 4. GitHub-Safe SVG Engineering Rules

- **Required metadata:** `width`, `height`, `viewBox`, `role="img"`, `aria-labelledby`, `<title>`, and `<desc>`.
- **Forbidden elements & attributes:** `<script>`, `<foreignObject>`, inline `on*=` event handlers, `javascript:` URIs, external `<image href="http...">`, remote `@font-face`, CSS animations carrying essential meaning, and heavy drop-shadow filters.
- **Arrows without orientation bugs:** Prefer explicit `<polygon>` arrowheads or crisp Unicode arrows (`→`) over `<marker orient="auto">` on short vertical lines (`orient="auto"` rotates relative to `+X` and frequently misaligns vertical arrows).
- **Avoid lines crossing behind text:** Break separator lines around arrows/labels or place labels in non-intersecting lanes.
- **Name `<g id="...">` groups by semantic role** so maintainers can inspect and update coordinates by hand.

## 5. Standard Embed & Asset Layout

Store assets under lowercase hyphenated paths:

```text
assets/readme/
├── en/
│   ├── hero-light.svg
│   └── hero-dark.svg
└── zh-CN/
    ├── hero-light.svg
    └── hero-dark.svg
```

Embed with `width="100%"` and meaningful `alt` text. Use `<picture>` for Light/Dark pairs:

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/hero-light.svg">
    <img src="./assets/readme/en/hero-light.svg" width="100%" alt="Plain-language summary of what this visual communicates">
  </picture>
</p>
```

Keep every SVG lightweight (typically `< 25 KB`) and every PNG/WebP screenshot reasonably compressed (`< 400 KB` unless showing dense real UI).
