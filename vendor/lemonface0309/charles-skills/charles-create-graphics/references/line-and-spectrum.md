# Line and spectrum

The line and spectrum look: light drawn with a ruling pen at night. One constructed object or scene glows on
near-black, built of ruled hairlines of one weight and flat hard-edged inks, with the spectrum laid down in printed
steps round the printer's wheel and the event's facts in small Japanese gothic and Latin capitals. No photograph and
no generated picture: every part is drawn. Read it whole before making one.

**Contents:** Goal · 1. The facts and the one idea · 2. The build · 3. The ground · 4. The construction ·
5. The spectrum · 6. The light · 7. The type · 8. Words · 9. Render, check, measure · A set · Never · Deliver

## Goal

A sheet that reads as a precise instrument, not an illustration: a Japanese museum's, expo's or company's event
poster of the mid-1980s, where the picture fills the sheet and the type is its label. The look is one designer's
posters of 1982 to 1989; that designer's name, words and pictures never go on a piece.

It was tested in one blind round (7 Dec 2026) beside six of the originals, on a planetarium, a textile exhibition
and a telephone company's optical-fibre line: a critic told that some sheets were copies caught all three and no
original, and a critic judging craft ranked them 7th, 9th and 10th of 11 and called them generated, where it called
every original hand-made. They marked ours down in four ways; the first is answered below (steps 3 and 6) by the originals' own surface,
measured after the round and not yet tested in one:

- **A plotted surface.** A black of one exact value and smooth digital ramps, where the originals' sharp hairlines
  "always meet grainy, soft-focus light". Measured: the originals' black ground drifts 3 to 7 levels of 255 over the
  sheet, and their skies and glows carry a fine grain.
- **Blurred lights.** Soft halos round stars and at a beam's bounce points, "pasted onto hard vectors" and "a
  lens-flare preset", and a glow cut off by a straight edge in open ground.
- **Default type.** An evenly set gothic with the weekday in parentheses, where the originals box the weekday's
  kanji, join dates and labels with long dashes, set the date figures condensed and end on a tiny credit line.
- **A broken floor.** A ground plane whose cross lines keep one spacing all the way down, so its perspective
  inverts.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts
