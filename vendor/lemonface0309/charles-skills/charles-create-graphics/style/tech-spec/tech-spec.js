/* Tech spec: the drawn parts, and the checks the render prints. Copy it beside piece.html with tech-spec.css and load
   it after /kit/lib/print.js and /kit/lib/fit.js.

   Drawn parts, in the current colour (set `color` on the element), placed with style="left:..;top:..":
     <ts-dots n="3|4|5|6" d="9" shape="die|diamond">   a cluster like a die face; d is the dot, the gap is one dot
     <ts-grid cols="6" rows="4" d="8" pitch="24">     a grid of dots
     <ts-tris n="1|2|3" s="14" dir="down|up|left|right">   solid triangles: one, or a cluster of two or three
     <ts-brackets w="300" h="200" len="18" stroke="2">  four corner brackets round a box (a window, a reading)
     <ts-rings r="520" n="5" step="70" stroke="1.5">   concentric rings: a ghost on a dark sheet
     <ts-cross s="14" stroke="1.5">                    a small plus, for a reading's point

   The checks (lines after the kit's own in `print.mjs render`):
     check: spec ...     every type size as capitals % of the width, the giant lines, the margins, the accent's share
     PROBLEM spec ...    fine print too big or too small, too few or too many sizes, fewer than two giant lines, no
                         giant line stacked, the hero not in a drawn face (or every block in one), a condensed giant
                         line, a part that crosses nothing, two parts side by side (tiles), a middle dot, a block
                         missing the margin by a few px, grain on a panel or over a whole light sheet
   Type is measured by its ink: a line's capitals and its first and last letters, never its line box or the box it
   sits in. The kit's own checks are written for posters whose picture owns the sheet. Seven of them misread this
   look: a turned line measured by its line box, a ghost word or an echo row (.runs) bleeding off, a face loaded only
   in its bold, more than six sizes, small type under 1.2%, and a picture under 30% of the sheet or with an edge a
   panel covers. Each is measured again here and, when the look means it, replaced by a `check: spec` line that says
   why; otherwise the kit's PROBLEM stays. */
