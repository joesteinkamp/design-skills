# Neo-Swiss: the photograph

The image model makes this look's picture.

The person's own photograph comes first (generated-pictures.md, "When"), through the same route and treatment.

The one photograph a sheet is built on, and how it is prepared. Read this at step 3 of [neo-swiss.md](neo-swiss.md),
whose step 2 has picked the route (CUT-OUT, PHOTOCOPY or TONAL) and whose step 3 lists what the photograph must
pass, with [generated-pictures.md](generated-pictures.md) for the rules every generated picture shares. `<kit>` is the
skill's `kit/` folder.

**Contents:** Who makes what · The request · Keep one · Its record · Preparing, by route · The fallback: a found
photograph

## Who makes what

The order (untested until a run uses it): the person's own photograph, then the model's from the request below, then
a found one (the fallback, at the end of this page).

- **The model makes the plain black-and-white photograph:** the subject, the crop, the camera, the light that gives
  it a true black and a paper white, and its own fine grain.
- **The kit makes every treatment, as it does on a found print:** the crop (`print.mjs plate --mode keep --box`), the
  cut-out's matte (`plate --mode cut --mono`) and its grade (`--contrast` and `--bright` on `img.cut`), the photocopy
  (`<print-photo mode="photocopy">`), the tonal print and its grain (`<print-photo mode="mono">`), a burned sky and
  the one colour (`<print-gradient>`), and the grain over everything (`<print-grain>`). Never ask the model for a
  photocopy, a cut-out, a grade, a tint, a halftone or a heavy grain. Why: a treatment baked into the photograph
  can't be tuned or removed, and these settings carried every tested sheet.

## The request

One paragraph, its slots in this order (untested until a run uses it):

> A black-and-white photograph <process>, of <subject>. <Route>. <Crop>. <Camera>. <Light>. <Depth>. Neutral greys
> from a true black to a paper white, no sepia or toning. Sharp and fine-grained, its plain areas smooth, with no
> vignette, border or film edge. No text, numbers, logos or watermarks anywhere.

