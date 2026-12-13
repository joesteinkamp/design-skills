# Words, sets and checks

What every poster in these looks shares: hard tech, supergraphics, soft focus, magazine cover and American
dynamism. The look's own page decides the picture,
the palette, the type and the layout; this page decides whose facts go on the sheet, how small type may be, how a
set of pieces differs, and how a render is checked. Where the look's page gives a number for the same thing, the
look's page wins.

**Contents:** Whose facts · Words · Small type · A set · Render and check · Deliver

## Whose facts

Before any layout, start `<dir>/notes.md` and answer this:

```
Whose piece is it?
├── Theirs: their event, shop, band, product, works, friend
│        → Every fact is theirs. Use each one they gave (what, when, where, who, how much). Never invent a date, a
│          venue, a price, a name or a figure. A slot with no fact stays empty; if the look cannot stand without one
│          (its one number), ask for it once.
├── A real subject they named: a festival that happened, a machine that exists, a pattern book, a place
│        → Fetch its facts (its own site or record, its Wikipedia article and the sources that cites) into notes.md,
│          each with where it came from. Never from memory. A figure goes on only when the primary record gives it
│          or two sources agree.
├── A kind of thing with no name and no facts: "a poster for a bike workshop's tune-up weekend"
│        → It may be theirs. Ask once whose it is and for its facts (name, date, place, price). When they say to make
│          them up, or nobody can answer, it is nobody's.
└── Nobody's: "a supergraphics poster", "something in soft focus", a sample
         → Fiction, and the line that delivers the piece says so. The rules below keep fiction from reading as a lie.
```

Fiction, when the piece is nobody's:

- **An invented name is a place and a trade, two words or more** ("Port Hadley Shipyard", "Sokol Hall"), and two
  names in one job never start alike. Never one dictionary word as a title or a brand: every good one is already
  somebody's. If the session can search, search the name once and change it when a real maker, venue or magazine
  carries it. Why: a critic looked up an invented magazine's one-word title and found real magazines under it; two
  invented venues that both began "North" read as one template.
- **Figures agree with each other and with arithmetic,** worked in notes.md: 60 Hz is 16.67 ms a cycle; a six-day
  race prints six dates, not seven; an issue numbered 07 is not "the debut issue". Why: each of those was caught by
  a critic who checked, and one wrong figure is what a viewer writes a comment about.
- **What is real stays real:** a sunrise is computed for the place and day, a motif keeps its source, a photograph
  keeps its record. Only the event, the maker and the venue are invented.
- **Never a real brand, magazine, team, venue or person as the piece's own,** and never a maker's mark left readable
  on a photographed object.

## Words

- **A headline names the thing, states a fact with a number in it, or says plainly what happens** ("Flowers expected
  Saturday"). Never a twist or a tagline: "X, on purpose.", "forecast: flowers.", "Built to walk out of the lab.",
  "Not made to blend". Why: critics named each of these as a stock headline, and a line that fits any subject is
  the first thing that makes a sheet read as generated.
- **Nothing a pedant can correct.** "The last party of the century" on 31 December 1999 is wrong by a year; "the
  last party of the nineties" is true. Read every claim once as the reader who knows the subject best.
- **Nothing is printed twice** on a sheet (a giant "40 kg" and a payload row of 40 kg), and no line of copy repeats
  across a set ("Nightly from 8 pm" on two posters). Why: judges count each repeat as carelessness or as a template.
- **One form for each kind of thing in a job:** a date range closed up round an en dash ("12–21 July 1974"), one
  clock (8 pm or 20:00, never both), figures with their unit in the unit's own case (`kg`, `ms`, `Hz`, `N·m`, never
  `KG` or `MS` in a line of capitals).
- **A count the picture can contradict stays off the sheet.** Why: a critic counted the rings on a drawn hand
  against "4 x 4 joints" and found 13.
- **Word spaces stay open.** Tracking so tight that "of the" reads "ofthe" was named a defect; open the word space
  before tightening the letters.
- Spell-check every line, and read each figure against notes.md once more before the last render.

## Small type

