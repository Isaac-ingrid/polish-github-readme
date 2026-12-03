# SVG & Media Production Craft

## 1. Choose the Right Medium

| Asset job | Default medium | Why |
| --- | --- | --- |
| Live app UI, real terminal output, showcase state | **Real PNG/WebP screenshot** (captured via `chrome-devtools-mcp`) | Real pixels carry stronger proof than drawn mockups |
| Hero, architecture map, state/pipeline diagram, comparison board | **Pure deterministic SVG** | Lightweight (`5–15 KB`), razor-sharp at every DPR, git-diffable, easy to edit |
| Hero needing photorealistic subject or complex character art | **Hybrid SVG → PNG/WebP** (only after user confirms) | SVG controls layout/copy; publish composed PNG/WebP and keep editable sources under `assets/readme/source/` |
| Short interaction flow where motion genuinely teaches | **Opt-in GitHub-safe GIF** + static SVG/PNG fallback | GitHub strips SVG animations; GIF is opt-in only, never default |

Never rasterize body prose, install commands, links, or tables into images.

## 2. SVG Canvas & Rendered-Size Math

Use a **`1200`-unit-wide `viewBox`** for full-width README modules:

- Hero: `1200 × 360–420`
- Architecture / system map: `1200 × 400–520`
- Sequence / workflow strip: `1200 × 320–400`
- UI / annotated specimen: `1200 × 500–600`

GitHub scales full-width images into an ~`896–900px` desktop column (`0.75×` scale) and ~`360px` on mobile. Design against the **rendered** pixel size:

```text
rendered_px = svg_font_size × (column_width / viewBox_width)
```

| Role | Min SVG units (`1200` viewBox) | Rendered at `900px` |
| --- | ---: | ---: |
| Hero / display title | `48–64` | `36–48px` |
| Card / panel heading | `22–26` | `16.5–19.5px` |
| Essential body / diagram text | `19–21` | `14.2–15.8px` |
| Supporting labels & chips | `18` | `13.5px` |
| Nonessential mono metadata only | `16` | `12px` |

Never drop text below `16` SVG units. If labels do not fit cleanly, shorten copy, increase height, or split the diagram—never shrink fonts below threshold.

## 3. CJK & Typography Pitfalls

- Use system font stacks only (no web fonts or external `@import`):
  - Sans: `-apple-system, BlinkMacSystemFont, Segoe UI, PingFang SC, Microsoft YaHei, sans-serif`
  - Mono: `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`
- Budget width separately for English and Chinese:
  - Latin sans averages `~0.54 × fontSize` per character (`~0.60` in bold/mono).
  - CJK characters are full square ems (`~1.0 × fontSize`). A 14-character Chinese line at `19px` needs `~266px` + padding—never squeeze a long Chinese translation into an English card box.
- Split lines explicitly with separate `<text>` coordinates; SVG does not auto-wrap.

## 4. GitHub-Safe SVG Engineering Rules

- **Required metadata:** `width`, `height`, `viewBox`, `role="img"`, `aria-labelledby`, `<title>`, and `<desc>`.
- **Forbidden elements:** `<script>`, `<foreignObject>`, external `<image href="http...">`, remote `@font-face`, CSS animations that carry essential meaning, and heavy drop-shadow filters.
- **Arrows without orientation bugs:** Prefer explicit `<polygon>` arrowheads over `<marker orient="auto">` on short vertical lines (`orient="auto"` rotates shapes relative to the `+X` axis and frequently misaligns vertical arrows).
- **Avoid overlapping lines behind text:** Flank labels with clean arrows or place labels in dedicated non-intersecting lanes.
- **Name `<g id="...">` groups by semantic role** so future maintainers can edit coordinates by hand.

## 5. Standard Embed & Asset Layout

Store assets under lowercase hyphenated paths:

```text
assets/readme/
├── en/
│   ├── hero.svg
│   └── architecture.svg
└── zh-CN/
    ├── hero.svg
    └── architecture.svg
```

Embed with explicit `width="100%"` and meaningful `alt` text. Prefer adaptive `<picture>` embeds when providing matched Light and Dark variants:

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/hero-light.svg">
    <img src="./assets/readme/en/hero-light.svg" width="100%" alt="Plain-language summary of what this visual communicates">
  </picture>
</p>
```

For single-theme SVGs:

```html
<p align="center">
  <img src="./assets/readme/en/hero.svg" width="100%" alt="Plain-language summary of what this visual communicates">
</p>
```

Keep every SVG lightweight (typically `< 25 KB`) and every PNG/WebP screenshot reasonably compressed (`< 400 KB` unless showing dense real UI).