| Slot | What goes in it |
| --- | --- |
| Process | The record a found photograph of it would be, with the subject's own period (a subject of today takes the process alone): "on a 4x5 inch negative, a 1940s survey photograph made with a view camera on a tripod" (a structure, a works, a landscape); "on 35 mm film, a 1930s documentary photograph taken in passing" (people at work, a street, a crowd); "on 4x5 inch film, a 1960s engineering record photograph" (a machine, a test rig); "on 4x5 inch film, a 1950s museum record photograph" (an object on a plain ground); "on 4x5 inch film, a 1950s studio photograph" (a hand or an eye held close); "a 1920s close-up study on plain card" (a plant, a seed head) |
| Subject | What it is, what it is made of and how worn, in plain words, never its name: "a row of eight tall round concrete silos joined side by side, a square headhouse rising above them, the concrete weathered and streaked by rain". A thing that exists: its parts as its record shows them (four intake towers, two cable spans). People: what they are doing, in generated-pictures.md's candid words; the one pose this look names is a hand or an eye held close to the camera |
| Route | CUT-OUT: "It stands alone on a plain, even, pale grey ground that runs to all four edges, with nothing touching it or behind it and no shadow cast on the ground; a margin of ground shows on every side." PHOTOCOPY: "It stands out light against a plain black ground" (or dark against a plain pale one). TONAL: "The scene runs to every edge of the frame." |
| Crop | In shares of the frame, for the form neo-swiss.md step 5a will give it: where the subject sits, how large, and what each edge cuts (a FIELD's subject half the frame's width or more, cut by an edge or standing on one; a COLUMN's cut-out whole and upright, a tenth of the frame clear above and below it). Then the plain area the headline will take, named with its tone: "Above them the sky is plain and pale grey, lighter than any concrete, with no clouds, over the top third." |
| Camera | Height, angle and lens: "from the ground at eye level, looking slightly up, the verticals kept upright and parallel" (a structure); "at eye level, a few steps away, with a normal lens" (people); "straight on at its middle height, with a long lens that keeps its sides parallel" (an object); "close, from about 50 cm, straight on" (a hand or an eye) |
| Light | One light, its side and height, then the lightest and darkest parts with their share. TONAL: "Hard, low morning sun from the left, 30 degrees up: the left half of each silo near white, the right half in shadow, a deep charcoal near black that still shows the concrete's texture." PHOTOCOPY: "One hard light from the upper left and no fill: the lit side near white, a crisp edge into shadow, the shadow side falling to black." CUT-OUT: "Soft, even light from the front and above: its outline sharp and darker than the ground all the way round" (chrome or glass adds "one hard highlight and one deep black reflection") |
| Depth | "Sharp from front to back", or for a detail held close, "sharp across" the shape |

Ask at the shape the picture fills: the sheet's for a FIELD, the band's (the sheet's width by 36 to 42% of its height)
for a BAND or a label stamp's photograph, and a frame a little taller than the subject for a COLUMN's cut-out. Ask at
the model's largest size (generated-pictures.md), so the part you show passes step 3's test 3.

What the model did with these words (5 takes on 10 Dec, one on each route and two more on TONAL):

- **Its light comes back softer than asked.** "Hard morning sun from the left" gave even, frontal light with a black
  only in the gaps between the silos; with the shadow named as near black over half of each silo the darks came,
  though round forms still shade through mid-grey. Light asked to fall "in one band" across a room came back as soft
  window light.
- **A sky asked only "plain and even" came back mid-grey,** at lightness 0.60, too dark for black type (step 4 of
  neo-swiss.md asks 0.62); "pale grey, lighter than any concrete" came back at 0.77.
- **The rest held:** a hand with five fingers that took the photocopy cleanly, a microphone on pale grey that the cut
  lifted whole with no halo, a mill worker's freckled skin, and no lettering on any of the five.

## Keep one

Make three, as generated-pictures.md says, and rank them by neo-swiss.md step 3's tests 1 to 3 and the route's test in
"Preparing, by route" below. Then, for this look:

- **No true black,** the darkest large shape a mid-grey: make it again with the shadow named "near black" and its
  share. If that one comes back flat too, prepare it TONAL with `contrast="1.35"`.
- **The headline's area isn't plain** (a cloud, a lamp, a sign, a reflection where step 5e will put the headline):
  make it again with the area named as plain and its tone, or crop.
- **Lettering** on a plate, a sign, a dial or a film edge: crop it out or make it again (generated-pictures.md, "Count
  before you keep"). The look's subjects carry plates and signs.
- **A structure whose verticals converge:** make it again. The survey photograph keeps them upright.
- **A CUT-OUT with a shadow on its ground, or a ground that changes tone:** the matte stops at it and keeps it as part
  of the cut-out. Make it again; a subject on a dark ground goes TONAL.
- **A thing that exists comes back as a likeness, not a record:** its spillways, cables or dials may be wrong in
  number. Never read a fact off it; every count on the sheet comes from the record (Its record, below).
- **A hand:** count its fingers and their joints at full size.
- **Evidence against (30 Nov):** blind critics called the set's own sheets generated for a hand with extra fingers and
  for plastic skin, and believed ours because "the archive photos are real". The move is untested: a later run
  checks the model's photograph beside them.

## Its record

A generated photograph has no record of its own: no maker, title, number or date. Every fact on the sheet comes from
the subject's record (neo-swiss.md step 1), none is read off the picture, and the sheet credits it to no photographer
and no collection: step 6's credit, if the sheet has one, says what the subject was called, where and when.
`pic/sources.json` holds what generated-pictures.md, "Record it", lists.

## Preparing, by route

The route comes from neo-swiss.md step 2. Each has one treatment and one test that it worked.

| Route | Prepare | Place | It worked when |
| --- | --- | --- | --- |
| CUT-OUT | `print.mjs plate <file> --out <dir>/pic/cut.png --mode cut --mono --density 1.3 --box x,y,w,h --max 3000` | `<img class='cut' src='pic/cut.png'>` inside `<div class="picture">`, placed with `data-focus`, `data-zoom`, `data-at`; set `--contrast: 1.3 to 1.45; --bright: 1.03` on it | its edge has no pale halo over the darkest ground it crosses (open the render at 100%), and its brightest ridge is paper-white |
| PHOTOCOPY | a crop: `plate <file> --out <dir>/pic/crop.png --mode keep --box x,y,w,h` | `<print-photo mode="photocopy" black="0.3" white="0.66" contrast="1.3" grain="0.55" size="1.5">` | the shape reads with no mid-grey left; it breaks into specks → raise `black` by 0.05; it clogs into a blob → lower it |
| TONAL | the file as downloaded, or a crop with `--mode keep` | `<print-photo mode="mono" contrast="1.25" black="0.06" white="0.9" grain="0.5" size="1.2">` | there is a true black and a paper white somewhere on the sheet, and the grain is visible on the phone copy |

- CUT-OUT needs a subject on a light, plain ground: the matte floods in from the border through near-white. On a
  dark or busy ground it finds no edge: use TONAL.
- `print-photo` ignores transparency (a cut-out PNG prints its empty area black), so a cut-out is always an `<img>`.
- PHOTOCOPY forgives an enlargement of 2.5 times, because it keeps only shapes. TONAL and CUT-OUT show their
  softness above 1.2 times: check the render's "shown above its resolution" line.
- `mode="grain"` crushes to noise when the photograph is under about 600 px tall on the sheet: use `mono` there.
- A retouched or blown sky prints as bare paper, and the subject then reads as a box cut out of the sheet: set
  `white="1" bright="-0.1"` so the sky prints as a light grey and the band reads as a photograph.
- `print.mjs erase` paints paper, which is right for a plate and wrong for a photograph: on a grey sky it leaves a
  white hole. Crop dust and scratches out of a photograph, or leave specks smaller than the grain.

## The fallback: a found photograph

No image model, no credit, or the request refused on 3 tries: a real photograph from an open collection. Search two
sources, look at the contact sheets, download three candidates and keep one (neo-swiss.md step 3's four tests).
`<kit>/print.mjs source ...` searches, downloads at full size, refuses anything that is not public domain or CC0, and
writes the credit to `sources.json` beside the file.

### Where to look

Start with the row that matches the subject. Every search below was run and returned usable files.

| Subject | Best source | Search |
| --- | --- | --- |
| A structure in the United States: bridge, dam, tower, mill, station, plant | HABS/HAER survey photographs: large-format negatives, 3,400 to 4,700 px, public domain. Take the copy on Wikimedia Commons (see "Dead ends") | `source thumbs commons "<name> HAER" --out <dir>/work` |
| A dam, a national park, a 1940s landscape of work | Ansel Adams' 1941 to 1942 series for the Department of the Interior, at the National Archives (numbered 79-AA-...), on Commons | `source thumbs commons "Ansel Adams National Archives <place>"` |
| People at work, streets, railways, mills, farms, 1935 to 1945 | Farm Security Administration and Office of War Information photographs (Delano, Lange, Lee, Rothstein, Vachon), on Commons, up to 5,000 px | `source thumbs commons "<photographer> <subject>"` |
| Machines, engines, computers, aircraft, test rigs, wind tunnels | NASA and NACA photographs from 1940 on (Ames, Glenn, Langley) | `source thumbs nasa "<thing> <decade>"` |
| Motion studies and events before 1925 | Library of Congress (Muybridge, Bain News Service, Detroit Publishing) | `source thumbs loc "<subject>"` |
| A plant, seed head or bud close up, on a plain ground | Karl Blossfeldt's plates for *Urformen der Kunst* (1928), Rijksmuseum, each titled "Plantstudie" with the Latin name | `source thumbs rijks "creator:Blossfeldt"` |
| An object on a plain ground: a tool, an instrument, a vessel, a sculpture | Museum object photographs: the Met, the Art Institute of Chicago, Cleveland | `source thumbs met "<object>"` (or `aic`, `cma`) |
| Anything the US government ran: an army, a census, a launch, a weather station | US government photographs on Commons (Army, Navy, National Archives, NOAA) | `source thumbs commons "<subject> National Archives"` |

- Search the subject's name as it was then ("Boulder Dam" finds 1940s photographs that "Hoover Dam" misses) and
  its photographer's name once you know it.
- Always pull three candidates, never one. Why: a thumbnail hides softness, scratches and a blown sky; about one in
  three survives a look at 100%.
- Wikimedia allows about ten calls a minute; the tool waits for you. Never run two Commons searches at once.

**Dead ends.** The Library of Congress holds the FSA/OWI and HABS/HAER negatives itself, but `source get loc`
refuses those records (their rights line is worded differently); the Commons copy of the same negative carries the
same number and is accepted. Rijksmuseum searches in English titles miss its photographs: use `creator:` or the
Dutch title.

### Choosing from a sheet

Open the contact sheet with the Read tool and rank by the four tests in neo-swiss.md step 3. Then, for each survivor:

1. Open it at 100% where you will crop (`print.mjs grid <file>` first, to read the box). A scratch, dust, a
   negative number etched into the emulsion, a library stamp or a retoucher's paint inside the crop is residue: crop
   it out or `print.mjs erase` it. Outside the crop it does not matter.
2. Find the darkest and the lightest area you will show. If the darkest is a mid-grey and the lightest is fog, the
   print is flat: pass on it unless it is the only photograph of the subject (then TONAL with `contrast` 1.35).
3. Name the one shape a phone will show. If you cannot name it in two words ("the dam's face", "the horse in the
   air"), the crop is wrong or the photograph is.

### The record

`pic/sources.json` already holds the maker, date, institution, object URL and licence of every file fetched with
`source get`. The photograph's own record also gives words the piece can print, each true:

- **The caption its maker wrote.** Library of Congress and FSA titles are the photographer's caption
  ("Houses and steel mill in Aliquippa, Pennsylvania"). Quote it, shortened, never reworded.
- **Its number.** National Archives `79-AAB-04`, HAER `CA-31-4`, FSA `fsa.8c29020`, NASA `GRC-1946-C-14242`,
  Rijksmuseum `RP-F-2008-51-2170-1`: a corner number that counts something real.
- **Its date and place,** as the record gives them. Where the record and the picture disagree (a year printed on
  the mount), the picture wins. Where the record disagrees with itself (a caption's year against its date field),
  print no year for the photograph.
- **Whose photograph it is.** For a museum object, `sources.json`'s `maker` is the object's maker (the violin's
  luthier), not the photographer: credit the photograph to the museum ("Photograph: The Metropolitan Museum of
  Art") and the object to its maker.

When you deliver, list each picture as: maker, title, date, institution, licence, URL.

### When nothing real exists

Some subjects have no photograph: a piece of music, a law, a date, a quantity, a product not yet made. In order:

1. Photograph the object the subject belongs to (neo-swiss.md step 2: a talk on type has a type case).
2. The person's own photograph, if they give one; it goes through the same route and treatment.
3. DIAGRAM: no picture; the subject's own numbers divide the sheet (neo-swiss.md step 5a).
