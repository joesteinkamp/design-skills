/* Paper, ink and grain: the print finish.
   A piece looks printed when (1) the paper is never one flat colour, (2) ink sits ON the paper (multiply) with
   uneven density and slightly soft edges, and (3) one fine grain ties picture, type and paper together. */
(function () {
  const P = window.Print;

  /* ---- paper ---------------------------------------------------------------------------------
     opts: color (CSS), seed, cloud, mottle, fibre (0..2 multipliers, 1 = default), specks (0..3),
           hairs (0..3), age (0..1: adds foxing blotches and more specks).
     Sizes are in CSS px; the canvas is made at device resolution. */
  P.paperCanvas = function (w, h, opts = {}) {
    const d = P.dpr(), W = Math.round(w * d), H = Math.round(h * d);
    const o = Object.assign({ color: '#F3EAD9', seed: 7, cloud: 1, mottle: 1, fibre: 1, specks: 1, hairs: 1, age: 0 }, opts);
    const [r0, g0, b0] = P.parseColor(o.color);
    const [L0, A0, B0] = P.rgbToOklab(r0, g0, b0);
    const dark = L0 < 0.45;                                   // dark papers get lighter flecks, not darker
    const cloud = P.fbm(W, H, [240 * d, 95 * d], [1, 0.6], o.seed + 11);
    const mott = P.fbm(W, H, [30 * d, 12 * d, 5 * d], [1, 0.8, 0.5], o.seed + 23);
    const fine = P.fbm(W, H, [1.5 * d, 0.8 * d], [1, 0.8], o.seed + 37);
    const fox = o.age > 0 ? P.fbm(W, H, [70 * d, 28 * d], [1, 0.7], o.seed + 51) : null;
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d');
    const img = ctx.createImageData(W, H), px = img.data;
    // Small deltas around the base colour: use the local slope of OKLab -> sRGB instead of a full conversion per pixel.
    const base = P.oklabToRgb(L0, A0, B0), e = 0.02;
    const dL = P.oklabToRgb(L0 + e, A0, B0).map((v, i) => (v - base[i]) / e);
    const dB = P.oklabToRgb(L0, A0, B0 + e).map((v, i) => (v - base[i]) / e);
    const kc = 0.013 * o.cloud, km = 0.011 * o.mottle, kf = 0.014 * o.fibre * (dark ? 1.6 : 1);
    for (let i = 0, k = 0; i < W * H; i++, k += 4) {
      let l = cloud[i] * kc + mott[i] * km + fine[i] * kf;
      let bb = -cloud[i] * 0.004 * o.cloud;                   // darker patches run slightly warmer
      if (fox) { const f = Math.max(0, fox[i] - 0.25) * o.age; l -= f * 0.05; bb += f * 0.03; }
      px[k] = base[0] + l * dL[0] + bb * dB[0];
      px[k + 1] = base[1] + l * dL[1] + bb * dB[1];
      px[k + 2] = base[2] + l * dL[2] + bb * dB[2];
      px[k + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    // Flecks and fibres: what makes it paper and not a gradient.
    const rnd = P.rng(o.seed + 97), area = w * h;
    const fleck = dark ? 'rgba(255,244,225,' : 'rgba(58,40,22,';
    const n = Math.round((area / 2400) * o.specks * (1 + o.age * 2));
    for (let i = 0; i < n; i++) {
      // fine and faint: a fleck as large as a full stop reads as dirt beside type (a judge read one as "FRÕM")
      const x = rnd() * W, y = rnd() * H, rr = (0.25 + Math.pow(rnd(), 4) * 0.5) * d, a = (0.06 + rnd() * 0.16) * (dark ? 0.7 : 1);
      ctx.fillStyle = fleck + a.toFixed(3) + ')';
      ctx.beginPath(); ctx.ellipse(x, y, rr, rr * (0.6 + rnd() * 0.6), rnd() * 3.14, 0, 6.2832); ctx.fill();
    }
    const nl = Math.round((area / 9000) * o.specks);
    for (let i = 0; i < nl; i++) {                             // light flecks
      const x = rnd() * W, y = rnd() * H, rr = (0.25 + rnd() * 0.4) * d;
      ctx.fillStyle = dark ? 'rgba(0,0,0,0.2)' : 'rgba(255,252,244,0.4)';
      ctx.beginPath(); ctx.arc(x, y, rr, 0, 6.2832); ctx.fill();
    }
    const nh = Math.round((area / 26000) * o.hairs);
    ctx.lineCap = 'round';
    for (let i = 0; i < nh; i++) {                             // short fibres
      const x = rnd() * W, y = rnd() * H, len = (5 + rnd() * 14) * d, ang = rnd() * 6.2832, bend = (rnd() - 0.5) * 1.4;
      ctx.strokeStyle = fleck + (0.07 + rnd() * 0.12).toFixed(3) + ')';
      ctx.lineWidth = (0.35 + rnd() * 0.3) * d;
      ctx.beginPath(); ctx.moveTo(x, y);
      ctx.quadraticCurveTo(x + Math.cos(ang + bend) * len * 0.5, y + Math.sin(ang + bend) * len * 0.5, x + Math.cos(ang) * len, y + Math.sin(ang) * len);
      ctx.stroke();
    }
    c.style.width = w + 'px'; c.style.height = h + 'px';
    return c;
  };

  /* ---- grain -----------------------------------------------------------------------------------
     A grey noise field centred on mid-grey, for an overlay or soft-light layer over the whole piece.
     amount 0..1 (0.10 is quiet film grain, 0.22 is photocopy), size in CSS px of the grain clump. */
  P.grainCanvas = function (w, h, opts = {}) {
    const d = P.dpr(), W = Math.round(w * d), H = Math.round(h * d);
    const o = Object.assign({ amount: 0.12, size: 1.1, seed: 3, clump: 0.35 }, opts);
    const a = P.white(W, H, o.seed + 5);
    const b = P.fbm(W, H, [o.size * d, o.size * 2.4 * d], [1, 0.7], o.seed + 17);
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d'), img = ctx.createImageData(W, H), px = img.data;
    const amp = 127 * o.amount * 2.2;
    for (let i = 0, k = 0; i < W * H; i++, k += 4) {
      const v = 128 + (a[i] * (1 - o.clump) + b[i] * 1.6 * o.clump) * amp;
      px[k] = px[k + 1] = px[k + 2] = v; px[k + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    c.style.width = w + 'px'; c.style.height = h + 'px';
    return c;
  };

  /* ---- grainy gradient -----------------------------------------------------------------------
     A field that falls from one colour into another through grain, the way a sprayed or risograph gradient does.
     stops: [{ at: 0..1, color }], angle in degrees (0 = left to right, 90 = top to bottom) or radial {cx, cy, r}
     in 0..1 of the box, warp 0..1 (how much the edge wanders), grain 0..1 (how far the two inks speckle
     into each other), coarse = clump size in CSS px. */
  P.gradientCanvas = function (w, h, opts = {}) {
    const d = P.dpr(), W = Math.round(w * d), H = Math.round(h * d);
    const o = Object.assign({ stops: [{ at: 0, color: '#0b0a09' }, { at: 1, color: '#ff5a1f' }], angle: 90, radial: null,
      warp: 0.18, warpSize: 320, grain: 0.14, coarse: 2.6, fine: 0.12, seed: 5 }, opts);
    const stops = o.stops.map((s) => { const [r, g, b] = P.parseColor(s.color); return { at: s.at, lab: P.rgbToOklab(r, g, b) }; }).sort((a, b) => a.at - b.at);
    const warp = P.fbm(W, H, [o.warpSize * d, o.warpSize * 0.42 * d], [1, 0.55], o.seed + 3);
    const clump = P.fbm(W, H, [o.coarse * d, o.coarse * 0.45 * d, 0.9 * d], [1, 0.8, 0.55], o.seed + 29);
    const fine = P.white(W, H, o.seed + 41);
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d'), img = ctx.createImageData(W, H), px = img.data;
    const rad = (o.angle * Math.PI) / 180, cx = Math.cos(rad), sy = Math.sin(rad);
    // Project onto the gradient axis so t runs 0..1 across the box whatever the angle.
    const ext = Math.abs(cx) * W + Math.abs(sy) * H, ox = cx < 0 ? W : 0, oy = sy < 0 ? H : 0;
    const lut = new Float32Array(1025 * 3);
    for (let i = 0; i <= 1024; i++) {
      const t = i / 1024; let a = stops[0], b = stops[stops.length - 1];
      for (let s = 0; s < stops.length - 1; s++) if (t >= stops[s].at && t <= stops[s + 1].at) { a = stops[s]; b = stops[s + 1]; break; }
      let u = b.at === a.at ? 0 : (t - a.at) / (b.at - a.at); u = Math.max(0, Math.min(1, u)); u = u * u * (3 - 2 * u);
      const rgb = P.oklabToRgb(a.lab[0] + (b.lab[0] - a.lab[0]) * u, a.lab[1] + (b.lab[1] - a.lab[1]) * u, a.lab[2] + (b.lab[2] - a.lab[2]) * u);
      lut[i * 3] = rgb[0]; lut[i * 3 + 1] = rgb[1]; lut[i * 3 + 2] = rgb[2];
    }
    for (let y = 0, i = 0, k = 0; y < H; y++) {
      for (let x = 0; x < W; x++, i++, k += 4) {
        let t;
        if (o.radial) { const dx = x / W - o.radial.cx, dy = (y / H - o.radial.cy) * (H / W); t = Math.sqrt(dx * dx + dy * dy) / o.radial.r; }
        else t = ((x - ox) * cx + (y - oy) * sy) / ext;
        t += warp[i] * o.warp;
        // The speckle: clumped noise pushed toward its extremes, so a pixel takes one ink or the other.
        const n = clump[i], sp = Math.sign(n) * Math.pow(Math.abs(n) * 1.8 > 1 ? 1 : Math.abs(n) * 1.8, 0.7);
        t += sp * o.grain + fine[i] * o.fine * 0.5;
        const j = Math.max(0, Math.min(1024, Math.round(t * 1024))) * 3;
        const g = 1 + fine[i] * o.fine * 0.25;
        px[k] = lut[j] * g; px[k + 1] = lut[j + 1] * g; px[k + 2] = lut[j + 2] * g; px[k + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    c.style.width = w + 'px'; c.style.height = h + 'px';
    return c;
  };

  /* ---- ink filters -----------------------------------------------------------------------------
     SVG filters for live type and vector marks. Use through the classes in print.css:
       .ink        small type and line work: a hair of spread, edges that are not razor sharp, slightly uneven density
       .ink-press  big type and solid shapes: letterpress mottle, a darker rim, the odd speck of paper showing
       .ink-worn   an aged or photocopied solid: more breakup
       .ink-field  a large printed panel or band of colour: faint mottle only (the letterpress filter is too strong for a field)
     They are resolution independent (units are CSS px). */
  P.installInkFilters = function (seed = 4) {
    if (document.getElementById('print-defs')) return;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.id = 'print-defs';
    svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
    svg.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    svg.innerHTML = `
<defs>
  <filter id="print-ink" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="${seed}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.55" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.22" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.5" intercept="-0.2"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="${seed + 3}" result="m"/>
    <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.30 0 0 0 0.80" result="ma"/>
    <feComposite in="s" in2="ma" operator="in"/>
  </filter>
  <filter id="print-ink-press" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="${seed + 5}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="1.1" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.3" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.6" intercept="-0.25"/></feComponentTransfer>
    <feMorphology in="s" operator="erode" radius="1.3" result="core"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="3" seed="${seed + 7}" result="m1"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.33" numOctaves="2" seed="${seed + 9}" result="m2"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.75 0 0 0 0.50" result="a1"/>
    <feColorMatrix in="m2" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.66" result="a2"/>
    <feComposite in="a1" in2="a2" operator="arithmetic" k1="1" k2="0" k3="0" k4="0" result="mott"/>
    <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="1" seed="${seed + 13}" result="sn"/>
    <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -14 0 0 0 10.4" result="salt"/>
    <feComposite in="mott" in2="salt" operator="in" result="density"/>
    <feComposite in="core" in2="density" operator="in" result="inner"/>
    <feComposite in="s" in2="core" operator="out" result="rim"/>
    <feMerge><feMergeNode in="inner"/><feMergeNode in="rim"/></feMerge>
  </filter>
  <filter id="print-ink-worn" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="3" seed="${seed + 21}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.35" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.7" intercept="-0.3"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.016 0.03" numOctaves="4" seed="${seed + 23}" result="m1"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  4.2 0 0 0 -1.25" result="a1"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${seed + 27}" result="sn"/>
    <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -9 0 0 0 6.6" result="salt"/>
    <feComposite in="a1" in2="salt" operator="in" result="density"/>
    <feComposite in="s" in2="density" operator="in"/>
  </filter>
  <filter id="print-ink-field" x="-1%" y="-1%" width="102%" height="102%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="${seed + 41}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.9" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" seed="${seed + 43}" result="m1"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="${seed + 45}" result="m2"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.22 0 0 0 0.84" result="a1"/>
    <feColorMatrix in="m2" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.16 0 0 0 0.9" result="a2"/>
    <feComposite in="a1" in2="a2" operator="arithmetic" k1="1" k2="0" k3="0" k4="0" result="mott"/>
    <feComposite in="d" in2="mott" operator="in"/>
  </filter>
  <filter id="print-edge-rough" x="-2%" y="-2%" width="104%" height="104%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${seed + 31}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.9" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</defs>`;
    document.body.appendChild(svg);
  };
})();
