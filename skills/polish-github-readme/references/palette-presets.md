# Palette Presets & Color Semantics

Use these presets as **calibrated starting points**, never as mandatory overrides. Decide colors in strict priority order:

1. **Readability & non-color cues first:** every text element must pass WCAG 2.1 AA contrast, and semantic states (`-` / `+`, `PASS` / `FAIL`, warnings) must include text labels or symbols—never rely on color alone.
2. **Project's own identity second:** when the repository already ships a brand color or web UI, extract its computed tokens (via source CSS or `evaluate_script` in `chrome-devtools-mcp`) and honor them. Never force a red-branded product's own logo or brand accent into an error color.
3. **Calibrated preset third:** when starting fresh or authoring unthemed editorial diagrams, pick a matched Light/Dark pair below rather than generic blue/gray boxes or naive hex inversion.

## 1. Editorial Color Semantics & Exact WCAG 2.1 AA Floors

For unthemed editorial boards and status chrome, Light and Dark surfaces carry different visual weight:

- **Warm vermilion / red on unthemed editorial boards:**
  - On **Dark** (`#111110`), luminous vermilion (`#E06B53`) reads cleanly as editorial emphasis.
  - On **Light** (`#F8F7F4` / `#FFFFFF`), red text on neutral headings, eyebrows, or passing metrics can read as an error state. On unthemed Light boards, reserve red for deleted diff lines (`-`), breaking caveats, or real errors—and use carbon ink (`#141413`) or calm graphite (`#57554E`) for neutral headers and passing checks.
- **Green:** reserve for live/online state, added diff lines (`+`), or passed checks—never tint every neutral card green.
- **WCAG 2.1 AA contrast floors (enforced unrounded by `devtools_qa_probe.js`):**
  - **Regular text** (`< 24px` rendered CSS px, or `< 18.67px` if `font-weight >= 700`): **>= 4.5:1** unrounded against its enclosing background.
  - **Large text** (`>= 24px` rendered CSS px, or `>= 18.67px` if `font-weight >= 700`): **>= 3.0:1** unrounded (aim for `>= 7:1` on primary titles).
  - Note: in CSS pixels (`96dpi`), WCAG's `18pt` / `14pt bold` equals `24px` / `18.67px bold`—not `18px` / `14px`.

## 2. Four Curated Starting Palettes

All body and muted text tokens below are calibrated to pass `>= 4.5:1` unrounded on their target Light and Dark surfaces.

### Preset A · Swiss Archival Paper & Carbon (`swiss-vermilion`)
**Best for:** Agent skills, editorial tools, documentation frameworks, standards, and writing/review utilities.

| Role | Light (`*-light.svg`) | Dark (`*-dark.svg`) | Usage |
| --- | --- | --- | --- |
| Canvas | `#F8F7F4` | `#111110` | Outer frame fill (warm paper / warm obsidian) |
| Outer border | `#E2DFD7` | `#282725` | `1.5px` architectural frame (`rx="22"`) |
| Hairline rule | `#E6E3DC` | `#262523` | `1px` single section divider |
| Focal surface | `#FFFFFF` | `#181816` | Elevated single focal proof sheet |
| Focal border | `#141413` | `#3D3B37` | Crisp sheet border (`data-theme-role="focal-card"`) |
| Recessed pill | `#ECEAE3` | `#22211F` | Secondary script/tool label pill |
| Primary ink | `#141413` | `#F5F4F0` | Display title, solid anchor stamp, revised `+` copy |
| Body ink | `#33322F` | `#CCCAC4` | Bullet points and concise prose |
| Muted ink | `#62605A` | `#9A9790` | Supporting notes and mono telemetry keys (`>= 5.8:1` Light, `>= 6.0:1` Dark) |
| Accent / Redline | `#57554E` (neutral header) / `#A43B28` (delete `-` text, `5.9:1` on `#FDF2F0`) / `#C24934` (4px rail) | `#E06B53` | Asymmetric editorial restraint via `data-theme-role="accent-text"` / `reticle` |

