#!/usr/bin/env node
/**
 * unprompted-a11y — Zero-Dependency WCAG 2.2 Contrast Checker & Auto-Solver
 * Computes exact contrast ratios and solves for the nearest hue-preserving
 * hex color that meets WCAG AA (4.5:1) and AAA (7.0:1).
 * Repository: https://github.com/mocasus/unprompted
 */

import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

export function parseHex(hex) {
  const clean = String(hex).trim().replace(/^#/, "");
  if (/^[0-9a-fA-F]{3}$/.test(clean)) {
    return clean.split("").map((c) => parseInt(c + c, 16));
  }
  if (/^[0-9a-fA-F]{6}$/.test(clean)) {
    return [
      parseInt(clean.slice(0, 2), 16),
      parseInt(clean.slice(2, 4), 16),
      parseInt(clean.slice(4, 6), 16)
    ];
  }
  throw new Error(`Invalid hex color: ${hex}`);
}

export function rgbToHex([r, g, b]) {
  const clamp = (n) => Math.max(0, Math.min(255, Math.round(n)));
  return (
    "#" +
    [clamp(r), clamp(g), clamp(b)]
      .map((n) => n.toString(16).padStart(2, "0"))
      .join("")
  );
}

export function rgbToHsl([r, g, b]) {
  const rn = r / 255;
  const gn = g / 255;
  const bn = b / 255;
  const max = Math.max(rn, gn, bn);
  const min = Math.min(rn, gn, bn);
  const l = (max + min) / 2;
  let h = 0;
  let s = 0;

  if (max !== min) {
    const d = max - min;
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    switch (max) {
      case rn:
        h = (gn - bn) / d + (gn < bn ? 6 : 0);
        break;
      case gn:
        h = (bn - rn) / d + 2;
        break;
      default:
        h = (rn - gn) / d + 4;
        break;
    }
    h /= 6;
  }
  return [h * 360, s * 100, l * 100];
}

export function hslToRgb([h, s, l]) {
  const hn = ((h % 360) + 360) % 360 / 360;
  const sn = Math.max(0, Math.min(100, s)) / 100;
  const ln = Math.max(0, Math.min(100, l)) / 100;

  if (sn === 0) {
    const v = Math.round(ln * 255);
    return [v, v, v];
  }

  const hue2rgb = (p, q, t) => {
    let tn = t;
    if (tn < 0) tn += 1;
    if (tn > 1) tn -= 1;
    if (tn < 1 / 6) return p + (q - p) * 6 * tn;
    if (tn < 1 / 2) return q;
    if (tn < 2 / 3) return p + (q - p) * (2 / 3 - tn) * 6;
    return p;
  };

  const q = ln < 0.5 ? ln * (1 + sn) : ln + sn - ln * sn;
  const p = 2 * ln - q;
  return [
    Math.round(hue2rgb(p, q, hn + 1 / 3) * 255),
    Math.round(hue2rgb(p, q, hn) * 255),
    Math.round(hue2rgb(p, q, hn - 1 / 3) * 255)
  ];
}

export function relativeLuminance([r, g, b]) {
  const channel = (v) => {
    const s = v / 255;
    return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
}

export function contrastRatio(hexA, hexB) {
  const l1 = relativeLuminance(parseHex(hexA));
  const l2 = relativeLuminance(parseHex(hexB));
  const lighter = Math.max(l1, l2);
  const darker = Math.min(l1, l2);
  return Number(((lighter + 0.05) / (darker + 0.05)).toFixed(2));
}

/**
 * Finds the nearest lightness adjustment to `fgHex` (preserving hue & saturation)
 * that achieves `targetRatio` against `bgHex`.
 */
export function suggestAccessibleHex(fgHex, bgHex, targetRatio = 4.5) {
  if (contrastRatio(fgHex, bgHex) >= targetRatio) {
    return fgHex.toLowerCase();
  }

  const bgLum = relativeLuminance(parseHex(bgHex));
  const [h, s, startL] = rgbToHsl(parseHex(fgHex));

  // Decide direction: darken on light backgrounds, lighten on dark backgrounds.
  const preferDarker = bgLum > 0.35;
  const directions = preferDarker ? ["darken", "lighten"] : ["lighten", "darken"];

  for (const dir of directions) {
    let low = dir === "darken" ? 0 : startL;
    let high = dir === "darken" ? startL : 100;
    let bestHex = null;

    for (let step = 0; step < 28; step++) {
      const mid = (low + high) / 2;
      const candidateHex = rgbToHex(hslToRgb([h, s, mid]));
      const ratio = contrastRatio(candidateHex, bgHex);

      if (ratio >= targetRatio) {
        bestHex = candidateHex;
        // Move closer to original startL while staying passing
        if (dir === "darken") low = mid;
        else high = mid;
      } else {
        if (dir === "darken") high = mid;
        else low = mid;
      }
    }

    if (bestHex && contrastRatio(bestHex, bgHex) >= targetRatio) {
      return bestHex.toLowerCase();
    }
  }

  return bgLum > 0.5 ? "#000000" : "#ffffff";
}

export function evaluatePair(fgHex, bgHex) {
  const ratio = contrastRatio(fgHex, bgHex);
  const aaNormal = ratio >= 4.5;
  const aaLarge = ratio >= 3.0;
  const aaaNormal = ratio >= 7.0;

  const result = {
    fg: fgHex,
    bg: bgHex,
    ratio,
    aaNormal,
    aaLarge,
    aaaNormal
  };

  if (!aaNormal) {
    result.suggestedAA = suggestAccessibleHex(fgHex, bgHex, 4.55);
    result.suggestedAARatio = contrastRatio(result.suggestedAA, bgHex);
  }
  if (!aaaNormal) {
    result.suggestedAAA = suggestAccessibleHex(fgHex, bgHex, 7.05);
    result.suggestedAAARatio = contrastRatio(result.suggestedAAA, bgHex);
  }

  return result;
}

export function auditCssTokens(cssContent) {
  const blocks = [];
  const rootMatch = cssContent.match(/:root\s*\{([\s\S]*?)\}/);
  if (rootMatch) blocks.push({ scope: ":root", body: rootMatch[1] });

  const darkMatch = cssContent.match(/\[data-theme=["']dark["']\]\s*\{([\s\S]*?)\}/);
  if (darkMatch) blocks.push({ scope: '[data-theme="dark"]', body: darkMatch[1] });

  const results = [];
  for (const block of blocks) {
    const vars = {};
    const regex = /(--[a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b/g;
    let m;
    while ((m = regex.exec(block.body)) !== null) {
      vars[m[1]] = m[2];
    }
    const bgs = ["--bg-canvas", "--bg-surface"].filter((k) => vars[k]);
    const fgs = ["--fg-primary", "--fg-secondary"].filter((k) => vars[k]);

    for (const bg of bgs) {
      for (const fg of fgs) {
        results.push({
          scope: block.scope,
          pair: `${fg} on ${bg}`,
          ...evaluatePair(vars[fg], vars[bg])
        });
      }
    }
    if (vars["--accent"] && vars["--accent-fg"]) {
      results.push({
        scope: block.scope,
        pair: "--accent-fg on --accent",
        ...evaluatePair(vars["--accent-fg"], vars["--accent"])
      });
    }
  }
  return results;
}

function main() {
  const args = process.argv.slice(2);
  const jsonMode = args.includes("--json");
  const fgIdx = args.indexOf("--fg");
  const bgIdx = args.indexOf("--bg");
  const cssIdx = args.indexOf("--css");

  if (fgIdx !== -1 && bgIdx !== -1) {
    const res = evaluatePair(args[fgIdx + 1], args[bgIdx + 1]);
    if (jsonMode) {
      console.log(JSON.stringify(res, null, 2));
    } else {
      console.log(
        `Contrast ${res.fg} on ${res.bg}: ${res.ratio}:1 | ` +
        `AA Normal: ${res.aaNormal ? "PASS" : "FAIL"} | ` +
        `AA Large: ${res.aaLarge ? "PASS" : "FAIL"} | ` +
        `AAA: ${res.aaaNormal ? "PASS" : "FAIL"}`
      );
      if (!res.aaNormal) {
        console.log(`  Suggested AA fix  : ${res.suggestedAA} (${res.suggestedAARatio}:1)`);
      }
      if (!res.aaaNormal) {
        console.log(`  Suggested AAA fix : ${res.suggestedAAA} (${res.suggestedAAARatio}:1)`);
      }
    }
    process.exit(res.aaNormal ? 0 : 1);
  }

  if (cssIdx !== -1) {
    const cssPath = path.resolve(args[cssIdx + 1]);
    const content = fs.readFileSync(cssPath, "utf8");
    const checks = auditCssTokens(content);
    const failed = checks.filter((c) => !c.aaNormal).length;
    if (jsonMode) {
      console.log(JSON.stringify({ file: cssPath, passed: failed === 0, checks }, null, 2));
    } else {
      for (const c of checks) {
        const status = c.aaNormal ? "PASS" : "FAIL";
        const fixHint = !c.aaNormal ? ` -> Try ${c.suggestedAA} (${c.suggestedAARatio}:1)` : "";
        console.log(`[${status}] ${c.scope} ${c.pair} (${c.fg} / ${c.bg}) -> ${c.ratio}:1${fixHint}`);
      }
    }
    process.exit(failed > 0 ? 1 : 0);
  }

  console.log(
    "Usage:\n" +
    "  node contrast-check.mjs --fg \"#78736b\" --bg \"#f7f5f0\" [--json]\n" +
    "  node contrast-check.mjs --css ./tokens.css [--json]"
  );
}

const invokedDirectly =
  process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url));

if (invokedDirectly) {
  main();
}
