/* The stamp as an object: perforated paper, singly or as a sheet of several (a pair, a strip, a block of four).

   <print-stamp w="430" h="646" perf="27" hole="0.58" paper="#F3EAD9" shadow="soft"> ...content... </print-stamp>
   <print-stamp w="876" h="646" cols="2" perf="27"> <print-cell>...</print-cell> <print-cell>...</print-cell> </print-stamp>

   w, h     outer size of the paper in CSS px (the whole sheet when cols/rows are set)
   perf     the pitch asked for; each edge then takes the nearest pitch that fits a whole number of holes
   hole     hole diameter as a share of the pitch (0.5 to 0.62)
   round    0 = crisp flat teeth, 1 = soft wavy scallops (default 0.25)
   corner   "tooth" (a full tooth of paper at each corner) or "hole" (a hole centred on the corner, like a sheet-torn stamp)
   paper    paper colour; seed, age (0..1) and paper-specks tune its texture
   shadow   "soft" (light grounds), "none" (black and saturated grounds, where his stamps sit flat), "lift" (a little more air)
   cols, rows  a sheet: gutters of full round holes with a hairline slit between neighbours
   kind     how the stamp was separated from its sheet: "comb" (perforated, the default), "serpentine" (the wavy die-cut
            of a self-adhesive stamp: no holes, a wave of the pitch's length), "imperf" (no perforations: cut apart with
            scissors, edges a little out of true). serpentine and imperf are for single stamps.
   jitter   0..1: how far each hole wanders from its place (real perforating pins are not machine-even). Default 0.5.
   tear     0..2: how ragged the torn paper of each tooth is (default 1; 0 is a clean vector circle).
   offset   "dx dy" in px: the printing sits off centre between the perforations by this much, as almost every real
            stamp does. Default "0 0"; 2 to 7 px reads as real, over 10 px as a printing error. */
