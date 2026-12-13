# Botanical plates: the picture

The image model makes this look's picture.

The person's own plate, scan or drawing of the plant still comes first (generated-pictures.md, "When").

The order (untested until a run uses it): without one, the model makes the plate from the request below, and a real
plate from an open collection is the fallback, kept whole at the end of this page. Read this at step 2 of
[botanical.md](botanical.md); `<kit>` is the skill's `kit/` folder.

**Contents:** Who makes what · The request · Send it · Keep one · Its words · Preparing · Line engravings · The
fallback: a real plate (Where to look · Search recipes · Choosing from a sheet · Credits)

## Who makes what

- **The model makes the plate as it was printed:** the plant drawn whole in its period's process and that process's
  own marks (a lithographic stone's grain, a stipple engraving's dots, an engraving's lines), its modelling light, its
  colour and its clean paper. Why: in this look the marks are the picture, not a treatment laid on it, and no tool
  here draws them; eight takes from words alone came back in the process asked for, crisp at 100% (10 Dec).
- **The kit makes everything done to it, as it does to a found plate:** the crop (`print.mjs plate --box`, then
  `data-focus`, `data-zoom` and `data-at`), its paper lifted to white (`--white`), its darks and colour set
  (`--density`, `--chroma`), lines taken from it (`--mono`, `--black`), whatever is not the subject painted out
  (`print.mjs erase`), the multiply into bone paper (`class="plate"`), the outline that lets it stand in front of a
  title (`<skill>/style/botanical/knock.py`), and foil (finishes.md). Never ask the model for any of them: no crop, no
  aged, tinted or stained paper, no richer or darker grade, no coloured ground, no border. Why: each is tuned on the
  sheet, and one baked into the plate can't be.

## The request (untested until a run uses it)

One paragraph, every `<slot>` filled from the tables below and from botanical.md step 1's idea. Name the subject by
its common and Latin names, and every part the idea needs with its count: how many flowers, buds and fruit, which are
open, which is cut. Name the process; never call the picture a plate, and never say "poster", "design" or "vintage".
Why: each names a page rather than a plant, and a page brings its caption, number, layout or stains; eight takes asked
without them came back with none.

> A <process> of <the subject, by its common and Latin names>: <what the page draws>. It is drawn as a botanist
> draws a specimen: straight on, <at the flowers' own height | from directly above, for a creature>, flat, with no
> perspective, no ground, no vase and no background, every part in the same sharp focus. It fills four fifths of the
> page's height, with paper between every tip and every edge. <The dense line, where the branch asks for it.> The
> light falls from the upper left: every <bloom and leaf> is modelled by <its marks>, its far side shaded down, the
> deepest shadows <between the petals and under the leaves> nearly black, and nothing casts a shadow on the paper. The
> colour is <its colour>, sunk into the paper, deep and a little muted, never bright or glossy: <the lead's colour,
> as a pigment> is the one strong colour, the greens are olive and deep blue-green, and the outlines and the darkest
> shading are brown-black. At full size <its marks> are crisp: no photographic grain, halftone dots, canvas or
> airbrush. It is true to the species: <each part that has a count, with its number>, every leaf in its real number,
> shape and place, nothing from another species<, and its <spots, warts or stripes> irregular, each one different,
> never a repeated pattern><, and the cut a flat face showing <what is inside>>. The paper is clean and even from edge
> to edge, as if just printed: no stains, foxing, yellowing, fold lines, tears, plate mark, border or frame, and
> nothing under or beside the <plant>: no caption, title, plate number, signature or label. No text, numbers, logos
> or watermarks anywhere.

**The process,** by what the plate must hold. The decade it names is the plate's date for its period face
(botanical.md, step 6).

| The plate holds | `<process>` | `<its marks>` | `<its colour>` | Face |
| --- | --- | --- | --- | --- |
| One dense, dark, saturated plant: a lily, a rose, a camellia, a rhododendron | a chromolithograph printed in Ghent in the 1870s | the fine grain of the stone in every tone, under thin dark outlines | printed from stones in many flat, overlapping layers | `oldstd`, `serif` |
| A garden bouquet of five to ten flowers, or fungi | a hand-coloured lithograph of the 1840s | soft crayon shading from the stone in brown-black | the watercolour of the time, laid by hand over the shading | `oldstd`, `serif` |
| A tied bouquet, or a branch of fruit | a stipple engraving printed in colour from one copper plate and finished by hand, Paris, about 1805 | fine dots of coloured ink, dense in the shadows and sparse in the lights, with a few engraved lines on the stems | printed with the dots and touched up by hand | `bodoni` |
| Lines alone: a spot engraving, an ENGRAVED or FOIL stamp, LINES ON DARK | a black line engraving on copper, about 1600, uncoloured | engraved lines alone, parallel hatching and cross-hatching that follow each form, densest on its far side and open in the lights, with clean paper between the lines | none: the colour sentence becomes "Black ink on white paper only: no colour, no wash, no tone that is not made of lines." | `garamond`, `fell` |
| Its own dark sky (FULL BLEED; no take yet) | a colour-printed aquatint finished by hand, London, about 1800 | the even grain of the aquatint in every tone | printed in colour from the copper and finished by hand | `bodoni` |

**What the page draws,** by the branch you mean to compose: botanical.md step 4 for a stamp, botanical-poster.md's
"Compose on the sheet" for a poster.

| Branch | `<what the page draws>` | The dense line |
| --- | --- | --- |
| HUNG | a <branch> drawn hanging: its cut stalk at the top of the page, and below it <its leaves, flowers and fruit, each with its count> | yes |
| BREAK OUT | one stem, upright from its cut end at the foot of the page, twice as tall as it is wide, its leaves all the way up and <its flowers> at the top | no |
| VIGNETTE, ACROSS | a tied bouquet of <each species, by name>, with their own leaves, the stems gathered and running to the foot of the page and the blooms in one dense mass above them | yes |
| CLOSE, SLIT | <one to three> large <blooms> on a leafy spray | yes |
| SPECIMEN, WHOLE, a spot engraving | one <bloom, fruit or creature> whole, alone in the middle of the page | no |
| DETAILS | <the subject> whole and, apart from it, <the same cut in half, its seed or its bud> | no |
| LINES ON DARK | one stem, the bloom whole at the top, and its stem and leaves running to the foot of the page | no |
| FULL BLEED | one <plant> against <its sky>; in place of both sentences about paper, "The sky is painted dark to every edge of the page." | no |

- **The dense line:** "Across its middle, <blooms> and leaves overlap with no paper showing through, over two fifths
  of the page's width." It is botanical.md step 2's second test, asked for.
- **The lead's colour, as the period's pigment, with "deep":** a deep vermilion (scarlet, orange-red), a deep crimson
  lake (crimson, wine), carmine (rose), gamboge (yellow), Prussian blue (blue). Why: asked for "the one colour that
  burns", three takes came back a bright poster red (`palette` chroma 0.19 to 0.21); named as a pigment, "deep and a
  little muted", a peony came back at 0.14, a rhododendron at 0.17 and a fly agaric at 0.20, against 0.15 to 0.18 on
  the real plates this look has printed. Preparing takes the rest.
- **Markings only where the species has them.** Why: asked of every species, they came back on a crown imperial's
  plain leaves as rows of spots.
- **Never harm:** a poisonous plant or fungus is named by its names and parts alone, never as poisonous, deadly or
  toxic (the fly agaric passed twice that way).

## Send it (untested until a run uses it)

- **In the shape of the box the plate fills** (a stamp's frame, or the share of the sheet its branch gives the plate),
  **at the model's largest size** (GPT Image 2.6: up to 3840 px a side, both sides multiples of 16, about $0.15 a
  megapixel). Why: the crop goes into the plate, and the render wants `data-zoom` x the box's width x 2 px of it
  (botanical.md, step 3). The test's takes were 1 megapixel: their marks held at 100%, but a sheet asks two to three
  times their width.
- **It fills more than asked.** "Four fifths of the page's height" came back at 0.88 to 0.97 of it on all eight takes,
  some tip 1.3 to 2.2% of the take from an edge. Nothing was cut, and the kit crops in; where the crop must keep a tip
  whole and the take cut it, make it again.

## Keep one (untested until a run uses it)

Open each take whole, then at 100% where you will crop, after generated-pictures.md's count. What this look adds:

- **Its process at 100%:** its dots, lines or grain show, as a found plate's must (botanical.md step 2, test 3).
  Smooth paint or an airbrushed blend → make it again.
- **True to its species,** in its own counts (a lily's six petals and six stamens, a wild rose's five petals, a
  rhododendron bell's five lobes, a beetle's six legs and two antennae), **and nothing from another species:** a
  chanterelle's ridges under a fly agaric's cap, a fly agaric's spots on a petal, a brain-textured cap on a gilled
  mushroom → make it again, naming the part.
- **No mark repeated or made up:** warts, spots or stripes all one shape stamped across the subject (both fly agaric
  takes came back with star-shaped warts, the second after the words said "never stars"), or markings the species
  hasn't got. Where the crop leaves them out, crop; else make it again, and after three, a subject without them or
  the fallback.
- **A cut shows its inside:** a halved fruit or mushroom whose cut face shows its outside again (the first halved fly
  agaric showed its gills from below on both halves) → make it again, naming what the cut face shows.
- **Nothing melted or smeared:** one part running into the next, one soft patch where the rest is sharp → crop it
  out, or make it again.
- **Dark and dense enough** to hold the frame (botanical.md step 2, tests 1 and 2). One thin stem on paper (a lily
  that was 18% of its take) can't fill a CLOSE or VIGNETTE frame → BREAK OUT, or make it again with the dense line.
- **Lines, for foil or LINES ON DARK:** white on black at half size (botanical-poster.md, "The plate for a sheet"),
  the hatching still reads as lines. A beetle asked without "open in the lights" closed into a pale mass → make it
  again with those words.
- **Clean:** lettering, a number or a border → crop it or `erase` it, as on a found plate. A stain, foxing or uneven
  paper → make it again: the lift reads them as art.

Against generated plates (29 Nov 2026): in every blind round, critics called the three stamps that
`print.mjs check --route botanical` sets beside a piece, whose plates are generated in the manner of old ones,
"generated", for "a fly agaric with chanterelle gills" and "smeared renders beside razor-sharp type", and said ours,
on real plates, showed "no generation tells"; no blind round has judged a plate made from this page.

## Its words (untested until a run uses it)

A generated plate has no maker, no record and nothing engraved on it, so the words botanical.md takes from a plate
come from the species instead:

- **The facts** (step 1): the species' own, each one you can check.
- **The imprint line** (step 6), and a poster's imprint block: the species' own record in its place, set the same
  way: its Latin name, the botanist who named it and the year (`LILIUM CHALCEDONICUM L. · 1753`).
- **The value** (step 6): a count you can make in the picture, or an hour it shows.
- **The period face** (step 6): from the decade the request named.
- **Corner inscriptions and the plate's own name for the plant** (botanical-poster.md, "The house on a sheet"): it
  has none. A table names each species in capitals with its Latin name in italic beside it.
- **Never `pinx.`, `sculp.`, `del.`, a maker, a place, a year or a plate number for the picture.** Why: they would
  credit a plate no one engraved, and pass a generated picture off as a found one (generated-pictures.md, "Record
  it").

## Preparing

```bash
node <kit>/print.mjs plate <scan.jpg> --out <dir>/pic/plate.png --box 0.05,0.035,0.92,0.895 --max 4000 --white 0.93 --density 1.2 --chroma 1.12 --despeckle 60
```

| Option | Use | Range that worked |
| --- | --- | --- |
| `--box x,y,w,h` | Crop to inside the plate mark, above the caption (fractions of the scan) | read the corners off `print.mjs grid <scan>` |
| `--white` | How near to paper still counts as paper and is lifted to pure white | 0.90 to 0.93; lower it to 0.86 if the paper is stained or yellow (Loudon) |
| `--density` | Deepens the midtones and darks (a gamma) | 1.1 for a rich chromolithograph, 1.3 for a pale hand-coloured plate |
| `--chroma` | Restores faded colour, leaving near-white alone | 1.08 to 1.16 |
| `--black` | Lifts a faded print's darkest ink to full dark | 0.1 to 0.45, engravings and woodcuts only |
| `--max` | Longest side of the result | 3000 for a stamp, 4000 for a poster or a foil mask |
| `--mode cut` | Also cuts the art out with an alpha matte | only when two plates must overlap or the art sits on a dark field |

After `plate`, open the result. Three things go wrong: a grey line along one edge (the box caught the plate mark:
move it in 1%), a tide-line or fold surviving as a pale ghost (crop it out or choose another plate), and washed-out
lights (too low a `--white`: raise it).

Then clean it. Whatever is not the subject comes off the plate before it goes on the piece:

```bash
node <kit>/print.mjs grid <dir>/pic/plate.png --box 0.0,0.85,0.5,0.15      # zoom the grid on a corner: labels stay whole-picture fractions
node <kit>/print.mjs erase <dir>/pic/plate.png --box "0.02,0.93,0.34,0.05;0.88,0.0,0.12,0.06"
```

Signatures ("pinxit", "sculp."), plate numbers, figure numbers beside the plants and scraps of a neighbouring figure
at the edge of your crop all go. A coarse grid misreads small things by 0.04: zoom with `--box` before you erase.

**A generated take** (untested until a run uses it) goes through the same `plate` and `erase`, with `--box` round the
art you will use, `--white 0.93 --density 1.2`, `--chroma 1` in place of 1.12, and no `--despeckle`: it has neither
faded nor gathered dust. At `--chroma 1` the takes' lead colours sat at 0.14 to 0.21 (`palette`), against 0.15 to 0.18
on the real plates this look has printed, and `--density 1.2` took their darkest ink to L 0.15 to 0.22. Where
`palette` still gives the lead colour over 0.19, `--chroma 0.85`, which brought two fly agarics to 0.17 and 0.18.

## Line engravings

For spot illustrations and for foil masks, the picture must be lines only:

```bash
node <kit>/print.mjs plate <scan.jpg> --out <dir>/pic/lines.png --box ... --mono --black 0.1 --white 0.5 --density 1.5 --max 4000 --despeckle 90
```

- That recipe is for a big, dense engraving and for foil masks. A hand-coloured etching works too: `--mono` drops
  the colour and the levels keep only the etched lines. Raise `--white` toward 0.6 to keep more of the hatching's
  tone, lower it toward 0.45 for outlines only.
- When the engraving will be stamped in foil, the foil recipe in [finishes.md](finishes.md) replaces this
  one.
- A SMALL creature cut from a plate of many (one Hoefnagel plate holds twenty) is delicate: the recipe above erases
  its thin lines. Zoom the grid round it (`grid <scan> --box x,y,w,h`), read its box to a hundredth, then
  `plate <scan> --box ... --mono --black 0.08 --white 0.72 --density 1.5 --trim --max 700`. Never use the whole
  plate small.
- A spot engraving is placed like any plate (`class="plate"`), 7 to 12% of the stamp's width.

## The fallback: a real plate

No image model, no credit, or a request refused on 3 tries (generated-pictures.md, "When"): find the plate as below,
the way this look worked before the model made its picture, and say why in the line that delivers the piece. Then
Preparing and Line engravings above, with the plate's own words (botanical.md, step 6). If no plate exists for the
subject, say so and offer the nearest relative that has one.

Every plate here is a real one from an open collection. `<kit>/print.mjs source ...` searches, downloads at full
size, refuses anything that is not public domain or CC0, and writes the credit to `sources.json` beside the file.

### Where to look

Start with the row that matches the subject. All were tested; "dead ends" are at the bottom so you skip them.

| Need | Best source | How |
| --- | --- | --- |
| A dense, dark, saturated single plant (rose, camellia, lily, rhododendron, azalea) | *Flore des serres et des jardins de l'Europe* (Van Houtte; this volume is no. 19, 1873): chromolithographs, the richest colour of any source | `source pages ia mobot31753002747423 --out <dir> --plates`, then `source get ia mobot31753002747423:<leaf> --out <dir>/pic` |
| A garden bouquet of five to ten flowers on plain paper | Jane Loudon, *The Ladies' Flower-Garden* (1840 to 1848): hand-coloured lithographs | `source pages ia ladiesflowerg00loud --out <dir> --plates` (annuals), `ladiesflowergard21844loud` (perennials), `ladiesflowergar00loud` (greenhouse) |
| A tied bouquet or fruit branch, stipple-engraved in colour | J. L. Prévost, *Collection des fleurs et des fruits* (1805); Monnoyer's etched bouquets (about 1690) | `source search cma "Prevost flowers"`, `source search cma "Monnoyer bouquet"` (Cleveland, CC0, 4,000 px and more) |
| Fungi | Anna Maria Hussey, *Illustrations of British Mycology* (1847): the plates are bound sideways, so give `plate` and `grid` `--rotate 90` | `source pages ia illustrationsofb00huss --out <dir> --plates` |
| Camellias | L. Berlèse, *Iconographie du genre Camellia* (1841 to 1843): one bloom a plate, CC0, 4,600 px | `source search cma "Berlese Camellia"` |
| Flowers on a dark ground (for a slit window, never for multiply) | Dutch still lifes: de Heem, Ruysch, van Huysum, Mignon | `source search rijks "still life with flowers type:painting"` |
| Dramatic single flowers on a painted sky | Thornton, *The Temple of Flora* (1799 to 1807) | `source search commons "category:The Temple of Flora"` |
| Insects, shells, fruit, single flowers as black line engravings (ENGRAVED and FOIL stamps) | Jacob Hoefnagel, *Archetypa* (1592): 5,300 px, every creature and flower alone on blank paper. The Rijksmuseum titles them in Dutch ("Dieren, planten en vruchten rond een slak"), so search those words and find a subject by eye | `source thumbs rijks "Dieren planten vruchten" --out <dir>/work`, then read the sheet |
| An etched insect, one to a few on a sheet | Wenceslaus Hollar, *Muscarum Scarabeorum* (1646), and his other plant and insect etchings, CC0, 4,400 px | `source search cma "Hollar Muscarum"`, `source search cma "Hollar insects"` |
| Fruit (apples, pears, plums, cherries) | Duhamel du Monceau, *Traité des arbres fruitiers* (1768), the whole fruit and its section on one plate, CC0 at Cleveland | `source search cma "Duhamel"`, then `source thumbs cma "Duhamel <fruit>" --out <dir>/work` |
| A single plant not in the books above (sunflower, a herb, a crop) | Wikimedia Commons holds single scans of whole floras (Millspaugh's *Medicinal Plants*, 1892; Köhler's *Medizinal-Pflanzen*, 1887): check the size, many are 3,000 px | `source thumbs commons "<Latin name>" --out <dir>/work`; the plate's own maker and year are in the record's `credit`, not its `maker` (that is the uploader) |
| Garden flowers by name (tulip, poppy, iris, rose, peony) | Loudon's *Ladies' Flower-Garden* (rows above) for bouquets; for one species large, *Flore des serres* and Redouté (below); Cleveland's flower prints | `source thumbs cma "<flower> print" --out <dir>/work`, then the books' `source pages ... --plates` |
| Coloured insects on plants | Maria Sibylla Merian, *Metamorphosis insectorum Surinamensium* (1705). The first files of the category are text pages: add `--offset 60` to reach the plates. Coloured, so not for foil | `source search commons "category:Metamorphosis Merian - KB copy" --offset 60` |
| Anything else | Cleveland (`cma`), the Art Institute of Chicago (`aic`), the Met (`met`) by plant name plus "print" or "botanical" | `source thumbs <provider> "<plant> print" --out <dir>/work` |

Other whole books on the Internet Archive that hold good plates: `mobot31753000795820` (Redouté, *Choix des plus
belles fleurs*), `mobot31753003066617` (Hooker, *Rhododendrons of Sikkim-Himalaya*), `atlasdeschampign00dufo`
(Dufour's mushroom atlas), `britishentomolog06curt` (Curtis, *British Entomology*). `source search ia "<title words>"`
finds more; `source pages ia <identifier> --plates` shows a book's colour plates on one sheet.

Dead ends, so you do not spend time on them: Wikimedia Commons' copies of these same books are usually under
1,800 px (too small); the Met has almost no Redouté, Ehret or Besler; title searches on the Internet Archive fail
for Prévost.

### Search recipes

```bash
node <kit>/print.mjs source thumbs cma "peony print" --out work/cma-peony --limit 24      # look at work/cma-peony/thumbs.jpg
node <kit>/print.mjs source pages ia mobot31753002747423 --out work/flore --plates        # every colour plate of a book
node <kit>/print.mjs source get cma 128484 --out <dir>/pic --max 4200                     # full size + sources.json
```

- Search the plant's common name AND its Latin genus: old plates are catalogued by either.
- For fungi and for insect engravings one source is named and one is enough; a second search elsewhere is for
  comparison, not a requirement.
- Always pull three candidates, never one. Why: the thumbnail hides softness, stains and fold lines; one in three
  survives a look at 100%.
- Wikimedia allows about ten calls a minute; the tool waits for you. Do not run two Commons searches at once.

### Choosing from a sheet

Open the thumbnail sheet with the Read tool and rank by the four tests in botanical.md step 2 (dark enough, dense
where you will crop, sharp, clean record). Then for each survivor:

1. Open a 100% crop of its densest part (`print.mjs grid` first, to find it). Count: can you see the individual
   stipple dots or etched lines? If the detail is smeared or screened into a rosette of dots, drop it.
2. Look for a fold line, a library stamp, show-through text or an ink blot INSIDE the area you will crop. Outside
   it does not matter.
3. Check that the hot colour has not oxidised to grey (white lead and some reds blacken): grey scabs on a petal
   cannot be graded out.

### Credits

`pic/sources.json` in the piece's folder already holds the maker, date, institution, object URL and licence of every
file fetched with `source get`. The imprint line on the piece comes from it, checked against the plate itself: read
the caption engraved under the picture (the species, the artist's `pinx.` or `del.`, the lithographer) at 100% before
you crop it away. Where the record and the plate disagree, the plate wins: a serial's record often carries the year
the series began, not the year of that volume (the book's own title in the record usually gives the volume's year). When you deliver, list each picture as:
maker, title, date, institution, licence, URL. Never credit a plate to an artist the record does not name.
