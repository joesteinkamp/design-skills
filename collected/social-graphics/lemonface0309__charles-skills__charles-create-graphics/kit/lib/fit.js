/* Fitted type: a giant word or number placed by its INK, not by its box. Load it after print.js:
     <script src="/kit/lib/fit.js"></script>

   At 400 px a letter's side bearing is 20 to 40 px, so type set by its box never sits on the margin. A fitted line is
   measured on a canvas (the same font, weight, width and tracking) and placed so its ink starts at x, is w wide, and
   its capitals' top is at y (data-y) or its ink is centred on a line (data-mid). Sizes are CSS px on the canvas.

     <span class="fit" data-x="54" data-w="972" data-y="206" data-track="-0.03">STRIDE</span>    one line, ink on both margins
     <span class="fit" id="n" data-x="54" data-w="470" data-mid="1195" data-cap="0">40</span>     a numeral centred on a line
     <span class="fit" data-x="538" data-w="0" data-size="60" data-baseof="n">kg</span>           a unit on its number's baseline
   data-size fixes the size instead of the width (data-align="right" or "center" then places the ink in x..x+w).
   data-cap is the letter whose height is measured ("0" for numerals, default "H").

     <div class="stack" id="h" data-x="45" data-y="225" data-w="990" data-gap="45" data-size="425">   lines, each as wide as w
       <span data-bracket="open">KEEL</span><span data-bracket="close" data-solve="width" data-steps="75,87.5">LAID</span>
     </div>
   A stack sets --<id>-end on the canvas: the last line's baseline. With data-size every line is that size and is tracked
   to fill w, so capitals match from line to line; data-solve="width" data-steps="lo,hi" on a later line keeps the first
   line's tracking and solves that line's font WIDTH instead (spacing alone leaves holes in a short word);
   data-pairs="26,-14,-12" adds px after each letter (summing to zero) for a pair like LA; data-bracket="open|close"
   draws a square bracket as tall as the capitals (data-bw, data-bt, data-bg on the stack: its width, stroke and gap).

   A canvas takes only the named widths (50, 62.5, 75, 87.5, 100, 112.5, 125, 150%), so a width between two is measured
   at both and interpolated. What was placed is written to <html data-fit> as JSON (size, cap height, baseline and
   where the ink ends on the right), for checking a margin by measurement. The render's "type overlaps" lines compare line boxes, which are taller than a
   fitted line's ink: check those by eye before moving anything. */
