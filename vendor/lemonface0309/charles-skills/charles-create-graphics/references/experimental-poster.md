# Experimental poster

The experimental poster look: a diary kept in posters. One photograph, most often a person shown only in part, pushed
through one hard treatment (burned to white, a one-ink print, a tint or map, a cut-out, a blur), on clean flat
ground, with one short line of feeling said once in a small, tight grotesk at the trim, at most one hue, and a row of
tiny credits. Read it whole before making one.

**Contents:** Goal · 1. The line and what the picture does · 2. The picture · 3. The ground and the hue · 4. The
layout · 5. The type · 6. The flat parts · 7. The credits row · 8. Words · 9. Render, check, look · A set ·
Never · Deliver

## Goal

A sheet from someone's daily practice: one feeling a day, said once, the picture pushed hard, the words small, tight
and clean. The look was studied from 49 posters of one designer's daily series, and every count below is of those
49. Pieces made from this page were judged blind beside them in three rounds; none passed. The critic told that some
pieces were copies caught all three of ours in every round and accused none of the originals; the critic judging
craft placed this page's round 6.67 on average against the originals' 5.33, the closest of the three. Critics marked
copies down in these ways:

- **Type kept apart from the picture.** "Type, picture and shape kept in separate zones", words "alone in a corner",
  "a heavy condensed bold headline" that "never touches the photo". The designer's line lies on the picture.
- **Letters fused or spaced by default.** "A lowercase display sentence with a full stop, tracked so tight the
  letters fuse"; before that, "default tracking and open spacing".
- **The credits row.** Named in every round: a label/value grid with fields made up about the subject, one row's
  words used twice, a stamp in two stacked lines beside a barcode. The designer's row is his own label (a series
  name, his numbering, the year, his name), which a piece of ours never carries.
- **A clean surface.** "Flat flash light with no grit", "clean blobs with no grain", "featureless blur": the
  designer's pictures carry detail or a printed texture wherever the eye rests.
- **A soft push.** "Only a high-key grade", "a cut-out traced with a thin white contour", a burned figure as "a flat
  mask"; and shapes the processing made that no camera makes, called generated.

