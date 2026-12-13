# Motion blur sports poster

The motion blur sports poster look: one athlete caught mid-move, smeared by a slow shutter and graded the way a
colourist grades film, filed like equipment by a lab in small white paperwork printed into the photograph. Read it
whole before making one.

**Contents:** Goal · 1. The layout, then the document · 2. The photograph · 3. The layout's parts · 4. Type and
marks · 5. Words · 6. Render, finish, check, look · A set · Never · Deliver

## Goal

A quiet, expensive film still of an athlete caught mid-move, read twice. From across a room: one athlete in one
quiet colour, soft with movement, and one block of white (a numeral, a column or a form). From a hand's width: the
paperwork a lab would attach to a product under test, every figure plausible and in agreement with the others. The
grade comes first: it is the first thing judged, and an older version's grading looked unpleasing beside the
originals' far more tasteful one.

It is judged on a phone beside the originals it was studied from. A critic ranking them all for craft put ours ahead
of the originals on average in every round, and critics who knew the originals still told ours apart, by these, in
the order they were fixed:

- **Type laid on the photograph:** razor-sharp, flat letters on a soft, grainy picture; then, once printed in, grain
  and a speckle inside letters that the originals keep flat white.
- **A filter's grade:** the teal-and-orange split with warm-lit skin and a readable face, shadows of a second hue
  under the mids, and a flat one-colour frame with nothing of the scene's second colour left.
- **One even blur:** the same sideways smear on body, face and ground, combing every highlight into fine lines; or a
  soft haze with no streaks.
- **The wrong small voice:** a thin or narrow mono where the originals' is wide and squared, one set bold and packed
  tight, and small type set bigger and tighter than theirs, with bold labels.
- **One template:** one date on three pieces, a row of equal modules, a form ruled under every head, three pieces on
  one exact grid, and a piece that rebuilds one original's layout block for block.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/sports-micrographics/` folder (`<style>` below): `film.py` (fit, smear, grade and finish:
the photograph, and the printing of the type into it), `check.py` (measures a photograph or a finished piece against
the originals' numbers and prints a PROBLEM line for each outside them), `new.mjs` (starts a piece from a layout's
template), `sports.css` and `marks.js` (the type voices and the drawn marks), and one template per layout in
`template/`. The Python tools need Pillow and NumPy and nothing else. The photograph is in
[sports-micrographics-pictures.md](sports-micrographics-pictures.md). What every poster in the newer looks shares is
in [words-sets-checks.md](words-sets-checks.md); this page points at it where it applies, and where both give a
number, this page's wins. Every size below is a share of the sheet's width (W), or CSS px on the template's canvas,
which scale by the ratio of the widths on another sheet; there, give `film.py fit` and `check.py` the sheet's
`<print-canvas>` size as `--sheet WxH`.

## Steps

### 1. The layout, then the document

Answer "Whose facts" in words-sets-checks.md first. Then choose the layout, before any picture, from the person's
words or the sport's shape. Each layout keeps the colour world of the original it comes from, and the photograph is
asked for with the layout's ground in it. Never mix two.

```
What leads the sheet?
├── a big number, the athlete side-on in a pan          → CORNERS: the numeral in a top corner, in a sage world
├── a big number, the athlete seen from straight above  → FOOT: the numeral in a bottom corner, on a saturated
│   (a court, a sand pit)                                  ground (clay, a red runway)
├── a record read down one side (a spec, a sequence)    → COLUMN: one mono column, in one warm hue, or warm with a
│                                                          little cool
└── a form to fill (a packing slip, a waybill)          → FORM: a form on a black scrim, in a monotone on a dark
                                                           ground (night, a dark hall)
```

```bash
node <style>/new.mjs <dir> --layout corners|foot|column|form   # piece.html, style.css, style.js, pic/, out/, work/
```

