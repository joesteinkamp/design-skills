# Five looks a fusion borrows

The looks with a reference of their own (every row of SKILL.md's Look table) are read from those pages; fusion.md,
"What each look gives", says which part a fusion takes from each. The five below are asked for in fusions and have
no page yet. Each card is
what a fusion needs from the look and nothing more: what makes it readable in half a second, where its pictures
are, how it sits on a sheet, its faces, and what failed. Read the card for each side of your fusion, then go back to
[fusion.md](fusion.md). A look that has since gained a reference of its own in this folder outranks its card here:
read that page instead.

**Contents:** Old masters · Colour woodblock prints · 19th-century display type · Sports photographs · The instrument
layer · Recording a picture the kit cannot fetch

## Old masters

Oil paintings from about 1400 to 1700: a Dutch interior, a portrait on a dark ground, a gold-ground panel.

| | |
| --- | --- |
| Reads as | a figure in period dress with paint you can see: craquelure, soft edges, light from one window |
| Pictures | `print.mjs source search rijks|met|aic|cma|commons "<words>"`. Commons' "Google Art Project" files are the largest scans. The Mauritshuis and the National Gallery of Art publish theirs as public domain too: record those by hand (below). 2 source px for every CSS px the figure covers |
| On a sheet | the FIGURE cut from its room onto the sheet's flat field (`matte.py`), large, with the painting's own darkest tone as the sheet's dark. Where the figure falls into shadow, let it fade into the sheet. A whole painting in a box read as "a museum-print template"; a full-bleed band as "a web header" |
| Faces | lettered serifs of the painting's own country and century. For a Dutch 17th-century painting that is the Fell types, which Oxford's press bought in Holland about 1670: the kit's `im-fell` (Fell English) carries a roman attributed to Christoffel van Dijck of Amsterdam, and `fell-double-pica` and `fell-french-canon` (`fusion/fonts.mjs`) are the display sizes cut for the same press. Check an attribution before printing it as a fact |
| Colours | the painting's own three or four: sample them (`print.mjs palette`). A Vermeer gives lead-tin yellow, ultramarine and a warm white |
| Gives a system | a lettered name, the museum's record as small capitals (maker, title, date, inventory number), a keyline |

Failed: a real photograph set inside the painted room (fusion.md, "One print"); the painting kept whole and dark with
type over its busy parts ("murky", "the planet is duller than the headline"); the yellow of old varnish left over
everything, so no colour on the sheet was clean.

## Colour woodblock prints

Japanese prints of about 1760 to 1860: Hokusai, Hiroshige, Utamaro, Sharaku.

| | |
| --- | --- |
| Reads as | flat areas of a few colours inside black key-block lines, a graded sky (bokashi), cartouches and seals |
| Pictures | `source search met|aic|rijks|loc|commons`. Impressions of one print differ: open three or more at 100% and take the one with the sharpest key-block, the cleanest paper and the least faded blue and red. Commons' largest scan is often a TIFF, which `source get` passes over for a smaller JPEG: fetch the original by hand when the sheet needs its pixels (Wikimedia answers a burst with 429; wait, and send a named User-Agent) |
| On a sheet | in its OWN colours, never as one ink (the Japanese Swiss sun test is for monochrome pictures and rejects every colour print). Its paper becomes the sheet's, on WASHI stock, with the sky taken to bare paper so the print has no edge (fusion.md, "One print": `plate` cannot tell a pale sky from foam). Crop until one form fills the sheet. Never the whole print in a margin |
| Faces | the other look's. Japanese only when it is the print's own title or series, checked (`style/neo-swiss/ja.mjs`), set vertically in a gothic or mincho, never a brush novelty face |
| Colours | the print's Prussian blue, its paper, and one red at full strength |
| Gives a system | the vertical title, the publisher's and censor's seals as marks (leave them where they are printed), the series name |

Failed: lines drawn to continue the print's own ("thicker and wavier than the print's fine rain, so they read as
scratches"): continue a print's forms with flat shapes, never imitation line. The most reproduced print laid whole on
a grid ("the stock museum poster"). The Great Wave with a vermilion disc in its hollow on a paper sheet: "a gift-shop
tote bag", and the twin of an earlier red-sun sheet (fusion.md, "A set"). With a Swiss sheet, pick a print whose own
form is a Swiss primitive (falls as columns, blown sheets as blocks) rather than adding a sun.

## 19th-century display type

Wood and metal display letters of about 1810 to 1890, as type specimens and playbills show them.

| | |
| --- | --- |
| Reads as | a justified stack of unlike faces, each line its own size: a fat face, an Egyptian, a condensed gothic, one ornamented line; shades and inlines; thick-and-thin rules |
| Pictures (for a source card) | specimen books in the Internet Archive (`source search ia "type specimen"`): Page's wood type (1859, 1874), Figgins, Caslon, Bruce |
| Faces | `node <kit>/fusion/fonts.mjs list`. Take three or four that differ in width and weight. A Tuscan or a French Clarendon alone "reads as a saloon sign": use it for one line among plain ones, or not at all |
| On a sheet | every line set to ONE measure (`data-len` on `<shaded-type>`, or `text-align: justify` by tracking), the largest line 3 to 5 times the smallest display line. A shade falls down and right, 6 to 9% of the letter's height. Rays 6 px apart or more, or a solid shade: finer rays turned to "busy pink stripes" at phone size |
| Colours | black and one or two inks taken from the picture; a chromatic letter (face in one ink, shade in another) uses both |
| Gives a system | the stack, the rules, a printer's imprint line with the real source of the picture |

Failed: "word, centred flower, word" ("the most predictable layout there is"); letters over a multiplied plate
showing the leaf through the black (give the face a thin opaque first pass: `thin-ink`); one face for the whole sheet.

## Sports photographs

| | |
| --- | --- |
| Reads as | one body at the height of a movement; or a court, track or pool seen from above as a field of one colour with its painted lines |
| Pictures | photographs under the Unsplash or Pexels licence, or public-domain press photographs (Library of Congress). The kit has no provider for the first two: record them by hand (below), with the camera's record when the file has one |
| On a sheet | full bleed. The athlete 45% of the sheet's height or more, or the court as the whole field with the athlete small and sharp on it. Graded in a hue the photograph holds (`tone.py grade --keep 0.2` to 0.4), with one second colour the grade lacks |
| Faces | a condensed grotesk for the numeral (`barlow-condensed`, `big-shoulders`), a mono for labels |
| Gives a system | the court's own geometry: lane lines, a centre circle, a baseline. These are true dimensions (a lane is 1.22 m wide; a tennis court 23.77 m long), so an instrument layer can start from them |

Failed: one warm grade over everything ("looks like a preset filter"); a small blurred silhouette as the hero; a
sheet weaker than the plain photograph because the grade killed its light; a grade that turned the one hot colour
(a yellow crossbar) olive and greyed a backlit athlete.

Worked: a frame that does not fit the sheet's shape, levelled to a line that is level in the world (a crossbar
rests on two pegs at one height) and the plain sky continued into the corners the turn leaves, so a sideways 3:2
photograph becomes a full-height hero; the grade laid on the sky only, like a polarising filter, with a third of it
mixed into the athlete, so the hot colour and the skin survive.

