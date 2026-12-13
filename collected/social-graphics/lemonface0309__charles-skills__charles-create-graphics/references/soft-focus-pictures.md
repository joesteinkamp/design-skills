# Soft focus: the photograph

The image model makes this look's picture.

The one photograph a soft focus sheet is made of: what it must be, who makes what, the request, and how a take is
chosen and cropped. [soft-focus.md](soft-focus.md) step 2 sends you here; step 3 turns what you bring back into the
ground.

The person's own photograph comes first: use it, whatever its sharpness, and record it in `pic/sources.json` as
theirs (generated-pictures.md, "When"). Otherwise the model makes it from the request below, and a found photograph
is the fallback (the end of this page). This order is untested until a run uses it.

**Contents:** What it must be · Who makes what · The request · Choose on the blurred sheet · The crop · Keep one ·
When it fails · The fallback

## What it must be

The blur keeps only three things of a photograph: its colours, its big shapes and the light inside them. So it is
chosen for those, never for its sharpness or its subject's detail.

- **Flowers close up, a sky, a field, leaves or water, in colour.** Never a person, a building or a product. Why:
  out of focus a face is a smear with eyes, and a product is a brand's colour with no shape.
- **One flower colour against what is behind it,** the sky or the green (lilac on pale blue, pink on sky, hot pink
  on green). Why: the blur mixes neighbours. One flower colour stays clean against sky or leaves; two flower colours
  side by side mix to a third that nobody chose, and one colour alone blurs to a flat field.
- **Three to six big shapes,** each a tenth of the sheet or more once cropped. A meadow of small flowers blurs to
  an even speckle, which reads as a gradient.
- **Light and dark inside the shapes:** petals that turn from pale to deep. Why: a flat, clipped flower blurred to
  what a critic called "a soft-edged cog".
- **Nothing dark and thin:** stems, soil, a bee, a fence, a wire. Why: each turns to a grey smudge that reads as
  dirt on the sheet.
- **Size hardly matters.** The part you keep needs 400 px across; a phone picture is enough, and so is one of theirs
  a little out of focus already (a take is asked for sharp: "Who makes what").

## Who makes what

- **The model makes the plain photograph, sharp:** the flowers and what is behind them, where they lie in the frame,
  the camera's height and angle, the light and the colour.
- **`ground.py` makes everything done to it** (soft-focus.md step 3): the defocus, the lift (`--sat`, `--lift`,
  `--gain`), the dot screen and the contour lines it cuts from the same photograph, and the grain. `soft.css` makes
  the glass, the seat and the veil, and `soft.js` the mark. Never ask the model for blur, bokeh, soft focus, haze, a
  glow, grain, dots, lines or a colour grade.
- Why: the defocus that keeps a petal nameable is a number set for each sheet (`--blur` 0.026 to 0.035 of the
  width), and the dots and lines are cut from the photograph's own brightness, so the photograph must reach the tool
  unblurred. A blur baked into a take can't be tuned or taken out, and the model's own blur was called generated
  (Keep one).

## The request

Untested until a run uses it. Write it from "What it must be", the idea (soft-focus.md step 1) and where the headline
goes (step 4), and fill every `<slot>`:

> An unretouched colour photograph of <three to six> <one colour> <flowers>, close up, against <a pale blue sky with
> soft white cloud | fresh green leaves>. They fill the frame, each a tenth of it or more, cut by the frame's edges;
> <the plain area step 4 gives the headline: the top third | the bottom third | the left half> is plain <sky | green
> leaves in soft shade | pale petals> with nothing else in it, and <the largest bloom's heart> sits <in the third the
> idea's centre takes>, never at the centre. Taken from <flower height, looking up 20 degrees so the flowers stand
> against the sky | above, looking down 45 degrees into the blooms with the leaves behind them>, with a 50 mm lens at
> f/11, so everything is sharp from the nearest petal to the <clouds | leaves>. Mid-morning sun from the <left |
> right>: each <bloom> turns from pale <colour> where the light falls to deep <colour> where its petals curl away,
> and no part of the frame is in deep shadow. Daylight colour at 5500 K, straight from the camera: only the <colour>
> of the flowers<, the green of their leaves low in the frame> and the <blue and white of the sky | green behind
> them>; no second flower colour, nothing pure white or pure black. No bare stems, soil, insects, fences, wires,
> people or buildings. No grain, haze, glow, lens flare or vignette. No text, numbers, logos or watermarks anywhere.

