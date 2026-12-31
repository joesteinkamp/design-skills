# Soft focus

The soft focus look: one photograph of nature thrown out of focus until it becomes the sheet's colour, with
quiet type on it. It has two ways, and this page is the screened way: the photograph under a screen of
small white squares and hairline contour lines, with a light grotesk set large. The bare way, with nothing over the
photograph but film grain and one small white thing dead centre, in daylight or on a dark ground of warm light, is
[soft-focus-bare.md](soft-focus-bare.md). Choose the way first, then read its page whole before making one.

```
Does the sheet carry a headline, or facts to act on (an open day, a release with its date and place)?
├── Yes, or they ask for dots, contour lines or glass   → the screened way: this page
└── No: a mark or one short line for a brand, a studio  → the bare way: soft-focus-bare.md, and nothing more of
    or a product, nothing to act on; or they ask for a     this page
    blurred photo with a small logo in the middle, a
    photograph from a moving train, film grain, a dark
    grainy gradient with a white mark in the middle
```

**Contents:** Goal · 1. The plain title, then the idea the texture acts out · 2. The photograph · 3. The ground ·
4. Where the type goes · 5. Glass, only when the idea has one · 6. Type and words · 7. More than one sheet ·
8. Render and check · Never · Deliver

## Goal

A sheet that is calm from across a room and a photograph from a hand's width: petals, a cloud or a horizon still
have their shapes inside the blur, the dots and lines read as a shimmer, and one plain title sits in a light
grotesk. It is judged on a phone beside the best brand posters of this kind, and it fails in four ways:

- **A gradient a computer made.** If nothing in the ground can be named, the sheet is a mesh gradient with a
  headline. This is the first thing every critic checked.
- **A filter.** The same dots and lines laid the same way over every sheet, with no job.
- **A web page.** A centred headline over a button, a card with a feature list, "Get started today".
- **Glass that is not there, or glass as a chip:** a pane the tone of its ground, or a small round bead that reads
  as an app's button.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/soft-focus/` folder (`<style>` below): `ground.py` (the defocus, the dots, the lines and
the grain, and the sheet of blurred candidates), `soft.css` (the type, the seat and veil under type, the milk
glass), `soft.js` (the small marks) and `template/poster.html`. Making and choosing the photograph is in
[soft-focus-pictures.md](soft-focus-pictures.md). Whose facts go on the sheet, the small-type floors, a set and the
checks every render gets are in [words-sets-checks.md](words-sets-checks.md).

Sizes in px on this page are CSS px on the template's canvas: on another sheet, scale them by the ratio of the
widths.

## Steps

### 1. The plain title, then the idea the texture acts out

Start the piece and a notes file before any layout:

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/soft.css <style>/soft.js <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

In `<dir>/notes.md` write the facts (words-sets-checks.md, "Whose facts"), then the title: the thing's own name, or
a plain statement of what happens ("Flowers expected Saturday", a show's name, a record's name). The idea never
goes in the words. Why: "X, on purpose." and "forecast: flowers." were both called stock twist headlines. Drawn by
the lines, the same idea needs no words.

Then find the idea, which is a job for the contour lines. These questions produce it:

- **Which chart or instrument belongs to the subject?** A weather chart's isobars for an open day outdoors. A
  record's grooves for an album. A viewfinder's focus frame for a photography show. A map's contours for a walk.
- **What would the lines measure if they were real?** Pressure round a high. Sound round a spindle. Height round a
  hill. Ripples round one stone.
- **What stands at their centre?** The lines ring one point. Something true sits there: the flower's own heart,
  the chart's H, the place.

Write it as one line: *the lines are ___ round ___, so the sheet reads as ___*. Keep the line no other subject
could use. It decides three things below: where the lines sit (step 3), what is printed at their centre (step 4)
and whether the sheet has glass (step 5).

Why an idea at all: the same dots and lines over every sheet were called "like a filter". Even with a job for the
lines, three sheets that shared every layer and each carried one glass object were called "one preset with new
words", which is why the glass depends on the idea too (step 5).

