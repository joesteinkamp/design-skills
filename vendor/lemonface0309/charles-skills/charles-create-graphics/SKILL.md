---
name: charles-create-graphics
description: "Makes posters and stamps with live type in one look: botanical, space age, Japanese Swiss, neo-Swiss, motion blur sports poster, hard tech, soft focus, magazine cover, American dynamism, duotone anime, torn paper poster and editorial brutalism among others, or two fused; foil on request. Use for a poster in one of these aesthetics, or a stamp. Not for a one-idea brand poster, a logo or a screen."
compatibility: "Node 18+, Google Chrome and the npm package playwright-core (npm install in kit/, or run from a project that has it). python3 with Pillow and NumPy for the looks' picture tools, and uv for the tools that need more than those two (each says so in its first lines). Pictures and fonts are fetched from the network on first use. A look that may use a generated picture needs an image model in the session, or a picture from the person."
---

# Goal

One piece, a poster or a stamp, in ONE look (or a poster of two looks fused, which has its own page), with the
format and any finish decided before a picture is chosen. The steps below only decide. Each decision names the
reference that makes the piece; read those and no others. Why: each look is one decision about picture, palette and
type that took its own study, and a maker who has read three looks averages them.

It makes posters and stamps only. For a logo, a screen or a one-idea brand poster, say in one line that it isn't one
and stop: never offer a version in one of these looks, because pressed into a look it becomes a costume of the look.

`<skill>` is this folder. `<kit>` is `<skill>/kit`, the one renderer every look and format uses
(`<kit>/README.md` lists every command and component). A look's own style files are in `<skill>/style/<look>/`.

# Steps

## 1. Format

```
What object did they ask for?
├── a stamp, postage, a pair, a strip, a block, a sheet, a collectible object  → STAMP
└── anything else                                                              → POSTER
```

The person's size, format or medium decides the sheet, never the look. A look's rules are shares of the sheet, so
every look works at any aspect and in any medium, as a poster or a stamp. A look's template starts on a canvas of its
own: set `w` and `h` on `<print-canvas>` to the sheet, and scale the template's sizes by the ratio of the widths.
Why: a look is its picture, palette and type, and those carry to whatever sheet the piece is for.

- **POSTER:** the look's own reference carries its poster steps. Ask for the size only if they will print it. With no
  size named, a poster that walks poster.md (below) takes the sheet its tree gives, and any other poster the default
  sheet: 1214 x 2048, and 3:4 (1080 x 1440) when they name Instagram or a feed.
  - A Japanese Swiss, botanical or space age poster walks [references/poster.md](references/poster.md), which holds
    its sheet, how large the subject is, where headline and picture meet, its type sizes and what its render must
    show. A botanical poster also has its own compose tree and type table at sheet size:
    [references/botanical-poster.md](references/botanical-poster.md).
  - A fusion walks poster.md too; its steps are in [references/fusion.md](references/fusion.md).
  - Every other look carries all its steps in its own reference and does not use poster.md.
- **STAMP:** [references/stamp-steps.md](references/stamp-steps.md) makes the object (teeth, sets, grounds), with its
  numbers in [references/stamp.md](references/stamp.md), in any look: step 4's table says what to read.

## 2. Look

Match in two passes:

1. **Their words.** A look they name, or describe in the first column's words, is the look, whatever the subject: a
   supergraphics poster of a rocket is supergraphics, never space age. Why: the name is the one thing they were sure of.
2. **The subject,** only when their words named none: the second column, top to bottom. The first row that fits wins.

<!-- looks:step2 -->

