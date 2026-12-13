# Finishes

A finish is a material laid through shapes the piece already has. Mark those elements `data-finish="<name>"`, put
options on the first of them as `data-finish-<option>`, and render as usual: the renderer photographs the piece
without the marked elements, photographs them alone as a mask, and builds the material inside the mask. The piece
stays the same piece; only what it is made of changes.

**Contents:** Choosing · On which look · Foil · Chrome · Glass · Prism · Blind emboss · Checks

## Choosing

| The request says | Finish | What takes it | Paper under it |
| --- | --- | --- | --- |
| foil, holographic, iridescent, hologram | `foil` (palette `holo`) | A line picture, the title, the value | Dark: a black or deep panel. On bone, holographic foil is a pale smear |
| gold, silver, copper, rose gold | `foil` with that palette | The title, the value, the keyline; or a line picture | Any. Gold and copper read on bone; silver needs dark |
| chrome, liquid metal, mercury, bubble or bevelled letters | chrome: `chrome.py` for a word or a numeral, `data-finish="chrome"` for any other shape ("Chrome" below) | One heavy word or numeral (black weight, 60 px tall or more), or a solid ornament | Dark or saturated. Pale only under chrome type lit as `night` |
| frosted, glass, blur | `glass` | One plain rectangle over about half of a sharp picture, with no type on it. Never on a soft focus sheet: its glass is the look's own | The picture itself |
| prism, refraction, split light | `prism` | One band 20 to 30% of the picture's height | The picture itself |
| embossed, debossed, blind | `emboss` | The value, a seal, a keyline, a monogram | Bone, uninked |

Rules that hold for all of them:

- **One finish a piece.** Why: two materials on one small object cancel each other, and the eye stops believing either.
- **The finish replaces ink; it never decorates it.** An element marked for foil or chrome is not also printed.
- **Black takes the finish; white takes none.** The mask is each marked pixel's coverage times its darkness. Set
  what you mark in black (`style="color:#000"`, a black fill), even where the look prints it light on a dark
  sheet. Why: a bone name on a black sheet gives an empty mask, and the piece renders with a hole where the name
  stood.
- **Something stays plain.** Leave the small type in ink (or in paper-coloured ink on a dark panel). Why: the
  material only reads as precious next to something ordinary.

## On which look

A finish goes through a shape the look already has as its own element: live type, or a picture placed on its own.
Botanical, space age, Japanese Swiss, neo-Swiss and motion blur sports poster take any one finish the Choosing table
allows. For the four looks below, this table says which finish and through what. A "never" stands even when it is
asked for: say why in one line, and offer the row's own finish or the piece without one.

| Look | Takes | Through | Never, and why |
| --- | --- | --- | --- |
| Hard tech | silver foil | the fitted name, or the one number's figures | gold, copper or holographic foil, chrome (its sky is blue) or a prism: a second colour on a sheet whose rule is one orange. Glass: it frosts the picture the sheet exists to show |
| American dynamism | a blind emboss on the cream sheet; gold or copper foil on the olive-black one | the numbered square beside the name plate: mark the block and set its number white, so the square rises and the number stays pressed into it (emboss); the giant serif line (foil) | an emboss through the giant type: uninked, the sheet's one fact is gone on a phone. Chrome, glass, prism: there is no picture to reflect or to see through |
| Supergraphics | a blind emboss | one small part on bare card (a roundel, a keyline) | foil, chrome, glass, prism: the look is flat matt ink, and gloss makes it another decade's poster |
| Soft focus | nothing more: its glass, when it has one, is its one material | | foil or chrome: metal on a sheet whose only surface is a photograph's grain |

A metal through type or a solid shape is `data-finish="foil"` with `data-finish-palette="gold"` (or `silver`,
`copper`, `rose`) on that element; `foil-flat` is the silver that goes with a holographic picture ("Foil" below).

## Foil

Hot-stamped foil in place of ink. `print.mjs new <dir> --format stamp-foil` starts from this structure.

