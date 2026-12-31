#!/usr/bin/env node
/* A moment: a page that can show itself at any time t, rendered frame by frame into a clip.

     node <kit>/fusion/moment.mjs <page.html> --out <dir>/out/merge
          [--w 1000] [--h 640] [--scale 2] [--fps 30] [--dur 2.4]
          [--alpha] [--ground "#1b1a18"]          # --alpha keeps the page's clear parts clear (VP9 with alpha in the WebM)
          [--set key=value ...]                   # passed to the page as its query string

   The page must define window.seek(t), which draws the frame for t seconds and returns (or resolves) when it is
   drawn, and may define window.ready (a promise: pictures decoded, fonts loaded). merge.html beside this file is one
   such page: two source cards that become the poster.

   Writes <out>.webm, <out>.mp4 (over --ground when --alpha, since H.264 has no alpha), <out>-first.png,
   <out>-last.png and <out>-strip.jpg (frames 0, 3, 6, 10, 16 and the last, for a motion check), and prints the
   largest change between two neighbouring frames, so a jump shows as a number. Frames stay in <out>-frames/.
   Needs Node 18+, Google Chrome (or CHROME_PATH), playwright-core and ffmpeg. */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const fail = (m) => { console.error(`error: ${m}`); process.exit(1); };

function parse(argv) {
  const out = { _: [], set: [] };
  for (let i = 0; i < argv.length; i++) {
    const t = argv[i];
    if (!t.startsWith('--')) { out._.push(t); continue; }
    const k = t.slice(2);
    if (k === 'alpha') { out.alpha = true; continue; }
    const v = argv[++i];
    if (v === undefined) fail(`--${k} needs a value`);
    if (k === 'set') out.set.push(v); else out[k] = v;
  }
  return out;
}

async function playwright() {
  const tries = [() => import('playwright-core'),
    () => import(pathToFileURL(createRequire(path.join(HERE, '..', 'x.js')).resolve('playwright-core')).href),
    () => import(pathToFileURL(createRequire(path.join(process.cwd(), 'x.js')).resolve('playwright-core')).href)];
  for (const t of tries) { try { const m = await t(); return m.chromium ? m : m.default; } catch { /* next */ } }
  fail('missing package "playwright-core". Run npm install in the kit folder, or run from a project that has it');
}
const CHROMES = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'];

const a = parse(process.argv.slice(2));
if (!a._[0] || !a.out) fail('usage: moment.mjs <page.html> --out <dir>/out/name [--w --h --scale --fps --dur --alpha --ground --set k=v]');
const pageFile = path.resolve(a._[0]);
if (!fs.existsSync(pageFile)) fail(`no page at ${pageFile}`);
const W = +(a.w || 1000), H = +(a.h || 640), SCALE = +(a.scale || 2), FPS = +(a.fps || 30), DUR = +(a.dur || 2.4);
const N = Math.round(FPS * DUR);
const out = path.resolve(a.out), frames = `${out}-frames`;
fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames, { recursive: true });
if (!a.set.some((kv) => kv.startsWith('fps='))) a.set.push(`fps=${FPS}`);        // a page that blurs its motion needs the frame's length
const query = a.set.map((kv) => { const i = kv.indexOf('='); return `${encodeURIComponent(kv.slice(0, i))}=${encodeURIComponent(kv.slice(i + 1))}`; }).join('&');

