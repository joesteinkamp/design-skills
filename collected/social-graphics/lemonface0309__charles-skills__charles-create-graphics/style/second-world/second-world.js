/* Second world: the caption's hand. Load it after the kit's print.js, beside second-world.css.

   Each .hand is set letter by letter from its seed (data-seed, or its own words): every letter sits a little off its
   line, turns a little and is a little larger or smaller, so no two of the same letter match (a font's repeats give
   it away at 3x). The face is sized so its x-height (a round letter's height) is --x of the sheet's short side, its
   capitals stand about 2 x-heights, its lines --pitch apart and its stroke the felt tip's weight. The full stop goes
   a space after the last letter, as the set's hand puts it. data-stroke draws the felt-tip stroke the set puts under
   3 of its 5 captions:
     data-stroke="line"  under the last line, as long as it but held to the set's 0.08 to 0.11 of the short side
     data-stroke="all"   under the whole caption, 0.9 of its longest line, at most 0.23 of the short side (the set's)
     data-rise="5"       how many degrees it climbs beyond the caption's own tilt (the set: 3 to 7)
     data-weight="0.19"  its width at the start, in x-heights; it thins to under half by its end (the set: 0.15 to
                         0.24, 0.15 to 0.24% of the short side) */
(() => {
  const FACE = '"The Girl Next Door"';
  const rng = (seed) => {
    let a = seed >>> 0;
    return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  };
  const hash = (s) => { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };

  function letters(el, x, j) {
    const walk = (node) => {
      for (const ch of [...node.childNodes]) {
        if (ch.nodeType === 3) {
          const frag = document.createDocumentFragment();
          for (const c of ch.textContent.replace(/\s+/g, ' ')) {
            if (c === ' ') { frag.appendChild(document.createTextNode(' ')); continue; }
            const s = document.createElement('span');
            s.className = 'l';
            s.textContent = c;
            // capitals stand about 2 x-heights, as the set's do (this face's stand 1.45): grown from the baseline
            const cap = /[A-Z]/.test(c) ? 1.36 : 1;
            if (cap > 1) { s.classList.add('cap'); s.style.marginRight = (x * 0.12).toFixed(2) + 'px'; }
            s.style.transform = `translateY(${j(x * 0.05).toFixed(2)}px) rotate(${j(2.6).toFixed(2)}deg) scale(${((1 + j(0.04)) * cap).toFixed(3)})`;
            if (cap === 1) s.style.marginRight = j(x * 0.035).toFixed(2) + 'px';
            frag.appendChild(s);
          }
          ch.replaceWith(frag);
        } else if (ch.nodeType === 1 && ch.tagName !== 'BR' && !ch.classList.contains('in')) walk(ch);
      }
    };
    walk(el);
    const all = [...el.querySelectorAll('.l')];
    const last = all[all.length - 1];
    if (last && last.textContent === '.') last.classList.add('stop');
    return all;
  }

  function stroke(el, spans, x, j, short) {
    const mode = el.dataset.stroke;
    if (!mode || !spans.length) return;
    const lastTop = Math.max(...spans.map((s) => s.offsetTop));
    const lastLine = spans.filter((s) => s.offsetTop > lastTop - 3);
    const under = mode === 'all' ? spans : lastLine;
    const left = Math.min(...under.map((s) => s.offsetLeft));
    const right = Math.max(...under.map((s) => s.offsetLeft + s.offsetWidth));
    const base = lastTop + lastLine[0].offsetHeight * 0.74;
    const len = mode === 'all' ? Math.min((right - left) * 0.9, 0.23 * short)
                               : Math.min(Math.max((right - left) * 1.04, 0.08 * short), 0.11 * short);
    const rise = (parseFloat(el.dataset.rise || '5') * Math.PI) / 180;
    const x0 = left - x * 0.3, y0 = base + x * 2.4;
    const x1 = x0 + len * Math.cos(rise), y1 = y0 - len * Math.sin(rise);
    const arch = parseFloat(el.dataset.arch || String(len * 0.03));
    const cx = x0 + (x1 - x0) * 0.45 - Math.sin(rise) * arch, cy = y0 + (y1 - y0) * 0.45 - Math.cos(rise) * arch;
    const w0 = parseFloat(el.dataset.weight || '0.194') * x, w1 = w0 * 0.42;
    const N = 48, top = [], bot = [];
    for (let i = 0; i <= N; i++) {
      const t = i / N;
      const px = (1 - t) * (1 - t) * x0 + 2 * (1 - t) * t * cx + t * t * x1;
      const py = (1 - t) * (1 - t) * y0 + 2 * (1 - t) * t * cy + t * t * y1;
      const dx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx), dy = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy);
      const n = Math.hypot(dx, dy) || 1, nx = -dy / n, ny = dx / n;
      const w = ((w0 + (w1 - w0) * Math.pow(t, 1.5)) * (1 + j(0.07))) / 2, wob = j(0.12);
      top.push([px + nx * (w + wob), py + ny * (w + wob)]);
      bot.push([px - nx * (w - wob), py - ny * (w - wob)]);
    }
    const pts = top.concat(bot.reverse()).map(([a, b]) => `${a.toFixed(2)},${b.toFixed(2)}`).join(' ');
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'stroke');
    svg.innerHTML = `<polygon points="${pts}" fill="currentColor"/><circle cx="${x0.toFixed(2)}" cy="${y0.toFixed(2)}" r="${(w0 / 2).toFixed(2)}" fill="currentColor"/>`;
    el.appendChild(svg);
  }

  Print.extend(async () => {
    await document.fonts.load('40px ' + FACE);
    const c = document.createElement('canvas').getContext('2d');
    c.font = '100px ' + FACE;
    const o = c.measureText('o');                                   // a round letter's height: the eye's x-height
    const ratio = (o.actualBoundingBoxAscent + o.actualBoundingBoxDescent) / 100;
    for (const el of document.querySelectorAll('.hand')) {
      const sheet = el.closest('print-canvas') || document.body;   // its w and h, as the kit sizes it
      const short = Math.min(parseFloat(sheet.getAttribute('w')) || sheet.offsetWidth || 1080,
                             parseFloat(sheet.getAttribute('h')) || sheet.offsetHeight || 1440);
      const css = getComputedStyle(el);
      const share = (name, d) => { const v = parseFloat(css.getPropertyValue(name)); return (v > 0 ? v : d) * short; };
      const x = share('--x', 0.010), pitch = share('--pitch', 0.043);
      el.style.fontSize = (x / ratio).toFixed(2) + 'px';
      el.style.lineHeight = pitch.toFixed(2) + 'px';
      el.style.webkitTextStrokeWidth = (x * 0.0417).toFixed(3) + 'px';   // the felt tip: 0.45 px at x 10.8
      const r = rng(el.dataset.seed ? parseInt(el.dataset.seed, 10) * 7919 + 13 : hash(el.textContent));
      const j = (amp) => (r() * 2 - 1) * amp;
      const spans = letters(el, x, j);
      stroke(el, spans, x, j, short);
    }
  });
})();
