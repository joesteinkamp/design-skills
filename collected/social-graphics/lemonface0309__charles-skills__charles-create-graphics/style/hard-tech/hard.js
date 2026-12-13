/* Hard tech: the leader, from a lit joint to its two-line label. Load after print.js (and after /kit/lib/fit.js).

     <ht-leader of="xr" at="0.356,0.509" r="30" side="left" to="524">
       <b>Knee actuator</b><br>310 <span class="u">N&middot;m</span> peak
     </ht-leader>

   of      the id of the picture (<img class="xr" id="xr">). `at` is then the joint's centre as fractions of that
           picture, exactly as `xray.py glows` prints it, so the ring lands on the glow wherever the picture is placed.
           Without `of`, `at` is in sheet px.
   r       the ring's radius in sheet px: the glow's own radius, 13 to 30
   side    which side of the joint the label stands on: left or right
   y       the sheet y of the label's first line (its middle). Default: the joint's own y, a straight leader.
           Give it to step two labels apart; the line then runs level from the label and turns once toward the ring.
   elbow   the sheet x where it turns (default: far enough out for a turn of about 45 degrees)
   to      the sheet x where the line ends. The label starts 12 px beyond the 8 px square there.
           Without `to`, the label hangs on the sheet's margin (--m) and the line ends 12 px short of its first line.
   class="quiet"   a joint the sheet names but does not light: grey ring, grey square

   The first line of the label is the part's name in <b>; the second its one figure. What is drawn, in order: a
   4.5 px casing in the sheet's black under everything (a white hairline vanishes over a pale shell), the ring, the
   line from the ring's edge, and an 8 px square where the line ends. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const num = (el, k, d = null) => (el.hasAttribute(k) ? parseFloat(el.getAttribute(k)) : d);
  async function draw() {
    // The kit's faces arrive in /fonts/fonts.css, which print.js loads only after a style's parts have run: a label
    // measured before it is measured in a fallback face. (/kit/lib/fit.js adds the same sheet; one of the two is enough.)
    if (window.Print && !document.querySelector('link[href="/fonts/fonts.css"]')) await new Promise((res) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/fonts/fonts.css'; l.onload = res; l.onerror = res; document.head.appendChild(l); });
    await Promise.all([document.fonts.load('500 18px "JetBrains Mono"', 'Hg09'), document.fonts.load('600 18px "JetBrains Mono"', 'Hg09')]).catch(() => {});
    for (const el of document.querySelectorAll('ht-leader')) {
      if (el._done) continue; el._done = true;
      const sheet = el.closest('print-canvas'), W = parseFloat(sheet.getAttribute('w')), H = parseFloat(sheet.getAttribute('h'));
      const m = parseFloat(getComputedStyle(sheet).getPropertyValue('--m')) || 54;
      let [cx, cy] = el.getAttribute('at').split(',').map(Number);
      const pic = el.getAttribute('of') && document.getElementById(el.getAttribute('of'));
      if (pic) {                                                  // fractions of the picture -> sheet px, wherever and however large it is placed
        await pic.decode().catch(() => {});
        const sr = sheet.getBoundingClientRect(), pr = pic.getBoundingClientRect();   // both in CSS px: the sheet is not yet sized here, but its corner is where it will stay
        cx = pr.left - sr.left + cx * pr.width; cy = pr.top - sr.top + cy * pr.height;
      }
      const r = num(el, 'r', 13), left = el.getAttribute('side') !== 'right', s = left ? -1 : 1, y = num(el, 'y', cy);
      const label = document.createElement('span'); label.className = 'mi'; label.innerHTML = el.innerHTML; el.innerHTML = ''; el.appendChild(label);
      const first = label.querySelector('b') || label, lh = parseFloat(getComputedStyle(label).lineHeight);
      label.style.top = `${(y - lh / 2).toFixed(1)}px`;
      let end = num(el, 'to');                                    // where the line ends and the square begins
      if (end != null) {
        if (left) { label.style.right = `${(W - (end - 20)).toFixed(1)}px`; label.style.textAlign = 'right'; } else label.style.left = `${(end + 20).toFixed(1)}px`;
      } else {
        if (left) { label.style.left = `${m}px`; end = m + first.offsetWidth + 20; } else { label.style.right = `${m}px`; label.style.textAlign = 'right'; end = W - m - first.offsetWidth - 20; }
      }
      const pts = [];
      if (Math.abs(y - cy) > 0.5) pts.push([num(el, 'elbow', cx + s * (Math.abs(y - cy) + r)), y]);
      pts.push([end, y]);
      const d0 = Math.hypot(pts[0][0] - cx, pts[0][1] - cy) || 1, sx = cx + (r * (pts[0][0] - cx)) / d0, sy = cy + (r * (pts[0][1] - cy)) / d0;
      const path = `M${sx.toFixed(1)} ${sy.toFixed(1)}` + pts.map(([px, py]) => `L${px.toFixed(1)} ${py.toFixed(1)}`).join('');
      const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.innerHTML = `<circle class="case" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}"/><path class="case" d="${path}"/>` +
        `<circle class="ring" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}"/><path class="ln" d="${path}"/>` +
        `<rect class="sq" x="${(left ? end - 8 : end).toFixed(1)}" y="${(y - 4).toFixed(1)}" width="8" height="8"/>`;
      el.insertBefore(svg, label);
      el.dataset.ring = `${cx.toFixed(1)},${cy.toFixed(1)}`;       // where the ring landed, for checking against the render
    }
  }
  if (window.Print) Print.extend(draw); else document.addEventListener('DOMContentLoaded', draw);
})();
