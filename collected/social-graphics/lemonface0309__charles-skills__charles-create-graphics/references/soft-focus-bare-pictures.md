# Soft focus, the bare way: the photograph

The image model makes this look's picture.

The one photograph a bare-way sheet is made of: what it must be, who makes what, the request, and how a take is
chosen and cropped. [soft-focus-bare.md](soft-focus-bare.md) step 2 sends you here; step 3 turns what you bring back
into the ground. The fallback's licences and the record's shape are as in
[soft-focus-pictures.md](soft-focus-pictures.md), "The fallback"; this page says where the bare way differs.

The person's own photograph comes first: use it, whatever its sharpness, and record it in `pic/sources.json` as
theirs (generated-pictures.md, "When"). Otherwise the model makes it from the request below, and Commons is the
fallback (the end of this page). This order is untested until a run uses it.

**Contents:** What it must be · Who makes what · The request · Choose on the blurred sheet · The crop · Keep one ·
When it fails · The dark ground · The fallback

Everything up to "The dark ground" is the daylight ground's; the dark ground's photograph differs in what it shows and
how it is asked for, and shares the rest (who makes what, choosing on the blurred sheet, the crop, the record).

## What it must be

The blur keeps a photograph's colours, its big shapes and the light and dark inside them; a sweep also keeps the
fine edges that lie across its streaks. So the photograph is chosen for daylight, for shapes with light and dark in
them, and for fine detail, never for its subject's sharpness.

- **Nature in daylight, in colour:** sun through leaves against a pale sky, a canopy or a meadow at midday, a
  treeline, a field, flowers lit where they grow, open sky with clouds. Never a person, a building or a product.
  Why: every original (13 of 13) is one of these, and none shows a person or a thing made.
- **Mid-tones, spread edge to edge, with darks and lights kept.** Blurred, its mean is L 0.47 to 0.77, at most 55%
  of it darker than L 0.40, and its L p5 to p95 spans 0.42 or more (leaves, fields, flowers) or 0.25 or more (open
  sky). Never night, dusk, deep shade, a glow rising from one edge, or point lights (sun glints in dark leaves,
  lamps), which a lens turns into round discs. Why: round 1's two dark sheets, a dusk sky lit from its bottom edge
  and bokeh on near-black, were the first copies a critic caught; round 2's pale meadow with no darks (span 0.14)
  read as "a texture, not a photo".