### Preset B · Dark Instrument Console (`instrument-console`)
**Best for:** Multi-machine orchestrators, terminal/CLI daemons, observability dashboards, and dark-only developer tools.
*(Usually shipped as a single self-contained dark board with a crisp outer hairline `#1E261D` so contrast holds cleanly on both GitHub themes.)*

| Role | Hex | Usage |
| --- | --- | --- |
| Canvas / Surface / Inset | `#070A08` / `#0B0F0C` / `#0F1410` | Layered near-black instrument chassis |
| Hairlines & Grid | `#10150F` (grid) / `#1E261D` / `#2B362A` | Structure via lines, zero drop shadow |
| Ink (Strong / Body / Muted) | `#F1F7EE` / `#DBE4D7` / `#959F98` | Crisp contrast without harsh `#FFFFFF` glare |
| Signal Green (rationed) | `#8DFF62` / `#5ECB4A` | Live dots, corner brackets, active rail ONLY |
| Attention Amber | `#F5B455` (on `#19130A`) | Explicit confirmation boundaries & waiting states |

### Preset C · Prussian Editorial Indigo (`prussian-indigo`)
**Best for:** Libraries, SDKs, compilers, databases, protocol specs, and infrastructure projects.

| Role | Light (`*-light.svg`) | Dark (`*-dark.svg`) | Usage |
| --- | --- | --- | --- |
| Canvas | `#F7F7F5` | `#0F1218` | Subtle ivory / deep midnight steel |
| Surface | `#FFFFFF` | `#161B24` | Focal architecture or API card |
| Border / Rule | `#DFDFE4` | `#262E3D` | `1–1.5px` crisp structural rules |
| Primary ink | `#131620` | `#F0F2F7` | Titles and primary node labels |
| Body / Muted ink | `#383E4C` / `#676F82` | `#C3CAD8` / `#8590A6` | Descriptions and mono annotations (`>= 4.69:1` Light, `>= 5.37:1` Dark) |
| Prussian Accent | `#2B4270` | `#8BA8DE` | Primary arrows, active stage, eyebrow kicker |
| Accent Tint | `#EDF1F8` | `#1C2638` | Soft highlight well for key stage |

### Preset D · Warm Terracotta Studio (`terracotta-studio`)
**Best for:** Creative software, AI assistants, research notebooks, and human-centered productivity apps.

| Role | Light (`*-light.svg`) | Dark (`*-dark.svg`) | Usage |
| --- | --- | --- | --- |
| Canvas | `#F7F4EE` | `#161311` | Warm linen / deep espresso |
| Surface | `#FFFDF9` | `#201B18` | Soft warm sheet |
| Border / Rule | `#E4DDD2` | `#332B26` | Quiet hairline boundaries |
| Primary ink | `#1F1B18` | `#F6F1EA` | Editorial display titles |
| Body / Muted ink | `#47403B` / `#655C55` | `#D1C7BE` / `#A89C92` | Readable prose and labels (`>= 5.95:1` Light, `>= 6.36:1` Dark) |
| Terracotta Accent | `#9C4A2D` | `#E28E6B` | Warm clay accent (headings on dark, restrained markers on light) |
| Accent Tint | `#F7EAE4` | `#2E201A` | Soft accent pill wash |

## 3. Typography Hierarchy & CJK Line Discipline

- **Three fixed roles per visual:**
  1. **Display title:** System Sans `700–750`, tight negative tracking (`-1.2` to `-1.8`), `48–64` SVG units.
  2. **Body / proof copy:** System Sans `400–500`, generous line spacing (`1.4–1.6`), `19–25` SVG units.
  3. **Readouts & metadata:** System Mono (`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`), `16–18` SVG units, letter-spacing `0.8–1.6` on uppercase overlines.
- **Chinese line breaks:** Break lines manually on semantic phrase boundaries; avoid leaving a single orphan Chinese character on the last line and never split compound words or number+unit pairs (`900px`, `5 秒`, `8 跳`).