(() => {
  const STEP = { 50: 'ultra-condensed', 62.5: 'extra-condensed', 75: 'condensed', 87.5: 'semi-condensed', 100: 'normal', 112.5: 'semi-expanded', 125: 'expanded', 150: 'extra-expanded' };
  const cv = document.createElement('canvas').getContext('2d');
  const S0 = 400;
  const LIST = Object.keys(STEP).map(Number).sort((p, q) => p - q);
  function measure(el, text) {
    const cs = getComputedStyle(el), v = parseFloat(cs.fontStretch);
    cv.font = `${cs.fontStyle} ${cs.fontWeight} ${S0}px ${cs.fontFamily}`;
    cv.letterSpacing = `${(parseFloat(el.dataset.track || 0) * S0).toFixed(3)}px`;
    cv.fontKerning = cs.fontKerning === 'none' ? 'none' : 'normal';   // a line set with font-kerning: none is measured that way
    const at = (step) => { cv.fontStretch = STEP[step]; return cv.measureText(text); };
    if (STEP[v]) return at(v);
    // a width between two steps (a canvas takes only the named ones): measure both and interpolate, which is how a
    // variable font draws it
    const lo = Math.max(...LIST.filter((q) => q < v)), hi = Math.min(...LIST.filter((q) => q > v)), A = at(lo), B = at(hi), f = (v - lo) / (hi - lo), out = {};
    for (const k of ['actualBoundingBoxLeft', 'actualBoundingBoxRight', 'actualBoundingBoxAscent', 'actualBoundingBoxDescent', 'fontBoundingBoxAscent', 'fontBoundingBoxDescent']) out[k] = A[k] + (B[k] - A[k]) * f;
    return out;
  }
  // Place one line. Returns { size, cap, base, right }: the font size, the capitals' height, the baseline's y and the
  // x where its ink ends.
  function place(el, x, w, y, mid) {
    const text = cs(el).textTransform === 'uppercase' ? el.textContent.toUpperCase() : el.textContent;
    const m = measure(el, text), c = measure(el, el.dataset.cap || 'H');
    const ink = m.actualBoundingBoxLeft + m.actualBoundingBoxRight;
    const size = el.dataset.size ? parseFloat(el.dataset.size) : (S0 * w) / ink, k = size / S0;
    const cap = c.actualBoundingBoxAscent * k, under = c.actualBoundingBoxDescent * k;
    const A = m.fontBoundingBoxAscent * k, D = m.fontBoundingBoxDescent * k;
    const drop = (size - (A + D)) / 2 + A;                         // the baseline below the box's top at line-height 1
    const top = mid != null ? mid - (cap + under) / 2 : y;         // data-mid centres the sample's ink, overshoot included
    let left = x + m.actualBoundingBoxLeft * k;
    if (el.dataset.size && el.dataset.align === 'right') left = x + w - m.actualBoundingBoxRight * k;
    if (el.dataset.size && el.dataset.align === 'center') left = x + w / 2 - (m.actualBoundingBoxRight - m.actualBoundingBoxLeft) * k / 2;
    Object.assign(el.style, { position: 'absolute', whiteSpace: 'nowrap', lineHeight: '1', fontSize: `${size.toFixed(3)}px`, letterSpacing: `${el.dataset.track || 0}em`,
      left: `${left.toFixed(2)}px`, top: `${(top + cap - drop).toFixed(2)}px` });
    return { size, cap, base: top + cap, right: left + m.actualBoundingBoxRight * k };
  }
  const cs = (el) => getComputedStyle(el);
  const num = (el, k, d = null) => (el.dataset[k] != null ? parseFloat(el.dataset[k]) : d);
  async function fitAll() {
    // The kit's faces (data-fonts) arrive in /fonts/fonts.css, which print.js loads only after a style's extensions
    // have run: wait for it here, or the canvas measures a fallback face and every fitted line comes out the wrong size.
    if (window.Print && !document.querySelector('link[data-fit-fonts]')) await new Promise((res) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/fonts/fonts.css'; l.dataset.fitFonts = '1'; l.onload = res; l.onerror = res; document.head.appendChild(l); });
    const faces = new Set();
    document.querySelectorAll('.stack > *, .fit').forEach((el) => { const s = cs(el); faces.add(`${s.fontStyle} ${s.fontWeight} ${STEP[parseFloat(s.fontStretch)] || 'normal'} 40px ${s.fontFamily}`); });
    await Promise.all([...faces].map((f) => document.fonts.load(f, 'Hg09[]').catch(() => {})));
    const log = {};
    document.querySelectorAll('.stack').forEach((st) => {
      const x = num(st, 'x'), w = num(st, 'w'), gap = num(st, 'gap', 30); let y = num(st, 'y'), base = y; const rows = [];
      const bw = num(st, 'bw', 84), bt = num(st, 'bt', 46), bg = num(st, 'bg', 30);
      [...st.children].forEach((el) => {
        const open = el.dataset.bracket === 'open', close = el.dataset.bracket === 'close', take = open || close ? bw + bg : 0;
        if (st.dataset.size) {                      // one size for every line: each line's tracking is solved so its ink still fills w
          el.dataset.size = st.dataset.size; el.dataset.track = '0';
          const text = cs(el).textTransform === 'uppercase' ? el.textContent.toUpperCase() : el.textContent, S = parseFloat(st.dataset.size);
          const inkAt = () => { const m = measure(el, text); return ((m.actualBoundingBoxLeft + m.actualBoundingBoxRight) * S) / S0; };
          if (el.dataset.solve === 'width' && rows.length) {   // a narrower word: the first line's tracking, and its WIDTH solved between two steps.
            el.dataset.track = st.children[0].dataset.track;    // Spacing alone leaves holes (LAI D); a whole step wider and the letters collide
            const [lo, hi] = el.dataset.steps.split(',').map(Number);
            el.style.fontStretch = `${lo}%`; const a = inkAt(); el.style.fontStretch = `${hi}%`; const b = inkAt();
            el.style.fontStretch = `${(lo + ((w - take - a) / (b - a)) * (hi - lo)).toFixed(2)}%`;
          } else el.dataset.track = (((w - take) - inkAt()) / (text.length - 1) / S).toFixed(5);
        }
        const r = place(el, open ? x + take : x, w - take, y, null); base = r.base; y = r.base + gap; rows.push(r);
        if (el.dataset.pairs) {                     // optical pairs on top of the line's tracking: px added after each letter, summing to zero so the fit holds
          const adj = el.dataset.pairs.split(',').map(Number), tr = parseFloat(el.dataset.track || 0) * r.size;
          el.innerHTML = [...el.textContent].map((ch, i) => `<span style="letter-spacing:${(tr + (adj[i] || 0)).toFixed(2)}px">${ch}</span>`).join('');
        }
        if (take) {                                 // a bracket as tall as the capitals, never the font's (it runs into the next line)
          const b = document.createElement('i'); b.className = el.className;
          Object.assign(b.style, { position: 'absolute', left: `${open ? x : x + w - bw}px`, top: `${(r.base - r.cap).toFixed(2)}px`, width: `${bw}px`, height: `${r.cap.toFixed(2)}px`,
            border: `${bt}px solid currentColor`, [open ? 'borderRight' : 'borderLeft']: 'none' });
          st.appendChild(b);
        }
      });
      st.closest('print-canvas').style.setProperty(`--${st.id}-end`, `${base.toFixed(2)}px`);
      log[st.id] = rows.map((r, i) => ({ size: +r.size.toFixed(1), cap: +r.cap.toFixed(1), base: +r.base.toFixed(1), right: +r.right.toFixed(1), track: st.children[i].dataset.track }));
    });
    document.querySelectorAll('.fit').forEach((el, i) => {
      let y = num(el, 'y');
      if (el.dataset.baseof) {                      // sit on another fitted line's baseline (a unit beside its number)
        const c = measure(el, el.dataset.cap || 'H'); y = log[el.dataset.baseof].base - (c.actualBoundingBoxAscent * parseFloat(el.dataset.size)) / S0;
      }
      const r = place(el, num(el, 'x'), num(el, 'w'), y, num(el, 'mid'));
      log[el.id || `fit${i}`] = { size: +r.size.toFixed(1), cap: +r.cap.toFixed(1), base: +r.base.toFixed(1), right: +r.right.toFixed(1) };
    });
    document.documentElement.dataset.fit = JSON.stringify(log);
  }
  if (window.Print) Print.extend(fitAll); else document.addEventListener('DOMContentLoaded', fitAll);

})();
