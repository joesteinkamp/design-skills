# Duotone anime

The duotone anime look: a fan's print of a series they love. One drawn face and its name fight for the sheet, all
in one hue's ink with a charcoal on one stock: an anime still or a manga panel of an original character, pushed
through a hard cut into the sheet's inks and cropped hard, its silhouette breaking into the series' name, set in
capitals as big as the sheet allows. Read it whole before making one.

**Contents:** Goal · 1. The series, its name and its hue · 2. The ground and the grain · 3. The picture · 4. The
title · 5. The layout · 6. Small type · 7. Render, press, check · A set · Never · Deliver

## Goal

A sheet a fan would print of a show and pin to a wall: from across a room, one colour and one giant name; from a
hand's width, the drawing broken into ink and screen, and one grain through every ink and the paper. This page was
tested in blind rounds beside eighteen fan posters of real series. A critic judging craft ranked its three pieces
second, third and fourth, above five of the six originals beside them; a critic who knew some pieces were copies
still found every copy, by two things on two or more of them:

- **Wear laid on top.** The same soft round dab on every piece, and a ruler-straight fold with no cracked ink beside
  it: a layer over the print, not the print's own damage. This page has no wear layer (step 2).
- **One margin.** The title and the small type the same distance from the edge on all three, where the originals'
  margins change from piece to piece. Each piece takes its own (step 4).

Earlier rounds found copies by four more, which steps 2 to 5 answer: a plain condensed grotesk title set crisp, a
picture never pushed into flat ink, the picture boxed beside the name, and flat grain-free ink beside a grained
ground.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/one-hue-anime/` folder (`<style>` below): `one-hue-anime.css` (the palette by hue, the
type voices, the margin), `one-hue-anime.js` (worn type, the title as a window), `fonts/` (two of the title faces,
with their licences), `tone.py` (cut, print, grade, grit, press and check; `python3 -I` with Pillow and NumPy) and
`template/poster.html` (the parts, not a layout). The title is fitted by the kit's `lib/fit.js`. What every poster
in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it
applies.

## Steps

### 1. The series, its name and its hue

```bash
node <kit>/print.mjs new <dir> --format poster
cp -R <style>/one-hue-anime.css <style>/one-hue-anime.js <style>/fonts <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Sizes in px are CSS px on the template's canvas: on another sheet, scale them by the ratio of the widths. The sheet
renders at 2x. Answer "Whose facts" in words-sets-checks.md first. This look's answer:

```
Whose series is it?
├── Theirs: a comic, a show or a character they made     → their name and facts; their own drawing is the picture
│                                                           when they have one (one-hue-anime-pictures.md)
├── A real series they name (someone else's)             → say in one line that this look draws only original
│                                                           characters, and offer an invented series in its
│                                                           spirit. Never its name, its characters or its art
└── Nobody's ("an anime poster")                          → an invented series, by words-sets-checks.md's fiction
                                                            rules: search the name once, and change it if a real
                                                            series carries it
```

Then write in `<dir>/notes.md`: the name (the title), the hue it implies, one line the show would say (its tagline
or a quote), and the facts for the small type: author, studio, first broadcast, episode count, a two-line
synopsis. For an invented series the facts are fiction that agrees with itself (dates, counts, names).

**One hue at a print's values.** The hue's ink sits at C 0.13-0.25 (no piece is above 0.255; the css's muted teal
and sepia are the only inks below); the dark is a charcoal at L 0.11-0.32 with C under 0.02, or the hue's own
near-black; lights are grey stock or the hue's pale tint at L 0.77-0.93 (on a dark sheet they may be under 5% of
it). 95% of the sheet stays under L 0.93 (17 of 18), nothing is #000 or #fff (15 of 18), and a second hue covers at
most 5% of the sheet (16 of 18). Why: a screen-bright ink and white paper read as a file, not a print.

- **The hue comes from the subject's own colour:** the hero's hair, eyes or power, the world's light, a word in the
  name. The set: red 4, violet or purple 4, green 3, and one each of yellow, blue, orange, teal, cyan, pink and
  sepia. A light hue (yellow, green, cyan, pink) is the ground or prints on charcoal, never on stock, where it
  vanishes.
