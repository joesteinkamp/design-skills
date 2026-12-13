/* Photographs as print: one ink on paper, with the grain of the process.

   <print-photo src="pic/moon.jpg" mode="grain" style="left:0;top:300px;width:1214px;height:1500px" pos="50% 40%"></print-photo>

   mode      grain      a continuous-tone photo broken into stochastic grain, the way a risograph or a coarse film print holds
                        tone (his monochrome photos). ink on bare paper: the lights are the paper itself.
             photocopy  hard black and paper only, edges eaten by grain (the eye on the second-generation copy)
             halftone   a regular dot screen at an angle
             duotone    two inks: shadows take `ink`, lights take `ink2`
             mono       smooth greyscale in the ink colour, with a film grain over it
   ink       the ink colour (default var(--ink)); ink2 for duotone
   pos       focal point of the crop, like object-position ("50% 30%"); zoom scales the picture inside its box (1 = cover)
   contrast  1 = as shot; 1.4 is typical for a poster. bright shifts the midtones (-0.3 .. 0.3)
   black, white   clip points 0..1 (crush the shadows, blow the lights to paper)
   grain     0..1 how coarse and visible the grain is; size = grain clump in CSS px
   screen    halftone pitch in CSS px (default 5); angle in degrees (default 45)
   invert    for a negative (an X-ray flower on black) */
(function () {
  const P = window.Print;
  const num = (el, n, d) => (el.hasAttribute(n) ? parseFloat(el.getAttribute(n)) : d);

  async function upgrade(el) {
    const src = el.getAttribute('src'); if (!src) return;
    const img = new Image(); img.crossOrigin = 'anonymous'; img.src = src;
    await img.decode().catch(() => { throw new Error('print-photo: cannot load ' + src); });
    const r = el.getBoundingClientRect(), d = P.dpr(), w = r.width, h = r.height, W = Math.round(w * d), H = Math.round(h * d);
    if (!W || !H) throw new Error('print-photo needs a width and a height (set them in CSS)');
    const c = P.makeCanvas(W, H), ctx = c.getContext('2d', { willReadFrequently: true });
    // cover the box, around the focal point
    const zoom = num(el, 'zoom', 1), s = Math.max(W / img.naturalWidth, H / img.naturalHeight) * zoom;
    const pos = (el.getAttribute('pos') || '50% 50%').split(/\s+/).map((v) => parseFloat(v) / 100);
    const dw = img.naturalWidth * s, dh = img.naturalHeight * s;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, (W - dw) * pos[0], (H - dh) * (pos[1] ?? 0.5), dw, dh);
    const id = ctx.getImageData(0, 0, W, H), px = id.data, N = W * H;
    const mode = el.getAttribute('mode') || 'grain';
    const contrast = num(el, 'contrast', 1.25), bright = num(el, 'bright', 0), bp = num(el, 'black', 0.04), wp = num(el, 'white', 0.96);
    const g = num(el, 'grain', 0.5), size = num(el, 'size', 1.3), seed = num(el, 'seed', 9), inv = el.hasAttribute('invert');
    const cs = getComputedStyle(el);
    const ink = P.parseColor(el.getAttribute('ink') || cs.color), ink2 = P.parseColor(el.getAttribute('ink2') || '#F3EAD9');
    // tone: luminance, levels, an S-curve
    const v = new Float32Array(N);
    for (let i = 0, q = 0; i < N; i++, q += 4) {
      let t = (px[q] * 0.299 + px[q + 1] * 0.587 + px[q + 2] * 0.114) / 255;
      t = (t - bp) / (wp - bp); t = t < 0 ? 0 : t > 1 ? 1 : t;
      t = 0.5 + (t - 0.5) * contrast + bright; t = t < 0 ? 0 : t > 1 ? 1 : t;
      t = t * t * (3 - 2 * t) * 0.5 + t * 0.5;
      v[i] = inv ? 1 - t : t;
    }
    const out = px;
    if (mode === 'halftone') {
      const pitch = num(el, 'screen', 5) * d, ang = (num(el, 'angle', 45) * Math.PI) / 180, ca = Math.cos(ang), sa = Math.sin(ang);
      for (let y = 0, i = 0, q = 0; y < H; y++) for (let x = 0; x < W; x++, i++, q += 4) {
        const u = (x * ca + y * sa) / pitch, w2 = (-x * sa + y * ca) / pitch, fu = u - Math.round(u), fw = w2 - Math.round(w2);
        const dist = Math.sqrt(fu * fu + fw * fw) * 1.4142, rad = Math.sqrt(1 - v[i]) * 1.02;       // dot radius grows with darkness
        const a = Math.max(0, Math.min(1, (rad - dist) * pitch * 0.9 + 0.5));
        out[q] = ink[0]; out[q + 1] = ink[1]; out[q + 2] = ink[2]; out[q + 3] = a * 255;
      }
    } else {
      // a grain field: clumps of `size` px with a fine layer on top
      const n1 = P.fbm(W, H, [size * d, size * 2.3 * d], [1, 0.6], seed), n2 = P.white(W, H, seed + 7);
      for (let i = 0, q = 0; i < N; i++, q += 4) {
        const n = n1[i] * 1.5 * 0.65 + n2[i] * 0.35;                 // roughly -1..1
        let a;
        if (mode === 'photocopy') { const edge = 0.02 + (1 - g) * 0.1; a = 1 - Math.max(0, Math.min(1, (v[i] + n * (0.1 + g * 0.3) - 0.5) / edge + 0.5)); }
        else if (mode === 'grain') {
          // each point is ink or paper, with the odds set by the tone: tone survives as density, like an aquatint
          const k = 0.05 + g * 0.5, t = v[i] + n * k;
          const hard = 1 - Math.max(0, Math.min(1, (t - 0.5) / (0.6 - g * 0.5) + 0.5));
          a = hard * (0.35 + g * 0.65) + (1 - v[i]) * (0.65 - g * 0.65);
        } else a = 1 - Math.max(0, Math.min(1, v[i] + n * g * 0.16));  // mono, duotone
        if (mode === 'duotone') { out[q] = ink2[0] + (ink[0] - ink2[0]) * a; out[q + 1] = ink2[1] + (ink[1] - ink2[1]) * a; out[q + 2] = ink2[2] + (ink[2] - ink2[2]) * a; out[q + 3] = 255; }
        else { out[q] = ink[0]; out[q + 1] = ink[1]; out[q + 2] = ink[2]; out[q + 3] = a * 255; }
      }
    }
    ctx.putImageData(id, 0, 0);
    c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%';
    el.appendChild(c);
  }

  P.upgradePhotos = async function () {
    for (const el of document.querySelectorAll('print-photo')) { try { await upgrade(el); } catch (e) { console.error(e.message); } }
  };
})();
