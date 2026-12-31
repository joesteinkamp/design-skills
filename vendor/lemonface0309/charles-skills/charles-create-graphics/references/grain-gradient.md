# Grainy gradient

The grainy gradient look: light with no source and no shadow, the sky just before dawn or just after sunset, printed.
One soft field of screen-bright colour under a faint grain falls into a quiet ground of paper or near-black, where
plain type states small true facts and the light gets the better of one display line. No picture but the light.
Read it whole before making one.

**Contents:** Goal · 1. The facts and the idea · 2. The light · 3. The ground and the structure · 4. The type ·
5. Let the light win · 6. Words · 7. Render, check, measure · A set · Never · Deliver

## Goal

A sheet in the line of the glowing gradient posters of Japanese graphic design: the light is the whole picture, and
one thing it does to the words says the subject. It is judged on a phone beside the originals it was studied from,
where critics ranked first the pieces whose type and light make one idea (a title set below the horizon with the sun;
a sideways numeral and an off-edge sun moving together), and marked ours down in five ways:

- **Templated.** A piece that rebuilt one known poster's arrangement beat for beat, four blocks of spaced capitals
  in the corners ("a template grid"), every line laid whole and crisp over the gradient: "a template" on sight.
- **A gradient tool's default.** Level stripes or a plain ramp the same at every x, four or five hues down the sheet
  ("a stock sunset ramp", "a spectrum"), rings round a centre past a corner, a centred round sun, a horizon that
  drops straight to near-black over a flat, unlit band.
- **A software effect on the type.** A glyph faded through a mask, a title run through a transparency ramp, a motion
  streak over half a glyph, a numeral dissolving into a floor its own colour, CJK tracked apart to fill a height:
  every filter or dissolve on a display word read as an effect or a mistake.
- **A cut that isn't one.** A title whole and centred between the margins, or centred so both ends lose the same
  sliver ("a mechanical bleed").
- **The wrong voice.** Navy ink, an extended grotesk heavier than the set's, a long dash blown up into a bar, a
  didone at caption size whose hairlines broke on the phone, facts in mixed case that read as a colophon, and a
  heavy grain that read as a filter.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/grain-gradient/` folder (`<style>` below): `field.py` (draws the field and its grain as one picture
under the type), `grain.css` (the palette roles and the three type voices), `template/poster.html` and `check.py`
(measures a render against the originals' numbers and prints a PROBLEM line for each outside them). What every
poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it
applies, and where both give a number, this page's wins.

## Steps

### 1. The facts and the idea

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/grain.css <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write the idea in one line in `<dir>/notes.md`, before
anything else: one thing the light does to the words that says the subject. A name sinks off the foot as the sun
sets; the facts take the stage light's hue. Why: the strongest original is the one where light and word make one
idea; without one, the sheet reads as a gradient with a label.

### 2. The light

Read the subject for its light (the hour, the weather, the room). That gives the field's shape, its value and its
hues:

```
Where does the subject happen?
├── at a sunset, dusk over water, an open horizon   → a sky down to a level horizon, a wide low sun on it (B)
├── in a lit room, on a stage, at a lamp            → one big orb from one side, running off it (D)
├── at night, in a dark room or a club              → near-black above, the light rising under it as a lens (C)
└── in daylight, a season, no one light             → bowed bands over pale paper (A)
```

- **The picture is only colour.** One soft field covers 47 to 76% of the sheet, with no object, figure,
  photograph, icon or hard shape in it (5 of 5). Why: anything you can name makes it an illustration.
- **One core, once.** The core is a red-orange (OKLCH hue 28 to 34, chroma 0.18 to 0.25) or a magenta (hue 357,
  chroma 0.24): one band, one glow or one sun, never repeated lower down. At most one other hue reaches chroma
  0.14; everything else is soft companions falling into a cool, pale or dark field (4 of 5). Why: two cores, or
  stripes of equal strength, read as a pattern, not as light.
- **Saturated, never bright.** The core sits at lightness 0.47 to 0.64, below the pale colours round it; the
  lightest things are the ground (0.82 to 0.95) or a pale line where two colours meet (5 of 5). Why: a white-hot
  centre turns the field into a lamp, an orb or a lens flare.
- **The light has one body, and it bends.** Bands bowed 0.04 to 0.08 of the height like rings in a lens, every row
  lighter at its sides than its middle (by 0.10 to 0.20 in lightness in the dark original); a sun or dome rising on
  a horizon; or one big orb (radius 0.45 to 0.6 of the width) whose centre sits inside the sheet near one side,
  running off it. Never level stripes, a plain top-to-bottom ramp, or rings round a centre off the sheet; never a
  step, a stripe, a dither or a spray. One level horizon is the only hard edge allowed (5 of 5). Why: a ramp or a
  corner radial is a gradient tool's default, and light seen through air and a lens has a shape; critics caught all
  three.
- **Hues round the core**, decided by the subject's place and season: red with cyan or azure; magenta with yellow
  and blue; a warm walk from lavender through peach to red; red to tan to teal; orange through red and maroon to
  pink. A sky or a glow walks one way round the warm side. Green and violet appear only inside a blend.
- **Value**, decided by the hour: dark (median lightness 0.48 to 0.62) or bright (0.73 to 0.86), never between.

Write `<dir>/work/field.json` for `field.py` (its first lines explain every key), and draw it:

```bash
python3 -I <style>/field.py <dir>/work/field.json --out <dir>/pic/field.png --preview <dir>/work/field-780.png
```

```json
{"size": [W, H], "paper": "#ECE5E1", "seed": 3,
 "layers": [{"kind": "bands", "from": 0, "to": 0.74, "edge": "soft", "fade": 0.06, "bow": 0.06, "sides": 0.10,
   "stops": [[0, "#E7A97B"], [0.22, "#E7A97B"], [0.44, "#F23C14"], [0.66, "#B45170"]]}],
 "grain": {"sigma": 4, "fade": [[0.89, 1], [0.97, 0.15]]}}
