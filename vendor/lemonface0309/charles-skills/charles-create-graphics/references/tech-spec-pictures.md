# Tech spec: the picture

The image model makes this look's picture.

The person's own picture comes first (generated-pictures.md, "When"): a drawing, a CAD view, a photograph or a render,
used as the kind it is and recorded in `pic/sources.json` as theirs.

The thing's picture and the depth behind it: a line drawing on white, a photograph of its world faded into grey, or a
photograph or render lit on black. Read this at step 3 of [tech-spec.md](tech-spec.md), with
[generated-pictures.md](generated-pictures.md) for the rules every generated picture shares. `<style>` is the skill's
`style/tech-spec/` folder, `<kit>` its `kit/` folder.

**Contents:** What the picture must be · Who makes what · The request · Keep one · A line drawing · A faded
photograph · A photograph or render on black · Repairs · How to tell it worked · The fallback: a found photograph

## What the picture must be

One kind a sheet, and it decides the ground (tech-spec.md, step 2):

```
What is there to show?
├── the object, drawn                         → white: a line drawing, one view or two (front, side, top), white on
│                                                an accent panel or ink on the white, 15 to 45% of the sheet; the same
│                                                file again at 1.5 to 3 times as its ghost
├── the subject's world (where it works,      → grey: a photograph of that world faded into the ground, tones 180 to
│   what it is made from or runs on)             235 of 255, under a giant ghost word; never the subject itself
├── the object, photographed or rendered      → dark: in a window over 25 to 50% of the sheet (25% beside a glow), cut
│                                                on a diagonal or chamfered, brackets at its corners, cropping it
└── nothing you can show (a program, a        → icons on white, or no picture: a glow rising on dark, or the accent's
    protocol)                                    own grainy field
```

- **A giant block is printed across it,** or across its ghost or glow (tech-spec.md, step 4). Type beside the
  picture in open ground was the second thing critics named.
- **The object is cropped,** by its window, a panel's edge or the sheet's edge, never whole and floating in an
  upright frame or a band. Why: critics called a crisp render in a plain frame "a product shot pasted on".
- **The subject's own photograph keeps its full range,** near-black to near-white. Only its world is faded. Why: a
  photograph of the subject squeezed into pale greys read as washed out.
- **1.6 times the CSS px it is shown at** on the sheet (the render is 2x). A generated render 1920 px wide shows
  at most 1200 CSS px wide; smaller is soft under the grain.

## Who makes what

The order (untested until a run uses it): the person's own picture, then the model's from the request below, for
every kind and for a real subject too, then a found photograph (The fallback, at the end of this page).

- **The model makes the plain picture of each kind:** the drawing's black lines on white, the world's black-and-white
  photograph in its full range, and the object's studio photograph or render on black in its own colours, each with
  its subject, view, crop and light.
- **The look's tools make everything done to it:** `lines.py` (the drawing as a mask: the white drawing on a panel
  and its pale ghost, from one file), `.faded` (the world squeezed into tones 180 to 235 round the grey ground, tuned
  with `--fade`), `.window` and `.window.lit` (the diagonal or chamfered cut, and the picture's blacks lifted to the
  ground's), `<ts-brackets>` (its corners), `<print-gradient>` (the glow) and `<print-grain>` (0.1 on the grey
  ground, 0.15 to 0.3 inside a window). Never ask the model for a fade, a grain, a glow, a blueprint's blue, a frame
  or a cut. Why: a treatment baked into the picture can't be tuned or removed, and the ghost word holds 3 to 9%
  lightness off a ground that only `--fade` can move.

## The request

One paragraph, its slots in this order, worded for the kind, and ending "No text, numbers, logos or watermarks
anywhere." (untested until a run uses it):