are in the skill's `style/line-and-spectrum/` folder (`<style>` below): `line-and-spectrum.css` (the inks as CSS
variables and the four type voices), `line-and-spectrum.js` (`LS`: the printed spectrum and every drawn part, each
part's options written above its function) and `template/poster.html` (a box of parts, not a layout). What every
poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it
applies, and where both give a number for the same thing, this page wins.

## Steps

### 1. The facts and the one idea

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/line-and-spectrum.css <style>/line-and-spectrum.js <dir>/
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first, and write the facts in `<dir>/notes.md`: the event's name, the
dates, the venue, the organisers and sponsors, in Japanese with the Latin the piece will carry.

Then the idea: one object or relation from the subject's own world, drawn as geometry lit from its edges. The set's
own: a flag's colours as a disc, a triangle and a square; goods or data as chips riding beams across a night sky; a
world as wire spheres over a horizon; a printer's inks as a stair of spectrum steps; an art form as one solid. Find
the subject's own and never reuse these. Never a literal picture of the event: no instruments, people, buildings or
products. Why: the sheet is a constructed object about the subject, and a picture of the thing itself turns it into
an illustration.

### 2. The build

One build a sheet, read from the idea's own shape:

```
What shape is the idea?
├── one movement, a beam, a flow, a rise      → DIAGONAL (6 of 14): one axis at 15 to 45 degrees carries bands,
│                                                beams, rules and a solid's axis; parts run off two or more edges;
│                                                the type tilts with the axis or sits in a band at the top or foot
├── one object, a world, a place at a horizon → STAGE (4 of 14): symmetric about the vertical centre; a horizon or
│                                                a ring's centre at 0.43 to 0.68 of the height, a ruled floor or
│                                                plane below it, one object or a row of small ones above; the type
│                                                in a top band and side columns, or in a band along the foot
└── parts, kinds, a comparison                → BLOCKS (4 of 14): the sheet divided into upright flat fields
                                                 (columns, panels, colour bands on three edges); the picture crosses
                                                 between them; the type in a vertical column or inside a panel
```

A scene (a horizon, moon or mountains) or pure abstraction, 7 of 14 each, decided by the idea. Sizes in px on this
page are CSS px on the template's canvas: on another sheet, scale them by the ratio of the widths.

### 3. The ground

One ground a sheet, decided by the idea:

| Ground | Colour | In the set |
| --- | --- | --- |
| Near-black | `#141412`, oklch(0.19 0.003 100), never `#000` | 10 of 14 |
| A drawn night or dusk sky | `LS.SKY.night` (indigo to pale grey), `LS.SKY.dusk` (navy to a red horizon) | 2 of 14. Always behind ruled parts, a smooth ramp, never a painted object |
| Pale | `#D3CDC1`, oklch(0.85 0.018 85), with black type | 1 of 14 |
| Sky blue between black columns | `#2C92EC` | 1 of 14 |

- Plain ground with no line or shape on it takes 1 to 67% of the sheet (median about 30%), decided by the build.
- **Printed, not plotted: the black is never one value.** On the originals the black ground drifts 3 to 7 levels
  of 255 across the sheet (5th to 95th percentile, measured at 1080 wide on the ten museum copies), slowly, like an
  ink's density, while its fine noise stays under 0.1. Make it with the template's first child, `<print-paper
  color="#141412" cloud="1.3" mottle="0" fibre="0" specks="0" hairs="0">` over the whole sheet (cloud 1 measures 4
  levels, 1.6 measures 6), and keep `ground-texture="flat"` under it. Why: round 1's black of one exact value was
  called generated on 3 of 3, beside the originals' printed black. Leave it out on a drawn sky or the pale ground.
- **Flats, hairlines and type stay clean:** no `<print-grain>` over the sheet, no `.ink-press`, no fibre, flecks or
  paper tooth (`ground-texture="card"` or `"paper"` adds them). The grain belongs to the light (step 6).

### 4. The construction

One construction of 4 to 6 kinds of parts that interlock:

- **Ruled lines of one weight,** 1.5 to 3 px (0.0014 to 0.003 of the width, `LS.SW`), at an even pitch of 3 to 15
  px: wire meshes, wire solids, grid floors, fans, combs (`LS.plane`, `LS.sphere`, `LS.torus`, `LS.orbits`,
  `LS.rays`, `LS.rules`, `LS.hatch`, `LS.comb`).
- **Flat hard-edged solids:** discs, crescents, planes, bands, steps (`LS.band`, `LS.ribbon`, `LS.sectors`,
  `LS.solid`, `LS.crescent`, plain svg shapes).
- **They cross.** Wire runs in front of and behind a solid; beams and rays cross bands and each other. Lines on 14 of
  14, solids on 14, parts crossing on 13. Why: one motif repeated is a pattern, and parts kept in their own space
  read as a sampler of effects.
- **Motifs are not rules:** a red disc (5 of 14) or a crescent (5), at most one, and only when the idea needs it.

Work back to front in the one svg: the ground and its light, the ruled structure, the solids and the steps, then
the lit edges.

### 5. The spectrum

It runs round the printer's wheel through magenta: yellow, amber, orange, red, magenta, violet, blue, then teal and
green on about half the set (11 of 14 carry it). `LS.spectrum(n)` steps between the inks; `{ to: 'green' }` adds
teal and green.

| Ink | Hex | OKLCH |
| --- | --- | --- |
| Yellow | `#E0D653` | 0.86 0.150 105 |
| Amber | `#E9B021` | 0.79 0.155 84 |
| Orange | `#D1671D` | 0.63 0.155 50 |
| Red | `#A92227` | 0.48 0.170 25 |
| Magenta | `#9D2767` | 0.48 0.165 352 |
| Violet | `#492676` | 0.36 0.130 300 |
| Blue | `#204DAF` | 0.45 0.165 263 |
| Teal | `#218695` | 0.57 0.090 210 |
| Green | `#397945` | 0.52 0.105 148 |

- Lightness falls from yellow L 0.86 to violet L 0.36, chroma 0.09 to 0.17 (one red disc reaches 0.20); green and
  teal stay deep (L 0.48 to 0.61, chroma 0.11 or less), in a framing band too. Never the rainbow's red, orange,
  yellow, lime, cyan, blue, violet, and never a violet above L 0.47. Why: these are inks printed on paper; bright,
  light screen hues read as digital at once.
- How it appears is the idea's choice: flat steps (7 of 14), coloured hairlines or a blend (3), dashes (1), none (3).
- The light inks: white `#EEEBE5` for type and wire (never `#fff`), ice `#8DB8D8`, gold `#8C7452` for wire on black.

### 6. The light

Light is graded colour at a hard edge, and it belongs to the shapes, not to a lamp:

- A glow is hard on one side and fades on the other over 8 to 54 px (0.007 to 0.05 of the width): `LS.glowBar`.
- A disc or star takes a halo 8 to 30 px wide (`LS.halo`); a large lit rim takes a glow or a fringe of tapering
  spikes up to 0.1 of the width deep all the way round (`LS.rays` with `taper`), never on part of the rim.
- A beam's sides soften over 2 to 3 px (`LS.glowBar` with `soft`), never hard white dashes.
- A horizon brightens over about 170 px (0.16 of the width) and falls back within 60 px (0.06) below it
  (`LS.horizon`).
- Every sheet has at least two lit edges (13 of 14). A cast shadow, drop shadow, bevel, soft-focus blur or neon glow
  along a line: 0 of 14.
- **Every soft light is sprayed.** The originals' skies, horizons, glows and halos carry a fine airbrush grain, sigma
  0.1 to 0.8 levels at 1080 wide (median 0.25; the set's dusk sky 0.45), where round 1's clean ramps measured
  0 to 0.2 and were read as "smooth digital blurs". `LS.glowBar`, `LS.halo`, `LS.horizon` and `LS.sky` draw clean
  SVG gradients and have no grain option: grain on them needs new code in `line-and-spectrum.js`, not written. Until
  then, draw each soft light as the kit's `<print-gradient>` under the svg, with `warp="0" grain="0.01"
  fine="0.01"` (measured sigma 0.41; 0.02 gives 0.62, the kit's default 0.14 is a heavy spray), its last stop
  `#000000` and `mix-blend-mode: screen`, so it adds light and its box leaves no edge on the drifting black (under
  0.4 levels, measured): `radial="cx,cy,r"` for a halo, `angle` for an edge glow or a horizon band, hard where it
  starts. A drawn sky is one `<print-gradient>` over the whole sheet, not screened. The template shows both.

### 7. The type

Type is small, and the picture fills the sheet:

- **Sizes, as a share of the sheet's width (px on the template's canvas):** the largest characters 0.027 to 0.075 (29 to
  81 px, median 49); the dates and venue 22 to 37 px; the smallest lines 7 to 12 px; largest to smallest 3.4:1 to 10:1
  (14 of 14). A band of type takes at most a tenth of the height. Why: a headline, or type bands that squeeze the
  picture, turn it into an advertisement. These sizes sit under words-sets-checks.md's "Small type" floors on purpose:
  this page wins, as that page says.
