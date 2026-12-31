#!/usr/bin/env node
/* Checks Japanese before it goes on a piece. Nothing here translates: it only looks up what already exists.

     node ja.mjs wiki "The Horse in Motion"     the subject's own title on Japanese Wikipedia (or "none")
     node ja.mjs word 真空管                      a word in the Jisho dictionary: reading, meanings, whether it is common
     node ja.mjs date 1878-06-19                 a date the Japanese way: 1878年6月19日 (also 1878-06, 1878)

   Exit code 0 when the thing was found, 1 when it was not: no Japanese goes on the piece from a lookup that failed. */
const UA = { 'User-Agent': 'print-kit/1.0' };
const [cmd, ...rest] = process.argv.slice(2);
const arg = rest.join(' ').trim();
const fail = (m) => { console.error(m); process.exit(1); };
const get = async (url) => {
  const r = await fetch(url, { headers: UA, signal: AbortSignal.timeout(20000) });
  if (!r.ok) fail(`error: ${r.status} from ${new URL(url).host}`);
  return r.json();
};

if (!cmd || !arg) fail('usage: node ja.mjs wiki "<English Wikipedia title>" | word <Japanese word> | date YYYY[-MM[-DD]]');

if (cmd === 'wiki') {
  const j = await get(`https://en.wikipedia.org/w/api.php?action=query&prop=langlinks&lllang=ja&redirects=1&format=json&titles=${encodeURIComponent(arg)}`);
  const page = Object.values(j.query?.pages || {})[0];
  if (!page || page.missing !== undefined) fail(`none: English Wikipedia has no article called "${arg}". Try its exact title.`);
  const ja = page.langlinks?.[0]?.['*'];
  if (!ja) fail(`none: "${page.title}" has no Japanese article. Do not invent a name: use a dictionary word (ja.mjs word) or no Japanese.`);
  // "パロアルト (カリフォルニア州)": the bracket only tells namesakes apart on Wikipedia and never goes on a piece
  const clean = ja.replace(/\s*[（(].*?[)）]\s*$/, '');
  console.log(`${page.title} -> ${clean}${clean !== ja ? `   (article: ${ja})` : ''}\nhttps://ja.wikipedia.org/wiki/${encodeURIComponent(ja)}`);
} else if (cmd === 'word') {
  const j = await get(`https://jisho.org/api/v1/search/words?keyword=${encodeURIComponent(arg)}`);
  const hits = (j.data || []).filter((e) => e.japanese.some((f) => f.word === arg || f.reading === arg));
  if (!hits.length) fail(`none: "${arg}" is not a dictionary headword. Do not use it.`);
  for (const e of hits.slice(0, 3)) {
    const f = e.japanese.find((x) => x.word === arg || x.reading === arg);
    console.log(`${f.word || f.reading}  (${f.reading})  ${e.is_common ? 'common word' : 'not marked common: fine for a technical term or a name, otherwise pick a commoner word'}\n  ${e.senses.slice(0, 3).map((s) => s.english_definitions.join(', ')).join(' | ')}`);
  }
} else if (cmd === 'date') {
  const m = arg.match(/^(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?$/);
  if (!m) fail('usage: node ja.mjs date YYYY[-MM[-DD]]');
  console.log(`${m[1]}年${m[2] ? +m[2] + '月' : ''}${m[3] ? +m[3] + '日' : ''}`);
} else fail(`unknown command "${cmd}"`);