| They say | Or the subject is | Look | Read |
| --- | --- | --- | --- |
| "botanical", herbarium, an old plate | flowers, plants, fruit, fungi, insects, a garden | 16th- to 19th-century plates, cropped hard, printed as their period would have printed them, true words in the plate's own period face | [botanical.md](references/botanical.md) |
| "space age", NASA | space, the Moon, orbit, rockets, astronauts | One photograph of the space race, one frame in grain on a black sheet or bone paper, one second ink taken from the subject, the record's own numbers set as its press set them | [space-age.md](references/space-age.md) |
| "Japanese Swiss", a red sun, kanji, Kamekura, ink landscape | Japan, a Japanese place or word | Bone paper, black ink and one red sun behind a monochrome photograph or ink painting, true vertical Japanese, a few checked facts | [japanese-swiss.md](references/japanese-swiss.md) |
| "motion blur sports poster", "sports micrographics", "micrographics", a blurred athlete with a big number or a spec column, a sports data poster | sport, an athlete, a team, a race, match day | One athlete smeared by a slow shutter along its travel, graded into one quiet colour over lifted blacks with no lit face, filed like equipment in small white paperwork printed into the photograph on all four margins: a giant numeral in a top or bottom corner, one mono column, or a form on a black scrim | [sports-micrographics.md](references/sports-micrographics.md) |
| "hard tech", an X-ray of a machine, a hardware spec sheet, "defence tech" | a robot, an exoskeleton, a drone, a device shown as hardware | The machine itself seen through, white shells on a black sheet with the joints that matter lit in one safety orange, its name fitted to the margins, leaders to mono data | [hard-tech.md](references/hard-tech.md) |
| "American dynamism", "new world", "neo-industrial", "machine age", a job ticket | a shipyard, a factory, a power plant, a works that builds | No picture: a printed drawing-office grid on cream, safety orange or olive-black, one giant piece of type, squared mono rows set like a works' paperwork, one drawing in bars or one line | [american-dynamism.md](references/american-dynamism.md) |
| "magazine cover", a cover, a designed cover with framed windows, tabs and sparkles | one person as the star: them, a friend, a client | One person's polished studio portrait run through one heavy treatment (a dot screen, black and white, a duotone, a blur) and shown again in clean, hard-edged windows, eye strips or framed insets, one deep hue on frames, tabs and sparkles, a giant title crossing it all and a few slogans: a cover laid out by hand, never a newsstand's | [magazine-cover.md](references/magazine-cover.md) |
| "supergraphics", "70s stripes", retro stripes, a racing stripe, a cassette sleeve, op-art lines | none: by their words only | One stripe device (a bend, an echo, an arc) in a flat stepped warm spectrum, running off the sheet as paint runs off a wall, with the faces of 1968 to 1985 | [supergraphics.md](references/supergraphics.md) |
| "soft focus", a blurred photograph as the colour, blurred flowers, dreamy, calm and organic, a blurred nature photo with a small logo in the middle, a photo from a moving train with film grain, a dark grainy gradient with a white mark in the middle | none: by their words only | One photograph of nature thrown out of focus until it is the sheet's colour, in one of two ways: under a fine dot screen and hairline contours taken from it, a frosted glass object and a light grotesk headline (screened), or swept by a slow shutter or a lens in daylight, with film grain and one small white mark or caption dead centre (bare); the bare way also takes a dark ground, the last light after sunset blurred to a warm glow against near-black and one cool hue under heavier grain, with one white line drawing alone at its centre | [soft-focus.md](references/soft-focus.md) |
| "Swiss", "International Style", "brutalist", "grotesk", a gradient computed from two inks | a studio or event poster with no other cue, a label stamp | A monochrome photograph or a grainy gradient, a grotesk headline stating the one fact the picture proves, small type from the record, one hot colour | [neo-swiss.md](references/neo-swiss.md) |
| "halftone poem", "vintage print", a poem poster, "poetic vintage editorial poster", a big word behind the photo, a photo turned poster with the original in the corner | a short poem, a mood or a season, with a photograph of it in sun | A sunlit colour photograph hazing up into warm ivory paper through soft specks, one giant packed serif word in a bled dot screen of the photograph's own red or green standing behind its subject, two typed couplets, and top right the photograph it was made again from, labelled ORIGINAL | [halftone-poem.md](references/halftone-poem.md) |
| "ethereal", "night glow", "photo manipulation", a dark photo composite, a glowing figure in the dark | a feeling or a line someone would say at night, in the dark: love, loss, patience, keeping going | A night photograph built from several and graded to one dark hue, in which one subject gives off the only light (a figure burned white, a flower on fire, a clock in an eye), glowing past its outline onto what is nearest it, with a few white words in small Helvetica, a fast hand script or a ghost word | [night-glow.md](references/night-glow.md) |
| "tech spec", "blueprint aesthetic", "schematic", a tech poster with a codename and its serial | a piece of technology issued as a product with a code: a vehicle, an engine, a chip, an instrument, a program or protocol, made-up or real | The thing's name stacked giant in a drawn stencil or techno face and its code giant elsewhere in a heavy grotesk, flat panels of one saturated accent crossing each other and the type, dozens of tiny capitals hung on the edges of things among small dot clusters and triangles, and depth behind: a pale ghost on white, a photograph of its world faded into grey, or a glow on near-black | [tech-spec.md](references/tech-spec.md) |
| "bitmap poster", "bitmap editorial", "bitmap", "1-bit", a dithered or photocopied photo, "a daily poster", a poster-a-day series | a festival, a holiday or a day of the year | One photograph of the theme's most literal sign printed as a grainy photograph in one pale tint's own dark ink, a light screen over its darks, cut by the trim, on cold white paper ruled edge to edge with pale hairlines that run across the picture and through the type, a second picture or layer, one worn headline crossing the picture, a soft light, and small worn notes in the designer's own voice | [bitmap-editorial.md](references/bitmap-editorial.md) |
| "duotone anime", "one-hue anime", "anime poster", "manga poster", a one-colour anime or manga print, a fan poster of an anime or manga series | an anime or manga series, or one of its characters | One drawn face of an original character (a manga panel in ink or an anime still) pushed through a hard cut into one hue and a charcoal and cropped hard, its silhouette breaking into the series' name, set in condensed capitals as big as the sheet allows in a face with its own character (a stencil, squared corners, worn edges), on the hue, charcoal grit or grey stock, one grain through every ink | [one-hue-anime.md](references/one-hue-anime.md) |
| "torn paper poster", "torn portrait", torn paper, ripped, a torn or sliced portrait, a face in strips, a split face, a cut-up portrait | one person's face as the subject of a film, a book, a release or a show | One face, large and close, torn through the eyes and put back wrong (a strip of the same photograph laid back larger, torn bands, a split in two prints, a window or tiles), real torn paper at every tear (a grey core on one edge, a contact shadow under it), and the title in one deep ink laid into the damage | [torn-portrait.md](references/torn-portrait.md) |
| "editorial brutalism", "editorial blocks", a poster tiled into blocks, a photo-grid programme poster, a club or festival poster in black-and-white blocks | an event with a programme of several parts: a club night with a line-up, a film or music festival, a season or series of dates, an exhibition told in several photographs | The sheet tiled edge to edge into hard rectangles: two or more black-and-white photographs of people or things seen close butt blocks of flat black type in one grotesk at the two ends of the scale, on neutral white paper with at most one clean accent ink, and one big move plays across the grid: the name's giant letters changing ink at the photographs' edges, or the name or date run from a photograph over its edge | [editorial-blocks.md](references/editorial-blocks.md) |
| "line and spectrum", "Japanese geometric", geometric lines and colours, hairline fans, wire meshes, wireframe geometry on black, the rainbow in steps, a 1980s Japanese geometric poster | none: by their words only | One constructed object or scene in ruled hairlines of one weight and flat hard-edged inks on near-black or a drawn night sky, the spectrum laid down in printed steps round the printer's wheel through magenta to violet and blue, light graded off hard edges, halos and horizons, and the facts small in Japanese gothic with Latin capitals; no photograph | [line-and-spectrum.md](references/line-and-spectrum.md) |
| "visible grid", "construction grid", "show the grid", grid lines on the poster | architecture or design: a building, an exhibition of architecture or design, a lecture series at a school of architecture, design or engineering | The layout's own grid drawn on the sheet in the type's black or a paler grey: a few big square cells running off the trim, or a fine module grid the title is built from, with every word and photograph placed on its lines and cut by them; a light grotesk set solid, a greyed black-and-white photograph at most, one ink on white or pale grey paper | [construction-grid.md](references/construction-grid.md) |
| "second world", 第二世界, "photo doodle", a photo that turns into a drawing, half photo half drawing, a tiny drawn figure playing with a photograph, a travel photo cut out onto paper with a doodle, photo meets doodle | a trip: their own travel photograph, or a place they visited, seen from a viewpoint | A colour travel photograph that stops at a clean cut along its own lowest row of things above bare cream paper, where one tiny felt-tip person uses something in it for a second job, with one short handwritten aside | [second-world.md](references/second-world.md) |
| "grainy gradient", "grain gradient", "noise gradient", "gradient horizon", "horizon gradient", a glowing colour field in grain, soft bands bowed like a horizon, a sky at dawn or sunset in grain, a colour field fading into pale paper, a gradient poster with a serif or mincho title | none: by their words only | One soft field of screen-bright colour, a red or magenta core set once against a cool, pale or dark field, bowed like rings in a lens, set on a horizon as a wide low sun or held in one orb running off one side, under a faint monochrome grain, falling into a calm ground of pale paper or near-black, where plain near-black type sets small true facts against one didone, mincho or numeral cut unevenly by the trim | [grain-gradient.md](references/grain-gradient.md) |
| "experimental poster", "experimental poster design", "Photoshop poster", a poster of one photograph pushed through one treatment (burned to light, a one-ink print, a cut-out) with a short line of feeling, a poster with a line of feeling and a row of tiny credits | none: by their words only | One photograph, most often a person shown only in part, pushed through one hard treatment (burned to white, a one-ink print or screen, a map into one hue, a cut-out, a blur), on clean flat white, charcoal or one hue, with one short line of feeling said once in a small, tight grotesk at the trim and a row of tiny credits | [experimental-poster.md](references/experimental-poster.md) |
| "spectrum glow", "spectrum light", "light and colour", "rainbow glow", a glow that runs the whole rainbow through a white core, a spectrum halo round a dark disc, a column of rainbow light on a white base | none: by their words only | One big light on the centre line running the whole spectrum from a hot edge through a pale, near-white core into blue and violet, cut by one steep edge (a horizon, a rim, a column's white base) on a quiet near-black, paper, grey or sky ground, one smooth blend under a fine grain; the type never touched by it, one dense block of real facts in Japanese and Latin, or almost nothing | [spectrum-glow.md](references/spectrum-glow.md) |

<!-- /looks:step2 -->

Sixteen pairs sit close. Decide them by what the sheet shows, never by mood:

- **The machine or the works?** The machine itself is hard tech; the yard, plant or firm that builds it, with no
  picture, is American dynamism; a mission in one photograph of its period is space age.
- **Chrome, glass or grain: a look or a finish?** "Chrome" or "frosted glass" asked for on a subject is a finish
  (step 3) on the look the subject picks. A blurred photograph under glass is soft focus, and a gradient computed
  from two inks is neo-Swiss.
- **Stripes?** Flat stepped stripes running off the sheet are supergraphics; fields of a grainy gradient in the
  proportions of the subject's numbers are neo-Swiss.
- **A word behind a head?** A studio portrait reworked in hard-edged windows, strips or insets, a giant title behind
  or over the person, one deep hue on frames, tabs and sparkles and a few slogans, is magazine cover; a colour
  photograph filling only the lower half and dissolving into bare paper, its word printed in the photograph's own
  colour through a dot screen, with only a typed poem and ORIGINAL for small type, is halftone poem; a drawn face (a
  manga panel or an anime still) printed in one hue and a charcoal, its hair or head breaking into the series' name
  in condensed capitals as big as the sheet, with no masthead furniture and no photograph, is duotone anime.
- **A dark photograph in grain: space age or ethereal?** One photograph of the space race lit by its own world, with
  the record's numbers set as its press set them, is space age; a scene built from several photographs, in which
  one subject is the only light and falls on what is beside it, with small plain white type, is the ethereal look.
- **A machine with its name and specs: hard tech or tech spec?** Hard tech shows one machine seen through, white
  shells on black with the joints that matter lit in one orange and leaders to mono data; tech spec never shows the
  inside: its name and its code are the two biggest things, the name stacked in a drawn face, over flat accent
  panels, a ghost or a glow and dozens of tiny capitals, on white, grey or black, with the machine as an elevation, a
  faded photograph of its world or a render in a cut window.
- **One monochrome photograph and small type: neo-Swiss or bitmap poster?** A photograph printed as grainy tones
  of one pale tint's own dark ink, with a light dot screen or scanlines over it, under pale hairlines ruled across
  the whole sheet and through the small type, with a worn headline crossing the picture and small notes scattered
  through the fields, is a bitmap poster; a photograph kept in clean continuous tone or a grainy gradient, with one
  hot colour, a clean grotesk headline stating the one fact the picture proves and small type from the record on
  calm ground, is neo-Swiss.
- **A face cut into strips: magazine cover or torn paper poster?** Both lay strips of a face over itself. A
  magazine cover shows one person's polished studio portrait again in place, in windows, eye or lip strips and
  framed insets with clean, straight digital edges, one deep hue on thin frames, tabs and sparkles, a giant title
  crossing the person and a few slogans; a torn paper poster breaks one face through the eyes in real torn paper with
  its grey core and shadow, puts the pieces back visibly wrong and lays its one-ink title into the break, with no
  frames, tabs, labels or sparkles.
- **Black-and-white photographs and a grotesk: neo-Swiss or editorial brutalism?** "Brutalist" on its own is
  neo-Swiss's word. Neo-Swiss sets one photograph by its shape, with air round a grotesk headline stating the
  one fact it proves; editorial brutalism leaves no air: the sheet is tiled edge to edge into rectangles, two or more
  photographs, or one photograph through several blocks, butt blocks of type set at the two ends of the scale, and
  one move (the name's letters, or a giant date) crosses the blocks' edges.
- **Stepped spectrum: supergraphics or line and spectrum?** Supergraphics is one device of warm flat stripes at wall
  scale, running off the sheet, with no glow and no gradient, on cream or black card; line and spectrum runs the
  whole printer's wheel, through magenta, violet and blue to teal and green, as one part of a construction of ruled
  hairlines and flat solids on near-black or a drawn sky, with light glowing off hard edges and horizons, and its
  type stays small, in Japanese gothic with Latin capitals.
- **A grid the type stands on: American dynamism or visible grid?** Both print one. Orange graph-paper lines on
  every small cell of a cream sheet, behind everything, with giant condensed capitals, squared mono rows, a bar
  drawing and no photograph, is American dynamism; a few big cells (or a fine module grid with built letters) drawn
  in the type's black or a paler grey on white or pale grey paper, open at the trim, running through a light grotesk
  set solid and over a greyed black-and-white photograph, with no second colour, is the visible grid look.
- **A photograph on bare paper: halftone poem or second world?** A colour photograph filling only the lower half and
  dissolving upward into ivory paper, under a giant word printed through a dot screen, with a typed poem and
  ORIGINAL for small type, is halftone poem; a travel photograph filling the top half and stopping at a clean cut
  along its own lowest row of things, with a tiny pen-drawn person and one handwritten line on the bare cream paper
  below, is second world.
- **A grainy gradient: neo-Swiss, grainy gradient or soft focus?** One hot ink falling to paper or near-black, laid
  as fields the subject's numbers divide, under a black grotesk headline stating one fact, is neo-Swiss; a blend of
  two or three hues round one red or magenta core that is the whole picture, bowed like rings in a lens, set on a
  horizon as a sun or held in one orb running off one side, falling into a calm ground under a didone, a mincho or a
  light grotesk set small, is grainy gradient; a warm glow entering from one side against near-black and one cool
  hue, with no type at all and one white line drawing dead centre, is soft focus, the bare way's dark ground.
- **A slow-shutter photograph under small white type: soft focus or motion blur sports poster?** Nature thrown out of
  focus, or swept by a slow shutter in daylight, with one small white mark or caption dead centre, is soft focus, the
  bare way; one athlete in the move, smeared along its travel and graded into one quiet colour, filed as equipment by
  small white paperwork on all four margins round a giant numeral, a mono column or a form on a black scrim, is a
  motion blur sports poster. Tiny capitals hung on a product's giant name over flat accent panels, never on a
  photograph's margins, are tech spec.
- **One photograph pushed hard and a line of feeling: ethereal or experimental poster?** A night scene built from
  several photographs and graded to one dark hue, in which one subject is the only light and falls on what is beside
  it, with small plain white type, is the ethereal look; one photograph on a pale, charcoal or coloured ground (dark
  on only 14 of 49), a person shown only in part or one object close, pushed through one hard treatment (burned to
  white, a one-ink print, a map into one hue, a cut-out, a blur) on clean flat ground, with one short line of feeling
  tight at the trim and a row of tiny credits, is an experimental poster.
- **A glow on a quiet ground: grainy gradient or spectrum glow?** Two or three hues round one red or magenta core,
  the core the most saturated colour and never the lightest, in edgeless bands bowed like rings in a lens, with at
  most one level horizon for a hard edge, falling into calm paper or near-black under plain small type and one
  didone, mincho or numeral cut by the trim, is grainy gradient; one big light running the whole spectrum in order (a
  hot red line, orange, a pale yellow, a near-white core, pale blue, blue, violet), cut by one steep edge (a horizon,
  an eclipse's rim, a column's white base) and fading long the other way, with white type or one hue of the light and
  either a dense block of facts in Japanese and Latin or almost nothing, is spectrum glow.

If they gave a reference image, read it before the table: the picture's kind (plate, painting, photograph, a
machine seen through, none), the ground (paper, black, a blurred photograph, a printed grid), the headline's face
(serif or grotesk), how many colours besides black and paper, any Japanese type, and the one device that repeats (a
red sun, a giant numeral among small marks, stripes running off the sheet, a portrait shown again in framed windows,
a barcode, frosted glass). Name the look those add up to.

```
How many looks fit?
├── One   → that look
├── Two, or they name two styles ("an old master and the space age", "a Japanese print on a Swiss sheet")
│        ├── a POSTER → a fusion. Say both in one line ("a Japanese print on a Swiss sheet") and walk
│        │              references/fusion.md, which finds the one thing the two looks share and builds the
│        │              poster on it. A style with no row above may still have a card in
│        │              references/fusion-looks.md; with neither a row nor a card, the "None" branch applies
│        └── a STAMP  → ask which leads, once. The leader supplies picture and palette; take only type or
│                       ornaments from the other
└── None
    ├── a STAMP, or they handed over finished artwork to frame or finish
    │        → no look: stamp-steps.md alone, with their artwork as the picture
    └── a POSTER → say in one line that they named no look, offer the two rows nearest the subject, and ask
                   what the piece is for and what picture they imagine. Never pick silently, and never fake a
                   look this table does not list.
```

Why a fusion has its own page: each look is one decision about picture, palette and type, and half of two looks is
a pastiche. A fusion takes one whole thing from each and joins them at the one thing they already share (fusion.md,
"The hinge"). "One leads, the other lends its type" gave the leader's poster in the other's letters, which judges
called "the stock museum poster".

## 3. Finish

Only when they ask: foil, holographic, gold, chrome, liquid metal, glass, frosted, prism, embossed. One finish a
piece. The recipes are in [references/finishes.md](references/finishes.md); they are written on a stamp and work
through a poster's shapes too. Its "On which look" says which finish each look takes and through what, and which it
refuses: a soft focus poster's glass is the look's own, and it takes no finish.

## 4. Read, then make

Say in one line where the request went and why ("botanical look, as a se-tenant pair, no finish"). Then read the
pages in your row, all in `references/`, and no others:

<!-- looks:step4 -->

| Look | Poster | Stamp |
| --- | --- | --- |
| Botanical | botanical.md, botanical-poster.md, poster.md | botanical.md, stamp-steps.md, stamp.md |
| Space age | space-age.md, poster.md | space-age.md, stamp-steps.md, stamp.md |
| Japanese Swiss | japanese-swiss.md, which sends you to japanese-swiss-pictures.md at step 2, and poster.md | japanese-swiss.md and its pictures page, stamp-steps.md, stamp.md |
| Motion blur sports poster | sports-micrographics.md, which sends you to sports-micrographics-pictures.md at step 2, and words-sets-checks.md | sports-micrographics.md and its pictures page, stamp-steps.md, stamp.md |
| Neo-Swiss | neo-swiss.md, which sends you to neo-swiss-pictures.md at step 3 | neo-swiss.md and its pictures page, stamp-steps.md, stamp.md |
| Hard tech, American dynamism, supergraphics or soft focus | the look's page and words-sets-checks.md. The look's page sends you to its pictures page at the step that needs one (hard tech, soft focus) | the look's page (and its pictures page, where it has one), stamp-steps.md, stamp.md |
| Magazine cover | magazine-cover.md, which sends you to magazine-cover-pictures.md at step 3, and words-sets-checks.md | magazine-cover.md and its pictures page, stamp-steps.md, stamp.md |
| Two looks | fusion.md, poster.md, and each look's page (or its card in fusion-looks.md) | the leading look's row |
| No look | none: ask (step 2) | stamp-steps.md, stamp.md |
| Halftone poem | halftone-poem.md, which sends you to halftone-poem-pictures.md at step 2, and words-sets-checks.md | halftone-poem.md and its pictures page, stamp-steps.md, stamp.md |
| Ethereal | night-glow.md, which sends you to night-glow-pictures.md at steps 2, 3 and 5, and words-sets-checks.md | night-glow.md and its pictures page, stamp-steps.md, stamp.md |
| Tech spec | tech-spec.md, which sends you to tech-spec-pictures.md at step 3, and words-sets-checks.md | tech-spec.md and its pictures page, stamp-steps.md, stamp.md |
| Bitmap poster | bitmap-editorial.md, which sends you to bitmap-editorial-pictures.md at step 2, and words-sets-checks.md | bitmap-editorial.md and its pictures page, stamp-steps.md, stamp.md |
| Duotone anime | one-hue-anime.md, which sends you to one-hue-anime-pictures.md at step 3, and words-sets-checks.md | one-hue-anime.md and its pictures page, stamp-steps.md, stamp.md |
| Torn paper poster | torn-portrait.md, which sends you to torn-portrait-pictures.md at step 2, and words-sets-checks.md | torn-portrait.md and its pictures page, stamp-steps.md, stamp.md |
| Editorial brutalism | editorial-blocks.md, which sends you to editorial-blocks-pictures.md at step 4, and words-sets-checks.md | editorial-blocks.md and its pictures page, stamp-steps.md, stamp.md |
| Line and spectrum | line-and-spectrum.md and words-sets-checks.md | line-and-spectrum.md, stamp-steps.md, stamp.md |
| Visible grid | construction-grid.md, which sends you to construction-grid-pictures.md at step 3, and words-sets-checks.md | construction-grid.md and its pictures page, stamp-steps.md, stamp.md |
| Soft focus, the bare way | soft-focus.md's opening tree, then soft-focus-bare.md, which sends you to soft-focus-bare-pictures.md at step 2, and words-sets-checks.md | soft-focus-bare.md and its pictures page, stamp-steps.md, stamp.md |
| Second world | second-world.md, which sends you to second-world-pictures.md at steps 2 and 3, and words-sets-checks.md | second-world.md and its pictures page, stamp-steps.md, stamp.md |
| Grainy gradient | grain-gradient.md and words-sets-checks.md | grain-gradient.md, stamp-steps.md, stamp.md |
| Experimental poster | experimental-poster.md, which sends you to experimental-poster-pictures.md at step 2, and words-sets-checks.md | experimental-poster.md and its pictures page, stamp-steps.md, stamp.md |
| Spectrum glow | spectrum-glow.md and words-sets-checks.md | spectrum-glow.md, stamp-steps.md, stamp.md |

<!-- /looks:step4 -->

With a finish, add finishes.md to the row: its recipe overrules the look's paper, ink and colour rules for whatever
takes the finish. A piece whose picture an image model makes adds generated-pictures.md: on every look with a
picture, as its pictures page says. Every piece in a look adds tells.md, walked last: after the look's own render
checks, before the piece is delivered. Why: its four tells gave ours away in the blind rounds of all 10 looks
counted, and a look's page checks only its own rules.

Walk them in one of three orders:

- **One page, first step to last:** a neo-Swiss poster, and a stamp with no look (stamp-steps.md, with their artwork
  as the picture). A poster whose row ends in words-sets-checks.md is walked the same way, with that page read in
  three places: "Whose facts" before the look's first step, "Words", "Small type" and "A set" when the look's page
  sets type, and "Render and check" and "Deliver" last. The look's page reads its pictures page at the step that
  names it.
- **The look, then the format, then the look:** every other poster in one look, and every stamp in a look.
  1. The look's page: the subject, the picture and its preparation.
  2. The format's page: for a poster, poster.md's sheet, peak, presence and meeting, with the look's poster steps
     deciding how; for a stamp, stamp-steps.md's form, issue, shape and ground, then the composition (the look's
     tree says what to keep of the picture; stamp-steps.md places it and hangs the type).
  3. The look's page again: its colours, type and words, at the format's sizes.
  4. Render, then the format's checks: poster.md's, or stamp-steps.md's render, finish and checks.

  A botanical poster takes its colours with the plate in 1, and botanical-poster.md stands in for botanical.md's
  compose step and type table in 2 and 3.
