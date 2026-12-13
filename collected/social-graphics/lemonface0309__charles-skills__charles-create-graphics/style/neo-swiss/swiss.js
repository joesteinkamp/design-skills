/* charles-print-neo-swiss: this style's own parts. Load after /kit/lib/print.js:  <script src="swiss.js"></script> */
(function () {
  const P = window.Print;

  // .ink-solid (swiss.css): poster-size type printed nearly solid. #swiss-sharpen: img.cut, a soft old print made crisp.
  P.extend(() => {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
    svg.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    svg.innerHTML = `<defs>
  <filter id="swiss-ink-solid" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="11" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="1.1" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.3" result="b"/>
    <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.6" intercept="-0.25"/></feComponentTransfer>
    <feTurbulence type="fractalNoise" baseFrequency="0.011" numOctaves="3" seed="13" result="m1"/>
    <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.26 0 0 0 0.82" result="a1"/>
    <feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="17" result="sn"/>
    <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -16 0 0 0 12.3" result="salt"/>
    <feComposite in="a1" in2="salt" operator="in" result="density"/>
    <feComposite in="s" in2="density" operator="in"/>
  </filter>
  <filter id="swiss-sharpen" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feConvolveMatrix order="3" kernelMatrix="0 -0.6 0 -0.6 3.4 -0.6 0 -0.6 0" preserveAlpha="true"/>
  </filter>
</defs>`;
    document.body.appendChild(svg);
  });

  /* data-fit="832": one line of display type whose INK is exactly that many px wide, starting at the element's left
     edge (a word wall to wall, a headline that ends on the margin). The font size is scaled to fit, so choose how
     wide the letters are with font-stretch and let this set the size: a wider cut comes out shorter. The stretch is
     snapped to the nearest of 62.5, 75, 87.5, 100, 112.5 and 125%, the widths a canvas can measure. */
  P.extend(async () => {
    const fit = [...document.querySelectorAll('[data-fit]')];
    if (!fit.length) return;
    await new Promise((res) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/fonts/fonts.css'; l.onload = res; l.onerror = res; document.head.appendChild(l); });
    const KW = [[62.5, 'extra-condensed'], [75, 'condensed'], [87.5, 'semi-condensed'], [100, 'normal'], [112.5, 'semi-expanded'], [125, 'expanded']];
    const ctx = document.createElement('canvas').getContext('2d');
    for (const el of fit) {
      const pct = parseFloat(getComputedStyle(el).fontStretch) || 100;
      const kw = KW.reduce((best, k) => (Math.abs(k[0] - pct) < Math.abs(best[0] - pct) ? k : best), KW[3]);
      el.style.fontStretch = kw[0] + '%'; el.style.whiteSpace = 'pre'; el.style.width = 'max-content'; el._kw = kw[1];
      el.getBoundingClientRect();
    }
    await document.fonts.ready;
    for (const el of fit) {
      const cs = getComputedStyle(el), size = parseFloat(cs.fontSize), want = parseFloat(el.dataset.fit);
      let text = el.dataset.text ?? el.textContent;
      if (cs.textTransform === 'uppercase') text = text.toUpperCase();
      await document.fonts.load(`${cs.fontStyle} ${cs.fontWeight} 200px ${cs.fontFamily}`, text).catch(() => {});
      ctx.font = `${cs.fontStyle} ${cs.fontWeight} 200px ${cs.fontFamily}`;
      ctx.fontStretch = el._kw;
      ctx.letterSpacing = ((parseFloat(cs.letterSpacing) || 0) * 200) / size + 'px';
      const m = ctx.measureText(text), ink = m.actualBoundingBoxLeft + m.actualBoundingBoxRight;
      if (!ink || !want) continue;
      const px = (200 * want) / ink;
      el.style.fontSize = px + 'px';
      el.style.marginLeft = (m.actualBoundingBoxLeft * px) / 200 + 'px';
    }
  });
})();
