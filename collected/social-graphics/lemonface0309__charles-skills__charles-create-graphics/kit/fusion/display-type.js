/* <shaded-type>: display letters with a drawn shade, the way 19th-century wood type specimens shade them. Every word
   stays live type (SVG <text> in the face you name), so it can be corrected and it prints sharp at any size.

   Load it after print.js:  <script src="/kit/fusion/display-type.js"></script>

   <shaded-type face="Abril Fatface" depth="34" gap="0" pitch="6" line="2.3" ink="var(--ink)" shade-ink="var(--hot)">
     <span data-x="58" data-y="454" data-size="432" data-len="932">TREE</span>
   </shaded-type>

   Children: <span data-x data-y data-size [data-track] [data-len]>WORD</span>: x = the left edge, y = the baseline, in
   canvas px; data-len justifies the word to that width by its letter spacing.
   Attributes:
     face         the font family (fetch it with fusion/fonts.mjs and declare it in the page)
     w, h         the canvas size (1080 x 1440)
     depth        px the shade falls, down and to the right (0 = none)
     gap          an unprinted line between the face and its shade
     pitch, line  the shade's rays: their pitch and thickness; `solid` prints the shade as a flat ink instead.
                  Rays under 5 px apart turn to a tint at phone size: use them at 6 px or more, or print solid
     ray-angle    the rays' angle (45)
     inline, inline-off   an unprinted line inside the face's edge, and how far in it sits
     ink, thin-ink, shade-ink   the face's ink, the thin first pass under it (so nothing shows through), the shade's
     part         "shade" or "face" draws only that part. Two elements with the same words, one of each part, let a
                  picture lie BETWEEN the shade on the paper and the faces above it (fusion.md, "A weave") */
customElements.define('shaded-type', class extends HTMLElement {
  connectedCallback() { if (document.readyState === 'loading') addEventListener('DOMContentLoaded', () => this.build()); else this.build(); }
  build() {
    if (this.built) return; this.built = true;
    const a = (n, d) => parseFloat(this.getAttribute(n) ?? d);
    const W = a('w', 1080), H = a('h', 1440), depth = a('depth', 30), gap = a('gap', 5), pitch = a('pitch', 6.5), line = a('line', 2.6);
    const face = this.getAttribute('face') || 'Abril Fatface', ink = this.getAttribute('ink') || 'var(--ink)', shadeInk = this.getAttribute('shade-ink') || ink;
    const inl = a('inline', 0), inlOff = a('inline-off', 3); const part = this.getAttribute('part') || 'both'; const solid = this.hasAttribute('solid'), id = this.id || 'st' + Math.random().toString(36).slice(2, 7);
    const words = [...this.querySelectorAll('span')].map((s) =>
      `<text x="${s.dataset.x}" y="${s.dataset.y}" font-size="${s.dataset.size}" letter-spacing="${s.dataset.track || 0}" ${s.dataset.len ? `textLength="${s.dataset.len}" lengthAdjust="spacing"` : ''}>${s.textContent}</text>`).join('');
    let copies = ''; for (let k = 1; k < depth; k += 1) copies += `<use href="#${id}-w" x="${k}" y="${k}"/>`;
    if (depth > 0) copies += `<use href="#${id}-w" x="${depth}" y="${depth}"/>`;      // a fractional depth, for the moment's frames
    this.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="position:absolute;left:0;top:0;overflow:visible">
      <defs>
        <g id="${id}-w" font-family="'${face}'" style="font-kerning:normal">${words}</g>
        <pattern id="${id}-ray" patternUnits="userSpaceOnUse" width="${pitch}" height="${pitch}" patternTransform="rotate(${a('ray-angle', 45)})"><rect width="${pitch}" height="${line}" fill="#fff"/></pattern>
        <mask id="${id}-ex" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><g fill="#fff">${copies}</g><use href="#${id}-w" fill="#000" stroke="#000" stroke-width="${gap * 2}" stroke-linejoin="miter"/></mask>
        <filter id="${id}-wood" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
          <feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="11" result="n"/>
          <feDisplacementMap in="SourceGraphic" in2="n" scale="1.3" xChannelSelector="R" yChannelSelector="G" result="d"/>
          <feGaussianBlur in="d" stdDeviation="0.3" result="b"/>
          <feComponentTransfer in="b" result="s"><feFuncA type="linear" slope="1.6" intercept="-0.25"/></feComponentTransfer>
          <feTurbulence type="fractalNoise" baseFrequency="0.012 0.05" numOctaves="3" seed="17" result="m1"/>
          <feColorMatrix in="m1" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.68" result="a1"/>
          <feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="1" seed="23" result="sn"/>
          <feColorMatrix in="sn" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -16 0 0 0 12.2" result="salt"/>
          <feComposite in="a1" in2="salt" operator="in" result="density"/>
          <feComposite in="s" in2="density" operator="in"/>
        </filter>
        <mask id="${id}-fm" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><use href="#${id}-w" fill="#fff"/><g mask="url(#${id}-in)"><use href="#${id}-w" fill="none" stroke="#000" stroke-width="${(inlOff + inl) * 2}" stroke-linejoin="miter"/><use href="#${id}-w" fill="none" stroke="#fff" stroke-width="${inlOff * 2}" stroke-linejoin="miter"/></g></mask>
        <mask id="${id}-in" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><use href="#${id}-w" fill="#fff"/></mask>
        <mask id="${id}-hatch" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="${solid ? '#fff' : `url(#${id}-ray)`}"/></mask>
      </defs>
      ${part === 'face' ? '' : `<g class="shade" style="filter:url(#print-ink);mix-blend-mode:multiply" mask="url(#${id}-hatch)"><rect width="${W}" height="${H}" fill="${shadeInk}" mask="url(#${id}-ex)"/></g>`}
      ${part === 'shade' ? '' : `      <g class="face"><use href="#${id}-w" fill="${this.getAttribute('thin-ink') || ink}"/><use href="#${id}-w" fill="${ink}" style="filter:url(#${id}-wood)"/>${inl ? `<g mask="url(#${id}-in)"><use href="#${id}-w" fill="none" stroke="var(--paper)" stroke-width="${(inlOff + inl) * 2}" stroke-linejoin="miter"/><use href="#${id}-w" fill="none" stroke="${ink}" stroke-width="${inlOff * 2}" stroke-linejoin="miter"/></g>` : ''}</g>`}
    </svg>`;
  }
});