Small type has two jobs, and each has its own floor, as a share of the sheet's width:

| Job | Floor | On a 1080 sheet | On a 1240 sheet |
| --- | --- | --- | --- |
| A line the viewer must act on: when, where, how much, a name | 3.4% | 37 px | 42 px |
| Furniture: a credit, a code, a list, an imprint | 1.7% | 18 px | 21 px |

- Cut words before shrinking type. A list too long to set at its floor is cut to what fits (six names and "and 35
  more"), or left off. Why: a directory of forty names came out as "grey static on a phone", and facts set at 2% of
  the width measured 7 px tall on a phone.
- Furniture must never be needed. If the sheet fails without a line, that line is the first job, not the second.
- Small type sits on calm ground: no texture, dot, line or scuff within its own cap height of a letter. Why: a dot
  beside a corner label read as a bullet, and a scuff beside a word as punctuation.
- **Nothing that reads as interface:** no pill or rounded tag with a shadow, no row of boxes like tabs, no toggle, no
  arrow button, no four-point sparkle. Why: a date in a dark rounded tag was called "a black button-shaped pill, the
  strongest AI tell in the set", and the sparkle now reads as an assistant's icon.

## A set

More than one piece in a job, or in a session: before placing anything, write each piece's row in notes.md. The
look's page names what goes in the second column (its carriers, devices or grounds).

| Piece | Carrier, device or ground | Headline: its form and where it sits | Facts: where they sit and how they are set | The one idea |
| --- | --- | --- | --- | --- |

- No two rows share more than one column after the first. Change the layout, never the look: the palette, the faces
  and the texture are what make the pieces one set.
- No two pieces end the same way (a centred two-line foot, a footer of phrases split by dots) or open the same way.
- One giant number in a set, unless the look's page says each sheet carries one.
- Why: in every one of these looks a judge's first complaint about three pieces side by side was the same one,
  "one template filled three times", "one poster three times", "one preset with new words", even while ranking the
  set first. The system is the look; the skeleton must differ.

## Render and check

```bash
node <kit>/print.mjs render <dir>          # out/piece.png (2x), out/piece-phone.png, check and PROBLEM lines
```

1. Fix every `PROBLEM` line, except the false alarms the look's page lists (a fitted line's box is taller than its
   ink; a screened picture has no edge).
2. Open `out/piece-phone.png`. In three seconds: say which look it is, name the subject, read the headline. Then read
   every line of the first job aloud. A line you cannot read is too small or on the wrong ground.
3. Open `out/piece.png` at full size (`print.mjs look <image> --box x,y,w,h` enlarges a region) and walk it:
   - the margins: every block on the look's margin, and the margin under the last line equal to the sides;
   - near-misses: two edges, baselines or columns that miss each other by 4 to 16 px are errors, never choices (a
     14 px miss between a frame and a rule was the first defect a critic found). Line them up or separate them by a
     margin;
   - edges: a shape either runs off the sheet or keeps clear of it by a margin. A shape 8 to 40 px from the trim, or
     an edge that misses a corner by a sliver, reads as a mistake;
   - no two letters touch that the face did not join, and no letter reads as another at phone size;
   - every figure against notes.md.
4. tells.md: its four tells, then its blind check, among the swipe file's posters when there are 4 or more. Without
   them, its blind check is this one. A fresh agent gets only `out/piece-phone.png` and this: "Name this poster's look in two or three
   words. What reads as cheap, generated, templated, or like some other look? Name its three weakest things." Fix
   what it names and repeat with a new agent until it names the look (its own name, or the plain words the look's
   Goal uses) and calls nothing generated or templated, twice running. Why its first answer matters: a sheet the
   viewer files under another look has failed, however well it is made. With no way to start a fresh agent, skip
   this step and say so in the line that delivers the piece. Never report a blind check that did not run, and
   never answer its question yourself: you know the look's name.

## Deliver

`out/piece.png` and `out/piece-phone.png`; the idea in one line; whose facts it carries, or that it is fiction; the
credit and licence of every picture from `pic/sources.json`, and which picture, if any, is generated; `notes.md`; and
what the last blind check said.