- **Shapes big enough to survive the blur, and the right blur for them.** A lens only on sky, clouds or foliage
  (this way's three lens originals); a field or flowers, whose shapes are small, takes a sweep, which keeps them as
  streaks with dark gaps between. A zoom needs bright detail to pull (flowers, sunlit leaves), never a plain sky.
- **Fine detail across the planned sweep:** sunlit leaves, thin branches, grass, petals' edges. Why: a sweep keeps
  edges as sharp as 0.2 to 0.3% of the width across its streaks (9 of 13 originals); a photograph with nothing fine
  in it goes soft both ways, and that reads as a filter, not a camera.
- **One or two colour families:** greens (7 of 13), blue sky (2), warm flowers (4).
- **A calm stretch at the centre,** where the mark and the line go, at L 0.70 or darker under the line so white
  stays readable (8 of the originals' 10 lines and marks sit on 0.70 or darker).

## Who makes what

- **The model makes the plain photograph, sharp:** the subject, where its sky, shade and light lie in the frame, the
  camera's height and angle, the light, its darks and its colour, and the fine detail a sweep keeps.
- **`bare.py` makes everything done to it** (soft-focus-bare.md step 3): the blur (`--sweep`, `--lens` or `--zoom`,
  as the idea picks), the tones (`--gain`, `--sat`, `--lo`, `--hi`, `--wb`) and the grain (`--grain fine` or
  `heavy`). `bare.css` and `bare.js` make the type and the mark. Never ask the model for motion, a pan, a slow
  shutter, defocus, bokeh, haze, a glow, film grain, noise or a colour grade.
- Why: the sweep's angle, length and swing come from the idea and are set in numbers, and it keeps edges as sharp as
  0.2 to 0.3% of the width across its streaks only where the photograph holds them; the grain is matched to the
  set's at the 1080 copy. A blur or a grain baked into a take can't be tuned or taken out, and the model's own sweep
  was called generated (Keep one).

## The request

Untested until a run uses it. Write it from "What it must be" and the blur the idea takes (soft-focus-bare.md step 3),
and fill every `<slot>`. The table's first two columns are the words of the two takes that blurred inside every range
on 10 Dec; the meadow's take spanned 0.40, so its column adds the leaves' fixes, untested.

> An unretouched colour photograph of nature in daylight: <the subject>, running past all four edges of the frame.
> <Where its sky, shade and light lie, in shares of the frame>. Taken <the camera's height and angle> with a 35 mm
> lens at f/8, so everything is sharp to the corners: every <fine thing> crisp. <The sun, where and how high>, out of
> the frame, and the exposure set for the sky: <the darkest part, where it lies, its colour and hex>, dark but never
> black; <the lit part>; the sky <its colour and hex>, never pure white. The light is even across the frame, with no
> bright band along any edge, no dark corner and no glints of sun. Across the middle fifth of the frame's height,
> <what lies there>, never the palest part. Colour as a neutral camera profile records it, with no added
> saturation, vibrance or contrast: only <one or two colour families>. No <what else would smudge>, people, animals,
> buildings, roads, fences or anything made. No grain, blur, haze, glow, lens flare or vignette. No text, numbers,
> logos or watermarks anywhere.

| Slot | Leaves, to sweep | Sky, for a lens | A meadow, to sweep up |
| --- | --- | --- | --- |
| the subject | a beech canopy against a pale sky | a clear spring sky with two large white cumulus clouds | red-orange poppies in tall green grass under a pale sky |
| where things lie | pale sky shows between and above the leaves over about half the frame | one dense cloud mass fills the lower third, rising from the bottom edge, and a smaller one enters from a top corner, a sixth of the frame; each one big, dense mass, never scattered puffs | the sky fills the top quarter, the meadow the rest to the bottom edge, its blooms larger near the bottom |
| the camera | looking up 30 degrees into the trees | looking up 45 degrees, with no horizon, ground or trees in the frame | at eye level, looking straight across |
| the fine thing | leaf, twig and leaf edge | cloud's edge | petal's edge, grass blade and seed head |
| the sun | late-morning sun high behind the trees | mid-morning sun high behind the camera | midday sun high to one side |
| the darkest part | the shaded inside of the crown, across the lower third of the frame, a deep green (#2D4A2A) | the clouds' shaded undersides, a soft blue-grey | the shaded grass between the stems, a deep green (#2D4A2A) (untested) |
| the lit part | only a few sprays of leaves catch the light, yellow-green; most leaves a mid green (#548242) | the clouds' sunlit tops bright white, never clipped | the poppies lit red-orange |
| the sky | pale blue-white (#BED6E3) | a pale cyan-blue (#5BA8D2), a little deeper toward the top, never navy or violet-blue | pale blue-white (#BED6E3) |
| the middle | mid-green leaves in shade | open sky | the meadow |
| colour families | greens and pale sky blue | sky blue and the clouds' white and grey | the poppies' red-orange, the greens of the grass and the pale sky |
| what else would smudge | trunks | birds, aircraft, contrails, the sun | none: leave the slot out |

- **Name the darkest part, where it lies and how dark, and set the exposure for the sky.** Why: asked for "about a
  third of the frame is shade inside the leaves, deep green but never black", the model lit the canopy evenly, and
  swept, it spanned only 0.36 from L p5 to p95 (the set's leaves and fields: 0.42 to 0.75); with the shade's place and
  colour named and the exposure set for the sky, the next spanned 0.48, beside the originals' 0.44 and 0.47. A meadow
  whose darks were asked for the first way spanned 0.40.
- **Name each colour with its hex.** Why: "clear sky, deepest blue at the top" came back ultramarine (hue 260 on the
  ground; the set's skies 230 to 233), and "new beech leaves" lime (hue 126, chroma 0.106; the set's greens 131 to
  142, 0.058 to 0.097). Named with hexes and "no added saturation", the next skies came back at 244 and 246, nearer
  but still bluer than the set's, and the leaves at 132 and 0.073.
- **Big shapes for a lens.** Why: small, scattered cumulus averaged away under a lens of 0.05 (span 0.21, short of
  0.25 for an open sky); "one big, dense mass, never scattered puffs" came back at 0.26, the same as the set's lens
  sky.
- **Never ask for the look's own words** ("soft focus", "blurred", "motion", "slow shutter", "dreamy", "film"): they
  go in the request only where its last sentences rule them out. Why: asked for a sweep "on a slow shutter ... swept
  sideways" and for "fine film grain", the model baked them in, and critics called the picture generated (Keep one).
- Make three takes from the one request, at the sheet's shape (generated-pictures.md), into `<dir>/work/`, each at
  least half as wide as `bare.py`'s `--size`: it blurs at that width, and the sweep's sharp edges are the take's own.

## Choose on the blurred sheet

```bash
python3 <style>/bare.py tries work/a.jpg work/b.jpg work/c.jpg work/d.jpg work/e.jpg \
  --out work/tries.jpg --sweep angle=-9,len=0.12        # the blur you planned, or --lens r=0.05
```

Each candidate (the three takes, or the fallback's five or six) is cropped to the sheet's shape and blurred as given,
numbered in the order given. Choose there, never on the sharp frames: the best sharp photograph is rarely the best
blurred one. `tries` takes one `--box` for every photograph and ignores `--rot` and `--flip`, so crop or turn each
candidate by hand first when they differ. A candidate must pass, in this order:

1. **You can name what it is of,** looking only at its tile.
2. **Daylight with darks:** no dark band over half the tile, no glow from one edge, no discs, and not one even mid
   tone all over.
3. **One or two colour families,** each over a fifth of the tile.
4. **A calm stretch at the centre** for the words.

If none passes, make three more from words that answer what failed (Keep one), or in the fallback search again with
other words, before loosening a test.

## The crop

`--box x,y,w,h` is the part of the photograph the sheet uses, as fractions of it; the tool then takes the sheet's
shape (its `--size`) from the middle of the box. `--rot 90` turns a photograph taken sideways and `--flip` mirrors it;
both apply before `--box`. Turn only by quarter turns: any other angle leaves black corners that the crop takes in
as a black wedge along an edge. A take made from the request is framed already: leave `--box` out, or tighten it only to
fix what the model placed roughly.

- **Crop out what would smudge** (a dark trunk across the centre, a fence, a road) before trying to blur it away.
- **Take in some shade** when the span of light and dark falls short: a darker band of leaves, the gaps between
  stems, the ground under a field.

## Keep one

Judge each take on the blurred sheet with the blur you planned, then on its ground's tones line and span
(soft-focus-bare.md step 3), never sharp: the sheet never shows it sharp, so generated-pictures.md's count is read on
the ground at full size. The look's own tells in a take:

- **Its own blur or grain:** motion streaks, a soft background, bokeh, haze or film grain. Make it again without
  those words: the blur and the grain are `bare.py`'s.
- **No darks,** a span short of 0.42 on leaves, a field or flowers: make it again with the darkest part named, as
  above, or crop to take in shade.
- **An ultramarine or violet sky, or lime greens:** make it again with the colour's hex.
- **Small, scattered clouds under a lens,** which average to one tone: make it again with one or two big masses
  named, or sweep instead.
- **The sun, or glints of it through dark leaves,** which a lens turns into discs: make it again, or sweep instead.
- **A pale middle,** lighter than L 0.70 under the line: crop so the middle falls on shade or deeper sky, or make it
  again with the middle named.
- **Refused 3 times, no image model or no credit:** the fallback.
- **What a later run checks** (10 Dec: the move is untested by critics). Until 10 Dec this way, like the screened
  one, never used a generated photograph; the screened way's reason was "the look is a real photograph's light"
  (5 Dec). In this way's blind rounds on 6 and 7 Dec, critics called both control pieces' model-made pictures
  generated: a glow the model made ("a rendered sprout with a yellow glow around its edge, not a photograph") and a
  sweep it made, smeared again in code ("a uniform sideways smear with no subject or depth"). They also called real
  photographs generated where the blur left no structure ("a procedural blob field", "a sky with no structure",
  7 Dec): the tell is a ground with no structure, whatever its source. So the model makes only the sharp photograph.

Copy the take you keep to `pic/<name>.png` and record it as generated-pictures.md, "Record it", says.

## When it fails

| On `pic/ground-330.jpg` you see | Because | Do |
| --- | --- | --- |
| Nothing you can name: a smooth gradient | the sweep too long or the lens too wide for the crop | shorten `len` toward 0.06, or `r` toward 0.045; tighten `--box` |
| An even scatter of blobs, one tone all over | a lens on small flowers, or no shade in the crop | a sweep instead; a crop with darks in it (span 0.42 or more) |
| Soft both ways at 4x across the streaks | nothing fine across the sweep | a photograph with sunlit leaves or thin branches, or a shorter sweep |
| A sharp ghost of a trunk or branch | the held start too long | `pause` 0.08, never over 0.15 |
| Mean L under 0.47, or over 55% dark | a shaded or dusk photograph | `--gain 1.15` to `1.4`, or a brighter photograph |
| Mean L over 0.77 | pale flowers in full sun | `--gain 0.85` to `1.0` |
| Round discs | point lights through a lens | another photograph, or a sweep instead of the lens |
| Smudged clouds | a zoom on a plain sky | a lens on that sky, or a zoom on flowers or leaves |

## The dark ground

The photograph for soft-focus-bare.md's dark ground: the last light after sunset in nature, looking into it, which
a wide lens turns into a warm glow against near-black and one cool hue. Its numbers are step 3's "Dark ground" lines,
read off the tones line that `--dark` prints.

- **Large plain areas of light and shade, and no small detail:** the lens (`r` 0.05 to 0.065) keeps nothing smaller
  than about a tenth of the width, so the photograph's big masses are the ground's whole structure.
- **Name the dark mass and the corner it fills, to the frame's edge.** Why: asked for a dark hillside "in the top right
  quarter", the model drew it as a thin band under a brown sky, and the grounds came back at 4 to 5% near-black
  (the original: 20%); with the hillside rising from the right edge and filling the top right quarter up to the top
  edge, the next three came back at 12 to 16%.
- **Name each colour with its hex,** as the daylight request does: the glow, the brown where it meets the dark, the
  near-black, the cool water and its pale band.
- **No point of light:** no sun's disc, stars, lamps, boats' lights or glints, which a lens turns into round discs.
- **Never ask for blur, haze, a glow effect or grain:** `bare.py` makes them. The glow is the sky's own.

The request, the words all three of the test's second takes passed with on 12 Dec 2026 (with `--lens r=0.05 --sat
1.2 --dark`); untested by critics. Keep its shape and change the subject's details only:

> An unretouched colour photograph of nature just after sunset, from the shore of a still lake, running past all four
> edges of the frame. A steep, dark wooded hillside rises from the right edge and fills the top right quarter of the
> frame up to the top edge, near-black (#15161B) but never pure black. To its left, the last afterglow low in the sky
> fills the left third of the frame, a deep saturated orange (#E07020) brightest at the left edge, falling to a dark
> warm brown (#3A2A20) where it meets the hill. The lower half is the lake: a muted dark teal-green (#41594C) on the
> right, the glow's orange reflection on the left, and one pale tan band of reflected sky (#B8A27A) curving across it.
> Large plain areas of light and shade, with no small detail. Taken at eye level with a 35 mm lens at f/8, so
> everything is sharp to the corners. No sun disc, no stars, no lights, no people, animals, buildings, roads or boats.
> No grain, blur, haze, lens flare or vignette. No text, numbers, logos or watermarks anywhere.

Other subjects that keep the same masses: a ridge of dark pines against the afterglow over a field going blue-green,
or a dark headland against the last light over the sea. Untested: check each on the blurred sheet with the lens you
will use, then on its tones line.

| On the dark ground's tones line | Because | Do |
| --- | --- | --- |
| Near-black under 10% | the dark mass came back as a band | make it again with the mass and its corner named, as above |
| The warm light under 30%, or chroma short | the glow too small or too grey | `--sat 1.2`; else crop toward the glow's side |
| The cool hue under 5% | the crop cut the water away | widen `--box` toward it |

No image model, no credit, or the request refused on 3 tries: find the photograph on Commons as this page did before
the model made it, choose it on the blurred sheet and crop it as above, and say why in the line that delivers the
piece.

```
Did they give a photograph of their own (their orchard, their trail, the sky over their studio)?
├── Yes → use it, whatever its sharpness. Record it in pic/sources.json as theirs.
└── No  → Wikimedia Commons through the kit, public domain or CC0 only: five or six candidates into work/.
```

```bash
node <kit>/print.mjs source search commons 'birch sun Unsplash' --limit 24      # two words and "Unsplash"
node <kit>/print.mjs source get commons <id> --out <dir>/work                   # the file and its record
```

- **Two words and "Unsplash".** Commons' search matches every word, so four-word queries return a handful of hits;
  its Unsplash uploads are photographs and mostly CC0, while a bare `incategory:"CC-Zero"` search returned paintings
  and scans for these subjects, and without "Unsplash" most hits were CC BY-SA. Read each record's licence and keep
  only CC0 or public domain. The kit spaces its calls 6.5 s apart: never retry in a loop, and fetch five or six over
  two or three commands, as one can outrun a command's time limit.
- **Five or six candidates, not three.** Why: three were too few to find one that passed every test above.
- The photograph you keep goes in `pic/`, its record in `pic/sources.json`.
- **Never two photographs joined.** With nothing they own and nothing free that fits, say so in one line and ask for
  one.
