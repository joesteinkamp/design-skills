# Spectrum glow

The spectrum glow look: one light in a quiet room. A single big glow runs the whole spectrum from a hot edge through a
pale, near-white core into blue and violet, cut somewhere by one steep edge (a horizon, a rim, a column's base), on a
near-black, paper, grey or sky ground; the type is one dense block of real facts in two scripts, or almost nothing. No
picture but the light. Read it whole before making one.

**Contents:** Goal · 1. The facts and what the light is · 2. The layout · 3. The light · 4. The ground and the grade ·
5. The type · 6. Words · 7. Render, check, look · A set · Never · Deliver

## Goal

A sheet in the line of the light-and-colour posters of Japanese graphic design: the light is the picture, and it is a
picture of the subject. The look was studied from ten posters, and every count below is of those ten. Three rounds
of pieces were judged blind beside five of them; none passed. The critic told that some pieces were copies caught all
three of ours in every round and accused none of the originals; the critic judging craft placed the round this page
comes from 7.33 on average against the originals' 3.60, the closest of the three (the others 9.00 and 8.33 against
3.00), and ranked one of its sheets fourth of ten: "Best modern idea: a night disc holding dawn in a sunset halo".
Critics marked copies down in these ways:

- **A glow soft everywhere.** A horizon "feathered over 20 to 30 px", "a tall dome rising from one central point", a
  column as "a broad, soft ball", or run off the top as "a gradient bar". The set's light lies flat along one steep
  edge.
- **A spectrum that isn't one.** Magenta and plum with "no continuous spectrum and no yellow or green"; "a textbook
  spectrum in near-equal bands"; a corona "in the same order all the way round", so "the light has no direction", or
  a hue per side, "a blurred colour wheel".
- **An empty half.** "Half a sheet of flat plum", a second glow as "a faint ghost on flat navy", "a flat navy dead
  zone", "the disc is empty black".
- **Grain from a filter, or none.** "Coarse speckle covers everything, even the base", "blind to luminance"; and, of
  every piece of ours in the last round, "none ... shows any trace of print or scanning".
- **One template.** Type "spread word by word across the full width, over a three-part footer"; "the same headline,
  info-line and corner-credit template" on three sheets; spaced capitals on bare black, "a stock move"; "exhaustive
  fact blocks with filler colophons".

A line marked **untested** corrects a rule of the tested guide that a recount of the ten contradicted; no scored round
has proved it.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the skill's
`style/spectrum-glow/` folder (`<style>` below): `light.py` (draws the ground and every light, body and beam as one
picture under the type, mixed in OKLab and dithered once, with a grain that follows the tone), `lights/` (a starting
light for each layout), `spectrum-glow.css` (the grounds, the type colours and the type voices), `check.py` (measures
a render the way the ten were measured: a PROBLEM line for every number outside their range, a RULE line for every
number outside what 8 or more of them do) and `template/poster.html` (a box of parts: keep what your layout names,
delete the rest). Each tool's first lines explain it. Px are px on the template's 1080-wide canvas and scale with the
width; W is the sheet's width, H its height. What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies, and where both give a number,
this page's wins.

## Steps

### 1. The facts and what the light is

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/spectrum-glow.css <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/notes.md`, before anything else, what the
light is a picture of (10 of 10): a dawn for a morning or a beginning, an eclipse for a passage or a night, a lamp's
column for a lamp, the letters of the name made of light. Why: a critic ranked first the original whose light is its
subject ("triangle as prism and mountain ... flame rising through: one idea, resolved") and read another's two dawns
as a college's two years.

### 2. The layout

```
What is the light a picture of?
├── a dawn, a dusk, a sea, a sky: a morning, a beginning   → A. HORIZON: the light rises from a straight edge across
│                                                            the whole width
├── a passage, an eclipse, a night, something round and   → B. ECLIPSE: a round dark body holding light, its corona
│   dark                                                     rising off its rim
├── a lamp, a lantern, a beam of light                      → C. COLUMN: a column of light standing on a white base
└── the name itself, one to three characters                → D. LETTERS OF LIGHT: the glyphs as stepped see-through
                                                             copies
