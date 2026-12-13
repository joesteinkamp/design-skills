# Visible grid: the picture

The image model makes this look's picture.

One black-and-white photograph of the subject's own world, greyed back until black type and black lines read across
it, so it is a field of the grid and not a picture on it. Read this at step 3 of
[construction-grid.md](construction-grid.md). Only a title on the lines carries one (fields filled carries fragments
of one); a build or a structural plan has none.

**Contents:** What the picture must be · Where it comes from · Who makes what · The request · Keep one · Turn it grey ·
Place it · Repairs · How to tell it worked · The fallback

## What the picture must be

- **A photograph of the subject's own world,** cropped hard: part of a hall, a tower, a pier, a span. No whole
  building and no whole face. Why: a whole thing centred in a frame reads as a picture on the grid.
- **Nothing readable on it:** a sponsor's banner, a shop sign or a maker's mark is painted out (words-sets-checks.md,
  "Fiction"). Round 3's diving tower had its sponsor's banner blanked.
- Never a cut-out, and never a picture with geometry drawn on it (12 of 12).

## Where it comes from

The person's own photograph of the subject comes first (generated-pictures.md, "When"): use it, and record it in
pic/sources.json as theirs. Otherwise the image model makes it from the request below, and an open collection is the
fallback (the end of this page). This order is untested until a run uses it. When the words name one real building or
place, its photograph is the person's or the fallback's: a model's would pass for the real one.

## Who makes what

- **The model makes the plain photograph:** the part of the structure, the crop, the camera, the overcast light, its
  neutral greys and its smooth film.
- **The kit greys it back, as it does a found one:** `<print-photo mode="mono" grain="0.03">` prints it in
  `var(--photo)`, its darkest tone lifted to a mid grey and a pale sky taken to the paper (Turn it grey), and the cells
  and the grid cut it (Place it).
- **The model makes no treatment.** Why: the grey-back is a measure the grid check reads, and nothing yet shows a
  model's grey closer to the set than the kit's.

## The request

Untested until a run uses it. Fill every `<slot>` from the subject and your layout:

> A black-and-white photograph of part of <a roof, a tower, a hall, a stair, a pier or a span of the subject's world>,
> an invented one, plain and modern, with no ornament, seen close and from low at a three-quarter angle: the camera
> at chest height, a few metres from it, looking up at about 20 degrees, its face turned about 45 degrees from the
> lens, through a 35 mm lens. <It is cut hard by the frame's <bottom> and <right> edges, so no whole building shows,
> and fills about two thirds of the frame; the rest, in the <upper left>, is a plain, pale overcast sky, near white,
> with no clouds, against which its own outline is sharp | It fills the frame edge to edge, cut hard by all four
> edges, so no whole building shows, with a plain, pale overcast sky, near white, showing through it, its far parts
> paler in a light mist>. Soft overcast daylight with no hard shadows and no sun. At f/11, sharp from front to back.
> Neutral greys from a dark grey to white, no colour, no large black areas; smooth, as on medium-format film at ISO
> 50, with no visible grain. No people. No text, numbers, logos or watermarks anywhere.

- **The camera and the light, from the set's photographs:** close and low at a three-quarter angle with deep focus,
  in soft overcast light or fog (a grass roof seen along its slope, a lattice tower from below in fog), and no person
  in any title sheet's photograph. The edges that cut it are the edges the trim or the cells will cut: take them from
  your layout, and the sky's corner from where the title stands.
- **Fields filled's face,** split across two stacked fields, is outside this request: ask for an invented person,
  candid, as generated-pictures.md asks for one, in this request's light, greys and film.
- **The sky near white, the outline sharp against it.** Why: the default levels take a sky at 221 of 255 or lighter
  to the paper, so the subject's own outline is its edge inside the sheet; the four takes of 10 Dec came back at 231
  to 243.
- **Plain and modern.** Why: asked for "a glasshouse", the model gave a period one with cresting, finials and
  rosettes, where the set's photographs are of modern buildings; with "plain and modern, with no ornament" the next
  came back a bare curve of ribs and glass.

## Keep one

The look's own tells in a take, beyond generated-pictures.md's count:

- **A grey sky** (darker than about 215 of 255) prints as a grey slab behind the title. Lower `white` until it is the
  paper (Repairs); clouds or a gradient left after that, make it again.
