# The print kit

Renders print posters and stamps from HTML in headless Chrome. Every word is live type; picture, type, ornaments
and texture are separate layers; paper, ink and grain are generated from seeds, so the same file renders the same
pixels on any machine.

This folder is the one kit of `charles-create-graphics`: every look and both formats render with it.

**Contents:** Setup · Commands · A piece · Components · Ink · Pictures · Steps and layers · Finishes · Checks

## Setup

- Node 18+ and Google Chrome (or `CHROME_PATH`).
- `playwright-core`: `npm install` once in this folder, or run from a project that already has it.
- `python3` with Pillow, only for `source thumbs` and `source pages` (their contact sheets) and for Cleveland's
  full-size TIFFs; without it `source get` still works and takes the largest JPEG.
- Nothing else. Fonts (`fonts.json`) and the study references (`refs.json`) download on first use into
  `~/.cache/charles-print/`. A page names its faces in `<html data-fonts="archivo geist">`; a face marked `ask` in
  `fonts.json` loads only when named there. A Python tool that needs a font file reads it from that cache, after
  `print.mjs fonts <face>`.

`<kit>` below is this folder's path.

## Commands

```bash
node <kit>/print.mjs new <dir> --format stamp|stamp-foil|pair|strip|block|poster|poster-step   # piece.html, pic/, work/, out/
                             [--issue plate|engraved|gravure|diecut] [--shape portrait|landscape|square|tall|slit]
                             # --issue: how a single stamp was printed, each with its own starting page (stamp.md, "The issue")
node <kit>/print.mjs source search <provider> "<words>" [--limit 24]    # met, aic, cma, commons, rijks, nasa, loc, ia
node <kit>/print.mjs source thumbs <provider> "<words>" --out <dir>     # a contact sheet to choose from by eye
node <kit>/print.mjs source get <provider> <id> --out <dir>/pic         # full size, and a record in pic/sources.json
node <kit>/print.mjs plate <scan> --out <dir>/pic/x.png [--mode lift|cut|keep] [--rotate 90] [--box x,y,w,h] [--trim] [--mono]
                             [--white 0.9] [--black 0.3] [--density 1.1] [--chroma 1.1] [--max 2400]
                             [--ink "<css colour>"]      # the lines printed in that one ink (an ENGRAVED stamp)
                             [--despeckle 90]           # specks lying alone on the paper go; stipple in the drawing stays
node <kit>/print.mjs grid <picture> [--box x,y,w,h]                       # a labelled grid: read focal points and boxes off it
                                                                          #   (--box zooms in; labels stay whole-picture fractions)
node <kit>/print.mjs look <image> --box x,y,w,h                           # a region of a render or a picture, enlarged, to check edges
node <kit>/print.mjs erase <plate.png> --box "x,y,w,h;x,y,w,h"            # paint scan residue or a stray scrap back to paper (--out keeps the original)
node <kit>/print.mjs erase <plate.png> --poly "x,y x,y x,y x,y"           #   ...or a free shape (points round it); --feather 0.006 sets
                                                                          #   the soft edge as a share of the longest side
node <kit>/print.mjs palette <picture> [--k 6]                            # its colours in OKLCH and hex, most chromatic first
node <kit>/print.mjs render <dir> [--steps] [--layers] [--step n] [--scale 2] [--jpg]
node <kit>/print.mjs sheet <image>... --out sheet.jpg [--cols 4] [--width 420]
node <kit>/print.mjs phone <image>                                      # a 1080-wide piece as a phone shows it
node <kit>/print.mjs refs                                               # the study set, with contact sheets
node <kit>/print.mjs check <piece.png>... --route <route>               # a blind folder: yours beside the references
                             [--real a.jpg,b.jpg] [--seed 7]            #   or beside originals named by path (the key keeps each
                                                                          #   one's path); --seed fixes the order
node <kit>/print.mjs house <dir> <dir>...                               # pieces of one job: do two share one house (face, value, frame, edge)?
node <kit>/print.mjs fonts [face ...]
uv run <kit>/chrome.py --text "2000" --font "Unbounded[wght].ttf" --size 900 --out <dir>/pic/chrome.png   # chrome type as a picture (references/finishes.md, "Chrome")
```

`render` writes `out/piece.png` at 2x (a 1080 x 1350 piece comes out 2160 x 2700), `out/piece-phone.png`, and prints
`check:` lines (measurements) and `PROBLEM` lines (fix these first).

## A piece

One HTML page, one `<print-canvas>`. Sizes are CSS px on the canvas. Children are absolutely positioned: give each
`left/top/right/bottom` in the page's `<style>`.

