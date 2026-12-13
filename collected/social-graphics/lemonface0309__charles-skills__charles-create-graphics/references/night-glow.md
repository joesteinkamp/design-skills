# Ethereal

The ethereal look: a dark photograph built from several and graded to one hue, in which one subject gives off the
only light and falls on what is nearest it, with a few words beside it small enough to whisper. Read it whole
before making one.

**Contents:** Goal · 1. The line · 2. The ground · 3. The second scene · 4. The light, then texture · 5. The
subject · 6. Type · 7. Render, check, measure · A set · Never · Deliver

## Goal

A sheet that is a feeling, late and quiet: in a night photograph, the thing that carries the feeling (a figure, a
flower, an eye, two people) glows, nothing else is lit, and the type sits beside it like a note. It is judged on a
phone beside the pieces it was studied from, where blind critics picked out the copies in these ways:

- **A light that lights nothing.** A glow that "stops at the outline", a lit thing whose light "never reaches the
  hands", grass at a glowing figure's feet left dark: each read as a sticker. The originals' lights burn, spill into
  the air and fall on what is nearest them.
- **An icon for a subject.** A smooth, symmetrical silhouette reads as clip art, never as a body that glows.
- **One frame on every sheet.** The same labels, `//` captions and tracked word in the same places on three sheets
  "share header and footer text, size and position exactly"; captions mirrored about the centre line or lined up on
  one margin read as a template.
- **The wrong small face.** Arial's slanted t-tops and curly or mixed apostrophes gave copies away; the originals'
  small type is Helvetica with straight quotes, white at full strength, never dimmed to grey.
- **A ghost word tied to nothing.** One clean, flat word cut evenly at both ends; the originals' ghost words are
  broken or upside down, carry the grain and have the subject, a pane or the script lying over them.
- **A filter.** Halftone as a regular patch, one texture or one grain over everything, contour loops round the
  subject or a target of rings on it, a script set alone in empty space.
- **Copy nobody would post.** Captions that tell a story in facts and counts (day 41, night 4015) were called
  templated; the originals say the feeling plainly.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command). This look's own parts are in the
skill's `style/night-glow/` folder (`<style>` below): `glow.py` (the picture's tool, run with `python3 -I`; its
first lines list every command), `night-glow.css` (the type voices, the ghost word, the hairlines), `fonts/` (the
script and the marker the kit lacks, with their licences) and `template/poster.html`, a box of commented parts with
no positions. The pictures are generated: [night-glow-pictures.md](night-glow-pictures.md) has their briefs and
repairs, on top of [generated-pictures.md](generated-pictures.md). What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies. Sizes in px are CSS px on the
template's canvas (on another sheet, scale them by the ratio of the widths), and fractions in glow.py are of the 2x
sheet.

## Steps

### 1. The line

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/night-glow.css <dir>/
cp -R <style>/fonts <dir>/fonts
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first: their own line and dates, or invented and said to be. Then
write in `<dir>/notes.md`:

1. **The line:** the feeling as one short line someone would say at night, in the first or second person. It goes
   on the sheet as the title or a caption.
2. **The subject that carries it, and how it gives off light.** The subject decides:
   - a figure, animal or thing cut from a photograph and burned white (a body, a bird, two people);
   - a light inside a photographed thing (a clock in an eye, a flower on fire);
   - the lightest band, at L 0.7 to 0.8, of a three-hue false-colour map of one photograph.
3. **The words:** the title in one voice (step 6), 0 to 4 captions of two lines each, any paragraph, and 0 to 2
   labels, every word invented. Say the feeling plainly and earnestly, the way someone captions a post about it: the
   title a familiar phrase naming it (the originals: Keep Creating, Creativity Takes Time, The Art of Letting Go),
   captions and paragraph about the feeling itself, lowercase allowed. Numbers go only in labels: a date, a year, an
   issue number. Why: the originals share a feeling; a clever fact with a count in it reads as an advert's copy.

### 2. The ground

Generate a night photograph with no light source in it (night-glow-pictures.md, "The ground"). A picture narrower
than the 2x sheet goes soft on it: upscale it first. Then fit and grade it:

```bash
python3 -I <style>/glow.py fit pic/ground-raw.png --out pic/ground-fit.png
python3 -I <style>/glow.py grade pic/ground-fit.png --out pic/ground-graded.png \
  --stops "#07060a,#1d1a24,#4a4558,#8f88a3" --median 0.27
```

- **3 to 5 stops of the ground's one hue,** from near-black (L 0.12 to 0.2) up to L 0.6 to 0.75, chroma under
  0.08. Grounds the originals use: violet, teal-navy, warm black, charcoal, blue-black, and once a neutral grey.
