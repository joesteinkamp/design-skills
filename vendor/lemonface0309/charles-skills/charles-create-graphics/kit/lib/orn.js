/* Ornaments, drawn as vectors in the current ink colour.

   <print-orn name="globe" size="64" stroke="1.4"></print-orn>
   <print-orn name="crosshair" kind="ring" size="90"></print-orn>
   <print-barcode value="0427-1967" h="34" bar="1.6"></print-barcode>
   <print-postmark text="BOTANICAL · STUDIES" date="14 MAY" size="150" waves="5"></print-postmark>

   Every ornament takes size (CSS px, the height unless noted), stroke (line weight in CSS px) and inherits `color`.
   A style skill can add its own without touching this file: Print.orn.myMark = (o) => '<svg ...>'. */
(function () {
  const P = window.Print;
  const O = (P.orn = P.orn || {});
  const svg = (w, h, body, extra = '') => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" stroke="currentColor" ${extra}>${body}</svg>`;
  const f = (n) => (+n).toFixed(2);

  // A plus, optionally with a dot, a ring, a double ring (target) or a circle the arms run through (register).
  O.crosshair = (o) => {
    const s = o.size, c = s / 2, sw = o.stroke, k = o.kind || 'plus';
    let b = `<path d="M${c} 0V${s}M0 ${c}H${s}" stroke-width="${sw}"/>`;
    if (k === 'dot') b += `<circle cx="${c}" cy="${c}" r="${f(s * 0.1)}" fill="currentColor" stroke="none"/>`;
    if (k === 'ring' || k === 'register') b += `<circle cx="${c}" cy="${c}" r="${f(s * (k === 'register' ? 0.3 : 0.24))}" stroke-width="${sw}"/>`;
    if (k === 'target') b += `<circle cx="${c}" cy="${c}" r="${f(s * 0.13)}" stroke-width="${sw}"/><circle cx="${c}" cy="${c}" r="${f(s * 0.045)}" stroke-width="${sw}"/>`;
    return svg(s, s, b);
  };

  // A wire globe: an outline, m meridians and p parallels. wide > 1 gives the flattened "world" emblem.
  O.globe = (o) => {
    const h = o.size, wide = o.wide || 1, w = h * wide, sw = o.stroke, cx = w / 2, cy = h / 2, rx = w / 2 - sw / 2, ry = h / 2 - sw / 2;
    const m = o.meridians || 3, p = o.parallels || 3;
    let b = `<ellipse cx="${cx}" cy="${cy}" rx="${f(rx)}" ry="${f(ry)}" stroke-width="${sw}"/>`;
    b += `<path d="M${cx} ${f(cy - ry)}V${f(cy + ry)}" stroke-width="${sw}"/>`;
    for (let i = 1; i < m; i++) b += `<ellipse cx="${cx}" cy="${cy}" rx="${f((rx * i) / m)}" ry="${f(ry)}" stroke-width="${sw}"/>`;
    for (let j = 0; j < p; j++) {
      const t = ((j + 1) / (p + 1)) * 2 - 1, y = cy + t * ry, half = rx * Math.sqrt(1 - t * t);
      if (o.curved) { const sag = t * ry * 0.22; b += `<path d="M${f(cx - half)} ${f(y)}Q${cx} ${f(y + sag * 2)} ${f(cx + half)} ${f(y)}" stroke-width="${sw}"/>`; }
      else b += `<path d="M${f(cx - half)} ${f(y)}H${f(cx + half)}" stroke-width="${sw}"/>`;
    }
    return svg(w, h, b);
  };

  // n linked rings in a row.
  O.rings = (o) => {
    const h = o.size, n = o.n || 2, sw = o.stroke, r = h / 2 - sw / 2, step = r * (o.overlap ? 2 - o.overlap : 1.05), w = 2 * r + step * (n - 1) + sw;
    let b = '';
    for (let i = 0; i < n; i++) b += `<circle cx="${f(r + sw / 2 + i * step)}" cy="${h / 2}" r="${f(r)}" stroke-width="${sw}"/>`;
    return svg(w, h, b);
  };

  // A four-point star with hollowed sides: the small "spark" on his stamps. pinch 0.1 (needle) to 0.4 (plump).
  O.star = (o) => {
    const s = o.size, c = s / 2, k = (o.pinch || 0.16) * c;
    const d = `M${c} 0Q${c + k} ${c - k} ${s} ${c}Q${c + k} ${c + k} ${c} ${s}Q${c - k} ${c + k} 0 ${c}Q${c - k} ${c - k} ${c} 0Z`;
    return svg(s, s, `<path d="${d}" fill="currentColor" stroke="none"/>`);
  };

  O.moon = (o) => {
    const s = o.size, r = s / 2, d = `M${f(r * 1.25)} ${f(r * 0.08)}A${r} ${r} 0 1 0 ${f(r * 1.92)} ${f(r * 1.3)}A${f(r * 0.78)} ${f(r * 0.78)} 0 1 1 ${f(r * 1.25)} ${f(r * 0.08)}Z`;
    return svg(s, s, `<path d="${d}" fill="currentColor" stroke="none"/>`);
  };

  // An arrow. dir: ne, e, n, s, w, se.
  O.arrow = (o) => {
    const s = o.size, sw = o.stroke, m = sw / 2, a = s - m;
    let b = `<path d="M${m} ${a}L${a} ${m}M${f(s * 0.32)} ${m}H${a}V${f(s * 0.68)}" stroke-width="${sw}" stroke-linecap="square"/>`;
    const rot = { ne: 0, e: 45, se: 90, s: 135, w: 225, n: -45 }[o.dir || 'ne'] || 0;
    return svg(s, s, `<g transform="rotate(${rot} ${s / 2} ${s / 2})">${b}</g>`);
  };

  // Corner brackets around a box w x h (size = h; pass w too).
  O.brackets = (o) => {
    const h = o.size, w = o.w || h, l = o.len || Math.min(w, h) * 0.12, sw = o.stroke, m = sw / 2;
    const d = `M${m} ${l}V${m}H${l}M${w - l} ${m}H${w - m}V${l}M${w - m} ${h - l}V${h - m}H${w - l}M${l} ${h - m}H${m}V${h - l}`;
    return svg(w, h, `<path d="${d}" stroke-width="${sw}" stroke-linecap="square"/>`);
  };

  // Slanted bars: the hazard strip or the row of five small slashes.
  O.slashes = (o) => {
    const h = o.size, n = o.n || 5, bar = o.bar || h * 0.42, gap = o.gap || bar * 0.75, lean = h * (o.lean == null ? 0.6 : o.lean), w = n * (bar + gap) - gap + lean;
    let b = '';
    for (let i = 0; i < n; i++) { const x = i * (bar + gap); b += `<path d="M${f(x + lean)} 0H${f(x + lean + bar)}L${f(x + bar)} ${h}H${f(x)}Z" fill="currentColor" stroke="none"/>`; }
    return svg(w, h, b);
  };

  // A grid of dots (cols x rows), size = height.
  O.dots = (o) => {
    const rows = o.rows || 6, cols = o.cols || 6, h = o.size, step = h / rows, w = step * cols, r = o.r || step * 0.16;
    let b = '';
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) b += `<circle cx="${f(step * (x + 0.5))}" cy="${f(step * (y + 0.5))}" r="${f(r)}"/>`;
    return svg(w, h, `<g fill="currentColor" stroke="none">${b}</g>`);
  };

  // Stitch marks: small x marks on a grid, from rows of text ("x.x" = stitch, gap, stitch) or a seeded scatter.
  O.stitch = (o) => {
    let rows = o.pattern ? String(o.pattern).split('/') : null;
    if (!rows) {
      const r = P.rng(o.seed || 5), n = o.rows || 7, m = o.cols || 9; rows = [];
      for (let y = 0; y < n; y++) { let s = ''; for (let x = 0; x < m; x++) { const dx = (x - (m - 1) / 2) / m, dy = (y - (n - 1) / 2) / n; s += r() > 0.25 + (dx * dx + dy * dy) * 3.2 ? 'x' : '.'; } rows.push(s); }
    }
    const n = rows.length, m = Math.max(...rows.map((s) => s.length)), cell = o.size / n, a = cell * 0.3, sw = o.stroke;
    let d = '';
    rows.forEach((s, y) => [...s].forEach((ch, x) => { if (ch !== 'x') return; const cx = cell * (x + 0.5), cy = cell * (y + 0.5); d += `M${f(cx - a)} ${f(cy - a)}L${f(cx + a)} ${f(cy + a)}M${f(cx + a)} ${f(cy - a)}L${f(cx - a)} ${f(cy + a)}`; }));
    return svg(cell * m, o.size, `<path d="${d}" stroke-width="${sw}" stroke-linecap="butt"/>`);
  };

  // A scale bar with ticks; labels go beside it as real type in the page.
  O.scale = (o) => {
    const h = o.size, w = o.w || h * 8, n = o.ticks || 2, sw = o.stroke, y = h / 2;
    let d = `M${sw / 2} ${y}H${w - sw / 2}`;
    for (let i = 0; i <= n; i++) { const x = sw / 2 + ((w - sw) * i) / n; d += `M${f(x)} 0V${h}`; }
    return svg(w, h, `<path d="${d}" stroke-width="${sw}"/>`);
  };

  // An orbit: a circle, a crossing axis pair, a small body on the ring and a dotted path (stamp 06).
  O.orbit = (o) => {
    const s = o.size, c = s / 2, r = s * 0.3, sw = o.stroke;
    let b = `<circle cx="${c}" cy="${c}" r="${f(r)}" stroke-width="${sw}"/><path d="M${c} ${f(s * 0.02)}V${f(s * 0.98)}M0 ${c}H${s}" stroke-width="${sw}"/>`;
    b += `<circle cx="${f(c + r * 0.82)}" cy="${f(c - r * 0.57)}" r="${f(s * 0.03)}" fill="currentColor" stroke="none"/>`;
    b += `<path d="M${f(s * 0.02)} ${f(s * 0.86)}L${f(s * 0.98)} ${f(s * 0.2)}" stroke-width="${sw}" stroke-dasharray="0.01 ${f(sw * 4)}" stroke-linecap="round"/>`;
    return svg(s, s, b);
  };

  class PrintOrn extends HTMLElement {
    upgrade() {
      if (this._done) return; this._done = true;
      const name = this.getAttribute('name'), fn = O[name];
      if (!fn) { console.warn('print-orn: no ornament named ' + name); return; }
      const o = { size: 48, stroke: 1.25 };
      for (const a of this.attributes) { if (a.name === 'name' || a.name === 'class' || a.name === 'style' || a.name.startsWith('data-')) continue; const v = a.value; o[a.name] = v !== '' && !isNaN(v) ? parseFloat(v) : v; }
      this.innerHTML = fn(o);
    }
  }
  customElements.define('print-orn', PrintOrn);

  /* ---- postmark ---------------------------------------------------------------------------------
     A circular date stamp with real type on its ring, and wavy killer lines beside it.
     text (ring, top), text2 (ring, bottom), date (centre; "|" breaks lines), size (ring diameter), waves (0 = none),
     side "right" | "left", font (CSS family), stroke (default 1.5% of the size: a cancellation is struck in thick ink).
     Give it class="ink-worn" so the strike is uneven, rotate it, and let it cross an edge. Never leave the middle
     empty: a ring with no date is an ornament, not a postmark. */
  class PrintPostmark extends HTMLElement {
    upgrade() {
      if (this._done) return; this._done = true;
      const g = (n, d) => (this.hasAttribute(n) ? this.getAttribute(n) : d);
      const s = parseFloat(g('size', 150)), sw = parseFloat(g('stroke', Math.max(1.8, s * 0.015))), r = s / 2 - sw, c = s / 2, waves = parseInt(g('waves', 5), 10);
      const wl = waves ? s * parseFloat(g('wave-len', 1.15)) : 0, side = g('side', 'right'), w = s + wl, ox = side === 'left' ? wl : 0;
      const id = 'pm' + Math.abs(P.hash((this.id || '') + g('text', '') + s));
      const fs = parseFloat(g('font-size', s * 0.082)), rt = r - fs * 1.25, font = g('font', 'inherit');
      const inner = g('inner', '1') !== '0';
      let b = `<circle cx="${ox + c}" cy="${c}" r="${f(r)}" stroke-width="${sw}"/>`;
      if (inner) b += `<circle cx="${ox + c}" cy="${c}" r="${f(r * 0.62)}" stroke-width="${f(sw * 0.8)}"/>`;
      b += `<defs><path id="${id}a" d="M${f(ox + c - rt)} ${c}A${f(rt)} ${f(rt)} 0 0 1 ${f(ox + c + rt)} ${c}"/><path id="${id}b" d="M${f(ox + c - rt - fs * 0.72)} ${c}A${f(rt + fs * 0.72)} ${f(rt + fs * 0.72)} 0 0 0 ${f(ox + c + rt + fs * 0.72)} ${c}"/></defs>`;
      const t = (pid, txt) => `<text font-size="${f(fs)}" letter-spacing="${f(fs * 0.22)}" fill="currentColor" stroke="none" style="font-family:${font};font-weight:${g('weight', 600)}"><textPath href="#${id}${pid}" startOffset="50%" text-anchor="middle">${txt}</textPath></text>`;
      if (g('text', '')) b += t('a', g('text', ''));
      if (g('text2', '')) b += t('b', g('text2', ''));
      const lines = g('date', '').split('|').filter(Boolean), dfs = parseFloat(g('date-size', s * 0.1));
      lines.forEach((ln, i) => { b += `<text x="${ox + c}" y="${f(c + (i - (lines.length - 1) / 2) * dfs * 1.25 + dfs * 0.36)}" text-anchor="middle" font-size="${f(dfs)}" letter-spacing="${f(dfs * 0.12)}" fill="currentColor" stroke="none" style="font-family:${font};font-weight:${g('weight', 500)}">${ln}</text>`; });
      // Killer lines: parallel waves leaving the ring.
      for (let i = 0; i < waves; i++) {
        const y = c + (i - (waves - 1) / 2) * s * 0.105, half = Math.sqrt(Math.max(0, r * r - (y - c) * (y - c)));
        const x0 = side === 'left' ? ox + c - half : ox + c + half, dir = side === 'left' ? -1 : 1, seg = wl / 3.2, amp = s * 0.028;
        let d = `M${f(x0)} ${f(y)}`;
        for (let k = 0; k < 4; k++) { const xa = x0 + dir * seg * (k + 0.5), xb = x0 + dir * seg * (k + 1); d += `Q${f(xa)} ${f(y + (k % 2 ? amp : -amp) * 2)} ${f(xb)} ${f(y)}`; }
        b += `<path d="${d}" stroke-width="${sw}" stroke-linecap="round"/>`;
      }
      this.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${f(w)}" height="${s}" viewBox="0 0 ${f(w)} ${s}" fill="none" stroke="currentColor" overflow="visible">${b}</svg>`;
    }
  }
  customElements.define('print-postmark', PrintPostmark);

  /* ---- barcode ----------------------------------------------------------------------------------
     A real Code 128 (set B) barcode of `value`: it scans. h = bar height, bar = module width in CSS px. */
  const C128 = '212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 221312 231212 112232 122132 122231 113222 123122 123221 223211 221132 221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 212123 212321 232121 111323 131123 131321 112313 132113 132311 211313 231113 231311 112133 112331 132131 113123 113321 133121 313121 211331 231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 314111 221411 431111 111224 111422 121124 121421 141122 141221 112214 112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 214121 412121 111143 111341 131141 114113 114311 411113 411311 113141 114131 311141 411131 211412 211214 211232 2331112'.split(' ');
  P.code128 = function (value) {
    const codes = [104];
    for (const ch of String(value)) { const v = ch.charCodeAt(0) - 32; if (v < 0 || v > 94) throw new Error('print-barcode: Code 128 set B takes printable ASCII only'); codes.push(v); }
    let sum = 104; for (let i = 1; i < codes.length; i++) sum += codes[i] * i;
    codes.push(sum % 103, 106);
    return codes.map((c) => C128[c]).join('');
  };
  /* kind="ean13": the retail and newsstand code, 12 digits and their check digit, with the digits set under the bars
     and an optional 2-digit add-on (a periodical's issue number). Every bar is the real encoding, so it scans; a
     periodical's code starts 977 (the ISSN range). <print-barcode kind="ean13" value="977123456700" addon="07"
     h="58" bar="1.25">: h is the bar height, bar the module width; the box is 140 modules wide with the add-on,
     113 without, and h + 12 modules tall. digits="0" leaves the digits off; font names their face. */
  const EAN_L = '0001101 0011001 0010011 0111101 0100011 0110001 0101111 0111011 0110111 0001011'.split(' ');
  const EAN_G = '0100111 0110011 0011011 0100001 0011101 0111001 0000101 0010001 0001001 0010111'.split(' ');
  const EAN_R = '1110010 1100110 1101100 1000010 1011100 1001110 1010000 1000100 1001000 1110100'.split(' ');
  const EAN_FIRST = 'LLLLLL LLGLGG LLGGLG LLGGGL LGLLGG LGGLLG LGGGLL LGLGLG LGLGGL LGGLGL'.split(' ');
  P.ean13 = function (value, addon) {
    const d = String(value).replace(/[\s-]/g, '').split('').map(Number);
    if ((d.length !== 12 && d.length !== 13) || d.some(Number.isNaN)) throw new Error('print-barcode: an EAN-13 takes 12 digits (the check digit is worked out) or all 13');
    const check = (10 - (d.slice(0, 12).reduce((s, v, i) => s + v * (i % 2 ? 3 : 1), 0) % 10)) % 10;
    if (d.length === 13 && d[12] !== check) throw new Error(`print-barcode: the check digit of ${d.slice(0, 12).join('')} is ${check}, not ${d[12]}`);
    d[12] = check;
    let bits = '101';
    for (let i = 1; i <= 6; i++) bits += (EAN_FIRST[d[0]][i - 1] === 'L' ? EAN_L : EAN_G)[d[i]];
    bits += '01010';
    for (let i = 7; i <= 12; i++) bits += EAN_R[d[i]];
    bits += '101';
    let add = '';
    if (addon != null && addon !== '') {
      const a = String(addon);
      if (!/^\d\d$/.test(a)) throw new Error('print-barcode: the add-on is 2 digits (a periodical\'s issue number)');
      const par = ['LL', 'LG', 'GL', 'GG'][parseInt(a, 10) % 4];
      add = '1011' + (par[0] === 'L' ? EAN_L : EAN_G)[+a[0]] + '01' + (par[1] === 'L' ? EAN_L : EAN_G)[+a[1]];
    }
    return { digits: d.join(''), bits, add };
  };
  function ean13Svg(el, h, m) {
    const addon = el.getAttribute('addon'), { digits, bits, add } = P.ean13(el.getAttribute('value') || '', addon);
    const q0 = 11, gap = 9, guard = 5 * m, addTop = 10.5 * m;       // quiet zone, the gap before the add-on, how far guard bars run on
    const W = (q0 + 95 + (add ? gap + add.length + 5 : 7)) * m, H = h + 12 * m;
    const longer = (i) => i < 3 || (i >= 45 && i < 50) || i >= 92;  // the guard bars: start, centre, end
    let b = '';
    const runs = (code, x0, each) => { for (let i = 0; i < code.length;) { if (code[i] !== '1') { i++; continue; } let j = i; while (j < code.length && code[j] === '1') j++; b += each(x0 + i * m, (j - i) * m, i); i = j; } };
    runs(bits, q0 * m, (x, w, i) => `<rect x="${f(x)}" y="0" width="${f(w)}" height="${f(h + (longer(i) ? guard : 0))}"/>`);
    const ax = (q0 + 95 + gap) * m;
    if (add) runs(add, ax, (x, w) => `<rect x="${f(x)}" y="${f(addTop)}" width="${f(w)}" height="${f(h + guard - addTop)}"/>`);
    let t = '';
    if (el.getAttribute('digits') !== '0') {
      const face = el.getAttribute('font') || "'JetBrains Mono', ui-monospace, monospace";
      const at = (x, y, s) => `<text x="${f(x)}" y="${f(y)}" font-family="${face}" font-weight="500" font-size="${f(10 * m)}" text-anchor="middle" shape-rendering="auto">${s}</text>`;
      const y = h + 9.6 * m;
      t += at(5 * m, y, digits[0]);
      for (let k = 0; k < 6; k++) t += at((q0 + 3 + 7 * k + 3.5) * m, y, digits[1 + k]) + at((q0 + 50 + 7 * k + 3.5) * m, y, digits[7 + k]);
      if (add) t += at(ax + (add.length * m) / 2, 8 * m, addon);
    }
    el.dataset.code = digits + (add ? ' ' + addon : '');
    return { w: W, h: H, body: b + t };
  }
  class PrintBarcode extends HTMLElement {
    upgrade() {
      if (this._done) return; this._done = true;
      const h = parseFloat(this.getAttribute('h') || 34), bar = parseFloat(this.getAttribute('bar') || 1.4);
      if (this.getAttribute('kind') === 'ean13') {
        const e = ean13Svg(this, h, bar), vertical = this.hasAttribute('vertical');
        this.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${f(vertical ? e.h : e.w)}" height="${f(vertical ? e.w : e.h)}" viewBox="0 0 ${f(vertical ? e.h : e.w)} ${f(vertical ? e.w : e.h)}" fill="currentColor" shape-rendering="crispEdges"><g${vertical ? ` transform="rotate(90) translate(0 ${f(-e.h)})"` : ''}>${e.body}</g></svg>`;
        return;
      }
      const widths = P.code128(this.getAttribute('value') || '0000');
      let x = 0, b = '';
      [...widths].forEach((ch, i) => { const w = parseInt(ch, 10) * bar; if (i % 2 === 0) b += `<rect x="${f(x)}" y="0" width="${f(w)}" height="${h}"/>`; x += w; });
      const vertical = this.hasAttribute('vertical');
      this.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${vertical ? h : f(x)}" height="${vertical ? f(x) : h}" viewBox="0 0 ${vertical ? h : f(x)} ${vertical ? f(x) : h}" fill="currentColor" shape-rendering="crispEdges"><g${vertical ? ` transform="rotate(90) translate(0 ${-h})"` : ''}>${b}</g></svg>`;
    }
  }
  customElements.define('print-barcode', PrintBarcode);
})();
