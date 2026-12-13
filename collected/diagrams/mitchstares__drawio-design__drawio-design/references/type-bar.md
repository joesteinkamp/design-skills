# Bar / Column Chart

**Best for:** comparing discrete quantities across categories or time intervals — sprint velocity, monthly revenue, feature adoption, cohort counts. Use when each category has a single numeric value and the comparison between bars is the primary message — or, in the dumbbell variant below, exactly two values whose difference is the message.

A bar chart is a chart, not a schematic: bars, gridlines, ticks and dots are plain `shape()` vertices and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Layout conventions

All coordinates below are the original `0 0 1000 500` plot frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title()`), so shift every y down by `OY = 80` and make the page `1000 x 600` (500 + 80 title band + 20 bottom margin).

- **Orientation:** Vertical bars (columns) are default. Horizontal bars are appropriate when category labels are long or you have more than 8 categories.
- **Plot area margins:** left 80px (y-axis labels), bottom 60px (x-axis labels), top 40px, right 40px — inside the 1000x500 frame. Plot band: x 80→960, y 40→420.
- **Bar count cap:** 4–8 bars. More than 8 → group into periods or split into two charts.
- **Bar width:** ≥ 50% of the column pitch (the gap should never exceed the bar). Typical: pitch=110px, bar=72px.
- **4px grid.** The checker requires top-level vertices (bars, masks, swatches) on multiples of 4. A 110px pitch is not, so round each bar's `x` to the nearest 4 (`100, 208, 320, 428, 540, 648, 760, 868` for the first bar at 99): centres move at most 2px and gaps alternate 36/40px. Round bar tops and heights to the *nearest* 4px too (not `snap()`, which rounds up) — at most 2px, about 0.63 units at 3.17px per unit. Bars may round where dumbbell dots may not: the original example already rounds its bar tops (88 is drawn 280px tall, not 278.7px), a bar's value is read from its printed label, and a bar's length against the baseline survives a 2px error, whereas a dumbbell's whole claim is the distance between two marks. Lines and text are exempt, so gridlines keep their exact y.
- **Y-axis gridlines:** 4–6 horizontal lines at regular intervals: `d.line(80, y, 960, y, color='ink@0.08', width=0.8)`; the top one may go to `ink@0.06`. X-axis baseline `d.line(80, 420, 960, 420, color='ink@0.25', width=1)` (`ink@0.20` in dark).
- **Y-axis line:** `d.line(80, 40, 80, 420, color='ink@0.25', width=1)` (`ink@0.20` in dark).
- **Y-axis labels:** right-aligned `arrow-label` role 8px in `muted`, right edge at x=72 (8px left of the plot area): `d.text(72-32, by-0.35*8-6, 32, 12, '100', role='arrow-label', color='muted', align='right')`.
- **Y-axis title:** the original rotates a 7px `eyebrow` (`STORY POINTS`) -90° about (24, 230). In draw.io use a no-paint shape with a label and a `rotation` style: `d.shape('ytitle', 0, 224+OY, 56, 12, fill='none', stroke='none', value='STORY POINTS', role='eyebrow', color='muted', extra={'rotation': '-90', 'fontSize': '7', 'fontStyle': '0'})`. draw.io rotates about the box centre but the checker bounds-tests the unrotated box, so the centre lands at x=28, not 24.
- **X-axis labels:** centred below each bar, baseline y=440, `node-name` role 11px 600 for category names (`size=11, bold=True`). The focal category label is `accent`; the rest `ink`.
- **Value labels:** `arrow-label` role 8px, baseline 8px above each bar. Focal bar label in `accent` and bold; others in `muted`.
- **Focal bar:** 1 bar max in accent fill/stroke. All others in `muted @ 0.15` fill + `muted` stroke.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` with `valign='middle'` (see the `label()` helper in `examples/src/bar.py`).

### Bar element pattern

```python
# Opaque paper mask (zones layer) so gridlines don't bleed through the 15% tint
d.shape(f'mask-{name}', x, top, 72, h, fill='paper', stroke='none', layer='zones')
# Bar body
d.shape(f'bar-{name}', x, top, 72, h, fill='muted@0.15', stroke='muted')
# Value label: baseline 8px above the bar
label(d, x + 36, top - 8, 40, '88', 'arrow-label', 'muted', 8)
```