- **Two looks fused:** fusion.md's steps in order, reading each look only for its own part: the look that gives
  the hero picture for finding and preparing it, the other for the sheet, type and marks. Then render, poster.md's
  checks and fusion.md's tests.

Carry into those pages what steps 1 to 3 settled: the subject, the format, the finish, every word the person gave, and
any reference image.

**The idea, then the swipe file** (untested until a run uses it). Walk the look's step that settles the idea (its
page's first step, or stamp-steps.md's three ideas for a stamp) in this order:

```
1. With no reference image open, from what the person asked and the look's page alone → 3 ideas, each in the shape
   that step asks for (one line where it names none)
2. Is there a swipe file: files the person gave, or a bank the person's instructions name?
   ├── No  → pick one of the 3. Its pictures are asked for in words alone
   └── Yes → open it: every file the person gave, and of a bank only its pieces in this look. For each idea, write
             what the swipe file gives it (an idea, a change, or a part to use: a light, a colour, a grain, a
             texture, a treatment, a crop, a composition) or nothing. Revise the 3, pick one, and write which piece
             gives what
```

Why the ideas come first: a designer sketches before opening the swipe file, so the idea answers what the person
asked, not the references. Why only a bank's pieces in this look: another look's pieces pull the piece toward an
average of the two, as a second look's page does.

