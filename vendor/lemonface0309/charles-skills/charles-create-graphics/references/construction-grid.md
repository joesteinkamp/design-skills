# Visible grid

The visible grid look: a sheet that shows the grid it was laid out on. A few big square cells drawn in lines
that run off the trim, or a fine module grid the letters are built from, and every word and picture placed by those
lines and cut by them: a working drawing you could check with a ruler, calm, architectural, a little severe. One ink
on white or pale grey paper, a greyed photograph at most. Read it whole before making one.

**Contents:** Goal · 1. Whose facts, the parts and the layout · 2. The stock and the grid · 3. The picture · 4. The
giant type · 5. Blocks and built letters · 6. Small type · 7. Words · 8. Render, read the grid check, measure · A set
· Never · Deliver

## Goal

A poster for an exhibition, a lecture, a concert season or a firm, built on its own visible grid: the grid is part
of the picture, never a table that holds the content. It is judged on a phone beside the drawn-grid posters it comes
from, by a critic who knows them. In blind rounds the first copies were given away in three ways this page answers:

- **The grid as a table.** Small text inset 15 to 25 px in its cells "like UI cards", a margin of about 105 px kept
  on every side, a block of small text in cell after cell, an even lattice over the whole sheet "like a window
  grille". The originals' parts run to the trim, and their facts sit in one or two places (steps 2 and 6).
- **Type kept clear of the lines.** A title fitted between two lines so that no rule cuts a letter. The originals'
  rules cut the title's letters wherever they fall (step 4).
- **Squares for balance.** Black squares scattered over the cells, and a bold title tracked out to fill the bays. The
  originals' blocks carry type or data, and their type is set tight (steps 4 and 5).

Three blind rounds on 6 Dec 2026 tested versions of this page, and none passed; this is round 3's, the best of them. The
critic told that some sheets were copies caught all three of ours in every round and accused none of the six
originals, and in round 3 the critic judging craft ranked ours 6th, 9th and 10th of 11 (mean 8.33 against the
originals' 5.33) and called all three generated or templated. What round 3's critics still named:

- **A drawing of scaffolding** on the structural plan: a title on plain rules above an even lattice of wide and
  narrow bays, a square on every crossing, braces that connect nothing. The originals run one grid through the whole
  sheet.
- **A font, not a build.** Built letters with one smooth rounded outline each, six lines stacked down the sheet "like
  a club flyer", the title no bigger than its date. The originals build each stroke from the cells, so joins notch
  and diagonals step, and leave half the sheet bare.
- **Everything in one half.** All the type in the top half, only photograph and grid below.
- **Seams and wedges.** Fillet stars printed over the lines so both lines show inside each star; small print wedged
  in a cell against a rule.
- **Copy nobody wrote.** A venue named by a description ("City Baths Department"), a phone number from a range kept
  for fiction, no address.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts are
in the skill's `style/construction-grid/` folder (`<style>` below): `construction-grid.css` (the two stocks, the
ink, placing by cells, the type voices), `construction-grid.js` (`<cg-grid>`, which draws the layout's lines and
crossings, type stood on a line or hung from one, built letters, and the grid check the render prints) and
`template/poster.html` (a box of parts, not a layout). The giant type is fitted by the kit's `lib/fit.js`. What every
poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it
applies, and where both give a number, this page's wins.

## Steps

### 1. Whose facts, the parts and the layout

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/construction-grid.css <style>/construction-grid.js <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/notes.md` the title (one to four short
lines), the facts, and the subject's parts. The parts decide the layout:

```
What is the subject made of?
├── one strong photograph of its own world (a hall, a tower, a pier)   → TITLE ON THE LINES
├── a short word or numbers (a name of one or two words, a year,       → BUILT FROM MODULES
│   an edition)
├── an institution or a firm with a mark                               → STRUCTURAL PLAN
└── many small parts (several pictures, names, figures)                → FIELDS FILLED. The set's measure only:
                                                                         no round made one, so check it twice
