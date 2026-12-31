# Motion blur sports poster: the photograph

The image model makes this look's picture.

One athlete in the move, smeared by a slow shutter along one direction of travel and graded into one quiet colour
world over lifted blacks. Where the frame comes from, how it is asked for, and the moves that make it this look's
picture: the fit, the smear and the grade, with the grade's numbers. Read it at step 2 of
[sports-micrographics.md](sports-micrographics.md).

**Contents:** What the frame must be · Where it comes from · Who makes what · The request · Keep one · Fit, smear,
grade · The grade's numbers · The worlds · How to tell it worked · The fallback

`<style>` is the skill's `style/sports-micrographics/` folder. `film.py` there does every move below
(`python3 -I <style>/film.py -h`) and `check.py` measures the result; both need Pillow and NumPy and nothing else.

## What the frame must be

1. **The shutter smears the whole figure along one direction of travel,** with streaks you can see: long soft ribbons
   along the pan or the move's diagonal, the limbs dissolving into them, the ground streaking the same way. At most
   one small part reads firm: a cap, a collar, a strap or the back of the head. Never a soft haze with no streaks,
   never fine combed lines. A dark, flat figure only goes soft: ask for a thin rim of light on its edges. Why: every
   original's body moves (a see-through forearm, a hem repeated three times); a crisp athlete on streaked ground is
   another look, and one even sideways blur over body, face and ground read to a critic as a filter.
2. **No lit face, no warm-lit skin.** The face is cut off by the sheet's edge, turned away, under a cap seen from
   above, or dark in shadow (all four originals). Skin is dark, near the world's hue. White kit stays white on its lit
   side: neutral (C under 0.02) or cream (hue 80-100, C under 0.04) at L 0.77-0.93; under FORM's scrim it takes the
   hue. Why: a warm-lit, readable profile and a tint over skin and kit both gave copies away.
3. **The athlete still reads:** a darker shape on a lit ground, or the reverse, one shape you can name at 330 px wide.
   A second figure only cut by the edge.
4. **The layout's ground is in it,** asked for before the frame is made (the request, below).
5. **One colour world the scene owns,** and one second colour of the scene's that survives the grade quietly: white or
   cream kit, a yellow ball, warm skin under a cool world.
6. **Nothing lettered and nothing drawn on:** no text, numbers, sponsor boards, logos or watermarks on the kit or in
   the ground, no painted line across the middle, no border.

The camera: side-on and close on a long lens, panning with the athlete, light streaking in the pan or none; FOOT from
straight above.

## Where it comes from

```
Is there a photograph of theirs you may use?
├── Yes → use it, record it in pic/sources.json as theirs, and fit, smear and grade it below like any frame.
└── No
    ├── this session has an image model     → generate it (the request, below), and say in one line that it is
    │                                         generated. Never ask for a real person, and never pass a generated
    │                                         frame off as one.
    └── no image model, no credit, or the    → The fallback, at the end of this page
        request refused on 3 tries
```

The model before a found photograph is untested until a run uses it. Why it goes first: every frame in the five
blind rounds on 8 Dec was generated, the last round's from the request below, and the critic ranking them for craft
called each of ours made by hand or from a template, never generated (it doubted three photographs: Keep one).

## Who makes what

- **The model makes the frame:** the athlete in the move, the crop with the layout's ground, the camera and its film,
  the light, the scene's own colour world, and the slow shutter's smear itself.
