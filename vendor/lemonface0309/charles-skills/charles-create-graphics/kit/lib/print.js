/* charles-print kit: the in-page runtime. Include it once, after the piece's markup or in <head>:

     <link rel="stylesheet" href="/kit/lib/print.css">
     <script src="/kit/lib/print.js"></script>

   It loads the fonts the kit serves, builds paper, stamps, ornaments, gradients, photos, grain and finishes, then sets
   <html data-print-ready="1">, which the renderer waits for. Open the same page through `print.mjs serve` to preview. */
(function () {
  const P = (window.Print = window.Print || {});
  const here = document.currentScript.src.replace(/[^/]*$/, '');
  /* A style's own script (loaded after this one, from the piece's folder) adds to the kit without editing it:
       Print.orn.seal = (o) => '<svg ...>';                    an ornament for <print-orn name="seal">
       Print.extend(async (P) => { ... });                     runs once the kit's parts are loaded, before anything is built */
  P.orn = P.orn || {};
  P._ext = [];
  P.extend = (fn) => { P._ext.push(fn); };
  const PARTS = ['noise.js', 'paper.js', 'stamp.js', 'orn.js', 'photo.js', 'finish.js', 'audit.js'];
  const num = (el, name, def) => (el.hasAttribute(name) ? parseFloat(el.getAttribute(name)) : def);

  function load(src) {
    return new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = () => rej(new Error('print.js: cannot load ' + src)); document.head.appendChild(s); });
  }
  function css(href) {
    return new Promise((res) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = href; l.onload = res; l.onerror = res; document.head.appendChild(l); });
  }

  // <print-canvas w h ground ground-texture="card|flat|paper" seed>: the piece. Its ground is never dead flat by default.
  function upgradeCanvas(el) {
    const w = num(el, 'w', 1080), h = num(el, 'h', 1350);
    el.style.width = w + 'px'; el.style.height = h + 'px';
    const ground = el.getAttribute('ground');
    if (!ground) return;
    const kind = el.getAttribute('ground-texture') || 'card';
    let c;
    if (kind === 'flat') { c = document.createElement('div'); c.style.background = ground; }
    else {
      const paper = kind === 'paper';
      c = P.paperCanvas(w, h, { color: ground, seed: num(el, 'seed', 19), cloud: paper ? 1 : 0.45, mottle: paper ? 1 : 0.35, fibre: paper ? 1 : 0.8, specks: paper ? 1 : 0, hairs: paper ? 1 : 0 });
    }
    c.classList.add('pc-ground'); c.style.width = '100%'; c.style.height = '100%';
    el.insertBefore(c, el.firstChild);
    // ground-step="2": the colour arrives at that step of a stepped build; before it the ground is a plain paper tone
    if (el.hasAttribute('ground-step')) {
      c.dataset.step = el.getAttribute('ground-step');
      const before = P.paperCanvas(w, h, { color: el.getAttribute('ground-before') || '#E8E3D9', seed: 29, cloud: 0.45, mottle: 0.35, fibre: 0.8, specks: 0, hairs: 0 });
      before.classList.add('pc-ground'); before.style.width = '100%'; before.style.height = '100%';
      el.insertBefore(before, el.firstChild);
    }
  }

  // <print-paper color seed age>: a block of textured paper (a poster's sheet, a label, a panel).
  function upgradePaper(el) {
    const r = el.getBoundingClientRect(), z = P.zoom();
    const c = P.paperCanvas(r.width / z, r.height / z, { color: el.getAttribute('color') || '#EDE7DA', seed: num(el, 'seed', 13), age: num(el, 'age', 0),
      specks: num(el, 'specks', 1), cloud: num(el, 'cloud', 1), mottle: num(el, 'mottle', 1), fibre: num(el, 'fibre', 1), hairs: num(el, 'hairs', 1) });
    c.className = 'pp-tex'; el.insertBefore(c, el.firstChild);
  }

  // <print-gradient stops="0:#0b0a09, 0.6:#ff4d12, 1:#f3dcc0" angle="60" warp=".2" grain=".22" coarse="3">
  function upgradeGradient(el) {
    const r = el.getBoundingClientRect(), z = P.zoom();
    const stops = (el.getAttribute('stops') || '0:#0b0a09,1:#ff5a1f').split(/,(?![^(]*\))/).map((s) => { const i = s.indexOf(':'); return { at: parseFloat(s.slice(0, i)), color: s.slice(i + 1).trim() }; });
    const rad = el.getAttribute('radial');
    const c = P.gradientCanvas(r.width / z, r.height / z, { stops, angle: num(el, 'angle', 90), radial: rad ? (([cx, cy, rr]) => ({ cx, cy, r: rr }))(rad.split(',').map(parseFloat)) : null,
      warp: num(el, 'warp', 0.18), warpSize: num(el, 'warp-size', 320), grain: num(el, 'grain', 0.14), coarse: num(el, 'coarse', 2.6), fine: num(el, 'fine', 0.12), seed: num(el, 'seed', 5) });
    c.className = 'pg-tex'; el.insertBefore(c, el.firstChild);
  }

  // <print-grain amount=".12" size="1.1" blend="soft-light" seed>: one grain over everything inside its parent.
  function upgradeGrain(el) {
    const box = el.parentElement.getBoundingClientRect(), z = P.zoom();
    const c = P.grainCanvas(box.width / z, box.height / z, { amount: num(el, 'amount', 0.12), size: num(el, 'size', 1.1), seed: num(el, 'seed', 3), clump: num(el, 'clump', 0.35) });
    el.style.mixBlendMode = el.getAttribute('blend') || 'soft-light';
    if (el.hasAttribute('opacity')) el.style.opacity = el.getAttribute('opacity');
    el.appendChild(c);
  }

  /* Crop by focal point instead of pixel offsets:
       <div class="picture"><img class="plate" src="pic/x.png" data-focus="0.62 0.63" data-zoom="2.3" data-at="50% 55%"></div>
     data-focus  the point of the picture to hold, as fractions of its width and height (read them off `print.mjs grid`)
     data-across (in a sheet) give every cell the SAME img with the same three values: it is placed as in the first cell
                 and continues through the gutters
     data-zoom   the picture's width as a multiple of its box's width (1 = it just spans the box)
     data-at     where in the box that point sits (default the centre) */
  function placeFocus(im) {
    const box = im.parentElement.getBoundingClientRect(), f = im.dataset.focus.split(/[\s,]+/).map(parseFloat);
    const z = parseFloat(im.dataset.zoom || '1'), at = (im.dataset.at || '50% 50%').split(/\s+/).map((v) => parseFloat(v) / 100);
    const w = box.width * z, h = (w * im.naturalHeight) / im.naturalWidth;
    im.style.position = 'absolute'; im.style.width = w + 'px'; im.style.height = h + 'px'; im.style.maxWidth = 'none';
    // data-across: the same picture in every cell of a sheet, placed as in the FIRST cell and carried on through the
    // gutters, so the perforations cut one image
    let dx = 0, dy = 0; const cell = im.hasAttribute('data-across') && im.closest('print-cell');
    if (cell) { const c0 = cell.parentElement.querySelector('print-cell').getBoundingClientRect(), c1 = cell.getBoundingClientRect(); dx = c1.left - c0.left; dy = c1.top - c0.top; }
    im.style.left = at[0] * box.width - f[0] * w - dx + 'px'; im.style.top = (at[1] ?? 0.5) * box.height - (f[1] ?? 0.5) * h - dy + 'px';
  }

  // Page zoom, so a preview scaled with CSS zoom still measures in canvas px.
  P.zoom = function () { return 1; };

  /* Steps. Mark an element data-step="3" and it appears from step 3 on. step 0 shows only unmarked elements. */
  P.maxStep = function () { let m = 0; document.querySelectorAll('[data-step]').forEach((e) => { m = Math.max(m, parseInt(e.dataset.step, 10) || 0); }); return m; };
  P.setStep = function (n) {
    document.querySelectorAll('[data-step]').forEach((e) => e.classList.toggle('print-hidden', n != null && (parseInt(e.dataset.step, 10) || 0) > n));
  };
  /* Layers. data-layer="picture" etc. showLayer(name) leaves only that layer's elements visible, for a transparent export. */
  P.layers = function () { return [...new Set([...document.querySelectorAll('[data-layer]')].map((e) => e.dataset.layer))]; };
  P.showLayer = function (name) {
    const all = [...document.querySelectorAll('[data-layer]')];
    all.forEach((e) => { const on = name == null || e.dataset.layer === name; e.classList.toggle('print-hidden', !on); });
    document.querySelectorAll('.pc-ground').forEach((g) => g.classList.toggle('print-hidden', name != null && name !== 'ground'));
  };

  async function waitImages() {
    const imgs = [...document.images];
    await Promise.all(imgs.map((im) => (im.complete && im.naturalWidth ? im.decode().catch(() => {}) : new Promise((res) => { im.onload = () => res(); im.onerror = () => { console.warn('print.js: image failed to load: ' + im.src); res(); }; }))));
  }

  async function run() {
    for (const p of PARTS) await load(here + p);
    for (const fn of P._ext) await fn(P);
    await css('/fonts/fonts.css');
    await waitImages();
    // Ask for every face the page uses, then wait: a canvas or SVG drawn before its font arrives falls back silently.
    const used = new Set();
    document.querySelectorAll('print-canvas, print-canvas *').forEach((e) => { const cs = getComputedStyle(e); used.add(`${cs.fontStyle} ${cs.fontWeight} 20px ${cs.fontFamily}`); });
    await Promise.all([...used].map((f) => document.fonts.load(f, 'Aa09¢ 文').catch(() => {})));
    await document.fonts.ready;
    P.installInkFilters(parseInt(document.documentElement.dataset.seed || '4', 10));
    const each = (sel, fn) => document.querySelectorAll(sel).forEach((el) => { try { fn(el); } catch (e) { console.error('print.js: ' + sel + ': ' + e.message); } });
    each('print-canvas', upgradeCanvas);
    each('print-paper', upgradePaper);
    each('print-gradient', upgradeGradient);
    each('print-stamp', (el) => el.upgrade());
    each('img[data-focus]', placeFocus);
    each('print-orn', (el) => el.upgrade());
    each('print-postmark', (el) => el.upgrade());
    each('print-barcode', (el) => el.upgrade());
    if (P.upgradePhotos) await P.upgradePhotos();
    if (P.upgradeFinishes) await P.upgradeFinishes();
    each('print-grain', upgradeGrain);
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    document.documentElement.dataset.printReady = '1';
    document.dispatchEvent(new Event('print-ready'));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => run().catch((e) => { console.error(e); document.documentElement.dataset.printReady = 'error'; }));
  else run().catch((e) => { console.error(e); document.documentElement.dataset.printReady = 'error'; });
})();
