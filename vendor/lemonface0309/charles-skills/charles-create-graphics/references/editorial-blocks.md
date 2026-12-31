# Editorial brutalism

The editorial brutalism look: a programme for a club night, a show or a festival, cut
into hard rectangles. Black-and-white photographs butt blocks of flat black type in one grotesk on white paper,
nothing is decorated, and one big move, made with the name or the main picture, plays across the grid. Read it
whole before making one.

**Contents:** Goal · 1. The facts · 2. The break · 3. The layout · 4. The pictures · 5. Ground, ink, accent and
seam · 6. The blocks · 7. The type · 8. Render, read the block check, look twice · A set · Never · Deliver

## Goal

A sheet a German or Swiss poster studio could print for a club, a gallery or a festival (the strand their yearly
poster prizes pick, and the club flyers that borrow it): tiled edge to edge into rectangles, two or more
photographs of people or things seen close, the facts set plain at the two ends of the scale, and one move that
breaks the grid on purpose while everything else stays in its cell. It is judged on a phone beside the posters it was
studied from. This page's layout and type are as one blind round tested them, and its archive pictures, now the
fallback to the image model's (editorial-blocks-pictures.md), as the round after it did. In the first, a critic who
knew only that some sheets were copies caught all three of ours and accused none of the six originals; a critic
judging craft ranked ours eighth to tenth of eleven (mean place 9.0 against the originals' 3.5) and called all three
generated. In the second, with archive photographs only, in full tone and never enlarged past their files, no picture
was called generated and the craft critic praised the "great archive photos".
Critics picked out the copies in these ways, which the steps below answer:

- **Cream paper.** Whites with red 4 to 11 levels above blue gave every copy away; the originals' paper is neutral.
- **Every part boxed in its own panel.** A picture over another's corner, a photograph past one rule and a drawn
  ring were breaks too small to read: "nothing big crosses".
- **A form template.** A coding mono with a dotted zero, a mono label over each value, every rule one weight, a seam
  down the centre, edges that miss each other by a cell.
- **Milky pictures.** Photographs whose lights stop near 185/255 beside white type.
- **Synthetic or screened pictures.** Generated club photographs ("synthetic", "waxy hands"), soft, blocky scans,
  and pictures screened to two tones whose blacks ran into the black blocks, so the cells' edges vanished.
- **Dressing and made-up names.** A drawn tape measure, a barcode, a spec line; names themed on the subject, or the
  same invented names on every sheet.

Still caught in the layout's round, which no step below answers yet: every cell filled and closed off by the same
gutter (bare paper on 1 to 4% of the sheet, where the originals leave 8 to 24%); a title split at a rule's word space,
read as two boxed words; one straight photograph edge cutting a whole word, read as a mask; a readable mono "Foto:"
line across the foot; one invented name per nationality; no year at all. In the pictures' round, critics still named,
each on one sheet, photographs that don't match in tone, and a smooth pale pink over a whole photograph where the
original's pink is dense and cut round one figure.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/editorial-blocks/` folder (`<style>` below): `editorial-blocks.css` (the paper, the inks,
the cells, the fills and the type voices), `editorial-blocks.js` (the photographs' surface, `<eb-window>`, the ink
switch and the block check the render prints), `fonts/` (Geist Mono) and `template/poster.html` (a box of parts,
not a layout). Pictures have their own page, [editorial-blocks-pictures.md](editorial-blocks-pictures.md). What
every poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it
where it applies.

## Steps

### 1. The facts

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/editorial-blocks.css <style>/editorial-blocks.js <dir>/
cp -R <style>/fonts <dir>/fonts
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first, and write every name, date, time and place in `<dir>/notes.md`.
Cut words before anything else: the sheet carries what a programme prints (who, when, where, how much, the credits),
never a paragraph about the event.

Fiction, when the piece is nobody's, takes words-sets-checks.md's rules and these:

