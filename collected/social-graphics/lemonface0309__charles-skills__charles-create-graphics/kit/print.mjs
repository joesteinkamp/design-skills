#!/usr/bin/env node
/* charles-print kit: print posters and stamps as layered HTML, rendered in headless Chrome. Node 18+.

     node <kit>/print.mjs new <dir> [--format stamp|stamp-foil|pair|strip|block|poster|poster-step] [--issue plate|engraved|gravure|diecut]
                              [--shape portrait|landscape|square|tall|slit]   a piece folder: piece.html, pic/, work/, out/ (never overwrites a piece)
     node <kit>/print.mjs look <image> [--box x,y,w,h] [--out f.jpg]   a region of a render or a picture, enlarged
     node <kit>/print.mjs fonts [face ...]                 fetch faces into the cache (default: every Latin face in fonts.json)
     node <kit>/print.mjs render <dir|file.html> [--out f.png] [--scale 2] [--step n | --steps] [--layers] [--jpg]
                                                          the piece -> out/<name>.png, a phone-size copy, and the checks
     node <kit>/print.mjs plate <scan> --out pic/x.png [--mode lift|cut] [--rotate 90] [--box x,y,w,h] [--max 2400] [--white 0.9]
                                [--black 0.3] [--density 1.1] [--chroma 1.1] [--mono] [--ink <css colour>] [--despeckle 40] [--trim]
                                                          a scanned plate or engraving, its own paper lifted to white (or cut out)
     node <kit>/print.mjs grid <image> [--out f.jpg] [--box x,y,w,h]   the picture (or a region) under a labelled grid, to read
                                                          focal points and crop boxes off as fractions of the whole picture
     node <kit>/print.mjs palette <image> [--k 6] [--box x,y,w,h]   the picture's main colours in OKLCH and hex, most chromatic first
     node <kit>/print.mjs erase <plate.png> [--box "x,y,w,h;..."] [--poly "x,y x,y x,y;..."] [--feather 0.006]
                                                          paint scan residue or a stray scrap back to paper (soft-edged)
     node <kit>/print.mjs sheet <image>... --out sheet.jpg [--cols 4] [--width 420] [--no-labels]
     node <kit>/print.mjs phone <image> [--out f.png] [--width 780]   what a phone shows of a 1080-wide piece
     node <kit>/print.mjs refs [--out <dir>]              download the study set (see refs.json) into the cache, with a sheet
     node <kit>/print.mjs house <dir> <dir>...              pieces made in one job: do any two share one template (face, value, frame, edge ...)?
     node <kit>/print.mjs check <piece.png>... --route <route> [--refs stamps-04,stamps-14] [--n 3] [--out <dir>] [--key <file>]
                              [--real a.jpg,b.jpg] [--seed N]
                                                          a blind folder: your pieces beside the references (or any originals
                                                          given by path), lettered, same size
     node <kit>/print.mjs source <args>                    search and download open-access pictures (see source.mjs)

   Needs Google Chrome (or CHROME_PATH) and the npm package playwright-core, found from the kit's own node_modules
   (run `npm install` in the kit folder once) or from the folder you run in. Fonts and references are fetched once
   into ~/.cache/charles-print (XDG_CACHE_HOME is honoured). PRINT_PORT sets the first local port to try. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const KIT = path.dirname(fileURLToPath(import.meta.url));
const CACHE = path.join(process.env.XDG_CACHE_HOME || path.join(os.homedir(), '.cache'), 'charles-print');
const FONT_DIR = path.join(CACHE, 'fonts');
const REF_DIR = path.join(CACHE, 'refs');
const UA = 'print-kit/1.0 (poster and stamp kit)';
const PHONE = 780 / 1080;   // a 1080-wide piece on a 390-point phone at 2x

function fail(msg) { console.error(`error: ${msg}`); process.exit(1); }
function parse(argv, bools = []) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const t = argv[i];
    if (!t.startsWith('--')) { out._.push(t); continue; }
    const k = t.slice(2);
    if (bools.includes(k)) { out[k] = true; continue; }
    const v = argv[++i];
    if (v === undefined) fail(`--${k} needs a value`);
    out[k] = v;
  }
  return out;
}
const readJSON = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));

/* ---- Chrome ---- */
async function playwright() {
  const tries = [() => import('playwright-core'),
    () => import(pathToFileURL(createRequire(path.join(KIT, 'x.js')).resolve('playwright-core')).href),
    () => import(pathToFileURL(createRequire(path.join(process.cwd(), 'x.js')).resolve('playwright-core')).href)];
  for (const t of tries) { try { const m = await t(); return m.chromium ? m : m.default; } catch { /* next */ } }
  fail(`missing package "playwright-core". Run: cd "${KIT}" && npm install   (or run from a project that has it installed)`);
}
const CHROMES = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable',
  '/usr/bin/chromium', '/usr/bin/chromium-browser', 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'];
async function browser() {
  const exe = CHROMES.find((p) => p && fs.existsSync(p));
  if (!exe) fail('Google Chrome not found. Install it or set CHROME_PATH.');
  const { chromium } = await playwright();
  return chromium.launch({ executablePath: exe, args: ['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb', '--hide-scrollbars'] });
}

