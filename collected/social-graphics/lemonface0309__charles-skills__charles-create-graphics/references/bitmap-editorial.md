# Bitmap poster

The bitmap poster look: a scrappy page from a designer's daily poster notebook. One photograph run through a
cheap copier in one tinted ink, pinned to a pale ruled sheet with a headline and a scatter of small notes, the whole
sheet handled, dusty and lit. Nothing on it is crisp, not even the small type. Read it whole before making one.

**Contents:** Goal · 1. The theme, the day and the headline's form · 2. The picture · 3. The sheet · 4. The layers ·
5. The headline · 6. The light · 7. The small blocks and the marks · 8. Wear, grain, render and check · A set ·
Never · Deliver

## Goal

A sheet that looks printed in one tinted ink on bright stock and handled since: a big grainy photograph in the
tint's own dark, cut by the trim, the designer's grid left showing across the picture and through the type, one loud
headline with speckle and a scratch in its ink, a soft light, and small notes in his own voice, worn like the rest.
It is judged on a phone beside the pieces it was studied from. In this page's round, a critic who knew only that
some of the sheets were copies still caught all three of ours and none of the five originals; a critic judging craft
ranked ours above the originals (mean place 5.3 against 7.2) and called two of the three generated. Before that
round, critics picked out the copies in these ways, which the steps below answer:

- **Every part in its own cell.** The photo framed as a rectangle with type kept round it: "the headline, the
  paragraphs and the photo each keep their own cell". In all five originals picture and type share ground.
- **A machine-printed picture.** A solid black one-bit picture read as "computer-made" dithers, and a clean
  45-degree dot lattice as "one even halftone screen". Four of his five pictures are grainy photographs printed in
  the tint's own ink.
- **Grid lines that stop for type.** Ours "stopped behind each text block in a white box". In all five of his no line
  stops for type, and in three a line runs through a paragraph.
- **A bare sheet.** "The lower half dead", "the bottom third empty white", "no black to anchor", "only one image".
- **A clean, crisp finish.** "Spotless" small type, dust "evenly sprinkled", a scratch like "a smooth double
  hairline", "a smooth radial glow" and "a smooth blur halo".
- **One template.** The same top row, foot, wear or date form on three sheets was called "one system with three
  fills".

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/bitmap-editorial/` folder (`<style>` below): `bitmap-editorial.css` (the paper, the tints, the rules,
the type voices and the lights), `bitmap-editorial.js` (`<be-grid>`, `<be-wear>`, `<be-bloom>`, `<be-grain>`, the
smear and glow filters), `bitmap.py` (the picture), `tone.py` (how full the sheet is and whether it has its dark),
`fonts/` and `template/poster.html` (the parts in their layer order). The picture has its own page,
[bitmap-editorial-pictures.md](bitmap-editorial-pictures.md). What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies, and says where it departs.

## Steps

### 1. The theme, the day and the headline's form

```bash
node <kit>/print.mjs new <dir> --format poster
cp -R <style>/bitmap-editorial.css <style>/bitmap-editorial.js <style>/bitmap.py <style>/tone.py <style>/fonts <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Every size on this page is CSS px on the template's canvas, so a share of the sheet's width: on another sheet, scale
them by the ratio of the widths. The kit renders at 2x: that is the file to deliver.

The headline is the theme in its plainest words. Answer "Whose facts" in words-sets-checks.md first: a real day's
date and story are fetched, never remembered, and go in `<dir>/notes.md` with where they came from. A theme with no
day carries the day it was made.

The headline's form picks its voice, which is its face and size only; the picture decides where it goes (step 5):

```
What is the headline?
├── a name of one or two words                  → CONDENSED CAPITALS (.h-cond): cap height 15 to 21% of the width;
│                                                  two words in two lines, one word whole on one line; a letter or
│                                                  two may be swapped for script swashes, dragged (.script.smear)
├── a sentence of advice, four to eight words   → HEAVY GROTESK CAPITALS (.h-grot): cap height 2.5 to 3%, in three
│                                                  to five lines
├── a year or a number                          → LIGHT NUMERALS (.h-light): stacked, cap height 13%
├── a word you'd see on a screen                → PIXEL CAPITALS (.h-pixel): across the full width, cap height 11%,
│                                                  with the tint's glow (.halo)
└── one word for a feeling                      → ONE SCRIPT WORD (.script.smear): its capital 20 to 26% of the
                                                   width tall, dragged, in black or red
```

