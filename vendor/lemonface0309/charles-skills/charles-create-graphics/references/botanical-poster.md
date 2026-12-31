# Botanical plates as a poster

What a poster needs beyond [botanical.md](botanical.md): how a plate is composed at sheet size, how it stands
in front of its own title, the type sizes, and which parts of the plate's period house move from a stamp to a
sheet. botanical.md still decides the subject, the plate, its preparation, the colours, the period face and the
words; [poster.md](poster.md) holds the numbers it shares with the other looks that walk that page. The numbers here
were measured on three posters: a foxglove breaking out of a panel, a bunch of fruit hung from the sheet's top edge, and
an engraved iris as foil lines on a dark sheet.

**Contents:** When this route applies · The plate for a sheet · Compose on the sheet · The plate in front of the
title · Type on a sheet · The house on a sheet · Checks · Never

## When this route applies

```
What was asked for?
├── a stamp, a pair, a strip, a block, a sheet of stamps   → not this file: botanical.md with stamp-steps.md
├── a poster, a cover, a print, or no object at all         → this file
├── a poster with foil, gold, glass or an emboss            → this file for the poster, then finishes.md (written on a stamp; its recipes work through a poster's shapes)
└── a botanical plate combined with another look            → a fusion (SKILL.md step 2, fusion.md); this file only for the part botanical gives
```

Walk botanical.md's steps 1 to 3 and 5 as written (the idea, the plate, its preparation, the colours). In place of
its step 4 use "Compose on the sheet"; in place of its type table and its value use "Type on a sheet" and "The
house on a sheet". Its words rules, its blind check, its `Never` list and its deliverables hold.

## The plate for a sheet

- **Twice the pixels.** A sheet shows the subject two to three times larger than a stamp does, and the renderer
  needs 2 source px for every CSS px the picture covers. Fetch with `source get ... --max 4200` or larger, and
  refuse a plate whose subject is under 1,400 px across. A generated plate: botanical-pictures.md, "Send it".
- **Lines for a dark sheet or for foil.** When the scan gives the subject under 2,000 px, cut the subject's box out
  of the scan and enlarge it 2x with Lanczos BEFORE `print.mjs plate --mono` (`python3 -I` with Pillow:
  `im.crop(box).resize((w * 2, h * 2), Image.LANCZOS)`). Why: lines taken from the enlarged scan are cut at the
  larger size and keep a hard edge; lines enlarged afterwards turn grey and soft, and grey lines in foil are fog.
  The iris was made this way from a bloom 1,070 px across.
- **Neighbours go whole; the subject loses nothing.** A sheet shows more of the plate, so more of the next figure.
  Erase the neighbour's whole shape and never a leaf of the subject, however awkward. Where a neighbour comes
  within 1% of the picture's width of the subject, no polygon can be drawn between them by eye: in a half-size
  copy thicken the lines by 2 px, flood from a point inside the neighbour, and erase that connected region. The
  hatching joins each shape into one region and a 10 px gap stays open.
- **Look at lines white on black, at half size, before placing them.** On a dark sheet every surviving speck is a
  point of light. Remove ink that has almost no other ink within 40 px of it in the prepared file; a hatch line
  or a leaf's edge always has.

## Compose on the sheet

Place the plate before any type, render it alone, and take the first branch that fits what the plate draws.

```
What does the plate give you?
├── a bunch, a branch or a bouquet drawn hanging or tied, its stems at the top
│       → HUNG
├── one plant taller than 1.6 times its width, with paper round it (a spike, a stem with its leaves)
│       → BREAK OUT
├── a line engraving in one ink, and the request is a dark sheet, foil or lines alone
│       → LINES ON DARK
├── a plate painted on its own dark ground or sky (a still life, a night piece)
│       → FULL BLEED: the plate is the sheet; poster.md's OVERPRINT meeting, the title in paper colour
├── one bloom, fruit or creature drawn whole and wider than it is tall
│       → HUNG's numbers without the cut: the subject 80 to 88% of the sheet's width, its centre 42% down the sheet
└── none of these → another plate (botanical.md, step 2). Never shrink a dense plate to make it fit.
```

**HUNG.** The plate is lifted and multiplied into bone paper (`#F1E8D6`), with no box and no panel. Copy
`<skill>/style/botanical/template/poster-hung.html` to `<dir>/piece.html` and change it in the order its first
comment gives.

- The stems run off the sheet's top edge. Put the cut 15% of the sheet's width or more below the highest
  stem's tip and through every stem at once, with 5% or more of the shortest hidden (the render calls less a
  nick): `data-at="50% 0%"` and the cut's height as the second number of `data-focus`. Why: a thing drawn hanging
  needs an edge to hang from, and the sheet's own edge is the only one that is not a box.
