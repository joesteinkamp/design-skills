# Halftone poem: the pictures

The image model makes this look's picture.

Two pictures of one moment: the ORIGINAL, shown small and whole in the corner, and the sheet's photograph, the
ORIGINAL made again a step closer and in warmer sun. Read this at step 2 of [halftone-poem.md](halftone-poem.md). The
tool is `<style>/halftone-poem.py` (python3 with Pillow and NumPy; `<style>` is the skill's `style/halftone-poem/`
folder).

**Contents:** Where they come from · Who makes what · What each picture must be · The briefs · Repairs · How to tell
it worked · The fallback

## Where they come from

1. **Their own photograph first** (generated-pictures.md, "When"): it can be the ORIGINAL, shown whole in the corner
   as theirs, and the sheet's photograph is it made again by the image editor. One of theirs is untested: every
   ORIGINAL in the rounds that proved this look was generated.
2. **Otherwise the image model makes both,** as the originals' own were made, from the briefs below, and the line
   that delivers the piece says so. Invented people only, never a real person.
3. **No image model, no credit, or a brief refused on 3 tries:** the fallback, at the end of this page.

## Who makes what

- **The image model makes the photographs:** the ORIGINAL from words (its subject, crop, camera, daylight and
  colour), then the re-make, by an image editor given only the ORIGINAL: the same scene a step closer and re-posed,
  in warm, low sun, with the film's own fine grain. The re-make is the one place this look asks a model for light and
  film: the warm sun is the scene's own light, and the critics' tells were about the light, not a grade.
- **The tools make every treatment:** `fit` crops the re-make to the sheet and makes the inset from the whole
  ORIGINAL; the kit's `fusion/matte.py` cuts the subject out; `layers` warms the photograph a little (`--warm`),
  prints it through one soft grain (`--print`), dissolves its top into the paper through the dots (`--fade`), and
  makes the mask that puts the word behind the subject and the word's screen; the style's CSS and JS make the paper's
  grain and mottle and press the type. A brief never asks for any of them.

## What each picture must be

- **The ORIGINAL: one subject rising from the bottom edge, its top about a third of the way down,** with a plain
  background filling the frame above it (a red wall, a pale sky, bright water, a meadow's distance). Frontal or close
  in, on a normal-to-long lens, the background soft. Why: the word sits behind the subject's top, and a busy field
  above it leaves the dissolve nothing calm to fade through.
- **One strong red or green filling a large part of the frame** (a wall, the water, a field, a coat), and the subject
  in another colour. Why: the word takes its ink from the largest colour mass and must stand off the subject where
  the subject crosses it. A green found only in a cap gave the word no ink, and a red rose over a red word fused into
  one shape.
- **The sheet's photograph: the ORIGINAL made again.** The same subject and scene, one change (turned, lifted,
  re-arranged), the camera a step closer, the top still about a third of the way down with the plain background
  above. Why: every original's inset is the same scene before it was changed; two takes of one prompt came back as
  nearly the same picture, and critics called it "the inset enlarged".
- **In warm, low sun:** its lights cream (oklab b +0.02 to +0.10 in the lightest tenth below the word), its leaves and
  grass yellow-greens and olives (hue 98 to 115, chroma at most 0.125, L 0.42 to 0.61; teal water is not a green),
  its lower half averaging L 0.47 to 0.71 with at most a fifth darker than L 0.3. Why: flat noon light and acid lawn
  green were named as copies' tells; the sun is the mood. `read` measures all three.
- **In the sheet's shape,** the ORIGINAL at the image model's size nearest it, the re-make at the editor's 2K. `fit`
  refuses a crop that would run past the photograph.

## The briefs

Each asks for the plain scene in plain words, never this look's name, a poster or a layout, and ends with "No text,
numbers, logos or watermarks anywhere." (That closing line is untested until a run uses it: the rounds ended with "no
text". Two ORIGINALs and three re-makes made with it on 10 Dec came back with no text, frame or mark.)

