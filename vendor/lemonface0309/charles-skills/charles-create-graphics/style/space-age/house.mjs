#!/usr/bin/env node
/* The house check for a job of several pieces: node <skill>/style/house.mjs <dir> <dir> ...
   Reads each piece.html and prints its house: the press, the wordmark's face and finish, the facts block's form, the
   small type's face, and the habits judges have named as a template (a short dash over a block, lines dimmed to grey
   after a bright first one, "FRAME" spelled out before a number). Exits 1 when two pieces share a press, a wordmark
   finish or a facts form, or when any piece carries one of those habits. Why: a judge who sees two pieces made on one
   house calls the second "from a template", however good each is (space-age.md, "The press"). */
import fs from 'node:fs';
import path from 'node:path';

const dirs = process.argv.slice(2).filter((a) => !a.startsWith('--'));
if (dirs.length < 1) { console.error('usage: house.mjs <piece dir> [<piece dir> ...]'); process.exit(1); }

const read = (d) => {
  const f = fs.existsSync(path.join(d, 'piece.html')) ? path.join(d, 'piece.html') : d;
  const html = fs.readFileSync(f, 'utf8');
  const body = html.slice(html.indexOf('<body')).replace(/<!--[\s\S]*?-->/g, '');
  const style = (html.match(/<style>([\s\S]*?)<\/style>/) || [, ''])[1];
  const press = (html.match(/data-press="([^"]+)"/) || [, '(none)'])[1];
  const h1 = (body.match(/<h1[^>]*class="([^"]*)"/) || [, ''])[1].split(/\s+/);
  const finish = h1.find((c) => c.startsWith('finish-')) || (h1.some((c) => /^ink-(knock|solid)$/.test(c)) ? 'finish-worn' : h1.includes('ink-press') ? 'ink-press' : 'plain');
  const face = ['grot-w', 'grot-x', 'grot', 'quote', 'mono', 'serif', 'word'].find((c) => h1.includes(c)) || '?';
  const forms = ['caption', 'bill', 'tty'].filter((c) => new RegExp(`class="[^"]*\\b${c}\\b`).test(body));
  const facts = forms.length ? forms.join('+') : (/class="[^"]*\bmono\b/.test(body) ? 'mono block' : '(none)');
  const smalls = ['sm-offset', 'sm-letterpress', 'sm-teletype', 'caption', 'bill', 'tty', 'mono'].filter((c) => new RegExp(`class="[^"]*\\b${c}\\b`).test(body));
  const habits = [];
  if (/class="[^"]*\brule\b/.test(body)) habits.push('a short dash over a block (.rule)');
  if (/class="[^"]*\bgrey\b/.test(body) || /\.grey\s*\{[^}]*opacity/.test(style)) habits.push('lines dimmed to grey after a bright first one');
  if (/>\s*Frame\s+[A-Z0-9]/i.test(body)) habits.push('"Frame" spelled out before the photograph\'s number');
  return { dir: d, press, face, finish, facts, small: smalls.join(' ') || '?', habits };
};

const rows = dirs.map(read);
let bad = 0;
for (const r of rows) {
  console.log(`${path.basename(r.dir)}: press ${r.press} · wordmark ${r.face} ${r.finish} · facts ${r.facts} · small ${r.small}`);
  if (r.press === '(none)') { console.log(`  PROBLEM no data-press on <html>: start the piece with new.mjs --press`); bad++; }
  for (const h of r.habits) { console.log(`  PROBLEM ${h}: judges named it as the template's mark. Use the press's own form instead.`); bad++; }
}
for (let i = 0; i < rows.length; i++) for (let j = i + 1; j < rows.length; j++) {
  const a = rows[i], b = rows[j], same = [];
  if (a.press === b.press && a.press !== '(none)') same.push(`the ${a.press} press`);
  if (a.finish === b.finish) same.push(`the wordmark finish (${a.finish})`);
  if (a.facts === b.facts && a.facts !== '(none)') same.push(`the facts form (${a.facts})`);
  if (same.length) { console.log(`PROBLEM ${path.basename(a.dir)} and ${path.basename(b.dir)} share ${same.join(', ')}: a judge who sees both calls the second a template. Give one of them another press.`); bad++; }
}
if (!bad) console.log(rows.length > 1 ? `ok: ${rows.length} pieces, ${rows.length} houses` : 'ok');
process.exit(bad ? 1 : 0);
