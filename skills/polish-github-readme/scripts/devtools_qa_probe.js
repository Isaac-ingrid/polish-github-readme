/**
 * Live Chrome DevTools QA Probe for polish-github-readme.
 *
 * Run via `scripts/run_qa.py`, MCP `evaluate_script`, or your installed
 * `chrome-devtools` CLI (check `chrome-devtools evaluate_script --help`).
 *
 * Honest measurement contract:
 *   - Page-level checks run at the ACTUAL browser viewport (`window.innerWidth x window.innerHeight`)
 *     and report `img.currentSrc` so callers can confirm which `<picture>` variant rendered.
 *   - SVG geometry & WCAG 2.1 contrast checks run on `#__polish_svg_stage` (a fixed 900px sample
 *     stage). If the stage is absent (e.g., on live github.com), `svgAuditStatus` is explicitly
 *     `"unmeasured_no_stage"` rather than silently passing.
 *   - WCAG 2.1 AA thresholds use exact CSS pixels (not pt):
 *       large text: >= 24px regular OR (>= 18.67px AND font-weight >= 700) -> 3.0:1
 *       regular text -> 4.5:1 (evaluated on unrounded contrast ratios).
 *   - Gradients, semi-transparent fills/ancestors (effective opacity < 0.99), multi-<tspan>
 *     nodes, or unknown backgrounds are counted in `unmeasuredContrast` rather than assumed safe.
 */
