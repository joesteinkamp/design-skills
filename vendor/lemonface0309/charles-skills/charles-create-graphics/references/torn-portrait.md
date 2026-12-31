# Torn paper poster

The torn paper poster look: one face, large and close, torn through the eyes and put back wrong, so the viewer looks
twice. One photograph, one break, real paper at every tear (its grey core, its shadow), and the title in one deep ink
laid into the damage. Read it whole before making one.

**Contents:** Goal · 1. The subject and the idea · 2. The picture · 3. The ground and the base · 4. The break ·
5. The ink · 6. The title · 7. Small type and words · 8. Render, check, measure · A set · Never · Deliver

## Goal

A poster a film, a festival, a book or a release could have put up: one face nearly filling the sheet, broken along
one line through the eyes, the pieces put back visibly wrong, the break shown as real torn paper, and the type laid
into the damage. It is judged on a phone beside real torn-portrait posters (a festival poster with a strip of giant
eyes laid across the face, a film poster's two faces torn apart over green paper, a book cover torn open across the
mouth to show its title), and blind critics marked copies down in five ways:

- **The rim.** The same bright, even deckle on every edge of a strip, flat and shadowless, gave every copy away in
  two rounds, with plumb band ends and a split torn straight. Real torn paper shows a grey core on one edge, swinging
  in width, and lies on what is below it with a contact shadow.
- **A crack, not a collage.** A strip laid back at about the same size reads as a crack in the print; a blurred half
  reads as a digital glow, and a plain gradient-mapped half as a digital multiply. The pieces must be visibly wrong:
  larger, turned, in another print, or pulled apart.
- **A clean picture.** Faces printed grey (their lit tones at L 0.67 to 0.76) read as studio portraits, and a clean,
  soft-lit modern headshot with grain laid on top reads as generated. The set's faces are film stills, period
  prints, editorial shoots and flash snapshots, printed high-key with their film left in.
- **A flyer's layout.** A title in its own band or fitted margin to margin, a lower third of plain sweater, and a
  billing block of tracked capitals with bold names in two columns read as a template.
- **Invented details.** Ornate or double-barrelled names and next year's dates read as generated.

