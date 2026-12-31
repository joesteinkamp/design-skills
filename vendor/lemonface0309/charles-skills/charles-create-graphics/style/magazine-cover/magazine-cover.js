/* Magazine cover's own marks, added to the kit without touching it. Load it after print.js:
     <script src="magazine-cover.js"></script>
     <print-orn name="spark" w="0.066"></print-orn>              the set's four-point sparkle: needle rays (r2, r3, r10, r13)
     <print-orn name="spark" w="0.06" tall="1.4"></print-orn>    a taller one (r10's are 1.3 to 1.6 times as tall as wide)
     <print-orn name="star5" w="0.066"></print-orn>              a solid five-point star in the current colour (r8)
     <print-orn name="star5" w="0.2" line="0.007"></print-orn>   an outlined one (r1, r6)
   w is the mark's width as a share of the sheet's width (or size= in CSS px); line is the outline's width, a share
   of the sheet's width when under 1, else CSS px (the kit gives every shape a stroke of 1.25, so it isn't used).
   spark: needle rays with straight tapered tips round a tiny body (body 0.06, taper 0.1), fitted on the set's reel
   copies: rendered 0.066 W wide and passed through the same softening, it fills 18.5% of its box with each ray 10%
   of the width at half its length, near r2's and r13's (17.2 to 17.7%, 8.1 to 8.6%). Never the kit's `star` for
   this look: the pinch 0.2 round 3 used fills 35% with rays 26% wide under the same test, which a critic read as
   "fat with short points, almost diamonds".
   Colour comes from `color` (class "hue" or "wh"); see-through is `style="opacity:0.55"` (r8's big star). */
(function () {
  const O = (window.Print.orn = window.Print.orn || {});
  O.spark = (o) => {
    const cv = document.querySelector('print-canvas'), cw = cv ? +(cv.getAttribute('w') || 1080) : 1080;
    const w = o.w ? +o.w * cw : +(o.size || 64), h = w * +(o.tall || 1.1);
    const b = +(o.body ?? 0.06), t = +(o.taper ?? 0.1);
    const cx = w / 2, cy = h / 2, kx = b * cx, ky = b * cy, ex = t * cx, ey = t * cy, n = (v) => v.toFixed(2);
    const d = `M${n(cx)} 0C${n(cx + ex)} ${n(cy - ky)} ${n(cx + kx)} ${n(cy - ey)} ${n(w)} ${n(cy)}` +
      `C${n(cx + kx)} ${n(cy + ey)} ${n(cx + ex)} ${n(cy + ky)} ${n(cx)} ${n(h)}` +
      `C${n(cx - ex)} ${n(cy + ky)} ${n(cx - kx)} ${n(cy + ey)} 0 ${n(cy)}` +
      `C${n(cx - kx)} ${n(cy - ey)} ${n(cx - ex)} ${n(cy - ky)} ${n(cx)} 0Z`;
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${n(w)}" height="${n(h)}" viewBox="0 0 ${n(w)} ${n(h)}" style="display:block;overflow:visible"><path d="${d}" fill="currentColor" stroke="none"/></svg>`;
  };
  O.star5 = (o) => {
    const cv = document.querySelector('print-canvas'), cw = cv ? +(cv.getAttribute('w') || 1080) : 1080;
    const line = +(o.line || 0), sw = line > 0 && line < 1 ? line * cw : line;
    const size = o.w ? +o.w * cw : +(o.size || 100);
    const R = 100, r = R * 0.382, pts = [];
    for (let i = 0; i < 10; i++) {
      const a = -Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r : R;
      pts.push([rr * Math.cos(a), rr * Math.sin(a)]);
    }
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const k = size / (x1 - x0), w = (x1 - x0) * k, h = (y1 - y0) * k, pad = sw;
    const d = pts.map((p, i) => `${i ? 'L' : 'M'}${((p[0] - x0) * k + pad).toFixed(2)} ${((p[1] - y0) * k + pad).toFixed(2)}`).join('') + 'Z';
    const W = w + 2 * pad, H = h + 2 * pad;
    const body = sw > 0
      ? `<path d="${d}" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linejoin="miter" stroke-miterlimit="10"/>`
      : `<path d="${d}" fill="currentColor" stroke="none"/>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W.toFixed(1)}" height="${H.toFixed(1)}" viewBox="0 0 ${W.toFixed(1)} ${H.toFixed(1)}" style="display:block;overflow:visible">${body}</svg>`;
  };
})();