```

- Bands: 2 or 3 hues besides the ground, every colour you can name counted, the pale end too: critics called four or
  five "a stock sunset ramp" and "a spectrum". Hues more than 90° apart blend through a third (blue into magenta
  shows violet), so part warm from cool with a pale seam. B's sky and its band under the line are two layers of 2
  or 3 stops each. Stops 0.06 to 0.25 of the height apart, `bow` 0.04 to 0.08 and `sides` 0.06 to 0.20, the core
  once. Bands bow toward the line at `centre`: those above it sag in the middle (a bowl), those below it lift (a
  dome), and one exactly on it stays level, so put `centre` on a hard horizon; keep it at 0.3 or more, or low bands
  are thrown far up. `"edge": ["soft", "hard"]` lets one layer fall softly out of the paper and end on a horizon.
- A sun: a `glow` wide and low (`"r": [0.8, 0.3]` or wider, as shares of the width), its centre on the horizon 0.03
  to 0.08 of the width off the centre line, clipped at the horizon, over a band of the core running the full width.
- An orb (D): a `glow` at the centre and radius structure D gives (section 3), its stops from the centre out: a deep
  inside (to lightness 0.2), the core at 0.7 to 0.85 of the radius, opacity 0 at 1. Leave its `ease` at `"soft"`;
  `"smooth"` shows rings round a ball.
- The grain: one monochrome per-pixel grain (`size` 0) over field and pale ground alike, `sigma` 3 to 5, thinning by
  itself on near-black, so a dark ground stays nearly clean, and with `fade` toward a pale trim. Only one of the
  originals is full size, and its grain is heavy and per-pixel; one web copy keeps a faint grain and three show none
  at their size. Heavy grain read as a filter at phone size, and a coarser grain as a mottle, so the grain is faint
  and fine: its range is a judgment from that one file and those critics, not a measure of the set.
- `size` is the canvas in px, `<print-canvas>`'s `w` and `h` (W and H above); every other number is a share of
  them, so the field carries onto any sheet.

Look at the 780 preview: one core, one quiet field, and the light curving.

### 3. The ground and the structure

A calm ground of one near-neutral colour (chroma under 0.05) covers 15 to 23% of the sheet beside the field: warm
pale paper, lavender, grey or near-black (4 of 5). Put its colour in `<print-canvas ground>` and keep
`ground-texture="flat"`: the grain is in the field picture. Why: the field needs somewhere quiet to fade into;
without it the sheet is a wallpaper.

| Ground | `grain.css` | Choose it when |
| --- | --- | --- |
| Warm pale paper | `--paper` `#ECE5E1` | by default |
| Grey paper | `--paper-grey` `#C6C0BB` | a cool field (teal, azure) wants a quieter foot |
| Lavender | `--paper-lavender` `#DBD2E1` | a sky over a horizon, pale at the top |
| Haze | `--haze` `#F4EEEA` | the lightest strip where a fade ends |
| Near-black | `--dark` `#180C0C` | night: a club, a dark room, a late hour |

