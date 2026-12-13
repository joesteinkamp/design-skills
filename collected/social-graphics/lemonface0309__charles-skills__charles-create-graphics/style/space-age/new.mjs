#!/usr/bin/env node
/* Starts a space-age piece on one press:
     node <skill>/style/new.mjs <dir> --format dark-poster|paper-stamp|slit-stamp --press offset|letterpress|teletype
   Writes <dir>/piece.html from the template with the press's own parts in it (the wordmark's face and finish, the
   facts block's form, the small type's face), the style's files beside it (style.css, style.js, and fonts/ for
   TELETYPE), and makes <dir>/pic and <dir>/out. The press is decided in space-age.md, "The press"; in a job of several
   pieces, no two share one (style/house.mjs checks). */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (k) => { const i = args.indexOf(`--${k}`); if (i >= 0) return args[i + 1]; const a = args.find((x) => x.startsWith(`--${k}=`)); return a ? a.slice(k.length + 3) : null; };
const dir = args.find((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--') && !args[i - 1].includes('=')));
const format = opt('format') || 'dark-poster';
const press = opt('press');
const formats = fs.readdirSync(path.join(HERE, 'template')).filter((f) => f.endsWith('.html')).map((f) => f.replace('.html', ''));
const PRESSES = ['offset', 'letterpress', 'teletype'];
if (!dir || !formats.includes(format) || !PRESSES.includes(press)) {
  console.error(`usage: new.mjs <dir> --format ${formats.join('|')} --press ${PRESSES.join('|')}\n(the press comes from space-age.md, "The press": decide it before you start)`);
  process.exit(1);
}
if (fs.existsSync(path.join(dir, 'piece.html'))) { console.error(`error: ${path.join(dir, 'piece.html')} already exists`); process.exit(1); }

const dark = format === 'dark-poster';
// small type takes the press's own ink at its scale: LETTERPRESS worn, TELETYPE struck, OFFSET the plain small ink
const small = { letterpress: `finish-worn-small${dark ? '' : ' on-paper'}`, teletype: `finish-typed-small${dark ? '' : ' on-paper'}` }[press] || (dark ? 'ink-knock-small' : 'ink');
const paper = dark ? '' : ' on-paper';

// Each press's parts. Placeholder words are in the record's form: replace every one with a fact from step 1.
const P = {
  offset: {
    finish: 'finish-clean', face: 'grot-w', small: 'sm-offset',
    wordmark: `<h1 class="title grot-w finish-clean${paper}" data-fit="574" data-step="3"><span class="line">Name</span></h1>`,
    facts: `<p class="facts caption ${small}" data-step="4">One or two sentences written for this sheet from the record, the idea in the first. <span class="id">S00-00000 · 1 January 1970</span></p>`,
  },
  letterpress: {
    finish: 'finish-worn', face: 'grot-x', small: 'sm-letterpress',
    wordmark: `<h1 class="title grot-x finish-worn${paper}" data-fit="574" data-step="3"><span class="line">Name</span></h1>`,
    facts: `<div class="facts bill ${small}" data-step="4">
      <div class="row"><span>What happened</span><span class="fig">00:00</span></div>
      <div class="row"><span>Where, the date</span><span class="fig">000 km</span></div>
      <div class="row"><span>Who</span><span class="fig">S00-00000</span></div>
    </div>`,
  },
  teletype: {
    finish: 'finish-typed', face: 'quote', small: 'sm-teletype',
    wordmark: `<h1 class="title quote finish-typed${paper}" data-fit="574" data-fit-mode="rag" data-step="3"><span class="line">The words said,</span><span class="line">two or three</span><span class="line">to a line.</span></h1>`,
    facts: `<div class="facts tty ${small}" data-step="4">
      <div class="say"><span>000:00:00</span><span>The event, as the log names it. S00-00000</span></div>
      <div class="say"><span>000:00:00</span><span><span class="who">Name</span> who said the words, and where</span></div>
    </div>`,
  },
}[press];

let html = fs.readFileSync(path.join(HERE, 'template', `${format}.html`), 'utf8');
html = html.replace('<html lang="en"', `<html lang="en" data-press="${press}"`)
  .replace('<!--WORDMARK-->', P.wordmark)
  .replace('<!--FACTS-->', P.facts)
  .replaceAll('FINISH', P.finish)
  .replaceAll('VFACE', press === 'teletype' ? 'quote' : 'grot-x')
  .replaceAll('FACE', P.face)
  .replaceAll('SINK', small)
  .replaceAll('SMALL', P.small);
for (const d of ['pic', 'out']) fs.mkdirSync(path.join(dir, d), { recursive: true });
fs.writeFileSync(path.join(dir, 'piece.html'), html);
fs.copyFileSync(path.join(HERE, 'space-age.css'), path.join(dir, 'style.css'));
fs.copyFileSync(path.join(HERE, 'space-age.js'), path.join(dir, 'style.js'));
if (press === 'teletype') fs.cpSync(path.join(HERE, 'fonts'), path.join(dir, 'fonts'), { recursive: true });
console.log(`made ${path.join(dir, 'piece.html')} (${format}, ${press} press), style.css, style.js${press === 'teletype' ? ', fonts/' : ''}, pic/, out/`);
console.log(`the ${press} press: wordmark ${P.face} + ${P.finish}; facts as ${{ offset: 'a caption', letterpress: 'a bill', teletype: 'a log' }[press]}; short lines .${P.small}`);