A line marked **untested** corrects a rule of the tested guide that a recount of the 49 contradicted; no scored round
has proved it.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the skill's
`style/experimental-poster/` folder (`<style>` below): `experimental-poster.css` (the grounds, the hue families, the
inks, the type voices and the credits row), `treat.py` (frames the photograph and pushes it through one
treatment), `check.py` (measures a render the way the set was measured and prints a PROBLEM line for every number
outside the set's range) and `template/poster.html` (a box of parts: keep what your layout names, delete the rest).
What every poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it
where it applies.

## Steps

### 1. The line and what the picture does

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/experimental-poster.css <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first: the line is the person's own words when they give them. Then
write in `<dir>/work/notes.md` the line and what the picture does to act it out.

- **The line:** a feeling, a memory or a piece of self-advice, from one word to two short sentences, said the way
  someone talks to themselves (40 of 49 sheets carry one, and on all 12 tagged in depth the picture does what it
  says). Never a slogan, a question that sells, or a line quoted from anywhere. Why: the line is the day's one
  feeling, and a line that fits any picture reads as a caption added afterwards.
- **What the picture does** decides the treatment (step 2): seen through, burned to light; vanishing, blurred or
  pixelled; apart, cut out; printed, worn or remembered, a one-ink print or a wash.
- **Its case.** Capitals in the giant word, scattered line, stacked block and half-and-half layouts (20 of their 24
  lines). Elsewhere capitals or sentence case (of the set's 35 legible lines: capitals 20, sentence case 8, lower
  case 7), and lower case only for a fragment with no full stop; a sentence with a full stop takes sentence case or
  capitals. **Untested:** the tested guide allowed any case outside those four layouts, and 5 of the first 6 pieces
  made from it set a lower-case line with a full stop, which 2 of the set's 35 lines are; `check.py` flags it.

### 2. The picture

One photograph a sheet, never stock, made by the image model (a found one is the fallback) and pushed through one
hard treatment by `treat.py`: [experimental-poster-pictures.md](experimental-poster-pictures.md) says what it must
be, where it comes from, how to ask the model for it and how each treatment is made. Two decisions belong here:

- **A person shows only in part:** cropped through the face, turned away, from behind, burned to light, blurred,
  tinted or a silhouette (35 of the 38 sheets with a person). Why: a whole, evenly lit figure under a filter reads as
  a copy (3 of 49).
- **One treatment, two at most** (one on 24 of 49, at most two on 47): burn 9, cut-out 8, tint or map 10, screen 8,
  threshold or photocopy 8, blur 5, pixels 3, wash 3. Why: the treatment is the day's one gesture, and three
  effects read as a preset.

### 3. The ground and the hue

One ground a sheet, and each kind's middle half in the set:

| Ground | Its share of the set | Value (OKLCH L) | Chroma |
| --- | --- | --- | --- |
| Pale: white (7 of 18) or white tinted toward the hue (11) | 18 of 49 | median 0.88 to 0.96, darkest 1% 0.12 to 0.32 | 0.015 to 0.034 |
| Dark: charcoal, never black | 14 | median 0.29 to 0.49, darkest 1% 0.13 to 0.24 | 0.014 to 0.054 |
| The hue: a colour ground, or the photograph mapped into it | 10 | median 0.46 to 0.67 | 0.091 to 0.144 |

- **Neutrals plus one hue family** (42 of 49): red, pink or magenta 15, almost none 15, mint or green 7, cyan or blue
  7, lemon 4. The hue returns, in 2 or more places on 32 of the 37 sheets with a hue; the rest take it as the whole
  ground or tint, or once inside the picture, never once on one flat part. A second family covers at most 5%. Why:
  a hue said once on a flat part read as "a flat sticker".
- **Darks stop at charcoal:** flat dark grounds L 0.26 to 0.35, true black under 1% of the sheet on 37 of 49.
  **The lights clip to white** (over 1% on 29), and a clipped white in the picture meets a pale ground as one white.
  Why: #000, a second hue or a seam where two whites meet gave copies away.
- Flat ground covers 30 to 57% of the sheet; the hour and the weather in the line decide the value, its temperature
  the hue.
- The CSS names every role: grounds (`--white`, the tinted papers, the greys, the charcoals), the hue families
  (`--red` to `--green`) and the inks (`--ink` near-black, `--ink-white`). Never `#000`.

### 4. The layout

Each piece in a set takes a different one, and the line and the picture place the blocks inside it. Never rebuild an
original's arrangement. Put the letter on the canvas (`<print-canvas data-layout="E">`): `check.py` reads it.

| Layout | In the set | What it is |
| --- | --- | --- |
| A, object on flat | 14 of 49 | One object or figure, treated or cut out, alone on a flat ground and filling 35 to 70% of the sheet; small type at the edges; a credits row (13 of 14) |
| B, giant word | 10 | One word or line, cap 6 to 34% of the width, within 3% of a trim or off it, over or beside the picture: bold at normal width (4 of 10), regular for a line of words (3), condensed on 2 of 10 only. **Untested:** the tested guide set it bold and condensed; the recount found condensed on 2 |
| C, whisper | 10 | The photograph fills the sheet (8 of 10) and the words whisper (cap 2% of the width or less) on or beside the subject (8 of 10: on the face, or under or beside the figure). **Untested:** the tested guide put the whisper at an edge |
| D, band | 7 | A flat band across the head (5) or the foot (3), 5 to 22% of the height, holding the small type |
| E, scattered line | 6 | The line in capitals (5 of 6), broken into words or short lines at one size, cap 2 to 5.5% of the width, over the picture and across the width in two or more columns: a row's words pushed apart to the trims, rows at set columns, or lines dropping by uneven steps (4 to 11% of the height) to columns that come back. Never the whole line on one margin, never an even staircase |
| F, stacked block | 5 | A flush-left block of capitals, cap 2.3 to 12% of the width, lines nearly touching |
| G, half and half | 5 | The sheet split at 45 to 55% of the height, the picture in one half and a flat colour or a second picture in the other. On all 5 something crosses the split or lies on the picture, and the halves differ clearly in value or share one white |
| H, cut-out on photo | 3 | A flat silhouette over a full photograph, or the figure's shape cut out of it, 54 to 62% of the height and about 7% of the area, the photograph pushed too or with a strong cast; the words in a band, scattered or whispered, never on one margin; no hard shadow beside the figure (a flash's hugs a laid-over silhouette as a dark rim) |

