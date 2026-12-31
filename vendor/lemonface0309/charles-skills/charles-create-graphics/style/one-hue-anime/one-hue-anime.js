/* One-hue anime: worn type and the picture seen through the title. Load after print.js and /kit/lib/fit.js:
     <script src="one-hue-anime.js"></script>

   class="worn-1" to "worn-3"         chews a title's edges and pinholes a band 2 to 4 px inside them, so the middle
                                      of every stroke stays flat, as the set's worn titles are ("worn" is worn-2;
                                      the filters are built here, so they print at any size)
   data-window="pic/x.png"            on a fitted line, or on a stack (then on every line): the letters show the
                                      picture and nothing else does. The picture lies over the whole sheet (object-fit
                                      cover), or over data-window-box="x,y,w,h" in sheet px. Runs after fit.js has
                                      placed the lines, so load this file after it. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  function filters() {
    if (document.getElementById('oha-filters')) return;
    const svg = document.createElementNS(NS, 'svg');
    svg.id = 'oha-filters'; svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
    svg.style.position = 'absolute';
    // strength: edge displacement in px, the noise level above which a pixel gets a pinhole (lower = more holes),
    // and the band inside the edge where holes may fall (px); the stroke's middle is never holed, so it measures flat
    svg.innerHTML = [[1, 1.6, 0.80, 2], [2, 2.6, 0.74, 3], [3, 4.0, 0.68, 4]].map(([k, disp, holes, band]) => `
      <filter id="oha-worn-${k}" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="${7 + k}" result="edge"/>
        <feDisplacementMap in="SourceGraphic" in2="edge" scale="${disp}" xChannelSelector="R" yChannelSelector="G" result="chewed"/>
        <feMorphology in="chewed" operator="erode" radius="${band}" result="inner"/>
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="${19 + k}" result="spots"/>
        <feColorMatrix in="spots" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -60 0 0 0 ${(60 * holes).toFixed(2)}" result="keep"/>
        <feMerge result="mask"><feMergeNode in="inner"/><feMergeNode in="keep"/></feMerge>
        <feComposite in="chewed" in2="mask" operator="in"/>
      </filter>`).join('');
    document.body.appendChild(svg);
  }
  async function windows() {
    for (const el of document.querySelectorAll('[data-window]')) {
      const sheet = el.closest('print-canvas'), src = el.dataset.window;
      const W = parseFloat(sheet.getAttribute('w')), H = parseFloat(sheet.getAttribute('h'));
      const img = new Image(); img.src = src; await img.decode().catch(() => {});
      let [bx, by, bw, bh] = (el.dataset.windowBox || `0,0,${W},${H}`).split(',').map(Number);
      const k = Math.max(bw / img.naturalWidth, bh / img.naturalHeight);   // cover the box
      const pw = img.naturalWidth * k, ph = img.naturalHeight * k;
      bx += (bw - pw) / 2; by += (bh - ph) / 2;
      const sr = sheet.getBoundingClientRect();
      const lines = el.classList.contains('stack') ? [...el.children] : [el];
      for (const ln of lines) {
        const r = ln.getBoundingClientRect();
        Object.assign(ln.style, {
          backgroundImage: `url("${src}")`, backgroundRepeat: 'no-repeat',
          backgroundSize: `${pw.toFixed(1)}px ${ph.toFixed(1)}px`,
          backgroundPosition: `${(bx - (r.left - sr.left)).toFixed(1)}px ${(by - (r.top - sr.top)).toFixed(1)}px`,
          webkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', webkitTextFillColor: 'transparent' });
      }
    }
  }
  const run = async () => { filters(); await windows(); };
  if (window.Print) Print.extend(run); else document.addEventListener('DOMContentLoaded', run);
})();