Then name what the athlete is filed as, a document a lab or a warehouse would attach to a product under test (a
field-test sheet, a module's record, a status readout with its certificate, a packing slip), and write its fields in
`<dir>/notes.md` before any picture: CORNERS 30-60 words and figures, FOOT 50-80, COLUMN 100-160, FORM 90-140,
counting every word on the sheet but the numeral.

- **Data that agrees with itself:** codes in one series, a batch matching a date, a state list whose current row is
  the moment in the photograph, dimensions whose arithmetic is right (worked in the notes), and a real place's
  coordinates, looked up and never from memory, with its IATA city code. Why: the originals file the body as a
  product under test in the dry voice of a label, and critics check the sums.
- **Every date and code is the piece's own:** a day in the sport's season within the last three years, never within
  two months of today, and never a real meet's name. Why: three pieces made on one day all chose one date, and the
  judges read it as one template.
- **Never a mark that says nothing** ("POWER: 78%", a barcode of nothing, an empty list), and never a misspelt
  official line.

### 2. The photograph

Follow [sports-micrographics-pictures.md](sports-micrographics-pictures.md): the frame asked for with the layout's
ground in it, smeared along one direction of travel, graded to the numbers there. Open `pic/graded.png` at 330 px
wide before going on: the sport reads, one colour world owns the frame, no face is lit, and the body moves in streaks
you can see. If not, the fault is here and no mark will fix it.

### 3. The layout's parts

Each template is the layout's start, and the comment at its top gives every part's size. Fill each part with the
document's data or delete it.

- **CORNERS** (a sage world). A giant two-figure numeral in a top corner (Geist 750, cap 26% W, -0.03em), its ink on
  the margins and at least a third of it over the athlete (an arm, a leg, the implement), never on empty ground, the
  face or white kit. In the other top half, below the top margin (its top at 16-24% of the height) and 3% W or more
  clear of the numeral's ink, one or two small blocks: a label over 2-3 short lines; a bracketed row of 3-5 small
  drawn marks under a label. No table there. Then the sheet stays bare across its width down to a foot band, the
  bottom quarter, of three modules whose bottoms share the bottom margin: a series code with labels above and below
  it and a short hatch; a barcode about 30% W wide over its code, over a boxed notice as wide (a larger, lighter head,
  `.notice-h`, cap 1.85% W, over two smaller, firmer lines, `.notice`, cap 1.3% W: never equal bold lines); and an
  upright globe 12-17% W in brackets, with a three-line label inside them.
- **FOOT** (a saturated ground, from straight above). The numeral, set as CORNERS sets it, in a bottom corner, its
  ink on the side and bottom margins, over the legs, the implement or the athlete's shadow, never on empty ground,
  the face or white kit. In the opposite top corner one column 20% W wide, from the top margin to 55-62% of the
  height: a series-code lockup (a label, Geist 500, cap 1.6% W, +0.1em; the code, Geist 700, cap 7.4% W; a mono
  label), a ruled table (`mg-table`, 5-7 rows), a bracketed status box (a label, two mono lines, a short hatch) and a
  numbered state list with round markers (`mg-phases mode="list"`). Beside the numeral, bottoms on the bottom margin:
  a certification word (Geist 400, cap 2% W) over two mono lines and a hatch rule 17% W long; a small upright globe,
  about 10% W, with its coordinates and city code beside it. The middle of the sheet stays bare.
- **COLUMN** (one warm hue, or warm with a little cool). One mono column 20-22% W wide (`.m.heavy .add`), its edge
  8.4% W from its side, from the top margin (its first cap 5.7% W down) to the bottom margin (its last baseline 4.8% W
  up), over the darker streaked ground and the trailing body, never the face, the hands or the brightest streaks:
  white on cream streaks vanished (`check.py --column`). 35-40 lines in sections of 2-8 rows, a hairline between
  sections, values on a tab 9.6% W wide, and no two sections in a row of one kind: pairs on a tab, a counted list,
  address lines and coordinates, a two-line note, a small drawn mark, a dash. One dash or one rule under the name,
  never both. On the other side, at 40-60% of the height beside the body, its outer edge on the margin: a four-line
  slogan (Geist 600 caps, cap 1.1% W, +0.12em) over a dash 3.4% W long, then 6.2% W of air, then an outlined pill 20%
  W wide and 6.5% W tall holding a solid invented mark (a filled shape: never an outline icon, never a curve like a
  known brand's), a hairline `.divider` and a three-letter code (Geist 400, cap 1.5% W, +0.2em). No numeral.
- **FORM** (a monotone on a dark ground: night, a dark hall). A black scrim at 50%, inset 7% W at the sides and 10% W
  top and bottom, with corner brackets; the athlete large and lit, the only light through it. Inside, 3% W of
  padding, then a three-column form (`.form`, its columns at about 10, 45-50 and 78-84% W), keys then values on a
  tab, in four bands with their tops near 15, 40, 63 and 80% of the height, and every band filling all three columns:
  one-column bands left two-thirds of a panel empty. Each head (`.h`) a size smaller than its rows, with a little more
  air before them; no rule under a head, no display line, and the athlete's head in a gap between bands or columns.
  Bottom right inside the scrim: three filled pictograms (`mg-figure`, 5-7% W tall), successive phases of the move on
  one baseline, no rules between them; then a 2 px rule, a tiny caption tracked wide at the left, in the document's
  own words (`.foot-cap`), and an arrow alone at the right. No numeral.

**In every layout** 77-88% of the sheet stays bare photograph (`check.py` prints "bare"), no type crosses the face and
no two marks touch. The type runs straight over the body and the streaks, never hunting for empty dark ground. The
template is a start, not the grid: mirror the layout when the athlete travels the other way, and move each block
within its ranges to fit this photograph. Why: three pieces on one exact grid were read as copies.

**Margins.** Marks sit on all four margins and share 2-6 vertical edges, measured by their ink: top and bottom
3.3-5.7% W (FORM: its scrim, 10% W); sides 4.5-5.5% W (CORNERS, FOOT), 8.4% W on the column's side and 5.1% W on the
lockup's (COLUMN), 7% W (FORM). Why: the paperwork frames the picture like a document's own margins; marks floating
mid-sheet read as stickers.

### 4. Type and marks

- **White, set live, then printed in.** Every letter and mark is #FFFFFF, all caps, flush left, small type tracked
  +0.04 to +0.12em, and nothing is done to the type: no cut, stencil, overlap or distortion, and no CSS glow, shadow
  or tint. Step 6's `film.py finish` then prints it into the photograph: its light spreads a little past the edges
  (edges of 0.16-0.25% W), nothing round it darkens, and the letters stay flat white inside, with no grain. Why:
  razor-sharp letters on a soft photograph were the first thing every critic named; once they were printed in, grain
  and a speckle inside a numeral gave a piece away, where the originals' numerals read L 0.996-1.0.
- **The faces,** both from the kit (`<html data-fonts="geist martian-mono">`):

  | Role | Face | Size and tracking |
  | --- | --- | --- |
  | The numeral (CORNERS, FOOT) | Geist 750, sized and placed by its ink (`data-ink-h`) | cap 26% W, -0.03em |
  | Labels | Geist 600, caps | cap 1.0-2.1% W, +0.04em |
  | A series code | Geist 500 | cap 3.3% W, +0.10em (FOOT's lockup code: Geist 700, cap 7.4% W) |
  | Form caps (FORM) | Geist 600 | cap 1.1% W, heads 1.0%, +0.06em |
  | Data | Martian Mono at width 112.5%, wide and squared | cap 0.84% W, +0.06em; 500 in tables, 600 in COLUMN |

  Line pitch: lists 2.4 times the cap, a form 1.9 times. At most 6 sizes a sheet. Why the mono: a thin regular mono,
  a narrow light one and one set bold and packed tight were each caught beside the originals' wide, squared mono of
  middle weight, with air between its letters.
- **Marks:** type and boxes from `sports.css` (never `mg-kv`); marks from `marks.js` (`mg-globe` upright with
  `stroke="2"`, `mg-table`, `mg-phases`, `mg-label`, `mg-hatch`, `mg-figure`; never `mg-pose` or `mg-count`) or drawn
  SVG; the kit's `<print-barcode>` (`bar` 1 or 1.5). A meter is hatching (`mg-hatch`), never a row of square cells:
  that was caught twice. Each mark carries the document's data: a globe turned to the place in the coordinates, a
  barcode encoding the code set under it, a state list whose current row is the photograph.
- **Lines:** hairlines 0.12% W (1.25 px on the template's canvas); brackets, boxes, pills and globes 0.19% W (2 px).
- **Colour:** type and marks #FFFFFF; only COLUMN's data is additive (`.add`) and takes the photograph's hue. No
  accent is added: the one second colour is the scene's own (sports-micrographics-pictures.md).

### 5. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **Invented, and it looks it:** companies, codes and accounts are invented. No real brand's mark or name (no swoosh
  beside an invented company), no real athlete's name, no real person's face, and no real phone number, e-mail or
  bank details.
- **Spell-check every line.** One misspelt word in a line pretending to be official is the classic generated tell.
- **Small type is texture here.** The data is set at a cap of 0.84% W, as the originals set theirs (0.7-0.9% W), and
  runs straight over the photograph: this page's sizes win over words-sets-checks.md's "Small type". The kit's
  render calls it "under 1.2%"; that line stays.

### 6. Render, finish, check, look

```bash
node <kit>/print.mjs render <dir>                                                  # out/piece.png
python3 -I <style>/film.py finish <dir>/out/piece.png --out <dir>/out/finished.png
python3 -I <style>/check.py <dir>/out/finished.png                                 # COLUMN: add --column left|right
python3 -I <style>/check.py <dir>/pic/graded.png --photo                           # FORM too: the scrim halves the grade
```

1. Fix every `PROBLEM` line by the numbers it names; a `WARN` asks you to look. The kit's "under 1.2%" line stays
   (step 5).
2. Look at `out/finished.png` at phone size: the sport, the grade and one block read in three seconds. Then walk it at
   full size: the four margins, the shared edges, spelling, and every figure against the notes.
3. Walk words-sets-checks.md, "Render and check", on `out/finished.png`: in its three-second test, the answers are
   the sport, the grade and the one block (the numeral, the column or the form).

## A set

Write words-sets-checks.md's table in the notes first; its second column here is the layout and its world. No two
pieces share a layout, a world, a document, a date or a code series, and the camera moves too (side-on with light
streaking in the pan, side-on without, from straight above). Each CORNERS or FOOT sheet carries its own numeral, so a
set may hold two. What holds the set together is the grade, the white type, the margins and the two faces. Why: three
pieces dated one day were read as one template, and three on one exact grid as copies.

## Never

- **Never type laid crisp on the photograph:** always `film.py finish`. Never grain, a speckle, a tooth, a distress, a
  CSS glow or a shadow on the letters.
- **Never a lit, readable face,** and never warm-lit skin. Faces are cut by the edge, turned away, under a cap or in
  shadow.
- **Never a teal-and-orange split the scene doesn't have,** crushed shadows, shadows of a second hue, or a flat
  two-tone.
- **Never a crisp athlete on streaked ground,** a soft haze with no streaks, or fine combed lines.
- **Never a mark that says nothing,** a meter of square cells, a figure that disagrees with another, or one date or
  code on two pieces.
- **Never figures, words or marks painted by the image model:** all of them are live type and drawn marks.
- **Never a real brand's mark or name, a real athlete's name or a real person's face,** and never a source's name,
  handle, logo, words or pictures. Never give an image model a reference image.
- Never polka dots, naive design, cross-stitch, airbrush or Y2K chrome.

## Deliver

What words-sets-checks.md lists, with `out/finished.png` as the piece: the idea in one line (what the athlete is filed
as), that the photograph is generated or whose it is and its licence, the notes with every figure and its sum, and
`check.py`'s last lines.