- **Type sits at the trim:** the nearest 1.6 to 3% of the width from an edge (43 of 49), giant type within 3% or off
  it (13 of 13); blocks flush, up a side or scattered, centred on 6 of 49. Why: "safe margins and centred blocks"
  read as a copy.
- **The type or a flat part lies on the picture,** cut into it or framing part of it (46 of 49; three sheets keep
  their parts apart). Why: "a sheet cut into bands ... and nothing crosses anything" was a copy's first tell.

### 5. The type

- **One grotesk, regular:** Archivo for every word (`data-fonts="archivo"`; one neo-grotesk on 42 of 49), 2 to 5
  sizes (12 of 12). The line in `.ep-head` (Archivo 360, Helvetica Neue Regular's stem; regular on 6 of 10 tagged
  lines), `.ep-bold` (700) at giant or stacked sizes. Archivo's cap is 0.686 of its size.
- **Tight, never fused.** **Untested:** a line takes -0.04 em (`.ep-head`, `.ep-stack`, `.ep-bold`), and -0.08 em
  only at cap 4% of the width or more (add `.ep-tight`); small type 0. The gaps between the set's letters match
  Archivo at 0 to -0.08 em, -0.08 only on large lines; the tested guide's -0.08 on every line fused at cap 2 to 2.8%
  in the critics' copies. `check.py` flags a line looser than -0.02 em, and one tighter than -0.05 under cap 4%.
- **Stacked lines** (`.ep-stack`, capitals) lead 0.72 to 1.0; their capitals 9 to 16% of the cap apart, or touching
  (`.touch`; 5 of 5).
- **Sizes:** the largest type cap 1.8 to 5.5% of the width (median 3.0), or 6 to 34% in the giant word layout. The
  smallest whispers at cap 1.0 to 1.2% (0.6 to 1.4% on 11 of 12): if it reads easily on the phone copy it is too big.
  This is under words-sets-checks.md's floor for furniture on purpose, and this page's number wins; nothing the
  viewer must act on goes in a whisper. Why: the scale gap between a pushed picture and whispered words is the look.
- **The giant word:** `.ep-giant` (700, normal width), `.ep-giant.ep-reg` (360) for a line of words, and
  `.ep-giant.ep-cond` (condensed) as the set does on 2 of 10 only (layout B).
- **The picture leaves the type alone** (37 of 49): crisp letters in one flat ink, big letters flat inside. Where it
  touches the type (12 of 49), the treatment acts: a clipped white swallows a letter's edge. Never a shadow, outline
  or grain on letters. **Untested:** lines in the picture may cross a word, and a word changes colour only where it
  enters the picture (3 of 49), never knocked out across a band or disc; one original warps a giant word. The tested
  guide offered a colour change crossing into a flat, which the tags found on no original, and ruled out any warp.
- **Ink:** beside a picture printed in one hue, white or that hue (14 of 14); near-black (`--ink`) only beside a
  black-and-white or natural-colour photograph. Why: the type takes the inks the sheet already prints in.
- Up a side: `.ep-turn` (reads upward). Small type: `.ep-small`, never spaced out.

### 6. The flat parts

A band, a panel or window, a four-point star, a disc or ring, a silhouette, a barcode, a © as large as a headline:

- **None to three.** **Untested:** none on 10 of 49, one on 21, two or three on 13; never one added to have one. The
  tested guide asked for one or two, and two later pieces each added a barcode to have one ("the same setup").
- **Flat fills with hard edges** (45 of 49): never grain, noise, paper, a gradient, a shadow or a glow. Texture
  lives only inside the picture.