(() => {
  const svg = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="display:block;overflow:visible">${body}</svg>`;
  const def = (name, draw) => customElements.define(name, class extends HTMLElement {
    connectedCallback() { if (this._done) return; this._done = true; this.innerHTML = draw(this, (k, d) => (this.hasAttribute(k) ? parseFloat(this.getAttribute(k)) : d)); }
  });
  const dot = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="currentColor"/>`;
  def('ts-dots', (el, n) => {
    const k = n('n', 4), d = n('d', 9), p = d * 2, r = d / 2, shape = el.getAttribute('shape') || 'die';
    const at = {
      3: [[0, 1], [1, 0], [2, 1]],                 // a small triangle of dots
      4: [[0, 0], [1, 0], [0, 1], [1, 1]],
      5: [[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]],
      6: [[0, 0], [1, 0], [0, 1], [1, 1], [0, 2], [1, 2]],
    }[k] || [[0, 0]];
    const pts = shape === 'diamond' ? [[1, 0], [0, 1], [2, 1], [1, 2]] : at;
    const W = (Math.max(...pts.map((q) => q[0])) + 1) * p - d, H = (Math.max(...pts.map((q) => q[1])) + 1) * p - d;
    return svg(W, H, pts.map(([i, j]) => dot(i * p + r, j * p + r, r)).join(''));
  });
  def('ts-grid', (el, n) => {
    const c = n('cols', 6), rws = n('rows', 4), d = n('d', 8), p = n('pitch', 24), r = d / 2;
    let b = ''; for (let j = 0; j < rws; j++) for (let i = 0; i < c; i++) b += dot(i * p + r, j * p + r, r);
    return svg((c - 1) * p + d, (rws - 1) * p + d, b);
  });
  const tri = (x, y, s, dir) => {
    const h = s * 0.866, pts = { down: [[0, 0], [s, 0], [s / 2, h]], up: [[s / 2, 0], [s, h], [0, h]], right: [[0, 0], [h, s / 2], [0, s]], left: [[h, 0], [h, s], [0, s / 2]] }[dir];
    return `<polygon points="${pts.map(([a, b]) => `${(x + a).toFixed(2)},${(y + b).toFixed(2)}`).join(' ')}" fill="currentColor"/>`;
  };
  def('ts-tris', (el, n) => {
    const k = n('n', 1), s = n('s', 14), g = s * 0.35, dir = el.getAttribute('dir') || 'down';
    const spots = k === 1 ? [[0, 0]] : k === 2 ? [[0, 0], [s + g, s + g]] : [[0, 0], [s + g, 0], [(s + g) / 2, s + g]];
    const W = Math.max(...spots.map((q) => q[0])) + s, H = Math.max(...spots.map((q) => q[1])) + s;
    return svg(W, H, spots.map(([x, y]) => tri(x, y, s, dir)).join(''));
  });
  def('ts-brackets', (el, n) => {
    const w = n('w', 300), h = n('h', 200), l = n('len', 18), s = n('stroke', 2), o = s / 2;
    const c = (x, y, dx, dy) => `<path d="M${x + dx * l} ${y}H${x}V${y + dy * l}" fill="none" stroke="currentColor" stroke-width="${s}"/>`;
    return svg(w, h, c(o, o, 1, 1) + c(w - o, o, -1, 1) + c(o, h - o, 1, -1) + c(w - o, h - o, -1, -1));
  });
  def('ts-rings', (el, n) => {
    const R = n('r', 520), k = n('n', 5), st = n('step', 70), s = n('stroke', 1.5);
    let b = ''; for (let i = 0; i < k; i++) b += `<circle cx="${R}" cy="${R}" r="${R - i * st}" fill="none" stroke="currentColor" stroke-width="${s}"/>`;
    return svg(2 * R, 2 * R, b);
  });
  def('ts-cross', (el, n) => {
    const s = n('s', 14), w = n('stroke', 1.5);
    return svg(s, s, `<path d="M${s / 2} 0V${s}M0 ${s / 2}H${s}" stroke="currentColor" stroke-width="${w}"/>`);
  });

  /* ---- measuring ---- */
  const pen = document.createElement('canvas').getContext('2d');
  const turnOf = (el) => (el.closest('.turn-up, .up') ? 'up' : el.closest('.turn-down, .down') ? 'down' : null);
  const rectsOf = (el) => { const rg = document.createRange(); rg.selectNodeContents(el); return [...rg.getClientRects()].filter((r) => r.width > 0 && r.height > 0); };
  // The ink of one line of type. A range's box is the font's whole ascent and descent (on a giant line a quarter of
  // its size wider than the capitals) and runs from the first letter's pen position to the last letter's advance and
  // tracking: both are cut to the letters' own ink here, across the line and along it (sideways when the line is
  // turned). Along the line the canvas measures at width 100%, so its bearings are scaled by the run's real length.
  // A block of several lines keeps the box of its lines.
  function inkBox(el) {
    const rs = rectsOf(el); if (!rs.length) return null;
    const b = { left: Math.min(...rs.map((q) => q.left)), right: Math.max(...rs.map((q) => q.right)), top: Math.min(...rs.map((q) => q.top)), bottom: Math.max(...rs.map((q) => q.bottom)) };
    const cs = getComputedStyle(el), turn = turnOf(el), fs = parseFloat(cs.fontSize) || 16;
    pen.font = `${cs.fontStyle} ${cs.fontWeight} 100px ${cs.fontFamily}`;
    pen.letterSpacing = `${((parseFloat(cs.letterSpacing) || 0) * 100) / fs}px`;
    const mt = pen.measureText((cs.textTransform === 'uppercase' ? el.textContent.toUpperCase() : el.textContent).trim());
    const fa = mt.fontBoundingBoxAscent, fd = mt.fontBoundingBoxDescent, aa = mt.actualBoundingBoxAscent, ad = mt.actualBoundingBoxDescent;
    if (!(fa + fd > 0) || !(mt.width > 0)) return b;
    const L = mt.actualBoundingBoxLeft, R = mt.actualBoundingBoxRight;
    const one = (lo, hi) => rs.every((q) => Math.abs(lo(q) - lo(rs[0])) < 1 && Math.abs(hi(q) - hi(rs[0])) < 1);
    if (turn) {
      if (!one((q) => q.left, (q) => q.right)) return b;
      const k = (b.right - b.left) / (fa + fd), s = (b.bottom - b.top) / mt.width;
      const across = turn === 'up' ? { left: b.left + (fa - aa) * k, right: b.left + (fa + ad) * k } : { left: b.right - (fa + ad) * k, right: b.right - (fa - aa) * k };
      const along = turn === 'up' ? { top: b.bottom - R * s, bottom: b.bottom + L * s } : { top: b.top - L * s, bottom: b.top + R * s };
      return { ...across, ...along };
    }
    if (!one((q) => q.top, (q) => q.bottom)) return b;
    const k = (b.bottom - b.top) / (fa + fd), s = (b.right - b.left) / mt.width;
    return { left: b.left - L * s, right: b.left + R * s, top: b.top + (fa - aa) * k, bottom: b.top + (fa + ad) * k };
  }
  // the extent of a block's text: the union of its lines' boxes, never the box it sits in (a block given a width
  // ends where its longest line does)
  const textBox = (el) => { const rs = rectsOf(el); if (!rs.length) return el.getBoundingClientRect(); return { left: Math.min(...rs.map((q) => q.left)), right: Math.max(...rs.map((q) => q.right)), top: Math.min(...rs.map((q) => q.top)), bottom: Math.max(...rs.map((q) => q.bottom)) }; };
  // a block as the margins read it: its text's extent along its lines, its own box across them (a block placed at
  // top:24px is on the margin whatever its font's ascent)
  const marginBox = (el) => { const e = el.getBoundingClientRect(), t = textBox(el); return turnOf(el) ? { left: e.left, right: e.right, top: t.top, bottom: t.bottom } : { left: t.left, right: t.right, top: e.top, bottom: e.bottom }; };
  // a block as a mark must clear it: one line by its ink, several by their extent
  const typeBox = (el) => { const rs = rectsOf(el), turn = turnOf(el); return new Set(rs.map((q) => Math.round(turn ? q.left : q.top))).size <= 1 ? inkBox(el) || marginBox(el) : marginBox(el); };
  // the placed block a piece of text belongs to: the nearest absolutely placed element (a <b> inside a caption is
  // measured as the caption)
  const blockOf = (el, canvas) => { for (let e = el; e && e !== canvas; e = e.parentElement) { const p = getComputedStyle(e).position; if (p === 'absolute' || p === 'fixed') return e; } return el; };

  /* ---- the checks ---- */
  function specAudit() {
    const out = [], canvas = document.querySelector('print-canvas'); if (!canvas) return out;
    const cb = canvas.getBoundingClientRect(), W = cb.width, H = cb.height;
    const m = parseFloat(getComputedStyle(canvas).getPropertyValue('--m')) || 24, pct = (v) => (100 * v / W).toFixed(2);
    const ctx = document.createElement('canvas').getContext('2d');
    const capOf = (el) => { const cs = getComputedStyle(el); ctx.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`; const mt = ctx.measureText('H'); return mt.actualBoundingBoxAscent || parseFloat(cs.fontSize) * 0.72; };
    const texts = [...canvas.querySelectorAll('*')].filter((el) => [...el.childNodes].some((c) => c.nodeType === 3 && c.textContent.trim()) && !el.closest('svg'));
    const lines = [...new Set(texts)];
    const sizes = new Map();
    for (const el of lines) {
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      if (el.closest('.ghost')) continue;                                  // a ghost word is a picture, not type
      const cap = capOf(el), key = cap.toFixed(1);
      if (!sizes.has(key)) sizes.set(key, { cap, n: 0, text: el.textContent.trim().slice(0, 24) });
      sizes.get(key).n++;
    }
    // capitals within 1 px of each other are one size to the eye (the fine print's two faces)
    const list = [];
    for (const s of [...sizes.values()].sort((a, b) => a.cap - b.cap)) { const last = list[list.length - 1]; if (last && s.cap - last.top <= 1) { last.top = s.cap; last.n += s.n; } else list.push({ ...s, top: s.cap }); }
    if (list.length) out.push(`check: spec: ${list.length} sizes of capitals (the set: 6 to 9; within 1 px counts as one): ${list.map((s) => `${pct(s.cap)}%`).join(', ')} of the width`);
    if (list.length > 9) out.push(`PROBLEM spec: ${list.length} sizes of capitals. The set's sheets use 6 to 9: merge the near-duplicates.`);
    if (list.length && list.length < 6) out.push(`PROBLEM spec: only ${list.length} sizes of capitals. The set jumps through 6 to 9, from the fine print to the giant lines.`);
    if (list.length && 100 * list[0].cap / W > 0.95) out.push(`PROBLEM spec: the smallest type ("${list[0].text}") has capitals ${pct(list[0].cap)}% of the width. The fine print is 0.5 to 0.9% (11 to 12.5 px Mona Sans, 10 to 11 px JetBrains Mono on 1080).`);
    if (list.length && 100 * list[0].cap / W < 0.45) out.push(`PROBLEM spec: the smallest type ("${list[0].text}") has capitals ${pct(list[0].cap)}% of the width, under the set's 0.5%: it turns to dust even at full size.`);
    const giants = lines.filter((el) => !el.closest('.ghost') && 100 * capOf(el) / W >= 6);
    out.push(`check: spec: ${giants.length} giant line${giants.length === 1 ? '' : 's'} (capitals 6% of the width or more)${giants.length ? ': ' + giants.map((g) => `"${g.textContent.trim().slice(0, 16)}" ${pct(capOf(g))}%`).join(', ') : ''}`);
    if (giants.length < 2) out.push('PROBLEM spec: fewer than two giant lines. The name and its code are each set giant, far apart.');
    // a masthead: a giant line wider than half the sheet inside its top tenth (none of the seven originals has one)
    for (const g of giants) { const k = inkBox(g); if (k && k.top - cb.top < H * 0.1 && k.right - k.left > W * 0.5) out.push(`PROBLEM spec: "${g.textContent.trim().slice(0, 16)}" is a masthead: a giant line ${(100 * (k.right - k.left) / W).toFixed(0)}% of the width in the top tenth. Move it to the bottom third, mid-sheet or up an edge.`); }
    canvas.querySelectorAll('.giant').forEach((el) => { const s = parseFloat(getComputedStyle(el).fontStretch); if (s < 100) out.push(`PROBLEM spec: the giant line "${el.textContent.trim().slice(0, 16)}" is condensed (${s}%). Giant capitals are normal or wide: font-stretch 100 to 125%.`); });
    // blocks: the lines of one .stack, or giant lines of near one size set one above another (side by side when
    // turned) with their ink at most 0.35 of a capital apart
    const gb = giants.map((g) => ({ g, k: inkBox(g), cap: capOf(g), turn: turnOf(g), stack: g.closest('.stack') }));
    const up = gb.map((_, i) => i), root = (i) => (up[i] === i ? i : (up[i] = root(up[i])));
    for (let i = 0; i < gb.length; i++) for (let j = i + 1; j < gb.length; j++) {
      const A = gb[i], B = gb[j]; if (!A.k || !B.k) continue;
      let same = !!(A.stack && A.stack === B.stack);
      if (!same && A.turn === B.turn && Math.abs(A.cap - B.cap) <= 0.4 * Math.max(A.cap, B.cap)) {
        const c = Math.max(A.cap, B.cap), v = !A.turn;
        const gap = v ? Math.max(A.k.top, B.k.top) - Math.min(A.k.bottom, B.k.bottom) : Math.max(A.k.left, B.k.left) - Math.min(A.k.right, B.k.right);
        const ov = v ? Math.min(A.k.right, B.k.right) - Math.max(A.k.left, B.k.left) : Math.min(A.k.bottom, B.k.bottom) - Math.max(A.k.top, B.k.top);
        same = gap <= 0.35 * c && ov > -0.2 * c;
      }
      if (same) up[root(i)] = root(j);
    }
    const groups = new Map(); gb.forEach((b, i) => { const r = root(i); if (!groups.has(r)) groups.set(r, []); groups.get(r).push(b); });
    const gblocks = [...groups.values()];
    // rows: every line box of every member (a block set with <br> counts each line), one above another
    const rowsOf = (bl) => { const c = Math.min(...bl.map((b) => b.cap)), at = bl.flatMap((b) => rectsOf(b.g).map((q) => (b.turn ? q.left : q.top))).sort((p, q) => p - q); let n = at.length ? 1 : 0; for (let i = 1; i < at.length; i++) if (at[i] - at[i - 1] > 0.5 * c) n++; return n; };
    const nameOf = (bl) => bl.map((b) => b.g.textContent.trim()).join(' / ').slice(0, 24);
    out.push(`check: spec: ${gblocks.length} giant block${gblocks.length === 1 ? '' : 's'}: ${gblocks.map((bl) => `"${nameOf(bl)}" ${rowsOf(bl)} row${rowsOf(bl) === 1 ? '' : 's'}`).join(', ')} (the set stacks one into 2 to 4 rows, 7 of 7)`);
    if (gblocks.length && !gblocks.some((bl) => rowsOf(bl) >= 2)) out.push('PROBLEM spec: no giant line is stacked. In 7 of 7 one giant block is 2 to 4 rows set tight (THE/TEMPEST, SERIES/RX-397, WAY/FIN/DER, RYZEN 7/9800X3D, a letter a row turned up an edge): stack the hero, their ink 0.05 to 0.3 of a capital apart.');
    if (giants.length >= 2 && gblocks.length < 2) out.push('PROBLEM spec: the name and the code are one block. Set them apart, in different zones: the hero stacked in the drawn face, the other in the grotesk.');
    // the hero, the block with the biggest capitals, is in a drawn face, so it works as a picture (6 of 7); the other
    // block stays the grotesk, set straight
    const alterOf = (el) => { const c = (el.closest('.giant') || el).classList; return c.contains('stencil') ? 'the stencil' : c.contains('techno') ? 'the techno face' : c.contains('soft') ? 'a glow' : null; };
    if (giants.length >= 2 && gblocks.length) {
      const alt = gblocks.map((bl) => [bl, bl.map((b) => alterOf(b.g)).find(Boolean)]).filter((x) => x[1]);
      const capOfBl = (bl) => Math.max(...bl.map((b) => b.cap));
      const hero = gblocks.slice().sort((p, q) => capOfBl(q) - capOfBl(p))[0], heroFace = hero.map((b) => alterOf(b.g)).find(Boolean);
      out.push(`check: spec: the hero "${nameOf(hero)}" (capitals ${pct(capOfBl(hero))}%) is in ${heroFace || 'the grotesk'}; blocks in a drawn face: ${alt.length ? alt.map(([bl, a]) => `"${nameOf(bl)}" (${a})`).join(', ') : 'none'} (the set: the hero, 6 of 7)`);
      if (!heroFace) out.push(`PROBLEM spec: the hero "${nameOf(hero)}" is the stock grotesk. Set the hero, the bigger block, in the drawn face: .giant.stencil or .giant.techno in stacked rows, or .soft on a dark sheet; the other block stays the grotesk, set straight.`);
      if (alt.length >= 2 && alt.length === gblocks.length) out.push('PROBLEM spec: every giant block is in a drawn face. The other block stays the grotesk, set straight: the plain one is what the drawn one is measured against.');
    }
    // the name or the code comes back at two more sizes or more (6 of 7)
    const norm = (t) => t.toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (giants.length) {
      let best = { n: 0, t: '' };
      for (const g of giants) {
        const t = norm(g.textContent); if (t.length < 3) continue;
        const seen = new Set();
        for (const el of lines) { if (el === g || g.contains(el) || el.contains(g)) continue; if (norm(el.textContent).includes(t)) seen.add((el.closest('.ghost') ? 'ghost ' : '') + capOf(el).toFixed(0)); }
        if (seen.size > best.n) best = { n: seen.size, t: g.textContent.trim().slice(0, 14) };
      }
      out.push(`check: spec: the name or code comes back at ${best.n} more size${best.n === 1 ? '' : 's'}${best.t ? ` ("${best.t}")` : ''} (the set: 2 or more, 6 of 7)`);
      if (best.n < 2) out.push('PROBLEM spec: neither giant line comes back at two more sizes. Echo the name or the code in the what-it-is line, a turned label, a black box or the fine print.');
    }
    // separators: none of the seven uses a middle dot; round 4 used one on all three sheets
    const dots = lines.filter((el) => !el.closest('.ghost') && /·/.test([...el.childNodes].filter((c) => c.nodeType === 3).map((c) => c.textContent).join('')));
    if (dots.length) out.push(`PROBLEM spec: a middle dot (·) in "${dots[0].textContent.trim().replace(/\s+/g, ' ').slice(0, 24)}"${dots.length > 1 ? ` and ${dots.length - 1} more block${dots.length === 2 ? '' : 's'}` : ''}. Separate with the sheet's own mark (a slash, a colon, a dash or a wide space), never a middle dot.`);
    // the fine print in capitals (5 of 7); one sentence-case paragraph at most
    const lc = [...canvas.querySelectorAll('.fine, .what')].filter((el) => !el.closest('.ghost') && getComputedStyle(el).textTransform !== 'uppercase' && /[a-z]{3}/.test([...el.childNodes].filter((c) => c.nodeType === 3 || !(c.classList && c.classList.contains('unit'))).map((c) => c.textContent).join('')));
    if (lc.length > 1) out.push(`PROBLEM spec: ${lc.length} blocks of small type in sentence case ("${lc[0].textContent.trim().slice(0, 18)}", "${lc[1].textContent.trim().slice(0, 18)}"). The fine print is capitals; one sentence-case paragraph at most (.fine.lc).`);
    // margins: a block near an edge either bleeds off it or stops on the margin. Fitted lines (fit.js) are placed by
    // their ink; type and marks on a panel keep the panel's own inset, so only what stands on the ground is checked
    const near = [];
    const panels = [...canvas.querySelectorAll('.panel')].map((el) => el.getBoundingClientRect());
    const inPanel = (r) => panels.some((q) => r.left >= q.left - 0.5 && r.right <= q.right + 0.5 && r.top >= q.top - 0.5 && r.bottom <= q.bottom + 0.5);
    const blocks = new Set([...texts.filter((el) => !el.closest('.ghost, .fit, .stack')).map((el) => blockOf(el, canvas)), ...canvas.querySelectorAll('ts-dots, ts-grid, ts-tris, ts-brackets, ts-cross')]);
    for (const el of blocks) {
      if (el === canvas || el.closest('.panel') || el.closest('.ghost') || el.closest('.runs')) continue;
      const r = /^TS-/.test(el.tagName) ? el.getBoundingClientRect() : marginBox(el); if (inPanel(r)) continue;
      const d = { left: r.left - cb.left, top: r.top - cb.top, right: cb.right - r.right, bottom: cb.bottom - r.bottom };
      for (const [side, v] of Object.entries(d)) {
        if (v <= 0.5 || v > m + 16) continue;                                         // bleeds or touches the edge, or well clear
        if (Math.abs(v - m) <= 1.5) continue;                                         // on the margin
        near.push(`"${(el.textContent || el.tagName.toLowerCase()).trim().replace(/\s+/g, ' ').slice(0, 18)}" ${v.toFixed(1)} px from the ${side} edge`);
      }
    }
    out.push(`check: spec: margin ${m} px; ${near.length ? near.length + ' block' + (near.length === 1 ? '' : 's') + ' off it' : 'every block near an edge is on it or bleeds'}`);
    // a mark on type: a dot, triangle or plus sitting on a line reads as punctuation or a bullet
    const typeBoxes = [...blocks].filter((el) => el !== canvas && !/^TS-/.test(el.tagName) && !el.closest('.ghost')).map((el) => ({ el, r: typeBox(el) }))
      .concat([...canvas.querySelectorAll('.fit')].filter((el) => !el.closest('.ghost')).map((el) => ({ el, r: inkBox(el) })).filter((b) => b.r));
    for (const mk of canvas.querySelectorAll('ts-dots, ts-grid, ts-tris, ts-cross, .hatch')) {
      if (mk.closest('.ghost')) continue;
      const a = mk.getBoundingClientRect();
      const hit = typeBoxes.find((b) => !b.el.contains(mk) && Math.min(a.right, b.r.right) - Math.max(a.left, b.r.left) > 2 && Math.min(a.bottom, b.r.bottom) - Math.max(a.top, b.r.top) > 2);
      if (hit) out.push(`PROBLEM spec: a ${mk.tagName.toLowerCase()} sits on "${hit.el.textContent.trim().replace(/\s+/g, ' ').slice(0, 20)}". Marks go at the corners of blocks, clear of the type.`);
    }
    for (const n of near.slice(0, 8)) out.push(`PROBLEM spec: ${n}. Put it on the margin (${m} px) or run it off the sheet.`);
    // parts that cross nothing: the set stacks and collides its parts (7 of 7). Every panel, picture window and drawing
    // crosses another of them or a giant block's ink by 24 px or more each way, neither inside the other (a part that
    // only holds its own contents is a cell); a mark sits on a part or a giant block (within 12 px); the leader list
    // and the what-it-is block hang on one (within 26 px). Two panels or windows side by side, edge to edge or on a
    // gutter of 40 px or less, are tiles: round 4's tell. The ghost, the faded ground and the glow are depth, never
    // partners
    const live = (el) => !el.closest('.ghost') && getComputedStyle(el).display !== 'none';
    const whole = (r) => (r.right - r.left) * (r.bottom - r.top) >= 0.85 * W * H;
    const bigs = [...canvas.querySelectorAll('.panel, .window, .lines')].filter(live).filter((el) => !(el.matches('.lines') && el.closest('.panel, .window')))
      .map((el) => ({ el, r: el.getBoundingClientRect() })).filter((q) => !whole(q.r));
    const smalls = [...canvas.querySelectorAll('ts-grid, ts-dots, ts-tris, ts-brackets, .hatch, .leaders, .what')].filter(live)
      .map((el) => ({ el, r: el.matches('.leaders, .what') ? textBox(el) : el.getBoundingClientRect(), tol: el.matches('.leaders, .what') ? 26 : 12 }));
    const mates = bigs.concat(gb.filter((b) => b.k && !b.g.closest('.runs')).map((b) => ({ el: b.g, r: b.k })));
    const span = (a, b) => [Math.min(a.right, b.right) - Math.max(a.left, b.left), Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)];
    const within = (a, b) => a.left >= b.left - 0.5 && a.right <= b.right + 0.5 && a.top >= b.top - 0.5 && a.bottom <= b.bottom + 0.5;
    const crosses = (p, q) => q.el !== p.el && !q.el.contains(p.el) && !p.el.contains(q.el) && Math.min(...span(p.r, q.r)) >= 24 && !within(p.r, q.r) && !within(q.r, p.r);
    const reach = (a, b, t) => Math.max(a.left - b.right, b.left - a.right, a.top - b.bottom, b.top - a.bottom) <= t;
    const aloneBig = bigs.filter((p) => !mates.some((q) => crosses(p, q)));
    const aloneSmall = smalls.filter((p) => !mates.some((q) => q.el !== p.el && !p.el.contains(q.el) && reach(p.r, q.r, p.tol)));
    const tiles = [], boxes = bigs.filter((p) => p.el.matches('.panel, .window'));
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i].r, b = boxes[j].r, [sx, sy] = span(a, b);
      const gx = Math.max(a.left - b.right, b.left - a.right), gy = Math.max(a.top - b.bottom, b.top - a.bottom);
      if ((gx >= -1 && gx <= 40 && sy >= 24) || (gy >= -1 && gy <= 40 && sx >= 24)) tiles.push([boxes[i], boxes[j], Math.max(gx, gy)]);
    }
    const nm = (p) => ((p.el.textContent || '').trim() ? `"${p.el.textContent.trim().replace(/\s+/g, ' ').slice(0, 16)}"` : `a ${p.el.tagName.toLowerCase()}${p.el.className ? '.' + String(p.el.className).trim().split(/\s+/).join('.') : ''}`);
    const nParts = bigs.length + smalls.length, nAlone = aloneBig.length + aloneSmall.length;
    out.push(`check: spec: ${nParts - nAlone} of ${nParts} parts cross or hang on another${nAlone ? '' : ' (every one)'}; ${tiles.length} pair${tiles.length === 1 ? '' : 's'} of panels side by side`);
    if (aloneBig.length) out.push(`PROBLEM spec: ${aloneBig.length} panel${aloneBig.length === 1 ? ', window or drawing crosses' : 's, windows or drawings cross'} nothing: ${aloneBig.slice(0, 5).map(nm).join(', ')}. In 7 of 7 the parts collide: cross it by 24 px or more with another panel, the picture or a giant block (a black box hung half off its corner, a giant block across its edge). A part that only holds its own contents is a cell.`);
    if (aloneSmall.length) out.push(`PROBLEM spec: ${aloneSmall.length} mark${aloneSmall.length === 1 ? ' or block stands' : 's or blocks stand'} alone: ${aloneSmall.slice(0, 5).map(nm).join(', ')}. Set a mark on a panel's corner or a block's; hang the leader list or the what-it-is line on a panel, the picture or a giant block.`);
    for (const [a, b, g] of tiles.slice(0, 4)) out.push(`PROBLEM spec: ${nm(a)} and ${nm(b)} sit side by side ${g <= 1 ? 'edge to edge' : `on a ${g.toFixed(0)} px gutter`}: tiles, which read as a template. Overlap them by 24 px or more, or part them by a zone.`);
    // the accent's share: its panels and fields (its type and marks add a little more)
    if (canvas.classList.contains('field')) out.push('check: spec: the accent is the ground (a field)');
    else {
      let a = 0;
      canvas.querySelectorAll('.panel').forEach((el) => {
        if (el.classList.contains('black') || el.classList.contains('pale')) return;
        const r = el.getBoundingClientRect();
        a += Math.max(0, Math.min(r.right, cb.right) - Math.max(r.left, cb.left)) * Math.max(0, Math.min(r.bottom, cb.bottom) - Math.max(r.top, cb.top));
      });
      out.push(`check: spec: accent panels cover ${(100 * a / (W * H)).toFixed(0)}% of the sheet${canvas.querySelector('print-gradient') ? ', and a glow adds its own' : ''} (the set: 8 to 31% in the accent, its type and marks included)`);
    }
    canvas.querySelectorAll('print-grain').forEach((g) => {
      const p = g.parentElement;
      if (p.classList.contains('panel')) out.push('PROBLEM spec: grain on a panel. Panels are flat; grain goes inside a picture window, over a glow or field, or on the grey ground under the panels.');
      if (p === canvas && canvas.classList.contains('light')) out.push('PROBLEM spec: grain over the whole white sheet. The light sheet is flat; grain goes only inside a picture window.');
      if (p === canvas && !canvas.classList.contains('light')) {
        const after = [...canvas.querySelectorAll('.panel, .giant, .fit, .what, .fine, .mono')].filter((el) => !el.closest('.ghost') && (g.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_PRECEDING));
        if (after.length && canvas.querySelector('.giant.soft') && !canvas.querySelector('.panel')) { out.push('check: spec: the sheet\'s grain runs last, over the soft title and the type, on purpose (the set grains that sheet whole, its title included)'); return; }
        if (after.length) out.push(`PROBLEM spec: the sheet's grain comes after ${after.length} panel${after.length === 1 ? '' : 's'} or block${after.length === 1 ? '' : 's'} of type, so it covers them. Put the <print-grain> right after the ground's picture and ghost, before the panels: panels and type stay flat.`);
      }
    });
    return out;
  }

  /* ---- the kit's own lines, read for this look ---- */
  function reread(lines) {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return lines;
    const cb = canvas.getBoundingClientRect(), W = cb.width, H = cb.height;
    const nodes = [], tw = document.createTreeWalker(canvas, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) if (n.nodeValue.trim() && n.parentElement) nodes.push(n);
    const find = (snip) => { const n = nodes.find((x) => x.nodeValue.trim().startsWith(snip)); return n ? n.parentElement : null; };
    const inside = (k) => k && k.left >= cb.left - 0.5 && k.right <= cb.right + 0.5 && k.top >= cb.top - 0.5 && k.bottom <= cb.bottom + 0.5;
    const out = [];
    for (const line of lines) {
      let g;
      if ((g = line.match(/^PROBLEM text runs off its canvas: "(.*)"$/))) {
        const el = find(g[1]);
        if (el && el.closest('.ghost')) { out.push(`check: spec: the ghost "${g[1].slice(0, 24)}" bleeds off the sheet on purpose (not the kit's "runs off its canvas")`); continue; }
        if (el && el.closest('.runs')) { out.push(`check: spec: the echo row "${g[1].slice(0, 24)}" runs off the sheet on purpose (.runs)`); continue; }
        if (el && turnOf(el) && inside(inkBox(el))) { out.push(`check: spec: the turned line "${g[1].slice(0, 24)}" has its ink inside the sheet (the kit measured its line box, not its capitals)`); continue; }
      } else if ((g = line.match(/^PROBLEM two pieces of type overlap: "(.*)" and "(.*)"$/))) {
        const a = find(g[1]), b = find(g[2]);
        if (a && b && (a.closest('.ghost') || b.closest('.ghost'))) { out.push(`check: spec: "${g[1].slice(0, 20)}" and "${g[2].slice(0, 20)}" overlap, one in the ghost layer, on purpose`); continue; }
        if (a && b && (turnOf(a) || turnOf(b) || a.closest('.fit') || b.closest('.fit'))) {
          const p = inkBox(a), q = inkBox(b);
          if (p && q && !(Math.min(p.right, q.right) - Math.max(p.left, q.left) > 2 && Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top) > 2)) { out.push(`check: spec: "${g[1].slice(0, 20)}" and "${g[2].slice(0, 20)}" do not overlap by their ink (the kit measured a line box)`); continue; }
        }
      } else if ((g = line.match(/^PROBLEM the face "(.*)" is not loaded/))) {
        const f = g[1];
        if ([100, 200, 300, 400, 500, 600, 700, 800, 900].some((w) => document.fonts.check(`${w} 16px "${f}"`) && [...document.fonts].some((ff) => ff.family.replace(/["']/g, '') === f && ff.status === 'loaded'))) { out.push(`check: spec: "${f}" is loaded in the weight the sheet uses (the kit asks for its regular weight)`); continue; }
      } else if ((g = line.match(/^PROBLEM (\d+) type families\./)) && +g[1] <= 4 && document.querySelector('.giant.stencil, .giant.techno')) {
        out.push(`check: spec: ${g[1]} type families: the grotesk, the mono, and the look's own display face for one giant block`); continue;
      } else if ((g = line.match(/^PROBLEM (\d+) type sizes\. Three or four on a poster/))) {
        out.push(`check: spec: the kit counts ${g[1]} font sizes and asks for five at most; this look jumps through 6 to 9 (the sizes line below)`); continue;
      } else if (/^PROBLEM on a poster the smallest type has a cap height/.test(line)) {
        out.push('check: spec: the kit\'s 1.2% floor for small type does not apply: the fine print here is texture at 0.5 to 0.9% (the sizes line below)'); continue;
      } else if ((g = line.match(/^PROBLEM (.+?) covers (\d+)% of the sheet: under 30%/))) {
        const im = [...canvas.querySelectorAll('img')].find((i) => i.getAttribute('src') === g[1]);
        const box = im && (im.closest('.window, .panel, .faded') || im.parentElement);
        if (box) {
          const r = box.getBoundingClientRect(), s = (100 * Math.max(0, Math.min(r.right, cb.right) - Math.max(r.left, cb.left)) * Math.max(0, Math.min(r.bottom, cb.bottom) - Math.max(r.top, cb.top))) / (W * H);
          if (s >= 15) { out.push(`check: spec: ${g[1]}: its art covers ${g[2]}% of the sheet and its box ${s.toFixed(0)}% (the set's pictures take 15 to 45% in a panel or window; the kit's 30% is for a picture that owns the sheet)`); continue; }
          out.push(`PROBLEM spec: ${g[1]}: its box covers ${s.toFixed(0)}% of the sheet. The set's pictures take 15 to 45%, in a panel or a window: make it bigger.`); continue;
        }
      } else if ((g = line.match(/^PROBLEM (.+?): (?:the frame's (?:left|right|top|bottom) edge nicks the art|the art comes within)/))) {
        // the grey sheet's faded photograph is the ground itself: the sheet's edges cut it everywhere, on purpose
        const im = [...canvas.querySelectorAll('.faded img')].find((i) => i.getAttribute('src') === g[1]);
        if (im) { out.push(`check: spec: ${g[1]} is the faded ground: the sheet's edges cut it on purpose (data-bleed on its img says so to the kit)`); continue; }
      } else if ((g = line.match(/^PROBLEM (.+?): the picture's own (left|right|top|bottom) edge is inside its box/))) {
        const im = [...canvas.querySelectorAll('img')].find((i) => i.getAttribute('src') === g[1]);
        if (im) {
          const r = im.getBoundingClientRect(), side = g[2];
          const seg = side === 'bottom' ? [r.left, r.bottom - 1, r.right, r.bottom + 1] : side === 'top' ? [r.left, r.top - 1, r.right, r.top + 1] : side === 'left' ? [r.left - 1, r.top, r.left + 1, r.bottom] : [r.right - 1, r.top, r.right + 1, r.bottom];
          const box = im.parentElement.getBoundingClientRect();
          const vis = [Math.max(seg[0], box.left), Math.max(seg[1], box.top - 1), Math.min(seg[2], box.right), Math.min(seg[3], box.bottom + 1)];
          const over = [...canvas.querySelectorAll('.panel')].some((pn) => !pn.contains(im) && (im.compareDocumentPosition(pn) & Node.DOCUMENT_POSITION_FOLLOWING) && (() => { const q = pn.getBoundingClientRect(); return q.left <= vis[0] + 0.5 && q.right >= vis[2] - 0.5 && q.top <= vis[1] + 0.5 && q.bottom >= vis[3] - 0.5; })());
          if (over) { out.push(`check: spec: ${g[1]}: its own ${side} edge is hidden under a panel`); continue; }
        }
      }
      out.push(line);
    }
    return out;
  }
  if (window.Print) Print.extend((P) => { const base = P.audit; P.audit = () => { let lines = base ? base() : []; try { lines = reread(lines); } catch (e) { lines.push(`PROBLEM spec: reading the kit's checks failed (${e.message})`); } try { return [...lines, ...specAudit()]; } catch (e) { return [...lines, `PROBLEM spec: the spec check itself failed (${e.message})`]; } }; });
})();
