#!/usr/bin/env node
/* Faces a fusion's lent look needs and the kit's own list (fonts.json) does not carry: 19th-century display faces,
   a space-age geometric and a square sans, and condensed numerals for a sports sheet. All SIL Open Font Licence, from
   the same pinned commit of github.com/google/fonts the kit uses. They go into the PIECE's folder, with each licence
   beside its font, so the piece renders anywhere.

     node <kit>/fusion/fonts.mjs list
     node <kit>/fusion/fonts.mjs <piece dir> <face> [<face> ...]      # writes <piece dir>/fonts/ and prints the @font-face rules

   Paste the printed rules into the piece's <style>; set type with font-family: '<Family>'. */
import fs from 'node:fs';
import path from 'node:path';

const BASE = 'https://raw.githubusercontent.com/google/fonts/5026800714d07231937d92eb4cceabf06e05d74e/ofl/';
// key: [folder, family, files, what it is, where it belongs]
const FACES = {
  'abril-fatface': ['abrilfatface', 'Abril Fatface', ['AbrilFatface-Regular.ttf'], 'a fat face (the 1810s Didone at poster weight)', 'display'],
  'rozha-one': ['rozhaone', 'Rozha One', ['RozhaOne-Regular.ttf'], 'a fat face, blacker and tighter', 'display'],
  'playfair': ['playfairdisplay', 'Playfair Display', ['PlayfairDisplay[wght].ttf', 'PlayfairDisplay-Italic[wght].ttf'], 'a transitional display serif with a true italic', 'display'],
  'dm-serif-display': ['dmserifdisplay', 'DM Serif Display', ['DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf'], 'a high-contrast display serif and italic', 'display'],
  'caslon-display': ['librecaslondisplay', 'Libre Caslon Display', ['LibreCaslonDisplay-Regular.ttf'], 'Caslon cut for large sizes', 'display'],
  'asset': ['asset', 'Asset', ['Asset-Regular.ttf'], 'an extra-wide fat face, the banknote and share-certificate letter', 'display'],
  'holtwood': ['holtwoodonesc', 'Holtwood One SC', ['HoltwoodOneSC-Regular.ttf'], 'an Egyptian (slab) wood type in capitals', 'display'],
  'alfa-slab': ['alfaslabone', 'Alfa Slab One', ['AlfaSlabOne-Regular.ttf'], 'a heavy Clarendon slab', 'display'],
  'oi': ['oi', 'Oi', ['Oi-Regular.ttf'], 'a Grecian fat slab at its loudest; one word at most', 'display'],
  'stint-condensed': ['stintultracondensed', 'Stint Ultra Condensed', ['StintUltraCondensed-Regular.ttf'], 'an ultra-condensed Egyptian, the tall line of a playbill', 'display'],
  'stint-expanded': ['stintultraexpanded', 'Stint Ultra Expanded', ['StintUltraExpanded-Regular.ttf'], 'an ultra-expanded Egyptian, the wide line of a playbill', 'display'],
  'bowlby': ['bowlbyonesc', 'Bowlby One SC', ['BowlbyOneSC-Regular.ttf'], 'a heavy grotesque wood type in capitals', 'display'],
  'league-gothic': ['leaguegothic', 'League Gothic', ['LeagueGothic[wdth].ttf'], 'a condensed gothic (Alternate Gothic, 1903), with a width axis', 'display'],
  'six-caps': ['sixcaps', 'Six Caps', ['SixCaps.ttf'], 'a gothic condensed as far as it goes', 'display'],
  'sancreek': ['sancreek', 'Sancreek', ['Sancreek-Regular.ttf'], 'a Tuscan (split serifs); reads as a saloon sign on its own, so pair it with a plain face', 'display'],
  'rye': ['rye', 'Rye', ['Rye-Regular.ttf'], 'a French Clarendon; the same warning', 'display'],
  'vast-shadow': ['vastshadow', 'Vast Shadow', ['VastShadow-Regular.ttf'], 'a slab with a drawn shade', 'display'],
  'diplomata': ['diplomata', 'Diplomata', ['Diplomata-Regular.ttf'], 'an extra-wide engraved Didone', 'display'],
  'fell-double-pica': ['imfelldoublepica', 'IM Fell Double Pica', ['IMFELLDoublePica-Regular.ttf', 'IMFELLDoublePica-Italic.ttf'], 'the Fell types at display size, with their worn edges', 'display'],
  'fell-french-canon': ['imfellfrenchcanon', 'IM Fell French Canon', ['IMFeFCrm28P.ttf', 'IMFeFCit28P.ttf'], 'the Fell types at their largest', 'display'],
  'fraktur': ['unifrakturmaguntia', 'UnifrakturMaguntia', ['UnifrakturMaguntia-Book.ttf'], 'a blackletter, for one line of a specimen stack', 'display'],
  'jost': ['jost', 'Jost', ['Jost[wght].ttf', 'Jost-Italic[wght].ttf'], 'a geometric sans in the manner of the 1920s German ones, the letter of Apollo-era plaques and manuals', 'space age'],
  'michroma': ['michroma', 'Michroma', ['Michroma-Regular.ttf'], 'a square extended sans, the letter of 1960s instrument panels', 'space age, instruments'],
  'plex-mono': ['ibmplexmono', 'IBM Plex Mono', ['IBMPlexMono-Regular.ttf', 'IBMPlexMono-Medium.ttf', 'IBMPlexMono-SemiBold.ttf'], 'a mono with an engineering drawing behind it', 'instruments'],
  'barlow-condensed': ['barlowcondensed', 'Barlow Condensed', ['BarlowCondensed-Medium.ttf', 'BarlowCondensed-SemiBold.ttf', 'BarlowCondensed-Black.ttf'], 'a condensed grotesk from road signs: bib and lane numerals', 'sports'],
  'big-shoulders': ['bigshouldersdisplay', 'Big Shoulders Display', ['BigShouldersDisplay[wght].ttf'], 'a tall condensed gothic with a weight axis: jersey numerals', 'sports'],
  'noto-serif-jp': ['notoserifjp', 'Noto Serif JP', ['NotoSerifJP[wght].ttf'], 'a Japanese mincho with a weight axis', 'Japanese'],
};

