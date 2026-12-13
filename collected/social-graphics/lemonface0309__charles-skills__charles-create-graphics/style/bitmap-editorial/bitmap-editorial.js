/* Bitmap editorial: the drawn parts. Copy it beside piece.html with bitmap-editorial.css and load it after
   /kit/lib/print.js and /kit/lib/fit.js.

   <be-grid kind="paper" cell="90" marks="2">            graph paper over the whole sheet: square cells of `cell` px,
                                                          a small + on every `marks`-th crossing (0 = none)
   <be-grid kind="module" cols="4" rows="4" margin="34" pair="10">
                                                          a module grid: outer margin, cols x rows fields, every inner
                                                          line drawn twice `pair` px apart (the gutter)
   <be-grid kind="parts" xs="0.2,0.6,0.8" ys="0.2,0.4,0.6,0.8">
                                                          single hairlines edge to edge at those shares of the sheet
   Every kind takes `color` (default var(--rule)), `w` (line width in px, default 1.25), `dash` (a dash pattern in
   px, "14 4 2 4" for dash-dot; none by default) and `blend` (multiply by default: the lines show on the paper and the
   picture's lights and sink into its ink; "normal" with a light `color` over a dark full-bleed photograph). It goes
   right AFTER the picture, so the lines run unbroken across the picture and through the small type, which prints
   over them. (`clear` cuts lines round boxes: never in this look, his lines run through his type.)

   <be-wear w="620" h="300" share="0.06" scratch="2" seed="3">   wear: toner speckle, one or two pixels each, dense
                                                          in patches and absent elsewhere, covering `share` of the box
                                                          (headline 0.04 to 0.12; the whole sheet 0.006 to 0.015), and
                                                          `scratch` single thin scratches, each at its own angle, that
                                                          waver, break and fray. Over a headline: exactly over its box,
                                                          the two inside one <div class="worn"> (white, multiplied: the
                                                          dust shows only in the ink). Over the whole sheet: on its
                                                          own after the small type, in the paper's colour, so a few
                                                          letters of the small type break too
   <be-bloom w="520" h="520" a="0.8" seed="9">              white light made of grain, screened over a tinted picture
                                                          or wash behind the subject
   <be-grain amount="12" size="1.5" seed="5">              the fine grain over the whole sheet, type and picture
                                                          included: the LAST child of print-canvas. amount: how dark
                                                          a grain gets, in levels of 255; size: one grain's CSS px
   All three draw once, at the sheet's 2x render size. */
