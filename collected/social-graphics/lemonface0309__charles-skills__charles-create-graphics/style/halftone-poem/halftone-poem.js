/* Halftone poem: pads the word's box out to its ink and lines the word's screen up with the sheet, and the checks the
   render prints. Copy it beside piece.html with halftone-poem.css and load it after /kit/lib/fit.js, so the word is
   fitted before its screen is placed.

   The checks (lines after the kit's own in `print.mjs render`):
     check: halftone-poem: word ...     its capitals, the width of its ink, its cap tops and baseline (fractions of the height)
     check: halftone-poem: subject ...  where the subject's top meets the word, and how much of each letter it hides
     check: halftone-poem: fade ...     where the photograph's first dots start and where it is whole, against the word
     check: halftone-poem: small type . its colour in oklch; PROBLEM lines also catch long lines and a flat paper
     PROBLEM halftone-poem: ...         what the set never does: fix it, then render again */
(() => {
  const st = { matte: null, layers: null, P: null, seed: null };
  const canvasOf = () => document.querySelector('print-canvas');
  const size = (cv) => ({ W: parseFloat(cv.getAttribute('w')) || 1080, H: parseFloat(cv.getAttribute('h')) || 1440 });
  const f3 = (v) => v.toFixed(3), pct = (v) => `${Math.round(100 * v)}%`;

  // Each sheet its own paper. The kit's paper, canvas and ink filters take a seed, and left alone every sheet prints
  // the same grain speck for speck, which a critic laying ours side by side sees at once. Seeded from the word (a seed
  // set by hand is kept), before the kit builds anything.
  function seedOf(word) {
    let h = 2166136261;
    for (const c of word.toUpperCase()) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
    return (h % 9000) + 100;
  }
  function seedSheet() {
    const el = document.querySelector('.hp-word'); if (!el) return;
    const s = seedOf(el.textContent.trim()), de = document.documentElement, cv = canvasOf();
    if (!de.dataset.seed) de.dataset.seed = String(s % 997);
    if (cv && !cv.hasAttribute('seed')) cv.setAttribute('seed', String(s + 1));
    document.querySelectorAll('print-paper.hp-paper').forEach((p) => { if (!p.hasAttribute('seed')) p.setAttribute('seed', String(s)); });
    st.seed = s;
  }

  // The ink. The set's type, screen and edges are all softened by ink, never crisp like vector: the word's edge is
  // pushed out of true and bled a little (hp-press), and the typing is bled, its ribbon uneven in slow patches and a
  // fine tooth (hp-type). Sizes are sheet px.
  function installFilters(seed) {
    if (document.getElementById('hp-defs')) return;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.id = 'hp-defs'; svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
    svg.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    svg.innerHTML = `<defs>
  <filter id="hp-press" x="-2%" y="-4%" width="104%" height="108%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.45" numOctaves="2" seed="${seed}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.45"/>
  </filter>
  <filter id="hp-type" x="-4%" y="-12%" width="108%" height="124%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${seed + 1}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.9" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.42" result="b"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="${seed + 2}" result="m"/>
    <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.62" result="ma"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="1" seed="${seed + 3}" result="f"/>
    <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.4 0 0 0 0.72" result="fa"/>
    <feComposite in="ma" in2="fa" operator="arithmetic" k1="1.05" k2="0" k3="0" k4="0" result="mf"/>
    <feComposite in="b" in2="mf" operator="in"/>
  </filter>
</defs>`;
    document.body.appendChild(svg);
  }

  // The word's box takes in all its ink. The screen is painted only inside the box (background-clip: text), and a
  // tracked word's box stops short of its ink: the tracking comes off after the last letter too, so at -0.073 em
  // SWAY's box ended 31 px before the Y's arm and BASK's (-0.083 em) 36 px before the K's serifs, both cut flat; a Q's
  // tail hangs 35 px below the line box. So the box is padded out to the ink on every side, with the stroke tallen()
  // adds and 2 px of edge, and pulled back by as much, so the letters stay where fit.js put them. Whole px, so the
  // screen keeps its place on the sheet. tallen() runs it before it reads the box's offsets, so it and align() take the
  // padded box.
  function bleed(el, wt) {
    Object.assign(el.style, { padding: '0px', marginLeft: '0px', marginTop: '0px' });
    const cs = getComputedStyle(el), pen = document.createElement('canvas').getContext('2d');
    pen.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    pen.letterSpacing = cs.letterSpacing;
    pen.fontKerning = cs.fontKerning === 'none' ? 'none' : 'normal';
    const text = el.textContent.trim(), m = pen.measureText(cs.textTransform === 'uppercase' ? text.toUpperCase() : text);
    const w = parseFloat(cs.width), h = parseFloat(cs.height), o = wt / 2 + 2;
    const drop = (h - m.fontBoundingBoxAscent - m.fontBoundingBoxDescent) / 2 + m.fontBoundingBoxAscent;   // the baseline in the box
    const [l, r, t, b] = [m.actualBoundingBoxLeft + o, m.actualBoundingBoxRight + o - w, m.actualBoundingBoxAscent + o - drop,
      drop + m.actualBoundingBoxDescent + o - h].map((v) => Math.max(0, Math.ceil(v)));
    Object.assign(el.style, { padding: `${t}px ${r}px ${b}px ${l}px`, marginLeft: `${-l}px`, marginTop: `${-t}px` });
    el.dataset.hpPad = `${l},${r},${t},${b}`;
  }

  // The set's longer words keep their capitals a quarter of the width tall or more: their letters are drawn narrower
  // than a four-letter word's. Fitted to the width, a long word in this face comes out short (GATHER: 18% of the
  // width), so a word whose capitals are under data-min-cap (0.25) of the width is drawn taller from its cap tops,
  // to data-tall (0.26) and its letters read as a condensed cut. Drawn taller, its stems would keep their width while
  // its capitals grow, and it reads as a light Didone (round 5: THAW and DAWN at 1.13 to 1.16x, stems 0.21 of the
  // capitals, called "a lighter serif with hairline strokes"; the set's HUSH has them at 0.25). So it is also stroked
  // (transparent: the screen fills the stroke, as background-clip: text takes it in) by enough to give back the face's
  // own stem share (0.229 of its capitals), and moved down so its stroked cap tops stay at data-y.
  const FACE_STEM = 0.229;
  function tallen() {
    const cv = canvasOf(); if (!cv) return;
    const { W } = size(cv), log = JSON.parse(document.documentElement.dataset.fit || '{}');
    const fits = [...document.querySelectorAll('.fit')];
    document.querySelectorAll('.hp-word').forEach((el) => {
      const f = log[el.id || `fit${fits.indexOf(el)}`]; if (!f) return;
      const min = parseFloat(el.dataset.minCap || 0.25) * W, tall = parseFloat(el.dataset.tall || 0.26) * W;
      const a = f.cap < min ? tall / f.cap : 1, wt = (a - 1) * FACE_STEM * f.cap, t = (wt / 2) * a;
      bleed(el, wt);
      const top = f.base - f.cap, y0 = top - el.offsetTop;
      Object.assign(el.dataset, { hpA: a.toFixed(4), hpY0: y0.toFixed(2), hpWt: wt.toFixed(2), hpT: t.toFixed(2),
        hpCap: ((f.cap + wt) * a).toFixed(2), hpBase: (top + (f.cap + wt) * a).toFixed(2) });
      el.style.transformOrigin = `0px ${y0.toFixed(2)}px`;
      el.style.webkitTextStroke = wt > 0 ? `${wt.toFixed(2)}px transparent` : '';
      el.style.transform = a > 1 ? `translateY(${t.toFixed(2)}px) scaleY(${a.toFixed(4)})` : '';
    });
  }

  // The screen is a picture of the whole sheet: give it the sheet's size and pull it back by the word's own offset, so
  // its dots sit where the sheet's dots are, whatever the word's size and place. A word drawn taller has its screen
  // drawn shorter by the same factor, so its dots stay round and on the sheet's lattice.
  function align() {
    const cv = canvasOf(); if (!cv) return;
    const { W, H } = size(cv);
    document.querySelectorAll('.hp-word').forEach((el) => {
      const a = parseFloat(el.dataset.hpA || 1), y0 = parseFloat(el.dataset.hpY0 || 0), L = el.offsetLeft, T = el.offsetTop;
      const t = parseFloat(el.dataset.hpT || 0);   // tallen's move down, which the screen must not follow
      el.style.backgroundSize = `${W}px ${(H / a).toFixed(3)}px`;
      el.style.backgroundPosition = `${(-L).toFixed(2)}px ${(y0 - (T + y0 + t) / a).toFixed(2)}px`;
    });
  }

  async function load() {
    const cv = canvasOf(); if (!cv) return;
    const { W, H } = size(cv);
    try { const r = await fetch('pic/layers.json'); if (r.ok) st.layers = await r.json(); } catch (e) { /* none yet */ }
    const im = new Image(); im.src = document.documentElement.dataset.matte || 'pic/matte.png';
    try { await im.decode(); } catch (e) { return; }
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const cx = c.getContext('2d', { willReadFrequently: true }); cx.drawImage(im, 0, 0, W, H);
    const d = cx.getImageData(0, 0, W, H).data, m = new Uint8Array(W * H);
    for (let i = 0; i < W * H; i++) m[i] = d[i * 4];
    st.matte = { W, H, m };
  }

  function letterBoxes(el, k, cb) {
    const out = [], node = [...el.childNodes].find((n) => n.nodeType === 3);
    if (!node) return out;
    const text = node.textContent;
    for (let i = 0; i < text.length; i++) {
      if (/\s/.test(text[i])) continue;
      const rg = document.createRange(); rg.setStart(node, i); rg.setEnd(node, i + 1);
      const r = rg.getBoundingClientRect();
      out.push({ ch: text[i].toUpperCase(), x0: (r.left - cb.left) * k, x1: (r.right - cb.left) * k });
    }
    return out;
  }

  function audit() {
    const out = [], cv = canvasOf(); if (!cv) return out;
    const { W, H } = size(cv), cb = cv.getBoundingClientRect(), k = W / cb.width;
    const words = [...cv.querySelectorAll('.hp-word')];
    if (words.length !== 1) out.push(`PROBLEM halftone-poem: ${words.length} words set in .hp-word: the sheet carries exactly one`);
    const el = words[0]; if (!el) return out;
    const fits = [...document.querySelectorAll('.fit')], log = JSON.parse(document.documentElement.dataset.fit || '{}');
    const f = log[el.id || `fit${fits.indexOf(el)}`];
    if (!f) { out.push('PROBLEM halftone-poem: the word was not fitted: give it class="fit hp-word", an id, and data-x, data-w and data-y'); return out; }
    const word = el.textContent.trim(), a = parseFloat(el.dataset.hpA || 1);
    const cap = parseFloat(el.dataset.hpCap || f.cap), top = f.base - f.cap, base = top + cap;
    const x0 = parseFloat(el.dataset.x), wt = parseFloat(el.dataset.hpWt || 0), w = parseFloat(el.dataset.w) + wt;
    const stem = (FACE_STEM * f.cap + wt) / (cap / a);   // the stems' share of the capitals, as drawn
    out.push(`check: halftone-poem: word "${word.toUpperCase()}": ${word.length} capitals ${Math.round(cap)} px tall (${pct(cap / W)} of the width${a > 1 ? `, drawn ${a.toFixed(2)}x taller than the face and stroked ${wt.toFixed(1)} px` : ''}), stems ${stem.toFixed(3)} of the capitals' height (the set's HUSH 0.25; the face's own 0.229), its ink ${Math.round(w)} px wide (${pct(w / W)}), cap tops at ${f3(top / H)} and baseline at ${f3(base / H)} of the height`);
    if (stem < 0.21) out.push(`PROBLEM halftone-poem: the word's stems are ${stem.toFixed(3)} of its capitals' height: it reads as a light, condensed Didone. The set's are heavy (HUSH 0.25): keep the style's tallen(), which strokes a word it draws taller`);
    if (!/^[A-Za-z]{4,6}$/.test(word)) out.push(`PROBLEM halftone-poem: "${word}": the word is one English word of 4 to 6 letters`);
    if (w / W < 0.905 || w / W > 0.995) out.push(`PROBLEM halftone-poem: the word's ink is ${pct(w / W)} of the width: the set runs it 91 to 99%, edge to edge with a sliver of paper each side`);
    if (cap / W < 0.225 || cap / W > 0.345) out.push(`PROBLEM halftone-poem: the capitals are ${pct(cap / W)} of the width tall: the set's are 23 to 34%`);
    if (top / H < 0.195 || top / H > 0.355) out.push(`PROBLEM halftone-poem: the cap tops at ${f3(top / H)} of the height: the set puts them from 0.20 to 0.35, under the poem's paper`);
    if (base / H < 0.425 || base / H > 0.545) out.push(`PROBLEM halftone-poem: the baseline at ${f3(base / H)} of the height: the set keeps it from 0.43 to 0.54, so the photograph below is the sheet's lower half`);
    // the set packs its letters until neighbouring serifs nearly touch: read solves the tracking that does it
    // (a stroked word's letters each grow by half the stroke a side, so its packing counts the stroke too)
    const tr = parseFloat(el.dataset.track || 0), packed = tr - (f.size ? wt / f.size : 0);
    const pad = (el.dataset.hpPad || '0,0,0,0').split(',');
    out.push(`check: halftone-poem: word tracked ${tr} em${wt > 0 ? `, packed like ${packed.toFixed(4)} em with its stroke` : ''}; its box padded out to its ink by ${pad[0]} px left, ${pad[1]} right, ${pad[3]} below, so the screen reaches every edge`);
    if (!(packed <= -0.015)) out.push(`PROBLEM halftone-poem: the word is set at ${tr} em, near the face's own spacing, so its letters stand apart: the set packs them until neighbouring serifs nearly touch. Give it the data-track read --word prints`);

    if (!st.matte) out.push('PROBLEM halftone-poem: no pic/matte.png: the subject cannot pass in front of the word without it');
    else {
      const { m } = st.matte, xa = Math.max(0, Math.floor(x0)), xb = Math.min(W, Math.ceil(x0 + w));
      let high = null;
      for (let y = 0; y < Math.round(0.19 * H) && high == null; y++) { let n = 0; for (let x = 0; x < W; x++) if (m[y * W + x] > 127) n++; if (n >= 4) high = y; }
      if (high != null) out.push(`PROBLEM halftone-poem: the subject rises to ${f3(high / H)} of the height, into the top band: the top 18% holds only the poem and the inset, and the set's highest subject stops at 0.20. Refit the photograph lower, or make it again with the subject lower in the frame`);
      let sTop = null;
      for (let y = 0; y < H && sTop == null; y++) { let n = 0; for (let x = xa; x < xb; x++) if (m[y * W + x] > 127) n++; if (n >= 4) sTop = y; }
      if (sTop == null) out.push('PROBLEM halftone-poem: the matte has no subject under the word: something from the photograph must pass in front of it');
      else {
        const depth = (sTop - top) / cap;
        out.push(depth < 0 ? `check: halftone-poem: subject: its top rises ${Math.round(top - sTop)} px above the cap tops (a stem, a branch, a head passing in front of the word)` : `check: halftone-poem: subject: its top is ${pct(depth)} down the capitals (the set: 22 to 77%, or rising above the word)`);
        if (depth >= 0 && depth < 0.22) out.push(`PROBLEM halftone-poem: the subject's top is only ${pct(depth)} down the capitals: it grazes their tops, a near-miss. Lower it to about 45% down (the set: 22 to 77%), or let it rise clearly above the word`);
        if (depth > 0.77 && depth < 1) out.push(`PROBLEM halftone-poem: the subject's top is ${pct(depth)} down the capitals: it only grazes the word's foot, so the word sits on it instead of behind it. Raise it to about 45% down (the set: 22 to 77%)`);
        if (depth >= 1) out.push('PROBLEM halftone-poem: the subject does not reach the word: nothing passes in front of it. Raise the photograph (fit --at) or lower the word');
        const boxes = letterBoxes(el, k, cb), hid = [];
        for (const b of boxes) {
          let n = 0, s = 0;
          for (let y = Math.max(0, Math.round(top)); y < Math.min(H, Math.round(base)); y += 2) for (let x = Math.max(0, Math.round(b.x0)); x < Math.min(W, Math.round(b.x1)); x += 2) { n++; if (m[y * W + x] > 127) s++; }
          hid.push({ ch: b.ch, v: n ? s / n : 0 });
        }
        out.push(`check: halftone-poem: subject: hides ${hid.map((h) => `${h.ch} ${pct(h.v)}`).join(', ')} of the letters' cap band`);
        const ends = [hid[0], hid[hid.length - 1]].filter((h) => h && h.v > 0.3);
        for (const h of ends) out.push(`PROBLEM halftone-poem: the subject hides ${pct(h.v)} of the word's ${h === hid[0] ? 'first' : 'last'} letter (${h.ch}): the set keeps the first and last letters whole or nearly, so the word reads at once. Move the subject, or choose a word whose middle letters it can cross`);
        for (const h of hid.slice(1, -1)) if (h.v > 0.7) out.push(`PROBLEM halftone-poem: the subject hides ${pct(h.v)} of the ${h.ch}: a letter that is mostly gone makes the word a guess`);
      }
    }

    if (!st.layers) out.push('PROBLEM halftone-poem: no pic/layers.json: make the picture with halftone-poem.py layers');
    else {
      // the ramp's ends; the eye reads the first dots about 0.03 below its first end, and the margin covered about
      // 0.42 of the way down it (its haze runs on to full colour at its second end)
      const fa = st.layers.fade[0] + 0.03, fb = st.layers.fade[0] + 0.42 * (st.layers.fade[1] - st.layers.fade[0]);
      out.push(`check: halftone-poem: fade: the first dots near ${f3(fa)}, the margin covered near ${f3(fb)} of the height (cap tops ${f3(top / H)}, baseline ${f3(base / H)}; halftone-poem.py check measures them on the render)`);
      if (fb * H < top + 0.5 * cap) out.push(`PROBLEM halftone-poem: the photograph is whole near ${f3(fb)}, above the middle of the word: its dissolve shows above the word, not behind it. The set has it whole about two thirds down the capitals`);
      if (fa * H > top + 0.7 * cap) out.push(`PROBLEM halftone-poem: the first dots start near ${f3(fa)}, low in the word: the word stands on bare paper with the dissolve under it. The set starts them near the cap tops`);
    }

    const poems = [...cv.querySelectorAll('.hp-poem')], inset = cv.querySelector('.hp-inset');
    if (!poems.length) out.push('PROBLEM halftone-poem: no poem (.hp-poem): the set opens every sheet with typewriter lines at the top left');
    // the small type's colour: the word's hue, deep and full. The typing lightens it about 0.07 (the ribbon and the
    // bleed), so it is set darker than it reads: the set's typed cores are L 0.39 to 0.44 for a red (chroma about
    // 0.12) and 0.33 to 0.36 for a green. Round 5's, set at L 0.47 and 0.36, typed at 0.52 and 0.45: "dustier, greyer"
    if (poems.length && st.P) {
      const rgb = getComputedStyle(poems[0]).color.match(/[\d.]+/g).map(Number);
      const [L, A, B] = st.P.rgbToOklab(rgb[0], rgb[1], rgb[2]), C = Math.hypot(A, B);
      out.push(`check: halftone-poem: small type set at oklch ${L.toFixed(2)} ${C.toFixed(3)} (it types about 0.07 lighter; set it at L 0.25 to 0.37, a red with chroma 0.11 or more, so it types like the set's)`);
      if (L < 0.245 || L > 0.375) out.push(`PROBLEM halftone-poem: the small type is set at L ${L.toFixed(2)}: set from 0.25 to 0.37 it types like the set's (cores L 0.33 to 0.44); lighter reads dusty and grey, darker as black. Use the small colour read gives`);
      if (C < 0.04) out.push(`PROBLEM halftone-poem: the small type's chroma is ${C.toFixed(3)}: it reads as grey or black. The set types it in the word's own hue, chroma 0.045 or more (a red 0.11 or more)`);
    }
    // the lines: the set's are 14 to 27 characters (2 to 6 words, most 3 or 4), each couplet 30 to 41 characters
    for (const p of poems) {
      const lines = p.textContent.split('\n').map((t) => t.trim()).filter(Boolean);
      const long = lines.filter((t) => t.length > 27), total = lines.join('').length;
      if (long.length) out.push(`PROBLEM halftone-poem: "${long[0]}" is ${long[0].length} characters: the set's lines are 14 to 27 (most 3 or 4 words). Say it shorter`);
      if (!p.classList.contains('one') && lines.length !== 2) out.push(`PROBLEM halftone-poem: a couplet of ${lines.length} lines: the set's are two lines each`);
      if (!p.classList.contains('one') && total > 44) out.push(`PROBLEM halftone-poem: the couplet "${lines[0]}" runs to ${total} characters: the set's are 30 to 41`);
    }
    if (!cv.querySelector('.hp-paper')) out.push('PROBLEM halftone-poem: no <print-paper class="hp-paper">: the paper would be a flat fill, and the set\'s has a fine grain');
    else out.push(`check: halftone-poem: paper seed ${cv.querySelector('.hp-paper').getAttribute('seed')} (each word its own grain)`);
    const ib = inset && inset.getBoundingClientRect();
    for (const p of poems) {
      const r = p.getBoundingClientRect(), bottom = (r.bottom - cb.top) * k;
      if (st.layers && bottom > (st.layers.fade[0] + 0.03) * H - 24) out.push(`PROBLEM halftone-poem: "${p.textContent.trim().slice(0, 30)}" ends at ${Math.round(bottom)} px, on the photograph's dots: the poem sits on bare paper, above the first dots`);
      if (ib && r.right > ib.left - 20 && r.top < ib.bottom && r.bottom > ib.top) out.push(`PROBLEM halftone-poem: "${p.textContent.trim().slice(0, 30)}" runs to ${Math.round((r.right - cb.left) * k)} px, within 20 px of the ORIGINAL inset: stop it 30 to 40 px short`);
    }
    if (!inset) out.push('PROBLEM halftone-poem: no ORIGINAL inset (.hp-inset): every sheet in the set carries the whole photograph top right');
    else {
      const im = inset.querySelector('img'), lab = inset.querySelector('.hp-label');
      if (im && im.naturalWidth && Math.abs(im.naturalWidth / im.naturalHeight - 0.75) > 0.02) out.push('PROBLEM halftone-poem: the inset is not 3:4: show the whole photograph (fit writes thumb.jpg)');
      if (!lab || lab.textContent.trim().toUpperCase() !== 'ORIGINAL') out.push('PROBLEM halftone-poem: the inset\'s label reads "ORIGINAL", and nothing else');
      // where it sits: the set's own ranges (read prints a place inside them for each word)
      const r = inset.getBoundingClientRect(), mat = inset.classList.contains('mat');
      const iw = r.width * k, ir = W - (r.right - cb.left) * k, it = (r.top - cb.top) * k;
      const [w0, w1, r0, r1, t0, t1] = mat ? [204, 216, 40, 50, 42, 52] : [148, 169, 30, 40, 22, 33];
      out.push(`check: halftone-poem: inset ${Math.round(iw)} px wide, ${Math.round(ir)} px from the right, ${Math.round(it)} px from the top`);
      const ibot = (r.bottom - cb.top) * k;
      if (top < ibot + 20) out.push(`PROBLEM halftone-poem: the word's cap tops at ${Math.round(top)} px run into the ${mat ? 'mat' : 'inset and its label'}, which reach ${Math.round(ibot)} px: the set keeps 25 px or more of paper between them. Lower the word (read --word${mat ? ' --one' : ''} places it)`);
      if (iw < w0 || iw > w1 || ir < r0 || ir > r1 || it < t0 || it > t1) out.push(`PROBLEM halftone-poem: the inset is ${Math.round(iw)} px wide, ${Math.round(ir)} from the right and ${Math.round(it)} from the top: the set's ${mat ? 'mat is 206 to 214 wide, 42 to 48 from the right, 44 to 50 down' : 'is 150 to 167 wide, 32 to 38 from the right, 24 to 31 down'}. Use the places read --word prints`);
    }
    // the couplets: the set's never sit in the same place twice, but always inside these ranges
    const c1 = poems[0];
    if (c1) {
      const r = c1.getBoundingClientRect(), l = (r.left - cb.left) * k, t = (r.top - cb.top) * k;
      out.push(`check: halftone-poem: first couplet at ${Math.round(l)}, ${Math.round(t)}`);
      if (l < 44 || l > 68 || t < 94 || t > 130) out.push(`PROBLEM halftone-poem: the first couplet's box is at ${Math.round(l)}, ${Math.round(t)}: the set hangs it 47 to 66 px from the left and its box 97 to 128 px down. Use the places read --word prints`);
    }
    if (poems[1] && ib) {
      const r = poems[1].getBoundingClientRect(), t = (r.top - cb.top) * k, gap = (ib.left - r.right) * k;
      if (t < 168 || t > 200) out.push(`PROBLEM halftone-poem: the second couplet's box starts ${Math.round(t)} px down: the set's starts 172 to 197. Use the places read --word prints`);
      if (gap > 48) out.push(`PROBLEM halftone-poem: the second couplet ends ${Math.round(gap)} px short of the inset: the set's longest line ends 23 to 43 px short of it. Use the places read --word prints`);
    }
    return out;
  }

  if (window.Print) Print.extend(async (P) => {
    st.P = P;
    seedSheet();
    installFilters(st.seed || 4);
    align();
    await load();
    document.addEventListener('print-ready', () => { tallen(); align(); });
    const base = P.audit;
    P.audit = () => { const lines = base ? base() : []; try { return [...lines, ...audit()]; } catch (e) { return [...lines, `PROBLEM halftone-poem: the check itself failed (${e.message})`]; } };
  });
})();