(function () {
  const P = window.Print;
  const num = (el, name, def) => (el.hasAttribute(name) ? parseFloat(el.getAttribute(name)) : def);

  // Hole centres along one edge, laid out stamp by stamp: each of the `cells` stamps along the edge gets a whole number
  // of pitches, with a hole centred on every stamp corner. So a gutter's holes are in step with the edges, and where
  // two gutters cross (or a gutter meets an edge) there is exactly one hole, as on a real sheet. corner "tooth" leaves
  // out the two holes at the sheet's own corners, which then end in a full tooth of paper.
  function along(len, pitch, corner, cells) {
    const cell = len / cells, n = Math.max(2, Math.round(cell / pitch)), p = cell / n, xs = [];
    for (let k = 0; k <= n * cells; k++) { if (corner !== 'hole' && (k === 0 || k === n * cells)) continue; xs.push(k * p); }
    return { p, xs, n };
  }

  // A stamp with no holes: the wavy die-cut of a self-adhesive stamp, or an imperforate stamp cut out with scissors.
  function cutMask(w, h, o) {
    let pts = [];
    if (o.kind === 'serpentine') {
      // a wave whose length is the pitch; each edge takes a whole number of waves, and the corners are square
      const A = Math.max(1.6, o.perf * 0.15), edge = (len) => { const n = Math.max(3, Math.round(len / o.perf)); return { n, p: len / n }; };
      const tx = edge(w), sy = edge(h), step = 3;
      const wave = (u, p) => A * (0.5 - 0.5 * Math.cos((2 * Math.PI * u) / p));
      for (let x = 0; x <= w; x += step) pts.push([x, wave(x, tx.p)]);
      for (let y = 0; y <= h; y += step) pts.push([w - wave(y, sy.p), y]);
      for (let x = w; x >= 0; x -= step) pts.push([x, h - wave(x, tx.p)]);
      for (let y = h; y >= 0; y -= step) pts.push([wave(y, sy.p), y]);
    } else {
      // scissors: four straight cuts, each a little out of true, the corners not quite square
      let sd = (o.seed || 7) * 7919 + 104729; const rnd = () => { sd = (sd * 9301 + 49297) % 233280; return sd / 233280 - 0.5; };
      const k = Math.min(w, h) * 0.006;
      pts = [[rnd() * k, rnd() * k], [w + rnd() * k, rnd() * k], [w + rnd() * k, h + rnd() * k], [rnd() * k, h + rnd() * k]];
    }
    const d = 'M' + pts.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join('L') + 'Z';
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><path d="${d}" fill="#000"/></svg>`;
    const fake = { p: o.perf, xs: [], n: Math.round(Math.min(w, h) / o.perf) };
    return { url: 'data:image/svg+xml;utf8,' + encodeURIComponent(svg), top: fake, side: fake, r: 0, gut: { xs: [], ys: [] } };
  }

  P.stampMask = function (w, h, o) {
    if (o.kind === 'serpentine' || o.kind === 'imperf') return cutMask(w, h, o);
    const top = along(w, o.perf, o.corner, o.cols), side = along(h, o.perf, o.corner, o.rows);
    const r = (Math.min(top.p, side.p) * o.hole) / 2;
    // each pin of a perforating comb sits a little off its place and wears a little differently
    let pin = (o.seed || 7) * 9301 + 49297;
    const rnd = () => { pin = (pin * 9301 + 49297) % 233280; return pin / 233280 - 0.5; };
    const J = o.jitter ?? 0.5, p0 = Math.min(top.p, side.p);
    const hole = (cx, cy, rr) => `<circle cx="${(cx + rnd() * J * 0.12 * p0).toFixed(2)}" cy="${(cy + rnd() * J * 0.1 * p0).toFixed(2)}" r="${(rr * (1 + rnd() * J * 0.12)).toFixed(2)}"/>`;
    let holes = '';
    for (const x of top.xs) holes += hole(x, 0, r) + hole(x, h, r);
    for (const y of side.xs) holes += hole(0, y, r) + hole(w, y, r);
    const gut = { xs: [], ys: [] };
    const rg = r * 0.92;
    for (let c = 1; c < o.cols; c++) { const gx = (w * c) / o.cols; gut.xs.push(gx); for (const y of side.xs) holes += hole(gx, y, rg); }
    for (let q = 1; q < o.rows; q++) { const gy = (h * q) / o.rows; gut.ys.push(gy); for (const x of top.xs) holes += hole(x, gy, rg); }
    // Blur then threshold rounds the tooth corners (round 0.25) all the way to a wavy scallop (round 1).
    const sd = (o.round * r * 0.55).toFixed(2);
    const pad = Math.ceil(r + 4);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">` +
      `<defs><filter id="f" x="-${pad}" y="-${pad}" width="${w + pad * 2}" height="${h + pad * 2}" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">` +
      // torn fibres: the paper at each tooth is pulled apart, not punched by a vector circle
      `<feTurbulence type="fractalNoise" baseFrequency="0.45" numOctaves="2" seed="${o.seed || 7}" result="n"/>` +
      `<feDisplacementMap in="SourceGraphic" in2="n" scale="${(Math.max(1.1, r * 0.24) * (o.tear ?? 1)).toFixed(2)}" xChannelSelector="R" yChannelSelector="G" result="t"/>` +
      `<feGaussianBlur in="t" stdDeviation="${sd}"/><feComponentTransfer><feFuncA type="linear" slope="14" intercept="-6.5"/></feComponentTransfer></filter>` +
      `<mask id="m" maskUnits="userSpaceOnUse" x="-${pad}" y="-${pad}" width="${w + pad * 2}" height="${h + pad * 2}"><rect x="-${pad}" y="-${pad}" width="${w + pad * 2}" height="${h + pad * 2}" fill="#fff"/><g fill="#000">${holes}</g></mask></defs>` +
      `<g filter="url(#f)"><rect x="0" y="0" width="${w}" height="${h}" fill="#000" mask="url(#m)"/></g></svg>`;
    return { url: 'data:image/svg+xml;utf8,' + encodeURIComponent(svg), top, side, r, gut };
  };

  class PrintStamp extends HTMLElement {
    upgrade() {
      if (this._done) return; this._done = true;
      const w = num(this, 'w', 430), h = num(this, 'h', 646);
      const o = { perf: num(this, 'perf', 27), hole: num(this, 'hole', 0.58), round: num(this, 'round', 0.25),
        corner: this.getAttribute('corner') || 'tooth', cols: num(this, 'cols', 1), rows: num(this, 'rows', 1),
        kind: this.getAttribute('kind') || 'comb', jitter: num(this, 'jitter', 0.5), tear: num(this, 'tear', 1), seed: P.hash(this.id || 'stamp') % 997 + 1 };
      if (o.kind !== 'comb' && (o.cols > 1 || o.rows > 1)) { console.warn('print-stamp: kind="' + o.kind + '" is for single stamps; a sheet stays perforated'); o.kind = 'comb'; }
      const paper = this.getAttribute('paper') || '#F3EAD9';
      const seed = num(this, 'seed', P.hash(this.id || this.getAttribute('paper') || 'stamp') % 9973);
      const m = P.stampMask(w, h, o);
      this.style.width = w + 'px'; this.style.height = h + 'px';
      const shadow = document.createElement('div'); shadow.className = 'ps-shadow ps-shadow-' + (this.getAttribute('shadow') || 'soft');
      const sheet = document.createElement('div'); sheet.className = 'ps-paper';
      sheet.style.webkitMaskImage = sheet.style.maskImage = `url("${m.url}")`;
      const tex = P.paperCanvas(w, h, { color: paper, seed, age: num(this, 'age', 0), specks: num(this, 'paper-specks', 1),
        cloud: num(this, 'paper-cloud', 1), mottle: num(this, 'paper-mottle', 1), fibre: num(this, 'paper-fibre', 1) });
      tex.className = 'ps-tex';
      // The slit between se-tenant neighbours: a hairline where the paper will tear.
      const d = P.dpr(), ctx = tex.getContext('2d');
      const slit = (x0, y0, x1, y1) => {
        ctx.strokeStyle = 'rgba(70,48,26,0.22)'; ctx.lineWidth = 0.7 * d; ctx.beginPath(); ctx.moveTo(x0 * d, y0 * d); ctx.lineTo(x1 * d, y1 * d); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,252,244,0.35)'; ctx.lineWidth = 0.6 * d; ctx.beginPath(); ctx.moveTo((x0 + (y0 === y1 ? 0 : 0.8)) * d, (y0 + (y0 === y1 ? 0.8 : 0)) * d); ctx.lineTo((x1 + (y0 === y1 ? 0 : 0.8)) * d, (y1 + (y0 === y1 ? 0.8 : 0)) * d); ctx.stroke();
      };
      m.gut.xs.forEach((gx) => slit(gx, 0, gx, h)); m.gut.ys.forEach((gy) => slit(0, gy, w, gy));
      const body = document.createElement('div'); body.className = 'ps-body';
      const off = (this.getAttribute('offset') || '').trim().split(/[\s,]+/).map(parseFloat);
      // moved with inset, not a transform: a transform would make the printed layer its own group, and the pictures'
      // multiply would stop reaching the paper
      if (off.length === 2 && off.every(isFinite) && (off[0] || off[1])) { body.style.inset = `${off[1]}px ${-off[0]}px ${-off[1]}px ${off[0]}px`; this.dataset.offset = off.join(' '); }
      this.dataset.kind = o.kind;
      while (this.firstChild) body.appendChild(this.firstChild);
      // Cells of a sheet: place each <print-cell> on its stamp.
      const cells = [...body.children].filter((c) => c.tagName === 'PRINT-CELL');
      const cw = w / o.cols, ch = h / o.rows;
      cells.forEach((c, i) => { c.style.left = (i % o.cols) * cw + 'px'; c.style.top = Math.floor(i / o.cols) * ch + 'px'; c.style.width = cw + 'px'; c.style.height = ch + 'px'; });
      sheet.appendChild(tex); sheet.appendChild(body); shadow.appendChild(sheet); this.appendChild(shadow);
      this.dataset.pitchX = m.top.p.toFixed(2); this.dataset.pitchY = m.side.p.toFixed(2);
      this.dataset.teethX = m.top.n * o.cols; this.dataset.teethY = m.side.n * o.rows;
    }
  }
  customElements.define('print-stamp', PrintStamp);
  customElements.define('print-cell', class extends HTMLElement {});
})();
