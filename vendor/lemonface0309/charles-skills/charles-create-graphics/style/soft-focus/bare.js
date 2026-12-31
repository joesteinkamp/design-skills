/* Soft focus, the bare way: the one mark. <bare-mark> draws ONE white silhouette, the subject's own, from a path you
   draw in its own box:
     <bare-mark d="M10 40 C 20 10 ..." box="0 0 100 60" w="240"></bare-mark>                         solid
     <bare-mark d="..." box="0 0 100 60" w="240" bars="19" angle="-8" trail="0.12"></bare-mark>      cut into bars
   d       the silhouette: one SVG path (several shapes are several subpaths of it)
   box     its viewBox, "x y w h"
   w       its width on the sheet in px: layout A 20 to 26% of the width (216 to 280 px on 1080), layout D 24 to 40%
   rule    nonzero (default) or evenodd, for a path with holes
   stroke  draw the path as one line of this width (in box units) with round ends and joins, instead of filling
           it: a mark drawn like a marker's single stroke (about 8 to 14% of the box's width), or the dark ground's
           line drawing, finer (5 to 6% of the box's width: the original's lines are 24 px on a 427 px mark)
   bars    cut it into this many bars (14 to 22) with round ends where the silhouette ends, so the mark moves the way the
           photograph moved. Only on a swept photograph, and only on one sheet of a set
   fill    each bar's height as a share of the bar pitch: 0.55 to 0.65 (default 0.6)
   angle   the bars' angle, degrees from horizontal, positive rising to the right: the sweep's own angle (default 0)
   trail   the chance (0.1 to 0.2) that each bar leaves a faint extension behind them, 12 to 23% white, as if the mark had
           moved during the exposure too; dir="1" trails to the right, the default -1 to the left
   seed    which bars trail
   back    the dark ground only: the thing's far side, seen through it, as a second path in the same box, drawn behind
           the mark in the same way (stroked when `stroke` is set) in the ground's warm light, never a second white
   back-color    its colour: the ground's warm light (default #E07020)
   back-opacity  its strength over the ground (default 0.65: the original's far side measures #E07020 at 0.65)
   It draws in the current colour (var(--white) from bare.css), flat: never an outline, a shadow or a glow. */
(() => {
  class BareMark extends HTMLElement {
    connectedCallback() {
      if (this._built) return;
      this._built = true;
      const d = this.getAttribute('d') || '';
      const [bx, by, bw, bh] = (this.getAttribute('box') || '0 0 100 100').trim().split(/[\s,]+/).map(Number);
      const w = +(this.getAttribute('w') || 240);
      const h = (w * bh) / bw;
      const rule = this.getAttribute('rule') || 'nonzero';
      const bars = +(this.getAttribute('bars') || 0);
      const sw = +(this.getAttribute('stroke') || 0);
      this.style.cssText += `;display:block;width:${w}px;height:${h}px;line-height:0`;
      const body = bars > 0 ? this.cut(d, bx, by, bw, bh, bars, rule, sw)
                 : sw > 0 ? `<path d="${d}" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`
                 : `<path d="${d}" fill="currentColor" fill-rule="${rule}"/>`;
      const back = this.getAttribute('back');                          // the far side, behind the mark
      const bc = this.getAttribute('back-color') || '#E07020';
      const bo = +(this.getAttribute('back-opacity') || 0.65);
      const under = !back ? ''
                  : sw > 0 ? `<path d="${back}" fill="none" stroke="${bc}" stroke-opacity="${bo}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`
                  : `<path d="${back}" fill="${bc}" fill-opacity="${bo}" fill-rule="${rule}"/>`;
      this.innerHTML = `<svg viewBox="${bx} ${by} ${bw} ${bh}" width="${w}" height="${h}" overflow="visible">${under}${body}</svg>`;
    }

    cut(d, bx, by, bw, bh, bars, rule, sw) {
      const fill = +(this.getAttribute('fill') || 0.6);
      const deg = +(this.getAttribute('angle') || 0);
      const trail = +(this.getAttribute('trail') || 0);
      const dir = +(this.getAttribute('dir') || -1) < 0 ? -1 : 1;
      let seed = (+(this.getAttribute('seed') || 3) * 7919) % 2147483647 || 1;
      const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
      const path = new Path2D(d);
      const ctx = document.createElement('canvas').getContext('2d');
      const a = (deg * Math.PI) / 180;
      const ux = Math.cos(a), uy = -Math.sin(a), vx = -uy, vy = ux;   // u along the bars, v across (screen y runs down)
      const cx = bx + bw / 2, cy = by + bh / 2, R = Math.hypot(bw, bh) / 2 + sw;
      if (sw > 0) { ctx.lineWidth = sw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; }
      const inside = sw > 0 ? (u, v) => ctx.isPointInStroke(path, cx + u * ux + v * vx, cy + u * uy + v * vy)
                            : (u, v) => ctx.isPointInPath(path, cx + u * ux + v * vx, cy + u * uy + v * vy, rule);
      let vmin = Infinity, vmax = -Infinity;                            // the silhouette's extent across the bars
      for (let v = -R; v <= R; v += R / 220) for (let u = -R; u <= R; u += R / 220) {
        if (inside(u, v)) { if (v < vmin) vmin = v; if (v > vmax) vmax = v; }
      }
      if (!isFinite(vmin)) return '';
      const pitch = (vmax - vmin) / bars, hb = pitch * fill, du = R / 700;
      let out = '';
      for (let i = 0; i < bars; i++) {
        const v = vmin + (i + 0.5) * pitch;
        let start = null;
        for (let u = -R; u <= R + du; u += du) {                         // runs along the bar's centre line
          const inn = u <= R && inside(u, v);
          if (inn && start === null) start = u;
          if (!inn && start !== null) {
            const len = Math.max(u - start, hb);
            out += `<rect x="${start.toFixed(2)}" y="${(v - hb / 2).toFixed(2)}" width="${len.toFixed(2)}" height="${hb.toFixed(2)}" rx="${(hb / 2).toFixed(2)}"/>`;
            if (trail > 0 && rnd() < trail) {                            // a faint extension off the trailing end
              const tl = len * (0.25 + 0.6 * rnd()) + bw * 0.04;
              const tx = dir < 0 ? start - tl + hb : start + len - hb;
              out += `<rect x="${tx.toFixed(2)}" y="${(v - hb / 2).toFixed(2)}" width="${tl.toFixed(2)}" height="${hb.toFixed(2)}" rx="${(hb / 2).toFixed(2)}" opacity="${(0.12 + 0.11 * rnd()).toFixed(2)}"/>`;
            }
            start = null;
          }
        }
      }
      return `<g fill="currentColor" transform="translate(${cx} ${cy}) rotate(${-deg})">${out}</g>`;
    }
  }
  customElements.define('bare-mark', BareMark);
})();
