# Second world

The second world look: a colour travel photograph that stops partway down the sheet at a clean cut along its own
lowest row of things, bare warm cream paper below it, and on the paper one tiny pen-drawn person using something in
the photograph for a second job, with one short handwritten line saying so. Read it whole before making one.

**Contents:** Goal · 1. The idea · 2. The photograph · 3. The page · 4. Read, then fix · 5. The caption ·
6. Render, check, measure · A set · Never · Deliver

## Goal

A sheet like a holiday snapshot someone trimmed with small scissors along its own bushes, rocks or piers and laid
on a page, where a tiny person drawn in felt-tip pen has found a second use for something in it, and one small
handwritten aside says so, quietly pleased. It is judged on a phone beside the pieces it was studied from. In the
round that proved this guide, a critic who knew only that some of the sheets were copies caught none of our three
and accused two of the five originals, and a critic ranking all ten for craft placed ours second, third and fifth.
Over the rounds, critics picked out the copies in these ways:

- **A ruled cut.** Photographs cut straight along water, a road or the open sea were "ruler-straight" on all three
  sheets. The originals' cut follows the lower outline of the photograph's lowest row of things, and no stretch of
  it runs straight for more than about an eighth of the width.
- **Postcard photographs.** Opened shadows, hot colour, a sun star and a lit sprig tucked into a corner read as
  "crisp HDR" and "postcard". The originals are ordinary phone snapshots whose shade goes near-black.
- **One paper on every sheet.** A tooth of "soft cloudy blotches, the same blotches in the same places". The
  originals' paper has a faint fibre of its own on each sheet.
- **One kit for the figure.** "Even-weight figures with filled shoes": every figure with solid black hair and shoes.
  The originals fill one or two small parts at most, and different ones each time.
