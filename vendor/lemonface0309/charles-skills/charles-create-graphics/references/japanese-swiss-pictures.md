# Pictures for Japanese Swiss

The image model makes this look's picture.

The person's own picture still comes first (generated-pictures.md, "When").

**Contents:** Which picture · Who makes what · The request · Keep one · On the piece · Photographs · Ink
paintings and screens · The fallback (Where to look, Choosing, Credits)

## Which picture

The order (untested until a run uses it):

```
What does the idea need?
├── a real work it is about: a painting shown at New  → that work, by The fallback: never a generated stand-in
│   Year, a work whose own title holds the sun           for it
├── a woodblock print                                 → found, by The fallback
└── a place, a season or an hour: a summit, a coast,  → the model, by The request. The fallback with no image
    a crag, pines in mist                                model, no credit, or a request refused on 3 tries
```

Why a real work stays found: its maker, its showing and its title are the piece's words, and a generated one would
be a fake of it. Why a woodblock print stays found: the model's two came back as modern linocuts, one with one pine
shape stamped a dozen times, one with its pine in pom-poms (10 Dec).

## Who makes what

- **The model makes the plain picture:** the subject and its outline, the crop, the camera, the light, a
  photograph's colour, and a painting's brushwork and paper. Ask for a photograph in colour: the filter needs it.
- **The look's tools make every treatment,** on a take exactly as on a found picture (Photographs and Ink paintings,
  below):
  - black and white through a colour filter: `<print-photo filter>`;
  - the tone curve, the near ridge solid, each farther ridge paler, snow, cloud, haze and sky bare paper: `curve`,
    measured with tones.py;
  - the sky cut and the land knocked out of the sun: `sky="cut" knock=".sun" land=`, traced with skyline.py;
  - the film grain: `grain="0.3"`; the sky tone: `<print-gradient class="skytone">`; the sun: `<print-sun>`;
  - a painting's paper to white and its ink back to depth: `print.mjs plate --mode lift`; its strokes laid back over
    an opaque sun: strokes.py;
  - a sea horizon's prepared copy, a mark on a plate: `print.mjs erase`. seams.py is for a found screen's joins: a
    take has none.
- **Never ask the model for** black and white, a filter's look, film grain, a sepia or albumen tone, old or stained
  paper, a sun, a glow or a seal. Why: a treatment baked into a picture can't be tuned or removed, and nothing has
  shown the model making one closer to the set than these tools, which were tested on clean colour photographs and on
  scans.

## The request

One paragraph (untested until a run uses it), every `<slot>` filled from your idea (japanese-swiss.md step 1) and
step 2's four tests. Never a painter's or photographer's name, the look's name, "poster", "design" or "aesthetic":
the period and the medium carry the manner. It opens with the kind, the subject and the crop:

> <A present-day colour photograph, taken level with a full-frame digital camera and a <135 to 300> mm lens at f/8
> and ISO 100 from <a facing ridge, the shore, a facing slope> about <0.5 to 15> km away | A Japanese ink painting of
> the 15th or 16th century (the Muromachi period), in black sumi ink alone on plain cream paper, photographed flat
> and evenly lit>, of <the subject: the place by name where the facts name one, then its outline in words: how many
> summits, which slope is longer, what stands on its crest>. It fills the lower <two fifths to three fifths> of the
> frame and runs off both side edges; its <summit, crown, roof's ridge>, the highest point in the frame, stands a
> third of the way in from the <left or right> edge, a little above the middle of the frame's height, with only
> <plain, cloudless sky, pale blue and hazy, paler toward the horizon | bare paper> above it.

A photograph goes on:

> <Low white cloud lies in the valley below it | Haze lies between the ridges>, and each farther ridge is paler than
> the one in front: the nearest ridge still in shadow, nearly black, with its <trees, rock> just visible. Clear, hard
> sunlight from the <left or right>, about <20 to 35> degrees above the horizon, lights every face turned toward it
> and leaves the faces turned away in deep shadow; the sun itself is out of the frame. Everything sharp from the
> nearest ridge to the <summit>. The colours as the camera recorded them, unedited: <its own: white snow, grey rock,
> dark green pines>, with no colour grade, HDR, vignette, grain or noise. No sun, moon, sunset colours, lens flare,
> people, buildings, boats or birds.