- **A period building** (ornament, cresting, a sepia or warm cast): make it again, plain and modern.
- **A whole building, or the subject centred whole in the frame:** crop it hard in the cells, or make it again.
- **A large black area** (a deep doorway, a shadowed underside): the grey-back prints it as one flat slab of the
  photograph's ink, where type is lost. Crop it away, or make it again.
- **Lettering, a sign or a number** on a facade: paint it out (What the picture must be), or make it again.
- No round has judged a generated picture in this look: the critics who called all of ours generated or templated in
  rounds 1 to 3 (6 Dec) were looking at photographs from open collections.

## Turn it grey

```html
<div class="at pic" style="--x:1;--y:1;--w:4;--h:6"><print-photo src="pic/x.jpg" mode="mono" grain="0.03" pos="50% 50%"></print-photo></div>
```

- `mode="mono"` prints it in one ink, `var(--photo)`: `#707070` on white, `#666666` on pale grey. Its darkest tone
  measures L 0.42 to 0.61, never black (4 of the 5 originals with a photograph). Why: black type and lines must read
  across it.
- `grain="0.03"`, never the default: the default prints a film grain of about ±20 of 255, and the originals'
  photographs are smooth (a plain area σ under 1.3 of 255).
- The sheet's `<print-grain>` goes first in the sheet, under the photograph, as round 3's sheets put it; the template
  has it last, where it roughened a plain sky to σ 1.7 to 2.0.
- Neutral grey only: no sepia and no tint.

## Place it

- **In whole cells,** its straight edges on grid lines or the trim, never a drawn diagonal, running from a line off
  two or three edges of the sheet, or filling it.
- **Its sky:** either the photograph fills the sheet edge to edge, with the grid and the type over it, or its sky
  is the paper, so its edge inside the sheet is the subject's own silhouette, with its ground, water or far shore
  kept. The default levels blow a pale sky to the paper; if the sky stays grey, lower `white` until it is the paper.
- **Under the grid and the type:** the lines run over it unbroken, and the lattice is complete over its field. Where
  it meets a giant line, its subject may cover part of a letter or two (2 of 3 title sheets with a photograph).
- In fields filled, fragments of one photograph fill whole fields, one face split across two stacked fields; a
  halftone screen only there (1 of 12).

## Repairs

| What you see | Do |
| --- | --- |
| The sky prints as a grey slab behind the title | lower `white` until the sky is the paper (tones lighter than it print as paper; round 1 raised it to 1.25 and got the slab), or fill the sheet with the photograph |
| The darkest tone is under L 0.42, and type on it is lost | keep `mode="mono"` with `var(--photo)`; crop away the deepest shadow |
| Film grain on the sky | `grain="0.03"`, and `<print-grain>` first in the sheet |
| A hard rectangle with its edge between lines | move it to whole cells, or run it off the trim |
| A banner, sign or mark readable | paint it out before the photograph goes in |

## How to tell it worked

At phone size the photograph reads as a pale field the grid runs over, and every black line and letter reads across
it; at full size its plain areas are smooth, its darkest tone is a mid grey, and its edges inside the sheet are grid
lines or the subject's own outline.

## The fallback

No image model, no credit, or the request refused on 3 tries, or words that name one real building or place: find the
photograph in an open collection, the way every round found its photographs (round 3's tower is a CC0 Commons
photograph), and say why in the line that delivers the piece.

```
Does an open collection have one?
├── Yes                → node <kit>/print.mjs source search|thumbs|get <provider> ...
│                        (loc, commons, met, aic, cma, rijks, nasa, ia): an archive photograph of the kind of place,
│                        or of the place itself when the words name it, never of a named real venue passed off as
│                        the invented one; get writes its credit to pic/sources.json
└── Nothing fits       → say so in one line and ask for a photograph they may use
```

- `source get` takes only public domain and CC0: it refuses Commons files under CC BY-SA (most of the pool
  photographs round 3 found) and pictures whose rights wording it can't read (a HAER bridge survey, for one).
  Search on, or take another provider.
- The Library of Congress answers 503 and drops HTTP/2 connections at times: wait a minute and try again before
  giving up on a picture.