| Slot | A line drawing (white) | Its world (grey) | The object on black (dark) |
| --- | --- | --- | --- |
| Kind and subject | "A technical line drawing in black ink of <the object> (<its visible parts>)" | "A black-and-white photograph on medium-format film of <a structure of its world>: <its parts>". Never the subject itself | "A studio photograph of <the object> (<its visible parts>; no logo, no lettering) on pure black" |
| View and crop | "<front \| side \| top> elevation, orthographic, no perspective. The whole object in view with white space on all four sides, centred, filling 75% of the frame." | "Seen close from directly below, looking up at 60 degrees: its <steelwork> fills the right two thirds of the frame and runs off its top and right edges, and the left third is plain sky." | "A close three-quarter view from a little above: it fills the frame and runs off its bottom and right edges." |
| Light and line | "Thin uniform black lines on a pure white background; every panel seam, bolt, hinge, vent and cable drawn; no shading, no fills, no hatching." | "Hard sun from the left: the lit <steel> near white, its shadows and the gaps near black; the sky plain and even, a mid grey, with no clouds." | "One hard light from the upper left and no fill: deep blacks, crisp specular highlights along its edges, its far side falling away into black; no coloured light, no glow, no smoke." |
| Depth | none | "Sharp from front to back." | "Shallow depth of field: the nearest part sharp, the far side soft." |
| Palette and finish | "No labels, dimension lines, title block or frame." | "Neutral greys, no sepia or toning. Sharp and fine-grained, with no vignette, border or film edge." | "Its own colours: <its materials>." |

- **The subject by its visible parts, never its name or code,** a real one included: "a needle-pointed nose cone,
  sharp chines running along each side like flat blades, two cockpit canopies one behind the other". Why: the name
  and the code are the sheet's live type, and generated-pictures.md never names a real product to a model.
- **Its world reads best as one structure seen close against a plain sky** (a crane, a mast, a dish, a gantry: the
  hardware the subject works from). A room or a view seen wide faded to texture in the test below.
- **Ask at the shape the picture fills,** at the model's largest size: the sheet's for its world, the window's box
  for a picture on black, the elevation's own proportions for a drawing. The 1.6 times rule above holds on the part
  shown.

What the model did with these words (5 takes on 10 Dec: one drawing, two worlds, two on black):

- **The drawing came back dense and clean,** every seam and fastener and no text, with its rotors drawn as ellipses
  (a little perspective) and a lens filled grey. Through `lines.py` it kept 14% of its area as line, and on an accent
  panel with its ghost it read as an elevation.