For one crag, or a coast with no ridges behind it, leave out the first sentence: the light's shadows give the
near-black. For a sun on a sea horizon (japanese-swiss.md step 3), the crop names the horizon instead of a high point:
level, a little above the middle of the frame, with plain sky above it.

An ink painting goes on:

> It is painted fast in wet ink: each form is suggested by a few strokes, never outlined, and each pine's needles are
> a few quick dabs, never drawn one by one. The nearest <rocks and pines> are dark, broken strokes; each farther form
> is a paler wash; the mist is bare paper, and at least half the paper is bare. The painting fills the whole frame on
> one sheet: no mounting silk, border, frame, folds, joins, creases or stains, and no seals, signatures or
> inscriptions. No people, buildings or boats.

Both end: "No text, numbers, logos or watermarks anywhere."

- **Why these numbers:** a long lens from far off stacks the ridges so each farther one is paler, the way ink wash
  holds distance, and one hard side light gives the near-black and the faces that become paper (step 2's second
  test). Through tones.py the takes gave, with red, a shadowed nearest ridge at 0.18 to 0.22, cloud at 0.74 to 0.82
  and snow above 0.9, and with no filter, ridges stepping 0.39, 0.58, 0.65, 0.73 into a sky of 0.80 (10 Dec).
- **A pair** (japanese-swiss.md step 4, Stamp): one take at the two cells' shape side by side, the gutter between
  them, cut at the gutter, so the two halves are one picture (untested).

## Keep one

Before the count (generated-pictures.md), run tones.py and skyline.py on a photograph (Photographs, below), and the
plate on a painting. Then:

- **A sky darker than the land at the cut** (tones.py through the filter you print with: the sky's p50 beside the
  high point under the p50 of the rock or snow just below it): make it again with the sky's words as written. Why: a
  deep blue sky read 0.42 to 0.45 through red beside the summit, under the cone's rock at 0.46, so no curve could
  take it to paper, and it printed as a dark rim along the whole cut; asked pale and hazy, it read 0.69 to 0.74 and
  the cut printed clean (10 Dec).
- **The high point lower than something behind it** (farther ridges rising over it): make it again. Why: asked for a
  knoll before farther ridges without "the highest point in the frame", the model raised the ridges behind it, and
  the sun could sit only behind the farthest, palest one, ending on pale grey (10 Dec).
- **The high point higher than asked:** keep it and fit it ("Placing it", below). Asked for "a little above the
  middle", the model put it 0.21 to 0.38 of the way down in nine takes, and asked for a third of the way in, 0.26 to
  0.41 in from that side (10 Dec).
- **One tree shape repeated at even spacing, or scree and rock gone soft and painted at 100%:** keep it on the
  nearest ridge, which the curve takes to near-solid black, or crop it out of the picture's box; never sharpen it.
  All four test photographs had it (10 Dec).
- **A painting's needles drawn as one starburst again and again, or a pine pruned like a bonsai:** make it again
  with the brush sentence word for word. Why: asked only for "dark, dry, broken brush strokes", the pine came back as
  a decorative modern brush painting; with the sentence, the same subject came back loose, inked on 26% of the paper
  (10 Dec).
- **The arrangement the model gave before** (a take you dropped, or another piece of a set): write this piece's own
  arrangement into the subject. Why: two requests for one subject came back in one layout, the leaning pine on the
  left and the far mountain on the right (10 Dec).
- **A sun, sunset colours or a flare; a seal, signature, inscription, frame or mount; a pagoda, a gate or cherry
  blossom:** make it again. A small mark away from the high point on a painting: `print.mjs erase` on the plate.
  Why: the sun is the piece's one red, and a mark with no owner is the souvenir sign (japanese-swiss.md step 6).
  None came back in nine takes with these words (10 Dec).
- **A named place that isn't itself:** when the facts name a place, compare the take's outline with one found
  photograph of it (`source thumbs`, The fallback), only to look, never to give the model. Not itself: make it again
  with its outline in words; twice: The fallback. Why: the coordinates and the crosshair say the picture is that
  point (untested).