- **Japanese gothic carries the title and the facts** (13 of 14). Latin joins it on 9 of 14, always in capitals:
  condensed for a title or dates, regular for small lines; never lowercase or sentence case. Why: these are
  Japanese event posters; a Latin-only sheet in sentence case reads as a European poster borrowing the colours.
- **The voices** (`<html data-fonts="noto-sans-jp shippori-mincho archivo">`):
  - `.jg` Japanese gothic, Noto Sans JP 700 (`.heavy` 900 for a heavy title), tracking 0.01em, set solid: titles
    and facts;
  - `.jm` Japanese mincho, Shippori Mincho 400: a subtitle, a column of names;
  - `.lc` Latin condensed capitals, Archivo at 68% width, 700, tracking 0.015em: the Latin title and dates;
  - `.lr` Latin small capitals, Archivo 500, tracking 0.05em: organisers, sponsors, credits.
- **Turned to the build:** in horizontal bands (7 of 14), vertical (3: `.v` for Japanese, `.vl` for Latin read down
  the sheet), or tilted with the diagonal at 15 to 45 degrees (4: `.tilt` with `--a`).
- **Placed in the room the picture leaves,** 6 to 32 px from the trim: a band, a column or the diagonal; on the
  ground or in a panel, never on a solid of the picture (ruled lines may run behind it, as on 2 of 14).