- Put it on the canvas: `<print-canvas data-hue="red">` sets five colours from the set's own inks: `--hue`, `--deep`
  (the hue's near-black, L 0.235), `--tint` (its pale tint, L 0.875), `--char` (the charcoal, L 0.205) and `--paper`
  (the stock, L 0.77-0.88, grey, never white). `tone.py` takes hex, not variables: copy the row from
  `one-hue-anime.css` into notes.md.
- The hue's flat ink covers 20-55% of the sheet (median 35%; `check --hue` measures it); charcoal 18-61%.

### 2. The ground and the grain

One ground a sheet, from three. Decide it with the layout (step 5) and with the set's other sheets (A set).

| Ground | Colour | Its texture | The title is | The picture is |
| --- | --- | --- | --- | --- |
| The hue (6 of 18) | `--hue` | grit | `--deep`, `--char` or `--paper` | charcoal ink with the tint's lights or none, or a still graded from the charcoal through the hue to its lights |
| Charcoal (8 of 18) | `--char` | grit | `--hue` or `--paper` | the whole picture in the hue: charcoal ink, the hue, the tint |
| Grey stock (4 of 18) | `--paper` | flat stock | `--hue` or `--char` | the hue's ink on the stock |

```bash
python3 -I <style>/tone.py grit --size <the sheet at 2x, WxH> --out <dir>/pic/ground.png --color "<the hue's or --char's hex>" --sigma 4
python3 -I <style>/tone.py grit --size <the sheet at 2x, WxH> --out <dir>/pic/ground.png --color "<--paper's hex>" --sigma 1 --specks 0.0003 --blotch 0.01
```

- Keep `ground-texture="flat"` on `<print-canvas>`: the grit image is the ground's texture, and the press (step 7)
  lays the grain over everything.
- **One grain runs through every ink and the paper alike, the darkest black included,** over each surface's own
  texture: the ground's grit (noise 4.5-9, clumping 0.25-0.7) or flat stock; the picture's screen or flat tones,
  printed with the ground's own grain (`print --grain`), so figure and ground are one grained black with no seam
  round the hair; last, after the render, `tone.py press` (3.3 at 1080 px wide in every ink). Why: the set's
  darkest ink is grained in 13 of 18 (1.5-15 at 1080 px, median 3.5); in round 2 all 3 copies had flat ink
  (0.0-0.5), and were caught by it.
- **No wear layer.** Nothing is laid over the finished sheet: no folds, rubs, flecks, fibres or stains. The sheet's
  wear is the title's worn edges (step 4) and the print's chewed ink (one-hue-anime-pictures.md). Why: of the 12
  originals looked at closely, 3 carry a mark across ink and paper (soft crumpled creases, a crack, stains), and
  none a straight fold or a round dab; a laid-on wear layer gave every copy away in two rounds (soft blobs, lit
  creases and curling hairs; then the same airbrushed dab on all three and a ruler-straight fold).

### 3. The picture

One drawn picture a sheet: a manga panel in ink (11 of 18), an anime still in painted cels (6), or a pencil sketch
(1), of an original character. Read [one-hue-anime-pictures.md](one-hue-anime-pictures.md) now. It says what the
picture must be (cropped hard, one eye showing, one hard light), where it comes from, and how `tone.py` pushes it
through a hard cut into the sheet's inks. Why: a picture never pushed into flat ink gave every copy away in the
first round.

### 4. The title

The series' or the character's name, in capitals, in a display face with a character of its own, as big as the
sheet allows.

```html
<div class="stack ttl-cut worn-1" id="t" data-x="30" data-w="1020" data-y="30" data-gap="16" style="color:var(--char)">
  <span>First</span>
  <span>Word</span>
</div>
```

- **The voice,** one per sheet and a different one on each piece of a set: Big Shoulders Stencil Display Black
  (`.ttl-cut`, a condensed stencil), Saira Extra Condensed Black (`.ttl-s`, squared letters with rounded corners)
  or Anton worn (`.ttl` with `worn-3`, the Impact voice). Never a plain grotesk set crisp (Archivo is for small type
  only). A colour on the stack (`style="color:..."`) colours every line; the ground's table (step 2) says which.
  Why: the set's titles are condensed (16 of 18), with slot counters, squared corners, cuts or eroded edges, and
  change face from piece to piece; "a plain condensed grotesk, set crisp" (round 1) and "the same plain heavy sans"
  (round 2) gave every copy away.
- **Wear by voice:** Anton `worn-3`, Saira `worn-2`, the stencil `worn-1`. The filters chew the title's edges and
  pinhole a band just inside them.
- **Size:** across, its lines are fitted edge to edge between 1.5-5% margins with a cap height of 16-70% of the
  width (median 31%); turned (layout C), it runs at least half the height in a column 11-37% of the width. A stack
  without `data-size` fits every line to the measure at its own size, so a short word comes out taller. The largest
  cap height is 8 to 50 times the smallest.
- **The margin, M:** 16-54 px (1.5-5% of the width), a different one on each piece of a set. The stack sits at
  `data-x` and `data-y` M with `data-w` the sheet's width less 2M (a turned title's run is its height less 2M), and
  `--m` on `<print-canvas>` (`style="--m:30px"`) puts the small type, a panel and a turned title on the same M; a
  line that rule 3 cuts with a sheet edge (step 5) runs off that edge instead. Why: the set's margins run 0-7% of the
  width (median 2.4%) and change from piece to piece; three copies that all sat 22 px in, title and small type alike,
  read as one template.
