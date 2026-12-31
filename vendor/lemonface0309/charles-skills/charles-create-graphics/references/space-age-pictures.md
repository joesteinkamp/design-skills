# Space age: the picture

The image model makes this look's picture.

The person's own photograph comes first (generated-pictures.md, "When"), and prints through the plates below like any
other.

The order (untested until a run uses it): the model makes the photograph from the request below, and NASA's archive,
where every tested piece found its frame, is the fallback at the end of this page. The words keep their source: step
1 of [space-age.md](space-age.md) still takes every number from the record of a real event ("Where the words come
from").

**Contents:** Who makes what · The request · Send it · Keep one · Where the words come from · Cutting the plates ·
Printing them · The fallback: NASA's archive

## Who makes what

- **The model makes the plain photograph:** the vehicle, the place or the moment, the crop, the camera's height,
  angle and lens, the light, the film's colour or its black and white, and the film's own fine grain. Why: that is
  what a camera in orbit, at the pad or on the test floor gave, and what a found frame brings.
- **The look's tools make everything done to it, as they do to a found frame:** `plates.py` crops it (`crop`), cuts
  the second-ink plate and the black plate that gives it up (`key`, or `grey` when nothing is keyed), cuts the matte
  that tucks a headline (`matte`) and finds the dark for type (`clear`); `<print-photo>` prints it in grain in one ink
  (`invert`, `contrast`, `white`, `grain`, `size`), with a dodge under a dark detail; `<svg class="draw">` draws a
  true line over it; a slit takes its heavy grain from `<print-grain>`. Never ask the model for grain as a print, a
  dot screen, a duotone, a tint, a negative, one ink, a glow, a lens flare, stars, a vignette, a border or a film's
  edge. Why: a treatment baked into the photograph can't be tuned or removed, and every treatment here was tested in
  code.

## The request

One paragraph in this order, every slot filled from your idea line (space-age.md, step 1) and your structure (step
3) (untested until a run uses it):

> An unretouched photograph taken <the place> in <the year>, on <the film and the camera>. <The subject>. <The second
> ink's thing>. Framing: <the subject's place and share>; <what the edges do>; <the dark field>. The camera is <its
> place, height and angle>, with <the lens>, and everything is sharp. The light is <the light>, and the lit <surface>
> keeps every seam, ridge and fold, never burned to flat white. <The sky>. <The colour>, with the film's own fine
> grain. <People>. No flags, insignia, lettering or markings on any surface; no lens flare, glow, vignette, border or
> film edge. No text, numbers, logos or watermarks anywhere.

- **The place:** in Earth orbit, on the Moon's surface, at a coastal launch site, inside a test hangar or a wind
  tunnel, in a crowd watching a launch: what the archive holds (The fallback, "Where to look").
- **The year:** the event's own, or another from 1957 to 1975. Why: a named year brings that year's machines and
  film; "retro" or "vintage" brings a costume.
- **The film and the camera:** in orbit or on the Moon, "70 mm colour slide film through a hand-held camera"; at the
  pad, "70 mm colour slide film from a tripod"; a hangar, a rig, a balloon or a crowd, "4 x 5 inch black-and-white
  sheet film from a tripod". Why: the flight frames are 70 mm, and the ground's large-format scans are black and white
  with deep blacks.
- **The subject:** the vehicle, place or moment by its shape, its parts and what they are made of ("a small
  cone-shaped two-seat spacecraft, its skin dark grey metal ridged lengthwise, with one hatch above the seats swung
  wide open"). Never a mission's, a vehicle's, an agency's or a person's name, and never "poster", "retro", "NASA",
  "cinematic" or "render".
- **The second ink's thing** (step 5's key): one object in one colour and what it does in the frame, then every other
  surface named neutral: "A thick cord wrapped in shiny gold foil tape comes out of the open hatch, makes one loose
  loop through the empty black space and runs off the right edge of the frame; the hatch's inside, the seats and every
  other surface are grey, black or white metal and fabric." Why: told only that the gold was "the only warm colour", a
  take lined its hatch in tan and `key` printed the lining gold with the cord; named grey, it came back grey. With
  nothing to key, leave the slot out.
- **Framing,** in shares of the frame: where the subject sits, in thirds, and how much of the width (a round or wide
  subject) or the height (a tall one) it fills, 80 to 100% (step 4); what each edge does, cutting through its mass or
  clearing it; and the dark field for type, named and sized: "the top 40% of the frame is empty black sky" (over 30%
  of the frame for a DARK SHEET, a quarter for any piece).
- **The camera:** in orbit, "a few metres away, level with it, with a normal lens"; at the pad, "on the ground a few
  kilometres away, with a long telephoto lens that flattens the rocket and the tower against each other, level"; in a
  hangar, "on the floor at chest height, with a wide lens, level". Always "everything is sharp": the plates need
  detail wherever the crop cuts (step 2, test 3).
- **The light,** one source, named by its side: in space or on the Moon, "hard sunlight from the far left, at right
  angles to the camera, and nothing else: the left side of every object is lit and its right side falls into deep
  shadow, with a sharp line between them"; on the ground by day, "flat daylight from tall side windows on the left,
  with soft-edged shadows"; at night, "only floodlights on the ground at the pad's base, lighting it from below and
  fading toward the top; the ground in front of the camera is dark". Why the words: asked for sun "from the upper left
  with no fill", a take lit the whole hull evenly; at right angles, its far side fell into shadow.
- **The sky,** in space: "The sky is pure black with no stars, because the exposure is set for the sunlit
  <subject>." Why: space-age.md never adds stars to a frame that has none, and the exposure is why a frame has none.
- **The colour:** on colour film, "The colour is a 1960s colour slide's: deep blacks, slightly cool whites, a muted
  blue Earth, and <the second ink's thing> the only warm or saturated colour in the frame"; on black-and-white film,
  "Black and white: deep blacks, a full range of greys, the brightest highlights still holding their detail".
- **People:** in space, nobody: "Nobody is in the frame: no person, no spacesuit, no glove." On the ground, the
  period's crews and crowds only, candid, small and seen from behind or far off: "two men in white shirts and dark
  trousers stand at its foot, talking, small, seen from behind".

**Never an astronaut:** no real one by name or likeness, and nobody in a spacesuit who could pass for one. Why: a
generated astronaut is the pastiche this look replaces (space-age.md, Goal), and a suited figure in a known pose is a
real person's photograph. Show a person in space by the moment round them: an open hatch, a cord running off the
frame, bootprints in grey dust. An idea that needs the person takes NASA's own frame (The fallback).

**A gradient** (SLIT) is the light itself, given most of the frame: "looking straight at the horizon just after the
sun has set below it. The night side of the Earth below is black. Along the horizon the atmosphere's lit band runs in
smooth, even bands: a deep red-orange at the surface, then orange, a thin pale yellow-white line, a pale blue, and a
deep blue fading upward into the black of space. The bands fill three quarters of the frame's height. The sun is below
the horizon and out of the frame: no sun disc, no flare, no rays, no glow beyond the band." Why three quarters: asked
for a third, the band came back an eighth of the frame, and a slit wants it at 60 to 80% of its window with at most 2x
of enlargement (space-age.md, step 3).

**Never harm:** a launch is a vehicle standing on its pad, rolling out or climbing on its flame; never a missile, a
weapon, an explosion or a crash. Why: a content check reads harm in those words, and the record's own moments need
none of them.

## Send it

Ask at the shape of what the photograph fills: the sheet on a DARK SHEET, its box or band on PAPER + BOX. Take the
model's largest size and never less than twice that box's CSS size, because `plates.py crop` refuses to enlarge past
1.15x. Takes go in `<dir>/work/gen/`; copy the one you keep to `<dir>/pic/photo.png`.

**The model places things roughly.** Asked for the Earth in the bottom quarter, two takes put its horizon 57 to 60% of
the way down; asked for two men a fifteenth of the frame tall, a take made them a seventh. Read the positions off the
take (`node <kit>/print.mjs grid <take>`) and fit the crop to them. Ask again only when the dark field is under a
quarter of the frame or an edge does what step 4 forbids.

## Keep one

Look at each take whole, then at full size, then cut its plates and open each alone (Cutting the plates): this look's
tells show in the plates.

Make it again:

- **A person in a spacesuit,** or a figure that could pass for an astronaut, whatever the request said.
- **Stars, a sun disc, a lens flare, a starburst on a lamp or a glow** round a limb or a hull (space-age.md, Never).
- **A lit hull, balloon or suit burned to flat white,** its seams and folds gone: the print can't bring back detail
  the take doesn't have (step 4).
- **A machine from another decade:** wings, solar panels or a station's trusses on a 1965 spacecraft. Name the
  period's parts and ask again.
- **A body seen whole with features it doesn't have:** continents, seas or craters invented on the Earth's or the
  Moon's disc. Ask for a limb, a horizon or a cloud deck instead, or crop to one.

Repair it, or make it again:

- **A second thing in the second ink's colour** (in the test, a tan hatch lining beside a gold cord): tighten `key
  --box`, or ask again with that surface named grey.
- **A cord, cable or hose with the wrong count of ends** (in the test, two ends in the cabin and one off the frame):
  one end where it is fixed and one at what it holds or off the frame. Crop the extra end out, or ask again.
- **A flag or an insignia** on a hull, a tower or a sign: paint it out from the surface beside it and put the grain
  back, or crop it.
- **A night lit like day** (in the test, the pad and the grass in front lit evenly under a black sky): it prints on a
  DARK SHEET, but at full size the vehicle reads as cut out. Ask again with the floodlights' fall-off named.
- **A stock gesture** (in the test, a man shading his eyes to look up): crop him out, or ask again.

Fall back to NASA's archive (The fallback) when three takes of one subject keep the same tell from the first list: the
model can't make that subject plainly yet, and the archive holds the real one.

The evidence so far (29 and 30 Nov): blind critics called this look's references "generated" round after round (a hand
with extra fingers; "one prompt family, not four studios") and read ours, printed from NASA's photographs with their
records, as hand-made ("the real facts say human"). No round has judged a piece with a generated photograph yet.

## Where the words come from

A generated photograph happened nowhere, so it has no record: no frame number, no date or place it was taken, no
photographer, no caption. Its words come from the record of the real event step 1 found (2 to 4 below) and from the
brief; the photograph's own record (1) is a found frame's. In the slots that record filled:

| Slot | A found frame | A generated photograph |
| --- | --- | --- |
| OFFSET's credit line | the frame number and the date | none: the caption ends the block |
| LETTERPRESS's last row | the frame number | another figure from step 1 |
| TELETYPE's line of the moment | ends with the frame number | its time and its words, no number |
| A stamp's imprint | the frame number, the date, the photographer | the event's date and place |
| A stamp's value | the letter rate in the photograph's year | the letter rate in the event's year |

Nothing on the sheet calls the photograph a record: no frame number, no photographer, no "photographed", no caption
telling what the picture shows as if it happened, and never a number, name or date made up for it. Why: a frame number
is the claim that the picture happened, and one made up for a generated picture is a fabricated record. The line that
delivers the piece says the photograph is generated and that no real mission, vehicle or person was photographed
for it.

1. **The photograph's own record** (the command in "Is it a photograph", below): the date, who is in it, what they
   hold, lengths, altitudes, where the spacecraft was. For a found frame this is the first source for every word, and
   the frame number in it is the piece's catalogue number.
2. **The catalogue**, for launch date, mass, orbit and how the flight ended:
   `https://nssdc.gsfc.nasa.gov/nmc/spacecraft/display.action?id=<COSPAR id>` (1965-043A is Gemini 4, 1960-009A is
   Echo 1; "Launch/Orbital information" on that page has the period and the orbit's height).
3. **One NASA feature page** about the event, for the sentence everybody quotes.
4. **The transcript**, for TELETYPE: the words said and their times. The Apollo Flight Journal and the Apollo Lunar
   Surface Journal (apollojournals.org; the old history.nasa.gov and hq.nasa.gov/alsj links redirect there) hold
   NASA's transcripts with corrections; NASA's "Mission transcripts: Mercury, Gemini and Apollo" page has the
   typed originals as scanned PDFs (image only: read them page by page). Quote the time as the transcript gives it
   (elapsed time in hours:minutes:seconds, or a clock time with its zone).

Write each fact down with its page before it goes on the piece. A frame's caption often lacks the number the idea
needs ("a few meters" where the mission page says 320 feet): take that sentence from the mission's NASA page and
cite it. When NASA's pages disagree (the spacewalk above is
21 minutes in the photograph's record and 23 on three other pages), print the figure most pages give and say so when
you deliver. Never average, never round a quoted number, never convert a unit the source did not.

## Cutting the plates

`<style>/plates.py` cuts one photograph into the plates a piece prints from (it needs Pillow and NumPy). Every output
has its input's size, so the plates register when each fills the same box.

```bash
python3 <style>/plates.py crop pic/photo.png --out pic/base.jpg --size <the box at 2x> --zoom 1.46 --focus 0.52,0.52 --at 0.55,0.50
python3 <style>/plates.py probe pic/base.jpg 0.33,0.66 0.78,0.74                # hue, saturation, value on the thing
python3 <style>/plates.py key pic/base.jpg --hue 15,55 --box 0.2,0.565,0.8,0.435 --out pic/second.png --black pic/black.jpg
python3 <style>/plates.py matte pic/base.jpg --out pic/matte.png --until 0.60,0.72
python3 <style>/plates.py clear pic/black.jpg pic/second.png                     # where the type can sit, in sheet px
```

| Command | Use | Numbers that worked |
| --- | --- | --- |
| `crop` | The crop the piece shows. `--size` is twice the box's CSS size (for a full-bleed photograph, twice the sheet's). `--focus` is a point of the photograph (read it off `print.mjs grid`), `--at` where it lands in the crop, `--zoom` how far in | It refuses a crop that enlarges the photograph past 1.15x: ask the model for a larger take (or fetch a bigger file), or zoom out |
| `probe` | Reads the colour of the thing the second ink will print | Take three points on it and two on what surrounds it |
| `grey` | The black plate when nothing is keyed: the whole photograph in greys, in `key`'s mix (`--out pic/black.jpg`), so `clear` has a plate to read | `--mix` as below |
| `key` | The second-ink plate (`--out`: the thing alone, in its own tones on black) and the black plate (`--black`: the photograph in greys, giving up exactly what the second plate takes). `--grey` also writes the whole photograph in greys, for a tutorial's start | Gold tape: `--hue 15,55 --sat 0.27 --val 0.16`. A blue Earth: its clouds are white, so a hue key takes only the oceans and leaves ragged slabs; key everything lit inside a box round the globe (`--hue 0,360 --sat=-0.1 --val 0.12 --lift 1.0 --box ...`). Anything else: `probe` it first. `--box` keeps the key away from other things of that colour (Ed White's visor is gold-plated too); it is a rectangle, so a part of something else that dips into it (a boot over the Earth's limb) is painted out of the second plate afterwards with `print.mjs erase`; `--reach 4` (px) is how far a white highlight beside the thing still prints in its ink. `--paper` writes both plates for dark ink on bone paper (PAPER + BOX): print them without `invert` |
| `--mix r,g,b` | The grey mix of the black plate | `0.30,0.59,0.11` (neutral). A blue-weighted mix prints a blue Earth as a wide field of light grey static that outshouts the subject; a red-weighted one (`0.5,0.4,0.1`) darkens it to black and loses the horizon |
| `matte` | A flat shape of everything a black sky does not reach, cut a pixel inside the subject, to lay over a headline so it sits behind the subject | `--until y_left,y_right` stops it at the horizon; `--dark 0.085` is a black sky, raise it to 0.12 for a dim one |
| `clear` | The dark a DARK SHEET's type can sit in: the largest clear rectangle from each corner of the margin and the pockets along each side, in sheet px | `--size` the sheet's CSS size and `--margin` its margin (space-age.md, step 6); `--gap 8` keeps type that far from anything lit |

Open every plate before you place it. Three things go wrong: the key catches a patch of something else (tighten
`--box` or the hue range), the key breaks the thing into pieces (lower `--sat` and `--val`), the matte eats a dark
part of the subject that touches the sky (it only matters where the headline crosses it).

A black-and-white photograph needs no plates: `<print-photo>` reads the file as it is, placed with `zoom` and `pos`.

## Printing them

```html
<!-- black sheet, light ink: the black plate, then the second-ink plate over it in the same box -->
<print-photo class="full" src="pic/black.jpg" mode="grain" invert ink="#EFE9DB" contrast="1.14" bright="-0.02" white="1" black="0.03" grain="0.3" size="1.0"></print-photo>
<print-photo class="full" src="pic/second.png" mode="grain" invert ink="#E2AC3A" contrast="1.1" bright="0.02" black="0.02" grain="0.3" size="1.0" seed="21"></print-photo>

<!-- bone paper, black ink: zoom and pos place the photograph in its box -->
<print-photo class="photo" src="pic/photo.png" mode="grain" zoom="1.12" pos="59% 100%" contrast="1.18" bright="0.02" black="0.03" white="0.97" grain="0.42" size="1.1"></print-photo>

<!-- a gradient, in colour, through a window -->
<div class="slit"><img src="pic/photo.png" alt="" data-focus="0.60 0.65" data-zoom="16" data-at="50% 52%">
  <print-grain amount="0.3" size="1.4" blend="overlay"></print-grain></div>
```

- `invert` makes the photograph's lights the ink. Contrast over 1.2 burns a white suit to a flat shape; `grain`
  over 0.5 turns faces and hardware to a photocopy, and over 0.35 turns a wide grey field (the Earth) to static.
- A dark detail the print crushes (a face behind a visor) is dodged in the black plate before printing, as a
  darkroom printer would: lift its greys by 30 to 60% inside a soft ellipse.
- The second plate takes a different `seed`, so the two inks' grains do not coincide.
- On paper the photograph's whites become the paper: nothing in it is whiter than the sheet.
- Grain at 0.3 speckles a gradient's colours into each other; under 0.2 it looks like a screen.
- `zoom` is how far past "just covers the box" the photograph is enlarged; `pos` is which part stays in view
  (`pos="50% 100%"` keeps the bottom edge). Sizes in the box: the subject's width in px = its share of the
  photograph x the photograph's width x the larger of (box width / photo width, box height / photo height) x zoom.

Render and look at the photograph alone before anything else exists. It must read in one glance on the phone copy:
if a white suit is a flat blob, lower `contrast`; if the dark half is mud, raise `bright` by 0.03.

## The fallback: NASA's archive

With no image model, no credit, a request refused on 3 tries or three takes that keep one tell (Keep one), and for an
idea that needs a person in space, the photograph is a real one from NASA's own archive; say which and why in the line
that delivers the piece.
`<kit>/print.mjs source ...` searches it, downloads the full-size file, refuses anything that is not NASA's own (a
partner's picture, a copyright notice) and writes the credit to `sources.json` beside the file.

### Searching

```bash
node <kit>/print.mjs source thumbs nasa "Gemini 4 White" --out work/white --limit 40    # look at work/white/thumbs.jpg
node <kit>/print.mjs source get nasa S65-34635 --out <dir>/pic                           # full size + pic/sources.json
```

- **Two or three words, never a sentence.** The archive returns only records that hold every word: "Gemini 4 White"
  finds 61 photographs, "Gemini IV Ed White spacewalk 1965" finds none. Search the craft and one noun, then narrow.
- **A frame number is a query.** `as08-14-2383`, `S65-34635`, `iss023e057948` each return that one record. For
  `source get`, write the id exactly as the search lists it (`s84-27017`, not `S84-27017`): the record is keyed
  in that case.
- **Famous names find press photos.** "Earthrise" returns anniversary events and newer missions first; "astronaut"
  returns thousands of portraits. Add the mission ("Apollo 8 earth") or go by frame number.
- Always open the contact sheet with the Read tool and pull three candidates at full size. Why: a thumbnail hides
  softness, a caption strip and whether the dark is truly black.

### Where to look

| Need | Search | What comes back |
| --- | --- | --- |
| A person in space, a spacecraft in orbit, the Earth's limb behind them | the mission and a surname: "Gemini 4 White", "Apollo 9 Schweickart" | Flight film, 3,000 to 4,100 px, colour and black-and-white frames of the same moment (`S65-...`, `AS09-...`) |
| The Moon's surface, bootprints, the lander, Earth over the horizon | the mission and the thing: "Apollo 11 bootprint", "Apollo 8 earth", or the frame number | Hasselblad frames (`as11-40-5877`, `as08-14-2383`) |
| Machines of the early space age on the ground: balloons, capsules, wind tunnels, test rigs, men beside them | the project: "Echo satellite", "Mercury capsule", "lunar landing research" | Langley's large-format black-and-white scans, 5,000 to 6,000 px, deep blacks (`LRC-1958-...`) |
| Rockets on the pad, roll-outs, launches, crowds watching | the vehicle and the event: "Saturn V Apollo 4", "Apollo 11 launch spectators" | Kennedy and Marshall archives (`KSC-69P-...`, seven-digit `69...` numbers) |
| A gradient with no object: sunset or sunrise on the limb, airglow, aurora, an eclipse | "limb sunset", "orbital sunrise limb", "aurora station" | Station frames in colour (`iss023e057948`), smooth bands from black through blue to orange |
| Planets and moons seen by probes | the probe and the body: "Voyager Saturn", "Viking Mars" | JPL releases (`PIA...`); many are mosaics or false colour: read the record |

### Is it a photograph

Read the record's description before you keep a file:

```bash
curl -s "https://images-api.nasa.gov/search?nasa_id=S65-34635" | python3 -c "import sys,json; d=json.load(sys.stdin)['collection']['items'][0]['data'][0]; print(d['title']); print(d.get('date_created')); print(d.get('photographer')); print(d['description'])"
```

- Drop it if the description says artist's concept, illustration, rendering, visualization, simulation or animation.
  Why: a found frame's whole claim is that the picture happened.
- A mosaic, a composite or false colour is allowed only if a line of small type says so.
- A frame from a station camera can carry a white strip with its number along the bottom. Crop it off
  (`plates.py crop`, or a box that ends above it) before it reaches the piece.

### Credits

`pic/sources.json` holds the title, date, centre, object URL and licence of every file fetched with `source get`. On
the piece the credit is the frame number and, when the record names one, the photographer. When you deliver, list
each picture as: NASA frame number, title, date, URL, "public domain (NASA)". NASA's photographs are free to use;
its insignia, logotype and seal are not, and a real person's likeness cannot advertise a product without consent.