Where the ground and the field sit is one of four structures. The core, the display element and the facts are
placed by the idea; never rebuild a known poster's whole arrangement.

- **A, field over ground:** the field fills the top 0.6 to 0.8 and fades into a pale ground at the foot.
- **B, ground over a horizon:** a pale ground holds the top 0.15 to 0.25; the field falls from it to a level horizon
  in the lower third, where the core runs the full width (`centre` at the horizon's height keeps the cut level).
  Under the line the light carries on in a second band: another hue within 0.15 of the lightness above (the set
  steps 0.10 down, red into a deeper red), falling to a muted grey or violet only toward the foot; never near-black
  or flat and unlit under the line.
- **C, dark over light:** near-black holds the top 0.15 to 0.25; under it the light rises as one lens, every row
  lighter at its sides than its middle (by 0.10 to 0.20, `sides`): the core across the middle, a pale near-neutral
  seam (lightness 0.6 to 0.77, chroma under 0.03), then one cool colour (teal) to the foot. Never stacked stripes.
- **D, glow from one side:** one big orb, its centre inside the sheet 0.25 to 0.35 of the width from one side edge
  at 0.55 to 0.65 of the height, radius 0.45 to 0.6 of the width so it runs off that side; the pale ground holds the
  other side and the top as an L. The core rims the orb toward the ground; inside it deepens (to lightness 0.2 in
  the original) and falls to a pink or a companion at the foot. Never rings of three or more hues round a centre off
  the sheet.

### 4. The type

One display element against small true facts. The largest type is 7 to 23 times the smallest (5 of 5). Its voice
comes from what the subject is called:

```
What is it called?
├── a name or a title       → THE DIDONE: Bodoni Moda 500 (.gg-serif), one line condensed with .gg-cond
│                              (--sq 0.72 to 0.86), capitals or title case, cap height 10 to 11% of the width; or
│                              one giant word up to 28% (.gg-giant too), the darkest mark on the sheet
├── a Japanese name         → THE MINCHO: Shippori Mincho 400 (.gg-mincho), its glyphs 6 to 13% of the width
│                              tall (a font size up to 15%), set solid
└── a date and an act       → THE GROTESK: Archivo at regular width, weight 200 (.gg-grot), capitals,
                               slashed zeros, stems about 1/10 of the cap height, blocks at 3.2 to 5.1% cap height set
                               flush left at a line pitch of 0.86 em, the date said two or three ways, a long dash only
                               as a small join (NIGHT—SET); and one giant numeral 0.25 to 0.35 of the width wide in
                               the same face, cut by an edge, in --ink-pale on a dark or mid colour, never on a ground
                               its own colour
```

- **Plain, neutral ink.** Near-black with chroma under 0.03 (`--ink-warm`, `--ink-grey`), a warm grey (`--ink-pale`)
  or white at 42% over a dark field (`--lift`), so it takes the hue under it; one small line may be a deep shade of
  the colour it sits on. Never navy or a tint of the field, never on a panel, box or pill, never outlined, shadowed
  or glowing (4 of 5). Why: all the colour is in the light; tinted type competes with it.
- **Small facts** are 22 to 28 px on the template's canvas, scaled by the ratio of the widths on another (cap height
  1.5 to 2.0% of the width, the upper part of the set's 1.2 to 2.0%); 22 under a title line, so the title stays 7
  times the smallest. They are always in capitals, as every original with Latin facts sets them (3 of 3), and set
  tight (tracking 0 to 0.02 em, leading 1.0 to 1.2): the grotesk, or the didone with `.gg-small .gg-caps`, which
  fixes a small optical size so its hairlines stay whole on a phone. Spaced capitals read as a template grid, mixed
  case at text size as a book's colophon. They gather in one to three places (a row, a block or a stack), tight to
  the trim or to the display element, never one in each corner (5 of 5), and run to the trim or sit 0 to 0.04 of
  the width from it (4 of 5). This is smaller than words-sets-checks.md's floor, and this page wins: the facts are
  the record, set small so the field stays whole. Generous margins round them (6 to 10% of the width) read as a
  template.
- **The display element runs to the trim:** cut unevenly by one or both edges (3 of 5), or set trim to trim with its
  ink within 0.5% of the width of both sides (1 of 5); never whole between margins, and never centred so both ends
  lose the same amount (check.py measures both). Giant type is placed by its box; measure where its ink starts
  (`node <kit>/print.mjs look`) before trusting a margin. Cut a word wider than the sheet off-centre, never with
  `.gg.mid`. A mincho title is set solid, never tracked apart to fill a height.

### 5. Let the light win

The light wins where it meets the type (4 of 5), while the display element still reads whole:

- **The trim:** the display element runs off one or both edges, cut unevenly (section 4).
- **See-through, on a dark field:** small type may be white at 42% (`--lift`), taking the hue under it and thinning
  where the light turns pale (2 of 5: one original's facts, half of another's numeral).

The display element reads whole on all it crosses, at 3:1 or more, in one flat ink: never dissolved into a colour of
its own, masked, faded, smeared or blurred by a filter, and never a word tracked apart to fill a space. Why: type
laid whole and crisp inside a gradient reads as a template, and every filter or dissolve on our display words read
to critics as a software effect or a mistake. A title's end and a column align or clear.

### 6. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **The title is the name alone,** at most about 16 characters: a series, a play, a night, an act. Never a tagline.
- **Facts check:** dates whose weekdays fit the year, the venue, the city, a street (4 of 5). Set only the facts
  you have.
- **Nothing twice,** except the date in the grotesk voice, which may be said two or three ways (13.03——2027 and
  SATURDAY 13): a club night does.

### 7. Render, check, measure

```bash
node <kit>/print.mjs render <dir> --scale 1 > <dir>/work/render.txt 2>&1
python3 -I <style>/check.py <dir>/out/piece.png --render-log <dir>/work/render.txt
```

1. Fix every `PROBLEM` line from both. The render's `text runs off its canvas` is right for type you cut on
   purpose; its `type overlaps` compares line boxes, so check the ink by eye. Every `check.py` line is a number from
   the originals or a tell a critic caught: the grade, the core, the ground's share, how much the field bends across
   the width, the step across a hard horizon, the ink's chroma, the strong hues, the grain, the type's scale, and
   display type that reaches a trim, never cut the same at both sides.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the light, the name, the date.
3. Look at one crop of the type where it meets the light: the cut should look meant, and the facts should still
   read.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the structure (A to D), the value
(dark or bright) and the voice (didone, mincho or grotesk). No two sheets share a structure, and at most one sheet
carries a giant numeral. What holds the set together is the grain, the plain ink and the palette roles: keep those
identical. Why: three pieces that each followed one original's layout read as "one template filled three times".

## Never

- **Never a picture in the field:** no photograph, object, figure, icon or generated image. The field is drawn.
- **Never an orb or blob whole inside the sheet,** a centred round sun, rings round a centre off the sheet, or a
  mesh gradient with a blob in each corner. Never a rainbow in spectral order.
- **Never a white-hot centre,** bloom, rays or flare: the core is the most saturated colour, never the lightest.
- **Never airbrush spray, polka dots, naive drawing, cross-stitch or chrome lettering.** The softness is grain and
  blur; each of those is another look.
- **Never a heavy, bold or extended grotesk,** flush-right lines, a long dash blown up into a bar, rules, grids or
  boxes: that is neo-Swiss. The grotesk here is light, regular in width and small.
- **Never a mask, fade, blur or smear on a letter,** a word dissolving into a colour of its own, or type tinted navy
  or with the field's tint.
- **Never a display word whole between margins** or cut the same at both ends, and never a horizon that drops to
  near-black or a flat, unlit band.
- **Never a designer's, maker's or source's name,** handle, logo or signature on a sheet.

## Deliver

What words-sets-checks.md lists, with the idea in one line (what the light does to the words), the structure and
the core's hue, and `check.py`'s last line.
