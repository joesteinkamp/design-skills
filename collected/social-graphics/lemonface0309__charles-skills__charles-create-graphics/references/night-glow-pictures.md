# Ethereal: the pictures

The image model makes this look's picture.

The pictures an ethereal sheet is built from: a night photograph for the ground, a second scene laid over it, and
the subject that gives off the light. Read this at steps 2, 3 and 5 of [night-glow.md](night-glow.md). The tool is
`<style>/glow.py` (python3 with Pillow and NumPy; `<style>` is the skill's `style/night-glow/` folder), and every
position it takes is a fraction of the sheet, read off `node <kit>/print.mjs grid <picture>`.

**Contents:** Where they come from · Who makes what · What each picture must be · The briefs · Repairs · How to tell
it worked · The fallback

## Where they come from

1. **Their own photographs first** (generated-pictures.md, "When"): a night photograph they took can be the ground,
   and their photograph of the subject on a plain white backdrop can be cut.
2. **Otherwise the image model makes them,** at most 4 a poster, from the briefs below, and the line that delivers
   the piece says so. Original scenes and invented people only, never a real person.
3. **No image model, no credit, or a brief refused on 3 tries:** the fallback, at the end of this page.

## Who makes what

- **The image model makes the photographs:** the ground, the second scene's photographs and a cut-out subject on
  white, each with its scene, camera height, lens and light. The one light it makes is a light inside a thing,
  photographed already glowing; a false-colour map's subject it makes lit and light-clothed in the ground, and the
  grade turns that into the light.
- **glow.py makes every treatment:** `fit` crops each picture to the sheet; `grade` takes it to the ground's one hue
  or a three-hue false-colour map, and keeps a light inside a thing in its own colour; `light` cuts the subject from
  its white and burns it to a white core with a halo; `place` lays the layers, a figure ghosted upside down with
  `flip`; `spill` lets the light fall on what is near it; `bloom` glows a light past its edges; `dim` paints down a
  light that isn't the subject; `sink` sets the subject into grass, water or ash; `screen` lays the halftone dots in
  the haze; `contour` traces hairlines along the picture's tones; `wear` makes the scratches and dust; `grain` lays
  one grain over the ground; `check` measures them all.

## What each picture must be

- **The ground: a night photograph with no light source in it,** lit only by faint ambient light, deep shadows,
  nothing glowing, and a plain dark band where a ghost word would go. Why: the subject must be the only light; a
  lamp, a lit window or a wet reflection makes the light the scene's.
- **The second scene:** another photograph laid over the ground (rain, smoke, water, a sky), bands and panes of
  other photographs, or another figure ghosted dark and upside down (Love Heavy's diver), never a copy of the
  subject. At least one layer runs off an edge.
- **The subject, as a cut-out: a photograph of it, never a silhouette or a drawing.** A person, an animal or a
  thing in a lively pose, dark-clothed, on a seamless pure white backdrop, sharp to the edge, nothing else in the
  frame. Why: the cut keeps every finger, strand of hair, feather and hem, and that ragged outline is what reads as
  a body glowing; a smooth outline reads as an icon.
- **The subject, as a light inside a thing:** the thing photographed already glowing (a clock in an eye, a flower on
  fire), close up.
- **The subject, as a false-colour map:** the subject in the ground's one photograph, lit and light-clothed, the
  rest of the frame dark, so its lit side becomes the lightest band and nothing else reaches it.

## The briefs

Each brief says the scene, the camera's height, the lens and the light in plain words, never this look's name, and
ends with "no text, numbers, logos or watermarks anywhere". Ask in the sheet's shape and upscale before `fit`: a
picture as wide as the sheet's CSS width, stretched to the 2x sheet, goes soft. The grade, the grain, the glow and
the dots are made by glow.py, so a brief never asks for them (generated-pictures.md).

- **Ground:** "<the place> at night, photographed from <height> with a <lens>. Lit only by very faint ambient
  light, deep shadows, nothing glowing: no lamps, windows, streetlights or reflections. A plain dark <band> across
  <where the ghost word goes>."
- **Cut-out subject:** "A full-length studio photograph of <an invented person, animal or thing> <in a lively
  pose>, seen from <side>, the whole body in frame with space all round. Dark clothes. Shot against a seamless pure
  white studio backdrop, evenly lit, with no floor line, no shadow on the ground and nothing else in the frame.
  Sharp focus on the edges: every finger, the strands of hair and the hem crisp against the white. A real
  photograph, not an illustration."

An example of wording that worked: the ground of a false-colour map, from the one finished sheet a blind critic took
for the designer's (GPT Image 2.6, quality high, upscaled before `fit`). Read it for how the scene, the
camera's height, the lens and the light fill in, not as a template to copy word for word:

> A photograph taken at night on a bare mountain top. A walker stands with their back to the camera in the middle of
> the frame, seen from the thighs up, looking out over the land far below; both hands are clasped on top of their head
> with the elbows out wide, the way someone stands when they finally stop and take it all in. They wear a pale cream
> windbreaker, a pale cream knitted hat and a small pale canvas rucksack, with dark trousers. One soft light from
> right beside the camera falls on their back, so the hat, jacket and rucksack are bright and evenly lit; that light
> reaches nothing else. Beyond and far below them, ridge after ridge of dark mountains fades into the distance with
> thin mist lying in the valleys, under a plain dark overcast night sky. The land is lit only by faint ambient light:
> very dark, but the ridges still show detail. No moon, no stars, no town lights, no lamps, nothing else bright.
> Camera at shoulder height straight behind the walker, 35 mm lens. The top fifth of the frame is plain dark sky. No
> text.

## Repairs

After generated-pictures.md's count, in its order (crop, fade, paint, generate again):

| On the sheet you see | Because | Do |
| --- | --- | --- |
| The subject reads as an icon or clip art | it was generated as a silhouette or a drawing | generate a photograph of it on white and `light` it |
| The core grey and grainy | the subject went under the grain | keep it in pic/subject.png, over the ground; check shows 85% or more of the core at L 0.97 |
| The subject floats on the scene | nothing crosses it | `sink` it where grass, ash or water should cross it |
| Something besides the subject is lit | the ground's photograph had a light in it | generate the ground again, or crop the light out |
| The glow stops at the light's outline | one `bloom` pass, or none | bloom twice (night-glow.md, step 4) |
| The grass, water or hands beside the light stay dark | the light went on after the ground's texture, or with no `spill` | `spill` the ground from the light before `wear` and `grain` (step 4) |
| A light inside a thing puts more than 3% past L 0.85 | a big light at the full bloom | spill at 1 and both blooms at 0.8 (step 4) |
| Pinholes in pale hair, skin or a light hem | the cut took them for the white backdrop | `light --cut` 0.08 (its default is 0.1) |
| A map's subject keeps every feature | its lights spread over several tones | `grade --white` 80 to 90, so its lit side falls flat into the top band |
| Something besides the subject reaches a map's band | glints or surf as light as the subject | `glow.py dim` a box round each before `grade` |
| The hands or the ground round a light inside a thing turn warm | the grade's stops run into the light's colour | stops in the ground's hue, and `grade --light` the light's colour |
| Hands round a light read as clay: swollen fingers with no knuckles, nails or creases | the model's hands; on 6 Dec two critics named them when they called a sheet generated | generate it again; never keep them |

## How to tell it worked

`python3 -I <style>/glow.py check pic/ground.png pic/subject.png`, before the type goes on:

| Line | The look |
| --- | --- |
| lightest (L ≥ 0.85) | under 3% of a dark picture; the biggest patch is the subject, the rest specks |
| the cut-out's core | 85% or more at L 0.97, σ under 1 inside (read on the subject layer's opaque part, not its halo) |
| ground | median L 0.23 to 0.34, or about 0.68 for the one grey sheet |
| second hue | 0.15 to 17.5% of the picture (a map's band to 20%), at least 100 degrees round the hue circle from the ground's (the originals: 103 to 166), or any colour on a grey ground |
| grain | σ 5 to 10 on the flattest patches |

## The fallback

No image model, no credit, or a brief refused on 3 tries: say so in one line and ask for photographs they may use,
as "What each picture must be" asks for them: a night photograph with no light in it for the ground, and the
subject on a plain white backdrop to cut, or the thing already glowing. glow.py makes everything else from them, as
above. Never a subject drawn in code as a silhouette or a shape: it reads as an icon. (Untested until a run uses it.)
