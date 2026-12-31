# Halftone poem

The halftone poem look: a sunlit colour photograph that hazes up into warm ivory paper, one giant serif word printed
in the photograph's own colour and standing behind its subject, two typed couplets, and in the corner the photograph
it was made again from, labelled ORIGINAL. Read it whole before making one.

**Contents:** Goal · 1. The idea · 2. The two pictures · 3. Fit, cut out and read · 4. The word · 5. The layers ·
6. The sheet · 7. Render, check, measure · A set · Never · Deliver

## Goal

A sheet like a quiet page from an old magazine: a photograph in warm, low sun grows up out of warm, grainy paper, one
big printed word stands behind its subject, and a few typed lines speak softly to the reader about the moment. It is
judged on a phone beside the pieces it was studied from. In the last round, a critic who knew only that some of the
sheets were copies caught one of our three, and accused two of the six originals. Over the rounds, critics picked out
the copies in these ways:

- **One template.** Three sheets whose frame, label and couplets sat at the same coordinates "share one template to
  the pixel"; the originals' placements "drift a few pixels from piece to piece".
- **A clean photograph under a printed word.** "Only the word looks printed." The originals run one soft print grain
  through paper, picture and ink, so the photograph looks printed with the type, not pasted under it.
- **A filter where the photograph meets the paper.** An even band of regular dots, or "a uniform worm-shaped dither".
  The originals' photographs haze into the paper through soft specks whose edge follows the picture.
- **The word set straight, or light.** Air between the letters, or a word drawn taller until it read as "a lighter
  serif with hairline strokes". The originals' word is a chunky wedge serif packed until its serifs nearly touch.
- **A speckled word.** An olive word filled with sparse specks and no screen was the one copy caught in each of the
  last two rounds: "the designer would have printed it through the same fine screen" as the red and teal words.
- **Ink weaker than its source.** "A dusty, pinkish red with pale dots, weaker than the beret", an olive gone
  near-black, couplets "a dustier, greyer rose". The originals print as deep as the photograph's own colour.
- **Vector crispness.** "The typewriter lines are crisp vector", "the dot grid perfectly even with razor edges". In
  the originals type, screen and edges are all softened by ink.
- **The ORIGINAL enlarged.** "The poster photo is just the inset enlarged." Every original's inset is the same scene
  before it was moved closer, re-posed and warmed.
- **Noon light.** Flat noon light and acid lawn green, where the originals are lit by warm, low sun.

Critics judging craft also marked the copies down for a cut-out that looks pasted on (a pale rim round a flower, a
light fringe, a subject lit unlike its scene) and for a comma at a line break the sentence doesn't take.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/halftone-poem/` folder (`<style>` below): `halftone-poem.py` (the pictures' tool, run with
`python3 -I`; its first lines list every command: `again`, `fit`, `read`, `layers`, `check`), `halftone-poem.css`
(the paper, the word, the poem's typing, the inset), `halftone-poem.js` (seeds each sheet's paper from its word,
presses and bleeds the type, lines the word's screen up with the sheet, and prints the look's checks), `fonts/` (DM
Serif Display and Courier Prime, with their OFL licences) and `template/poster.html`. The pictures are generated:
[halftone-poem-pictures.md](halftone-poem-pictures.md) has their briefs and repairs, on top of
[generated-pictures.md](generated-pictures.md). What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies. Sizes are CSS px on the
template's canvas, so shares of the sheet's width: on another sheet, scale them by the ratio of the widths. Renders
are 2x.

## Steps

### 1. The idea

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/halftone-poem.css <style>/halftone-poem.js <dir>/
cp -R <style>/fonts <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. The sheet carries no names, dates or figures, so here it decides
the photograph: their own goes in as the ORIGINAL (halftone-poem-pictures.md). Then write in `<dir>/notes.md`, in
this order:

1. **The subject:** one thing from nature or one person in warm sun, rising from the bottom edge: flowers on a stem,
   a flowering branch, birds on bright water, an armful of flowers held up, head and shoulders, a figure from
   behind. It needs a red or a green filling a large part of the frame (step 2).
2. **The word:** one plain English word of 4 to 6 letters for what the photograph will already show or feel: a
   mood, an action, a season, or the subject itself. Keep two or three in mind: the re-make's pose decides which
   letters the subject can cross, so the word is settled at step 3. Here the word is a mood or a season, not
   words-sets-checks.md's headline (a name, a fact, what happens): the poem says the rest.