### 2. The photograph

Follow [soft-focus-pictures.md](soft-focus-pictures.md): one photograph in colour, theirs or made sharp by the
image model from that page's request (a found one is its fallback), chosen on a sheet of blurred candidates, never
on the sharp frames. It leaves that page as `pic/<name>.png` (a found one `.jpg`) with its record in
`pic/sources.json`, and with a `--box` that keeps each petal or cloud a tenth of the sheet or more.

### 3. The ground

```bash
python3 <style>/ground.py pic/<name>.jpg --out pic/ground.png --box x,y,w,h \
    --blur 0.028 --sat 1.1 --lift 0.06 --gain 1.05 \
    --dots pitch=0.022,max=0.48,alpha=0.28,patch=0.5 \
    --lines gap=0.045,cx=0.76,cy=0.57,bend=1.0,r0=0.1,r1=4 \
    --keep "x,y,w,h,soft;x,y,w,h,soft" --seed 7
```

It writes the ground at `--size`, the sheet at 2x (the template's canvas when left out), and `pic/ground-330.jpg`. Keep
the command line in notes.md: it is how the ground is remade. Make it twice: once with no `--keep` to see where type can
go (step 4), then with a keep box behind every block of type.

| Part | Setting | Keep it within | It has gone wrong when |
| --- | --- | --- | --- |
| Defocus | `--blur` | 0.026 to 0.035 of the width | under: a petal has an edge. Over: nothing can be named, and at phone size the sheet reads as a gradient |
| Lift | `--sat`, `--lift`, `--gain` | 1.0 to 1.15, 0.04 to 0.1, 1.04 to 1.1 | the colour is greyed or heavy: lift it a little, never past these |
| Dots | `pitch`, `max`, `alpha` | 0.020 to 0.024, 0.46 to 0.52, 0.26 to 0.30 | finer, they do not survive phone size; coarser, each square is seen and the screen stops being a shimmer |
| Where the dots are | `patch`, or `vfrom`, `vto`, `vend`, `vgone` | `patch` 0.5; or one band of the sheet | they cover the sheet evenly |
| Lines | `w`, `gap`, `bend`, `alpha` | 0.0014 to 0.0016; 0.018 (grooves) to 0.05 (isobars); 0.1 to 1.2; 0.45 to 0.9 | thicker, they are stripes; with `bend` at 0 they are a target; white rings over the photograph's lightest part cannot be seen at any `alpha` |
| Where the lines are | `cx`, `cy`, `r0`, `r1`, `y0`, `y1` | ONE place: round the centre from step 1 | they cross the whole sheet, or have no centre |
| Grain | `--grain` | 0.035 | it reads as noise |

- **The centre comes from step 1.** `cx`, `cy` put the rings round the thing that stands there (they may lie off
  the sheet for a corner of rings), and `r0` starts the first ring clear of what is printed at the centre.
- **Dots are white squares with slightly rounded corners, bigger where the photograph is brighter.** The tool cuts
  them from the same photograph, so its shapes ghost through them. Never round, coloured or dark dots.
- **`--keep` behind every block of small type and every white headline.** Why: a dot beside a corner label read as
  a bullet, and a white line through a white headline as a thread.
- **Open `pic/ground-330.jpg` and say what the photograph is of.** If you cannot, lower `--blur` or tighten
  `--box`; if you still cannot, it is the wrong photograph (pictures page, "When it fails"). Why: that the ground
  still reads as a photograph is the whole difference between this look and a gradient, and the first thing every
  critic checked.

### 4. Where the type goes

Read it off the ground at 330 px wide: find its plainest light area and its plainest dark one.

```
Where can a headline of three lines sit?
├── a light, plain area a third of the sheet or more (sky, pale petals)
│        → there, in ink, flush left on the margin, 150 to 190 px
├── only saturated or dark colour
│        → at the foot or the head in white at weight 380, 110 to 130 px, with every dot and line kept out from
│          behind it (--keep)
└── step 5 finds a pane → on the glass, in ink
```

- **One margin, 60 px,** on all four sides. Every block's outer edge sits on it. Things that share a column share
  it exactly (words-sets-checks.md, "Render and check", near-misses).
- **What stands at the lines' centre is printed plainly, in ink:** a chart's H with its pressure under it, a
  record's label, a place name. It is type, never an object.
- **Facts sit in a foot row under a hairline (`.hair`), or in the corners.** White facts on a light foot take a
  `.seat`: a gradient in the photograph's own darkest colour (`--seat: r, g, b`), which the tool cannot add for
  you. Ink labels over a dark or busy head take a `.veil`.
- **Never a date in a tag.** It goes in the foot row. Why: a date in a dark rounded tag was called "a black
  button-shaped pill", the strongest generated tell in its set.
- **20 to 30 words, five type sizes at most** (the render counts them). One small mark from `soft.js`
  (`<sf-mark name="bloom">`) beside the name it belongs to, never two.
- **Never a headline centred over one centred line and nothing else,** unless both are on a pane. Why: three
  critics marked sheets down for reading as a section of a website.

### 5. Glass, only when the idea has one

```
Does the idea from step 1 hold something made of glass, or looked at through it?
(a camera's focusing screen, a lens, a window, a record under its lid, a jar, a slide)
├── No  → no glass. The sheet is the photograph, the texture and the type.
└── Yes → ONE object in milk glass, the size the thing would be on this sheet:
         ├── a pane (a screen, a window): 62 to 70% of the sheet's width, corner radius 26 px, the headline on it
         └── a disc (a record, a lens): 45 to 55% of the width, centred on the lines' centre
```

Never smaller than 40% of the width, and never a round or rounded chip that carries one letter, one word or an
icon. Why: a glass bead 148 px across with an H on it "looks like an app button" to two critics, and a real
weather chart prints a plain H. A sheet does not need glass to be this look; it needs the photograph.

```html
<div class="glass" style="left:170px;top:250px;width:740px;height:940px;
     --glass-low:rgba(244,234,255,0.44);--glass-deep:rgba(80,40,150,0.12);--glass-shadow:rgba(48,14,110,0.62)">
  <div class="sheen"></div>
  <h1 class="head" style="left:0;right:0;top:208px;text-align:center;font-size:172px">Out of<br>focus</h1>
</div>
```

- **It is milk glass: lighter than everything behind it.** A white veil of 35 to 60% (`--glass-lit`, `--glass-mid`),
  its far corner in the photograph's palest colour (`--glass-low`), type on it in ink. Why: frosting a ground that
  is already out of focus changes nothing, so a pane tinted like its ground "reads as a pale patch" (two critics).
- **Its shade and its shadow are the photograph's darkest colour** (`--glass-deep`, `--glass-shadow`; sample it with
  `node <kit>/print.mjs palette pic/ground.png`), never grey or black.
