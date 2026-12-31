# Torn paper poster: the picture

The image model makes this look's picture.

The one photograph a torn paper poster is cut from: one face, close, that every piece of the collage is torn from, so
the pieces line up. Read this at step 2 of [torn-portrait.md](torn-portrait.md). The tears, the second print (one
ink, a dot screen, black and white against colour), the high-key print and the softness are made afterwards by
`<style>/tear.py`; the picture brings only its own kind of photograph.

**Contents:** Where it comes from · Who makes what · What the picture must be · The brief · Repairs · How to tell it
worked · The fallback

## Where it comes from

1. **Their own photograph first** (generated-pictures.md, "When"): a photograph the person owns or may use.
2. **Otherwise the image model makes it:** a photograph of anyone the subject invents, by the brief below, and the
   line that delivers the piece says so.
3. **An engraved face** (a book, a period piece) is still found, not made: a public-domain portrait of an unnamed
   sitter, `node <kit>/print.mjs source search met|aic|loc "portrait ..."`, then `source get` (it records the
   credit). No brief for an engraving has been tested.
4. **No image model, no credit, or a brief refused on 3 tries:** the fallback, at the end of this page.

Never a real person by name or likeness, and never a reference poster or any crop of one given to the model.

## Who makes what

- **The image model makes the photograph:** the invented person, the kind of photograph the subject would have (a
  still, a print, a shoot, a snapshot), the close crop, the angle and the moment, the light from the upper left, and
  the film's own grain and a little softness. The grain is the photograph's own because a clean, soft-lit modern
  headshot with grain laid on top read as generated (6 Dec).
- **tear.py makes every treatment:** `piece` tears or cuts each piece from that one photograph (`--shape`: a band, a
  split, a window, a tile or a scrap), with the paper's grey core along a torn edge (`--rim`), the tear's raggedness
  (`--rough`, `--wander`) and a contact shadow (`--shadow`); lays it back larger, turned or mirrored (`--place`,
  `--mirror`); and prints it high-key in black and white, one ink or its own colour graded (`--map`, `--white`,
  `--gamma`, `--black`, `--sat`), in a dot screen (`--screen`), softened (`--soft`) and grained (`--grain`). `sheet`
  makes the coloured paper a tear shows and its dust; `tone` reads the face's print.

## What the picture must be

- **The kind of photograph the subject would have,** of an invented person: a film, a still from it; a
  documentary, a print from the subject's past; fashion, music or a festival, an editorial shoot or a flash
  snapshot. Never a neutral headshot on a plain wall. Why: critics read clean, soft-lit modern portraits as
  generated in two rounds, and the set's faces are film stills, period prints, editorial shoots and flash snapshots.
- **One face, close:** head and shoulders, the face about two thirds of the frame's width, the top of the head just
  cut, so that once placed the face spans 40 to 90% of the sheet's width with its eyes at 0.25 to 0.45 of its
  height. Why: the face is the whole picture, and a strip laid back 1.4 to 2 times larger needs the eyes big in the
  frame.
- **Frontal or three-quarter, caught in a moment:** mid-word, laughing, startled, glancing sideways. Why: the eyes
  are where the break goes, and a posed, symmetrical face reads as generated (generated-pictures.md).
- **Its own light, from the upper left:** a hard key or soft window light from the upper left, or an on-camera
  flash. tear.py prints it high-key. Why: the set's faces print high-key (their lit tones at L 0.83 to 0.94), and
  the strips' contact shadows fall down.
- **Its film left in:** the film's own grain, a little softness, natural skin. tear.py prints it in black and white,
  one ink or a dot screen, or keeps a colour photograph's colour, graded.

## The brief

At the model's size nearest the sheet's shape (about $0.25 a picture from GPT Image 2.6; at most 3 tries a piece),
in these words, filled in:

> A <film still from a <decade> <genre> film | <decade> archival print | <decade> editorial fashion photograph |
> flash snapshot>, shot on <35 mm | medium-format> film, of <age, build, hair, two small real marks, clothes of the
> period>, head and shoulders, close: the face fills about two thirds of the frame's width, the top of the head just
> cut. <Frontal | three-quarter>, <a moment: mid-word, laughing, startled, glancing sideways>, <a hard key from the
> upper left | soft window light from the upper left | on-camera flash>. The film's own grain, a little softness,
> natural skin. No text, numbers, logos or watermarks anywhere.

The closing line's "anywhere" is untested until a run uses it: two takes made with it on 10 Dec, an archival print
and a film still, came back with no text or mark.

Never ask for a collage, tears or a poster: tear.py makes every treatment, and the word "poster" brings a layout
with it.

An example of wording that worked: a flash snapshot of an invented dancer for a finished sheet (GPT Image 2.6,
quality high). Read it for how the slots fill, not as a template to copy word for word:

> A 1990s flash snapshot, shot on 35 mm film, of a male dancer in his late twenties, lean, black hair cropped close
> and wet with sweat, a small scar through his right eyebrow and a narrow gap between his front teeth, a faded grey
> cotton vest of the period with its neck cut wide, head and shoulders, close: the face fills about two thirds of the
> frame's width, the top of the head just cut. Three-quarter, laughing and out of breath, glancing sideways, a hard
> key from the upper left, on-camera flash. The film's own grain, a little softness, natural skin. No text, numbers,
> logos or watermarks.

## Repairs

Check it at 780 wide, then its eyes, ears, teeth and hair in full-size crops, and count what has a count
(generated-pictures.md, "Count before you keep"). The eyes matter most: in the eye strip they are shown 1.4 to 2
times larger than anywhere else, so a lid line, a lash or an iris that is wrong at full size is wrong on the sheet.
On a fault, generate again; never keep one that reads on the phone copy.

A hard key can come back low-key: on 10 Dec a film still read 0.69 on `tone` at `--white 0.82`, and 0.83 only at
`--white 0.52 --black 0.12 --gamma 0.7`, while an archival print in soft window light read 0.86 at once. Lower
`--white` as step 3 of torn-portrait.md says, and if the face still reads under 0.83, make it again in soft window
light.

Record it in `pic/sources.json` as generated-pictures.md says.

## How to tell it worked

- Placed by tear.py, the face reads 0.83 to 0.94 on `tear.py tone` (step 8 of torn-portrait.md), and its pores and
  single hairs don't resolve at 1080 wide.
- At 780 wide it reads as a photograph from the subject's world (a still, a print, a shoot, a snapshot), not a
  portrait shot for the poster. What critics still caught on the best tested sheets: an eye strip's eyes, enlarged
  from the same photograph, soft and smeared and carrying grain the size of the base's, read as a digital
  enlargement.

## The fallback

No image model, no credit, or a brief refused on 3 tries: say so in one line and ask for a photograph they may use,
of the kind "What the picture must be" asks for. An engraved face needs no model: the search above finds it. Never
a face drawn or traced in code and called the picture. (Untested until a run uses it.)
