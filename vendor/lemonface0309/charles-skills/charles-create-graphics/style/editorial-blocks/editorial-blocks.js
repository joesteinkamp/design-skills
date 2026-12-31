/* Editorial blocks: the photographs' surface, one picture seen through several blocks, and the block check the render
   prints. Copy it beside piece.html with editorial-blocks.css and load it after /kit/lib/print.js and /kit/lib/fit.js.

   Every <print-photo> gets the set's surface unless its tag sets an attribute itself:
       mode="mono" contrast="1" black="-0.06" white="1.06" grain="0.35" size="1.1" ink=<the sheet's black>, a seed of
       its own. Measured on the set's photographs at 1414 px wide: darkest 5% at L 0.10 to 0.28, fine clumped grain
       (sigma 2 to 7 of 255). Override only for a reason the set has: ink="var(--pink)" (or another accent) for one
       picture in the accent; invert for a negative; pos, zoom, black, white, bright for the tone. Never another mode:
       a halftone or photocopy screen crushed round 3's pictures to two tones.

     <eb-window src="pic/a.jpg" blocks="p1 p2 p3" pos="50% 40%"></eb-window>
         ONE photograph drawn once over the box that holds the named blocks (their ids) and shown only inside them,
         so it carries on behind the seams and lines up from block to block. It takes every <print-photo> attribute
         (mode, ink, pos, zoom, contrast, black, white, grain, size, screen, angle, invert). Put it after its blocks,
         and leave those blocks without a picture or a fill of their own (type may sit in them: the script lifts
         the blocks over the picture).

     <div class="at over switch" acc="var(--blue)" style="--x:0;--y:0;--w:24;--h:34"> fitted letters </div>
         THE INK SWITCH. Its letters print in the sheet's ink on the paper and in the accent where they lie over a
         photograph, changing exactly on the photograph's edge. Give the letters no colour of their own.

   The block check (lines after the kit's own in `print.mjs render`):
     check: blocks ...    how many blocks hold a picture, type, a field or nothing; the seam and frame; the share of the
                          sheet that is picture, field, and ground with nothing on it; each photograph's file and the
                          blocks it shows in; each crossing and the blocks it runs over; each photograph's darks and
                          lights as rendered, and how far its file is enlarged; the distinct insets of text from its
                          block's edge
     PROBLEM blocks ...   a block off the half-cell, two blocks that overlap, ground with nothing on it over --air-max,
                          a photograph in another mode than mono or duotone, a photograph enlarged past 1.4 sheet px
                          per pixel of its file (it prints soft and blocky),
                          a seam down the sheet's centre (a two-column split), neighbouring blocks whose edges miss
                          by under 2 cells, a crossing that crosses nothing or more than two crossings, a sheet with
                          no break (no crossing and no type on a photograph) or a break spanning under a third of the
                          sheet's width and of its height, a photograph whose darks are crushed under L 0.10 or whose
                          lights stop under L 0.85, a text edge 1 to 16 px off another (left-hung lines only), type
                          under 21 px */