Focal bar: `fill='accent@0.12'` (`'accent@0.14'` in dark), `stroke='accent'`, label colour `'accent'` with `bold=True`.

Gridlines and axis lines go in the zones layer too, and z-order inside a layer is insertion order: add them before the masks, or the masks will not occlude them and the gridlines will show through the 15% tint.

The mask and bar are separate cells, so moving a bar in draw.io leaves its mask behind; select both (or group them) before editing by hand.

### Legend

The bar legend is its own row under the plot, not `d.legend()` (which puts swatches on the LEGEND line with 12x8 keys). Build it by hand:

- hairline `d.line(40, 462, 960, 462, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow, baseline 478, x=40
- swatches `d.shape(..., 40, 488, 16, 12, fill=..., stroke=..., rx=2, layer='top')` — 12px tall, not the original 10, to sit on the 4px grid — with an 8.5px `node-name` (weight 400, `muted`) label at x+24, baseline 497. Second key at x=220.

## Anti-patterns

- More than 8 bars without grouping (illegible at normal scale).
- Truncated y-axis (not starting at 0) — distorts the magnitude comparison.
- Accent on more than 1 bar ("everything is important" = nothing is). The checker warns above 2 accent-outlined vertices; the bar plus its legend key make 2.
- 3-D bar extrusion — no shadows, no depth (`shadow=0`, never `glass` or `3d` shapes).
- Category labels rotated more than 45°; prefer short labels or horizontal chart instead.
- Snapping the axis or scale to make bars land on the grid — round the bar geometry, never the domain.

## Variants

- **Grouped bars:** two bars per category, side by side. Use `accent` for the primary series and `series-1` for the secondary. Max 2 groups. Accent on every primary bar trips the checker's `focal` WARN (more than 2 accent outlines); that WARN is expected for this variant — say so when you leave it. `series-1` comes from `style-guide.md § Series palette`: `#7c8f6f` light, `#9caf8f` dark, fill at 0.18 light / 0.22 dark. The parser does not read series tokens, so the checker's palette allow-list holds only role colours: a bare literal (`fill='#7c8f6f@0.18', stroke='#7c8f6f'`) **FAILs** the palette check for both `fillColor` and `strokeColor`. Pass the literal for the current skin, then rewrite the cell's colours to draw.io's adaptive `light-dark(<own>,<dark>)` form, which the checker accepts. `series_color()` in `examples/src/radar.py` does this for both `fillColor` and `strokeColor` (the version in `examples/src/line.py` rewrites the stroke only, so it is not enough for a filled bar):

  ```python
  own = '#9caf8f' if dark else '#7c8f6f'
  cid = d.shape(f'bar2-{name}', x, top, w, h, fill=f"{own}@{0.22 if dark else 0.18}", stroke=own)
  series_color(d, cid, '#7c8f6f', '#9caf8f', dark)   # -> fillColor/strokeColor=light-dark(own,#9caf8f)
  ```

  Do the same for the legend swatch. With this in place, the only warning to expect is the `focal` WARN above.
- **Stacked bars:** segments stacked to total. Use `accent` for the focal segment; muted tints for others. Document the total at the top of each stack.
- **Dumbbell:** one row per category, two dots on a single shared horizontal scale joined by a hairline. Use it for a two-state comparison where the *distance* between the ends is the message — before/after, two cohorts, target vs actual. Two series only; a third dot makes the connector meaningless and the figure is a dot plot.

### Dumbbell layout

- **Orientation:** horizontal only. Rows stack downward and the value axis runs left → right; a vertical dumbbell forces rotated category labels.
- **Plot area:** left margin 200px for row labels — this replaces the 80px margin above — so `x` 200→960, `y` 40→420 inside the 1000x500 frame. Row labels right-aligned at x=188, `node-name` role 11px 600 `ink` (the category-label size this type already uses).
- **Rows:** the 4–8 bar count cap applies. Pitch and origin are fixed per row count so the block stays inside the plot band — a 64px pitch from y=96 overflows y=420 at seven rows:

  | rows | pitch | first row `y` | last row `y` |
  | --- | --- | --- | --- |
  | 4 | 88 | 96 | 360 |
  | 5 | 64 | 96 | 352 |
  | 6 | 64 | 76 | 396 |
  | 7 | 52 | 72 | 384 |
  | 8 | 48 | 68 | 404 |