- **The place's own language and names:** the names a local programme would print, first and last name of one
  origin, never themed on the subject and never Ines, Halvard or Osei. Why: critics read themed names as written to
  fit, and those three turned up on copy after copy.
- **Dates in figures with points** (4.10.–12.1., 7.–14.3., 26.09); a year only when the brief gives one. Why: an
  invented year ahead of today read as fiction.
- **A photo credit, if any,** reads "Foto: <archive>" in the imprint, never a licence.

### 2. The break

Decide it before the layout. One big move plays across the grid, made with the name or the main picture, and
everything else stays in its cell (9 of the 12 originals). It crosses 2 or more block edges and spans a third of the
sheet's width or height or more, as the originals' breaks do, so a phone sees it first.

```
What carries the subject?
├── one person or one thing, shot several ways      → THE INK SWITCH: the name's giant letters across the
│                                                      photographs' edges, black on the paper, the accent or the
│                                                      paper's white over the photographs
├── a name or a date that can run big               → A CROSSING: the name or the date, giant or stacked 3 to 5
│                                                      rows, starting on a photograph and running on over its edge
│                                                      onto the ground or the next block
└── a list: a season, a festival's programme        → AN INDEX: the items set straight on photographs bleached
                                                       to their lights
```

- **The ink switch:** `<div class="at over switch" acc="var(--blue)" style="--x:0;--y:0;--w:24;--h:34">` over the
  whole sheet, holding fitted letters placed in sheet px with no colour of their own. Each letter prints in the
  sheet's ink on the paper and in the accent where it lies over a photograph, changing exactly on that photograph's
  edge; `acc="var(--paper)"` prints white over dark photographs.
- **A crossing:** `class="at over"`, a giant line placed in cells over the blocks it crosses. Two at most a sheet.
- **Type on a photograph:** the line goes in the photograph's block, after its `<print-photo>`; `bright="0.35"`
  bleaches the photograph (darks at about L 0.55) so black type reads on it.
- **Never** a picture over another's corner (but the two numbered pictures' own overlap, step 3), a picture pushed
  past one rule, a rule drawn across a photograph, or a drawn ring or strike. Why: a round tried each as its break,
  and the critic still saw every part boxed in its own panel. The break is where the hand shows; a small one reads as
  no break.

### 3. The layout

The originals use six. In a set each piece takes a different one, chosen by the subject's own form.

- **Checkerboard** (3 of 12): two or three columns of unequal widths; picture and type blocks alternate down and
  across, stepping 2 cells or more; blocks butt with no rules. A release, a night its pictures carry.
- **Ruled table** (2 of 12): black rules are the only gutters, in two weights: the frame and the rules between the
  main columns and rows 1.3 to 1.8 times the rules inside them; cells of several sizes hold the facts and one to five
  pictures. The break runs into the spare cell: a cell nothing enters reads as a missing picture. A programme, a
  timetable, a night with set times.
- **Bands** (2 of 12): full-width rows down the sheet: the name in its own band or black bar, a band of picture, a
  band of facts; bands butt or meet at a hairline. A show or talk with a long title.
- **Letters through the pictures** (2 of 12): four or five photographs of one subject in two or three rows, bled off
  the edges, gutters of 1.4% between rows and gaps of 15 to 21% of the width inside each row; the name in heavy
  capitals (`w7` or `w8`, cap 24 to 35% of the width), one or two letters per row in the gaps, each stem over a
  photograph and ending on its edge, the rest on the paper, through the ink switch: the accent over the photograph
  where it is dark (3:1 or more), black on the paper. The name once more in the mono. One person (their own
  photographs, or an archive series of the real person the sheet is about) or one thing, a statue or a machine. Why:
  an archive series names its sitter, a named person never stands for an invented one, and a generated sitter shown
  four times was called synthetic.
- **Index** (1 of 12): one module repeated 20 to 40 times, one cell per item, 2 to 4 items in a double cell (2 by 2
  modules); photographs from bleached to dark, some items set on their photograph; the rows left over make a band
  for the name and facts. Every line one size (font 42 to 61 px). A season, a festival's list.