3. **The poem:** two couplets that speak to the reader about the same moment, plainly: the first an observation, the
   second a small invitation ("stand still a minute, / and let it find you."). Lower case, each line 2 to 6 words (most
   3 or 4) and 14 to 27 characters, each couplet 30 to 44 characters in all, a comma or full stop at the end of each
   couplet and no comma at a line break the sentence wouldn't take ("softly, / behind" read as a slip). Never a
   slogan, never the word again. Why: short typed lines read as a caption set by hand; long ones read as a headline.

### 2. The two pictures

The sheet shows two pictures of one moment: the ORIGINAL, small and whole in the corner, and the sheet's photograph,
the ORIGINAL made again closer, re-posed or re-arranged, in warmer, sunnier light. Make both now with
halftone-poem-pictures.md: the ORIGINAL from its brief, then the re-make from it:

```bash
python3 -I <style>/halftone-poem.py again <dir>/takes/original.png --prompt "<the again prompt>"   # writes the request beside it
```

Lay the two side by side. The re-make must be closer, re-posed or re-arranged and warmer, with the plain background
still above the subject. If it is the same picture, or crops the subject's top, make it again under a new name
(`again ... --name sheet2`) with the change spelled out. Why: every original's inset is the same scene before it was
changed, and the change between them is the poster's story. A sheet whose photograph was its inset enlarged was the
first copy a critic named.

### 3. Fit, cut out and read

```bash
python3 -I <style>/halftone-poem.py fit <dir>/takes/sheet.png --original <dir>/takes/original.png --out <dir>/pic/photo.jpg
uv run <kit>/fusion/matte.py <dir>/pic/photo.jpg --out <dir>/work/figure.png --matte <dir>/pic/matte.png --pull 0
python3 -I <style>/halftone-poem.py read <dir>/pic/photo.jpg <dir>/pic/matte.png --word <WORD>
```

- `fit` crops the re-make to the sheet at 2x (`pic/photo.jpg`) and makes `pic/thumb.jpg`, the whole ORIGINAL, for
  the inset. Image models place the subject loosely: move it with `--focus x,y` (a point of the photograph, as
  fractions), `--at x,y` (where that point lands on the sheet) and `--zoom` (1 just covers the sheet), as `read`'s
  refit line says.
- The cut-out runs on the fitted photograph, so the two line up. When it takes in more than the subject (a
  reflection in water, a second bloom), add `--box x0,y0,x1,y1` (fractions of the photograph).
- `read` prints how light and how warm the photograph is and its greens, its inks with their dot and small colours,
  the word's `data-track` and `data-y`, how much of each letter the subject hides, the fade for step 5, and the
  places of the couplets and the inset. Fix every `PROBLEM`: refit as it says, or make the re-make again. Two of its
  lines are handled another way. Acid greens in a meadow or leaves: raise `--warm` to 0.9 in `read` and in `layers`
  (it took a meadow from hue 117 to 114). The greens line over teal water: a false alarm, since the water is the
  teal ink's own colour, not foliage.
- `--y <px>` tries a cap top of your own when `read`'s place hides too much of a letter, or the part that names one
  (an A's bar, an E's foot); if no place works, try another of your words.

### 4. The word

One word, `<span class="fit hp-word" id="word" data-x="27" data-w="1026" data-y="..." data-track="...">`, inside
`.hp-behind`, so the subject passes in front of it.

- **A heavy, chunky wedge serif** (DM Serif Display, capitals): its stems 0.22 to 0.28 of the capitals' height (the
  face alone 0.229; HUSH, an original, 0.25). A word the style draws taller, it also strokes, to keep that weight;
  the render prints the stems' share and flags one under 0.21. Never a light, condensed Didone. Why: a word drawn
  taller with its stems left thin read as "a lighter serif with hairline strokes".
- **Packed:** the closest pair of neighbouring serifs 0 to 6 px apart, by `read`'s `data-track` (about -0.02 to -0.07
  em), never letterspaced. Why: "air between G, A, Z and E" gave copies away.
- **As wide as the sheet:** its ink 91 to 99% of the width, its capitals 23 to 34% of the width tall, cap tops at 0.20
  to 0.35 of the height, the baseline at 0.43 to 0.54, and at least 22 px of paper between the inset and the cap
  tops. Why: the word is the sheet's second picture, as wide and as solid as the photograph.