**Who makes each part** (untested until a run uses it). The foundation is the picture, and the ground where the
look's pictures page gives it to the model. Walk every other part the chosen idea lays over or around it through
this tree, one part at a time. The look's page still decides which parts a piece may have, and its Never list holds.

```
Is it a word, a number or a letter, or drawn from a typeface (a monogram, a fleuron, a seal's characters)?
├── Yes → ours: live type in the look's faces
└── No: does it sit on the layout (a margin, a grid line, the type) or point at or measure something (a rule, a
    frame, a leader, a scale, a crosshair, a barcode, an arrow)?
    ├── Yes → ours: the kit's <print-orn>, or an SVG the style adds
    └── No: is it light or texture over the picture (grain, dust, scratches, haze, a glow, a flare)?
        ├── Yes → a treatment: whoever the look's pictures page names under "Who makes what"; where it names no
        │         one, ours
        └── No: is it a thing in the picture's scene, lit by its light (petals in the air, smoke, paint on a wall)?
            ├── Yes → the model, inside the foundation: name it in the request. On a real picture, leave it out
            └── No: it lies on the sheet (a sticker, tape, a brush stroke, an ink splash, a flourish)
                ├── the kit, the look's tools or an SVG draws it as the look's pieces have it → ours
                └── nothing in code does (a painted stroke, a strip of real tape) → the model makes it alone on
                    plain white (with no model, leave it out); `print.mjs plate --mode lift` multiplies it into
                    a light ground, `--mode cut` lays it on a dark one, and we place it
```