- **A large flat part touches the picture or runs off a trim** (bands, a crack, discs, a ©). Why: a disc that
  "floats whole with even margins" read as a sticker.
- Never a star, a ring, a barcode and a band at once: a fourth part reads as decoration.

### 7. The credits row

The set files its sheets with a row of tiny credits (41 of 49), and the row is what critics named in every round.

- **Its form** (`.ep-row`): 2 to 5 cells, a label in 400 over a value in 300, set solid (the value's baseline 1.1 to
  1.4 cap heights below the label's), cap 1.1 to 2.0% of the width, bare (27 of 41 rows) or split by 1 px bars
  (`.bare` off; 14 of 41), the cells side by side in one row, at a corner or an edge 1.6 to 3% of the width from
  the trim, lying on the picture or a band. A barcode only beside it (7 of 49).
- **Its words, the piece's own.** **Untested:** "No." over the piece's three-digit number (the person's own
  numbering; else choose one), "©" over "All rights reserved.", and the person's name only when the piece is
  theirs. Never "Title" (`check.py`), never labels about the subject (an hour, a place, a count from its world),
  never a year, a date or a day count of the making (every piece made that day prints the same, and the set's say
  another year), never a series label, a hyphenated number or the designer's name. Why: the set's rows hold a
  colophon, never data about the picture, and the tested guide's labels from the subject's world were caught as
  "a 'Label / value' grid pinned to a corner".
- Never the same row on two sheets: one row's words used twice was called templated.

### 8. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **One line, said once,** and nothing on the sheet repeats it; the credits row is never the line again.
- **No line repeats across a set,** and no two sheets open or close with the same words.
- Spell-check every line, and read the line aloud as the person would say it to themselves.

### 9. Render, check, look

```bash
node <kit>/print.mjs render <dir> --layers --scale 1.3333 > <dir>/work/render.txt 2>&1
python3 -I <style>/check.py <dir>/out/piece.png
```

Every element on the canvas carries `data-layer` (picture, flat or type), so the render writes the layers `check.py`
reads beside the piece.

1. Fix every `PROBLEM` from `check.py`: the grade against the set's (the darkest 1%, the median, the chroma of the
   lights), the flat share, the tracking, the case, the type's edge rise, the hue's places, a gradient or grain laid
   on the sheet. Answer every kit `PROBLEM` except small type under 1.2% of the width: the whisper is the look's.
2. Look at the picture's hands and head at 4x where a matte cut them.
3. Walk words-sets-checks.md, "Render and check". In its three-second test on the phone copy, the answers are: the
   picture and what was done to it, then the line, read only up close.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the layout, the ground (pale, dark
or the hue) and the treatment. No two sheets share any of the three. The credits row changes form too (cells, bare
or barred, a barcode or not) and never repeats its words. What holds the set together is the type, the palette's
roles and the one push a sheet. Why: three pieces on one grid with the same blocks in the same places, or two rows of
the same words, were called templated.

## Never

- **Never the designer's own words, label or numbering,** and never a source's name, handle, logo or signature.
- **Never a clean photograph with type set politely beside it:** every sheet pushes its picture through one hard
  treatment, and the type or a flat part lies on the picture.
- **Never texture laid over the sheet:** no grain, noise, paper, gradient, shadow or glow on the ground, the flat
  parts or the letters; dust sprinkled over a smooth photograph reads as fake.
- **Never `#000`, a second hue family over 5%, or one filter over a plain photograph.**
- **Never safe margins, centred stacks, or small type a phone can read.**
- **Never a night composite whose one subject is its only light, with small white type centred under it:** that is
  the ethereal look. **Never hairlines ruled across the sheet and through the type:** that is the bitmap poster.
- Never polka dots, naive drawing, cross-stitch, airbrush or Y2K chrome.

## Deliver

What words-sets-checks.md lists, with the line, the layout's letter, the treatment, the photograph's record from
`pic/sources.json` (generated, with its request, or a found one's credit and licence), and `check.py`'s last lines.