- **Gridlines:** vertical at each tick, `ink @ 0.08` 0.8px, spanning y 56→408. At the domain floor the axis line replaces the gridline rather than doubling it: `ink @ 0.25` 1px, y 40→420.
- **Tick labels:** centred under each gridline at baseline y=440, `arrow-label` role 8px `muted`.
- **Axis title:** the value axis carries the family's axis label — `eyebrow` role 7px `muted`, centred at x=580, baseline y=456, below the tick labels and clear of the legend rule. (The original tracks it 0.14em; draw.io has no letter-spacing.) A horizontal axis takes the un-rotated form the scatter x-axis uses, not the rotated form the column charts apply to their y-axis. The category axis needs no title: the row labels name themselves.
- **Dots:** r=6 (a `path()` circle, see `dot()` below), positioned by value. Style by *series*: the reference end hollow (`fill='paper'`, `stroke='muted'`, `stroke_width=1.5`), the focal end solid `fill='accent'` with `stroke='ink'`, `stroke_width=1`. Both marks therefore have a boundary above 3:1 even though the accent fill is not — see below. Fill weight, not hue, carries the pairing.
- **Accent marks the series, not a focal row.** The solid dot repeats on every row — the one place this variant departs from the one-accent rule above, because the two ends must be told apart in each pair. Do not additionally accent a "most changed" row; the sort order already carries rank. (The dots are `ink`-stroked, so the checker's accent-outline count does not trip.)
- **Connector:** `d.line(x_left, y, x_right, y, color='ink@0.55', width=1)` — `ink@0.40` in dark — declared before both dots so the dots cap it (lines go in the `zones` layer by default, dots in `nodes`, so z-order already holds). It is not the axis hairline: the connector is what says *these two dots are one row*, so it has to clear 3:1 (0.55 gives 3.19:1; the 0.25 the axis uses gives 1.60:1). It is a plain line, not a connected `edge()`: the dots are data marks, and a connector would snap to their perimeters and drift off the value.
- **Endpoint positions round, they never snap.** `x = 200 + (v − floor) ÷ (ceil − floor) × 760`, with `floor` and `ceil` set by the axis rule below, rounded to the nearest integer pixel — at most 0.5px, below one rendered pixel. Data coordinates are exempt from the 4px grid in the original. **draw.io conflict:** the checker grid-tests every top-level vertex, and a 12x12 `ellipse` dot at `(cx − 6, cy − 6)` almost never lands on it (every row `y` in the table is a multiple of 4, so `y + 80 − 6` is always off-grid). Do not snap the dot and do not accept the FAIL. Draw each dot as a `path()` circle inside a grid-aligned box that encloses it: the stencil's local coordinates map 1:1 to the box, so the circle's centre stays exact (verified: draw.io exports `M 47 42 C … Z` for a dot at (53, 42), r=6, in a 20x20 box at (44, 32), and the check prints OK). See `dot()` in the element pattern below.
- **Value labels sit outside the pair, placed by geometry rather than by series.** A focal value *below* its reference reverses the dots, so derive `x_left = min(x_ref, x_focal)` and `x_right = max(x_ref, x_focal)`: left label right-aligned with its right edge at `x_left − 12`, right label left-aligned at `x_right + 12`, both baseline `y + 4`, `arrow-label` role 8px `muted`, each still carrying its own series' value. Keying the offsets to start/end instead puts both labels *inside* the pair on every decreasing row.
- **Floor exception.** A value sitting on the domain floor lands its label at x=188, right-aligned on baseline `y + 4` — exactly the category label's anchor and baseline, so the two texts overlap. When `x_left − 12 < 200`, centre that label above its dot at baseline `y − 10` instead.
- **Legend:** two keys on the legend row — hollow dot, then solid dot, each with its series name. Circular keys centre at y=494, the centre of the bar legend's 12px key at y=488 (493 in the original, whose key is 10px), so both sit on the 497 text baseline; use `dot()` for the keys too. The row order goes in the legend or the source line, right-aligned on the same row.

**Why the dots differ by fill, not hue.** The focal bar pattern above (12% tint + accent stroke) does not transfer to a 6px dot: the 12% tint across a 6px-radius disc contributes roughly 14 square pixels of colour, so the mark reads as its stroke alone and the pair separates by hue only. A solid accent dot against a hollow one separates by shape, survives greyscale and colour-vision deficiency, and leaves hue as redundant encoding.

**Non-text contrast: the boundary carries it, not the fill.** The default accent clears the 3:1 WCAG 1.4.11 asks of a graphical object (4.71:1 on light paper, 5.21:1 on dark), but an onboarded accent may not, and shape redundancy does not waive that floor, because the reader still has to see the mark's edge and the line joining the pair. So neither is left to the accent: the solid endpoint takes a 1px `ink` stroke (11.82:1 against paper) and the connector takes 55% ink on light, 40% on dark (3.19:1 and 3.24:1). The hollow end already cleared it via its `muted` stroke at 6.11:1 light and 7.07:1 dark. In the original skill `scripts/verify-dumbbell.py` asserts all four; this skill's `scripts/` has no such checker, so check these values by hand if a profile changes `ink`, `muted` or `accent`. The hollow/solid shape difference stays as redundant encoding for greyscale and colour-vision deficiency — do not collapse the two dots to a single fill.

**Minimum drawn gap — never clamp it.** Both dots are r=6; the hollow one paints out to 6.75 because its 1.5px stroke straddles the path, so the marks touch at 12.75px of centre separation and below about 16px the pair reads as one blob — on a 0–100 domain across 760px, a data gap of 2.1 units. Do **not** widen the separation to clear it: moving a dot off its scaled position breaks the shared-scale rule below. Keep the true positions and shrink both marks (r=4 touches at 8.75px), or print the two values and mark the row as too close to resolve.

### Dumbbell element pattern

```python
import math
def dot(d, id, cx, cy, r=6, **paint):
    """A circle of radius r centred exactly on (cx, cy), in a 4px-grid box that encloses it."""
    x0, y0 = math.floor((cx - r - 2) / 4) * 4, math.floor((cy - r - 2) / 4) * 4
    x1, y1 = math.ceil((cx + r + 2) / 4) * 4, math.ceil((cy + r + 2) / 4) * 4
    lx, ly = cx - x0, cy - y0
    d.path(id, x0, y0, x1 - x0, y1 - y0,
           [('M', lx - r, ly), ('A', r, r, 0, 1, 1, lx + r, ly), ('A', r, r, 0, 1, 1, lx - r, ly), ('Z',)], **paint)

# One row (y = 96 in the frame; add OY on the page). The connector is a line (zones layer),
# the dots are paths (nodes layer), so the dots cap it.
d.line(458, y, 740, y, color='ink@0.40' if dark else 'ink@0.55', width=1, id='row1-gap')
dot(d, 'row1-ref', 458, y, fill='paper', stroke='muted', stroke_width=1.5)
dot(d, 'row1-focal', 740, y, fill='accent', stroke='ink', stroke_width=1)
label(d, 446, y + 4, 24, '34', 'arrow-label', 'muted', 8, align='right')
label(d, 752, y + 4, 24, '71', 'arrow-label', 'muted', 8, align='left')
label(d, 188, y + 4, 160, 'Platform', 'node-name', 'ink', 11, align='right', bold=True)
```

Values 34 and 71 on a 0–100 domain compute to 458.4 and 739.6, rounded to 458 and 740. Had this row fallen instead, the accent dot would sit on the left; the two anchors stay tied to left and right, and each label carries its own series' value.

**Dark theme.** Build both skins from one `build(skin)` function; dots and labels keep their roles and the dark column of [`style-guide.md`](style-guide.md) resolves them: hollow `paper` fill with a `muted` stroke, solid `accent` with an `ink` stroke, labels `muted`. **The hairline opacities change too:** gridlines `ink@0.08`, axis `ink@0.20`, connector `ink@0.40` (`#f5f5f5` at 40% under the default dark skin). The connector stays heavier than the axis, for the same 3:1 reason. Pass role specs, never hex: `ink` resolves against the dark column, and in the default skin light `ink` *is* dark `paper`, so a hard-coded light hex carried over composites to exactly 1.000:1 and the gap encoding and the scale both vanish.

### Dumbbell honesty rules

- **Never truncate the value axis.** `floor` and `ceil` follow the data's range, never its observed extremes — taking `min` and `max` as the bounds *is* the truncation. With `lo` and `hi` the smallest and largest values, the four cases are exhaustive: `lo >= 0` anchors `floor = 0` and rounds `ceil` up past `hi` (including fractional data smaller than a fixed absolute tolerance); `hi <= 0` anchors `ceil = 0` and rounds `floor` down past `lo`; `lo < 0 < hi` brackets both sides, and zero then falls inside the plot — give it a line at its scaled position in the axis-line weight, since it is what every gap is read against. The fourth case is the one a sign-based rule drops: **when every value is zero**, `lo == hi == 0` would make `ceil - floor` zero and the position formula divide by zero, so take a finite fallback span (`floor = 0`, `ceil = 1` in the data's unit) and let every dot sit on the floor, which is the truth. Data that merely *touches* zero is covered by the first two cases, not a special one. The plot width is fixed, so narrowing the domain raises px-per-unit and draws every gap wider: across the same 760px, an 8-point gap is 61px on a 0–100 axis and 152px on a 40–80 axis. Ratios *between* rows survive the zoom — what inflates is each gap's size against the frame, which is how a reader judges whether a gap is large. The gap is the entire claim, which makes this the most common way a dumbbell lies.
- **Keep domain bounds finite.** Domain resolution keeps finite bounds for subnormal and extreme values: if the next nice ladder step would overflow, use the finite extreme; scale opposite-sign extreme domains without overflowing their span. Every drawn coordinate must be finite.
- **Both dots share one scale and one unit.** Label both endpoints with their real values. Labelling only the focal end asks the reader to take the geometry on trust.
- **The connector is a gap, not a trajectory.** It encodes the distance between two values and nothing about what lies between them — no intermediate points, no rate, no guarantee the change was monotonic. Do not narrate it as movement.
- **State the row order** in the legend or source line: by one endpoint, by signed change, by absolute change, or by an order the subject supplies (chronological, geographic, ordinal). "By gap" alone is ambiguous — say signed or absolute. What is not allowed is an unstated order, which reads as arbitrary.
- **A row missing an endpoint is disclosed, never imputed and never silently dropped.** Removing incomplete categories without saying so changes the population being compared. Either draw the known end and name the missing value, or drop the row *and* record which rows went and why — a lone dot is otherwise indistinguishable from two coincident dots, which is to say from a genuine zero gap.