- **`--glass-blur` between 9 and 22 px,** so the photograph's shapes still pass behind it. Why: with more blur and
  more white a disc "reads as plastic".
- **It sits where the ground changes colour under it.** A disc on its own colour "barely stands out". Test it at
  330 px wide with the type covered: the whole rim must be visible.
- **What belongs on the object goes inside its element** (a focusing screen's four corner brackets and its
  exposure readings, a record's grooves and label), and comes from the idea, never from a list of ornaments.
- **A pane is the riskiest object: use it only when the idea is the pane,** and on one sheet of a set at most. Why:
  a critic called a centred glass card with a title on it "the stock glass-card photo-exhibition layout", even with
  a viewfinder's brackets round the words. A pane that is only a card for the words has no reason to be glass.
- **The glass is this sheet's one material.** It is drawn by `soft.css`, because type sits on it; a soft focus
  sheet takes no finish from finishes.md, with glass or without.

### 6. Type and words

One face, Geist (`data-fonts="geist"`), in ink `#26211d` or white. Never grey.

| Part | Class | Size on the template's canvas | Weight | Set |
| --- | --- | --- | --- | --- |
| Headline | `.head` | 110 to 190 px | 330 to 350 in ink, 380 in white | sentence case, tracking -0.05 em, line height 0.97 to 1.04, three lines at most, no full stop |
| Sub line | `.sub` | 46 px | 380 | one line or two, only if it adds a fact |
| Facts | `.fact` | 37 to 42 px | 500 | when, where, how much; tabular figures |
| Labels | `.label` | 22 to 26 px | 500 | capitals, tracking +0.085 em: whose it is, what it is |

- The facts are the lines a viewer acts on, so they keep the floor in words-sets-checks.md ("Small type"): cut
  "Free entry, no booking" to "Free entry" before setting it smaller.
- Never bold, condensed or serif type, and never capitals for a headline. Why: the look is a quiet voice set
  large; a heavy headline over a blurred ground is another look's sheet.
- Never a shadow, a glow or a gradient on type. Where white type will not hold, it needs a seat or a keep box.

### 7. More than one sheet

Write the rows words-sets-checks.md asks for ("A set"). In this look the second column is three things: the
photograph's two colours, the lines' job and where they sit, and the glass (none, a pane, a disc).

- The lead colours of two photographs differ by 40 degrees of hue or more. Why: a lilac sheet and a pink one side
  by side were called "close in hue".
- At most two sheets in three carry glass, never the same shape twice.
- The headline sits in three different places: on glass, in the sky, at the foot.

### 8. Render and check

```bash
node <kit>/print.mjs render <dir>          # out/piece.png (at 2x), out/piece-phone.png
```

Walk words-sets-checks.md's "Render and check", then this look's own:

1. At phone size: name what the photograph is of, and read the headline. The dots and lines are a shimmer there;
   if they read as static or stripes, they are too coarse or too many.
2. At phone size, when the lines draw the idea (isobars, grooves, contours): count three rings. If you cannot,
   raise `alpha` toward 0.9 and move `cx`, `cy` so the rings cross a darker part of the photograph, never widen
   `w`. If they still cannot be counted, the idea must already be read from the words and the mark at the rings'
   centre, with the rings as shimmer: check that it is. Why: a forecast drawn in isobars nobody could see was
   called a thin sans on a blurred photo.
3. At full size: no dot or line behind small type or through a white headline; every dot a whole square; the lines
   hairlines, ringing one centre.
4. The glass, if there is one: its whole rim visible with the type covered, and nothing on it clipped by its edge.
5. Read the sheet as a stranger: is it a poster, or a page of a website? A button, a card of features or a call to
   sign up makes it the second.

## Never

- **Never a gradient a computer made:** no ramp between two inks, no field of flat colour, no mesh. The ground is
  one photograph, and something in it can still be named.
- **Never a sharp photograph, two photographs on one sheet, or a photograph of a person.**
- **Never the same dots and lines on every sheet.** Each sheet places them once, with a job.
- **Never texture behind small type,** dots in a foot row, or lines through a white headline.
- **Never round, coloured or dark dots, thick or coloured lines,** or grain heavy enough to read as noise.
- **Never glass the tone of its ground, an opaque card over the best part of the photograph, two glass objects, or
  a glass chip.**
- **Never a button:** a capsule, a dark tag with a shadow, anything with an arrow.
- **Never paper, a fold, wear or ink texture, and never a finish.** The surface is the photograph's own grain.
  Why: this look is light, not print; paper under it reads as a faded photograph.
- **Never sparkles, glows, neon, emoji or 3D blobs.**
- **Never a photograph the model blurred, haloed or grained itself.** It makes the photograph sharp, and
  `ground.py` does the rest (pictures page, "Who makes what").

## Deliver

What words-sets-checks.md lists under "Deliver", plus the idea as its one line from step 1 and the ground's command
line (in notes.md), so the ground can be remade.
