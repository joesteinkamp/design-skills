# The stamp as an object

The numbers a stamp keeps whatever its style. They were measured on fifteen reference stamps and then corrected by
blind judges who ranked ours beside them; each carries its reason, so you can tell when a case falls outside it.
Sizes are CSS px on the 1080 x 1350 canvas.

**Contents:** The issue · Forms and sizes · One peak · Paper, teeth, margin · Ground and shadow · Edges · Where the type
goes · Type sizes · Words · Cancellation · Sets · What the render must show

## The issue

A real stamp was printed by one process in one decade, and that process decides its face, its frame, how its value
is set, its paper and its edge. Decide the issue first, from the picture you kept, and take all of those from it.
Why: blind judges ranked our stamps above the references three rounds running and still failed them as "templated".
They did not name a layout; they named the house under it: "the same serif, tracked POSTAGE, superscript ¢, hairline
frame, printer's line in the margin and machine-even perforations", on every stamp. Moving the blocks round did not
help. Parts that belong to a process cannot repeat across processes.

```
What did you keep, and what does the idea need?
├── a line engraving or etching (any century), or any plate whose drawing is the point → ENGRAVED
├── a colour plate with paper round its subject (a chromolithograph, a hand-coloured engraving) → PLATE
├── a picture painted edge to edge (a dark ground, a landscape, a mezzotint), or a crop that fills the frame
│                                                                                   → GRAVURE
├── one bold, graphic subject that can carry a big title (a zoned leaf, a single bloom, a seed head) → DIECUT
└── a line picture to be stamped in foil                                             → FOIL (the finishes reference)
```

When two fit, take the one no other piece in the job uses. A set (pair, strip, block) is one issue for all its cells.

| | ENGRAVED | PLATE | GRAVURE | DIECUT | FOIL |
| --- | --- | --- | --- | --- | --- |
| Start | `new --issue engraved` | `new --issue plate` | `new --issue gravure` | `new --issue diecut` | `new --format stamp-foil` |
| Picture | the lines in ONE ink: `plate --ink "<deep colour>" --despeckle 90` (bottle green, carmine, Prussian blue, sepia, violet-black) | the plate in its own colours, multiplied into the paper | full colour to its own edge (`plate --mode keep` for a painted ground), with the template's fine gravure grain; if its whites print grey beside the margin, lift them on the img (`style="filter: brightness(1.12) contrast(1.05)"`) until the brightest white meets the paper | the plate filling the stamp inside the die-cut margin, on a tinted field of its own (a tint of a colour from the plate, lightness 0.88 to 0.93, chroma 0.03 to 0.06, never cream or pale yellow: "a pasted JPEG"); no header band and no window: "name, value, credit line and image window" was called the stock layout twice | lines only, in foil on a dark panel |
| Paper | chalk white `#F5F2EA` | bone `#F3EAD9` to `#EFE5D2` | white `#F3F0E6` | warm white `#F6F3EC` | bone margin, dark panel |
| Frame | `frame-double` in the ink | `keyline` | none: the picture's own edge | none: the panel's edge | the panel's edge |
| Title | the plate's period face (below) in tracked capitals; the Latin in its italic | the period face or Newsreader, sentence case, one key word in italic | lettered under the picture, centred, in the italic of the picture's period face, as the plate itself was lettered | Bodoni Moda, 56 to 62 px at a low optical size (`"opsz" 28`) so the hairlines hold on a phone; every word in that one family | Cormorant Garamond italic, in foil, kept silver |
| Value | bare figures in a `roundel` (a ring and a hairline, echoing the frame) | figures with a raised mark (¢), or figures over the currency word | bare figures in the period face, printed into a dark corner of the picture in paper colour, aligned to the picture's edges (`hang` at the template's inset); if no corner is dark, lettered in ink at the right end of the title's line | bare figures in the Didone | bare figures, in `foil-flat` |
| Issuer word | none | `POSTAGE` or an invented issuer | an issuer taken from the source (the book's title, the garden's name) | none | none |
| Small type | the Latin and one credit, inside the frame | lists, the Latin, the imprint in the margin | one credit line in small capitals under the title | one italic line under the title, in the Didone; the title block and the value set ON the picture's bare paper, in two corners | the Latin and the credit, in paper-coloured ink inside the panel |
| Edge | comb, `perf` 30 to 34, `offset="4 -3"` | comb, `perf` 28 to 32 | comb, coarse: `perf` 34 to 36, `hole="0.6"` | `kind="serpentine"` (`perf` is the wave's length: keep what `new --shape` sets) | comb, as `new --shape` sets it |
| Ground | black, or a deep colour of another hue than the ink (green ink on green is one note) | the ground tree below | the picture's darkest colour, or black | the plate's hot colour, deepened to lightness 0.40 to 0.50 | a deep colour, lightness 0.22 to 0.30, chroma 0.04 to 0.07 (navy, plum, bottle green), never black: a black panel on black "reads as a cream frame around dead black" (two judges) |

The period face goes with the picture's date: before 1720 `garamond` (EB Garamond) or `fell` (IM Fell, for an inked,
uneven 17th-century voice); 1720 to 1790 `caslon` (Libre Caslon); 1790 to 1840 `bodoni` (Bodoni Moda); after 1840
`oldstd` (Old Standard) or `serif` (Newsreader). The class sets the face; `<html data-fonts="...">` loads it by its key:
`eb-garamond`, `im-fell`, `libre-caslon`, `bodoni-moda`, `old-standard`, `newsreader`, `cormorant`, `archivo`.
Bodoni Moda's hairlines break on a phone above `"opsz" 28`: set that on titles and values. Why: the face is the
first thing that dates a stamp; a 1592 lily in a 2020s news serif is a mockup.

