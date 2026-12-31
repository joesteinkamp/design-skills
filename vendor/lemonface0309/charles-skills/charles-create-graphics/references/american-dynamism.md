# American dynamism

The American dynamism look: the paperwork of a works, made into a poster. Cream grid paper, black and safety
orange, one giant piece of type, a strip of squared mono capitals that reads like a job ticket, and one drawing made
of bars. No picture. Read it whole before making one.

**Contents:** Goal · 1. The works, the job and the one fact · 2. The ground · 3. The giant type · 4. The name plate
and the rows · 5. The one drawing · 6. Words · 7. Render, read the grid check, measure · A set · Never · Deliver

## Goal

A sheet a shipyard, a power station or a machine shop could have printed for its own wall: what was built or held,
stated once, enormous, on the drawing office's own grid paper. Everything on it is type, rules and flat drawing,
and every edge sits on a printed cell line. It is judged on a phone beside the best neo-industrial posters, where
critics ranked it first when "each poster has one huge main element" and "the details are right", and marked it
down in four ways:

- **The kit of marks.** Hazard stripes, chevrons, corner ticks, crosses and ladders together were called "stock
  industrial decoration" and "a trend checklist".
- **Interface.** Dates in boxes "look like web tabs"; a drawn switch "looks like website UI".
- **Off the grid.** The grid is printed, so a critic measures against it: a baseline 10 px off its line was a defect.
- **Copy nobody wrote.** A firm that does not exist, a status of nothing, a column of "Key: value" stats.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/american-dynamism/` folder (`<style>` below): `dyn.css` (the palette, the three grounds,
the type voices, cell placement, rows), `dyn.js` (the drawn parts and the grid check the render prints) and
`template/poster.html`. The giant type is fitted by the kit's `lib/fit.js`. What every poster in the newer looks
shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it applies.

## Steps

### 1. The works, the job and the one fact

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/dyn.css <style>/dyn.js <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/notes.md`, each line with where it came
from: the works (its name as it signs itself, its place), the job (a hull, a unit, a line, a batch, with its number
as the works writes it), every figure with its unit, and the job's sequence of states (laid, launched, on trial;
installed, first power, on the grid). Work each figure's arithmetic in the notes: 60 Hz is 1/60 s, 16.67 ms a
cycle, and 3,600 rpm on two poles.

The sheet states one fact, and the fact is a state or a number:

```
What is the news?
├── a state the job has just reached (a keel laid, first power, a line running   → the STATE, in the two to four
│   with nobody on the floor)                                                       words the works itself uses for it
├── a number the works makes or holds (60 Hz, 1,184 parts a night, 740 ft)        → the NUMBER; what it measures goes
│                                                                                   in the rows and the drawing
└── neither yet ("a poster for our robotics company")                             → ask once what was built, started,
                                                                                    finished or held. Never fill in
                                                                                    a mission ("Building the future")
```

Why a state or a number: both critics who ranked this look first named the same thing, that the sheets "read at
thumbnail size" as one fact, and one of them checked the figures. A mission statement fits any firm, so it reads
as generated.

### 2. The ground

One ground a sheet. Put its class on `<print-canvas>` and its colour in the `ground` attribute, and keep
`ground-texture="flat"`: the printed grid and the grain are the texture.

| Ground | Class and colour | Its texture | Choose it when |
| --- | --- | --- | --- |
| Cream grid paper | `cream`, `#dccfad` | `<div class="grid">`: an orange line on every cell edge | by default. It is the look |
| Safety orange | `orange`, `#f05a1a` | `<div class="grid">`: black graph lines at half a cell. Cut a `.pan` (a plain panel on cell lines) under every block of type; a line drawing may run on the graph lines themselves | the fact is a number meant to be read across a shop floor |
| Olive-black | `dark`, `#1c1e18` | `<div class="weave">`, a dot weave; no `.scan` | the fact itself is about night or dark (a night shift, a blackout, first light). Never to look technical |

- The grid is 24 cells across, each a twenty-fourth of the sheet's width (45 px on the template's canvas), with one
  cell of margin, and as many whole rows as the sheet's height holds. For another sheet change the rows, never the
  cell; for print, `render --scale 4`.
- Black is `#161513`, never `#000`. Orange is the only colour; olive and rust exist only on the dark sheet.
- Why cream by default: shown without its name, the look was called "graph-paper industrial", and a critic who saw
  it beside X-ray hardware sheets said the two shared "one palette and one spec-sheet frame". The printed grid
  paper is what tells this look apart; black with orange alone does not.