- **Two numbered pictures** (2 of 12): a dark sheet; two photographs numbered 1. and 2. (the grotesk at fact size),
  side by side or one over the other's corner; the name, giant or stacked, runs from photograph 1 onto the ground.
  Marks only where the subject has them, never a barcode, ruler or spec line. A release, a product, a student show.

### 4. The pictures

Make and prepare them with [editorial-blocks-pictures.md](editorial-blocks-pictures.md): the person's own
photographs first, then the image model's from that page's request, with open-licence archive ones as its fallback.

- **Pictures cover a third to three quarters of the sheet** (33 to 77%, 11 of 12), in two or more blocks. Why: no
  single picture owns the sheet; it is frames edited together.
- **Black-and-white photographs** of people or things at close or medium range (12 of 12): a face, hands, a figure,
  a machine, one object, each a different shot, caught in the act, never posed, sharp in a full-size crop. One frame
  shown twice changes scale 2 times or more, or prints as a negative (`invert`); a wide view only among close ones. A
  subject of today shows its world's things (a speaker cone, hands at a desk of dials, a crowd, a statue), as the
  set's club nights do. Why: close crops butt as blocks; near-identical crops or a posed portrait in soft window light
  read as generated, and every generated picture the rounds tried was called synthetic or stock, so every take passes
  the pictures page's "Keep one" first.
- **One subject through several blocks** (7 of 12: one person, statue or machine in different shots, or one frame at
  twice the scale or as a negative) **or many pictures of one kind** (5). The subject decides.
- **Full tone, and the type is the black:** a photograph's darkest 5% at L 0.10 to 0.28 (8 of 9 measured), its
  lightest 5% at L 0.85 or above (most reach the paper, 0.93 to 1.00), while type, rules and black blocks are #09080a
  (L 0.14), the darkest thing on the sheet. Never a halftone or photocopy screen, and never a file shown past 1.4
  sheet px per pixel: the block check measures both. Why: grey darks read as printed matter and the black as set ink;
  lights that stop at a grey turn the pictures milky beside white type; screened pictures crushed to two tones and
  ran into the black blocks, so the cells' edges vanished; an enlarged file prints soft and blocky beside the
  originals' scans.
- **A photograph that meets the dark ground or a black block is light or mid-grey along that edge** (the set's dark
  sheets, 3 of 3): choose the frame or the crop for it. Why: a night photograph's shadows run into the black and the
  cell's edge vanishes, as the screened pictures' did.
- **Texture lives in the photographs only:** fine clumped film grain (σ 2 to 7 of 255, clumping r 0.3 to 0.8 at 1414
  px wide). Every `<print-photo>` takes it from `editorial-blocks.js` (mode mono, one black ink, grain σ about 2.5 at
  1414 px): set `pos`, `zoom` and `invert`; darks lighter than 0.28 take `black="0.02"` to `"0.2"` (a lower `white`
  lifts the darks too, so raise `black` with it), lights under 0.85 `white="0.85"` (0.6 to 0.75 for a dim frame); a
  picture in the accent `ink="var(--pink)"`. Why: grain over everything reads as a filter.
- **One photograph through several blocks:** `<eb-window src='pic/a.jpg' blocks='p1 p2 p3' pos='50% 40%'>` after
  its blocks, which keep no picture or fill of their own; the picture lines up across their seams.

### 5. Ground, ink, accent and seam

One ground, one ink and at most one clean accent. Put the ground's class on `<print-canvas>` and its colour in
`ground`, with `ground-texture="flat"`.

| Ground | Class and colour | In the set | Choose it when |
| --- | --- | --- | --- |
| Paper | `paper`, `#fefefe` | 7 of 12 | by default; a show leans pale |
| Dark | `black`, `#09080a`, or `char`, `#201e21` | 3 of 12 | a night leans dark |
| Half and half | paper and dark halves, split off-centre | 1 of 12 | two things side by side |
| An accent field | yellow blocks across the grid (`fa`) | 1 of 12 | the accent is the subject's own colour |

