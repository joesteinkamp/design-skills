/* American dynamism: the drawn parts, and the grid check the render prints. Copy it beside piece.html with dyn.css and
   load it after /kit/lib/print.js and /kit/lib/fit.js (which fits the giant type by its ink).

   Drawn parts, in the current colour (set `color` on the element). A sheet has ONE drawing:
     <ad-stripes w h pitch thick d="svg path">   any flat shape drawn as horizontal bars. `from` is the first bar's y;
                                                 solid="y0,y1;y0,y1" prints bands of it solid (solid-fill="#161513");
                                                 back="#colour" stands the shape on that colour, hiding what is behind
     <ad-wave w h cycles stroke>                 a sine wave, cut square at both ends so it meets its axis labels

   The grid check (lines after the kit's own in `print.mjs render`):
     check: grid ...      every .at block's cells, each fitted block's first cap line, last baseline and where its
                          widest line's ink ends, the distinct left edges of text, the gap after a name on its tag
     PROBLEM grid ...     a block off the half-cell, a fitted block that starts or ends off a cell line or runs into
                          the right margin, two text edges that miss each other by a few px, a tag with empty orange
                          after its name */
(() => {
  let uid = 0;
  const svg = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="display:block;overflow:visible">${body}</svg>`;
  const def = (name, draw) => customElements.define(name, class extends HTMLElement {
    connectedCallback() { if (this._done) return; this._done = true; this.innerHTML = draw(this, (k, d) => (this.hasAttribute(k) ? parseFloat(this.getAttribute(k)) : d)); }
  });
  def('ad-stripes', (el, n) => {
    const w = n('w', 400), h = n('h', 200), pitch = n('pitch', 15), thick = n('thick', 7), id = `adc${uid++}`;
    let bars = ''; for (let y = n('from', 0); y < h; y += pitch) bars += `<rect x="0" y="${y}" width="${w}" height="${thick}"/>`;
    const solid = (el.getAttribute('solid') || '').split(';').filter(Boolean).map((s) => { const [a, b] = s.split(',').map(Number); return `<rect x="0" y="${a}" width="${w}" height="${b - a}" fill="${el.getAttribute('solid-fill') || 'currentColor'}"/>`; }).join('');
    const back = el.getAttribute('back') ? `<path d="${el.getAttribute('d')}" fill="${el.getAttribute('back')}"/>` : '';
    return svg(w, h, `<clipPath id="${id}"><path d="${el.getAttribute('d')}"/></clipPath>${back}<g clip-path="url(#${id})" fill="currentColor">${bars}${solid}</g>`);
  });
  def('ad-wave', (el, n) => {
    const w = n('w', 900), h = n('h', 180), cyc = n('cycles', 1), sw = n('stroke', 16), a = h / 2 - sw / 2, id = `adw${uid++}`;
    let d = ''; for (let i = -20; i <= 420; i++) { const x = (w * i) / 400; d += `${i > -20 ? 'L' : 'M'}${x.toFixed(2)} ${(h / 2 - a * Math.sin((2 * Math.PI * cyc * i) / 400)).toFixed(2)}`; }
    return svg(w, h, `<clipPath id="${id}"><rect width="${w}" height="${h}"/></clipPath><path clip-path="url(#${id})" d="${d}" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linejoin="round"/>`);
  });

  /* ---- the grid check ---- */
  function gridAudit() {
    const out = [], canvas = document.querySelector('print-canvas'); if (!canvas) return out;
    const cb = canvas.getBoundingClientRect(), u = parseFloat(getComputedStyle(canvas).getPropertyValue('--u')) || 45, pad = parseFloat(getComputedStyle(canvas).getPropertyValue('--pad')) || 14;
    const cells = (px) => px / u, f2 = (v) => v.toFixed(2).replace(/\.?0+$/, '');
    const off = (v, step) => Math.abs(v / step - Math.round(v / step)) * step;      // px away from the nearest multiple of `step`
    const W = cb.width, H = cb.height;
    if (off(W, u) > 0.5 || off(H, u) > 0.5) out.push(`PROBLEM grid: the sheet is ${f2(cells(W))} x ${f2(cells(H))} cells. It must be a whole number of ${u} px cells each way (24 x 32 at 1080 x 1440): change the rows, never the cell.`);
    // 1. blocks placed by cells
    const at = [...canvas.querySelectorAll('.at')], bad = [];
    for (const el of at) {
      const cs = getComputedStyle(el), v = ['--x', '--y', '--w', '--h'].map((k) => parseFloat(cs.getPropertyValue(k)));
      if (v.some((n) => Number.isNaN(n))) { bad.push(`<${el.tagName.toLowerCase()} class="${el.className}"> has no --x, --y, --w or --h`); continue; }
      if (v.some((n) => Math.abs(n * 2 - Math.round(n * 2)) > 0.001)) bad.push(`<${el.tagName.toLowerCase()} class="${el.className}"> at ${v.join(', ')}: whole and half cells only`);
      const r = el.getBoundingClientRect();
      if (r.left < cb.left + u - 0.5 && r.right > cb.left + 1 && r.width < W - 1) bad.push(`<${el.tagName.toLowerCase()} class="${el.className}"> starts inside the left margin (the margin is one cell; a band that bleeds takes the sheet's whole width)`);
      if (r.right > cb.right - u + 0.5 && r.left < cb.right - 1 && r.width < W - 1) bad.push(`<${el.tagName.toLowerCase()} class="${el.className}"> ends inside the right margin`);
    }
    out.push(`check: grid: ${at.length} block${at.length === 1 ? '' : 's'} placed by cells${bad.length ? '' : ', all on the half-cell'}`);
    for (const b of bad) out.push(`PROBLEM grid: ${b}`);
    // 2. fitted type: where its capitals start and its last baseline falls, in cells
    let fit = {}; try { fit = JSON.parse(document.documentElement.dataset.fit || '{}'); } catch (e) { /* no fitted type */ }
    const fitted = [...canvas.querySelectorAll('.stack')].map((el) => [el, el.id]).concat([...document.querySelectorAll('.fit')].map((el, i) => [el, el.id || `fit${i}`]));
    for (const [el, id] of fitted) {
      const v = fit[id]; if (!v) continue;
      const rows = Array.isArray(v) ? v : [v], top = rows[0].base - rows[0].cap, base = rows[rows.length - 1].base;
      const giant = rows[0].cap >= 2 * u, centred = el.dataset.mid != null || el.dataset.baseof != null;   // a line centred in a panel is held by the panel's own cells
      const ends = Math.max(...rows.map((r) => (r.right == null ? -Infinity : r.right)));                // where the widest line's ink ends
      out.push(`check: grid: fitted ${Array.isArray(v) ? 'stack' : 'line'} "${id}": capitals ${f2(cells(rows[0].cap))} cells tall (${rows[0].cap} px at size ${rows[0].size}), top on line ${f2(cells(top))}, last baseline on line ${f2(cells(base))}${rows[0].track != null ? `, tracking ${rows.map((r) => r.track).join(' and ')} em` : ''}${Number.isFinite(ends) ? `, ink ends at x = ${f2(ends)} (the right margin is at ${f2(W - u)})` : ''}`);
      // sized: one size set on the stack, or on every one of its lines (grotesk lines), so the capitals' top is placed too
      const sized = el.dataset.size != null || (el.classList.contains('stack') && [...el.children].filter((c) => c.tagName !== 'I').every((c) => c.dataset.size != null)), to = (v) => f2(Math.round(v / u) * u - v);   // px to the nearest cell line, signed
      if (giant && !centred && ends > W - u + 1) out.push(`PROBLEM grid: the giant type "${id}" runs ${f2(ends - (W - u))} px into the right margin (its ink ends at ${f2(ends)} px). ${sized ? 'Make its capitals half a cell shorter (a smaller data-size), or break its lines again.' : 'Narrow its data-w to the 22 cells between the margins.'}`);
      if (giant && !centred && sized && off(top, u) > 1) out.push(`PROBLEM grid: the giant type "${id}" starts ${f2(off(top, u))} px off a cell line (its capitals' top is at ${f2(top)} px). Move data-y by ${to(top)} px.`);
      if (giant && !centred && sized && off(top, u) <= 1 && off(base, u) > 1) out.push(`PROBLEM grid: the giant type "${id}" ends ${f2(off(base, u))} px off a cell line (its last baseline is at ${f2(base)} px). Change data-size until its capitals are a whole number of half-cells tall, so capitals plus gaps add up to whole cells.`);
      if (giant && !centred && !sized && off(base, u) > 1) out.push(`PROBLEM grid: the giant line "${id}" is sized by its width, so its baseline is what sits on the grid, and it is ${f2(off(base, u))} px off a cell line (at ${f2(base)} px). Move data-y by ${to(base)} px.`);
      if (Array.isArray(v) && rows.length > 1 && new Set(rows.map((r) => r.size)).size > 1) out.push(`PROBLEM grid: the lines of "${id}" are ${rows.map((r) => r.size).join(' and ')} px: a giant headline's lines share one size (data-size on the stack).`);
    }
    // 3. text edges: every left edge of small text shares one x, or stands a clear column apart
    const edges = [];
    const ink = (el) => { const r = document.createRange(); r.selectNodeContents(el); const rs = [...r.getClientRects()].filter((q) => q.width > 1); if (!rs.length) return null; return { left: Math.min(...rs.map((q) => q.left)) - cb.left, right: Math.max(...rs.map((q) => q.right)) - cb.left }; };
    canvas.querySelectorAll('.mo, .nm').forEach((el) => { if (el.closest('.fit, .stack, .dim') || el.classList.contains('end') || el.querySelector('.mo, .nm')) return; const k = ink(el); if (k) edges.push({ x: k.left - Math.min(0, parseFloat(getComputedStyle(el).marginLeft) || 0), text: el.textContent.trim().slice(0, 22) }); });   // a negative margin is dyn.css pulling a name's side bearing back, so its ink starts where its box would
    edges.sort((p, q) => p.x - q.x);
    const groups = []; for (const e of edges) { const g = groups[groups.length - 1]; if (g && e.x - g.x <= 0.75) g.n.push(e.text); else groups.push({ x: e.x, n: [e.text] }); }
    if (groups.length) out.push(`check: grid: text starts at x = ${groups.map((g) => `${f2(g.x)} (${g.n.length})`).join(', ')}`);
    for (let i = 1; i < groups.length; i++) { const d = groups[i].x - groups[i - 1].x; if (d > 0.75 && d < u / 2) out.push(`PROBLEM grid: "${groups[i - 1].n[0]}" starts at ${f2(groups[i - 1].x)} px and "${groups[i].n[0]}" at ${f2(groups[i].x)} px: ${f2(d)} px apart reads as a miss. Put both on one edge (a cell line + --pad), or a whole cell apart.`); }
    // 4. the name plate: its name fills it
    canvas.querySelectorAll('.tag').forEach((el) => {
      const k = ink(el); if (!k) return; const r = el.getBoundingClientRect(), gap = r.right - cb.left - k.right, lead = k.left - (r.left - cb.left);
      const need = k.right - k.left + 2 * lead, down = Math.floor((need / u) * 2) / 2;      // the half-cell width that leaves as much after the name as before it
      const want = down * u - lead - (k.right - k.left) >= lead - 3 ? down : down + 0.5;
      out.push(`check: grid: name plate: ${f2(lead)} px before the name, ${f2(gap)} px after it`);
      if (gap > pad + u / 2 + 1) out.push(`PROBLEM grid: ${f2(gap)} px of empty tag after the name against ${f2(lead)} px before it: the name looks jammed to one side. Set the tag's --w to ${want}.`);
      if (gap < lead - 3) out.push(`PROBLEM grid: the name ends ${f2(gap)} px from its tag's edge, nearer than it starts (${f2(lead)} px). Set the tag's --w to ${want}.`);
    });
    return out;
  }
  // The grid lines are appended to the kit's own; a fault in this check never costs the render its other lines.
  if (window.Print) Print.extend((P) => { const base = P.audit; P.audit = () => { const lines = base ? base() : []; try { return [...lines, ...gridAudit()]; } catch (e) { return [...lines, `PROBLEM grid: the grid check itself failed (${e.message})`]; } }; });
})();