```

Copy the layout's starting light, `<style>/lights/<layout>.json`, to `<dir>/light.json`. Take the arrangement, never
one original's numbers: move every number inside its range, and the light's colours with the subject. Where a starter
contradicts an untested line below, the line wins; each layout says where.

- **A. Horizon** (3 of the ten). A straight edge across the whole width at 0.45 to 0.52 H; the light rises above it
  (3 of 3; check.py lit_below) over 0.15 to 0.42 W, its stops in step 3's order. The core is a lens at the source,
  never a white band across the sheet (check.py pale_band): `peak` keeps it there, the sides dimmer and cooler (violet
  on the two-sunrise original). Why: "fat white band runs nearly edge to edge" was caught. Below the edge a
  short dark band, then the lower half has a job, never an empty field ("half a sheet of flat plum"): a second sunrise
  low on the sheet, the dense block on near-black, or a body holding light (a triangle holding a sky and a flame).
  `lights/horizon.json` (near-black), `lights/horizon-field.json` (a sky).
  - **Untested: the edge is crisp,** 1.3 to 3.5 px (two of the set's horizons, measured, rise in 1.3 and 1.8 px),
    never a limb. The tested guide allowed a limb of 8 to 11 px, which none of the three has, and light.py's notes
    still offer it; ours read "feathered over 20 to 30 px".
  - **Untested: the light lies flat along its edge:** `dome` 0 to 0.06. The two-sunrise original's half-strength line
    climbs 0.09 W above its edge at mid-width and none at the sides; ours at `dome` 0.13 climbed 0.22 W and read "a
    tall dome rising from one central point". light.py's notes offer 0.1 to 0.25, and the starters use 0.10 to 0.16.
  - **Untested: the second sunrise is as bright as the first** and fades farther, whole inside the sheet. The lower
    half's brightest light is 0.85 to 1.17 of the upper's on all ten (the two-sunrise original's 1.04), and that
    original's second sunrise fades up about 0.4 W where its first fades 0.15 W. The tested guide asked for a dimmer
    one, as the starters and light.py's notes still do: ours at 0.72 read "a faint ghost on flat navy", and one run off
    the foot left "a flat navy dead zone". Give the starter's lower horizon the upper's alphas and a wider `peak`.
- **B. Eclipse** (2 of the ten). A round body 0.76 to 0.81 W across, centre x 0.48 to 0.58, y 0.55 to 0.60, that
  holds light: clip a horizon, a beam or a column inside it (`clip`), never an empty or flat disc ("the disc is empty
  black"), and never open it to an edge (one original's alone). Its corona runs the spectrum outward over 0.12 to
  0.22 W (`out`; on black, from the rim: red, orange, yellow, lime, blue, violet), in irregular plumes and rays
  (`streaks`; "evenly spaced spikes", "a spiky ring" and arcs added on gave ours away). On paper the corona is colour
  darker than the paper (gold, coral, teal, blue), the rim crisp, and the type never in the paper original's centred
  lines. `lights/eclipse.json` (black), `lights/eclipse-paper.json`.
  - **Untested: the corona rises from one side** (the upper left on both) and leaves a quarter of the rim bare (one
    keeps 1.8% of its bright light there, the other none): `reach` near 0 over a quarter of the directions, opposite
    where it rises. Its rim is hot where it rises, and each ray turns the spectrum outward from there (`out` and
    `turn`: the paper one's rays turn 39 to 143 degrees, the black one's 205 to 301), never a hue per side of the rim.
    Both starters ring the whole rim, and the paper one's rim runs a hue per direction: ours read "in the same order
    all the way round" and "a blurred colour wheel". A corona's seed moves its whole shape; draw two or
    three and keep the one that rises from one side.
- **C. Column** (2 of the ten). A column 0.40 to 0.73 W wide on the centre line, down to a white semicircular base at
  0.75 to 0.85 H, crisp only along the base's lower arc: from just above it the glow spills off the sides (`body` 0
  to 0.04, `side` 0.10 to 0.14, `haze`). Its colour changes up the column and a little across it (`across`). On a
  grey or paper ground the stops are pastel (pink, lemon, lime and white; no blue or violet). Type: one block over the
  light, a vertical Mincho title (em up to 8.6% W, tracked +0.6 em) or labels (cap 6 to 6.5% W). Why: a column "cut
  hard with no glow spilling onto the grey" was caught. `lights/column.json`.
  - **Untested: its top dissolves inside the sheet** (`top` 0.05 to 0.1, the last stops to alpha 0): the grey
    original's light is gone 0.16 H below the top edge, and light runs off the top over the centre on one of the ten,
    a letter of light. The tested guide also allowed a top off the edge at strength, and ours read "a gradient bar".
  - **Untested: the white-based column stands on grey or paper.** On near-black the set's one column is red, green and
    blue beams crossing into a waist with no base (`beam`), which no round has made. The starter stands on near-black
    with its top off the sheet (`top` -0.3): move both.
- **D. Letters of light** (2 of the ten; no round has made one). One to three glyphs of the subject, 0.30 to 0.76 W,
  each 12 to 29 see-through copies squeezed about its spine, outer edges stepping 0.02 to 0.03 W, edges 4.5 to 13 px.
  On paper they multiply to a dark spine (L about 0.3); on a sky they screen toward white. A glyph runs off the top or
  bottom. Type: two small vertical lines at the side edges, a lowercase italic (size about 1.6% W, +0.3 em, reading
  upward) and a Mincho line (em 2.2 to 2.4% W, +2 em). `lights/copies.json`.

### 3. The light

Every layout keeps these four. light.json sets them; check.py measures them.

1. **The light is big, central and one.** It spans 0.40 W or more (10 of 10; the middle half 0.62 to 1.0), its
   weight sits at x 0.48 to 0.52 (10), it runs off an edge (7), and one part holds 70% or more of it (8; letters of
   light split it between glyphs). Off the foot the frame cuts it at strength (check.py edge_fall), or it dissolves
   inside the sheet first. A dark body the light rims always holds light (check.py body). Why: a flat disc, and "the
   disc is empty black". **Untested:** nothing runs off the top over the centre (1 of the ten, a letter of light); the
   tested guide let the frame cut it there too.
2. **One long fade against one steep edge, the light uneven along it.** Somewhere the light ends in a steep edge
   0.25 W long or more, rising in 1 to 13 px (check.py finds one on all ten): a horizon, a rim, a base's arc, a waist,
   the aligned ends of stepped copies. Along it the light is strongest at its source, never even (check.py
   edge_even). Elsewhere it fades, twice as far one way as another (9), and past the edge it leaves a trace or spills
   (check.py tint_out; the grey original's column tints its grey dE 0.066 at 0.02 W off its sides). Why: "a glow soft
   everywhere" was the first reading's surest tell. **Untested:** a horizon, and any edge on paper or grey, rises in
   1.3 to 3.5 px (5 of the ten); steep and soft, about 4.5 to 7 px, only on black, at a rim or crossing beams; letters
   of light 4.5 to 13. The tested guide set crisp at 1.0 to 2.5 px and let the subject choose a soft 4.5 to 11 px.
3. **The light runs the spectrum through a pale core.** From its hottest point it passes red, orange and a pale
   yellow, then the near-white core, then pale blue or cyan, blue and violet into the ground: the two-sunrise original
   does it in 0.33 W (a hot red line at the edge, salmon, cream, white, pale blue, blue, violet), the halo on black red,
   orange, yellow, lime, blue, violet, the grey original's column pastel pink, lemon, lime and white. Yellow shows on
   all ten: yellow, green and cyan are 2 to 60% of the coloured pixels (median 14; check.py ygc). Magenta is a trace,
   1.3 to 7.7% of them (9; check.py magenta_share), only where warm meets cool; green under 4.5% of the sheet (8). The
   hue turns 1.5 to 5 times more along the fade than round the form (check.py hue_out); peak C 0.13 to 0.18; the
   brightest 5% near-neutral (8). Why: three pieces at 25 to 51% magenta read "no continuous spectrum and no yellow or
   green".
4. **The light is one smooth blend; its grain is fine and follows the tone.** No bands, dots, spray or speck. Noise
   in levels at 1080 px wide: the light 0.06 to 0.9, the ground 0.16 to 3.3, changing 2.5 to 16 times across the
   sheet, none on a white base or the core (check.py grain_light, ground_noise, grain_even); light.py's default
   `grain` lays it so. Why: an even grain, 1.5 in the light, read "coarse speckle covers everything, even the base",
   "blind to luminance", and a clean ground read as built in code.

The light's hues, in rule 3's order: a hot red line #C94A6E to #D24A33, red #D9573E, orange #E2744A, salmon #EE9A82,
amber #EBA35C, pale yellow #F4DC88 to #F8E57D, gold #E0A02C, the core #F2F1EC to #FFFFFF, pale cyan #C9EBE6 to
#8ED3D6, cyan #64A9BB, pale blue #C2CBE8, blue #4F66D0, violet #7C5CBC, indigo #3E3F95 into the ground; green #7EA264
only briefly. On grey or paper, pastels: pink #E8B4C0, lemon #F0EEBD, lime #E8EDBF. Letters of light multiply tints
(L 0.70 to 0.87): #F5D55A, #F08A6A, #E77BB0, #B58BE0, #7FA8F0, #6CCBEF, #6FD3B5.

```bash
python3 -I <style>/light.py <dir>/light.json --out <dir>/pic/light.png --preview <dir>/work/light-780.png
```

light.json's `size` is the canvas's, the same as `<print-canvas w h>`. The ground and the light are this one picture;
nothing else on the sheet is a picture. Change `seed` on every piece.

### 4. The ground and the grade

**The ground is quiet.** Neutral on 8 (C under 0.03): near-black L 0.15 to 0.22 (5), paper L 0.93 to 0.94 or a
mid-light grey L 0.74 to 0.80 (3); the other 2 a coloured field graded down the sheet (its commonest colour covers
0.17 and 0.23; check.py field_flat). No pure black (9), never #FFFFFF paper, no vignette (10). Never an original's exact
ground: a critic matched a copy's grey to an original's.

| Ground | Colours (`spectrum-glow.css`), moved a little per piece | Choose it when the subject happens |
| --- | --- | --- |
| Near-black (5 of the ten) | #111013, a warm #1F1A1B, a teal #091D1E | at night or in the dark |
| Paper or a light grey (3) | #E9EAE8, a warm #EFEBE2; a grey L 0.74 to 0.80, e.g. #ADAEB1 | by day, indoors; grey under a pastel light |
| A coloured field (2) | a violet #3D3559 to #7D738F, or a sky (#1F2350 to #6A5486; #31366E to #0058A8 to #2FBACD), as ground stops | in the sky itself |

**The grade:** L mean 0.37 to 0.57 (median 0.52), the darkest 1% L 0.12 to 0.30. A pale sheet carries a big dark body
or a dense light (L mean up to 0.82), a dark one a big light (0.35 to 0.43; an eclipse on black 0.22 to 0.32).

Set the template's `<print-canvas ground=>` to light.json's ground; when it is graded, the colour under the type.

### 5. The type

1. **The light never touches the type; one line crosses the light.** No glow, fringe, blur, shadow or tint on any
   letter (9; one original's blurred title is itself the light). One line or block crosses the light's outer fade or a
   field of its colour, unchanged, never its core (7 of 10, every horizon and column; check.py type_in_light). The
   title is white or one hue the light carries (9), grey or near-black only for the smallest lines (check.py
   type_tone). Why: type kept all on bare ground was caught, a title "parked about 120 px out in the black".
2. **One dense block of real facts, or almost nothing.** Dense on 5: 8 to 30 short lines, about 400 to 1000
   characters, in two scripts (the name, dates with days and hours, the venue and address, the programme, prices, the
   organiser and supporters), at one or two small sizes, leading 1.15 to 1.3, packed one way: a masthead across the
   head, touching columns along the foot with gutters of 1.5 to 3% W, or one block in a corner. Almost nothing on the
   other 5: a title or a few big letters and a line or two. Never a few short items strung across the width (none of
   the ten; check.py type_spread): the title is one solid phrase, and only two to four big letters stand spaced (cap 6
   to 11% W). Why: "spread word by word across the full width, over a three-part footer".
3. **Sizes and margins.** Smallest cap 0.6 to 1.4% W, largest 9% W, light or regular, three to six sizes (check.py
   type_levels), a credit line at the smallest (8); each block 0.6 to 6.4% W from its edge, at its own distance. Why:
   one margin for every block read "templated". These sizes win over words-sets-checks.md's floors: the kit prints a
   PROBLEM for a smallest cap under 1.2% W, which this look's facts are; answer every other kit PROBLEM.
4. **Untested: the title leads in Japanese, or in Latin capitals.** Japanese is the largest type on 6 of the 8 that
   carry it, and Latin leads only in capitals: none of the ten sets a title in title or sentence case, or in a top
   corner with the date opposite. All three sheets of the tested round set a title-case Latin headline in the top left
   corner, and both critics named it: "the same headline, info-line and corner-credit template". The template's
   "Event Name" is a placeholder: set the title in capitals, or lead with the Japanese.

One Latin voice a piece, from the kit's faces in `spectrum-glow.css`:

| Voice | Class | For |
| --- | --- | --- |
| A geometric sans (3 of the ten) | Jost: `.sg-sans` 400, `.sg-sans-light` 300 | facts, a date in light figures, a Latin name |
| A plain grotesk (3) | Archivo: `.sg-grot` 400, `.sg-grot-light` 300; `.sg-label`, one spaced label | facts, dates, labels, short titles |
| A didone | Bodoni Moda: `.sg-didone` | a spaced Latin title, an italic line of copy |
| Mincho (5) | Shippori Mincho 400: `.sg-mincho`, `.sg-vert` vertical | Japanese titles and lines |
| A gothic (3) | Noto Sans JP at the Latin's weight on its line (`.sg-gothic-regular`, `-light`); 500 for a name (`.sg-gothic`) | Japanese beside Latin facts |
| A humanist italic | Archivo italic 300: `.sg-italic`, with `.sg-up` | one lowercase line up a side edge |

Blocks take `.sg-block` (leading 1.22). Never mono: one original's alone, and of mono columns a critic said "the
designer never uses a face like that". Type colours: the title white, #E5D3D0 or one hue of this light (#D7BF73,
#286B9E, #3E634B); a grey #6E6E6E or a near-black #1C1B1F or #23131E only for the smallest lines; never #000. Every
text element carries `data-layer="type"` and the light's `<img>` `data-layer="light"`, so check.py can measure them
apart.

### 6. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **An event's facts:** its name (an exhibition, a competition, a college, a tour), dates with days and hours, a venue
  and its address, prices, the organiser and supporters, sometimes a line of copy.
- **Two scripts on 8 of the ten,** Japanese with Latin; Latin alone on 2.
- **For a piece that is nobody's,** a real city, a venue invented as a place and a trade, and figures that agree.

### 7. Render, check, look

```bash
node <kit>/print.mjs render <dir> --layers --scale 1 > <dir>/work/render.txt 2>&1
python3 -I <style>/check.py <dir>/out/piece.png --layers <dir>/out/layers --render-log <dir>/work/render.txt
```

1. Fix every PROBLEM line, then every RULE line your layout isn't named in: a column, white; an eclipse on black,
   C_bright; a coloured field, ground_C. check.py gives the piece the file history a judge's copy has (shrunk and
   saved once as JPEG) before it measures, so its numbers are a judge's; deliver the clean render.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers are:
   what the light is, the name, the date.
3. Look at full size where the untested lines ask, because check.py doesn't measure them: the edge's rise, a
   horizon's dome, the lower half's light against the upper's, a corona's bare quarter, a column's top
   (`node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`).

Known faults: the template's `.dense` sets both `left` and `right`, so columns can run off the sheet (give it one side
and a width); on a graded field check.py's ground can flip between the sky's head and the dark band, moving main,
vignette, tint_out and the grain readings with it; light.py's `peak` scales `down` too.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the layout (A to D), the ground
and the grade. No two sheets share a layout. Spread the grounds (near-black, paper or grey, a coloured field), the
Latin voice (a geometric sans or a grotesk), the Japanese (Mincho or a gothic) and the words (dense or almost none)
across the set, and never give the next sheet the last one's voice. What holds the set together is the spectrum's
order, the pale core, the one steep edge and the quiet ground: keep those. Why: three sheets in one kit of Jost and
Mincho were grouped as "the same type kit", and three with one title arrangement read as one template.

## Never

- **Never a picture from an image model, a photograph or an illustration:** light.py draws every light, sky and body.
- **Never airbrush** (dots, speckle, a sprayed or stippled fade), polka dots, naive drawing, cross-stitch or Y2K
  chrome.
- **Never a light that stops inside generous margins,** two to five small lights, a fade that ends just past the
  frame, a second light competing with the first, sparkles or flares.
- **Never a light without yellow,** pink or magenta rims or bands, the light hottest in a saturated colour, red beside
  green, stripes of equal width, one hue a ray, every column of a light the same, or a crisp edge with nothing past it.
- **Never a white band across the sheet,** an empty band under a horizon, an empty or open disc, evenly spaced spikes
  or arcs.
- **Never a charcoal or mid-grey ground** (L 0.24 to 0.74), a flat field or a vignette; never grain over the core or a
  white base, or stronger in the light than on the ground.
- **Never glow, blur, shadow, outline, a colour fringe or an RGB offset on type,** pure black type, type over the
  light's core or all of it on bare ground, a headline over cap 9% W, bold type, mono, spaced capitals up a side edge,
  a title letter-spaced into words, footers in three spaced columns, or one margin for every block.
- **Never one original's layout, ground or light numbers,** or the same layout twice in a set.
- **Never a designer's, maker's or source's name,** handle, logo or signature, and never a real venue, brand or person
  as the piece's own.
- **Never its neighbours:** ruled hairlines and flat stepped inks are line and spectrum; edgeless grainy bands round a
  red or magenta core are grainy gradient; a night photograph whose one glowing subject spills onto what is beside it
  is ethereal.

## Deliver

What words-sets-checks.md lists, with what the light is a picture of in one line, the layout and the ground, and
check.py's last lines. No picture is generated or sourced: say so.