```html
<html data-fonts="newsreader jetbrains-mono">          <!-- the faces this piece uses, from fonts.json -->
<link rel="stylesheet" href="/kit/lib/print.css">
<script src="/kit/lib/print.js"></script>
<print-canvas w="1080" h="1350" ground="#F2EADD">
  <print-stamp w="600" h="900" perf="30" paper="#F3EAD9" shadow="dark" style="left:240px;top:225px">
    <div class="picture" data-step="1"><img class="plate" src="pic/poppy.png" data-focus="0.5 0.4" data-zoom="1.6" data-at="50% 62%"></div>
    <div class="hang tl"><h1 class="serif ink" data-step="3">Field<br>poppy</h1></div>
  </print-stamp>
  <print-grain amount="0.05" data-step="6"></print-grain>
</print-canvas>
```

Paths: the piece's own files are relative (`pic/x.png`); the kit is always `/kit/...` (the renderer serves it).

`new --format stamp --shape portrait|landscape|square|tall|slit` writes a single stamp in the shape of its subject
(600 x 900, 900 x 600, 760 x 760, 680 x 850, 453 x 1056), with its keyline and picture box. In a sheet, give every
cell the same `<img data-across data-focus data-zoom data-at>` to run ONE picture through the gutters.

**Type hangs from the frame.** A `<div class="hang tl">` is a block of type hung from the frame's top left corner; `tr`,
`bl`, `br` are the other corners, `tc` and `bc` centre it on the top or bottom edge. A block keeps its reading order
and grows away from where it hangs, so moving it to another corner is one word. `--inset` on the stamp (default
56 px) is the distance from the stamp's edge to the type. `class="turn"` turns a line to read up a side.

**Giant type sits by its ink.** Load `/kit/lib/fit.js` after `print.js`, and a `<span class="fit" data-x="54"
data-w="972" data-y="206">` is sized and placed so the word's own ink starts at x, is w wide and has its cap tops at
y (`data-mid` centres a numeral on a line; `data-size` with `data-baseof="<id>"` sits a unit on its number's
baseline). A `<div class="stack">` fits several lines to one measure at one size, with square brackets drawn to cap
height. The file's first lines list every attribute. Why: at 400 px a letter's side bearing is 20 to 40 px, so type
placed by its box never meets the margin.

## Components