- **Spacing:** `data-track` 0; stacked lines 0.9-1.7% of the height apart (`data-gap` 14 to 18).
- **Japanese,** when the name has a natural Japanese form: 7 of 18 add the name in katakana or kanji as a second
  display word, vertical in 4, in the title's colour (or the ground's dark on a hue or stock ground): Noto Sans JP
  900 (`.jp-v`), 5-11% of the width a character.

### 5. The layout

**The picture breaks into the name, in every layout:** the figure's own silhouette (hair, a head, a shoulder, a
hand; never only a panel's straight edge) crosses a quarter or more of the cap height into at least one letter and
hides 10-40% of that line's ink, plain at phone size; or the letters are windows onto the picture (layout B). Then
cut the title once more: a sheet edge through 10-30% of its last line's height (never a sliver under 5%, which reads
as a mis-crop; the cut line must still read, so mind an L or E losing its foot), or worn edges. Why: 11 of 18
overlap and 15 of 18 fight; a picture boxed beside the name (round 1) and panels that only touch the letters at
their edges (round 2) gave copies away.

Five layouts. Pick by the picture's shape and by the set's other sheets: never two alike.

- **A. Name behind the face** (5 of 18). The title in 1 to 3 lines ending between 25 and 60% of the height (a stack
  that would run lower takes one line, or `.ttl-s`); the figure, cut out, stands in front of the lowest line and
  hides 10-40% of it; the crown's silhouette crosses the letters, never a straight picture edge.
- **B. Name as a window** (2). The title fills the sheet in 2 or 3 lines, each fitted to the width at its own size;
  the picture shows only inside the letters (`data-window="pic/panel.png"` on the stack), scaled so an eye falls
  inside a letter's widest stroke; the ground round them is grit.
- **C. Name in a column** (4). The title turned to read bottom to top in a column at either side (`.up`), 11-37% of
  the width (at the right, the sheet's edge may cut the letters' feet); the picture fills the rest and its hair or
  shoulder crosses the column's inner edge into the letters by 5-15% of the column's width. Small type runs up a
  40-60 px gutter or sits in a corner of the picture on calm ground.
- **D. Name as a bracket** (3). The name split: one word above the face and one cut by the sheet's foot, or a word
  repeated in slabs between panels. Panels lock into the letters (a panel's ink runs into a letter's as one shape)
  and the figure's hair or head crosses a letter (rule above): words and panels that only touch read as three bands.
