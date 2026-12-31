/* Soft focus: the small marks. <sf-mark name="bloom" size="36"></sf-mark> draws in the current colour.
   Every mark is built from circles and capsules, so it sits with the dot screen:
     bloom    five round petals round a hole        (a grower, a garden, spring)
     spark    an asterisk of four capsules          (a lens, a light, a gallery)
     dawn     a half sun on its horizon             (a morning, a forecast)
     seed     four dots and a core                  (a seed head, a studio, a collective)
     bars     five bars of sound                    (a record, a broadcast)
     scallop  a scalloped medallion, lobes="10"     (a seal, an edition)
   One mark a sheet, beside the name it belongs to. */
(() => {
  const ring = (n, r, R, rot = 0) => Array.from({ length: n }, (_, i) => { const a = rot + (i * 2 * Math.PI) / n; return `<circle cx="${(50 + R * Math.cos(a)).toFixed(2)}" cy="${(50 + R * Math.sin(a)).toFixed(2)}" r="${r}"/>`; }).join('');
  const caps = (n, w, len) => Array.from({ length: n }, (_, i) => `<rect x="${50 - w / 2}" y="${50 - len}" width="${w}" height="${len * 2}" rx="${w / 2}" transform="rotate(${(i * 180) / n} 50 50)"/>`).join('');
  const marks = {
    bloom: () => `<g fill="currentColor"><mask id="bm"><rect width="100" height="100" fill="#fff"/><circle cx="50" cy="50" r="9" fill="#000"/></mask><g mask="url(#bm)">${ring(5, 19, 25, -Math.PI / 2)}<circle cx="50" cy="50" r="20"/></g></g>`,
    spark: () => `<g fill="currentColor">${caps(4, 13, 44)}</g>`,
    dawn: () => `<g fill="currentColor"><path d="M26 66a24 24 0 0 1 48 0z"/><rect x="6" y="74" width="88" height="8" rx="4"/>${[-72, -36, 0, 36, 72].map((a) => `<rect x="46.5" y="17" width="7" height="15" rx="3.5" transform="rotate(${a} 50 66)"/>`).join('')}</g>`,
    seed: () => `<g fill="currentColor">${ring(4, 15, 27, Math.PI / 4)}<circle cx="50" cy="50" r="10"/></g>`,
    bars: () => `<g fill="currentColor">${[[10, 26], [28, 44], [46, 30], [64, 40], [82, 20]].map(([x, h]) => `<rect x="${x}" y="${50 - h}" width="9" height="${h * 2}" rx="4.5"/>`).join('')}</g>`,
  };
  marks.scallop = (el) => { const n = +(el.getAttribute('lobes') || 10), R = 40, r = (Math.PI * R) / n * 1.04; return `<g fill="currentColor"><circle cx="50" cy="50" r="${R}"/>${ring(n, r.toFixed(2), R)}</g>`; };
  class Mark extends HTMLElement {
    connectedCallback() { const s = this.getAttribute('size') || 36, f = marks[this.getAttribute('name')]; this.style.cssText += `;display:inline-block;width:${s}px;height:${s}px;flex:none;line-height:0`; this.innerHTML = `<svg viewBox="0 0 100 100" width="${s}" height="${s}" overflow="visible">${f ? f(this) : ''}</svg>`; }
  }
  customElements.define('sf-mark', Mark);
})();
