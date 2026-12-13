# charles-create-graphics

<p align="center">
<img src="examples/first-sunrise.jpg" width="32%" alt="A Japanese Swiss poster on bone paper: Mount Fuji in black and white with a large red sun behind its summit, 初日の出 set vertically down the right, and a timeline of the first sunrise of 2026 along the bottom">
<img src="examples/east-river-bridge.jpg" width="24%" alt="A neo-Swiss poster: a 1982 survey photograph of the Brooklyn Bridge's Manhattan tower in black and white, the river printed in cobalt, the headline East River Bridge in compressed black capitals">
<img src="examples/first-week-of-june.jpg" width="32%" alt="A botanical stamp on a deep red ground: a bouquet of foxglove, pansies, a poppy and a peony from Prévost's 1805 plate, titled First week of June">
</p>

Posters and postage stamps in twenty-three looks, from a botanical plate to a magazine cover: pictures made in the
look's own words, live type, true words, and foil when you want it.

```bash
npx skills add LemonFace0309/charles-skills --skill charles-create-graphics
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Reads your request, or a reference image, and picks one look of the twenty-three below. Name a look and you get
  that look, whatever the subject. Ask for two styles in one poster and it fuses them at the one thing they share
  (Vermeer's milkmaid pouring the Milky Way); for a stamp it asks you once which look leads
- Makes a poster unless you ask for a stamp, at whatever size and shape you need: every look is set in shares of
  the sheet, so it carries to any aspect. In a botanical, space age or Japanese Swiss poster the subject fills the
  sheet and stands in front of its own title. A stamp can be a single, a se-tenant pair, a strip, a block of four
  or a cluster, with real perforations, in any look
- Uses your picture, or has an image model make one from the look's own words, with any references you give it,
  and tells you. With no image model, it finds a real picture in open collections (museums, the Library of
  Congress, NASA, the Biodiversity Heritage Library) and credits it, draws it with the look's own tools, or asks you
  for one
- Puts your own facts on the sheet and never invents a date, a place or a price. With no subject of yours, it says
  the piece is fiction
- Sets every word as live type, and fills the small type with facts you can check: the species in the crop, the
  hour the sun rises, the negative number
- Lays a finish through the artwork's own shapes when you ask: holographic, gold, silver or copper foil, liquid
  chrome, frosted glass, a prism, a blind emboss
- Renders at 2x with a phone-size copy, and can write a poster's build step by step for a tutorial

## The looks

| Look | What you get |
| --- | --- |
| Botanical | A 16th- to 19th-century plate, cropped hard, with true words in the plate's own period face |
| Space age | One photograph of the space age in grain on black or bone paper, with one second ink taken from the subject |
| Japanese Swiss | A red sun behind a black-and-white photograph or ink painting, with true vertical Japanese |
| Neo-Swiss | A monochrome photograph or a grainy gradient under one grotesk headline that states a fact |
| Motion blur sports poster | An athlete smeared by a slow shutter and graded into one quiet colour, filed like lab equipment in small white paperwork: a giant number, a spec column or a form |
| Hard tech | A machine seen through on black, the joints that matter lit in one orange, with its name and spec rows |
| American dynamism | A drawing-office grid, one giant piece of type and a works' paperwork in mono capitals, on cream, orange or olive |
| Magazine cover | One person's studio portrait made strange by one treatment, like a dot screen or a blur, and shown again in sharp framed windows, with a giant title across it and one deep colour on the frames, tabs and stars |
| Supergraphics | One band of flat warm stripes that bends, echoes or arcs off the sheet, in the faces of the 1970s |
| Soft focus | One photograph blurred until it is the sheet's colour, with a dot screen, fine contours and frosted glass, or bare: film grain and one small white mark or line in the middle |
| Halftone poem | A vintage print: a sunlit photograph hazing up into ivory paper, one giant word printed in its colour behind the subject, and a typed poem |
| Ethereal | A night photograph built from several, where one subject glows as the only light and lights what is nearest it, with a few small white words |
| Tech spec | A machine's or a program's datasheet as a poster: its name and code set giant over flat panels of one bright colour, with dozens of tiny capitals |
| Bitmap poster | A poster a day: one photograph printed grainy in a pale tint's own dark ink, pale grid lines running through everything, one worn headline across the picture and small notes |
| Duotone anime | An anime or manga fan print in one colour and a charcoal: one drawn face breaking into the series' name, set as big as the sheet, for a series of your own or one it makes up |
| Torn paper poster | A film, book or festival poster: one face torn through the eyes and put back wrong in real torn paper, with the title in one deep colour laid into the tear |
| Editorial brutalism | A club night, festival or show programme cut into hard rectangles: black-and-white photographs (yours, or made for it) butting blocks of flat black type, with the name or the date breaking across the grid |
| Line and spectrum | A 1980s Japanese event poster with no photograph: one construction of fine ruled lines and flat inks glowing on near-black, the spectrum in printed steps, and the facts small in Japanese with Latin capitals |
| Visible grid | An architecture or design poster that shows the grid it was laid out on: a few big square cells drawn in black and running off the sheet, cutting through a light grotesk title and a greyed black-and-white photograph, in one ink on white or pale grey paper |
| Second world | A travel photograph cut along its own bushes, rocks or piers above bare cream paper, where one tiny pen-drawn person finds a second use for something in it, with one short handwritten line |
| Grainy gradient | No picture but light: one soft glow of screen-bright colour under a faint grain, a single red or magenta core bowed like rings in a lens, sitting on a horizon or running off one side as one orb, fading into pale paper or near-black, with small true facts and one serif, Japanese or numeral title cut unevenly by the edge |
| Experimental poster | One photograph, most often a person seen only in part, pushed through one hard treatment (burned to white, printed in one ink, mapped into one colour, cut out or blurred) on clean flat ground, with one short line of feeling set small and tight at the edge and a row of tiny credits |
| Spectrum glow | No picture but light: one big glow running the whole spectrum through a near-white core, cut by one sharp edge (a horizon, the rim of a dark disc, a column's white base) on near-black, paper, grey or a sky, with the type never touched by it: one dense block of real facts in Japanese and Latin letters, or almost nothing |

## Examples

<p align="center">
<img src="examples/sakurajima.jpg" width="27%" alt="A Japanese Swiss poster: the volcano Sakurajima in black and white with a red sun behind it, 桜島 down the right, and a timeline of when the first sunrise clears the volcano at four places in Kagoshima">
<img src="examples/kind-of-blue.jpg" width="35%" alt="A neo-Swiss poster for Miles Davis' Kind of Blue: five columns of grainy cobalt falling to near-black, each as wide as its track is long, with the timings from the 1959 label">
<img src="examples/pine-trees-at-new-year.jpg" width="35%" alt="A se-tenant pair of stamps on black: one panel from each of Hasegawa Tōhaku's Pine Trees screens, one red sun across the perforations between them">
</p>

Three looks. The Sakurajima poster and both neo-Swiss posters were made by agents that had only the skill.

<p align="center">
<img src="examples/tiger-lily-pair.jpg" width="49%" alt="A se-tenant pair of stamps on oxblood: a tiger lily shut and open, from an 1873 chromolithograph">
<img src="examples/anemone-foil.jpg" width="39%" alt="A stamp on black: the etched lines of a 1690 anemone stamped in holographic foil on a black panel inside a bone margin">
</p>

Stamps: a pair that shows one lily shut and open, and an etching's own lines stamped in holographic foil.

<p align="center">
<img src="examples/portugal-quince.jpg" width="45%" alt="A botanical poster on bone paper: Redouté's quince branch with one whole fruit and one cut across to show its five seed cells, titled Portugal quince, with the plate's imprint and volume mark in small serif type">
</p>

A botanical poster, made by an agent that had only the skill. A blind judge ranked it first of six.

<p align="center">
<img src="examples/saturn-v.jpg" width="30%" alt="A space age poster on black: the Apollo 11 Saturn V on its pad in bone ink with the launch tower printed in vermilion, SATURN V set vertically up the tower's edge, and four lines of facts above it">
<img src="examples/untethered.jpg" width="30%" alt="A space age poster on black: Bruce McCandless floating free in bone ink above the Earth printed in its own blue, UNTETHERED set vertically beside him, three lines of facts at the top">
</p>

Space age: NASA's own photographs, one second ink taken from the subject. Both were made by agents that had only the
skill, and each ranked first of six with a blind judge.

<p align="center">
<img src="examples/banking.jpg" width="40%" alt="A motion blur sports poster: a track cyclist leaning into the boards under amber light, 42° in giant type behind his helmet, and small marks for the velodrome's coordinates on a globe, the banking on a protractor and the 250 m lap">
<img src="examples/epee.jpg" width="40%" alt="A motion blur sports poster: an épée fencer lunging in a dark green hall, 750 in giant type for the grams of force that score a touch, with the weapon's figures, the piste to scale and a barcode in small marks">
</p>

Motion blur sports posters: one giant number from the sport's own rules, and small marks you can check. These two
photographs are generated; the motion blur and the matte, one-colour grade are made in code.

<p align="center">
<img src="examples/melk-weg.jpg" width="40%" alt="A fusion of the Dutch Golden Age and space age: Vermeer's milkmaid pours from her jug on a starry black sheet, and the milk falls, turns to stars and becomes NASA's map of the Milky Way, under MELK WEG in heavy capitals">
<img src="examples/kirifuri.jpg" width="40%" alt="A fusion of a Japanese print and Swiss design: Hokusai's Kirifuri waterfall, whose strands run straight down into a field of Prussian blue columns onto the name Kirifuri, with きりふりの滝 in red">
</p>

Fusions: two looks joined at the one thing they share. The Dutch call the galaxy the Melkweg, the milk way, so the
milkmaid's milk becomes NASA's map of it. Hokusai's falls already drop in columns, so they become a Swiss column
field. A blind critic ranked them first and second of eight posters and stamps.

## Try it

```text
/charles-create-graphics a poster about the first sunrise of the year on Mount Fuji
/charles-create-graphics a poster for our studio's open day, something Swiss and grainy
/charles-create-graphics a block of four stamps about the mushrooms of an English wood
/charles-create-graphics a holographic foil stamp of a stag beetle from an old engraving
/charles-create-graphics a sports poster of a track cyclist with micrographics and one big number
/charles-create-graphics a poster that fuses a Japanese woodblock print with Swiss design
/charles-create-graphics a poster for our record fair with those big 70s stripes running off the edge
/charles-create-graphics a soft focus poster for our flower farm's open day, from our tulip photo ./tulips.jpg
/charles-create-graphics a magazine cover of my friend Mira for her birthday, here's her photo ./mira.jpg
/charles-create-graphics an American dynamism poster for our machine shop's open house
/charles-create-graphics which look is this? ./reference.jpg
```

## Needs

Node 18+, Google Chrome and the npm package `playwright-core` (`npm install` in `kit/`). Python 3 with Pillow and
NumPy for the looks' picture tools. The tools that need more (a cut-out, chrome type, the supergraphics echo, a
fusion's matte) run with [uv](https://docs.astral.sh/uv/), which fetches what they need. Pictures, fonts and the
study references are free and download as you go; the Japanese checks call Wikipedia's and Jisho's public APIs.
Pictures come from an image model in your agent. Without one, the skill finds a free picture or draws one with the
look's tools, and for a look that has neither, it asks you for a picture.

## Pairs with

[charles-color-analysis](../charles-color-analysis/) to check a poster's palette.

## Credits

Inspiration from Alex Socoloff ([produx.design](https://produx.design)), whose posters and stamps are the bar it's
held to, and from Kyle Anthony Miller, helloHEX, jurree, Waliz B. Lan, Mathias Jonsson, dlodesign, the unknown
designers of the other posters on a blurred photograph, Muse Designer, Lusso, Easya, Goodmanprotocol, Namduhang Limbu,
the unknown maker of the Visual Study tech posters, Kirill Luc, Victoria Angel, Bluespring Studios, Aether,
omietkaaaa, sushiblayder, passingspiritz, shaurya.designs, ice9cassis, the unknown makers of the other anime fan
posters, Emre Unayli, reni.design, Chaebiely2k, the unknown designers of the other torn-paper film, festival, book
and fan posters, Heimann und Schwantes, Raffinerie AG für Gestaltung, Sascia Reibel, Anna Cairns, Studio Flux, Bureau
David Voss, onlab, Präsens Büro, Wolfgang Schwärzler, Vanja Golubovic, the unknown designers of the other club and
event posters tiled into blocks, Kazumasa Nagai, Marek Nedelka, Ondřej Báchor, Wim Crouwel, Philippe Apeloig, Devran
Dogaroglu, Reinaldo Camejo, Thea Kleinhempel, Carl Dair, Nicolas Konecki, the unknown designers of the other
posters that show their grid, xiaoxiaodong, Sairah, Nakano, Kotaro Okusu, the unknown designers of the other
grainy gradient posters, Ty Kawabe, Mitsuo Katsui and the unknown designers of the other spectrum glow posters,
plus my own ideas. It takes the art direction, never anyone's pictures or words.

The pictures in the examples: Alpsdake's photograph of Mount Fuji from Mount Tonmaku, 2026, and Suicasmo's
photograph of Sakurajima, 2026 (both CC0, Wikimedia Commons). Jet Lowe's "View looking E at Manhattan Tower with
Manhattan Bridge in background", 1982, HAER NY-18-36, Historic American Engineering Record, Library of Congress
(public domain). Hasegawa Tōhaku's *Pine Trees*, about 1595, Tokyo National Museum (public domain, via Wikimedia
Commons). J. L. Prévost, *Collection des fleurs et des fruits*, Paris 1805, and J. B. Monnoyer, *Bouquet*, about
1690 (both Cleveland Museum of Art, CC0), with a hoverfly from Jacob Hoefnagel's *Diversae insectarum volatilium
icones*, 1630 (Rijksmuseum, public domain). *Lilium tigrinum splendens* from *Flore des serres et des jardins de
l'Europe*, vol. 19, Ghent 1873 (Missouri Botanical Garden, via the Biodiversity Heritage Library; public domain).
The Kind of Blue poster uses no picture: its timings are those printed on Columbia CL 1355, 1959. The quince is P.
J. Redouté's *Cydonia communis* from the *Nouveau Duhamel*, vol. 4, Paris 1809 (New York Public Library, via
Wikimedia Commons; public domain). The Saturn V is NASA S69-38661, the Apollo 11 countdown demonstration test, 1969;
the astronaut is NASA S84-27017, Bruce McCandless II on STS-41B, 7 February 1984 (both public domain). Melk Weg uses
Vermeer's *The Milkmaid*, about 1660 (Rijksmuseum, SK-A-2344, public domain), Don Pettit's photograph of the Milky
Way from the ISS, 2025 (NASA, iss072e574663), and NASA's *Deep Star Maps 2020* (Goddard Scientific Visualization
Studio, SVS 4851). Kirifuri is Katsushika Hokusai's *Kirifuri Waterfall at Kurokami Mountain in Shimotsuke*, about
1832 (the Met, JP2924, public domain). The cyclist and the fencer were generated with fal.