(() => {
  const MIN_HARD_PX = 11.5;
  const MIN_BODY_ADVISORY_PX = 13.2;

  function parseSolidRgb(raw) {
    if (!raw) return { kind: "none" };
    const s = raw.trim().toLowerCase();
    if (s === "none" || s === "transparent") return { kind: "none" };
    if (s.startsWith("url(")) return { kind: "gradient_or_pattern" };
    if (s.startsWith("#")) {
      const h = s.slice(1);
      if (h.length === 3) {
        return {
          kind: "solid",
          rgb: [parseInt(h[0] + h[0], 16), parseInt(h[1] + h[1], 16), parseInt(h[2] + h[2], 16)],
          alpha: 1,
        };
      }
      if (h.length === 6) {
        return {
          kind: "solid",
          rgb: [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)],
          alpha: 1,
        };
      }
      if (h.length === 8) {
        return {
          kind: "solid",
          rgb: [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)],
          alpha: parseInt(h.slice(6, 8), 16) / 255,
        };
      }
    }
    const rgb = s.match(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/i);
    if (rgb) {
      const alpha = rgb[4] !== undefined ? parseFloat(rgb[4]) : 1;
      if (alpha < 0.01) return { kind: "none" };
      return {
        kind: "solid",
        rgb: [Number(rgb[1]), Number(rgb[2]), Number(rgb[3])],
        alpha,
      };
    }
    return { kind: "unknown" };
  }

  function effectiveOpacity(el, stopAt) {
    let op = 1;
    let cur = el;
    while (cur && cur !== stopAt && cur.nodeType === 1) {
      const cs = getComputedStyle(cur);
      const val = parseFloat(cs.opacity);
      if (!Number.isNaN(val)) op *= val;
      cur = cur.parentElement;
    }
    const fillOp = parseFloat(getComputedStyle(el).fillOpacity);
    if (!Number.isNaN(fillOp)) op *= fillOp;
    return op;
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
    const cs = getComputedStyle(img);
    const hidden = cs.display === "none" || cs.visibility === "hidden";
    const broken = !hidden && (!img.complete || img.naturalWidth === 0 || r.width === 0);
    const inFold = !hidden && !broken && r.bottom > 0 && r.top < viewport.height;
    return {
      src: img.getAttribute("src") || "",
      currentSrc: img.currentSrc || img.getAttribute("src") || "",
      alt: img.getAttribute("alt") || "",
      naturalWidth: img.naturalWidth,
      naturalHeight: img.naturalHeight,
      renderedWidth: Math.round(r.width),
      renderedHeight: Math.round(r.height),
      hidden,
      broken,
      inFold,
      missingAlt: !(img.getAttribute("alt") || "").trim(),
    };
  });

  // 2. Above-the-fold intersection check
  const firstHeroOrH1 = root.querySelector("h1, img");
  const firstRect = firstHeroOrH1 ? firstHeroOrH1.getBoundingClientRect() : null;
  const aboveTheFold = {
    hasLeadVisualOrH1: Boolean(firstRect && firstRect.bottom > 0 && firstRect.top < viewport.height),
    visibleImagesInFold: images.filter((i) => i.inFold).length,
  };

  // 3. SVG geometry + WCAG 2.1 AA contrast audit on the 900px QA stage
  const stageEl = document.getElementById("__polish_svg_stage");
  const stageSlots = stageEl ? Array.from(stageEl.querySelectorAll(".polish-svg-slot")) : [];
  const stagePresent = Boolean(stageEl && stageSlots.length > 0);

  const svgs = stageSlots.map((slot) => {
    const src = slot.getAttribute("data-src") || "inline.svg";
    const svg = slot.querySelector("svg");
    if (!svg) {
      return {
        src,
        stageWidthPx: 900,
        errors: ["SVG element missing in 900px QA stage"],
        advisories: [],
        measuredContrastCount: 0,
        unmeasuredContrast: [],
      };
    }

    const svgRect = svg.getBoundingClientRect();
    const vb = (svg.getAttribute("viewBox") || "").trim().split(/[\s,]+/).map(Number);
    const vbW = vb.length === 4 ? vb[2] : svgRect.width || 1200;
    const scale = svgRect.width > 0 && vbW > 0 ? svgRect.width / vbW : 0.75;

    const errors = [];
    const advisories = [];
    const unmeasuredContrast = [];

    // Keep DOM order so reverse scan reflects actual top-most painted background rect
    const paintRects = Array.from(svg.querySelectorAll("rect")).map((el, idx) => {
      const cs = getComputedStyle(el);
      const parsed = parseSolidRgb(cs.fill || el.getAttribute("fill"));
      const op = effectiveOpacity(el, svg);
      return {
        idx,
        el,
        r: el.getBoundingClientRect(),
        parsed,
        effectiveAlpha: parsed.kind === "solid" ? parsed.alpha * op : 0,
      };
    });

    const cardRects = paintRects.filter(
      ({ r }) => r.width >= 60 && r.height >= 24 && r.width < svgRect.width * 0.96
    );

    let minContrast = null;
    let measuredContrastCount = 0;
    const textBoxes = [];

    for (const t of Array.from(svg.querySelectorAll("text"))) {
      const content = (t.textContent || "").trim();
      if (!content) continue;
      const tr = t.getBoundingClientRect();
      if (tr.width === 0 || tr.height === 0) continue;

      const cs = getComputedStyle(t);
      const cssFontPx = parseFloat(cs.fontSize);
      const attrFont = parseFloat(t.getAttribute("font-size") || "16");
      const renderedPx = !Number.isNaN(cssFontPx) && cssFontPx > 0 ? cssFontPx * scale : attrFont * scale;
      const weight = parseFloat(cs.fontWeight) || parseFloat(t.getAttribute("font-weight") || "400") || 400;

      if (renderedPx < MIN_HARD_PX) {
        errors.push(`undersized text (${renderedPx.toFixed(1)}px rendered < ${MIN_HARD_PX}px): "${content.slice(0, 40)}"`);
      } else if (renderedPx < MIN_BODY_ADVISORY_PX && content.length > 24) {
        advisories.push(`small body text (${renderedPx.toFixed(1)}px rendered): "${content.slice(0, 40)}"`);
      }

      // Check SVG canvas clipping (all 4 edges)
      if (
        tr.left < svgRect.left + 2 ||
        tr.right > svgRect.right - 2 ||
        tr.top < svgRect.top + 2 ||
        tr.bottom > svgRect.bottom - 2
      ) {
        errors.push(`text clipped at SVG canvas edge: "${content.slice(0, 40)}"`);
      }

      const cx = (tr.left + tr.right) / 2;
      const cy = (tr.top + tr.bottom) / 2;

      // Four-side container overflow check using text center (handles start/middle/end anchors)
      const cardCandidates = cardRects.filter(
        ({ r }) => cx >= r.left && cx <= r.right && cy >= r.top && cy <= r.bottom
      );
      if (cardCandidates.length > 0) {
        cardCandidates.sort((a, b) => a.r.width * a.r.height - b.r.width * b.r.height);
        const host = cardCandidates[0].r;
        const margins = {
          left: tr.left - host.left,
          right: host.right - tr.right,
          top: tr.top - host.top,
          bottom: host.bottom - tr.bottom,
        };
        for (const [side, margin] of Object.entries(margins)) {
          if (margin < 1.5) {
            errors.push(
              `text overflows or touches container ${side} edge (${margin.toFixed(1)}px margin): "${content.slice(0, 40)}"`
            );
          }
        }
      }

      // WCAG 2.1 AA contrast check (exact CSS px thresholds, unrounded ratio, honest unmeasured tracking)
      const hasMultiTspan = t.querySelectorAll("tspan").length > 0;
      const fgParsed = parseSolidRgb(cs.fill || t.getAttribute("fill"));
      const fgOp = effectiveOpacity(t, svg);
      if (hasMultiTspan) {
        unmeasuredContrast.push({ text: content.slice(0, 36), reason: "contains_tspan" });
      } else if (fgParsed.kind !== "solid") {
        unmeasuredContrast.push({ text: content.slice(0, 36), reason: `fg_${fgParsed.kind}` });
      } else if (fgParsed.alpha * fgOp < 0.99) {
        unmeasuredContrast.push({ text: content.slice(0, 36), reason: "fg_semi_transparent" });
      } else {
        // Find topmost painted rect that precedes `t` in SVG DOM order and covers text center
        let topBg = null;
        for (let k = paintRects.length - 1; k >= 0; k--) {
          const cand = paintRects[k];
          if (cand.parsed.kind === "none") continue;
          if (!(cand.el.compareDocumentPosition(t) & Node.DOCUMENT_POSITION_FOLLOWING)) continue;
          if (cx >= cand.r.left && cx <= cand.r.right && cy >= cand.r.top && cy <= cand.r.bottom) {
            topBg = cand;
            break;
          }
        }
        if (!topBg) {
          unmeasuredContrast.push({ text: content.slice(0, 36), reason: "no_background_rect" });
        } else if (topBg.parsed.kind !== "solid") {
          unmeasuredContrast.push({ text: content.slice(0, 36), reason: `bg_${topBg.parsed.kind}` });
        } else if (topBg.effectiveAlpha < 0.99) {
          unmeasuredContrast.push({ text: content.slice(0, 36), reason: "bg_semi_transparent" });
        } else {
          const ratio = contrastRatio(fgParsed.rgb, topBg.parsed.rgb);
          measuredContrastCount += 1;
          if (minContrast === null || ratio < minContrast) minContrast = Number(ratio.toFixed(2));
          // Exact WCAG 2.1 CSS pixel thresholds: 18pt = 24px regular, 14pt bold = 18.67px bold
          const isLarge = renderedPx >= 24 || (renderedPx >= 18.67 && weight >= 700);
          const aaTarget = isLarge ? 3.0 : 4.5;
          if (ratio < aaTarget) {
            errors.push(
              `WCAG AA contrast fail (${ratio.toFixed(2)}:1 < ${aaTarget}:1, ${renderedPx.toFixed(1)}px): "${content.slice(0, 36)}"`
            );
          }
        }
      }

      textBoxes.push({ text: content.slice(0, 36), r: tr });
    }

    // Check pairwise text overlap (tolerance 3px for ascender/descender boxes)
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
      stageWidthPx: Math.round(svgRect.width),
      scale: Number(scale.toFixed(3)),
      textCount: textBoxes.length,
      measuredContrastCount,
      unmeasuredContrastCount: unmeasuredContrast.length,
      unmeasuredContrast,
      minContrast,
      errors,
      advisories,
    };
  });

  const brokenImages = images.filter((i) => i.broken).length;
  const totalSvgErrors = svgs.reduce((acc, s) => acc + s.errors.length, 0);
  const totalUnmeasuredContrast = svgs.reduce((acc, s) => acc + (s.unmeasuredContrastCount || 0), 0);
  const hasSvgImagesInDoc = images.some((i) => /\.svg(?:$|[?#])/i.test(i.currentSrc || i.src));
  const svgAuditStatus = !stageEl
    ? "unmeasured_no_stage"
    : stageSlots.length === 0
      ? hasSvgImagesInDoc
        ? "unmeasured_no_stage"
        : "not_applicable"
      : totalSvgErrors > 0
        ? "fail"
        : totalUnmeasuredContrast > 0
          ? "partial"
          : "pass";

  const ok = !horizontalOverflow && brokenImages === 0 && totalSvgErrors === 0;

  return {
    ok,
    viewport,
    horizontalOverflow,
    aboveTheFold,
    svgAuditStatus,
    summary: {
      imagesChecked: images.length,
      brokenImages,
      stagePresent,
      svgsCheckedOn900pxStage: svgs.length,
      svgErrors: totalSvgErrors,
      svgAdvisories: svgs.reduce((acc, s) => acc + s.advisories.length, 0),
      unmeasuredContrastCount: totalUnmeasuredContrast,
    },
    images,
    svgs,
  };
})();