- Last two children of every sheet: `<div class="scan">` (not on the dark sheet: lines over the weave make moire)
  and `<print-grain amount="0.1" size="1.2">`. No other texture: no distressing, no folds, no halftone.

### 3. The giant type

One giant piece of type a sheet. Its form comes from the fact:

```
What is the fact made of?
├── two words of 3 to 6 letters each (KEEL LAID; the    → BRACKETED CAPS: condensed black capitals (.cn), two lines,
│   longer the words, the shorter the capitals)             each as wide as the sheet's 22 cells, in drawn brackets
├── a number of 1 to 3 figures                           → NUMERALS: extended black figures (.xb), as wide as a
│                                                           panel 20 to 22 cells across, centred in it
├── a state too long for two bracketed lines: 3 or 4     → GROTESK LINES: the name plate's bold grotesk (.gk) set
│   words, or two when one has 7 to 9 letters (Line         giant in upper and lower case, two lines flush left at
│   Four Running; Reactor Critical)                         one size, each at most 9 letters and spaces
└── a name or state of two words that needs lower case,  → SERIF LINE: a condensed serif (.np, add roboto-serif to
    8 to 12 letters (Lights Out)                            data-fonts), one line, 22 cells wide. The dark sheet's form
```

The fitter places type by its ink, in px (cells x 45):

```html
<div class="stack" id="h" data-x="45" data-y="225" data-w="990" data-gap="45" data-size="425.1">
  <span class="cn" data-bracket="open">Keel</span>
  <span class="cn" data-bracket="close" data-solve="width" data-steps="75,87.5" data-pairs="14,1,-15">Laid</span>
</div>
<span class="fit xb" data-x="90" data-w="900" data-mid="765" data-cap="0">60</span>
<div class="stack" id="g" data-x="45" data-y="225" data-w="990" data-gap="45">
  <span class="gk" data-size="229" data-track="-0.045">Line Four</span>
  <span class="gk" data-size="229" data-track="-0.045">Running</span>
</div>
<div class="stack" id="t" data-x="45" data-y="180" data-w="990"><span class="np" data-track="-0.012">Lights Out</span></div>
```

