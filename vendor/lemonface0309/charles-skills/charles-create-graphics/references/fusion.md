# Two looks in one poster

A fusion is one poster made of two looks ("an old master and the space age", "a Japanese print on a Swiss
sheet"). It has to do three things a single look does not: show both looks in half a second at card size, beat each
source shown alone, and still read as ONE printed sheet. The steps below are in the order that failed first when
they were skipped. Sizes are CSS px on the sheet poster.md measures in: on another sheet, scale them by the ratio of
the widths.

**Contents:** Is it a fusion · What each look gives · 1 The hinge · 2 The hinge is the hero · 3 One print · 4 The system · 5 The words ·
6 Card size · 7 The reveal · 8 The tests · A set · Never

`<kit>` is the skill's `kit/` folder. The fusion tools are in `<kit>/fusion/` ([their README](../kit/fusion/README.md)).

## Is it a fusion

```
What was asked for?
├── two looks ("botanical plates and Swiss design", "sports photos with HUD graphics")  → this page
├── a look and a material ("a botanical plate in holographic foil")   → the look's reference, then finishes.md
├── a look and a subject from another world ("a sneaker as a botanical plate")
│        → not a fusion: the look's own reference, with that subject as its picture
└── three looks or more → two. Ask which two, once
```

A look this skill has a reference for (every row of SKILL.md's Look table) brings its own rules for pictures and
type. Four more that fusions keep asking for (old masters, colour woodblock prints, 19th-century display type, sports
photographs with an instrument layer) have a card each in [fusion-looks.md](fusion-looks.md). Read the reference or
card of BOTH looks: this is the one case where two looks are read for one piece.

## What each look gives

A fusion takes the hero picture from one look and the system (sheet, faces, small type, marks) from the other
(steps 2 and 4). Botanical, space age, Japanese Swiss, neo-Swiss and motion blur sports poster can give either. The four
below give what this table says, read from the look's own page for that part only. Their pages give px on their
own templates' canvases: scale a number by the fusion's sheet width over the template's.

| Look | As the hero | As the system | In a fusion, never |
| --- | --- | --- | --- |
| Hard tech | the machine seen through, screened onto the dark sheet so its black is the sheet's black | the name fitted to both margins, leaders and mono rows, each measuring the other look's picture | on a light sheet: the picture has no black to sit in |
| American dynamism | nothing: it has no picture | the printed grid, one giant fitted word, mono rows on cell lines; the other look's picture stands on a cell line | a second giant headline |
| Supergraphics | one stripe device that runs on from a line the other look's picture already rules | its stepped inks and the faces of its years | stripes boxed inside a frame |
| Soft focus | one photograph out of focus as the sheet's whole field, with the other look's sharp subject on it | one glass object and a light grotesk | glass the tone of its ground |

Two of these fused with each other work only when one is a pure system (American dynamism) and the other a pure
picture. Two pictures, or two systems, give "two things on one sheet"
(step 1, rule 3).

## 1. The hinge

Before any layout, find the one thing that already belongs to both looks. That is the hinge, and the poster is
built on it.

| Kind of hinge | Look for | It reads as |
| --- | --- | --- |
| A word | a name the subject shares with the other look's world, in the subject's own language | a maid pouring milk, and the galaxy the Dutch call the milk way |
| A shape | a form in the picture that is one of the other look's primitives: a disc, a triangle, an arc, a grid, a column | the hollow of a wave that holds a sun |
| A line system | lines the picture already rules: rain, hatching, court markings, a horizon | lane lines that run on as an instrument's lines |
| A material | what the pictured thing is made of, when the other look is made of it too | a tree peony's wood, and letters cut from wood |
| A number | a measure in the picture's own record that the other look would print large | a shutter time, a height, a count |

How to search:

1. Write five nouns that are IN picture A (things, materials, actions) and five primitives of look B (its shapes, its
   marks, its favourite words).
2. Cross them, and say each candidate as "X is already Y" ("the rain is already ruled lines"). Keep the ones that
   are true without an explanation.
3. No hinge in three pictures of the subject: change the subject, never the rule. Two looks that share nothing give
   a poster of two things on one sheet.

**The hinge is drawn, never written.** A viewer who cannot read the type must still see it. A hinge that lives in a
caption or a number alone (the shutter time of a blurred photograph) made a sheet judges called clever and nobody
called striking. Use a number hinge only when the picture shows the quantity (a blur as long as the number says).

Why: on eight fusions, the four built on a hinge passed their judges and the four built by "one look leads, the
other lends its type" were called "the stock museum poster" and "a photo stuck onto a painting".

## 2. The hinge is the hero

The place where the two looks meet is the largest and brightest event on the sheet.

- **Size.** The hinge and what it joins take 50% of the sheet's height or more, and the meeting itself (the stream
  turning to stars, the disc inside the wave) is at least 20% of the sheet's area. Hairlines do not count: rain
  drawn as hairlines across a sheet was read as "scratches on a scan".
- **A stroke that joins the two** (a pour, a thread, a beam) is 8 px wide or more for most of its length, so it is
  still 2.5 px at 320 wide, and it shows what it turns into before half its length. A 4 to 6 px
  stream from a jug to a galaxy read at card size as "a white scratch", and "the change is the whole joke, and you
  can't see it at 320"; widened, with stars by mid-fall, the same stream read as the hinge.
- **One figure.** The two sources join into one continuous shape with one outline you could trace: a stream that
  leaves a jug and widens into a galaxy; a wave whose hollow closes round a disc. Two subjects side by side, or one
  floating over the other, are two pictures.
- **Light.** The hero holds the lightest tone or the strongest colour on the sheet, on the calmest field. Then run
  `python3 -I <kit>/fusion/tone.py value out/piece.png --hero x,y,w,h --field x,y,w,h` and fix every `PROBLEM`:
  big shapes that differ by under 0.17 of lightness at phone size read as one mass (the two sheets a reviewer called
  "murky" and "flat" measured 0.15 and 0.12; six that carried measured 0.17 to 0.21).
- **One hot colour,** taken from the hero picture with `print.mjs palette`, on 2 to 8% of the sheet. A sheet graded
  into one hue with no second colour was called "a preset filter" by three judges.

Why: the fusions their owner kept each had one luminous hero filling the sheet (foil through an iris, a chrome
visor, a gold halo). The ones he called "not impressive" had a true idea shown small, in mid-tones.

## 3. One print

Two sources share a sheet as a print does: as inks on one paper. Never as a scene.

**Never fake a shared space.** Do not put a photograph inside a painting's room, relight one source to the other's
window, or cast one's shadow on the other. Five rounds of matching colour ramps, sharpness, craquelure, a lit limb
and a wall shadow still ended at "pasted in": the eye checks a scene against the world and a collage against the
page. Lay both on the SHEET, each keeping its own light.

```
What are the two sources?
├── a painting and a photograph
│     → both sit on the sheet's flat field. Cut the figure out (`uv run <kit>/fusion/matte.py`, with --pull so the old
│       wall leaves its edge). The sheet's dark is the painting's own darkest tone (`tone.py probe`), never #000.
│       Bring the photograph toward the painting's tone (`tone.py match --amount 0.5` to 0.8) and, at the size it
│       prints, to the painting's sharpness (`tone.py grade --soften`). One grain over both
├── a print or plate and a drawn system (discs, arcs, bars, type)
│     → the plate's paper becomes the sheet's paper (`print.mjs plate --mode lift`), and the system's shapes print
│       as flat inks in the plate's own colours (`print.mjs palette`), one of them at full strength. A flat shape
│       BEHIND the picture is knocked out of the picture's lights (foam, a pale petal, bare paper inside the
│       drawing) and trapped a hair under its lines: red multiplied through the lights is mud. The overprint
│       that shows a third colour is ink over ink: type over the flat shape, or one flat shape over another.
│       A colour print's pale sky is "paper" to `plate`: separate sky from lights yourself (flood from seeds in
│       the sky through everything that is not ink, with the breaks in the key-block lines closed first), and
│       keep a graded sky as a layer of its own, to keep, mask or drop
├── a plate and large type
│     → a weave: the plate passes behind some letters and in front of others (`<kit>/fusion/split.py`; the type
│       stays one copy). On a dark sheet use the cut plate; on a light one the lifted plate over its knock-out
└── a photograph and an instrument layer
      → grade the photograph in a hue it already holds, keeping part of its colour (`tone.py grade --keep 0.2` to
        0.4), and give the sheet one second colour the grade does not contain. Instruments print in the sheet's
        light ink and start from the photograph's own lines
```

- **One black, one light.** Every dark on the sheet is the same warm or cool near-black; every light the same bone
  or white. Sample both from the hero picture.
- **Four inks at most** besides the sheet, all found in the hero picture.
- **One grain** (`<print-grain>`) over everything, and nothing else joining the sources: no drop shadow, glow, bevel
  or vignette.
- **The field belongs to a look too.** A figure cut onto a bare field read to three judges as "a cut-out on flat, empty
  black ... a sticker on a studio backdrop", even ranked first. Give the field the other look's own texture, faint and
  real: for the space age, a sparse field of a real star map round the figure (the space half then owns the whole
  sheet, not one strip of it); for a print, its paper.
- **Trap, then measure it.** "A hair under its lines" means no paper between a flat shape and the picture's line at
  100%: one fusion shipped to its critics with crescents of bare paper up to 20 px wide between a wave and its disc.
- **A live shape that stops at the picture's edge** (a disc behind a wave, a word behind a figure) goes in a group
  with `mask: url(pic/under.png)`. The mask is read from the file's ALPHA (a greyscale picture masks nothing), and
  the group, never its children, carries `mix-blend-mode: multiply`: a masked element is its own stacking context.
- **Edges.** A cut edge is clean and one or two px soft at 2x. A figure may also fade into the sheet where its own
  picture falls into shadow; never a hard edge on one side and a fade on the other of the same form.

## 4. The system

The look that does not give the hero picture gives the sheet's system: its grid, its faces, its small type and its
marks, by its own reference or its card in fusion-looks.md.

- **One headline face, one small-type face.** Both from the system's look. A second display face only when the
  system IS a mixture (a specimen page).
- **Every mark measures or names something in THIS picture,** and sits on the thing it measures. "At most two marks"
  is a single look's rule; a look whose substance is its marks (an instrument layer) may carry more, each one true.
  Order of preference: a measurement of this frame, then the picture's own record (camera, date, collection), then
  the rules of the sport or the trade. Rulebook figures that would fit any picture of the subject read as filler.
- **The picture is at least as large and as whole as on its source.** A fusion that shrinks or crops its own source
  loses to the source shown alone.

## 5. The words

The headline says the hinge, in one word, two words, a numeral or one glyph (poster.md's ONE WORD, TWO WORDS,
NUMERAL or GLYPH), and it is a fact. Test: swap either look out; if the line still holds, write another.
("Named for the rainbow" on an iris in rainbow foil; the Dutch word for the galaxy under a Dutch maid pouring milk.)
The small type is the two sources' records: maker, date, collection, number. No motto, no invented issuer, and no
line about design.

A numeral headline needs stakes: it explains its own picture. "1/30" on a runner panned at a thirtieth of a second
did ("the shutter stayed open and the camera followed her"); "89°", a vaulter's trunk measured against the bar, was
"true but has no stakes: a scroller can't tell whether 89° is good, rare or normal". Fix the measuring method before
you read the number off it: one fit's rows moved a headline from 89 to 90.

A gloss that spells the hinge out ("Dutch for the Milky Way: the milk way") reads as explaining the joke, and across
a set the same kind of gloss on several sheets became the tell of "one formula". Let the picture and the headline
carry it: MELK over WEG beside a pour needs no dictionary line.

## 6. Card size

A fusion is met small: a card in a video, a tile in a feed. Design it at 320 px wide first.

- Three masses at most: the hero, the headline, the field.
- The headline's capitals are 9% of the width or more. Small type is texture at this size; it still has to be true
  for the viewer who opens the piece.
- Make `out/piece-320.jpg` (`sips -Z 427` or any resize to 320 px wide) and look at it BEFORE the full render. If you
  cannot name both looks in the time it takes to read this sentence, go back to step 2.

## 7. The reveal

Shown in a video, the two source cards become the poster in one move: `<kit>/fusion/merge.html` rendered by
`<kit>/fusion/moment.mjs` (the commands and defaults are in the tools' README). Six motion judges shaped it; what they
passed:

- **Crop the locked card from inside the poster.** One card's picture is in the poster (the painting, the print, the
  photograph). Register it (`uv run <kit>/fusion/register.py out/piece.png cards/a.png cards/b.png` prints `lock` and
  `S`), and cut that card from the same source so its square lies wholly inside the poster at 0.6 to 0.95 of its width
  (`s` in `S`; at slot / poster width, 0.8 for a 360 px card and a 450 px poster, the picture never changes size). The
  poster is then already under the card, registered, and the picture travels as ONE picture: "the Milkmaid carrying
  straight through is what sells 'these became one'" (registered 7 against 5 unregistered). A card that shows more of
  its source than the poster leaves bare corners while it goes. The closer crop usually reads better at card size too.
- **It starts from the two cards exactly as shown.** Frame 0 is the two-card still to the pixel (check it after every
  render: largest difference 0) and it is moving, eased, on frame 1. A gap that closes in one frame "reads as a pop".
- **One rectangle on one curve.** The rectangle narrows and grows taller at the same time, its area about the same,
  and the poster's registered travel runs on the same curve, so the two arrive together: at rest by 0.35 s, nothing
  after. Width finishing before height read as "squash, then stretch" (6 and 4 of 10); a rectangle that arrived before
  the poster's travel did read as "lands low and right, then glides back" (5); one curve scored 7, twice.
- **Clear the cards while the move is fast.** Both are wiped from the gap toward their outer edges by 0.2 s. Where the
  rectangle is still wider than the poster's box, that margin takes the poster's own edge colour and closes in. A strip
  of the old picture that clung to the edge until 0.23 s read as "a book spine" (4).
- **No fades, no boxes.** A locked card fading off the poster read as "a double exposure ... the one thing here that
  looks cheap" (4); the other card flying into its part of the poster as a translucent rectangle read as "a glitch"
  (4). To carry that card in, it needs the poster's layers and a soft mask in the shape of what it becomes, never a
  rectangle; nobody has built that yet.
- **A short shutter.** Motion blur on a third of the frame's time; more turned the frames of the merge into "a smear"
  with the title doubled.
- **Nothing outside the rectangle, nothing bare inside it,** and no glow, flash, bounce or push afterwards.
- A hinge that can itself be seen moving (rain falling, an arc drawing on) may have its own page for `moment.mjs`.
  Keep it to one move that starts on a finished poster with one part arriving.

What still reads weakest to a judge: the seam's hard edge in the first frames ("a reveal, not a flow") and the
unlocked card being wiped rather than becoming part of the poster.

## 8. The tests

1. **Half a second.** A fresh agent sees `piece-320.jpg` with the headline covered and names what it is made of. Both
   looks must be in its answer.
2. **Better than either alone.** The poster beside each source at the same height, unlabelled: a fresh agent must
   prefer the poster to both, by a clear margin. When it loses, the picture is smaller or less whole than its
   source (step 4) or the hero is not luminous (step 2).
3. **Among sheets that passed.** The poster among four of this skill's `examples/` and the references in
   `print.mjs refs`, at 320, 540 and 1080 px: never ranked last, never called templated. Ask for impact first
   ("which would you stop for") and reasons second; a judge asked about craft rewards a tidy idea that nobody stops
   for.
4. **The numbers.** `render` prints no `PROBLEM`; `tone.py value` prints none. A full-bleed photograph measured 0.13
   to 0.14 against the 0.17 floor however it was graded; for one, the hero-against-its-own-field reading is the one
   to pass.
5. **Which two look most alike.** Ask it in every test among other sheets (below, "A set").

## A set

Fusions usually come in sets (a reel of four, a series of reels). Judges compare a sheet with its siblings and with
the sets before it, and they match recipes, not parts: a vermilion disc in a print on a paper sheet with a grotesk
title was called the twin of an earlier Japanese Swiss sheet by three judges in a row, although the kit's own
`house` record of the two shared none of eight features; an old master cut onto black under one foreign word in
metal ink with a gloss was twinned with an earlier one twice. So:

- Before roughing, list the recipes the set and the series already used (sheet colour, what the hero is, how the
  headline sits, the gloss, the small-type voice) and rough away from them.
- "Japanese prints and Swiss design" lands by default on the Japanese Swiss recipe (a red sun on paper). If the
  series has one, choose a print whose own form is a Swiss primitive instead: strands as columns, blown sheets of
  paper as blocks.
- Ask "which two look most alike, and why" in every cross test, and change what makes a twin before the next judge.
- The small-type voice (capitals, records, coordinates) is this skill's house voice. Across a set it reads as "one
  system"; judges called whole sets "templated" for it while ranking single sheets first. Vary what the small type
  SAYS from sheet to sheet before you vary how it looks.

## Never

- **Never a photograph inside a painting's space,** or any shared light between two sources.
- **Never a hinge only the caption explains.**
- **Never half of each:** two heroes of equal size, two headline faces from two looks, two hot colours.
- **Never a look's costume without its substance:** a red disc with no reason, instrument marks that measure
  nothing, Japanese that is not checked content, wood type on a sheet with nothing of the period.
- **Never the most reproduced picture in its bare form.** A picture everyone has seen (a famous wave, a famous girl)
  needs the hinge to change what it is doing; laid whole on a grid it is "the stock museum poster".
- **Never a generated picture where a real one exists,** and never another maker's piece as a reference for one.
