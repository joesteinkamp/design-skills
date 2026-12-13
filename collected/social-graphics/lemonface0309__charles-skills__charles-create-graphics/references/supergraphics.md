# Supergraphics

The supergraphics look: one device of flat stripes at wall scale, in a stepped warm spectrum, running off the sheet
as paint runs round a corner, with the type voices of 1968 to 1985. Read it whole before making one.

**Contents:** Goal · 1. The one thing, then the device · 2. Start the sheet · 3. Make the device · 4. The spectrum
and the card · 5. The device's voice · 6. Where the type goes · 7. Small parts · 8. Render and check · A set ·
Never · Deliver

## Goal

A sheet that reads as painted, not printed with a picture on it: stripes, numbers and arcs so large that the sheet
shows only part of them, as a wall shows part of a supergraphic that carries on round the corner. Flat ink, hard
edges, six warm colours that step and never blend, on cream or black card that has been kept in a drawer. It is
judged on a phone beside cassette sleeves, Mexico '68 and the painted walls of the 1970s, and it fails in four ways:

- **A picture of stripes:** a band that stops short of the edges, sits in a frame or runs round the sheet as a
  border.
- **"A stock 70s sunset":** equal bands in spectrum order round a disc, and a set "recoloured rather than designed
  three ways".
- **"The stock retro poster kit":** small tracked caps on top, the motif, a title, a footer of phrases split by
  dots, on every sheet.
- **Gloss:** a gradient, a glow, chrome, a photograph. One smooth ramp and it is another poster.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/supergraphics/` folder (`<style>` below): `bend.py`, `arc.py` and `echo.py` (one tool a
device), `super.css` (the spectrum, the device layer, four type voices) and `template/poster.html`. Whose facts go
on the sheet, how small type may be, how a set differs and how a render is checked are in
[words-sets-checks.md](words-sets-checks.md); this page adds only what is this look's own.

Every size below is CSS px on the template's canvas: on another sheet, scale them by the ratio of the widths.

## Steps

### 1. The one thing, then the device

Start `<dir>/notes.md` with words-sets-checks.md, "Whose facts". Then write the one thing the sheet says first, in
three words or fewer, and let it choose the device:

```
What does the sheet say first?
├── one figure or letter: an edition, a route, a platform, an initial   → THE ECHO: the glyph drawn in parallel lines
│                                                                          whose contours ripple out to every edge
├── something that goes round or sweeps: a race, a track, a lap,        → THE ARC: fat bands bent round a centre
│   a tour, a record, a bend in a road                                     that lies off the sheet
└── a thing with a name or a model code: a product, a place,            → THE BEND: a band of stripes that runs in
    a programme, an opening                                                from one edge, turns once and runs off another
```

- **One device a sheet, and it is the picture.** It takes the sheet from edge to edge; the type takes the room it
  leaves. Why: two devices on one sheet are a pattern, and a device used small is a trim line.
- **The device is never a drawing of a thing.** No sun in a window, no wing, no ribbon, no road with a horizon. Why:
  a stepped sunset seen through an airliner's window was read as "neither sky nor wall", and its wing as a blade,
  a crack, a swoosh and a seesaw by four critics; a ribbon in the same colours was called generic. Stripes that
  stay stripes are the look.
- **A number of two figures** is an echo only when its figures close up into one shape (step 3). Otherwise it is
  set as a giant model number on a bend or an arc (step 5).
- **The period is in the stripes and the faces, never in a false date.** Their event keeps its own year. Why: a
  1974 on a 2026 event is a lie the first reader corrects.

### 2. Start the sheet

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/super.css <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

The template is a box of parts with no positions: one sheet, one device, one voice. Delete the rest.

### 3. Make the device

Each tool writes one picture into `<dir>/pic/` and prints what it measured. Fix every `PROBLEM` it prints before
placing anything. Two rules hold for all three:

- **Every stripe leaves the sheet.** The band enters by one edge and leaves by another; an echo's lines run to all
  four. Why: a band that stops inside the sheet is a picture of stripes, and the name means paint that runs past
  the edge of the wall.
- **Wall scale:** a band is 24 to 40% of the sheet's width thick (300 to 480 px). Why: thinner reads as a border.

**The bend.**

```bash
python3 <style>/bend.py --path "-80,1336 470,1336 1340,727" --stripe 50 \
    --colors "#f4c23e,#f29b2e,#ec6f2a,#da4a2b,#b8302f,#7c2433" --out <dir>/pic/bend.svg