- **E. Name and panel** (4). One full-width line at the top or the foot; the picture fills 60-75% of the height
  left, bleeding or in a 3 px keyline (`class="box frame"`) 0-1% of the height from the name; the head breaks out
  into the name (the box clips, so lay the head's cut-out again over it as a `.pic`, in the same place and size);
  small type in a band beyond the panel.

Place the picture to break into the title as the layout says; one eye and the letters must still read at phone
size. The template holds each part (the ground, a panel, the title, a turned title, the title as a window, the
figure in front, Japanese, small type, a full-height rule): keep the ones the layout uses and delete the rest.

### 6. Small type

words-sets-checks.md, "Words", "Small type" and "A set", hold for every line. This look's own:

- **From one credit line to a justified synopsis of 6 to 12 lines,** decided by the calm space the layout leaves: a
  band (E) or a gutter (C) takes a block; A, B and D take one or two lines.
- **1 to 4 blocks** in corners or a gutter, on the margin M (step 4), on calm ground (solid ink, flat stock, plain
  grit), never under 20 px. A justified block needs lines of 45 characters or more; a narrower one is set ragged.
- **The voices:** Archivo 600 capitals, 22 px (20-28: a cap height of 1.3-1.8% of the width), tracked 0.04em
  (`.sm`); a synopsis in Archivo at width 75, 21 px, justified (`.para`); a mono line in JetBrains Mono 21 px
  (`.sm.mono`).
- **Never a billing block:** a release date and credits laid out like an official theatrical poster read as the
  studio's key visual, not a fan's print.

### 7. Render, press, check

```bash
node <kit>/print.mjs render <dir>
python3 -I <style>/tone.py press <dir>/out/piece.png --out <dir>/<subject>.png --seed <its own>
python3 -I <style>/tone.py check <dir>/<subject>.png --hue "<--hue's hex>" --ground <box> --title <box> --picture <box>
```

1. `print.mjs` flags what this look does on purpose: a turned title's line boxes, a frame nicking the art, type over
   the picture, text off the canvas where the foot is cut, and a fourth family (Japanese). Those are the kit's
   rules, and this look overlaps and cuts; fix every other `PROBLEM` line.
2. `press` lays the one grain (step 2) through the whole render, last; each piece takes its own `--seed`.
3. `check`, on the pressed sheet, prints no `PROBLEM`. Put each box inside one surface, clear of every edge (a box
   across an edge reads 10 to 20): `--ground` on plain ground, `--title` inside one letter's stroke, `--picture` on a
   mid-tone of the picture.
4. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the series' name, the one hue, a face with one eye showing.

## A set

Write words-sets-checks.md's table first; its second column here is four things: the layout, the ground, the
title's voice and the margin, each different from the set's other sheets, and the hue follows each subject. What
holds the set together is the print: one hue at a print's values, a title as big as the sheet, a picture pushed
into ink and screen or flat bands, and one grain through every ink.

## Never

- **Never a real series' name, characters or a studio's designs.** The series and its characters are invented, or
  theirs. Never a frame or a page from a published work, and never a reference image given to an image model.
- **Never a plain grotesk title set crisp and whole, the same face on two pieces, or a picture that touches no
  letter.**
- **Never a smooth still tinted to the hue, a face left as bare paper, or a tidy manga page with every hatch line
  kept.**
- **Never a whole figure in a painted landscape** with sky, city and every detail sharp: that is a film's key
  visual. Never the title covering both eyes, or a cut-out whose straight top edge crosses the letters.
- **Never lights above L 0.93, darks that are a saturated mid-tone of the hue, or a hue ground brighter than any
  print.**
- **Never flat, grain-free ink beside a grained ground, and never a wear layer over the sheet:** soft round dabs or
  blobs, a straight fold, lit ridges, curling hairs, or the same marks on two pieces.
- **Never neon lines or a glow:** nothing in the set glows; an accent is a flat ink at most 5% of the sheet. Never
  a maker's signature, a handle, a watermark, or a source's name, logo, words or pictures on the sheet.

## Deliver

What words-sets-checks.md lists, with the pressed `<subject>.png` in place of `out/piece.png`, the series in one
line (theirs, or invented and searched), the hue and its row, the layout's letter, the title's voice, the margin,
`tone.py check`'s lines, and which picture is generated.
