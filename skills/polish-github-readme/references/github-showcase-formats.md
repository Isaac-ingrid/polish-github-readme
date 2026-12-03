# GitHub Showcase Formats (Canonical Media Decision Guide)

Choose the **highest-trust, lowest-maintenance format** for each communication job. Static SVG cards are only one option—text-only and CLI-focused repositories often communicate faster with clean Markdown and real command output.

## 1. Canonical Media Decision Matrix

This table is the single source of truth for medium selection across `polish-github-readme`:

| Communication job | Default medium | Why it beats alternatives |
| --- | --- | --- |
| **CLI output, diffs, flags, configs** | **Plain Markdown code block** (or [Charm `freeze`](https://github.com/charmbracelet/freeze) if ANSI color matters) | Copy-pasteable, zero image drift, accessible everywhere |
| **Web / desktop UI proof** | **Real PNG/WebP screenshot** (captured via `chrome-devtools-mcp`) | Real pixels earn immediate trust; zero mockup drift |
| **Fast-changing architecture / sequence / state flow** | **Native GitHub Mermaid (` ```mermaid `)** | Zero binary/SVG files to maintain; adapts to GitHub Light/Dark automatically |
| **Flagship hero / branded system map / bilingual visual board** | **Pure SVG `<picture>` pair** (`*-light.svg` + `*-dark.svg` via `theme_svg.py`) | Exact typographic hierarchy, lightweight (`5–25 KB`), git-diffable |
| **Hero needing photorealistic art** | **Hybrid SVG → PNG/WebP** (only after user confirms) | SVG controls layout/copy; publish composed PNG/WebP and keep editable sources under `assets/readme/source/` |
| **Interactive UI or CLI motion** *(opt-in only)* | **Native MP4 (`<video>`)** via GitHub `user-attachments`, or **[Charm `vhs`](https://github.com/charmbracelet/vhs)** `.tape` → MP4/GIF | **All motion is opt-in.** MP4 is far smaller and sharper than GIF; keep a static PNG/SVG fallback |
| **Prerequisites, trust boundaries & caveats** | **GitHub Alerts** (`> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`) | Native GFM semantics, zero image maintenance |
| **Compact 2-column comparison** | **HTML `<table width="100%">`** (`<td width="50%" valign="top">`) | Compresses short pairs cleanly within GitHub's HTML sanitizer |

## 2. Native GitHub Alerts (Callouts)

Use sparingly (1–3 per README max) so callouts retain visual weight:

```markdown
> [!NOTE]
> Useful context readers should notice while skimming.

> [!TIP]
> Fastest local evaluation path or safe read-only check.

> [!IMPORTANT]
> Crucial prerequisite, permission boundary, or trust requirement.

> [!WARNING]
> Breaking behavior, billing risk, or destructive operation caveat.
```

## 3. Opt-In Motion: Native MP4 vs GIF

Static visuals are the default. Only add motion when the user explicitly opts in and animation explains an interaction that still frames cannot.

> [!IMPORTANT]
> Uploading a video to a GitHub Issue or PR draft comment to obtain a `https://github.com/user-attachments/assets/<uuid>` URL is an **external side effect**. Ask for explicit user approval before uploading any asset externally.

When motion is approved:

1. Prefer **H.264 MP4** (`-movflags +faststart`, keep under `10 MB`) captured via `chrome-devtools` screencast or `vhs`. Avoid committing multi-megabyte videos into git history.
2. Embed with `controls` (or muted loop when brief and non-distracting; browser autoplay policies vary by client):

```html
<p align="center">
  <video src="https://github.com/user-attachments/assets/YOUR-UUID" width="100%" controls muted playsinline></video>
</p>
```

3. Keep a static PNG/SVG proof or plain-text summary nearby. Note that package registries such as npm and PyPI strip `<video>` tags—use a compact GIF only when registry rendering requires motion and the user opts in.

## 4. Terminal Demos as Code (`vhs` & `freeze`)

For CLI tools that benefit from reproducible terminal visuals, keep a `.tape` script under `assets/readme/` so visuals can be regenerated when flags change:

```tape
Output assets/readme/demo.mp4
Set FontSize 20
Set Width 1200
Set Height 560
Set Padding 24

Hide
Type "export PS1='$ '"
Enter
Clear
Show

Type "my-cli audit ./README.md"
Sleep 400ms
Enter
Sleep 2.5s
Screenshot assets/readme/cli-proof.png
```

Use `Hide` / `Show` to strip noisy shell prompts, usernames, or private host paths before capturing.

## 5. Native Mermaid vs Pure SVG

- **Choose native ` ```mermaid `** for standard flowcharts, sequence diagrams, or state machines that change frequently. Avoid hardcoding `style ... fill:#...` hex colors inside Mermaid so GitHub Light and Dark themes both stay legible.
- **Choose pure SVG (`<picture>` pair via `theme_svg.py`)** when custom editorial hierarchy, bilingual layout control, or bespoke proof specimens matter. Note that `<picture>` theme switching works natively on GitHub; external mirrors or registries that ignore `<picture>` fall back to the inner `<img src="...">` (so set the fallback `<img>` to whichever variant looks cleanest on white/neutral surfaces).

## 6. Two-Column Feature Grid (GFM-Safe HTML Table)

GitHub strips Flexbox/Grid CSS, so use a clean `100%` HTML table when comparing two concise items side by side:

```html
<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <strong>1. Static &amp; Prose Audit</strong><br>
      Checks broken local links, SVG hygiene, CRLF drift, and AI-cliché advisories.
    </td>
    <td width="50%" valign="top">
      <strong>2. Trusted Local Browser QA</strong><br>
      Probes 900px SVG bounds, unrounded WCAG 2.1 AA contrast, and Light/Dark captures.
    </td>
  </tr>
</table>
```

Keep each cell brief (<= 35 English words / <= 60 Chinese characters) so narrow mobile viewports remain readable.
