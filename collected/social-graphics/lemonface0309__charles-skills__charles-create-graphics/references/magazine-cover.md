# Magazine cover

The magazine cover look: one person's polished studio portrait run through one heavy treatment and shown again
inside clean, hard-edged boxes, one deep colour repeated on frames, tabs and marks, every part pushed to the edges
and overlapping. A cover laid out by hand in a design app, never one printed for a newsstand. Read it whole before
making one.

**Contents:** Goal · 1. Whose cover, and the words · 2. The build · 3. The photograph · 4. The base and the device ·
5. The hue · 6. Type · 7. Edges, marks and overlaps · 8. Render, check, measure · A set · Never · Deliver

## Goal

A cover a designer lays out for one person: their portrait made strange by one treatment, cut into windows, strips
or insets, a giant title crossing it, one deep colour on every frame and tab, and very few words. It is judged on a
phone beside covers of that kind. In the round that proved this guide, a critic who knew only that some of eleven
covers were copies picked out all three of ours and accused none of the six originals, and a critic ranking all
eleven for craft placed ours second, third and fourth, above every original, but called all three generated. No
round passed: in all four, all three copies were picked out. Critics found them in these ways:

- **A photograph barely touched.** One thin device on a near-straight photograph (a hairline diamond on grey, a
  grid over a clean portrait, a dot screen boxed round the legs) read as untouched. Every original reworks its
  photograph, and the rework shows on a phone.
- **A generated photograph.** Grey, soft, even light with airbrushed skin; a held thing melting into the hair; a
  cuff melting into a hand; flat white cloth with no folds.
- **Neat parts.** Every label in one bold geometric sans; words centred in padded cells; one inset all round; a full
  lattice of rules; labels boxed neatly into the corners. The originals' parts collide, overlap and run off the
  edges, and their small lines change style from line to line.
- **Marks no original has.** The title outlined where it crosses the head; barcode bars with no digits; a fat
  four-point star ("almost diamonds"); a blurred ghost behind a sharp cut-out for motion. The originals keep the
  title solid where a head crosses it, print tiny digits under their bars, draw needle-thin sparkles, and drag their
  one motion cover sideways from a cut.

On the best tested covers critics still caught grey, soft, even light and airbrushed skin; a cello's pegbox melting
into the hair; flat white hand wraps over a dot screen; a ruled grid exact to the pixel, one rule splitting a
letter; every label in one geometric sans; the title outlined over the head; barcodes without digits. Where the
originals' own count contradicted the guide that made those covers, this page follows the count and marks the rule
*untested*: that round never tried it.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/magazine-cover/` folder (`<style>` below): `cover.py` (the photograph's tool, run with `python3 -I`;
its first lines list every command: `photo`, `fit`, `treat`, `cutout`, `stretch`, `win`, `strip`, `again`, `check`),
`magazine-cover.css` (the hues, the grounds, frames, panels, veils and tints, the type voices, tabs and the barcode),
`magazine-cover.js` (the sparkle and the five-point star, added to the kit's `<print-orn>`), `fonts/` (Bebas Neue,
Noto Serif Display and Playfair Display, with their OFL licences; Anton, Jost, Michroma and Archivo come from the
kit) and `template/poster.html` (the layer order). The title is fitted by the kit's `lib/fit.js`. The photograph is
chosen or made by [magazine-cover-pictures.md](magazine-cover-pictures.md), on top of
[generated-pictures.md](generated-pictures.md). What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies, and says where it doesn't.

Sizes are shares of the sheet: W its width, H its height (in the CSS, 1cqw is 1% W and 1cqh 1% H), so a sheet of any
shape takes the same numbers. CSS px are on the template's canvas: scale them by the ratio of the widths. A count
such as "8 of 13" is how many of the thirteen covers the look was measured on show it. Renders are 2x.

## Steps

### 1. Whose cover, and the words

```bash
node <kit>/print.mjs new <dir> --format poster
cp -R <style>/fonts <style>/magazine-cover.css <style>/magazine-cover.js <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Set `w` and `h` on the template's `<print-canvas>` to the sheet (SKILL.md step 1), and give every cover.py command
the same size as `--sheet WxH`, or set `COVER_SHEET=WxH` once: every layer it writes is the whole sheet at 2x.