- **The issue's ground wins** over the ground tree below where they differ (the tree is for PLATE and sets).
- **Two stamps in one job never share an issue,** unless they are cells of one set. After the renders, run
  `node <kit>/print.mjs house <dir> <dir> ...`: it reads each piece's `out/house.json` (faces, value form, issuer
  word, frame, imprint, edge, paper) and refuses two that share four visible choices. Why: three makers in a row
  made three stamps on one house, and every judge called the three one template.
- **Keep an issue whole.** A tablet on a PLATE stamp or a keyline round a GRAVURE picture makes a stamp no press
  would print. The picture, the words and the crop are this stamp's own; the house is the issue's.
- **Nothing reads as interface.** A small solid square holding a number is an app badge; a white strip of
  left-aligned grotesk under a picture is a museum caption bar; type filled with a running rainbow is a screen
  effect; a small sans line under a Didone title is a UI label. Judges named each of these on our pieces. Use the
  issue's own parts: a roundel, lettering under the picture in the period face, silver foil type, the Didone's
  italic.
- **Off centre and uneven teeth are what real stamps look like.** `offset` (2 to 7 px) moves the printing off the
  perforations and `jitter` (default 0.35) wears the pins unevenly. Past 10 px it reads as a printing error.

## Forms and sizes

First the form, from what the stamp says:

| Form | Use it when | Sheet (`w` x `h`) | `perf` | Template |
| --- | --- | --- | --- | --- |
| Single | One subject, one picture | by the subject's shape, below | | `stamp` |
| Se-tenant pair | Two halves of one idea: before and after, shut and open, question and answer | 904 x 670, `cols="2"` | 28 | `pair` |
| Strip of three | A sequence or a rising order | 906 x 606, `cols="3"` | 25 | `strip` |
| Block of four | One grid, four of a kind | 864 x 850, `cols="2" rows="2"` | 21.6 | `block` |
| Cluster | A collection: one hero and one or two smaller relatives overlapping its corners | hero about 660 x 660, smalls about 240 x 296 | 30, 17 | three `print-stamp` elements |

Then, for a single stamp, the shape. Decide first what you keep of the picture (the look's compose step: the
whole plant, or one bloom of it), then measure that part's width over its height on the grid (`print.mjs grid`).

```
Width over height of the subject you keep
├── over 1.2 (a spread moth, a branch, a fish)        → `--shape landscape`: 900 x 600, perf 30
├── 0.85 to 1.2 (one bloom face on, a wreath, a word)  → `--shape square`: 760 x 760, perf 34; or `--shape tall`:
│                                                        680 x 850, perf 32, when the type needs a band of its own
├── 0.5 to 0.85 (a bouquet, a plant, a figure)         → `--shape portrait`: 600 x 900, perf 30
└── under 0.5 (one stem, a tower)                      → `--shape slit`: 453 x 1056, perf 34
```