- **The paper is neutral white** #fefefe (red, green and blue within 2 levels, 11 of 12, measured), never cream;
  type and rules #09080a on paper, paper white on a dark ground. No block in another neutral (no grey panel; on a
  dark ground no second dark) and no earth colour. Why: cream gave every one of ours away; a grey panel or an ochre
  reads as a placeholder.
- **The accent:** none (6 of 12), or one clean ink in one role (5): pale blue letters over the pictures (#88a8d9,
  the ink switch), every picture in violet (#4a2aa3), one picture in pink (#f73a6f), yellow fields (#feee00); or one
  colour photograph (1). A picture in the accent takes `ink="var(--pink)"` (`var(--violet)` for every picture in
  violet).
- **The seam,** decided by the layout: blocks butt (3 of 12), gutters of ground 0.3 to 2.2% of the width (5), or
  black rules 0.6 to 1.7% with a frame (4): `--seam` and `--frame` on `<print-canvas>`. A table takes rules in two
  weights: on a dark ground with a seam, the blocks either side of a main division take `hl`, `hr`, `ht` or `hb`
  for that side, and that rule prints 1.6 times the seam.

### 6. The blocks

Tile the whole sheet into 6 or more rectangles on one uneven grid (12 of 12). The grid is 24 columns across and as
many rows as keep its cells square (34 on the template's canvas; `--W`, `--H` and `--rows` set them for another
sheet), and px on this page are CSS px on that canvas: on another sheet, scale them by the ratio of the widths. A
block is `class="at"` with `--x`, `--y`, `--w` and `--h` in cells, pictures first, since their crops decide where
the type blocks go.

```html
<div class="at" id="p1" style="--x:0;--y:0;--w:14;--h:17"><print-photo src="pic/a.jpg" pos="40% 30%" zoom="1.4"></print-photo></div>
<div class="at fb" style="--x:14;--y:0;--w:10;--h:9"><div class="t g w5" style="font-size:44px">3.4.–19.6.</div></div>
```

- **Blocks butt, stand a gutter apart or meet at a rule,** and no type floats on open paper outside a block. Fills:
  `fp` paper, `fb` black, `fc` charcoal, `fa` the accent. Type hangs from a corner by `--pad`, one value a sheet
  (`.t` top left; `.t.r` right; `.t.b` bottom; `.t.v` up the block, `.up` to read bottom to top).
- **Ground holding nothing stays under 25%** (the set: 8 to 24%).
- **Columns are unequal** (but in the index), no seam runs down the centre, and neighbouring edges line up or step 2
  cells or more. Why: a centre split and edges that miss by a cell read as a template.

### 7. The type

words-sets-checks.md, "Words" and "Small type", hold for every line. This look's own:

- **One grotesk for every word, Geist, at the two ends of the scale,** and a grotesk mono with a slashed zero, Geist
  Mono (`.d`, 21 px), only for data: codes, a list of times, credits, the imprint. Why: a coding mono, or a small
  mono label over each value, reads as a form template.
- **The facts the viewer acts on** (date, time, place, price) are the grotesk at 42 to 47 px, each standing alone
  (9 of 12). Names and line-ups: cap 3.5 to 5% of the width (font 61 to 87 px); a longer name takes two lines. Text
  lines are `.g` with a weight, `w3`, `w5` or `w7` (in `.t`, the letters r, b and v place a line; they are not
  weights), at -0.015em.
- **The giant line,** the name or the date, makes the break (9 of 12); an index has none (3). `class="fit big w3"`
  (or `w4`, `w5`, `w7`, `w8`) is fitted by its ink; the class sets the tracking (w3 -0.10em to w8 -0.015em; add `fig`
  to w3 or w4 figures for -0.06em) and line-height 0.80. Cap 9 to 35% of the width (font 157 to 611 px), light to
  medium (6 of 12) or bold to black (6), heavy for letters through the pictures. Set tight: a light giant word's
  letters 0.05 to 0.08 cap heights apart (V and O touch, never overlap), stacked lines 1.08 to 1.14 cap heights
  apart. Why: a stock face at default spacing reads as a copy.
- **Done to the giant line besides the break, none or one:** cut by a block's edge or the sheet's, losing up to a
  third of the letter (4 of 12), or one line run up a side (6). A stacked word never sits alone in a box of its own.
- **The letters never outweigh the pictures:** giant type's ink covers at most a quarter of the sheet and never sits
  on a face. Why: a giant word with pictures in its counters is a type poster with photos behind it, another look.
- **No text in an ink class,** no letter mottled, rough, outlined, blurred or shadowed: type, rules, paper and fields
  are dead flat (noise under 0.5, 12 of 12).

### 8. Render, read the block check, look twice

```bash
node <kit>/print.mjs render <dir>          # the kit's lines, then this look's "blocks" lines
```

1. Fix every `PROBLEM` line. A line the sheet's edge cuts raises the kit's "text runs off its canvas": that one is
   meant.
2. Read the block check: pictures 33 to 77%, ground holding nothing under 25%, the break spanning a third of the
   sheet or more, each photograph's darks at L 0.10 to 0.28 and lights at 0.85 up, each file at 1.4 sheet px per
   pixel or under.
3. Where the parts and the check fall short, as makers met them:
   - The check measures a crossing by its line box, not its ink, and passes a crossing of one edge: count the edges
     its letters cross yourself (2 or more) and measure its span on the render.
   - It raises a PROBLEM for a photograph's darks only under L 0.10; darks over 0.28 pass without one, so read each
     photograph's line. A negative or a picture in the accent prints lighter by design (L 0.49 and 0.65 in the
     round that tested the pictures).
   - The ink switch takes a letter's own colour as its ink on the ground: give its letters no colour, and keep a
     letter off a seam, where it prints as a sliver. On a sheet with a frame, place its letters from the frame's
     corner.
   - The kit's "two pieces of type overlap" can fire for lines in separate blocks whose ink is far apart: put both in
     the crossing layer.
4. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers are:
   the name or the date that makes the break, what the photographs show, and when and where. Then crop one photograph
   at full size: fine grain and a sharp scan (the check measures enlargement, not a scan that was soft to begin with),
   and no shadows running into a black block.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the layout, the ground and the
break's move. No two sheets share a layout, and at most one in three is dark. What holds the set together is the
paper, the black, Geist and Geist Mono, and the photographs' surface: keep those identical.

## Never

- **Never cream paper, a grey or ochre panel, or two dark neutrals on one sheet,** and never every rule one weight, a
  seam down the centre, a diagonal through an empty cell, or a cell nothing enters.
- **Never mottled or distressed ink, a condensed black display face, a serif paragraph or a coding mono:** Geist and
  Geist Mono only.
- **Never dressing:** a barcode, a ruler, a spec line, a label over each fact, a licence line.
- **Never a paragraph about the event, a pun headline, rules between the names of a line-up,** FIG. captions, arrows
  or No. marks.
- **Never a halftone or photocopy screen, or a file shown past 1.4 sheet px per pixel,** and never a photograph
  whose shadows run into the dark ground or a black block.
- **Never a real, named person standing for an invented one:** choose unnamed people, hands, things.
- **Never a reference poster's name, logo, words, watermark or pictures,** and never a reference image given to an
  image model.

## Deliver

What words-sets-checks.md lists, with the layout and the break in one line ("ruled table on paper; the date crosses
from the drummer's photograph into the spare cell"), the block check's last lines, and every picture's record from
`pic/sources.json`, the person's own named as theirs and a generated one as generated.
