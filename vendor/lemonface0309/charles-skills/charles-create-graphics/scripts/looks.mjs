#!/usr/bin/env node
// Writes SKILL.md's two look tables (step 2, "Look", and step 4, "Read, then make") from looks.json, between their
// marker comments (<!-- looks:step2 --> ... <!-- /looks:step2 -->, and the same for step4). Change a look in
// looks.json, never in the tables, then run this.
//
//   node scripts/looks.mjs           rewrite both tables (the first run adds the markers round them)
//   node scripts/looks.mjs --check   exit 1 if the tables differ from looks.json, a page they name isn't in
//                                    references/, or two looks share a word a person would type
//
// looks.json → "looks": one entry per look, in step 2's order (a look not in step 2 has no "says"):
//   id                 the look's id: its reference page and style folder are named after it
//   name               the look's name as it reads mid-sentence ("neo-Swiss"); the tables capitalise its first letter
//   says, subject      step 2's first two columns: the words a person uses, each item as written (quoted when it is a
//                      name people type), and the subjects that route to it (null: "none: by their words only")
//   look               step 2's third column, the look in one line
//   page               the look's reference page, step 2's "Read"
//   poster             step 4's pages for a poster, in order, the look's page first; words-sets-checks.md is a flag:
//   words_sets_checks  true when the row ends in words-sets-checks.md
//   pictures           {page, steps}: the pictures page and the steps of the look's page that send you to it, or
//                      null when step 4 names none
//   poster_lead        what is read before the look's page ("soft-focus.md's opening tree, then ")
//   stamp              step 4's pages for a stamp; a pictures page adds "and its pictures page" after the first
//   poster_text,       the cells as written, for the two rows that route without a look ("Two looks", "No look")
//   stamp_text
// "step4": the step 4 table's rows in order: an id, or a list of ids that share one row.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(fs.readFileSync(path.join(SKILL, 'looks.json'), 'utf8'));
const skillFile = path.join(SKILL, 'SKILL.md');
const check = process.argv.includes('--check');
const problems = [];

const byId = new Map(data.looks.map((l) => [l.id, l]));
const cap = (s) => s[0].toUpperCase() + s.slice(1);
const and = (xs) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs.at(-1)}`);
const steps = (n) => (n.length === 1 ? `step ${n[0]}` : `steps ${and(n)}`);

function step2Row(l) {
  return `| ${l.says.join(', ')} | ${l.subject ?? 'none: by their words only'} | ${l.look} | [${l.page}](references/${l.page}) |`;
}

function posterCell(l) {
  if (l.poster_text) return l.poster_text;
  const [first, ...rest] = l.poster;
  const lead = l.poster_lead ?? '';
  if (l.pictures) {
    const tail = [...rest, ...(l.words_sets_checks ? ['words-sets-checks.md'] : [])];
    return `${lead}${first}, which sends you to ${l.pictures.page} at ${steps(l.pictures.steps)}${tail.length ? `, and ${tail.join(', ')}` : ''}`;
  }
  return `${lead}${l.poster.join(', ')}${l.words_sets_checks ? ' and words-sets-checks.md' : ''}`;
}

function stampCell(l) {
  if (l.stamp_text) return l.stamp_text;
  const [first, ...rest] = l.stamp;
  return [l.pictures ? `${first} and its pictures page` : first, ...rest].join(', ');
}

// Looks that share a row read only their own page (and words-sets-checks.md), so the row names "the look's page".
function sharedRow(ids) {
  const ls = ids.map((id) => byId.get(id));
  const names = ls.map((l) => l.name);
  const label = cap(`${names.slice(0, -1).join(', ')} or ${names.at(-1)}`);
  for (const l of ls) {
    if (l.poster.length !== 1 || l.poster_lead) problems.push(`${l.id} shares a step 4 row, so it can read no page for a poster but its own and words-sets-checks.md`);
    if (JSON.stringify(l.stamp.slice(1)) !== JSON.stringify(ls[0].stamp.slice(1))) problems.push(`${l.id} shares a step 4 row, so its stamp pages must match ${ls[0].id}'s`);
  }
  const wsc = ls.every((l) => l.words_sets_checks);
  if (!wsc && ls.some((l) => l.words_sets_checks)) problems.push(`${ids.join(', ')} share a step 4 row, so all or none of them end in words-sets-checks.md`);
  const pics = ls.filter((l) => l.pictures);
  const poster = `the look's page${wsc ? ' and words-sets-checks.md' : ''}${pics.length ? `. The look's page sends you to its pictures page at the step that needs one (${pics.map((l) => l.name).join(', ')})` : ''}`;
  const stamp = [`the look's page${pics.length ? ' (and its pictures page, where it has one)' : ''}`, ...ls[0].stamp.slice(1)].join(', ');
  return `| ${label} | ${poster} | ${stamp} |`;
}