(() => {
  const ATTRS = ['mode', 'ink', 'ink2', 'pos', 'zoom', 'contrast', 'bright', 'black', 'white', 'grain', 'size', 'seed', 'screen', 'angle', 'invert'];
  const PHOTO = { mode: 'mono', contrast: '1', black: '-0.06', white: '1.06', grain: '0.35', size: '1.1' };

  /* ---- <eb-window>: one picture through several blocks ---- */
  function buildWindows() {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return;
    canvas.querySelectorAll('eb-window').forEach((win, n) => {
      const ids = (win.getAttribute('blocks') || '').split(/\s+/).filter(Boolean);
      const boxes = ids.map((id) => {
        const el = document.getElementById(id);
        if (!el) { console.error(`eb-window: no block with id "${id}"`); return null; }
        el.dataset.win = String(n); el.style.zIndex = '1';              // its type prints over the picture
        const s = getComputedStyle(el);
        return { l: parseFloat(s.left), t: parseFloat(s.top), w: parseFloat(s.width), h: parseFloat(s.height) };
      }).filter(Boolean);
      if (!boxes.length) { win.remove(); return; }
      const L = Math.min(...boxes.map((b) => b.l)), T = Math.min(...boxes.map((b) => b.t));
      const R = Math.max(...boxes.map((b) => b.l + b.w)), B = Math.max(...boxes.map((b) => b.t + b.h));
      const ph = document.createElement('print-photo');
      ph.setAttribute('src', win.getAttribute('src'));
      for (const k of ATTRS) if (win.hasAttribute(k)) ph.setAttribute(k, win.getAttribute(k));
      const path = boxes.map((b) => `M${(b.l - L).toFixed(2)} ${(b.t - T).toFixed(2)}h${b.w.toFixed(2)}v${b.h.toFixed(2)}h${(-b.w).toFixed(2)}Z`).join(' ');
      ph.style.cssText = `position:absolute;left:${L}px;top:${T}px;width:${R - L}px;height:${B - T}px;clip-path:path('${path}')`;
      ph.dataset.window = String(n); ph.dataset.blocks = ids.join(' ');
      if (win.id) ph.id = win.id;
      win.replaceWith(ph);
    });
  }

  /* ---- the ink switch: letters in the sheet's ink on the paper, in the accent over the photographs ----
     Each letter keeps its own ink as a background and the accent as rectangles at the photographs' places, and shows
     them through its glyphs (background-clip: text), so one letter changes ink exactly on a photograph's edge. Runs
     after fit.js has placed the letters (its step is registered first). */
  function buildSwitches() {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return;
    const layers = [...canvas.querySelectorAll('.at.over.switch')]; if (!layers.length) return;
    const box = (el) => { const s = getComputedStyle(el); return { l: parseFloat(s.left), t: parseFloat(s.top), w: parseFloat(s.width), h: parseFloat(s.height) }; };
    const pics = [...canvas.querySelectorAll('.at:not(.over)')].filter((el) => el.querySelector('print-photo') || el.dataset.win != null).map(box);
    const cb = canvas.getBoundingClientRect(), k = cb.width / (parseFloat(getComputedStyle(canvas).width) || cb.width);
    for (const layer of layers) {
      const acc = layer.getAttribute('acc') || 'var(--acc)';
      const glyphs = [...layer.querySelectorAll('*')].filter((e) => [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()));
      for (const el of glyphs) {
        const ink = getComputedStyle(el).color;
        Object.assign(el.style, { padding: '0.3em', margin: '-0.3em' });          // room for the ink beyond the line box; the letter stays put
        const r = el.getBoundingClientRect(), sx = (r.left - cb.left) / k, sy = (r.top - cb.top) / k;
        Object.assign(el.style, {
          backgroundColor: ink, backgroundRepeat: 'no-repeat',
          backgroundImage: pics.map(() => `linear-gradient(${acc}, ${acc})`).join(', ') || 'none',
          backgroundSize: pics.map((q) => `${q.w.toFixed(2)}px ${q.h.toFixed(2)}px`).join(', '),
          backgroundPosition: pics.map((q) => `${(q.l - sx).toFixed(2)}px ${(q.t - sy).toFixed(2)}px`).join(', '),
          color: 'transparent', webkitTextFillColor: 'transparent', webkitBackgroundClip: 'text', backgroundClip: 'text',
        });
      }
    }
  }

  /* ---- the photographs' surface ---- */
  const NAT = new Map();   // each picture's file, loaded once more so the check can read its own size
  function photoDefaults() {
    const canvas = document.querySelector('print-canvas'); if (!canvas) return;
    const black = getComputedStyle(canvas).getPropertyValue('--black').trim() || '#09080a';
    canvas.querySelectorAll('print-photo').forEach((ph, i) => {
      const src = ph.getAttribute('src'); if (src && !NAT.has(src)) { const im = new Image(); im.src = src; NAT.set(src, im); }
      for (const [k, v] of Object.entries(PHOTO)) if (!ph.hasAttribute(k)) ph.setAttribute(k, v);
      if (!ph.hasAttribute('ink')) ph.setAttribute('ink', black);
      if (!ph.hasAttribute('seed')) ph.setAttribute('seed', String(11 + 7 * i));
    });
  }

  /* OKLab L of an sRGB colour, 0..255 */
  const toLin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
  function Lof(r, g, b) {
    const R = toLin(r), G = toLin(g), B = toLin(b);
    const l = Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B);
    const m = Math.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B);
    const s = Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
    return 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s;
  }

  /* ---- the block check ---- */
  function blockAudit() {
    const out = [], canvas = document.querySelector('print-canvas'); if (!canvas) return out;
    const cb = canvas.getBoundingClientRect(), W = cb.width, H = cb.height;
    const cs = getComputedStyle(canvas), v = (k, d) => { const x = parseFloat(cs.getPropertyValue(k)); return Number.isNaN(x) ? d : x; };
    const seam = v('--seam', 0), frame = v('--frame', 0), airMax = v('--air-max', 0.3);
    const rel = (r) => ({ l: r.left - cb.left, t: r.top - cb.top, r: r.right - cb.left, b: r.bottom - cb.top });
    const f1 = (x) => (Math.round(x * 10) / 10).toString(), f2 = (x) => x.toFixed(2), pc = (x) => `${Math.round(100 * x)}%`;
    const all = [...canvas.querySelectorAll('.at')];
    const overs = all.filter((el) => el.classList.contains('over'));
    const blocks = all.filter((el) => !el.classList.contains('over'));
    const nameOf = (el) => (el.id ? `#${el.id}` : `.${[...el.classList].join('.')}`);

    // 1. on the half-cell, and no two blocks overlapping (a crossing lies over blocks on purpose)
    const bad = [];
    for (const el of all) {
      const s = getComputedStyle(el), q = ['--x', '--y', '--w', '--h'].map((k) => parseFloat(s.getPropertyValue(k)));
      if (q.some((x) => Number.isNaN(x))) bad.push(`${nameOf(el)} has no --x, --y, --w or --h`);
      else if (q.some((x) => Math.abs(x * 2 - Math.round(x * 2)) > 0.001)) bad.push(`${nameOf(el)} at ${q.join(', ')}: whole and half cells only`);
    }
    const R = blocks.map((el) => ({ el, ...rel(el.getBoundingClientRect()) }));
    for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) {
      const a = R[i], b = R[j], ox = Math.min(a.r, b.r) - Math.max(a.l, b.l), oy = Math.min(a.b, b.b) - Math.max(a.t, b.t);
      if (ox > 1 && oy > 1) bad.push(`${a.el.id || 'a block'} and ${b.el.id || 'a block'} overlap by ${f1(ox)} x ${f1(oy)} px: blocks butt or stand a seam apart, never on top of each other (type that runs over an edge goes in a crossing, class="at over")`);
    }

    // 2. what each block holds
    const ground = getComputedStyle(canvas).getPropertyValue('--ground').trim();
    const paperish = new Set([ground].map((c) => c.toLowerCase()));   // the ground's colour is ground; on a dark sheet a paper block is a field
    const rgb = (c) => { const d = document.createElement('div'); d.style.color = c; canvas.appendChild(d); const x = getComputedStyle(d).color; d.remove(); return x; };
    const paperRGB = new Set([...paperish].filter(Boolean).map(rgb));
    const hasText = (el) => [...el.querySelectorAll('*')].concat([el]).some((e) => [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()));
    const kinds = { picture: 0, type: 0, field: 0, empty: 0 };
    const fieldRects = [];
    for (const b of R) {
      const bg = getComputedStyle(b.el).backgroundColor, filled = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent' && !paperRGB.has(bg);
      if (b.el.querySelector('print-photo') || b.el.dataset.win != null) kinds.picture++;
      else if (hasText(b.el)) kinds.type++;
      else if (filled) kinds.field++;
      else kinds.empty++;
      if (filled) fieldRects.push(b);
    }

    // 3. shares, on a 4 px map: picture, field, and everything that holds nothing
    const S = 4, gw = Math.ceil(W / S), gh = Math.ceil(H / S), pic = new Uint8Array(gw * gh), held = new Uint8Array(gw * gh);
    const mark = (r, ...maps) => {
      const x0 = Math.max(0, Math.round(r.l / S)), x1 = Math.min(gw, Math.round(r.r / S)), y0 = Math.max(0, Math.round(r.t / S)), y1 = Math.min(gh, Math.round(r.b / S));
      for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) for (const m of maps) m[y * gw + x] = 1;
    };
    const photos = [...canvas.querySelectorAll('print-photo')];
    for (const ph of photos) {
      if (ph.dataset.blocks) ph.dataset.blocks.split(' ').forEach((id) => { const el = document.getElementById(id); if (el) mark(rel(el.getBoundingClientRect()), pic, held); });
      else {
        const host = ph.closest('.at'), r = rel(ph.getBoundingClientRect());
        if (host) { const h = rel(host.getBoundingClientRect()); mark({ l: Math.max(r.l, h.l), t: Math.max(r.t, h.t), r: Math.min(r.r, h.r), b: Math.min(r.b, h.b) }, pic, held); }
        else mark(r, pic, held);
      }
    }
    const fld = new Uint8Array(gw * gh); for (const b of fieldRects) mark(b, fld, held);
    const texts = [];
    canvas.querySelectorAll('*').forEach((el) => {
      if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) return;
      const fs = parseFloat(getComputedStyle(el).fontSize), rg = document.createRange(); rg.selectNodeContents(el);
      const rs = [...rg.getClientRects()].filter((q) => q.width > 1 && q.height > 1).map(rel);
      if (!rs.length) return;
      const host = el.closest('.at'), over = host && host.classList.contains('over');
      const clip = host && !over ? rel(host.getBoundingClientRect()) : { l: 0, t: 0, r: W, b: H };
      for (const q of rs) mark({ l: Math.max(clip.l, q.l - fs * 0.25), t: Math.max(clip.t, q.t - fs * 0.25), r: Math.min(clip.r, q.r + fs * 0.25), b: Math.min(clip.b, q.b + fs * 0.25) }, held);
      texts.push({ el, fs, host, over, rs, l: Math.min(...rs.map((q) => q.l)), text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 24) });
    });
    const share = (m) => m.reduce((s, x) => s + x, 0) / m.length;
    const air = 1 - share(held);
    out.push(`check: blocks: ${blocks.length} on the grid (${kinds.picture} picture, ${kinds.type} type, ${kinds.field} field, ${kinds.empty} empty), ${overs.length} crossing${overs.length === 1 ? '' : 's'}; seam ${f1(seam)} px, frame ${f1(frame)} px; pictures cover ${pc(share(pic))} of the sheet, filled blocks (any fill but the ground) ${pc(share(fld))}, ground with nothing on it ${pc(air)}`);
    for (const b of bad) out.push(`PROBLEM blocks: ${b}`);
    {
      const cells = (el) => ['--x', '--y', '--w', '--h'].map((k) => parseFloat(getComputedStyle(el).getPropertyValue(k)));
      const C = blocks.map((el) => { const [x, y, w, h] = cells(el); return { el, x, y, w, h }; }).filter((c) => [c.x, c.y, c.w, c.h].every((n) => !Number.isNaN(n)));
      const cols = +cs.getPropertyValue('--cols') || 24, rows = +cs.getPropertyValue('--rows') || 34, mid = cols / 2;
      const xs = new Set(); C.forEach((c) => { if (c.x > 0) xs.add(c.x); if (c.x + c.w < cols) xs.add(c.x + c.w); });
      const spans = []; C.forEach((c) => { if (Math.abs(c.x - mid) <= 0.5 || Math.abs(c.x + c.w - mid) <= 0.5) spans.push([c.y, c.y + c.h]); });
      spans.sort((p, q) => p[0] - q[0]); let run = 0, cur = null;
      for (const sp of spans) { if (cur && sp[0] <= cur[1]) cur[1] = Math.max(cur[1], sp[1]); else { if (cur) run += cur[1] - cur[0]; cur = sp.slice(); } }
      if (cur) run += cur[1] - cur[0];
      if (run > rows * 0.6 && xs.size < 4) out.push(`PROBLEM blocks: a seam runs down the sheet's centre for ${pc(run / rows)} of its height, splitting it into two equal columns: the set's columns are unequal. Move the split off the centre by 2 cells or more, or run one block across it.`);
      const near = [];
      for (let i = 0; i < C.length; i++) for (let j = i + 1; j < C.length; j++) {
        const a = C[i], b = C[j];
        const side = (a.x + a.w === b.x || b.x + b.w === a.x) && Math.min(a.y + a.h, b.y + b.h) > Math.max(a.y, b.y);
        const stack = (a.y + a.h === b.y || b.y + b.h === a.y) && Math.min(a.x + a.w, b.x + b.w) > Math.max(a.x, b.x);
        const ea = side ? [a.y, a.y + a.h] : stack ? [a.x, a.x + a.w] : [], eb = side ? [b.y, b.y + b.h] : stack ? [b.x, b.x + b.w] : [];
        for (const p of ea) for (const q of eb) { const d = Math.abs(p - q); if (d > 0 && d < 2) near.push(`${a.el.id ? '#' + a.el.id : 'a block'} and ${b.el.id ? '#' + b.el.id : 'a block'} (${d} cell${d === 1 ? '' : 's'})`); }
      }
      for (const n of [...new Set(near)]) out.push(`PROBLEM blocks: edges of neighbouring blocks miss by under 2 cells: ${n}. A step that small reads as an error; line the edges up or step them 2 cells or more.`);
    }
    if (air > airMax) out.push(`PROBLEM blocks: ${pc(air)} of the sheet is ground with nothing on it (over ${pc(airMax)}): the sheet is tiled, not aired. Give the empty space to a picture or a block of type, or cut a block.`);

    // 4. the break: crossings (each must run over a block's edge; two at most), and type lying on a photograph
    let breaks = 0, span = 0;
    for (const o of overs) {
      const ink = texts.filter((t) => o.contains(t.el)).flatMap((t) => t.rs);
      if (!ink.length) { out.push(`PROBLEM blocks: the crossing ${nameOf(o)} holds no type`); continue; }
      const crossed = R.filter((b) => ink.some((q) => Math.min(q.r, b.r) - Math.max(q.l, b.l) > 2 && Math.min(q.b, b.b) - Math.max(q.t, b.t) > 2));
      const onGround = ink.some((q) => !R.some((b) => q.l >= b.l - 1 && q.r <= b.r + 1 && q.t >= b.t - 1 && q.b <= b.b + 1));
      const n = crossed.length + (onGround && crossed.length ? 1 : 0);
      if (n < 2) out.push(`PROBLEM blocks: the crossing ${nameOf(o)} lies inside one block: put its type in that block, or move it so it runs over the edge`);
      else {
        const sw = (Math.max(...ink.map((q) => q.r)) - Math.min(...ink.map((q) => q.l))) / W, sh = (Math.max(...ink.map((q) => q.b)) - Math.min(...ink.map((q) => q.t))) / H;
        breaks++; span = Math.max(span, sw, sh);
        out.push(`check: blocks: crossing ${nameOf(o)} runs over ${crossed.map((b) => b.el.id ? '#' + b.el.id : 'a block').join(', ')}${onGround ? ' and the ground' : ''}; it spans ${pc(sw)} of the width and ${pc(sh)} of the height`);
      }
    }
    if (overs.length > 2) out.push(`PROBLEM blocks: ${overs.length} crossings: two at most, or the blocks stop reading as blocks`);
    const onPhoto = texts.filter((t) => t.host && !t.over && (t.host.querySelector('print-photo') || t.host.dataset.win != null)).length;
    if (onPhoto) out.push(`check: blocks: ${onPhoto} line${onPhoto === 1 ? '' : 's'} of type on a photograph`);
    if (!breaks && !onPhoto) out.push(`PROBLEM blocks: no break: nothing crosses a block's edge and no type lies on a photograph. One big move plays across the grid (editorial-blocks.md, step 2): the name or the date, giant, as a crossing or through the ink switch, spanning a third of the sheet's width or height.`);
    else if (breaks && span < 1 / 3) out.push(`PROBLEM blocks: the break spans ${pc(span)} of the sheet at most: make it a third of the sheet's width or height at least, or a phone doesn't see it.`);

    // 5. photographs: which file shows in which blocks, and how dark their darks print
    const bySrc = {};
    for (const ph of photos) {
      const src = ph.getAttribute('src'), k = (bySrc[src] = bySrc[src] || { n: 0, inv: 0, win: 0 });
      const nb = ph.dataset.blocks ? ph.dataset.blocks.split(' ').length : 1;
      k.n += nb; if (ph.hasAttribute('invert')) k.inv += nb; if (ph.dataset.blocks) k.win++;
    }
    const list = Object.entries(bySrc).map(([s, k]) => `${s.split('/').pop()} in ${k.n} block${k.n === 1 ? '' : 's'}${k.win ? ' (through a window)' : ''}${k.inv ? `, ${k.inv} negative` : ''}`);
    if (list.length) out.push(`check: blocks: photographs: ${list.join('; ')}`);
    const toSheet = (parseFloat(cs.width) || W) / W;
    for (const ph of photos) {
      const mode = ph.getAttribute('mode') || 'grain', c = ph.querySelector('canvas');
      const pname = (ph.getAttribute('src') || '').split('/').pop() + (ph.dataset.blocks ? ` (#${ph.dataset.blocks.split(' ').join(' #')})` : '');
      if (!['mono', 'duotone'].includes(mode)) { out.push(`PROBLEM blocks: photo ${pname} prints in mode ${mode}: the set's photographs print in full tone with fine film grain (mode mono, the default; duotone for one ink). A halftone or photocopy screen crushed round 3's pictures to two tones.`); continue; }
      const im = NAT.get(ph.getAttribute('src'));
      if (im && im.complete && im.naturalWidth) {
        const r = ph.getBoundingClientRect(), zoom = parseFloat(ph.getAttribute('zoom') || '1') || 1;
        const e = Math.max((r.width * toSheet) / im.naturalWidth, (r.height * toSheet) / im.naturalHeight) * zoom;
        out.push(`check: blocks: photo ${pname}: file ${im.naturalWidth} x ${im.naturalHeight} px, shown at ${f2(e)} sheet px per pixel (1.4 at most)`);
        if (e > 1.4) out.push(`PROBLEM blocks: photo ${pname} is enlarged to ${f2(e)} sheet px per pixel of its file: over 1.4 it prints soft and blocky beside the set's scans (round 3's archive pictures did). Fetch a larger file (source get --max 1920, or the original), zoom out, or give it a smaller block.`);
      }
      if (!c) continue;
      let d; try { d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; } catch (e) { continue; }
      const ink = P.parseColor(ph.getAttribute('ink') || getComputedStyle(ph).color), base = P.parseColor(getComputedStyle(ph).backgroundColor || '#fefefe');
      const Ls = [], step = Math.max(1, Math.floor(Math.sqrt(c.width * c.height / 40000)));
      for (let y = 0; y < c.height; y += step) for (let x = 0; x < c.width; x += step) {
        const q = (y * c.width + x) * 4, a = d[q + 3] / 255;
        Ls.push(mode === 'duotone' ? Lof(d[q], d[q + 1], d[q + 2]) : Lof(ink[0] * a + base[0] * (1 - a), ink[1] * a + base[1] * (1 - a), ink[2] * a + base[2] * (1 - a)));
      }
      Ls.sort((p, q) => p - q);
      const p5 = Ls[Math.floor(Ls.length * 0.05)], p50 = Ls[Math.floor(Ls.length * 0.5)], p95 = Ls[Math.floor(Ls.length * 0.95)];
      const name = (ph.getAttribute('src') || '').split('/').pop() + (ph.dataset.blocks ? ` (#${ph.dataset.blocks.split(' ').join(' #')})` : '');
      out.push(`check: blocks: photo ${name}: darkest 5% at L ${f2(p5)}, middle L ${f2(p50)}, lightest 5% at L ${f2(p95)} (the set: darks 0.10 to 0.28, lights 0.85 to 1.00)`);
      if (p5 < 0.1) out.push(`PROBLEM blocks: photo ${name} prints its darkest 5% at L ${f2(p5)}: the set's photographs keep their darks grey (L 0.10 to 0.28) under type that is black. Lower its black attribute (more negative) or its contrast.`);
      if (p95 < 0.85) out.push(`PROBLEM blocks: photo ${name} prints its lightest 5% at L ${f2(p95)}: the set's photographs print their lights up to the paper (L 0.93 to 1.00 on most), so this one reads milky. Lower its white attribute (white="0.85"; 0.6 to 0.75 for a dim frame: the lights clip to paper and the darks stay grey), or pick a frame with real whites.`);
    }

    // 6. text: the floor, and edges that nearly meet
    for (const t of texts) if (t.fs < 21 - 0.01 && !t.el.closest('.fit, .stack')) out.push(`PROBLEM blocks: "${t.text}" is ${f1(t.fs)} px: 21 px (1.7% of the width) is the floor for any line`);
    const insets = texts.filter((t) => t.host && !t.over && !t.el.closest('.fit, .stack')).map((t) => ({ d: t.l - rel(t.host.getBoundingClientRect()).l, text: t.text })).filter((t) => t.d >= 0);
    insets.sort((p, q) => p.d - q.d);
    const groups = []; for (const e of insets) { const g = groups[groups.length - 1]; if (g && e.d - g.d <= 1.5) g.n.push(e.text); else groups.push({ d: e.d, n: [e.text] }); }
    if (groups.length) out.push(`check: blocks: text starts ${groups.map((g) => `${f1(g.d)} px (${g.n.length})`).join(', ')} in from its block's left edge`);
    const lefts = texts.filter((t) => !t.el.closest('.fit, .stack, .t.r') && !['right', 'end', 'center'].includes(getComputedStyle(t.el).textAlign)).map((t) => ({ x: t.l, text: t.text })).sort((p, q) => p.x - q.x);
    const lg = []; for (const e of lefts) { const g = lg[lg.length - 1]; if (g && e.x - g.x <= 1) g.n.push(e.text); else lg.push({ x: e.x, n: [e.text] }); }
    for (let i = 1; i < lg.length; i++) { const d = lg[i].x - lg[i - 1].x; if (d > 1 && d < 16) out.push(`PROBLEM blocks: "${lg[i - 1].n[0]}" starts at x ${f1(lg[i - 1].x)} and "${lg[i].n[0]}" at x ${f1(lg[i].x)}: ${f1(d)} px apart reads as a miss. Put both on one edge, or a clear step apart.`); }
    return out;
  }

  /* a fitted display line takes its class's tracking: fit.js sets letter-spacing from data-track, so copy it there
     before any part of the kit runs (DOMContentLoaded comes before the kit's own steps) */
  function trackFitted() {
    document.querySelectorAll('.fit.big').forEach((el) => {
      if (el.dataset.track) return;
      const cs = getComputedStyle(el), ls = parseFloat(cs.letterSpacing), fs = parseFloat(cs.fontSize);
      if (!Number.isNaN(ls) && fs) el.dataset.track = (ls / fs).toFixed(3);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', trackFitted); else trackFitted();

  let P = window.Print;
  if (P) P.extend((PP) => {
    P = PP;
    try { buildWindows(); } catch (e) { console.error('eb-window: ' + e.message); }
    try { photoDefaults(); } catch (e) { console.error('eb photos: ' + e.message); }
    try { buildSwitches(); } catch (e) { console.error('eb switch: ' + e.message); }
    const base = PP.audit;
    PP.audit = () => { const lines = base ? base() : []; try { return [...lines, ...blockAudit()]; } catch (e) { return [...lines, `PROBLEM blocks: the block check itself failed (${e.message})`]; } };
  });
})();