- **A drawing too thin to see.** A person whose prop was one thin line "shrank to nothing" on a phone.
- **A curl.** An edge curled up off the paper with a shadow under it read as "a rendered page curl". One original
  curls, and critics accused it too.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/second-world/` folder (`<style>` below): `second-world.py` (the pictures' tool, run with `python3 -I`;
its first lines list every command: `photo`, `stage`, `world`, `read`, `erase`, `fix`), `second-world.css` (the
paper, the pen's warm black and the caption's hand), `second-world.js` (sets the caption letter by letter and draws
the felt-tip stroke under it), `fonts/` (The Girl Next Door, with its OFL licence) and `template/poster.html`. Both
pictures are generated: [second-world-pictures.md](second-world-pictures.md) has their briefs and repairs, on top of
[generated-pictures.md](generated-pictures.md). What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies. Sizes are shares of the
sheet's short side, and positions shares of its width or height (how far across, how far down), so a sheet of any
shape takes the same numbers: give the template's canvas the sheet's proportions, keeping its short side, and give
`photo`, `stage` and `world` the same proportions as `--sheet W:H`. A count such as "4 of 5" is how many of the five
originals the look was measured on show it. Renders are 2x.

## Steps

### 1. The idea

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/second-world.css <style>/second-world.js <dir>/
cp -R <style>/fonts <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. The sheet carries no names, dates or figures, so here it decides
the photograph: a travel photograph of their own is the photograph (second-world-pictures.md). Then write in
`<dir>/notes.md`, in this order:

1. **The place:** a sea view, a landmark, a bridge, a cove, a hill, seen from a viewpoint. Never a close-up of a
   face, an animal or an object.
2. **The row:** the one row of dark, uneven things across the bottom of the photograph that the cut will follow and
   the person will use: shapes that repeat along it (trunks, arches, lamps, piers), a structure standing in it (a
   bridge, a jetty's posts, steps), or rocks and bushes with water, sand or a view beyond. Never open water, a
   road, a pale wall or a horizon as the cut. Why: the cut runs along the row's lower outline, and those come back
   straight.
3. **The act:** what one tiny person would do with a thing in that row: give it a second use, or carry it on into
   the paper. One person, one verb, one prop, and the thing they use touches the row's lower outline. Why: a small
   person using the real place is the whole joke.
4. **The caption** (step 5), said about the person, not to the viewer.

### 2. The photograph

```bash
python3 -I <style>/second-world.py photo <dir>/pic --to <T> --prompt "<the brief>"   # writes the request
```

T is how far down the sheet the photograph's lowest point may fall: 0.60 to 0.64 for a contour edge, 0.56 to 0.60
for a level row (step 3). The brief, and how to send the request, are in second-world-pictures.md. Look at the
photograph at phone size: the place across the top, the dark row across its lower third. If not, make it again
under a new name (`--name photo2`).

### 3. The page

```bash
python3 -I <style>/second-world.py stage <dir>/pic/photo.png --to <T>        # the same T
python3 -I <style>/second-world.py world <dir>/pic/stage.png --edge "<E>" --act "<A>"   # writes the edit's request
```

`stage` lays the photograph across the top, cut straight at T, over cream paper (a T taller than the photograph's
enlarges it and crops its sides, and says so). `world` writes the request with which an image editor cuts the
photograph along its row and draws the person; send it as second-world-pictures.md says. E and A are yours:

- **E, the edge:** the row the cut follows, how high, and that it goes in and out with each thing: "cut it along
  the bottoms of the bushes and rocks at the water's edge, highest at the left and lowest in the middle, about 55
  to 60% of the way down, in and out around every bush and stone". Never "straight", "level" or "across the water".
- **A, the act:** who, where, doing what, with what, where the prop's line meets the edge, and which small part of
  the person is solid black, if any: "a tiny man in a cap stands on the paper well below the third pier, holding up
  a long pole whose hook is caught on the pier's foot, as if pulling the bridge longer".

What the page must hold:

- **The photograph stops along its own content.** It fills the sheet from the top, off the top, left and right, and
  stops at one clean cut on average 0.51 to 0.66 of the way down, no point of it higher than 0.43 or lower than
  0.72. The cut runs along the lower outline of the photograph's lowest row of things: shaded bushes, trees' feet,
  rocks, a bridge's underside and its piers (5 of 5). So it is never straight: no stretch of it stays within 0.2% of
  the short side for more than 0.13 of the width (the originals: 0.04 to 0.13), and from its highest tenth to its
  lowest it spreads at least 0.024 of the height. Those things are dark against the paper, L 0.36 to 0.74 below it
  just above the cut (4 of 5), so the cut reads as a silhouette. Never a ruled split, a torn or deckled edge, a
  fade, a white border, a frame or rounded corners, and no shadow under the edge (the paper right under it within
  L 0.006 of the rest). Why: the photograph reads as a real print trimmed along its subject, and where it stops the
  second world begins.
- **The edge takes one of two forms,** decided by the row. A contour: the cut rises and falls 0.05 to 0.13 of the
  height along a bush line or a rocky shore, and the drawing hangs from or reaches up to one point of it. A level
  row: the bottoms of a row of trees, bushes or a bridge's piers run roughly level, the cut spreading 0.024 to 0.05
  of the height because every trunk, bush or pier breaks it every 0.05 to 0.13 of the width, and the drawing's
  lines start on the cut. How low it reaches is the scene's: a high horizon stops near 0.51, a deep foreground near
  0.66.
- **Below it, bare warm cream paper:** oklch L 0.91 to 0.95, chroma 0.015 to 0.027, hue 73 to 89 (`#F2EAD8` is the
  originals' median), 35 to 50% of the sheet, with a faint fibrous tooth of thin short streaks running across or
  down, never soft blotches or clouds, and never the same pattern on two pieces (`fix` makes it from each page,
  step 4). Nothing on it but the pen drawing and the caption (5 of 5). Why: the empty paper is the second world;
  everything put on it turns the page into an illustration.