- The mass is 90 to 94% of the sheet's width and ends 73 to 76% down the sheet. Each side edge clears the art
  by 3% of the width (poster.md, "Edges") and by no more than 5%. Why so wide: at 5% margins the same bunch
  covered 32% of the sheet and left 9% of its height in dead paper under its title; at 3% it covers 35% and the
  foot closes up.
- The foot keeps 24 to 27% of the sheet: the title at its top, a rule, then the table and the imprint hung from
  the foot's margin. Why the title at the foot: that is where a plate carries its title, and the picture's own
  gravity ends there.
- A bunch has air in it. If the render still says 34 or 35% "under 35%" with both side margins at 3%, that line
  is answered: never zoom until a tip is nicked to win 1% of cover.

**BREAK OUT.** A panel in a 1 px keyline (ink at 62%), multiplied into the paper. Its tint is the one colour on
the sheet that may come from outside the plate: pale (L 0.82 to 0.87, chroma under 0.04) and opposite the bloom's
hue, so the bloom burns against it (the foxglove's pink on `oklch(0.845 0.034 222)`).

- The panel is inset by the margin on the left and right, starts 17 to 18% down the sheet and ends 4% above the
  foot. The plant is 113% of the sheet's height: the sheet's top and foot both cut through its mass, and it
  crosses the panel's top edge into the band where the name sits. Why: the panel gives the plant an edge to break,
  and a plant taller than the sheet cannot be read as a picture in a box.
- The name goes in the top band on the side the plant leaves empty, ending 3% of the width clear of the nearest
  leaf: a last letter half under a leaf is a tangent.
- On the panel's empty side: one lead fact in italic at 3.9% of the sheet's width, and one or two line engravings
  of the plant's own parts, each 12 to 16% of the sheet's width, with a `fig.` caption. Never more than two.

**LINES ON DARK.** The engraving as lines (botanical-pictures.md, "Line engravings") on a sheet of `#100f0d`
(`<print-paper color="#100f0d" specks="0" hairs="0.2">`, grain 0.05). Copy
`<skill>/style/botanical/template/poster-lines.html` to `<dir>/piece.html`.

- The bloom is whole and 75 to 82% of the sheet's width; the stem and leaves run off the foot, cut through the
  leaves' blades 3% of the width or more below any leaf's tip (`data-at="51% 100%"`). Why whole: on black a
  nicked petal is the first thing seen. Why off the foot: the lower plant is thin line work, and shown whole it
  would halve the bloom.
- The headline hangs top left, two lines, behind the top of the bloom. The record goes top right in capitals; two
  italic captions sit in the dark pockets beside the stem, under the lowest petals.
- For foil, the picture and the headline take the finish and nothing else does: finishes.md,
  "Foil". With no finish, print the lines in `#E6DCC8` (`class="knock ink"`).

## The plate in front of the title

The plant hides part of ONE word of the title (poster.md, "The meeting"). Two things are particular to plates.

```
How is the plate printed?
├── lifted and multiplied on paper (HUNG, BREAK OUT)
│       → `python3 -I <skill>/style/botanical/knock.py <dir> plate` writes pic/knock.png, the plate's filled
│         outline in the paper's colour. Put it in the plate's own box AFTER the plate, with the plate's own
│         data-focus, data-zoom and data-at, and give the plate `style="z-index: 1"`: the outline then lies
│         between headline and plate, and the render's checks measure the plate (they read the first picture
│         in a box).
└── lines in foil or light ink on a dark sheet (LINES ON DARK)
        → wrap the headline in `<div class="behind">` and run `... knock.py <dir> lines --gap 3`: it writes
          knock.css, a clip-path that cuts the layer along the top of the picture, 3 px clear of it.
          Run it again after every change to the picture's placement.
```

Why the first: a multiplied plate lets the type under a leaf show through as a ghost; the paper-coloured outline
hides the letters, and the plate then prints over it as it does over bare paper. Why the second: foil is one die,
so a letter under a petal is not stamped at all, and the die-maker leaves a hair of clearance.

Choose which letters the plant crosses:

- A leaf tip, a petal's apex or a stem crosses 1 or 2 letters and hides 10 to 25% of the word.
- Never cut more than a quarter of the x-height off a letter with a bowl on the baseline (a, b, d, e, o). Stems
  and arches (i, l, n, m, h, r, u, w) can lose a third. Why: a `b` with its bowl opened reads as an `h`; one
  render of "the rainbow" read "the rainhow". Move the picture 8 to 10 px, or the headline's `top`, until the
  bowl closes.
- The nearest part of the plant that does NOT cross clears the title's capitals by 3% of the sheet's width.

## Type on a sheet

One family, from the plate's date (botanical.md, step 6). The class sets the face; `data-fonts` on `<html>` takes
the kit's key, which differs: `garamond` → `eb-garamond`, `fell` → `im-fell`, `caslon` → `libre-caslon`,
`bodoni` → `bodoni-moda`, `oldstd` → `old-standard`, `serif` → `newsreader`.

| Element | Font size, % of the sheet's width | Setting |
| --- | --- | --- |
| Title, a name or a list, roman | 9.5 to 11: capitals 6.5 to 7.5% | weight 400 to 500, tracking -0.02 to -0.03em, line height 1.0 to 1.05, `ink-press`, 1 or 2 lines |
| Title, a statement, italic | 12 to 12.5 | weight 500, tracking -0.03em, line height 1.1, 2 lines |
| A lead fact (BREAK OUT only) | 3.9, italic | line height 1.14, 2 lines, the one sentence to read second |
| Capitals: the record, a table's names, the imprint | 2.0 to 2.2: cap height 1.33 to 1.5% | tracking 0.16 to 0.2em, weight 500 (600 on a dark sheet), line height 1.56 to 1.62, `ink` |
| Italic captions and binomials | 2.3 to 2.4 | line height 1.22 to 1.45, sentence case, genus capitalised |

- The title's form follows botanical.md's title tree: a name or a list in roman, a claim in italic, the plate's
  own title as the plate spells it.
- A lettered title is 4.5 to 6 times the capitals. poster.md's "6 to 10 times" was measured on grotesk capitals:
  at 6 times, a serif name on a sheet pushes its facts under the 1.3% floor.
- Lowercase needs its ascenders: line pitch is 1.0 to 1.1 times the FONT size. poster.md's pitch of 1.18 to 1.28
  times the cap height is for capitals and would lock a serif's lines together.
- On a dark sheet all small type is `#E6DCC8` with `class="knock ink"`.

## The house on a sheet

What moves from the plate's period house to a sheet, and what stays with the stamp.

| From the plate | On the sheet |
| --- | --- |
| Its period face | The whole sheet: title, capitals, italics. Never a second family |
| Its corner inscriptions (a part or class, a plate number), read at 100% | Back in a corner in capitals, in the hot colour, in the plate's own words (`7e Cahier`, `Pl. 25`, `Classis Verna 120`). Never invented: a plate without them gets none |
| Its imprint (`pinx.`, `sculp.`, `exc.`, publisher, place, year) | A block of 3 or 4 lines of capitals hung from a margin, one credit a line |
| Its own name for the plant | An italic caption beside the plant, spelled as the plate spells it, with its `fig.` number if it has one |
| Several things named in its title | A table: the plate's name for each in capitals, its species in italic beside it, in the plate's order |
| The burning colour (botanical.md, step 5) | Deepened to L 0.45 to 0.50 for type: the corner inscriptions and one hairline rule. On a foil poster the foil is the only colour |

A generated plate has no house of its own (no inscriptions, no imprint, no name for the plant): its words are the
species' (botanical-pictures.md, "Its words").

The value, `POSTAGE`, the stacked list and the issue's faces (GRAVURE, DIECUT, FOIL) stay with the stamp.

In a job of several botanical posters, no two share a branch of "Compose on the sheet", and no two share both a
title form and a facts form (table, captions, imprint block, lead fact). Why: side by side, judges name repeated
parts, not layouts.

## Checks

Render, then answer every `PROBLEM`. Three lines need reading with a plate in mind:

| The render prints | On a botanical sheet |
| --- | --- |
| `check: type on <picture> (share of each block over art)` | The title's share is the meeting: confirm the knock is in place and every cut letter reads. For a line plant the share counts the air between its leaves, so a caption beside the stem can show 50 to 90% and be right: enlarge that corner (`print.mjs look out/piece.png --box x,y,w,h`) and confirm it stands on bare sheet, 20 px from any line |
| `PROBLEM ... covers N% of the sheet: under 35%` | A dense cut-out must pass. A hanging bunch at 3% side margins stops at 34 to 35%: answered (see HUNG). Lines in foil are not held to it: keep the bloom 75 to 82% of the width |
| `PROBLEM ... the art comes within N px of the frame's left edge` | Move the picture by the px it names. With a bunch that is near both sides, lower `data-zoom` by 0.005 instead |

Then open `out/piece.png` at full size and walk the sheet's edges and the plant's outline, and open
`out/piece-phone.png`: the lead bloom or fruit reads as that plant, the title reads whole, and the capitals are
letters, not a grey bar.

## Never

- **Never type under a multiplied plate without the knock.** The letters show through the leaf as a ghost.
- **Never a CSS `mask-image` to hide a foil headline behind the plate.** The renderer's mask pass ignores it and
  stamps the whole letter; a `clip-path` is honoured.
- **Never erase part of the subject to make room for type,** and never move a leaf. Type goes where the plate
  leaves paper, and the title meets the plate once.
- **Never cut a stem bundle less than 15% of the sheet's width below its highest tip.** A shallower cut reads as
  art that did not fit.
- **Never two sentences at title size.** A statement title takes no lead fact.
- **Never foil on a colour plate.** Foil needs lines (finishes.md); a tonal plate turns to fog.
