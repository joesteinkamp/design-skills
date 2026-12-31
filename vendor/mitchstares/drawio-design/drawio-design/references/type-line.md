# Line Chart

**Best for:** continuous trends over time or a sequential index — signups over weeks, revenue by month, latency over releases. Use when the direction and rate of change between points is the primary message.

A line chart is a chart, not a schematic. Polylines, areas, ridges, stream layers and dots are plain `path()` stencils, and axes, gridlines and baselines are `line()` cells. Never use `node()` boxes or connected `edge()`s here, because nothing needs to drag with an arrow.

## Coordinates and the 4px grid

All coordinates below are in the original `0 0 1000 500` plot frame. On a draw.io page, the title and eyebrow sit on the canvas (`d.title()`). Shift every y down by `OY = 80` and make the page `1000 x 600` (500 + 80 title band + 20 bottom margin).

The checker requires every top-level non-text vertex to sit on multiples of 4, but data points are data-scaled (for example 72.1, 303.5 or 297.5) and must never be snapped. `examples/src/line.py` defines the chart-mark helpers that resolve this. They are not part of `ddio`: the other four line examples import them with `from line import OY, poly, dot, label, rotated_caption, series_color`. These helpers predate ddio 0.2, which now covers three of them: `d.label()` places text by baseline, `d.text(..., rotation=-90)` draws the rotated caption, and series colours are plain role specs (`stroke='series-1'`), so `series_color()` and its `d.layers` patch are no longer needed. Data marks made with `mark=True` on `shape()` or `path()` are exempt from the grid check. New charts should use these arguments; `poly()` and `dot()` remain useful helpers.