/* ---- fonts ---- */
const FONTS = readJSON(path.join(KIT, 'fonts.json'));
const LATIN = Object.keys(FONTS.faces).filter((k) => !/jp|mincho/.test(k) && !FONTS.faces[k].ask);   // a face marked "ask" loads only when data-fonts names it
async function fetchTo(url, dest) {
  const r = await fetch(url, { headers: { 'User-Agent': UA } });
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  const tmp = dest + '.part';
  fs.writeFileSync(tmp, Buffer.from(await r.arrayBuffer()));
  fs.renameSync(tmp, dest);
}
async function ensureFonts(keys) {
  for (const k of keys) {
    const face = FONTS.faces[k];
    if (!face) fail(`no face "${k}" in fonts.json (have: ${Object.keys(FONTS.faces).join(', ')})`);
    for (const f of [...face.files.map((x) => x.file), 'OFL.txt']) {
      const dest = path.join(FONT_DIR, f === 'OFL.txt' ? `LICENSE-${k}.txt` : f);
      if (fs.existsSync(dest) && fs.statSync(dest).size > 1000) continue;
      const url = FONTS.base + face.dir + '/' + encodeURIComponent(f);
      process.stderr.write(`fonts: fetching ${f}\n`);
      try { await fetchTo(url, dest); } catch (e) { fail(`could not fetch ${f} (${e.message}). Check the network, or put the file in ${FONT_DIR}`); }
    }
  }
}
function fontsCss() {
  let css = '';
  for (const face of Object.values(FONTS.faces)) for (const f of face.files) {
    if (!fs.existsSync(path.join(FONT_DIR, f.file))) continue;
    css += `@font-face{font-family:"${face.family}";src:url("/fonts/${encodeURIComponent(f.file)}") format("truetype");font-style:${f.style};font-weight:${f.weight};${f.stretch ? `font-stretch:${f.stretch};` : ''}font-display:block;}\n`;
  }
  return css;
}
// The faces a page asks for: <html data-fonts="newsreader jetbrains-mono noto-sans-jp">. Without it, every Latin face.
function fontsFor(html) {
  const m = html.match(/data-fonts\s*=\s*"([^"]*)"/);
  return m ? m[1].split(/[\s,]+/).filter(Boolean) : LATIN;
}

/* ---- local server: /piece/ = the piece folder, /kit/ = this kit, /fonts/ = the font cache, /file/<token> = one named file ---- */
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.avif': 'image/avif', '.ttf': 'font/ttf', '.otf': 'font/otf', '.woff2': 'font/woff2', '.txt': 'text/plain' };
async function serve(pieceDir) {
  const files = new Map();
  const roots = { '/kit/': KIT, '/fonts/': FONT_DIR };
  if (pieceDir) roots['/piece/'] = pieceDir;
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(req.url.split('?')[0]);
    const send = (file) => fs.readFile(file, (err, buf) => {
      if (err) { res.writeHead(404); res.end('not found'); return; }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store', 'Access-Control-Allow-Origin': '*' }); res.end(buf);
    });
    if (url === '/favicon.ico') { res.writeHead(204); res.end(); return; }
    if (url === '/fonts/fonts.css') { res.writeHead(200, { 'Content-Type': 'text/css' }); res.end(fontsCss()); return; }
    if (url.startsWith('/file/')) { const f = files.get(url.slice(6)); return f ? send(f) : (res.writeHead(404), res.end()); }
    for (const [prefix, root] of Object.entries(roots)) {
      if (!url.startsWith(prefix)) continue;
      const file = path.join(root, url.slice(prefix.length));
      if (!file.startsWith(root)) break;
      return send(file);
    }
    res.writeHead(404); res.end('not found');
  });
  const base = parseInt(process.env.PRINT_PORT || '0', 10);
  const ports = base ? Array.from({ length: 20 }, (_, i) => base + i) : [0];
  for (const p of ports) {
    const ok = await new Promise((res) => { server.once('error', () => res(false)); server.listen(p, '127.0.0.1', () => res(true)); });
    if (ok) break;
  }
  if (!server.listening) fail(`no free port from ${base} to ${base + 19}`);
  const port = server.address().port;
  return { url: `http://127.0.0.1:${port}`, close: () => new Promise((r) => server.close(r)),
    file: (abs) => { const t = crypto.randomBytes(8).toString('hex') + path.extname(abs); files.set(t, path.resolve(abs)); return `/file/${t}`; } };
}

// Run fn(page, server) on the blank ops page.
async function withOps(fn) {
  const srv = await serve(null), br = await browser();
  try {
    const page = await br.newPage({ viewport: { width: 800, height: 600 }, deviceScaleFactor: 1 });
    page.on('console', (m) => { if (m.type() === 'error') console.error('page:', m.text()); });
    await page.goto(srv.url + '/kit/lib/ops.html');
    return await fn(page, srv);
  } finally { await br.close(); await srv.close(); }
}
const writeB64 = (file, b64) => { fs.mkdirSync(path.dirname(path.resolve(file)), { recursive: true }); fs.writeFileSync(file, Buffer.from(b64, 'base64')); };