- **In order:** the title (Japanese, with Latin capitals when the piece carries Latin), then dates and venue, then
  organisers, smallest last.
- **Stock faces set straight:** never outlined, cut, blurred, distorted or roughened by a filter.

### 8. Words

words-sets-checks.md, "Words", holds for every line. This look's own:

- **The facts, and nothing else:** the event's name, its dates, the venue, the organisers and sponsors, the way a
  museum or a company prints them. Never a slogan or a tagline.
- **Japanese is a correct translation,** never invented or decorative characters. Have it checked, or keep the
  Japanese to what can be checked.

### 9. Render, check, measure

```bash
node <kit>/print.mjs render <dir>
```

1. Fix every `PROBLEM` line except the one about the smallest type's cap height: organiser lines at 7 to 12 px are
   this look's on purpose.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the construction, the subject, the title. At 780 wide the picture holds the sheet and the type reads as a
   label.
3. Measure at 3x with `node <kit>/print.mjs look <dir>/out/piece.png --box x,y,w,h`: every ruled line is one
   weight, every edge is hard except the lit ones, every lit rim glows all the way round, and the soft lights show a
   fine spray where the flats, hairlines and type show none.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the build, the ground, and how
the spectrum appears. Three pieces take three different builds, and no two share more than one of the three. What
holds the set together is the line weight, the inks, the light and the type voices: keep those identical. Why: one
build filled three times reads as a template.

## Never

- **Never a photograph, a render or a generated picture.** Every part is drawn.
- **Never a headline:** a title at 0.15 of the width in a light lowercase grotesk. The largest line is 0.027 to
  0.075 of the width, in bold gothic or condensed capitals.
- **Never the rainbow:** lime and mint at L 0.84, violet at L 0.60, chroma 0.25; nor bright clean inks (a yellow at
  chroma 0.18, a green at L 0.60 and chroma 0.16). Take the inks from `LS.INK`.
- **Never one motif repeated over the whole sheet** (a field of identical waves, rings or dots). Build one
  construction of 4 to 6 kinds of parts.
- **Never paper fibre, flecks or one even grain over the whole sheet,** a black of one exact value, a soft light
  drawn as a clean ramp, or type roughened by a filter.
- **Never a Swiss grid of three text columns in sentence case,** or type bands that squeeze the picture (deep bands
  of colour holding a title at 0.084 of the width and dates at 0.06, the picture shrunk to half the sheet).
- **Never a halo on part of a rim, or beams as hard white dashes.** Light runs all round a lit rim, and beams soften.
- **Never polka dots, naive drawing, cross-stitch, airbrushed illustration or Y2K chrome.** A sky is a smooth ramp
  behind ruled geometry, never a soft painted object.

## Deliver

What words-sets-checks.md lists, with the idea in one line, the build, and whose facts the sheet carries, or that it
is fiction.
