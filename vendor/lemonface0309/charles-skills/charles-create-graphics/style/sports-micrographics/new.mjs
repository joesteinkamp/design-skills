#!/usr/bin/env node
/* Starts a motion blur sports poster:  node <style>/new.mjs <dir> [--layout corners|foot|column|form]
   Writes <dir>/piece.html from the layout's template (template/poster.html is CORNERS, foot.html, column.html, form.html), style.css (sports.css) and style.js (marks.js) beside it, and
   makes <dir>/pic, <dir>/out and <dir>/work. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const li = args.indexOf('--layout');
const layout = li >= 0 ? args[li + 1] : 'corners';
const dir = args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--layout');
const tpl = { corners: 'poster.html', foot: 'foot.html', column: 'column.html', form: 'form.html' }[layout];
if (!tpl) { console.error('--layout is corners, foot, column or form'); process.exit(1); }
if (!dir) { console.error('usage: new.mjs <dir>'); process.exit(1); }
if (fs.existsSync(path.join(dir, 'piece.html'))) { console.error(`error: ${path.join(dir, 'piece.html')} already exists`); process.exit(1); }
for (const d of ['pic', 'out', 'work']) fs.mkdirSync(path.join(dir, d), { recursive: true });
fs.copyFileSync(path.join(HERE, 'template', tpl), path.join(dir, 'piece.html'));
fs.copyFileSync(path.join(HERE, 'sports.css'), path.join(dir, 'style.css'));
fs.copyFileSync(path.join(HERE, 'marks.js'), path.join(dir, 'style.js'));
console.log(`made ${path.join(dir, 'piece.html')} (${layout}), style.css, style.js, pic/, out/, work/`);
