# Experimental poster: the picture

The image model makes this look's picture.

The one photograph a sheet is made of: never stock, a person in part or one object close, in its own light, pushed
through one hard treatment that acts the line out. Read this at step 2 of
[experimental-poster.md](experimental-poster.md). The model makes the plain photograph from the request below.
`<style>/treat.py` frames it and makes every treatment (python3 with Pillow and NumPy; `<style>` is the skill's
`style/experimental-poster/` folder, and the tool's first lines explain every mode).

**Untested as the look's way.** Two blind rounds made every picture this way, from words only. In each, the critic
told that some pieces were copies caught all three, as it had in the round with found photographs. Ours ranked 6.67
of 11 on average in all three rounds, and neither model round beat the found one's score. A line marked
**recounted** corrects the first model round's words where a recount of the set contradicted them; the second round
made its pictures with it.

**Contents:** What the picture must be · Where it comes from · Who makes what · The request · Send it · Keep one ·
Frame it · The treatment · Repairs · How to tell it worked · The fallback

## What the picture must be

Made or found, it reads as found:

- **It acts the line out:** what the line says happens is what the photograph shows, before any treatment (on all 12
  sheets tagged in depth, the picture does what the line says). Why: a picture that would fit any line reads as a
  caption added afterwards.
- **A person in part, or one object close:** cropped through the face, turned away, from behind, blurred in motion,
  back-lit or small (35 of the set's 38 sheets with a person). Why: a whole person, plain and evenly lit, is on 3 of
  the 49, and under a filter reads as a copy.
- **Light from a source in the frame or from one side, falling off across it:** a flash at night, one window,
  backlight, flat overcast. Never even studio light or a sunset postcard. Why: every treatment pushes the light the
  photograph already has, and under even light a burn or a threshold has nothing to push.
- **An ordinary moment:** never a model's pose, a smile at the camera, a product shot, a landmark, words or a logo.
  Why: the set's pictures are moments from someone's day; a pose, a product shot or a landmark reads as stock.
- **A calm field where the words lie:** a sky, a wall, a floor, a dark, each with its own surface. Why: the line lies
  on the picture (experimental-poster.md, step 4) and needs a field it can be read on.
- **Its own texture:** its film's or sensor's grain, kept. A smooth photograph takes a treatment that prints a
  texture (a screen, a threshold), never dust or grain laid over it. Why: fine grain laid on vanishes once the piece
  is compressed for a feed, and specks "sprinkled evenly over a smooth photo" read as fake.
- **Large enough:** the crop at least 1.5 times the size it renders at (`frame` warns when it is less).

## Where it comes from

The person's own photograph comes first (generated-pictures.md, "When"). Otherwise the image model makes it from the
request below, with references only as generated-pictures.md's "How it is asked for" says, and Commons is the
fallback (the end of this page).

## Who makes what

- **The model makes the plain photograph:** the moment, the framing, the camera, the light and how far it falls off,
  the photograph's own colour, its own grain and its slightly soft focus. Why: that is what a camera gives, and the
  look keeps its texture inside the picture only (experimental-poster.md, step 6). The grain is the model's, against
  generated-pictures.md's default, because this look lays none in code.
- **`treat.py` makes everything done to it:** frame, burn, threshold, screen, map, cut, blur, pixel, wash, dust.
  Never ask the model for a burn, glow, halo, tint, duotone, colour grade, halftone, dots, threshold, silhouette,
  cut-out, blur, double exposure, collage or border. Why: a treatment baked into the photograph can't be tuned or
  removed, and the tested treatments are code.

## The request

Write it yourself, never with `treat.py photo`, whose older camera words this page replaces. One paragraph, in this
order, in plain words: never a look's, designer's or maker's name, never "poster", "design", "aesthetic",
"cinematic", "moody" or "editorial".

1. **The moment the line acts out:** who or what, doing what ordinary thing, where. A person in everyday clothes,
   caught in passing, never posing or looking at the camera, and shown in part: from behind, turned away, cut by the
   frame, small in a wide field, blurred in motion or against the light. No real person, place or landmark, and no
   brand, logo, label, words or signage: an object is plain and unbranded.
2. **The framing, in shares of the frame, from your layout:** where the subject sits and how large ("his head a
   third of the way down, right of centre, his shoulders half the frame's width"), what the edges cut, and the calm
   field where the words will lie, named as what it is. **Recounted:** name it with its own surface and nothing in
   it ("the pavement in the lower left dry, matt and dark, its tarmac grit showing, with no puddles and no
   reflections"), never "plain", "smooth", "even" or "empty" by itself: a sky has cloud or haze, a wall its plaster,
   a floor its boards or grit, a dark the film's grain. A place with no one in it may still be empty of people. Why:
   asked for "a wet path", six takes put lamp reflections where the line had to lie; asked for a wall, a sky and
   cupboards "plain, even and empty", six of the first model round's seven takes came back 61 to 69% featureless
   once compressed for a feed, smoother than any of the set's whisper sheets (26 to 59%), and the critic caught all
   three pieces on "a flat pink fill", "empty dark" and "one perfectly flat ink". Named with their surfaces, the
   second round's came back 1 to 31%, and no critic named a flat surface.
3. **The camera:** at eye level (8 of the 12 tagged originals), a normal lens (6) or a long one that flattens what is
   behind (4); low looking up (2) or high looking down (1) only when the line asks; a macro a hand's width away for
   one detail (2). Depth of field shallow on a close subject (4), deep on a wide scene (2).
4. **The light, for the treatment you chose:** one light, from the front or one side (8 of 12), from behind or inside
   the frame (2), or flat overcast (1); never even studio light, a flash on everything or a sunset. Name the darkest
   part and the lightest, and how dark: "the boards and the lake dark, a deep green-grey near charcoal; the sky pale
   grey, the only light part". Why: asked only for "flat, overcast daylight" and "cold grey choppy water", one take
   came back with no darks (its darkest 1% at L 0.45, a found photograph's 0.22), and the map printed 64% of its
   water and boards as one flat pink; with its darks named, the next came back at L 0.26 and 10%.

   | Treatment | Ask the light for |
   | --- | --- |
   | burn | **Recounted:** the light falling on the figure from the front or beside the camera (a flash at night, a lamp, a screen or a spotlight), or flat daylight on a pale figure, as on 4 of the set's 5 burned figures. The figure is the lightest thing in the frame, and the dark round it keeps its surface. Never the figure in front of the light: a backlit body goes dark, and burned white it reads as a cut-out ("a body standing in front of a fridge light should go dark") |
   | threshold, screen | one hard light from one side, a crisp edge between the lit side and the shadow; the subject much lighter or darker than the ground behind it |
   | map, tint, wash | the whole range: a named deep shadow that keeps its detail, a named part near white, the rest between |
   | cut | the figure whole wherever the cut runs, its edge clear against a ground of another lightness, nothing touching it |
   | blur, pixel | the part kept sharp or pixelled, large and plain against what is round it |

5. **The photograph.** **Recounted:** "An unretouched, ordinary photograph on fast 35 mm colour negative film,
   pushed: muted colour, coarse clumped grain over the whole frame, heaviest in the shadows and the plain areas,
   focus a little soft" (colour on 8 of 12 tagged, black-and-white film on 2); at night, "taken on a small, cheap
   digital camera at high ISO, coarse noise over the shadows". Where the treatment keeps the photograph's colour
   (burn without `--mono`, blur, pixel, wash, a hole cut in it), name its colours: greys and browns, and the sheet's
   one hue if it has one (experimental-poster.md, step 3). Why: asked for the grain "visible", the first model
   round's came back too fine to outlast a feed's compression (its darks' fine noise 0.42 at feed size, the set's
   median 1.77), and "no grit" had given away all three pieces of an earlier round.
6. **The end:** "The frame holds one photograph only. No text, numbers, logos or watermarks anywhere."

**Never harm.** Say the moment as the safe, ordinary thing it is: "a swimmer jumping off the end of a jetty into a
calm lake on a summer afternoon", "a dancer mid-leap", "someone asleep on a sofa". Never a fall or a drop from a
height, someone at an edge or over cold or deep water, hurt, ill or in tears, a weapon, blood, or a child in a bath, a
bed or swimwear. Why: the model's content check refused a man in everyday clothes "jumping off ... a pier towards
cold grey choppy water" 4 times in 7; the swimmer's jump above passed at once. The line carries the feeling, and the
treatment acts it out.

## Send it

Ask for each take at twice the box it fills on the template's canvas, in CSS px, both sides rounded up to a multiple
of 16 (the whole canvas for a box that bleeds), so `treat.py frame` takes it at `--zoom 1` and the crop stays 1.5
times the box. The model is billed by size, about $0.15 a megapixel. Make the takes generated-pictures.md's "Count
before you keep" asks for; the rounds sent one request twice at once, and a third take only when neither passed Keep
one.

- **Refused** (a content-policy answer, not billed): send the same words once more, since a refused request has
  passed on a retry; refused again, write the moment as its safe, ordinary cause and send that.
- **The model places things roughly:** a horizon asked two thirds of the way down came back at half, a cup asked left
  of centre came back right of it. Read the positions off the take you keep and fit the layout to them, never zoom
  past 1; ask again only when the subject's crop or the calm field is wrong.
- **Neither take passes Keep one:** fix the words that failed and make one more.

## Keep one

Beyond generated-pictures.md's count, look at each take whole, 780 px wide, then at full size where it counts.

- **Count** lamps and their posts, a chair's legs, fingers and their joints. Look for cloth or objects that melt into
  each other. Why: critics called pictures generated for light-streak "hands", "an outline with no body" and a
  nightstand corner "melted".
- **The field** where the words lie holds its own surface and nothing else: no reflection, highlight, pattern or
  object in it. A field with nothing in it at 780 px goes flat in the piece (**recounted**, request 2).
- **The light** is as asked: the named dark is dark, and the treatment has what it pushes (a burn its lit figure, the
  lightest thing in the frame; a threshold its hard edge; a map its whole range).
- **Not stock:** no pose, no smile at the camera, no whole, evenly lit, sharp person.

Keep the untouched take in `<dir>/work/`, copy the one you keep to `<dir>/pic/photo-<take>.png`, then frame it and
make the treatment (below). At 2x beside the untouched take, every shape in the treated picture is one a camera could
make. Record it as generated-pictures.md's "Record it" says.

## Frame it

```bash
python3 -I <style>/treat.py frame <dir>/pic/photo-<take>.png --out <dir>/pic/a.png --box <W>x<H> --focus 0.5,0.5 --zoom 1
```

`--box` is the box the picture fills on the template's canvas, in CSS px (the whole canvas when it bleeds). `--focus
x,y` is the point of the photograph to hold, as fractions of its width and height; `--zoom 1` the largest crop of that
shape (2 is half as wide); `--flip` mirrors it. It writes the crop at twice the box and prints the crop's size in the
photograph. Frame for the line: the face cut where the line needs it, the figure small in a wide field, the object
close, and the calm field kept where the words will lie.

## The treatment

```bash
python3 -I <style>/treat.py <mode> <dir>/pic/a.png --out <dir>/pic/<name>.png [options] --seed <n>
```

What the line says happens decides the mode (experimental-poster.md, step 1). The set's count is in brackets.

| What the picture does | Mode | Its settings |
| --- | --- | --- |
| Seen through, lit up, gone to light (9) | `burn`: the lights, or a figure, burned to clipped white, light spilling round it | `--matte` for a figure, else `--at` the lights; `--halo 0.035 --spill 0.8 --rest 0.8`; `--tint` the spill's colour; `--mono` the rest in grey |
| Printed, copied, stark (8) | `threshold`: one ink on paper at two levels, the edges rounded like toner | `--ink --paper --level auto --soften 0.0012 --noise 0.02`; `--invert` prints the lights |
| Printed in a screen (8) | `screen`: one ink in round dots, a mesh, or a checker over the darks | `--kind dots --cell 0.006 --angle 45 --ink --paper` |
| Felt as a colour (10) | `map`: the tones replaced by colours, darkest first | `--stops "<dark>,<hue>,<light>" --black 0.05 --white 0.95`: two stops a duotone, three a map |
| Apart, missing, left (8) | `cut`: a flat silhouette, the figure's shape cut out of the picture, or the figure alone | `--fill "#hex"`, `--hole "#hex"` or `--keep`; `--grow 0.002` |
| Vanishing, out of reach (5) | `blur`: a lens blur, one window kept sharp | `--radius 0.03`; `--window x,y,w,h`; `--grey` |
| Coming apart (3) | `pixel`: mosaic blocks on the subject only, never a grid across the sheet | `--cell 0.025 --matte` (or `--region x,y,w,h`); `--levels` |
| Remembered, faded (3) | `wash`: a washed print | `--lift 0.35 --fade 0.5 --cool` |

- **One treatment, two at most,** and a new `--seed` on every seeded mode (threshold, screen, dust), so no two
  sheets carry the same marks.
- **Burn and cut take a matte,** its box (fractions of the picture) tight round the figure, the figure filling most
  of it: a loose box gave "mitten hands". It needs about 10 GB of memory, so make one at a time. `cut --fill` and
  `--hole` harden the matte's edge and grow it, so no rim of the photographed figure shows outside the flat.

  ```bash
  uv run <kit>/fusion/matte.py <dir>/pic/a.png --out <dir>/pic/figure.png --matte <dir>/pic/matte.png --box x0,y0,x1,y1 --pull 6
  ```

- **A cut-out never stands in for its treatment:** the photograph round it is pushed too (6 of the set's 8) or has a
  strong cast (the other 2). Never a clean grey map. A burned figure spills onto what is beside it (burn's halo).
- **A burned figure keeps its form.** **Untested:** `--ghost 0.2 --clip 0.4`, the defaults, keep its folds and any
  screen laid on before the burn, and clip only part of its tones to white. At `--ghost 1` a large figure goes to one
  flat white, which critics called "a featureless blob" and "a flat mask with lumpy edges and a uniform glow".
- **`dust` is wear, never texture:** film dust and hair-thin scratches laid into the picture, never on a flat or the
  type, and never to give a smooth photograph its grain.

## Repairs

- **The hands and the head at 4x,** wherever a matte cut them: mitten fingers, or the old background's dark fringe
  left on an arm, mean a loose box. Make the matte again, tighter.
- **A found photograph comes out on its side:** the file stores its camera's turn, which treat.py does not apply.
  Turn it upright before `frame`:

  ```bash
  python3 -I -c "import sys; from PIL import Image, ImageOps; ImageOps.exif_transpose(Image.open(sys.argv[1])).save(sys.argv[2])" <in> <out>
  ```

- **A subject and its ground one grey in different colours** (blue stage light on a dark crowd, a green sprout on
  brown peat): `map` and `threshold` read the photograph's grey alone and print the two as one. Ask again with the
  subject lighter or darker than its ground, or take another treatment. Two pieces that first pulled out a colour
  channel of their own got shapes the critics called generated.
- **A figure with one very dark part** (hair, a coat): `burn --matte` sets its dark end at the figure's own darkest
  2%, so that part prints as one flat grey. Frame it out, or burn another figure.
- **`threshold --level auto` floods a dark subject and its shadow into one mass** (charcoal shoes on concrete): set
  `--level` by hand and look at the print whole.
- **`wash` has no white point:** its lights stay grey. Where they must meet a pale ground as one white
  (experimental-poster.md, step 3), take another treatment.

## How to tell it worked

- On the phone copy the picture and what was done to it carry the sheet from across a room; the words read only up
  close.
- At 2x beside the untouched take, every shape in the treated picture is one a camera could make.
- `check.py` passes the grade against the set's: the darkest 1%, the median and the chroma of the lights
  (experimental-poster.md, step 9).
- What critics still caught on the sheets made with found photographs: a dot screen "coarse and perfectly regular",
  a pink map "with no true black or paper white", called "a stock duotone", and a burned figure in "pure flat white".
  On the model's: surfaces with nothing in them ("one perfectly flat ink", "a flat pink fill", "empty dark") before
  request 2 named the field's surface; then a map of a soft overcast photograph, "an ordinary daylight photo under a
  flat magenta duotone, with a blown-out white sky"; a burned figure in a pale dressing gown, "a flat white cut-out
  with no detail inside and an even glow that lights nothing", beside a bin that "looks pasted in", called likely
  generated; and the model's grain, asked coarse and clumped, came back as a fine, regular weave.

## The fallback

No image model, no credit, or the request refused on 3 tries: find the photograph on Commons, as every sheet made
before the model did, and say why in the line that delivers the piece.

```
Does Commons have one that acts the line out?
├── Yes  → two plain words for what the frame holds, and "Unsplash":
│            node <kit>/print.mjs source thumbs commons '<words> Unsplash' --limit 24 --out <dir>/work/find-1
│            node <kit>/print.mjs source get commons <id> --out <dir>/pic      → the credit goes in pic/sources.json
└── None after six searches  → say so in one line and ask for a photograph they may use
```

- **Two plain words for what the frame holds, and "Unsplash".** Commons matches every word, so long queries come back
  empty; its Unsplash uploads are contemporary photographs, mostly CC0. Look at each `thumbs.jpg` 1200 px wide.
  Three to six searches, one at a time, each in a new folder (`find-2`, `find-3`): an empty folder means drop a word,
  never run a loop of searches.
- **CC0 or public domain only.** `thumbs` also shows files under licences `get` refuses: read the licence before you
  pick.
- Write in `<dir>/work/notes.md` why this photograph acts the line out, then frame it and treat it as above.
