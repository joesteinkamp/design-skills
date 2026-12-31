/* Motion blur sports poster: the components, with Martian Mono at width 112.5% (the set's wide, squared mono) and
   Geist (grotesk), the set's two voices.

   Sports micrographics: the components. A piece loads this after /kit/lib/print.js, as style.js in its own folder.

   Every component is a <print-orn name="mg-..."> drawn in the current colour from DATA: a dial shows the value you
   give it, a globe is turned to the latitude and longitude you give it, a pool has the lanes you count. Nothing here
   is fixed art, so nothing can be dropped in as decoration: a component with no number to show has no attributes to
   fill. The lettering inside a component is part of the mark (the kit's audit does not count it as set type).

   Sizes are CSS px on the canvas. `size` is the component's height unless its line says otherwise; `w` its width;
   `stroke` the line weight (1.25, times <html data-mg-weight>); `font` the size of its lettering. Lists are
   separated by | (or , for numbers).

   INSTRUMENTS  mg-dial      a clock or gauge face: value min max [ticks major start sweep arc solid]
                mg-faces     a row of small faces, one hand each: values max [labels solid frame]
                mg-ring      type set round a ring, a figure in its middle: text [value unit start]
                mg-angle     a protractor: deg [also max ticks]
                mg-polar     values round a circle: values [mode=rays|curve from rings]
                mg-globe     an upright wire globe turned to a place's meridian: lat lon [mark=1 step]
   CHARTS       mg-bars      one bar a value, one of them solid: values [min max hl labels labels2 rowlabels mode]
                mg-wave      a curve on an axis: data | fn=sine|fly|pedal|pulse [cycles at]
                mg-ruler     a scale with a marker on it: min max step major [at unit vertical]
                mg-count     n cells, k of them solid: n k [shape=box|dot|bar|slash labels]: never as a meter (the
                             set's meters are hatching: mg-hatch; a row of square cells was caught twice)
                mg-phases    a line of stages, one current: labels at [mode=line|list] (list: round markers)
   PLANS        mg-venue     a plan drawn to scale: kind=pool|velodrome|piste|track|court [lane at ...]
                mg-pose      a figure as joints and links (a diagram): points links. Never a pictogram
                mg-figure    a pictogram: a FILLED figure from 11 joints, tapered limbs: joints [tool]
   LETTERING    mg-kv        keys left, values right, on one measure: rows w [head lead=dots|none]
                mg-lines     a solid block of mono lines: lines [w]
                mg-table     a ruled table: rows w [head split]
                mg-label     one word or code: text [shape=none|pill|box|tag|pilltag|brackets|parens|cells unit]
                mg-matrix    scoreboard lettering in dots: text [off]
   MARKS        mg-reticle   a tracking frame: w size [tag cross ticks=1]
                mg-leader    a line from a point in the picture to its label: dx dy run [mark=square]
                mg-arrow     a heading: deg
                mg-star      rays: n
                mg-plus      a field of registration crosses: cols rows [mark]
                mg-hatch     a hatched zone: w size
   The kit's own <print-barcode> (a Code 128 that scans) and <print-orn name="brackets"> complete the set.

   Also here: the numeral (<div class="numeral" data-text="42" data-ink-h="330">, sized and placed by its INK, so its
   edges sit exactly on the margin) and the ink for light marks on a photograph (.mg). */