/* ---- new ---- */
function cmdNew(a) {
  const dir = a._[0]; if (!dir) fail('usage: print.mjs new <dir> [--format stamp|stamp-foil|pair|strip|block|poster|poster-step] [--issue plate|engraved|gravure|diecut] [--shape portrait|landscape|square|tall|slit]');
  const format = a.format || 'stamp';
  // --issue: how a single stamp was printed (the stamp reference, "The issue"); each issue has its own starting page
  const ISSUES = { plate: 'stamp', engraved: 'stamp-engraved', gravure: 'stamp-gravure', diecut: 'stamp-diecut' };
  let tplName = format;
  if (format === 'stamp') {
    if (a.issue && !ISSUES[a.issue]) fail(`no issue "${a.issue}" (have: ${Object.keys(ISSUES).join(', ')})`);
    tplName = ISSUES[a.issue || 'plate'];
    if (!a.issue) console.log('issue: plate (a colour plate in a keyline). Choose it on purpose: --issue engraved | gravure | diecut | plate (the stamp reference, "The issue").');
  } else if (a.issue) fail('--issue is for --format stamp');
  const tpl = path.join(KIT, 'template', `${tplName}.html`);
  if (!fs.existsSync(tpl)) fail(`no template "${tplName}" (have: ${fs.readdirSync(path.join(KIT, 'template')).filter((f) => f.endsWith('.html')).map((f) => f.replace('.html', '')).join(', ')})`);
  for (const d of ['pic', 'out', 'work']) fs.mkdirSync(path.join(dir, d), { recursive: true });
  const dest = path.join(dir, 'piece.html');
  if (fs.existsSync(dest)) fail(`${dest} already exists`);
  // --shape: a single stamp in the shape of its subject (stamp.md, "Forms and sizes"); the template's numbers follow.
  // Every box written as "left: Mpx; top: Mpx; width: (600 - 2M)px; height: (900 - 2M)px;" keeps its margin M.
  const SHAPES = { portrait: [600, 900, 30], landscape: [900, 600, 30], square: [760, 760, 34], tall: [680, 850, 32], slit: [453, 1056, 34] };
  let html = fs.readFileSync(tpl, 'utf8');
  if (a.shape) {
    if (!SHAPES[a.shape]) fail(`no shape "${a.shape}" (have: ${Object.keys(SHAPES).join(', ')})`);
    if (!/^stamp(-foil)?$/.test(format)) fail('--shape is for the single stamp formats: stamp, stamp-foil');
    const [W, H, perf] = SHAPES[a.shape];
    html = html.replace(/#stamp \{ left: 240px; top: 225px;/, `#stamp { left: ${(1080 - W) / 2}px; top: ${(1350 - H) / 2}px;`)
      .replace(/w="600" h="900" perf="(\d+(?:\.\d+)?)"/, () => `w="${W}" h="${H}" perf="${perf}"`).replace(/600 x 900/g, `${W} x ${H}`)
      .replace(/left: (\d+)px; top: (\d+)px; width: (\d+)px; height: (\d+)px;/g, (m, l, t, w, h) => {
        l = +l; t = +t; w = +w; h = +h;
        if (l + w + l === 600 && t + h + t === 900) return `left: ${l}px; top: ${t}px; width: ${W - 2 * l}px; height: ${H - 2 * t}px;`;
        if (l + w + l === 600) return `left: ${l}px; top: ${t}px; width: ${W - 2 * l}px; height: ${h}px;`;   // a band across the stamp
        return m;
      });
  }
  fs.writeFileSync(dest, html);
  console.log(`made ${dest}\nnext: a found picture's candidates go into ${path.join(dir, 'work')}/ and the one you keep into ${path.join(dir, 'pic')}/ (source get writes pic/sources.json beside it); a look with its own template copies it over piece.html. Edit piece.html, then: node ${path.relative(process.cwd(), path.join(KIT, 'print.mjs'))} render ${dir}`);
}

/* ---- render ---- */
async function cmdRender(a) {
  let target = a._[0]; if (!target) fail('usage: print.mjs render <dir|file.html> [--out f.png] [--scale 2] [--step n | --steps] [--layers]');
  let dir, htmlFile;
  if (fs.statSync(target).isDirectory()) { dir = path.resolve(target); htmlFile = a.html || (fs.existsSync(path.join(dir, 'piece.html')) ? 'piece.html' : fs.readdirSync(dir).find((f) => f.endsWith('.html'))); }
  else { dir = path.dirname(path.resolve(target)); htmlFile = path.basename(target); }
  if (!htmlFile || !fs.existsSync(path.join(dir, htmlFile))) fail(`no piece HTML in ${dir}`);
  const html = fs.readFileSync(path.join(dir, htmlFile), 'utf8');
  await ensureFonts(fontsFor(html));
  const name = path.basename(htmlFile, '.html'), outDir = path.join(dir, 'out');
  fs.mkdirSync(outDir, { recursive: true });
  const scale = parseFloat(a.scale || '2');
  const srv = await serve(dir), br = await browser();
  const made = [];
  try {
    const page = await br.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: scale });
    const problems = [];
    page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') problems.push(m.text()); });
    page.on('pageerror', (e) => problems.push(String(e)));
    page.on('requestfailed', (r) => problems.push(`request failed: ${r.url()}`));
    page.on('response', (r) => { if (r.status() >= 400) problems.push(`${r.status()} ${r.url()}`); });
    await page.goto(`${srv.url}/piece/${encodeURIComponent(htmlFile)}`, { waitUntil: 'load' });
    await page.waitForFunction(() => document.documentElement.dataset.printReady, null, { timeout: 180000 });
    const el = page.locator('print-canvas').first();
    if (!(await el.count())) fail('the piece has no <print-canvas>');
    const box = await el.boundingBox();
    await page.setViewportSize({ width: Math.ceil(box.x + box.width) + 20, height: Math.ceil(box.y + box.height) + 20 });
    const settle = () => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    let opsPage = null;
    const ops = async () => { if (!opsPage) { opsPage = await br.newPage({ viewport: { width: 400, height: 300 }, deviceScaleFactor: 1 }); opsPage.on('console', (m) => { if (m.type() === 'error') problems.push('finish: ' + m.text()); }); await opsPage.goto(srv.url + '/kit/lib/ops.html'); } return opsPage; };
    // One image of the canvas as it stands. If anything visible carries data-finish, the finish is built in three passes:
    // the piece without those elements, those elements alone (the mask), then the material laid in through the mask.
    const shot = async (file, transparent) => {
      await settle();
      const groups = transparent ? [] : await page.evaluate(() => Print.finishGroups());
      if (!groups.length) { await el.screenshot({ path: file, omitBackground: !!transparent, animations: 'disabled' }); made.push(file); return; }
      const tmp = path.join(outDir, '.finish'); fs.mkdirSync(tmp, { recursive: true });
      const base = path.join(tmp, 'base.png');
      await page.evaluate(() => Print.finishMode('base')); await settle(); await el.screenshot({ path: base, animations: 'disabled' });
      const gs = [];
      for (const [i, g] of groups.entries()) {
        const mk = path.join(tmp, `mask-${i}-${g.type}.png`);
        await page.evaluate((t) => Print.finishMode('mask', t), g.type); await settle(); await el.screenshot({ path: mk, omitBackground: true, animations: 'disabled' });
        gs.push({ type: g.type, params: g.params, mask: srv.file(mk) });
      }
      await page.evaluate(() => Print.finishMode(null));
      writeB64(file, await (await ops()).evaluate(([b, g, d]) => Ops.finish(b, g, d), [srv.file(base), gs, scale]));
      made.push(file);
      console.log(`finish   ${groups.map((g) => g.type).join(', ')} applied to ${path.basename(file)}`);
    };
    if (a.steps) {
      const max = await page.evaluate(() => Print.maxStep());
      for (let n = 0; n <= max; n++) { await page.evaluate((k) => Print.setStep(k), n); await shot(path.join(outDir, `${name}-step-${n}.png`)); }
      await page.evaluate(() => Print.setStep(null));
    }
    if (a.layers) {
      const layers = await page.evaluate(() => Print.layers());
      await page.evaluate(() => { document.documentElement.style.background = 'transparent'; document.body.style.background = 'transparent'; });
      for (const l of ['ground', ...layers]) { await page.evaluate((k) => Print.showLayer(k), l); await shot(path.join(outDir, 'layers', `${name}-${l}.png`), true); }
      await page.evaluate(() => { Print.showLayer(null); document.body.style.background = ''; document.documentElement.style.background = ''; });
    }
    if (a.step !== undefined) await page.evaluate((k) => Print.setStep(k), parseInt(a.step, 10));
    const out = a.out ? path.resolve(a.out) : path.join(outDir, a.step !== undefined ? `${name}-step-${a.step}.png` : `${name}.png`);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await shot(out);
    const audit = await page.evaluate(() => (window.Print && Print.audit ? Print.audit() : []));
    for (const line of audit) console.log(line);
    for (const line of spellCheck(await page.evaluate(() => (window.Print && Print.words ? Print.words() : [])))) console.log(line);
    for (const line of glyphCheck(await page.evaluate(() => (window.Print && Print.faces ? Print.faces() : { stacks: {}, files: {} })), dir)) console.log(line);
    const house = await page.evaluate(() => (window.Print && Print.house ? Print.house() : null));
    if (house && !a.out && a.step === undefined) fs.writeFileSync(path.join(outDir, 'house.json'), JSON.stringify(house, null, 1));
    for (const p of [...new Set(problems)]) console.log(`PROBLEM ${p}`);
    console.log(`rendered ${path.relative(process.cwd(), out)} (${Math.round(box.width * scale)} x ${Math.round(box.height * scale)})`);
    // the phone-size copy
    const pw = Math.round(box.width * PHONE), phone = out.replace(/\.png$/, '-phone.png');
    writeB64(phone, await (await ops()).evaluate(([u, w]) => Ops.resize(u, w), [srv.file(out), pw]));
    console.log(`phone    ${path.relative(process.cwd(), phone)} (${pw} px wide: look at this one too)`);
    if (a.jpg) { const jpg = out.replace(/\.png$/, '.jpg'); writeB64(jpg, await (await ops()).evaluate(([u, w]) => Ops.resize(u, w, 'image/jpeg', 0.93), [srv.file(out), Math.round(box.width * scale)])); console.log(`jpg      ${path.relative(process.cwd(), jpg)}`); }
  } finally { await br.close(); await srv.close(); }
}

