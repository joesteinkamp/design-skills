# The photographs (editorial brutalism)

The image model makes this look's picture.

The person's own photographs of the subject still come first (generated-pictures.md, "When"): the same keeping,
preparing and record as any picture, recorded as theirs.

Every picture on an editorial brutalism sheet is a black-and-white photograph of people or things seen close: a face,
hands, a figure, a machine, one object, caught in the act. The model makes each one from the request below, and an
open archive, where the round that tested these pictures found all of them, is the fallback (untested until a run
uses it).

**Contents:** Who makes what · The request · Keep one · Preparing · The record · The fallback: an open archive

## Who makes what

- **The model makes the plain photograph:** its subject and moment, the crop, the camera, the light, its
  black-and-white tones and its film's own grain, which the request names only by the film's speed. Each photograph
  the sheet shows is its own request, asked at the shape of the block that shows it whole (for an `<eb-window>`, the
  box round its blocks) and the model's largest size.
- **`editorial-blocks.js` makes every treatment, as on any photograph:** the one ink (mode mono, in the sheet's black
  or one accent), the tone (`black`, `white`, `contrast`, and `bright` to bleach a photograph under type), the fine
  clumped grain (`grain`, `size`), the negative (`invert`), the crop into its block (`pos`, `zoom`), one photograph
  through several blocks (`<eb-window>`), and the block check's lines on tone, enlargement and mode. Ask the model for
  none of them. Why: on five takes made from the request alone (10 Dec), measured as the set was, the model's own
  grain was faint (σ 1.5 to 2.1 of 255 where a plain patch allowed a reading, against the set's 2 to 7), and the
  surface over it landed where it lands on an archive photograph: σ 3.3 to 4.7 with clumping r 0.39 to 0.61, inside
  the set's 0.3 to 0.8.

## The request (untested until a run uses it)

One request a picture, every `<slot>` filled from the piece's idea and its block:

> A black-and-white photograph taken in <the subject's decade: the 1950s to the 1980s for a trade, an instrument, a
> hall or an audience; the 2010s for a night or a show of today> by a press photographer on <100-speed in daylight |
> 400-speed indoors or at night> 35 mm black-and-white film with a <50 mm | 35 mm, for a machine seen close and low>
> lens: <who or what, doing what ordinary thing, where; each person by an age, a build and one plain feature>, caught
> in the middle of it, nobody posing or looking at the camera. The frame is <close | medium>: <what fills it, and
> which edges cut it>. The camera is <at eye level | above, looking down at 45 degrees | low, looking up>, <0.7 to 3>
> metres from <the subject>, at 1/250 second; <the subject> is sharp and what lies <1 to 3> metres behind it is a
> little out of focus. The light is <one light: daylight from the left or the right, with clear shadows | one flash on
> the camera, its shadows close behind | the room's own lamps overhead | a stage light from above>. The tones run the
> film's whole range in neutral greys with no tint: <the darkest thing> nearly black with its detail kept; <a pale
> surface in full light (a wall, a shirt, the sky), about a tenth of the frame, along the edge that will meet a black
> block or the dark ground> white; the rest every grey between. Real <skin with pores, creases and uneven tone |
> surfaces with scratches, dust and wear>. The frame holds one photograph only, with no border. No text, numbers,
> logos or watermarks anywhere.

- **What it shows:** people or things at close or medium range (12 of 12), each picture a different shot: one subject
  through several blocks (7 of 12) or many pictures of one kind (5), as the subject decides. A subject of today shows
  its world: its crowd, the hands at work, its things or its room, as the set's club nights do.
- **Each person by an age, a build and one plain feature, in a moment** (a laugh, a turn toward someone). Why: asked
  for "a young man" with his "head tipped back", the model made a model's face in a stock pose; asked for a heavy-set
  man in his late thirties with a short beard, "caught mid-laugh as he turns toward the friend beside him", among
  "dancers of different ages and builds with ordinary faces", it made a snapshot (10 Dec).
- **The camera is the set's:** press and documentary frames, frozen, at eye level with a normal lens for people;
  above for hands or a thing on a table; close and low with a wider lens for a machine.
- **The pale edge:** a photograph that meets a black block or the dark ground is light or mid-grey along that edge
  (the set's dark sheets, 3 of 3). Named in the request, that edge came back light or mid-grey in 5 of 5 takes,
  though never as white as paper (Preparing).

## Keep one

After generated-pictures.md's count, look at each take at the phone's size, then crop it at full size. The evidence
this page must answer: in the blind rounds (6 and 7 Dec 2026) critics called every generated picture synthetic or
stock, and in round 4, made with archive photographs only, none was.

- **A model's face, a stock pose, or a still sitter in soft window light** (rounds 2 and 4; a test take, 10 Dec):
  make it again, with an age, a build, one plain feature and a moment.
- **One invented person in several takes** (the same face, hair and light, called "a repeated synthetic sitter" and
  "one smooth-skinned model shown four times"): keep one take and carry it through several blocks with
  `<eb-window>`, or once more at twice the scale or as a negative.
- **Hands gone smooth or fused on what they hold** ("waxy mitten hands on the mixer", round 3; fused fingers, round
  1): crop to what they hold, or make it again.
- **A machine or a desk drawn generic:** identical knobs in even rows, scale marks that are almost figures, a part no
  such thing has ("generic knob-grid decks", round 3; a test take's mixing desk, with a dial on a fader cap, 10 Dec):
  crop to one hand and two or three controls, or, for the whole machine, the fallback.
- **The wrong count on an instrument or a tool** (a test take's cello had five strings): make it again.
- **Lights still under L 0.85 after Preparing's first line:** the take has no pale surface in full light; make it
  again with one named.

## Preparing

Every `<print-photo>` takes the set's surface from `editorial-blocks.js` unless its tag sets an attribute itself:
mode mono, one black ink, contrast 1, `black="-0.06"`, `white="1.06"`, fine grain (`grain="0.35"`, `size="1.1"`),
measured on the originals at 1414 px wide: darkest 5% at L 0.10 to 0.28, lightest 5% at 0.85 or above, grain σ 2 to
7 of 255 with clumping r 0.3 to 0.8.

- **A generated picture takes `white="0.85"` and `black="0.02"` from the start.** Why: the model's lights stop
  short of paper, even where the request asks for white. On 5 of 5 takes (10 Dec) the lightest 5% of the file stopped
  at 172 to 193 of 255 and printed at L 0.76 to 0.83 on the defaults, which the check raises as milky; with these two
  they printed at 0.88 to 0.94, darks at 0.17 to 0.20.
- Set `pos` and `zoom`, and `invert` for a negative, reading the focal point off `node <kit>/print.mjs grid <picture>`
  (it shows the picture lightened: judge tone on the render). Then read each photograph's lines in the block check
  and change only what they show:
  - darks lighter than L 0.28: `black="0.02"` to `"0.2"` (a lower `white` lifts the darks too, so raise `black` with
    it). The check prints these darks but raises no PROBLEM for them. A negative or a picture in the accent prints
    lighter by design (L 0.49 and 0.65 in the round that tested these pictures);
  - lights under L 0.85: `white="0.85"`, or 0.6 to 0.75 for a dim frame (the lights clip to paper and the darks stay
    grey);
  - darks under L 0.10: lower `black` (more negative) or the contrast.
- **Full tone only:** mode mono, the default (duotone for one ink). Never a halftone or photocopy screen: the block
  check raises a PROBLEM for any other mode. Why: screened pictures crushed to two tones, and their blacks ran into the
  black blocks so the cells' edges vanished.
- **Never shown past 1.4 sheet px per pixel of its file:** the block check prints each photograph's enlargement and
  raises a PROBLEM past 1.4, where a picture prints soft and blocky beside the originals' scans. Fetch a larger file,
  zoom out, or give it a smaller block.
- **A picture in the accent:** `ink="var(--pink)"` (or `var(--violet)` for every picture in violet); the palette sits
  on the page's root, so the variable resolves.
- **Type on a photograph:** `bright="0.35"` bleaches it (darks at about L 0.55) so black type reads on it.
- **One photograph through several blocks:** `<eb-window src='pic/a.jpg' blocks='p1 p2' pos='50% 40%'>`, after its
  blocks; it takes every `<print-photo>` attribute.

## The record

`pic/sources.json` keeps each picture's file, provider, title, maker, licence and the archive's own link; the
person's own photographs are recorded as theirs, with the photographer's name. The poster's imprint carries the
credit as "Foto: <archive>", or the photographer's name for their own (in the place's language: "Photo :" in French),
never a licence line. A generated picture is recorded as generated-pictures.md's "Record it" says, and the imprint
credits no one for it. Deliver the record with the piece.

## The fallback: an open archive

With no image model, no credit, or a request refused on 3 tries, every picture is found, as in the round that tested
these pictures, and the line that delivers the piece says why. It is the person's own, or a public domain or CC0
archive photograph: `<kit>/print.mjs source ...` searches, downloads, refuses anything that is not public domain or
CC0, and writes the credit to `sources.json` beside the file.

### Where it comes from

```
Does the person have photographs of the subject (the night, the venue, the work, the people)?
├── Their own                                  → use them: the same choosing, surface and checks as an archive
│                                                photograph. Record each in pic/sources.json as theirs.
└── None
    ├── an open archive has the subject        → the table below
    └── none after two short searches          → "When no archive has the subject", at the end
```

### Where to look

Start with the row that matches the subject. Every row below is a search a maker ran for a real sheet.

| Subject | Best source | Search |
| --- | --- | --- |
| Rehearsals, concerts, dance, jazz, a circus, boxing, crowds, people listening | Nationaal Archief press photographs (Anefo, 1945 to 1989) on Commons, CC0, 1,900 to 4,300 px. Their titles are Dutch: search in Dutch | `source search commons "repetitie"`, `"boksen"`, `"circus"`, `"nachtconcert"`, `"orkest"`, `"luidspreker"` |
| A trade at work: a potter, a printing works, a workshop | Willem van de Poll's series for the Nationaal Archief, on Commons, CC0 | `source search commons "pottenbakker"`, `"rotatiepers"`, `"zetterij"` |
| A city's streets, trams, a station | Anefo and the city archives' photographers on Commons (Jacob Olie for Amsterdam) | `source search commons "tram"` |
| Machines, engines, test rigs, people at desks of dials | NASA and NACA photographs | `source search nasa "<thing> <decade>"` |
| People at work, mills, railways, 1935 to 1945 | Farm Security Administration and Office of War Information photographs, on Commons | `source search commons "<photographer> <subject>"` |

- Search one or two words: every word must match a record, so a plain sentence returns nothing. Commons first; nasa,
  ia and loc take the same search.
- `source get --max 1920` brings a file in seconds, into a folder of candidates (`<dir>/work/cand/`); copy the ones
  you use into `pic/` with their records. A tight crop needs more: the block check prints each file's enlargement,
  and past 1.4 take `--max 2560` or the original. A larger size asks Wikimedia for the original, which has answered
  429 for minutes a file. Wikimedia allows about ten calls a minute; never run two Commons searches at once.
- `source get loc` refused FSA/OWI photographs marked "No known restrictions": take the copy on Commons.

### Choosing

- **Three candidates for every block, never one,** and judge them at full size. Take the sharpest frame, not the most
  fitting: a soft or blocky scan beside the originals' prints reads as generated.
- **One subject through several blocks** (one person, statue or machine in different shots, or one frame at twice the
  scale or as a negative) or **many pictures of one kind**: the subject decides. Each a different shot; never two
  near-identical crops of one frame.
- **Close or medium range, caught in the act, never posed:** hands on a press, a cymbal mid-strike, a trapeze in the
  air. A wide view only among close ones.
- **A real, named person never stands for an invented one.** A press photograph's record often names its star:
  choose unnamed people, hands and things, or crop to them.
- **Words inside the photograph** (a newspaper's masthead, a drum maker's logo, a sign) are cropped out, or the
  picture is passed over: a readable real name turns the poster into someone's advertisement.
- **Where it meets the dark ground or a black block,** its edge is light or mid-grey there (the set's dark sheets, 3
  of 3): choose the frame or the crop for it. A night photograph's shadows against the black make the cell's edge
  vanish.
- Read each focal point off `node <kit>/print.mjs grid <picture>` and set it as `pos`. The grid shows the picture
  lightened: judge its tone on the render, never on the grid.

### When no archive has the subject

Some subjects no archive shows: a club night of today, its crowd, a product, a new work. In order:

1. **Their own photographs,** if the subject is theirs: ask for them once.
2. **The subject's world, from the archive:** its things, its tools and material, the hands that work them, its room
   or its crowd, never the subject itself. The set's own posters do it: a DJ's night printed one veiled statue in five
   blocks, a film festival cameras, an eye and hands. A club night takes a speaker cone, hands at a desk of dials, a
   crowd; a product, the hands, tools or machines of its trade (the table's second row). Search in the archive's
   language.
3. **One find carried further:** one sharp photograph through several blocks (`<eb-window>`), or one frame shown
   twice at twice the scale or as a negative, as 7 of the 12 originals carry one subject.
4. **Still nothing:** say so in one line and ask for photographs they may use. Never draw a stand-in.
