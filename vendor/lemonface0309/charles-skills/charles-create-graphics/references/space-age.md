# Space age

The space-age look: one photograph of the space race's vehicles, places and moments in grain on a black sheet or bone
paper, one second ink taken from the subject, and the record's words set as its press set them. Read it whole before
making one.

**Contents:** Goal · 1. Find the number before the picture · 2. Make the photograph · 3. Let the photograph choose the
structure, and the record the press · 4. Crop, cut the plates, find the dark · 5. One second ink, taken from the
subject · 6. Set the type · 7. Marks: only what the photograph asks for · 8. Render, read, look twice · 9. A build in
steps, only when asked for one · Never · Deliver

## Goal

A piece that looks printed in the years of the space race and whose words a historian could check: one photograph of
the period, made by the image model or found in NASA's archive, broken into grain; one second ink that is a real thing
in that photograph or a true line drawn over it; a wordmark and a few lines of the record, printed the way one press
of the time printed them (a magazine's offset caption, a letterpress bill, a mission's teleprinter log). Its idea
comes out of the photograph: a cord that really is gold, a balloon too big for its frame, a sunset that lasts seconds.
It is not a pastiche (no chrome lettering, rainbow stripes, badge or generated astronaut) and it carries no kit
furniture (no mark that measures nothing in the picture).

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` has every command and component). This look's own parts
are in the skill's `style/space-age/` folder (`<style>` below): a starter, three templates, each press's finishes
and faces, `house.mjs` (the check for a job of several pieces), and `plates.py`, which cuts a photograph into
plates and finds where type can sit. Making the photograph (or finding one) and preparing it is in
[space-age-pictures.md](space-age-pictures.md). For a stamp, the object's numbers are in
[stamp.md](stamp.md); sets and finishes are in [stamp-steps.md](stamp-steps.md) and [finishes.md](finishes.md).
A poster's shared numbers (the sheet, presence, the meeting, type sizes, the stock) are in [poster.md](poster.md):
where this file gives a number it wins, where it gives none poster.md's holds. A finish on a poster is in
[finishes.md](finishes.md): its recipes are written on a stamp and work through a poster's shapes.

## Steps

### 1. Find the number before the picture

Read the subject's record at NASA and one catalogue page (space-age-pictures.md, "Where the words come from"). Write down what
happened, the date, who, and every measured quantity: minutes, miles, feet, kilometres, counts, each with its page.
Then write three idea lines, each *a number or fact from the record* + *how the picture, the second ink or a drawn
line shows it*. Ideas come from these questions:

- What is the one number? (23 minutes outside; 100 feet across; 16 sunsets a day.)
- What in the frame is another colour, or is drawn as a line? (A cord wrapped in gold tape; the Earth; an orbit.)
- What is too big, too long or too brief for a frame? (A sphere the box has to cut; a sunset that lasts seconds.)
- What does the record say that the eye would miss? (One man standing at the foot of the balloon.)

```
Is the brief about something in the space record?
├── Yes (a mission, a craft, a person, a place in the sky)  → its own numbers, and a photograph of its kind of
│                                                              vehicle, place or moment (space-age-pictures.md)
└── No (a product launch, a festival, a record sleeve)
      → choose the event in the space record that shares a FACT with the brief: the same verb (launch, dock,
        orbit, land, return), the same date, or the same number. The piece shows that event. The brief's own
        words (name, date, place) take the wordmark and lead the facts block (its first line or row); the
        event's facts take the rest of it.
        If no link is true, say so and offer the nearest one. Never invent it.
