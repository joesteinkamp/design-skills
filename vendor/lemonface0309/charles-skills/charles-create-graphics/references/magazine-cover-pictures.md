# Magazine cover: the photograph

The image model makes this look's picture.

The photograph a magazine cover is made from: whose it is, how it is asked for, the count before it is kept, more
frames of the same person, and the cut-out. [generated-pictures.md](generated-pictures.md) holds the rules every
generated picture shares (when, how it is asked for, the count, the record, saying so on delivery); this page adds
the cover's own. [magazine-cover.md](magazine-cover.md) sends you here at its step 3. `<style>` and `<kit>` are as
that page says.

**Contents:** What it must be · Whose face it is · Who makes what · The request · Keep one · More frames · The
cut-out · Repairs · Record it · The fallback

## What it must be

A polished studio portrait of one person (11 of the 13 covers the look was measured on): sharp, with no grain, and
never softened, since a phone adds its own softness.

- **Light:** soft and large, from the front or the front left; soft-edged shadows, darks at OKLCH L 0.15 to 0.28
  (black only under a dot screen), a catchlight in each eye, no hard shadow on the backdrop.
- **Backdrop:** plain and seamless, pale grey or white; `fit` checks it is neutral.
- **Skin:** retouched, but keeping its pores and its own depth (the set's light skin: OKLCH L 0.59 to 0.78, chroma
  0.04 to 0.08, hue 42 to 56).
- **Direction:** a fashion editorial's. A hand resting at the jaw or reaching for the lens, a look over glasses, the
  chin down with a cool direct look, the head thrown back. Never folded arms, a thinking hand on the chin or a
  salesman's smile. generated-pictures.md asks for a candid person unless the look names its pose; this look is
  posed, as 11 of its 13 covers are.

## Whose face it is

```
Whose face is it?
├── Theirs, or someone who agreed and whose photograph   → use it, colour or not: fit and treat it like any other.
│   they hand over                                          Ask for the largest file. Record it in pic/sources.json
│                                                           as theirs. More frames come from them too
├── A real person they named, with no photograph given   → say so in one line and ask for a photograph the person
│                                                           agreed to. Never generate a real person, or anyone who
│                                                           looks like one
└── Nobody's (a sample cover)                             → a person who does not exist, by the request below; with
                                                            no image model, no credit, or the request refused on 3
                                                            tries, The fallback
```

## Who makes what

- **The model makes the plain photograph, in colour:** the invented person, the pose, the crop, the camera, the
  soft light, the plain backdrop and the retouched skin, and more frames of the same person from that photograph
  (More frames).
- **cover.py makes everything done to it:** `fit` (the crop, and a backdrop's cast taken off), `treat`, `win`,
  `strip`, `cutout` on the kit's matte, `stretch` and `check`. Every treatment (black and white, the dot screen, a
  map, a blur) is made by cover.py from the photograph, never by the model. Why: a baked-in treatment can't be tuned,
  and the windows need the plain photograph in register under it.

## The request

```bash
python3 -I <style>/cover.py photo --name a --person "<who>" --pose "<the pose>" --crop face|waist|full \
  --clothes "<the styling>" [--camera eye|above] [--backdrop "pale grey"]
```