- **The ORIGINAL** (an image model, in the sheet's shape): "A colour photograph in natural daylight; one <subject>
  rising from the bottom edge of the frame, its top about a third of the way down; a plain <background> filling the
  frame above it; one strong <red or green> filling a large part of the frame (<a wall, water, a field, a coat>), the
  <subject> in another colour; frontal, close in, normal-to-long lens, the background soft; no frame. No text,
  numbers, logos or watermarks anywhere."
- **The re-make** (an image editor, given only the ORIGINAL; about $0.15): "Make this photograph again as a second
  frame of the same moment: the same <subject>, <one change: turned, lifted, rearranged>, the camera a step closer
  so it fills more of the frame, its top still about a third of the way down and the <background> still plain above
  it. Warmer, sunnier light: low golden sun from the <side>, warm shadows, creamy highlights, the leaves and grass a
  warm yellow-green, every other colour as it was. A colour film photograph with fine film grain. <The sheet's
  shape>. No text, numbers, logos or watermarks anywhere." When the word's ink is to come from a meadow or leaves, ask
  for them "still green" instead. `python3 -I <style>/halftone-poem.py again <original.png> --prompt "<this>"` writes
  the request beside it (for Nano Banana Pro's edit model, at 2K in the template's shape); send it with this
  session's image model. A second try needs a new name (`--name sheet2`): a request whose picture exists is skipped.
- Never shade, dusk or dark water, in either.

An example of wording that worked: the ORIGINAL of a finished sheet, white cosmos before a red wall (GPT Image 2.6,
quality high). Read it for how the slots fill, not as a template to copy word for word:

> A colour photograph in natural daylight. White cosmos flowers on thin green stems rise from the bottom edge of the
> frame: a loose handful of seven or eight blooms, white petals with small yellow centres, the tallest two or three in
> the middle of the frame with their tops about a third of the way down, the others lower and to either side at
> different heights. A plain red painted wall fills the whole frame behind and above them, sunlit, one strong warm
> red, nothing else on it. Frontal and close in, normal-to-long lens, the wall soft and a little out of focus. No
> text, no frame.

## Repairs

- **The subject lands too high or too low.** Image models ignore the place asked: takes came back with the top 0.16
  to 0.41 of the way down whatever the prompt said. Move it with `fit`'s `--focus`, `--at` and `--zoom`, as `read`'s
  refit line says, before making a picture again.
- **The editor keeps the subject's top where the ORIGINAL had it.** Say it as a camera move: "the camera has tilted
  up: the top half of the frame is plain <background>". That moved it where asking for "a third of the way down" did
  not.
- **The re-make is the same picture, or crops the subject's top.** Make it again with the change spelled out.
- **The cut takes in more than the subject** (its reflection in water, a second bloom): `--box` on the cut-out.
- **A soft cut edge on dark hair over the word reads as a glow.** Make the re-make again with the hair sleek.
- **`read` finds no ink.** The strong colour is only in a small part (a cap, a scarf): make the ORIGINAL again with
  it in a large mass behind or around the subject.
- **A meadow turned yellow or gold** (`read` names an "olive" near hue 95, which is an ochre): make the re-make again
  with the meadow "still green". If `read` then calls the greens acid, raise `--warm` to 0.9 in `read` and `layers`.
- **The lights too warm** (`read` flags past b +0.105): make the re-make again with "every other colour as it was".

## How to tell it worked

`read` prints no `PROBLEM` for the light, the warmth or the greens (over teal water its greens line is a false alarm),
and names an ink. Laid side by side at phone size, the ORIGINAL and the sheet's photograph are one scene, visibly
moved closer and warmed, never the same frame.

## The fallback

No image model, no credit, or a brief refused on 3 tries: say so in one line and ask for two photographs of one
moment that they may use, the second taken a step closer. The first is the ORIGINAL and the second the sheet's
photograph (`fit <second> --original <first>`), and every step after `fit` holds. Never one photograph as both, and
never a stand-in drawn in code. (Untested until a run uses it.)