The faces: condensed Archivo, width 62, weight 850, capitals, tracking −0.01 em; grotesk Archivo, width 100, weight
700; light numerals Geist 300, tracking −0.03 em; pixel Silkscreen Bold and script Pinyon Script (`fonts/`). A
headline in two lines of unequal length is two `.fit` spans, one per line.

### 2. The picture

Follow [bitmap-editorial-pictures.md](bitmap-editorial-pictures.md): the theme's most literal sign, one photograph,
made by the image model from that page's request (an open collection's is the fallback), one that bleeds off the
sheet or whose subject stands on a plain ground. It prints in the tint as a grainy photograph, the photograph's own
tones in the tint's picture ink with a light screen over its darks, and goes in `pic/main.png`.

### 3. The sheet

One tint a sheet, as a class on `<print-canvas>`; the paper in `ground`, and `ground-texture="flat"` (the grain is
drawn last, step 8).

| Tint | Fill | Picture ink | Wash (a tinted paper) | Hairline on the wash |
| --- | --- | --- | --- | --- |
| `salmon` | `#E9D6CE` | black `#121211` | `#F7EFEB` | `#E5D2C8` |
| `teal` | `#AED8D9` | `#1A3C39` | `#E7F5F5` | `#C2DEDE` |
| `pink` | `#DCC6D4` | `#463841` | `#F4EEF2` | `#E1D0DB` |
| `mint` | `#BAE4D9` | `#173730` | `#E2E8E6` | `#BFD1CB` |
| `red` | `#E53654`, marks and single words only, under 7% of the sheet (class `red` after `ink-clean`, which would print it black) | `#1C2A2F` | none: white | cyan `#A9E0E4` |

The subject's own colour picks the tint; a subject with none takes the colour of where or when it lives.

- **The paper is cold white,** `ground="#FDFDFC"` (with the grain its median reads `#F9F9F8` to `#FAFAF9`), or the
  tint's palest wash (add `wash` to the class and put the wash in `ground`). Never cream, ivory or a warm grey. Why:
  a warm paper turns the sheet into a vintage print.
- **The tint is pale wherever it fills an area:** L 0.84 to 0.91, chroma 0.02 to 0.05.
- **The tint shape, if any,** is the sheet's first child: a graded panel (`.panel`, the sheet's or the headline's
  full height, strong at its foot), a soft disc behind the picture (`.disc.soft`), or a flat disc behind a black
  cut-out (`.disc`).

### 4. The layers

Bottom to top, in the template's order: paper, tint shape, second layer, picture, bloom, grid, headline, marks,
small type, the sheet's wear, grain.

- **The sheet is full, layered and anchored.** 39 to 88% of it carries tone, every third of its height at least 35%,
  and at least 1% of it is darker than L 0.25 (`tone.py` checks all three, step 8). Why: his five measure 39 to 88%
  and 4 of 5 hold that dark; ours had a bare third, one with nothing darker than L 0.48 ("no black to anchor").
- **Every sheet has a second layer beside the picture:** a second picture in one to four grid cells, printed by
  `bitmap.py` like the main one (never continuous tone), each cell its own crop, with the grid over it; a block of
  small text or code set behind the picture; or the tint's panel or disc. Why: all five of his have one; ours had
  "only one image".
- **The picture is big, cut by the trim, and shares its ground with the type.** It runs off at least one edge, or
  stands on its own plain ground (`bitmap-editorial-pictures.md`). A straight edge inside the sheet only on a second
  picture in cells. Nothing sits centred on the sheet's vertical axis. Place it at the size it was printed for (its
  2x px halved):

```html
<img class="pic" src="pic/main.png" style="left:..;top:..;width:..;height:..">
```

