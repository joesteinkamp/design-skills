/* What the renderer prints after a render: measurements of the piece against the numbers the references keep.
   A line starting "check:" is a measurement to read; "PROBLEM" is something to fix before looking any further. */
(function () {
  const P = window.Print;
  /* The art of a picture inside its clipping box, as a small map: 1 where there is ink. Works for a plate whose paper
     was lifted to white and for a cut-out with transparency; a picture that fills its box edge to edge with paint
     (a painting, a photograph) returns { full: true }. The map reaches 27% of the box's width beyond the box on every
     side, so we can tell how much of a clipped form is hidden. */
  P.artMap = function (im) {
    const hostEl = im.parentElement; if (!hostEl || getComputedStyle(hostEl).overflow === 'visible') return null;
    const tf = getComputedStyle(im).transform; if (tf && tf !== 'none' && !/^matrix\(([-\d.e]+), 0, 0, \1, /.test(tf)) return null;   // rotated or skewed: not measured
    const box = hostEl.getBoundingClientRect(), r = im.getBoundingClientRect();
    if (box.width < 60 || box.height < 60) return null;
    const S = Math.min(1, 520 / Math.max(box.width, box.height)), M = Math.round(box.width * 0.27 * S);
    const bw = Math.round(box.width * S), bh = Math.round(box.height * S), cw = bw + 2 * M, ch = bh + 2 * M;
    const c = document.createElement('canvas'); c.width = cw; c.height = ch;
    const cx = c.getContext('2d', { willReadFrequently: true });
    const ix0 = (r.left - box.left) * S + M, iy0 = (r.top - box.top) * S + M, iw = r.width * S, ih = r.height * S;
    let d;
    try { cx.drawImage(im, ix0, iy0, iw, ih); d = cx.getImageData(0, 0, cw, ch).data; } catch (e) { return null; }
    const inPic = (x, y) => x >= ix0 + 1 && x < ix0 + iw - 1 && y >= iy0 + 1 && y < iy0 + ih - 1;
    let n = 0, clear = 0, white = 0;
    for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { if (!inPic(x, y)) continue; const q = (y * cw + x) * 4; n++; if (d[q + 3] < 128) clear++; else if (Math.min(d[q], d[q + 1], d[q + 2]) >= 232) white++; }
    if (!n) return null;
    const cut = clear / n > 0.08;                                  // a cut-out: art is whatever is opaque
    if (!cut && white / n < 0.08) {
      // a full picture: does a strip of the scan's own margin (a plate mark, a cream border) show along one edge?
      const lum = (x, y) => { const q = (y * cw + x) * 4; return (d[q] * 0.3 + d[q + 1] * 0.59 + d[q + 2] * 0.11) / 255; };
      const strips = [];
      const bx0 = M, by0 = M, bx1 = M + bw - 1, by1 = M + bh - 1, k = Math.max(2, Math.round(3 * S));
      const side = (name, at) => { let edge = 0, inner = 0, ne = 0, ni = 0;
        for (let t = 0; t < (name === 'left' || name === 'right' ? bh : bw); t += 2) for (let u = 0; u < k + 10; u++) {
          const [x, y] = at(t, u); if (!inPic(x, y)) continue; const v = lum(x, y); if (u < k) { edge += v; ne++; } else if (u >= k + 2) { inner += v; ni++; } }
        if (ne && ni && edge / ne - inner / ni > 0.1 && edge / ne > 0.55) strips.push(name); };
      side('left', (t, u) => [bx0 + u, by0 + t]); side('right', (t, u) => [bx1 - u, by0 + t]);
      side('top', (t, u) => [bx0 + t, by0 + u]); side('bottom', (t, u) => [bx0 + t, by1 - u]);
      return { full: true, strips };
    }
    const raw = new Uint8Array(cw * ch);
    for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { if (!inPic(x, y)) continue; const i = y * cw + x, q = i * 4; if (d[q + 3] >= 128 && (cut || Math.min(d[q], d[q + 1], d[q + 2]) < 232)) raw[i] = 1; }
    const grow = (src, rad) => { let a = src; for (let k = 0; k < rad; k++) { const b = new Uint8Array(cw * ch); for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { const i = y * cw + x; if (a[i] || (x && a[i - 1]) || (x < cw - 1 && a[i + 1]) || (y && a[i - cw]) || (y < ch - 1 && a[i + cw])) b[i] = 1; } a = b; } return a; };
    const inBox = (x, y) => x >= M && x < M + bw && y >= M && y < M + bh;
    let cov = 0; for (let y = M; y < M + bh; y++) for (let x = M; x < M + bw; x++) cov += raw[y * cw + x];
    // a line picture (an engraving printed in one ink, lines for foil) is measured by its outline, not its ink: the
    // share of the frame within a few px of a line. Outlines undercount (the gaps between petals are empty), so line
    // work floats under 42%, a colour plate under 50%
    // the form's silhouette: bridge small gaps in the drawn outline (grow, then shrink back), then flood the paper in
    // from the canvas border; whatever the flood cannot reach is inside a form (a petal drawn as an outline is solid)
    const R = Math.max(2, Math.round(4 * S)), grown = grow(raw, R), notG = new Uint8Array(cw * ch);
    for (let i = 0; i < notG.length; i++) notG[i] = grown[i] ? 0 : 1;
    const back = grow(notG, R), closed = new Uint8Array(cw * ch);
    for (let i = 0; i < closed.length; i++) closed[i] = back[i] ? 0 : 1;
    const outside = new Uint8Array(cw * ch), fl = [];
    const seed = (x, y) => { const i = y * cw + x; if (!closed[i] && !outside[i]) { outside[i] = 1; fl.push(i); } };
    for (let x = 0; x < cw; x++) { seed(x, 0); seed(x, ch - 1); } for (let y = 0; y < ch; y++) { seed(0, y); seed(cw - 1, y); }
    while (fl.length) { const i = fl.pop(), x = i % cw, y = (i / cw) | 0;
      if (x > 0) seed(x - 1, y); if (x < cw - 1) seed(x + 1, y); if (y > 0) seed(x, y - 1); if (y < ch - 1) seed(x, y + 1); }
    const sil = new Uint8Array(cw * ch); for (let i = 0; i < sil.length; i++) sil[i] = outside[i] ? 0 : 1;
    let silCov = 0; for (let y = M; y < M + bh; y++) for (let x = M; x < M + bw; x++) silCov += sil[y * cw + x];
    const line = silCov > 0 && cov / silCov < 0.5;
    const floating = line ? silCov / (bw * bh) < 0.4 : cov / (bw * bh) < 0.5;
    // for line work the forms are the outlines: hatch lines are not joined to one another
    const ink = line ? sil : grow(raw, 1), far = grow(raw, Math.max(2, Math.round(8 * S)));

    // edges: where the frame cuts the art, and how much of each cut form is hidden beyond it
    const maxD = Math.round(bw * 0.25), minRun = Math.max(2, Math.round(3 * S)), edges = [];
    const sides = [
      { side: 'left', len: bh, at: (t) => [M, M + t], out: (t, k) => [M - 1 - k, M + t], ext: ix0 < M - 2 },
      { side: 'right', len: bh, at: (t) => [M + bw - 1, M + t], out: (t, k) => [M + bw + k, M + t], ext: ix0 + iw > M + bw + 2 },
      { side: 'top', len: bw, at: (t) => [M + t, M], out: (t, k) => [M + t, M - 1 - k], ext: iy0 < M - 2 },
      { side: 'bottom', len: bw, at: (t) => [M + t, M + bh - 1], out: (t, k) => [M + t, M + bh + k], ext: iy0 + ih > M + bh + 2 },
    ];
    for (const sd of sides) {
      // nicks: forms the frame clips with only a little of them hidden. own: forms the picture's own border had already cut
      const e = { side: sd.side, nicks: [], own: [], share: 0 }; edges.push(e);
      const on = new Uint8Array(sd.len); let tot = 0;
      for (let t = 0; t < sd.len; t++) { const [x, y] = sd.at(t); if (ink[y * cw + x]) { on[t] = 1; tot++; } }
      e.share = tot / sd.len;
      for (let t = 0; t < sd.len; t++) {
        if (!on[t]) continue; let t1 = t; while (t1 + 1 < sd.len && on[t1 + 1]) t1++;
        if (t1 - t + 1 >= minRun) {
          // flood from this run into the hidden part of the picture, to see how far the clipped form goes on
          const seen = new Uint8Array(cw * ch), stack = []; let depth = -1, far = false, ends = false;
          for (let u = t; u <= t1; u++) { const [x, y] = sd.out(u, 0), [ex, ey] = sd.at(u); if (x >= 0 && x < cw && y >= 0 && y < ch) { if (!inPic(x, y)) { if (raw[ey * cw + ex]) ends = true; } else if (ink[y * cw + x]) { seen[y * cw + x] = 1; stack.push(x, y); } } }
          while (stack.length && !far) {
            const y = stack.pop(), x = stack.pop();
            const k = sd.side === 'left' ? M - 1 - x : sd.side === 'right' ? x - (M + bw) : sd.side === 'top' ? M - 1 - y : y - (M + bh);
            if (k > depth) depth = k;
            if (k >= maxD) { far = true; break; }
            for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
              const X = x + dx, Y = y + dy; if (X < 0 || X >= cw || Y < 0 || Y >= ch || inBox(X, Y)) continue;
              if (!inPic(X, Y)) { if (raw[y * cw + x]) ends = true; continue; }       // only real ink at the picture's border counts
              const j = Y * cw + X; if (seen[j] || !ink[j]) continue; seen[j] = 1; stack.push(X, Y);
            }
          }
          const run = { at: (t + t1) / 2, len: t1 - t + 1, hidden: depth + 1 };
          // a decided cut hides a real share of the form. A tip (under 5% of the frame's width hidden) never is one; a
          // deeper cut is one only where the frame is busy: on a subject floating in paper it reads as art that did not fit
          if (far) { /* the form goes on well beyond the frame */ } else if (ends) e.own.push(run); else if (depth + 1 < bw * 0.05 || floating) e.nicks.push(run);
        }
        t = t1;
      }
    }
    // how close the art comes to an edge it does not touch (CSS-px-scale working px)
    const gapOf = (side) => { const vert = side === 'left' || side === 'right', len = vert ? bw : bh, across = vert ? bh : bw; for (let k = 0; k < len; k++) for (let u = 0; u < across; u++) { const x = vert ? (side === 'left' ? k : bw - 1 - k) : u, y = vert ? u : (side === 'top' ? k : bh - 1 - k); if (raw[(M + y) * cw + (M + x)]) return k; } return len; };
    for (const e of edges) e.gap = gapOf(e.side);
    // bare paper: the largest clear rectangle hanging from each corner of the frame, and the clear band along each side
    const clearAt = (x, y) => !far[(M + y) * cw + (M + x)];
    const corner = (fx, fy) => {
      let best = { w: 0, h: 0 }, hmin = bh;
      for (let w = 1; w <= bw; w++) {
        const x = fx ? bw - w : w - 1; let h = 0; while (h < hmin && clearAt(x, fy ? bh - 1 - h : h)) h++;
        hmin = Math.min(hmin, h); if (!hmin) break;
        if (w >= bw * 0.2 && hmin >= bh * 0.08 && w * hmin > best.w * best.h) best = { w, h: hmin };
      }
      return best;
    };
    const band = (vertical, flip) => { const len = vertical ? bw : bh, across = vertical ? bh : bw; let k = 0; for (; k < len; k++) { let ok = true; for (let u = 0; u < across && ok; u++) ok = vertical ? clearAt(flip ? bw - 1 - k : k, u) : clearAt(u, flip ? bh - 1 - k : k); if (!ok) break; } return k; };
    const corners = [['top left', 0, 0], ['top right', 1, 0], ['bottom left', 0, 1], ['bottom right', 1, 1]].map(([name, fx, fy]) => Object.assign({ name }, corner(fx, fy)));
    const bands = { top: band(false, false), bottom: band(false, true), left: band(true, false), right: band(true, true) };
    // how much of a client rect lies over art: [pixels over art, pixels inside the frame]
    const over = (rc) => {
      const x0 = Math.max(0, Math.floor((rc.left - box.left) * S)), x1 = Math.min(bw, Math.ceil((rc.right - box.left) * S)), y0 = Math.max(0, Math.floor((rc.top - box.top) * S)), y1 = Math.min(bh, Math.ceil((rc.bottom - box.top) * S));
      let o = 0, ar = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { ar++; o += raw[(M + y) * cw + (M + x)]; }
      return [o, ar];
    };
    return { S, bw, bh, cover: (line ? silCov : cov) / (bw * bh), line, floating, edges, corners, bands, over };
  };

  /* The piece's house: the choices a judge sees repeated when two pieces sit side by side (the faces, how the value
     is set, the issuer word, the frame, the imprint line, the edge, the paper and the ground). render writes it to
     out/house.json; `print.mjs house <dir>...` compares pieces made in one job. */
  P.house = function () {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return null;
    const fam = (el) => (el ? getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g, '').trim() : '');
    const vis = (el) => el && !el.closest('.print-hidden') && getComputedStyle(el).visibility !== 'hidden';
    const texts = [...canvas.querySelectorAll('h1, h2, h3, p, div, span, i, em, b, strong, sup')].filter((el) => vis(el) && [...el.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim()) && !el.closest('print-postmark, print-orn, print-barcode'));
    const big = texts.slice().sort((a, b) => parseFloat(getComputedStyle(b).fontSize) - parseFloat(getComputedStyle(a).fontSize));
    const value = canvas.querySelector('.value') || big.find((el) => /^\s*\d/.test(el.textContent)) || null;
    const title = canvas.querySelector('.title, h1') || big.find((el) => el !== value) || null;
    const small = big.length ? big[big.length - 1] : null;
    let vform = 'none';
    if (value) {
      const t = value.textContent.replace(/\s+/g, ' ').trim();
      vform = value.querySelector('sup') ? 'figures, raised mark' : /^\d+\s*[a-z¢$€£]+$/i.test(t) ? 'figures + mark' : /^\d+$/.test(t) ? 'bare figures' : /\d/.test(t) ? 'figures + word' : 'in words';
      if (value.closest('.tablet') || value.classList.contains('tablet')) vform += ', on a tablet';
    }
    const all = texts.map((el) => el.textContent.replace(/\s+/g, ' ').trim().toLowerCase());
    const inscription = all.find((t) => /^(postage|postes|post|porto|postage & revenue)$/.test(t)) || (all.some((t) => /\bpostage\b/.test(t)) ? 'postage (in a line)' : 'none');
    const frameEl = canvas.querySelector('.frame-double, .frame-band, .keyline');
    const frame = !frameEl || !vis(frameEl) ? 'none' : frameEl.classList.contains('frame-double') ? 'double rule' : frameEl.classList.contains('frame-band') ? 'band' : 'keyline';
    const stamp = canvas.querySelector('print-stamp');
    const edge = stamp ? `${stamp.dataset.kind || 'comb'}${stamp.dataset.offset ? ', off centre' : ''}` : 'none';
    return {
      titleFace: fam(title) + (title && title.querySelector('i, em') ? ', one word italic' : ''),
      smallFace: fam(small) + (small && /uppercase/.test(getComputedStyle(small).textTransform) ? ' caps' : ''),
      value: vform, inscription, frame,
      imprint: canvas.querySelectorAll('.imprint').length ? 'margin line' : 'none',
      edge, paper: stamp ? stamp.getAttribute('paper') || '' : '', ground: canvas.getAttribute('ground') || '',
    };
  };

  /* ---- Slips: what a critic finds first in set type, caught by measuring the page ----
     Each is a PROBLEM only where it is certainly a slip; the rest are check: lines to read. Type a look sets touching on
     purpose (letters, or lines set solid) carries data-touch on itself or an ancestor. Marks (a postmark, an ornament,
     a barcode) are not set type and are left out. */
  const MARKS = 'print-postmark, print-orn, print-barcode';
  const STRETCH = { 50: 'ultra-condensed', 62.5: 'extra-condensed', 75: 'condensed', 87.5: 'semi-condensed', 100: 'normal', 112.5: 'semi-expanded', 125: 'expanded', 150: 'extra-expanded' };
  const DRAW = 96;      // glyphs are compared drawn at this size, so a threshold means the same at every size
  const say = (s, n = 28) => { const t = s.replace(/\s+/g, ' ').trim(); return `"${t.length > n ? t.slice(0, n - 1) + '…' : t}"`; };
  const scratch = (() => { let c; return () => (c = c || document.createElement('canvas').getContext('2d', { willReadFrequently: true })); })();
  // Set a canvas pen to draw as the element's text is drawn. False when a canvas can't match it (a width between the
  // named steps, variable-font settings, stylistic sets), so that type is never judged by drawing.
  function pen(cx, cs, px) {
    cx.font = `${cs.fontStyle} ${cs.fontWeight} ${px}px ${cs.fontFamily}`;
    const st = parseFloat(cs.fontStretch), named = isNaN(st) ? 'normal' : STRETCH[st];
    try { cx.fontStretch = named || 'normal'; } catch (e) { /* an older canvas */ }
    try { cx.fontKerning = cs.fontKerning === 'none' ? 'none' : 'normal'; } catch (e) { /* idem */ }
    try { cx.fontVariantCaps = cs.fontVariantCaps || 'normal'; } catch (e) { /* idem */ }
    try { cx.letterSpacing = '0px'; cx.wordSpacing = '0px'; } catch (e) { /* idem */ }
    cx.textAlign = 'left'; cx.textBaseline = 'alphabetic';
    const feats = cs.fontFeatureSettings || 'normal', vars = cs.fontVariationSettings || 'normal';
    return !!named && vars === 'normal' && !/ss\d|cv\d|salt|swsh|hist|dlig|calt|aalt|smcp|c2sc|frac|ordn|sups|subs|palt|halt|chws|pwid|hwid|twid|qwid/.test(feats);
  }
  const fontKey = (cs) => `${cs.fontStyle}|${cs.fontWeight}|${cs.fontStretch}|${cs.fontVariantCaps}|${cs.fontFamily}`;
  const metric = new Map();
  function faceBox(cs) {      // the face's ascent and descent at 1 px, as Range rects are drawn from them
    const k = fontKey(cs);
    if (!metric.has(k)) { const cx = scratch(); pen(cx, cs, 100); const m = cx.measureText('Hxg'); metric.set(k, { fa: m.fontBoundingBoxAscent / 100, fd: m.fontBoundingBoxDescent / 100 }); }
    return metric.get(k);
  }
  // rotated or skewed type is not laid along a line: left out
  const turned = (el, stop) => {
    for (let e = el; e && e !== stop; e = e.parentElement) {
      const t = getComputedStyle(e).transform; if (!t || t === 'none') continue;
      const m = t.match(/^matrix\(([^)]+)\)$/); if (!m) return true;
      const [a, b, c, d] = m[1].split(',').map(parseFloat); if (Math.abs(b) > 1e-3 || Math.abs(c) > 1e-3 || a <= 0 || d <= 0) return true;
    }
    return false;
  };
  const blockOf = (el, stop) => { let e = el; while (e && e !== stop && /^inline/.test(getComputedStyle(e).display)) e = e.parentElement; return e || stop; };
  // every visible character of set type, in reading order, with where the page drew it
  function glyphs(canvas) {
    const out = [], rg = document.createRange();
    const walker = document.createTreeWalker(canvas, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
    let wordStart = true;
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const el = n.parentElement; if (!el || el.closest('.print-hidden, svg, script, style, ' + MARKS)) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || cs.direction === 'rtl') continue;
      if (/^vertical/.test(cs.writingMode) || turned(el, canvas)) continue;
      const fb = faceBox(cs), size = parseFloat(cs.fontSize), block = blockOf(el, canvas), tt = cs.textTransform;
      let i = 0;
      for (const ch of n.nodeValue) {
        const len = ch.length; rg.setStart(n, i); rg.setEnd(n, i + len); i += len;
        const space = /\s/.test(ch), r = rg.getClientRects()[0];
        if (!r || r.height <= 0) { wordStart = wordStart || space; continue; }      // collapsed white space
        let c = tt === 'uppercase' || (tt === 'capitalize' && wordStart) ? ch.toUpperCase() : tt === 'lowercase' ? ch.toLowerCase() : ch;
        if (c.length !== ch.length) c = ch;                                          // ß to SS: drawn as set
        const base = r.top + (fb.fa / (fb.fa + fb.fd || 1)) * r.height;
        out.push({ ch: c, space, el, cs, block, size, x: r.left, right: r.right, w: r.width, top: r.top, bottom: r.bottom, base, touch: !!el.closest('[data-touch]') });
        wordStart = space || /[\-–—/(]/.test(ch);
      }
    }
    return out;
  }
  // a block's glyphs in lines, top to bottom (a line is the glyphs that share a baseline)
  function linesOf(gs) {
    const lines = [];
    for (const g of gs) {
      if (g.space) continue;
      const ln = lines.find((l) => Math.abs(l.base - g.base) < 0.3 * Math.min(l.size, g.size));
      if (ln) { ln.gs.push(g); ln.size = Math.max(ln.size, g.size); } else lines.push({ base: g.base, size: g.size, gs: [g] });
    }
    return lines.sort((a, b) => a.base - b.base);
  }
  // shared ink of two sets of glyphs: each set drawn into its own channel at the given scale
  function shared(setA, setB, k) {
    const all = [...setA, ...setB];
    const x0 = Math.min(...all.map((g) => g.x - 0.6 * g.size)), x1 = Math.max(...all.map((g) => g.x + g.w + 0.6 * g.size));
    const y0 = Math.min(...all.map((g) => g.base - 1.3 * g.size)), y1 = Math.max(...all.map((g) => g.base + 0.6 * g.size));
    const cw = Math.ceil((x1 - x0) * k), ch = Math.ceil((y1 - y0) * k);
    if (cw < 2 || ch < 2 || cw * ch > 9e6) return null;
    const c = document.createElement('canvas'); c.width = cw; c.height = ch;
    const cx = c.getContext('2d', { willReadFrequently: true });
    // each glyph at the type's own size (a face with optical sizes draws it as the page did), magnified by k
    cx.setTransform(k, 0, 0, k, 0, 0);
    for (const [set, col] of [[setA, '#ff0000'], [setB, '#00ff00']]) for (const g of set) {
      if (!pen(cx, g.cs, g.size)) return null;
      cx.globalCompositeOperation = 'lighter'; cx.fillStyle = col; cx.fillText(g.ch, g.x - x0, g.base - y0);
    }
    cx.setTransform(1, 0, 0, 1, 0, 0);
    const d = cx.getImageData(0, 0, cw, ch).data; let a = 0, b = 0, both = 0;
    for (let q = 0; q < d.length; q += 4) { const ra = d[q] > 127, gb = d[q + 1] > 127; if (ra) a++; if (gb) b++; if (ra && gb) both++; }
    return { a, b, both };
  }

  const isControl = (c) => { const n = c.codePointAt(0); return n < 0x20 || (n >= 0x200b && n <= 0x200f) || (n >= 0x2028 && n <= 0x202f) || n === 0x2060 || n === 0xfeff; };
  /* Which edge of a block of type is a line it was set on. A box wider than its text: its text-align. A box that hugs
     its text: the edge the box hangs from, in a positioned box its left: or right: (read from the computed value, which
     keeps auto), in a flex or grid row the side of the row it sits flush with. A value pushed to a row's right end has
     a ragged left edge that is no alignment line, and an item between others has no edge of its own ('none'). */
  const autoAt = (e, side) => { try { const v = e.computedStyleMap().get(side); return !!v && v.toString() === 'auto'; } catch (x) { return false; } };
  const num = (v) => parseFloat(v) || 0;
  const inner = (e, ecs) => { const r = e.getBoundingClientRect(); return { l: r.left + num(ecs.borderLeftWidth) + num(ecs.paddingLeft), r: r.right - num(ecs.borderRightWidth) - num(ecs.paddingRight), w: r.width }; };
  function anchorOf(el, cs, tl, tr, lines, stop) {
    const ta = cs.textAlign, box = inner(el, cs);
    const byText = () => (ta === 'center' ? 'center' : /^(right|end)$/.test(ta) ? 'right' : ta === 'justify' && lines > 1 ? 'both' : 'left');
    if (tr - tl < box.r - box.l - 2) return byText();
    for (let e = el; e && e !== stop; e = e.parentElement) {
      const ecs = e === el ? cs : getComputedStyle(e);
      const t = ecs.transform.match(/^matrix\(([^)]+)\)$/), tx = t ? parseFloat(t[1].split(',')[4]) : 0, w = e.getBoundingClientRect().width;
      if (Math.abs(tx + w / 2) < 1 && w > 2) return 'center';                        // translate(-50%): hung from its centre
      if (Math.abs(tx + w) < 1 && w > 2) return 'right';
      if (ecs.position === 'absolute' || ecs.position === 'fixed') {
        const la = autoAt(e, 'left'), ra = autoAt(e, 'right');
        return la && !ra ? 'right' : 'left';
      }
      const p = e.parentElement; if (!p || p === stop) break;
      const pcs = getComputedStyle(p);
      if (/grid/.test(pcs.display)) {                                                    // a grid item: its justify-self
        const js = ecs.justifySelf === 'auto' ? pcs.justifyItems : ecs.justifySelf;
        return /end|right/.test(js) ? 'right' : /center/.test(js) ? 'center' : 'left';
      }
      if (/flex/.test(pcs.display)) {
        const er = e.getBoundingClientRect(), pb = inner(p, pcs), fl = Math.abs(er.left - pb.l) < 1, fr = Math.abs(er.right - pb.r) < 1;
        if (fl && fr) continue;                                                          // fills its row: where the row hangs
        // a row as wide as its items has no free space to push one: only the edge the row itself hangs from is set
        if (!/column/.test(pcs.flexDirection) && hugs(p)) return autoAt(p, 'left') && !autoAt(p, 'right') ? (fr ? 'right' : 'none') : fl ? 'left' : 'none';
        return fl ? 'left' : fr ? 'right' : Math.abs(er.left + er.right - pb.l - pb.r) < 2 ? 'center' : 'none';
      }
      if (er0(e, p, pcs)) continue;                                                      // a block that fills its parent
      break;
    }
    return byText();
  }
  // a box whose width comes from its content: an absolute box with auto width hung from one side, an inline box, a
  // float, a flex or grid item that neither grows nor stretches
  function hugs(e) {
    let w; try { w = e.computedStyleMap().get('width').toString(); } catch (x) { return false; }
    if (w !== 'auto') return false;
    const c = getComputedStyle(e);
    if (c.position === 'absolute' || c.position === 'fixed') return autoAt(e, 'left') || autoAt(e, 'right');
    if (/^inline/.test(c.display) || c.float !== 'none') return true;
    const q = e.parentElement; if (!q) return false;
    const qc = getComputedStyle(q);
    if (/flex/.test(qc.display)) return /column/.test(qc.flexDirection) ? !/stretch|normal/.test(c.alignSelf === 'auto' ? qc.alignItems : c.alignSelf) : !(parseFloat(c.flexGrow) > 0);
    if (/grid/.test(qc.display)) return !/stretch|normal/.test(c.justifySelf === 'auto' ? qc.justifyItems : c.justifySelf);
    return false;
  }
  // a block in normal flow as wide as its parent's content: the parent's own placement decides
  const er0 = (e, p, pcs) => { const r = e.getBoundingClientRect(), pb = inner(p, pcs); return Math.abs(r.left - pb.l) < 1 && Math.abs(r.right - pb.r) < 1; };
  /* A fitted line's ink, where fit.js put it: from data-x on the left, data-w wide (a stack's lines all span it); with
     data-size only the edge data-align names is placed (left by default). Null where fit.js placed nothing. */
  function fitInk(el) {
    const fe = el.closest('.fit, .stack[data-w] > *'); if (!fe) return null;
    const st = fe.matches('.fit') ? null : fe.parentElement, src = st || fe;
    const x = parseFloat(src.dataset.x), w = parseFloat(src.dataset.w) || 0; if (isNaN(x)) return null;
    const cbl = fe.getBoundingClientRect().left - num(fe.style.left);                   // the box fit.js measured from
    if (st || !fe.dataset.size) return { left: cbl + x, right: cbl + x + w, align: 'both' };
    const al = fe.dataset.align;
    return al === 'right' ? { right: cbl + x + w, align: 'right' } : al === 'center' ? { centre: cbl + x + w / 2, align: 'center' } : { left: cbl + x, align: 'left' };
  }

  P.slips = function (canvas) {
    const out = [], cb = canvas.getBoundingClientRect(), W = cb.width, at = W / 1080;
    const gs = glyphs(canvas);
    if (!gs.length) return out;
    const blocks = new Map();
    for (const g of gs) { if (!blocks.has(g.block)) blocks.set(g.block, []); blocks.get(g.block).push(g); }

    // 1. a word set twice in a row ("the the"), across line breaks within one block
    for (const [el] of blocks) {
      const raw = el.innerText || '', t = raw.replace(/\s+/g, ' ');
      // on one line in any case ("The the"); across a break only in the same case, since a list's next item may start
      // with the word the last one ended on ("students free / Free with ...")
      const m = raw.match(/(^|[^\p{L}\p{N}])(\p{L}+)[ \t\u00a0]+\2(?![\p{L}\p{N}])/iu) || raw.match(/(^|[^\p{L}\p{N}])(\p{L}+)\s+\2(?![\p{L}\p{N}])/u);
      if (m) out.push(`PROBLEM the word "${m[2]}" twice in a row in ${say(t.slice(Math.max(0, t.indexOf(m[2]) - 12)), 40)}`);
    }

    // 2. a character the piece's faces don't have is checked by the renderer against the font files (P.faces)

    // 3. letters that collide in a line because it is tracked tighter than the face allows
    const pairSeen = new Map(), clash = new Map();
    for (let i = 1; i < gs.length; i++) {
      const g1 = gs[i - 1], g2 = gs[i];
      if (g1.space || g2.space || g1.touch || g2.touch || g1.block !== g2.block || fontKey(g1.cs) !== fontKey(g2.cs) || Math.abs(g1.size - g2.size) > 0.5) continue;
      if (Math.abs(g1.base - g2.base) > 0.3 * g1.size || g2.x < g1.x) continue;                  // not side by side on one line
      if (/^f$/i.test(g1.ch) && /[fijlbhkt]/i.test(g2.ch)) continue;                                 // a ligature's parts
      const cx = scratch(); if (!pen(cx, g1.cs, g1.size)) continue;
      const adv = cx.measureText(g1.ch + g2.ch).width - cx.measureText(g2.ch).width;      // g1's advance, kerned, untracked
      const dx = g2.x - g1.x;
      if (dx >= adv - 0.02 * g1.size) continue;                  // tracked no tighter than the face: its own design
      const key = `${fontKey(g1.cs)}|${g1.size.toFixed(1)}|${dx.toFixed(1)}|${g1.ch}${g2.ch}`;
      let hit = pairSeen.get(key);
      if (hit === undefined) {
        const k = DRAW / g1.size;
        // both on g1's baseline: g2 where the page put it, and where the face alone would put it
        const A = [{ ...g1, x: 0 }], tight = [{ ...g2, x: dx, base: g1.base }], loose = [{ ...g2, x: adv, base: g1.base }];
        const s1 = shared(A, tight, k), s0 = shared(A, loose, k);
        hit = !!(s1 && s0 && s1.both - s0.both >= 4 && s1.both - s0.both >= 0.003 * Math.min(s1.a, s1.b));
        pairSeen.set(key, hit);
      }
      if (hit) { const el = g1.block; if (!clash.has(el)) clash.set(el, new Set()); clash.get(el).add(g1.ch + g2.ch); }
    }
    for (const [el, pairs] of clash) out.push(`PROBLEM letters collide in ${say(el.innerText || el.textContent)}: ${[...pairs].slice(0, 6).map((p) => `"${p}"`).join(', ')}, tracked tighter than the face allows. Loosen the tracking, or mark the type data-touch if the look's page sets its letters touching`);

    // 4. lines inside one block whose letters collide: a descender in the capitals of the line below
    for (const [el, bgs] of blocks) {
      if (bgs.some((g) => g.touch)) continue;
      const lines = linesOf(bgs);
      for (let i = 1; i < lines.length; i++) {
        const A = lines[i - 1], B = lines[i];
        const fbA = faceBox(A.gs[0].cs), fbB = faceBox(B.gs[0].cs);
        if (B.base - A.base > fbA.fd * A.size + fbB.fa * B.size + 2) continue;      // too far apart for ink to meet
        const x0 = Math.min(...A.gs.map((g) => g.x), ...B.gs.map((g) => g.x)), x1 = Math.max(...A.gs.map((g) => g.right), ...B.gs.map((g) => g.right));
        const k = Math.min(DRAW / Math.min(A.size, B.size), 2400 / Math.max(1, x1 - x0));
        const s = shared(A.gs.map((g) => ({ ...g })), B.gs.map((g) => ({ ...g })), k);
        if (s && s.both >= 4 && s.both >= 0.0005 * Math.min(s.a, s.b)) {
          out.push(`PROBLEM two lines collide in ${say(el.innerText || el.textContent)}: letters of line ${i} touch line ${i + 1}. Open the leading, or mark the block data-touch if the look's page sets its lines solid`);
          break;
        }
      }
    }

    // the blocks of type with their edges: a fitted line's ink where fit.js put it, the rest's glyph boxes, which are
    // where the code set them (a block at left: 54px has its edge at 54, whatever its first letter's side bearing)
    const host = (el) => (el.closest('print-cell') || el.closest('print-stamp') || canvas);
    const B = [];
    for (const [el, bgs] of blocks) {
      const lines = linesOf(bgs); if (!lines.length) continue;
      const cs = getComputedStyle(el), set = lines.flatMap((l) => l.gs);
      let left = Math.min(...set.map((g) => g.x)), right = Math.max(...set.map((g) => g.right)), align;
      // and the ink's edges, as the eye sees them: each line's first letter's left side bearing and last letter's right
      // (a canvas that can't match the type, palt or a width between steps, gives them only within a pixel or so)
      let sure = true;
      const inkOf = (g) => { const cx = scratch(); sure = pen(cx, g.cs, g.size) && sure; const m = cx.measureText(g.ch); return [g.x - m.actualBoundingBoxLeft, g.x + m.actualBoundingBoxRight]; };
      let inkL = Math.min(...lines.map((l) => inkOf(l.gs[0])[0])), inkR = Math.max(...lines.map((l) => inkOf(l.gs[l.gs.length - 1])[1]));
      const fit = fitInk(el);
      if (fit) {
        align = fit.align;
        if (fit.centre != null) { const half = (inkR - inkL) / 2; inkL = left = fit.centre - half; inkR = right = fit.centre + half; }
        if (fit.left != null) inkL = left = fit.left;
        if (fit.right != null) inkR = right = fit.right;
        sure = true;
      } else align = anchorOf(el, cs, left, right, lines.length, canvas);
      const lineInk = lines.map((l) => { const cx = scratch(), g = l.gs[0]; if (!pen(cx, g.cs, g.size)) return [Math.min(...l.gs.map((q) => q.top)), Math.max(...l.gs.map((q) => q.bottom))]; const m = cx.measureText(l.gs.map((q) => q.ch).join('')); return [l.base - m.actualBoundingBoxAscent, l.base + m.actualBoundingBoxDescent]; });
      B.push({ el, host: host(el), text: el.innerText || el.textContent, size: Math.max(...lines.map((l) => l.size)), left, right, inkL, inkR, sure, top: Math.min(...lineInk.map((v) => v[0])), bottom: Math.max(...lineInk.map((v) => v[1])), bases: lines.map((l) => l.base), align, cs, gs: bgs });
    }

    // 5. near-misses between blocks of one sheet: edges they are both set on, or the baselines of blocks side by side,
    // 2 to 16 px apart at 1080 wide. Blocks whose edges line up, as set (their boxes) or as seen (their ink), share one
    // alignment line: a big letter set back by its side bearing lines up with the type its ink meets, and type set level
    // with that type is on the same line, whatever its own letters' side bearings. A near-miss is two lines of one edge
    // that miss both as set and as seen, in blocks near enough for the eye to compare them (10 times the larger type's
    // size apart at most; further apart, the margins line below lists them).
    const lo = 2 * at, hi = 16 * at, miss = [];
    const near = (d) => d >= lo && d <= hi, slack = (a, b) => lo + (a.sure && b.sure ? 0 : 1.5 * at);   // ink a canvas only approximates
    const sides = [
      ['left edges', (x) => x.align === 'left' || x.align === 'both', (x) => x.left, (x) => x.inkL],
      ['right edges', (x) => x.align === 'right' || x.align === 'both', (x) => x.right, (x) => x.inkR],
      ['centres', (x) => x.align === 'center', (x) => (x.left + x.right) / 2, (x) => (x.inkL + x.inkR) / 2],
    ];
    for (const [name, on, box, ink] of sides) {
      const set = B.filter(on), up = set.map((_, q) => q);
      const root = (q) => (up[q] === q ? q : (up[q] = root(up[q])));
      const apart = (a, b) => a.host !== b.host || a.el.contains(b.el) || b.el.contains(a.el);
      for (let a = 0; a < set.length; a++) for (let b = a + 1; b < set.length; b++) {
        if (apart(set[a], set[b])) continue;
        if (Math.abs(box(set[a]) - box(set[b])) < lo || Math.abs(ink(set[a]) - ink(set[b])) < slack(set[a], set[b])) up[root(a)] = root(b);
      }
      const seen = new Map();      // the closest pair between two alignment lines
      for (let a = 0; a < set.length; a++) for (let b = a + 1; b < set.length; b++) {
        if (apart(set[a], set[b]) || root(a) === root(b)) continue;
        if (Math.max(set[a].top - set[b].bottom, set[b].top - set[a].bottom) > 10 * Math.max(set[a].size, set[b].size)) continue;
        const d = Math.abs(ink(set[a]) - ink(set[b])); if (d < slack(set[a], set[b]) || d > hi || Math.abs(box(set[a]) - box(set[b])) < lo) continue;
        const k = [root(a), root(b)].sort().join();
        if (!seen.has(k) || seen.get(k).d > d) seen.set(k, { d, a: set[a], b: set[b] });
      }
      for (const { d, a, b } of seen.values()) miss.push({ d, text: `the ${name} of ${say(a.text, 22)} and ${say(b.text, 22)} miss by ${(d / at).toFixed(0)} px` });
    }
    // baselines of blocks side by side and near enough to read as one row (8 times the larger type's size apart at most):
    // their first lines, which hang from one line, and their last, which stand on one. Lines between, at two pitches,
    // meet and part by chance.
    for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) {
      const a = B[i], b = B[j]; if (a.host !== b.host || a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const gap = Math.max(b.left - a.right, a.left - b.right); if (gap <= 0 || gap > 8 * Math.max(a.size, b.size)) continue;
      const best = Math.min(Math.abs(a.bases[0] - b.bases[0]), Math.abs(a.bases[a.bases.length - 1] - b.bases[b.bases.length - 1]));
      if (near(best) && best < 0.4 * Math.min(a.size, b.size)) miss.push({ d: best, text: `the baselines of ${say(a.text, 22)} and ${say(b.text, 22)} miss by ${(best / at).toFixed(0)} px` });
    }
    for (const m of miss.slice(0, 8)) out.push(`PROBLEM near-miss: ${m.text} (at 1080 px wide). Line them up or separate them by a margin`);
    if (miss.length > 8) out.push(`PROBLEM ${miss.length - 8} more near-misses like these: fix the ones above and render again`);

    // 6. display type at the face's default spacing
    const untracked = B.filter((b) => b.size >= 0.04 * W && b.gs.every((g) => { const ls = g.cs.letterSpacing; return ls === 'normal' || Math.abs(parseFloat(ls)) < 0.001; }));
    if (untracked.length) out.push(`check: display type at the face's default spacing: ${untracked.slice(0, 6).map((b) => `${say(b.text, 20)} ${Math.round(b.size)}px`).join(', ')}. Designers track display type; critics named "default spacing" as a tell`);

    // 7. type colours, against the piece's colour variables
    const hex = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return c; const v = m[1].split(/[\s,/]+/).filter(Boolean).map(parseFloat); const h = '#' + v.slice(0, 3).map((x) => Math.round(x).toString(16).padStart(2, '0')).join(''); return v.length > 3 && v[3] < 1 ? `${h} at ${Math.round(v[3] * 100)}%` : h; };
    const vars = new Set(), probe = document.createElement('i');
    document.body.appendChild(probe);
    for (const host2 of [document.documentElement, document.body, canvas]) {
      const cs = getComputedStyle(host2);
      for (let q = 0; q < cs.length; q++) {
        const name = cs[q]; if (!name.startsWith('--')) continue;
        const v = cs.getPropertyValue(name).trim(); if (!v || !CSS.supports('color', v)) continue;
        probe.style.color = v; vars.add(hex(getComputedStyle(probe).color));
      }
    }
    probe.remove();
    const cols = new Map();
    for (const b of B) { if (/rgba\([^)]*,\s*0\)$/.test(b.cs.color) || b.cs.color === 'transparent') continue; const c = hex(b.cs.color); if (!cols.has(c)) cols.set(c, []); cols.get(c).push(b); }
    const off = [...cols.keys()].filter((c) => !vars.has(c));
    out.push(`check: type colours: ${[...cols].map(([c, bs]) => `${c} (${bs.length} block${bs.length > 1 ? 's' : ''})`).join(', ')}` +
      (!vars.size ? '; the piece names no colour variables' : off.length ? `; not one of the piece's colour variables: ${off.map((c) => `${c} (${say(cols.get(c)[0].text, 18)})`).join(', ')}` : '; every one is one of the piece\'s colour variables'));

    // 8. margins: each block's distance from its nearest trim, and blocks that share one value
    const ms = B.map((b) => {
      const h = b.host.getBoundingClientRect(), hw = h.width;
      const d = [['left', b.left - h.left], ['right', h.right - b.right], ['top', b.top - h.top], ['bottom', h.bottom - b.bottom]].sort((p, q) => p[1] - q[1])[0];
      return { b, side: d[0], v: (100 * d[1]) / hw };
    }).sort((p, q) => p.v - q.v);
    if (ms.length) {
      out.push(`check: margins, each block's nearest trim as % of the width: ${ms.slice(0, 12).map((m) => `${say(m.b.text, 18)} ${m.v.toFixed(1)}% ${m.side}`).join(', ')}${ms.length > 12 ? `, and ${ms.length - 12} more` : ''}`);
      for (let i = 0; i < ms.length;) {
        let j = i; while (j + 1 < ms.length && ms[j + 1].v - ms[i].v <= 0.2) j++;
        const sides = new Set(ms.slice(i, j + 1).map((m) => m.side));
        if (sides.size >= 3 && ms[i].v > 0) out.push(`check: ${sides.size} sides' blocks sit at one margin, ${ms[i].v.toFixed(1)}% of the width (${[...sides].join(', ')}: ${ms.slice(i, j + 1).slice(0, 5).map((m) => say(m.b.text, 14)).join(', ')}): one value for every margin, where a set of originals has a range, is a tell; keep it only where the look's page gives one margin`);
        i = j + 1;
      }
    }

    // 9. justified text with a hole: a word gap over 2.5 times the face's space
    for (const b of B) {
      if (b.cs.textAlign !== 'justify') continue;
      const cx = scratch(); if (!pen(cx, b.cs, 100)) continue;
      const space = (cx.measureText(' ').width / 100) * b.size + (parseFloat(b.cs.wordSpacing) || 0) + (parseFloat(b.cs.letterSpacing) || 0);
      const gaps = b.gs.filter((g) => g.space && g.w > 2.5 * space);
      if (gaps.length) out.push(`PROBLEM a hole in justified type ${say(b.text)}: a word gap ${(Math.max(...gaps.map((g) => g.w)) / space).toFixed(1)}x the face's space. Rewrite the line, set it ragged, or change the measure`);
    }
    return out;
  };

  // The piece's words as a reader sees them, for the renderer's spell check
  P.words = function () {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return [];
    const seen = new Set();
    const walker = document.createTreeWalker(canvas, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
    const blocks = new Set();
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const el = n.parentElement; if (!el || el.closest('.print-hidden, svg, script, style, print-barcode')) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      blocks.add(blockOf(el, canvas));
    }
    for (const b of blocks) for (const w of (b.innerText || '').split(/[\s ]+/)) if (w) seen.add(w);
    return [...seen];
  };

  /* The piece's characters by font stack, and the font files its @font-face rules load, for the renderer to read each
     face's character map: a character no face the stack names has is drawn by a system font. */
  P.faces = function () {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return { stacks: {}, files: {} };
    const stacks = {};
    for (const g of glyphs(canvas)) { if (g.space || isControl(g.ch)) continue; const k = g.cs.fontFamily; stacks[k] = stacks[k] || new Set(); stacks[k].add(g.ch); }
    const files = {};
    const walk = (rules, base) => { for (const r of rules) {
      if (r.cssRules && !(r instanceof CSSFontFaceRule)) { walk(r.cssRules, base); continue; }
      if (!(r instanceof CSSFontFaceRule)) continue;
      const fam = r.style.getPropertyValue('font-family').trim().replace(/^["']|["']$/g, '');
      for (const m of r.style.getPropertyValue('src').matchAll(/url\(\s*["']?([^"')]+)["']?\s*\)/g)) { try { (files[fam] = files[fam] || []).push(new URL(m[1], base).pathname); } catch (e) { /* a bad url */ } }
    } };
    for (const sh of document.styleSheets) { try { walk(sh.cssRules, sh.href || location.href); } catch (e) { /* a sheet from elsewhere */ } }
    return { stacks: Object.fromEntries(Object.entries(stacks).map(([k, v]) => [k, [...v].join('')])), files };
  };

  P.audit = function () {
    const out = [], canvas = document.querySelector('print-canvas');
    if (!canvas) return ['PROBLEM no <print-canvas> on the page'];
    const cb = canvas.getBoundingClientRect(), W = cb.width, H = cb.height;
    const pct = (v, of) => ((100 * v) / of).toFixed(1) + '%';

    // stamps: size on the ground, teeth
    const stamps = [...document.querySelectorAll('print-stamp')];
    // a canvas with no stamp is a poster: its numbers are poster.md's, not stamp.md's
    const poster = !stamps.length;
    stamps.forEach((s, i) => {
      const r = s.getBoundingClientRect(), cols = parseInt(s.getAttribute('cols') || '1', 10), rows = parseInt(s.getAttribute('rows') || '1', 10);
      const tx = parseInt(s.dataset.teethX, 10) / cols, ty = parseInt(s.dataset.teethY, 10) / rows, short = Math.min(tx, ty);
      const pitch = parseFloat(s.dataset.pitchX);
      let line = `check: stamp ${i + 1}: ${Math.round(r.width)} x ${Math.round(r.height)} = ${pct(r.width, W)} wide, ${pct(r.height, H)} tall on the ground; ${tx} x ${ty} teeth per stamp, pitch ${pct(pitch, W)} of the canvas width`;
      if (short < 10) line += `\nPROBLEM stamp ${i + 1} has ${short} teeth across its short side: under 10 it reads as a ticket. Lower perf (11 to 21 teeth is the reference range).`;
      if (short > 24 && cols * rows === 1) line += `\nPROBLEM stamp ${i + 1} has ${short} teeth across its short side: over 24 the holes turn to fuzz at phone size. Raise perf.`;
      if (r.left < cb.left - 1 || r.top < cb.top - 1 || r.right > cb.right + 1 || r.bottom > cb.bottom + 1) line += `\nPROBLEM stamp ${i + 1} runs off the canvas`;
      out.push(line);
    });
    const isSheet = (st) => (parseInt(st.getAttribute('cols') || '1', 10) * parseInt(st.getAttribute('rows') || '1', 10)) > 1;
    for (const st of stamps.filter(isSheet)) {
      const r = st.getBoundingClientRect();
      if (stamps.length === 1 && r.width / W < 0.76) out.push(`PROBLEM the sheet is ${pct(r.width, W)} of the canvas width: a set sits at 80 to 86%, or it reads as small and dull at feed size.`);
      // every stamp of a set drawn at one scale: different zooms give different line weights and it stops reading as a set
      const zooms = [...st.querySelectorAll('print-cell img[data-zoom]')].map((im) => { const box = im.parentElement.getBoundingClientRect(); return (parseFloat(im.dataset.zoom) * box.width) / im.naturalWidth; }).filter((z) => z > 0);
      if (zooms.length > 1 && Math.max(...zooms) / Math.min(...zooms) > 1.18) out.push(`PROBLEM the pictures in this set are drawn at different scales (largest ${(Math.max(...zooms) / Math.min(...zooms)).toFixed(2)}x the smallest): line weights will differ from stamp to stamp. Use one zoom for every cell when they come from one plate.`);
    }
    if (stamps.length === 1 && !isSheet(stamps[0])) {
      const r = stamps[0].getBoundingClientRect(), share = (r.width * r.height) / (W * H);
      out.push(`check: the stamp covers ${(100 * share).toFixed(0)}% of the canvas (a single stamp sits at 33 to 42%)`);
      if (share < 0.31) out.push(`PROBLEM a single stamp covers ${(100 * share).toFixed(0)}% of the canvas: under 31% blind judges call it small and safe, and its small type is dust on a phone. Use the sizes in stamp.md (600 x 900 for a 2:3 stamp).`);
      if (share > 0.46) out.push(`PROBLEM a single stamp covers ${(100 * share).toFixed(0)}% of the canvas: over 46% it stops reading as a stamp on a ground.`);
      const cx = (r.left + r.right) / 2 - cb.left, cy = (r.top + r.bottom) / 2 - cb.top;
      if (Math.abs(cx - W / 2) > W * 0.02 || Math.abs(cy - H / 2) > H * 0.03) out.push(`check: the stamp's centre is ${Math.round(cx - W / 2)} px right and ${Math.round(cy - H / 2)} px below the canvas centre (the references are centred to within a few px)`);
    }

    // type: sizes, families, fits
    const texts = [];
    const walker = document.createTreeWalker(canvas, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const el = n.parentElement; if (!el || el.closest('.print-hidden, svg defs, script, style')) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      const range = document.createRange(); range.selectNodeContents(n);
      const rects = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0); if (!rects.length) continue;
      texts.push({ el, cs, text: n.nodeValue.trim(), size: parseFloat(cs.fontSize), rects, family: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim() });
    }
    if (texts.length) {
      // a cancellation, an ornament or a barcode is a mark, not set type: its lettering is not one of the piece's sizes
      const set = texts.filter((t) => !t.el.closest('print-postmark, print-orn, print-barcode'));
      const sizes = [...new Set((set.length ? set : texts).map((t) => Math.round(t.size * 2) / 2))].sort((a, b) => a - b);
      const fams = [...new Set(texts.map((t) => t.family))];
      const words = texts.reduce((s, t) => s + t.text.split(/\s+/).length, 0);
      const small = sizes[0], big = sizes[sizes.length - 1];
      // the real cap height of the smallest face, measured, not guessed from the font size
      const st = texts.find((t) => Math.round(t.size * 2) / 2 === small), mc = document.createElement('canvas').getContext('2d');
      mc.font = `${st.cs.fontStyle} ${st.cs.fontWeight} 100px ${st.cs.fontFamily}`;
      const capRatio = (mc.measureText('H').actualBoundingBoxAscent || 68) / 100, cap = small * capRatio;
      out.push(`check: type: ${sizes.length} sizes from ${small}px to ${big}px (largest is ${(big / small).toFixed(1)}x the smallest; the smallest is ${((100 * small) / W).toFixed(2)}% of the canvas width as a font size, and its cap height is ${cap.toFixed(1)}px = ${((100 * cap) / W).toFixed(2)}%), ${fams.length} families (${fams.join(', ')}), ${words} words`);
      const floor = stamps.some(isSheet) ? 0.0066 : 0.0075;
      if (stamps.length && cap < W * floor) out.push(`PROBLEM the smallest type has a cap height of ${cap.toFixed(1)}px (${((100 * cap) / W).toFixed(2)}% of the canvas width). On a single stamp nothing goes under 0.75% (12 to 13 px, by face); in a set's cell under 0.66% (11 px). Judges called smaller type unreadable on a phone in four rounds: cut the line rather than shrink it.`);
      if (poster && cap < W * 0.012) out.push(`PROBLEM on a poster the smallest type has a cap height of ${cap.toFixed(1)}px (${((100 * cap) / W).toFixed(2)}% of the width): under 1.2% a phone shows it as a grey bar. Facts and credits sit at 1.3 to 2.2% (poster.md, "Type sizes").`);
      if (fams.length > 3) out.push(`PROBLEM ${fams.length} type families. The references use two, sometimes three (a display face, a small face, Japanese).`);
      if (sizes.length > 6) out.push(poster ? `PROBLEM ${sizes.length} type sizes. Three or four on a poster, never more than five (poster.md, "Type sizes"); merge the near-duplicates.` : `PROBLEM ${sizes.length} type sizes. Six at most on a stamp (title, value, its raised mark, small capitals, imprint, one italic); merge the near-duplicates.`);
      for (const f of fams) {
        if (/^(inter|instrument serif)$/i.test(f)) out.push(`PROBLEM "${f}" is banned in this family of skills. Use a face from fonts.json.`);
        // a family set only in its italic has no upright face loaded: either style counts
        if (!document.fonts.check(`16px "${f}"`) && !document.fonts.check(`italic 16px "${f}"`)) out.push(`PROBLEM the face "${f}" is not loaded: the text is falling back to a system font. Add it to data-fonts on <html>, or fix the family name.`);
      }
      // text that leaves its paper or the canvas
      for (const t of texts) {
        const host = t.el.closest('print-cell') || t.el.closest('print-stamp') || canvas, hb = host.getBoundingClientRect();
        const inset = host === canvas ? 0 : 6;
        // a fitted line (lib/fit.js) is placed by its ink, and its line box is taller than that ink: only its sides are judged
        const fitted = !!t.el.closest('.fit, .stack[data-w]');
        for (const r of t.rects) {
          if (r.left < hb.left + inset - 0.5 || r.right > hb.right - inset + 0.5 || (!fitted && (r.top < hb.top + inset - 0.5 || r.bottom > hb.bottom - inset + 0.5))) { out.push(`PROBLEM text runs off its ${host === canvas ? 'canvas' : 'stamp'}: "${t.text.slice(0, 40)}"`); break; }
        }
        const col = t.cs.color.replace(/\s/g, '');
        if (col === 'rgb(0,0,0)' && !t.el.closest('[data-finish]')) out.push(`PROBLEM pure black type ("${t.text.slice(0, 30)}"): printed black is warm and a little grey. Use var(--ink).`);
      }
      // overlapping text blocks. A fitted line (lib/fit.js) is placed by its ink and its box is taller than that ink, so a
      // row set close under giant type was reported as overlapping it: a fitted line is judged by its ink's own height,
      // from the font's metrics (the box's top is the font's ascent above the baseline, at whatever scale the sheet is shown).
      const pen = document.createElement('canvas').getContext('2d');
      const inkY = (t, r) => {
        if (!t.el.closest('.fit, .stack[data-w]')) return [r.top, r.bottom];
        pen.font = `${t.cs.fontStyle} ${t.cs.fontWeight} ${t.cs.fontSize} ${t.cs.fontFamily}`;      // the shorthand is empty when the face has a width: a width moves no vertical metric
        const tt = t.cs.textTransform, s = tt === 'uppercase' ? t.text.toUpperCase() : tt === 'lowercase' ? t.text.toLowerCase() : t.text;
        const m = pen.measureText(s), fa = m.fontBoundingBoxAscent, fd = m.fontBoundingBoxDescent;
        if (!(fa + fd > 0) || !(m.actualBoundingBoxAscent + m.actualBoundingBoxDescent > 0)) return [r.top, r.bottom];
        const k = r.height / (fa + fd);
        return [Math.max(r.top, r.top + (fa - m.actualBoundingBoxAscent) * k), Math.min(r.bottom, r.top + (fa + m.actualBoundingBoxDescent) * k)];
      };
      const boxes = texts.map((t) => { const ys = t.rects.map((r) => inkY(t, r)); const x0 = Math.min(...t.rects.map((r) => r.left)), y0 = Math.min(...ys.map((y) => y[0])), x1 = Math.max(...t.rects.map((r) => r.right)), y1 = Math.max(...ys.map((y) => y[1])); return { t, x0, y0, x1, y1 }; });
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
        const a = boxes[i], b = boxes[j]; if (a.t.el === b.t.el || a.t.el.contains(b.t.el) || b.t.el.contains(a.t.el)) continue;
        const oa = a.t.el.closest('print-postmark, print-orn, print-barcode'), ob = b.t.el.closest('print-postmark, print-orn, print-barcode');
        if (oa && oa === ob) continue;      // the ring and the date of one cancellation are one mark
        const ox = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), oy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
        if (ox > 2 && oy > 2 && a.t.el.parentElement !== b.t.el.parentElement) out.push(`PROBLEM two pieces of type overlap: "${a.t.text.slice(0, 24)}" and "${b.t.text.slice(0, 24)}"`);
      }
    }

    // pictures: enough pixels?
    const dpr = window.devicePixelRatio || 1;
    for (const im of canvas.querySelectorAll('img')) {
      if (!im.naturalWidth) { out.push(`PROBLEM a picture did not load: ${im.getAttribute('src')}`); continue; }
      const r = im.getBoundingClientRect(), need = r.width * dpr;
      // a picture whose own edge falls inside its clipping box, with art running up to that edge: the scan's border
      // would show as a straight cut through the art. A picture screened onto its sheet adds nothing where it is black,
      // so its art is what is lit, and a black edge is no edge
      const screened = getComputedStyle(im).mixBlendMode === 'screen';
      const box = im.parentElement.getBoundingClientRect(), sides = [];
      if (getComputedStyle(im.parentElement).overflow !== 'visible') {
        if (r.left > box.left + 1) sides.push(['left', 0, 0, 2, im.naturalHeight]);
        if (r.right < box.right - 1) sides.push(['right', im.naturalWidth - 2, 0, 2, im.naturalHeight]);
        if (r.top > box.top + 1) sides.push(['top', 0, 0, im.naturalWidth, 2]);
        if (r.bottom < box.bottom - 1) sides.push(['bottom', 0, im.naturalHeight - 2, im.naturalWidth, 2]);
      }
      for (const [side, sx, sy, sw, sh] of sides) {
        try {
          const c = document.createElement('canvas'); c.width = sw > 2 ? 400 : 2; c.height = sh > 2 ? 400 : 2;
          const cx = c.getContext('2d', { willReadFrequently: true }); cx.drawImage(im, sx, sy, sw, sh, 0, 0, c.width, c.height);
          const d = cx.getImageData(0, 0, c.width, c.height).data; let inked = 0, n = 0;
          for (let i = 0; i < d.length; i += 4) { n++; if (d[i + 3] > 40 && (screened ? Math.max(d[i], d[i + 1], d[i + 2]) > 30 : Math.min(d[i], d[i + 1], d[i + 2]) < 225)) inked++; }
          if (inked / n > 0.04) out.push(`PROBLEM ${im.getAttribute('src')}: the picture's own ${side} edge is inside its box and the art runs up to it, so the scan's border shows as a straight cut. Raise data-zoom or move data-at until the picture covers that side.`);
        } catch (e) { /* cross-origin picture: cannot read it */ }
      }
      // a vector picture has no pixels to run out of
      if (!/\.svg(\?|#|$)/i.test(im.getAttribute('src') || '') && im.naturalWidth < need * 0.8) out.push(`PROBLEM ${im.getAttribute('src')} is ${im.naturalWidth}px wide but is shown ${Math.round(need)}px wide: it will look soft. Fetch a larger file or show it smaller.`);
    }
    // cancellations: struck, dated, crossing an edge
    for (const pm of canvas.querySelectorAll('print-postmark')) {
      if (!(pm.getAttribute('date') || '').trim()) out.push('PROBLEM a postmark has no date in its middle: an empty ring reads as a vector ornament. Give it date="14 MAY|1873" (a real date from the subject\'s record).');
      const op = parseFloat(getComputedStyle(pm).opacity);
      if (op < 0.72) out.push(`PROBLEM a postmark at ${Math.round(op * 100)}% opacity turns to grey hairlines and vanishes on a phone. Cancellations are struck in near-black ink: opacity 0.8 to 0.9 with class="ink-worn" for the uneven strike.`);
    }
    // pictures on bare paper: what the frame does to the art, how much of the frame it covers, where paper is left for type
    const frames = new Set();
    for (const im of canvas.querySelectorAll('img')) {
      // on a poster a second picture in the same box (a strokes layer over its plate) is the same art: measured once
      const fr = im.parentElement.getBoundingClientRect(), fk = [fr.left, fr.top, fr.width, fr.height].map(Math.round).join(',');
      if (poster && frames.has(fk)) continue;
      const a = im.naturalWidth ? P.artMap(im) : null; if (!a) continue;
      if (poster) frames.add(fk);
      if (a.full) { for (const sd of a.strips || []) out.push(`PROBLEM ${im.getAttribute('src')}: a light strip runs along the picture's ${sd} edge: the scan's own margin or plate mark is in the frame. Crop it out (a tighter --box in plate, or raise data-zoom).`); continue; }
      const name = im.getAttribute('src'), px = (v) => Math.round(v / a.S);
      // poster.md's Presence is a share of the sheet: the art in a frame smaller than the sheet covers less of it
      const sheet = (a.cover * Math.max(0, Math.min(fr.right, cb.right) - Math.max(fr.left, cb.left)) * Math.max(0, Math.min(fr.bottom, cb.bottom) - Math.max(fr.top, cb.top))) / (W * H);
      out.push(`check: ${name} covers ${(100 * a.cover).toFixed(0)}% of its frame${a.line ? ' (line work: measured by its outline)' : ''} (${px(a.bw)} x ${px(a.bh)} px)${poster ? `, ${(100 * sheet).toFixed(0)}% of the sheet` : ''}`);
      // a word set as a picture (chrome type: its word is in the picture's alt) is type, and is not judged as the sheet's subject
      const word = (im.getAttribute('alt') || '').trim();
      if (poster) { if (sheet < 0.30 && !word && !im.closest('[data-finish]')) out.push(`PROBLEM ${name} covers ${(100 * sheet).toFixed(0)}% of the sheet: under 30% a poster's subject does not own its frame. Crop in until it is 55% of the sheet's height or more (poster.md, "Presence").`); }
      else if (a.cover < 0.4 && !im.closest('[data-finish]')) out.push(`PROBLEM ${name} covers ${(100 * a.cover).toFixed(0)}% of its frame: under 40% the stamp reads as empty and safe. Raise data-zoom until the art covers 55% or more (one bloom or creature alone: 55% of the frame's width or more). If the whole subject cannot reach 40% without an edge clipping it, it is too thin to carry the frame whole: change the stamp's shape to the subject's, or crop close on its densest part.`);
      // one picture running across the gutters (data-across): the sides that face a neighbouring stamp cut the
      // picture on purpose, so they are not judged as tips, near-misses or the scan's own edge
      const inner = new Set();
      const cellEl = im.closest('print-cell'), sheetEl = im.closest('print-stamp');
      if (cellEl && sheetEl && im.hasAttribute('data-across')) {
        const cs = [...sheetEl.querySelectorAll('print-cell')], k = cs.indexOf(cellEl);
        const cols = parseInt(sheetEl.getAttribute('cols') || '1', 10), rows = parseInt(sheetEl.getAttribute('rows') || '1', 10);
        const cx = k % cols, cy = Math.floor(k / cols);
        if (cx > 0) inner.add('left'); if (cx < cols - 1) inner.add('right'); if (cy > 0) inner.add('top'); if (cy < rows - 1) inner.add('bottom');
      }
      const flip = { left: 'right', right: 'left', top: 'bottom', bottom: 'top' }, push = { left: 'right', right: 'left', top: 'down', bottom: 'up' };
      const near = poster ? Math.round(0.03 * W) : Math.max(14, Math.round(0.05 * Math.min(px(a.bw), px(a.bh))));
      // a poster cuts a subject larger than its box on purpose: only a cut hiding under 5% of the sheet's width is a nick
      if (poster) for (const e of a.edges) e.nicks = e.nicks.filter((n) => px(n.hidden) < 0.05 * W);
      // a coat printed to the sheet's edges on purpose (data-bleed: a whole-sheet layer of paint) has no subject for an edge to cut
      const bleed = im.hasAttribute('data-bleed');
      for (const e of a.edges) {
        if (inner.has(e.side) || bleed) continue;
        const along = e.side === 'left' || e.side === 'right' ? 'px down the frame' : 'px along the frame';
        if (e.nicks.length) {
          const worst = Math.max(...e.nicks.map((n) => n.hidden)), at = e.nicks.map((n) => px(n.at)).join(', ');
          const both = a.edges.find((o) => o.side === flip[e.side]).nicks.length > 0;
          if (poster) out.push(`PROBLEM ${name}: the frame's ${e.side} edge nicks the art at ${at} ${along}, with only ${px(worst)} px of the clipped form hidden (under 5% of the sheet's width): it reads as art that did not fit. ` +
            (both ? `It is nicked on the ${flip[e.side]} too: lower data-zoom until the subject clears both edges, or zoom in until both cut through its mass. ` : `Move the picture ${px(worst) + near + 2} px ${push[e.side]}, or zoom in until that edge cuts through the body of a form. `) +
            `An edge clears the art by 3% of the width (${near} px) or cuts through its mass (poster.md, "Edges").`);
          else out.push(`PROBLEM ${name}: the frame's ${e.side} edge clips the art at ${at} ${along}, with only ${px(worst)} px of the clipped form hidden: it reads as art that did not fit (a cut must hide ${a.floating ? 'a quarter of the frame\'s width of the form when the subject floats in paper, as this one does' : '5% of the frame\'s width of the form or more'}). An edge either clears the art by ${near} px or more, or cuts through its mass. ` +
            (both ? `It is clipped on the ${flip[e.side]} too: lower data-zoom until the whole subject clears both edges, or change the stamp's shape to the subject's.` : `Move the picture ${px(worst) + near + 2} px ${push[e.side]}, or zoom in until that edge cuts through the body of a form.`));
        }
        if (e.gap > 1 && px(e.gap) < near) out.push(poster ? `PROBLEM ${name}: the art comes within ${px(e.gap)} px of the frame's ${e.side} edge without touching it: a near-miss pinches. Move the picture ${near + 2 - px(e.gap)} px ${push[e.side]}, zoom out, or zoom in until the edge cuts the form. An edge clears the art by 3% of the width (${near} px) or cuts through its mass (poster.md, "Edges").` : `PROBLEM ${name}: the art comes within ${px(e.gap)} px of the frame's ${e.side} edge without touching it: a near-miss pinches (a blind judge: "the near-tangent pinches"). An edge clears the art by ${near} px (5% of the frame) or more, or cuts through its mass: move the picture ${near + 2 - px(e.gap)} px ${push[e.side]}, zoom out, or zoom in until the edge cuts the form.`);
        // the picture's own border had cut the form before the frame did (bottom excepted: stems run off there)
        if (e.own.length && e.side !== 'bottom' && (a.floating || a.cover < 0.55)) out.push(`PROBLEM ${name}: the art runs off the picture's own ${e.side} edge (at ${e.own.map((n) => px(n.at)).join(', ')} ${along}), so the frame shows a form cut flat when the plate was prepared. Prepare the plate again with a wider --box so the whole form is in the picture, then let it clear the frame or cut through its mass.`);
      }
      const host = (im.closest('print-cell') || im.closest('print-stamp') || canvas).getBoundingClientRect(), bx = im.parentElement.getBoundingClientRect();
      const ox = Math.round(bx.left - host.left), oy = Math.round(bx.top - host.top);
      const cor = a.corners.map((c) => `${c.name} ${c.w ? px(c.w) + ' x ' + px(c.h) : 'none'}`).join(', ');
      out.push(`check: bare paper at the frame's corners, w x h px: ${cor}. Clear bands: top ${px(a.bands.top)} px, bottom ${px(a.bands.bottom)} px, left ${px(a.bands.left)} px, right ${px(a.bands.right)} px. (The frame starts ${ox} px in and ${oy} px down its ${poster ? 'sheet' : 'stamp'}.)`);
      // type on the art. On a poster the meeting puts type on the picture on purpose, so it is a measurement to read
      const onArt = [];
      for (const t of texts) {
        if (t.el.closest('print-postmark, print-orn, print-barcode')) continue;
        let over = 0, area = 0;
        for (const r of t.rects) { const o = a.over(r); over += o[0]; area += o[1]; }
        if (area > 0 && over / area > 0.04) { if (poster) onArt.push(`"${t.text.slice(0, 30)}" ${Math.round((100 * over) / area)}%`); else out.push(`PROBLEM type sits on the picture: "${t.text.slice(0, 30)}" (${Math.round((100 * over) / area)}% of it is over art). Type goes on bare paper: read the corners line above, or move the picture.`); }
      }
      if (onArt.length) out.push(`check: type on ${name} (share of each block over art): ${onArt.join(', ')}. Right where the look puts type on its picture (a cover poster's meeting in poster.md, facts printed over paint), wrong anywhere else: move any other block onto bare paper.`);
    }
    // slips in the set type: doubled words, missing glyphs, collisions, near-misses, spacing, colours, margins
    try { out.push(...P.slips(canvas)); } catch (e) { out.push(`check: the slip checks failed (${e.message}): judge the type by eye`); }
    // steps
    const stepped = canvas.querySelectorAll('[data-step]').length;
    if (stepped) out.push(`check: ${P.maxStep()} steps marked (render --steps writes one image per step)`);
    return [...new Set(out)];     // an exact repeat (one picture shown twice) carries nothing new
  };
})();