const step2 = ['| They say | Or the subject is | Look | Read |', '| --- | --- | --- | --- |',
  ...data.looks.filter((l) => l.says).map(step2Row)].join('\n');
const step4 = ['| Look | Poster | Stamp |', '| --- | --- | --- |',
  ...data.step4.map((row) => (Array.isArray(row) ? sharedRow(row) : `| ${cap(byId.get(row).name)} | ${posterCell(byId.get(row))} | ${stampCell(byId.get(row))} |`))].join('\n');

// Every look sits in step 4 once, and every id step 4 names is a look.
const seen = new Map();
for (const id of data.step4.flat()) {
  if (!byId.has(id)) problems.push(`step4 names ${id}, which isn't in looks`);
  seen.set(id, (seen.get(id) ?? 0) + 1);
}
for (const l of data.looks) {
  if (seen.get(l.id) !== 1) problems.push(`${l.id} is in step4 ${seen.get(l.id) ?? 0} times, not once`);
  if (data.looks.filter((x) => x.id === l.id).length > 1) problems.push(`two looks have the id ${l.id}`);
  if (l.says && !(l.look && l.page)) problems.push(`${l.id} is in step 2, so it needs look and page`);
  if (!l.poster_text && !(l.poster?.length && l.stamp?.length)) problems.push(`${l.id} needs poster and stamp pages, or poster_text and stamp_text`);
  if (l.pictures && !l.pictures.steps && !data.step4.some((r) => Array.isArray(r) && r.includes(l.id))) problems.push(`${l.id}'s pictures page needs the steps that send you to it`);
}

// Every page the tables name is in references/.
for (const page of new Set(`${step2}\n${step4}`.match(/[a-z0-9-]+\.md/g))) {
  if (!fs.existsSync(path.join(SKILL, 'references', page))) problems.push(`the tables name ${page}, which isn't in references/`);
}
for (const l of data.looks) {
  for (const p of [l.pictures?.page].filter(Boolean)) {
    if (!fs.existsSync(path.join(SKILL, 'references', p))) problems.push(`${l.id} names ${p}, which isn't in references/`);
  }
}

// No two looks share a word a person would type: an item of "says", or a look's name.
const norm = (s) => s.toLowerCase().replace(/["“”]/g, '').replace(/\s+/g, ' ').trim();
const owner = new Map();
for (const l of data.looks) {
  for (const w of new Set([...(l.says ?? []), ...(l.says ? [l.name] : [])].map(norm))) {
    if (owner.has(w) && owner.get(w) !== l.id) problems.push(`"${w}" routes to both ${owner.get(w)} and ${l.id}: narrow one look's words`);
    else owner.set(w, l.id);
  }
}

// The tables in SKILL.md.
const text = fs.readFileSync(skillFile, 'utf8');
const HEADS = { step2: '| They say | Or the subject is | Look | Read |', step4: '| Look | Poster | Stamp |' };
let out = text;
for (const [key, table] of Object.entries({ step2, step4 })) {
  const open = `<!-- looks:${key} -->`;
  const close = `<!-- /looks:${key} -->`;
  const block = `${open}\n\n${table}\n\n${close}`;
  const a = out.indexOf(open);
  const b = out.indexOf(close);
  if (a >= 0 && b > a) {
    if (out.slice(a, b + close.length) !== block) {
      if (check) problems.push(`SKILL.md's ${key} table differs from looks.json: run node scripts/looks.mjs`);
      out = out.slice(0, a) + block + out.slice(b + close.length);
    }
    continue;
  }
  if (check) { problems.push(`SKILL.md has no ${open} ... ${close} markers: run node scripts/looks.mjs`); continue; }
  const lines = out.split('\n');
  const start = lines.findIndex((line) => line === HEADS[key]);
  if (start < 0) { problems.push(`SKILL.md has no ${key} table to replace (its header: ${HEADS[key]})`); continue; }
  let end = start;
  while (end + 1 < lines.length && lines[end + 1].startsWith('|')) end++;
  lines.splice(start, end - start + 1, block);
  out = lines.join('\n');
}

for (const p of problems) console.log(`problem  ${p}`);
if (check) {
  console.log(problems.length ? `\nlooks.json: ${problems.length} problems` : `looks.json: ${data.looks.length} entries, tables match`);
  process.exit(problems.length ? 1 : 0);
}
if (problems.length) process.exit(1);
if (out !== text) { fs.writeFileSync(skillFile, out); console.log('SKILL.md: tables written from looks.json'); }
else console.log('SKILL.md: tables already match looks.json');
