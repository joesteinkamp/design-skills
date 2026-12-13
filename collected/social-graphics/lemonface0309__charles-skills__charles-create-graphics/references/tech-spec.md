# Tech spec

The tech spec look: a piece of technology's datasheet, made into a poster. The thing's name is stacked giant in a
drawn face and its code set giant somewhere else; flat panels of one saturated accent cross each other and the type;
dozens of tiny capitals hang on the edges of things among two or three kinds of small mark; and depth sits behind
everything: a pale ghost on white, a photograph of the subject's world faded into grey, or a glow on near-black.
Read it whole before making one.

**Contents:** Goal · 1. The subject, issued as a product · 2. The ground, the accent and the voice · 3. The picture
and its depth · 4. The two giant blocks · 5. Zones, panels and the margin · 6. The fine print · 7. The marks ·
8. Texture, render and check · A set · Never · Deliver

## Goal

A sheet the thing's maker could issue with it: its name shouted, its fine print whispered, every millimetre of the
sheet used. It is judged on a phone beside the seven tech posters it was taken from. Sheets made from this page
out-ranked those originals for craft (mean place 3.0 against 8.3 among eleven), yet a critic told that some sheets
were copies picked out every copy, in five rounds out of five. What gave them away, and what the originals do instead:

- **Stock display type.** A stencil or techno font read as "a plain heavy grotesk with thin lines sliced across it",
  and letters patched onto a grotesk read as bugs. The originals' display faces are drawn, with notches and ink traps.
- **Parts kept apart.** Boxes tiled on flat white or on a two-column split, an opaque accent panel that prints over
  nothing. The originals collide their parts, and their accent prints see-through over the picture and the type.
- **Tables to be read.** KEY: VALUE columns, a leader table, a log, a what-it-is line with loose leading. The
  originals scatter short capital fragments as texture and set their big lines solid.
- **A picture left as it came.** A whole line drawing in its box, a pale flat photograph, a glossy render in a
  rectangle. The originals crop the picture into a hard shape and print it with grain and contrast.
- **One skeleton three times.** The same label lines, panel job, stat box and caption voice on every sheet of a set.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts are
in the skill's `style/tech-spec/` folder (`<style>` below): `tech-spec.css` (the palette, the four grounds, the type
voices, panels, tabs, chamfers, turned lines, the faded photograph, the lit window), `tech-spec.js` (the drawn marks,
and the `spec` checks the render prints), `lines.py` (a line drawing into a mask), `fonts/` (the two display faces,
Wallpoet and Tektur, under the SIL Open Font License) and `template/poster.html` (a box of parts with their syntax,
not a layout). Giant lines are fitted by their ink with the kit's `lib/fit.js`. What every poster in the newer looks
shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it applies, and wins where
the two differ: here the fine print is texture far under that page's floors, its units are capitals, and a codename
is one word.

## Steps

### 1. The subject, issued as a product

```bash
node <kit>/print.mjs new <dir> --format poster
cp -R <style>/tech-spec.css <style>/tech-spec.js <style>/fonts <dir>/
cp <style>/template/poster.html <dir>/piece.html     # its canvas has a 24 px margin
```

Sizes in px on this page are CSS px on the template's canvas: on another sheet, scale them by the ratio of the
widths.

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/notes.md`, each line with where it came
from: the thing's maker, its name, its class and role, a code of letters and digits (a real subject's own
designation, like SR-71, is its code), 5 to 8 specs with units (work the arithmetic), and the 3 to 5 kinds of record
it has: a status, a sector, a standard, a mission, an operator. Print most of them.

- **A real subject's record** comes from the web, each fact with its source. Its operator is named in the fine
  print, never shown by its logo.
- **A made-up subject** gets a made-up maker, never a real firm (search the name once), and no town or coordinates
  of its own: any coordinates are its world's (a sector, a grid, a test range). Why: invented makers pinned to real
  coordinates read as generated.
- **The name is one word, or two, with its code**, as on all seven originals (a codename like WAYFINDER with
  WFND-1734). This overrides words-sets-checks.md's "never one dictionary word": the code makes the name this
  product's.

Why a code: on these sheets the code is the machine's real name, and the second giant block is built from it.

### 2. The ground, the accent and the voice

The picture decides the ground (step 3 and the pictures page say which picture). Put the ground's class on
`<print-canvas>` and its colour in `ground`, with `ground-texture="flat"`:

```
What is the picture?
├── a line drawing or icons                → light, #FDFDFD oklch(0.993 0 0): white 30 to 67% of the sheet, a pale
│                                             grey #DCDCDC zone (18 to 24%) where the sheet has one, ink #131314 5 to 11%
├── a photograph of the subject's world    → grey, #D0D0D0 oklch(0.856 0 0) round the photograph faded to tones 180 to
│                                             235 of 255; ink #101010
├── a photograph or render of the subject,  → dark, #141211 oklch(0.184 0.005 28), about 40 to 50% of the sheet; type
│   or a glow                                  #F2F3F1, 6 to 14%
└── none: the accent is the picture        → field, #0C0B0B under a grainy field of the accent falling to black
```

- **One accent**, saturated, chroma 0.18 to 0.27, over 8 to 31% of the sheet as seen (what nothing covers), from the
  subject's world: cobalt #1014DA oklch(0.414 0.270 266); lime #B8F668 oklch(0.902 0.184 129), with black or navy
  #131031 type on it; red #F52F2E oklch(0.628 0.231 27); red-orange #F0573C oklch(0.658 0.194 32) as a glow;
  orange-red #DF3D11 oklch(0.599 0.205 35) as a field. Another hue at the same chroma when the subject asks. Set it on
  the canvas, `style="--accent:#f52f2e"`, with `--on-accent:#131314` on a light accent.