- **It starts and ends on a cell line.** BRACKETED CAPS: `data-y` is a cell line, `data-gap` is one cell, and
  `data-size` makes the capitals a whole number of half-cells tall (the capitals of `.cn` are 0.688 of the size:
  425.1 gives 292.5 px, 6.5 cells, which four letters fill; with five or six, come down half a cell of capitals
  at a time until the first line's letters stand clear), so the last baseline lands on a line. NUMERALS: the panel
  is on cell lines and `data-mid` is its middle. GROTESK LINES: `data-y` is a cell line, the capitals are a whole
  number of half-cells tall (those of `.gk` are 0.687 of the size: 229 gives 157.5 px, 3.5 cells) and `data-gap` is
  one cell, two when the first line has a descender (g, j, p, q, y). SERIF LINE: its width decides its size, so
  move `data-y` until its baseline is on a line. The render prints each (`check: grid: fitted ...`) and says how
  far to move. Why: a headline whose baseline sat 10 px off the printed line was the first defect a critic measured.
- **Lines share one size.** `data-size` on the stack sets every line to it and tracks each to fill the width. Why:
  two lines in two sizes was named a near-defect; the brackets and capitals must match line to line. GROTESK LINES
  put the same `data-size` and `data-track="-0.045"` on each line instead, never on the stack, so both lines keep
  one tracking and the right edge stays ragged. Why: tracked out to the margin, the shorter line opens holes
  between its letters, as LAID did.
- **GROTESK LINES take the largest size that fits:** capitals 3.5 cells or taller, in half-cell steps, the largest
  at which the wider line's ink still ends inside the right margin. The render prints where it ends and flags a
  line that runs into the margin. Nine letters and spaces fill a line at 3.5 cells; a longer word is said another
  way in the works' own words. The block under the lines starts one cell below the last baseline, two when the
  last line has a descender. Why: more of the posters this look was studied from set their giant type this way
  than any other form, and it is the name plate's face enlarged, so the sheet keeps its two families. Under 3.5
  cells the name plate's capitals are more than a quarter as tall as the giant type's.
- **A narrower word is solved by its width, never by its spacing.** On the second line, `data-solve="width"
  data-steps="75,87.5"` keeps the first line's tracking and solves the font's width between those two steps. Why:
  tracked out to fill the line, LAID read "LAI D"; a whole step wider, its letters collided.
- **Read the gaps at full size.** No two letters touch, and no gap in a word is more than about twice another.
  Pair kerning is off on `.cn`; open or close a pair by hand with `data-pairs` (px after each letter, summing to
  zero). Why: an L whose foot ran 15 px into its A was the last defect found on a sheet that ranked first.
- **Nothing else comes near its size.** Two bracketed lines take 14 rows, numerals a panel of about 11, grotesk
  lines 8 to 11, a serif line about 5 (there the drawing takes half the sheet). No other type on the sheet has
  capitals more than a quarter as tall. The brackets are drawn as tall as the capitals (`data-bracket`), never
  typed: the font's own bracket runs into the next line.
- **NUMERALS take one companion:** what the number does, in two or three words of mono capitals at 106 px, in a
  panel of their own above it (`.mo.say` lines in a `.stack`, each with `data-size="106" data-track="0.1"`). It
  never repeats the number: "Sixty hertz" over a giant 60 said it twice; "Cycle after cycle" said what the 60 does.

### 4. The name plate and the rows

Blocks are placed in cells, never in px: `class="at"` with `--x`, `--y`, `--w`, `--h` (whole and half cells), so
every edge is on a printed line by construction.

```html
<div class="at tag" style="--x:1;--y:1;--w:7;--h:3"><span class="nm">Port Hadley<br>Shipyard</span></div>
<div class="at blk" style="--x:20;--y:1;--w:3;--h:3"><span class="nm">07</span></div>
<div class="at row pan" style="--x:1;--y:20;--w:22;--h:1">
  <span class="mo">Hull / 0007</span><span class="mo" style="--c:6">Dry dock 2</span><span class="mo" style="--c:12">On the blocks</span>
</div>
```

- **The name plate** is the works' name in bold tight upper and lower case (`.nm`) on an orange tag as wide as
  the name: set `--w` to what the render prints (`check: grid: name plate`). On the orange sheet it is a black
  block (`.blk`). A numbered black square stands beside it only when the job has a number (hull 07, line 04). Why:
  a name with 50 px of empty tag after it looked "jammed into its box"; a serial that counts nothing is ornament.
- **Rows** are one cell tall between hairlines, their cells split on cell lines (`--c`), one to three rows a
  sheet. A cell holds one fact in the works' own form: a hull number as the yard writes it, a dock, a state, a
  count with its noun ("12 of 12 spindles"). Never a column of "Key: value" lines. Why: a critic called a sheet's
  colon stats "the most AI-looking parts" of it.
- **Every left edge of text shares one x:** a cell line plus `--pad` (14 px), the tag's name included. The render
  lists the edges (`check: grid: text starts at x = ...`) and flags two that miss by under half a cell. Why: a
  name 12 px off the table's edge under it was named a defect.
- **A sequence goes in the foot** as `.state` lines in a black `.bar`, the reached ones filled (`.state.done`),
  on the rows' own cell lines. Never as boxes in a row, never as a switch.
- **A line the viewer must act on** (the day and place of an open house) is set at 37 px or more: in the name
  plate's voice on its own panel, or as a mono row two cells tall with `font-size: 37px`. The 24 px rows are the
  job ticket: nothing in them may be needed to act.
- **Units keep their case** in a line of capitals: `<span class="unit">ms</span>`, `Hz`, `kW`, `ft`.

### 5. The one drawing

One drawing a sheet, of the thing the fact measures, flat, in one ink:

```
What does the fact measure?
├── a thing with a length, a height or a count           → BARS: its side view as horizontal bars (<ad-stripes>),
│   (a hull, a shed, a tank farm, a stack of units)         margin to margin, standing on a solid band or the foot
├── a quantity that cycles or changes                    → ONE LINE: <ad-wave>, or one svg path of your own, with
│   (a frequency, a load, a tide, a ramp)                   its axis as a 2 px rule on a cell line
└── nothing you can draw from the notes                  → no drawing. The type and the rows carry the sheet;
                                                            never a mark in its place
```

```html
<ad-stripes w="990" h="215" pitch="15" thick="7" from="5" solid="170,188" solid-fill="#161513"
  d="M6 88H894V68H990Q980 140 942 188H23L0 120Z M86 28H212V88H86Z" style="left:45px;top:1095px;color:rgba(22,21,19,0.66)"></ad-stripes>
<div class="dim" style="left:45px;top:1022px;width:990px"><span class="mo">740 <span class="unit">ft</span></span></div>
```

- **Write the shape as a few closed polygons** in a box 990 px wide (`d`, an SVG path of straight runs and at most
  one curve): the mass first, then the two or three parts a worker would name. Nothing smaller than two bars (30 px)
  survives; a part that thin was called "a speck" and a small stack "clip art". No perspective, no outline.
- **Its ink is 60% or more** (`color: rgba(22, 21, 19, 0.66)` on cream; `var(--rust)` on the dark sheet), with a
  solid band (`solid="y0,y1"`) where it meets the ground. Why: at 36% both critics said the drawing "almost
  disappears at phone size".
- **It agrees with the words.** Under "Keel laid" a finished ship was wrong; the hull became a plan on its blocks.
- **It is marked the way a drawing marks things:** a dimension line (`.dim`) carrying the one length, or axis
  labels in a row whose ends sit exactly under the line's ends. Why: labels that missed a wave's ends by 45 px
  were a defect.
- **Orange enters a drawing once, with a job,** at 2.5 cells or more: the blocks a hull rests on, the one window
  still lit. Why: a lit window drawn small was "a tiny orange square on orange stripes".
- It runs margin to margin, 4 to 6 rows tall under bracketed capitals or numerals, 5 to 7 under grotesk lines, and
  up to half the sheet under a serif line.

### 6. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **12 to 30 words, the works' own.** What a works prints: a job, a number, a place, a state. Dry and exact.
  Never a slogan, never an adjective about the future, never the firm describing itself.
- **A state has a subject and comes from a real sequence.** "On the blocks" is where hull 0007 is, between "laid"
  and "launched". "STATUS: ACTIVE" is the status of nothing. Why: status lines with arrows on every sheet were the
  first thing both critics named as a template.
- **For an invented works, say so when delivering,** and name it as a place and a trade. Their own firm, job and
  figures always come first: a critic read invented names with dry spec copy as "AI-written".

### 7. Render, read the grid check, measure

```bash
node <kit>/print.mjs render <dir>          # the kit's lines, then this look's "grid" lines
```

1. Fix every `PROBLEM grid` line: a block off the half-cell or inside the margin, giant type off a cell line or in
   the right margin, lines of two sizes, two text edges that nearly meet, a tag wider than its name.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the giant type, the works' name, what the drawing is.
3. Measure, because a critic will: `node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h` on each end of
   the giant type (its ink on the margins, one cell in from each side) and on each gap between its letters.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the ground, the giant form, the
drawing's kind. No two sheets share any of the three, and at most one sheet's giant type is a number. The name
plate moves too (a tag top left; a black tab down a side, `.blk` with a `.mo.v` line; a mono line along the top),
and no two sheets close on the same kind of line. What holds the set together is the grid, the mono rows and the
palette: keep those identical. Why: three sheets with a name, a numbered tag, a giant headline, a mono strip, a striped drawing and a mono foot
in the same places were "one template filled three times", while the same critics ranked the set first for being
"one person's system". Why the serif sheet is the dark one: critics twice saw a serif headline drift from its set;
the mono rows and a bar drawing on the same cells are what pull it back.

## Never

- **Never a photograph, a render, a generated image or a gradient.** The sheet is type, rules and flat drawing on
  printed grid paper; with a picture of the machine on it, it is another look's poster.
- **Never the kit of marks:** no hazard stripes, chevrons, corner ticks, registration crosses, ladders, stars or
  dot rows. Each sheet gets its giant type, its rows and one drawing. Why: "stock industrial decoration".
- **Never interface:** no boxes in a row like tabs, no switch, no pill, no rounded corner anywhere.
- **Never a block off the grid,** a label that misses the thing it marks, or a unit in the wrong case (`MS`).
- **Never a flag, an eagle, a weapon in use or a uniform.** The works is the subject: what it builds is drawn as a
  job on its blocks. Why: bunting is a mark with no job, and it turns a works' notice into a recruiting poster.
- **Never blotchy ink on the giant type, a glow, a drop shadow or a blend.** Flat ink, scan lines and grain only.
- **Never the same closing line on two sheets,** and never type that says the picture twice.

## Deliver

What words-sets-checks.md lists, with the fact in one line (the state or the number, and whose works), the grid
check's last lines, and the measured margins and letter gaps of the giant type.