(() => {
  const num = (el, k, d) => (el.hasAttribute(k) ? parseFloat(el.getAttribute(k)) : d);
  const rand = (seed) => () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const sheet = (el) => el.closest('print-canvas');
  const size = (el) => { const c = sheet(el); return [num(c, 'w', 1080), num(c, 'h', 1350)]; };
  const snap = (v, lw) => Math.round(v) + (Math.round(lw * 2) % 2 ? 0.25 : 0);   // crisp at 2x

  customElements.define('be-grid', class extends HTMLElement {
    connectedCallback() {
      if (this._done) return; this._done = true;
      const [W, H] = size(this), kind = this.getAttribute('kind') || 'paper', lw = num(this, 'w', 1.25);
      const col = this.getAttribute('color') || 'var(--rule)';
      const xs = [], ys = [], marks = [];
      if (kind === 'paper') {
        const c = num(this, 'cell', 90), m = num(this, 'marks', 2), ox = num(this, 'ox', (W % c) / 2), oy = num(this, 'oy', (H % c) / 2);
        for (let x = ox, i = 0; x <= W; x += c, i++) { xs.push(x); for (let y = oy, j = 0; y <= H; y += c, j++) if (m && i % m === 0 && j % m === 0) marks.push([x, y]); }
        for (let y = oy; y <= H; y += c) ys.push(y);
      } else if (kind === 'module') {
        const cols = num(this, 'cols', 4), rows = num(this, 'rows', 4), mg = num(this, 'margin', 34), p = num(this, 'pair', 10);
        const fw = (W - 2 * mg) / cols, fh = (H - 2 * mg) / rows;
        for (let i = 0; i <= cols; i++) { const x = mg + fw * i; if (i === 0 || i === cols) xs.push(x); else xs.push(x - p / 2, x + p / 2); }
        for (let j = 0; j <= rows; j++) { const y = mg + fh * j; if (j === 0 || j === rows) ys.push(y); else ys.push(y - p / 2, y + p / 2); }
      } else {
        (this.getAttribute('xs') || '').split(',').filter(Boolean).forEach((s) => xs.push(parseFloat(s) * W));
        (this.getAttribute('ys') || '').split(',').filter(Boolean).forEach((s) => ys.push(parseFloat(s) * H));
      }
      // clear="x,y,w,h; ..." : the lines stop short of these boxes (a block of small type plus its cap height all
      // round), so no line runs through or along small type
      const clear = (this.getAttribute('clear') || '').split(';').map((t) => t.split(',').map(Number)).filter((b) => b.length === 4 && b.every(isFinite));
      const runs = (fixed, lo, hi, vertical) => {
        let cuts = clear.filter(([bx, by, bw, bh]) => vertical ? fixed >= bx && fixed <= bx + bw : fixed >= by && fixed <= by + bh)
          .map(([bx, by, bw, bh]) => vertical ? [by, by + bh] : [bx, bx + bw]).sort((a, b) => a[0] - b[0]);
        const out = []; let at = lo;
        for (const [a, b] of cuts) { if (a > at) out.push([at, a]); at = Math.max(at, b); }
        if (at < hi) out.push([at, hi]);
        return out;
      };
      const inside = (x, y) => clear.some(([bx, by, bw, bh]) => x >= bx - 6 && x <= bx + bw + 6 && y >= by - 6 && y <= by + bh + 6);
      const ln = [
        ...xs.flatMap((x) => runs(x, 0, H, true).map(([a, b]) => `<line x1="${snap(x, lw)}" y1="${a}" x2="${snap(x, lw)}" y2="${b}"/>`)),
        ...ys.flatMap((y) => runs(y, 0, W, false).map(([a, b]) => `<line x1="${a}" y1="${snap(y, lw)}" x2="${b}" y2="${snap(y, lw)}"/>`)),
        ...marks.filter(([x, y]) => !inside(x, y)).map(([x, y]) => `<path d="M${x - 6} ${y}H${x + 6}M${x} ${y - 6}V${y + 6}" stroke-width="${lw * 1.6}"/>`),
      ].join('');
      const dash = this.getAttribute('dash'), blend = this.getAttribute('blend') || 'multiply';
      this.style.cssText += `;position:absolute;left:0;top:0;width:${W}px;height:${H}px;pointer-events:none;color:${col};mix-blend-mode:${blend}`;
      this.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="display:block"><g stroke="currentColor" stroke-width="${lw}" fill="none" shape-rendering="crispEdges"${dash ? ` stroke-dasharray="${dash}"` : ''}>${ln}</g></svg>`;
    }
  });

  // value noise in 0..1, smooth at the scale of `cell` px: where the wear gathers and where it leaves the ink alone
  const vnoise = (r, w, h, cell) => {
    const gw = Math.ceil(w / cell) + 2, gh = Math.ceil(h / cell) + 2, g = new Float32Array(gw * gh).map(() => r());
    return (x, y) => {
      const fx = x / cell, fy = y / cell, ix = Math.floor(fx), iy = Math.floor(fy), tx = fx - ix, ty = fy - iy;
      const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty), at = (i, j) => g[Math.min(gh - 1, j) * gw + Math.min(gw - 1, i)];
      return (at(ix, iy) * (1 - sx) + at(ix + 1, iy) * sx) * (1 - sy) + (at(ix, iy + 1) * (1 - sx) + at(ix + 1, iy + 1) * sx) * sy;
    };
  };

  customElements.define('be-wear', class extends HTMLElement {
    connectedCallback() {
      if (this._done) return; this._done = true;
      const w = num(this, 'w', 600), h = num(this, 'h', 300), share = num(this, 'share', 0.04), ns = num(this, 'scratch', 2);
      const r = rand(num(this, 'seed', 3) * 7919 + 1), d = Math.max(2, window.devicePixelRatio || 2);
      const W = Math.round(w * d), H = Math.round(h * d);
      const c = document.createElement('canvas'); c.width = W; c.height = H;
      c.style.cssText = `display:block;width:${w}px;height:${h}px`;
      const x = c.getContext('2d');
      // inside <div class="worn"> (multiplied) the wear is pure white, so it shows the paper; on its own it is the
      // paper's colour, laid over whatever is under it (the sheet-wide wear that breaks the small type)
      const col = this.getAttribute('color') || (this.closest('.worn') ? '#FFFFFF'
        : (getComputedStyle(this).getPropertyValue('--paper').trim() || '#FBFBFA'));
      const rgb = (() => { const t = document.createElement('canvas').getContext('2d'); t.fillStyle = col; const v = t.fillStyle;
        return v.startsWith('#') ? [1, 3, 5].map((i) => parseInt(v.slice(i, i + 2), 16)) : (v.match(/\d+/g) || [251, 251, 250]).slice(0, 3).map(Number); })();
      // dust: toner speckle, one or two device pixels each, dense where the noise gathers it and absent elsewhere,
      // plus a few bigger flecks; `share` is the share of the box it covers
      const img = x.createImageData(W, H), px = img.data, big = vnoise(r, W, H, 90 * d), small = vnoise(r, W, H, 14 * d);
      for (let j = 0, q = 0; j < H; j++) for (let i = 0; i < W; i++, q += 4) {
        const dens = Math.pow(0.35 * big(i, j) + 0.65 * small(i, j), 3) * 4.2;          // mean about 1, patchy
        if (r() < share * dens) { px[q] = rgb[0]; px[q + 1] = rgb[1]; px[q + 2] = rgb[2]; px[q + 3] = 255; }
      }
      x.putImageData(img, 0, 0);
      x.fillStyle = col; x.strokeStyle = col; x.scale(d, d);
      const flecks = Math.round(share * w * h / 900);
      for (let i = 0; i < flecks; i++) { const rad = 0.6 + r() * 1.3; x.beginPath(); x.ellipse(r() * w, r() * h, rad, rad * (0.4 + r() * 0.6), r() * 3.14, 0, 6.2832); x.fill(); }
      // scratches: single thin lines that run most of the box, each at its own small angle (never parallel), waver,
      // break into dashes and fray into short whiskers here and there
      for (let i = 0; i < ns; i++) {
        const span = w * (0.6 + r() * 0.4), x0 = r() * (w - span), y0 = h * (0.12 + r() * 0.76);
        const ang = (r() - 0.5) * 0.28 + (i % 2 ? 0.05 : -0.05), ph = [r() * 6.28, r() * 6.28], amp = 0.5 + r() * 1.4;
        const yAt = (xx) => { const f = (xx - x0) / span; return y0 + Math.tan(ang) * (xx - x0 - span / 2) + amp * (Math.sin(f * 7 + ph[0]) + 0.4 * Math.sin(f * 31 + ph[1])); };
        let t = x0, on = r() < 0.85;
        while (t < x0 + span) {
          const len = on ? 30 + r() * 220 : 2 + r() * 18, t2 = Math.min(x0 + span, t + len);
          if (on) {
            x.lineWidth = 0.35 + r() * 0.55; x.globalAlpha = 0.7 + r() * 0.3; x.beginPath();
            for (let xx = t; xx <= t2; xx += 3) xx === t ? x.moveTo(xx, yAt(xx)) : x.lineTo(xx, yAt(xx));
            x.stroke();
            if (r() < 0.45) {                                     // a whisker frays off the scratch
              const fx = t + r() * (t2 - t), fl = 6 + r() * 26, fa = ang + (r() - 0.5) * 0.6;
              x.lineWidth = 0.3 + r() * 0.3; x.beginPath(); x.moveTo(fx, yAt(fx)); x.lineTo(fx + Math.cos(fa) * fl, yAt(fx) + Math.sin(fa) * fl); x.stroke();
            }
          }
          t = t2; on = !on;
        }
        x.globalAlpha = 1;
      }
      this.style.cssText += `;position:absolute;width:${w}px;height:${h}px;pointer-events:none`;
      this.appendChild(c);
    }
  });

  // <be-bloom w h a seed>: white light behind the subject, made of grain (never a smooth gradient): brightest in its
  // middle, falling off to nothing, broken by clumps and specks. Screened over a tinted picture or wash
  customElements.define('be-bloom', class extends HTMLElement {
    connectedCallback() {
      if (this._done) return; this._done = true;
      const w = num(this, 'w', 500), h = num(this, 'h', 500), a = num(this, 'a', 0.8), r = rand(num(this, 'seed', 9) * 6151 + 3);
      const d = Math.max(2, window.devicePixelRatio || 2), W = Math.round(w * d), H = Math.round(h * d);
      const c = document.createElement('canvas'); c.width = W; c.height = H; c.style.cssText = `display:block;width:${w}px;height:${h}px`;
      const x = c.getContext('2d'), img = x.createImageData(W, H), px = img.data, clump = vnoise(r, W, H, 26 * d), fine = vnoise(r, W, H, 3 * d);
      for (let j = 0, q = 0; j < H; j++) for (let i = 0; i < W; i++, q += 4) {
        const dx = (i / W - 0.5) * 2, dy = (j / H - 0.5) * 2, rr = Math.sqrt(dx * dx + dy * dy);
        const fall = Math.max(0, 1 - rr), f = fall * fall * (3 - 2 * fall);
        const g = 0.45 + 0.55 * clump(i, j) * (0.6 + 0.8 * fine(i, j)) + (r() - 0.5) * 0.5;
        const v = Math.max(0, Math.min(1, a * f * g * 1.25));
        px[q] = px[q + 1] = px[q + 2] = 255; px[q + 3] = Math.round(v * 255);
      }
      x.putImageData(img, 0, 0);
      this.style.cssText += `;position:absolute;width:${w}px;height:${h}px;pointer-events:none;mix-blend-mode:screen`;
      this.appendChild(c);
    }
  });

  customElements.define('be-grain', class extends HTMLElement {
    connectedCallback() {
      if (this._done) return; this._done = true;
      const [W, H] = size(this), k = num(this, 'amount', 12), g = num(this, 'size', 1.5), r = rand(num(this, 'seed', 5) * 104729 + 7);
      const d = Math.max(2, window.devicePixelRatio || 2), cw = Math.round(W * d), ch = Math.round(H * d);
      const sw = Math.ceil(W / g), sh = Math.ceil(H / g);                // one grain per `size` CSS px, then smoothed up
      const small = document.createElement('canvas'); small.width = sw; small.height = sh;
      const sx = small.getContext('2d'), img = sx.createImageData(sw, sh), px = img.data;
      const gauss = () => { let u = 0; for (let i = 0; i < 4; i++) u += r(); return (u - 2) * 1.732; };
      for (let i = 0, q = 0; i < sw * sh; i++, q += 4) {
        const v = 255 - k * Math.max(0, gauss());        // darkening only: on paper it shows, on black it vanishes
        px[q] = px[q + 1] = px[q + 2] = v; px[q + 3] = 255;
      }
      sx.putImageData(img, 0, 0);
      const c = document.createElement('canvas'); c.width = cw; c.height = ch;
      c.style.cssText = `display:block;width:${W}px;height:${H}px`;
      const x = c.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
      x.drawImage(small, 0, 0, sw * g * d, sh * g * d);
      this.style.cssText += `;position:absolute;left:0;top:0;width:${W}px;height:${H}px;pointer-events:none;mix-blend-mode:multiply`;
      this.appendChild(c);
    }
  });
  // .smear and .halo (bitmap-editorial.css) point at these filters. smear: the glyph dragged sideways, the drag made
  // of grain (sprayed, never an even blur), with the sharp letter faintly over it. glow: the tint's light round each
  // letter, also made of grain. The glow's colour is the sheet's --bloom or --tint.
  const addFilters = () => {
    if (document.getElementById('be-filters')) return;
    const cv = document.querySelector('print-canvas'), cs = cv ? getComputedStyle(cv) : null;
    const glow = (cs && (cs.getPropertyValue('--bloom').trim() || cs.getPropertyValue('--tint').trim())) || '#AED8D9';
    const grain = (id, freq, seed) => `<feTurbulence type="fractalNoise" baseFrequency="${freq}" numOctaves="2" seed="${seed}" result="n${id}"/>`
      + `<feColorMatrix in="n${id}" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  4.2 0 0 0 -1.6" result="m${id}"/>`;
    const f = document.createElement('div'); f.id = 'be-filters';
    f.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    f.innerHTML = '<svg width="0" height="0">'
      + '<filter id="be-smear" x="-25%" y="-15%" width="150%" height="130%" color-interpolation-filters="sRGB">'
      + '<feGaussianBlur in="SourceGraphic" stdDeviation="10 0.8" result="drag"/>' + grain('a', 0.75, 4)
      + '<feComposite in="drag" in2="ma" operator="in" result="gdrag"/>'
      + '<feGaussianBlur in="SourceGraphic" stdDeviation="2.4 0.5" result="soft"/>' + grain('b', 1.1, 7)
      + '<feComposite in="soft" in2="mb" operator="in" result="gsoft"/>'
      + '<feComponentTransfer in="SourceGraphic" result="core"><feFuncA type="linear" slope="0.6"/></feComponentTransfer>'
      + '<feMerge><feMergeNode in="gdrag"/><feMergeNode in="gsoft"/><feMergeNode in="core"/></feMerge></filter>'
      + '<filter id="be-glow" x="-15%" y="-25%" width="130%" height="150%" color-interpolation-filters="sRGB">'
      + '<feMorphology in="SourceAlpha" operator="dilate" radius="1.6" result="fat"/>'
      + '<feGaussianBlur in="fat" stdDeviation="4.5" result="blur"/>' + grain('c', 0.9, 11)
      + '<feComposite in="blur" in2="mc" operator="in" result="gblur"/>'
      + `<feFlood flood-color="${glow}" result="col"/><feComposite in="col" in2="gblur" operator="in" result="halo"/>`
      + '<feMerge><feMergeNode in="halo"/><feMergeNode in="halo"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
      + '</svg>';
    document.body.appendChild(f);
  };
  // the filters read the sheet's colours, so they wait for the page
  if (document.readyState !== 'loading') addFilters(); else document.addEventListener('DOMContentLoaded', addFilters);
})();
