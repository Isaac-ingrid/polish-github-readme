# GitHub Showcase Formats (Beyond Static SVG Cards)

Static SVG cards are only one tool in a modern GitHub README. Choose the **highest-trust, lowest-maintenance format** for each job.

## 1. Format Selection Matrix

| What you need to show | Best format on GitHub | Why it beats alternatives |
| --- | --- | --- |
| **Web / desktop UI proof** | Real PNG/WebP via `chrome-devtools-mcp` (`take_screenshot --uid`) | Real pixels earn immediate trust; zero mockup drift |
| **Interactive UI motion** | **Native MP4 (`<video>`)** via GitHub `user-attachments` | 5–10× smaller than GIF, sharper frames, supports pause & scrubbing |
| **CLI / TUI interactive demo** | **[Charm `vhs`](https://github.com/charmbracelet/vhs)** (`.tape` → MP4/GIF/PNG) | Terminal demo as version-controlled code; reproducible in CI |
| **Styled CLI output / code snippet** | **[Charm `freeze`](https://github.com/charmbracelet/freeze)** (or plain Markdown code block) | Crisp real terminal ANSI colors without faking terminal chrome by hand |
| **Fast-changing architecture / sequence** | **Native GitHub Mermaid (` ```mermaid `)** | Zero image files to maintain; auto-adapts to GitHub Light/Dark |
| **Flagship hero / branded system map** | **Pure SVG `<picture>` pair** (`*-light.svg` + `*-dark.svg` via `theme_svg.py`) | Pixel-sharp typography, exact layout control, works across npm & mirrors |
| **Prerequisites, warnings & caveats** | **GitHub Alerts** (`> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`) | Native GFM semantics, clean icons, zero image maintenance |
| **Compact 2-column feature + visual grid** | **HTML `<table width="100%">`** (`<td width="50%" valign="top">`) | Compresses long vertical lists cleanly; safe under GitHub's HTML sanitizer |

## 2. Native GitHub Alerts (Callouts)

Use sparingly (1–3 per README max) so they keep visual weight:

```markdown
> [!NOTE]
> Useful context readers should notice even while skimming.

> [!TIP]
> Shortcut or fastest local evaluation path.

> [!IMPORTANT]
> Crucial prerequisite, permission boundary, or security requirement.

> [!WARNING]
> Breaking behavior, billing risk, or destructive operation caveat.
```

## 3. Native MP4 Video Embeds vs GIF

When capturing a 5–12 second workflow via `chrome-devtools screencast_start/stop` or `vhs`:

1. Prefer **H.264 MP4** (`-movflags +faststart`, `< 10 MB`).
2. Upload the `.mp4` to a GitHub Issue/PR draft comment to obtain a `https://github.com/user-attachments/assets/<uuid>` URL (never commit bloated multi-megabyte videos directly into git history unless necessary).
3. Embed as a clean auto-playing loop (or with `controls` for longer walkthroughs):

```html
<p align="center">
  <video src="https://github.com/user-attachments/assets/YOUR-UUID" width="100%" autoplay loop muted playsinline></video>
</p>
```

Keep a static PNG/SVG proof nearby (or use GIF only when the README is also published to npm/PyPI registries that strip `<video>`).

## 4. Terminal Demos as Code (`vhs` & `freeze`)

For CLI tools, keep a small `assets/readme/demo.tape` script in the repo so demos stay reproducible when flags change:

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

Use `Hide` / `Show` to strip noisy shell prompts, usernames, or private paths before recording.

## 5. Native Mermaid vs Pure SVG Decision Rule

- Choose **native ` ```mermaid `** when the diagram is a standard flowchart/sequence/state diagram that evolves frequently and does not need custom brand polish. Avoid hardcoding `style ... fill:#...` colors inside Mermaid that break on Dark or Light GitHub themes.
- Choose **pure SVG (`<picture>` Light/Dark pair via `theme_svg.py`)** when visual hierarchy, bilingual typography, custom proof specimens, or npm/external Markdown portability matter.

## 6. Two-Column Feature Showcase (GFM-Safe HTML Table)

GitHub strips Flexbox/Grid CSS, so use a clean `100%` HTML table when pairing concise copy with thumbnails or comparing 2 modes side by side:

```html
<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <strong>1. Copy &amp; Structure Pass</strong><br>
      Cuts AI clichés, reorders for 5-second comprehension, and syncs bilingual prose.
    </td>
    <td width="50%" valign="top">
      <strong>2. Live Chrome QA Probe</strong><br>
      Measures SVG text clipping, collisions, and WCAG contrast at 900px and 360px.
    </td>
  </tr>
</table>
```

Keep each cell brief (<= 35 English words / <= 60 Chinese characters) so narrow mobile screens remain legible.