- **The bloom, if it is the sheet's light** (step 6), goes over the picture, behind the subject.
- **The grid comes next, over the picture, multiplied: pale hairlines rule the whole sheet, across the picture and
  through the small type.** 1.25 px lines, 0.05 to 0.12 darker than the paper, so they show on the picture's lights
  and sink into its ink. A line never stops short of a block of type, and nothing is knocked out white behind one.
  Keep one:

```html
<be-grid kind="paper" cell="90" marks="2"></be-grid>                                   <!-- graph paper -->
<be-grid kind="module" cols="4" rows="4" margin="34" pair="10"></be-grid>              <!-- quarters -->
<be-grid kind="parts" xs="0.2,0.4,0.6,0.8" ys="0.2,0.4,0.6,0.8" dash="14 4 2 4"></be-grid>   <!-- fifths -->
```

  Graph paper is 12 squares across with a small + on every second crossing; quarters' outer lines are the margins
  (2.5 to 4.5% in; this look's own margin) and their inner lines are drawn twice, 10 px apart; lines at fifths are
  solid or dash-dot. Over a dark full-bleed photograph, `blend="normal"` with a light `color`. Never `clear`. Why: in
  all five of his sheets no line stops for type, and in three a line runs through a paragraph; ours "stopped behind
  each text block in a white box".

### 5. The headline

- **Set it where the picture leaves room, in the voice its form asks for (step 1), then slide it until it crosses
  the picture or its tint shape:** a letter over the disc, a word over the picture's lights. Why: picture and type
  overlap in all five originals.
- **Print it deep:** class `ink-clean` (black `#121211`), never `ink`, `ink-worn` or `ink-press`, which cloud the
  black into a mottle a critic called "Photoshop clouds".
- **Wear it with its own seed:** the headline and a `<be-wear share scratch seed>` laid exactly over its box go
  inside one `<div class="worn">`, so the wear lands only in the ink. Toner speckle, dense in patches and absent
  elsewhere, `share="0.04 to 0.12"` (light numerals 0.02 to 0.04), and `scratch="1 or 2"`: single scratches that run
  across several letters at their own angles, waver, break and fray. Why: ours had dust "evenly sprinkled" and a
  scratch like "a smooth double hairline", and two headlines with one wear read as a template.

### 6. The light

**Every sheet carries one or two lights, each made of grain:** a bloom over a tinted picture behind the subject
(`<be-bloom>`, 35 to 60% of the width across), the tint's glow round pixel or small heavy capitals (class `halo`), a
script word or a mark dragged sideways (class `smear`), or a graded panel (`.panel`). Never a smooth radial
gradient, a blurred halo or an even blur. Why: his blurs are sprayed grain; ours were crisp, with "a smooth radial
glow" and "a smooth blur halo".

### 7. The small blocks and the marks

- **One plain sans, Poppins 400, 19 px on a 1.35 pitch** (25.6 px; `.txt`, `.label`), **in 5 to 10 blocks, printed
  over the grid.** A block is any separate piece: a label, the date, a phrase, the paragraph. Labels may be set in
  Archivo 500, tracked 0.12 to 0.2 em in lower case (`.label.wide`) or 0.02 em in capitals (`.label.caps`). (His
  paragraphs are 9 to 12 px; 19 px is this skill's floor for the face, so ours carry fewer words, not smaller ones.)
- **One paragraph of 25 to 40 words** in the designer's own voice: sincere, second person, reflective ("Sometimes
  the quietest step is the one that moves you"). Its setting changes from sheet to sheet: justified with the word
  gaps open (`.just`), centred (`.mid`), flush left, or in the pixel face under a pixel headline (`.pix`).
- **The date in one form, its ordinal raised:** `30<sup class="ord">th</sup> December, 2025`. Why: both of his
  ordinals are raised; ours were inline on all three.
- **Where they sit:** the top row 3 to 5% of the height down. Blocks at the margin start on the margin line; every
  other block sits at its own distance from the lines. One block sits on the picture: on its lights, or reversed
  white on its darks (class `rev knock`, never `ink-clean`). The rest are scattered through the fields.
- **This look departs from words-sets-checks.md's "Small type sits on calm ground":** its grid lines run through the
  small type, and the sheet's wear (step 8) breaks a few of its letters. Why: in all five of his sheets no line stops
  for type, and in four of five the damage reaches the small type; ours, on calm ground, was "spotless".
- **One family of drawn marks, or none:** two giant arrows (about 15% of the width each), thin white frames over a
  photograph, corner brackets round a phrase (`.brackets`), a crosshair ring dragged by `smear`. Over the picture,
  never alone in an empty field, worn or dragged like the headline.

### 8. Wear, grain, render and check

- **The sheet's wear, after the small type:** `<be-wear w h share="0.006 to 0.015" scratch seed>`, as large as the
  sheet, on its own, in the paper's colour, so a few small letters break too.
- **Last child of the sheet:** `<be-grain amount="12" size="1.5"></be-grain>`, one fine grain over everything, type
  and picture included.

```bash
NODE_PATH=<node_modules with playwright-core> node <kit>/print.mjs render <dir>
python3 -I <dir>/tone.py <dir>/out/piece.png
```

1. The kit's false alarms here: "the face ... is not loaded" for the faces in `fonts/`; "the picture's own edge is
   inside its box" for a print with transparent paper; "covers N% of the sheet: under 30%" (it counts ink; `tone.py`
   is this look's measure); "edge nicks the art" for one dither speck at the trim; the cap height of a raised
   ordinal. Round 4 also met these, none real: a fitted pixel line one pixel wider than its ink, art within 31 px of
   the bottom on a full-bleed picture, and a second picture's cells read as the picture's edge.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers are:
   the headline, the sign in the picture, the date.
3. `tone.py`: toned 39 to 88% of the sheet, every third 35% or more, and 1% or more darker than L 0.25.
4. Check at 3x (`node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`): the headline's black reads under lum
   20 and holds speckle in patches and a scratch; the picture is grainy tone with its screen laid lightly over the
   darks; the grid runs unbroken across the picture and through the small type, with no white box behind any block;
   the picture and the type overlap somewhere; no straight picture edge inside the sheet but a second picture's
   cells.
5. Measure on `out/piece.png`: the paper's median reads `#F9F9F8` to `#FAFAF9` (or its wash), and the tint's fills
   sit at L 0.84 to 0.91.

## A set

Write words-sets-checks.md's table first; its second column here is two things: how the picture prints (tone with
dots, tone with scanlines, tone alone, the black photocopy) and the headline's voice. Across a set, no two sheets
share a grid, a light, a second layer, a paragraph setting, a wear seed, a date form ("30th December, 2025",
"1st Jan, 2026", "04 Jan, 2026") or a top row, and no series line repeats ("Poster N / 365" on three sheets was the
first thing two critics named as a template). What holds the set together is the paper, the grain, the pale
hairlines and the small sans.

## Never

- **Never a clean 45-degree dot lattice as the whole picture, an error-diffusion dither, or an untreated
  continuous-tone inset.**
- **Never a solid black picture on a teal, pink or mint sheet, or a sheet with nothing darker than L 0.25.**
- **Never smooth light** (a radial gradient, a blurred halo, an even blur), **dust sprinkled evenly, or scratches in
  parallel pairs.**
- **Never white boxes cut out of the grid behind type, or small type left spotless while the headline wears.**
- **Never a bare third of the sheet, a mark or a block alone in an empty field, or one picture with no second
  layer.**
- **Never cream paper, a saturated colour as a fill, heavy black rules or a frame round the sheet, or a serif body.**
- **Never wit, puns or wordplay** ("weather, in one bit"): the voice is earnest.
- **Never anyone's real name, handle or logo as the designer:** the credit corner carries the person's own name
  when they give one, and is left out otherwise.
- **Never a four-point sparkle, or an even field of same-size dots on flat colour:** dots only ever carry a
  photograph's tone.

## Deliver

What words-sets-checks.md lists, with the headline's voice and how the picture prints in one line, the picture's
source and licence from `pic/sources.json` (a generated picture said so), `tone.py`'s line, and the checks of step 8.