```

Why the number comes first: pastiche is decoration around nothing. A true number gives the second ink and the
wordmark something to point at, and it is the one thing a generated piece cannot have.

### 2. Make the photograph

Follow [space-age-pictures.md](space-age-pictures.md): the image model makes three takes of one request (its
fallback: three candidates from NASA's archive, at full size); keep one. Choose by this test, in order:

1. **A photograph.** A take reads as an unretouched photograph of its year, with none of the tells that page's
   "Keep one" lists; a found frame is NASA's own, and its record's description does not say artist's concept,
   illustration, rendering or visualization.
2. **Somewhere for type.** Black sky, deep shadow or plain floor covers a quarter of the frame or more, or the
   subject is one simple shape that can be boxed.
3. **Sharp where you will crop.** The part you keep is at least as many pixels wide as the piece renders (twice its
   CSS width), or within the 1.15x that `plates.py crop` will enlarge.
4. **A record with three printable facts.** The event's record gives them (step 1); a found frame captioned only
   "Echo satellite" needs the catalogue to speak for it, and a subject with no facts anywhere is out.

### 3. Let the photograph choose the structure, and the record the press

```
What does the photograph give you?
├── the subject lit against black sky or deep shadow, the dark over 30% of the crop
│     → DARK SHEET (`dark-poster`): the photograph full bleed in bone ink on a black sheet, the type in its dark
├── the subject fills its own frame on mid-tones (a hangar, hardware, a crowd, a control room)
│     → PAPER + BOX (`paper-stamp`): bone paper, black ink, the photograph in a box 45 to 60% of the sheet's height;
│       the box's edge cuts the subject and the second ink finishes it over the paper
├── the photograph is itself a gradient (the limb at sunset, an eclipse, a plume, aurora)
│     → SLIT (`slit-stamp`): a window 22 to 36% of the width, the photograph in colour under heavy grain, on bone
│       paper, each colour named beside it
└── none of these → another photograph. Never cut a subject out and float it on a flat colour.
```

- A poster takes DARK SHEET or PAPER + BOX. `new.mjs --format dark-poster` starts on the canvas of a build shown in
  steps (step 9): for any other sheet set `w` and `h` on `<print-canvas>` to it and multiply every size in the
  template by its CSS width over the template's (step 6 has them). A sheet much taller than it is wide takes a tall
  photograph: a square 70 mm frame cannot fill one with the subject at 80% of its width.
- PAPER + BOX on a poster: put the stamp template's parts on a `<print-paper class="sheet">` the size of the canvas
  and scale them by the sheet's width over 680 (small type by step 6's table). The box becomes a band: it bleeds
  off both sides of the sheet and takes 55 to 75% of its height, and the wordmark stands on its top edge, 8% of
  its cap height into the photograph. Why: the 45 to 60% box is a stamp's proportion; on a sheet poster.md's
  judges called a picture that small "safe", with "dead paper beside it". Its plates: `plates.py key --paper`, or
  `plates.py grey` when nothing is keyed.
- The stock is poster.md's ("The house"): BLACK for DARK SHEET; for PAPER + BOX bone, or NEWSPRINT under a
  LETTERPRESS bill (the photograph at `white="0.82" grain="0.24" size="1.5"`, so a white suit prints as bare
  paper with its folds). In a job of several posters no two share a stock.
- A stamp takes PAPER + BOX or SLIT: its type always sits on paper. Its shape follows the subject and its ground
  follows the tree in stamp.md ("Forms and sizes", "Ground and shadow"); a colour photograph may give the ground
  its own cool colour, deepened to a lightness of 0.30 to 0.40. Take only the object from stamp-steps.md (form,
  teeth, edge, ground): this look's faces replace its period serifs. Start the stamp with this look's `new.mjs`,
  never `print.mjs new --issue`: the press is this look's house, and `<style>/house.mjs` is its check for a job.
- In PAPER + BOX the type locks to the picture: the facts and the wordmark sit in the column beside a tall box (a
  two-column grid), or every block lines up with one of a band's or a square's edges, or the wordmark or the drawn
  line crosses the box's edge. Never the picture, then the facts, then
  the name, stacked down the middle. Why: judges called that "the stock stack of photo, caption and name". A poster
  sheet takes `<print-paper class="sheet" fibre="0.4">`: at full strength its fibres read as "hairs".
- In PAPER + BOX the box goes where the subject's shape puts it: a tall subject in a tall box down one side, a wide
  one in a band, a round one in a square. Why: the same box in the same place for every subject is what judges call
  templated. No column of bare paper beside the box is wider than a fifth of the piece unless type fills it: "a dead
  cream column" was named in two rounds.
- In SLIT the gradient's colours fill 60 to 80% of the window's height (a limb or an eclipse may be enlarged up to
  2x for it: a gradient has no edge to lose, so the audit's "will look soft" does not apply), each label sits at
  the height of the layer it names, and every leader starts AT the window's edge. Why: a window that is two thirds
  black reads as a black bar on a phone, and a leader that stops short "points at paper".

#### The press

A sheet of the space age was printed one way, and that way decides how the ink sits on the wordmark, which face the
small type is in and what shape the facts take. Decide the press from what in the record carries the idea, then take
all of those from its column and nothing from habit. Why: over four rounds blind judges ranked these pieces above
every reference and still failed two rounds as "templated". They named no layout, only the house under it: "the same
caption system (short rule, bright first line, grey lines after, FRAME number) and the same speckle". Moving blocks
round does not fix that; parts that belong to a press cannot repeat across presses.

```
What in the record carries the idea?
├── words said at that moment (an air-to-ground call, a radio exchange), or a run of timed events
│   (a countdown, a docking, a separation)                                             → TELETYPE
├── an event to announce (a launch day, a race, a talk: a date and a place), or figures that
│   sit beside names (a crew and their hours, a vehicle and its sizes)                  → LETTERPRESS
└── the photograph itself: what it shows, as NASA's caption for the frame tells it     → OFFSET
    (a generated photograph has no caption: the event, as its mission page tells it)
