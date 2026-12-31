# Hard tech

The hard tech look: a machine seen through, as an X-ray on a black sheet with one joint lit in safety orange, its
name in a heavy grotesk fitted to both margins, and its data in mono so small it reads as texture. The sheet a
hardware maker's engineering office would print. Read it whole before making one.

**Contents:** Goal · 1. The machine, its record and the one number · 2. The picture · 3. Which sheet this is ·
4. Sheet, ink and the one orange · 5. Place the picture, then the frame and the type · 6. Light the joints the sheet
names, then draw the leaders · 7. Words · 8. Render and check · 9. A set · Never · Deliver

## Goal

A sheet that is read twice. From across a room: a machine glowing at one joint, a name, one orange. From a hand's
width: an engineering record in which every figure agrees with the others and every line ends on the part it names.
It is judged on a phone beside the best hardware campaigns, and it fails in four ways:

- **The stock glass robot:** a whole translucent humanoid, posed, every joint lit alike.
- **The generator's tells:** toes on a machine, a lens that reads as an eye, four lit joints on one finger and three
  on the next.
- **A figure the sheet contradicts:** a count the drawing disproves, a number printed twice, a label whose line
  misses its joint.
- **One poster three times:** a set whose sheets share a layout, or show three different machines under one name.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/hard-tech/` folder (`<style>` below): `xray.py` (the picture's tool), `hard.css` (the
palette, the three voices of type, the frame), `hard.js` (the leader) and `template/poster.html`. Giant type is
placed by its ink with the kit's `/kit/lib/fit.js`. Finding, making and repairing the picture is in
[hard-tech-pictures.md](hard-tech-pictures.md). Whose facts go on the sheet, small type, sets, the render and what
to deliver are in [words-sets-checks.md](words-sets-checks.md); this page adds only what is this look's own.

The sheet has one margin on all four sides, 0.05 of its width. Sizes on this page are CSS px on the template's
canvas, where that margin is 54 px: on another sheet, scale them by the ratio of the widths.

## Steps

### 1. The machine, its record and the one number

Start the piece and a notes file before any layout:

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/hard.css <style>/hard.js <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

In `<dir>/notes.md` (words-sets-checks.md, "Whose facts", says where each fact may come from) write the machine's
record: its name or code, the job it does, every part that moves by its own name (hip, knee and ankle actuators; a
tendon-driven finger; a wrist of two axes), and six figures or more with their units: what it carries or holds, a
force or torque, a speed, a range or a duration, its mass, a response time, a sealing rating, where and when it is
tried.

Then find the one number. Two questions produce it:

- **Which figure is the reason the machine exists?** A load carrier's payload. A hand's grip. A leg's response time.
- **Which joint makes that figure?** That joint is the one the sheet lights (step 6), so the number and the glow
  point at the same part.

One to three figures, a unit, and one word that says what the number measures. Why the word: a bare "40 kg" beside a
lit knee was read as the knee's own weight; "Payload" over it ended that.

### 2. The picture

Follow [hard-tech-pictures.md](hard-tech-pictures.md): the person's own render, drawing or product photograph
first, a generated X-ray only when there is none. Whatever its source, one picture must pass, in order:

1. **One mechanism doing one job fills it:** a leg from hip to ankle, a hand and its forearm, one actuator. Never a
   whole humanoid standing in a pose. Why: critics called the whole translucent figure "the stock glass robot
   look"; a single mechanism cropped until it fills the frame is a drawing from somebody's office.
2. **It reads at 330 px wide:** you can name the mechanism and see where it bends.
3. **Its ground is true black** (after `xray.py`), so it can be screened onto the sheet and leave no box.
4. **Its joints can be counted, and each limb has the same count.**
5. **A pair is not a copy.** Two limbs of a pair stand in different poses (one a step ahead, one bent), or the
   picture holds one limb. Why: two matching legs side by side were read as "one render pasted twice".

Then `xray.py glows pic/machine.jpg` prints every lit joint's centre. Keep that list: step 6 places rings from it.

### 3. Which sheet this is

```
What is the sheet for?
├── naming it: a launch, a trial, a model, an open day   → NAME: the band, the name fitted to both margins, dates,
│                                                           a short spec table, the picture beside them, one
│                                                           leader, the one number with its word and its unit
├── showing how it works: its parts, its joints          → DIAGRAM: the picture whole and as large as the sheet
│                                                           allows, three to five leaders, a parts table whose
│                                                           last row is the one figure in orange. No giant number
└── one claim, and a product photograph exists or can    → ORANGE: the product photographed on the safety-orange
    be made                                                 backdrop, full bleed; one sentence in sentence case;
                                                            one small figure with its word. No X-ray, no leader