```html
<print-paper class="panel" color="#141311"></print-paper>            <!-- the dark panel, inside a bone margin -->
<div class="picture" data-finish="foil" data-finish-gain="1.25" data-finish-floor="0.06">
  <img src="pic/lines.png" data-focus="0.5 0.5" data-zoom="0.8" data-at="57% 50%">
</div>
<div class="hang tl"><h1 class="title serif-fine" data-finish="foil-flat">Flies at dusk</h1></div>
```

How holographic foil is drawn, so you can steer it: one light strikes the sheet. Most of the foil stays silver;
the spectrum shows in rings round where the light strikes, violet nearest it and red farthest, then a silver gap
and a fainter second order (the banding a grating gives); and the
foil is pressed into the paper, so each form of the drawing (a wing, a petal) is a low dome that bends the rings.
That is what makes it read as metal following the anatomy, not as a rainbow laid over a shape. Why it changed: three
judges in a row called the earlier foil "a one-click gradient map", "one left-to-right ramp that ignores the wing's
form", "a screen effect, not foil".

- **The picture must be line work:** an engraving, an etching, a woodcut, a pen drawing. Prepare it as lines only:
  `print.mjs plate <scan> --mono --black 0.1 --white 0.5 --density 1.5 --max 4000 --despeckle 90`. Why: foil is on or off. A tonal
  picture becomes a grey slab; hatched lines become thousands of small mirrors, and that is the whole effect.
