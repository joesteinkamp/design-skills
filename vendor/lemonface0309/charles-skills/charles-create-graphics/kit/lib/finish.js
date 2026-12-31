/* Special finishes, applied through the artwork's own shapes so the piece stays the same piece.

   Mark what takes the finish in the piece:   <h1 class="title" data-finish="foil">...</h1>
   Options go on the same element as data-finish-* (angle, scale, palette, sat, depth, seed ...), first element wins.

     foil     hot-stamped foil in place of ink: palette "holo" (default), "gold", "silver", "copper", "rose"
     chrome   the shape as liquid chrome, reflecting a studio horizon
     glass    the shape as a pane of frosted glass over whatever lies under it
     prism    the shape as a clear prism: what lies under it splits into its colours

   How it runs: the renderer takes the piece without the marked elements (the base), then the marked elements alone
   (the mask), and Finish.apply() builds the material from the mask's shapes and lays it into the base. In a browser
   preview the marked elements simply show as ink. */
(function () {
  const P = window.Print;
  const F = (P.Finish = {});

  // In the piece: group marked elements by finish, and switch between the passes.
  P.finishGroups = function () {
    const groups = [];
    document.querySelectorAll('[data-finish]').forEach((el) => {
      if (el.classList.contains('print-hidden') || el.closest('.print-hidden')) return;
      const type = el.dataset.finish; let g = groups.find((x) => x.type === type);
      if (!g) { g = { type, params: {} }; groups.push(g); }
      for (const [k, v] of Object.entries(el.dataset)) if (k.startsWith('finish') && k !== 'finish') { const key = k.slice(6, 7).toLowerCase() + k.slice(7); if (!(key in g.params)) g.params[key] = isNaN(v) || v === '' ? v : parseFloat(v); }
    });
    return groups;
  };
  P.finishMode = function (mode, type) {
    let st = document.getElementById('print-finish-style');
    if (!st) { st = document.createElement('style'); st.id = 'print-finish-style'; document.head.appendChild(st); }
    if (!mode) { st.textContent = ''; return; }
    if (mode === 'base') { st.textContent = '[data-finish], [data-finish] * { visibility: hidden !important; }'; return; }
    // mask: only this finish's elements, as plain solid ink, clipped by whatever clips them in the piece
    st.textContent = `print-canvas * { visibility: hidden !important; }
      [data-finish="${type}"], [data-finish="${type}"] * { visibility: visible !important; mix-blend-mode: normal !important; filter: none !important; opacity: 1 !important; }
      .ps-shadow { filter: none !important; } html, body { background: transparent !important; }`;
  };

  /* ---- helpers on Float32 fields ---- */
  function blur(src, w, h, rad) {
    rad = Math.max(1, Math.round(rad)); let a = Float32Array.from(src), b = new Float32Array(w * h);
    for (let pass = 0; pass < 3; pass++) {
      for (let y = 0; y < h; y++) { let acc = 0; const row = y * w; for (let x = -rad; x < w; x++) { const xi = x + rad; if (xi < w) acc += a[row + xi]; const xo = x - rad - 1; if (xo >= 0) acc -= a[row + xo]; if (x >= 0) b[row + x] = acc / (Math.min(w - 1, x + rad) - Math.max(0, x - rad) + 1); } }
      for (let x = 0; x < w; x++) { let acc = 0; for (let y = -rad; y < h; y++) { const yi = y + rad; if (yi < h) acc += b[yi * w + x]; const yo = y - rad - 1; if (yo >= 0) acc -= b[yo * w + x]; if (y >= 0) a[y * w + x] = acc / (Math.min(h - 1, y + rad) - Math.max(0, y - rad) + 1); } }
    }
    return a;
  }
  const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
  const sstep = (a, b, v) => { let t = (v - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); };
  // mask value of a pixel: coverage times how much ink it carries
  // gain thickens faint line work; floor drops the haze of a scan (show-through, paper tone) so only ink takes the finish
  function maskField(mpx, W, H, gain, floor = 0) {
    const m = new Float32Array(W * H);
    for (let i = 0, q = 0; i < W * H; i++, q += 4) {
      const a = mpx[q + 3] / 255; if (!a) continue;
      const lum = (mpx[q] * 0.299 + mpx[q + 1] * 0.587 + mpx[q + 2] * 0.114) / 255;
      let v = a * (1 - lum); if (floor) v = (v - floor) / (1 - floor);
      m[i] = clamp01(v * gain);
    }
    return m;
  }
  function bounds(m, W, H, pad) {
    let x0 = W, y0 = H, x1 = -1, y1 = -1;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (m[y * W + x] > 0.02) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    if (x1 < 0) return null;
    return [Math.max(0, x0 - pad), Math.max(0, y0 - pad), Math.min(W, x1 + pad + 1), Math.min(H, y1 + pad + 1)];
  }

  const PALETTES = {
    holo: { dark: [0.16, 0.17, 0.22], hot: [1, 1, 1] },
    gold: { ramp: [[0.30, 0.19, 0.05], [0.72, 0.50, 0.16], [0.98, 0.82, 0.42], [1.0, 0.95, 0.74]], hot: [1, 0.98, 0.9] },
    silver: { ramp: [[0.20, 0.21, 0.23], [0.55, 0.57, 0.60], [0.86, 0.88, 0.90], [0.98, 0.99, 1.0]], hot: [1, 1, 1] },
    copper: { ramp: [[0.26, 0.10, 0.05], [0.66, 0.33, 0.20], [0.95, 0.62, 0.44], [1.0, 0.86, 0.74]], hot: [1, 0.95, 0.9] },
    rose: { ramp: [[0.30, 0.14, 0.14], [0.72, 0.42, 0.40], [0.96, 0.70, 0.66], [1.0, 0.90, 0.86]], hot: [1, 0.96, 0.95] },
  };
  const lin2s = (v) => 255 * P.toSrgb(clamp01(v));

  /* ---- foil ----
     params: palette, angle (deg, direction the rainbow runs), scale (CSS px for one full rainbow: about the piece's
             diagonal, so the whole piece is ONE sheet and each element shows a different part of one rainbow), sat 0..1,
             silver 0..1 (share of the foil that stays silver between rainbow bands), bend (how much the bands wander),
             form (how far the colour follows the drawing's own shading), depth (emboss strength), grain (paper tooth
             showing in the foil), gain and floor (shape the mask: thicken faint lines, drop a scan's haze), seed */
  F.foil = function (base, mpx, W, H, d, o) {
    if ((o.palette || 'holo') === 'holo' && o.model !== 'sheet') return foilLight(base, mpx, W, H, d, o);
    return foilSheet(base, mpx, W, H, d, o);
  };

  /* ---- holographic foil under one light ----
     How real holographic foil photographs: most of it is silver (the light reflected straight back), and the
     spectrum shows in one band of rings round the point where the light strikes, violet nearest that point and red
     farthest. Foil stamped over an engraving is pressed into the paper, so each form of the drawing (a wing, a petal)
     is a low dome, and the rings bend over each dome: the colour follows the anatomy instead of running across the
     piece like a gradient map. Where the metal turns away from the light it goes dark and grey, never dark yellow.
     params: light ("x y", fractions of the canvas: where the light strikes; default up and to the right of the
             foil's mass, so the band crosses it), reach (size of the band of colour, 1 = about the subject),
             silver (0..1, how much of the foil stays silver), sat, relief (how high the forms dome; 0 = flat),
             depth (press line), grain, gain, floor, seed */
  function foilLight(base, mpx, W, H, d, o) {
    o = Object.assign({ reach: 1, silver: 0.5, sat: 1, relief: 1, depth: 1, grain: 1, seed: 11, gain: 1.12, floor: 0 }, o);
    const m = maskField(mpx, W, H, o.gain, o.floor), bb = bounds(m, W, H, Math.round(6 * d)); if (!bb) return;
    // solid shapes (type, a filled ornament) against line work: the light and the rings are placed by the DRAWING
    // alone. Measured with the type included, a big foil title outweighed a small engraving: the colour landed on the
    // letters and the creature sat in a dim stretch (a judge: "a flat gradient on the type, no highlight")
    const core = blur(m, W, H, 1.2 * d); for (let i = 0; i < core.length; i++) core[i] = core[i] > 0.9 ? 1 : 0;
    const solid = blur(core, W, H, 2.5 * d), soft = blur(m, W, H, 3.2 * d);
    let M = 0, cx = 0, cy = 0;
    for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) { const i = y * W + x, v = m[i] * (1 - sstep(0.08, 0.45, solid[i])); if (v > 0.02) { M += v; cx += v * x; cy += v * y; } }
    if (M < 50) { M = 0; cx = 0; cy = 0; for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) { const v = m[y * W + x]; if (v > 0.02) { M += v; cx += v * x; cy += v * y; } } }
    if (!M) return; cx /= M; cy /= M;
    let s2 = 0;
    for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) { const i = y * W + x, v = m[i] * (1 - sstep(0.08, 0.45, solid[i])); if (v > 0.02) s2 += v * ((x - cx) * (x - cx) + (y - cy) * (y - cy)); }
    const s = Math.max(30 * d, Math.sqrt(s2 / M) || 30 * d);
    // the light strikes ON the subject, up and to one side of its centre: a white-hot core (the specular break real
    // foil shows under a lamp) with the rings of colour round it, instead of one sweep across the piece
    let Sx = cx + 0.55 * s, Sy = cy - 0.5 * s;
    if (typeof o.light === 'string' && o.light.trim()) { const [fx, fy] = o.light.trim().split(/[\s,]+/).map(parseFloat); if (isFinite(fx) && isFinite(fy)) { Sx = fx * W; Sy = fy * H; } }
    // relief: the drawing's lines filled into forms; each form a low dome, each engraved line a small ridge
    const body = blur(m, W, H, 4 * d); for (let i = 0; i < body.length; i++) body[i] = sstep(0.05, 0.3, body[i]);
    const R1 = Math.max(4 * d, s * 0.05), dome = blur(body, W, H, R1), dome2 = blur(body, W, H, R1 * 0.33), ridge = blur(m, W, H, 1.1 * d);
    const hgt = (i) => dome[i] + 0.55 * dome2[i];
    // normalise the slope so the steepest 5% of the forms tilt by about 1
    const sl = [];
    for (let y = bb[1] + 1; y < bb[3] - 1; y += 3) for (let x = bb[0] + 1; x < bb[2] - 1; x += 3) { const i = y * W + x; if (m[i] > 0.1) sl.push(Math.hypot(hgt(i + 1) - hgt(i - 1), hgt(i + W) - hgt(i - W))); }
    sl.sort((a, b) => a - b); const g95 = sl.length ? Math.max(1e-6, sl[Math.floor(sl.length * 0.95)]) : 1;
    const tooth = P.fbm(W, H, [1.6 * d, 0.8 * d], [1, 0.8], o.seed + 3), flake = P.white(W, H, o.seed + 4);
    const drift = P.fbm(W, H, [260 * d, 90 * d], [1, 0.5], o.seed + 6);
    // the spectrum from violet (nearest the light) to red (farthest), each hue at the lightness it has on real foil:
    // yellow and green bright, blue and violet deeper, so no hue goes muddy
    const STOPS = [[0.62, 0.16, 300], [0.66, 0.15, 268], [0.80, 0.13, 220], [0.88, 0.15, 165], [0.93, 0.15, 108], [0.83, 0.15, 62], [0.70, 0.17, 30]];
    const N = 512, SPEC = new Float32Array(N * 3);
    for (let k = 0; k < N; k++) {
      const t = (k / (N - 1)) * (STOPS.length - 1), j = Math.min(STOPS.length - 2, Math.floor(t)), u = t - j, A = STOPS[j], B = STOPS[j + 1];
      let hA = A[2], hB = B[2]; if (Math.abs(hB - hA) > 180) hB += hB < hA ? 360 : -360;
      const rgb = P.oklchToRgb(A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, ((hA + (hB - hA) * u) % 360 + 360) % 360);
      SPEC[k * 3] = P.toLin(rgb[0] / 255); SPEC[k * 3 + 1] = P.toLin(rgb[1] / 255); SPEC[k * 3 + 2] = P.toLin(rgb[2] / 255);
    }
    const sil = P.oklchToRgb(0.86, 0.018, 285).map((v) => P.toLin(v / 255));     // silver with the faint lilac of a hologram
    const r0 = 0.3 * s * o.reach, r1 = 2.15 * s * o.reach, shift = 0.5 * s * o.reach * o.relief;
    const px = base;
    for (let y = bb[1]; y < bb[3]; y++) {
      for (let x = bb[0]; x < bb[2]; x++) {
        const i = y * W + x, a = m[i], q = i * 4;
        // the press line: a thin shadow in the paper along the lower-right edge of the foil
        const xs = Math.min(W - 1, Math.max(0, x - Math.round(1.2 * d))), ys = Math.min(H - 1, Math.max(0, y - Math.round(1.5 * d)));
        const sh = clamp01(soft[ys * W + xs] - a) * 0.34 * o.depth;
        if (sh > 0.004) { px[q] *= 1 - sh; px[q + 1] *= 1 - sh; px[q + 2] *= 1 - sh; }
        if (a < 0.02 || x < 1 || y < 1 || x >= W - 1 || y >= H - 1) continue;
        const flat = o.flatOnly ? 1 : sstep(0.08, 0.45, solid[i]);
        // the surface's tilt: domed forms, plus each line's own ridge; type and filled shapes stay flat
        let nx = -(hgt(i + 1) - hgt(i - 1)) / g95, ny = -(hgt(i + W) - hgt(i - W)) / g95;
        const rx = -(ridge[i + 1] - ridge[i - 1]) * 2.2, ry = -(ridge[i + W] - ridge[i - W]) * 2.2;
        nx = (nx * (1 - flat) + rx * (1 - flat) * 0.35) * o.relief; ny = (ny * (1 - flat) + ry * (1 - flat) * 0.35) * o.relief;
        const nl = Math.hypot(nx, ny); if (nl > 1.6) { nx *= 1.6 / nl; ny *= 1.6 / nl; }
        // where this point reflects: its place, moved by its tilt, measured from where the light strikes
        const ex = x - Sx + nx * shift + drift[i] * 0.12 * s, ey = y - Sy + ny * shift + drift[i] * 0.08 * s;
        const dist = Math.hypot(ex, ey);
        // diffraction orders: violet to red, a silver gap, violet to red again, each order fainter (a grating's
        // banding; one smooth sweep was read as "a gradient map" four times)
        const tt = clamp01((dist - r0) / (r1 - r0)) * 2.3, order = Math.floor(tt), t = tt - order;
        const env = Math.pow(Math.sin(Math.PI * t), 0.7) * (1 - 0.22 * Math.min(order, 2));
        const hk = Math.min(N - 1, Math.max(0, Math.round((t + (flake[i] - 0.5) * 0.012 * o.grain) * (N - 1)))) * 3;
        // how much colour: none at the light itself (silver), full in the band, fading back to silver past red
        const band = sstep(r0 * 0.55, r0 * 1.25, dist) * (1 - sstep(r1 - 0.1 * s, r1 + 0.45 * s, dist));
        // brightness of the metal: brightest near the light and on slopes facing it, dark where it faces away
        const lx = -ex / (dist + 1), ly = -ey / (dist + 1);
        const face = nx * lx + ny * ly;
        // the core blazes nearly white; the metal falls off with distance and turns with the forms
        // the core is bright but keeps the hatching: blown to flat white it read as "lavender-white blotches"
        const core = Math.exp(-Math.pow(dist / (0.35 * r0 + 1), 2));
        let I = 0.7 + 0.42 * core + 0.16 * Math.exp(-Math.pow(dist / (1.3 * s * o.reach), 2)) + 0.34 * face + tooth[i] * 0.1 * o.grain + (flake[i] - 0.5) * 0.08 * o.grain;
        // flat foil (type) is metal, not grey ink: a bright streak runs across the letters on a diagonal, as a lamp
        // catches a stamped word, with no hue (a running hue read as gradient-filled text)
        const uu = ((x - bb[0]) * 0.8 + (y - bb[1]) * 0.6) / (Math.hypot(bb[2] - bb[0], bb[3] - bb[1]) + 1);
        const Iflat = 0.62 + 0.42 * Math.exp(-Math.pow((uu - 0.36) / 0.11, 2)) + 0.08 * (1 - uu) + tooth[i] * 0.06 * o.grain;
        I = Math.max(0.12, Math.min(1.25, I * (1 - flat) + Iflat * flat));
        // type and filled shapes stay silver with only a breath of colour: a hue running through letters reads as
        // gradient-filled text, not foil
        const satK = o.flatOnly ? 0 : o.sat * band * env * (1 - o.silver * 0.3) * sstep(0.34, 0.72, I) * (1 - 0.94 * flat);
        let r = sil[0] + (SPEC[hk] - sil[0]) * satK, g = sil[1] + (SPEC[hk + 1] - sil[1]) * satK, b = sil[2] + (SPEC[hk + 2] - sil[2]) * satK;
        r *= I; g *= I; b *= I;
        // a hot glint where a slope faces the light squarely, and along engraved lines whose ridge faces it
        const rf = (rx * lx + ry * ly) / (Math.hypot(rx, ry) + 0.15);
        const hot = Math.pow(clamp01(face - 0.55) * 2.2, 2) * 0.4 * (1 - flat) + Math.pow(clamp01(rf - 0.55) * 2.2, 3) * 0.3 * (1 - flat) * band;
        r += (1 - r) * hot; g += (1 - g) * hot; b += (1 - b) * hot;
        px[q] = px[q] * (1 - a) + lin2s(r) * a; px[q + 1] = px[q + 1] * (1 - a) + lin2s(g) * a; px[q + 2] = px[q + 2] * (1 - a) + lin2s(b) * a;
      }
    }
  }

  /* ---- foil-flat: type and solid shapes stamped in the same foil, read as bright silver with a slow sheen and no
     hue. Mark a foil stamp's title and value data-finish="foil-flat" and its picture data-finish="foil". */
  F['foil-flat'] = function (base, mpx, W, H, d, o) { return foilLight(base, mpx, W, H, d, Object.assign({}, o, { flatOnly: true })); };

  /* ---- foil as one sheet with a rainbow running across it (the first model; data-finish-model="sheet", and the
     metal palettes gold, silver, copper, rose) ---- */
  function foilSheet(base, mpx, W, H, d, o) {
    o = Object.assign({ palette: 'holo', angle: 28, scale: 900, sat: 1, silver: 0.2, bend: 0.2, form: 0.12, depth: 1, grain: 1, seed: 11, gain: 1.12, floor: 0 }, o);
    const m = maskField(mpx, W, H, o.gain, o.floor), bb = bounds(m, W, H, Math.round(6 * d)); if (!bb) return;
    const hgt = blur(m, W, H, 1.1 * d), soft = blur(m, W, H, 3.2 * d), dense = blur(m, W, H, 16 * d);
    // solid shapes (type, a filled ornament) are flat foil: no bevel. Only line work turns the light, line by line.
    const core = blur(m, W, H, 1.2 * d); for (let i = 0; i < core.length; i++) core[i] = core[i] > 0.9 ? 1 : 0;
    const solid = blur(core, W, H, 2.5 * d);
    const warp = P.fbm(W, H, [300 * d, 120 * d], [1, 0.5], o.seed + 1), warp2 = P.fbm(W, H, [420 * d, 150 * d], [1, 0.5], o.seed + 2);
    const tooth = P.fbm(W, H, [1.6 * d, 0.8 * d], [1, 0.8], o.seed + 3), flake = P.white(W, H, o.seed + 4);
    const cell = P.valueNoise(W, H, 5 * d, o.seed + 5);
    const ang = (o.angle * Math.PI) / 180, ux = Math.cos(ang), uy = Math.sin(ang), vx = Math.cos(ang + 1.9), vy = Math.sin(ang + 1.9);
    const L = o.scale * d, pal = PALETTES[o.palette] || PALETTES.holo, px = base;
    // the spectrum as 720 steps of hue at even lightness (OKLCH), so no one colour shouts and none goes muddy
    const SPEC = new Float32Array(720 * 3);
    for (let k = 0; k < 720; k++) { const rgb = P.oklchToRgb(0.78, 0.17, (k / 2 + 25) % 360); SPEC[k * 3] = P.toLin(rgb[0] / 255); SPEC[k * 3 + 1] = P.toLin(rgb[1] / 255); SPEC[k * 3 + 2] = P.toLin(rgb[2] / 255); }
    const lx = -0.55, ly = -0.65;                                 // light from the upper left
    for (let y = bb[1]; y < bb[3]; y++) {
      for (let x = bb[0]; x < bb[2]; x++) {
        const i = y * W + x, a = m[i], q = i * 4;
        // the press line: a thin shadow in the paper along the lower-right edge of the foil
        const xs = Math.min(W - 1, Math.max(0, x - Math.round(1.2 * d))), ys = Math.min(H - 1, Math.max(0, y - Math.round(1.5 * d)));
        const sh = clamp01(soft[ys * W + xs] - a) * 0.34 * o.depth;
        if (sh > 0.004) { px[q] *= 1 - sh; px[q + 1] *= 1 - sh; px[q + 2] *= 1 - sh; }
        if (a < 0.02) continue;
        const gx = (hgt[i + 1] || 0) - (hgt[i - 1] || 0), gy = (hgt[Math.min(W * H - 1, i + W)] || 0) - (hgt[Math.max(0, i - W)] || 0);
        const flat = sstep(0.08, 0.45, solid[i]), rise = 2.6 * o.depth * (1 - 0.85 * flat);
        const nx = -gx * rise + tooth[i] * 0.22 * o.grain, ny = -gy * rise + (flake[i] * 0.1 + cell[i] * 0.12) * o.grain;
        // where along the rainbow this point sits: position, a slow wander, and the tilt of the surface
        // (dense: where the artwork's lines crowd, the colour turns, so the rainbow follows the drawing's own shading)
        const ph = (x * ux + y * uy) / L + warp[i] * o.bend + dense[i] * o.form + (nx * ux + ny * uy) * 0.16 + cell[i] * 0.015 * o.grain;
        // light and dark bands across the sheet, and where it flares to white
        const band = 0.5 + 0.5 * Math.cos(6.2832 * ((x * vx + y * vy) / (L * 1.35) + warp2[i] * 0.55 + (nx * vx + ny * vy) * 0.3));
        const shade = clamp01(0.5 + 0.95 * (nx * lx + ny * ly));
        let r, g, b;
        if (pal.ramp) {
          const t = clamp01(band * 0.72 + shade * 0.38 - 0.05 + tooth[i] * 0.06 * o.grain) * (pal.ramp.length - 1), k = Math.min(pal.ramp.length - 2, Math.floor(t)), u = t - k;
          r = pal.ramp[k][0] + (pal.ramp[k + 1][0] - pal.ramp[k][0]) * u; g = pal.ramp[k][1] + (pal.ramp[k + 1][1] - pal.ramp[k][1]) * u; b = pal.ramp[k][2] + (pal.ramp[k + 1][2] - pal.ramp[k][2]) * u;
        } else {
          const hk = (((Math.floor((ph - Math.floor(ph)) * 720)) % 720) + 720) % 720 * 3;
          let rr = SPEC[hk], gg = SPEC[hk + 1], bl = SPEC[hk + 2];
          // keep a share of the sheet silver: the rainbow lives in bands, not everywhere
          const sat = o.sat * sstep(o.silver - 0.25, o.silver + 0.3, 0.5 + 0.5 * Math.sin(6.2832 * (ph * 0.37 + warp2[i] * 0.4)) + band * 0.25);
          const grey = 0.62;
          rr = grey + (rr - grey) * sat; gg = grey + (gg - grey) * sat; bl = grey + (bl - grey) * sat;
          // metal: the same hue runs from deep to blazing as the sheet turns to and from the light
          const I = 0.42 + 1.05 * Math.pow(band, 1.3) * (0.7 + 0.5 * shade);
          r = rr * I; g = gg * I; b = bl * I;
        }
        const hot = clamp01(Math.pow(band, 7) * 0.5 * shade + Math.pow(clamp01(shade - 0.62) * 2.6, 2) * 0.55 * (1 - flat));
        const tw = 1 + tooth[i] * 0.2 * o.grain + flake[i] * 0.06 * o.grain;
        r = (r + (pal.hot[0] - r) * hot) * tw; g = (g + (pal.hot[1] - g) * hot) * tw; b = (b + (pal.hot[2] - b) * hot) * tw;
        px[q] = px[q] * (1 - a) + lin2s(r) * a; px[q + 1] = px[q + 1] * (1 - a) + lin2s(g) * a; px[q + 2] = px[q + 2] * (1 - a) + lin2s(b) * a;
      }
    }
  };

  /* ---- chrome ----
     The shape swells into a dome, like a drop of metal, and mirrors a studio: pale sky above, a hard dark horizon,
     a floor that lifts toward the viewer, one window of light. Heavy shapes only (strokes of 12 px and up).
     params: swell (CSS px: how far in from the edge the dome rises; about a third of the stroke width), liquid 0..1
             (how much the reflections wander), tint (CSS colour), cool 0..1 (blue sky, warm floor), contrast, seed */
  F.chrome = function (base, mpx, W, H, d, o) {
    o = Object.assign({ swell: 8, liquid: 0.5, tint: '#ffffff', cool: 0.5, contrast: 1, seed: 21, gain: 1.15 }, o);
    const m = maskField(mpx, W, H, o.gain), bb = bounds(m, W, H, Math.round(8 * d)); if (!bb) return;
    // a dome: the mask blurred at four widths, so the surface keeps turning all the way across a stroke
    const hgt = new Float32Array(W * H);
    for (const k of [0.5, 1, 2, 4]) { const bl = blur(m, W, H, o.swell * k * d); for (let i = 0; i < hgt.length; i++) hgt[i] += bl[i] * m[i] * 0.25; }
    const soft = blur(m, W, H, 4 * d), edge = blur(m, W, H, 1.2 * d);
    const wx = P.fbm(W, H, [140 * d, 60 * d], [1, 0.5], o.seed), wy = P.fbm(W, H, [140 * d, 60 * d], [1, 0.5], o.seed + 9);
    const [tr, tg, tb] = P.parseColor(o.tint).map((v) => P.toLin(v / 255));
    const px = base, k = 5.2 * o.swell * d;
    for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) {
      const i = y * W + x, a = clamp01(edge[i] * 2 - 0.5) * (m[i] > 0.02 ? 1 : 0) || m[i], q = i * 4;
      const xs = Math.min(W - 1, Math.max(0, x - Math.round(2 * d))), ys = Math.min(H - 1, Math.max(0, y - Math.round(3 * d)));
      const sh = clamp01(soft[ys * W + xs] - m[i]) * 0.55;
      if (sh > 0.004) { px[q] *= 1 - sh; px[q + 1] *= 1 - sh; px[q + 2] *= 1 - sh; }
      if (m[i] < 0.02) continue;
      const gx = (hgt[i + 1] || 0) - (hgt[i - 1] || 0), gy = (hgt[Math.min(W * H - 1, i + W)] || 0) - (hgt[Math.max(0, i - W)] || 0);
      const nx = -gx * k + wx[i] * 0.5 * o.liquid, ny = -gy * k + wy[i] * 0.5 * o.liquid, len = Math.sqrt(nx * nx + ny * ny + 1);
      // reflect the view about the normal; read the studio along the reflected ray (e: -1 straight up ... +1 straight down)
      const e = (2 * ny) / (len * len) * 1.15, rx = (2 * nx) / (len * len);
      let v;
      if (e < 0) v = 0.98 - 0.5 * sstep(0, -0.9, e);                          // sky: white at the horizon, deepening overhead
      else if (e < 0.1) v = 0.98 - 0.94 * sstep(0, 0.035, e);                 // the horizon: a hard fall into dark
      else v = 0.04 + 0.5 * sstep(0.1, 1, e);                                 // floor: dark, lifting toward the viewer
      v += 0.5 * Math.pow(clamp01(1 - Math.abs(rx + 0.35) * 3.2), 2) * (e < 0 ? 1 : 0.25);   // a tall window, upper left
      v = clamp01(0.5 + (v - 0.5) * o.contrast);
      const sky = e < 0.035 ? 1 : 0, cr = 1 - o.cool * (sky ? 0.1 : -0.08), cb = 1 + o.cool * (sky ? 0.1 : -0.14);
      const aa = clamp01(m[i] * 1.2);
      px[q] = px[q] * (1 - aa) + lin2s(v * tr * cr) * aa; px[q + 1] = px[q + 1] * (1 - aa) + lin2s(v * tg) * aa; px[q + 2] = px[q + 2] * (1 - aa) + lin2s(v * tb * cb) * aa;
    }
  };

  /* ---- glass and prism: the shape is a pane; what is under it is seen through it ----
     glass params: blur (CSS px), frost (grain 0..1), tint (CSS colour), tintAmount 0..1, edge (rim light 0..1)
     prism params: shift (CSS px the view steps sideways), spread (CSS px the colours part by: 2 to 5), bulge (lens
     strength at the edges), angle, edge */
  function lens(base, mpx, W, H, d, o, prism) {
    const m = maskField(mpx, W, H, o.gain || 1.3), bb = bounds(m, W, H, Math.round(10 * d)); if (!bb) return;
    const src = Float32Array.from(base), rim = blur(m, W, H, 2.2 * d), body = blur(m, W, H, (o.bulge ? 26 : 9) * d), soft = blur(m, W, H, 7 * d);
    let blurred = null;
    if (!prism) {
      const rad = (o.blur ?? 9) * d; blurred = [0, 1, 2].map((c) => { const ch = new Float32Array(W * H); for (let i = 0; i < ch.length; i++) ch[i] = src[i * 4 + c]; return blur(ch, W, H, rad); });
    }
    const frost = P.white(W, H, (o.seed || 31) + 1), frost2 = P.fbm(W, H, [2.2 * d, 1 * d], [1, 0.7], (o.seed || 31) + 2);
    const [tr, tg, tb] = P.parseColor(o.tint || '#ffffff');
    const ang = ((o.angle ?? 20) * Math.PI) / 180, ux = Math.cos(ang), uy = Math.sin(ang), px = base;
    const samp = (x, y, c) => { x = x < 0 ? 0 : x > W - 1 ? W - 1 : x; y = y < 0 ? 0 : y > H - 1 ? H - 1 : y; const x0 = x | 0, y0 = y | 0, fx = x - x0, fy = y - y0, i = (y0 * W + x0) * 4 + c, i1 = (y0 * W + Math.min(W - 1, x0 + 1)) * 4 + c, j = (Math.min(H - 1, y0 + 1) * W + x0) * 4 + c, j1 = (Math.min(H - 1, y0 + 1) * W + Math.min(W - 1, x0 + 1)) * 4 + c; return (src[i] * (1 - fx) + src[i1] * fx) * (1 - fy) + (src[j] * (1 - fx) + src[j1] * fx) * fy; };
    for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) {
      const i = y * W + x, a = m[i], q = i * 4;
      const xs = Math.min(W - 1, Math.max(0, x - Math.round(3 * d))), ys = Math.min(H - 1, Math.max(0, y - Math.round(5 * d)));
      const sh = clamp01(soft[ys * W + xs] - a) * (o.shadow ?? 0.28);
      if (sh > 0.004) { px[q] = src[q] * (1 - sh); px[q + 1] = src[q + 1] * (1 - sh); px[q + 2] = src[q + 2] * (1 - sh); }
      if (a < 0.02) continue;
      const gx = (body[i + 1] || 0) - (body[i - 1] || 0), gy = (body[Math.min(W * H - 1, i + W)] || 0) - (body[Math.max(0, i - W)] || 0);
      const ex = (rim[i + 1] || 0) - (rim[i - 1] || 0), ey = (rim[Math.min(W * H - 1, i + W)] || 0) - (rim[Math.max(0, i - W)] || 0);
      let r, g, b;
      if (prism) {
        // each colour bends by a different amount: red least, blue most
        // the whole view steps sideways through the glass, and each colour steps a little further than the last
        const sp = (o.spread ?? 3.5) * d, sh0 = (o.shift ?? 14) * d, bend = (o.bulge ?? 0.3) * 260 * d;
        const dx = gx * bend + ux * sh0, dy = gy * bend + uy * sh0, ch = (k) => samp(x + dx + ux * sp * k + gx * bend * 0.35 * k, y + dy + uy * sp * k + gy * bend * 0.35 * k, k + 1);
        r = ch(-1); g = ch(0); b = ch(1);
        // a clear body lifts the view very slightly, and the cut edges throw a thin spectrum
        r += (255 - r) * 0.05; g += (255 - g) * 0.05; b += (255 - b) * 0.06;
        const fr = clamp01(Math.hypot(ex, ey) * 2.2), t = 6.2832 * ((x * ux + y * uy) / (26 * d));
        r += fr * 0.55 * (150 + 105 * Math.cos(t) - r); g += fr * 0.55 * (150 + 105 * Math.cos(t - 2.094) - g); b += fr * 0.55 * (150 + 105 * Math.cos(t + 2.094) - b);
      } else {
        const j = (o.frost ?? 0.6) * 5 * d, bx = x + frost2[i] * j + gx * 90 * d, by = y + frost[i] * j * 0.6 + gy * 90 * d, ii = Math.min(H - 1, Math.max(0, by | 0)) * W + Math.min(W - 1, Math.max(0, bx | 0));
        const ta = o.tintAmount ?? 0.2;
        r = blurred[0][ii] * (1 - ta) + tr * ta; g = blurred[1][ii] * (1 - ta) + tg * ta; b = blurred[2][ii] * (1 - ta) + tb * ta;
        const gr = 1 + frost[i] * 0.05 * (o.frost ?? 0.6); r *= gr; g *= gr; b *= gr;
      }
      // rim light: the bevel catches light on the upper left and holds a thin dark line on the lower right
      const edge = o.edge ?? 0.8, li = -(ex * 0.6 + ey * 0.8) * 9 * edge;
      if (li > 0) { r += (255 - r) * clamp01(li); g += (255 - g) * clamp01(li); b += (255 - b) * clamp01(li); } else { const dk = 1 - clamp01(-li) * 0.5; r *= dk; g *= dk; b *= dk; }
      px[q] = src[q] * (1 - a) + Math.min(255, r) * a; px[q + 1] = src[q + 1] * (1 - a) + Math.min(255, g) * a; px[q + 2] = src[q + 2] * (1 - a) + Math.min(255, b) * a;
    }
  }
  /* ---- blind emboss: the shape pressed up out of the paper, no ink, seen only as light and shadow ----
     params: depth (strength), size (CSS px of the bevel), sink (set to 1 to press it in instead of raising it) */
  F.emboss = function (base, mpx, W, H, d, o) {
    o = Object.assign({ depth: 1, size: 1.4, sink: 0 }, o);
    const m = maskField(mpx, W, H, 1.2), bb = bounds(m, W, H, Math.round(8 * d)); if (!bb) return;
    const hgt = blur(m, W, H, o.size * d), wide = blur(m, W, H, o.size * 3.5 * d), px = base, s = o.sink ? -1 : 1;
    for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) {
      const i = y * W + x, q = i * 4;
      const gx = (hgt[i + 1] || 0) - (hgt[i - 1] || 0), gy = (hgt[Math.min(W * H - 1, i + W)] || 0) - (hgt[Math.max(0, i - W)] || 0);
      const wx = (wide[i + 1] || 0) - (wide[i - 1] || 0), wy = (wide[Math.min(W * H - 1, i + W)] || 0) - (wide[Math.max(0, i - W)] || 0);
      // light from the upper left: slopes facing it lift toward paper white, slopes facing away fall into shade
      const li = s * (gx * 0.6 + gy * 0.8) * 2.2 * o.depth + s * (wx * 0.6 + wy * 0.8) * 2.4 * o.depth;
      if (Math.abs(li) < 0.002) continue;
      if (li < 0) { const k = clamp01(-li) * 0.9; px[q] += (255 - px[q]) * k; px[q + 1] += (255 - px[q + 1]) * k; px[q + 2] += (255 - px[q + 2]) * k; }
      else { const k = 1 - clamp01(li) * 0.55; px[q] *= k; px[q + 1] *= k * 0.985; px[q + 2] *= k * 0.96; }
    }
  };

  F.glass = (base, mpx, W, H, d, o) => lens(base, mpx, W, H, d, o, false);
  F.prism = (base, mpx, W, H, d, o) => lens(base, mpx, W, H, d, o, true);

  // Apply every group to the base image, in order. base and masks are ImageData.
  F.apply = function (baseData, groups, dpr) {
    const W = baseData.width, H = baseData.height, px = Float32Array.from(baseData.data);
    for (const g of groups) { const fn = F[g.type]; if (!fn) { console.warn('finish: unknown finish ' + g.type); continue; } fn(px, g.mask.data, W, H, dpr, g.params || {}); }
    for (let i = 0; i < px.length; i++) baseData.data[i] = px[i];
    return baseData;
  };

  P.upgradeFinishes = async function () {};
})();