```

- The path is the band's centre line: in from one edge, ONE turn of 30 to 45 degrees, out by another, both ends off
  the sheet by half the band or more. Five or six stripes of one width.
- Run it through the part of the sheet the type does not need, and leave 40% of the sheet's height clear in one
  piece (above a rising band, below a falling one).

**The arc.**

```bash
python3 <style>/arc.py --center 1620,2520 --r0 1472 --widths 160,40,60,60,40,120 \
    --colors "#f4c23e,none,#ec6f2a,#da4a2b,none,#7c2433" --out <dir>/pic/arc.svg
```

- **The centre is off the sheet and the inner radius is larger than the sheet is wide.** The band then crosses the
  sheet as one sweep. Why: a centre on the sheet draws a disc with rings round it, which is the stock sunset.
- **Unequal bands, three to five inks.** One band is at least twice the thinnest, and `none` leaves a gap of 24 to
  40 px where the card shows, like a painted line on a track. Why: six equal bands in spectrum order were called "a
  stock 70s sunset" in another sheet's colours; a fat band beside thin ones is a decision.
- **The brightest ink faces the type.** Gold on the inside of the curve when the facts sit inside it; the darkest
  ink on the far side, where it sinks into black card.
- **A band edge lands exactly on a corner of the sheet, or 40 px clear of it.** The tool prints the radius that
  puts an edge on each corner. Why: an edge that missed a corner by a sliver was read as a slip.

**The echo.**

```bash
node <kit>/print.mjs fonts jost
uv run <style>/echo.py --text 7 --size 2000 --at 0.5,0.41 --period 52 --out <dir>/pic/echo.png
```

- The picture is the sheet at 2x (`--w`, `--h`; the template's canvas when left out), on white; the page multiplies
  it into the card (`class="echo ink-field"`). Try a glyph at half size first (`--w`, `--h`, `--size` and `--period`
  all halved): it takes seconds and prints the same lines.
- **One glyph, heavy (Jost at weight 900), taking 45 to 60% of the sheet's width,** its centre above the middle of
  the sheet. Lines wrap one shape cleanly.
- **`--period 52`:** a line and a gap of 26 px on the sheet, 40 to 60 lines across. Why: fewer read as stripes round
  a blob; more turn to grey moire when the sheet is 300 px wide.
- **Seams.** Where the echoes of two parts of the glyphs meet, the lines turn in a column of Vs, and the tool
  prints each one. One figure sends a short seam from its own hollow (a 7's notch, an 8's waist) to the nearest
  side: leave it. Two figures side by side send one up and one down the middle of the sheet, where a critic called
  it a seam at phone size. For two figures, lower `--tracking` until they touch (about -0.14 for a 74): measured
  on that pair, the lines at the top edge turn 33 degrees with the figures apart and 22 touching, and under 24 it
  reads as a ripple. If the `PROBLEM` line stays, set the number as type on a bend or an arc. The seam below the
  figures is cut short by the title band (step 6). Never smooth a seam away: blurring or rounding the joins made
  drips and bands of uneven width.
- Never a font whose letters are already lines. Why: the echo's lines follow THIS glyph out to the edges of THIS
  sheet; a lined font stops at the letter.

### 4. The spectrum and the card

Seven inks, stepped. The names are in `super.css`.

| Ink | Value | Use |
| --- | --- | --- |
| Harvest gold | `#f4c23e` | stripes; the brightest, so it faces the type |
| Amber | `#f29b2e` | stripes |
| Orange | `#ec6f2a` | stripes |
| Vermilion | `#da4a2b` | stripes; a giant model number |
| Red | `#b8302f` | stripes |
| Maroon | `#7c2433` | stripes; the last step before the dark |
| Chocolate | `#3a2117` | every word on cream card; the lines inside an echo's glyph |

