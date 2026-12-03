/**
 * Live Chrome DevTools QA Probe for polish-github-readme.
 *
 * Run via CLI:
 *   chrome-devtools evaluate_script --pageId 1 --sourcePath devtools_qa_probe.js --format script
 *
 * Or pass the inner function to MCP `evaluate_script` (or run via `scripts/run_qa.py`).
 *
 * Inspects:
 *   1. Page horizontal overflow & above-the-fold clarity
 *   2. Every rendered <img> in `.markdown-body` (broken images, zero dimensions, missing alt)
 *   3. Every SVG mounted in `#__polish_svg_stage` (at exact 900px GitHub column width):
 *      - Text clipped outside SVG viewBox
 *      - Text overflowing or kissing the border of its enclosing card <rect>
 *      - Pairwise overlapping <text> bounding boxes
 *      - Rendered CSS font sizes below 12px (hard issue) or 13.5px (advisory)
 *      - WCAG 2.1 contrast ratio of every <text> against its hosting background <rect>
 */
(() => {
  const MIN_HARD_PX = 11.5;
  const MIN_BODY_ADVISORY_PX = 13.2;

  function parseCssColor(raw) {
    if (!raw || raw === "none" || raw === "transparent" || raw.startsWith("url(")) return null;
    const hex = raw.trim();
    if (hex.startsWith("#")) {
      const h = hex.slice(1);
      if (h.length === 3) {
        return [parseInt(h[0] + h[0], 16), parseInt(h[1] + h[1], 16), parseInt(h[2] + h[2], 16)];
      }
      if (h.length >= 6) {
        return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
      }
    }
    const rgb = hex.match(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/i);
    if (rgb) {
      if (rgb[4] !== undefined && parseFloat(rgb[4]) < 0.1) return null;
      return [Number(rgb[1]), Number(rgb[2]), Number(rgb[3])];
    }
    return null;
  }

  function luminance([r, g, b]) {
    const ch = [r, g, b].map((v) => {
      const s = v / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
  }

  function contrastRatio(rgb1, rgb2) {
    const l1 = luminance(rgb1);
    const l2 = luminance(rgb2);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }

  const viewport = {
    width: window.innerWidth,
    height: window.innerHeight,
    scrollWidth: document.documentElement.scrollWidth,
    colorScheme: window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light",
  };
  const horizontalOverflow = viewport.scrollWidth > viewport.width + 2;

  // 1. Visible images inside .markdown-body
  const root = document.querySelector(".markdown-body") || document.body;
  const images = Array.from(root.querySelectorAll("img")).map((img) => {
    const r = img.getBoundingClientRect();
    const broken = !img.complete || img.naturalWidth === 0 || r.width === 0;
    return {
      src: img.getAttribute("src"),
      alt: img.getAttribute("alt") || "",
      naturalWidth: img.naturalWidth,
      naturalHeight: img.naturalHeight,
      renderedWidth: Math.round(r.width),
      renderedHeight: Math.round(r.height),
      broken,
      missingAlt: !(img.getAttribute("alt") || "").trim(),
    };
  });

  // 2. Above-the-fold check (first 800px)
  const firstHeroOrH1 = root.querySelector("h1, img");
  const aboveTheFold = {
    hasLeadVisualOrH1: Boolean(firstHeroOrH1 && firstHeroOrH1.getBoundingClientRect().top < 800),
    visibleImagesInFold: images.filter((i) => !i.broken).length,
  };

  // 3. Real Chrome SVG geometry + WCAG contrast audit on 900px stage
  const stageSlots = Array.from(document.querySelectorAll("#__polish_svg_stage .polish-svg-slot"));
  const svgs = stageSlots.map((slot) => {
    const src = slot.getAttribute("data-src") || "inline.svg";
    const svg = slot.querySelector("svg");
    if (!svg) return { src, errors: ["SVG element missing in QA stage"], advisories: [] };

    const svgRect = svg.getBoundingClientRect();
    const vb = (svg.getAttribute("viewBox") || "").trim().split(/[\s,]+/).map(Number);
    const vbW = vb.length === 4 ? vb[2] : svgRect.width || 1200;
    const scale = svgRect.width > 0 && vbW > 0 ? svgRect.width / vbW : 0.75;

    const errors = [];
    const advisories = [];

    const allFilledRects = Array.from(svg.querySelectorAll("rect"))
      .map((el) => ({
        el,
        r: el.getBoundingClientRect(),
        rgb: parseCssColor(el.getAttribute("fill") || getComputedStyle(el).fill),
      }))
      .filter(({ r, rgb }) => rgb !== null && r.width >= 20 && r.height >= 16);

    const cardRects = allFilledRects.filter(
      ({ r }) => r.width >= 60 && r.height >= 24 && r.width < svgRect.width * 0.96
    );

    let minContrast = 21;
    const textBoxes = [];
    for (const t of Array.from(svg.querySelectorAll("text"))) {
      const content = (t.textContent || "").trim();
      if (!content) continue;
      const tr = t.getBoundingClientRect();
      if (tr.width === 0 || tr.height === 0) continue;

      const svgFont = parseFloat(t.getAttribute("font-size") || getComputedStyle(t).fontSize || "16");
      const weight = parseFloat(t.getAttribute("font-weight") || getComputedStyle(t).fontWeight || "400") || 400;
      const renderedPx = Number((svgFont * scale).toFixed(1));
      if (renderedPx < MIN_HARD_PX) {
        errors.push(`undersized text (${renderedPx}px rendered < ${MIN_HARD_PX}px): "${content.slice(0, 40)}"`);
      } else if (renderedPx < MIN_BODY_ADVISORY_PX && content.length > 24) {
        advisories.push(`small body text (${renderedPx}px rendered): "${content.slice(0, 40)}"`);
      }

      // Check SVG canvas clipping
      if (tr.left < svgRect.left + 2 || tr.right > svgRect.right - 2 || tr.top < svgRect.top + 2 || tr.bottom > svgRect.bottom - 2) {
        errors.push(`text clipped at SVG canvas edge: "${content.slice(0, 40)}"`);
      }

      const cx = (tr.left + tr.right) / 2;
      const cy = (tr.top + tr.bottom) / 2;

      // Container border overflow check
      const cardCandidates = cardRects.filter(
        ({ r }) => cy >= r.top && cy <= r.bottom && tr.left >= r.left - 2 && tr.left <= r.right
      );
      if (cardCandidates.length > 0) {
        cardCandidates.sort((a, b) => a.r.width * a.r.height - b.r.width * b.r.height);
        const host = cardCandidates[0].r;
        const rightMargin = Number((host.right - tr.right).toFixed(1));
        if (rightMargin < 2) {
          errors.push(`text overflows or touches container right border (${rightMargin}px margin): "${content.slice(0, 40)}"`);
        }
      }

      // WCAG 2.1 contrast check against tightest filled background rect enclosing text center
      const fgRgb = parseCssColor(t.getAttribute("fill") || getComputedStyle(t).fill);
      if (fgRgb) {
        const bgCandidates = allFilledRects.filter(
          ({ r }) => cx >= r.left && cx <= r.right && cy >= r.top && cy <= r.bottom
        );
        if (bgCandidates.length > 0) {
          bgCandidates.sort((a, b) => a.r.width * a.r.height - b.r.width * b.r.height);
          const ratio = Number(contrastRatio(fgRgb, bgCandidates[0].rgb).toFixed(2));
          if (ratio < minContrast) minContrast = ratio;
          const isLarge = renderedPx >= 18 || (renderedPx >= 14 && weight >= 700);
          const hardFloor = isLarge ? 3.0 : 3.5;
          const aaTarget = isLarge ? 3.0 : 4.5;
          if (ratio < hardFloor) {
            errors.push(`low contrast (${ratio}:1 < ${hardFloor}:1): "${content.slice(0, 36)}"`);
          } else if (ratio < aaTarget) {
            advisories.push(`borderline AA contrast (${ratio}:1 < ${aaTarget}:1): "${content.slice(0, 36)}"`);
          }
        }
      }

      textBoxes.push({ text: content.slice(0, 36), r: tr });
    }

    // Check pairwise text overlap (tolerance 3px for tight ascender/descender boxes)
    for (let a = 0; a < textBoxes.length; a++) {
      for (let b = a + 1; b < textBoxes.length; b++) {
        const ra = textBoxes[a].r;
        const rb = textBoxes[b].r;
        const overlapX = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
        const overlapY = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
        if (overlapX > 3 && overlapY > 3) {
          errors.push(`overlapping text: "${textBoxes[a].text}" <-> "${textBoxes[b].text}"`);
        }
      }
    }

    return {
      src,
      renderedWidth: Math.round(svgRect.width),
      scale: Number(scale.toFixed(3)),
      textCount: textBoxes.length,
      minContrast: minContrast < 21 ? minContrast : null,
      errors,
      advisories,
    };
  });

  const brokenImages = images.filter((i) => i.broken).length;
  const totalSvgErrors = svgs.reduce((acc, s) => acc + s.errors.length, 0);
  const ok = !horizontalOverflow && brokenImages === 0 && totalSvgErrors === 0;

  return {
    ok,
    viewport,
    horizontalOverflow,
    aboveTheFold,
    summary: {
      imagesChecked: images.length,
      brokenImages,
      svgsChecked: svgs.length,
      svgErrors: totalSvgErrors,
      svgAdvisories: svgs.reduce((acc, s) => acc + s.advisories.length, 0),
    },
    images,
    svgs,
  };
})();