const [, , first, ...rest] = process.argv;
if (!first || first === 'list') {
  for (const [k, [, fam, , what, where]] of Object.entries(FACES)) console.log(`${k.padEnd(18)} ${fam.padEnd(24)} ${where.padEnd(22)} ${what}`);
  process.exit(0);
}
const dir = path.join(path.resolve(first), 'fonts');
fs.mkdirSync(dir, { recursive: true });
const get = async (url, dest) => {
  if (fs.existsSync(dest) && fs.statSync(dest).size > 1000) return;
  const r = await fetch(url);
  if (!r.ok) { console.error(`error: could not fetch ${url} (${r.status})`); process.exit(1); }
  fs.writeFileSync(dest, Buffer.from(await r.arrayBuffer()));
};
let css = '';
for (const k of rest) {
  const f = FACES[k];
  if (!f) { console.error(`error: no face "${k}". Run: node fonts.mjs list`); process.exit(1); }
  const [folder, family, files] = f;
  await get(BASE + folder + '/OFL.txt', path.join(dir, `OFL-${k}.txt`));
  for (const file of files) {
    await get(BASE + folder + '/' + encodeURIComponent(file), path.join(dir, file.replace(/\[.*?\]/, '')));
    const italic = /Italic|it28P/.test(file), axis = /\[wght\]/.test(file), wm = file.match(/-(Thin|ExtraLight|Light|Regular|Medium|SemiBold|Bold|ExtraBold|Black)/);
    const w = axis ? '100 900' : ({ Thin: 100, ExtraLight: 200, Light: 300, Regular: 400, Medium: 500, SemiBold: 600, Bold: 700, ExtraBold: 800, Black: 900 }[wm?.[1]] || 400);
    css += `@font-face { font-family: '${family}'; src: url('fonts/${file.replace(/\[.*?\]/, '')}'); font-weight: ${w}; font-style: ${italic ? 'italic' : 'normal'};${/\[wdth\]/.test(file) ? ' font-stretch: 50% 100%;' : ''} font-display: block; }\n`;
  }
}
console.log(css.trim());
console.error(`fonts and their licences are in ${dir}`);