const exe = CHROMES.find((p) => p && fs.existsSync(p));
if (!exe) fail('Google Chrome not found. Install it or set CHROME_PATH.');
const { chromium } = await playwright();
const br = await chromium.launch({ executablePath: exe, args: ['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb', '--hide-scrollbars', '--allow-file-access-from-files'] });
try {
  const page = await br.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE });
  page.on('console', (m) => { if (m.type() === 'error') console.error('page:', m.text()); });
  page.on('pageerror', (e) => fail(`the page threw: ${e.message}`));
  await page.goto(pathToFileURL(pageFile).href + (query ? `?${query}` : ''));
  await page.evaluate(async () => { if (window.ready) await window.ready; if (document.fonts) await document.fonts.ready; });
  if (!(await page.evaluate(() => typeof window.seek === 'function'))) fail('the page defines no window.seek(t)');
  for (let i = 0; i < N; i++) {
    await page.evaluate(async (t) => { await window.seek(t); await new Promise((r) => requestAnimationFrame(() => r())); }, i / FPS);
    await page.screenshot({ path: path.join(frames, `${String(i).padStart(4, '0')}.png`), omitBackground: !!a.alpha, clip: { x: 0, y: 0, width: W, height: H } });
  }
} finally { await br.close(); }

const ff = (args) => { const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', ...args], { stdio: 'inherit' }); if (r.status !== 0) fail('ffmpeg failed'); };
const seq = ['-framerate', String(FPS), '-i', path.join(frames, '%04d.png')];
const pw = W * SCALE, ph = H * SCALE, even = (v) => v - (v % 2);
if (a.alpha) {
  ff([...seq, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-crf', '18', '-b:v', '0', '-auto-alt-ref', '0', `${out}.webm`]);
  ff(['-f', 'lavfi', '-i', `color=c=${(a.ground || '#1b1a18').replace('#', '0x')}:s=${even(pw)}x${even(ph)}:r=${FPS}`, ...seq,
    '-filter_complex', '[0][1]overlay=shortest=1:format=auto,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-movflags', '+faststart', `${out}.mp4`]);
} else {
  ff([...seq, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuv420p', '-crf', '20', '-b:v', '0', `${out}.webm`]);
  ff([...seq, '-vf', `scale=${even(pw)}:${even(ph)},format=yuv420p`, '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-movflags', '+faststart', `${out}.mp4`]);
}
const name = (i) => path.join(frames, `${String(i).padStart(4, '0')}.png`);
fs.copyFileSync(name(0), `${out}-first.png`); fs.copyFileSync(name(N - 1), `${out}-last.png`);
const picks = [...new Set([0, 3, 6, 10, 16, N - 1].filter((i) => i < N))];
const ground = (a.ground || '#1b1a18').replace('#', '0x');
ff([...picks.flatMap((i) => ['-i', name(i)]), '-filter_complex',
  picks.map((_, k) => `color=c=${ground}:s=${pw}x${ph}[g${k}];[g${k}][${k}]overlay=format=auto,scale=${Math.round(pw / SCALE / 2) * 2}:-2[s${k}]`).join(';') +
  `;${picks.map((_, k) => `[s${k}]`).join('')}hstack=inputs=${picks.length}`, '-frames:v', '1', '-q:v', '3', `${out}-strip.jpg`]);

// the largest change between neighbouring frames: a jump is a spike here
const diff = spawnSync('ffmpeg', ['-loglevel', 'error', ...seq, '-vf', `scale=320:-2,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-`, '-f', 'null', '-'], { encoding: 'utf8' });
const vals = [...(diff.stdout || '').matchAll(/YAVG=([\d.]+)/g)].map((m) => +m[1]);
if (vals.length) {
  const top = vals.map((v, i) => [v, i]).sort((x, y) => y[0] - x[0]).slice(0, 3);
  console.log(`check: change between frames, largest first: ${top.map(([v, i]) => `${i}->${i + 1} ${v.toFixed(2)}`).join(', ')} (of 255; the move's own frames lead, a lone spike after it is a jump)`);
  const still = vals.findIndex((v, i) => i > 2 && vals.slice(i).every((x) => x < 0.6));
  if (still > 0) console.log(`check: the picture is at rest from frame ${still} (${(still / FPS).toFixed(2)} s)`);
}
console.log(`wrote ${out}.webm, ${out}.mp4, ${out}-first.png, ${out}-last.png, ${out}-strip.jpg (${N} frames, ${W * SCALE} x ${H * SCALE}${a.alpha ? ', alpha' : ''})`);