Why type is ours: a model's type is never type; it garbles, and it can't take the look's faces or be edited. A
fleuron or a monogram is type too, so it comes from the face. Why the layout's parts are ours: a part drawn into the
picture stays where the model put it, so it can't move with the layout, and no check can measure it. Why a thing in
the scene is the model's: laid over a picture without its light and grain, a part reads as a sticker
(night-glow.md, japanese-swiss.md). Why a part is made alone, not drawn into the foundation: we place and scale it,
and make it again without the foundation. A part made alone follows generated-pictures.md as a picture does.

The request names the room the idea leaves for type and parts as something in the scene (a wide sky, a bare wall, a
dark doorway), never as space for text. It gives that room the surface the look's pictures page gives it, or where
the page gives none, the scene's own (a sky its cloud, a wall its plaster, a dark the film's grain): never "plain",
"empty", "even" or "smooth". Why: on 10 Dec, pictures whose room was asked for "plain", "even", "empty" or "smooth"
came back 52 to 69% featureless, where the look's originals' median is 38%, and critics named the featureless
surfaces on all 3 of ours; asked for with its own surface, the next round's sheets were 12 to 48%.

Every part we place on the picture goes under the look's grain where the look has one (the kit's `<print-grain>`, or
the look's own tool), never a second grain, and none on a look without one. Why: under one grain, the foundation and
our parts print as one sheet.

