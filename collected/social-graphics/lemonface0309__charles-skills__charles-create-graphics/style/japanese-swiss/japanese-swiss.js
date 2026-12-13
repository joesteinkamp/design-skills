/* Japanese Swiss: this style's own parts. A piece loads it after the kit, from its own folder:

     <script src="/kit/lib/print.js"></script>
     <script src="style.js"></script>

   <print-sun>                      the red sun: one ink, mottled like a print, optionally thinning toward one side
   <print-photo sky="cut" knock=…>  a kit photograph with its sky cut away, and its silhouette knocked out of the sun
   <print-photo filter="red">       the black-and-white photographer's colour filter (which colours print dark)
   <print-photo curve=…>            a tone curve with several knees: near ridge solid, far ridges paler, snow bare
   <print-orn name="seal">          a hanko seal with real characters
   <print-orn name="sunmark">       the small red dot that ends a line
   <print-orn name="fix">           a survey cross with a ring, set on a point of the picture
   .ink-sumi, .ink-seal             this style's two inks (in style.css; the filters are installed here)
   data-until="n"                   hides an element from step n on (the kit's data-step only adds)

   Nothing here edits the kit: everything hangs off Print.extend and Print.orn. */
(function () {
  const P = window.Print;
  const num = (el, n, d) => (el.hasAttribute(n) ? parseFloat(el.getAttribute(n)) : d);
  const clamp = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
  const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };

  /* ---- the sun ------------------------------------------------------------------------------------
     <print-sun id="sun" style="left:132px;top:70px;width:378px;height:378px" color="oklch(0.585 0.21 29)"
                fade="0.5" angle="90" from="0.3" grain="0.5" seed="7"></print-sun>

     color   the one red (default the style's --sun)
     smooth  the ink thins evenly with a fine grain in it (use this). Without it the thinning breaks into speckle,
             which judges read as a Photoshop dissolve
     fade    0..1: how much ink is lost by the far side of the disc (0 = even, 0.3 = a glow, 0.5 = half gone)
     angle   the direction the ink falls off in, degrees (90 = top to bottom, 0 = left to right)
     from    0..1: where along that direction the fall-off starts
     mottle  0..0.1: slow clouds of thinner ink in the solid (0.05; above 0.06 judges call it blotchy; 0 = flat)
     flat    no fall-off and no speckle: a clean disc for the early steps of a tutorial
     grain   0..1: how hard the speckle is (without smooth) or the grain in the ink (with it)
     color2  a second red the first falls into through grain, along angle, between mix-from and mix-to (0..1)
     coarse  the size of a grain clump in CSS px (default 1.9)
     The disc multiplies into the paper. Over an ink painting give it style="mix-blend-mode:normal" and lay the
     painting's strokes back over it (japanese-swiss.md, step 4). */
  P.sunCanvas = function (w, h, o) {
    const d = P.dpr(), W = Math.round(w * d), H = Math.round(h * d), N = W * H;
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d'), img = ctx.createImageData(W, H), px = img.data;
    const [r0, g0, b0] = P.parseColor(o.color);
    const c2 = o.color2 ? P.parseColor(o.color2) : null;          // a second red the first falls into, through grain
    const speck = c2 ? P.fbm(W, H, [2.6 * d, 1.2 * d], [1, 0.7], o.seed + 29) : null;
    const clump = P.fbm(W, H, [o.coarse * d, o.coarse * 0.5 * d, 0.7 * d], [1, 0.8, 0.6], o.seed + 3);
    const fine = P.white(W, H, o.seed + 11);
    const cloud = P.fbm(W, H, [70 * d, 26 * d], [1, 0.6], o.seed + 19);
    const edge = P.fbm(W, H, [9 * d, 3 * d], [1, 0.6], o.seed + 23);
    const cx = W / 2, cy = H / 2, R = Math.min(W, H) / 2 - 1.5 * d;
    const a = (o.angle * Math.PI) / 180, ax = Math.cos(a), ay = Math.sin(a);
    for (let y = 0, i = 0, k = 0; y < H; y++) {
      for (let x = 0; x < W; x++, i++, k += 4) {
        const dx = x - cx, dy = y - cy, rr = Math.sqrt(dx * dx + dy * dy);
        // the edge of a printed disc is crisp but not a compass line
        const disc = clamp((R + edge[i] * 0.7 * d - rr) / (0.9 * d) + 0.5);
        if (disc <= 0) { px[k + 3] = 0; continue; }
        const t = ((dx * ax + dy * ay) / R + 1) / 2;                       // 0..1 across the disc along the fall-off
        const cover = 1 - o.fade * smooth(o.from, 1.02, t + cloud[i] * 0.06);
        // each grain is ink or paper; the odds follow the cover, so the red thins into speckle and never into pink
        const n = clump[i] * 1.6 * (0.55 + o.grain * 0.45) + fine[i] * 0.35;
        // smooth: the ink thins evenly, with a fine grain in it (an airbrushed fall-off on a screen print);
        // otherwise each grain is ink or paper and the red breaks into speckle
        const ink = o.smooth ? clamp(cover + n * 0.05 * (0.4 + o.grain))
          : clamp((cover - 0.5 + n * (0.14 + o.grain * 0.3)) / (0.34 - o.grain * 0.22) + 0.5);
        // a solid is never solid: slow clouds of thinner ink you can still see on a phone, and a rim where the
        // ink was squeezed out
        const body = 0.925 + cloud[i] * o.mottle + fine[i] * 0.025;
        const rim = smooth(R - 5 * d, R - 0.5 * d, rr) * 0.035 * (0.6 + cloud[i] * 0.8);   // a rim, uneven: an even one reads as a filter
        const k2 = 1 - rim;
        let r1 = r0, g1 = g0, b1 = b0;
        if (c2) {
          // two inks speckle into each other through a wide band whose edge wanders (a screenless gradient)
          const m = smooth(o.mixFrom, o.mixTo, t + cloud[i] * 0.08);
          const w2 = clamp((m + speck[i] * 0.42 - 0.5) / 0.09 + 0.5);
          r1 = r0 + (c2[0] - r0) * w2; g1 = g0 + (c2[1] - g0) * w2; b1 = b0 + (c2[2] - b0) * w2;
        }
        px[k] = r1 * k2; px[k + 1] = g1 * k2; px[k + 2] = b1 * k2;
        px[k + 3] = 255 * disc * ink * clamp(body + rim);
      }
    }
    ctx.putImageData(img, 0, 0);
    c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%';
    return c;
  };
  function buildSun(el) {
    if (el._done) return; el._done = true;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) { console.error('print-sun needs a width and a height (set them in CSS)'); return; }
    const flat = el.hasAttribute('flat');
    const c = P.sunCanvas(r.width, r.height, { color: el.getAttribute('color') || getComputedStyle(el).getPropertyValue('--sun').trim() || 'oklch(0.585 0.21 29)',
      color2: el.getAttribute('color2'), mixFrom: num(el, 'mix-from', 0.2), mixTo: num(el, 'mix-to', 0.95), mottle: num(el, 'mottle', 0.07), smooth: el.hasAttribute('smooth'),
      fade: flat ? 0 : num(el, 'fade', 0.5), angle: num(el, 'angle', 90), from: num(el, 'from', 0.3), grain: flat ? 0 : num(el, 'grain', 0.5), coarse: num(el, 'coarse', 1.9), seed: num(el, 'seed', 7) });
    el.appendChild(c);
  }

  /* ---- a photograph with its sky cut away -----------------------------------------------------------
     <print-photo src="pic/fuji.jpg" mode="grain" sky="cut" knock="#sun" sky-tol="0.035" …></print-photo>

     The kit turns the photograph into one ink. This finds the sky, clears the ink from it, and, with knock, cuts
     the land's silhouette out of the sun behind it, so that a snow field, a white wall or a bank of mist stays
     paper where it crosses the red. Without knock the black simply overprints the red, which is right for a
     dark subject.

     How the sky is found: from the photograph's top edge, downwards and sideways (never back up), through
     pixels that stay within sky-tol of the sky they were reached from. A skyline is a jump, so it stops there;
     a sky that pales toward the horizon is followed.

     sky-tol    how far a pixel may differ from the sky beside it and still be sky (OKLab distance, hue counted
                double; default 0.035). Raise it when sky is left behind; lower it when the cut eats the land.
     land       the traced skyline, as fractions of the photograph: "0.25,0.41 0.46,0.21 0.53,0.21 0.72,0.39".
                Across its span the line IS the edge (sky above, land under); outside it the flood decides. Make
                it with style/tools/skyline.py and check its overlay; read extra points off `print.mjs grid`.
     sky-keep   "clouds" keeps bright shapes floating free in the sky; by default a shape that does not reach
                the bottom of the photograph and is smaller than 1.5% of it is dropped (a bird, a dust spot, a cloud).
     The share that was cut is reported in the render's check lines. */
  async function skyMatte(img, o) {
    const mw = Math.min(1200, img.naturalWidth), mh = Math.round((mw * img.naturalHeight) / img.naturalWidth), n = mw * mh;
    const c = P.makeCanvas(mw, mh), ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.imageSmoothingQuality = 'high'; ctx.drawImage(img, 0, 0, mw, mh);
    const px = ctx.getImageData(0, 0, mw, mh).data;
    let L = new Float32Array(n), A = new Float32Array(n), B = new Float32Array(n);
    for (let i = 0, k = 0; i < n; i++, k += 4) { const lab = P.rgbToOklab(px[k], px[k + 1], px[k + 2]); L[i] = lab[0]; A[i] = lab[1]; B[i] = lab[2]; }
    const blur = (src) => {                                                  // 3 x 3 box: takes the sensor noise off the sky
      const out = new Float32Array(n);
      for (let y = 0; y < mh; y++) for (let x = 0; x < mw; x++) {
        let s = 0, m = 0;
        for (let j = -1; j <= 1; j++) { const yy = y + j; if (yy < 0 || yy >= mh) continue; for (let q = -1; q <= 1; q++) { const xx = x + q; if (xx < 0 || xx >= mw) continue; s += src[yy * mw + xx]; m++; } }
        out[y * mw + x] = s / m;
      }
      return out;
    };
    L = blur(L); A = blur(A); B = blur(B);
    const sky = new Uint8Array(n), rL = new Float32Array(n), rA = new Float32Array(n), rB = new Float32Array(n);
    const t2 = o.tol * o.tol, adapt = 0.04;
    const take = (q, p) => {                                                 // q joins the sky it was reached from (p)
      const dl = L[q] - rL[p], da = A[q] - rA[p], db = B[q] - rB[p];
      if (dl * dl + (da * da + db * db) * 4 > t2) return;
      sky[q] = 1; rL[q] = rL[p] + dl * adapt; rA[q] = rA[p] + da * adapt; rB[q] = rB[p] + db * adapt;
    };
    for (let x = 0; x < mw; x++) { sky[x] = 1; rL[x] = L[x]; rA[x] = A[x]; rB[x] = B[x]; }
    for (let y = 1; y < mh; y++) {
      const r = y * mw;
      for (let x = 0; x < mw; x++) if (sky[r - mw + x]) take(r + x, r - mw + x);
      for (let x = 1; x < mw; x++) if (!sky[r + x] && sky[r + x - 1]) take(r + x, r + x - 1);
      for (let x = mw - 2; x >= 0; x--) if (!sky[r + x] && sky[r + x + 1]) take(r + x, r + x + 1);
    }
    // a traced skyline: across its span the line IS the edge (sky above it, land under it), so haze or a pale
    // cloud that the flood stopped at cannot leave a step behind
    if (o.land && o.land.length > 1) {
      const pts = o.land.slice().sort((a, b) => a[0] - b[0]);
      for (let x = Math.max(0, Math.floor(pts[0][0] * mw)); x <= Math.min(mw - 1, Math.ceil(pts[pts.length - 1][0] * mw)); x++) {
        const u = x / mw; let k = 0; while (k < pts.length - 2 && u > pts[k + 1][0]) k++;
        const a = pts[k], b = pts[k + 1], t = b[0] === a[0] ? 0 : clamp((u - a[0]) / (b[0] - a[0])), y0 = Math.max(0, Math.round((a[1] + (b[1] - a[1]) * t) * mh));
        for (let y = 0; y < mh; y++) sky[y * mw + x] = y < y0 ? 1 : 0;
      }
    }
    // drop what floats free in the sky and is small: a bird, a dust spot on the sensor, a cloud
    const land = new Uint8Array(n);
    for (let i = 0; i < n; i++) land[i] = sky[i] ? 0 : 1;
    if (!o.keepClouds) {
      const seen = new Uint8Array(n), queue = new Int32Array(n);
      for (let s0 = 0; s0 < n; s0++) {
        if (!land[s0] || seen[s0]) continue;
        let head = 0, tail = 0, bottom = false; queue[tail++] = s0; seen[s0] = 1;
        while (head < tail) {
          const p = queue[head++], x = p % mw, y = (p - x) / mw; if (y === mh - 1) bottom = true;
          const go = (q) => { if (land[q] && !seen[q]) { seen[q] = 1; queue[tail++] = q; } };
          if (x > 0) go(p - 1); if (x < mw - 1) go(p + 1); if (y > 0) go(p - mw); if (y < mh - 1) go(p + mw);
        }
        if (!bottom && tail < n * 0.015) for (let i = 0; i < tail; i++) land[queue[i]] = 0;
      }
    }
    let m = new Float32Array(n), cut = 0;
    for (let i = 0; i < n; i++) { m[i] = land[i]; if (!land[i]) cut++; }
    m = blur(m);
    return { w: mw, h: mh, m, cut: cut / n };
  }
  // The matte as an image the size of the photo element's canvas: alpha 1 on land.
  function matteCanvas(el, img, mt) {
    const r = el.getBoundingClientRect(), d = P.dpr(), W = Math.round(r.width * d), H = Math.round(r.height * d);
    const zoom = num(el, 'zoom', 1), s = Math.max(W / img.naturalWidth, H / img.naturalHeight) * zoom;      // the kit's own placement
    const pos = (el.getAttribute('pos') || '50% 50%').split(/\s+/).map((v) => parseFloat(v) / 100);
    const dw = img.naturalWidth * s, dh = img.naturalHeight * s, ox = (W - dw) * pos[0], oy = (H - dh) * (pos[1] ?? 0.5);
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d'), out = ctx.createImageData(W, H), px = out.data;
    const sx = mt.w / dw, sy = mt.h / dh;
    for (let y = 0, k = 0; y < H; y++) {
      const v = (y - oy) * sy - 0.5, y0 = Math.max(0, Math.min(mt.h - 1, Math.floor(v))), y1 = Math.min(mt.h - 1, y0 + 1), fy = clamp(v - y0);
      for (let x = 0; x < W; x++, k += 4) {
        const u = (x - ox) * sx - 0.5, x0 = Math.max(0, Math.min(mt.w - 1, Math.floor(u))), x1 = Math.min(mt.w - 1, x0 + 1), fx = clamp(u - x0);
        const top = mt.m[y0 * mt.w + x0] + (mt.m[y0 * mt.w + x1] - mt.m[y0 * mt.w + x0]) * fx;
        const bot = mt.m[y1 * mt.w + x0] + (mt.m[y1 * mt.w + x1] - mt.m[y1 * mt.w + x0]) * fx;
        px[k + 3] = 255 * smooth(0.34, 0.66, top + (bot - top) * fy);
      }
    }
    ctx.putImageData(out, 0, 0);
    return c;
  }
  async function cutSky(el) {
    const ink = el.querySelector('canvas'); if (!ink) return;
    const img = new Image(); img.crossOrigin = 'anonymous'; img.src = el.dataset.src0 || el.getAttribute('src');   // the photograph itself, not its curve
    await img.decode();
    const land = (el.getAttribute('land') || '').trim().split(/\s+/).filter(Boolean).map((pt) => pt.split(',').map(parseFloat)).filter((pt) => pt.length === 2 && pt.every((v) => !isNaN(v)));
    const mt = await skyMatte(img, { tol: num(el, 'sky-tol', 0.035), keepClouds: /clouds/.test(el.getAttribute('sky-keep') || ''), land });
    el.dataset.skyReport = `${Math.round(mt.cut * 100)}% of the photograph was cut as sky`;
    const mc = matteCanvas(el, img, mt);
    const ctx = ink.getContext('2d');
    ctx.globalCompositeOperation = 'destination-in'; ctx.drawImage(mc, 0, 0); ctx.globalCompositeOperation = 'source-over';
    if (el.hasAttribute('sky-show')) {                 // a check: the kept land in flat blue, to see the cut's edge
      const show = P.makeCanvas(mc.width, mc.height), sx = show.getContext('2d');
      sx.drawImage(mc, 0, 0); sx.globalCompositeOperation = 'source-in'; sx.fillStyle = 'rgba(40,110,255,0.55)'; sx.fillRect(0, 0, show.width, show.height);
      show.style.cssText = 'position:absolute;inset:0;width:100%;height:100%'; el.appendChild(show);
    }
    const knock = el.getAttribute('knock');
    if (knock) {
      const d = P.dpr(), r = el.getBoundingClientRect();
      for (const t of document.querySelectorAll(knock)) {
        const tc = t.querySelector('canvas'); if (!tc) continue;
        const tr = t.getBoundingClientRect(), tx = tc.getContext('2d');
        tx.globalCompositeOperation = 'destination-out';
        tx.drawImage(mc, Math.round((r.left - tr.left) * d), Math.round((r.top - tr.top) * d));
        tx.globalCompositeOperation = 'source-over';
      }
    }
  }

  /* ---- a tone curve with several knees ---------------------------------------------------------------
     <print-photo … curve="0.40:0, 0.48:0.14, 0.56:0.4, 0.70:0.6, 0.79:0.8, 0.84:1">

     The kit gives a photograph one black point, one white point and one S-curve. A landscape needs more: the near
     ridge solid, each farther ridge a step paler (the way ink wash holds distance), and the snow or the mist
     bare paper with its drawing kept. curve is a list of lightness:paper pairs, joined by straight lines:
       lightness   the OKLab L of a place in the photograph, 0..1: `print.mjs palette <picture> --box x,y,w,h --k 1`
                   prints it for a region read off the grid
       paper       how much paper shows there: 0 = solid ink, 1 = bare paper
     With a curve the kit's own levels are left neutral unless you set them (contrast, black, white). */
  const LIN = new Float32Array(256);
  for (let i = 0; i < 256; i++) { const c = i / 255; LIN[i] = c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  /* filter="red": the colour filter a black-and-white photographer screws on the lens. It decides which colours
     print dark. red darkens a blue sky and blue haze and keeps snow and cloud white (a mountain stands out of its
     sky); orange and yellow do the same more gently; green lightens foliage; blue thickens haze (far ridges fade,
     the way ink wash holds distance). The weights are of linear red, green and blue. */
  const FILTERS = { none: [0.2126, 0.7152, 0.0722], yellow: [0.36, 0.6, 0.04], orange: [0.6, 0.38, 0.02], red: [0.82, 0.18, 0], green: [0.14, 0.82, 0.04], blue: [0.04, 0.26, 0.7] };
  async function applyCurve(el) {
    const fname = (el.getAttribute('filter') || '').trim();
    const mix = fname ? FILTERS[fname] : null;
    if (fname && !mix) { console.error(`print-photo filter: "${fname}" is not one of ${Object.keys(FILTERS).join(', ')}`); return; }
    const given = el.hasAttribute('curve');
    const pts = (given ? el.getAttribute('curve') : '0:0, 1:1').split(/[,\s]+/).filter(Boolean).map((p) => p.split(':').map(parseFloat)).filter((p) => p.length === 2 && p.every((v) => !isNaN(v))).sort((a, b) => a[0] - b[0]);
    if (pts.length < 2) { console.error('print-photo curve: give at least two lightness:paper pairs'); return; }
    const src = el.getAttribute('src'), img = new Image(); img.crossOrigin = 'anonymous'; img.src = src;
    await img.decode();
    const w = Math.min(img.naturalWidth, 3400), h = Math.round((w * img.naturalHeight) / img.naturalWidth);
    const c = P.makeCanvas(w, h), ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.imageSmoothingQuality = 'high'; ctx.drawImage(img, 0, 0, w, h);
    const id = ctx.getImageData(0, 0, w, h), px = id.data;
    const lut = new Uint8Array(1001);                                         // lightness (0..1 in thousandths) -> grey
    for (let i = 0; i <= 1000; i++) {
      const L = i / 1000; let k = 0; while (k < pts.length - 2 && L > pts[k + 1][0]) k++;
      const a = pts[k], b = pts[k + 1], t = b[0] === a[0] ? 0 : clamp((L - a[0]) / (b[0] - a[0]));
      lut[i] = Math.round(255 * clamp(a[1] + (b[1] - a[1]) * t));
    }
    for (let k = 0; k < px.length; k += 4) {
      const R = LIN[px[k]], G = LIN[px[k + 1]], B = LIN[px[k + 2]];
      // lightness on the same 0..1 scale either way: OKLab L, or the cube root of the filtered luminance
      const L = mix ? Math.cbrt(mix[0] * R + mix[1] * G + mix[2] * B)
        : 0.2104542553 * Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B) + 0.793617785 * Math.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B) - 0.0040720468 * Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
      const v = lut[Math.max(0, Math.min(1000, Math.round(L * 1000)))];
      px[k] = px[k + 1] = px[k + 2] = v;
    }
    ctx.putImageData(id, 0, 0);
    const blob = await new Promise((res) => c.toBlob(res, 'image/png'));
    el.dataset.src0 = src; el.setAttribute('src', URL.createObjectURL(blob));
    // a curve sets the tones itself, so the kit's levels go neutral unless set; a filter alone keeps them
    if (given) for (const [n, v] of [['contrast', '1'], ['black', '0'], ['white', '1']]) if (!el.hasAttribute(n)) el.setAttribute(n, v);
  }

  /* ---- ornaments ------------------------------------------------------------------------------------
     <print-orn name="seal" text="元旦" size="54"></print-orn>
     A hanko: one to four characters cut in a square of red. text is read top to bottom, right column first, as on
     a real seal; two characters stand in one column. kind="line" gives red characters inside a red frame instead
     of paper characters in a red field. Give it class="ink-worn" and a degree or two of rotation: it is stamped. */
  P.orn.seal = (o) => {
    const s = o.size, chars = [...String(o.text || '印')].slice(0, 4), n = chars.length;
    const cols = n > 2 ? 2 : 1, rows = Math.ceil(n / cols), w = cols === 2 ? s : n === 1 ? s : s * 0.62, h = s;
    const line = o.kind === 'line', pad = s * (line ? 0.1 : 0.085), sw = Math.max(1.2, s * 0.05);
    const cw = (w - pad * 2) / cols, ch = (h - pad * 2) / rows, fs = Math.min(cw, ch) * (line ? 0.92 : 0.98);
    let t = '';
    chars.forEach((c, i) => {
      const col = cols === 2 ? 1 - Math.floor(i / rows) : 0, row = i % rows;      // right column first
      const x = pad + cw * (col + 0.5), y = pad + ch * (row + 0.5) + fs * 0.35;
      t += `<text x="${x.toFixed(2)}" y="${y.toFixed(2)}" text-anchor="middle" font-size="${fs.toFixed(2)}" style="font-family:${o.font || "var(--jp)"};font-weight:${o.weight || 700}" fill="${line ? 'currentColor' : 'var(--paper, #EDE7DA)'}" stroke="none">${c}</text>`;
    });
    const r = s * 0.06;
    const frame = line
      ? `<rect x="${sw / 2}" y="${sw / 2}" width="${(w - sw).toFixed(2)}" height="${(h - sw).toFixed(2)}" rx="${r.toFixed(2)}" fill="none" stroke="currentColor" stroke-width="${sw.toFixed(2)}"/>`
      : `<rect x="0" y="0" width="${w.toFixed(2)}" height="${h}" rx="${r.toFixed(2)}" fill="currentColor" stroke="none"/>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${w.toFixed(2)}" height="${h}" viewBox="0 0 ${w.toFixed(2)} ${h}">${frame}${t}</svg>`;
  };
  // The red dot: a full stop, a tiny sun. size = diameter.
  P.orn.sunmark = (o) => `<svg xmlns="http://www.w3.org/2000/svg" width="${o.size}" height="${o.size}" viewBox="0 0 ${o.size} ${o.size}"><circle cx="${o.size / 2}" cy="${o.size / 2}" r="${o.size / 2}" fill="currentColor" stroke="none"/></svg>`;
  // A register cross with a ring, drawn to sit ON a point of the picture (a summit, a headland): size is the arm span.
  P.orn.fix = (o) => {
    const s = o.size, c = s / 2, sw = o.stroke, r = s * (o.ring || 0.16);
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${s}" height="${s}" viewBox="0 0 ${s} ${s}" fill="none" stroke="currentColor"><path d="M${c} 0V${(c - r).toFixed(2)}M${c} ${(c + r).toFixed(2)}V${s}M0 ${c}H${(c - r).toFixed(2)}M${(c + r).toFixed(2)} ${c}H${s}" stroke-width="${sw}"/><circle cx="${c}" cy="${c}" r="${r.toFixed(2)}" stroke-width="${sw}"/></svg>`;
  };

  /* ---- this style's inks ------------------------------------------------------------------------------
     .ink-seal   a hand-stamped seal: the edge a little ragged, the red a little starved in places, the characters
                 still sharp enough to read (the kit's letterpress filter eats characters this small)
     .ink-sumi   big black type and solid black shapes: dense, slow clouds of thinner ink, a soft edge, a few
                 pinholes. An even spray of white specks read to a blind judge as "a preset, not ink".
                 The kit's .ink-press mottles a solid to grey, which is right for letterpress and wrong for this
                 style's black, which is flat and heavy. */
  function installInks(seed) {
    if (document.getElementById('jsw-defs')) return;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.id = 'jsw-defs'; svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
    svg.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    svg.innerHTML = `
<defs>
  <filter id="jsw-seal" x="-6%" y="-6%" width="112%" height="112%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="${seed + 2}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="1.7" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.28" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.6" intercept="-0.24"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="${seed + 5}" result="m1"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.7" result="a1"/>
    <feTurbulence type="fractalNoise" baseFrequency="1.5" numOctaves="1" seed="${seed + 9}" result="sn"/>
    <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -11 0 0 0 8.6" result="salt"/>
    <feComposite in="a1" in2="salt" operator="in" result="density"/>
    <feComposite in="s" in2="density" operator="in"/>
  </filter>
  <filter id="jsw-sumi" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${seed + 13}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.7" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.28" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.5" intercept="-0.2"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.013" numOctaves="2" seed="${seed + 17}" result="m1"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.34 0 0 0 0.8" result="a1"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" seed="${seed + 19}" result="sn"/>
    <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -40 0 0 0 34.4" result="salt"/>
    <feComposite in="a1" in2="salt" operator="in" result="density"/>
    <feComposite in="s" in2="density" operator="in"/>
  </filter>
</defs>`;
    document.body.appendChild(svg);
  }

  /* ---- steps that take away as well as add ------------------------------------------------------------
     The kit's data-step="n" shows an element from step n on. A tutorial also needs the plain start to go away:
       data-until="n"                       the element is gone from step n on (use both for a middle state)
       print-canvas.ge-0 … .ge-n            classes for the step being shown, so a style can change at a step:
                                            .ge-4 .sheet { … }
     Outside a stepped render every class is on and every data-until element is hidden: the final piece. */
  const kitSet = P.setStep;
  P.setStep = function (n) {
    kitSet(n);
    const max = P.maxStep(), k = n == null ? max : n, canvas = document.querySelector('print-canvas');
    document.querySelectorAll('[data-until]').forEach((e) => {
      const from = e.dataset.step != null ? parseInt(e.dataset.step, 10) || 0 : 0;
      e.classList.toggle('print-hidden', k < from || k >= (parseInt(e.dataset.until, 10) || 0));
    });
    if (canvas) { for (let i = 0; i <= Math.max(max, 9); i++) canvas.classList.toggle('ge-' + i, i <= k && i <= max); canvas.dataset.shown = String(k); }
  };

  P.extend(async () => {
    P.setStep(null);                                   // the final state, before anything is measured or built
    installInks(parseInt(document.documentElement.dataset.seed || '4', 10));
    const photos = P.upgradePhotos;
    P.upgradePhotos = async function () {              // runs after the kit has sized stamps and papers
      for (const el of document.querySelectorAll('print-photo[curve], print-photo[filter]')) { try { await applyCurve(el); } catch (e) { console.error('print-photo curve: ' + e.message); } }
      if (photos) await photos();
      document.querySelectorAll('print-sun').forEach((el) => { try { buildSun(el); } catch (e) { console.error('print-sun: ' + e.message); } });
      for (const el of document.querySelectorAll('print-photo[sky="cut"]')) { try { await cutSky(el); } catch (e) { console.error('print-photo sky: ' + e.message); } }
    };
    // the renderer's audit, plus this style's own lines
    const audit = P.audit;
    P.audit = function () {
      const out = audit ? audit() : [];
      document.querySelectorAll('print-photo[data-sky-report]').forEach((el) => out.push(`check: ${el.dataset.src0 || el.getAttribute('src')}: ${el.dataset.skyReport}`));
      const canvas = document.querySelector('print-canvas');
      const suns = [...document.querySelectorAll('print-sun')].filter((e) => !e.classList.contains('print-hidden'));
      if (canvas) {
        const cb = canvas.getBoundingClientRect();
        suns.forEach((s) => { const r = s.getBoundingClientRect(); out.push(`check: the sun is ${Math.round(r.width)} px across = ${((100 * r.width) / cb.width).toFixed(0)}% of the canvas width`); });
      }
      return out;
    };
  });
})();