Plus tan `#dcc9a6` for one trim (a roundel's ring, a rule). Grounds: cream card `#efe3c9` with the kit's paper
(`<print-paper>`), or warm black card `#1d1511` (`ground-texture="card"`), where every ink takes `knock` and every
word `on-card`, which sets it in cream.

- **Stripes neighbour each other in the table's order, and each is one flat ink.** Never a ramp between two. Why:
  the step is what makes it paint; smooth, it is a gradient poster.
- **Each device takes its own cut:** a bend the whole run of six in order; an arc three to five with a gap; an echo
  four that alternate (gold, orange, vermilion, maroon). Why: three sheets carrying the same six equal steps were
  called "recoloured rather than designed three ways".
- **No cool ink.** No blue, green, pink or purple, no white, no grey. Why: the look is one warm family, and a cool
  stripe turns a wall into a flag.
- **Printed, and lived-in, never wrecked.** The device is `class="device ink-field misreg"` (flat ink a hair off
  register); big type on cream is `.ink-press`; big cream type on black is `.ink-clean knock` (the press filter
  mottles large light type); one `<print-grain amount="0.10" size="1.2">` over everything. No scuffs, folds, tears
  or stains. Why: a scuff beside a word reads as punctuation, and distress is another decade's look.

### 5. The device's voice

One headline voice a sheet, chosen by the device, plus tracked caps for the facts. All four are in `super.css`.

| Device | Headline voice | Class | Size |
| --- | --- | --- | --- |
| The bend | a model number or code in Jost Light, in vermilion or red, beside a small wordmark in the extended italic | `.model`, `.speed` | 440 to 560 px; the wordmark 58 px |
| The arc | two short words in Archivo extended italic, weight 800, capitals, stacked | `.speed` | 300 to 340 px, the longer word reaching the far margin |
| The echo | the glyph is the headline; its name sits under it in soft Fraunces (SOFT 100, WONK 1), one word bold and one light | `.soft` | 84 to 100 px |

- Facts are `.tracked.facts` (Jost Medium capitals, tracked 0.1 em, 42 px). One sentence under a headline may be
  `.soft.line`, 56 px.
- Only these three families. Never a neutral UI grotesk, a mono or a high-contrast display serif. Why: critics
  called a set in today's faces "the stock 2020s retro poster kit".

### 6. Where the type goes

Render the device alone first (`node <kit>/print.mjs render <dir> --step 1`: the template marks the device as step
1) and mark the card it leaves bare.

1. One margin, `--m`, 64 px. An italic headline's box starts a few px before it (58 px for a 332 px headline), so
   that its ink, which leans away from its box, lands on the margin: check on the render.
2. **The headline takes the largest bare area,** on the margin, on the far side from where the band is thickest.
3. **The facts take the second bare area and follow the device's edge.** Inside an arc: right-aligned, the
   shortest line on top, each line starting the same distance from the bright edge, so the block steps with the
   curve. Beside a bend: in the clear 40%, under the headline and on its left edge; a sleeve's parts (step 7) go on
   the far side of the band. Under an echo: a band of bare card across the foot, 16 to 20% of the sheet's height,
   the name at its left and the facts at its right. The echo's box ends where that band starts, so the lower seam
   is cut short.
4. No type on the stripes. Why: every stripe changes the ground under a word, and a word across six inks is read
   in none of them.
5. A header row shares the centre line of the mark beside it, and label rules start at one x.

### 7. Small parts

A sleeve's furniture is small type with a job. Use a part only when the subject has the thing it names:

| Part | It needs |
| --- | --- |
| A roundel with a figure and its unit (`2×45 MIN`) | a real quantity of the subject: minutes, laps, kilometres |
| Label lines to write on (`SIDE A ____`) | a thing that gets written on: a tape, a ticket, a tag |
| Checkboxes | a real either-or of the subject |
| A small striped mark (a disc cut by three paper lines) beside a wordmark | a maker's name |

- Three parts a sheet at most, and none on a sheet whose device already fills four fifths of it.
- A second language only when they give the line. Why: a line nobody checked is the one a native reader corrects.
- Never a real maker's model code, logotype or symbol, and never an Olympic mark.

### 8. Render and check

Follow words-sets-checks.md, "Render and check". This look adds:

- On the phone copy, count the stripes. Each ink is its own stripe; two that merge are too close in the table
  (swap one for its neighbour's neighbour) or too thin.
- At full size, walk every edge of the sheet: no paper sliver where a stripe meets it, and no stripe ending inside.
- The render's "type overlaps" lines for a stacked italic headline compare line boxes: check them by eye.

## A set

In the set table of words-sets-checks.md, the second column is the device. This look adds:

- No device twice until all three are used, and each sheet has its own cut of the spectrum and its own voice. At
  most one sheet in three on black card.
- Each sheet's facts say different kinds of thing (one a date and a price, one a place and an hour, one what is in
  the box). Why: two sheets that each printed a date, a venue and "N pm" were read as one template, even with the
  layouts different.
- Give each sheet its own `seed` on `<print-canvas>` and `<print-paper>`, so no two show the same paper.

## Never

- **Never a gradient, a glow or a photograph.** Every mark is flat ink with a hard edge, and nothing on the sheet is
  a picture of a thing. Why: that is what keeps a sheet of stripes from becoming a gradient poster or a glossy one.
- **Never stripes in a box:** no frame, window or panel round them, and never a stripe border. They run off.
- **Never a ruled grid, a table, brackets or a mono face.** The facts are tracked caps hung in bare card. Why: rows
  and rules make the sheet a document, and this one is a wall.
- **Never two devices, and never a device drawn as an object.**
- **Never equal bands in spectrum order round a centre on the sheet.**
- **Never distress:** no tears, folds, stains, halftone dots or photocopy grit.
- **Never copy a sleeve's or an identity's layout, words or marks.**

## Deliver

What words-sets-checks.md lists, and the device with the command that drew it, so the stripes can be redrawn at
another size.