- **`--median` 0.23 to 0.34,** or about 0.68 for the one grey sheet a set may have. Why: a dark photograph's tones
  crowd into the first stop, and the sheet goes flat black. When `grade` says more than half the picture is black,
  generate it again with more faint light.
- **A false-colour map:** the subject is in this one photograph, lit and light-clothed, the rest dark. Give three
  hues as stops (violet or black darks, a teal mid such as #3b826f, cream or peach lights) and `--white` 80 to 90,
  so its lit side, 10 to 20% of the picture, falls flat into the top band and its features dissolve (Unquiet Soul:
  65% of the figure in the band, L σ 0.02). Paint down anything else that reaches the band first (glints, surf):
  `glow.py dim` with a box round each. Why: a portrait whose every feature stays clear reads as a filter, not a
  light.
- **A light inside a thing:** the thing is in this photograph, already glowing. The stops stay in the ground's hue
  with a last stop near white (L 0.95) and `--white` 99.8, so only the light burns; `--light` gives it its own colour
  (`--light "#e4b460"`) and `--light-box` keeps that colour to a box round it, so nothing else turns warm.

### 3. The second scene

The picture is built, never one plain photograph: at least one thing a camera could not record (6 of the 6
originals), and at least three layers of picture, one of them running off an edge (5 of 6). Lay at least one more
picture on the ground:

```bash
python3 -I <style>/glow.py grade pic/rain-raw.png --out pic/rain.png --stops "#000000,#1d1a24,#8f88a3"
python3 -I <style>/glow.py place pic/ground-graded.png --out pic/ground-2.png \
  --add "pic/rain.png,0,0,1,screen,0.45"
```

- Another photograph (rain, smoke, water, a sky) goes on with `screen` at 0.3 to 0.6, graded first with a black
  first stop so only its lights lift the ground; bands or panes of other photographs go on with `normal`.
- Or another figure, ghosted dark and upside down like Love Heavy's diver: `normal` at 0.3 to 0.5 with `flip` as
  `place`'s seventh field (`--add "pic/diver.png,0.2,0.05,0.4,normal,0.4,flip"`). Never a copy of the subject: a
  duplicate of the glowing figure was read as a copy.
- Keep it off the ghost word's band. Why: a subject on a single photograph reads as a sticker on a photo; the
  stacked scene gives the light a world.

### 4. The light, then texture

On the ground, in this order. The light first, so what is beside it catches it:

- **A cut-out:** light it and place it now (its photograph is step 5's), then let it fall on the ground:

  ```bash
  python3 -I <style>/glow.py light pic/subject-raw.png --out pic/subject-lit.png --halo "#d7fafb" --placed 0.3
  python3 -I <style>/glow.py place blank --out pic/subject-placed.png --add "pic/subject-lit.png,0.32,0.45,0.36"
  python3 -I <style>/glow.py spill pic/ground-2.png --out pic/ground-lit.png --layer pic/subject-placed.png \
    --reach 0.03 --strength 1 --tint "#d7fafb"
  ```

  `--halo` is the second hue or white, `--placed` the width `place` gives it, `--radius` 0.008 to 0.015.
- **A light inside a thing:** `spill --above` 0.1 under the light's L (`--reach` 0.05, `--strength` 1.5, `--tint`
  its colour) into pic/ground-3.png, then bloom it twice:

  ```bash
  python3 -I <style>/glow.py bloom pic/ground-3.png --out pic/bloom-1.png --above 0.6 --radius 0.01 \
    --strength 1.2 --tint "#e4b460"
  python3 -I <style>/glow.py bloom pic/bloom-1.png --out pic/ground-lit.png --above 0.8 --radius 0.06 \
    --tint "#e4b460"
  ```

  Why twice: on a white disc these two passes give the originals' fall of light (Creativity Takes Time's clock: L
  0.83 at its edge, 0.41 at 1.5% of the width, 0.26 at 4%), where one pass adds under 0.03 of L and the glow "stops
  at the outline". When `check` then puts more than 3% of the picture past L 0.85 (a big light: a door, a window
  held in the hands), lower spill to 1 and both blooms to 0.8 (a door in round 5: 7.8% at the numbers above, 2.3%
  at these).
- **A map's band:** bloom pic/ground-2.png once into pic/ground-lit.png, `--above` 0.2 under the band's L, `--radius`
  0.04, `--strength` 1.5, `--tint` the mid hue. The glow falls round the band and never lifts the band itself or a
  gap it encloses past its own L.

Then the texture, on the ground only:

