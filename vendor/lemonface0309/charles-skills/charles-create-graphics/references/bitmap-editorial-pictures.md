# Bitmap poster: the picture

The image model makes this look's picture.

One photograph of the theme's most literal sign, printed as its own grainy tones in the tint's dark ink with a light
screen laid over its darks, as if run through a cheap copier, and big enough to be cut by the trim. Read this at
step 2 of [bitmap-editorial.md](bitmap-editorial.md). The tool is `<style>/bitmap.py` (python3 with Pillow and NumPy;
`<style>` is the skill's `style/bitmap-editorial/` folder).

**Contents:** What the picture must be · Where it comes from · Who makes what · The request · Keep one · Print it ·
Repairs · How to tell it worked · The fallback

## What the picture must be

- **The theme's most literal sign, one thing:** a phone for low battery, a sneaker for ten thousand steps, a lamp
  for a festival of lights. Never a scene that needs explaining, never a montage.
- **One that bleeds off the sheet, or one whose subject stands on its own plain ground,** so `--white` cuts it out.
  Never cut a subject out of a busy photograph by hand. Inside the sheet the main picture never shows a straight edge
  (bitmap-editorial.md, step 4).
- 1,500 px or more on its long side: the sheet may show it as wide as itself, at 2x.

## Where it comes from

The person's own photograph of the sign comes first (generated-pictures.md, "When"). Otherwise the image model makes
it from the request below, and an open collection is the fallback (the end of this page). This order is untested until
a run uses it.

## Who makes what

- **The model makes the plain photograph:** the sign, its crop, the camera, the light, its black-and-white tones and
  its film's own fine grain.
- **`bitmap.py` makes the print,** from a generated photograph as from a found one: the tint's picture ink, the levels
  that take a plain ground to bare paper (`--white`), the photocopy grain (`--grain`), the light dot screen knocked out
  of the darks (`--holes`), the scanlines (`--scan`), the black photocopy (`--method threshold`), a second picture's
  pixel dither (`--method ordered`) and a black ground cut away (`--ground dark`). `bitmap-editorial.js` lays the bloom
  over it (`<be-bloom>`), and the sheet's wear and grain over everything.
- **The model makes no treatment.** Why: a screen baked into the photograph can't be printed again, and nothing yet
  shows the model making a screen, a grain or a tint closer to the set than `bitmap.py`.

## The request

Untested until a run uses it. Fill every `<slot>` from the sign and your layout:

> A black-and-white photograph of <the sign, one thing, named plainly | an ordinary <person> caught candid in the
> middle of <what they do>, the face turned away or down, not toward the camera, real skin with pores and uneven
> tone>. It <fills about two thirds of the frame, cut by the frame's <bottom> and <right> edges, and the rest of the
> frame is <a plain, even, white sky with no horizon, clouds or ground | a plain white ground far behind it, so that no
> shadow falls on the ground> | fills the frame edge to edge, cut by all four edges>. The camera is <low, at knee
> height, looking up at about 30 degrees through a 24 mm lens | level with it and square on, through a 50 mm lens | a
> hand's width away, square on, through a macro lens>. Hard, low sunlight from the <left | right>, 30 degrees above
> the horizon: the half of it turned away from the sun in deep shadow near black, its lit edges close to white. <At
> f/11, sharp from front to back | At f/2.8, <the sign> sharp and what is behind it soft>. Neutral greys from black to
> white, no colour; the fine grain of ISO 100 film. No text, numbers, logos or watermarks anywhere.

- **The camera, from the set's four photographs:** low and looking up for a thing that stands (a spire, a rider in
  the air), level and square on for a branch or a thing held up to you (a blossom), a macro for one detail (an eye).
  The edges that cut the sign are the edges the trim will cut: take them from your layout.
- **The sky with a low camera, the plain ground with a level one.** Why: from knee height, "a plain white ground far
  behind it" came back as a sky graded from 188 to 203 of 255 over a horizon, which `--method tone` prints as a grey
  slab (13% ink at its top); "a plain, even, white sky" came back at 226 to 236, which the default levels take to bare
  paper. Round 4's phone, level and square on, came back on a plain ground once its words said "far behind it so that
  no shadow falls on the ground".
- **Half in deep shadow.** Why: "hard sunlight, 45 degrees above, deep black shadows" came back lit from the front,
  15% of the take darker than 64 of 255, and printed thin; "low, 30 degrees above the horizon, the half turned away
  in deep shadow near black" came back at 21%. The screen sits only in the darks.
- **A person, candid.** Why: asked for "a long jumper", the model gave a groomed athlete facing the lens; the candid
  words turned his face down but kept the athlete's build (Keep one).

## Keep one

The look's own tells in a take, beyond generated-pictures.md's count:

- **A grey or graded ground, a horizon, or a shadow cast on the ground** prints as a grey slab in tone. Lower
  `--white` until the ground is bare (Repairs); make it again if a horizon or a shadow is left.
- **A thin take,** under a fifth of it darker than 64 of 255 (the jumper's first take 15%, the bee's 12%), prints
  pale, and the screen has no darks to sit in. Raise `--black` and `--contrast` first (the bee's print went from 26%
  ink to 30% at `--black 0.18 --contrast 1.5`); still pale, make it again with the half in shadow named.
- **A large flat dark with nothing in it,** like round 4's blank phone screen, which the critic judging craft called
  "a dead slab": crop it smaller, or make it again.
- **A model, not a person:** a sculpted build, styled hair, a face to the lens. Both jumpers had the build. Make it
  again, or crop so the trim cuts the face.
- **Thin lines a threshold keeps** (spokes, strings, wires) each meet something at both ends: look at full size. The
  bicycle's spokes crossed its fork and missed its hub, and only full size showed it.
- On 6 Dec, round 4's critic judging craft called the sheet with the generated phone "probably generated", for "one
  perfectly even line screen" over hand and phone, and a sheet with a real photograph of 1908 the same, for its even
  dot screen.

## Print it

Keep the untouched photograph in `<dir>/work/` and write the print into `<dir>/pic/main.png`, at the 2x size of the
box it fills on the sheet (a 700 x 800 box is `--size 1400x1600`). The paper stays transparent, so the grid, the tint
shape and the second layer show through its lights.

```bash
python3 -I <style>/bitmap.py work/<photo> --out pic/main.png --size <2x box> --method tone --ink "<picture ink>" --grain 0.6 --holes 18
```

| The photograph | How it prints | Settings at 2x |
| --- | --- | --- |
| People, soft photographs | grainy tone with a light dot screen knocked out of its darks | `--method tone --holes 14 to 22` |
| A close-up | grainy tone with scanlines | `--method tone --scan 8 to 10` |
| A plant, a place | grainy tone alone | `--method tone` |
| A hard-lit object on a plain ground, on a salmon sheet | a black photocopy threshold | `--method threshold --ink "#121211"` |
| A second picture or a drawn sprite (only there) | a coarse pixel dither | `--method ordered --cell 8 to 10` |

- **The picture is the photograph's own tones in the tint's picture ink,** blotchy with grain, its darkest 1 to 5%
  at L 0.24 to 0.36 and its lights bare paper. The bitmap is a texture over that tone, never the whole picture.
  `--ink`: teal `#1A3C39`, pink `#463841`, mint `#173730`, a red sheet's picture `#1C2A2F`; black `#121211` only for
  the photocopy on a salmon sheet. Why: four of his five pictures are grainy tinted photographs; ours, built from a
  clean 45-degree dot lattice, were called "one even halftone screen".
- **Grain is always on,** `--grain 0.6 to 0.9`.
- **A subject on a black ground** (the Moon, a flame): `--ground dark`, never a negative, whose light would turn to
  ink.
- **Never `--method diffuse`, and never `dots` or `squares` as the whole picture:** critics read the diffusion dither
  as a computer's maze ("worm dither", "even, computer-made"), and a clean lattice as "one even halftone screen".
- **A second picture in grid cells** prints the same way as the main one, each cell its own crop.
- The tool prints the ink's share of the box, so a picture that came out mostly ink or mostly paper is caught before
  the page. Check at phone size that the tone, the grain and the screen all read.

## Repairs

- **`--white` cuts only a ground lighter than the subject in grey.** Where a coloured ground is as dark as the
  subject (a white shoe on a blue sky), print from the colour channel in which the ground is lightest, as round 4's
  sneaker was printed from its blue channel.
- **The picture came out mostly ink:** the ground printed grey. Lower `--white` (tones lighter than it go to paper)
  until the ground is bare.

## How to tell it worked

At feed size the sign reads in one look. At 3x the picture is a grainy, blotchy tone in the tint's ink, its darkest
tone near L 0.24 to 0.36 and its lights bare paper, with the screen laid lightly over its darks; no lattice of
identical dots shows on flat tone.

## The fallback

No image model, no credit, or the request refused on 3 tries: find the photograph in an open collection, the way this
page did before the model made it, and say why in the line that delivers the piece.

```
Does an open collection have one (public domain or CC0: met, aic, cma, commons, rijks, nasa, loc, ia)?
├── Yes
│     node <kit>/print.mjs source thumbs commons "<two or three words> haswbstatement:P275=Q6938433" --out <dir>/work
│     node <kit>/print.mjs source get commons <id> --out <dir>/pic     → the credit goes in pic/sources.json
└── None fits after two short searches     → say so in one line and ask for a photograph they may use
```

On Commons, `haswbstatement:P275=Q6938433` keeps only CC0 files; two or three plain words answer best, and long queries
come back empty.