`print.mjs new <dir> --format stamp --shape landscape` writes the stamp, its place on the ground, the keyline and the
picture box for that shape. Every shape keeps the same margin (34 px) and the same type sizes: they cover the same
share of the canvas. Why the shape follows the subject: a wide creature in a tall frame is
either shrunk until it floats or clipped at both sides, and blind judges named both ("a tight image box, not a
decided bleed").

- A single stamp covers 33 to 42% of the canvas. Why: at 28% two blind judges in a row called ours small and safe,
  and its small type was dust on a phone; over 46% it stops reading as a stamp on a ground.
- A set is 80 to 86% of the canvas width. Why: a set at 70% is the dullest thing in a feed; the ground still keeps
  about 40% of the canvas.
- Never invent a set to fill space. The form has to mean something (the table's middle column), or it is one stamp.

## One peak

Open the phone copy and name the ONE thing you see first. If you cannot, nothing is big enough.

- On a single stamp the peak is the lead subject: one bloom, one face, one creature, one word. Alone in its frame it
  is 55% of the frame's width or more; in a bouquet the mass covers 55 to 70% of the frame (the render prints the
  share).
- On a set, the same grid repeated at one size is flat however good each crop is. The peak of a set is a picture:
  ONE picture running across the gutters so the perforations cut it, or one stamp that leads (the largest subject,
  the set's name).
- The words that carry the idea are never small beside the numerals: a title is at least 0.6 of the value's size.
  Why: a judge found a block's titles "a third the height of the numerals" when the titles were the whole idea.

## Paper, teeth, margin

- **Paper is never screen white:** the issue sets it (bone for PLATE, chalk or warm white for the others: lightness
  0.95 to 0.96 with a trace of warmth). Why: pure white paper looks like a screen. Special papers (all-over red,
  grey, a black panel inside a bone margin) are a look's decision.
- **Teeth:** 11 to 24 across the short side of one stamp, a pitch of 2.0 to 3.4% of the canvas width (21 to 36 px).
  `hole` 0.55 to 0.6. Why: fewer than 10 reads as a ticket or a coupon; more than 24 turns to fuzz on a phone. The
  renderer prints the count: read it. A DIECUT stamp has no holes: `kind="serpentine"` cuts a wave of the pitch's
  length instead; `kind="imperf"` is a stamp cut out with scissors.
- **Corners** end in a full tooth (`corner="tooth"`, the default). `round="0.25"` for crisp teeth; `round="1"` for
  the soft wavy edge of an old stamp, only with aged paper (`age="0.4"`).
- **Margin:** 5 to 7% of the stamp's width of bare paper between the teeth and anything printed (34 px on a 600 px
  stamp; 28 px on a DIECUT stamp, 30 px on a GRAVURE one). Why: on a real sheet the design never reaches the
  perforation line; art that touches the teeth is the fastest tell of a fake. The issue's frame marks that edge. In a
  sheet, each cell keeps its own margin, so the gutter sits in double margin.

## Ground and shadow

One flat colour, chosen by this tree:

```
Does the picture hold one hot colour (a red poppy, a blue robe, an orange sun)?
├── Yes, as an accent (under a third of the stamp) → the ground is that colour, sampled from the picture
│     with `print.mjs palette` (colour echo) and then DEEPENED: lightness 0.40 to 0.50, and at least 0.08 below
│     the lead subject's own (the lightness of the most chromatic palette colour that belongs to it), so the
│     subject on the stamp stays brighter than the field around it. If the subject is itself under 0.48, the two
│     cannot both hold: take the next branch (the picture's darkest colour)
├── Yes, and it fills a third of the stamp or more → the ground is the picture's DARKEST colour
│     (lightness 0.2 to 0.3: an oxblood under vermilion lilies), so the picture stays the brightest thing
├── The stamp itself is dark or printed all over → black ground
└── No (the picture is many-coloured, monochrome, or its lead subject is itself dark: lightness under 0.5)
      ├── a set whose pictures are dark and dense → bone ground #F2EADD, `shadow="soft"`
      ├── a set with pale pictures and bare paper  → a deep green drawn from the picture's leaves, taken down to
      │                                              lightness 0.22 to 0.32, `shadow="dark"`
      └── a single stamp → black ground
```

A hot colour is a palette entry (`print.mjs palette`, default `--k 6`) with a chroma of 0.10 or more that you can
point to on the lead subject when you open the plate. A many-coloured plate averages its colours together at k 6:
run `--k 9` before deciding it has none.

- Never put a single bone stamp on a bone ground. Why: measured beside the references, it disappears at phone size;
  their bone-on-bone pieces are all sets 78% of the canvas wide or more.
- The ground never outshouts the picture. If the ground is the first thing you see on the phone copy, darken it.
- `shadow="soft"` on a bone or pale ground; `shadow="dark"` on a deep colour (a hint of lift, so the stamp is an
  object and not a flat cut-out); `shadow="none"` on black only. Why: one consistent light, and without any lift
  a stamp on a colour was called "flat and dead centre".
- The ground stays empty. No type on it, no pattern, no second object. (A look may break this once, with reason.)

## Edges

Every edge of the frame does one of two things to the art: it CLEARS it, with paper of 5% of the frame's width or more
between them (26 px on a 530 px frame; the render refuses a nearer miss), or it CUTS THROUGH ITS MASS, so that what
is hidden is plainly most of a form. Nothing in between. Why 5%: at 14 px a blind judge still saw "a near-tangent that
pinches".

- A tip is never cut. A leaf, a wing or a petal that loses under 5% of the frame's width looks like art that did
  not fit. Move the picture until the tip clears the edge, or zoom in until the edge passes through the body.
- A subject floating in paper (art covering under half the frame) is not cut at its sides at all: there the render
  refuses any cut that hides under a quarter of the frame's width of the form. Zoom out until it is whole, or change
  the stamp's shape to the subject's. Stems and a ground line may run off the bottom.
- When zooming out drops the art under 40% of the frame and zooming in clips a tip, the subject is too thin to
  carry the frame whole: crop close on its densest part (a bloom, a head), so the frame cuts through the mass.
- A cut made when the picture was prepared is the same fault: if a cap or a wing runs off the picture's own edge,
  prepare the plate again with a wider `--box`.
- The render measures this. It prints `PROBLEM ... the frame's right edge clips the art at 254, 373 px down the
  frame, with only 40 px of the clipped form hidden` and how far to move the picture. Fix every one. If two renders
  in a row ask you to move the same picture in opposite directions, it does not fit that frame: erase the neighbour
  that grazes, change the crop (CLOSE, or one picture across the gutters), or change the shape. Do not nudge a
  third time. If the close crop oscillates too, erase the one tip that nicks (`print.mjs erase`, a leaf tip, a
  petal's edge) and let the frame cut the rest through its mass.
- Why: across two rounds, blind judges named clipped tips on every piece that had them ("leaves sliced by the
  keyline at three heights", "hind wings cut by the panel's sides") and never complained of a hard cut through a
  bloom.

## Where the type goes

The type goes where the picture leaves paper, so its place is read off the picture, never copied from a template.

1. Place the picture and render before you touch the template's type. Read two lines: `covers N% of its frame`
   and `bare paper at the frame's corners, w x h px: top left 286 x 311, top right 530 x 129, ...`.
2. Give each block of type a corner. A block is a `<div class="hang tl">`: `tl`, `tr`, `bl`, `br` hang it from a
   corner of the frame, `tc` and `bc` centre it on the top or bottom edge, and it grows away from where it hangs.

```
Which corners hold bare paper (from the render)?
├── both top corners (a clear band across the top)       → title tl, value tr
├── both bottom corners                                  → title bl, value br
├── one side, top and bottom (the subject leans away)    → title at that side's top, value at its bottom
├── two opposite corners (the subject runs on a diagonal) → title in the larger, value in the other
├── paper all round one centred subject (a specimen)     → title tc, value bc; or all four corners: title tl,
│                                                          value tr, one list bl, one list br
└── no corner holds 40% x 12% of the frame               → a single stamp gives the type a band: shorten the picture
                                                           box to the top 70 to 80% of the frame, draw the template's
                                                           `.band` rule under it, title `bl` and value `br` on it. A
                                                           set's cell never takes a band: zoom out or move the picture
                                                           until a corner opens (a band in every cell was called "a
                                                           museum-label template, identical three times")
```

3. The title goes in at the largest size from the table that fits its corner in three lines or fewer with 12 px
   to spare. Lists hang under the title or the value in the same block, or take a corner of their own. A block is
   at most 64% of the stamp wide and its parts sit 16 px apart; keep a line of small capitals under 30 characters.
4. Render again. `PROBLEM type sits on the picture` means a block is over art: move it to another corner, shorten
   its lines, or move the picture. One sprig may come within 6 px of a letter; nothing crosses one.

- A PLATE stamp's imprint line sits in the bottom margin, outside the frame; the other issues keep the credit
  inside the frame (their table).
- **At most two corners carry type.** Group what is left into those blocks; the other corners stay empty. Why: type
  pinned in all four corners round a centred subject was called "the default layout" and "a stock layout" by two
  judges in a row. A single block under or beside the subject, or two blocks on one diagonal, reads as designed.
- When you make more than one stamp in a job, they must not come out with the same shape and the same corners, nor
  the same issue ("The issue"). Why: two stamps of unrelated subjects that shared one skeleton "from stamp size to
  imprint line" were called templated by a judge who otherwise ranked them first and second.

## Type sizes

For a single PLATE stamp of any shape (they all cover the same share of the canvas); the other issues' templates set
their own sizes in the same ranges. A set's cell has its own sizes.

| Element | Font size | Tracking | Line height |
| --- | --- | --- | --- |
| Title | 54 to 62 px (a set's cell: 34 to 40) | -0.02em | 0.98 to 1.0 |
| Value numerals | 62 to 68 px (a set's cell: the title's size to 1.6 times it) | -0.02em | |
| The ¢ or currency mark | 0.48 x the numerals, raised to their cap line | | |
| Stacked lists, POSTAGE, captions | 12.5 to 13 px capitals on a single stamp; 11.5 px in a set's cell | 0.2 to 0.26em | 1.6 |
| Imprint line, credit | 12 to 13 px capitals (11.5 px in a set's cell) | 0.16 to 0.24em | |
| A "No. 27", a Latin name or a motto in italic | 16 to 21 px | 0 | 1.2 |

- Nothing on a single stamp is set under 12 px, nothing in a set's cell under 11.5 px. Why: judges called our small
  type unreadable on the phone in four rounds running, at 10 to 12 px. When a line does not fit at that size, it is
  a line too many: cut it rather than shrink it.
- On a single stamp the largest type is 3.5 to 6.5 times the smallest (in a set's cell, 3 to 4 times), and there
  are at most six sizes (title, value, its raised mark, small capitals, imprint, one italic). Why: more contrast
  than that makes a poster; more sizes makes a flyer.
- Right-aligned tracked capitals need a negative right margin equal to their tracking (the tracking adds a space
  after the last letter). Inside `hang tr` and `hang br` the kit does it for `.caps`.

## Words

Fill the slots your issue carries (the table in "The issue") with facts about THIS subject: 10 to 45 words on one
stamp. A PLATE stamp carries the most (title, value and issuer, a list or two, the Latin, the imprint); an ENGRAVED or
DIECUT stamp three or four parts. A set's cell carries three blocks (title, value, a caption of one or two lines)
and its credit: a pair runs 30 to 60 words, a strip 40 to 75, a block of four 50 to 90. Why not more: on the
references, small true detail looks lush; on ours, the same five blocks on every stamp were what judges named as
the template.

| Slot | What goes in it | Never |
| --- | --- | --- |
| Title | What the stamp says about the subject, in 1 to 4 words, sentence case. A cultivar's name in single quotes ('Achievement'), as botanists write it | A slogan that fits any stamp ("A brighter tomorrow"); a phrase in another language with no translation beside it (a judge read the plate's own Latin motto as "broken Latin") |
| Value | A number of one or two digits that means something here: the plate number, a year's last two digits, the volume, a count in the picture, an hour the picture shows | A random 50 or 60; a three-digit value; the same value or credit on two pieces of one job |
| Issuer line | Only where the issue has one: `POSTAGE`, or an issuer taken from the source in two or three words (the book's title, the garden that raised the plant) | A real postal authority's name or emblem: this is a design object, not a counterfeit |
| Stacked list | Two to six things that are IN the picture or true of the subject, one per line | Abstract nouns in a column ("people / places / ideas") |
| Imprint line, credit | Who made the picture, where and when, and its plate or catalogue number, from the source's own record or the plate's own lettering ("The flower by Reinagle, moonlight by Pether"). Where it goes is the issue's: the margin on PLATE, inside the frame on the others; in a strip or block it is the caption's last line | An invented attribution; a place or a date the record does not give |
| Motto (optional) | One sentence that names how the picture is cropped or what the set does | A second slogan |

Why so strict: generic copy is the one place the reference stamps are weak, and it is what makes a piece read as
generated. A stranger should be able to check every word against the picture or the source. No fact appears twice
on one stamp ("etched in 1646" beside a credit ending "1646" was named as filler).

## Cancellation

Optional, and only on a stamp with bare paper for it beside the picture. `<print-postmark class="ink-worn">`:

- Ring diameter 24 to 30% of the stamp's width; type on the ring naming a real place or the series; **a date in
  the middle** (`date="14 MAY|1873"`, taken from the subject's record); 4 to 6 killer waves leaving one side.
- Struck, not drawn: leave the stroke at its default (1.5% of the size), keep `class="ink-worn"` so the strike is
  uneven, set opacity 0.8 to 0.9, rotate it 8 to 20 degrees.
- It crosses an edge: it runs off the stamp's side, or over the picture's edge. It never covers the title, a list
  or the lead subject.
- Why: a blind judge called a pale hairline ring with an empty middle "a vector ornament" that "nearly vanishes at
  phone size". A postmark that sits neatly inside the paper was drawn, not struck. The render refuses one with no
  date or under 72% opacity.

## Sets

- Fix the grid; vary the picture, the title and the value. The repetition is the design.
- One subject a cell, sitting at the same place in every cell. When the crops come from ONE plate, use one
  `data-zoom` for all of them (different zooms give different line weights). When each cell has its own plate, take
  them from one book so the hand matches, and size each subject to the same share of its cell (60 to 70%).
- Every cell obeys "Edges": a subject is whole in its cell or cut through its mass, and it never stands on the
  caption rule with its base shaved off.
- Each value means something (the Words table) and, where the numbers allow, they rise in reading order. A strip
  or cluster has a lead: one stamp carries the set's name or the largest picture.
- **By default a set runs ONE picture across its gutters,** each stamp showing its own part: the strongest peak a
  set can have, and what judges asked for in two rounds ("run the art across the shared perforation so the pair has
  to stay a pair"). The set templates start that way: the SAME `<img class="plate" data-across data-focus=".."
  data-zoom=".." data-at="..">` in every cell, placed as in the first cell and carried on through the gutters.
  Prepare that plate with `--max 4000`: it is shown two to three and a half boxes wide.
  Separate plates, one subject a cell, are for an idea that needs them (one species a stamp); then each cell hangs
  its type in its own bare corners, never in a band.
- Number the set truthfully ("No. 2 of 4") or not at all.

## What the render must show

Before you look at taste, the render's lines should read: a single stamp 33 to 42% of the canvas, a set 80 to 86%
of its width; teeth 11 to 24 a stamp; the art covering 55% of its frame or more (a vignette 55 to 70%; a close or
dense crop may fill it; 40% is the floor; line work is measured by its outline, and a line picture for foil is
exempt); smallest cap height 0.75% of the canvas or more; at most six sizes and three families; and no `PROBLEM`
lines: no clipped tips, no near-misses, no type on the picture, no light strip of the scan's margin along a full
picture's edge, no undated or faded postmark. For a job of several pieces, `print.mjs house` on all of them.

The coverage measure counts white parts of a subject (a cut apple's flesh, a white bloom) as paper: when that is
why the share is low, judge the crop by eye and say so in the delivery.

Then walk the frame of every stamp at full size, edge by edge. `print.mjs look out/piece.png --box x,y,w,h`
enlarges a region of the render (fractions of the image) so you can read it:

- **No slivers.** A scrap of a neighbouring subject, a dot of colour, a leaf tip at an edge: erase it
  (`print.mjs erase`) or move the crop. Erase only on bare paper, never through a picture's mass: a box erased
  across a plant leaves a feathered white smear ("clone-tool slips", a judge said). When more than two tips nick,
  the crop is wrong: change it.
- **No scan residue.** A ghost of the plate's signature, a plate number, a fold line, the plate mark as a straight
  grey line, the page's dark edge in the first rows of a scan, an engraver's cast shadow: erase it or crop it out.
  Specks lying alone on the paper go with `plate --despeckle 90` (stipple inside the drawing stays).
- **No type touching art,** a keyline or another block of type.

The paper's own specks and fibres are made by the kit on purpose and differ with `data-seed`: they are not residue.
Residue is anything that came in with the picture.

Then open `out/piece-phone.png`: it must read as a stamp (teeth visible), the title and the lists must be readable,
and you must be able to name its one peak.