- **Only the subject is stamped.** An engraved creature usually comes with a cast shadow of hatching beside it and
  scraps of its neighbours: in foil they turn into a pale cloud and specks, and a blind judge reads them as "scan
  debris". Paint them out of the prepared picture first, with shapes drawn round them on a zoomed grid
  (`print.mjs grid pic/lines.png --box x,y,w,h`): `print.mjs erase pic/lines.png --out pic/lines-clean.png --poly
  "x,y x,y x,y x,y" --feather 0.002` (a box leaves a straight notch; a polygon follows the subject; the small
  feather keeps the shape from eating the subject's own edge). Erase from the untouched `lines.png` into a copy, so
  a wrong shape costs one command, and fix the `--box` of `plate` BEFORE drawing shapes: a new box moves every
  fraction. Render, look at the foil at full size (`print.mjs look`), erase again. Where the shadow touches the
  subject, stop at the subject's outline and leave the stub: a nick in the creature is worse than a dash beside it.
- **The subject is big enough to fill the panel sharply:** 1,000 source pixels or more across it, so it can take
  55% of the panel's width at 2x. A small creature cut from a plate of twenty (about 500 px) has to be shown small
  to stay sharp, and a judge saw "the bee lost in its panel". Choose a plate where the subject is large.
- **Title and value in `data-finish="foil-flat"`:** the same foil read as bright silver with a slow sheen, no hue.
  The picture alone is `data-finish="foil"`. Why: hue running through letters was called "gradient-clipped text".
- **Type in at most two corners** (stamp.md, "Where the type goes"): a centred creature with a block in every corner
  was called "a stock layout" twice.
- **The subject is whole.** A foil creature is a specimen: every edge of the panel clears it by 14 px or more, and
  the stamp takes the subject's shape (stamp.md, "Forms and sizes": a spread beetle is a landscape stamp). Why: on
  black, a wing cut by the panel's side is the first thing a judge sees.
- **The picture box sits 4 px inside its panel,** so the press line at the foil's edge does not fall on the margin.
- `light`: where the light strikes, as "x y" fractions of the canvas. The default strikes the subject a little up
  and to the right of its centre: a white-hot core (the specular break a lamp makes on real foil), rings of colour
  round it, silver beyond. Move it onto the part the idea is about (the wing's scales, the bloom's centre). Why: a
  judge called a band of colour sweeping across the subject with no bright core "a phone-case hologram".
- `reach` 1: the size of the band. 0.8 narrows the colour to the subject's heart; 1.3 spreads it over the whole.
- `silver` 0.5: how much of the colour stays pale. Raise it to 0.7 for a quieter foil.
- `relief` 1: how high the forms dome. 0 is a flat sheet (the bands go straight and it reads as a gradient again);
  1.5 for a drawing with big simple forms.
- No bevel, shadow, glow or outline on foil type in CSS.
- The first model, a rainbow running across one sheet at an angle, is still there as `data-finish-model="sheet"`
  (with `angle` and `scale`): use it only when asked for a flat rainbow foil.
- `gain` 1.1 to 1.5 thickens faint lines; `floor` 0.05 to 0.12 drops a scan's haze so only real lines take foil.
- Palettes `gold`, `silver`, `copper`, `rose` are single metals with the same light and dark bands.

## Chrome

Chrome is a mirror. It reads as metal only when it reflects a world: a pale sky, a hard horizon, a dark floor, a
window of light. A flat grey gradient or a bevel preset is not chrome. What takes it decides how it is made:

```
What takes the chrome?
├── type: one word or a numeral (a headline in any look)
│        → CHROME TYPE: <kit>/chrome.py renders the word as a picture, placed where the type stood
└── any other shape the piece already has (a solid ornament, a ring, a silhouette, a thick rule)
         → CHROME THROUGH A SHAPE: data-finish="chrome" on that element
```

Why two: the finish swells whatever shape it is given into one dome, which suits a ring or a blob. Letters need
each stroke inflated as its own pillow or cut as a bevel, and each letter must see the world from its own place, or
two of the same letter reflect alike and the word reads as a filter.

Both sit on black, a deep colour or a saturated one. Chrome on bone has nothing dark to reflect and turns to grey
plastic; the one way onto a pale ground is chrome type lit as night (`--env night`).

### Chrome type

```bash
node <kit>/print.mjs fonts unbounded                 # the face, into the kit's font cache (kit/fonts.json lists each face's files)
uv run <kit>/chrome.py --text "2000" --font "Unbounded[wght].ttf" --size 900 --out <dir>/pic/chrome.png
```

```html
<img src="pic/chrome.png" alt="2000" style="left:40px;top:300px;width:1000px">     <!-- shown at half the PNG's pixel width -->
```

| Mode | Reads as | Letters it needs | Flags |
| --- | --- | --- | --- |
| Bubble | Liquid metal: pillow-round strokes with a wavy horizon running through them | A rounded, wide black: Unbounded 900 | `--profile bubble` (the default) |
| Bevel | Machined metal: a flat face that sweeps from sky to a hard horizon, inside rounded edges | A heavy italic or a compressed black: Exo 2 (`--font "Exo2-Italic[wght].ttf"`), Archivo (`--font "Archivo[wdth,wght].ttf" --wdth 62`) | `--profile bevel` |

- **Black weights only,** and one word or numeral a piece. Why: a thin stroke has no room to turn through sky,
  horizon and floor, and small type in metal cannot be read on a phone.
- **Render at twice the size it is shown.** `--size` is the font size in PNG px, and the kit renders a piece at 2x.
  Try `--size 400 --scale 1` first; the full size takes a minute or more.
- **Place it by its ink.** The ink sits `--pad` px inside every edge of the PNG (each run prints the sizes), so
  shown at half size it starts `pad / 2` px inside the picture's box.
- **The world it reflects** is `--env`: `mirror` (the default, the brightest silver), `silver` (colder), `night`
  (dark, for a pale ground). Never tint it to the ground's colour: that reads as coloured plastic.
- **Leave `--depth 0.5` and `--iri 0.06` alone.** Why: deeper, critics read "a puffy 3D preset"; with more
  thin-film colour, "a rainbow preset".
- **Stacked rows are rendered one at a time,** the lower with `--shift 0,<its offset from the upper row in PNG
  px>`, so both reflect one world from two places. `--stretch "2:1.106"` widens a narrow glyph until the rows'
  columns stand flush; that row then takes the other row's `--radius` (each run prints its own).
- **Every stroke ends round and stays its own pillow.** `--round n` (PNG px, 1.5% of the size by default) rounds
  every outer corner and cut end: raise it until a D or an I has no square corner, and stop before it closes a
  gap (at `--size 540`, 18 rounded the corners and 30 closed an S into an 8). `--soften "2:94:0.6"` rounds one
  glyph's slab (a 2's foot). Open the PNG at 100%: where a counter or a gap between two strokes is narrower than the radius, the swell
  runs across it, so pass a `--radius` no larger than that gap or open `--tracking`. Why: up close a critic saw
  chrome that "drips down the H and melts over the R's bowl".
