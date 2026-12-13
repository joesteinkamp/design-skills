# The cover poster as an object

The numbers a cover poster keeps whatever its look. They were measured on fourteen reference posters and on four
posters of this family that their owner approved, then corrected by blind judges; each carries its reason, so you
can tell when a case falls outside it. Sizes are CSS px on the 1080 x 1440 cover; percentages are of the sheet's
width unless a line says height.

**Contents:** The sheet · The peak · Presence · The meeting · Edges · Where the type goes · Type sizes · Cover
furniture · The house · Words · Panels · What the render must show

## The sheet

```
Where will it be seen?
├── nothing said, a feed, a cover, a deck, a reel        → COVER  1080 x 1440 (3:4), rendered 2160 x 2880
├── "a poster for the wall", a phone's full screen, print → TALL   1214 x 2048, rendered 2428 x 4096
├── "a record cover", "album art", a square               → SQUARE 1080 x 1080
├── "4:5", "an Instagram post"                            → FEED   1080 x 1350
└── a build someone will show step by step                → STEPS  642 x 856 (`new --format poster-step`), rendered
                                                            1284 x 1712: the COVER at 0.594 of every size here
```

When the person names a sheet, keep it, and find a picture that holds it at 2 source px for every CSS px it
covers. If no real picture of the subject is that large, keep their sheet, show the picture in a band or a window
it can fill sharply (Presence), and say so in the delivery. Why: the sheet is theirs to choose; an enlarged soft
photograph is the first thing a judge sees at full size.

Set it on the canvas: `<print-canvas w="1080" h="1440">`. A look's own template starts at one of these; change `w`
and `h` and scale its sizes by the ratio of the widths. Why COVER is the default: at 3:4 a subject can take 55% of
the height and still leave the headline a band of its own; the tall sheet needs a subject that is itself tall.

## The peak

Before placing anything, name the one thing a phone shows first: the subject's face, a giant numeral, a disc, a
word. Everything else is sized so that it cannot compete: the second-largest thing on the sheet is at most 60% of
the peak's area. Why: judges called every even, tidy sheet "templated", and put the one piece "that takes a
designer's risk" first two rounds running.

## Presence