**Against, for a later run to check (30 Nov):** in the two blind rounds that passed this look as a poster, the critics
called all eight of the study set's posters generated and ours, on found photographs and an ink painting, hand-made;
one ranked "cleverer, because the sun sits behind a real ink painting".

## On the piece

A generated picture has no maker, collection, date, medium or size, so none goes on the piece: a stamp's value and
record lines come from the subject's facts (a height, the date, the year's last two digits), and the imprint line and
a poster's source line name where those facts come from (japanese-swiss.md steps 4 and 5). Coordinates and the
crosshair go on a take only when it shows the named place as itself (Keep one); an invented place carries neither.
Record the take and say it is generated as generated-pictures.md's "Record it" says.

## Photographs

```bash
python3 -I <skill>/style/japanese-swiss/tools/tones.py pic/photo.jpg --filter red --box sky=0.3,0.02,0.4,0.1 snow=0.5,0.24,0.1,0.06 near=0.1,0.5,0.2,0.1
python3 -I <skill>/style/japanese-swiss/tools/skyline.py pic/photo.jpg --filter red --span 0.2,0.85 --sky 0.3,0.02,0.4,0.1 --out land.txt
```

- **The filter** decides what separates (japanese-swiss.md step 3). Run tones.py with two filters and keep the one that puts
  the most distance between the subject's light and the sky's: red gave snow 0.83 against sky 0.74 where plain
  luminance gave 0.89 against 0.84.