- **Behind the subject:** the subject crosses the middle letters with its own clean edge (no glow, no shadow), its top
  22 to 77% of the way down the capitals, or rising above the word only as a thin stem or branch. The first and last
  letters stay whole or nearly (at most 30% hidden), and no letter loses the part that names it (an E's foot read
  "OPFN"). Why: the overlap makes word and photograph one scene, and whole letters read at a glance.
- **Its ink, from the photograph's largest colour mass** (a wall, the water, a field, a coat), never only a cap, and
  printed as full as its source or fuller. `read` names it: the strongest red or green that stands off both the
  ground behind the word's foot and the subject where it crosses.

| Ink | oklch | Like |
| --- | --- | --- |
| A red (crimson, scarlet, rust) | L 0.44 to 0.58, chroma 0.13 to 0.22; crimson and scarlet 0.18 or more | `#AA120C`, `#C5271D` |
| An olive, from grass, leaves or a field | L 0.38 to 0.45, chroma 0.075 to 0.10, hue 104 to 115; never near-black | `#4D5310` |
| A deep teal, from water | L 0.25 to 0.32, chroma 0.045 to 0.07 | `#072F22` |

  Never blue, yellow, ochre or brown: an "olive" `read` finds at hue 95 in a golden meadow is an ochre, so make the
  re-make again. Where the subject crosses the word it stands off the ink in value or hue (white petals, white birds,
  a face), never in the ink's own colour. Why: a red rose over a red word fused into one shape.

### 5. The layers

```bash
python3 -I <style>/halftone-poem.py layers <dir>/pic/photo.jpg <dir>/pic/matte.png --ink <hex> --dot <hex> --fade <a,b>
```