```bash
python3 -I <style>/glow.py wear --out pic/wear.png
python3 -I <style>/glow.py place pic/ground-lit.png --out pic/ground-5.png --add "pic/wear.png,0,0,1,screen,0.45"
python3 -I <style>/glow.py screen pic/ground-5.png --out pic/ground-6.png --boxes "0.55,0.02,0.98,0.3"
python3 -I <style>/glow.py grain pic/ground-6.png --out pic/ground.png --sigma 11
```

- **One or two textures, each in one region only:** halftone in the lit haze (`screen`, one or two boxes; its
  default cell is the originals' 0.27 to 0.31% of the width); hairline contours (`contour` the graded photograph at
  2 tones between its median and its lights, `--blur` 0.004, `--dust` 0.3, laid with `place ... screen` at 0.3 to
  0.5); frosted panes (`.glass`). Never halftone as a band or a regular patch or dots in the blacks, and never
  contours traced as loops round the subject or a target of rings on it (a drawn ring is a hairline, step 6). Why:
  a texture in one place is a choice; the same one everywhere is a filter.
- **Grain last, sigma 10 to 12,** for σ 5 to 10 on the render's flattest patches. Why: one grain makes several
  photographs one surface.

### 5. The subject

**A cut-out:** generate a photograph of it on seamless white (night-glow-pictures.md, "The subject"), never a
silhouette or a drawing: a person, animal or thing in a lively pose, dark-clothed, sharp to the edge. The cut keeps
every finger, strand of hair, feather and hem; a smooth outline reads as an icon. Step 4 lit and placed it; now
`sink` it where the scene should cross it (feet in grass or ash, a body in water):

```bash
python3 -I <style>/glow.py sink pic/subject-placed.png --ground pic/ground.png --out pic/subject.png --y 0.78
python3 -I <style>/glow.py check pic/ground.png pic/subject.png
```

pic/subject.png lies over the grain, so it stays clean. Why: the originals' cut-outs burn to white (87 and 94% of
the core at L 0.97 or more, grain σ under 1 inside, 5 to 10 beside); a light under the grain reads as a sticker.

**A light inside a thing, or a map's band:** it is in the ground and glowed in step 4, so there is no
pic/subject.png (delete its `<img>` line from piece.html); run `check pic/ground.png`.

Read `check`'s lines against the look:

| Line | The look |
| --- | --- |
| lightest (L ≥ 0.85) | under 3% of a dark picture; the biggest patch is the subject, the rest specks (bokeh, a glint); a map's grain specks past 0.85 are fine |
| the cut-out's core | 85% or more at L 0.97, σ under 1 inside (read on the subject layer's opaque part, not its halo) |
| ground | median L 0.23 to 0.34 (the grey sheet about 0.68) |
| second hue | 0.15 to 17.5% of the picture (a map's band to 20%), at least 100 degrees round the hue circle from the ground's (the originals: 103 to 166), or any colour on a grey ground |
| grain | σ 5 to 10 |

Why the light falls on what is near it: within 2 to 3% of the width the grass, ripples or hands catch it on the
sides facing it and the gaps between stay dark (round Love Heavy's figure: L +0.30 within 1% of the width, +0.07 to
0.09 at 1 to 2%); past 3%, nothing. Only the light, its glow and what it falls on take its colour. Why the second
hue: the light reads as a thing of its own (5 of the 6). Only a warm monotone sheet goes without.

### 6. Type

Every small word is Helvetica, which macOS has, in regular weight (the originals': a flat-topped t, level ends on
the s and r; never Arial), in sentence case (a caption may start lowercase), with 0 to 2 lines of tracked caps at
0.25 to 1.6em, never mono, white at full strength (L 0.95 or more; the originals 0.97 to 1.0), every apostrophe and
quote straight. Only the ghost word, and a script across it, may be grey. The only big letters are handwritten or
one ghost word. Why: the picture is the headline, and a big set headline turns it into an advert; plain type at
caption size reads as a note beside the picture, and dimmed, as a template's secondary text.

- Set `--type` in piece.html to white leaned toward the ground's hue (oklch 0.97, chroma 0.006) for every small
  word, `--hair` the same colour at 30%, and `--ghost` the colour screened onto the band (#2b2a33 lifts a band at L
  0.2 by 0.16 and at L 0.3 by 0.13).
- **The title in one voice,** decided by the line's tone:

| Voice | Class | Size | For |
| --- | --- | --- | --- |
| Tracked caps, a centred line across the subject (Keep Creating) | `.trk` | cap 1.25 to 1.5% of the width (19 to 23 px), tracking 0.25 to 1.6em, no punctuation | a statement |
| A script across the ghost word or across detail, never alone in empty space: a fast signature hand of even weight, WindSong slanted a further 10 degrees by the class | `.scr`, `.scr.grey` (L 0.55) over a grey ghost word, a second line in `.big` | 45 to 95% of the width, white or grey | something tender |
| One marker word, its two-line sentence tucked against its last stroke, 0.4 to 1.7% of the width away, its last baseline on the word's foot | `.brush` and `.cap` inside one `.brushline` | 124 px, cap 8.7% of the width | something raw |
| A small serif block, a tracked line above | `.srf` | Bodoni Moda 600 caps, cap 1.6% (23 px); the line above 1%, tracked 0.38em | something solemn |

- **The ghost word, if any:** `.ghost`, Archivo 900, cap 17 to 27% of the width, tracking -0.04em, screened onto a
  plain band of the ground so it lifts the band 0.13 to 0.17 of L and the grain runs through it; broken over two
  lines (CRE/ATIVITY.) or turned upside down (`.flip`), cut by one edge through at least a quarter of a letter and
  not evenly at both, and crossed by other things: the subject, a pane or inset picture, the script, scratches.
  Never one clean flat word. On the grey sheet, a light grey with the class `dark`.
- **Captions** (`.cap`, Helvetica 400, cap 1.3 to 1.5%, 20 to 23 px) placed by eye against something, off the
  centre line: beside the subject, at a panel's edge or under the ghost word, each at its own height and left edge
  (Keep Creating: 4 captions, 4 heights, 4 left edges); the marker word and its sentence beside the subject near
  mid-height (Love Heavy: 43 to 50% of the height). Never two blocks mirrored about the centre line, a title and
  caption stacked on it, a paragraph floating in empty sky, or captions lined up on one margin like a list. A
  centred line only as the tracked title across the subject or as the sheet's only type (Unquiet Soul).
- **The captions' one flourish,** on at most one sheet in a set (2 of 6): `//` before each caption (`.lead`), its
  next line stepped in under the first word, one word italic (`<i>`) (Keep Creating); or one last word bold italic
  in a tight white box (`.box`) (Love Heavy).
- **Labels** (`.lbl`, caps, cap 0.9 to 1.1%, 14 to 17 px, tracking 0.02em): 0 to 2, each a tag of 1 to 4 words, a
  date or a number (12 March 2027, No. 07), not a phrase, where the picture leaves room: two on one edge, one in a
  corner or one up the side (`.lbl.up`), never one in every corner. A **paragraph** (`.para`, cap 0.8 to 1%, 13 to
  15 px, leading 1.25) in one column no wider than 36% of the sheet.
- **Labels and the paragraph sit below words-sets-checks.md's furniture floor** on purpose: the originals' set
  measure cap 0.8 to 1.6% of the width, and this page's numbers win. Its other rules hold: no halftone dot, scratch
  or contour within a cap height of a letter (the grain runs under everything), nothing that reads as interface.
- No leader lines, callout circles or arrows into the picture. Hairlines, last and 0 to 2 kinds: a faint ring round
  the subject (`.ring`, 40 to 90% of the width), a crosshair 20 to 60 px (`.cross`), a few rules (`.hair h`,
  `.hair v`).

### 7. Render, check, measure

```bash
node <kit>/print.mjs render <dir>
python3 -I <style>/glow.py check <dir>/out/piece.png        # the grain; its light numbers now count the white type
```

1. Two `PROBLEM` lines are expected and stay: type under a 1.2% cap (labels, paragraphs, the serif's line above)
   and the ghost word running off the canvas (one per line). Fix every other one.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the glowing subject, the title, the feeling.
3. Measure with `node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`: the cut-out's edge (fingers, hair
   and hem whole), the light on what is beside it, and every caption's cap height.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the ground's hue, the way the
subject gives off light, the title's voice. No two sheets share any of the three, or where the labels and captions
sit, and at most one sheet has the captions' flourish. What holds the set together is Helvetica, the grain and the
one light per sheet: keep those identical. Why: three sheets with the same frame of labels were read as one
template; the originals change the frame every time.

## Never

- **Never light from the scene:** lit windows, lamps, streetlights, sky glow, reflections on wet ground. The scene
  is dark and the subject the only light.
- **Never a subject drawn or generated as a flat silhouette,** smooth or symmetrical like an icon, and never a copy
  of the subject as its echo.
- **Never a big typeset headline across the top.** The title is small and tracked, handwritten, or a small serif.
- **Never small type in Arial, mono or grey, curly quotes, leader lines, callout circles or arrows** into the
  picture.
- **Never grain over a cut-out's core,** one texture over the whole sheet, or contours that outline the subject.
- **Never anyone's name, logo, handle, words, watermark or pictures,** and never a picture you didn't make given to
  an image model.

## Deliver

What words-sets-checks.md lists, with the line in one line, the subject and how it gives off light, `glow.py
check`'s lines on the pictures and on the render, and which pictures are generated.