```

A subject that fits two takes the one the set's other pieces haven't. Why: the set uses four layouts (title on the
lines 4 of 12, fields filled 3, built from modules 3, structural plan 2), and three pieces on one layout read as one
template.

### 2. The stock and the grid

Sizes in px are CSS px on the template's canvas: on another sheet, scale them by the ratio of the widths. Render it
with `--scale 1`.

- **One stock:** white, `class="white"` and `ground="#f3f3f1"` (oklch 0.964 0.003 106), or pale grey, `class="light"`
  and `ground="#e3e3e1"`. Neutral, chroma under 0.006, never cream (11 of 12). The picture decides: a photograph goes
  on white; blocks, a build or marks go on either. Why: a warm ground makes it a period piece.
- **One ink,** `#151515` (oklch 0.196 0 0), never `#000`, for type, lines and blocks (10 of 12; the other two print
  one green), with no second colour, not even one red square (11 of 12). Why: the structure is the colour, and a
  second ink makes it a brand.
- **Flat print.** Paper σ under 0.5 of 255: `<print-grain amount="0.03">` on white, `0.02` on pale grey. Ink solid.
  Why: the originals' own files measure flat. Round 3's sheets moved the template's `<print-grain>` from last to
  first, under the photograph: placed last, over it, the grain roughened its plain areas to σ 1.7 to 2.0.

