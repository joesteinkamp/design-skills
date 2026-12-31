/* Seeded noise and colour helpers shared by every texture in the kit.
   Everything here is deterministic: the same seed gives the same pixels on every machine. */
(function () {
  const P = (window.Print = window.Print || {});

  // mulberry32: small, fast, good enough for texture.
  P.rng = function (seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  P.hash = function (str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  };

  /* Value noise on a lattice of `cell` pixels, smooth (quintic) between lattice points.
     Returns a Float32Array of w*h values in -1..1. */
  P.valueNoise = function (w, h, cell, seed) {
    const gw = Math.ceil(w / cell) + 2, gh = Math.ceil(h / cell) + 2;
    const r = P.rng(seed), g = new Float32Array(gw * gh);
    for (let i = 0; i < g.length; i++) g[i] = r() * 2 - 1;
    const out = new Float32Array(w * h);
    const fx = new Float32Array(w), ix = new Int32Array(w);
    for (let x = 0; x < w; x++) { const u = x / cell; ix[x] = Math.floor(u); const t = u - ix[x]; fx[x] = t * t * t * (t * (t * 6 - 15) + 10); }
    for (let y = 0; y < h; y++) {
      const v = y / cell, iy = Math.floor(v), t = v - iy, fy = t * t * t * (t * (t * 6 - 15) + 10);
      const r0 = iy * gw, r1 = (iy + 1) * gw, o = y * w;
      for (let x = 0; x < w; x++) {
        const a = g[r0 + ix[x]], b = g[r0 + ix[x] + 1], c = g[r1 + ix[x]], d = g[r1 + ix[x] + 1];
        const top = a + (b - a) * fx[x], bot = c + (d - c) * fx[x];
        out[o + x] = top + (bot - top) * fy;
      }
    }
    return out;
  };

  /* Sum of value-noise octaves. `cells` is a list of lattice sizes in pixels, `weights` their gains.
     Returns a Float32Array roughly in -1..1. */
  P.fbm = function (w, h, cells, weights, seed) {
    const out = new Float32Array(w * h);
    let total = 0;
    cells.forEach((cell, i) => {
      const n = P.valueNoise(w, h, Math.max(1, cell), seed + i * 7919), g = weights[i];
      total += g;
      for (let k = 0; k < out.length; k++) out[k] += n[k] * g;
    });
    if (total > 0) for (let k = 0; k < out.length; k++) out[k] /= total;
    return out;
  };

  // Per-pixel white noise, -1..1.
  P.white = function (w, h, seed) {
    const r = P.rng(seed), out = new Float32Array(w * h);
    for (let i = 0; i < out.length; i++) out[i] = r() * 2 - 1;
    return out;
  };

  /* ---- colour ---- */
  const toLin = (c) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
  const toSrgb = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
  P.toLin = toLin; P.toSrgb = toSrgb;

  P.rgbToOklab = function (r, g, b) {   // r,g,b 0..255
    const R = toLin(r / 255), G = toLin(g / 255), B = toLin(b / 255);
    const l = Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B);
    const m = Math.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B);
    const s = Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
    return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
  };
  P.oklabToRgb = function (L, a, b) {   // returns 0..255 floats, clamped
    const l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3);
    const m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3);
    const s = Math.pow(L - 0.0894841775 * a - 1.291485548 * b, 3);
    const R = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s;
    const G = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s;
    const B = -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s;
    const c = (v) => Math.max(0, Math.min(255, toSrgb(Math.max(0, Math.min(1, v))) * 255));
    return [c(R), c(G), c(B)];
  };
  P.oklchToRgb = function (L, C, hDeg) {
    const h = (hDeg * Math.PI) / 180;
    return P.oklabToRgb(L, C * Math.cos(h), C * Math.sin(h));
  };

  // Any CSS colour (hex, rgb(), oklch(), a name) to [r,g,b,a] 0..255 through a canvas.
  let probe;
  P.parseColor = function (css) {
    if (!probe) { const c = document.createElement('canvas'); c.width = c.height = 1; probe = c.getContext('2d', { willReadFrequently: true }); }
    if (/var\(/.test(css)) {            // resolve custom properties through a real element
      const span = document.createElement('span'); span.style.color = css; document.body.appendChild(span);
      css = getComputedStyle(span).color; span.remove();
    }
    probe.clearRect(0, 0, 1, 1);
    probe.fillStyle = '#000'; probe.fillStyle = css;
    probe.fillRect(0, 0, 1, 1);
    const d = probe.getImageData(0, 0, 1, 1).data;
    return [d[0], d[1], d[2], d[3]];
  };

  P.makeCanvas = function (w, h) {
    const c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h));
    return c;
  };

  // The device pixel ratio the piece is rendered at (the renderer sets it; a browser preview uses its own).
  P.dpr = function () { return window.devicePixelRatio || 1; };
})();