```

A single poster is a NAME sheet unless the request is about how the machine works or about one claim. Why three
jobs: two X-ray sheets that each ended in a giant number were called "one poster three times"; a sheet's job
decides what it leaves out.

### 4. Sheet, ink and the one orange

| Part | Value | Rule |
| --- | --- | --- |
| Sheet | `#0a0a0b`, `ground-texture="flat"`, under `<div class="dots">` (a dot every 27 px at 10%) and `<print-grain amount="0.14" size="1.1">` | The black is never flat and never `#000` |
| The one colour | safety orange `#ff5512` | Nothing else has a hue: `xray.py` turns every glow to it and takes the colour out of everything else |
| Type | white `#f2f0ea` | Names, dates, the number |
| Data | grey `#a5a199`, its values in the white | Mono capitals, 18 px, tracked 0.08 em |
| A band | panel `#171718` | One step up from the sheet, under the name band only |
| The orange sheet | ground `#ee6018`, white type, data in near-black at 86% | The photograph's backdrop is turned to this exact orange (pictures page) |

- **Orange marks where the eye should go:** the lit joint, the unit of the number, the square at the end of each
  leader, and one line of the name block (the band's words or one date). Nothing orange is decoration: no orange
  rule, frame or panel on a black sheet. Why: the look works because orange means "this is the part"; a sheet with
  orange everywhere has no lit joint.
- **Grain is the only texture.** No scratches, glitch, scan lines, chromatic splits, lens flares or sparkles. Why:
  each is an effect with no fact in it, and together they are what a generated "tech poster" looks like.

### 5. Place the picture, then the frame and the type

**a. The picture first.** It is `<img class="xr" id="xr">`, placed by `left`, `top` and `width` in sheet px. Size
it by the machine, never by the picture's box: the box's black margin counts for nothing and may hang off the
sheet. Why: a box that covered half the sheet held a machine a fifth of it, and the sheet was read as a spec sheet
in heavy type with a small figure beside it, which is another look's poster (American dynamism).

- NAME: the machine stands in the right 55% of the width, from under the name's hairline to the foot, its outer
  edge on the right margin, and the machine itself (everything in the picture that is not black) spans 45% of the
  sheet's width or more. A machine too tall for that is cropped, never shrunk: the limb's working half fills the
  width and the rest fades out (below).
- DIAGRAM: it stands in the middle at the full height between the head and tail hairlines, with black on both
  sides for labels.
- A limb that would cross the tail hairline fades out above it: `xray.py fade` (pictures page), or a mask on the
  `<img>` (`mask-image: linear-gradient(to bottom, #000 78%, transparent 90%)`). Why: a solid sleeve crossing the
  foot rule read as unfinished, and a rule that stops at the picture as a rule that broke.

**b. The frame, the same on every sheet** (already in the template; fill its four corners from notes.md):

| Corner | What it says | Never |
| --- | --- | --- |
| Top left | the maker | a slogan |
| Top right | the sheet's own code (a model code and a revision) | a code that appears nowhere in notes.md |
| Bottom left | one line of the record: the trial, the programme, the year | a second slogan |
| Bottom right | `Sheet 01 / 01`: the count of sheets that exist | `03 / 03` on a single poster: a number that counts nothing |

A 1 px hairline at 32% white closes each band: under the corners (y 88), under the name, round the table, over the
foot (y 1372). Every hairline that spans the sheet runs margin to margin unbroken.

**c. The name (NAME sheet).** Under the band (orange capitals on the panel: what the machine is, three or four
words), the name is one line whose INK starts on the left margin and ends on the right:

```html
<div class="band nm org">High desert field line</div>
<div class="stack" id="name" data-x="54" data-y="206" data-w="972"><span class="nm" data-track="-0.03">Stride</span></div>
<div class="hair" style="left:54px;right:54px;top:calc(var(--name-end) + 30px)"></div>
```

The stack writes `--name-end`, the name's baseline, onto the sheet; hang the hairline, the dates and the table from
it (`top: calc(var(--name-end) + 60px)`), so a longer or shorter name moves everything under it. A name of four to
eight letters. A longer one is set narrower (`style="font-stretch:75%"`, down to 62.5%) or the sheet takes the
machine's code instead. Why by its ink: at this size a letter's side bearing is 20 to 40 px, and a name set by its
box never sits on the margin a critic measures.

**d. The one number** sits in the largest black corner the picture leaves, on the margin, never over the picture:

```html
<span class="fit nm" data-x="54" data-w="0" data-size="44" data-y="1016">Payload</span>
<span class="fit xb" id="n" data-x="54" data-w="440" data-mid="1195" data-cap="0">40</span>
<span class="fit nm sent org" data-x="510" data-w="0" data-size="60" data-baseof="n">kg</span>
```

`data-w` is the figures' ink: 220 for one figure, 440 for two, 600 for three. The word sits 30 px over the figures'
top, the unit 16 px after their right edge on their baseline (`data-baseof`), in the orange, in its own case.

**e. The table.** Mono rows 34 px apart between two hairlines, each a key of one word and a value that starts at
one x (`<span class="mi row">Range<b>30 <span class="u">km</span> per charge</b></span>`). Three to five rows. On a
DIAGRAM its last row is the one figure (`class="mi row sum"`), in orange.

**f. Two left edges and no third.** Every block starts on the margin or on the table's value column; a block that
starts anywhere else is moved to one of the two. (A leader's label is placed by its leader, step 6.)

**g. The other two sheets** (their parts are in the template, commented):

- DIAGRAM: the machine's name or code in `.nm` at 50 px on the left margin under the head hairline, and what the
  drawing is ("Joint map") as the bottom-left corner's line, never as a headline. Labels hang on the two margins
  (a leader without `to`). The table is 270 px wide (`class="mi row ends"`) in a black corner, clear of the picture.
- ORANGE: `<print-canvas class="o" ground="#ee6018">` with the photograph full bleed (`<img class="ph">`), no dots
  and no X-ray. The sentence is `.nm.sent` at 96 px in white, three or four short lines on the backdrop's plainest
  side, its stems on the margin; its one figure and the figure's word sit over it at the size of the sentence's
  capitals; `<print-grain amount="0.12" size="1.1">`.

### 6. Light the joints the sheet names, then draw the leaders

A render comes back with every joint glowing. Decide which stay lit:

```
For each joint `xray.py glows` listed:
├── the joint the one number is about        → full strength: leave it
├── another joint a leader on this sheet names → about half: xray.py dim pic/machine.jpg --at "x,y,r,0.5"
└── every other joint                         → put out: xray.py dim pic/machine.jpg --at "x,y,r"
```

Both of a pair (two knees) are one joint. A drawing or a photograph has no glows: light the same joints with
`xray.py glow --at "x,y,r"` (`,0.5` for the second kind). Why: a critic called ten finger joints lit alike "stamped
on". A glow says "look here"; when every joint says it, the sheet has no subject, and the number has no joint.

Then one leader for each joint the sheet names:

```html
<ht-leader of="xr" at="0.356,0.509" r="30" side="left" to="524">
  <b>Knee actuator</b><br>310 <span class="u">N&middot;m</span> peak
</ht-leader>
```

- **`at` is the centre `glows` printed,** as fractions of the picture, and `of` is the picture's id: the ring then
  lands on the glow wherever the picture is placed. Never place a ring by eye. Why: a ring 10 px off its joint was
  called a defect.
- **`r`** is the glow's own radius on the sheet (what `glows` printed, times the picture's width on the sheet over
  its width in px), between 13 and 45.
- **The label is two lines:** the part's name in `<b>`, then its one figure with its unit. It stands on `side`, 12 px
  beyond the square where the line ends (`to`, a sheet x), or, without `to`, it hangs on the sheet's margin.
- **Give `y`** (the sheet y of the label's first line) to step labels apart; the line then runs level from the label
  and turns once toward the ring.
- **Leaders never cross** each other, the type or another part of the machine. Start from the outermost joint on
  each side and work inward; put a label on the side with the most black.
- **How many:** one on a NAME sheet, three to five on a DIAGRAM, none on the ORANGE sheet.
- A joint a DIAGRAM names but does not light takes `class="quiet"`: a grey ring and a grey square.

The leader draws a dark casing under its ring and line. Why: a white hairline vanishes where it crosses the pale
shell, and a critic read two such lines as stopping 18 px short of their rings.

### 7. Words

words-sets-checks.md's "Whose facts" and "Words" hold. This look's own:

- **A title is the machine's name or its code.** On the ORANGE sheet the sentence carries a number or a named part
  ("Holds 22 kg at the fingertips."), never a line that would fit any machine. Why: critics called two titles stock
  phrases, and both were sentences with no part and no figure in them.
- **A row is a key and a measured value:** "Range / 30 km per charge", never an adjective ("Rugged").
- **Every figure agrees with the picture as well as with the others:** a table that says two axes labels a wrist
  that shows two. Leave out any count a viewer can check against the drawing and lose.
- 25 to 45 words on a sheet, the corners included.

### 8. Render and check

Render and walk words-sets-checks.md's "Render and check". Then this look's own walk, at full size:

- every ring sits on its glow (`node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h` on each), every line
  starts on its ring's edge and ends in its square;
- count the lit joints on every limb: the same on each;
- the tail hairline runs unbroken from margin to margin, and any limb has faded out above it;
- no box round the picture: on the phone copy, its black is the sheet's black on all four sides;
- on the phone copy the machine is seen before any word, and on a NAME sheet it spans 45% of the sheet's width
  or more (step 5a). When the type is read first, crop in on the limb's working half;
- the unit sits on the figures' baseline and keeps its case.

### 9. A set

In words-sets-checks.md's table, the second column is the sheet's job: NAME, DIAGRAM, ORANGE. Never two sheets
with one job.

- **One machine.** Every X-ray sheet crops its part from ONE picture of the machine, or from pictures made in one
  request of one mechanism. The ORANGE sheet's photograph shows a part no X-ray sheet shows. Why: critics laid two
  sheets side by side and saw that the legs on them were different machines.
- **One giant number in the set,** on the NAME sheet. The ORANGE sheet's figure is no taller than its sentence's
  capitals. Why: two sheets that each led with a giant figure and unit were named as the set's repeat.
- **The figures agree across sheets,** and the sheets are numbered in the order they are shown (`Sheet 02 / 03`).

## Never

- **Never a second colour, a gradient ground or a coloured X-ray** (blue shells, yellow glows: renders come back
  with both). Why: one orange is what makes the lit joint a signal.
- **Never a picture in a box:** an X-ray whose black is not the sheet's black, or a photograph inset on a ground of
  another orange.
- **Never the machine left out, and never a person in the picture.** The sheet is black, or the one orange, and the
  machine itself is on it, seen through or photographed alone. Why: type, rules and a grid without the machine,
  or a photographed body under one colour, are other posters; this one is the hardware.
- **Never every joint lit, and never a ring placed by eye.**
- **Never a weapon, a soldier or a flag the person did not ask for.** The machine carries, grips, walks, lifts or
  measures. Why: one of them turns an engineering sheet into a recruiting poster, and that is not the piece asked for.
- **Never let an image model draw type, a number, a leader or a table.** Type is live HTML; the model makes the
  machine and nothing else.
- **Never copy a reference poster's words, picture or layout,** and never give a reference image to an image model.

## Deliver

What words-sets-checks.md lists, and: the one number and the joint it lights, where the picture came from (theirs,
or generated) and every repair made to it.
