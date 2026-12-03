# Palette Presets & Color Semantics

Never start from generic Tailwind blue/gray boxes, and never blindly invert hex codes between Light and Dark modes. Pick a calibrated pair below (or extract real tokens from the project via `chrome-devtools-mcp` `get_css_styles`) and obey the asymmetric color semantics lock.

## 1. Asymmetric Light/Dark Color Semantics Lock

Colors carry different psychological weight on white paper versus dark carbon:

- **Red / warm vermilion on Light vs Dark:**
  - On **Dark** (`#111110`), luminous vermilion (`#E06B53`) reads as refined editorial emphasis.
  - On **Light** (`#F8F7F4` / `#FFFFFF`), red text on headings, eyebrows, or `OK / PASS` statuses triggers an immediate **"error / warning"** reflex. In Light mode, reserve red strictly for **deleted diff lines (`-`), breaking changes, or actual warnings**—use deep carbon ink (`#141413`) or calm graphite (`#57554E`) for structural headers and passing metrics.
- **Green:** reserve for live/online state, added diff lines (`+`), or passed checks—never tint every neutral card green.
- **Contrast floor (enforced by `devtools_qa_probe.js`):**
  - Body & metadata text (`< 18px` rendered at `900px` column width): **>= 4.5:1 WCAG AA** against its enclosing surface.
  - Large display headings (`>= 18px` rendered): **>= 3.0:1** (aim for `>= 7:1` on primary titles).

## 2. Four Curated Project-Native Palettes

### Preset A · Swiss Archival Paper & Carbon (`swiss-vermilion`)
**Best for:** Agent skills, editorial tools, documentation frameworks, standards, and writing/review utilities.

| Role | Light (`*-light.svg`) | Dark (`*-dark.svg`) | Usage |
| --- | --- | --- | --- |
| Canvas | `#F8F7F4` | `#111110` | Outer frame fill (warm paper / warm obsidian) |
| Outer border | `#E2DFD7` | `#282725` | `1.5px` architectural frame (`rx="22"`) |
| Hairline rule | `#E6E3DC` | `#262523` | `1px` single section divider |
| Focal surface | `#FFFFFF` | `#181816` | Elevated single focal proof sheet |
| Focal border | `#141413` | `#3D3B37` | Crisp sheet border (no nested borders inside) |
| Recessed pill | `#ECEAE3` | `#22211F` | Secondary script/tool label pill |
| Primary ink | `#141413` | `#F5F4F0` | Display title, solid anchor stamp, revised `+` copy |
| Body ink | `#33322F` | `#CCCAC4` | Bullet points and concise prose |
| Muted ink | `#6F6D67` | `#94918A` | Supporting notes and mono telemetry keys |
| Accent / Redline | `#57554E` (headers) / `#C24934` (delete `-` only) | `#E06B53` | Asymmetric restraint: graphite on light headers, luminous vermilion on dark |

### Preset B · Dark Instrument Console (`instrument-console`)
**Best for:** Multi-machine orchestrators, terminal/CLI daemons, observability dashboards, and dark-only developer tools.
*(Usually shipped as a single self-contained dark board with a crisp outer hairline `#1E261D` so it holds cleanly on both GitHub themes.)*

| Role | Hex | Usage |
| --- | --- | --- |
| Canvas / Surface / Inset | `#070A08` / `#0B0F0C` / `#0F1410` | Layered near-black instrument chassis |
| Hairlines & Grid | `#10150F` (grid) / `#1E261D` / `#2B362A` | Structure via lines, zero drop shadow |
| Ink (Strong / Body / Muted) | `#F1F7EE` / `#DBE4D7` / `#959F98` | Crisp contrast without pure `#FFFFFF` glare |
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
| Body / Muted ink | `#383E4C` / `#676F82` | `#C3CAD8` / `#8590A6` | Descriptions and mono annotations |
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
| Body / Muted ink | `#47403B` / `#7A7068` | `#D1C7BE` / `#9A8E84` | Readable prose and labels |
| Terracotta Accent | `#9C4A2D` | `#E28E6B` | Warm clay accent (headings on dark, restrained markers on light) |
| Accent Tint | `#F7EAE4` | `#2E201A` | Soft accent pill wash |

## 3. Typography Hierarchy & CJK Line Discipline

- **Three fixed roles per visual:**
  1. **Display title:** System Sans `700–750`, tight negative tracking (`-1.2` to `-1.8`), `48–64` SVG units.
  2. **Body / proof copy:** System Sans `400–500`, generous line spacing (`1.4–1.6`), `19–25` SVG units.
  3. **Readouts & metadata:** System Mono (`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`), `16–18` SVG units, letter-spacing `0.8–1.6` on uppercase overlines.
- **Chinese line breaks:** Break lines manually on semantic phrase boundaries; avoid leaving a single orphan Chinese character on the last line and never split compound words or number+unit pairs (`900px`, `5 秒`, `8 跳`).