- **A world seen close from below** (a port crane's lattice) faded to tones 183 to 233 round 207, the set's own
  range, and kept its shape under the ghost word. **A world seen wide** (a server hall down its aisle) faded to an
  even weave, and its vanishing point, asked left of centre, came back centred.
- **On black, an engine came back lit on every face** though asked for no fill: glossy, the product shot critics
  name. A black jet described by its parts came back as a convincing likeness with its far half lost in black, which
  left most of its window black.
- No lettering on any of the five.

## Keep one

Make three and keep one, as generated-pictures.md says, and rank them by "How to tell it worked" below. Then, for
this look:

- **A drawing slips into perspective** (wheels or rotors as ellipses): keep it while it reads as one flat view; when
  a second face shows, make it again. A sparse drawing, or grey shading on white: make it again (A line drawing,
  Repairs).
- **A world that fades to texture:** make it again closer, from below, with a plain third of sky.
- **Positions come back rough** (a vanishing point asked left of centre came centred): fit the panels and the ghost
  word to the take, or crop it.
- **A render lit on every face:** make it again with its far side named as falling into black, or crop the window
  to the lit edge.
- **A black object on black** leaves the window black: crop to the edges the light catches, or draw it on white
  instead.
- **A real subject comes back as a likeness:** its parts may be wrong in number or place. Count them against a
  photograph in its record, and print no count, size or ratio read off the picture.
- **Lettering** on the object or in its world (a placard, a screen, a hull number): crop it or make it again
  (generated-pictures.md, "Count before you keep").
- **Evidence (6 Dec):** round 5's critic called a sheet with a generated render and one with an archive photograph
  both generated, for their copy, and named a picture left as it came on each, whichever made it.

## A line drawing

Ask for it with the request's drawing words. Then make it a mask, so one file is both the white drawing and the pale
ghost:

```bash
python3 -I <style>/lines.py pic/front-raw.png --out pic/front.png --trim
```

```html
<div class="lines" style="left:600px;top:260px;width:400px;height:420px;--src:url(pic/front.png);color:var(--on-accent)"></div>
<div class="lines ghost" style="left:-120px;top:300px;width:900px;height:900px;--src:url(pic/front.png)"></div>
```

- **Dense, every seam and fastener.** A sparse drawing of a few dozen strokes reads as clip art: make it again.
- **The ghost is the same file.** Two files read as "two different machines".
- A generated drawing is a likeness, not a measured elevation: print no dimension that reads off it.

## A faded photograph

The grey sheet's ground is a photograph of the subject's world: the road a battery's car drives, the domes a
receiver listens from. The ghost word lies across it, then grain, then the panels and the type.

```html
<div class="faded" style="left:0;top:0;width:100%;height:100%"><img src="pic/world.jpg" alt="" data-bleed></div>
<print-grain amount="0.1" size="1.1"></print-grain>      <!-- after the photograph and the ghost, before the panels -->
```

- `.faded` squeezes a full-range photograph into tones 180 to 235 of 255 round the grey ground. Set `--fade` on the
  element to change the filter (its default is `grayscale(1) contrast(0.125) brightness(1.63)`): a flat photograph,
  mostly sky, comes out as one grey; give it more contrast.
- `data-bleed` tells the kit the sheet's edges cut this photograph on purpose.
- The ghost word sits 3 to 9% lightness off the ground round it, and that ground changes with the photograph:
  measure it where the word lies (over sky and over land differ), and adjust `--fade` until it holds.

## A photograph or render on black

Ask for it with the request's on-black words, plain: the grain, the glow and the cut are made in code.

An example of wording that worked, for a finished sheet's made-up headset (GPT Image 2.6, quality high). Read it
for how the object fills the request, its visible parts named in brackets, not as a template to copy word for word:

> A close three-quarter studio photograph of a virtual-reality headset seen from its lens side (two large round glass
> lenses set in a slim matte-black visor, a soft fabric face cushion, a woven head strap; no logo, no lettering) on
> pure black, one hard light from the upper left, deep blacks, crisp specular highlights, shallow depth of field.

```html
<div class="window lit" style="left:300px;top:260px;width:480px;height:760px;clip-path:polygon(40% 0,100% 0,60% 100%,0 100%)">
  <img src="pic/render.jpg" alt="">
  <print-grain amount="0.22" size="1.2"></print-grain>
</div>
<ts-brackets w="480" h="760" len="20" stroke="2" style="left:300px;top:260px"></ts-brackets>
```

- `class="window lit"` lifts the picture's blacks to the ground's tone inside the window, so no seam shows where its
  black meets the near-black sheet. Critics found that seam on a copy at once.
- Keep the glow off the window: nothing shows through the picture. Why: a rover whose darks let the glow through
  read as half dissolved.
- Grain 0.15 to 0.3 inside the window, and none outside it but the glow's own.

## Repairs

- **The model cut the object at the frame** though asked for space round it: put the cut under a panel's edge or off
  the sheet's edge, or ask once more.
- **A cut-out with transparency:** show it as an `<img>`, never `<print-photo>`, which reads transparent pixels as
  black.
- **Too few pixels:** enlarge with Lanczos and no sharpening (generated-pictures.md), or show it smaller.
- **Grey shading in a line drawing** though asked for none: `lines.py` turns it into faint tone, which holds on an
  accent panel; on white, make it again.
- **Lettering on the object, or a part it can't have:** generated-pictures.md, "Count before you keep".

## How to tell it worked

At phone size the picture reads as the thing at a glance, the ghost reads as depth and not as a second picture, and
no edge of a photograph shows as a pasted rectangle. Critics still caught copies by pictures left as they came: a
whole drawing sitting in its box, a pale flat photograph, a glossy render in a rectangle with a hard corner on the
grain. The originals crop the picture into a hard shape that a giant block crosses, and print it with grain and
contrast.

## The fallback: a found photograph

No image model, no credit, or the request refused on 3 tries:

```
What does the sheet need?
├── the object, it is real, and an agency or a       → node <kit>/print.mjs source search nasa|loc|commons
│   collection holds its photograph in the public       "<words>", then source get <provider> <id> --out <dir>/pic
│   domain                                              (the credit goes in sources.json)
├── its world, and a collection holds a photograph  → the same search, for the world
│   of it in the public domain
└── neither                                          → say so in one line and ask for a picture they may use, or
                                                        make the sheet with no picture: a glow rising on dark, or
                                                        the accent's own grainy field
```

Check what `source get` saved before using it: the Library of Congress serves a 50% JPEG when an item's master is a
JP2, whatever `--max` asks, so read its pixel size against the 1.6x rule and fetch the full file from the same
service if it falls short. Commons may refuse a burst of requests (HTTP 429): wait and ask again. Judge a photograph's
tones on the render, never on the file: some Commons PNGs declare a gamma that Chrome obeys and Pillow ignores, so
the file measures darker than it shows.