```

Most crewed missions fit two (they have a transcript and a caption). When two fit, take the one no other piece in
the job uses.

| | OFFSET | LETTERPRESS | TELETYPE |
| --- | --- | --- | --- |
| What it prints like | a magazine's or a photo book's plate, set in phototype | a bill: wood type and a halftone block | the mission's own printout: a transcript or a log |
| Picture (a wide grey field, such as a lunar plain or a cloud deck, takes `grain` 0.18 on any press) | fine: `grain` 0.22 to 0.3, `size` 1.0 | coarse, as a block: `grain` 0.3, `size` 1.5 to 1.7 | `grain` 0.3, `size` 1.1 |
| Wordmark | Archivo, its cut from step 6's tree | Archivo compressed or wide black (`.grot-x`, `.grot-w`): wood type | the words said, or the log's name for the event, in IBM Plex Mono 600 (`.quote`), in the record's own case, two or three words a line at one size (`data-fit-mode="rag"`) |
| Its finish | `.finish-clean`: solid, crisp, the paper's tooth only | `.finish-worn`: an impression (solid, an edge a hair off straight, a rare pinhole), never distress: worn speckle read as "a stock filter" in four rounds | `.finish-typed`: a ribbon's weave, strikes of uneven weight |
| Facts | `.caption`: one or two sentences written for this sheet from the record (NASA's caption, the mission page), the idea in the first, never the archive's caption pasted whole: judges read that twice as "the NASA catalogue entry pasted in"; then the frame number and date as a credit on a line of their own (`<span class="id">S81-30459 · 12 April 1981</span>`); Archivo 400, sentence case, one weight, ragged right, 28 to 42 characters a line | `.bill`: three or four rows, each a label left and a figure right (`.fig`), a 3.5 px rule over the first row and 1 px rules after; each label names the quantity its figure answers (LENGTH / 630 MM, DAYS WORKED / 83), never a phrase that runs on into it; the frame number is the last row's figure | `.tty`: two or three log lines, each a time in its own column (elapsed time or UTC, as the record gives it) and then the words; a speaker's name in capitals (`.who`); the frame number ends the line of the moment it shows, or, when the record does not time the frame, sits in the log's `.head` line on a poster and the imprint on a stamp |
| Emphasis | none: a caption is one voice, and its first sentence carries the idea | the figure column | the speaker's name |
| Short lines (a stamp's imprint, a slit's labels) | `.sm-offset` | `.sm-letterpress` | `.sm-teletype` |

- **A generated photograph has no frame number,** date or photographer: what each press sets in their place is in
  space-age-pictures.md ("Where the words come from").
- **No press** dims lines to grey after a bright first one, puts a short dash over a block, or spells out "Frame"
  before the photograph's number. Those three were the house judges recognised; `house.mjs` reports each.
- **Quote the record word for word** on TELETYPE: the transcript's spelling, case and punctuation, with who said it
  and when in the log beneath. A paraphrase set as a quotation is a fabricated record. Wrap each hyphen, comma and
  full stop of the quote in `<span class="tuck">`, and the space after a comma too: a mono gives them a letter's
  width, and judges saw the holes twice.
- **A job of several pieces** (a series, several briefs in one conversation): no two share a press. After the renders
  run `node <style>/house.mjs <dir> <dir> ...`: it prints each piece's house and refuses two that share a press, a
  wordmark finish or a facts form. With more than three pieces a press repeats only between a poster and a stamp: run
  it on the posters and on the stamps separately. A stamp set (pair, strip, block) is one piece on one press.

Start the piece on its press: `node <style>/new.mjs <dir> --format dark-poster|paper-stamp|slit-stamp --press
offset|letterpress|teletype`. It writes `piece.html` with the press's wordmark and facts block in it, `style.css`,
`style.js` (and `fonts/` for TELETYPE); every template is a box of parts with placeholder positions, not a layout to
keep.

### 4. Crop, cut the plates, find the dark

1. `node <kit>/print.mjs grid <photo>` and read the subject's own box off it. Crop so the subject spans 80 to 100% of
   the sheet's (DARK SHEET) or the box's (PAPER + BOX) width if it is round or wide, of its height if it is tall. The
   subject is the thing and what the idea needs round it (the Earth and the horizon it rises over); a thing too few
   pixels wide for that (step 2, test 3) spans as much as its pixels allow. Why: a whole figure floating in the middle
   is the safe version; blind judges rank the piece with presence first.
2. Decide every edge: it clears the subject by 3% of the sheet's width or more, or it cuts through its mass (a
   shin, a hull, a sphere). A boot tip, an antenna end or a helmet's rim shaved by an edge reads as a picture that
   did not fit: zoom until the edge passes through the limb, or out until the tip is clear.
3. Never flip or rotate the frame. Why: a flag, a hand and a spacecraft's markings are evidence; mirrored, they
   are wrong.
4. Cut the plates with `<style>/plates.py` (`crop`, then `key` and `matte` as step 5 and 6 need) and place them
   with the markup in space-age-pictures.md ("Cutting the plates", "Printing them").
5. Render the plates alone, with no type, and open the phone copy: the subject reads in one glance. At full size a
   white suit, a white hull or a record's grooves keep their folds and edges: a lit area that prints as one flat
   cream shape gets `white="0.9" contrast="1.0"`, a sky, a cloud deck or a lunar plain gone to salt-and-pepper gets `grain` 0.18 or less, so its craters and
   folds still read.
   Why: judges named a clipped suit, "salt-and-pepper" cloud and a record "dissolving into coarse noise" on three
   pieces out of three. Open the second plate alone too, after EVERY crop change: a lower crop once brought a
   gold-plated visor into a cord's key, and a second patch of gold in a face read as a smudge.
6. On a DARK SHEET, run `python3 <style>/plates.py clear pic/black.jpg pic/second.png`. It prints the clear dark
   rectangle hanging from each corner of the margin and the pockets along each side, in sheet px. Every block of
   type goes inside one of them; a block that does not fit gets shorter lines or another pocket. Why: the kit
   cannot see the dark of a full-bleed photograph, and type that grazes a shoulder or a strap is the first thing a
   judge's eye finds. If the pockets are too small, move the crop (more sky above the subject), not the type.

### 5. One second ink, taken from the subject

```
What is the hot thing?
├── the request names a material (chrome, foil, gold leaf)
│     → the material is the hot thing and there is no second ink. It is laid into something the photograph
│       shows that is made of it (a visor, a polished hull, a mirrored balloon), by finishes.md.
│       No such thing in the frame: go back to step 2 for a frame that has one
├── a real object of another colour in a colour photograph (a gold cord, a visor, the Earth)
│     → KEY it (`plates.py key`) and print it in the second ink over the black plate. The plate keeps the thing's
│       own light and shadow and the black plate gives up exactly what it takes, so the two print as one photograph
├── a shape the photograph cuts off or only implies (a sphere cut by the box, an orbit, a path, a diameter)
│     → DRAW it: a 2.2 px line in an `<svg class="draw ink">`, starting inside the photograph and running out over
│       the paper, with its one dimension set in type in a gap in the line
├── the photograph is the colour (SLIT) → no second ink: black type only
└── none of these → the number takes it: the value on a stamp, or nothing
```

- **The keyed plate is tone, never a fill.** Open it alone at full size: a white streak inside the thing is its
  highlight and must print too (raise `--reach`; a matte thing such as an ocean takes `--reach 0`); a second object of
  the same colour must not (shrink `--box`). Its edge follows the thing's own edge: a ragged, speckled or straight-cut
  edge ("a ragged threshold", "flat slabs with jagged edges", "a straight-sided block") means a tighter hue range, a
  higher `--min-area`, or another thing to print. Two rounds of judges named it on three pieces. Why: a flat fill of a
  keyed cord read to a blind judge as "a blotchy trace ... a scrawl"; the same cord in its own tones read as gold
  tape.
- **One colour.** Take its hue from the thing itself, measured with `plates.py probe` on the colour photograph (gold
  tape is gold; copper foil is copper), or for a drawing over a machine, blueprint blue. Never from memory, never the
  template's placeholder. On a black sheet it must be light, lightness 0.72 or more (gold `oklch(0.79 0.148 82)`); on
  paper it must be dark enough to hold a 2 px line, lightness 0.55 or less (cobalt `oklch(0.47 0.17 262)`).
- **On the thing alone.** A keyed thing takes the second ink and nothing else does: no number, label or rule. A drawn
  line carries only its own figure, in its gap, and a ring its three words. Why: judges said a gold arc, a gold
  number and a gold note beside a gold cord meant "the cord stops being the accent", and a gold label alone split
  them ("labels a cord the picture already shows"). Say what the thing is in the facts, in the first ink.
- **It crosses an edge.** A keyed object runs off the sheet or into the dark; a drawn line leaves the box. Why:
  a shape that stays inside its picture is a tint, and one that crosses the frame is a second layer of print.
- Where a drawn line crosses dark photograph, draw it first in the paper colour, 2 px wider, then in the ink on
  top. Why: ink multiplied into black is black.
- Never add a disc, a sun or a ring that is not in the record. Why: an astronaut in front of a red circle is the
  commonest generated poster there is.

### 6. Set the type

The press sets the faces (step 3): Archivo on OFFSET and LETTERPRESS, IBM Plex Mono on TELETYPE, one family a piece.
Never a serif, never a rounded "space" face, never JetBrains Mono at display size (it reads as a code editor). On
OFFSET the wordmark's cut follows its words; LETTERPRESS takes the first two branches only:

```
What is the wordmark?
├── one or two words of 3 to 6 letters each (ECHO, SPACE / WALK) → Archivo wide black (.grot-w), each line fitted
├── one name of 7 to 12 letters (PINPOINT, SURVEYOR 3)            → Archivo compressed black (.grot-x), one line,
│                                                                  fitted: tall and narrow
└── a fact in 3 to 6 words (SIX HUNDRED FEET APART)               → Archivo 700 (.grot), 3 or 4 lines ragged, cap
                                                                   height 6.6 to 7.4% of the width, hung on its line