The original skill makes two of these rules executable (`scripts/verify-dumbbell.py` resolves the domain over every sign case and asserts finite coordinates and 3:1 marks; `scripts/test-verify-dumbbell.py` exercises both polarities). This skill's `scripts/` has neither: implement the domain rule in the example script and keep its four cases. No dumbbell example ships yet; one would owe a check of drawn positions against the values printed at them.

## What draw.io cannot reproduce

- **Letter-spacing.** The tracked eyebrows (`LEGEND` 0.18em, `STORY POINTS` and the dumbbell axis title 0.14em) render untracked.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`.
- **Sub-grid bar geometry.** Bars sit on the 4px grid, so a 110px pitch becomes alternating 36/40px gaps and the 10px legend key becomes 12px.
- **Rotation centre.** The rotated y-axis title centres at x=28 instead of 24 so its unrotated box stays on the page.
- **Mask grouping.** The paper mask under each bar is a separate cell and does not move with the bar.

## Examples

- `examples/example-bar.drawio` — minimal light (sprint velocity, 8 sprints, Sprint 5 focal); source `examples/src/bar.py`
- `examples/example-bar-dark.drawio` — minimal dark, built by the same `build(skin)` function

The original's `example-bar-full.html` (full editorial) is not ported yet. Note that the original `example-bar-dark.html` paints its SVG background and bar masks in the light paper `#f5f5f5`, so its white category labels vanish. The port resolves `paper` from the dark skin, which matches the reference's dark theme intent.