- `poly(d, id, pts, fill, stroke, width, closed)` draws a polyline or polygon through exact page points. Its stencil box is snapped *outward* to the 4px grid, and the points are translated into that box. The box is larger than the drawn extent, but the stencil's own `w`/`h` equal the box, so it draws at 1:1 and no vertex moves.
- `dot(d, id, cx, cy, r, fill)` draws a filled circle as two arcs in an outward-snapped box. Use it for every vertex dot, because an `r=3` dot is a 6px box, which a plain `shape('ellipse')` cannot put on the grid. In 0.2, `d.shape(id, cx - r, cy - r, 2 * r, 2 * r, shape='ellipse', fill=col, stroke='none', mark=True)` at the exact position also passes, because data marks are exempt from the grid check.
- `label(d, x, by, w, value, role, color, size, align='center', bold=None, id=None)` places text by its SVG baseline: a box `size + 4` tall, centred at `by - 0.35*size`. ddio 0.2 has the same rule built in: `d.label(cx, baseline, value, role=, color=, size=, align=, w=)` (extra keywords such as `bold=` and `id=` pass through to `text()`).
- `rotated_caption(d, id, cx, cy, text)` draws the rotated value-axis caption. It is a no-paint `shape()` with `extra={'text': None, 'rotation': '-90', 'fontSize': '7', 'fontStyle': '0'}`. The `text` style key makes it a text cell, which keeps it exempt from the grid and bounds checks. It can therefore sit at the original `x=24` even when its unrotated box starts left of the page. (`bar.py` uses a plain shape and has to move the centre to x=28. That trick fails for long captions such as the ridgeline's 45 characters.) In new charts use `d.text(cx - w / 2, cy - 6, w, 12, value, role='eyebrow', size=7, align='center', rotation=-90)`, which is a text cell with the same exemption.

Lines (`line()`) and text cells are exempt from the grid, so gridlines, axis rules and baselines keep their exact y.

## Layout conventions

- **Plot area margins:** left 80px, bottom 60px, top 40px, right 40px, inside the `0 0 1000 500` frame. The plot band is x 80→960, y 40→420.
- **Points:** 4–12 data points. With fewer, consider a summary stat. With more, aggregate into periods.
- **X-axis:** evenly spaced time or index labels below the plot, baseline 440, each centred on its point's x. Use the `arrow-label` role at 8px (the shipped example uses 9px): `label(d, x, 440+OY, 32, 'W1', 'arrow-label', 'muted', 9)`.
- **Y-axis gridlines:** 4–6 horizontals at regular intervals, with the same faint treatment as the bar chart: `d.line(80, y, 960, y, color='ink@0.08', width=0.8)`. The top one may use `ink@0.06`. The axes are `d.line(..., color='ink@0.25', width=1)` (`ink@0.20` in dark). Tick labels use `arrow-label` at 8px, right-aligned with the right edge at x=72.
- **Lines:** `poly(..., fill='none')`. The focal series is `width=1.8`, the others `1.2`.
- **Vertex dots:** only on the focal series (`dot(..., r=4, fill='accent')`). Other series get a line only.
- **Area fill (optional):** a closed `poly()` that returns along the x-axis baseline (y=420), filled at 0.08 opacity (the shipped light example uses `accent@0.06`, dark `accent@0.08`) with `stroke='none'`. Use it for the focal series only, and only when the area's meaning matters. Draw it before the focal line.
- **Paint order:** non-focal series first, then the focal area, the focal line and the focal dots. The `nodes` layer keeps call order.
- **Multi-series:** up to 5 series. The focal series is `accent`. The others use `series-1`, `series-2`, `series-3` and `series-4` from style-guide.md, applied in order without skipping. See "Series colours in draw.io" below.
- **Legend:** a horizontal strip at the bottom, built by hand, not with `d.legend()`. It has a hairline at 462 (`ink@0.10`, 0.8), `LEGEND` (eyebrow 8px) at baseline 478 and x=40, and keys at y=492 with text at baseline 496 (`node-name` 8.5px, regular, `muted`). The section once specified 16×8 rect keys, but the shipped example uses **24px line keys** (`d.line(x, 492, x+24, 492, ...)`) at each series' stroke weight, and the focal key adds its `r=4` dot at the key's midpoint. Keys sit at x 40 / 200 / 316, with text 32px right of each key's start.

### Polyline pattern

```python
# Focal series: line, then one dot per vertex (page coordinates, OY already added)
pts = [(x, y + OY) for x, y in zip(XS, ys)]
poly(d, 'area-Organic', pts + [(920, 420 + OY), (80, 420 + OY)], fill='accent@0.06', stroke='none', closed=True)
poly(d, 'line-Organic', pts, stroke='accent', width=1.8)
for i, (x, y) in enumerate(pts):
    dot(d, f'dot-Organic-{i}', x, y, 4, 'accent')

# Non-focal series: line only. ddio 0.2 resolves series tokens from the guide for the active skin
poly(d, 'line-Direct', [(x, y + OY) for x, y in zip(XS, direct)], stroke='series-1', width=1.2)
```

### Series colours in draw.io

Since ddio 0.2 the parser reads the guide's series palette (`series-1`..`series-5`) for both skins, and the checker accepts those colours. Pass the token wherever a colour spec goes (`poly(..., stroke='series-1')`, `d.line(..., color='series-2')`): each file gets its own skin's fixed hex, so it stays static to that skin. Do not pass series hex literals: the checker rejects any hex that is not a role colour. The example predates 0.2: `line.py` passes the hex literal and `series_color()` rewrites the cell's `strokeColor` to draw.io's `light-dark(<this skin's value>,<this skin's value>)` form, with both arguments the same, so the light file writes `light-dark(#7c8f6f,#7c8f6f)` and the dark file `light-dark(#9caf8f,#9caf8f)`. That patch still works, but new charts should use the token. Never put the dark value in the light file: every other colour in the file is a fixed hex on a fixed paper rect, so in draw.io's dark appearance only the series lines would switch, to a dark-skin tone on light paper that falls below the 3:1 stroke floor.

## Anti-patterns

- More than 5 series (visual mush: reduce or split).
- Lines that don't start at a shared zero baseline, unless explicitly annotated.
- Smoothed or spline curves when the underlying data is sampled. A polyline is honest: use `L` commands, never `C`, in `poly()`.
- Dots on every series when there are 4+ series (only the focal series gets dots).
- A y-axis that doesn't include zero when the absolute magnitude matters.
- Connecting discontinuous data segments without a visual gap. Use two `poly()` calls.
- Snapping a data vertex to the 4px grid. Snap the stencil *box* outward and keep the vertex exact.

## Variants

- **Slopegraph:** exactly two states and several series, read as slope and rank change. Full spec below. Its shared quantitative scale must be finite and nonzero, because a flat value axis cannot encode distinct values.
- **Ridgeline:** one distribution per series, stacked with deliberate overlap on one shared amplitude. Full spec below.
- **Streamgraph:** many periods and few layers, read as a total and its composition breathing. Full spec below.
- **Bump chart:** rank movement across 3–6 ordered snapshots, position only. Full spec below.

### Slopegraph

**Best for:** change between exactly **two** comparable states across several series: two years, before and after, two cohorts, two scenarios. It gives three readings at once, which no other type does: direction (up or down), steepness (how fast) and **crossings** (who overtook whom). Tufte's original (*The Visual Display of Quantitative Information*, 1983) is a table whose rows have been given an angle. Every number is still printed, which is why both endpoints keep their labels here.

Not for: three or more states (use the **line chart** above, or a bump chart); a single series (write the sentence instead); a ranking at one moment with no change (use a **bar chart**); or two variables measured in different units (use a **scatter plot**, because a slope between unlike units means nothing).

#### Layout conventions

- **Two vertical axis rules**, y 40 → 420 at x 320 and x 680: `d.line(x, 40+OY, x, 420+OY, color='ink@0.25', width=1)`. Unlike the parent chart, the slopegraph uses `ink@0.25` in both skins. The plot sits inside x 40 → 956, with the rotated value-axis caption at x=24 as in the parent chart. The legend keeps the house rhythm (rule at y=462, `LEGEND` at 478, key lines at 492 with their text at 496), so a reader of bar, line or treemap finds it where they expect.
- **Keep the run narrower than the plot is tall.** A 360px run against a 380px height puts the steepest shipped slope at 35° and the flattest at 4°. That spread is what "halved" and "barely moved" need to look like different claims. A wider run flattens every slope toward horizontal and throws away the comparison the type exists to make. The leftover width belongs to the label gutters, which need it.
- **Label gutters:** on the left, names end at x=272 and values end at x=304, both right-aligned. On the right they mirror: values start at x=696 and names at x=728. Size the gutter to the longest name. A name that collides with the axis is the one thing here you cannot fix by moving a coordinate. Each label's baseline is 3.5px below its endpoint: `label(d, 272, y + 3.5, 96, name, 'node-name', 'ink', 11, align='right', bold=focal)`.
- **State captions:** `eyebrow` role at 9px (regular), centred under each axis at baseline y=440. The original tracks them `0.14em`, which draw.io cannot do.
- **Series count:** 4–10, deliberately more than the parent chart's cap of 5. That cap exists because eight-vertex polylines tangle in mid-plot. A slopegraph has no mid-plot, so the ceiling comes from endpoint labels colliding, not from the lines. Below 4, a sentence or a pair of bars says it better.
- **No gridlines.** Every endpoint prints its own value, so a gridline adds nothing the figure has not already said. The two axis rules *are* the scale. This departs from the parent line chart, where the gridlines do the reading.
- **Domain:** pick round bounds that contain the data and state them in the source line. The shipped example runs 100–550 ms over y 420 → 40, which is 0.84px per millisecond: `vy(v) = round(420 - (v - 100) * 380 / 450, 1)`. The parent chart's include-zero rule does not bind here, because a slope is unchanged by moving the origin, provided *both* axes move together. A tight domain does magnify every slope equally, so state the bounds and let the reader calibrate.
- **Source line:** right-aligned at x=960, baseline 478, `arrow-label` 8px `muted`, on the same row as `LEGEND`. Size its box with `text_width()`, because a long source line needs ~620px.
- **Legend keys are a 24px line plus its dot**, not the 16×8 rect: `d.line(x, 492+OY, x+24, ...)` plus `dot(d, ..., x+12, 492+OY, r, col)`. A slopegraph key has to show stroke weight, because weight is what marks the focal series.
- **Dots at both endpoints:** `r=3` non-focal, `r=4` focal, both with `dot()`. This also departs from the line chart, which puts dots on the focal series only because it has eight vertices per series and dots everywhere would be mush. A slopegraph has exactly two per series, and both are where a value is read.
- **4px grid** applies to the designed constants: axis positions, gutter edges and state-caption baselines. Endpoint y values are data-scaled and exempt. `poly()` and `dot()` snap only their boxes, because snapping a vertex would move the data. Two inherited constants are also off-grid and stay that way: the legend rule at y=462 and the `LEGEND`/source baseline at 478, which every chart type shares. Both are `line()`/text cells, so the checker exempts them.

#### Colour

- **One accent, and an `ink` opacity ramp for everything else**, not the series palette. In a line chart, hue is the only way to follow a series across eight x-positions, so `series-1`…`series-4` earn their place. Here every series is named at both ends, so hue would encode again what the labels already carry, and it would spend the one-accent rule for nothing. In ddio the ramp is plain role specs: `'ink@0.80'`, `'ink@0.74'` and so on. `poly()` writes them as `strokeOpacity` and `dot()` as `fillOpacity`, so the same code is correct on both skins.
- **The ramp runs 0.80 → 0.62**, ordered by the left-hand value. The hard floor is **0.53**, where an `ink` stroke crosses 3:1 against light paper (0.53 measures 3.03:1, 0.52 measures 2.95:1), and every line in this figure is data, not decoration. The shipped ramp bottoms out at 0.62 (3.84:1) rather than hugging the floor, because a ramp whose lightest member is only just legible has no room left to add a series.
- **Note what the ramp does not buy you.** It separates the ends of the range, not adjacent members: 0.80 and 0.74 are not distinguishable at 1.2px, as the shipped example shows. It helps the reader trace one line through a crossing. It must never be the only way to tell two series apart. That is the labels' job.
- **The accent marks the editorially focal series, not the best or the biggest.** In the shipped example it marks the one service that got *worse*.
- **Focus is carried by stroke weight, not tone:** 2.4px focal against 1.2px. Check the token you actually ship. The default `accent` measures **4.71:1 on light paper** and 5.21:1 on dark. That is still less contrast than the top of the ink ramp it is meant to dominate, so weight is the only cue that survives both skins and greyscale.
- **Be honest about what that leaves.** The default accent clears WCAG 1.4.11's 3:1 floor for a graphical object, but an onboarded accent may not, and a heavier stroke does not raise a contrast ratio. It only makes the mark easier to find. The focal line therefore also clears the bar on redundancy: its position and its two endpoint labels (`ink` at 11.8:1, `muted` at 6.1:1) carry the data. Its accent adds only *which series is focal*, which the legend states in words and the stroke weight repeats. Nothing here rests on the accent alone. Accent contrast is a property of the skin's accent token, not of this variant. The focal bar, focal line and focal treemap cell inherit it too, and style-guide.md holds every skin to the contrast contract.
- **Labels stay `ink` (names) and `muted` (values) on every series, including the focal one.** The default accent passes AA as text (4.71:1), but an onboarded accent often does not. A focal value label in accent is the most common way to make a slopegraph fail contrast while looking deliberate.
- **Legend wording must be skin-neutral: "strongest tone", never "darkest".** The ramp is ink at opacity, so the top of it is the darkest line on light paper and the *lightest* on dark. A legend that says "darker is higher" is false in one of the two variants. It renders perfectly in both, so only reading the dark file catches it.

#### Honest-data rule

**Both axes must carry the same scale and the same units.** That is the entire claim of the type: if the scales differ, the angle of every line is fiction. The original skill gates this with `scripts/verify-slopegraph.py` on SVG `data-*` bindings. draw.io has no equivalent here (see "Declaring the values" below), so the port keeps the rule by construction: `vy()` is the one scale function for both axes, and the script asserts the original coordinates.

- **The two axes must never differ from each other**, not in scale, origin or transform. A shared *origin* matters as much as a shared scale. Shifting one axis tilts every slope by the same amount, so the series still rank correctly against each other while every rate is wrong. That version is harder to spot by eye.
- **A domain tighter than zero is fine; an undisclosed one is not.** Both axes may share a 100–550 window, because moving the origin leaves every slope unchanged when both axes move together. This is exactly where a slopegraph differs from a bar chart, whose truncated baseline distorts the ratio between bars. A tight window does magnify all slopes equally, so the bounds go in the source line and the reader calibrates. Keep log scales out: they make the angle mean nothing.
- **Label both endpoints with actual values.** A slope with no magnitudes is a mood.
- **Round once, then draw from the rounded number**, so the printed label, the declared data and the drawn y are three statements of one number rather than three chances to disagree. In the script, every label and every endpoint come from the same `SERIES` row.
- **If a series is missing an endpoint, drop it and say so.** Never interpolate to complete a line.
- **Crowded endpoint labels are data.** When two series sit a few tenths apart, their labels crowd *because the values are close*. Moving a point to open up space turns a legibility problem into a false statement. It is invisible afterwards, because the moved label now sits comfortably beside the wrong position.
- **Two series that coincide at both endpoints cannot be separated at all.** Merge them into one labelled line, or drop one and name the omission in the source line. Do not nudge them apart: that is the same defect as above with a better excuse.
- **The straight line is a connector, not a trajectory.** Two endpoints say nothing about the path between them: the underlying series may have dipped, spiked or crossed three times. So never read an intermediate value off a slope, and never annotate a crossing with a date. In the shipped example one service regresses while four improve, so its line crosses three others. None of the three crossings is annotated.

#### Declaring the values

The original binds every meaningful visible string to an SVG `data-*` attribute (`data-series`, `data-from`/`data-to`, `data-end`, `data-role="name"`, `data-axis`, `data-state`), and `verify-slopegraph.py` cross-checks them. **draw.io cells carry no such bindings in this port, and no draw.io verifier exists yet.** The script is the declaration instead: one data row per series drives the line, both dots and all four labels.

```python
for name, a, b, op in SERIES:            # ('Recommender', 238, 431, None) is the focal row
    focal = op is None
    col = 'accent' if focal else f'ink@{op:.2f}'
    y1, y2 = vy(a) + OY, vy(b) + OY
    poly(d, f's-{name}', [(320, y1), (680, y2)], stroke=col, width=2.4 if focal else 1.2)
    dot(d, f'd0-{name}', 320, y1, 4 if focal else 3, col)
    dot(d, f'd1-{name}', 680, y2, 4 if focal else 3, col)
    label(d, 272, y1 + 3.5, 96, name, 'node-name', 'ink', 11, align='right', bold=focal)
    label(d, 304, y1 + 3.5, 28, str(a), 'sublabel', 'muted', 9, align='right')
    label(d, 696, y2 + 3.5, 28, str(b), 'sublabel', 'muted', 9, align='left')
    label(d, 728, y2 + 3.5, 96, name, 'node-name', 'ink', 11, align='left', bold=focal)
```

Non-focal series use `ink@0.68`-style strokes at 1.2px, `r=3` dots and names at regular weight. The original's weight 500 is not available in draw.io's `fontStyle` (regular or bold only), so non-focal names render at 400 and the focal name in bold.

The binding rules still guide hand edits. Never move a label off its own endpoint row (that renames the line). Never swap the state captions (that reverses every slope). Print one complete number per value label: a unit suffix is fine (`208ms`), but a thousands separator or a second number in the same label is not. Never apply a rotation or offset to a series line or bound label. The rotated value-axis caption is fine.

#### Anti-patterns

- Different scales, units or origins on the two axes: the type's one unforgivable error.
- A value axis whose two halves disagree, or a tight domain the source line never states.
- Moving an endpoint to make room for its label.
- More than 10 series (labels collide) or fewer than 4 (a sentence is shorter).
- Three or more state columns. That is the parent line chart or a bump chart.
- One hue per series instead of the ink ramp plus a single accent.
- A value label in `accent`, or any text in `soft` (3.48:1 on paper).
- Gridlines, or a value axis that repeats numbers the endpoints already print.
- Annotating the crossing with a date, or reading any intermediate value off a slope.
- A rotation or offset on a series line or bound label that moves the mark away from its data value.
- A visible name, value or state caption that does not come from the data row it describes.
- Curving the connector. There is nothing between the two points to curve through.

### Ridgeline

**Best for:** one **distribution** per series, stacked at a fixed pitch with deliberate overlap, when the shape of each distribution is the story and the series are directly comparable: request latency per service, build duration per pipeline, session length per cohort. The line chart above plots one value per x. A ridgeline plots a whole distribution per row, and the reader reads the silhouette: where the mass sits, how tight it is, whether there is a second peak. A p50/p99 pair cannot show a bimodal service, and a box plot (the Scatter variant) flattens it to a rectangle.

Not for: a single distribution (that is a histogram; one ridge is a ridgeline with the comparison removed); series measured in different units or on different x-ranges, which cannot share the one x-scale the type requires; time series, where each row is one value per moment rather than one distribution; or distributions so similar that the ridges are five copies of one shape, which a table of percentiles says more briefly.

#### Layout conventions

- **One baseline per ridge at a fixed pitch**, inside the same `0 0 1000 500` frame as the other Line variants. The shipped example runs five baselines at y 152/208/264/320/376, a 56px pitch: `d.line(320, base+OY, 680, base+OY, color='ink@0.25', width=1)` (both skins).
- **The x-run is the slopegraph's**, x 320 → 680, sampled at 13 bins 30px apart. The gutters are symmetric about it: names end at x=304 (right-aligned) and ranges start at x=696, both 16px clear of the plot.
- **Name left of the baseline, range right of it**, each on its ridge's own row (baseline `base + 3.5`). The range is the span of the ridge's nonzero mass in x-axis units, which is the number a silhouette cannot give you.
- **Bin ticks** use the `eyebrow` role at 9px (regular) at baseline y=400, centred on bin positions. The x-axis caption is eyebrow 7px at baseline y=424, centred at x=500. The rotated amplitude caption sits at x=24, as in the parent chart. The original tracks all of these, which draw.io cannot do.
- **Ridge count 3–12, bins 8–40.** Below three ridges there is no family of shapes to compare, and two distributions are a pair of small multiples. Past twelve, the stack is taller than a reader can hold one silhouette in mind across. Below eight bins the outline is a histogram dressed as a curve. Past forty, the bins are narrower than the noise in them.
- **Straight segments between bins, closed with `Z`:** one `poly(..., closed=True)` per ridge, whose stroke also runs along the baseline. Do not use splines. The source line states that the drawing is unsmoothed, and a curve through binned counts puts extrema between bins that the sample never measured.
- **Paint order:** all baseline rules first, then the ridges top row to bottom (the shipped order), so each ridge's 0.12 fill overlaps the ridge behind it as depth.
- **No gridlines.** The baselines are the rules, and every ridge prints its own range.
- **Legend keys** are a 24×10 fill with the series stroke along its top edge. y=486 is off the grid, so draw the fill with a closed `poly()` (exact) and the top stroke with `d.line()`. Keys sit at x 40 and 360, with text at baseline 496.

#### Colour

The slopegraph's colour section holds here unchanged, with one addition for the fill. Use one accent on the editorially focal ridge (stroke `accent`, fill `accent@0.16`). Use an `ink` opacity ramp for the rest (`0.80 → 0.62`, floor `0.53`), ordered top row to bottom. Carry focus by stroke weight (2.4px against 1.2px), not tone. Labels stay `ink` (names) and `muted` (ranges) on every ridge, including the focal one.

- **Fill every non-focal ridge with `ink@0.12`**, low enough that two overlapping ridges read as depth rather than as a third tone. This is the one place the type needs a fill at all, because the outline alone does not say which side of the curve is mass.
- **Legend wording stays skin-neutral**: "strongest tone", never "darkest". The ramp is ink at opacity, so its top is the darkest line on light paper and the lightest on dark. A legend that says "darker" is false in one of the two skins while rendering perfectly in both.
- **The accent marks the ridge the story is about, not the worst performer.** In the shipped example it marks the service whose *shape* is unusual, not the slowest one.

#### Honest-data rule

**Every ridge uses one amplitude, stated in the source line.** That is the entire claim of the type. The ridges are stacked so their silhouettes can be compared, and per-ridge normalisation destroys exactly that while rendering beautifully: a rare, flat distribution given its own scale wears the same shape as a tight one. In the port, the one constant `AMP = 2.4` (px per %) builds every vertex: `y = base - AMP * bin`.

- **The baseline never lies.** Each ridge rises from its declared row, and that row must sit on the stack's fixed pitch with its rule drawn across the full bin run. A baseline nudged up to give one ridge headroom is the same falsification as a private amplitude, done with different arithmetic. It is harder to see, because the silhouette above it is untouched.
- **Every ridge shares one x-scale.** A peak at one x must mean one latency on every row, or the column comparison the type exists for is fiction.
- **State the overlap, and keep it an overlap.** Ridges are meant to reach into the row above, which is how the stack reads as depth. A peak that reaches the row *two* above is hidden by the peaks it passes. The fix is more pitch, never a smaller amplitude on one ridge. The source line states the amplitude so the reader can convert a height back into a number.
- **A ridge starts and ends on its own baseline.** The first and last bins are zero, so the outline closes along the baseline. A distribution clipped mid-mass draws a cliff, and a cliff reads as data.
- **No smoothing beyond what the footnote states.** The shipped design smooths nothing at all. If a figure ever does smooth, the footnote names the method and the vertices stay on true values. A spline that invents a second peak looks the same on the page as a service that really has one.
- **Height is share, not volume.** Each ridge is normalised to its own series' count before the shared amplitude is applied, so the tallest ridge is the most concentrated, not the busiest. Say so in the source line. A reader who assumes height is traffic reads the figure exactly backwards.

#### Declaring the values

The original binds `data-ridge`, `data-baseline` and `data-bins` on each SVG path, and `verify-ridgeline.py` holds every vertex to one derived amplitude. The draw.io port has no bindings and no verifier. Its declaration is the `RIDGES` table in `examples/src/ridgeline.py`: one row per ridge (name, baseline, bins, printed range, ramp opacity) drives the baseline rule, the outline and both labels.

```python
for name, base, bins, rng, op in RIDGES:
    focal = op is None
    pts = [(320 + i * 30, round(base - 2.4 * b, 1) + OY) for i, b in enumerate(bins)]
    poly(d, f'ridge-{name}', pts, closed=True, fill='accent@0.16' if focal else 'ink@0.12',
         stroke='accent' if focal else f'ink@{op:.2f}', width=2.4 if focal else 1.2)
    label(d, 304, base + 3.5 + OY, 104, name, 'node-name', 'ink', 11, align='right', bold=focal)
    label(d, 696, base + 3.5 + OY, 64, rng, 'sublabel', 'muted', 9, align='left')
```

Check the printed range against the first and last nonzero bin by hand, through the tick scale (bin i covers `40*i` ms). draw.io stencils have no join setting, so the original's `stroke-linejoin="round"` is not reproduced; at 1.2–2.4px the difference is hard to see.

Never apply a rotation or offset to a ridge outline, baseline rule or bound label that moves the mark away from its data value. The rotated amplitude caption is fine.

#### Anti-patterns

- Per-ridge normalisation, or any second amplitude anywhere in the figure: the type's one unforgivable error.
- A baseline moved off the pitch to buy one ridge headroom, or a baseline rule drawn somewhere other than the row its ridge rises from.
- Ridges sampled on different x-ranges, or an x-scale that is not printed at all.
- Smoothing that puts a peak between two bins, or any spline in a figure whose footnote says the drawing is unsmoothed.
- A ridge clipped mid-mass so the outline closes as a cliff.
- A pitch so tight that peaks hide behind peaks. Increase the pitch; never shrink one ridge.
- One hue per ridge instead of the ink ramp plus a single accent.
- A legend that says "darker is faster", which is false in one of the two skins.
- Fewer than 3 ridges (a histogram or a pair of small multiples) or more than 12.
- Reading traffic off ridge height, or shipping a figure whose source line lets a reader do so.

### Streamgraph

**Best for:** how a total and its composition breathe across many periods: build minutes by pipeline, traffic by service, error budget by subsystem. The symmetric baseline makes the envelope the hero: the stream's height at any period *is* the total, and each layer keeps its share inside it. No other line form gives both at once. A plain multi-series line loses the total, and a 100%-stacked area loses it on purpose.

Not for: exact per-period values (the reader gets shape, not numbers; use a **bar chart** or print a table); two or three periods (use the parent line chart or a **slopegraph**); a single series (the parent chart's area fill already does this against a zero baseline); or ranking stories (a bump chart reads rank; a stream reads volume).

#### Layout conventions

- **Period columns** evenly spaced across the plot, x 80 → 960, using the parent chart's margins. The shipped example runs 12 weekly columns at an 80px pitch. Budget: **3–24 periods, 2–6 layers**. Below 3 periods there is no flow to show. Above 6 layers, the ramp runs out of distinguishable tones.
- **Symmetric baseline at y=230**, the vertical middle of the 40 → 420 plot. Each period's stack is centred on it, so envelope top and bottom always average back to the midline, and the silhouette is the total mirrored about a constant axis. The baseline is a *derived* line, not a drawn one: do not paint it.
- **One shared linear scale** for every layer at every period. The shipped example uses 1.25px per build-minute. State the scale or the bucket size in the source line so the reader can calibrate the envelope.
- **Boundaries are Catmull-Rom smoothed, with control points at 1/6 chord and vertices on true values.** For segment i→i+1: `c1 = p[i] + (p[i+1] - p[i-1]) / 6` and `c2 = p[i+1] - (p[i+2] - p[i]) / 6`, with the end points duplicated at the ends of the run. Round the stacked vertices to 0.1px *before* computing control points, as the original does (`streamgraph.py` reproduces its coordinates exactly). Smoothing bends only the *drawing between* periods. Every on-curve vertex sits exactly where the stacked value puts it. Overshoot between vertices near a sharp change is the honest cost of smoothing; never move a vertex to tame it.
- **One `path()` per layer**: the top boundary left to right as `C` segments, `L` down to the bottom boundary, the bottom boundary back as `C` segments, then `Z`. Give every layer the same stencil box (the full plot band, x 80..960 × y 40..420, which is on the grid) and translate absolute coordinates into it, so no box snapping is needed.
- **Stack order is fixed for the whole figure, largest totals innermost.** The two biggest layers hug the midline, and smaller ones ride the outer edges where the curvature is. The order never changes per period.
- **Layer boundaries get a 1px `paper` hairline** (`stroke='paper', stroke_width=1`), so adjacent tones separate where they run thin.
- **Period captions** use the `arrow-label` role at 8px, centred under each column at baseline y=440. The original tracks them `0.08em`.
- **No y-axis ticks and no gridlines.** The form is about the shape of the envelope. Per-layer totals are printed in the legend, and a tick grid would invite reading precise values off a curve that cannot deliver them.
- **Annotate at most one landmark period**: a short hairline above the envelope (`d.line(640, 52 + OY, 640, 92 + OY, color='ink@0.35', width=1)`) and a mono eyebrow label at 7px, baseline 44. The shipped example marks the week the focal layer becomes the largest. With more than one landmark, the shape stops being the hero.
- **Legend keys are 16×8 rects** (area fills, like the parent chart), one entry per layer **with its total**: `Unit · 789 min`. The legend is where the numbers live. The house rhythm applies as everywhere: rule at y=462, `LEGEND` at 478, keys at 488 with text at 496. Keys at x 40/264/424/624/784 with y 488 are already on the grid, so plain `d.shape(..., 16, 8, fill=..., stroke='none')` works.
- **4px grid** applies to the designed constants: columns, caption baselines and legend rows. Boundary y values are data-scaled and exempt.

#### Colour

- **One accent layer for the editorially focal series, and an `ink` opacity ramp for the rest**, never the series palette. Layers are named in the legend, so hue would encode again what the labels already say. The shipped ramp runs 0.78 → 0.30, **strongest tone on the largest layer** (Unit `ink@0.78`, Integration `0.62`, Lint `0.46`, Docs `0.30`, End-to-end solid `accent`). Adjacent tones in the stack need at least ~0.15 of separation, or the hairline is doing all the work.
- Fills may run lighter than a line could. These are areas bounded by `paper` hairlines with no text on them, so the 3:1 stroke floor that binds the slopegraph ramp does not bind here. What does bind: every fill must still be `ink` at opacity (or `accent`), and no text ever sits on a layer.
- **Legend wording must be skin-neutral**: "strongest tone", never "darkest". The ramp inverts on dark paper.
- **Layer names must not contain digits.** The legend prints one number per entry (the total): `E2E` fails, `End-to-end` passes.

#### Honest-data rule

**The envelope is a claim about the total, and the layers are a claim about its parts.** The original enforces both with `verify-streamgraph.py`. In the port, both come from the one `LAYERS` table.

- **Use a zero-sum baseline, and state it.** Every period centres on one midline: baseline = −total/2, the classic silhouette. Say so in the source line. A baseline that drifts per period to minimise wiggle reorders what the eye reads as growth. A baseline pinned to the bottom is a stacked area in disguise. Neither is this type.
- **One scale, every layer, every period.** A layer drawn at its own scale makes its share a lie while the envelope stays plausible.
- **Zero periods stay in the domain, because the pinch IS data.** The shipped docs pipeline runs nothing in weeks five and six, so its band pinches to zero thickness and reopens. Never bridge, resample or drop a zero to prettify the flow.
- **No layer dropped silently.** Every drawn layer appears in the legend with its total, and every legend entry has a drawn layer. A stream that quietly loses a small series overstates every share that remains.
- **State the bucket size** (weekly, daily, per release) in the source line. Resampling to a coarser bucket smooths the story, and the reader deserves to know which story they got.
- **Totals are sums, not typed numbers.** The legend total must equal the sum of the layer's per-period values. `streamgraph.py` prints `sum(vals)`, so there is one number with three statements (values, geometry, print) and no chance for them to disagree.

#### Declaring the values

The original's `data-layer`/`data-values`/`data-total`/`data-period` bindings have no draw.io counterpart in this port. The `LAYERS` table is the declaration:

```python
LAYERS = [  # bottom -> top, fixed for the whole figure
    ('Docs', [8, 9, 7, 6, 0, 0, 5, 7, 8, 8, 9, 9], 'ink@0.30', 'paused'),
    ...
    ('End-to-end', [12, 15, 19, 26, 34, 45, 58, 72, 85, 96, 108, 118], 'accent', 'focal'),
    ('Lint', [12, 12, 13, 12, 13, 14, 13, 14, 14, 15, 15, 16], 'ink@0.46', None),
]
b = boundaries()          # stacked y per period, centred on 230 at 1.25 px/min, rounded to 0.1
for k, (name, _, fill, _) in enumerate(LAYERS):
    layer_path(d, f'layer-{name}', top=b[k + 1], bot=b[k], fill=fill)
```

The original checker verified that on-curve vertices sit at the shared period columns, that thicknesses match the values on one scale, that layers tile with no gap or overlap, that the envelope stays centred, that control points are exactly Catmull-Rom at 1/6 chord, and that each legend entry names its own layer with the right total. The script keeps those rules by construction: it asserts the original W01 boundaries and derives every control point from the vertices. Keep hand edits within the same rules.

#### Anti-patterns

- A wiggle-minimised baseline that reorders layers per period, after which the legend stops meaning anything.
- A bottom-pinned baseline presented as a streamgraph. That is a stacked area; the symmetric silhouette is the type.
- One hue per layer instead of the ink ramp plus a single accent.
- Y-axis ticks, or reading a precise value off a layer's thickness. Totals live in the legend.
- Bridging or dropping zero periods, or resampling to a bucket the source line does not state.
- More than 6 layers (indistinguishable tones) or fewer than 3 periods (no flow to show).
- Text on a layer fill, or a layer name carrying digits.
- A rotation or offset on a layer path, ridge outline or bound label that moves the mark away from its data value. The rotated axis caption is fine.
- Moving a vertex off its true value to tame smoothing overshoot or open room for an annotation.
- A legend name, total or period caption that does not come from the layer data it describes. An entry printing one layer's name with another's total satisfies every number in the figure and still hands the reader the wrong band.

### Bump chart

**Best for:** rank movement across **3–6 ordered snapshots** when position, not magnitude, is the story: package popularity by quarter, team standings by sprint, top queries by month. The slopegraph above shows two moments and keeps magnitude. A bump chart gives up magnitude entirely to show *several* moments of pure position. That trade is the type: the vertical axis is rank, every row is one rank apart, and a flat line means "nothing displaced it", not "nothing changed".

Not for: exactly two snapshots (use the **slopegraph** above); magnitude stories (a series whose downloads doubled while its rank held draws a flat line, and if that surprise matters the reader needed a **line chart**); fewer than 4 series (a sentence is shorter) or more than 8 (spaghetti with a legend).

#### Layout conventions

- **One vertical axis rule per snapshot**, evenly pitched inside the plot, y 64 → 392 (`ink@0.25`, both skins). Use the slopegraph's label gutters: on the left, names end at x=272 and first ranks at x=304 (right-aligned); on the right they mirror from x=696 (ranks) and x=728 (names). The shipped example runs four axes at x 320/440/560/680: the same 360px run as the slopegraph, spent in three segments instead of one.
- **Rank rows on a fixed pitch.** The shipped grid is `y = 88 + 56 × (rank − 1)`. Rank is ordinal, so, unlike the slopegraph, whose endpoint y values are data-scaled and exempt from the grid, **every vertex lands exactly on the 4px grid**. There is no honest reason for a vertex to sit off its row. `dot()` boxes are still snapped outward, because an `r=3` dot is 6px wide.
- **Straight segments between adjacent snapshots, and dots at every vertex** (`r=3`, focal `r=4`): one `poly()` per series plus `dot()` per vertex. Never use splines: a curve between two quarterly snapshots draws a trajectory nobody measured.
- **Labels at first and last appearance**: name and rank (`#1`…`#6`; the sigil keeps a rank from reading as a magnitude) at both ends. Each label sits on its own series' row **and in the gutter outboard of the end it names**. Both coordinates matter. The row says which series a label belongs to, and the column says which *end* of it; neither implies the other. A first-end label slid along its row into the plot prints every rank correctly but reads against the wrong snapshot.
- **Snapshot captions** use the `eyebrow` role at 9px (regular), centred under each axis at baseline y=416. The original tracks them `0.14em`.
- **Rotated caption** centred at (24, 228).
- **Series count 4–8, snapshots 3–6.** Two snapshots are a slopegraph. Past six, the columns compress until rank changes cannot be followed.
- **No gridlines.** The dots are the readable positions and the axis rules are the columns.
- **Legend** as in the slopegraph: 24px line keys with their dot at y=492, x 40 and 320.

#### Colour

Everything the slopegraph's colour section says holds here unchanged:

- One accent on the editorially focal series.
- An `ink` opacity ramp (`0.80 → 0.62`, floor 0.53) for the rest, ordered by first-snapshot rank, so the legend can say "opacity records the Q1 order" and stay skin-neutral.
- Focus carried by stroke weight (2.4px against 1.2px) and dot size rather than tone.
- Labels in `ink`/`muted` on every series, including the focal one.

The accent marks the series the story is about, never the winner: the shipped example spends it on the package that *fell*. Draw the focal series last, so its descent crosses over, not under, the lines it passes on the way down.

#### Honest-data rule

**State the ranking key and the tie-break in the source line.** Rank hides magnitude by design, so the footnote is where a reader learns what "first" means and why no two series ever share a row. Every snapshot's ranks must be a permutation of 1..N, and `bump.py` asserts it. A duplicated rank is a tie the stated tie-break cannot produce. A skipped rank is an empty row the reader fills with a series that is not there.

- **If the ranking measure changed definition between snapshots, the chart is invalid.** Ranks under different measures are not comparable, and no drawing convention repairs that.
- **A series that enters late or leaves early starts or stops.** A real gap is drawn as absence, never interpolated across. But this port has no way to declare a gap, so every series must visit every snapshot, and `bump.py`'s per-snapshot permutation assert enforces it. A series with fewer vertices than there are snapshots is a finding, not a gap. Do not split the `poly()` to fake one until a gap convention and a matching assert exist.
- **Never smooth a tie into a crossing.** The tie-break decides the order, and drawing anything else invents a rank.
- **Never nudge a vertex off its row** to dodge a label collision. It reads as a rank between two ranks.

#### Declaring the values

The original binds `data-ranks` on each SVG path, and `verify-bump.py` checks the grid, the permutations, the segments, the dots, the focus pairing and label placement. The port's declaration is the `SERIES` table, and every vertex, dot and label comes from it:

```python
SERIES = [('authx', [2, 3, 3, 2], 0.80), ..., ('legacy-http', [1, 2, 4, 6], None)]  # None = focal
for name, ranks, op in SERIES:
    focal = op is None
    col = 'accent' if focal else f'ink@{op:.2f}'
    pts = [(x, 88 + 56 * (r - 1) + OY) for x, r in zip((320, 440, 560, 680), ranks)]
    poly(d, f's-{name}', pts, stroke=col, width=2.4 if focal else 1.2)
    for i, (x, y) in enumerate(pts):
        dot(d, f'd{i}-{name}', x, y, 4 if focal else 3, col)
    label(d, 272, pts[0][1] + 3.5, 88, name, 'node-name', 'ink', 11, align='right', bold=focal)
    label(d, 304, pts[0][1] + 3.5, 24, f'#{ranks[0]}', 'sublabel', 'muted', 9, align='right')
    label(d, 696, pts[-1][1] + 3.5, 24, f'#{ranks[-1]}', 'sublabel', 'muted', 9, align='left')
    label(d, 728, pts[-1][1] + 3.5, 88, name, 'node-name', 'ink', 11, align='left', bold=focal)
```

## What draw.io cannot reproduce

- **Letter-spacing.** Tracked eyebrows, state captions, ticks, the `LEGEND` label and source lines render untracked, so they are narrower than the original. Boxes are sized without tracking.
- **Font weight 500.** `fontStyle` is regular or bold only. Non-focal series names (weight 500 in the original) render at 400, and focal names in bold.
- **Line joins on stencils.** `path()` exposes no `stroke-linejoin`, so polylines and ridges use the stencil default instead of `round`. This is barely visible at these widths.
- **The dot-grid paper texture** behind the original SVG is not drawn. No chart port draws it.
- **`data-*` bindings and the `verify-*.py` gates.** draw.io cells carry no data attributes in this port, and no draw.io verifiers exist. The honest-data rules hold by construction, because each example's geometry and labels come from one data table in `examples/src/*.py`, with asserts against the original's coordinates. Re-run the script after a data change rather than dragging marks by hand.
- **Dragging a mark drags its geometry only.** A dot, its line and its labels are separate cells. Moving one by hand breaks the data, so select whole series (or regenerate) when editing.

## Examples

- `examples/example-line.drawio`: line chart, light (source `examples/src/line.py`, which also defines the shared chart-mark helpers)
- `examples/example-line-dark.drawio`: line chart, dark
- `examples/example-slopegraph.drawio`: slopegraph, light (source `examples/src/slopegraph.py`)
- `examples/example-slopegraph-dark.drawio`: slopegraph, dark
- `examples/example-ridgeline.drawio`: ridgeline, light (source `examples/src/ridgeline.py`)
- `examples/example-ridgeline-dark.drawio`: ridgeline, dark
- `examples/example-streamgraph.drawio`: streamgraph, light (source `examples/src/streamgraph.py`)
- `examples/example-streamgraph-dark.drawio`: streamgraph, dark
- `examples/example-bump.drawio`: bump chart, light (source `examples/src/bump.py`)
- `examples/example-bump-dark.drawio`: bump chart, dark

The original's `-full` (full editorial) variants are not ported. Each script builds both skins from one `build(skin)` function: `cd examples/src && python3 <name>.py`.