- **The curve** is a list of `lightness:paper` pairs on tones.py's scale: `0.25:0.02, 0.29:0.07, 0.34:0.14,
  0.48:0.32, 0.60:0.48, 0.665:0.62, 0.695:0.80, 0.715:0.96, 0.725:1` was the Fuji poster's (sky 0.74, haze 0.73,
  snow 0.83, near ridge 0.34). Put the sky's and the haze's p5 at 0.96 or above, the nearest ridge's p50 at 0.10 or
  below, and spread the rest evenly between.
- **The trace's filter and the print's may differ:** a dark ridge under a blue sky separates best with no filter
  (compare tones.py's sky p50 with the ridge's), while snow on haze separates best with red.
- **The sky cut:** paste land.txt's points into `land="..."` with `sky="cut" knock=".sun"`. The traced line is the
  edge across its span. Open `<photo>-skyline.jpg` and walk it: where the line leaves the silhouette (pale snow on
  haze, a cloud bank, a far ridge), read points off a zoomed grid (`print.mjs grid <photo> --box x,y,w,h`) and pass
  them as `--hand "x,y x,y ..."`. A clean ridge under a clear sky needs none; cloud sitting on a summit can need
  hand points along that whole stretch. If the trace stops early in a sky that pales toward the horizon, raise
  `--tol` to 0.05; if it runs into the land, lower it to 0.02 (the tracer follows the sky's slow change down each
  column).
- **Placing it:** give the print-photo a box from the high point's height to the bottom (`top`, `height`), then set
  `zoom` so the subject spans 1.1 to 1.7 times the sheet's width and `pos` so the high point lands where step 4
  wants it. With the box `W x H` and the photo `iw x ih`: the shown width is `dw = iw x max(W/iw, H/ih) x zoom`,
  and the point at fraction `fx` lands at `x = fx x dw + (W - dw) x pos`.
- **Grain:** `grain="0"` for clean steps, `grain="0.3" size="1.1"` for the print.

## Ink paintings and screens

```bash
node <kit>/print.mjs plate work/scan.jpg --out pic/panel.png --box x,y,w,h --mode lift --white 0.955 --density 1.15 --max 2600
```

- `--white 0.955` takes the paper's stains and the faint speckle of old paper to white, so the picture's box does
  not print as a pale rectangle; `--density 1.15` gives the ink back the depth it lost.
- **A folding screen** (byobu, six panels): the joins are dark vertical lines at 1/6, 2/6 ... of the width. Crop one
  whole panel and inset the box 0.3% of the screen's width from each join. The panel's edges are the painter's own
  edges, so a crown cut there is not a clipped tip. When a crop must cross a join:
  `python3 -I <skill>/style/japanese-swiss/tools/seams.py work/screen.jpg work/screen-clean.png 0.167 0.333 0.5 0.667 0.833`, then
  `plate` the clean copy.
- **A hanging scroll** is tall (about 0.35 to 0.45 wide to 1 tall): it fills a slit stamp or a poster's tall
  window as it is. Crop inside the mounting silk.
- The panels of a screen count from the right: 第一扇 is the rightmost. The right screen of a pair is 右隻, the left
  左隻.

## The fallback

Every picture here is real: a photograph from an open collection or a painting or print from a museum's open access.
`<kit>/print.mjs source ...` searches, downloads, refuses anything that is not public domain or CC0, and writes the
credit to `sources.json`. It runs with no image model, no credit, or a request refused on 3 tries; for a real work
the idea is about and for a woodblock print (Which picture); and for a named place the model drew as another twice
(Keep one). Say which in the line that delivers the piece.

### Where to look

| Need | Best source | How |
| --- | --- | --- |
| A modern photograph of a mountain, coast, temple roof or city (CC0) | Wikimedia Commons: many photographers release Japan photographs CC0 at 4,000 to 6,000 px | `source thumbs commons "Mount Fuji" --out work/fuji`; add a place or season ("Mount Fuji snow", "Kegon Falls") |
| A 19th-century photograph of Japan (albumen, often hand-coloured, so treat it as black and white) | Rijksmuseum (Kusakabe Kimbei, Felice Beato and studios, public domain); the Met (`met`) | `source thumbs rijks "berg Fuji"` (Dutch titles: "Gezicht op ..."), `source thumbs met "Japan albumen"` |
| An ink landscape on a hanging scroll (tall, often 6,000 x 15,000 px) | Cleveland Museum of Art, CC0: Yosa Buson, Kan Tenju, Ike no Taiga and many more | `source thumbs cma "landscape ink Japanese" --out work/ink` |
| An ink landscape or a pair of screens | The Art Institute of Chicago (`aic`), the Met (`met`); Tokyo National Museum's national treasures on Commons (PD-Art, very large) | `source search commons "Hasegawa Tohaku pine trees"`, `source thumbs aic "ink landscape"` |
| A sky, a sea, a horizon | Commons CC0, NASA (`nasa`, two or three words) for the sun and the Earth's limb | `source thumbs nasa "sunrise orbit"` |

- For a very large original (a museum's 16,000 px scan of a screen) Commons hands `source get` a 3,840 px copy;
  for most photographs it takes the original. When you crop one part (one panel of a screen, the top of a
  mountain), check the size it wrote, and if it is short, fetch the original from the file page's "Original file"
  link with `curl -L -A "<your-tool>/1.0"`, keeping the record `source get` wrote.
- Dead ends: Unsplash and Pexels block scripted downloads (an "anubis" page comes back); the Library of Congress's
  Japan views are mostly stereographs with two small frames and card mounts.

### Choosing

Open each thumbnail sheet with the Read tool, rank by japanese-swiss.md step 2's four tests, then for each survivor:

1. Find the high point the sun will sit behind on `print.mjs grid`, and the part you will crop. Is there sky, mist
   or bare paper above it for the disc?
2. Open that part at 100%. A telephoto view through haze is soft at 100% but holds at half size: count the shown
   width x 2 against the crop's source pixels.
3. Look inside the crop for a sensor dust spot, a watermark, a power line, a seam, a collector's stamp. Outside the
   crop it does not matter.

### Credits

Every picture on the piece gets a line in `pic/sources.json` (`source get` writes it; add one by hand for a file you
fetched with curl: file, provider, title, maker, date, file page, licence, the sha256). Check its maker against the
museum's own record before it goes on the piece: the tool has dropped "Follower of" from a Cleveland record, and
"school of", "workshop of" and "attributed to" are facts the credit must keep. On the piece itself the
credit is a fact like any other: the maker and the date in the imprint line, the collection on the other stamp of a
pair or in the poster's small type.
