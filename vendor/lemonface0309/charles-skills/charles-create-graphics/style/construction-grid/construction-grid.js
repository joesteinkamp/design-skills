/* Construction grid: the drawn grid, type stood on its lines, and the check the render prints. Copy it beside
   piece.html with construction-grid.css; load it after /kit/lib/print.js and /kit/lib/fit.js.

   The sheet's layout grid is square cells of --cell px from an origin (--ox, --oy), set on <print-canvas>. Vertical
   line i is at x = --ox + i x --cell, horizontal line j at y = --oy + j x --cell; lines before the origin are negative.

     <cg-grid v="0 1 2 3 4" h="0 1 2 3 4 5 6" stroke="5" joint="fillet" jr="14"></cg-grid>

   v, h     the lines drawn, by number ("0..28" is every line from 0 to 28). A bare number runs the sheet's whole height (or width) and off both edges;
            "2:1-6" is line 2 from line 1 to line 6 of the other direction; "2:1-" runs from line 1 off the far edge,
            "2:-4" from the near edge to line 4; "2:0.6-6" starts in mid-air, 0.4 of a cell before its first crossing.
   stroke   the weight in px. gutter="g" draws every line as two hairlines g px apart (a column's two edges).
   fine     a fine module grid (18 to 30 across) instead of big cells, drawn only when letters or bars are built from
            its modules with .blk blocks; usually with gutter="g" (each line a pair) and class="pale".
   joint    one kind of crossing for the whole sheet: none; fillet (the four corners filled with concave quarter circles
            of radius jr, a cast joint); square (a filled square jr wide); dot (a disc of radius jr); cross (a heavier
            + with arms of jr).
   diag     straight lines between crossings: "x0,y0,x1,y1; ..." in line numbers.
   bare     crossings to leave without a joint: "i,j ..." (vertical line i, horizontal line j), where text meets one.
   The ink is the element's colour: the sheet's ink, or class="pale" or class="acc".

   Giant type in a block: lines at ONE size, set tight, their ink starting on one x (fit.js measures each line):
     <div class="block" data-x="40" data-w="1000" data-size="140" data-gap="14" data-hang="1">
       <span class="lt">First line</span><span class="lt">Second line</span></div>
   data-gap is the space from a baseline to the next line's capitals; data-x, data-w and data-size are each line's
   unless the line has its own (data-align="right" on a line ranges its ink right in x..x+w).
   Standing type on a line (fit.js places it first, then this moves it down or up):
     data-row="j"    on a .block, a .fit or a .stack: its LAST baseline stands on horizontal line j
     data-hang="j"   its FIRST line's capitals hang from horizontal line j

   The check (lines after the kit's own in `print.mjs render`):
     check: grid ...    cells across and down, lines drawn, where every fitted line's baseline and cap top fall, every
                        picture's and block's edges, the pictures' darkest tone
     PROBLEM grid ...   a block off the half-cell; a picture or block with an edge between lines; a type block with no
                        baseline or cap top on a drawn line; no line running off the sheet; fewer than 4 or more than 10
                        cells across; a picture darker than a mid grey; giant or bold type tracked out (rule 7); small
                        text in more than two places, in a list one entry per cell, or crossed by a line (rule 9); a
                        solid block that carries nothing (rule 10); a square joint on text; a build cut by the trim or
                        two strokes touching only at a corner point */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const num = (el, k, d) => (el.hasAttribute(k) ? parseFloat(el.getAttribute(k)) : d);
  const metrics = (sheet) => {
    const cs = getComputedStyle(sheet);
    return { W: parseFloat(sheet.getAttribute('w')), H: parseFloat(sheet.getAttribute('h')), cell: parseFloat(cs.getPropertyValue('--cell')) || 216,
      ox: parseFloat(cs.getPropertyValue('--ox')) || 0, oy: parseFloat(cs.getPropertyValue('--oy')) || 0 };
  };
  const spans = (s) => (s || '').trim().split(/\s+/).filter(Boolean).flatMap((t) => {   // "0..28": every line 0 to 28
    const r = t.match(/^(-?\d+)\.\.(-?\d+)$/); if (!r) return [t];
    const out = []; for (let i = +r[1]; i <= +r[2]; i++) out.push(String(i)); return out;
  }).map((t) => {
    const k = t.indexOf(':'); if (k < 0) return { i: Number(t), a: null, b: null };
    const m = t.slice(k + 1).match(/^(-?[\d.]*)-(-?[\d.]*)$/);
    return { i: Number(t.slice(0, k)), a: m && m[1] !== '' ? Number(m[1]) : null, b: m && m[2] !== '' ? Number(m[2]) : null };
  });
  const LINES = { v: [], h: [] };            // every drawn line in sheet px, for the check
  const GRIDS = [];                          // each <cg-grid>'s stroke, gutter and kind, for the check
  const JOINTS = [];                         // each square joint's box, for the check (never on text)

  function drawGrids() {
    for (const el of document.querySelectorAll('cg-grid')) {
      if (el._done) continue; el._done = true;
      const sheet = el.closest('print-canvas'), { W, H, cell, ox, oy } = metrics(sheet);
      const sw = num(el, 'stroke', 3), g = num(el, 'gutter', 0), jr = num(el, 'jr', 0), joint = el.getAttribute('joint') || 'none';
      const X = (i) => ox + i * cell, Y = (j) => oy + j * cell, pad = sw + 2;
      const vs = spans(el.getAttribute('v')).map((s) => ({ i: s.i, x: X(s.i), y0: s.a == null ? -pad : Y(s.a), y1: s.b == null ? H + pad : Y(s.b) }));
      const hs = spans(el.getAttribute('h')).map((s) => ({ i: s.i, y: Y(s.i), x0: s.a == null ? -pad : X(s.a), x1: s.b == null ? W + pad : X(s.b) }));
      const bare = new Set((el.getAttribute('bare') || '').trim().split(/\s+/).filter(Boolean));
      const reach = g ? g / 2 + sw / 2 : sw / 2;
      GRIDS.push({ sw, g, fine: el.hasAttribute('fine'), cell, joint, jr });
      const fine = el.hasAttribute('fine');
      vs.forEach((v) => LINES.v.push({ at: v.x, from: v.y0, to: v.y1, half: reach, fine }));
      hs.forEach((h) => LINES.h.push({ at: h.y, from: h.x0, to: h.x1, half: reach, fine }));
      const seg = (x0, y0, x1, y1) => `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}"/>`;
      let body = '';
      for (const v of vs) body += g ? seg(v.x - g / 2, v.y0, v.x - g / 2, v.y1) + seg(v.x + g / 2, v.y0, v.x + g / 2, v.y1) : seg(v.x, v.y0, v.x, v.y1);
      for (const h of hs) body += g ? seg(h.x0, h.y - g / 2, h.x1, h.y - g / 2) + seg(h.x0, h.y + g / 2, h.x1, h.y + g / 2) : seg(h.x0, h.y, h.x1, h.y);
      for (const d of (el.getAttribute('diag') || '').split(';').map((s) => s.trim()).filter(Boolean)) {
        const [a, b, c, e] = d.split(',').map(Number); body += seg(X(a), Y(b), X(c), Y(e));
      }
      let joints = '';
      if (joint !== 'none' && jr > 0) {
        const hw = g ? 0 : sw / 2;
        for (const v of vs) for (const h of hs) {
          if (v.x < h.x0 - 0.5 || v.x > h.x1 + 0.5 || h.y < v.y0 - 0.5 || h.y > v.y1 + 0.5) continue;   // they don't meet
          if (bare.has(`${v.i},${h.i}`)) continue;
          const x = v.x, y = h.y, up = h.y > v.y0 + 0.5, down = h.y < v.y1 - 0.5, left = v.x > h.x0 + 0.5, right = v.x < h.x1 - 0.5;
          if (joint === 'square') { joints += `<rect x="${x - jr / 2}" y="${y - jr / 2}" width="${jr}" height="${jr}"/>`; JOINTS.push({ x0: x - jr / 2, y0: y - jr / 2, x1: x + jr / 2, y1: y + jr / 2, at: `${v.i},${h.i}` }); }
          else if (joint === 'dot') joints += `<circle cx="${x}" cy="${y}" r="${jr}"/>`;
          else if (joint === 'cross') joints += `<rect x="${x - jr}" y="${y - sw}" width="${2 * jr}" height="${2 * sw}"/><rect x="${x - sw}" y="${y - jr}" width="${2 * sw}" height="${2 * jr}"/>`;
          else if (joint === 'fillet') {
            for (const [sx, sy, ok] of [[1, 1, right && down], [-1, 1, left && down], [1, -1, right && up], [-1, -1, left && up]]) {
              if (!ok) continue;
              const ax = x + sx * hw, ay = y + sy * hw, sweep = sx * sy > 0 ? 0 : 1;
              joints += `<path d="M${ax} ${ay + sy * jr}L${ax} ${ay}L${ax + sx * jr} ${ay}A${jr} ${jr} 0 0 ${sweep} ${ax} ${ay + sy * jr}Z"/>`;
            }
          }
        }
      }
      const svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.style.cssText = 'position:absolute;left:0;top:0;overflow:visible;pointer-events:none';
      svg.innerHTML = `<g stroke="currentColor" stroke-width="${sw}" fill="none">${body}</g><g fill="currentColor">${joints}</g>`;
      el.appendChild(svg);
    }
  }

  // built letters and bars (.blk.build), in half-module units so half-module builds (the facts) work too: round a
  // box's corner only where it is an outer corner of the whole build, at 0.17 of its module (half on half modules),
  // so strokes that meet edge to edge join solid; and note every place two strokes touch only at a corner point
  const BUILD = { diag: [] };
  function roundBuilds() {
    const sheet = document.querySelector('print-canvas'); if (!sheet) return;
    const els = [...sheet.querySelectorAll('.blk.build')]; if (!els.length) return;
    const cell = metrics(sheet).cell, occ = new Set(), key = (x, y) => `${x},${y}`;
    const boxes = els.map((el) => { const s = getComputedStyle(el), v = ['--x', '--y', '--w', '--h'].map((k) => parseFloat(s.getPropertyValue(k)));
      return { el, x: Math.round(v[0] * 2), y: Math.round(v[1] * 2), w: Math.round(v[2] * 2), h: Math.round(v[3] * 2), m: Math.min(v[2], v[3]) }; });
    boxes.forEach((b) => { for (let i = 0; i < b.w; i++) for (let j = 0; j < b.h; j++) occ.add(key(b.x + i, b.y + j)); });
    const has = (x, y) => occ.has(key(x, y));
    boxes.forEach(({ el, x, y, w, h, m }) => {
      const r = `${(0.17 * cell * Math.min(1, m)).toFixed(2)}px`;
      const corner = (cx, cy, dx, dy) => (!has(cx + dx, cy) && !has(cx, cy + dy) && !has(cx + dx, cy + dy) ? r : '0px');
      el.style.borderTopLeftRadius = corner(x, y, -1, -1); el.style.borderTopRightRadius = corner(x + w - 1, y, 1, -1);
      el.style.borderBottomLeftRadius = corner(x, y + h - 1, -1, 1); el.style.borderBottomRightRadius = corner(x + w - 1, y + h - 1, 1, 1);
    });
    BUILD.diag = [];
    occ.forEach((k) => { const [x, y] = k.split(',').map(Number);
      for (const dy of [-1, 1]) if (has(x + 1, y + dy) && !has(x + 1, y) && !has(x, y + dy)) BUILD.diag.push(`${x / 2},${y / 2}`); });
  }

  const readFit = () => { try { return JSON.parse(document.documentElement.dataset.fit || '{}'); } catch (e) { return {}; } };
  const fitKey = (el, i) => el.id || `fit${i}`;
  const allFits = () => [...document.querySelectorAll('.fit')];

  // before fit.js runs: a .block's lines take its data-x, data-w and data-size, and become fitted lines. fit.js sets
  // each line's letter-spacing from data-track (default 0), which overrides the class's tracking, so a line with no
  // data-track takes its class's (.lt -0.035 em, .bd -0.03 em) here.
  function prepareBlocks() {
    const trackOf = (el) => { const cs = getComputedStyle(el), ls = parseFloat(cs.letterSpacing), fs = parseFloat(cs.fontSize);
      return Number.isFinite(ls) && fs ? (ls / fs).toFixed(4) : '0'; };
    document.querySelectorAll('.block').forEach((bl) => {
      [...bl.children].forEach((el) => {
        el.classList.add('fit');
        for (const k of ['x', 'w', 'size', 'track', 'cap']) if (el.dataset[k] == null && bl.dataset[k] != null) el.dataset[k] = bl.dataset[k];
        if (el.dataset.y == null) el.dataset.y = '0';
        if (el.dataset.track == null) el.dataset.track = trackOf(el);
      });
    });
    document.querySelectorAll('.fit').forEach((el) => { if (!el.closest('.stack, .block') && el.dataset.track == null) el.dataset.track = trackOf(el); });
  }

  // after fit.js: stand a fitted line or stack on a row line (data-row) or hang it from one (data-hang)
  function standOnLines() {
    const fit = readFit();
    const move = (els, d) => els.forEach((e) => { e.style.top = `${(parseFloat(e.style.top || 0) + d).toFixed(2)}px`; });
    const target = (el, rows) => {
      const { oy, cell } = metrics(el.closest('print-canvas'));
      if (el.dataset.row != null) return oy + parseFloat(el.dataset.row) * cell - rows[rows.length - 1].base;
      if (el.dataset.hang != null) return oy + parseFloat(el.dataset.hang) * cell - (rows[0].base - rows[0].cap);
      return 0;
    };
    const fits = allFits(), rowOf = (el) => fit[fitKey(el, fits.indexOf(el))];
    fits.forEach((el) => {
      const r = rowOf(el); if (!r || el.closest('.block') || (el.dataset.row == null && el.dataset.hang == null)) return;
      const d = target(el, [r]); move([el], d); r.base = +(r.base + d).toFixed(1);
    });
    document.querySelectorAll('.block').forEach((bl) => {
      const lines = [...bl.children].filter((el) => rowOf(el)), rows = lines.map(rowOf), gap = parseFloat(bl.dataset.gap ?? 12);
      lines.forEach((el, k) => { if (!k) return; const d = rows[k - 1].base + gap + rows[k].cap - rows[k].base; move([el], d); rows[k].base = +(rows[k].base + d).toFixed(1); });
      if (!rows.length) return;
      const d = target(bl, rows); move(lines, d); rows.forEach((r) => { r.base = +(r.base + d).toFixed(1); });
    });
    document.querySelectorAll('.stack[id]').forEach((st) => {
      const rows = fit[st.id]; if (!rows || (st.dataset.row == null && st.dataset.hang == null)) return;
      const d = target(st, rows); move([...st.children], d); rows.forEach((r) => { r.base = +(r.base + d).toFixed(1); });
      st.closest('print-canvas').style.setProperty(`--${st.id}-end`, `${rows[rows.length - 1].base.toFixed(2)}px`);
    });
    document.documentElement.dataset.fit = JSON.stringify(fit);
  }

  function gridAudit() {
    const out = [], sheet = document.querySelector('print-canvas'); if (!sheet) return out;
    const { W, H, cell, ox, oy } = metrics(sheet), sb = sheet.getBoundingClientRect(), f1 = (v) => (+v.toFixed(1)).toString();
    const across = W / cell;
    out.push(`check: grid: cells of ${f1(cell)} px, ${f1(across)} across and ${f1(H / cell)} down; ${LINES.v.length} vertical and ${LINES.h.length} horizontal lines drawn`);
    if (!LINES.v.length && !LINES.h.length) { out.push('PROBLEM grid: no <cg-grid> lines: the look is its layout grid DRAWN on the sheet.'); return out; }
    if (sheet.querySelector('cg-grid[fine]')) {
      // a fine module grid: only when letters or bars are built from its modules (blocks of whole modules)
      const mods = sheet.querySelectorAll('.blk').length;
      if (across < 18 - 0.01 || across > 30 + 0.01) out.push(`PROBLEM grid: ${f1(across)} modules across: a fine grid is 18 to 30 modules across.`);
      if (mods < 12) out.push(`PROBLEM grid: a fine grid holding ${mods} blocks: draw a fine grid only when the letters or bars are built from its modules (.blk, whole modules); otherwise 4 to 10 big cells across.`);
    } else if (across < 4 - 0.01 || across > 10 + 0.01) out.push(`PROBLEM grid: ${f1(across)} cells across: the drawn grid is the layout's own, 4 to 10 big cells across, not graph paper (a fine grid takes the fine attribute and letters or bars built from its modules).`);
    // the line's weight follows the cell: 0.015 to 0.026 of it in the set (0.020 the middle); single lines on big cells only
    GRIDS.filter((G) => !G.fine && !G.g).forEach((G) => {
      const r = G.sw / G.cell;
      out.push(`check: grid: stroke ${f1(G.sw)} px on ${f1(G.cell)} px cells = ${r.toFixed(3)} of the cell${G.joint !== 'none' ? `; ${G.joint} joints ${f1(G.jr)} px = ${(G.jr / G.sw).toFixed(1)}x the line` : ''}`);
      if (r < 0.012 || r > 0.032) out.push(`PROBLEM grid: a stroke of ${f1(G.sw)} px is ${r.toFixed(3)} of its ${f1(G.cell)} px cell: make it ${f1(G.cell * 0.015)} to ${f1(G.cell * 0.026)} px (the set: 0.015 to 0.026 of the cell).`);
    });
    const off = (L, a, b) => L.from < a - 1 || L.to > b + 1;
    if (![...LINES.v.map((L) => off(L, 0, H)), ...LINES.h.map((L) => off(L, 0, W))].some(Boolean)) out.push('PROBLEM grid: every line stops inside the sheet, so the grid reads as a framed diagram. Let lines run off at least one edge.');
    const onLine = (set, at, from, to) => LINES[set].some((L) => !(to < L.from - 1 || from > L.to + 1) && Math.abs(L.at - at) <= L.half + 1.5);
    // blocks placed by cells
    sheet.querySelectorAll('.at').forEach((el) => {
      const s = getComputedStyle(el), keys = el.classList.contains('txt') ? ['--x', '--y', '--w'] : ['--x', '--y', '--w', '--h'];
      const v = keys.map((k) => parseFloat(s.getPropertyValue(k))), name = `<${el.tagName.toLowerCase()} class="${el.className}">`;
      if (v.some((n) => Number.isNaN(n))) out.push(`PROBLEM grid: ${name} has no --x, --y, --w or --h`);
      else if (v.some((n) => Math.abs(n * 2 - Math.round(n * 2)) > 0.001)) out.push(`PROBLEM grid: ${name} at ${v.join(', ')}: whole and half cells only`);
    });
    // pictures and blocks: each edge inside the sheet lies on a drawn line (builds are placed in whole or half modules)
    sheet.querySelectorAll('.pic, .blk:not(.build)').forEach((el) => {
      const r = el.getBoundingClientRect(), x0 = r.left - sb.left, x1 = r.right - sb.left, y0 = r.top - sb.top, y1 = r.bottom - sb.top;
      if (r.width < 4 || r.height < 4) return;
      const miss = [];
      if (x0 > 1 && !onLine('v', x0, y0, y1)) miss.push(`left edge x ${f1(x0)}`);
      if (x1 < W - 1 && !onLine('v', x1, y0, y1)) miss.push(`right edge x ${f1(x1)}`);
      if (y0 > 1 && !onLine('h', y0, x0, x1)) miss.push(`top edge y ${f1(y0)}`);
      if (y1 < H - 1 && !onLine('h', y1, x0, x1)) miss.push(`bottom edge y ${f1(y1)}`);
      const name = `<div class="${el.className}">`;
      out.push(`check: grid: ${name} ${f1(x0)},${f1(y0)} to ${f1(x1)},${f1(y1)}: ${miss.length ? `${miss.length} edge${miss.length > 1 ? 's' : ''} between lines` : 'every edge inside the sheet on a drawn line'}`);
      if (miss.length) out.push(`PROBLEM grid: ${name} has its ${miss.join(', ')} between lines: draw a line there, or move the edge to one.`);
    });
    // small text: its ink (the box less its padding) 3 to 6 px clear of a vertical line on its left, and of a line
    // above its capitals (hung) or below its last baseline (stood); 10 px or more reads as a card's inset
    const gapTo = (set, at, from, to, dir) => {           // the clear space from the nearest line's edge on one side
      let best = null;
      for (const L of LINES[set]) {
        if (to < L.from - 1 || from > L.to + 1) continue;
        const g = dir > 0 ? at - (L.at + L.half) : (L.at - L.half) - at;
        if (g >= -L.half - 1.5 && (best == null || g < best)) best = g;
      }
      return best;
    };
    sheet.querySelectorAll('.txt').forEach((el) => {
      if (el.classList.contains('v')) {             // read upward: its capitals face left, its clear space on that side
        const r = el.getBoundingClientRect(), cs = getComputedStyle(el), t = el.innerText.replace(/\s+/g, ' ').trim().slice(0, 22);
        const x0 = r.left - sb.left + parseFloat(cs.paddingRight || 0), x1 = r.right - sb.left, y0 = r.top - sb.top, y1 = r.bottom - sb.top;
        const gl = gapTo('v', x0, y0, y1, 1), atTrim = W - x1 <= 0.012 * W + 1;
        out.push(`check: grid: upward text "${t}": capitals ${gl == null ? 'with no line on their left' : `${f1(gl)} px from the line on their left`}${atTrim ? ', at the right trim' : ''}`);
        if (!atTrim && !(gl != null && gl >= 1.5 && gl <= 9.5)) out.push(`PROBLEM grid: the upward text "${t}" is neither 3 to 6 px right of a vertical line nor at the right trim.`);
        return;
      }
      const r = el.getBoundingClientRect(), cs = getComputedStyle(el), t = el.innerText.replace(/\s+/g, " ").trim().slice(0, 22);
      const x0 = r.left - sb.left + parseFloat(cs.paddingLeft || 0), x1 = r.right - sb.left, y0 = r.top - sb.top, y1 = r.bottom - sb.top;
      const gl = gapTo('v', x0, y0, y1, 1), gt = gapTo('h', y0, x0, x1, 1), gb = gapTo('h', y1, x0, x1, -1);
      const near = (g) => g != null && g <= 9.5, say = (g) => (g == null ? 'no line' : `${f1(Math.max(0, g))} px`);
      out.push(`check: grid: text "${t}": ink ${say(gl)} from the line on its left, ${say(gt)} below the line above its capitals, ${say(gb)} above the line under its baseline`);
      if (!near(gl) || !(near(gt) || near(gb))) out.push(`PROBLEM grid: the text "${t}" ${!near(gl) ? 'does not start 3 to 6 px right of a vertical line' : ''}${!near(gl) && !(near(gt) || near(gb)) ? ' and ' : ''}${!(near(gt) || near(gb)) ? 'neither hangs 3 to 6 px under a line nor stands 3 to 6 px over one' : ''}: an inset of 10 px or more reads as a card (place it with .at.txt, --sw set to the stroke).`);
    });
    // the pictures' darkest tone
    sheet.querySelectorAll('print-photo').forEach((el) => {
      const c = window.Print && Print.parseColor ? Print.parseColor(el.getAttribute('ink') || getComputedStyle(el).color) : null; if (!c) return;
      const lin = (u) => { u /= 255; return u <= 0.04045 ? u / 12.92 : ((u + 0.055) / 1.055) ** 2.4; }, [r, g, b] = c.map(lin);
      const L = Math.cbrt(0.4122214708 * r + 0.5363329343 * g + 0.0514459929 * b) * 0.2104542553 + Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) * 0.793617785 + Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) * -0.0040720468;
      const mode = el.getAttribute('mode') || 'grain';
      out.push(`check: grid: picture ${el.getAttribute('src')} (${mode}): darkest tone L ${L.toFixed(2)}`);
      if (L < 0.4 && mode !== 'halftone') out.push(`PROBLEM grid: the picture ${el.getAttribute('src')} goes down to L ${L.toFixed(2)}: grey it back (its darkest tone a mid grey, L 0.4 or more) so black type and lines read over it.`);
    });
    // fitted type: which baselines and cap tops stand on a drawn line
    const fit = readFit(), blocks = [], fits = allFits(), rowOf = (el) => fit[fitKey(el, fits.indexOf(el))];
    fits.forEach((el) => { const r = rowOf(el); if (r && !el.closest('.stack, .block')) blocks.push({ els: [el], name: el.textContent.trim().slice(0, 24), rows: [r] }); });
    document.querySelectorAll('.block').forEach((bl) => { const els = [...bl.children].filter((el) => rowOf(el)); if (els.length) blocks.push({ els, name: bl.id || els[0].textContent.trim().slice(0, 24), rows: els.map(rowOf) }); });
    document.querySelectorAll('.stack[id]').forEach((st) => { const rows = fit[st.id]; if (rows) blocks.push({ els: [...st.children], name: st.id, rows }); });
    for (const { els, name, rows } of blocks) {
      const rs = els.map((e) => e.getBoundingClientRect()), x0 = Math.min(...rs.map((b) => b.left)) - sb.left, x1 = Math.max(...rs.map((b) => b.right)) - sb.left;
      const marks = rows.map((r) => ({ base: onLine('h', r.base, x0, x1), top: onLine('h', r.base - r.cap, x0, x1), r }));
      out.push(`check: grid: type "${name}" (${rows.length} line${rows.length > 1 ? 's' : ''}, capitals ${f1(rows[0].cap)} px = ${(rows[0].cap / cell).toFixed(2)} cell): ${marks.map((m, k) => `line ${k + 1} cap top y ${f1(m.r.base - m.r.cap)}${m.top ? ' ON a line' : ''}, baseline y ${f1(m.r.base)}${m.base ? ' ON a line' : ''}`).join('; ')}`);
      if (!marks.some((m) => m.base || m.top)) out.push(`PROBLEM grid: the type "${name}" has no baseline and no capitals' top on a drawn line. Stand it on one (data-row) or hang it from one (data-hang).`);
      // rule 3: a horizontal line runs through the letters (between 0.15 and 0.85 of a line's cap height)
      const cuts = [];
      rows.forEach((r, k) => LINES.h.forEach((L) => {
        if (x1 < L.from - 1 || x0 > L.to + 1) return;
        const d = (L.at - (r.base - r.cap)) / r.cap; if (d > 0.15 && d < 0.85) cuts.push(`line ${k + 1} ${d.toFixed(2)} down`);
      }));
      out.push(`check: grid: type "${name}": ${cuts.length ? `cut by a horizontal line at ${cuts.join(', ')}` : 'no horizontal line through its letters'}`);
      if (!cuts.length && rows.length > 1) out.push(`PROBLEM grid: no horizontal line runs through the letters of "${name}" (${rows.length} lines): set its lines solid at the type's own pitch, not the cell's, so a line cuts it (rule 3). Move the block by half a line, never the grid.`);
    }
    // rule 4: the parts reach every trim (0.01 to 0.05 of the width) and one runs to it or off it
    const parts = [];
    sheet.querySelectorAll('.pic, .blk, .txt').forEach((el) => {
      const r = el.getBoundingClientRect(), cs = getComputedStyle(el), pl = el.classList.contains('txt') ? parseFloat(cs.paddingLeft || 0) : 0;
      if (r.width < 2 || r.height < 2) return;
      parts.push([r.left - sb.left + pl, r.top - sb.top, r.right - sb.left, r.bottom - sb.top]);
    });
    fits.forEach((el) => {
      const r = rowOf(el), b = el.getBoundingClientRect(); if (!r) return;
      const x0 = el.dataset.x != null ? parseFloat(el.dataset.x) : b.left - sb.left, x1 = el.dataset.w != null && el.dataset.align !== 'right' ? Math.min(b.right - sb.left, x0 + parseFloat(el.dataset.w)) : b.right - sb.left;
      parts.push([x0, r.base - r.cap, x1, r.base]);
    });
    if (parts.length) {
      const side = { left: Math.min(...parts.map((p) => Math.max(0, p[0]))), right: Math.min(...parts.map((p) => Math.max(0, W - p[2]))),
        top: Math.min(...parts.map((p) => Math.max(0, p[1]))), bottom: Math.min(...parts.map((p) => Math.max(0, H - p[3]))) };
      out.push(`check: margins: the nearest part to each trim: ${Object.entries(side).map(([k, v]) => `${k} ${(v / W).toFixed(3)}`).join(', ')} of the width (the set: 0.01 to 0.05, and one at 0.01 or less)`);
      const far = Object.entries(side).filter(([, v]) => v / W > 0.06);
      if (far.length) out.push(`PROBLEM margins: nothing within 0.05 of the width of the ${far.map(([k]) => k).join(' and ')} trim (${far.map(([, v]) => (v / W).toFixed(3)).join(', ')}): a margin kept all round reads as a layout on a page. Run type, a block or the photo out toward that edge.`);
      if (!Object.values(side).some((v) => v / W <= 0.012)) out.push('PROBLEM margins: no part runs to the trim or off it: let type, a block or the photograph reach one edge (10 of 12).');
    }
    // rule 7: giant and bold type tracked tight, never out
    fits.forEach((el) => { const t = parseFloat(el.dataset.track || 0); if (t > 0.005) out.push(`PROBLEM type: "${el.textContent.trim().slice(0, 24)}" is tracked out (+${t} em): giant and bold type is tight, -0.02 to -0.035 em (rule 7; 11 of 12).`); });
    // rule 9: small text gathered in one or two places, never a list one entry per cell, never crossed by a line
    const box = (el) => { const r = el.getBoundingClientRect(); return { x0: r.left - sb.left, y0: r.top - sb.top, x1: r.right - sb.left, y1: r.bottom - sb.top }; };
    const inkBox = (el) => { const rg = document.createRange(); rg.selectNodeContents(el); const r = rg.getBoundingClientRect();
      return r.width ? { x0: r.left - sb.left, y0: r.top - sb.top, x1: r.right - sb.left, y1: r.bottom - sb.top } : box(el); };
    const T = [...sheet.querySelectorAll('.txt')].map((el) => {
      const cs = getComputedStyle(el), v = el.classList.contains('v');
      return { b: inkBox(el), v, up: el.classList.contains('up'), gx: parseFloat(cs.getPropertyValue('--x')), gy: parseFloat(cs.getPropertyValue('--y')), t: el.innerText.replace(/\s+/g, ' ').trim().slice(0, 22) };
    });
    const inside = (L, a0, a1, s0, s1) => !L.fine && L.at - L.half > a0 + 1 && L.at + L.half < a1 - 1 && !(s1 < L.from || s0 > L.to);
    T.forEach(({ b, t }) => {
      if (LINES.h.some((L) => inside(L, b.y0, b.y1, b.x0, b.x1)) || LINES.v.some((L) => inside(L, b.x0, b.x1, b.y0, b.y1)))
        out.push(`PROBLEM small text: a drawn line runs through "${t}": small text sits in a cell or along a line, never crossed (rule 9).`);
    });
    const P = T.map((_, i) => i), find = (i) => (P[i] === i ? i : (P[i] = find(P[i])));
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
      const a = T[i], c = T[j];
      const column = a.v === c.v && Math.abs(a.gx - c.gx) < 0.01;
      const band = !a.v && !c.v && a.up === c.up && Math.abs(a.gy - c.gy) < 0.01 && Math.max(a.b.x0, c.b.x0) - Math.min(a.b.x1, c.b.x1) < cell + 1;
      if (column || band) P[find(i)] = find(j);
    }
    const places = new Set(T.map((_, i) => find(i))).size;
    if (T.length) out.push(`check: small text: ${T.length} block${T.length > 1 ? 's' : ''} in ${places} place${places > 1 ? 's' : ''} (one column, one band or one strip each; the set: one or two)`);
    if (places > 2) out.push(`PROBLEM small text: ${T.length} blocks in ${places} places: gather the facts in one or two (one column down a vertical line, one band hung from one line, or one strip up a line or the right trim), never a block in each of several cells (rule 9).`);
    const cols = {}; T.filter((o) => !o.v).forEach((o) => { (cols[o.gx.toFixed(2)] = cols[o.gx.toFixed(2)] || []).push(o.gy); });
    Object.entries(cols).forEach(([gx, ys]) => {
      ys.sort((p, q) => p - q); let run = 1, best = 1;
      for (let k = 1; k < ys.length; k++) { const d = ys[k] - ys[k - 1]; run = d > 0.01 && d <= 1.01 ? run + 1 : 1; best = Math.max(best, run); }
      if (best >= 3) out.push(`PROBLEM small text: ${best} blocks down column ${gx} in successive rows, one entry per cell like a timetable: make them one block, or put the dates in the giant type (rule 9).`);
    });
    // rule 10: a solid block carries type or is a bar
    const typeBoxes = [...T.map((o) => o.b), ...fits.map((el) => { const r = rowOf(el), b = el.getBoundingClientRect(); return r ? { x0: b.left - sb.left, x1: b.right - sb.left, y0: r.base - r.cap, y1: r.base } : null; }).filter(Boolean)];
    const meets = (a, c) => !(a.x1 <= c.x0 || a.x0 >= c.x1 || a.y1 <= c.y0 || a.y0 >= c.y1);
    sheet.querySelectorAll('.blk:not(.build)').forEach((el) => {
      const b = box(el), w = b.x1 - b.x0, h = b.y1 - b.y0; if (w < 4 || h < 4) return;
      const bar = Math.max(w, h) >= 3 * Math.min(w, h), carries = el.textContent.trim() !== '' || typeBoxes.some((t) => meets(t, b));
      out.push(`check: block ${f1(b.x0)},${f1(b.y0)} (${f1(w)} x ${f1(h)} px): ${carries ? 'carries type' : bar ? 'a bar' : 'carries nothing'}`);
      if (!bar && !carries) out.push(`PROBLEM block: the solid block at ${f1(b.x0)},${f1(b.y0)} carries nothing: reverse a figure, word or mark out of it (class="rev"), make it a bar under a title or along a trim, or take it out (rule 10).`);
    });
    // square joints never print on text
    const onText = JOINTS.filter((j) => typeBoxes.some((t) => meets(t, j))).map((j) => j.at);
    if (onText.length) out.push(`PROBLEM grid: square joints print on text at crossings ${onText.join(' ')}: leave them bare (bare="${onText.join(' ')}") or move the text.`);
    // builds stand inside the sheet, their strokes joined along whole edges
    const cutB = [...sheet.querySelectorAll('.blk.build')].map(box).filter((b) => b.x0 < 0.5 || b.y0 < 0.5 || b.x1 > W - 0.5 || b.y1 > H - 0.5).length;
    if (cutB) out.push(`PROBLEM build: ${cutB} built module box${cutB > 1 ? 'es are' : ' is'} cut by the trim: the built words stand inside the sheet (3 of 3).`);
    if (BUILD.diag.length) out.push(`PROBLEM build: strokes touch only at a corner point (module ${BUILD.diag.slice(0, 6).join('; ')}): join them along a whole module edge, or part them.`);
    return out;
  }

  // print.js starts its build on DOMContentLoaded and waits for its parts first, so this runs before fit.js places
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', prepareBlocks); else prepareBlocks();
  if (window.Print) {
    Print.extend(drawGrids);
    Print.extend(roundBuilds);
    Print.extend(standOnLines);
    Print.extend((P) => { const base = P.audit; P.audit = () => { const lines = base ? base() : []; try { return [...lines, ...gridAudit()]; } catch (e) { return [...lines, `PROBLEM grid: the grid check itself failed (${e.message})`]; } }; });
  } else document.addEventListener('DOMContentLoaded', () => { drawGrids(); roundBuilds(); });
})();