- **It shows at three sizes:** a panel or field, a giant block, the small marks. On white a light accent (lime)
  carries the panels and type printed see-through over them (`.over`), and the giant blocks go black or navy.
- **The small type's voice,** one a sheet, a class on the canvas beside the ground's: none (Mona Sans 500 at 11.5 px,
  JetBrains Mono 500 at 10.5 px for codes), `v-mono` (Space Mono Bold at 10.5 px for every line) or `v-sans` (Mona
  Sans for every line, codes in its tabular figures). Separators: a slash, a colon, a dash or a wide space, one or two
  a sheet, never a middle dot. Why: the originals vary the voice (grotesk only on four, mono with grotesk on two, a
  heavier mono on one), and one caption system across three copies gave all three away.

### 3. The picture and its depth

Read [tech-spec-pictures.md](tech-spec-pictures.md) now: what the picture must be, where it comes from, and how it
becomes a drawing, a faded ground or a lit window.

Depth goes behind everything. Why: all seven originals have it, and a flat ground with a framed picture was the
first thing a critic named.

- **White or grey: a ghost** 3 to 9% lightness off the ground round it (#E2E2E2 on white, #BDBDBD on grey), cut by
  the sheet's edges and the panels (4 of 4 light originals). On white it is the picture again at 1.5 to 3 times its
  size, or rings (`<ts-rings class="ghost">`). On grey it is a giant word, the code or a word from its world (CRYPTO,
  ANDROMEDA), capitals 12 to 25% of the width, over the faded photograph.
- **Dark: light** (3 of 3 dark originals): a glow of the accent rising from one edge over 30 to 50% of the height, a
  photograph or render in a window over 25 to 50% of the sheet (25% beside a glow), or both.
- **A drawing** lives on a panel or the white ground, over 15 to 45% of the sheet. **A photograph or render** sits in
  a window cut on a diagonal or chamfered, brackets at its corners, and crops the object. The subject's own
  photograph keeps its full range, near-black to near-white; the faded grey ground is its world's, never the subject.

### 4. The two giant blocks

The name and its code, each set giant, in different zones, never one stack. Place them right after the picture, then
cut the rest of the sheet into zones round them. Why: a straight line is a wordmark; a stacked block is drawn, and
type printed on the picture makes the sheet one object.

- **The hero, the bigger block,** has capitals 10 to 18% of the width, stacked in 2 to 4 rows split mid-word or by
  word, each row's capitals 0.05 to 0.3 of a capital below the last's ink (six of seven originals). Or it runs as one
  stencil line up an edge, and the other block is stacked.
- **The hero is set in a drawn face,** so it works as a picture (six of seven): `.giant.stencil` (Wallpoet,
  thickened, its cuts changing letter by letter; capitals 0.575 of the size; tracking 0.02em; rows of 2 to 4 letters,
  each its own fitted line at one `data-size`), `.giant.techno` (Tektur Black, cut corners; capitals 0.70 of the size;
  tracking -0.02em; rows split mid-word), or on a dark sheet `.giant.wide.soft` (white, blurred 1.2 px into its glow,
  in the glow's brightest band). `.over` makes any of them see-through. Never letters patched onto the grotesk (a bar
  on a 7, a cut N, a foot on a Y) or slits laid over it: critics read patches as bugs ("SR-771") and as fakes.
- **The other block** is the heavy grotesk set straight, capitals 6 to 13% of the width: `.giant` (Mona Sans 860 at
  width 106, capitals, -0.035em); on a dark sheet it may go wide (`.giant.wide`: 760 at 125%). Never condensed.
- **Never a masthead** across the top (0 of 7). The name sits in the bottom third, up an edge, or mid-sheet.
- **One block is printed over the picture,** the glow or the ghost where it is densest (7 of 7), never beside the
  picture in open ground.
- **The name or the code comes back two or three more times** at other sizes (6 of 7): in the what-it-is line, a
  turned label, a black box or the fine print; one may repeat as a row of small type along an edge (`.runs`). Why: a
  product's paperwork says its name everywhere, and the echo down the scale ties the giant blocks to the fine print.

```html
<span class="fit giant techno" data-x="560" data-w="0" data-size="190" data-y="160" data-track="-0.02">Hel</span>
<span class="fit giant techno" data-x="560" data-w="0" data-size="190" data-y="306" data-track="-0.02">ix</span>
<span class="fit giant acc" data-x="24" data-w="520" data-y="900" data-track="-0.035">XR-000</span>
<div class="turn-up" style="left:24px;top:1326px"><span class="fit giant stencil" data-x="0" data-y="0" data-w="1100" data-track="0.02">Name</span></div>
```

`fit.js` places a line by its ink: `data-x` and `data-w` are the ink's left and width, `data-y` its capitals' top, and
`data-w="0"` with `data-size` fixes the size, so stacked rows share one. A turned line's wrapper puts its ink's corner
at left/top: `.turn-up` reads upward (left is the ink's left edge, top its bottom end), `.turn-down` downward (left
is the ink's right edge, top its top end). `fit.js` doesn't measure the stencil's thickening stroke (0.04em), so its
ink runs about 6 px past where it was placed: inset it, then measure it (step 8).

### 5. Zones, panels and the margin

- **3 to 5 zones of different width and matter:** an accent panel, the picture, open ground, a pale grey field.
  Never full-width rows down a centre axis.
- **Panels are flat:** one or two in the accent; besides them at most one black (`.panel.black`) and one pale grey
  (`.panel.pale`). A panel may hang a small tab (`.tab`) or lose a chamfered corner (`.cut-br`, `.cut-tl`, `.cut-tr`,
  `.cut-bl`).
- **Every part crosses another** (7 of 7): a panel, window or drawing overlaps another part or a giant block by 24 px
  or more (a black box half off a panel's corner, a giant block across a panel's edge); a mark cluster sits on a
  corner; the leader list and the what-it-is block hang on a panel or the picture. Never two panels side by side,
  edge to edge or on a gutter: critics read tidy tiles as a template. Only fine print stands on open ground. Why:
  overlaps make one assembled object.
- **The margin is 24 px** (2.2% of the width): fine print, marks and the giant blocks' ink run right up to it, and
  big shapes (panels, the ghost, a field, a photograph) bleed off the edge. Why: a datasheet uses every millimetre.

### 6. The fine print

- **Capitals, units too** (44.82 HZ; five of seven originals set every small line so), at capitals 0.5 to 0.9% of
  the width. This overrides words-sets-checks.md's small-type floors and its units' case: the originals' fine print
  is the texture of a machine's paperwork, and the jump from it to the hero is what makes the name huge.
- **6 to 9 capital heights a sheet,** from the fine print to the hero. The steps between come from the what-it-is
  line and the middle sizes (`.mid`, Mona Sans 700 at 16 to 48 px: turned labels, a black box's code, echoes), never
  from a second hero (a big figure like "300 km").
- **12 to 50 small lines** (the what-it-is line and turned labels included), in 6 to 16 blocks of different forms: a
  label and its value (HEIGHT 4.2 M), a code or coordinate, a phrase of 2 to 6 words, a paragraph of 3 to 6 lines (two
  at most, each a claim or a definition), a leader list (`.leaders`, on one sheet in three at most). Never three
  blocks of one form in an even column; 2 or 3 blocks of 2 to 6 words turned up an edge (`.up`, `.down`).
- **The thing's own system voice:** statuses, readings, builds, grid references, never a writer explaining it.
  Critics read polished explainer copy as generated: specs as phrases ("4.40 M BETWEEN THE AXLES"), a paragraph on how
  it works. No label pattern ("X // BUILD", "X WORKS", "REV. B", "STATUS:" over "MODE:") on two sheets of a set.
- **Every block hangs on an edge:** the margin, 24 px inside a panel, or 24 px from a giant block or the picture,
  staggered on different edges.
- **The what-it-is line** (`.what`, Mona Sans 640, capitals, -0.01em): 1 to 3 lines at capitals 1.2 to 5% of the
  width, 3 to 7 words ("256-BIT FINGERPRINT OF DATA"), against a giant block or a panel. Never a boast, and never
  opening the way another sheet's does.
- At most one paragraph in sentence case (`.fine.lc`); labels never. Never a ruled table, a dimension line, a
  numbered callout or one long tracked sentence up an edge.

words-sets-checks.md, "Words", holds for every line otherwise: nothing a pedant can correct, and figures that agree.

### 7. The marks

Two or three kinds a sheet (six of seven originals use 2 to 4), 4 to 8 marks in all (a bracket set round one thing
counts as one), each on a panel's corner or a block's, never alone and never on type:

- dot clusters, die faces of 3 to 5 dots 0.5 to 0.9% of the width (`<ts-dots>`), or a dot grid (`<ts-grid>`);
- 1 to 3 solid triangles (`<ts-tris>`); corner brackets (`<ts-brackets>`), round a window or a reading;
- a hatch bar (`.hatch`); a plus (`<ts-cross>`), beside a coordinate;
- on a dark sheet, hairlines crossing the ground (`.hair`; two of three dark originals).

Never a row of three dots or a numbered callout. Why: a sheet with every kind of mark reads as a kit.

### 8. Texture, render and check

Texture by surface:

- Panels, type, white and flat black stay flat: no paper, no halftone, no grain over a panel or a letter.
- A glow or field: `<print-gradient ... grain="0.08" coarse="1.4">`, noise about 5.5 levels at 1600 px, as the
  originals' 4.6 to 6.9. Its `stops` set where it starts; the kit's default `warp` (0.18) bends its top up one side,
  so measure the glow's height on the render.
- `<print-grain>` 0.15 to 0.3 inside a picture window, and 0.1 on the grey ground, after the faded photograph and the
  ghost and before the panels. A dark sheet with a soft title and no panel ends with `<print-grain amount="0.12">` over
  everything, its title included (the originals grain that sheet whole: noise 1.8 on its black at 1600 px, this 1.9).

```bash
node <kit>/print.mjs render <dir>          # the kit's lines, then this look's `spec` lines
```

1. Fix every `PROBLEM` line. Where the kit misreads this look (a turned line's box, the ghost or an echo row running
   off the sheet, the size count, its 1.2% floor for small type, a picture in a window or under a panel, the faded
   ground's edges), `tech-spec.js` answers with a `check: spec` line, so every PROBLEM left is real. Its own checks
   catch a masthead, fewer than two giant blocks or none stacked, the hero in the grotesk, a name that never comes back,
   sentence case, middle dots, a mark on type, parts that cross nothing or sit side by side, grain on a panel, and
   blocks off the margin.
2. No PROBLEM doesn't mean right. The checks don't see a set, and they miss a fitted giant line past the margin (measure
   each giant block's ink with `node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`), the stencil's stroke, a
   slanted window (read by its box), and a code inside a figure ("112" in "112 kWh") counted as an echo.
3. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png` the name and the
   code read, and the fine print reads as texture, never as grey bars.

## A set

Write words-sets-checks.md's table first. Its second column here is four things: the ground and its picture, the
hero's face and where it sits, the small type's voice and separator, and the accent panel's job. No two sheets share
any of the four.

- **The accent panel's job:** it holds the picture (2 of 7 originals), the giant name (1), a few labels and marks
  (1), or there is no panel (3).
- **The name's place:** the bottom third (3 of 7), up an edge (2), mid-sheet (2).
- **The rarer parts stay rare:** a leader list on one sheet in three; a black box (holding the code, a number alone or
  a status, never a reading with its label: 3 of 7) on one or two.
- Each sheet puts its fine-print blocks in other corners, and no label pattern appears on two sheets.

What holds the set together is the system: two giant blocks, the margin, the tiny capitals and one accent a sheet.
Why: three sheets with the same leader panel, stat box, label recipe and caption voice were "one skeleton three
times", three rounds running.

## Never

- **Never a masthead,** a centred stack of full-width rows, panels side by side or on a gutter, or parts alone in
  their own cells.
- **Never the hero in the stock grotesk,** patched or slit, and never a second hero: a big figure or a third giant line.
- **Never a photograph or render pasted whole** in an upright frame or a band, the glow showing through it, or the
  subject washed out.
- **Never the machine seen through,** an X-ray or a cutaway with numbered callouts: that is hard tech. The drawing is
  an elevation, the photograph or render the outside.
- **Never warm paper, halftone, or grain over panels or type.**
- **Never interface:** no pill, rounded tag, row of tab-like boxes or four-point sparkle.
- **Never a real product's name or code for a made-up subject,** or a real company's logo or insignia.

## Deliver

What words-sets-checks.md lists, with the name and the code in one line, whose record the facts are (or that the
subject is made up), which picture is generated, and the render's last `spec` lines.