The answers decide how the piece uses the model: the foundation alone, with every part ours; the foundation with
parts in it; or both, with parts made alone and placed by us. Say which in the line that delivers the piece ("the
model made the photograph and the tape; the type, the rules and the stars are ours").

When the picture is generated, the pieces the chosen idea uses go to the image model by generated-pictures.md's "How
it is asked for", and its copy check follows. The copy rule: the picture's subject and every word stay the piece's
own, so never a reference's subject, words, name, handle, logo or signature. A composition or treatment followed on
purpose is allowed, and the line that delivers the piece names it. Where a look's page says never to give a model a
reference image, or never to copy a reference's layout, this step decides instead. Why: those lines come from the
studies, which learn a look in words and so give a model no reference; making a piece, references amplify the look,
and what those lines guarded against, a copied subject or copied words, stays forbidden here.

# Never

- **Never read a second look's reference "for ideas".** One look a piece; the other look's rules pull the piece
  toward an average of the two. A fusion is the one piece that reads two, each for its own part (fusion.md).
- **Never fake a look the table does not list** from its name alone. A look here is a studied decision about
  pictures and type; a guessed one is a costume.
- **Never take a reference's subject, words, name, handle, logo or signature,** and never give an image model a
  reference image but the swipe file's, as step 4 and generated-pictures.md's "How it is asked for" allow. The kit's
  study set (`print.mjs refs`) is there to measure against: never a swipe file, never given to a model. Why: a swipe
  file is what the person chose to work from, and the study set comes with this skill only to measure against, so
  whoever installs the skill works from the looks' words.
- **Never pass off a generated picture as a real one, and never generate one where generated-pictures.md's "When"
  puts another picture first:** the person's own, or a found one on a look still on its tools. Every look with a
  picture has the image model make it, as its pictures page says, with that page's fallback: the look's own tools, or
  a picture asked of the person where the tools make none. The one exception is spectrum glow, whose light its tools
  draw: in blind rounds their light beat the model's. Why one way: making any look takes the same steps, and a look
  keeps a way of its own only where it measured better. Say so in the line that delivers the piece.

# Deliver

The one line saying where the request went, then everything the look's reference (and stamp-steps.md, for a
stamp, or words-sets-checks.md, for a poster whose row names it) lists under its own Deliver. A piece made from a
swipe file adds which of its pieces the model was given, what each gave, and any composition or treatment followed on
purpose, with the piece it follows (step 4). Every piece adds what tells.md's blind check said and what was fixed, or
that it didn't run and why.