- **No star glints, sparkles or flares drawn onto the metal.** Why: a four-point sparkle is read as today's "AI" icon; the highlights the softboxes
  leave are the chrome's light.
- **It is the one word on a piece that is a picture.** Put the word in the image's `alt`: the render then reads the
  picture as type and does not judge it as the sheet's subject. Every other word stays live type.

### Chrome through a shape

```html
<div data-finish="chrome" data-finish-swell="14"
     style="left:390px;top:300px;width:300px;height:300px;box-sizing:border-box;border:42px solid #000;border-radius:50%"></div>
```

- Heavy shapes only: strokes 12 px wide or more. `swell` is about a third of the stroke's width. Why: the shape is
  modelled as a dome, and a hairline has no room to turn through sky, horizon and floor.
- `liquid` 0.5: how much the reflections wander. 0 is machined chrome; 1 is mercury.
- `cool` 0.5 tints the sky reflection blue and the floor warm. `tint` colours the metal itself (a pale gold, a rose).

## Glass

```html
<div data-finish="glass" data-finish-blur="7" data-finish-frost="0.7" data-finish-tint-amount="0.22"
     style="left:238px;top:29px;width:209px;height:658px;background:#000"></div>
```

A pane over whatever is under it: the view through it is blurred, frosted and slightly whitened, with a lit edge.
The element only supplies the shape: give it `background:#000`, because the shape is read from its ink. Cover about
half the picture, edge to edge on three sides, so one clear half and one frosted half face each other. Why: frosted
glass over everything is just a blurry picture; the material needs the sharp half to be seen against.

- **Nothing is printed on the pane.** Type that crosses it is frosted along with the picture, and type nested inside
  the element is lost with it (the element is only a shape). Hang every block of type clear of the pane.
- **Not on a soft focus sheet.** That look's ground is already out of focus, so this pane would have no sharp half
  to be seen against, and its glass carries type. Its glass is milk glass drawn by the look's own stylesheet
  (soft-focus.md, step 5), and it is that sheet's one material: add no finish to it.

## Prism

```html
<div data-finish="prism" data-finish-angle="12" style="left:29px;top:300px;width:418px;height:170px;background:#000"></div>
```

A clear bar: the view through it steps sideways (`shift` 14 px) and its colours part (`spread` 3.5 px; never above
5, where it turns into a glitch effect). One band, across the picture's busiest part.

## Blind emboss

```html
<div class="value serif" data-finish="emboss" data-finish-depth="1.2">27<sup>¢</sup></div>
```

The shape is raised out of the paper with no ink: light on its upper-left slopes, shade on its lower-right.
`data-finish-sink="1"` presses it in instead. Use it for one thing a hand would feel: the value, a seal, a frame.

## Checks

After the render, open `out/piece.png` at full size on the finished area:

- Foil: can you follow single lines of the drawing as bright threads? If it is a glowing fog, the mask is too soft:
  raise `--black` and lower `--white` in `plate`, or find a sharper scan.
- Does the foil read as silver with one band of colour? If colour covers everything, lower `reach` or raise
  `silver`; if the colour misses the subject, move `light`. The title and the value should be silver or one quiet
  hue, never three separate rainbows.
- Does the subject clear every edge of its panel by 14 px? The render refuses a nearer miss.
- Is the small type still plain ink? Is there exactly one material?
- On the phone copy the finish must still read as a material, not as a coloured picture. If the foil has averaged to
  grey-violet at that size, the lines are too thin: zoom the picture in.