```

Why: one cut for every subject gave two posters "the exact grid ... full-width speckled grotesque", and a judge
called the second templated. Numerals on a stamp take `.grot-x`.

| Element | DARK SHEET poster, on its template's canvas | Stamp, on its template's |
| --- | --- | --- |
| Wordmark | Its cut from the tree above; a fitted line is a `<span class="line">` with `data-fit="574"` (the width less two 34 px margins) | 66 to 72 px, one word, `.ink-solid` |
| The number | In the facts block, with its unit | the value, 90 to 100 px in the face and finish `new.mjs --press` gives it, line-height 0.74: 6 to 6.5 times the small type, stamp.md's ceiling |
| Small type | 17 px in the press's form: a cap height of 1.8% of the width. Nothing under 14 px (1.5%): Archivo's and Plex Mono's capitals are shorter than they look, and the audit stops a poster at 1.2% | 15 px in sentence case, 14 px in capitals: smaller fell to 5 or 6 px on a phone in four rounds |
| Margins | 34 px | 38 px of bare paper inside the teeth |

For another sheet multiply the poster column by its CSS width over the template's. A headline starts 8% of the
width or more from the top when the poster will be shown under a platform's header.

The wordmark hangs on a line the photograph draws, never on an empty band. Find the line first on the grid: a horizon
or a limb, a rocket's, tower's or hull's long edge, a cord or a contrail, the edge of the box on paper. Then:

```
What line does the photograph give the wordmark?
├── a horizon or a limb, level or tilted       → the wordmark stands on it, level, its baseline where the line
│                                                 runs under the word, as wide as the subject above it or the
│                                                 measure; the subject that rises over the line may cross into the
│                                                 letters (tuck). Where a figure fills the line, it rises from the
│                                                 line instead, turned, in the dark beside the figure
├── a long upright edge (a rocket, a tower, a   → turned (class="turn") to run beside that edge, 1 to 2% of the
│   hull's side), the dark beside it 20% wide     width from it, as long as the edge (`data-fit` measures a turned
│                                                 word along its length). A line a few degrees off upright: turn
│                                                 the word with `style="rotate: ..."` and size it by hand
├── one big simple mass in a clear band (a      → behind it: the word under the photograph and the matte over it,
│   helmet, a capsule, a planet's disc)           the mass covering a third to a half of the letters' height
└── no line and no mass (a small thing alone)   → PAPER + BOX: the box's edge is the line, the word crosses it or
                                                  aligns to it
```

Then the facts hang on the same line or on the wordmark's own edge (their left edge on its first letter's stem,
their first baseline on the line), or on a line of their own in the photograph; `clear` says whether they fit there.
Name each block's line before you render it: a block hanging on nothing is the stock poster. Why: a wordmark fitted
across an empty band, the photograph under it and a caption in a corner was called "the stock title, photo and
caption layout" on three posters in three rounds, each otherwise praised; the piece that ranked first in that round
ran its wordmark up the full height of the box beside the craft, on one margin with the photograph and the table.

- The wordmark and the value take the press's finish (`.finish-clean`, `.finish-worn`, `.finish-typed`), with
  `.on-paper` added on paper, and so does every other word in the first ink, at its own scale: LETTERPRESS small type
  `.finish-worn-small`, TELETYPE `.finish-typed-small`, OFFSET `.ink-knock-small` on black and the kit's `.ink` on
  paper (`new.mjs` writes them). Why: worn texture on the headline alone "says template", since one press inks every
  word; the kit's `.ink-press` starves a solid until it is grey on black and a rubber stamp on paper; and one finish
  on every piece is half of what judges called the template.
- A wordmark may go behind the subject: put it under the photograph and lay the matte (`plates.py matte`, cut a
  pixel inside the subject) over it, only where a big simple part (a helmet, a hull, a shoulder) crosses a third
  to a half of one letter's height. Why: tucked, the word and the picture are one sheet; a thin pole or a small
  plate notching one stroke "looks like a damaged letter"; buried, the word is unreadable on a phone; a matte grown
  past the subject leaves a dark halo that judges called "a fuzzy, dirty mask". Where only a small part would
  cross, move the crop until nothing does.
- Small type sits only in the dark that `clear` reports, or on bare paper. Never on grain, never on a paper label.
- The facts go in ONE block, in the press's form (step 3's table), and what carries the idea comes first in it: the
  caption's first sentence, the bill's first row, the log's line of the moment. Every fact names its subject: a bare
  date under a name reads as that name's date. It sits in a pocket `clear` reports, 24 to 60 px from the wordmark or
  from the thing it names. Why: a long line pressed under the wordmark became "grey texture that crowds the black
  under" it; 220 px of black between a title and its data made the title "float"; a second block of facts read as "a
  column of trivia"; a turned credit and a barcode label were called "templated".
- A stamp always carries a value and an issuer line, in the press's faces and finish. The value is the US letter
  rate in the photograph's year, or for a generated photograph the event's (from 1 Aug 1958 4¢; 7 Jan 1963 5¢;
  7 Jan 1968 6¢; 16 May 1971 8¢; 2 Mar 1974 10¢; 31 Dec 1975 13¢; 29 May 1978 15¢; 22 Mar 1981 18¢; 1 Nov 1981 20¢;
  17 Feb 1985 22¢; 3 Apr 1988 25¢; 3 Feb 1991 29¢; 1 Jan 1995 32¢; 10 Jan 1999 33¢; 7 Jan 2001 34¢; 30 Jun 2002
  37¢), its ¢ 0.48 times the figures and raised to their cap line; the issuer line is `POSTAGE` or an invented
  issuer (stamp.md, "Words"). Step 1's number goes in the facts with its unit. Why: a stamp without them was "a card
  with scalloped edges, not a stamp", and a fact's number in the value's place was read as a price ("54" as 54 cents;
  "363 sits where a price goes").
- One element leads. On a stamp the wordmark or the value has a cap height 1.5 times the other's or more. Why: a
  47 px wordmark beside a 70 px value meant "nothing leads".
- Blocks of type down one side sit at one gap, or at two that are clearly different (a 1:2 step). Why: gaps of 55,
  44, 71 and 58 px read as "no rhythm".
- Two lines fitted to one measure stay within 20% of each other's size. Words of unequal length go on ONE line, or
  into the compressed cut where both fit at one size with their own spacing. Never track a line out more than 0.05em
  to reach the measure. Why: MARBLE set 37% smaller than BLUE looked like a lighter weight, and RIDE tracked to the
  width of SALLY read as "R I D E" and was called templated.
- Making more than one piece: each is on its own press (step 3), and before setting type write each piece's
  skeleton in one line (press, wordmark place, facts place, the mark); no two pieces put the wordmark in the same
  place. Why: judges read two pieces on one skeleton as templated, however good each is.
- Line things up exactly: two tops, baselines or left edges that miss by 4 to 16 px were measured by judges and
  named as errors, never as choices. Opposite margins are equal.

Words, all from step 1:

| Slot | What goes in it | Never |
| --- | --- | --- |
| Wordmark | The thing's own name or the act in one or two words (SPACEWALK, ECHO), one fact from the record in three to six, or on TELETYPE the words said, exactly as the transcript has them | A slogan: "Beyond tomorrow"; a quotation nobody said |
| The number | The one from step 1, with its unit | A value that means nothing (a bare 60) |
| Lists | What the picture shows and what it is made of, two to four lines a block, each a fact | Abstract nouns in a column |
| Imprint (stamps) | NASA's frame number, the date, the photographer when the record names one, in the press's short-line face; for a generated photograph, the event's date and place (space-age-pictures.md, "Where the words come from") | "NASA" as the issuer, or its insignia; a frame number or a photographer made up for a generated photograph |

15 to 35 words on a piece. If two lines say the same number, delete one. Fractions and symbols are set as type: 16⅔,
½, 90°, not 16-2/3. Every fact is exact: "troposphere 6 to 20 km" says the layer starts at 6 km; write "troposphere,
surface to 6 to 20 km".

### 7. Marks: only what the photograph asks for

Leave the empty dark empty. A poster takes at most one drawn mark and a stamp at most two, each answering "what in
this photograph does it measure or point at?", with that answer set in words beside it:

| Mark | When the photograph asks for it | How |
| --- | --- | --- |
| Drawn completion | The frame cuts off part of the subject (a sphere, a dish, a rocket's nose) | A 2.2 px line in the second ink finishing the shape over the paper |
| Dimension line | The subject's one size is the surprise (100 ft across) | Two witness lines and a straight line between them, the figure in its gap. Never a figure on an arc: an arc's length is not the size it names |
| Ring and leader | The record names something the eye would miss (one man at the balloon's foot) | A 60 px ring, a hairline to three words in the margin; in the second ink when nothing in the frame is keyed, in the first ink beside a keyed thing |
| Orbit diagram | The number is a share of an orbit or a cycle, and a pocket away from the subject has room | `<print-orn name="track" size="96" share="0.258" accent="...">`, a short line naming the whole and the part |

Never a barcode label, a turned credit, a colour bar, a sparkle, a wire globe, coordinates, a tick-ring dial, a short
dash over a block of type, or a drawn crosshair beside a person (it reads as a gun sight; a Hasselblad's own réseau crosses in the photograph stay).
Why: blind judges called every one of these "stock-kit furniture", "a portfolio tic" or "stock garnish", on our pieces
and on the references alike, and a mark in the only patch of black "fills the one patch of empty space that says
space".

### 8. Render, read, look twice

`node <kit>/print.mjs render <dir>`. Fix every `PROBLEM` (an overlap, or "text runs off its canvas", on a fitted or
turned wordmark can be the font's ascender and descender space rather than ink: check the ink by eye at full size). Then open `out/piece.png` at full size and check:
the second ink's edge is clean and unbroken; no caption strip, frame number or scan border is inside the picture;
no type touches the subject; no paper speck sits in small type (one turned "cabin" into "cahin": change `data-seed`);
every pair of blocks that should line up does; the wordmark's finish reads as its
press at full size (crisp, worn or typed). In a job of several pieces run `house.mjs` on them all and give a new press
to any piece it pairs. Open `out/piece-phone.png`: name the one
thing you see first, and read the smallest line. Then the blind check: `node <kit>/print.mjs check
<dir>/out/piece.png --route space-age`, a fresh agent ranks the lettered images without knowing which is yours, you
fix what it names, and you repeat with a new agent until yours is not last and not called generated or templated
twice running. If you cannot start another agent, say so when you deliver: a comparison you made yourself is not
blind.

### 9. A build in steps, only when asked for one

For a tutorial that grows the piece on screen, `render --steps` writes one image a step. Each step is one move a
person could say in 4 to 12 words, and adds one thing you can see at 300 px wide.

- The start is the same photograph and the same words, set plainly: a pale page, the photograph already in the
  sheet's ink (grey for a dark sheet) in a box, a centred title. Mark those parts `data-until="n"` (gone from step
  n); `data-step="n"` marks what arrives; `html[data-step-now="n"]` changes a part at one step. Why: a step that
  turns a beautiful colour photograph grey loses to the colour photograph, every time a judge sees the pair.
- Every step adds one COMPLETE element: the photograph filling the sheet, one tonal move on it (burning down a
  bright patch that pulls the eye), the wordmark, the second ink, the facts block replacing the plain caption. Why:
  over fourteen judged step tests each of those won its pair 4 to 9 times out of 5 to 10, while half-finished states
  (a bigger plain title, a flat print before the deep one) and type added to type split the judges, and these lost
  every time: a zoom step, a tuck, an orbit diagram, a black page round the boxed photograph, a colour photograph
  turned grey.
- Order: fill the sheet; the tonal move; the wordmark (a one-line setting first, then the stacked one, if the build
  needs one more step); the second ink, once the wordmark is there to carry it; the facts block last. A plainer
  state never follows a richer one.
- Wrap a bare `<img>` in `<div class="wrap">`. Why: the audit reads a bare image in the canvas as a plate on paper
  and reports its edges.
- Test it: a fresh judge sees each pair of neighbouring steps unlabelled and shuffled, at full size and at 300 px,
  and must prefer the later one for every pair.

## Never

- **Never an artist's concept as a photograph, a generated astronaut, or a record made up for a generated
  photograph** (space-age-pictures.md). In its fallback, if NASA has no frame of the subject, say so and offer the
  nearest one. Why: the words are the record, and a frame number or a caption invented for a picture that never
  happened is a fabricated one.
- **Never chrome or gradient lettering, rainbow stripes, a mission patch, a glow, a lens flare, or stars added to
  a frame that has none.** Why: each is a costume, and together they are the pastiche this look replaces.
- **Never a material on the wordmark,** whatever a finish's recipe offers a picture that has none: take a frame that
  has the material in it (step 2). Why: metal where the photograph has metal is the record made visible; metal on
  the lettering is the costume above.
- **Never print a number you cannot point to in a NASA page** (a stamp's value is the letter rate in step 6's
  list), and never NASA's insignia, logotype or seal.
- **Never a second hot colour, and never pure black or pure white:** the sheet is `#101114`, the light ink bone.
- **Never kit furniture** (step 7's list). Why: it is the one thing judges call templated on a piece they otherwise
  call hand-made.

## Deliver

The piece (`out/piece.png`, `out/piece-phone.png`), the idea in one line, its press, each fact with its page, the
photograph (generated, with its request and that no real mission, vehicle or person was photographed for it, by
generated-pictures.md's "Record it"; or from the fallback, its frame number, title, date and URL from
`pic/sources.json`, "public domain, NASA"), any number NASA gives two ways, and the last blind check's ranking. With
`render --steps`, the step images too.