On the best tested sheets critics still caught: small type set on a busy ground (a split's dot-screened half, hair);
an eye strip whose enlarged eyes were as soft as a digital enlargement and carried the base's grain, its lower edge a
grey seam; torn bands lined up so the face stayed whole, the ink sheet's ends cut ruler-straight; and a near-straight,
even split, a perfect dot grid and a near-RGB blue sheet.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/torn-portrait/` folder (`<style>` below): `torn-portrait.css` (the paper, the black, the inks as
variables and the type voices), `tear.py` (python3 with Pillow and NumPy: it tears or cuts one piece of the collage
from the photograph, with its core, shadow, print treatment and grain, and prints the piece's `<img>` line;
`python3 -I <style>/tear.py -h` explains every option) and `template/poster.html` (the layer order). The largest word
is fitted by the kit's `lib/fit.js`. The picture is chosen and made by [torn-portrait-pictures.md](torn-portrait-pictures.md).
What every poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at
it where it applies. Sizes are shares of the sheet's width (W) or height (H); a size in px is CSS px on the
template's canvas.

## Steps

### 1. The subject and the idea

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/torn-portrait.css <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first: the title, the date, the place, the names. Then ask what the
subject splits into, and let the break say it. Pick the device from the idea, never from what looks good:

```
What does the subject split into?
├── a look or a moment (a glance, a witness, a blink)        → A, the eye strip: the eyes loom in a strip of the
│                                                               same photograph laid back larger
├── damage or a quarrel (a fight, a break, a fall)           → B, torn bands, pulled out of line, or C with the two
│                                                               halves parted over the ink sheet
├── two selves (stage and street, then and now, a double)    → C, the split: one tear down the face, the halves in
│                                                               register in two prints
└── old against new (a new voice, a hidden truth)            → B with one band or a torn hole swapped for the ink
                                                                sheet, the title on it
```

The window (D) and the grid (E) are in the set too, three of 21 posters each: one clean rectangle over the eyes in
another print, or square tiles each in its own print. Use them when the idea is a second way of seeing the same face.

### 2. The picture

One photograph of one face, the kind of photograph the subject would have: torn-portrait-pictures.md. Every piece
is cut from it, so they line up.

- **One face, close.** Ear to ear it spans 40 to 90% W, its eyes sit at 0.25 to 0.45 H, and the collage covers the
  sheet: bare flat ground, the photograph's plain wall included, is 5 to 47% of it (median 22%). Why: the face is
  the whole picture; small framed shots on a ground read as a mood board.
- **One face, one device.** Never several photographs, stickers, stars or tape: that is a scrapbook fan edit.

### 3. The ground and the base

One ground a sheet, decided by the device:

| Ground | Colour | Its texture | Choose it when |
| --- | --- | --- | --- |
| Off-white paper | `#ECEDE8` | `ground-texture="card"` | by default; it shows only where the collage runs short |
| Cream or light grey | `#E7E4D9`, `#ECE9E6` | `ground-texture="card"` | a book, or a warmer or cooler print |
| The ink sheet | one ink from step 5 | `tear.py sheet` (step 5) | the device reveals a sheet: a swapped band, a torn hole, halves parted |
| Black | `#0B0C0A`, never `#000` | `ground-texture="flat"` | a window or a grid on black |

Why `tear.py sheet` for the ink: it prints a sheet of coloured paper (a lightness ramp, clouds, and pale fibres and
dust in the ink's own tint, few and clustered); a flat CSS ground of the ink reads as a screen, not paper.

The base (A, C, D, E; in B the bands are the picture):

```bash
python3 -I <style>/tear.py piece pic/photo.png --out pic/base.png --shape full \
  --place FX,FY,AX,AY,ZOOM --white 0.82 --gamma 0.8          # add --map none to keep a colour photograph's colour
```

- The point between the eyes (FX,FY, read off the photograph) lands at AX 0.45 to 0.55, AY 0.28 to 0.38. ZOOM makes
  the face step 2's width and cuts the head at the top or the sides; a PROBLEM line means the sheet shows bare.
- Every piece of one photograph takes the same `--white` and `--gamma` (and `--black`), so the pieces print alike.
  Check the face with `tone` (step 8) before cutting the rest: when it reads under 0.83, lower `--white` 0.04 at a
  time (0.60 to 0.70 is common for a generated photograph) and set `--black 0.08` to `0.14`, so the darks stay at
  L 0.14 to 0.26 (step 8).

### 4. The break

**One break, through the eyes:** the tear, cut or window crosses the eye line or runs within 0.05 H of it (with
several tears, the one nearest the eyes). Why: the eyes are where everyone looks first.

**Put back visibly wrong,** by one of three moves, enough to read on a phone. Why: a strip at 1.05x reads as a
crack in the print, not a collage.

- the piece over the eyes is the same photograph at 1.3 to 3x, turned 3 to 21 degrees and 2 to 3% W off centre;
- in register, in another print: a dot screen of one ink on paper (period 0.8% W, as on the set's screened window
  and tiles) or colour against black and white. Never a plain gradient map or a blur: critics read them as a digital
  multiply and a digital glow;
- parted 0.5 to 47% W, or shifted 1 to 4% W, over a sheet of the ink or another picture.

tear.py prints each piece's `<img>` line; paste them into `piece.html` in the paper's order, lowest first. By device:

- **A, the eye strip:** `--shape band:TL,TR,BL,BR`, 9 to 23% H tall at its middle, its top edge rising 11 to 14
  degrees toward one side and its bottom 0 to 8 the same way; the base's FX,FY, AY 1 to 4% H higher than the base's so
  the enlarged eyes sit inside it, ZOOM 1.4 to 2 times the base's, TURN 3 to 6 (up to 21), AX 2 to 3% W off;
  `--rim top:0.7` to `1.5` (the bottom edge bare, shadowed). It runs off one or both sides, or `--ends` tears it at
  0.85 to 0.9 W.
- **B, torn bands:** one `band` per piece, all cut from one photograph and laid lowest first, each with its own
  `--out` (so its own tear). Each overlaps the one above by 0.5 to 2% H (its cored top edge, `--rim top:0.4` to
  `0.8`, lies over it) and is shifted 1 to 4% W sideways or 1.1 to 1.3x larger than its neighbours, so the face
  breaks at every tear; ends torn inside the sheet with `--ends`, staggered 2 to 30% W from the sides. At most one
  opening shows the ground: the swapped band (15 to 28% H of the ink sheet, the title on it) or a torn hole 15 to
  25% H. Never even gaps between all the bands. Or the stack: 5 to 12 strips 2 to 4% H tall over the eyes, each
  shifted 0.5 to 2% W.
- **C, the split:** `--shape split:XT,XB,left|right` laid over the whole base with the base's own `--place`, so the
  eye line, nose and mouth meet across the tear (a half placed apart reads as two faces), leaning 5 to 11 degrees
  from vertical, `--rim edge:1.2`. That half in another print: a dot screen, `--map "<the ink>,#f2f1ed" --screen
  10,45 --grain 0`, or `--map none` against mono; never a plain map. Or both halves pulled 11 to 47% W apart over the
  ink sheet, each `--rim edge:1.5`, every line of type in the gap.
- **D, the window:** `--shape rect:X0,Y0,X1,Y1`, 33 to 45% W wide, aspect 0.4 to 1.0, over the eyes, no rim, no
  shadow, holding the eyes in `--map "<ink>,#f6f6f1" --screen 10,45 --grain 0`, or in colour against a mono base, in
  register.
- **E, the grid:** one `rect` per tile, tiles 20% W square, gutters 0.4 to 2.8% W (black or the ground), the face in
  register; each tile its own `--map` or `--screen`, a few blank tiles carrying small labels, or 2 to 3 tiles
  shifted 1 to 3% W.

**Every torn edge is real paper:** never straight (a split's tear bends 2 to 4 times, about 2.5% W either way), never
an even tooth. The core shows on ONE long edge of a piece (the set's eye strip: on top, none below): grey fibrous
paper brightening to a lip a shade under white paper (228 to 233 against 242), its width swinging from almost nothing
to twice its mean (0.2 to 3.75% W) every 3 to 10% W. The other edge shows no white, only the contact shadow below;
band ends are torn, the core on one end at most. tear.py tears this way when `--rim` names one long edge; never pass
`--hair`. Why: critics caught every copy in two rounds by its rim, an even bright deckle on every edge.

**No border, keyline or drop shadow:** paper lies flat on paper. Where a piece lies over another piece or the
ground, its lower edge casts a contact shadow: the photograph below darkens 16 to 24% at the edge and is clear again
within 1% W (the set's eye strip, measured on a 1080 copy; tear.py's default on every band, split and scrap). Why:
borders and soft drop shadows make prints pinned on a board; a strip with no shadow read as a decal in two rounds.

### 5. The ink

One saturated ink a sheet (15 of the set's 21), or none: the photograph's own black and white or grade (6 of 21).
The ink takes the title and, when the device reveals a sheet, that sheet: `python3 -I <style>/tear.py sheet --ink
"<hex>" --out pic/sheet.png` prints two `<img>` lines, the sheet first on the canvas and its dust over the type
printed on the sheet, under the pieces. Why: the set's dust crosses its type, and a flat CSS ground reads as a
screen. On the ink sheet, type turns white or black. Nothing else on the sheet is saturated. Set it on the canvas:
`style="--ink: var(--red)"`. It covers 3 to 10% of the sheet as type, or 15 to 55% as a sheet.

| Ink | Hex | OKLCH |
| --- | --- | --- |
| ultramarine | `#0E11B8` | oklch(0.366 0.236 266) |
| electric blue | `#0B1BE0` | oklch(0.425 0.273 265) |
| red | `#E90A2A` | oklch(0.591 0.236 25) |
| oxblood | `#831D1E` | oklch(0.404 0.137 25) |
| green paper | `#1BB759` | oklch(0.684 0.181 150) |
| turquoise | `#44D5C6` | oklch(0.794 0.123 185) |
| lime | `#91CD1C` | oklch(0.778 0.197 128) |
| pink | `#F64B6C` | oklch(0.662 0.206 14) |
| yellow | `#D5DD15` | oklch(0.863 0.188 112) |

Paper `#ECEDE8`, cream `#E7E4D9`, grey `#ECE9E6`, black `#0B0C0A`; reversed type `#F2F1ED`. Black-and-white
photographs in 13 of 21; colour in 8, always graded (`--map none` cuts its chroma to 0.6).

### 6. The title

**The type lies on the collage, not beside it:** the largest word overlaps the photograph or a piece, crosses one of
the break's edges, or fills the gap. It spans 25 to 70% W (12 of the set's 21) or runs off a side of the sheet (4 of
21); it is fitted between the margins in only 4 of 21, and critics called that a template. The lower third carries
type above the foot (the title or its last line, a date or place line, or the information block; 20 of 21), never
only clothing over a billing block. Why: a title in its own band is a flyer, and a lower third of sweater is dead.

Its size: a giant word, cap 18 to 31% W, for a one-word title; a title, cap 6 to 13% W, for more. Its relation to
the break, decided by the idea and varied across a set:

- **woven:** the word passes under a piece whose torn edge runs along it, so every letter it crosses loses the same
  slice of its feet, 10 to 25% of the cap height; never its tops, where capitals keep the bars of T, E and F (a top
  slice read WHAT as WHAI), and never a nick on one letter. Or a giant word runs under a piece for whole letters and
  reads from the rest. Why: a nick reads as a mistake, a slice as paper laid over;
- **on a piece:** printed on the widest strip, clear of its tears, so it moves with the paper;
- **in the gap:** lines 30 to 93% of the gap's width, set on the ink sheet, white or black;
- **split:** the tear runs between two letters or through one;
- **across, on top:** crossing at least one torn edge, never centred in a clear box.

Type never gets its own outline, drop shadow, distortion or texture; its only damage is a piece lying over it.

The voices (classes in torn-portrait.css; `data-fonts` names only what the sheet uses):

- `.dd` the giant serif word: Bodoni Moda 800 (900 for the biggest), tracking -0.012em, leading 0.8; `.dd.book`
  520 for a book's quieter title words, `.dd.it` its italic for a small word set on a strip. Never a light hairline
  Bodoni.
- `.cg` condensed grotesk capitals: Archivo width 62%, 800, tracking 0. `.an` Anton for one word 25 to 31% W tall.
- `.hg` heavy grotesk capitals: Archivo 900, tracking 0.08em; `.hg.wide` width 125% for an extended title.
- `.geo` geometric capitals tracked 0.3 to 0.75em: Jost 500, a title as one airy line (cap 7 to 11% W).
- `.sm` small capitals: Archivo width 87.5%, 600, 24 to 40 px, tracking 0.035em; `.sm.serif` Newsreader italic.
- Size the largest word with the kit's fit.js (`class="fit" data-x data-w data-y data-track="<the class's
  tracking>"`) to the width above: data-w 25 to 70% W (310 to 870), or wider than the sheet; never the measure
  between the margins.

### 7. Small type and words

words-sets-checks.md, "Words" and "Small type", hold for every line. This look's own:

- **True information only:** dates, place, edition, price, credits. Capitals 1.2 to 2.3% W, flush left or right in
  the top corners, or one column at a 2.8 to 4.3% W margin.
- **A film's credits** (all six of the set's film posters): one block in `.cg`, cap 0.6 to 1% W, tracking 0, one
  weight, centred at the foot or one narrow column at a side. Never justified across the sheet, in two columns,
  tracked or with bold names: critics called that a template.
- **Invented names are common where the piece is set** (Anna Weber, Tom Hale), never double-barrelled or ornate;
  dates are a day and a month, with no year. Why: critics took both as generated.
- **The ink only on paper, the ink sheet or a flat dark,** at contrast 4.5:1 or more (3:1 from cap 2% W); over the
  photograph, black or reversed white.
- **4 to 8 sizes in all,** the largest cap 4 to 30 times the smallest.

### 8. Render, check, measure

```bash
node <kit>/print.mjs render <dir>
python3 -I <style>/tear.py tone <dir>/out/piece.png --box X0,Y0,X1,Y1     # over the face, brows to chin
```

1. `print.mjs` flags what this look does on purpose: a film's credits at step 7's cap 0.6 to 1% W (the kit's poster
   floor is 1.2%), more than six type sizes (step 7 allows eight), and its note on type over the picture, which says
   to move other blocks off it (step 6 lays the type on the collage). Fix every other `PROBLEM` line.
2. **A high-key, soft print:** over the face the lit tones (90th percentile of L) read 0.83 to 0.94 (all six
   originals measured; copies at 0.67 to 0.76 read as grey studio portraits), and pores and single hairs don't
   resolve at 1080 wide. tear.py's defaults (`--soft 0.06`, `--grain 7`) give the softness and the grain; under 0.83,
   step 3's last point. Why: the set's faces are printed matter, their film left in.
3. **Texture, per surface:** photographic pieces carry tear.py's film grain (sigma 7, clumping 0.5, strongest in the
   mid-tones) and softness; a dot-screened or flat piece carries none. The core, the shadow and the type stay clean.
   No `<print-grain>` over the sheet.
4. **Light:** the photograph's own, from the upper left, printed high-key, darks at L 0.14 to 0.26, never `#000` or
   `#fff` (tear.py holds both off). The core is a shade under white paper and glows nowhere; shadows fall down.
5. At 390 wide the break reads as put back wrong, an in-register face meets across its tears, and a strip's lower
   edge shows its shadow, not white (where tear.py crossed the core over to it, tear the strip again with another
   `--seed`). At 2x each core varies along its tear with no repeating tooth, and every band end is torn.
6. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the face, what was done to it, and the title.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the device, the ink (or none) and
the title's relation to the break. No two sheets share a device, and the relation changes from sheet to sheet. What
holds the set together is one face a sheet, real torn paper, one deep ink and the same type voices. Why: none of the
five devices is more right than another, and three sheets on one device read as one template filled three times.

## Never

- **Never several framed photographs** with white borders and drop shadows on a coloured ground: one photograph,
  torn.
- **Never a scrapbook:** many photographs, stickers, stars or tape. One face, one device.
- **Never a real person's face or name,** or anyone's masthead, logo, handle or watermark.
- **Never a reference poster, or any crop of one, given to an image model.**

## Deliver

What words-sets-checks.md lists, with the device and the idea in one line (what the subject splits into, and how
the break says it), the `tone` reading over the face, and which picture is generated (generated-pictures.md).