Draw the grid first, ONE `<cg-grid>`, and place everything else on its lines. Set `--cell`, `--ox`, `--oy` and
`--sw` (the grid's stroke; on a pair grid, its gutter plus its stroke) on `<print-canvas>`; line i runs at
`--ox + i x --cell`. A bare number runs off both edges, `"2:1-"` starts at line 1 and runs off, `"2:0.6-"` starts in
mid-air, and a half number (`1.5`) draws a line at a half cell.

```html
<cg-grid v="1 2 3 4" h="1 2 3 4 5 6 7" stroke="5" joint="fillet" jr="14"></cg-grid>     <!-- title on the lines -->
<cg-grid v="1 2 3 4 5" h="1 2 3 4 5 6 7" stroke="1" gutter="26"></cg-grid>              <!-- fields filled -->
<cg-grid v="0 1 1.5 2.5 3 4 4.5" h="0 1 1.5 2.5 3 4 4.5 5.5 6 7" stroke="5" diag="1.5,3,2.5,4"></cg-grid> <!-- structural plan -->
<cg-grid fine v="0..30" h="0..42" stroke="1" gutter="6" class="pale"></cg-grid>         <!-- built from modules -->
```

- **Cells:** square, 4 to 10 across the width, each 0.10 to 0.25 of it (9 of 12); or a fine module grid, 18 to 30
  across, only when letters or bars are built from its modules (3 of 12). Where the subject's world has a grid of
  its own (a shelf's module, a night's hours, a book's columns), it sets the cell and the pitch.
- **Weight:** on big cells 0.015 to 0.026 of the cell (5 px on 216 px cells, 6 on 240, 3 on 120); a fine grid is
  1 px hairline pairs 5 to 6 px apart. Why: a hairline on big cells reads as a faint guide.
- **Lines leave the sheet:** at least one edge (10 of 12), the origin set so they run off the edges you choose, with
  no sliver under a quarter cell at an edge. Lines run full length (8 of 12), or some stop in mid-air a third to half
  a cell past their last crossing, cut square (4 of 12, 3 of them title sheets), with at least one still running off
  an edge.
- **Crossings, one kind a sheet:** bare (6 of 12), or filleted on heavy lines (3 of 12): concave corners making a
  four-pointed star, each fillet's radius 2.5 to 3 times the line (`joint="fillet" jr="14"` on a 5 px line).
  Squares, dots or crosses are one sheet each; a structural plan's squares are in the table below.
- **The grid's ink:** the type's black (8 of 12), or a paler grey, `class="pale"` (`#a3a3a1` on white, `#9b9b99` on
  pale grey). A fine grid's pairs are always pale.
- **No margin and no frame.** The nearest type or block sits 0.01 to 0.05 of the width from every trim, and on one
  side at least, type, a block or the photograph runs to the trim or off it (10 of 12). Never a margin kept all
  round, parts inset in their cells like cards, a frame or a border. Why: the sheet is the page's own construction.
- **The grid organises the sheet; it never measures an object:** no circles, centre lines, dimension lines, arrows or
  coordinates on a picture, and never a cut-out object (12 of 12). A grid the subject owns sets the cell, never
  drawn on the thing. Why: that would be a technical drawing.

What each layout's grid is:

| Layout | The grid | What it holds |
| --- | --- | --- |
| Title on the lines | 4 to 9 cells across, the heaviest lines (0.02 to 0.026 of the cell) and the only sheets with fillets. The lattice is complete over the photograph's field; elsewhere only the lines that cut the type run on, and the rest end in mid-air a third to half a cell past their last crossing (3 of 4) | Two or three blocks of giant light type, set solid and cut by the lines, the dates one of them (3 of 4), over a greyed photograph that runs from a line off two or three edges or fills the sheet, or over paper alone (1 of 4). One strip of small text at most (3 of 4) |
| Fields filled | 4 to 10 fields across, often with gutters (each line a pair, 0.024 of the width apart: `gutter`) | Many small parts each filling whole fields: photograph fragments (one face split across two stacked fields), solid dark squares, text blocks hung from a field's corner. A third to a half of the fields stay empty |
| Built from modules | A fine grid of pale hairline pairs over the whole sheet, 26 to 30 modules across (step 5) | Letters or bars of whole modules in solid ink over the grid (step 5). No photograph |
| Structural plan | Heavy lines (0.02 to 0.026 of the cell) on wide and narrow bays, the wide twice the narrow (`--cell` is the wide bay, the narrow lines at half cells); crossings bare (1 of 2), or a solid square 4 times the line where no text touches (1 of 2: `joint="square" jr="20"` on a 5 px line, and `bare="i,j"` at each crossing text meets); one or two 45° braces across a bay (`diag`) | A bold name, figure or mark in a few cells, reversed out of a block or with a bar under it (step 5); small text in one column (step 6); giant light type optional. No photograph |

### 3. The picture

Only a title on the lines carries a photograph, and fields filled its fragments; a build or a structural plan has
none. Read [construction-grid-pictures.md](construction-grid-pictures.md) for where it comes from and how it is
greyed. What the sheet needs from it:

```html
<div class="at pic" style="--x:1;--y:1;--w:4;--h:6"><print-photo src="pic/x.jpg" mode="mono" grain="0.03" pos="50% 50%"></print-photo></div>
```

- **Black and white in a neutral grey, greyed back:** its darkest tone a mid grey, L 0.42 to 0.61 (`#707070` on
  white, `#666666` on pale grey), never black (4 of the 5 with a photograph), and smooth (a plain area σ under 1.3
  of 255). Why: black type and lines must read across it, so it is a field of the grid, not a picture on it.
- **Placed in whole cells** (`class="at pic"` with `--x`, `--y`, `--w`, `--h`): its straight edges are grid lines or
  the trim, never a drawn diagonal, and the lines run over it unbroken.
- **Its sky:** the photograph fills the sheet edge to edge with the grid and type over it, or its sky is the paper,
  so its edge inside the sheet is the subject's own silhouette, with its ground, water or far shore kept, never cut
  out. If the default levels leave the sky grey, lower `white` until it is the paper. Why: a grey slab of sky with
  straight edges reads as a picture laid on the grid.
- **Cropped hard:** no whole building, no whole face. Where it meets the giant type, its subject may cover part of a
  letter or two (2 of 3).

### 4. The giant type

```html
<div class="block" data-x="22" data-w="1000" data-size="150" data-gap="8" data-track="-0.035" data-row="3">
  <span class="lt">First line</span><span class="lt">Second line</span>
</div>
```

- **A grotesk in upper and lower case:** Geist 300 (`.lt`, `data-track="-0.035"`; Archivo is the free swap),
  capitals 0.06 to 0.13 of the width, one size per block and at most two sizes a sheet. Light, never thin: stems
  0.08 to 0.1 of the capital. A bold name, figure or mark in Geist 700 (`.bd`, -0.03 em) may stand a cell tall, line
  to line. Why: thin type, open leading or spaced-out letters read as fashion.
- **Set solid and tight:** each baseline to the next line's capitals 0 to 0.12 of a capital, most often 0.08
  (`data-gap` 8 at size 150); tracked -0.02 to -0.035 em, bold included, never tracked out to fill a line or a bay
  (11 of 12). Never outlined, stretched, skewed, blurred or shadowed (12 of 12). Why: close-set words lie on the
  lines like a ruled page.
- **Stood on a line:** each block has ONE baseline on a line (`data-row="j"`, usually its last) or its first capitals
  hung from one (`data-hang="j"`), 12 of 12. Its left edge sits 0.01 to 0.04 of the width from the trim or on a
  vertical line. Why: the grid is visibly the reason for every position.
- **Cut by the lines:** the lines run on, unbroken, behind and through the giant type and over the photograph (10 of
  12). Set a block's lines solid at the type's own pitch, never fitted to the cell, so the lines in between cut the
  letters wherever they fall: at least one horizontal line crosses each block of two or more lines between its
  baseline and cap top. If none does, change the block's size or its line, never the grid. Never a knock-out, a box
  or a clear patch of paper kept round a word. Why: a title fitted between two lines lies on top of the grid; one
  the lines cut is built into it.
- **What else the grid does to it:** a giant line may be crossed by a solid block or by the photograph, which lies
  over it (3 of 12).

### 5. Blocks and built letters

**A solid block carries something** (`class="at blk"` in whole cells): a figure, word or mark reversed out in the
paper's colour (a fitted line with `class="rev"` placed after the block), a bar under a title or along a trim, a bar
whose length is a quantity, or a field holding words reversed out. Never a free square placed for balance (none in
12 of 12). Why: the set's blocks are type and data; squares scattered for balance read as a composition exercise.

**Built letters** (built from modules) are `.blk.build` boxes of whole modules, or half modules for the facts:

```html
<div class="at blk build" style="--x:0;--y:20;--w:1;--h:7"></div>
```

- **Over the grid:** letters or bars of whole modules in solid ink, laid over the grid, the lines stopping at their
  edges (3 of 3). Strokes one module wide, joined along a whole module edge, never only at a corner point. Outer
  corners rounded at 0.15 to 0.2 of a module, inner corners square: the script rounds each outer corner of the build
  at 0.17 of a module and keeps joins solid.
- **Sizes:** x-height 3 to 5 modules (0.10 to 0.18 of the width), letters 3 modules wide (m and w 5), one module
  apart, ascenders and descenders 2.
- **Where:** the words stand inside the sheet, one or two to a line, flush left on a module line, the longest 0.8 of
  the width at most; no build is cut by a trim (3 of 3).
- **Every word built** (2 of 2): the facts too, few and short, built at half the module in one block (`--x`, `--y`,
  `--w`, `--h` in halves). Built bars are quantities and go with the grotesk (1 of 3). A field of solid ink may cover
  part of the sheet, the grid showing through it a tone lighter, its words reversed out (1 of 3).
- **The fine grid:** `fine`, `--sw: 7px` (the pair's gutter plus its stroke), `--ox` and `--oy` 0.5px so the 1 px
  hairlines print whole, and `--cell` in whole pixels: round 3's build used 36px (30 across), since the template's
  38.57px (28 across) splits each hairline over two pixels.

**On a structural plan,** the bold name, figure or mark takes a few cells, reversed out of a block or standing on a
bar.

### 6. Small type

```html
<div class="at txt" style="--x:3;--y:1;--w:1.5">Line one<br>Line two</div>     <!-- hangs from line 1, its left edge on line 3 -->
<!-- class="at txt up": its last baseline stands on line --y. class="at txt v": one line read upward along a
     vertical line (its --x) or the right trim -->
```

- **Short, and gathered in one or two places** (10 of 12): one column of blocks down one vertical line, one band
  hung from one horizontal line, or one strip along a trim or up a vertical line. Never a block in each of several
  cells around the sheet, and never a list with one entry per cell. Why: text spread cell by cell turns the grid into
  a table holding the content; it gave all three copies away in round 2.
- **Turned upright** on 3 of 12: small facts read upward along a vertical line or the right trim (`.txt.v`).
- **The facts that matter go in the giant type** when there is room: the dates, the place (3 of 4 title sheets).
- **On a line, close to it:** each block hangs from a line or stands on one (`class="txt up"`), its ink 3 to 6 px
  clear of the line's edge (the nearer hairline of a pair), never 15 or more. Set `--sw` to the grid's stroke and the
  CSS does it.
- Geist 400, one size a sheet, 20 to 26 px, line height 1.2. This departs from words-sets-checks.md's small type on
  purpose: the lines a viewer acts on go in the giant type when there is room, and small text sits a few px from a
  drawn line, never on calm ground.

### 7. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **The title names the thing,** in one to four short lines; the dates are often a giant block of their own.
- **Fiction,** when the piece is nobody's, by words-sets-checks.md's rules, in English unless the subject names a
  place: a venue and street, dates with weekdays and hours, the organiser and one or two partners. Keep the facts
  short: they go in one or two places (step 6).
- Curly quotes and apostrophes (’ “ ”), en dashes in ranges.

### 8. Render, read the grid check, measure

```bash
node <kit>/print.mjs render <dir> --scale 1     # the kit's lines, then this look's "grid" lines
```

1. Fix every `PROBLEM` line: a block off the half-cell; a picture or block with an edge between lines; a type block
   with no baseline or cap top on a drawn line, or no horizontal line through its letters; no line running off the
   sheet; fewer than 4 or more than 10 cells across (a fine grid: 18 to 30 modules); a stroke outside 0.015 to 0.026
   of the cell; a picture darker than a mid grey; giant or bold type tracked out; small text in more than two places,
   in a list one entry per cell, or crossed by a line; a solid block that carries nothing; a square joint on text; a
   build cut by the trim or two strokes touching only at a corner point; nothing near a trim, or nothing running to
   one. Two false alarms: a build reversed out of an ink field is called a block that carries nothing, and the
   margins are read from boxes, not ink.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on the phone copy, the answers are: the
   title, the subject, and that the grid placed everything. On the 780-wide copy every line reads, and nothing
   touches what it doesn't cross.
3. Measure the margins on the ink, since the check reads boxes: each side's nearest ink 0.01 to 0.05 of the width
   from the trim, and something running to a trim or off it. A photograph box at the trim reads 0 over a bare sky.

## A set

Write words-sets-checks.md's table first; its second column here is the layout, the crossing and the stock. No two
sheets share a layout, and the grids differ in cells across and in crossings. What holds the set together is the one
ink, the neutral paper and the type voices. Why: three pieces on one layout, or one grid and one crossing for all
three, read as one template.

## Never

- **Never a blueprint:** a coloured ground with white lines, graph paper that holds nothing, coordinates in a border,
  or a cut-out object with geometry on it. Instead: paper, black lines, a few big cells open at the edges, a cropped
  photograph.
- **Never thin type with open leading on hairlines with pinpoint stars,** cream paper, or a sepia photograph cut on a
  diagonal.
- **Never a title kept on clear paper,** or fitted between two lines so that none crosses it. Instead: lines cut the
  title.
- **Never a heavy lattice of equal cells over the whole sheet with small text in cell after cell,** like a window
  grille or a timetable. Instead: the lattice over the photograph's field, ending in mid-air around the title, the
  dates in the giant type and the rest in one strip.
- **Never built letters blown up so the trims cut them,** beside facts in a grotesk, or hard square cells under the
  grid. Instead: solid builds over the grid with rounded outer corners, inside the sheet, the facts built too.
- **Never black squares scattered for balance,** a bold title tracked out to fill the bays, a second ink (even one red
  square) or a margin kept all round.
- **Never another designer's poster's layout, words or picture,** and never polka dots, chrome, airbrush,
  cross-stitch or naive drawing.

## Deliver

What words-sets-checks.md lists, with the layout and why the subject's parts called for it, the grid check's last
lines, and the margins measured on the ink.
