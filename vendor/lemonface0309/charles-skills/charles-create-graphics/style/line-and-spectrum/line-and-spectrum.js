/* Line and spectrum: the drawn parts of the picture, as SVG in canvas px (the sheet is 1080 x 1534).
   Each LS.<part>({...}) returns SVG markup. Put them, back to front, in ONE <svg class="pic"> and fill it at the end
   of <body> (it runs before the kit builds the page):
     <svg class="pic" viewBox="0 0 1080 1534"></svg>
     <script>document.querySelector('svg.pic').innerHTML = [LS.sky({...}), LS.plane({...}), LS.sphere({...})].join('');</script>
   Angles are degrees, 0 = pointing right, growing clockwise (SVG's y runs down). sw is a line's width in px:
   LS.SW (2) unless a part says otherwise; one weight for every ruled line on a sheet.
   Colours: any CSS colour, LS.INK.<name>, or LS.spectrum(n) for n flat steps of the printed spectrum. */
(function () {
  const LS = {};
  LS.SW = 2;
  let uid = 0;
  const nid = (p) => `ls-${p}-${++uid}`;
  const f = (n) => (Math.round(n * 100) / 100).toString();
  const rad = (d) => (d * Math.PI) / 180;
  const pts = (a) => a.map((p) => `${f(p[0])},${f(p[1])}`).join(' ');
  const col = (o, i, n, dflt) => (Array.isArray(o) ? o[i % o.length] : o || dflt);

  /* ---- colour: the spectrum as the set's printed inks (OKLCH measured on the originals) ---- */
  // Order runs yellow > amber > orange > red > magenta > violet > blue (> teal > green on about half the set).
  // Lightness FALLS from yellow to violet: these are inks, not a screen's rainbow.
  const STOPS = [
    ['yellow', 0.86, 0.150, 105], ['amber', 0.79, 0.155, 84], ['orange', 0.63, 0.155, 50], ['red', 0.48, 0.170, 25],
    ['magenta', 0.48, 0.165, -8], ['violet', 0.36, 0.130, -60], ['blue', 0.45, 0.165, -97], ['teal', 0.57, 0.090, -150],
    ['green', 0.52, 0.105, -212],
  ];
  function hex(L, C, H) {
    for (let c = C; c >= 0; c -= 0.004) {
      const a = c * Math.cos(rad(H)), b = c * Math.sin(rad(H));
      const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
      const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
      const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
      const rgb = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s];
      if (rgb.every((v) => v > -0.002 && v < 1.002)) {
        return '#' + rgb.map((v) => {
          v = Math.min(1, Math.max(0, v));
          v = v <= 0.0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - 0.055;
          return Math.round(v * 255).toString(16).padStart(2, '0');
        }).join('');
      }
    }
    return '#000000';
  }
  LS.INK = Object.fromEntries(STOPS.map(([k, L, C, H]) => [k, hex(L, C, H)]));
  // n flat steps between two stops (names or indexes). Defaults: yellow to blue. {from:'yellow', to:'green'} adds teal
  // and green; {from:'blue', to:'yellow'} runs it backwards.
  LS.spectrum = (n, o = {}) => {
    const ix = (k, d) => (k === undefined ? d : typeof k === 'number' ? k : STOPS.findIndex((s) => s[0] === k));
    const a = ix(o.from, 0), b = ix(o.to, 6);
    const out = [];
    for (let i = 0; i < n; i++) {
      const t = n === 1 ? a : a + ((b - a) * i) / (n - 1);
      const k = Math.min(Math.floor(t), STOPS.length - 2), u = t - k;
      const p = STOPS[k], q = STOPS[k + 1];
      out.push(hex(p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u, p[3] + (q[3] - p[3]) * u));
    }
    return out;
  };

  /* ---- grounds ---- */
  // A drawn sky: a vertical ramp over x, y, w, h (default the whole sheet), stops [[0..1 down the rect, colour], ...].
  // LS.SKY.dusk and LS.SKY.night are the set's two skies, measured as fractions of the sheet's height.
  LS.SKY = {
    dusk: [[0.05, '#13182D'], [0.30, '#2B2A5F'], [0.50, '#1C3F9B'], [0.65, '#476FC4'], [0.72, '#B0B9DF'],
      [0.76, '#E1C4BF'], [0.79, '#C66446'], [0.81, '#983537']],
    night: [[0, '#202140'], [0.30, '#2E3466'], [0.50, '#55608F'], [0.62, '#98A1BF'], [0.68, '#CBD0D7']],
  };
  LS.sky = (o = {}) => {
    const W = o.W || 1080, H = o.H || 1534, x = o.x || 0, y = o.y || 0, w = o.w || W, h = o.h || H;
    const st = o.stops || LS.SKY.night, id = nid('sky');
    const s = st.map(([p, c]) => `<stop offset="${f(p)}" stop-color="${c}"/>`).join('');
    return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">${s}</linearGradient></defs>`
      + `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="url(#${id})"/>`;
  };

  /* ---- flat steps ---- */
  // A straight band of flat steps side by side along its length: x, y, w (length), h (thickness), angle about its
  // centre, colours (or n, from, to), gap (px of ground between steps).
  LS.band = (o) => {
    const cs = o.colours || LS.spectrum(o.n || 7, o), n = cs.length, g = o.gap || 0;
    const sw = (o.w - (n - 1) * g) / n, cx = o.x + o.w / 2, cy = o.y + o.h / 2;
    const r = cs.map((c, i) => `<rect x="${f(o.x + i * (sw + g))}" y="${f(o.y)}" width="${f(sw + (g ? 0 : 0.6))}" height="${f(o.h)}" fill="${c}"/>`).join('');
    return `<g transform="rotate(${o.angle || 0} ${f(cx)} ${f(cy)})">${r}</g>`;
  };
  // A ribbon along a path: pts [[x,y],...] (LS.wave or LS.zigzag make them), w its width, split ALONG its length into
  // flat lanes, one colour each (colours, or n with from/to). The lanes keep their order through every turn.
  LS.ribbon = (o) => {
    const cs = o.colours || LS.spectrum(o.n || 7, o), n = cs.length, P = o.pts;
    const off = (d) => P.map((p, i) => {
      const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)];
      const n1 = norm(i > 0 ? seg(P[i - 1], p) : seg(p, b)), n2 = norm(i < P.length - 1 ? seg(p, P[i + 1]) : seg(a, p));
      let mx = n1[0] + n2[0], my = n1[1] + n2[1];
      const ml = Math.hypot(mx, my) || 1; mx /= ml; my /= ml;
      const k = d / Math.max(0.25, mx * n1[0] + my * n1[1]);
      return [p[0] + mx * k, p[1] + my * k];
    });
    let s = '';
    for (let i = 0; i < n; i++) {
      const d0 = -o.w / 2 + (i * o.w) / n, d1 = d0 + o.w / n + (i < n - 1 ? 0.5 : 0);
      s += `<polygon points="${pts([...off(d0), ...off(d1).reverse()])}" fill="${cs[i]}"/>`;
    }
    return s;
  };
  const seg = (a, b) => [b[0] - a[0], b[1] - a[1]];
  const norm = (v) => { const l = Math.hypot(v[0], v[1]) || 1; return [-v[1] / l, v[0] / l]; };
  // Points for ribbons and lines: a sine wave from x0 to x1 about y, or a zigzag through given corners.
  LS.wave = (o) => {
    const out = [], step = o.step || 6;
    for (let x = o.x0; x <= o.x1 + 0.01; x += step) out.push([x, o.y + o.amp * Math.sin(rad(((x - o.x0) / o.period) * 360 + (o.phase || 0)))]);
    return out;
  };
  // Annular sectors from one centre: a fan of flat wedges (r0 0) or rainbow arcs. Steps run round the angle
  // (`by: 'angle'`, the default: each wedge one colour) or out along the radius (`by: 'radius'`: concentric bands).
  LS.sectors = (o) => {
    const cs = o.colours || LS.spectrum(o.n || 7, o), n = cs.length, r0 = o.r0 || 0, by = o.by || 'angle';
    let s = '';
    for (let i = 0; i < n; i++) {
      const [a0, a1, ra, rb] = by === 'angle'
        ? [o.a0 + ((o.a1 - o.a0) * i) / n, o.a0 + ((o.a1 - o.a0) * (i + (i < n - 1 ? 1.04 : 1))) / n, r0, o.r1]
        : [o.a0, o.a1, r0 + ((o.r1 - r0) * i) / n, r0 + ((o.r1 - r0) * (i + 1)) / n + 0.5];
      s += `<path d="${annulus(o.cx, o.cy, ra, rb, a0, a1)}" fill="${cs[i]}"/>`;
    }
    return s;
  };
  function annulus(cx, cy, r0, r1, a0, a1) {
    const P = (r, a) => `${f(cx + r * Math.cos(rad(a)))} ${f(cy + r * Math.sin(rad(a)))}`;
    const big = Math.abs(a1 - a0) > 180 ? 1 : 0, sw = a1 > a0 ? 1 : 0;
    if (r0 <= 0) return `M${f(cx)} ${f(cy)} L${P(r1, a0)} A${f(r1)} ${f(r1)} 0 ${big} ${sw} ${P(r1, a1)} Z`;
    return `M${P(r0, a0)} L${P(r1, a0)} A${f(r1)} ${f(r1)} 0 ${big} ${sw} ${P(r1, a1)} L${P(r0, a1)} A${f(r0)} ${f(r0)} 0 ${big} ${1 - sw} ${P(r0, a0)} Z`;
  }

  /* ---- ruled lines (one weight) ---- */
  // Lines from one point: a fan or sunburst. n lines from radius r0 to r1 between angles a0 and a1 (both ends drawn).
  // ry < 1 squashes the circle to an ellipse, turned by `turn`. stroke: a colour, or an array (LS.spectrum(n)).
  // taper: px. Each ray becomes a spike that width at r0, thinning to a point at r1: a lit rim's fringe.
  LS.rays = (o) => {
    const n = o.n || 60, ry = o.ry || 1, t = rad(o.turn || 0), sw = o.sw || LS.SW, r0 = o.r0 || 0;
    let s = '';
    for (let i = 0; i < n; i++) {
      const a = rad(o.a0 + ((o.a1 - o.a0) * i) / Math.max(1, n - 1)), c = Math.cos(a), d = Math.sin(a) * ry;
      const P = (r) => [o.cx + r * (c * Math.cos(t) - d * Math.sin(t)), o.cy + r * (c * Math.sin(t) + d * Math.cos(t))];
      const r1 = Array.isArray(o.r1) ? o.r1[i % o.r1.length] : o.r1;
      const [p, q] = [P(r0), P(r1)];
      if (o.taper) {
        const dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, nx = (-dy / l) * o.taper / 2, ny = (dx / l) * o.taper / 2;
        s += `<polygon points="${pts([[p[0] + nx, p[1] + ny], q, [p[0] - nx, p[1] - ny]])}" fill="${col(o.stroke, i, n, '#EEEBE5')}"/>`;
      } else s += `<line x1="${f(p[0])}" y1="${f(p[1])}" x2="${f(q[0])}" y2="${f(q[1])}" stroke="${col(o.stroke, i, n, '#EEEBE5')}" stroke-width="${sw}"/>`;
    }
    return `<g stroke-linecap="${o.cap || 'butt'}" opacity="${o.opacity ?? 1}">${s}</g>`;
  };
  // Parallel rules filling a rectangle x, y, w, h turned by `angle` about its centre: rules run along w, `pitch` apart.
  LS.rules = (o) => {
    const id = nid('clip'), sw = o.sw || LS.SW, cx = o.x + o.w / 2, cy = o.y + o.h / 2, n = Math.floor(o.h / o.pitch) + 1;
    let s = '';
    for (let i = 0; i < n; i++) {
      const y = o.y + i * o.pitch + sw / 2;
      s += `<line x1="${f(o.x)}" y1="${f(y)}" x2="${f(o.x + o.w)}" y2="${f(y)}" stroke="${col(o.stroke, i, n, '#EEEBE5')}" stroke-width="${sw}"/>`;
    }
    return `<defs><clipPath id="${id}"><rect x="${f(o.x)}" y="${f(o.y)}" width="${f(o.w)}" height="${f(o.h)}"/></clipPath></defs>`
      + `<g transform="rotate(${o.angle || 0} ${f(cx)} ${f(cy)})" opacity="${o.opacity ?? 1}"><g clip-path="url(#${id})">${s}</g></g>`;
  };
  // A ruled face: parallel rules at `angle`, `pitch` apart, filling a polygon (poly [[x,y],...]) or a disc
  // (circle [cx, cy, r]): a mountain's or pyramid's face, a ruled disc, a see-through tint.
  LS.hatch = (o) => {
    const id = nid('hclip'), sw = o.sw || LS.SW, P = o.poly || [];
    const shape = o.circle ? `<circle cx="${f(o.circle[0])}" cy="${f(o.circle[1])}" r="${f(o.circle[2])}"/>` : `<polygon points="${pts(P)}"/>`;
    const xs = o.circle ? [o.circle[0] - o.circle[2], o.circle[0] + o.circle[2]] : P.map((p) => p[0]);
    const ys = o.circle ? [o.circle[1] - o.circle[2], o.circle[1] + o.circle[2]] : P.map((p) => p[1]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
    const R = Math.hypot(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) / 2 + o.pitch;
    let s = '';
    for (let y = -R, i = 0; y <= R; y += o.pitch, i++) s += `<line x1="${f(cx - R)}" y1="${f(cy + y)}" x2="${f(cx + R)}" y2="${f(cy + y)}" stroke="${col(o.stroke, i, 0, '#EEEBE5')}" stroke-width="${sw}"/>`;
    return `<defs><clipPath id="${id}">${shape}</clipPath></defs>`
      + `<g clip-path="url(#${id})" opacity="${o.opacity ?? 1}"><g transform="rotate(${o.angle || 0} ${f(cx)} ${f(cy)})">${s}</g></g>`;
  };
  // A ruled plane in perspective: corners [far-left, far-right, near-right, near-left] as [[x,y],...]. nu lines run
  // from far to near (converging), nv cross lines are spaced by perspective. fade: the far edge's opacity (0..1).
  LS.plane = (o) => {
    const [p0, p1, p2, p3] = o.corners, Hm = homog(p0, p1, p2, p3), sw = o.sw || LS.SW, st = o.stroke || '#EEEBE5';
    let s = '';
    for (let i = 0; i <= o.nu; i++) { const u = i / o.nu, a = Hm(u, 0), b = Hm(u, 1); s += ln(a, b, st, sw); }
    for (let j = 0; j <= o.nv; j++) { const v = j / o.nv, a = Hm(0, v), b = Hm(1, v); s += ln(a, b, st, sw); }
    if (o.fade === undefined || o.fade >= 1) return `<g stroke-linecap="square">${s}</g>`;
    const id = nid('fade'), m = nid('mask'), A = Hm(0.5, 0), B = Hm(0.5, 1);
    return `<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(A[0])}" y1="${f(A[1])}" x2="${f(B[0])}" y2="${f(B[1])}">`
      + `<stop offset="0" stop-color="#fff" stop-opacity="${o.fade}"/><stop offset="${o.fadeTo ?? 0.6}" stop-color="#fff"/></linearGradient>`
      + `<mask id="${m}" maskUnits="userSpaceOnUse" x="-50000" y="-50000" width="100000" height="100000"><rect x="-50000" y="-50000" width="100000" height="100000" fill="url(#${id})"/></mask></defs>`
      + `<g mask="url(#${m})" stroke-linecap="square">${s}</g>`;
  };
  const ln = (a, b, st, sw) => `<line x1="${f(a[0])}" y1="${f(a[1])}" x2="${f(b[0])}" y2="${f(b[1])}" stroke="${st}" stroke-width="${sw}"/>`;
  function homog(p0, p1, p2, p3) {
    const [x0, y0] = p0, [x1, y1] = p1, [x2, y2] = p2, [x3, y3] = p3;
    const sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3;
    let a, b, c, d, e, g, h, k;
    if (Math.abs(sx) < 1e-9 && Math.abs(sy) < 1e-9) { a = x1 - x0; b = x2 - x1; c = x0; d = y1 - y0; e = y2 - y1; g = y0; h = 0; k = 0; }
    else {
      const dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, det = dx1 * dy2 - dx2 * dy1;
      h = (sx * dy2 - dx2 * sy) / det; k = (dx1 * sy - sx * dy1) / det;
      a = x1 - x0 + h * x1; b = x3 - x0 + k * x3; c = x0; d = y1 - y0 + h * y1; e = y3 - y0 + k * y3; g = y0;
    }
    return (u, v) => { const w = h * u + k * v + 1; return [(a * u + b * v + c) / w, (d * u + e * v + g) / w]; };
  }

  /* ---- wire solids (3D, drawn flat) ---- */
  // Orientation for every solid: tilt (positive tips its top toward you, so you look down on it), yaw (about the
  // vertical), turn (in the sheet's plane, clockwise). back: the opacity of lines on the far side (0 hides them; the
  // set's wire solids are see-through).
  function rot(o) {
    const t = rad(o.tilt || 0), y = rad(o.yaw || 0), z = -rad(o.turn || 0);
    return ([x0, y0, z0]) => {
      let x = x0, yy = y0 * Math.cos(t) - z0 * Math.sin(t), zz = y0 * Math.sin(t) + z0 * Math.cos(t);
      [x, zz] = [x * Math.cos(y) + zz * Math.sin(y), -x * Math.sin(y) + zz * Math.cos(y)];
      [x, yy] = [x * Math.cos(z) - yy * Math.sin(z), x * Math.sin(z) + yy * Math.cos(z)];
      return [x, yy, zz];
    };
  }
  const scr = (o, p) => [o.cx + p[0], o.cy - p[1]];
  // A polyline of 3D points (with a visibility test per point) drawn front at full strength, back at `back`.
  function wire(o, P3, vis, st, sw) {
    let front = '', back = '', run = [], side = null;
    const flush = () => { if (run.length > 1) { const d = 'M' + run.map((p) => `${f(p[0])} ${f(p[1])}`).join(' L'); if (side) front += d; else back += d; } };
    P3.forEach((p, i) => {
      const v = vis(p, i);
      if (side !== null && v !== side) { const last = run[run.length - 1]; flush(); run = [last]; }
      side = v; run.push(scr(o, p));
    });
    flush();
    const b = o.back ?? 0.4;
    return (front ? `<path d="${front}" fill="none" stroke="${st}" stroke-width="${sw}"/>` : '')
      + (back && b > 0 ? `<path d="${back}" fill="none" stroke="${st}" stroke-width="${sw}" opacity="${b}"/>` : '');
  }
  // A wire sphere: lat parallels and lon meridians. fill: a colour for the disc behind the wire (none by default).
  LS.sphere = (o) => {
    const R = rot(o), r = o.r, sw = o.sw || LS.SW, st = o.stroke || '#EEEBE5', K = 120;
    let s = o.fill ? `<circle cx="${f(o.cx)}" cy="${f(o.cy)}" r="${f(r)}" fill="${o.fill}"/>` : '';
    const vis = (p) => p[2] >= 0;
    for (let i = 1; i < (o.lat ?? 12); i++) {
      const phi = -90 + (180 * i) / (o.lat ?? 12), ring = [];
      for (let k = 0; k <= K; k++) { const th = (360 * k) / K; ring.push(R([r * Math.cos(rad(phi)) * Math.cos(rad(th)), r * Math.sin(rad(phi)), r * Math.cos(rad(phi)) * Math.sin(rad(th))])); }
      s += wire(o, ring, vis, st, sw);
    }
    for (let j = 0; j < (o.lon ?? 16); j++) {
      const th = (180 * j) / (o.lon ?? 16), ring = [];
      for (let k = 0; k <= K; k++) { const phi = (360 * k) / K; ring.push(R([r * Math.cos(rad(phi)) * Math.cos(rad(th)), r * Math.sin(rad(phi)), r * Math.cos(rad(phi)) * Math.sin(rad(th))])); }
      s += wire(o, ring, vis, st, sw);
    }
    if (o.outline !== false) s += `<circle cx="${f(o.cx)}" cy="${f(o.cy)}" r="${f(r)}" fill="none" stroke="${st}" stroke-width="${sw}"/>`;
    return `<g stroke-linejoin="round">${s}</g>`;
  };
  // A cone or cylinder (or a frustum: r2) of n strips from base to top, h long on its axis. fill: an array of colours
  // for the strips in order round the solid (LS.spectrum(n) gives the stepped spectrum), or none for a bare wire.
  // cap: a colour for the base's open end. Strips are painted far to near, so the solid hides itself.
  LS.solid = (o) => {
    const R = rot(o), n = o.n || 24, r = o.r, r2 = o.r2 ?? (o.kind === 'cylinder' ? r : 0), h = o.h;
    const sw = o.sw || LS.SW, st = o.stroke || 'none', fl = o.fill, polys = [];
    const ring = (y, rr) => Array.from({ length: n + 1 }, (_, k) => R([rr * Math.cos(rad((360 * k) / n)), y, rr * Math.sin(rad((360 * k) / n))]));
    const A = ring(-h / 2, r), B = ring(h / 2, r2);
    for (let i = 0; i < n; i++) {
      const q = [A[i], A[i + 1], B[i + 1], B[i]];
      polys.push({ q, z: q.reduce((s, p) => s + p[2], 0) / 4, fill: Array.isArray(fl) ? fl[i % fl.length] : fl || 'none' });
    }
    if (o.cap) polys.push({ q: A.slice(0, n), z: A.slice(0, n).reduce((s, p) => s + p[2], 0) / n + (o.capLift ?? 0), fill: o.cap });
    polys.sort((a, b) => a.z - b.z);
    const s = polys.map((p) => `<polygon points="${pts(p.q.map((x) => scr(o, x)))}" fill="${p.fill}" stroke="${p.fill === 'none' ? st : (o.seams || p.fill)}" stroke-width="${p.fill === 'none' ? sw : (o.seams ? sw : 0.6)}"/>`).join('');
    return `<g stroke-linejoin="round">${s}</g>`;
  };
  // A wire torus (a ring of tube): R the ring's radius, r the tube's, nu rings round the tube, nv circles round the
  // ring. Lines on the far side of the tube take `back`.
  LS.torus = (o) => {
    const Rt = rot(o), sw = o.sw || LS.SW, st = o.stroke || '#EEEBE5', K = 140, NU = o.nu ?? 36, NV = o.nv ?? 10;
    const P = (u, v) => [(o.R + o.r * Math.cos(v)) * Math.cos(u), o.r * Math.sin(v), (o.R + o.r * Math.cos(v)) * Math.sin(u)];
    const N = (u, v) => Rt([Math.cos(v) * Math.cos(u), Math.sin(v), Math.cos(v) * Math.sin(u)]);
    let s = '';
    for (let i = 0; i < NU; i++) {
      const u = (2 * Math.PI * i) / NU, line = [], vis = [];
      for (let k = 0; k <= K / 3; k++) { const v = (2 * Math.PI * k) / (K / 3); line.push(Rt(P(u, v))); vis.push(N(u, v)[2] >= 0); }
      s += wire(o, line, (p, j) => vis[j], st, sw);
    }
    for (let j = 0; j < NV; j++) {
      const v = (2 * Math.PI * j) / NV, line = [], vis = [];
      for (let k = 0; k <= K; k++) { const u = (2 * Math.PI * k) / K; line.push(Rt(P(u, v))); vis.push(N(u, v)[2] >= 0); }
      s += wire(o, line, (p, i) => vis[i], st, sw);
    }
    return `<g stroke-linejoin="round">${s}</g>`;
  };
  // Orbits: n ellipses (rx, ry) about one centre, turned step by step from turn0 to turn1: a ring woven of hairlines.
  LS.orbits = (o) => {
    const n = o.n || 24, sw = o.sw || LS.SW;
    let s = '';
    for (let i = 0; i < n; i++) {
      const t = (o.turn0 || 0) + (((o.turn1 ?? 180) - (o.turn0 || 0)) * i) / n;
      s += `<ellipse cx="${f(o.cx)}" cy="${f(o.cy)}" rx="${f(o.rx)}" ry="${f(o.ry)}" transform="rotate(${f(t)} ${f(o.cx)} ${f(o.cy)})" fill="none" stroke="${col(o.stroke, i, n, '#EEEBE5')}" stroke-width="${sw}"/>`;
    }
    return `<g opacity="${o.opacity ?? 1}">${s}</g>`;
  };

  /* ---- light: graded colour at an edge ---- */
  // A bar lit at one end: from (x, y) at `angle`, `len` long, `w` thick; flat colour from the hard end, fading to
  // nothing over its last `fade` px. Light on dark or dark on light; `to` shifts the hue as it fades.
  // soft: px over which the bar's long sides soften (the set's beams: 2 to 3); fade: 0 makes a flat beam.
  LS.glowBar = (o) => {
    const id = nid('gb'), a = rad(o.angle || 0), x2 = o.x + o.len * Math.cos(a), y2 = o.y + o.len * Math.sin(a);
    const k = Math.min(0.9999, Math.max(0, 1 - (o.fade ?? o.len * 0.6) / o.len)), to = o.to || o.colour;
    const nx = -Math.sin(a) * o.w / 2, ny = Math.cos(a) * o.w / 2;
    return `<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(o.x)}" y1="${f(o.y)}" x2="${f(x2)}" y2="${f(y2)}">`
      + `<stop offset="0" stop-color="${o.colour}"/><stop offset="${f(k)}" stop-color="${o.colour}"/><stop offset="1" stop-color="${to}" stop-opacity="0"/></linearGradient></defs>`
      + (o.soft ? `<filter id="${id}s" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${f(o.soft / 2)}"/></filter>` : '')
      + `<polygon points="${pts([[o.x + nx, o.y + ny], [x2 + nx, y2 + ny], [x2 - nx, y2 - ny], [o.x - nx, o.y - ny]])}" fill="url(#${id})"${o.soft ? ` filter="url(#${id}s)"` : ''}/>`;
  };
  // A halo round a disc or star: colour at radius r falling to nothing at r + spread (put the disc on top of it).
  LS.halo = (o) => {
    const id = nid('halo'), R = o.r + o.spread;
    return `<defs><radialGradient id="${id}" gradientUnits="userSpaceOnUse" cx="${f(o.cx)}" cy="${f(o.cy)}" r="${f(R)}">`
      + `<stop offset="${f(o.r / R)}" stop-color="${o.colour}" stop-opacity="${o.opacity ?? 1}"/><stop offset="1" stop-color="${o.colour}" stop-opacity="0"/></radialGradient></defs>`
      + `<circle cx="${f(o.cx)}" cy="${f(o.cy)}" r="${f(R)}" fill="url(#${id})"/>`;
  };
  // A horizon's glow across x0..x1: the ground brightens over `above` px to `colour` at y, and falls back over
  // `below` px (the set: above about 0.16 of the width, below about 0.06). stops: [[0..1 of `above`, colour], ...]
  // to pass through other hues on the way up (a dusk).
  LS.horizon = (o) => {
    const id = nid('hz'), y0 = o.y - o.above, y1 = o.y + o.below, H = y1 - y0, k = o.above / H;
    const mid = (o.stops || []).map(([p, c]) => `<stop offset="${f(p * k)}" stop-color="${c}" stop-opacity="${f(p)}"/>`).join('');
    return `<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="0" y1="${f(y0)}" x2="0" y2="${f(y1)}">`
      + `<stop offset="0" stop-color="${o.colour}" stop-opacity="0"/>${mid}<stop offset="${f(k)}" stop-color="${o.colour}"/>`
      + `<stop offset="1" stop-color="${o.colour}" stop-opacity="0"/></linearGradient></defs>`
      + `<rect x="${f(o.x0 ?? 0)}" y="${f(y0)}" width="${f((o.x1 ?? 1080) - (o.x0 ?? 0))}" height="${f(H)}" fill="url(#${id})"/>`;
  };
  // A tapered comb: a colour's edge that fades by line width. Over the rectangle x, y, w (along the edge), h (depth),
  // wedges `pitch` apart start solid at `from` ('top' or 'bottom' of the rectangle) and thin to points across h.
  // angle turns it about its centre.
  LS.comb = (o) => {
    const n = Math.ceil(o.w / o.pitch), top = (o.from || 'top') === 'top', cx = o.x + o.w / 2, cy = o.y + o.h / 2;
    const yb = top ? o.y : o.y + o.h, yt = top ? o.y + o.h : o.y;
    let s = '';
    for (let i = 0; i < n; i++) {
      const x0 = o.x + i * o.pitch;
      s += `<polygon points="${pts([[x0, yb], [x0 + o.pitch + 0.4, yb], [x0 + o.pitch / 2, yt]])}"/>`;
    }
    return `<g fill="${o.colour}" transform="rotate(${o.angle || 0} ${f(cx)} ${f(cy)})">${s}</g>`;
  };
  // A crescent: a disc of radius r with an equal disc cut from it, offset by `phase` x r toward `angle`.
  // soft: px over which the inner (cut) edge fades; the outer edge stays hard.
  LS.crescent = (o) => {
    const id = nid('cr'), b = nid('blur'), a = rad(o.angle ?? 0), d = (o.phase ?? 0.35) * o.r;
    const ox = o.cx + d * Math.cos(a), oy = o.cy + d * Math.sin(a), soft = o.soft || 0;
    return `<defs>${soft ? `<filter id="${b}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${f(soft / 2)}"/></filter>` : ''}`
      + `<mask id="${id}" maskUnits="userSpaceOnUse" x="${f(o.cx - 2 * o.r)}" y="${f(o.cy - 2 * o.r)}" width="${f(4 * o.r)}" height="${f(4 * o.r)}">`
      + `<circle cx="${f(o.cx)}" cy="${f(o.cy)}" r="${f(o.r)}" fill="#fff"/><circle cx="${f(ox)}" cy="${f(oy)}" r="${f(o.r)}" fill="#000"${soft ? ` filter="url(#${b})"` : ''}/></mask></defs>`
      + `<circle cx="${f(o.cx)}" cy="${f(o.cy)}" r="${f(o.r)}" fill="${o.colour || '#EEEBE5'}" mask="url(#${id})"/>`;
  };

  // Wrap parts in a group: LS.g(markup, 'opacity="0.8" style="mix-blend-mode:multiply"').
  LS.g = (markup, attrs = '') => `<g ${attrs}>${Array.isArray(markup) ? markup.join('') : markup}</g>`;

  window.LS = LS;
})();
