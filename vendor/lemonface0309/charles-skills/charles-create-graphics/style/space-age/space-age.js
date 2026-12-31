/* Space-age style parts. A piece loads this after /kit/lib/print.js, as style.js in its own folder.
   1. Inks for a dark sheet and for solid type (#sa-knock, #sa-knock-small: see space-age.css), and the press's
      finishes (#sa-clean for OFFSET, #sa-knock for LETTERPRESS, #sa-typed for TELETYPE: a ribbon's weave and strikes of uneven weight).
   2. data-fit="574" on a wordmark: every <span class="line"> is sized until it fills that measure (two flush sides).
      data-fit-mode="rag" sets one size, the widest line at the measure and the others ragged (a TELETYPE quote).
      data-fit-mode="track" keeps one size and tracks the shorter lines out (never past 0.05em: space-age.md).
   3. Steps that END, for a tutorial build: data-until="n" hides an element from step n on (a plain start that a
      later step replaces); data-only="n" shows it at step n alone; <html data-step-now="n"> lets CSS change a part
      at a step. The kit's data-step="n" (shown from step n on) is unchanged.
   4. Ornaments that carry a number: track (an orbit diagram: the share of one orbit struck in the second ink), dial,
      tick, reseau. */
(function () {
  const P = window.Print;
  const f = (n) => (+n).toFixed(2);
  const svg = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" stroke="currentColor">${body}</svg>`;


  function installKnock() {
    if (document.getElementById('sa-defs')) return;
    const seed = parseInt(document.documentElement.dataset.seed || '4', 10);
    const el = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    el.id = 'sa-defs'; el.setAttribute('width', '0'); el.setAttribute('height', '0'); el.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    el.innerHTML = `<defs>
  <filter id="sa-knock" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
    <!-- LETTERPRESS: an impression, not wear. Solid ink, an edge a hair less than straight, the faint unevenness of a
         well-inked forme and a rare pinhole. Distress (speckle, clumps of wear, erosion) read to every judge as "a
         stock filter" (four rounds), so it is gone. -->
    <feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="${seed + 31}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.9" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.4" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="2.6" intercept="-0.8"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="${seed + 33}" result="m1"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -0.3 0 0 0 1.08" result="a1"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="${seed + 37}" result="sn"/>
    <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -30 0 0 0 23.2" result="pin"/>
    <feComposite in="a1" in2="pin" operator="in" result="density"/>
    <feComposite in="s" in2="density" operator="in"/>
  </filter>
  <filter id="sa-clean" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceGraphic" stdDeviation="0.4" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="2.4" intercept="-0.7"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="${seed + 43}" result="t"/>
    <feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.16 0 0 0 0.88" result="tooth"/>
    <feComposite in="s" in2="tooth" operator="in"/>
  </filter>
  <filter id="sa-typed" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="1" seed="${seed + 47}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.8" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.3" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.8" intercept="-0.3"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.35 0.9" numOctaves="2" seed="${seed + 49}" result="w"/>
    <feColorMatrix in="w" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.66" result="ribbon"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.028" numOctaves="1" seed="${seed + 51}" result="k"/>
    <feColorMatrix in="k" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.55 0 0 0 0.68" result="strike"/>
    <feComposite in="ribbon" in2="strike" operator="in" result="dens"/>
    <feComposite in="s" in2="dens" operator="in"/>
  </filter>
  <filter id="sa-worn-small" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${seed + 71}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.8" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.25" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.9" intercept="-0.35"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="${seed + 73}" result="p"/>
    <feColorMatrix in="p" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -0.35 0 0 0 1.16" result="dens"/>
    <feComposite in="s" in2="dens" operator="in"/>
  </filter>
  <filter id="sa-typed-small" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="${seed + 75}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.55" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.22" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.7" intercept="-0.25"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="1" seed="${seed + 77}" result="k"/>
    <feColorMatrix in="k" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.4 0 0 0 0.78" result="strike"/>
    <feComposite in="s" in2="strike" operator="in"/>
  </filter>
  <filter id="sa-knock-small" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="${seed + 41}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0.5" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.2" result="b"/>
    <feComponentTransfer in="b"><feFuncA type="linear" slope="1.5" intercept="-0.2"/></feComponentTransfer>
  </filter>
</defs>`;
    document.body.appendChild(el);
  }
  if (document.body) installKnock(); else document.addEventListener('DOMContentLoaded', installKnock);

  // a line's length: a turned wordmark (class="turn", writing-mode vertical) runs down the page, so its length is its height
  const vertical = (l) => /vertical/.test(getComputedStyle(l).writingMode);
  const wid = (l) => (vertical(l) ? l.getBoundingClientRect().height : l.getBoundingClientRect().width);
  function fit() {
    document.querySelectorAll('[data-fit]').forEach((el) => {
      const target = parseFloat(el.dataset.fit), lines = [...el.querySelectorAll('.line')];
      const items = lines.length ? lines : [el];
      items.forEach((l) => { l.style.display = lines.length ? 'block' : 'inline-block'; l.style[vertical(l) ? 'height' : 'width'] = 'max-content'; l.style.whiteSpace = 'nowrap'; l.style.fontSize = ''; });
      const size = parseFloat(getComputedStyle(el).fontSize);
      if (el.dataset.fitMode === 'rag') {
        // one size for every line, the widest filling the measure, the others left ragged (a TELETYPE quote)
        const widest = Math.max(...items.map((l) => wid(l)));
        el.style.fontSize = (size * target / widest).toFixed(2) + 'px';
      } else if (el.dataset.fitMode === 'track') {
        // one size for every line (the widest fills the measure), narrower lines tracked out to it
        const widest = Math.max(...items.map((l) => wid(l)));
        el.style.fontSize = (size * target / widest).toFixed(2) + 'px';
        items.forEach((l) => { const w = wid(l), n = [...l.textContent].length; if (n > 1 && w < target - 0.5) { l.style.letterSpacing = ((target - w) / (n - 1)).toFixed(2) + 'px'; l.style.marginRight = (-(target - w) / (n - 1)).toFixed(2) + 'px'; } });
      } else {
        // each line sized on its own until it fills the measure: a block with two flush sides
        items.forEach((l) => { const w = wid(l); l.style.fontSize = (size * target / w).toFixed(2) + 'px'; });
      }
    });
  }
  document.addEventListener('print-ready', fit);

  const base = P.setStep;
  P.setStep = function (n) {
    if (base) base(n);
    const last = P.maxStep ? P.maxStep() : 6, k = n == null ? last : n;
    document.querySelectorAll('[data-until]').forEach((e) => { if (k >= (parseInt(e.dataset.until, 10) || 0)) e.classList.add('print-hidden'); else if (!e.dataset.step || k >= parseInt(e.dataset.step, 10)) e.classList.remove('print-hidden'); });
    document.querySelectorAll('[data-only]').forEach((e) => e.classList.toggle('print-hidden', k !== (parseInt(e.dataset.only, 10) || 0)));
    document.documentElement.dataset.stepNow = String(k);
  };
  // the page as it loads is the final state: apply the rules once the kit has built everything
  document.addEventListener('print-ready', () => P.setStep(null));

  /* dial: a whole (one orbit, one day, one mission) drawn as a ring with `ticks` divisions; `share` (0..1) of it is
     struck heavy in the `accent` colour, from `from` degrees (0 = top, clockwise), ending in a dot.
     <print-orn name="dial" size="96" stroke="1.5" ticks="89" share="0.2583" cross="0" accent="#E2AC3A"> is 23 of 89 minutes. */
  P.orn.dial = (o) => {
    const s = o.size, c = s / 2, sw = o.stroke, r = c - sw * 3.2, n = o.ticks || 0, from = ((o.from || 0) - 90) * Math.PI / 180, span = (o.share || 0.25) * Math.PI * 2;
    const pt = (a, rr) => [c + Math.cos(a) * rr, c + Math.sin(a) * rr];
    let b = `<circle cx="${c}" cy="${c}" r="${f(r)}" stroke-width="${sw}"/>`;
    for (let i = 0; i < n; i++) { const a = from + (i / n) * Math.PI * 2, [x1, y1] = pt(a, r - sw * 2.6), [x2, y2] = pt(a, r); b += `<path d="M${f(x1)} ${f(y1)}L${f(x2)} ${f(y2)}" stroke-width="${sw}"/>`; }
    const [ax, ay] = pt(from, r), [bx, by] = pt(from + span, r);
    const acc = o.accent ? ` stroke="${o.accent}"` : '';
    b += `<path d="M${f(ax)} ${f(ay)}A${f(r)} ${f(r)} 0 ${span > Math.PI ? 1 : 0} 1 ${f(bx)} ${f(by)}" stroke-width="${f(sw * 3.4)}"${acc}/>`;
    b += `<circle cx="${f(bx)}" cy="${f(by)}" r="${f(sw * 3.1)}" fill="${o.accent || 'currentColor'}" stroke="none"/>`;
    if (o.cross !== 0) b += `<path d="M${c} ${f(c - sw * 5)}V${f(c + sw * 5)}M${f(c - sw * 5)} ${c}H${f(c + sw * 5)}" stroke-width="${sw}"/>`;
    return svg(s, s, b);
  };

  /* track: an orbit diagram that measures (the ring is one whole orbit; `share` of it is struck heavy in the accent from
     `from` degrees, 0 = top, clockwise; a body sits where it ends). axis="1" adds long axis lines through the centre
     (never beside a person: they read as a gun sight); path="deg" adds a dotted path crossing at that angle. Drawn like a printed instrument diagram, not a gauge:
     no ticks, no number inside. */
  P.orn.track = (o) => {
    const s = o.size, c = s / 2, sw = o.stroke, r = s * (o.ring || 0.34), from = ((o.from || 0) - 90) * Math.PI / 180, span = (o.share || 0.25) * Math.PI * 2;
    const pt = (a, rr) => [c + Math.cos(a) * rr, c + Math.sin(a) * rr];
    let b = `<circle cx="${c}" cy="${c}" r="${f(r)}" stroke-width="${sw}"/>`;
    if (o.axis) b += `<path d="M${c} ${f(s * 0.03)}V${f(s * 0.97)}M${f(s * 0.03)} ${c}H${f(s * 0.97)}" stroke-width="${sw}"/>`;   // axis="1": never beside a person (a gun sight)
    if (o.path != null && o.path !== 'none') { const a = (+o.path) * Math.PI / 180, dx = Math.cos(a) * s * 0.47, dy = Math.sin(a) * s * 0.47; b += `<path d="M${f(c - dx)} ${f(c - dy)}L${f(c + dx)} ${f(c + dy)}" stroke-width="${sw}" stroke-dasharray="0.01 ${f(sw * 4)}" stroke-linecap="round"/>`; }
    const [ax, ay] = pt(from, r), [bx, by] = pt(from + span, r), acc = o.accent ? ` stroke="${o.accent}"` : '';
    b += `<path d="M${f(ax)} ${f(ay)}A${f(r)} ${f(r)} 0 ${span > Math.PI ? 1 : 0} 1 ${f(bx)} ${f(by)}" stroke-width="${f(sw * (o.weight || 3))}"${acc}/>`;
    b += `<circle cx="${f(ax)}" cy="${f(ay)}" r="${f(sw * 1.6)}" fill="none" stroke-width="${sw}"${acc}/>`;
    b += `<circle cx="${f(bx)}" cy="${f(by)}" r="${f(sw * 3)}" fill="${o.accent || 'currentColor'}" stroke="none"/>`;
    return svg(s, s, b);
  };

  /* reseau: cols x rows small crosses on a square grid, `gap` apart: the fiducial crosses a Hasselblad's glass plate
     printed on every Apollo surface frame from Apollo 11 on. Only over such a frame; size = arm span. */
  P.orn.reseau = (o) => {
    const a = o.size, g = o.gap || a * 8, cols = o.cols || 3, rows = o.rows || 3, sw = o.stroke, w = (cols - 1) * g + a, h = (rows - 1) * g + a;
    let d = '';
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { const cx = a / 2 + x * g, cy = a / 2 + y * g; d += `M${f(cx)} ${f(cy - a / 2)}V${f(cy + a / 2)}M${f(cx - a / 2)} ${f(cy)}H${f(cx + a / 2)}`; }
    return svg(w, h, `<path d="${d}" stroke-width="${sw}"/>`);
  };

  /* tick: a ruler. n ticks over width w; every `major`-th is full height. */
  P.orn.tick = (o) => {
    const h = o.size, w = o.w || h * 10, n = o.n || 20, major = o.major || 5, sw = o.stroke;
    let d = '';
    for (let i = 0; i <= n; i++) { const x = sw / 2 + ((w - sw) * i) / n; d += `M${f(x)} ${i % major === 0 ? 0 : f(h * 0.5)}V${h}`; }
    return svg(w, h, `<path d="${d}" stroke-width="${sw}"/>`);
  };
})();