## The instrument layer

Reticles, brackets, tick scales and small capitals: what people call HUD graphics or micrographics.

| | |
| --- | --- |
| Reads as | hairline brackets round one thing, a scale with numbered ticks, mono capitals, one very large numeral |
| On a sheet | each mark starts from a line or a point the picture has, and measures it in a unit it names. Hairlines 2 to 3 px; labels with capitals 20 px or more (at 14 px "most labels vanish at phone size") |
| Faces | `plex-mono` or the kit's JetBrains Mono for labels, `michroma` for one line of panel lettering, a condensed grotesk numeral |
| Colours | the sheet's light ink; one hot colour for the one reading that matters |

Failed: the stock set (barcode, hazard stripes, wireframe globe, weather icons, "SYSTEMS INTEGRATION PROTOCOL"):
"a techwear overlay kit". A bracket round something that is not what its label says ("HELD SHARP" on a soft head).

This card is the layer of marks alone, laid on another look's picture. When the machine itself is the picture, the
look is hard tech and its own page is read instead.

## Recording a picture the kit cannot fetch

`source get` writes a record for its own providers. For any other picture, write the same record into
`pic/sources.json` by hand: `file`, `title`, `maker`, `date`, `collection` or site, `url` (the page, not the file),
`licence` in the site's own words, and `fetched` (the day). Unsplash's and Pexels's APIs refuse plain requests: open
the photograph's page in a browser, read the photographer and the licence there, and download from the page's own
button. Never a picture whose page does not state a licence.