/* ---- words: the piece's words against the system's word list, for the typos a maker reading its own render misses ---- */
let DICT;
// words the 1934 word list on a Mac lacks that posters use: past tenses it leaves out, today's words, American
// spellings it gives only the British way, and the short forms of days and months
const MODERN = 'held paid heard became began blew woken forgave okay ok online offline email website internet app apps ' +
  'podcast livestream smartphone laptop wifi startup lineup rooftop skyline lifestyle exhibitor reopen catalog sulfide sulfur ' +
  'mon tue tues wed thu thur thurs fri sat sun jan feb mar apr jun jul aug sep sept oct nov dec';
function dictionary() {
  if (DICT === undefined) {
    const lists = ['/usr/share/dict/words', '/usr/dict/words'].filter((p) => fs.existsSync(p)).slice(0, 1);
    if (lists.length && fs.existsSync('/usr/share/dict/propernames')) lists.push('/usr/share/dict/propernames');
    DICT = lists.length ? new Set([...lists.flatMap((f) => fs.readFileSync(f, 'utf8').split('\n')), ...MODERN.split(' ')].map((w) => w.trim().toLowerCase()).filter(Boolean)) : null;
  }
  return DICT;
}
function spellCheck(words) {
  if (!words.length) return [];
  const D = dictionary();
  if (!D) return ['check: no word list at /usr/share/dict/words, so the words were not spell-checked: read each one'];
  // a stem the list has, with an ending English adds to it: plurals, possessives, -ed, -ing, -er, -est, -ly, and the
  // British -ise, -our and -re the American list spells -ize, -or and -er
  const stems = (w) => {
    const out = [w];
    for (const [end, puts] of [["'s", ['']], ['\u2019s', ['']], ["s'", ['s']], ['s\u2019', ['s']], ['ies', ['y']], ['es', ['']], ['s', ['']],
      ['ied', ['y']], ['ed', ['', 'e']], ['ing', ['', 'e']], ['ier', ['y']], ['iest', ['y']], ['er', ['', 'e']], ['est', ['', 'e']], ['ily', ['y']], ['ly', ['']]]) {
      if (w.length > end.length + 2 && w.endsWith(end)) {
        const b = w.slice(0, -end.length);
        for (const put of puts) out.push(b + put);
        if (/(.)\1$/.test(b) && /^(ed|ing|er|est)$/.test(end)) out.push(b.slice(0, -1));      // running, stopped
      }
    }
    return out.flatMap((x) => [x, x.replace(/is(e|ed|es|ing|ation|ations)$/, 'iz$1'), x.replace(/our(s?)$/, 'or$1'), x.replace(/(t|b)re(s?)$/, '$1er$2')]);
  };
  const known = (w) => {
    if (stems(w).some((x) => D.has(x))) return true;
    const m = w.match(/^([a-z]+?)(n['\u2019]t|['\u2019](?:t|s|re|ve|ll|d|m))$/);       // contractions: isn't, can't, we're
    return !!(m && (D.has(m[1]) || D.has(m[1] + 'n')));
  };
  const odd = new Set();
  for (const raw of words) for (const part of raw.split(/[-\u2010-\u2015/]/)) {
    const w = part.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, '');
    if (w.length <= 2 || /\d/.test(w) || /[^A-Za-z'\u2019]/.test(w)) continue;       // numbers, codes and other scripts
    if (!known(w.toLowerCase())) odd.add(w);
  }
  if (!odd.size) return ['check: every word is in the dictionary'];
  const list = [...odd];
  return [`check: words not in the dictionary (check each one's spelling; names and other languages land here too): ${list.slice(0, 40).join(', ')}${list.length > 40 ? `, and ${list.length - 40} more` : ''}`];
}

/* ---- glyphs: every character in a face its stack names, read from the font files' character maps ---- */
function cmapOf(file) {
  let b = fs.readFileSync(file);
  const tables = {};
  const tag = (o) => b.toString('latin1', o, o + 4);
  if (tag(0) === 'ttcf') b = b.subarray(b.readUInt32BE(12));                 // a collection: its first font
  if (tag(0) === 'wOFF') {
    const n = b.readUInt16BE(12);
    for (let i = 0; i < n; i++) {
      const o = 44 + i * 20, off = b.readUInt32BE(o + 4), comp = b.readUInt32BE(o + 8), orig = b.readUInt32BE(o + 12);
      tables[tag(o)] = comp < orig ? zlib.inflateSync(b.subarray(off, off + comp)) : b.subarray(off, off + orig);
    }
  } else if (tag(0) === 'wOF2') return null;                                   // Brotli and transforms: not read here
  else { const n = b.readUInt16BE(4); for (let i = 0; i < n; i++) { const o = 12 + i * 16; tables[tag(o)] = b.subarray(b.readUInt32BE(o + 8), b.readUInt32BE(o + 8) + b.readUInt32BE(o + 12)); } }
  const c = tables.cmap; if (!c) return null;
  const subs = [];
  for (let i = 0; i < c.readUInt16BE(2); i++) { const o = 4 + i * 8; subs.push({ pid: c.readUInt16BE(o), eid: c.readUInt16BE(o + 2), off: c.readUInt32BE(o + 4) }); }
  const rank = (t) => { const f = c.readUInt16BE(t.off); return f === 12 ? 0 : f === 4 ? 1 : 9; };
  const t = subs.filter((x) => (x.pid === 3 && (x.eid === 1 || x.eid === 10)) || x.pid === 0).sort((x, y) => rank(x) - rank(y))[0];
  if (!t) return null;
  const at = t.off, fmt = c.readUInt16BE(at), ranges = [];
  if (fmt === 12) {
    for (let i = 0, n = c.readUInt32BE(at + 12); i < n; i++) { const o = at + 16 + i * 12; ranges.push([c.readUInt32BE(o), c.readUInt32BE(o + 4)]); }
    return (cp) => ranges.some(([a, z]) => cp >= a && cp <= z);
  }
  if (fmt !== 4) return null;
  const seg = c.readUInt16BE(at + 6) / 2, ends = at + 14, starts = ends + seg * 2 + 2, deltas = starts + seg * 2, offs = deltas + seg * 2;
  return (cp) => {
    if (cp > 0xffff) return false;
    for (let i = 0; i < seg; i++) {
      const end = c.readUInt16BE(ends + i * 2); if (cp > end) continue;
      const start = c.readUInt16BE(starts + i * 2); if (cp < start) return false;
      const ro = c.readUInt16BE(offs + i * 2), d = c.readInt16BE(deltas + i * 2);
      if (!ro) return ((cp + d) & 0xffff) !== 0;
      const gi = offs + i * 2 + ro + (cp - start) * 2; return gi + 1 < c.length && c.readUInt16BE(gi) !== 0;
    }
    return false;
  };
}
const GENERIC = /^(serif|sans-serif|monospace|cursive|fantasy|system-ui|ui-[a-z-]+|emoji|math|fangsong|-apple-system|blinkmacsystemfont)$/i;
function glyphCheck(faces, dir) {
  const maps = {};
  const where = (u) => { const d = decodeURIComponent(u); return d.startsWith('/fonts/') ? path.join(FONT_DIR, d.slice(7)) : d.startsWith('/piece/') ? path.join(dir, d.slice(7)) : d.startsWith('/kit/') ? path.join(KIT, d.slice(5)) : null; };
  for (const [fam, urls] of Object.entries(faces.files || {})) {
    const fns = urls.map(where).filter((f) => f && fs.existsSync(f)).map((f) => { try { return cmapOf(f); } catch (e) { return null; } }).filter(Boolean);
    if (fns.length) maps[fam.toLowerCase()] = (cp) => fns.some((fn) => fn(cp));
  }
  const out = [], fallen = new Map(), borrowed = new Map();
  for (const [stack, chars] of Object.entries(faces.stacks || {})) {
    const fams = stack.split(',').map((f) => f.trim().replace(/^["']|["']$/g, '')).filter((f) => f && !GENERIC.test(f));
    if (!fams.length || fams.some((f) => !maps[f.toLowerCase()])) continue;      // a system face: its map isn't known here
    for (const ch of chars) {
      const cp = ch.codePointAt(0), from = fams.find((f) => maps[f.toLowerCase()](cp));
      const k = !from ? fams[0] : from !== fams[0] ? `${fams[0]}, from ${from}` : null; if (!k) continue;
      const m = from ? borrowed : fallen; if (!m.has(k)) m.set(k, new Set()); m.get(k).add(ch);
    }
  }
  const list = (set) => [...set].slice(0, 12).map((c) => `"${c}"`).join(' ');
  for (const [f, set] of fallen) out.push(`PROBLEM ${list(set)} ${set.size > 1 ? 'are' : 'is'} in no face the type's stack names ("${f}" first), so a system font draws ${set.size > 1 ? 'them' : 'it'}: use a face that has ${set.size > 1 ? 'them' : 'it'} (fonts.json), or another character`);
  for (const [k, set] of borrowed) out.push(`check: ${list(set)} not in "${k.split(', from ')[0]}": drawn by the next face in its stack, "${k.split(', from ')[1]}". Right for Japanese beside Latin; a slip for a dash, an arrow or a quote mark`);
  return out;
}

/* ---- house: do pieces made in one job share one template? ---- */
const HOUSE_KEYS = ['titleFace', 'smallFace', 'value', 'inscription', 'frame', 'imprint', 'edge', 'paper'];
function cmdHouse(a) {
  if (a._.length < 2) fail('usage: print.mjs house <piece dir> <piece dir> [...]   (each rendered, so it has out/house.json)');
  const H = a._.map((d) => { const f = path.join(d, 'out', 'house.json'); if (!fs.existsSync(f)) fail(`no ${f}: render that piece first`); return { d, h: readJSON(f) }; });
  for (const { d, h } of H) console.log(`${path.basename(path.resolve(d))}: ${HOUSE_KEYS.map((k) => `${k} ${h[k] || '-'}`).join(' | ')}`);
  let bad = 0;
  for (let i = 0; i < H.length; i++) for (let j = i + 1; j < H.length; j++) {
    // a shared absence (no frame, no issuer word) is not something a judge sees repeated: only shared choices count
    const same = HOUSE_KEYS.filter((k) => { const v = H[i].h[k] || '-'; return v === (H[j].h[k] || '-') && !/^(none|-|)$/.test(v); });
    const tag = `${path.basename(path.resolve(H[i].d))} and ${path.basename(path.resolve(H[j].d))}`;
    if (same.length >= 4) { bad++; console.log(`PROBLEM ${tag} share ${same.length} of ${HOUSE_KEYS.length} house choices (${same.join(', ')}). Side by side, a judge reads them as one template however different the pictures and layouts are. Give one of them another issue (the stamp reference, "The issue").`); }
    else console.log(`check: ${tag} share ${same.length} of ${HOUSE_KEYS.length} (${same.join(', ') || 'nothing'})`);
  }
  if (!bad) console.log('check: no two pieces share a house');
}

/* ---- plate, sheet, phone ---- */
async function cmdPlate(a) {
  const src = a._[0]; if (!src || !a.out) fail('usage: print.mjs plate <scan> --out pic/x.png [--mode lift|cut|keep] [--rotate 90|180|270] [--box x,y,w,h] [--max 2400] [--white 0.9] [--black 0.3] [--density 1] [--chroma 1] [--mono] [--ink <css colour>] [--despeckle 40] [--trim]');
  if (!fs.existsSync(src)) fail(`no such file: ${src}`);
  const o = { mode: a.mode || 'lift', max: parseInt(a.max || '2400', 10), white: a.white ? parseFloat(a.white) : undefined, density: a.density ? parseFloat(a.density) : 1,
    chroma: a.chroma ? parseFloat(a.chroma) : 1, black: a.black ? parseFloat(a.black) : 0, rotate: a.rotate ? parseInt(a.rotate, 10) : 0, mono: !!a.mono, ink: a.ink || undefined, despeckle: a.despeckle ? parseFloat(a.despeckle) : 0, trim: !!a.trim, tol: a.tol ? parseFloat(a.tol) : undefined, box: a.box ? a.box.split(',').map(parseFloat) : null };
  const r = await withOps((page, srv) => page.evaluate(([u, oo]) => Ops.plate(u, oo), [srv.file(src), o]));
  writeB64(a.out, r.b64);
  console.log(`plate ${a.out} (${r.w} x ${r.h}, ${o.mode}${r.paper ? `, its paper was rgb(${r.paper.map(Math.round).join(',')})` : ''}${o.trim ? `, trimmed to ${r.box.join(',')}` : ''})`);
}
async function cmdSheet(a) {
  if (!a._.length || !a.out) fail('usage: print.mjs sheet <image>... --out sheet.jpg [--cols 4] [--width 420] [--no-labels]');
  const b64 = await withOps((page, srv) => page.evaluate(([items, o]) => Ops.sheet(items, o),
    [a._.map((f) => ({ url: srv.file(f), label: path.basename(f).replace(/\.[a-z]+$/i, '') })), { cols: parseInt(a.cols || '4', 10), width: parseInt(a.width || '420', 10), labels: !a['no-labels'], bg: a.bg }]));
  writeB64(a.out, b64); console.log(`sheet ${a.out} (${a._.length} images)`);
}
// Where a working image goes by default: beside the source, except that pic/ holds only the pictures a piece uses,
// so a grid or a look of a file in pic/ goes to the piece's work/ folder. A zoomed grid names its box, so a second
// zoom does not overwrite the first.
function workOut(src, suffix) {
  const dir = path.dirname(src), base = path.basename(src).replace(/\.(png|jpe?g)$/i, '');
  const outDir = path.basename(dir) === 'pic' ? path.join(path.dirname(dir), 'work') : dir;
  fs.mkdirSync(outDir, { recursive: true });
  return path.join(outDir, `${base}${suffix}`);
}
async function cmdLook(a) {
  const src = a._[0]; if (!src) fail('usage: print.mjs look <image> [--box x,y,w,h] [--out f.jpg] [--width 1400]   (a region of a render or a picture, enlarged, to check edges and small type; box in fractions of the image)');
  const out = a.out || workOut(src, a.box ? `-look-${a.box.split(',').map((v) => Math.round(parseFloat(v) * 100)).join('-')}.jpg` : '-look.jpg');
  const r = await withOps((page, srv) => page.evaluate(([u, o]) => Ops.grid(u, o), [srv.file(src), { plain: true, width: parseInt(a.width || '1400', 10), box: a.box ? a.box.split(',').map(parseFloat) : null }]));
  writeB64(out, r.b64); console.log(`look ${out}`);
}
async function cmdGrid(a) {
  const src = a._[0]; if (!src) fail('usage: print.mjs grid <image> [--out f.jpg] [--box x,y,w,h] [--rotate 90|180|270] [--n 10] [--width 1400]');
  const out = a.out || workOut(src, a.box ? `-grid-${a.box.split(',').map((v) => Math.round(parseFloat(v) * 100)).join('-')}.jpg` : '-grid.jpg');
  const r = await withOps((page, srv) => page.evaluate(([u, o]) => Ops.grid(u, o), [srv.file(src), { n: parseInt(a.n || '10', 10), width: parseInt(a.width || '1400', 10), box: a.box ? a.box.split(',').map(parseFloat) : null, rotate: a.rotate ? parseInt(a.rotate, 10) : 0 }]));
  writeB64(out, r.b64); console.log(`grid ${out} (the picture is ${r.w} x ${r.h}; the labels are fractions of the whole picture: read a point as "x y" for data-focus, a region as x,y,w,h for --box. For a small detail, run grid again with --box round it.)`);
}
async function cmdErase(a) {
  const src = a._[0]; if (!src || (!a.box && !a.poly)) fail('usage: print.mjs erase <plate.png> [--box "x,y,w,h;x,y,w,h"] [--poly "x,y x,y x,y;x,y x,y x,y"] [--out f.png] [--feather 0.006]   (fractions of the image, read off grid)');
  const boxes = (a.box || '').split(';').map((s) => s.split(',').map(parseFloat)).filter((v) => v.length === 4 && v.every((n) => !isNaN(n)));
  const polys = (a.poly || '').split(';').map((s) => s.trim().split(/\s+/).map((pt) => pt.split(',').map(parseFloat))).filter((p) => p.length >= 3 && p.every((pt) => pt.length === 2 && pt.every((n) => !isNaN(n))));
  if (!boxes.length && !polys.length) fail('give --box x,y,w,h (several separated by ;) or --poly "x,y x,y x,y" (three or more points; several polygons separated by ;)');
  const out = a.out || src;
  const r = await withOps((page, srv) => page.evaluate(([u, bx, pl, f]) => Ops.erase(u, bx, pl, f), [srv.file(src), boxes, polys, a.feather ? parseFloat(a.feather) : undefined]));
  writeB64(out, r.b64); console.log(`erased ${boxes.length + polys.length} region(s) to paper in ${out}`);
}
async function cmdPalette(a) {
  const src = a._[0]; if (!src) fail('usage: print.mjs palette <image> [--k 6] [--box x,y,w,h]');
  const cols = await withOps((page, srv) => page.evaluate(([u, o]) => Ops.palette(u, o), [srv.file(src), { k: parseInt(a.k || '6', 10), box: a.box ? a.box.split(',').map(parseFloat) : null }]));
  console.log('the picture\'s colours, most chromatic first (paper-white left out):');
  for (const c of cols) console.log(`  ${c.hex}  oklch(${c.L.toFixed(3)} ${c.C.toFixed(3)} ${c.h.toFixed(0)})  ${(c.share * 100).toFixed(0)}% of the art`);
}
async function cmdPhone(a) {
  const src = a._[0]; if (!src) fail('usage: print.mjs phone <image> [--out f.png] [--width 780]');
  const out = a.out || src.replace(/\.(png|jpe?g)$/i, '-phone.png');
  const b64 = await withOps(async (page, srv) => { const u = srv.file(src); const [w] = await page.evaluate((x) => Ops.size(x), u); return page.evaluate(([x, ww]) => Ops.resize(x, ww), [u, a.width ? parseInt(a.width, 10) : Math.round((w / (w > 1500 ? 2 : 1)) * PHONE)]); });
  writeB64(out, b64); console.log(`phone ${out}`);
}

/* ---- refs and the blind check ---- */
const REFS = readJSON(path.join(KIT, 'refs.json'));
async function ensureRefs(out = REF_DIR) {
  fs.mkdirSync(out, { recursive: true });
  const all = [];
  for (const post of REFS.posts) {
    const names = Array.from({ length: post.count }, (_, i) => `${post.name}-${String(i + 1).padStart(2, '0')}`);
    all.push(...names);
    if (names.every((n) => fs.existsSync(path.join(out, n + '.jpg')))) continue;
    const r = await fetch(`https://cdn.syndication.twimg.com/tweet-result?id=${post.id}&lang=en&token=a`, { headers: { 'User-Agent': UA } });
    if (!r.ok) { console.error(`refs: could not read post ${post.id} (${r.status}); skipping ${post.name}`); continue; }
    const media = ((await r.json()).mediaDetails || []).map((m) => m.media_url_https);
    for (let i = 0; i < media.length && i < names.length; i++) {
      const dest = path.join(out, names[i] + '.jpg');
      if (!fs.existsSync(dest)) { try { await fetchTo(media[i] + '?name=large', dest); } catch (e) { console.error(`refs: ${names[i]}: ${e.message}`); } }
    }
  }
  return all.filter((n) => fs.existsSync(path.join(out, n + '.jpg')));
}
async function cmdRefs(a) {
  const out = a.out ? path.resolve(a.out) : REF_DIR, have = await ensureRefs(out);
  if (!have.length) fail('no references could be downloaded (X may have changed its endpoint). The skills still work; the check will only have your own pieces.');
  for (const post of REFS.posts) {
    const files = have.filter((n) => n.startsWith(post.name)).map((n) => path.join(out, n + '.jpg'));
    if (!files.length) continue;
    const sheet = path.join(out, `sheet-${post.name}.jpg`);
    if (!fs.existsSync(sheet)) await cmdSheet({ _: files, out: sheet, cols: '5', width: '380' });
  }
  console.log(`references: ${have.length} images in ${out}\nroutes: ${Object.entries(REFS.routes).map(([k, v]) => `${k} (${v.join(', ')})`).join('; ')}`);
}
async function cmdCheck(a) {
  if (!a._.length) fail('usage: print.mjs check <piece.png>... (--route botanical [--refs stamps-04,stamps-14] [--n 3] | --real a.jpg,b.jpg) [--seed N] [--out <dir>] [--width 1080]');
  // the study set's pieces for a route, and any originals named by path (a swipe file's pieces in the look)
  let refs = [];
  if (a.route || a.refs) {
    const have = await ensureRefs();
    refs = (a.refs ? a.refs.split(',') : (REFS.routes[a.route] || [])).filter((n) => have.includes(n));
    if (a.n) refs = refs.slice(0, parseInt(a.n, 10));
  }
  const real = (a.real ? a.real.split(',') : []).map((f) => path.resolve(f.trim())).filter(Boolean);
  for (const f of real) if (!fs.existsSync(f)) fail(`no such original: ${f}`);
  if (!refs.length && !real.length) console.error('check: no references or originals given; the folder will hold only your pieces');
  const id = crypto.randomBytes(4).toString('hex');
  const out = path.resolve(a.out || path.join(path.dirname(a._[0]), `blind-${id}`));
  if (fs.existsSync(out) && fs.readdirSync(out).length) fail(`${out} is not empty: give each check a new folder`);
  fs.mkdirSync(path.join(out, 'phone'), { recursive: true });
  const items = [...a._.map((f) => ({ file: path.resolve(f), who: 'ours' })), ...refs.map((n) => ({ file: path.join(REF_DIR, n + '.jpg'), who: n })),
    ...real.map((f) => ({ file: f, who: 'real' }))];
  // shuffle with --seed, or a seed from the id, so the order is random but the key can be rebuilt
  let s = a.seed !== undefined ? (parseInt(a.seed, 10) >>> 0) : parseInt(id, 16); const rnd = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
  for (let i = items.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [items[i], items[j]] = [items[j], items[i]]; }
  const width = parseInt(a.width || '1080', 10), key = {};
  await withOps(async (page, srv) => {
    for (let i = 0; i < items.length; i++) {
      const letter = String.fromCharCode(97 + i), u = srv.file(items[i].file);
      // every image goes through the same resize and the same JPEG encoder, so file type and sharpness give nothing away
      writeB64(path.join(out, `${letter}.jpg`), await page.evaluate(([x, w]) => Ops.resize(x, w, 'image/jpeg', 0.9), [u, width]));
      writeB64(path.join(out, 'phone', `${letter}.jpg`), await page.evaluate(([x, w]) => Ops.resize(x, w, 'image/jpeg', 0.9), [u, Math.round(width * PHONE)]));
      key[letter] = items[i].who === 'ours' || items[i].who === 'real' ? `${items[i].who}: ${items[i].file}` : items[i].who;
    }
    const tiles = items.map((_, i) => ({ url: srv.file(path.join(out, `${String.fromCharCode(97 + i)}.jpg`)), label: String.fromCharCode(97 + i) }));
    writeB64(path.join(out, 'sheet.jpg'), await page.evaluate(([t, o]) => Ops.sheet(t, o), [tiles, { cols: Math.min(4, tiles.length), width: 520 }]));
  });
  // the key lives nowhere near the folder a critic is pointed at
  const keyFile = a.key ? path.resolve(a.key) : path.join(CACHE, 'keys', `${path.basename(out)}-${id}.json`);
  fs.mkdirSync(path.dirname(keyFile), { recursive: true });
  fs.writeFileSync(keyFile, JSON.stringify(key, null, 1) + '\n');
  console.log(`blind folder: ${out}\n  ${items.length} images a.jpg..${String.fromCharCode(96 + items.length)}.jpg at ${width} px, phone/ at ${Math.round(width * PHONE)} px, sheet.jpg\nkey (keep it from the critic): ${keyFile}`);
}

function cmdSource(argv) {
  const r = spawnSync(process.execPath, [path.join(KIT, 'source.mjs'), ...argv], { stdio: 'inherit' });
  process.exit(r.status ?? 1);
}

const [cmd, ...rest] = process.argv.slice(2);
if (cmd === 'source') cmdSource(rest);          // its own flags: hand the arguments over untouched
const a = parse(rest, ['steps', 'layers', 'jpg', 'mono', 'trim', 'no-labels']);
if (cmd === 'new') cmdNew(a);
else if (cmd === 'fonts') { const keys = a._.length ? a._ : LATIN; await ensureFonts(keys); console.log(`fonts ready in ${FONT_DIR}: ${keys.join(', ')}`); }
else if (cmd === 'render') await cmdRender(a);
else if (cmd === 'house') cmdHouse(a);
else if (cmd === 'plate') await cmdPlate(a);
else if (cmd === 'sheet') await cmdSheet(a);
else if (cmd === 'phone') await cmdPhone(a);
else if (cmd === 'grid') await cmdGrid(a);
else if (cmd === 'look') await cmdLook(a);
else if (cmd === 'palette') await cmdPalette(a);
else if (cmd === 'erase') await cmdErase(a);
else if (cmd === 'refs') await cmdRefs(a);
else if (cmd === 'check') await cmdCheck(a);
else { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('*/')[0].replace(/^#!.*\n\/\* ?/, '')); process.exit(cmd ? 1 : 0); }