| Element | What it makes | Attributes (defaults) |
| --- | --- | --- |
| `<print-canvas>` | The piece | `w`, `h`; `ground` colour; `ground-texture` `card` (a faint tooth, default), `flat`, `paper`; `ground-step="2"` makes the colour arrive at that step (`ground-before` sets the tone shown until then) |
| `<print-stamp>` | Perforated paper. Its children sit on the paper and are clipped by the teeth | `w`, `h` (outer size); `perf` pitch 27; `hole` 0.58 of the pitch; `round` 0.25 (1 = wavy scallop); `corner` `tooth` or `hole`; `kind` `comb`, `serpentine` (a self-adhesive die-cut wave), `imperf` (scissor-cut); `jitter` 0.35 (pins a little off their places); `offset` "dx dy" (the printing off centre, 2 to 7 px); `paper` colour; `shadow` `soft`, `lift`, `none`, `dark`; `cols`, `rows` for a sheet; `age` 0..1 (foxing); `seed` |
| `<print-cell>` | One stamp of a sheet, placed for you in reading order | (inside a `print-stamp` with `cols`/`rows`) |
| `<print-paper>` | A block of textured paper: a poster's sheet, a label, a panel | `color`, `age`, `seed`, `specks`, `cloud`, `mottle`, `fibre` (multipliers, 1) |
| `<print-gradient>` | Two or three inks falling into each other through grain | `stops` `"0:#0b0a09, 0.55:#f2551c, 1:#eedcc8"`; `angle` 90 or `radial` `"cx,cy,r"`; `warp` 0.18; `grain` 0.14 (0.24 is a heavy spray); `coarse` 2.6 px; `fine` 0.12 |
| `<print-photo>` | A photograph as one ink | `src`; `mode` `grain`, `photocopy`, `halftone`, `duotone`, `mono`; `ink`, `ink2`; `pos`, `zoom`; `contrast`, `bright`, `black`, `white`; `grain`, `size`; `screen`, `angle`; `invert` |
| `<img class="plate">` | A scanned plate whose paper was lifted to white: multiplied into our paper | prepare it with `print.mjs plate` |
| `<print-orn>` | A drawn ornament in the current colour | `name`: `globe` (`wide`, `meridians`, `parallels`), `crosshair` (`kind` `plus`, `dot`, `ring`, `target`, `register`), `rings` (`n`), `star` (`pinch`), `moon`, `arrow` (`dir`), `brackets` (`w`), `slashes` (`n`), `dots`, `stitch`, `scale` (`w`, `ticks`), `orbit`; plus `size`, `stroke` |
| `<print-postmark>` | A cancellation: ring, type on the curve, killer waves | `text` (top of the ring), `text2` (bottom), `date` (centre; `|` breaks lines), `size` (ring diameter), `stroke` (1.5% of the size), `font-size`, `date-size`, `waves` (0 for none), `side`, `font`, `inner="0"` (no inner ring). Give it `class="ink-worn"` and a date |
| `<print-barcode>` | A Code 128 barcode that scans; with `kind="ean13"`, the retail and newsstand code with its digits under the bars | `value`, `h`, `bar`, `vertical`. For `ean13`: `value` is 12 digits (the check digit is worked out; a wrong 13th is refused), `addon` 2 digits (a periodical's issue number), `digits="0"` leaves the digits off, `font` names their face; the box is 140 modules of `bar` wide with the add-on (113 without) and `h` + 12 modules tall |
| `<print-grain>` | One grain over everything in its parent | `amount` 0.12; `size` 1.1; `blend` `soft-light` |

Type classes (`print.css`): `.serif`, `.serif-fine`, `.grot`, `.grot-x` (compressed black), `.grot-w` (wide black),
`.word` (one giant condensed word), `.mono`, `.jp`, `.jp-mincho`, `.caps`, `.vertical`, `.lining`, `.oldstyle`,
`.rule` (the dash marker), `.keyline`. Period faces: `.garamond` (EB Garamond), `.fell` and `.fell-sc` (IM Fell),
`.caslon` (Libre Caslon), `.bodoni` (Bodoni Moda), `.oldstd` (Old Standard); list them in `data-fonts`. Frames:
`.frame-double` (an engraved heavy rule and hairline), `.frame-band` (a band of ink wide enough for reversed type,
`--band`), `.frame-none`; `.tablet` (a solid block of ink carrying the value in paper colour).

A style adds its own parts without touching the kit. In a script the piece loads after `print.js`
(`<script src="style.js"></script>`, a file in the piece's folder):

```js
Print.orn.seal = (o) => `<svg ...>`;                 // then <print-orn name="seal" size="60">
Print.extend(async (P) => { /* runs once the kit's parts are loaded, before anything is built */ });
```

## Ink

Type and marks are never plain fills. Put one of these on every text and vector element:

| Class | For | What it does |
| --- | --- | --- |
| `.ink` | Small type, line ornaments | Multiplies into the paper, softens the edge by a hair, varies the density slightly |
| `.ink-press` | Big type and solid shapes | Letterpress: mottled solids, a darker rim, specks of paper |
| `.ink-worn` | An aged or photocopied solid | Heavier breakup |
| `.ink-field` | A large printed panel or band of colour | Faint mottle only: the letterpress filter turns a big field to cloud |
| `.ink-clean` | Hairlines that must stay hairlines | Multiply only |
| `.knock` (with one of the above) | Light type on a dark field | Same roughness, no multiply (light ink cannot multiply) |

`--ink` is a warm near-black. Printed black is never `#000`, and paper is never `#fff`.

## Pictures

1. **Find** a real one first: `source search` / `source thumbs`, then `source get`, which refuses anything not public
   domain or CC0 and writes the credit to `sources.json`.
2. **Prepare** a scan with `plate`. `--mode lift` divides the plate's own paper out so it can be multiplied into ours
   with no visible rectangle; `--mode cut` also gives it an alpha matte, for layering plates over each other or over a
   dark field. `--rotate 90` turns a plate that was bound sideways (before the box is applied; give `grid` the same
   `--rotate` so its fractions match), `--box` crops (fractions of the scan), `--trim` crops to the art, `--black`
   restores a faded print's darks, `--density` and `--chroma` deepen it, `--mono` is for line engravings. Then `erase`
   paints out whatever is not the subject.
3. **Place** it: `<img class="plate">` inside a clipping box, by focal point rather than pixel offsets:
   `data-focus="0.47 0.50"` (the point of the picture to hold, as fractions read off `grid`), `data-zoom="1.36"` (the
   picture's width in box widths), `data-at="48% 69%"` (where in the box that point sits). Several cut-outs that overlap go inside ONE box with
   `mix-blend-mode: multiply; isolation: isolate`, each as a plain `<img>`, so they cover each other and the group
   sinks into the paper together.

A photograph goes through `<print-photo>` instead.

## Steps and layers

Mark elements `data-step="n"`: 1 picture, 2 colour, 3 headline, 4 small type, 5 ornaments, 6 texture. `render --steps`
writes `out/piece-step-0.png` to `-step-6.png`, each showing every element up to that step in its final place, so a
tutorial can build the piece on screen. `data-layer="name"` with `render --layers` writes each layer alone on
transparency.

## Finishes

Mark the elements that take the material with `data-finish`, and tune with `data-finish-*` on the first of them.
The renderer takes the piece without them, takes them alone as a mask, and lays the material through the mask.

| Finish | The marked shapes become | Options |
| --- | --- | --- |
| `foil` | Hot-stamped foil in place of ink | holographic (`palette` `holo`): `light` "x y" (where the light strikes, canvas fractions), `reach`, `silver`, `relief` (how the drawing's forms dome), `sat`, `depth`, `gain`, `floor`; the older flat rainbow with `model` `sheet` and `angle`, `scale`. Metals: `palette` `gold`, `silver`, `copper`, `rose` |
| `chrome` | Liquid chrome reflecting a studio horizon | `swell` (px), `tint`, `horizon`, `contrast` |
| `glass` | A pane of frosted glass over what lies under it | `blur`, `frost`, `tint`, `tintAmount`, `edge` |
| `prism` | A clear prism: what lies under it splits into colours | `spread`, `bulge`, `angle`, `edge` |
| `emboss` | A blind emboss: raised paper, no ink | `depth`, `size`, `sink` |

Foil and chrome replace ink, so they work on type, line engravings and solid shapes. Glass and prism need something
under them: draw the pane as a shape (a `div` with a background colour and a clip) over the picture.

## Checks

`render` measures the piece and prints what it found: the stamp's share of the ground, teeth per side, type sizes and
families, words, pictures shown above their resolution, text off the paper, overlapping type, faces that failed to
load, pure black. For every picture on bare paper (a lifted plate or a cut-out inside a clipping box) it also prints:

- `covers N% of its frame`: how much of the frame the art fills.
- `PROBLEM ... the frame's right edge clips the art at 254, 373 px down the frame, with only 40 px of the clipped
  form hidden`: a tip cut by an edge, with how far to move the picture. An edge clears the art or cuts through its
  mass.
- `bare paper at the frame's corners, w x h px: top left 286 x 311, ...`: the largest clear rectangle hanging from
  each corner, and the clear band along each side. Hang the type there.
- `PROBLEM type sits on the picture`: a block of type over art.
- A line picture (an engraving in one ink, lines for foil) is measured by its outline, filled.
- For a full-bleed picture: `PROBLEM ... a light strip runs along the picture's left edge`: the scan's margin is in the frame.
- Three things are not judged as a subject in a frame: a whole-sheet coat marked `data-bleed` (paint that runs off the
  sheet: its edges cut nothing), a word set as a picture with the word in its `alt` (chrome type), and a vector
  picture's pixel size.
- A fitted line (`lib/fit.js`) is judged by its ink, not its line box: `PROBLEM two pieces of type overlap` means
  the letters themselves meet. A picture screened onto its sheet (`mix-blend-mode: screen`) has an edge only where
  it is lit: black adds nothing.

It reads the set type the way a critic does first. Each of these is a `PROBLEM`:

- A word twice in a row: on one line, or across a break in the same case.
- A character in no face the type's stack names, read from the font files: a system font draws it.
- Letters that collide because the line is tracked tighter than the face's own kerned spacing allows.
- Two lines of one block whose letters touch, such as a descender in the capitals below.
- A near-miss. Two blocks set on one edge (left, right or centre, read from how each is placed) whose edges miss by 2
  to 16 px at 1080 wide, both as set (their boxes) and as seen (their ink), within 10 times the larger type's size of
  each other. Or two blocks side by side, within 8 times the type's size, whose first or last baselines miss by as
  much (under 0.4 of the type's size). A fitted line's edge is its ink, where `fit.js` put it.
- A hole in justified type: a word gap over 2.5 times the face's space.

Type a look sets touching on purpose (letters, or lines set solid) carries `data-touch` on itself or an ancestor, and
its collisions are not counted. Marks (`print-postmark`, `print-orn`, `print-barcode`), turned type and vertical type
are left out.

These are `check:` lines to read:
- words not in `/usr/share/dict/words` (names, other languages and abbreviations land there too);
- a character drawn by the next face in its stack (right for Japanese beside Latin, a slip for a dash or a quote mark);
- display type, 4% of the width or larger, at the face's default spacing;
- each type colour, and the ones that are none of the piece's colour variables;
- each block's distance from its nearest trim as a share of the width, and blocks on three sides at one value.

`render` also writes `out/house.json` (the faces, the value's form, the issuer word, the frame, the imprint, the edge,
the paper and the ground). `print.mjs house <dir> <dir> ...` compares the pieces of one job and refuses two that
share four visible choices: side by side, a judge reads those as one template.

A postmark with no date or under 72% opacity is a `PROBLEM` too. Fix every `PROBLEM` before judging the piece by eye. Then look at `out/piece.png` at full size and
`out/piece-phone.png`, and build the blind folder with `check`.
