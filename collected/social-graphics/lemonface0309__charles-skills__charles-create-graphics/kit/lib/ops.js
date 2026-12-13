/* Image operations the CLI runs in a blank page (lib/ops.html): resize, contact sheets, and preparing scanned plates.
   All canvas work, no native packages. */
(function () {
  const P = window.Print;
  const Ops = (window.Ops = {});

  async function bitmap(url) {
    const r = await fetch(url); if (!r.ok) throw new Error('cannot read ' + url + ' (' + r.status + ')');
    return createImageBitmap(await r.blob());
  }
  async function toB64(canvas, type = 'image/png', q = 0.92) {
    const blob = await new Promise((res) => canvas.toBlob(res, type, q));
    const buf = new Uint8Array(await blob.arrayBuffer());
    let s = ''; const CH = 0x8000;
    for (let i = 0; i < buf.length; i += CH) s += String.fromCharCode.apply(null, buf.subarray(i, i + CH));
    return btoa(s);
  }
  Ops.size = async (url) => { const b = await bitmap(url); return [b.width, b.height]; };

  // High-quality resize to a width (keeps the aspect).
  Ops.resize = async function (url, width, type, q) {
    const src = await bitmap(url), h = Math.round((src.height * width) / src.width);
    const bmp = await createImageBitmap(src, { resizeWidth: width, resizeHeight: h, resizeQuality: 'high' });
    const c = P.makeCanvas(width, h), ctx = c.getContext('2d');
    if (type === 'image/jpeg') { ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, width, h); }
    ctx.drawImage(bmp, 0, 0);
    return toB64(c, type || 'image/png', q);
  };

  // A contact sheet: tiles of one width, a label under each.
  Ops.sheet = async function (items, o) {
    const cols = o.cols || 4, tw = o.width || 420, gap = o.gap ?? 14, lab = o.labels === false ? 0 : 30;
    const bmps = [];
    for (const it of items) { const b = await bitmap(it.url); const h = Math.round((b.height * tw) / b.width); bmps.push({ b: await createImageBitmap(b, { resizeWidth: tw, resizeHeight: h, resizeQuality: 'high' }), h, label: it.label }); }
    const rows = []; for (let i = 0; i < bmps.length; i += cols) rows.push(bmps.slice(i, i + cols));
    const W = cols * tw + (cols + 1) * gap, H = rows.reduce((s, r) => s + Math.max(...r.map((t) => t.h)) + lab + gap, gap);
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d');
    ctx.fillStyle = o.bg || '#2b2b2b'; ctx.fillRect(0, 0, W, H);
    ctx.font = '600 20px Menlo, monospace'; ctx.textBaseline = 'middle';
    let y = gap;
    for (const r of rows) {
      const rh = Math.max(...r.map((t) => t.h));
      r.forEach((t, i) => { const x = gap + i * (tw + gap); ctx.drawImage(t.b, x, y); if (lab) { ctx.fillStyle = '#e8e8e8'; ctx.fillText(t.label || '', x + 2, y + rh + lab / 2 + 2); } });
      y += rh + lab + gap;
    }
    return toB64(c, 'image/jpeg', o.q || 0.9);
  };

  // Paint regions of a prepared plate back to paper (pure white), with soft edges: scan residue, a signature ghost,
  // a scrap of a neighbouring flower, an engraving's cast shadow. boxes are [x,y,w,h] and polys lists of [x,y] points,
  // all fractions of THIS image, read off `grid`. A side that lies on the image's own border is not feathered, so
  // residue along the border goes completely.
  Ops.erase = async function (url, boxes, polys, feather) {
    const b = await bitmap(url), W = b.width, H = b.height, c = P.makeCanvas(W, H), ctx = c.getContext('2d');
    ctx.drawImage(b, 0, 0);
    const f = Math.max(1, Math.round((feather ?? 0.006) * Math.max(W, H)));
    // the shapes on their own canvas, blurred, then laid over as white
    const m = P.makeCanvas(W, H), mx = m.getContext('2d');
    mx.fillStyle = '#fff'; mx.filter = `blur(${f}px)`;
    for (const [x, y, w, h] of boxes || []) {
      const x0 = x <= 0.001 ? -4 * f : x * W + f, y0 = y <= 0.001 ? -4 * f : y * H + f, x1 = x + w >= 0.999 ? W + 4 * f : (x + w) * W - f, y1 = y + h >= 0.999 ? H + 4 * f : (y + h) * H - f;
      mx.fillRect(x0, y0, Math.max(1, x1 - x0), Math.max(1, y1 - y0));
    }
    for (const pts of polys || []) { mx.beginPath(); pts.forEach(([x, y], i) => (i ? mx.lineTo(x * W, y * H) : mx.moveTo(x * W, y * H))); mx.closePath(); mx.fill(); }
    mx.filter = 'none';
    ctx.drawImage(m, 0, 0); ctx.drawImage(m, 0, 0);      // twice: the soft edge reaches full white sooner
    return { b64: await toB64(c), w: W, h: H };
  };

  // The picture's main colours: k-means in OKLab on everything that is not near-white paper. Sorted by chroma.
  Ops.palette = async function (url, o) {
    const b = await bitmap(url), s = Math.min(1, 360 / Math.max(b.width, b.height)), w = Math.round(b.width * s), h = Math.round(b.height * s);
    const c = P.makeCanvas(w, h), ctx = c.getContext('2d', { willReadFrequently: true }); ctx.drawImage(b, 0, 0, w, h);
    let x0 = 0, y0 = 0, x1 = w, y1 = h;
    if (o.box) { x0 = Math.round(o.box[0] * w); y0 = Math.round(o.box[1] * h); x1 = Math.round((o.box[0] + o.box[2]) * w); y1 = Math.round((o.box[1] + o.box[3]) * h); }
    const d = ctx.getImageData(x0, y0, x1 - x0, y1 - y0).data, pts = [];
    for (let i = 0; i < d.length; i += 4) { if (d[i + 3] < 128) continue; const lab = P.rgbToOklab(d[i], d[i + 1], d[i + 2]); if (lab[0] > 0.93 && Math.hypot(lab[1], lab[2]) < 0.03) continue; pts.push(lab); }
    const k = Math.min(o.k || 6, pts.length || 1), r = P.rng(7); let cen = Array.from({ length: k }, () => pts[Math.floor(r() * pts.length)].slice());
    let idx = new Int32Array(pts.length);
    for (let it = 0; it < 20; it++) {
      for (let i = 0; i < pts.length; i++) { let best = 0, bd = 1e9; for (let j = 0; j < k; j++) { const dd = (pts[i][0] - cen[j][0]) ** 2 + (pts[i][1] - cen[j][1]) ** 2 + (pts[i][2] - cen[j][2]) ** 2; if (dd < bd) { bd = dd; best = j; } } idx[i] = best; }
      const sum = Array.from({ length: k }, () => [0, 0, 0, 0]);
      for (let i = 0; i < pts.length; i++) { const sj = sum[idx[i]]; sj[0] += pts[i][0]; sj[1] += pts[i][1]; sj[2] += pts[i][2]; sj[3]++; }
      cen = cen.map((cj, j) => (sum[j][3] ? [sum[j][0] / sum[j][3], sum[j][1] / sum[j][3], sum[j][2] / sum[j][3]] : cj));
    }
    const counts = new Array(k).fill(0); for (let i = 0; i < pts.length; i++) counts[idx[i]]++;
    return cen.map((cj, j) => { const C = Math.hypot(cj[1], cj[2]), hdeg = ((Math.atan2(cj[2], cj[1]) * 180) / Math.PI + 360) % 360, rgb = P.oklabToRgb(cj[0], cj[1], cj[2]).map((v) => Math.round(v));
      return { share: counts[j] / Math.max(1, pts.length), L: cj[0], C, h: hdeg, hex: '#' + rgb.map((v) => v.toString(16).padStart(2, '0')).join('').toUpperCase() }; }).sort((a, b2) => b2.C - a.C);
  };

  // A copy of a picture with a labelled grid over it, for reading focal points as fractions (0..1) of the WHOLE picture.
  // o.box [x,y,w,h] zooms into a region; the labels still give whole-picture fractions, so a small detail can be read
  // to a hundredth.
  Ops.grid = async function (url, o) {
    let b = await bitmap(url); const box = o.box || [0, 0, 1, 1];
    if (o.rotate) {
      const q = ((o.rotate % 360) + 360) % 360, rw = q % 180 ? b.height : b.width, rh = q % 180 ? b.width : b.height;
      const rc = P.makeCanvas(rw, rh), rx = rc.getContext('2d');
      rx.translate(rw / 2, rh / 2); rx.rotate((q * Math.PI) / 180); rx.drawImage(b, -b.width / 2, -b.height / 2);
      b = await createImageBitmap(rc);
    }
    const sx = Math.round(box[0] * b.width), sy = Math.round(box[1] * b.height), sw = Math.max(1, Math.round(box[2] * b.width)), sh = Math.max(1, Math.round(box[3] * b.height));
    const W = o.width || 1400, H = Math.round((sh * W) / sw);
    const bmp = await createImageBitmap(b, sx, sy, sw, sh, { resizeWidth: W, resizeHeight: H, resizeQuality: 'high' });
    if (o.plain) { const pc = P.makeCanvas(W, H); pc.getContext('2d').drawImage(bmp, 0, 0); return { b64: await toB64(pc, 'image/jpeg', 0.92), w: b.width, h: b.height }; }
    const pad = 50, c = P.makeCanvas(W + pad * 2, H + pad * 2), ctx = c.getContext('2d');
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, c.width, c.height); ctx.drawImage(bmp, pad, pad);
    ctx.font = '600 18px Menlo, monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    // a step that gives 8 to 14 lines across the region: 0.1, 0.05, 0.02, 0.01 ...
    const nice = (span) => { const raw = span / (o.n || 10); const steps = [0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002]; return steps.find((s) => s <= raw * 1.01) || 0.002; };
    const stx = nice(box[2]), sty = nice(box[3]), dec = (s) => (s < 0.01 ? 3 : s < 0.1 ? 2 : 1);
    const line = (x0, y0, x1, y1, major) => { for (const [col, lw] of [['rgba(255,255,255,0.75)', major ? 3.4 : 2.4], [major ? 'rgba(220,0,90,0.95)' : 'rgba(0,120,255,0.8)', major ? 1.6 : 1]]) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); } };
    for (let k = Math.ceil(box[0] / stx - 1e-6); k * stx <= box[0] + box[2] + 1e-6; k++) {
      const f = k * stx, x = pad + ((f - box[0]) / box[2]) * W; line(x, pad, x, pad + H, k % 5 === 0);
      ctx.fillStyle = '#111'; ctx.fillText(f.toFixed(dec(stx)), x, pad / 2); ctx.fillText(f.toFixed(dec(stx)), x, pad + H + pad / 2);
    }
    for (let k = Math.ceil(box[1] / sty - 1e-6); k * sty <= box[1] + box[3] + 1e-6; k++) {
      const f = k * sty, y = pad + ((f - box[1]) / box[3]) * H; line(pad, y, pad + W, y, k % 5 === 0);
      ctx.fillStyle = '#111'; ctx.fillText(f.toFixed(dec(sty)), pad / 2, y); ctx.fillText(f.toFixed(dec(sty)), pad + W + pad / 2, y);
    }
    return { b64: await toB64(c, 'image/jpeg', 0.9), w: b.width, h: b.height };
  };

  // Lay finishes into a rendered piece: base image + one mask per finish (see lib/finish.js).
  Ops.finish = async function (baseUrl, groups, dpr) {
    const b = await bitmap(baseUrl), W = b.width, H = b.height;
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(b, 0, 0);
    const base = ctx.getImageData(0, 0, W, H), gs = [];
    for (const g of groups) {
      const mb = await bitmap(g.mask), mc = P.makeCanvas(W, H), mctx = mc.getContext('2d', { willReadFrequently: true });
      mctx.drawImage(mb, 0, 0, W, H);
      gs.push({ type: g.type, params: g.params, mask: mctx.getImageData(0, 0, W, H) });
    }
    P.Finish.apply(base, gs, dpr);
    ctx.putImageData(base, 0, 0);
    return toB64(c);
  };

  /* Prepare a scanned plate or engraving for print.
     lift: estimate the plate's own paper (colour, stains, the shadow toward the gutter) and divide it out, so the
           paper becomes pure white and the art can be multiplied onto our paper without a visible rectangle.
     cut:  the same, plus an alpha matte of everything not reachable from the border through white, so the art can
           sit over a dark field or over another plate.
     o: { rotate (90|180|270, applied before the box), max, box:[x,y,w,h] in 0..1, mode, white (0.80..0.97: how close to paper still counts as paper), black (0..0.6:
          lifts a faded print's darkest ink to full black), density (>1 deepens), chroma (>1 richer), mono, ink (a CSS colour: the plate
          printed in that one ink, as a line-engraved stamp is), despeckle (px: ink islands smaller than this go back to
          paper), trim, tol } */
  Ops.plate = async function (url, o) {
    let src = await bitmap(url);
    if (o.rotate) {                       // a plate bound sideways: turn the scan first (90, 180 or 270 clockwise)
      const q = ((o.rotate % 360) + 360) % 360, rw = q % 180 ? src.height : src.width, rh = q % 180 ? src.width : src.height;
      const rc = P.makeCanvas(rw, rh), rx = rc.getContext('2d');
      rx.translate(rw / 2, rh / 2); rx.rotate((q * Math.PI) / 180); rx.drawImage(src, -src.width / 2, -src.height / 2);
      src = await createImageBitmap(rc);
    }
    let sx = 0, sy = 0, sw = src.width, sh = src.height;
    if (o.box) { sx = Math.round(o.box[0] * src.width); sy = Math.round(o.box[1] * src.height); sw = Math.round(o.box[2] * src.width); sh = Math.round(o.box[3] * src.height); }
    const k = Math.min(1, (o.max || 2400) / Math.max(sw, sh)), W = Math.round(sw * k), H = Math.round(sh * k);
    const bmp = await createImageBitmap(src, sx, sy, sw, sh, { resizeWidth: W, resizeHeight: H, resizeQuality: 'high' });
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(bmp, 0, 0);
    const img = ctx.getImageData(0, 0, W, H), px = img.data;
    if (o.mode === 'keep') return { b64: await toB64(c), w: W, h: H };

    // 1. background field at low resolution
    const s = Math.min(1, 360 / Math.max(W, H)), w = Math.max(8, Math.round(W * s)), h = Math.max(8, Math.round(H * s));
    const sc = P.makeCanvas(w, h), sctx = sc.getContext('2d', { willReadFrequently: true });
    sctx.imageSmoothingQuality = 'high'; sctx.drawImage(c, 0, 0, w, h);
    const sp = sctx.getImageData(0, 0, w, h).data, n = w * h;
    const lum = new Float32Array(n);
    for (let i = 0; i < n; i++) lum[i] = (sp[i * 4] * 0.299 + sp[i * 4 + 1] * 0.587 + sp[i * 4 + 2] * 0.114) / 255;
    const sorted = Float32Array.from(lum).sort(), cut = sorted[Math.floor(n * 0.62)];
    // paper colour: the median of the lighter pixels
    const med = (ch) => { const a = []; for (let i = 0; i < n; i++) if (lum[i] >= cut) a.push(sp[i * 4 + ch]); a.sort((x, y) => x - y); return a[a.length >> 1] || 240; };
    const p0 = [med(0), med(1), med(2)], tol = o.tol || 26;
    const M = new Float32Array(n);
    for (let i = 0; i < n; i++) { const d = Math.max(Math.abs(sp[i * 4] - p0[0]), Math.abs(sp[i * 4 + 1] - p0[1]), Math.abs(sp[i * 4 + 2] - p0[2])); M[i] = d < tol ? 1 : 0; }
    const blur = (srcA, rad) => {                       // separable box blur, three passes ~ gaussian
      let a = Float32Array.from(srcA), b = new Float32Array(n);
      for (let pass = 0; pass < 3; pass++) {
        for (let y = 0; y < h; y++) { let acc = 0; const row = y * w; for (let x = -rad; x < w; x++) { const xi = x + rad; if (xi < w) acc += a[row + xi]; const xo = x - rad - 1; if (xo >= 0) acc -= a[row + xo]; if (x >= 0) b[row + x] = acc / (Math.min(w - 1, x + rad) - Math.max(0, x - rad) + 1); } }
        for (let x = 0; x < w; x++) { let acc = 0; for (let y = -rad; y < h; y++) { const yi = y + rad; if (yi < h) acc += b[yi * w + x]; const yo = y - rad - 1; if (yo >= 0) acc -= b[yo * w + x]; if (y >= 0) a[y * w + x] = acc / (Math.min(h - 1, y + rad) - Math.max(0, y - rad) + 1); } }
      }
      return a;
    };
    const B = [new Float32Array(n), new Float32Array(n), new Float32Array(n)], have = new Float32Array(n);
    for (const rad of [Math.round(w * 0.04), Math.round(w * 0.12), Math.round(w * 0.35)]) {
      const wm = blur(M, Math.max(2, rad));
      for (let ch = 0; ch < 3; ch++) {
        const v = new Float32Array(n); for (let i = 0; i < n; i++) v[i] = sp[i * 4 + ch] * M[i];
        const bv = blur(v, Math.max(2, rad));
        for (let i = 0; i < n; i++) if (have[i] < 1 && wm[i] > 0.12) B[ch][i] = bv[i] / wm[i];
      }
      for (let i = 0; i < n; i++) if (have[i] < 1 && wm[i] > 0.12) have[i] = 1;
    }
    for (let i = 0; i < n; i++) if (have[i] < 1) { B[0][i] = p0[0]; B[1][i] = p0[1]; B[2][i] = p0[2]; }
    // back to full resolution
    const bc = P.makeCanvas(w, h), bctx = bc.getContext('2d'), bi = bctx.createImageData(w, h);
    for (let i = 0; i < n; i++) { bi.data[i * 4] = B[0][i]; bi.data[i * 4 + 1] = B[1][i]; bi.data[i * 4 + 2] = B[2][i]; bi.data[i * 4 + 3] = 255; }
    bctx.putImageData(bi, 0, 0);
    const fc = P.makeCanvas(W, H), fctx = fc.getContext('2d', { willReadFrequently: true });
    fctx.imageSmoothingQuality = 'high'; fctx.drawImage(bc, 0, 0, W, H);
    const bg = fctx.getImageData(0, 0, W, H).data;

    // 2. divide the paper out, clip near-white to white, grade
    const white = o.white ?? 0.9, w0 = white - 0.1, dens = o.density || 1, chroma = o.chroma || 1, blk = o.black || 0, N = W * H;
    const inkLin = o.ink ? P.parseColor(o.ink).slice(0, 3).map((v) => Math.max(0.004, P.toLin(v / 255))) : null;
    const minv = new Float32Array(N);
    for (let i = 0, q = 0; i < N; i++, q += 4) {
      let r = Math.min(1, px[q] / Math.max(1, bg[q])), g = Math.min(1, px[q + 1] / Math.max(1, bg[q + 1])), b = Math.min(1, px[q + 2] / Math.max(1, bg[q + 2]));
      if (blk > 0) { r = Math.max(0, (r - blk) / (1 - blk)); g = Math.max(0, (g - blk) / (1 - blk)); b = Math.max(0, (b - blk) / (1 - blk)); }
      const m = Math.min(r, g, b);
      let t = (m - w0) / (white - w0); t = t < 0 ? 0 : t > 1 ? 1 : t; t = t * t * (3 - 2 * t);
      r = r + (1 - r) * t; g = g + (1 - g) * t; b = b + (1 - b) * t;
      if (o.mono || o.ink) { const y = r * 0.299 + g * 0.587 + b * 0.114; r = g = b = y; }
      if (dens !== 1) { r = Math.pow(r, dens); g = Math.pow(g, dens); b = Math.pow(b, dens); }
      if (inkLin) {
        // one ink on white paper: where the plate laid down a share c of ink, the paper reflects the ink's colour
        // to the power c (light passing through c layers of it), worked in linear light like real ink
        const c = 1 - r;
        r = P.toSrgb(Math.pow(inkLin[0], c)); g = P.toSrgb(Math.pow(inkLin[1], c)); b = P.toSrgb(Math.pow(inkLin[2], c));
      }
      if (chroma !== 1 && !o.mono && !inkLin) {
        const lab = P.rgbToOklab(r * 255, g * 255, b * 255), keep = Math.min(1, (1 - Math.min(r, g, b)) * 6);   // leave near-white alone
        const cc = 1 + (chroma - 1) * keep, rgb = P.oklabToRgb(lab[0], lab[1] * cc, lab[2] * cc);
        r = rgb[0] / 255; g = rgb[1] / 255; b = rgb[2] / 255;
      }
      px[q] = r * 255; px[q + 1] = g * 255; px[q + 2] = b * 255; px[q + 3] = 255;
      minv[i] = Math.min(r, g, b);
    }

    // 2b. despeckle: ink islands smaller than o.despeckle px (dust, foxing, a fleck of the next figure) go back to paper.
    // An island that touches a larger one within 2 px is kept, so stipple inside a drawing survives.
    if (o.despeckle > 0) {
      const ink = new Uint8Array(N); for (let i = 0; i < N; i++) ink[i] = minv[i] < 0.82 ? 1 : 0;
      // join ink across gaps up to R px (a box sum), so the dots of one stipple field are one island with their
      // drawing and only specks lying alone on the paper stay small
      const R = Math.max(4, Math.round(Math.max(W, H) / 170)), rowS = new Int32Array(N), grown = new Uint8Array(N);
      for (let y = 0; y < H; y++) { let acc = 0; const row = y * W; for (let x = -R; x < W; x++) { const xi = x + R; if (xi < W) acc += ink[row + xi]; const xo = x - R - 1; if (xo >= 0) acc -= ink[row + xo]; if (x >= 0) rowS[row + x] = acc; } }
      for (let x = 0; x < W; x++) { let acc = 0; for (let y = -R; y < H; y++) { const yi = y + R; if (yi < H) acc += rowS[yi * W + x]; const yo = y - R - 1; if (yo >= 0) acc -= rowS[yo * W + x]; if (y >= 0) grown[y * W + x] = acc > 0 ? 1 : 0; } }
      const lab = new Int32Array(N).fill(-1), sizes = []; const stack = new Int32Array(N);
      for (let i0 = 0; i0 < N; i0++) {
        if (!grown[i0] || lab[i0] >= 0) continue;
        const id = sizes.length; let sp = 0, inkCount = 0; stack[sp++] = i0; lab[i0] = id;
        while (sp) { const i = stack[--sp]; if (ink[i]) inkCount++; const x = i % W, y = (i / W) | 0;
          if (x > 0 && grown[i - 1] && lab[i - 1] < 0) { lab[i - 1] = id; stack[sp++] = i - 1; }
          if (x < W - 1 && grown[i + 1] && lab[i + 1] < 0) { lab[i + 1] = id; stack[sp++] = i + 1; }
          if (y > 0 && grown[i - W] && lab[i - W] < 0) { lab[i - W] = id; stack[sp++] = i - W; }
          if (y < H - 1 && grown[i + W] && lab[i + W] < 0) { lab[i + W] = id; stack[sp++] = i + W; } }
        sizes.push(inkCount);
      }
      let gone = 0;
      for (let i = 0, q = 0; i < N; i++, q += 4) { const id = lab[i]; if (id >= 0 && sizes[id] < o.despeckle) { px[q] = px[q + 1] = px[q + 2] = 255; minv[i] = 1; gone++; } }
      o._despeckled = sizes.filter((n) => n < o.despeckle).length;
    }

    // 3. cut: everything the border cannot reach through white is art
    if (o.mode === 'cut') {
      const cs = Math.min(1, 900 / Math.max(W, H)), cw = Math.round(W * cs), chh = Math.round(H * cs), cn = cw * chh;
      const open = new Uint8Array(cn);
      for (let y = 0; y < chh; y++) for (let x = 0; x < cw; x++) { const X = Math.min(W - 1, Math.round(x / cs)), Y = Math.min(H - 1, Math.round(y / cs)); open[y * cw + x] = minv[Y * W + X] > (o.cutWhite ?? 0.965) ? 1 : 0; }
      const out = new Uint8Array(cn), stack = [];
      const push = (i) => { if (open[i] && !out[i]) { out[i] = 1; stack.push(i); } };
      for (let x = 0; x < cw; x++) { push(x); push((chh - 1) * cw + x); }
      for (let y = 0; y < chh; y++) { push(y * cw); push(y * cw + cw - 1); }
      while (stack.length) { const i = stack.pop(), x = i % cw; if (x > 0) push(i - 1); if (x < cw - 1) push(i + 1); if (i >= cw) push(i - cw); if (i < cn - cw) push(i + cw); }
      const ac = P.makeCanvas(cw, chh), actx = ac.getContext('2d'), ai = actx.createImageData(cw, chh);
      for (let i = 0; i < cn; i++) { const v = out[i] ? 0 : 255; ai.data[i * 4] = ai.data[i * 4 + 1] = ai.data[i * 4 + 2] = v; ai.data[i * 4 + 3] = 255; }
      actx.putImageData(ai, 0, 0);
      const uc = P.makeCanvas(W, H), uctx = uc.getContext('2d', { willReadFrequently: true });
      uctx.imageSmoothingQuality = 'high'; uctx.filter = `blur(${(0.6 / cs).toFixed(2)}px)`; uctx.drawImage(ac, 0, 0, W, H);
      const al = uctx.getImageData(0, 0, W, H).data;
      for (let i = 0, q = 0; i < N; i++, q += 4) {
        let a = al[q] / 255; a = Math.min(1, Math.max(0, (a - 0.35) / 0.4));
        // at the soft edge, let the art's own darkness decide, so no white fringe survives
        if (a < 1) a = Math.min(a, Math.min(1, (1 - minv[i]) * 3 + a * 0.4));
        px[q + 3] = a * 255;
      }
    }
    ctx.putImageData(img, 0, 0);

    // 4. trim to the art
    let out = c, box = [0, 0, W, H];
    if (o.trim) {
      let x0 = W, y0 = H, x1 = 0, y1 = 0;
      for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) { const i = y * W + x; if (minv[i] < 0.9) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } }
      if (x1 > x0 && y1 > y0) {
        const pad = Math.round(Math.max(W, H) * 0.01); x0 = Math.max(0, x0 - pad); y0 = Math.max(0, y0 - pad); x1 = Math.min(W, x1 + pad); y1 = Math.min(H, y1 + pad);
        out = P.makeCanvas(x1 - x0, y1 - y0); out.getContext('2d').drawImage(c, -x0, -y0); box = [x0, y0, x1 - x0, y1 - y0];
      }
    }
    return { b64: await toB64(out), w: out.width, h: out.height, paper: p0, box };
  };
})();