Answer "Whose facts" in words-sets-checks.md first. A cover belongs to one person:

```
Whose cover is it?
├── Theirs, or someone who agreed and whose photograph they hand over (a friend, a colleague, a client)
│        → the name they go by, their work, and their own words wherever a line quotes them
└── Nobody's (a sample cover)
         → an invented person (magazine-cover-pictures.md) with an invented name, searched once and changed when a
           real public figure carries it. The delivery line says the person and the name are invented
```

Then write the words, and only these:

- **The title word**, the largest on the cover: a concept, a section word, the person's name or a slogan. On the
  covers that proved this guide, STAREDOWN for a boxer, CHECK for a chess player, ENCORE for a cellist. It is the
  cover's theme, never a magazine's name: this look has no masthead.
- **The person's name.**
- **2 to 4 short lines** of 2 to 5 words each, naming or praising them: a role, an epithet, a dare. Mostly capitals.

No issue number, price or date (12 of 13 carry none), no page numbers, no cover lines with decks and no teasers.
Why: a real magazine's furniture turns the cover into a mock newsstand cover, another look. words-sets-checks.md's
"Words" asks a headline to name a thing or state a fact; here the lines praise one person, as every original's do,
so a slogan or a dare is right. The rest of "Words" holds: nothing a pedant can correct, nothing printed twice but a
stacked title (step 6), word spaces open.

### 2. The build

Every cover takes one build (13 of 13), chosen from the idea: let the device act out the title. A title about
movement takes E with the stretch; one about looking takes A, a sharp window in a blurred base with selection
handles; a question about who they are takes C, clues pinned round a hidden face. Then the crop the build needs
(step 3).

- **A, the window** (4 of 13): one photograph and one window of it in register, round the head or across the eyes,
  0.39 to 0.57 W wide, plainly different at a glance: sharp colour in a blurred grey, a cobalt tint, a liquified
  band. Sometimes a second, smaller window off an edge.
- **B, the cut-up** (2): a close face (the head 0.55 to 0.61 H) as a dot screen or a duotone, colour windows on an
  eye and the lips, strips of the eyes or lips laid off the face, three to five stars.
- **C, the profile** (3): the main photograph and 2 to 4 more of the same person, framed, in one column down a side
  or pinned in a zigzag round a cut-out; the name and a role.
- **D, the grid** (3): the photograph seen through panels or a ruled grid, some cells tinted, veiled or filled with
  the hue, the words sitting on them.
- **E, the cut-out** (1; two more cut their person out too): the person cut out onto flat ground, a giant title
  behind them, a column of small type down the bare side, and one more device: the stretch (the whole picture
  dragged sideways from a cut behind the face, over the figure and the title; step 4, untested), or the title's
  hidden part outlined where it crosses the body below the head (one cover).

Never an outline across the head or the hair (untested): no original does it (0 of 13), and copies were caught for it.

### 3. The photograph

A polished studio portrait (11 of 13): soft, large light, a plain seamless backdrop, retouched skin that keeps its
pores, sharp, no grain, directed like a fashion editorial: a hand resting at the face or reaching for the lens (9 of
13), a cool direct look, a look over glasses, the head thrown back. Why: the polish is the look; a snapshot, flash
grain, a film still or a stock portrait reads as another genre. magazine-cover-pictures.md has whose photograph it
is, the brief, the count, more frames of the same person and the cut-out. A generated photograph is asked for in
colour, and every treatment is made in code (step 4).

- **The crop and the camera:** a close face (5 of 13), waist up (1), three-quarter to full length (7); at eye height
  (10), from above at arm's length with a wide lens and a hand at the lens (2), from behind (1).
- **Its colour on the cover:** black and white (6), colour (6), a duotone (1). Black and white is never the whole
  rework (untested): all six add a dot screen, a blur, a liquified band, tinted cells or grain. A colour window needs
  a base both grey and blurred, or screened, never grey alone: on a plain grey base it read as a near-straight
  photograph. A tint, a veil or a map may be colour or grey.

Fit it to the sheet:

```bash
python3 -I <style>/cover.py fit pic/a.png --out pic/photo.png --focus FX,FY --at AX,AY --zoom Z
```