`photo` writes the request into `pic/specs.json` (GPT Image 2.6, $0.25 to $0.65, at the sheet's shape); send it with
this session's image model, and save the picture as `pic/a.png`. The light, the backdrop, the retouching and "no
grain, no blur, no text, no logos, no watermark, no border" are built in, word for word. Before you send it, add "No
text, numbers, logos or watermarks anywhere." at the end of its prompt, and of every prompt `again` writes (More
frames), so it ends as generated-pictures.md ends every request (untested until a run uses it; three takes on 10 Dec,
a chef's jacket among them, came back with no lettering). You fill four slots, in your own words, never naming a
real person, brand or magazine:

- `--person`: an age and an origin, woman or man, and their work; the face's shape, the hair's colour and cut, two
  small marks a real face has (a mole, a faint scar, freckles), and jewellery.
- `--pose`: a pose a fashion photographer would direct (above), with where the hands are and what they hold.
- `--crop`: face, waist or full; or the crop in plain words when the build needs another (the face a third of the
  frame's width, the top of the head a tenth of the frame below its top edge).
- `--clothes`: fashion styling, with at most one hint of their work.

`--camera above` is arm's length above the sitter with a wide lens, the near hand large and sharp (2 of 13 covers).
At most $1.60 a cover, its extra frames included.

An example that worked, as `photo` wrote it (GPT Image 2.6, quality high; its cover ranked second of eleven for
craft):

> A high-end editorial studio portrait from a magazine photo shoot. The sitter is invented and resembles no real
> person: 19-year-old Dutch woman with Indonesian heritage, a chess grandmaster: an oval face with a soft jaw and
> full brows, straight black hair in a blunt chin-length bob with a short fringe, a small mole on her left cheek and
> a faint scar on her chin, a thin silver ear cuff and one slim silver ring. Her right hand is raised beside her jaw,
> holding a single black chess king upright between her thumb and two fingers; her chin is down and she looks
> straight into the lens with a cool, level gaze, lips closed. From the chest up: her head, shoulders and the raised
> hand, the face about a third of the frame's width and centred, the top of her head about a tenth of the frame
> below its top edge. Camera at eye height, an 85mm lens, everything sharp from the nose to the ears. Soft light
> from a large softbox at the front left, soft-edged shadows, the shadow side about one stop darker, a soft
> catchlight in each eye, no hard shadow on the backdrop. A plain seamless pale grey studio backdrop. Styled for the
> shoot: an oversized charcoal wool blazer over a black fine-knit rollneck; the chess piece is the one hint of her
> work. Directed and styled like a fashion editorial, never a corporate or stock portrait. Retouched like a magazine
> beauty shot: smooth, even skin that still shows fine pores, natural asymmetry; real hands with five relaxed
> fingers; every sleeve, cuff and glove ending in a clear edge at the wrist, and anything held whole and shaded.
> Crisp, clean and in colour: no grain, no blur, no text, no logos, no watermark, no border.

## Keep one

Open it at full size and count, as generated-pictures.md says: hands with five fingers, and rings, earrings and
teeth whole; every cuff, glove, wrap and collar ending cleanly where it meets skin; anything held whole and shaded.
A melt at any of those got copies called generated: a cuff into a hand, a cello's pegbox into the hair, flat white
hand wraps with no folds. On a fault, crop it out of the sheet if the build allows, or ask once more under a new
name (`--name a2`), so the first is kept. One photograph a cover, counted, where generated-pictures.md makes three:
the covers that proved this guide each kept their first.

Against a generated photograph (7 Dec, round 2, whose guide this page holds): a critic ranking for craft placed all
three covers above every original and called all three generated, for poreless, airbrushed skin as well as the melts.

## More frames

Builds B and C show the same person again (6 of 13 covers). For a generated person:

```bash
python3 -I <style>/cover.py again pic/a.png --name b --now "<a new pose and crop>"
```

`again` writes an edit of your own photograph into `pic/specs.json` (an image editor, about $0.15): the same face,
hair, jewellery, clothes and backdrop in the same light, in the new pose and crop. Send it with this session's image
model and count it as above. Never `again` on a real person's photograph: ask them for more photographs instead.

## The cut-out

The kit's matte, on the FITTED photograph, one at a time (it needs about 10 GB of memory):

```bash
uv run <kit>/fusion/matte.py pic/photo.png --out pic/figure-raw.png --matte pic/matte.png --pull 6
python3 -I <style>/cover.py cutout pic/<layer>.png --matte pic/matte.png --out pic/figure.png
```

`cutout` cuts any whole-sheet layer (the photograph, its black and white, its dot screen) by the matte, in register.
It makes the matte solid from `--ceil 0.96` up (the kit's stops just short of solid, which left the person faintly
see-through) and recolours the soft edge from the person's own pixels (`--edge pull`, the default; `--edge keep` on
a dot-screen or map layer, whose edge is its own), so no pale fringe of the old backdrop shows on a dark ground or
over a title. Check the hair and the hands at full size on the cover's own ground: no pale fringe, no island of old
backdrop.

## Repairs

| What you see | Do |
| --- | --- |
| `fit` reports a cast on the backdrop | `fit --neutral`: it takes the cast off every grey |
| A head at the photograph's top edge when the build needs room above it | ask again with the top of the head a tenth of the frame below its top edge, or fit with a smaller `--zoom` |
| A pale fringe round the hair on a dark ground or a title | `cutout` with its default `--edge pull`; if it stays, run matte.py again with a larger `--pull` |
| A dot screen over a grey backdrop prints the backdrop as grey dots | untested: ask with `--backdrop white`, or screen the cut-out figure alone on paper (the set's screens sit on clean paper) |
| A held thing, cuff or wrap that melts where it meets hair, skin or cloth | crop it out of the sheet, or ask again under a new name |

## Record it

As generated-pictures.md says: each picture in `pic/sources.json` with `"generated": true`, the model, the full
request and the day; a photograph of theirs as theirs. The line that delivers the cover names every generated
picture and says the person does not exist.

## The fallback

No image model, no credit, or the request refused on 3 tries: say so in one line and ask for a photograph of
someone who agreed to the cover, the first row of Whose face it is, and make the cover from it.