- **`film.py` makes everything done to it:** `fit` (the crop to the sheet), `smear` (only a body that came back
  crisp), `grade` (the grade's numbers and the film grain) and `finish` (the type printed into it); `check.py`
  measures each.

[generated-pictures.md](generated-pictures.md)'s "When", "Count before you keep" and "Record it" hold here. Its "ask
for the plain picture, sharp" does not: this look asks the model for the slow shutter itself, and `film.py smear`
repairs only a frame that came back crisp. The model never draws a figure, a word or a mark, and `film.py grade`
makes the grade's numbers. Why the shutter is the model's: on 8 Dec a smear laid in code over a sharp frame read as
one digital streak, which cannot smear each limb along its own swing, while the model, asked in words, smeared the
body as the set's are.

## The request

In this order, at the sheet's shape:

1. "Photograph on 35mm colour negative film, a slow-shutter panning shot at 1/15 s."
2. **The moment:** the sport, the move, what each limb does, and the implement named whole ("a double-bladed kayak
   paddle").
3. **The position and lens:** side-on and close on a long lens, light streaking in the pan or none; FOOT from straight
   above.
4. **A tight crop with the layout's ground:**
   - CORNERS: "the athlete large, travelling toward the top-left corner, an arm or the implement reaching into it, the
     head out of it";
   - FOOT: "the head and reach toward the top-left corner, the legs and shadow toward the bottom right";
   - COLUMN: "a compact pose on the right two-thirds; the left third dark streaked ground, no head, hand or bright
     streak in it";
   - FORM: "large and lit, the head in the upper third, a dark ground".
5. **The face:** "turned away into shadow", "cut off by the top edge", "under a cap".
6. **The smear,** naming what streaks: "the light on the shoulders, forearms and thighs drawn into long soft ribbons
   along the travel, the ground streaking the same way".
7. **The light:** "a thin rim of light along the athlete's edges".
8. **The world in the scene's own words** ("everything in deep clay red, the shadows its darkest step") and its second
   colour ("white kit", "a yellow ball").
9. Then: "charcoal blacks, soft low contrast; plain unbranded kit; no painted line across the middle; the photograph
   runs to every edge, no border; no text, numbers, letters, logos or watermarks anywhere".

Never ask for a poster, a design or any lettering, and never give an image model anyone else's picture.

## Keep one

Make up to four and keep the frame you can name at 330 px whose limbs and hands count right. Then this look's own
tells:

- **A crisp body on streaked ground:** `film.py smear` (below); a frame smeared only as one even sideways drag, make
  it again.
- **A lit, readable face or warm-lit skin:** make it again, the face turned away, cut by the edge or under a cap.
- **Lettering, numbers, a sponsor board or a painted line across the middle:** crop it out if the layout allows, or
  make it again.
- **A second whole figure:** make it again; a second figure only cut by the edge.
- **Kit drawn as marks** (a helmet's vents as dashes): make it again.

Against a generated frame (8 Dec, rounds 3 and 4): the critic ranking for craft doubted three photographs, for a
helmet's vents drawn as dashes, a long jumper with no legs and a pole vaulter's free hand.

## Fit, smear, grade

```bash
python3 -I <style>/film.py fit work/frame.png --out pic/fit.png --focus 0.5,0.45 --zoom 1.1
python3 -I <style>/film.py smear pic/fit.png --out pic/smear.png --angle 0 --len 0.03 --across 0.1 --spin 2 \
        --hold "0.62,0.22,0.05,0.06"                        # only when the body came out crisp
python3 -I <style>/film.py grade pic/smear.png --out pic/graded.png <the world's settings>
```

- `fit` crops the frame to the template's canvas round `--focus` (fractions of the frame), or to another sheet's
  shape with `--sheet WxH` (its `<print-canvas>` size); `--zoom` crops further in, up to about 1.16.
- `smear` is the slow shutter, laid over a frame whose body came out crisp: every pixel streaks `--len` of the width
  (0.02-0.04) along `--angle` (the travel, in degrees; positive turns down to the right), `--across` (0.08-0.12)
  widens each streak into a ribbon, and `--spin` (0-4) curves the streaks round the held part; keep it 0 for a
  straight implement. `--hold "x,y,rx,ry"` keeps the one firm part round its centre (x a share of the width, y of the
  height, the radii shares of the width). A frame already smeared takes `--len 0.01-0.02`. Smear before grading: the
  grade adds the grain.
- `grade` sets the world (below) and prints `check.py`'s numbers for the photograph. Fix every PROBLEM by the grade's
  numbers, never by painting; a WARN asks you to look.

## The grade's numbers

Measured on the four originals:

| What | The originals | Why |
| --- | --- | --- |
| Darkest 1% | L 0.11-0.20; near-black (L under 0.10) on under 0.4% | a lifted floor reads as film; crushed reads as a filter |
| The darkest 2% | the world's own hue at its darkest step, C 0.003-0.021, never a second hue | cyan-black shadows under orange mids gave a copy away |
| Colour | one hue top to bottom (3 of 4); C p95 0.05-0.14; the most saturated 0.1% at C 0.16 at most | the grade is the first thing judged |
| A second colour | one the scene owns survives quietly, on a tenth of the sheet or less (3 of 4; the sage one keeps cool near-neutral darks under mint lights) | a flat one-colour frame was caught |
| A warm-against-cool split | 1 of 4, only when the scene has it, the cool a quarter of the warm or less | the teal-and-orange film look was named in every copy that used it |
| Middle and top | median L 0.23-0.42; only a glint clips | soft contrast |
| Skin | dark, near the world's hue | warm-lit skin was a tell |
| White kit, lit side | neutral C under 0.02, or cream hue 80-100 C under 0.04, at L 0.77-0.93 (under FORM's scrim it takes the hue) | never green, never dyed |
| Grain | in the mid-tones: 1.7 on a saturated ground, 3.3-3.5 on sage and warm, 4.2 under the scrim; thinner in the darks and the lights | heavy grain in the shadows and over the type gave a copy away |
| Crisp edges | under 0.65% of the photograph | the shutter smears the athlete too |

## The worlds

The world comes from the scene's own colour. Start from its settings, then move `--sat` until `check.py`'s C p95
lands; never `--sat` past 2 or `--contrast` past 1.5, which band the frame into posterized steps.

| World | Its layout | `film.py grade` |
| --- | --- | --- |
| Sage, lights in the hue | CORNERS | `--hue 165 --tint 0.03 --sat 1.7 --cap 0.105 --shadow 1.0 --grain 6` (C p95 0.05-0.07) |
| A saturated ground (clay, a red runway) | FOOT | `--sat 1.3 --cap 0.15 --white 0 --shadow 0.4 --top 0.70 --mid 0.40 --contrast 1.4 --grain 3` (C p95 0.11-0.14) |
| One amber hue (a rink, a hall under sodium lamps) | COLUMN | `--sat 0.95 --cap 0.13 --shadow 0.45 --top 0.74 --mid 0.40 --grain 6` (C p95 about 0.10; `--tint` barely moves a warm world) |
| Warm against cool | COLUMN | `--sat 1.6 --cap 0.12 --hue 208 --tint 0.03 --shadow 0.4 --cream --grain 6` (C p95 0.07-0.09) |
| A monotone, under FORM's scrim | FORM | `--mono 252 --hue 252 --tint 0.04 --keep 0.3 --cap 0.14 --mid 0.38 --top 0.80 --contrast 1.4 --sat 2 --white 1 --shadow 0.25 --grain 13` (`--keep` lets warm skin show through the blue) |

`film.py grade` thins the grain in the darks and the lights, as the originals' is; its strength follows the world
(`--grain` above).

Colours as measured: sage darks oklch(0.22 0.012 270), mint light oklch(0.90 0.051 146); amber oklch(0.48 0.084 66),
teal floor oklch(0.45 0.069 208), cream kit oklch(0.86 0.036 89); clay oklch(0.41 0.134 28), kit grey
oklch(0.77 0.012 264); midnight oklch(0.57 0.137 255) at its lightest.

## How to tell it worked

- At 330 px: the sport, one colour world, no lit face, the body in streaks you can see.
- `python3 -I <style>/check.py pic/graded.png --photo` prints no PROBLEM.
- Beside the frame as it came, the grade changed the colour's strength and the floor, never the scene's world: a red
  mat is still red, a night hall still blue.

## The fallback

No image model, no credit, or the request refused on 3 tries: a real photograph whose licence allows it. Record its
source and licence in `pic/sources.json`, and fit, smear and grade it above like any frame. With none, say so in one
line and ask for a photograph they may use.