`--focus` is the point between the eyes on the photograph (read it off `node <kit>/print.mjs grid pic/a.png`), and
`--at` where it lands on the sheet: 0.17 to 0.41 H down, median 0.33. Add `--neutral` when fit reports a cast on the
backdrop.

### 4. The base and the device

The photograph never appears once, untouched; its rework shows on a phone (13 of 13). Eight covers treat all of it
(a dot screen, a duotone or gradient map, a blur, or black and white with more on it, step 3); five keep its colour
under a device that crosses the person (the stretch, veils, panels, a window and a square, a title outlined over the
body). On top: windows in register (8 of 13), eye or lip strips (3), more photographs of the same person (6). Why:
one thin device on a near-straight photograph read as untouched.

Every layer cover.py writes is the whole sheet in register with `pic/photo.png`, so a window cut from one lines up
with the photograph by construction; it prints each layer's HTML line, and positions and sizes are shares.

- **A treatment:** `cover.py treat pic/photo.png --as mono|halftone|map|blur --out pic/<name>.png` (`treat -h`
  lists the options). A map with two stops is a duotone, with three or more a gradient map. The dot screen is the
  set's one texture: a cell of 0.7% W, rows at plus and minus 52 degrees, darks under L 0.22 printed solid, paper
  over L 0.96 left clean; a 0.26% W cell on small photographs; one cover prints deep violet on cream (#FFF9E5).
  Nothing else has texture (12 of 13): keep the template's `ground-texture="flat"`, and add no `<print-grain>` and
  no `.ink`.
- **A window:** `cover.py win pic/<layer>.png --box x,y,w,h [--square --turn 45 --handles] [--frame]`. To recolour a
  box instead, `<div class="tint">` (the hue as a colour blend) or `<div class="veil">` (the hue at 60%).
- **A strip:** `cover.py strip pic/photo.png --feature x0,y0,x1,y1 --at x,y --w 0.24 --frame`, 1.8 to 4.5 times as
  wide as tall; the eyes at 1.25 to 1.6 times the face's size, the lips at 0.5 to 0.8. Over hair or ground, never
  over the feature it shows, sides alternating; a hue `.block` 1.1% W up and left behind one.
- **More photographs of the same person:** magazine-cover-pictures.md, "More frames". Each in `.inset.framed`: one
  width (22 to 26% W) in a column 0.8 to 1.5% W apart, or 25 to 45% W pinned in a zigzag.
- **A cut-out:** matte the fitted photograph (magazine-cover-pictures.md, "The cut-out"), then `cover.py cutout
  pic/<layer>.png --matte pic/matte.png --out pic/figure.png`. A cut-out has no shadow, rim or glow (5 of 5).
- **The stretch** (untested): render the cover once without it, then `cover.py stretch out/piece.png --cut X
  --rows 0.07,1 --out pic/stretch.png`. From a cut behind the face, every row's colour is dragged straight to the
  sheet's edge, fading in over 0.15 W with a ghost of the figure left under it; its top sits just under the title's
  cap top, so the title's last letters stream away whole. Lay the layer over the title and the figure and under the
  small type, and render again. Never a blurred ghost behind a sharp cut-out: that read as a filter.

The ground: a full photograph with its own backdrop (8 of 13), or a cut-out on flat ground (5): white #FBFAF8,
lavender-white #EEEDF9, pale grey #EAE9E8 or satin #D8D5D6 (`--g-white`, `--g-lavender`, `--g-pale`, `--g-satin`).
Cut out, the bare ground is 40 to 46% of the sheet, with the small type in a column down the bare side; never a
third of the sheet with nothing on it.

### 5. The hue

One added hue or none (11 of 13), deep and saturated: OKLCH lightness 0.25 to 0.61, chroma 0.11 to 0.27 (one dusty
rose excepted). Oxblood or deep red (5), violet (4), magenta (1), cobalt (1), dusty rose (1), none (2). Take its
family from the photograph when it can be (a top, the lips) and its value from magazine-cover.css's swatch of that
family, and set it once on the canvas: `style="--hue: var(--oxblood)"`.

Use it 3 or more times at different sizes (9 of those 11): frame strokes, a tab, stars, a word, pins, a window. It
covers 4 to 7% of the cover as type, frames and marks, or 16 to 43% as a tint, a veil or a duotone. Nothing else is
saturated but the photograph's own colours. The neutrals: black #0B0B0F, charcoal #2E2E2E, white #FDFCFB, and cream
#FFF5E7 for type on a hue tab. Why: repeated, the hue is the cover's signature; used once it is a highlight, and as
neon a sticker.

### 6. Type

Stock faces (classes in magazine-cover.css; size a word by its cap height as a share of W: `class="t bebas"
style="--cap:7.4"`), at the faces' default tracking (11 of 13):

- **Titles:** `.grot` Anton (heavy condensed), `.bebas` Bebas Neue (lighter condensed), `.didone` Noto Serif Display
  at width 62.5 and weight 450, `.didone.tall` the narrowest, `.serif` Playfair Display, Archivo at 900 for a wide
  black word, `.ext` Michroma tracked 0.1em. The title's cap is 10 to 25% W (8 of 13) or 4 to 8% W (4).
- **The name:** `.didone-it`, `.serif`, or the title's face.
- **Small lines** (cap 2.1 to 3% W, lines 1.2 to 1.4 apart): `.serif`, `.serif.b`, a didone, or the title's
  condensed face. They change style from line to line (untested; 10 of the 11 covers that have them change 2 to 4
  of face, weight, colour or outline, one line in the hue or on a hue tab). `.geo` (Jost bold capitals; `.geo.lc`
  for lowercase captions) sets one line, the name or a whole one-family cover, never every label beside a didone
  or grotesk title (untested). Never `.mono`, a typewriter face.
- **Word spaces** (untested): `.caps` and `.tab` open them towards the set's 0.31 to 0.36 of the cap; Playfair's
  bold capitals leave 0.21 at their default, which read as one word on a phone.

2 to 4 styles mixed (8 of 13: a didone or condensed grotesk title, a serif for small lines) or one family (5). Set
the title first (fit.js by its ink: `class="fit"` with `data-x`, `data-w` and `data-y` in CSS px), then the name,
then the lines. Where the title goes: across the top (4 of 13), up or down the left edge (3), in stacked rows (2), a
name on a tab or panel (4), none (1). What the set does to it:

- **It crosses the person** (9 of 13: over them 6, behind 3; it sits beside them on 3 more). Behind is the title,
  then the person cut out of the same layer in register (the template's layer 2). The head, hair or a hand hides at
  most 1.5 letters of a word, unless the word repeats in stacked rows or its hidden part is outlined over the body
  below the head (one cover). Across the head it stays solid (untested; step 2).
- Turned up or down the side (`.up`, `.down`: 3); hollow (`.outline`: 3); a thin white edge (`.edged`: 3).
- One word stacked 4 times, solid and outline rows alternating, or fading row by row (one cover each); never a word
  stacked unchanged.
- **On tabs** (`.tab`: 4 of 13): one line on its own opaque block, the letters' cap 52 to 63% of the tab's height
  (untested; the guide that proved this look had them nearly filling it).
- Dragged with the figure by the stretch (1); warped once (1); never cut or stencilled.

### 7. Edges, marks and overlaps

Windows, thin frames (`.framed`, a stroke of 0.3 to 0.7% W), panels, tabs and grid rules lie over and around the
person (12 of 13), every edge straight and clean, crossing the hair, the face's outline and the photograph's edges,
every corner square (12 of 13; untested: one cover rounds its panels by 1.7% W, `.rounded`). Why: the boxes are the
designer's hand; nothing is torn, feathered, shadowed or rounded off.

Push every part to the edges: small type, tabs and the barcode 1 to 4% W in (median 2.4%), the title 3 to 9% W in;
a square, a label or a star may run off the sheet. Why: copies with even 5% W margins all round and words centred in
padded cells were caught. This replaces words-sets-checks.md's margins and its rule that a shape keeps clear of the
trim: here parts sit close to the edge on purpose, each at its own inset.

Collide parts: stars about 6% W across a frame's corner, half on; pins (`.pin`) on a window's corners; a see-through
star at 55% over an eye; strips over the hair, never over the feature they show; the person rising about 11% H out
of a frame whose stroke runs behind them, or covering a gutter and two panels' edges; insets over the face's edge.

Marks (`magazine-cover.js`, loaded after the kit's print.js): stars on 7 of 13 covers (four-point on 4, five-point on
3), a barcode on 5, tabs on 4, corner pins on 1, selection handles on 1.

- **Stars:** `<print-orn name="star5" w="0.066">`, solid (`line="0.007"` outlines it). The four-point sparkle is
  `<print-orn name="spark" w="0.066">` (`tall="1.4"` for a taller one; untested): needle rays round a tiny body, as
  the set's are, never the kit's `star`, whose fat points read as "almost diamonds". words-sets-checks.md's "Small
  type" bans the four-point sparkle as an interface icon; this look keeps it because it is the set's own mark, and
  only as the set uses it: a few, across frames' corners and over features.
- **A barcode** (optional, 5 of 13): long and thin in a bottom corner, 19 to 43% W wide and 4.5 to 6.5 times as
  wide as its bars are tall, laid straight on the photograph or the ground, never in a white box (5 of 5). Even
  Code 128 bars over one line of tiny digits spread to their width (`.bc-line`, cap 0.5% W), or a slogan in their
  place (untested; 4 of 5 print digits). The template has the markup, with its inset measured to the bars' ink.
  Never bars alone, never the kit's EAN digits. The digits sit under words-sets-checks.md's floor for furniture on
  purpose: the set's are unreadable on a phone, and nothing depends on them.

### 8. Render, check, measure

```bash
node <kit>/print.mjs render <dir>                       # out/piece.png (2x), out/piece-phone.png
python3 -I <style>/cover.py check <dir>/out/piece.png
```

1. Fix every `PROBLEM` line but these false alarms: 3 or 4 type families, type on the picture, a strip larger than
   its file, a pale strip at a photograph's edge, a turned word "off its canvas", a dot-screen window as art on bare
   paper, a title set twice, and the barcode's digits as the smallest type.
2. Walk words-sets-checks.md, "Render and check", with step 7's insets in place of its margins. In its three-second
   test on `out/piece-phone.png` the answers are: one person, made strange by one treatment; the title; their name.
3. On a copy 260 px wide the treatment and the device still read. On the phone copy the title reads, the windows line
   up with the photograph, and nothing but a window's edge crosses a pupil.
4. At full size (`node <kit>/print.mjs look out/piece.png --box x,y,w,h`): hands, rings, earrings and teeth whole,
   cloth ending cleanly at the skin, and a cut-out's hair with no pale fringe and no island of old backdrop.

`out/piece.png` is the finished piece.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the build, the photograph's colour
(black and white, colour or a duotone) and the hue. No two covers of a set share a build (step 2), and each takes its
hue from its own photograph. What holds the set together is the polish of the photographs, the type voices, the
square frames at one stroke and the flat grounds. Why: one build twice reads as one template filled again.

## Never

- **Never a real person who didn't agree to the cover,** by photograph, likeness or name, and never a real group's,
  team's, label's, brand's or magazine's name, logo or masthead. A generated person is invented, original to the
  cover, and resembles no real singer, actor, athlete or public figure. Why: the covers this look was studied from
  use celebrities' photographs, names and marks; a face that passes for someone real, or a borrowed name, puts a
  cover on someone who never agreed to it.
- **Never a newsstand cover:** an issue line and a date, cover lines with decks, a price by a barcode in a white box.
- **Never the photograph shown once and untouched,** or near-straight under one thin device, and never photographs
  of different people on one cover.
- **Never print grain over the backdrop and the type,** a flash snapshot, a film still or a stock portrait; never a
  backdrop in a second hue (the near-white grounds are fine), or the hue used once, as neon.
- **Never one original's layout taken whole,** a word stacked unchanged, a typewriter face or a barcode of zeros.
- **Never a reference cover, or any crop of one, given to an image model,** and never its maker's name, handle,
  signature or words.

## Deliver

What words-sets-checks.md lists, with the build and the idea in one line (how the device acts out the title),
`cover.py check`'s lines with any `PROBLEM` left and why, and which pictures are generated (generated-pictures.md):
a generated person is invented and resembles no one, and the delivery line says so.