With `read`'s ink, dot colour and fade. Never `--speckle`, though `read` offers it for an olive. It writes three files
that fill the sheet and line up with no offsets: `pic/picture.webp` (the photograph), `pic/backdrop.png` (the mask
that puts the word behind the subject) and `pic/screen.webp` (the word's fill).

- **The photograph has no top edge: it hazes up into the paper.** From the first pale, soft specks the paper between
  them takes its colour (pink over a red wall, grey-blue under a sky, gold over a field); the specks deepen into soft
  winding worms, and the full colour arrives a fifth to a quarter of the height below the first specks. Its darker
  parts come in higher than its light ones, so the edge follows the picture. Read in the side margins, the first dots
  start 0.32 to 0.40 down and the margin is covered by 0.37 to 0.51. Never dots in rows, a lattice, or crisp dots on
  bare paper. Why: the picture grows out of the paper instead of sitting on it.
- **One soft print grain runs through the whole photograph,** the dissolve's own: soft worms in the middle tones,
  faint at either end, seen only close up. The photograph stays in full colour, never screened in coarse dots or flat
  inks. Why: "only the word looks printed" was said of every clean photograph; a grain that shows at phone size read
  as grime.
- **The word's screen, on every word:** lighter dots of its own hue (L +0.2 to +0.36, about two thirds of its chroma)
  cover about a third of each letter on a screen 3.3 to 5.3 px apart whose rows bend, each dot off its place, uneven
  in size, ragged and bled. Paper never shows between the dots, and the letters' edges are pushed out of true by a
  hair and soft (the style's press filter). Why: the word is printed like the photograph and in its colour; a ruled
  grid with razor edges reads as vector. Two of the originals speckle an olive word instead; the critic who saw one
  took it for another hand, and caught our speckled copy with it.

### 6. The sheet

Set `--ink` and `--small` (`read`'s small colour for the ink), the word with `read`'s `data-y` and `data-track`, the
two couplets in `#c1` and `#c2`, and `read`'s places in the page's style. Keep everything else the template has: the
paper, the filters, the poem's stroke.

- **Three bands.** The top 18% holds only the poem and the inset, on bare paper; the word crosses the middle on the
  dissolve; the photograph fills the lower half edge to edge, off the left, right and bottom, never the top. Bare
  paper is 26 to 38% of the sheet. Why: one calm field for the small type, one strong field for the picture.
- **The paper is warm ivory,** oklch L 0.94 to 0.97, chroma 0.02 to 0.05 (`#FAF2E2`), with a fine grain and a faint
  mottle seeded from the word, so no two sheets share it. Never a flat fill, white or grey. Why: a critic laying
  three copies side by side found their paper grain "pixel-identical".
- **The poem is typed heavy:** Courier Prime at 25 px on a 30 px pitch (2.1 to 2.6% of the width tall), stroked 0.55
  px and bled by the style's typing filter with an uneven ribbon; strokes measure 2.3 to 2.7 px. In the word's hue,
  typed deep: the strokes' cores at oklch L 0.39 to 0.44 for a red ink (chroma about 0.12), 0.33 to 0.36 for a green.
  `read`'s small colour is set darker than that, because the typing lightens it about 0.07. Never black, grey or
  dusty. Why: couplets typed light read as "a dustier, greyer rose", and crisp lines as vector.
- **The couplets drift:** the first 47 to 62 px from the left with its first line 100 to 122 px down, the second 64 to
  86 px lower with its longest line ending 23 to 43 px short of the inset. `read` draws them for each word. Why:
  "one template to the pixel" was the first tell on three sheets with the same places.
- **The ORIGINAL, top right:** `pic/thumb.jpg`, whole, unscreened and in its own shape, 150 to 167 px wide, 32 to 38 px
  from the right edge and 24 to 31 px down, in a 1.5 px frame of the ink, with ORIGINAL under it in JetBrains Mono
  800 capitals at 18 px, tracking 0.04 em, in the small colour. Never the mat (`.hp-inset.mat`) or one sentence-case
  couplet (`.hp-poem.one`), which the CSS and the template's comment still offer. Why: the originals in that form are
  another designer's, and critics picked out both that original and the copy made in it.

### 7. Render, check, measure

```bash
node <kit>/print.mjs render <dir>                          # the kit's lines, then this look's "halftone-poem" lines
python3 -I <style>/halftone-poem.py check <dir>/out/piece.png
```

1. Fix every `PROBLEM` line. `check` measures the render as the originals were measured: the paper's colour and grain,
   the share of bare paper, how heavy the poem is typed, and where the dissolve starts and goes whole in the side
   margins. When it says to, move both `--fade` figures by its number, run `layers` again and render; repeat until it
   passes. `read`'s fade runs high: the last round's sheets passed near `--fade 0.36,0.59`. If the render then says
   the first dots start low in the word, lower the word's `data-y` (`read --y`): those sheets passed with their cap
   tops a quarter of the way down the sheet.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers are:
   the word, read aloud; the subject; the photograph growing out of the paper.
3. Measure with `node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`: both ends of the word's ink (a critic
   measured a word of ours 20 px off-centre), the subject's edge where it crosses the letters (no pale rim, halo or
   glow, no letter read wrong), the dissolve in a side margin (specks, never rows), and the poem's typing at 4x (bled,
   never crisp).

## A set

Write words-sets-checks.md's table first; its second column here is three things: the ink (red, olive or teal), the
subject's kind, and where its top lands (inside the capitals or above them as stems). No two sheets share more than
one of the three. `read` gives every sheet its own places, tracking and paper, so never copy them across. What holds
the set together is the paper, the two faces, the dissolve, the word's screen and the keylined ORIGINAL: keep those
identical. Why: three sheets with the same places were "one template filled three times", while the same critics took
the paper, the faces and the print for one designer's hand.

## Never

- **Never a second headline, a title, a logo, a date line** or any word beyond the word, the poem and ORIGINAL.
- **Never the ORIGINAL enlarged as the sheet's photograph,** or two takes of one prompt: the sheet's is the ORIGINAL
  made again.
- **Never crisp dots on bare paper** where the photograph meets it, dots in rows, or the photograph screened in coarse
  dots or flat inks.
- **Never a speckled word, a blue, yellow, ochre or brown ink,** small type in black or grey, or the mat form.
- **Never flat noon light, shade, dusk or dark water,** and never acid lawn green.
- **Never anyone's name, logo, words, watermark or pictures,** any word or line from the originals (HUSH, DRIFT, MUSE,
  AWAKE, GATHER, SPRING, BLOOM), or a picture you didn't make given to an image model.

## Deliver

What words-sets-checks.md lists, with the word and the poem, `read`'s ink and its place lines, `check`'s lines on the
render, and that both pictures are generated (or which is theirs).
