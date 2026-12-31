# Hard tech: the picture

The image model makes this look's picture.

One picture of one machine, turned into an X-ray: neutral white on true black, one safety orange where a joint is
lit. Read this at step 2 of [hard-tech.md](hard-tech.md). The tool is `<style>/xray.py` (python3 with Pillow and
NumPy; `<style>` is the skill's `style/hard-tech/` folder), and every position it takes is a fraction of the picture,
read off `node <kit>/print.mjs grid <picture>`.

**Contents:** What the picture must be · Where it comes from · Who makes what · The request · The orange sheet's
photograph · Turn it into the X-ray · Keep one · How to tell it worked · The fallback

## What the picture must be

- **One mechanism doing one named job, filling the frame:** a leg from hip to ankle, a hand with its forearm, one
  actuator with its mount. It runs off one edge of the frame or fills it top to bottom.
- **Never a whole humanoid in a pose.** Why: critics called the translucent figure "the stock glass robot look";
  what reads as engineering is a part shown the way its drawing shows it.
- **A machine's parts, and only those:** actuators, drives, bearings, cable runs, bolts. No toes, nails, eyes or
  face unless the machine has them.
- **The same count on every limb:** three lit joints on each finger, one knee on each leg.
- **True black round it,** or a plain backdrop that `xray.py` can take to black.
- 1,500 px or more on its long side: the sheet shows it up to 0.72 of its width, at 2x.

## Where it comes from

```
Does the person have a picture of the machine?
├── A render or a CAD view on a dark ground            → xray --from render
├── A drawing, a patent sheet, a CAD screenshot on a   → xray --from drawing
│   light ground
├── A product photograph on a plain backdrop           → for a NAME or DIAGRAM sheet: xray --from photo;
│                                                         for the ORANGE sheet: xray.py backdrop (below)
└── None
    ├── this session has an image model                → a generated X-ray, by generated-pictures.md and the
    │                                                    request below
    └── no image model, no credit, or the request      → The fallback, at the end of this page
        refused on 3 tries
```

Their own picture always wins over a generated one, even a plain one: the X-ray is made in code either way.
Record the picture in `pic/sources.json` as theirs, as the collection's record, or as generated. The model before a
public-domain drawing is untested until a run uses it.

## Who makes what

- **The model makes the machine, seen through:** one mechanism as an X-ray render, its parts inside by name, its
  framing, and a glow at the one or two joints the sheet names; for the ORANGE sheet, the part's studio photograph on
  safety orange. Why the model makes the seeing-through: the set's machines are renders seen through, and from a
  photograph `xray.py` gives only a product's edges over a dim body. The look's sheets, made from a model's renders,
  were ranked second of ten at phone size, above the originals (3 Dec).
- **`xray.py` makes everything done to it:** `xray` (every warm glow turned to the one orange, every other colour
  taken out, the blacks crushed, the edges faded), `glows`, `dim` and `glow` (which joints stay lit, and how
  brightly), the repairs under Keep one (`fade`, `cap`, `patch`, `flip`), and `backdrop` (the orange sheet's exact
  orange).

## The request

[generated-pictures.md](generated-pictures.md) says when a picture may be generated, how any request is worded,
what to count before keeping one, and how it is recorded. This look's request, in this order:

1. **The mechanism and its job:** "the right leg of a walking load carrier, from hip mount to ankle, mid-stride".
   One mechanism. Never "a robot", "a humanoid" or "an android".
2. **What is inside, by name:** "a harmonic drive at the knee, the motor's stator behind it, a crossed-roller
   bearing, two cable runs down the shin, bolts at the flanges". Why by name: named parts come back as machinery;
   "detailed internals" comes back as decoration.
3. **The treatment:** "X-ray style render, translucent white glass-like shells revealing the parts inside, white on
   a pure black background like a radiograph".
4. **The glow:** "the knee joint glowing orange from within, the only colour in the picture". Name the one or two
   joints the sheet is about; the rest are put out in code if they come back lit.
5. **The framing:** "the mechanism fills the frame from top to bottom, front three-quarter view, black margin on
   both sides".
6. **The refusals:** "no feet with toes, no fingers unless it is a hand, no face, no lens, no text, numbers, logos
   or watermarks anywhere".

Ask for the sheet's shape at the model's largest size. For a set, ask once for the whole mechanism and crop each sheet's
part from that one picture. Why: two sheets made from two requests showed two different machines under one name.

## The orange sheet's photograph

A studio product photograph of ONE part, matte black, on a seamless orange backdrop, the part standing with room
above and below: theirs, or generated by the same rules, from this request (untested until a run uses it):

> A studio product photograph of <one part, by its job, and what shows on it by name>, anodised black aluminium,
> visible bolts and cables, standing upright in the middle of the frame with room above and below it, seen from the
> front three-quarter at its own height, against a seamless saturated safety-orange backdrop with even light, razor
> sharp. No text, numbers, logos or watermarks anywhere.

Then make its backdrop exactly the sheet's orange, shadows kept:

```bash
python3 <style>/xray.py backdrop work/product.jpg --out pic/product.jpg      # --orange "#ee6018" is the default
```

It is laid full bleed (`<img class="ph">` on `<print-canvas class="o" ground="#ee6018">`), so the backdrop is the
sheet and no box shows. A product that shares its backdrop's colour cannot be told from it: ask for the photograph
again on a backdrop it does not share.

## Turn it into the X-ray

Keep the untouched picture in `<dir>/work/` and write the X-ray into `<dir>/pic/`:

```bash
python3 <style>/xray.py xray work/source.jpg --out pic/machine.jpg                  # a render (the default)
python3 <style>/xray.py xray work/source.png --out pic/machine.jpg --from drawing   # lines on a light or dark ground
python3 <style>/xray.py xray work/source.jpg --out pic/machine.jpg --from photo     # a product on a plain backdrop
```

| From | What the tool does | What it needs |
| --- | --- | --- |
| `render` | Every warm pixel (a glow of any yellow, orange or red) becomes the one orange; everything else loses its colour; the blacks are crushed | White or pale shells on a dark ground. Blue shells are fine: the colour goes |
| `drawing` | Takes the colour out; a light ground is inverted, so the lines print white on black | Clean lines. Crop off a title block and any lettering first (`node <kit>/print.mjs plate <scan> --mode keep --box x,y,w,h`) |
| `photo` | The backdrop goes to black; the product becomes its edges over a dim body | An evenly lit backdrop of ONE colour the product does not share. Where the backdrop's own shadow shows as a grey smear, raise `--cut` (default 0.09) or fade that side |

- `--fade l,t,r,b` fades the picture's own edges to black (default 0.05 each), so nothing ends on a straight line.
- A drawing or a photograph comes out with no glows. Light the joints the sheet names, and only those (hard-tech.md,
  step 6): `python3 <style>/xray.py glow pic/machine.jpg --at "x,y,r"`, where `r` is the joint's own radius as a
  fraction of the picture's width. Why in code: a glow added by hand lands on the joint the number is about, at the
  strength the sheet needs; a glow asked from a model lands on every joint alike.

Then list what is lit:

```bash
python3 <style>/xray.py glows pic/machine.jpg       # each glow's centre (fractions and px), radius and strength
```

The centre it prints is the glow's hottest part, the joint's own disc, not the middle of every cable joined to
it. Rings and leaders use these numbers and no others.

## Keep one

Look at the picture at full size before any layout (generated-pictures.md, "Count before you keep"). What this look
repairs, and how:

| What you see | Repair | Why it matters |
| --- | --- | --- |
| A limb ends in feet with toes, or a hand's forearm in a solid sleeve | `xray.py fade pic/machine.jpg --side bottom --from 0.86 --to 0.91` (the two lines between which it fades to black, as fractions down the picture): the limb ends above the foot rule | Five critics named toes on a walking machine; putting out their glow alone left "the clearest AI tell in the set" |
| A round dark lens on a pale housing | `xray.py cap pic/machine.jpg --at x,y --axes ax,ay --grain x0,y0,x1,y1`: the ellipse is filled from the shell round it, with grain lifted from a plain box of the same shell | It reads as an eye, and the housing as a creature's head |
| Lettering stamped on a shell | `xray.py patch pic/machine.jpg --src x0,y0,x1,y1 --to x,y`: plain shell from beside it, copied over | It is read as garble |
| A limb with one lit joint more than its neighbours, or a glow where nothing bends (a fingertip, the bottom half of a ring) | `xray.py dim pic/machine.jpg --at "x,y,r"` puts it out | Two critics counted four joints on one finger and three on the next; a lit fingertip ran into the joint below it as one dumbbell |
| The free side for labels is the wrong side | `xray.py flip pic/machine.jpg`, then run `glows` again | Leaders must not cross the machine |
| Two halves that disagree (one foot side-on and one to camera), a hose that ends in mid-air | Crop it out of the sheet, or ask again | No repair hides it |

A repair overwrites the file in `pic/`; the source in `work/` stays as it came. Write each repair into
`pic/sources.json` beside the picture's record.

The orange sheet's part comes back taller than asked: in three takes on 10 Dec it reached within 2 to 6% of the
frame's top edge, and naming a share of the frame for the room did not move it. Keep it while no edge cuts the part.

Against a generated X-ray (a model's renders, before this page's request): critics called the glass hand and legs
"the stock glass robot look" (4 Dec), and the toes "the clearest AI tell in the set" (5 Dec).

## How to tell it worked

- At 330 px wide you can name the mechanism, and the lit joint is the first thing you see.
- Put the picture on black: no box, no haze, no straight edge where it ends.
- Everything that is not orange is grey: no blue, no yellow.
- `glows` lists only the joints the sheet names, with the same count on every limb.
- At full size: no toes, no eye, no letters, and every cable goes somewhere.

## The fallback

No image model, no credit, or the request refused on 3 tries: when the subject is a real machine with a
public-domain drawing or photograph (a patent sheet, an agency's record), find it, and the row of Where it comes from
that it fits turns it into the X-ray:

```bash
node <kit>/print.mjs source search loc|nasa|commons "<machine> drawing"
```

With none, say so in one line and ask for a picture of the machine they may use.
