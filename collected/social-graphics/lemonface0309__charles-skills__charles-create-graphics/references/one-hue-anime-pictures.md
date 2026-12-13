# Duotone anime: the picture

The image model makes this look's picture.

One drawn picture of an original character, pushed through a hard cut into the sheet's inks: manga ink as one solid
ink whose hatching merges into masses, with a dot screen in the half-tones, or a cel still in hard bands from the
dark through the hue to its light. Read this at step 3 of [one-hue-anime.md](one-hue-anime.md). The tool is
`<style>/tone.py` (`python3 -I`, with Pillow and NumPy; `<style>` is the skill's `style/one-hue-anime/` folder).

**Contents:** What the picture must be · Where it comes from · Who makes what · The request · Keep one · Print it ·
Repairs · How to tell it worked · The fallback

## What the picture must be

- **Drawn, never photographed:** a manga panel in ink (11 of 18), an anime still in painted cels (6), or a pencil
  sketch (1). Of an original character, or of theirs.
- **Cropped hard:** the face or the action fills its frame, and a sheet edge, a panel edge or the title cuts the
  head, the shoulders or the limbs. At least one eye shows whenever there is a face. Never a whole figure standing
  in a scene. Why: 17 of 18 crop this way; a whole figure in a landscape is an official key visual.
- **One hard light from the side:** the shadow side of the face is one hard-edged shape, never a soft gradient, and
  prints as solid ink; lights are the stock or the tint, never white.
- **Pushed through a hard cut until its detail breaks into shapes:** 2 to 4 flat tones (the dark, the hue, the stock
  or tint, and at most one screen), never a smooth ramp. Every picture on a sheet takes the same cut, and one eye
  must still read. Why: 17 of 18 show the print; in round 1 a smooth still tinted, a face left as bare paper and a
  tidy manga page with every hatch line kept gave all 3 copies away.
- **One print in the sheet's inks,** never with a second ink laid over it in hand-cut masks (a red cross, blood),
  which in round 2 missed the drawing's lines.

## Where it comes from

```
Is there a drawing of the character they own or may use?
├── Their own (a page they inked, a cel they painted)   → scan it flat, crop it, and print it below. Record it
│                                                          in pic/sources.json as theirs
└── None
    ├── this session has an image model                → a generated picture, by generated-pictures.md and the
    │                                                    request below
    └── no image model, no credit, or the request      → The fallback, at the end of this page
        refused on 3 tries
```

Never a frame of a real series, a screenshot or a scan of a published manga, and never one given to an image model.

## Who makes what

- **The model draws the plain picture, sharp:** the original character and what they do, the crop, the angle, the
  one hard light and the shadow shape it casts, the line, the drawing's own grey tone, and a flat mid-grey backdrop
  for a cut-out.
- **`tone.py` makes everything done to it:** `cut` (the cut-out), `print` (manga ink: the hatching merged, the solid
  ink, the dot screen, the chewed edges), `grade` (a cel still's hard bands and the grain on its middle band), `grit`
  (the ground), `press` (the one grain through every ink) and `check`. The hue, the cut, the screen and the grain are
  never asked of the model. Why: a treatment drawn into the picture can't be tuned or removed, and every picture on a
  sheet takes the same cut.

## The request

[generated-pictures.md](generated-pictures.md) says when a picture may be generated, how any request is worded,
what to count before keeping one, and how it is recorded. This look's requests, in the shape of the box the picture
fills (the sheet's, or a wide panel's), ask for the plain drawing, sharp, and make the hue, the cut, the screen and
the grain in code:

- **Manga ink:** "One manga panel drawn in black ink on white paper: <who, doing what>, <crop: close on the face,
  cut at the chest>, seen from <slightly below / eye level>, one hard light from <the left>, the far side of the face
  in solid black shadow; dip-pen lines of varying weight, cross-hatching, flat grey tone areas, <the hair: solid
  black with white highlights>."
- **A cel still:** "A frame from a hand-drawn Japanese TV anime of the <late 1990s>, painted cels: <who>, <crop>,
  <angle>, one hard light from <the left>. Flat cel colours with one hard-edged shadow tone over the far side of the
  face, clean thin ink outlines of even weight."
- **For a cut-out,** add: "the whole head inside the frame with space above it, on a plain flat mid-grey backdrop".
- **End every request with:** "Sharp, no blur, no grain, no glow. No text, speech bubbles, sound effects, panel
  borders, numbers, logos, symbols or watermarks anywhere."
- Who is described in your own words: an original character, never a real series' character, a studio's design or
  a living artist's name.

An example of wording that worked: manga ink for a finished sheet, an invented boxer (GPT Image 2.6, quality
high). Read it for how the slots fill, not as a template to copy word for word:

> One manga panel drawn in black ink on white paper: a skinny sixteen-year-old boxer with wild spiky black hair and a
> sticking plaster across the bridge of his nose, shouting with his mouth wide open as he throws a straight right
> punch at the viewer, the big boxing glove foreshortened in the lower left foreground, both fierce eyes glaring over
> it, sweat on his brow; close on the face and the glove, cut at the chest, seen from slightly below, one hard light
> from the left, the far side of the face in solid black shadow; dip-pen lines of varying weight, cross-hatching, flat
> grey tone areas, the hair solid black with white highlights; the whole head inside the frame with space above it, on
> a plain flat mid-grey backdrop. Sharp, no blur, no grain, no glow. No text, speech bubbles, sound effects, panel
> borders, numbers, logos, symbols or watermarks anywhere.

## Keep one

Count fingers, eyes and ears before you keep it, as generated-pictures.md says. Then this look's own tells:

- **A whole figure in a scene, or a face too small to crop hard:** make it again, closer.
- **No eye that will still read after the cut** (the far eye lost in the shadow, the near one hidden): make it again.
- **Lettering, a speech bubble, a sound effect or a panel border:** crop it out, or make it again.
- **A crown or a shoulder cut by the picture's own frame, or a backdrop that isn't flat mid-grey,** on a figure that
  stands in front of the title: make it again (Repairs).

Against a generated picture (6 Dec, round 3, whose three pictures these requests made): a critic called all three
generated, for "photoreal render pushed through a threshold, not ink", "filter stipple, not drawn ink" and
"near-constant line weight, identical catchlights".

## Print it

Keep the untouched picture in `<dir>/work/`. When the figure stands in front of type, cut it out first: the prompt
asked for a plain flat mid-grey backdrop, and `cut` lifts it into an RGBA cut-out that `print` and `grade` keep.

```bash
python3 -I <style>/tone.py cut work/source.png --out work/fig.png --tol 0.06
```

Add `--islands 60` for gaps in the hair: it clears the enclosed pockets of backdrop between strands (check that no
grey clothing went with them). Then print it at the width it is shown x 2 (the kit renders at 2x; grain or a screen
resized afterwards changes):

```bash
# manga ink: hatching merged into solid masses, a dot screen in the half-tones, the photocopy's chewed edges
python3 -I <style>/tone.py print work/fig.png --out pic/figure.png --width <shown x 2> \
  --ink "<hex>" --fill <none|hex> --light <none|hex> --merge 3 --solid 0.40 --white 0.62 \
  --period 0.0035 --angle 45 --chew 0.5 --grain 4
# a cel still: hard bands from the dark through the hue to the light, film grain on the middle band only
python3 -I <style>/tone.py grade work/fig.png --out pic/figure.png --width <shown x 2> \
  --dark "<hex>" --hue "<hex>" --light "<hex>" --steps 3 --grain 5
```

The inks, by the sheet's ground (one-hue-anime.md, step 2):

| Ground | Manga ink (`print`) | Cel still (`grade`) |
| --- | --- | --- |
| The hue | `--ink` charcoal, `--fill none`, `--light` the tint or `none` | `--dark` charcoal, `--hue` the hue, `--light` its lights: the tint on a dark hue, the stock on a light one, never duller than the ground |
| Charcoal | `--ink` charcoal, `--fill` the hue, `--light` the tint: the whole picture in the hue | `--dark` charcoal, `--hue` the hue, `--light` the tint |
| Grey stock | `--ink` the hue, `--fill none`, `--light none`: the hue's ink on the stock | `--dark` charcoal, `--hue` the hue, `--light` the stock |

- **Manga ink:** `--merge 3` blurs the tone before the cut, so hatching and fine lines merge into solid masses and
  the shadow side of a face prints as one solid shape; the half-tones between `--solid 0.40` and `--white 0.62` are
  a dot screen of 0.23-0.43% of the sheet's width (`--period 0.0035` is a share of the sheet's rendered width,
  whatever the picture's own), at 45 degrees in 3 of 4 measured.
- **A cel still:** `--steps 3` (or 4) gives hard bands, with film grain only on the middle band.
- **The grain:** `print --grain` gives the picture the ground's own grain, so the figure's black and the ground's
  are one: `--grain 4` on grit, `--grain 1` on stock. An opaque cut-out (one with `--fill` or `--light`) takes the
  ground's own grain in its ink, fill and lights: `--grain` equal to the ground's `--sigma`.
- Every picture on one sheet goes through the same command.

## Repairs

- **A pale halo round the cut-out over a dark title:** `cut`'s `--defringe` (3 px by default) gives the rim the
  outline's colour; raise it, or set the title in a lighter ink.
- **A straight edge across the letters:** the crown or a shoulder ran off the picture's own frame. Generate again
  with the whole head inside the frame, or move the figure until that edge sits on a sheet or panel edge.
- **The cut took a white shirt or the skin with the backdrop:** the backdrop wasn't flat mid-grey. Lower `--tol`,
  or generate again with the backdrop clause.
- **A flat patch on the grit:** give `print` or `grade` the ground's own `--grain`.
- **Both eyes covered** by the title: move the figure or the title until one eye shows.

## How to tell it worked

- At phone size one eye reads, and the picture reads as ink and screen or as flat bands in the sheet's hue, not a
  painting tinted to it.
- On the pressed sheet, `tone.py check` measures the darkest ink's and the hue ink's grain at 1.5 or more at 1080 px
  wide, with no `PROBLEM`.
- Nothing in the picture is pure white, pure black, or a second hue past 5% of the sheet.

## The fallback

No image model, no credit, or the request refused on 3 tries: say so in one line and ask for a drawing they may use,
then print it as above.