(function () {
  const P = window.Print, O = (P.orn = P.orn || {});
  const MONO = "'Martian Mono', ui-monospace, monospace";
  const f = (n) => String(Math.round(n * 100) / 100);
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const list = (v) => (v == null ? [] : String(v).split('|').map((s) => s.trim()));
  const nums = (v) => (v == null ? [] : String(v).split(/[|,]/).map((s) => parseFloat(s)).filter((n) => !isNaN(n)));
  const rad = (d) => (d * Math.PI) / 180;
  const pol = (cx, cy, r, deg) => [cx + r * Math.cos(rad(deg)), cy + r * Math.sin(rad(deg))];
  let uid = 0;
  const svg = (w, h, body, extra = '') => `<svg xmlns="http://www.w3.org/2000/svg" width="${f(w)}" height="${f(h)}" viewBox="0 0 ${f(w)} ${f(h)}" fill="none" stroke="currentColor" overflow="visible" ${extra}>${body}</svg>`;

  /* ---- lettering inside a component, measured, so blocks close on both edges ----
     Martian Mono by default. <html data-mg-face="grot"> sets every part of the piece in Geist capitals instead (a
     second piece of a set, so the pieces do not share one small face). */
  const GROT = "'Geist', 'Helvetica Neue', Arial, sans-serif";
  const grot = () => document.documentElement.dataset.mgFace === 'grot';
  const fam = () => (grot() ? GROT : MONO);
  const metr = {};
  let mctx = null;
  const KWS = [[56, 'ultra-condensed'], [69, 'extra-condensed'], [81, 'condensed'], [94, 'semi-condensed'], [106, 'normal'], [119, 'semi-expanded'], [1e9, 'expanded']];
  function advance(wdth) {                      // one character's advance in Martian Mono, in em, at a width of the face
    if (!metr[wdth]) {
      const s = document.createElement('span');
      s.style.cssText = `position:absolute;left:-9999px;top:0;visibility:hidden;white-space:pre;font:500 200px ${MONO};font-stretch:${wdth}%`;
      s.textContent = 'MMMMMMMMMM'; document.body.appendChild(s);
      metr[wdth] = s.getBoundingClientRect().width / 2000 || 0.6; s.remove();
    }
    return metr[wdth];
  }
  let CAP = 0.80;                               // the face's cap height, in em (Martian Mono 0.80, Geist 0.71)
  const LS = () => (grot() ? 0.045 : 0);        // capitals in a grotesk are let out a little
  const tw = (s, size, wdth = 112.5, ls = 0, weight = 500) => {
    s = String(s);
    if (!grot()) return s.length * size * (advance(wdth) + ls) - size * ls;
    mctx = mctx || document.createElement('canvas').getContext('2d');
    mctx.font = `${Math.min(900, weight + 100)} 100px ${GROT}`; mctx.fontStretch = KWS.find((k) => wdth < k[0])[1]; mctx.letterSpacing = '0px';
    return (mctx.measureText(s).width * size) / 100 + (s.length - 1) * size * (ls + LS());
  };
  const txt = (x, y, s, o = {}) => {
    const { size = 12, weight = 500, wdth = 112.5, anchor = 'start', ls = 0, rot = 0, extra = '' } = o;
    const g = grot(), w = g ? Math.min(900, weight + 100) : weight, sp = ls + LS();
    // an end- or middle-anchored line carries its last letter's spacing: take it back so the ink ends on the edge
    const dx = sp && anchor !== 'start' ? ` dx="${f((anchor === 'end' ? 1 : 0.5) * sp * size)}"` : '';
    return `<text x="${f(x)}" y="${f(y)}"${extra.includes('dx=') ? '' : dx} font-size="${f(size)}" text-anchor="${anchor}" fill="currentColor" stroke="none" xml:space="preserve"${rot ? ` transform="rotate(${rot} ${f(x)} ${f(y)})"` : ''} style="font-family:${fam()};font-weight:${w};font-stretch:${wdth}%;letter-spacing:${sp}em;white-space:pre${g ? ';font-variant-numeric:tabular-nums lining-nums' : ''}" ${extra}>${esc(s)}</text>`;
  };
  // a solid shape with something knocked out of it, so the photograph shows through the knocked-out part
  const knock = (solid, holes) => { const id = `mgk${++uid}`; return `<mask id="${id}" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><g fill="#fff" stroke="none">${solid}</g><g fill="#000" stroke="#000">${holes}</g></mask><rect x="-2000" y="-2000" width="6000" height="6000" fill="currentColor" stroke="none" mask="url(#${id})"/>`; };

  // a group with round holes cut in it, so an open marker shows the photograph, not the lines under it
  const holed = (body, holes) => { if (!holes.length) return body; const id = `mgo${++uid}`; return `<mask id="${id}" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><rect x="-2000" y="-2000" width="6000" height="6000" fill="#fff" stroke="none"/>${holes.map(([x, y, r]) => `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="#000" stroke="none"/>`).join('')}</mask><g mask="url(#${id})">${body}</g>`; };

  /* ---- instruments ---- */

  // A clock or gauge face. size = diameter. value on min..max; sweep 360 is a clock (a pace clock: max 60), 270 a gauge.
  // arc="1" strikes the ring from min to the value; solid="1" is a filled face with its marks knocked out.
  O['mg-dial'] = (o) => {
    const s = o.size, sw = o.stroke, c = s / 2, r = c - sw / 2;
    const n = o.ticks ?? 60, major = o.major ?? 5, min = o.min ?? 0, max = o.max ?? 60, start = o.start ?? -90, sweep = o.sweep ?? 360;
    const a = (v) => start + sweep * ((v - min) / (max - min));
    let marks = '';
    const last = sweep >= 360 ? n - 1 : n;
    for (let i = 0; i <= last; i++) {
      const big = i % major === 0, d = start + (sweep * i) / n, r1 = r - s * 0.05, r0 = r1 - s * (big ? 0.085 : 0.035);
      const [x0, y0] = pol(c, c, r0, d), [x1, y1] = pol(c, c, r1, d);
      marks += `<path d="M${f(x0)} ${f(y0)}L${f(x1)} ${f(y1)}" stroke-width="${f(big ? sw * 1.3 : sw * 0.8)}"/>`;
    }
    let hand = '';
    if (o.value != null) {
      const d = a(o.value), [hx, hy] = pol(c, c, r * 0.74, d), [tx, ty] = pol(c, c, r * 0.2, d + 180);
      hand = `<path d="M${f(tx)} ${f(ty)}L${f(hx)} ${f(hy)}" stroke-width="${f(sw * 1.7)}" stroke-linecap="round"/><circle cx="${f(c)}" cy="${f(c)}" r="${f(Math.max(sw * 1.6, s * 0.03))}" fill="currentColor" stroke="none"/>`;
    }
    let arc = '';
    if (o.arc && o.value != null) {
      const ra = r - s * 0.2, d0 = start, d1 = a(o.value), [x0, y0] = pol(c, c, ra, d0), [x1, y1] = pol(c, c, ra, d1);
      arc = `<path d="M${f(x0)} ${f(y0)}A${f(ra)} ${f(ra)} 0 ${d1 - d0 > 180 ? 1 : 0} 1 ${f(x1)} ${f(y1)}" stroke-width="${f(sw * 2.6)}"/>`;
    }
    if (o.solid) return svg(s, s, knock(`<circle cx="${f(c)}" cy="${f(c)}" r="${f(c)}"/>`, marks + arc + hand.replace(/currentColor/g, '#000')));
    const ring = sweep >= 360 ? `<circle cx="${f(c)}" cy="${f(c)}" r="${f(r)}" stroke-width="${sw}"/>`
      : (() => { const [x0, y0] = pol(c, c, r, start), [x1, y1] = pol(c, c, r, start + sweep); return `<path d="M${f(x0)} ${f(y0)}A${f(r)} ${f(r)} 0 ${sweep > 180 ? 1 : 0} 1 ${f(x1)} ${f(y1)}" stroke-width="${sw}"/>`; })();
    return svg(s, s, ring + marks + arc + hand);
  };

  // A row of small faces with one hand each (a lap's seconds, a split, a heading). size = one face; values on 0..max.
  // frame="1" boxes each face; solid="3" (or "last") fills that cell and knocks its face out. labels sit under them.
  O['mg-faces'] = (o) => {
    const v = nums(o.values), n = v.length, s = o.size, sw = o.stroke, gap = o.gap ?? s * 0.14, max = o.max ?? 60;
    const labels = list(o.labels), fs = o.font ?? Math.max(8, s * 0.2), solid = o.solid === 'last' ? n : +o.solid || 0;
    const frame = o.frame != null ? !!o.frame : true;
    let b = '';
    v.forEach((val, i) => {
      const x = i * (s + gap), c = s / 2, r = frame ? s * 0.41 : s / 2 - sw / 2, d = -90 + 360 * (val / max);
      const [hx, hy] = pol(x + c, c, r * 0.72, d);
      const face = `<circle cx="${f(x + c)}" cy="${f(c)}" r="${f(r)}" stroke-width="${sw}"/>`;
      const hand = `<path d="M${f(x + c)} ${f(c)}L${f(hx)} ${f(hy)}" stroke-width="${f(sw * 1.5)}" stroke-linecap="round"/>`;
      if (i + 1 === solid) b += knock(`<rect x="${f(x)}" y="0" width="${f(s)}" height="${f(s)}"/>`, `<circle cx="${f(x + c)}" cy="${f(c)}" r="${f(r)}" stroke="none"/>`) + hand;
      else b += (frame ? `<rect x="${f(x + sw / 2)}" y="${f(sw / 2)}" width="${f(s - sw)}" height="${f(s - sw)}" stroke-width="${sw}"/>` : '') + face + hand;
      if (labels[i]) b += txt(x + c, s + fs * 1.45, labels[i], { size: fs, anchor: 'middle' });
    });
    return svg(n * s + (n - 1) * gap, s + (labels.length ? fs * 1.75 : 0), b);
  };

  // Type set round a ring. size = diameter. text runs once round, clockwise from `start` degrees (0 = top); a figure
  // and its unit sit in the middle.
  O['mg-ring'] = (o) => {
    const s = o.size, sw = o.stroke, c = s / 2, fs = o.font ?? s * 0.058, id = `mgr${++uid}`;
    const rt = c - sw - fs * 1.32, start = (o.start ?? 0) - 90;                      // the baseline's radius
    const [x0, y0] = pol(c, c, rt, start), [xm, ym] = pol(c, c, rt, start + 180);
    const len = 2 * Math.PI * rt, text = String(o.text || '');
    let b = `<circle cx="${f(c)}" cy="${f(c)}" r="${f(c - sw / 2)}" stroke-width="${sw}"/><circle cx="${f(c)}" cy="${f(c)}" r="${f(rt - fs * 0.62)}" stroke-width="${f(sw * 0.8)}"/>`;
    b += `<defs><path id="${id}" d="M${f(x0)} ${f(y0)}A${f(rt)} ${f(rt)} 0 1 1 ${f(xm)} ${f(ym)}A${f(rt)} ${f(rt)} 0 1 1 ${f(x0)} ${f(y0)}"/></defs>`;
    b += `<text font-size="${f(fs)}" fill="currentColor" stroke="none" xml:space="preserve" style="font-family:${fam()};font-weight:${o.weight ?? 500};font-stretch:${o.wdth ?? 112.5}%;white-space:pre"><textPath href="#${id}" textLength="${f(len - fs * 0.5)}" lengthAdjust="spacing">${esc(text)}</textPath></text>`;
    if (o.value != null) {
      const vs = o.vfont ?? s * 0.27, us = o.ufont ?? fs * 1.05, has = o.unit != null && o.unit !== '';
      b += txt(c, c + vs * CAP / 2 - (has ? us * 0.75 : 0), o.value, { size: vs, weight: 800, wdth: o.vwdth ?? 87.5, anchor: 'middle', ls: -0.02 });
      if (has) b += txt(c, c + vs * CAP / 2 + us * 0.95, o.unit, { size: us, weight: 500, anchor: 'middle', ls: 0.06 });
    }
    return svg(s, s, b);
  };

  // A protractor: a base line, a ray at `deg`, the arc between them with a tick every 10 degrees. size = the radius.
  // also="12" draws a second, broken ray at that angle (the straights beside the bends).
  O['mg-angle'] = (o) => {
    const R = o.size, sw = o.stroke, deg = o.deg ?? 42, max = o.max ?? 90, w = R * 1.04, h = R * Math.sin(rad(Math.min(90, max))) + sw * 2, cy = h - sw, ra = R * 0.62;
    let b = `<path d="M0 ${f(cy)}H${f(w)}" stroke-width="${sw}"/>`;
    const [rx, ry] = pol(0, cy, R, -deg);
    b += `<path d="M0 ${f(cy)}L${f(rx)} ${f(ry)}" stroke-width="${f(sw * 1.7)}" stroke-linecap="round"/>`;
    const [ax, ay] = pol(0, cy, ra, -deg);
    b += `<path d="M${f(ra)} ${f(cy)}A${f(ra)} ${f(ra)} 0 0 0 ${f(ax)} ${f(ay)}" stroke-width="${f(sw * 2.4)}"/>`;
    if (o.also != null) { const [sx, sy] = pol(0, cy, R, -o.also); b += `<path d="M0 ${f(cy)}L${f(sx)} ${f(sy)}" stroke-width="${f(sw)}" stroke-dasharray="${f(sw * 3)} ${f(sw * 2.4)}"/>`; }
    for (let d = 0; d <= max; d += o.ticks ?? 10) {
      const big = d % 30 === 0, [x0, y0] = pol(0, cy, R * (big ? 0.86 : 0.92), -d), [x1, y1] = pol(0, cy, R, -d);
      b += `<path d="M${f(x0)} ${f(y0)}L${f(x1)} ${f(y1)}" stroke-width="${f(sw * (big ? 1.2 : 0.8))}"/>`;
    }
    const [e0x, e0y] = pol(0, cy, R, 0), [e1x, e1y] = pol(0, cy, R, -max);
    b += `<path d="M${f(e0x)} ${f(e0y)}A${f(R)} ${f(R)} 0 0 0 ${f(e1x)} ${f(e1y)}" stroke-width="${f(sw * 0.8)}"/>`;
    b += `<circle cx="0" cy="${f(cy)}" r="${f(sw * 2.2)}" fill="currentColor" stroke="none"/>`;
    return svg(w, h, b);
  };

  // Values round a circle (a force round a crank, a wind by bearing). size = diameter. values are 0..1, the first at
  // the top, clockwise. mode="rays" draws one ray a value; "curve" joins their ends.
  O['mg-polar'] = (o) => {
    let v = nums(o.values); const s = o.size, sw = o.stroke, c = s / 2, R = c - sw, r0 = R * (o.from ?? 0.16), mode = o.mode || 'rays';
    if (!v.length && o.fn === 'pedal') { v = []; for (let i = 0; i < 48; i++) { const t = (i / 48) * 2 * Math.PI; v.push(0.2 + 0.8 * Math.pow(Math.abs(Math.sin(t - 0.12)), 1.35)); } }   // two legs: a peak on each downstroke
    const n = v.length; let b = '';
    for (let k = 1; k <= (o.rings ?? 2); k++) b += `<circle cx="${f(c)}" cy="${f(c)}" r="${f(r0 + ((R - r0) * k) / (o.rings ?? 2))}" stroke-width="${f(sw * 0.7)}"${k < (o.rings ?? 2) ? ` stroke-dasharray="${f(sw * 1.2)} ${f(sw * 3)}"` : ''}/>`;
    b += `<path d="M${f(c)} ${f(c - R - sw * 3)}V${f(c + R + sw * 3)}M${f(c - R - sw * 3)} ${f(c)}H${f(c + R + sw * 3)}" stroke-width="${f(sw * 0.7)}"/>`;
    if (mode === 'curve') {
      const pts = v.map((val, i) => pol(c, c, r0 + (R - r0) * val, -90 + (360 * i) / n));
      b += `<path d="M${pts.map((p) => `${f(p[0])} ${f(p[1])}`).join('L')}Z" stroke-width="${f(sw * 1.7)}" stroke-linejoin="round"/>`;
    } else v.forEach((val, i) => { const d = -90 + (360 * i) / n, [x0, y0] = pol(c, c, r0, d), [x1, y1] = pol(c, c, r0 + (R - r0) * val, d); b += `<path d="M${f(x0)} ${f(y0)}L${f(x1)} ${f(y1)}" stroke-width="${f(sw * 1.3)}"/>`; });
    b += `<circle cx="${f(c)}" cy="${f(c)}" r="${f(sw * 2)}" fill="currentColor" stroke="none"/>`;
    return svg(s, s, b);
  };

  // A wire globe standing upright (its axis vertical, as the set's globes stand), turned in longitude so the place's
  // meridian faces you: lat lon. No pin unless mark="1" (the set's globes carry none). size = diameter.
  O['mg-globe'] = (o) => {
    const s = o.size, sw = o.stroke, c = s / 2, R = c - sw / 2, lat = o.lat ?? 0, lon = o.lon ?? 0;
    const p0 = rad(o.clat ?? 0), l0 = rad(o.clon ?? lon);
    const proj = (la, lo) => { const p = rad(la), l = rad(lo) - l0, cc = Math.sin(p0) * Math.sin(p) + Math.cos(p0) * Math.cos(p) * Math.cos(l); return [c + R * Math.cos(p) * Math.sin(l), c - R * (Math.cos(p0) * Math.sin(p) - Math.sin(p0) * Math.cos(p) * Math.cos(l)), cc]; };
    const line = (pts) => { let d = '', pen = false; for (const [x, y, v] of pts) { if (v < 0) { pen = false; continue; } d += `${pen ? 'L' : 'M'}${f(x)} ${f(y)}`; pen = true; } return d; };
    let d = '';
    for (let lo = -180; lo < 180; lo += o.step ?? 30) { const pts = []; for (let la = -90; la <= 90; la += 5) pts.push(proj(la, lo)); d += line(pts); }
    for (let la = -60; la <= 60; la += o.step ?? 30) { const pts = []; for (let lo = -180; lo <= 180; lo += 5) pts.push(proj(la, lo)); d += line(pts); }
    const [mx, my] = proj(lat, lon);
    let b = `<circle cx="${f(c)}" cy="${f(c)}" r="${f(R)}" stroke-width="${sw}"/><path d="${d}" stroke-width="${f(sw * 0.8)}"/>`;
    if (o.mark === '1' || o.mark === 1) b += `<circle cx="${f(mx)}" cy="${f(my)}" r="${f(s * 0.028)}" fill="currentColor" stroke="none"/>`;
    return svg(s, s, b);
  };

  /* ---- charts ---- */

  // One bar a value. size = height. hl="3" fills that bar; the others are outlines. mode: bar, pill, stem.
  // labels sit under the bars, labels2 in a second row under those, and rowlabels="LANE|SEED" names the two rows at
  // their left, outside the chart's width.
  O['mg-bars'] = (o) => {
    const v = nums(o.values), n = v.length, h = o.size, sw = o.stroke, w = o.w ?? n * h * 0.3, labels = list(o.labels), labels2 = list(o.labels2), fs = o.font ?? 9;
    const min = o.min ?? 0, max = o.max ?? Math.max(...v), mode = o.mode || 'bar', hl = +o.hl || 0, pitch = w / n, bw = pitch * (1 - (o.gap ?? 0.34));
    const top = o.top ? fs * 1.5 : 0, H = h - top;
    let b = `<path d="M0 ${f(h - sw / 2)}H${f(w)}" stroke-width="${sw}"/>`;
    v.forEach((val, i) => {
      const bh = Math.max(sw * 2, (H - sw * 3) * ((val - min) / (max - min))), x = i * pitch + (pitch - bw) / 2, y = h - sw * 2.5 - bh, on = i + 1 === hl;
      if (mode === 'stem') b += `<path d="M${f(x + bw / 2)} ${f(h - sw)}V${f(y)}" stroke-width="${f(sw * 1.2)}"/><circle cx="${f(x + bw / 2)}" cy="${f(y)}" r="${f(Math.min(bw / 2, sw * 2.6))}" ${on ? 'fill="currentColor" stroke="none"' : `stroke-width="${sw}"`}/>`;
      else b += `<rect x="${f(x + sw / 2)}" y="${f(y)}" width="${f(bw - sw)}" height="${f(bh)}" rx="${mode === 'pill' ? f((bw - sw) / 2) : 0}" ${on ? 'fill="currentColor" stroke="none"' : `stroke-width="${sw}"`}/>`;
      if (o.top) b += txt(x + bw / 2, y - fs * 0.5, o.top === 1 ? val : list(o.top)[i] ?? '', { size: fs, anchor: 'middle' });
      if (labels[i]) b += txt(x + bw / 2, h + fs * 1.45, labels[i], { size: fs, anchor: 'middle' });
      if (labels2[i]) b += txt(x + bw / 2, h + fs * 2.95, labels2[i], { size: fs, anchor: 'middle', weight: on ? 800 : 500 });
    });
    list(o.rowlabels).forEach((r, k) => { if (r) b += txt(-fs * 0.9, h + fs * (1.45 + 1.5 * k), r, { size: fs, anchor: 'end', weight: 400 }); });
    return svg(w, h + (labels.length ? fs * 1.75 : 0) + (labels2.length ? fs * 1.5 : 0), b);
  };

  // A curve on an axis. size = height. data="0.2,0.8,..." or fn: sine, fly (a butterfly stroke's speed: two kicks a
  // cycle), pedal (torque through a crank turn), pulse (a heartbeat). at=0..1 marks a moment with a line and a dot.
  O['mg-wave'] = (o) => {
    const w = o.w ?? 200, h = o.size, sw = o.stroke, cyc = o.cycles ?? 2, pad = sw * 2;
    const fns = {
      sine: (t) => 0.5 + 0.5 * Math.sin(t * 2 * Math.PI),
      fly: (t) => 0.5 + 0.27 * Math.sin(t * 2 * Math.PI - 0.6) + 0.17 * Math.sin(t * 4 * Math.PI + 0.9),
      pedal: (t) => 0.2 + 0.8 * Math.pow(Math.abs(Math.sin(t * 2 * Math.PI)), 1.35),
      pulse: (t) => { const x = t % 1; return 0.3 + (x > 0.3 && x < 0.34 ? -0.12 : x >= 0.34 && x < 0.4 ? 0.68 * (1 - Math.abs(x - 0.37) / 0.03) : x >= 0.4 && x < 0.44 ? -0.2 * (1 - Math.abs(x - 0.42) / 0.02) : x > 0.56 && x < 0.72 ? 0.1 * Math.sin(((x - 0.56) / 0.16) * Math.PI) : 0); },
    };
    let pts; const data = nums(o.data);
    if (data.length) { const mn = o.min ?? Math.min(...data), mx = o.max ?? Math.max(...data); pts = data.map((v, i) => [(i / (data.length - 1)) * w, (v - mn) / (mx - mn || 1)]); }
    else { const fn = fns[o.fn] || fns.sine, N = 160; pts = []; for (let i = 0; i <= N; i++) pts.push([(i / N) * w, Math.max(0, Math.min(1, fn((i / N) * cyc)))]); }
    const Y = (v) => h - pad - v * (h - pad * 2);
    let b = `<path d="M${sw / 2} 0V${f(h)}M0 ${f(h - sw / 2)}H${f(w)}" stroke-width="${f(sw * 0.8)}"/>`;
    for (let k = 1; k <= (o.grid ?? cyc * 2); k++) { const x = (w * k) / (o.grid ?? cyc * 2); b += `<path d="M${f(x)} ${f(h)}V${f(h - (k % 2 ? 4 : 7))}" stroke-width="${f(sw * 0.8)}"/>`; }
    b += `<path d="M${pts.map((p) => `${f(p[0])} ${f(Y(p[1]))}`).join('L')}" stroke-width="${f(sw * 1.5)}" stroke-linejoin="round" stroke-linecap="round"/>`;
    if (o.at != null) { const i = Math.round(o.at * (pts.length - 1)), [x, v] = pts[i]; b += `<path d="M${f(x)} 0V${f(h)}" stroke-width="${f(sw * 0.8)}" stroke-dasharray="${f(sw * 1.6)} ${f(sw * 2.4)}"/><circle cx="${f(x)}" cy="${f(Y(v))}" r="${f(sw * 2.6)}" fill="currentColor" stroke="none"/>`; }
    return svg(w, h, b);
  };

  // A scale with a marker. size = a major tick's height. min, max, step (minor), major (lettered), at (the marker),
  // unit (set above the scale's end; after the last figure when vertical). vertical="1" turns it to read up a side.
  O['mg-ruler'] = (o) => {
    const w = o.w ?? 300, th = o.size, sw = o.stroke, fs = o.font ?? 9, min = o.min ?? 0, max = o.max ?? 50, step = o.step ?? 1, major = o.major ?? 10;
    const hasAt = o.at != null, top = hasAt ? fs * 1.9 : 0, X = (v) => sw / 2 + ((w - sw) * (v - min)) / (max - min);
    let b = `<path d="M0 ${f(top + sw / 2)}H${f(w)}" stroke-width="${sw}"/>`;
    const n = Math.round((max - min) / step);
    for (let i = 0; i <= n; i++) {
      const v = min + i * step, big = Math.abs(v / major - Math.round(v / major)) < 1e-6, mid = !big && Math.abs((v * 2) / major - Math.round((v * 2) / major)) < 1e-6;
      b += `<path d="M${f(X(v))} ${f(top)}V${f(top + th * (big ? 1 : mid ? 0.66 : 0.4))}" stroke-width="${f(sw * (big ? 1.2 : 0.8))}"/>`;
      // the end figures sit inside the scale, mirrored (0 starts at its tick, the last ends at its tick); the unit is
      // set apart above the scale's end, never glued to the last figure (a judge read "14 M OF PISTE" as a 14 set
      // 70 px left of its tick)
      if (big && o.labels !== 0) b += txt(X(v), top + th + fs * 1.3, String(Math.round(v * 100) / 100) + (i === n && o.unit && o.vertical ? ' ' + o.unit : ''), { size: fs, anchor: i === 0 ? 'start' : i === n ? 'end' : 'middle' });
    }
    if (o.unit && !o.vertical && o.labels !== 0) b += txt(w, top - fs * 0.6, o.unit, { size: fs, anchor: 'end', weight: 500 });
    if (hasAt) { const x = X(o.at), t = fs * 0.62; b += `<path d="M${f(x - t)} ${f(top - t * 1.5 - 1)}H${f(x + t)}L${f(x)} ${f(top - 1)}Z" fill="currentColor" stroke="none"/>`; if (o.atlabel != null) b += txt(x + t * 1.8, top - t * 0.55, o.atlabel, { size: fs, weight: 700 }); }
    const H = top + th + (o.labels !== 0 ? fs * 1.6 : 0);
    if (o.vertical) return svg(H, w, `<g transform="translate(0 ${f(w)}) rotate(-90)">${b}</g>`);
    return svg(w, H, b);
  };

  // n cells, k of them solid: laps done, touches scored, sets won. size = one cell.
  O['mg-count'] = (o) => {
    const n = o.n ?? 8, k = o.k ?? 0, s = o.size, sw = o.stroke, gap = o.gap ?? s * 0.28, shape = o.shape || 'box', cw = shape === 'bar' ? s * 0.34 : shape === 'slash' ? s * 0.5 : s;
    let b = '';
    for (let i = 0; i < n; i++) {
      const x = i * (cw + gap), on = i < k, paint = on ? 'fill="currentColor" stroke="none"' : `stroke-width="${sw}"`;
      if (shape === 'dot') b += `<circle cx="${f(x + s / 2)}" cy="${f(s / 2)}" r="${f(s / 2 - sw / 2)}" ${paint}/>`;
      else if (shape === 'slash') b += `<path d="M${f(x + s * 0.42)} ${f(sw / 2)}H${f(x + s * 0.42 + cw)}L${f(x + cw)} ${f(s - sw / 2)}H${f(x)}Z" ${paint}/>`;
      else b += `<rect x="${f(x + sw / 2)}" y="${f(sw / 2)}" width="${f(cw - sw)}" height="${f(s - sw)}" ${paint}/>`;
    }
    const labels = list(o.labels), fs = o.font ?? Math.max(9, s * 0.3);
    labels.forEach((lab, i) => { if (lab) b += txt(i * (cw + gap) + cw / 2, s + fs * 1.5, lab, { size: fs, anchor: 'middle' }); });
    return svg(n * (cw + gap) - gap + (shape === 'slash' ? s * 0.42 : 0), s + (labels.length ? fs * 1.8 : 0), b);
  };

  // A line of stages with one current. labels="START|DRIVE|GLIDE", at="2". mode="line": nodes on a line, lettered
  // underneath. mode="list": numbered rows with a mark at the right (solid = now, dot = done, open = to come).
  O['mg-phases'] = (o) => {
    const L = list(o.labels), n = L.length, at = +o.at || 1, sw = o.stroke, fs = o.font ?? 10, w = o.w ?? 260;
    let b = '';
    if ((o.mode || 'line') === 'list') {
      const lh = fs * (o.lh ?? 1.72), m = fs * 0.78;
      L.forEach((lab, i) => {
        const y = i * lh + fs * CAP, cy = y - fs * CAP / 2, on = i + 1 === at;
        b += txt(0, y, String(i + 1).padStart(2, '0'), { size: fs, weight: 400 }) + txt(fs * 2.2, y, lab, { size: fs, weight: on ? 800 : 500 });
        const cx = w - m / 2, rr = m / 2 - sw / 2;   // round markers, as the set's state list has them
        if (on) b += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(rr)}" stroke-width="${sw}"/><circle cx="${f(cx)}" cy="${f(cy)}" r="${f(rr * 0.48)}" fill="currentColor" stroke="none"/>`;
        else if (i + 1 < at) b += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(m / 2)}" fill="currentColor" stroke="none"/>`;
        else b += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(rr)}" stroke-width="${sw}"/>`;
        if (on) b += `<path d="M${f(fs * 2.2 + tw(lab, fs, 75, 0, 800) + fs * 0.7)} ${f(cy)}H${f(w - m - fs * 0.7)}" stroke-width="${f(sw * 0.8)}"/>`;
      });
      return svg(w, (n - 1) * lh + fs * CAP + 1, b);
    }
    const r = fs * 0.5, y = fs * 1.55 + r, X = (i) => r * 1.6 + ((w - r * 3.2) * i) / (n - 1);
    const rr = (i) => (i + 1 === at ? r * 1.55 : r * 0.85) + sw * 1.5;
    for (let i = 0; i < n - 1; i++) b += `<path d="M${f(X(i) + rr(i))} ${f(y)}H${f(X(i + 1) - rr(i + 1))}" stroke-width="${sw}"${i + 1 >= at ? ` stroke-dasharray="${f(sw * 1.5)} ${f(sw * 2.5)}"` : ''}/>`;
    L.forEach((lab, i) => {
      const on = i + 1 === at, x = X(i);
      b += txt(x, fs * CAP, String(i + 1).padStart(2, '0'), { size: fs * 0.86, anchor: 'middle', weight: 400 });
      if (on) b += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r * 1.55)}" fill="currentColor" stroke="none"/>`;
      else b += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r * 0.85)}" ${i + 1 < at ? 'fill="currentColor" stroke="none"' : `stroke-width="${sw}"`}/>`;
      b += txt(x, y + r * 1.6 + fs * 1.25, lab, { size: fs, anchor: i === 0 ? 'start' : i === n - 1 ? 'end' : 'middle', weight: on ? 800 : 500, extra: i === 0 ? `dx="${f(-r * 1.6)}"` : i === n - 1 ? `dx="${f(r * 1.6)}"` : '' });
    });
    return svg(w, y + r * 1.6 + fs * 1.6, b);
  };

  /* ---- plans, drawn to scale ---- */

  // kind="pool": 50 x 25 m, `lanes` (10), lane="4" solid, at="35" the swimmer's metres from the start wall; the
  //   broken lines are the 15 m marks a swimmer must surface by.
  // kind="velodrome": a 250 m oval, at="0.6" the rider's place as a share of the lap, from="0.2" to strike the stretch
  //   being timed.
  // kind="piste": 14 x 2 m: centre line, on-guard lines 2 m each side, the last 2 m at each end hatched; a, b the two
  //   fencers' metres from the centre.
  // kind="track": a 400 m oval of `lanes` (8), lane solid. kind="court": a tennis court, at="x,y" a ball's place.
  O['mg-venue'] = (o) => {
    const kind = o.kind || 'pool', w = o.w ?? 240, sw = o.stroke;
    if (kind === 'pool') {
      const h = w / 2, n = o.lanes ?? 10, lh = (h - sw) / n, lane = +o.lane || 0; let b = '';
      if (lane) b += `<rect x="${f(sw / 2)}" y="${f(sw / 2 + (lane - 1) * lh)}" width="${f(w - sw)}" height="${f(lh)}" fill="currentColor" stroke="none" opacity="0.92"/>`;
      b += `<rect x="${f(sw / 2)}" y="${f(sw / 2)}" width="${f(w - sw)}" height="${f(h - sw)}" stroke-width="${f(sw * 1.3)}"/>`;
      for (let i = 1; i < n; i++) b += `<path d="M0 ${f(sw / 2 + i * lh)}H${f(w)}" stroke-width="${f(sw * 0.7)}"/>`;
      for (const m of [15, 35]) b += `<path d="M${f((w * m) / 50)} 0V${f(h)}" stroke-width="${f(sw * 0.8)}" stroke-dasharray="${f(sw * 1.5)} ${f(sw * 2.5)}"/>`;
      for (let i = 0; i < n; i++) b += `<path d="M${f(-sw * 4)} ${f(sw / 2 + (i + 0.5) * lh)}H${f(-sw)}" stroke-width="${f(sw * 1.4)}"/>`;
      if (o.at != null && lane) { const x = (w * o.at) / 50, y = sw / 2 + (lane - 0.5) * lh, R = Math.max(lh * 0.95, sw * 4); b = holed(b, [[x, y, R]]) + `<circle cx="${f(x)}" cy="${f(y)}" r="${f(R - sw * 0.65)}" stroke-width="${f(sw * 1.3)}"/><circle cx="${f(x)}" cy="${f(y)}" r="${f(Math.max(lh * 0.3, sw * 1.6))}" fill="currentColor" stroke="none"/>`; }
      return svg(w, h, b);
    }
    if (kind === 'velodrome' || kind === 'track') {
      const ratio = kind === 'track' ? 0.52 : 0.5, h = w * ratio, n = kind === 'track' ? o.lanes ?? 8 : 3, band = h * (kind === 'track' ? 0.19 : 0.16), lane = +o.lane || 0;
      const oval = (inset) => { const hh = h - inset * 2, r = hh / 2, x0 = inset + r, x1 = w - inset - r; return { d: `M${f(x0)} ${f(inset)}H${f(x1)}A${f(r)} ${f(r)} 0 0 1 ${f(x1)} ${f(h - inset)}H${f(x0)}A${f(r)} ${f(r)} 0 0 1 ${f(x0)} ${f(inset)}Z`, r, x0, x1, len: 2 * (x1 - x0) + 2 * Math.PI * r }; };
      let b = '';
      for (let i = 0; i <= n; i++) { const ov = oval(sw / 2 + (band * i) / n); b += `<path d="${ov.d}" stroke-width="${f(i === 0 || i === n ? sw * 1.2 : sw * 0.6)}"/>`; }
      if (lane) { const ov = oval(sw / 2 + (band * (lane - 0.5)) / n); b += `<path d="${ov.d}" stroke-width="${f(band / n)}" opacity="0.92"/>`; }
      const mid = oval(sw / 2 + band / 2), id = `mgv${++uid}`;
      b += `<path d="M${f(w / 2)} ${f(h - band - sw * 2)}V${f(h + sw * 3)}" stroke-width="${f(sw * 1.4)}"/>`;                // the finish line, on the home straight
      // a point on the mid line, as a share of the lap from the finish line, anticlockwise as riders and runners go
      const at = (t) => { const L = mid.len, st = mid.x1 - mid.x0, r = mid.r; let s = ((t % 1) + 1) % 1 * L, y1 = h - (sw / 2 + band / 2);
        if (s < st / 2) return [w / 2 + s, y1]; s -= st / 2;
        if (s < Math.PI * r) { const a = Math.PI / 2 - s / r; return [mid.x1 + r * Math.cos(a), h / 2 + r * Math.sin(a)]; } s -= Math.PI * r;
        if (s < st) return [mid.x1 - s, h - y1]; s -= st;
        if (s < Math.PI * r) { const a = -Math.PI / 2 - s / r; return [mid.x0 + r * Math.cos(a), h / 2 + r * Math.sin(a)]; } s -= Math.PI * r;
        return [mid.x0 + s, y1]; };
      if (o.from != null && o.at != null) { let d = ''; for (let k = 0; k <= 60; k++) { const [x, y] = at(o.from + ((o.at - o.from) * k) / 60); d += `${k ? 'L' : 'M'}${f(x)} ${f(y)}`; } b += `<path d="${d}" stroke-width="${f(band * 0.5)}" stroke-linecap="butt"/>`; }
      if (o.at != null) { const [x, y] = at(o.at), R = Math.max(band * 0.62, sw * 4); b = holed(b, [[x, y, R]]) + `<circle cx="${f(x)}" cy="${f(y)}" r="${f(R - sw * 0.65)}" stroke-width="${f(sw * 1.3)}"/><circle cx="${f(x)}" cy="${f(y)}" r="${f(Math.max(band * 0.2, sw * 1.6))}" fill="currentColor" stroke="none"/>`; }
      return svg(w, h, b);
    }
    if (kind === 'piste') {
      const h = Math.max(sw * 8, (w * 2) / 14), m = w / 14, id = `mgh${++uid}`; let b = '';
      b += `<defs><pattern id="${id}" width="${f(sw * 4)}" height="${f(sw * 4)}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V${f(sw * 4)}" stroke="currentColor" stroke-width="${f(sw * 1.1)}"/></pattern></defs>`;
      b += `<rect x="0" y="0" width="${f(2 * m)}" height="${f(h)}" fill="url(#${id})" stroke="none"/><rect x="${f(12 * m)}" y="0" width="${f(2 * m)}" height="${f(h)}" fill="url(#${id})" stroke="none"/>`;
      b += `<rect x="${f(sw / 2)}" y="${f(sw / 2)}" width="${f(w - sw)}" height="${f(h - sw)}" stroke-width="${f(sw * 1.3)}"/>`;
      b += `<path d="M${f(7 * m)} ${f(-sw * 3)}V${f(h + sw * 3)}" stroke-width="${f(sw * 1.3)}"/><path d="M${f(5 * m)} 0V${f(h)}M${f(9 * m)} 0V${f(h)}M${f(2 * m)} 0V${f(h)}M${f(12 * m)} 0V${f(h)}" stroke-width="${f(sw * 0.8)}"/>`;
      const fr = Math.max(h * 0.3, sw * 3.2), xa = (7 + (o.a ?? -2)) * m, xb = (7 + (o.b ?? 2)) * m;
      b = holed(b, [[xa, h / 2, fr + sw], [xb, h / 2, fr + sw]]);
      b += `<circle cx="${f(xa)}" cy="${f(h / 2)}" r="${f(fr)}" fill="currentColor" stroke="none"/><circle cx="${f(xb)}" cy="${f(h / 2)}" r="${f(fr - sw * 0.65)}" stroke-width="${f(sw * 1.3)}"/>`;
      if (o.reach != null) b += `<path d="M${f(xa + fr)} ${f(h / 2)}H${f(Math.min(xb - fr, xa + fr + o.reach * m))}" stroke-width="${f(sw * 1.6)}"/>`;
      return svg(w, h, b);
    }
    if (kind === 'court') {                       // 23.77 x 10.97 m, singles lines 8.23 m, service lines 6.40 m from the net
      const h = (w * 10.97) / 23.77, X = (m) => (w * m) / 23.77, Y = (m) => (h * m) / 10.97; let b = '';
      b += `<rect x="${f(sw / 2)}" y="${f(sw / 2)}" width="${f(w - sw)}" height="${f(h - sw)}" stroke-width="${f(sw * 1.3)}"/>`;
      b += `<path d="M0 ${f(Y(1.37))}H${f(w)}M0 ${f(Y(9.6))}H${f(w)}M${f(X(5.485))} ${f(Y(1.37))}V${f(Y(9.6))}M${f(X(18.285))} ${f(Y(1.37))}V${f(Y(9.6))}M${f(X(5.485))} ${f(h / 2)}H${f(X(18.285))}" stroke-width="${f(sw * 0.8)}"/>`;
      b += `<path d="M${f(w / 2)} ${f(-sw * 3)}V${f(h + sw * 3)}" stroke-width="${f(sw * 1.5)}"/>`;
      if (o.at != null) { const [bx, by] = nums(o.at); b += `<circle cx="${f(X(bx))}" cy="${f(Y(by))}" r="${f(sw * 2.6)}" fill="currentColor" stroke="none"/>`; }
      return svg(w, h, b);
    }
    return svg(w, 10, '');
  };

  // A figure as joints and links: points="x,y;x,y;..." (0..1 of the box), links="0-1,1-2". size = height.
  O['mg-pose'] = (o) => {
    const h = o.size, w = o.w ?? h, sw = o.stroke, r = o.r ?? sw * 2.4;
    const pts = String(o.points || '').split(';').map((p) => p.split(',').map(parseFloat)).filter((p) => p.length === 2 && !p.some(isNaN)).map(([x, y]) => [x * w, y * h]);
    let b = '';
    const solid = String(o.solid ?? '').split(',').map((n) => parseInt(n, 10));
    String(o.links || '').split(',').forEach((l) => {
      const [a, c] = l.split('-').map((n) => parseInt(n, 10)); if (!pts[a] || !pts[c]) return;
      const dx = pts[c][0] - pts[a][0], dy = pts[c][1] - pts[a][1], len = Math.hypot(dx, dy) || 1, k = (r + sw * 0.4) / len; if (k > 0.45) return;
      b += `<path d="M${f(pts[a][0] + dx * k)} ${f(pts[a][1] + dy * k)}L${f(pts[c][0] - dx * k)} ${f(pts[c][1] - dy * k)}" stroke-width="${sw}"/>`;
    });
    pts.forEach(([x, y], i) => { b += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(solid.includes(i) ? r : r - sw / 2)}" ${solid.includes(i) ? 'fill="currentColor" stroke="none"' : `stroke-width="${sw}"`}/>`; });
    return svg(w, h, b);
  };

  // A pictogram, as a sign painter draws one: a FILLED figure with tapered limbs, round ends and a solid head, never a
  // stick figure of circles and bars. size = height, w = width (size). joints="x,y;..." (0..1 of the box), 11 in this
  // order: 0 head, 1 neck, 2 hip, 3-4 elbow and hand, 5-6 the other elbow and hand, 7-8 knee and foot, 9-10 the other
  // knee and foot. tool="x,y,x,y" adds an implement (a pole, a paddle, a ski) as a bar. Set three of them in a row,
  // successive phases of one move, on one baseline, with no rules between them.
  O['mg-figure'] = (o) => {
    const h = o.size, w = o.w ?? h;
    const P = String(o.joints || '').split(';').map((p) => p.split(',').map(parseFloat)).filter((p) => p.length === 2 && !p.some(isNaN)).map(([x, y]) => [x * w, y * h]);
    if (P.length < 11) return svg(w, h, '');
    const limb = (A, B, ra, rb) => {
      const dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
      return `<path d="M${f(A[0] + nx * ra)} ${f(A[1] + ny * ra)}L${f(B[0] + nx * rb)} ${f(B[1] + ny * rb)}L${f(B[0] - nx * rb)} ${f(B[1] - ny * rb)}L${f(A[0] - nx * ra)} ${f(A[1] - ny * ra)}Z"/>` +
        `<circle cx="${f(A[0])}" cy="${f(A[1])}" r="${f(ra)}"/><circle cx="${f(B[0])}" cy="${f(B[1])}" r="${f(rb)}"/>`;
    };
    const k = h * (o.weight ?? 1);
    let b = limb(P[1], P[2], 0.084 * k, 0.066 * k);                                      // the torso, shoulders to hips
    b += limb(P[1], P[3], 0.046 * k, 0.038 * k) + limb(P[3], P[4], 0.037 * k, 0.028 * k);  // the arms
    b += limb(P[1], P[5], 0.046 * k, 0.038 * k) + limb(P[5], P[6], 0.037 * k, 0.028 * k);
    b += limb(P[2], P[7], 0.064 * k, 0.048 * k) + limb(P[7], P[8], 0.047 * k, 0.031 * k);  // the legs
    b += limb(P[2], P[9], 0.064 * k, 0.048 * k) + limb(P[9], P[10], 0.047 * k, 0.031 * k);
    b += `<circle cx="${f(P[0][0])}" cy="${f(P[0][1])}" r="${f(0.076 * k)}"/>`;              // the head, apart from the neck
    const t = nums(o.tool);
    if (t.length === 4) b += limb([t[0] * w, t[1] * h], [t[2] * w, t[3] * h], 0.016 * k, 0.016 * k);
    return svg(w, h, `<g fill="currentColor" stroke="none">${b}</g>`);
  };

  /* ---- lettering ---- */

  // Keys flush left, values flush right, on one measure: rows="LANE=04|WATER=26.0 °C". head is a heavier line over a
  // rule. lead="dots" runs leaders between key and value. w = the measure; font = the size.
  O['mg-kv'] = (o) => {
    const rows = list(o.rows).map((r) => { const i = r.indexOf('='); return i < 0 ? [r, ''] : [r.slice(0, i).trim(), r.slice(i + 1).trim()]; });
    const w = o.w ?? 240, fs = o.font ?? 11, sw = o.stroke, lh = fs * (o.lh ?? 1.5), wd = o.wdth ?? 112.5, lead = o.lead || 'none';
    let b = '', y = 0;
    if (o.head) { const hs = o.headfont ?? fs; b += txt(0, hs * CAP, o.head, { size: hs, weight: 800, wdth: o.headwdth ?? wd }); if (o.note) b += txt(w, hs * CAP, o.note, { size: fs, weight: 400, wdth: wd, anchor: 'end' }); y = hs * CAP + fs * 0.75; b += `<path d="M0 ${f(y)}H${f(w)}" stroke-width="${f(sw * 1.3)}"/>`; y += fs * 0.55; }
    rows.forEach(([k, v], i) => {
      const by = y + i * lh + fs * CAP;
      b += txt(0, by, k, { size: fs, weight: 400, wdth: wd }) + txt(w, by, v, { size: fs, weight: 700, wdth: wd, anchor: 'end' });
      if (lead === 'dots') { const x0 = tw(k, fs, wd, 0, 400) + fs * 0.7, x1 = w - tw(v, fs, wd, 0, 700) - fs * 0.7; if (x1 - x0 > fs) b += `<path d="M${f(x0)} ${f(by - sw / 2)}H${f(x1)}" stroke-width="${f(sw * 1.1)}" stroke-dasharray="0.01 ${f(fs * 0.42)}" stroke-linecap="round"/>`; }
      if (lead === 'rules' && i < rows.length - 1) b += `<path d="M0 ${f(by + (lh - fs * CAP) / 2)}H${f(w)}" stroke-width="${f(sw * 0.6)}"/>`;
    });
    return svg(w, y + (rows.length - 1) * lh + fs * CAP + 1, b);
  };

  // A solid block of lines: lines="FIRST|SECOND|THIRD". With w, every line is spaced out to that measure (keep the
  // lines within two characters of each other, or the spacing shows). bold="1" sets the first line heavy.
  O['mg-lines'] = (o) => {
    const L = list(o.lines), fs = o.font ?? 11, lh = fs * (o.lh ?? 1.22), wd = o.wdth ?? 112.5, w = o.w ?? Math.max(...L.map((s, i) => tw(s, fs, wd, 0, i === 0 && o.bold ? 800 : o.weight ?? 500)));
    let b = '';
    L.forEach((s, i) => { b += txt(o.align === 'end' ? w : 0, i * lh + fs * CAP, s, { size: fs, weight: i === 0 && o.bold ? 800 : o.weight ?? 500, wdth: wd, anchor: o.align === 'end' ? 'end' : 'start', extra: o.w && o.justify ? `textLength="${f(w)}" lengthAdjust="spacing"` : '' }); });
    return svg(w, (L.length - 1) * lh + fs * CAP + 1, b);
  };

  // A ruled table: rows="REF=NO.097|REV=2.6". head fills the first row and knocks its lettering out. split = the key
  // column's share of the width (0.4).
  O['mg-table'] = (o) => {
    const rows = list(o.rows).map((r) => { const i = r.indexOf('='); return i < 0 ? [r, ''] : [r.slice(0, i).trim(), r.slice(i + 1).trim()]; });
    const w = o.w ?? 220, fs = o.font ?? 11, sw = o.stroke, rh = o.row ?? fs * 2.1, split = (o.split ?? 0.4) * w, pad = fs * 0.75, wd = o.wdth ?? 112.5;
    const hh = o.head ? rh : 0, H = hh + rows.length * rh; let b = '';
    if (o.head) b += knock(`<rect x="0" y="0" width="${f(w)}" height="${f(hh)}"/>`, txt(pad, hh / 2 + fs * CAP / 2, o.head, { size: fs, weight: 800, wdth: wd }).replace(/currentColor/g, '#000') + (o.note ? txt(w - pad, hh / 2 + fs * CAP / 2, o.note, { size: fs, weight: 500, wdth: wd, anchor: 'end' }).replace(/currentColor/g, '#000') : ''));
    b += `<rect x="${f(sw / 2)}" y="${f(sw / 2)}" width="${f(w - sw)}" height="${f(H - sw)}" stroke-width="${sw}"/><path d="M${f(split)} ${f(hh)}V${f(H)}" stroke-width="${sw}"/>`;
    rows.forEach(([k, v], i) => {
      const y = hh + i * rh; if (i > 0) b += `<path d="M0 ${f(y)}H${f(w)}" stroke-width="${f(sw * 0.8)}"/>`;
      b += txt(pad, y + rh / 2 + fs * CAP / 2, k, { size: fs, weight: 400, wdth: wd }) + txt(w - pad, y + rh / 2 + fs * CAP / 2, v, { size: fs, weight: 700, wdth: wd, anchor: 'end' });
    });
    return svg(w, H, b);
  };

  // One word or code. shape: none, pill, box, tag (solid, lettering knocked out), pilltag, brackets, parens,
  // cells (a frame round each character, like a scoreboard's flaps). font = size; size is ignored.
  O['mg-label'] = (o) => {
    const s = String(o.text ?? ''), fs = o.font ?? 12, sw = o.stroke, wd = o.wdth ?? 87.5, weight = o.weight ?? 700, shape = o.shape || 'none', ls = o.ls ?? 0;
    const cap = fs * CAP, t = tw(s, fs, wd, ls, weight);
    if (shape === 'none') return svg(t, cap + 1, txt(0, cap, s, { size: fs, weight, wdth: wd, ls }));
    if (shape === 'cells') {
      const cw = o.cell ?? fs * 1.36, gap = o.gap ?? sw * 2.2; let b = '';
      [...s].forEach((ch, i) => { const x = i * (cw + gap); if (ch === ' ') return; b += `<rect x="${f(x + sw / 2)}" y="${f(sw / 2)}" width="${f(cw - sw)}" height="${f(cw * 1.22 - sw)}" stroke-width="${sw}"/>` + txt(x + cw / 2, cw * 0.61 + cap / 2, ch, { size: fs, weight, wdth: wd, anchor: 'middle' }); });
      const W0 = s.length * (cw + gap) - gap, un = o.unit != null ? String(o.unit) : '', us = fs * 0.62;
      if (un) b += txt(W0 + gap * 2.2, cw * 1.22 - sw / 2, un, { size: us, weight, wdth: wd });
      return svg(W0 + (un ? gap * 2.2 + tw(un, us, wd, 0, weight) : 0), cw * 1.22, b);
    }
    if (shape === 'brackets' || shape === 'parens') {
      const h = cap * 1.42, y0 = 0, bw = fs * 0.3, gap = fs * 0.3, x = bw + gap, W = t + 2 * (bw + gap), bs = Math.max(sw, fs * 0.085);
      const L = shape === 'brackets' ? `M${f(bw)} ${f(bs / 2)}H${f(bs / 2)}V${f(h - bs / 2)}H${f(bw)}` : `M${f(bw)} ${f(bs / 2)}Q${f(-bw * 0.55)} ${f(h / 2)} ${f(bw)} ${f(h - bs / 2)}`;
      const R = shape === 'brackets' ? `M${f(W - bw)} ${f(bs / 2)}H${f(W - bs / 2)}V${f(h - bs / 2)}H${f(W - bw)}` : `M${f(W - bw)} ${f(bs / 2)}Q${f(W + bw * 0.55)} ${f(h / 2)} ${f(W - bw)} ${f(h - bs / 2)}`;
      return svg(W, h, `<path d="${L}${R}" stroke-width="${f(bs)}" stroke-linecap="butt"/>` + txt(x, y0 + (h + cap) / 2, s, { size: fs, weight, wdth: wd, ls }));
    }
    const px = o.pad ?? fs * (shape.startsWith('pill') ? 0.72 : 0.5), py = o.pady ?? fs * 0.36, W = t + px * 2, H = cap + py * 2, rx = shape.startsWith('pill') ? H / 2 : 0;
    const label = txt(px, py + cap, s, { size: fs, weight, wdth: wd, ls });
    if (shape === 'tag' || shape === 'pilltag') return svg(W, H, knock(`<rect x="0" y="0" width="${f(W)}" height="${f(H)}" rx="${f(rx)}"/>`, label.replace(/currentColor/g, '#000')));
    return svg(W, H, `<rect x="${f(sw / 2)}" y="${f(sw / 2)}" width="${f(W - sw)}" height="${f(H - sw)}" rx="${f(Math.max(0, rx - sw / 2))}" stroke-width="${sw}"/>` + label);
  };

  // Scoreboard lettering: each character on a 5 x 7 field of lamps. size = the height. off="1" shows the unlit lamps.
  const DOT = { 0: '01110100011001110101110011000101110', 1: '00100011000010000100001000010001110', 2: '01110100010000100010001000100011111', 3: '11110000010000101110000010000111110', 4: '00010001100101010010111110001000010',
    5: '11111100001111000001000011000101110', 6: '00110010001000011110100011000101110', 7: '11111000010001000100010000100001000', 8: '01110100011000101110100011000101110', 9: '01110100011000101111000010001001100',
    A: '01110100011000111111100011000110001', B: '11110100011000111110100011000111110', C: '01110100011000010000100001000101110', D: '11100100101000110001100011001011100', E: '11111100001000011110100001000011111',
    F: '11111100001000011110100001000010000', G: '01110100011000010111100011000101111', H: '10001100011000111111100011000110001', I: '01110001000010000100001000010001110', J: '00111000100001000010000101001001100',
    K: '10001100101010011000101001001010001', L: '10000100001000010000100001000011111', M: '10001110111010110101100011000110001', N: '10001100011100110101100111000110001', O: '01110100011000110001100011000101110',
    P: '11110100011000111110100001000010000', Q: '01110100011000110001101011001001101', R: '11110100011000111110101001001010001', S: '01111100001000001110000010000111110', T: '11111001000010000100001000010000100',
    U: '10001100011000110001100011000101110', V: '10001100011000110001100010101000100', W: '10001100011000110101101011010101010', X: '10001100010101000100010101000110001', Y: '10001100011000101010001000010000100',
    Z: '11111000010001000100010001000011111', ':': '00000001000010000000001000010000000', '.': '00000000000000000000000000110001100', '-': '00000000000000011111000000000000000', '/': '00001000100001000100010000100010000',
    '+': '00000001000010011111001000010000000', '°': '01100100101001001100000000000000000', ' ': '00000000000000000000000000000000000' };
  O['mg-matrix'] = (o) => {
    const s = String(o.text ?? '').toUpperCase(), h = o.size, cell = h / 7, r = cell * (o.r ?? 0.36), gapc = o.gap ?? 1; let b = '', dim = '', x = 0;
    for (const ch of s) {
      const g = DOT[ch] || DOT[' '], narrow = ch === ':' || ch === '.' ? 1 : 0, c0 = narrow ? 1 : 0, c1 = narrow ? 4 : 5;
      for (let row = 0; row < 7; row++) for (let col = c0; col < c1; col++) {
        const cx = x + (col - c0 + 0.5) * cell, cy = (row + 0.5) * cell;
        if (g[row * 5 + col] === '1') b += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(r)}"/>`; else if (o.off) dim += `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(r * 0.26)}"/>`;
      }
      x += (c1 - c0 + gapc) * cell;
    }
    return svg(x - gapc * cell, h, `<g fill="currentColor" stroke="none">${b}</g>${dim ? `<g fill="currentColor" stroke="none" opacity="0.42">${dim}</g>` : ''}`);
  };

  /* ---- marks ---- */

  // A tracking frame for one thing in the photograph: corners, a centre cross, ticks at the middle of each side, and
  // a tag above its top left corner (tag="..."). w x size.
  O['mg-reticle'] = (o) => {
    const h = o.size, w = o.w ?? h, sw = o.stroke, l = o.len ?? Math.min(w, h) * 0.16, m = sw / 2, fs = o.font ?? 9;
    let b = `<path d="M${m} ${f(l)}V${m}H${f(l)}M${f(w - l)} ${m}H${f(w - m)}V${f(l)}M${f(w - m)} ${f(h - l)}V${f(h - m)}H${f(w - l)}M${f(l)} ${f(h - m)}H${m}V${f(h - l)}" stroke-width="${f(sw * 1.4)}" stroke-linecap="square"/>`;
    if (o.cross !== 0) { const a = Math.min(w, h) * 0.05; b += `<path d="M${f(w / 2 - a)} ${f(h / 2)}H${f(w / 2 + a)}M${f(w / 2)} ${f(h / 2 - a)}V${f(h / 2 + a)}" stroke-width="${sw}"/>`; }
    if (o.ticks) { const a = Math.min(w, h) * 0.07; b += `<path d="M${f(w / 2)} 0V${f(a)}M${f(w / 2)} ${f(h)}V${f(h - a)}M0 ${f(h / 2)}H${f(a)}M${f(w)} ${f(h / 2)}H${f(w - a)}" stroke-width="${f(sw * 0.8)}"/>`; }
    if (o.tag) b += txt(0, -fs * 0.6, o.tag, { size: fs, weight: 700 });
    return svg(w, h, b);
  };

  // A leader: from a dot on something in the photograph, along dx, dy, then level for `run` to where its label sits.
  // Put the element's top left corner on the point: the drawing overflows its box. mark="square" ends it on a solid
  // square in place of the dot and ring.
  O['mg-leader'] = (o) => {
    const dx = o.dx ?? 60, dy = o.dy ?? -40, run = o.run ?? 40, sw = o.stroke, r = o.dot ?? sw * 2.2, th = Math.atan2(Math.abs(dy), Math.abs(dx));
    const sq = o.mark === 'square', off = sq ? r * 1.25 : r * 2.5;
    const mark = sq ? `<rect x="${f(-r * 1.25)}" y="${f(-r * 1.25)}" width="${f(r * 2.5)}" height="${f(r * 2.5)}" fill="currentColor" stroke="none"/>`
      : `<circle cx="0" cy="0" r="${f(r)}" fill="currentColor" stroke="none"/><circle cx="0" cy="0" r="${f(r * 2.5)}" stroke-width="${f(sw * 0.8)}"/>`;
    return svg(1, 1, `${mark}<path d="M${f(Math.sign(dx) * off * Math.cos(th))} ${f(Math.sign(dy) * off * Math.sin(th))}L${f(dx)} ${f(dy)}H${f(dx + run)}" stroke-width="${sw}" stroke-linejoin="miter"/>${o.end === 0 ? '' : `<path d="M${f(dx + run)} ${f(dy - 3)}V${f(dy + 3)}" stroke-width="${sw}"/>`}`);
  };

  // A heading: an arrow in a ring, pointing `deg` clockwise from up.
  O['mg-arrow'] = (o) => {
    const s = o.size, sw = o.stroke, c = s / 2, r = c - sw / 2, d = (o.deg ?? 0) - 90, [x0, y0] = pol(c, c, r * 0.52, d + 180), [x1, y1] = pol(c, c, r * 0.52, d), [ax, ay] = pol(x1, y1, r * 0.42, d + 148), [bx, by] = pol(x1, y1, r * 0.42, d - 148);
    return svg(s, s, `${o.ring === 0 ? '' : `<circle cx="${f(c)}" cy="${f(c)}" r="${f(r)}" stroke-width="${sw}"/>`}<path d="M${f(x0)} ${f(y0)}L${f(x1)} ${f(y1)}M${f(ax)} ${f(ay)}L${f(x1)} ${f(y1)}L${f(bx)} ${f(by)}" stroke-width="${f(sw * 1.4)}" stroke-linecap="round" stroke-linejoin="round"/>`);
  };

  // n rays from a centre, with a gap in the middle.
  O['mg-star'] = (o) => {
    const s = o.size, sw = o.stroke, c = s / 2, n = o.n ?? 8, r0 = c * (o.inner ?? 0.18); let d = '';
    for (let i = 0; i < n; i++) { const [x0, y0] = pol(c, c, r0, -90 + (360 * i) / n), [x1, y1] = pol(c, c, c - sw / 2, -90 + (360 * i) / n); d += `M${f(x0)} ${f(y0)}L${f(x1)} ${f(y1)}`; }
    return svg(s, s, `<path d="${d}" stroke-width="${sw}" stroke-linecap="round"/>`);
  };

  // A field of registration crosses, one of them a solid dot: mark="3,2" (column, row). size = the pitch.
  O['mg-plus'] = (o) => {
    const cols = o.cols ?? 4, rows = o.rows ?? 3, p = o.size, sw = o.stroke, a = p * (o.arm ?? 0.26), mark = nums(o.mark); let d = '', b = '';
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const x = (c + 0.5) * p, y = (r + 0.5) * p; if (mark[0] === c + 1 && mark[1] === r + 1) b += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(a * 0.8)}" fill="currentColor" stroke="none"/>`; else d += `M${f(x - a)} ${f(y)}H${f(x + a)}M${f(x)} ${f(y - a)}V${f(y + a)}`; }
    return svg(cols * p, rows * p, `<path d="${d}" stroke-width="${sw}"/>${b}`);
  };

  // A hatched zone, w x size.
  O['mg-hatch'] = (o) => {
    const h = o.size, w = o.w ?? h * 4, sw = o.stroke, id = `mgx${++uid}`, p = o.pitch ?? sw * 4.5;
    return svg(w, h, `<defs><pattern id="${id}" width="${f(p)}" height="${f(p)}" patternUnits="userSpaceOnUse" patternTransform="rotate(${o.deg ?? 45})"><path d="M0 0V${f(p)}" stroke="currentColor" stroke-width="${f(sw * 1.2)}"/></pattern></defs><rect x="0" y="0" width="${f(w)}" height="${f(h)}" fill="url(#${id})" stroke="none"/>${o.frame === 0 ? '' : `<rect x="${f(sw / 2)}" y="${f(sw / 2)}" width="${f(w - sw)}" height="${f(h - sw)}" stroke-width="${sw}"/>`}`);
  };

  /* ---- the numeral: sized and placed by its ink ----
     <div class="numeral" data-text="42" data-ink-h="330" style="left:58px;top:58px"></div>
     data-ink-h (or data-ink-w) is the height (or width) of the figures' own ink in px. The element becomes exactly
     that box, so left/top/right/bottom place the INK on the margin, not a line box with its side bearings. The cut is
     the element's own font-weight and font-stretch (.numeral.x compressed, .numeral.w wide). The figures are drawn
     from data-text (sports.css), so the render's type checks, which measure line boxes, leave them alone. */
  function fitNumerals() {
    const ctx = document.createElement('canvas').getContext('2d');
    const KW = [[56, 'ultra-condensed'], [69, 'extra-condensed'], [81, 'condensed'], [94, 'semi-condensed'], [106, 'normal'], [119, 'semi-expanded'], [1e9, 'expanded']];
    document.querySelectorAll('.numeral[data-text]').forEach((el) => {
      const cs = getComputedStyle(el), text = el.dataset.text, st = parseFloat(cs.fontStretch) || 100, ls = parseFloat(el.dataset.ls ?? '-0.03');
      ctx.font = `${cs.fontWeight} 200px ${cs.fontFamily}`; ctx.fontStretch = KW.find((k) => st < k[0])[1]; ctx.letterSpacing = `${200 * ls}px`;
      const m = ctx.measureText(text), inkW = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, inkH = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent;
      if (!inkW || !inkH) return;
      const k = (el.dataset.inkH ? parseFloat(el.dataset.inkH) / inkH : parseFloat(el.dataset.inkW || '400') / inkW), fs = 200 * k;
      const A = m.fontBoundingBoxAscent * k, D = m.fontBoundingBoxDescent * k, base = (fs - (A + D)) / 2 + A;   // the baseline inside a line box of line-height 1
      el.style.width = f(inkW * k) + 'px'; el.style.height = f(inkH * k) + 'px'; el.style.fontSize = f(fs) + 'px'; el.style.lineHeight = '1'; el.style.letterSpacing = ls + 'em';
      el.style.setProperty('--nx', f(m.actualBoundingBoxLeft * k) + 'px'); el.style.setProperty('--ny', f(m.actualBoundingBoxAscent * k - base) + 'px');
      el.dataset.fitted = `${f(inkW * k)} x ${f(inkH * k)} px of ink at ${f(fs)} px`;
    });
  }

  /* ---- ink for light marks on a photograph: a hair of spread and the film's tooth, never a glow ---- */
  function installInk() {
    if (document.getElementById('mg-defs')) return;
    const seed = parseInt(document.documentElement.dataset.seed || '4', 10);
    const el = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    el.id = 'mg-defs'; el.setAttribute('width', '0'); el.setAttribute('height', '0'); el.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    el.innerHTML = `<defs>
  <filter id="mg-ink" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceGraphic" stdDeviation="0.32" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.5" intercept="-0.16"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="${seed + 61}" result="t"/>
    <feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.66" result="tooth"/>
    <feComposite in="s" in2="tooth" operator="in"/>
  </filter>
  <filter id="mg-ink-big" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceGraphic" stdDeviation="0.55" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.7" intercept="-0.3"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="${seed + 67}" result="t"/>
    <feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.32 0 0 0 0.8" result="tooth"/>
    <feComposite in="s" in2="tooth" operator="in"/>
  </filter>
</defs>`;
    document.body.appendChild(el);
  }

  /* One line weight for the whole piece: <html data-mg-weight="1.3"> multiplies every part's stroke (1.25 by 1.3 is
     1.6 px, the weight that still shows when a 1080 px sheet is seen 330 px wide). */
  const weight = () => parseFloat(document.documentElement.dataset.mgWeight || '1') || 1;
  for (const k of Object.keys(O)) { if (!k.startsWith('mg-')) continue; const fn = O[k]; O[k] = (o) => { CAP = grot() ? 0.71 : 0.73; return fn(Object.assign({}, o, { stroke: o.stroke * weight() })); }; }

  P.extend(async () => { installInk(); });
  // The numerals are fitted once the faces are in. print.js sends `print-ready` in the same task that marks the page
  // ready, so this runs before the renderer takes its picture.
  document.addEventListener('print-ready', () => { try { fitNumerals(); } catch (e) { console.error('marks.js: numeral: ' + e.message); } });
  window.Micro = { advance, tw, fitNumerals };
})();