The subject owns the frame. Read these off the render (`covers N% of its frame` for a picture on bare paper;
measure a full-bleed picture's subject on `print.mjs grid`).

| The sheet is carried by | The subject measures |
| --- | --- |
| a cut-out or lifted plate (a plant, a building, a figure) | 55 to 100% of the sheet's height, or 70% of its width for a wide subject; it covers 30 to 60% of the sheet (a spray or a hanging bunch has air in it and sits at the low end) |
| a full-bleed photograph or painting | the whole sheet or a band 55 to 75% of the height; the subject inside it at least 45% of the sheet's height |
| a wide subject that cannot be tall (an aircraft, a bridge, a horizon) | a band 36 to 45% of the height across the full width, under a NUMERAL or ONE WORD that is the peak instead |
| a window (a slit, a panel, tiles) | the window 22 to 36% of the width and 80% of the height or more; or tiles over 70% of the sheet |
| no picture: a numeral, a word, a gradient | the numeral's capitals 40% of the width or more; a gradient's turn a third to a half of the sheet wide |

One calm field (paper, black, sky, a flat colour, the still end of a gradient) keeps at least 25% of the sheet:
that is where the type hangs. Why both numbers: at 34% a fine picture was called "safe" with "dead paper beside
it"; with every cell filled the references themselves were called cramped.

## The meeting

Picture and headline meet once, and one is clearly in front.

```
What does the picture offer?
├── a cut-out with a clean outline (a tower, a stem, a mountain, a figure)
│       → IN FRONT: the subject stands over the headline and hides 10 to 25% of one word; every letter still
│         reads. It crosses the word from a side or through it, hiding parts of two or three letters; it never
│         shaves a whole line's feet or tops level (a judge: "it looks like an error, not an overlap"). Put the
│         headline under the picture in the page's order, never a mask painted by hand.
├── a colour plate whose pale parts touch its own paper (a white stem, a pale bloom: a cut-out would lose them)
│       → PRINTED OVER: lift the plate and let its DARK or line parts multiply over 10 to 25% of one word set in a
│         pale tint (lightness 0.82 or more). Never a mid-tone word under a mid-tone part of the plate: a red
│         date under a salmon cap printed as mud, and the judge called it a collision. If the plate has no dark
│         part where the word is, do not overlap them: use BREAK OUT
├── a full-bleed photograph with a dark or quiet area at least 30% of the sheet
│       → OVERPRINT: the headline prints on the picture in paper colour (`.knock`) or as ink over a light area,
│         and one stroke of it crosses the subject's edge
├── a picture in a panel or window
│       → BREAK OUT: the subject crosses the panel's edge by 8 to 20% of the panel's width on one or two sides,
│         into the margin where the title sits
├── a picture that cannot leave its window (a strip of a painting, tiles)
│       → MARK, drawn from the headline: a hairline in the hot colour from the headline's last word to the
│         thing that word names, ending in a ring round it
├── a point of the photograph the idea is about (a summit, a hatch, a tether, a horizon)
│       → MARK: one drawn mark sits exactly on it (a crosshair, a line traced over the thing in the hot colour)
├── a drawn shape that is the peak (a sun, a disc)
│       → BEHIND: the subject stands in front of the shape and crosses its rim; the headline clears both. The
│         shape prints opaque under a paper-coloured copy of the subject's outline, never multiplied through it
│         (ink over a red disc printed as mud)
└── a glyph or numeral that is itself the peak
        → WOVEN: the subject passes in front of some strokes and behind others (two copies of the glyph, one
          under the picture and one over it clipped to where it should win)
```

IN FRONT needs the subject to hide what is under it. A lifted plate is multiplied into the paper, so type shows
through it: put a paper-coloured copy of the subject's filled outline between the type and the plate. Where both
are one finish (foil over foil), cut the headline's own layer with a `clip-path` of the subject's outline instead.

Say the meeting in one line before you render ("the cable runs in front of the C and the A"): which branch, which
letters or which edge, how far. If you cannot say it, the poster does not have one yet.

Never a tangent: the two overlap by at least 8% of the headline's height or clear each other by 3% of the width.
A hairline of the picture (a mast, a wire, a stem under 1% of the width) crossing a letter is a tangent too: it
"looks accidental". The meeting is made with the subject's mass; move the type until every hairline clears it.
Why: this is the largest measured difference between the approved posters and a tidy layout. A headline alone in
its own band above a picture in its own box is the layout every judge called a template.

## Edges

Every edge of the sheet, and of any panel, clears the art by 3% of the width or cuts through its mass. Never a tip
(a leaf point, a wing, a finger, the top of a sphere) nicked by an edge: the render names each one and how far to
move. A subject that is larger than its box is cut on two or three sides on purpose. No image box: a photograph
ends at the sheet's edge, a skyline, a window with an idea, or fades into the sheet's own field. A band's two long
edges end the same way, both cut or both faded: one hard edge and one soft one "reads as a soft paste". Why: "a tight
image box, not a decided bleed" was named on every piece that had one.

## Where the type goes

Place the picture first and render it alone. Read `bare paper at the frame's corners` (for a full-bleed picture,
find the quiet areas on `print.mjs grid`). Hang each block from a margin: `class="hang tl|tr|bl|br|tc|bc"`, with
`--inset` at the margin. Margins are 4 to 6.5% of the width (44 to 70 px), one value on all four sides.

- The headline takes the largest clear area, or the place the meeting needs.
- Each block of small type takes a corner or a side that is empty, and aligns to the headline's edge or to the
  opposite margin: two alignment lines on the sheet, never three. Write the two x values down and check every
  block's edge against them. Why: a column of facts set where the sky happened to be empty, tied to neither line,
  was the first weakness a judge named on the piece ranked first.
- Nothing is centred under the picture unless the look letters it that way.
- Never keep a template's positions because they were there. Why: two unrelated subjects came out with the title
  top left and the number top right because both makers kept the template's corners, and that alone failed a round.

## Type sizes

The headline's form comes from the fact, then the size from the form.

| Headline form | Use when the fact is | Capitals (cap height) | Lines |
| --- | --- | --- | --- |
| NUMERAL | a number (a height, a year, a count, a magnification) | 30 to 48% of the width | 1 |
| ONE WORD | a name that is its own picture | 14 to 18% | 1, wall to wall inside the margins |
| TWO WORDS | a name | 11 to 15%, the block 84 to 92% wide | 2, line pitch 1.0 to 1.13 x the cap height |
| STATEMENT | a sentence that adds what the picture cannot show (a number, a consequence, a name), nine words at most | 5.5 to 7.5% | 3 or 4, line pitch 1.18 to 1.28 x |
| NAME, lettered | a plant, a painting, a person, set in a serif | 5 to 8% on the cover; 12 to 14%, a word or two a line, when it stands alone on a flat field of the tall sheet | 1 to 3 |
| GLYPH | one to five Japanese characters that are real content | each 14 to 40% of the width | a column or a row |

- Second line (a name beside a glyph, a subtitle): 3 to 6%. Use it or do not; never two second lines.
- Facts and credits: cap height 1.3 to 2.2% (14 to 24 px on the cover). The floor is 1.2%: smaller and a phone
  shows a grey bar.
- A headline in capitals is 6 to 10 times the facts; a lettered serif title is 4.5 to 6 times (its lowercase
  already reads large beside small capitals). Three or four sizes on a sheet, never more than five; two families
  plus Japanese.
- Line pitch is given for capitals. Lowercase lines sit at 1.05 to 1.1 times the font size.
- Tracking: grotesk headlines 0 to -0.02em, a display serif -0.02 to -0.035em, small capitals 0.2 to 0.3em, mono 0
  to 0.04em.

Big type takes one of two inks and no third: solid (`ink`, or `knock ink` for light type) or the kit's letterpress
(`ink-press`) only on capitals over 10% of the width, where its mottle reads as ink. On a serif title, on lowercase
and on anything under 10% the mottle reads as "a texture fill" or "a filter preset": two posters lost places to it.

Why the forms: a headline chosen by habit gave ten sheets one voice. Chosen from the fact, a height becomes a
numeral and a sentence stays a sentence, and no two subjects share a skeleton.

Never set the archive's caption as the headline. A caption says what is in the picture, and the picture is
already there: "a museum wall caption blown up to headline size, with no design idea", a judge said, and two looks
lost pieces to it. The caption's place is the credit line. Take the headline from what the caption leaves out: the
one word the subject is known by, its number, what happened next.

## Cover furniture

What a cover carries in place of a stamp's value, issuer and cancellation. Each has a job and each is true.

| Part | Its job | Form |
| --- | --- | --- |
| A number | says which, or how many | the subject's own number with its unit, or a plate, frame or catalogue number from the record. Never "01" for a series that does not exist |
| A facts block | the record in three to five lines | one line a fact, in the look's small type, hung from a margin |
| A drawn fact | makes one fact visible | a timeline to scale, a scale bar with true units, a cross-section, a path traced on the picture, a diagram. It runs the way its quantity runs (a height stands, a distance lies, time reads left to right), names its unit and both of its ends, and is 2% of the width or more in its smallest type. A shape that needs a caption to be understood is not a drawn fact: delete it |
| A credit line | who made the picture, when, where it is kept | one line at the foot, the smallest size |
| Marks | point at something | at most three ornaments (`<print-orn>`), each alone in its own space and each pointing at or measuring a real thing |
| A barcode | closes a label-like sheet | `<print-barcode>` holding a real identifier (the frame number, the accession number) |

Never on a poster: a denomination, a currency mark, `POSTAGE`, an invented issuer, a cancellation, perforations.
Why: postal parts on a sheet with no teeth read as leftovers from a template.

## The house

The faces, the headline's form, the form of the facts block, the marks, the frame and the stock are one house, and
the house comes from this subject's record and period, as the look's own steps decide. In a job of several posters
no two share more than two of these six: headline form, facts-block form (a column, a caption sentence, a table, a
timeline, a label), small-type face, frame (full bleed, keyline, panel, window), mark set, stock. Why: side by side,
judges did not name layouts; they named the repeated parts, and failed pieces they had ranked first.

**The stock** is the paper this piece would have been printed on. Take it from what the picture is, never from the
template: five posters of five subjects on one bone sheet with one grain were read as "the same pipeline".

| Stock | For | `<print-paper>` | `<print-grain>` |
| --- | --- | --- | --- |
| RAG | a plate, an etching, a lithograph | `color="oklch(0.93 0.025 83)"` and its defaults | `amount="0.06" size="1.1"` |
| NEWSPRINT | a press or documentary photograph, a wire photo, anything first seen in a paper | `color="oklch(0.875 0.014 88)" cloud="1.6" mottle="1.8" fibre="1.7" specks="2.2" hairs="2.4"` | `amount="0.16" size="1.7" clump="0.6"` |
| COATED | a studio or exhibition print, a record sleeve, a modern photograph | `color="oklch(0.955 0.006 95)" cloud="0.35" mottle="0.3" fibre="0.4" specks="0.15" hairs="0"` | `amount="0.03" size="0.8"` |
| WASHI | an ink painting, a woodblock print | `color="oklch(0.915 0.03 78)" cloud="1.9" mottle="0.7" fibre="2" specks="0.5" hairs="3"` | `amount="0.05" size="2.4" clump="0.8"` |
| BLACK | a night sky, foil, a picture that is mostly dark | `color="oklch(0.17 0.006 80)" cloud="1.2" mottle="1.2" specks="0.6" hairs="0.4"` | `amount="0.09" size="1.3"` |

A look's own sheet rule wins for the COLOUR where it names one (a paper colour, a flat ground, a gradient); the
texture settings still come from this table. Give the paper and the grain a `seed` of their own, so two sheets of
one stock never carry the same clouds.

## Words

15 to 35 words on a cover, 45 at most on a tall sheet. Every word is checkable against the picture or its source
record; no motto, no line that would fit another subject, no word about design. Why: true words are the first thing
judges praised ("the list names the five flowers shown") and filler is the references' weakest side.

## Panels

A set on one sheet is panels, not stamps: two tall windows, a strip of three, four quarters, a grid of tiles.

- One picture runs through all the panels (one crop, cut by the gaps), or each panel shows a different true view
  named in its caption (shut and open, front and back). Never the same view twice.
- Gaps between panels are 1.5 to 3% of the width, the same everywhere, in the sheet's colour.
- One panel leads: it is 1.4 times the others or it alone breaks its edge.

## What the render must show

`node <kit>/print.mjs render <dir>` writes `out/piece.png` at 2x and `out/piece-phone.png`, and prints lines.

1. No `PROBLEM` lines: clipped tips, near-misses, type on the picture where the meeting did not intend it, a light
   strip of the scan's margin along a picture's edge, small type under the floor, pictures shown above their
   resolution (a picture needs 2 source px for every CSS px it covers).
2. `check: type`: three to five sizes, the largest 6 to 10 times the smallest, at most two families plus Japanese,
   15 to 35 words.
3. `covers N% of its frame` inside the Presence table for a picture on bare paper.
4. Open `out/piece.png` at full size and walk every edge of the sheet and of every panel
   (`print.mjs look out/piece.png --box x,y,w,h` enlarges a region): no sliver of a neighbouring subject, no scan
   residue, no type touching art except at the meeting.
5. Open `out/piece-phone.png`. In three seconds it must show its peak, say its headline, and read as one printed
   sheet. If the facts are a grey bar, raise them to 1.5%.
6. Check four lines you wrote down: the peak, the meeting, the two alignment lines' x values, the stock.
7. In a job of several posters, list each one's six house parts and change any pair that shares three.