- **Never the look's own words** ("soft focus", "out of focus", "blurred", "dreamy", "diffusion"). Why: asked for "a
  vintage soft-focus portrait lens ... through a diffusion filter ... a dreamy glow", the model haloed its subject,
  and critics called it generated (Keep one).
- **The camera from what is behind the flowers:** looking up for flowers on sky, looking down for flowers on leaves.
  Both came back with the backdrop round every bloom and a plain area where it was asked (10 Dec: lilac lupins on
  sky, hot pink peonies on leaves).
- **The sun from one side, and no deep shadow.** Why: both takes came back with each bloom turning from pale to
  deep, which the blur keeps as shape.
- **A field, a sky, leaves or water:** the same order and the same light, colour and closing sentences, with the big
  shapes named and sized (bands of field, clouds, sprays of leaves, each a tenth of the frame or more).
- Make three takes from the one request, at the sheet's shape (generated-pictures.md), into `<dir>/work/`.
  `ground.py` reads the photograph at 432 px across, so a take of about a megapixel is enough: a larger one buys
  only detail the blur removes.

## Choose on the blurred sheet

```bash
python3 <style>/ground.py --tries work/a.jpg work/b.jpg work/c.jpg --out work/tries.jpg
```

It writes one sheet with each candidate (the three takes, or the fallback's three found photographs) cropped to the
poster's shape and defocused, numbered in the order given. Choose there, never on the sharp frames. Why: the best
sharp photograph is rarely the best blurred one; a busy, detailed bloom wins sharp and loses blurred. A candidate
must pass, in this order:

1. **You can name what it is of,** looking only at its blurred tile.
2. **One flower colour and what is behind it,** each over a fifth of the tile.
3. **A plain area a third of the tile or more** where a headline of three lines could sit, light enough for ink or
   deep enough for white.
4. **No grey or brown smudge** anywhere in it.

If none passes, make three more from words that answer what failed (Keep one), or in the fallback search again with
other words, before loosening a test. If two pass, keep the one whose plain area is on the side the idea needs
(soft-focus.md, step 1: the lines' centre takes the other side).

## The crop

`--box x,y,w,h` is the part of the photograph the sheet uses, as fractions of the photograph;
`node <kit>/print.mjs grid pic/<name>.jpg` prints a labelled grid to read them off. The tool then takes the sheet's
shape (its `--size`) from the middle of the box.

- **Tight on the flower:** each petal, cloud or band of field a tenth of the sheet or more. A box 40 to 45% of a
  landscape photograph's width is usual. A take made from the request is framed already: leave `--box` out, or
  tighten it only to fix what the model placed roughly.
- **Crop out what would smudge** (a stem, the soil line, a neighbour's dark leaf) before trying to blur it away.
- **Keep the horizon or the flower's heart off the sheet's centre,** unless the idea puts the lines' centre there.
- `--flip` mirrors the photograph when the plain area is on the wrong side; `--rot 90` turns one that was taken
  sideways. Never flip a place a viewer could recognise.
- Run `--tries` again with `--box` to see the crop blurred before making the ground.

## Keep one

Judge each take blurred, never sharp: the sheet never shows it sharp, so generated-pictures.md's count is read on the
ground at full size. The look's own tells in a take:

- **Its own blur, bokeh, haze, glow or grain:** make it again, without those words. The defocus and the grain are
  `ground.py`'s.
- **A meadow of small flowers, or more than six blooms:** an even speckle once blurred, which reads as a gradient.
  Make it again with three to six named, each a tenth of the frame.
- **A flat, front-lit bloom:** "a soft-edged cog" once blurred. Make it again with the sun from one side.
- **Two flower colours side by side, or something dark and thin** (stems, soil, an insect, a wire): crop it out;
  where it runs through the frame, make it again.
- **Heavy colour.** A take's flowers can come back more saturated than the set: a hot pink came back at a mean chroma
  of 0.148 on the ground, over the set's 0.042 to 0.127, and asking for its colour "as a neutral camera profile
  records it, with no added saturation, vibrance or contrast" left it at 0.148. Set the lift at the quiet end of
  `ground.py`'s ranges, `--sat 1.0 --lift 0.1 --gain 1.04`, which brought it to 0.121.
- **No plain area, or one on the wrong side:** `--flip` where the flowers allow it; otherwise make it again with the
  plain area named.
- **Refused 3 times, no image model or no credit:** the fallback.
- **What a later run checks** (10 Dec: the move is untested by critics). Until 10 Dec this page never allowed a
  generated photograph: "the look is a real photograph's light; a generated flower blurred is the computed gradient
  this look exists to avoid" (5 Dec, written after the 3 Dec blind test, which judged real photographs only). In the
  bare way's blind rounds on 6 and 7 Dec, critics called both control pieces' model-made pictures generated: the
  model's own soft-focus glow ("a rendered sprout with a yellow glow around its edge, not a photograph") and its own
  slow-shutter sweep, smeared again in code ("a uniform sideways smear with no subject or depth"). So the model makes
  only the sharp photograph.

Copy the take you keep to `pic/<name>.png` and record it as generated-pictures.md, "Record it", says.

## When it fails

| On `pic/ground-330.jpg` you see | Because | Do |
| --- | --- | --- |
| A smooth gradient: nothing can be named | the box is too loose, or the blur too wide | tighten `--box` until a petal is a tenth of the sheet; `--blur 0.026` |
| A "soft-edged cog": one flat rosette | the flower has no tone inside its petals | another photograph, lit from the side |
| Grey or brown patches | stems, soil or an insect inside the box | crop them out; if they are everywhere, another photograph |
| Colour that looks heavy or dull | the photograph was underexposed | `--lift 0.1 --gain 1.1`; `--wb r,g,b` to take a cast off |
| The dots show no shapes | the photograph is one brightness all over | `--dots floor=0.1`, or keep the dots to a band (`vfrom` to `vgone`) |

## The fallback

No image model, no credit, or the request refused on 3 tries: find the photograph as this page did before the model
made it, choose it on the blurred sheet and crop it as above, and say why in the line that delivers the piece.

```
Did they give a photograph of their own (their farm, their garden, their street's trees)?
├── Yes → use it, whatever its sharpness. Record it in pic/sources.json as theirs.
└── No  → Wikimedia Commons through the kit, public domain or CC0 only. Three candidates into work/.
```

```bash
node <kit>/print.mjs source search commons 'pink dahlia incategory:"CC-Zero"' --limit 24      # CC0 files only
node <kit>/print.mjs source search commons 'lupine meadow hastemplate:"PD-USGov-NPS"'         # US National Park Service: public domain
node <kit>/print.mjs source thumbs commons 'tulip field incategory:"CC-Zero"' --out <dir>/work/thumbs   # a contact sheet to look at
node <kit>/print.mjs source get commons <id> --out <dir>/work     # work/commons-<id>.jpg and its record in work/sources.json
```

- **Put the licence in the search.** `incategory:"CC-Zero"` and `hastemplate:"PD-USGov-NPS"` return only files
  `source get` will take. Why: most flower photographs on Commons are CC BY-SA, which `get` refuses, and a plain
  search spends its results on them.
- Search the flower and the setting ("tulip field", "poppy meadow", "magnolia sky"), then the colour ("pink
  dahlia"). The kit spaces its calls to Commons 6.5 s apart: a search takes a few seconds, never retry in a loop.
- Move the photograph you keep to `pic/` and its record from `work/sources.json` to `pic/sources.json`. A photograph
  from anywhere else is recorded by hand in the same shape: `file`, `title`, `maker`, `date`, `collection`, `url`
  (the page, not the file), `licence` in the site's own words, `fetched`. Never a picture whose page states no
  licence.
- **Never two photographs joined.** With nothing they own and nothing free that fits, say so in one line and ask for
  a photograph.