- **One tiny person does one thing to the photograph.** They stand 7 to 11% of the short side head to feet,
  measured along the body (16% to raised hands), drawn in one thin warm-black felt-tip line 0.14 to 0.24% of the
  short side wide (oklch L 0.17 to 0.30, chroma 0.014 to 0.024): an open circle for the head with at most a dot for
  an eye, the clothes left as paper, no shading or hatching, no grey fills, no shadow under the feet, no colour.
  Solid black on one or two small parts at most, and never the same parts on every sheet (the originals: the hair
  on 2 of 5, a hat's band on 1, the shoes on 2, none on 1). They use one prop drawn in the same line, and its line
  starts exactly on the photograph's edge or crosses it by at most 3% of the short side (on every original with a
  prop); a structure drawn on overlaps the photograph 2 to 3%. The drawing bridges the paper: it reaches from the
  edge down to 0.73 to 0.86 of the height, the person at the far end of the prop's long line, and the drawing and
  the caption together ink 0.45 to 1.4% of the paper (the drawing alone at least 0.30%). Why: a small person using
  the real place is the whole joke; a big or shaded drawing turns the photograph into a backdrop, one huddled at
  the edge leaves the paper below dead, and a one-line prop alone inked 0.25% and "shrank to nothing" on a phone.
  (The solid parts are untested: the round that proved this guide gave every figure solid hair and shoes, and its
  critics named the filled shoes; the count above is the originals' own, and the rounds that used it did not beat
  this guide.)

At most 3 `world` asks a piece, restages included. The repairs for a cut or a drawing that comes back wrong are in
second-world-pictures.md.

### 4. Read, then fix

```bash
python3 -I <style>/second-world.py read <dir>/pic/world.png                        # or the world2.png you kept
python3 -I <style>/second-world.py erase <dir>/pic/world.png --box x0,y0,x1,y1     # writing or a stray mark only
python3 -I <style>/second-world.py fix <dir>/pic/<the page you kept>
```

1. `read` measures the page as the originals were measured: where the photograph stops, whether the cut follows its
   content along dark things, the photograph's darks and colour, the paper and any shadow under the edge, the
   drawing's size, reach, line and ink, any writing, and the bare paper beside the drawing for the caption. Fix
   every `PROBLEM`: a cut or a drawing that is wrong, ask again (`world ... --name world2`, the request said more
   plainly); writing, erase it (`--box` in fractions of the page); the photograph's darks and colour, `fix` grades
   them. A `PROBLEM` that misreads the picture: name it in the delivery and go on.
2. Look at a 3x crop of the drawing (`node <kit>/print.mjs look <page> --box x,y,w,h`): one tiny person in outline,
   7 to 11% of the short side head to feet, the prop's line on the edge, no words, no second figure, no shadow
   under the feet. When the asks are spent and none passes, keep the page with the fewest `PROBLEM`s and name them
   in the delivery.
3. `fix` the page you kept. It brings the photograph's darks and colour to the originals' (the darkest 2% at L 0.09
   to 0.15, the most colourful 5% at chroma 0.08 to 0.12), the paper to its cream with a fibre seeded by the page,
   so no two sheets share it, and the pen to its warm black (`#1E170E`, oklch 0.21 0.018 79, never `#000`). It
   keeps the original beside it, and a second run changes nothing more. Why: generated photographs open their
   shadows (to L 0.26 to 0.32) and run hot (chroma to 0.164), which critics called "HDR" and "postcard" on 3 of 3,
   and an editor's paper is too clean.

The grain stays per surface: the paper's faint fibre with a faint colour speckle, the photograph's open sky smooth
with no speckle, the pen's blacks even. Nothing is laid over the whole sheet. The light is the photograph's own:
no shadow and no rim under the edge or the feet, and the person's clothes are the paper itself, with its tooth.

### 5. The caption

In `piece.html`, the img's `src` is the page you fixed. The template's one `.hand` is the caption, the sheet's only
type, and it holds one rule:

- **One short handwritten sentence:** 4 to 7 words in 1 to 4 lines of 2 to 4 words, sentence case, ending in a full
  stop set a space after the last letter, in unjoined felt-tip print in the drawing's warm black, rising 0 to 18
  degrees to the right (5 of 5); a short pen stroke under its last line on 3 of 5. It sits in bare paper beside the
  person, its nearest letter 10 to 18% of the short side from the person's nearest line (not the prop's), at least
  4% from any pen line and 6% from the photograph, its first line no higher than their head, never centred under
  the drawing, with at least 0.15 of the height below it. It says what the person is doing as a relaxed aside with
  one small turn ("Took the long one, just in case."), never a title, a slogan, a place name or the joke explained.
  Why: the aside lands a beat after the picture, in the same hand that drew it.

Set it in the template's terms: `left` and `top` (in % of the sheet's width and height) are its first line's start
before the tilt, in the bare paper `read` prints; `--tilt` is its rise (the originals: 0.5, 0.5, 4, 6 and 18.5
degrees, steeper in a narrow gap); `<br>` breaks its lines and `<span class="in"></span>` indents one;
`data-stroke="line"` draws the stroke under its last line at 0.08 to 0.11 of the short side, or leave it off; and
`data-seed` is its own number. The hand is The Girl Next Door (OFL), never set straight: second-world.js puts each
letter up to 0.05 x-height off its line, turns it up to 2.6 degrees, sizes it within 4% and nudges its spacing
within 0.035 x-height, from the seed, so no two of the same letter match; capitals grow to 2 x-heights, and a
hairline stroke gives the felt tip's weight. Keep the CSS's `--x` 0.010 and `--pitch` 0.043 of the short side
(the originals: an x-height of 0.8 to 1.2%, lines 3.5 to 5.1% apart), letters 0.09em and words 0.22em apart, one
size and one weight. Why: a stock hand set straight, its repeated letters identical and far from the person, read
as a copy.

### 6. Render, check, measure

```bash
node <kit>/print.mjs render <dir>          # out/piece.png (2x), out/piece-phone.png
```

1. Fix every `PROBLEM` line.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: a photograph trimmed along its own row, the tiny person and what they do with it, and the caption read
   aloud.
3. Measure with `node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`: the caption at 2x (no two letters
   alike, the stop a space out, its distances from the person, the pen and the photograph), the person head to feet,
   and the cut at 3x where the prop meets it (no rim, no shadow, the line starting on the edge).

`out/piece.png` is the finished piece.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the edge's form (a contour or a
level row), the person's third (left, middle or right) and which small part of the person is solid black, if any. A
set of three uses both forms, puts each person in a different third and gives no two the same solid parts; each
caption takes its own rise and its own lines, with the stroke under it or not. The place, its light and the act are
each sheet's own. What holds the set together is the paper, the pen's warm black, the hand and the person's scale:
keep those identical. Why: the originals change the form, the third and the solid parts from sheet to sheet, while
three of ours whose figures all wore filled shoes were called "one kit".

## Never

- **Never a straight cut,** along water, a road, a pale wall or a horizon, and never a torn or deckled edge, a fade,
  a white border, a frame or rounded corners.
- **Never an edge curled up off the paper,** a shadow under the edge, or a shadow under anyone's feet.
- **Never a headline, a subtitle, labels or any word drawn into the picture:** the caption is the only type, and it
  is live.
- **Never chalk or coloured scribble over the photograph,** a coloured ground, doodles scattered on the paper, or a
  second figure.
- **Never the photograph in black and white, framed, inset from the sides or with its sky cut away,** or laid on the
  page as a print with paper above and beside it, cut in identical round scallops.
- **Never flat grey overcast light,** a sun star, lens flare, HDR, or a lit sprig tucked into a corner.
- **Never anyone's name, logo, words, watermark or pictures,** a scene, idea or caption from the originals (a ladder
  up to a sea view, balloons from a Ferris wheel, rolling a sunset, fishing a rock pool, lifting a hill's corner),
  or a picture you didn't make given to an image model. Forms repeat (a line from the edge, strings, a pole); the
  originals' things and acts don't.

## Deliver

What words-sets-checks.md lists, with the idea in one line (the place, the act and the caption), `read`'s lines on
the page you kept with any `PROBLEM` it still prints, and that both pictures are generated (or that the photograph
is theirs).
