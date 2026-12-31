# Scatter Plot

**Best for:** correlation and distribution — two continuous variables plotted against each other. Use when the relationship (or lack of one) between variables is the message, or when you need to identify clusters, outliers, and high/low performers.

A scatter plot is a chart, not a schematic: points, bubbles, boxes, axes, gridlines and leaders are plain `path()`, `shape()` and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Layout conventions

All coordinates below are the original `0 0 1000 500` plot frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title()`), so shift every y down by `OY = 80` and make the page `1000 x 600` (500 + 80 title band + 20 bottom margin).

- **Plot area margins:** left 80px, bottom 60px, top 40px, right 40px — inside the 1000x500 frame. Plot band x 80→960, y 40→420.
- **Point count:** 5–30 points. Fewer → just describe the relationship in prose; more → bin into a density contour.
- **Axes:** X at y=420 (baseline), Y at x=80: `d.line(80, 420, 960, 420, color='ink@0.25', width=1)` and `d.line(80, 40, 80, 420, ...)` (`ink@0.20` in dark for the scatter; the variants keep 0.25). Tick labels are `arrow-label` role 8px `muted`: y ticks right-aligned with their right edge at x=72, x ticks centred on baseline 440. Gridlines 4–6 per axis at equal intervals, `ink@0.08` 0.8px (the top one `ink@0.06`).
- **Axis captions:** 7px `eyebrow` role `muted`. The x caption is centred at x=520 on baseline 492 (it lands in the legend row; keep it there). The y caption is rotated −90° about (24, 230): a text-styled `shape()` with `extra={'text': None, 'rotation': '-90', 'fontSize': '7', 'fontStyle': '0'}`, centred on (24, 230+OY) — see `rotated_caption()` in `examples/src/scatter.py`. Text cells are exempt from the grid and bounds check, so the original x=24 survives.
- **Point shape:** circle r=5 for standard points, r=6 for focal. Focal point `accent @ 0.15` fill (0.18 dark) + `accent` stroke 1.2. Others `muted @ 0.20` fill + `muted` stroke 1.
- **Labels on points (optional):** `arrow-label` role 8px caps on a paper mask: `d.text(x, y, 64, 12, 'PLATFORM', role='arrow-label', size=8, align='center', mask=True)` with the box at the original mask rect. Label at most 2–3 points; not all. The scatter example's focal label is `accent` text; the bubble and beeswarm examples keep their labels `ink`/`muted` (see the bubble colour rules).
- **Trend line (optional):** `d.line(x1, y1, x2, y2, color='ink@0.18', width=1, dashed='4 3')` (`ink@0.20` dark) from lower-left to upper-right. Never force a perfect fit — only add if the trend is visually obvious.
- **Quadrant dividers (optional):** light dashed lines at the median x and y to split into quadrants. Label each quadrant in the `arrow-label` role at 8px. The example's corner captions (`HIGH LEAD TIME` / `LOW LEAD TIME`, x=88, baselines 56 and 412) are `ink @ 0.25` (0.22 dark). `text()` composites a translucent colour to an off-palette hex, which the checker fails, so keep `color='ink'` and add draw.io's `textOpacity` to the cell — see `ghost()` in `examples/src/scatter.py`.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (see `label()` in the example scripts).
- **Legend:** hairline `d.line(40, 462, 960, 462, color='ink@0.10', width=0.8, layer='top')`, `LEGEND` eyebrow 8px on baseline 478 at x=40, keys centred on y=490 with 8.5px `node-name` labels (weight 400, `muted`) on baseline 494, 16px right of the key centre. Build it by hand; `d.legend()` puts 12x8 swatches on the LEGEND line.

### Point pattern

Every circle is a `path()` with two arcs inside a 4px-grid box that encloses it. A `shape('ellipse')` at `(cx - r, cy - r)` fails the checker's grid rule, and snapping it would move the data. The stencil's local coordinates map 1:1 to its box, so the centre stays exact.

```python
import math
def circle(d, id, cx, cy, r, fill, stroke='none', width=1, layer='nodes'):
    x0, y0 = math.floor((cx - r - 2) / 4) * 4, math.floor((cy - r - 2) / 4) * 4
    x1, y1 = math.ceil((cx + r + 2) / 4) * 4, math.ceil((cy + r + 2) / 4) * 4
    lx, ly = cx - x0, cy - y0
    cmds = [('M', lx - r, ly), ('A', r, r, 0, 1, 1, lx + r, ly), ('A', r, r, 0, 1, 1, lx - r, ly), ('Z',)]
    return d.path(id, x0, y0, x1 - x0, y1 - y0, cmds, fill=fill, stroke=stroke, stroke_width=width, layer=layer)

# Non-focal point: paper underlay, then the tinted mark
circle(d, 'pt3-under', X, Y, 5, 'paper')
circle(d, 'pt3', X, Y, 5, 'muted@0.20', stroke='muted', width=1)

# Focal point
circle(d, 'focal-under', X, Y, 6, 'paper')
circle(d, 'focal', X, Y, 6, 'accent@0.15', stroke='accent', width=1.2)
```

The underlay and the mark are separate cells (a stencil has one fill), so moving a point by hand leaves its underlay behind. Select both, or better, change the value in the script and regenerate.

## Anti-patterns

- More than 30 points without clustering (jitter/mush) — when the crowd itself is the story, hand it to the **beeswarm variant** below, which packs instead of jittering.
- Forced trend line when the data is genuinely scattered — dishonest.
- Point labels on every point (label the focal and 1–2 notable outliers only).
- Ad-hoc bubble size encoding on a plain scatter. Size perception is unreliable enough that it earns its own contract: when the third value genuinely matters, use the **bubble variant** below, which pins area to the value; when it doesn't, a third axis label or a focal choice says it cheaper.
- Axes that don't include zero when the absolute position matters; axes that do include zero when the range is tiny and far from zero.
- Snapping a point to the 4px grid. Grid-snap the enclosing box, never the centre.

## How the honest-data contract carries over

The original variants bind every drawn quantity to `data-*` attributes (`data-x`, `data-y`, `data-size`, `data-value`, `data-q1`…, `data-tick`, `data-name`) and gate them with `scripts/verify-bubble.py`, `verify-beeswarm.py` and `verify-box-plot.py`. **draw.io has no place for those attributes in an exported figure, and this skill ships no such verifiers** (`scripts/` holds only `check_drawio.py`, which checks grid, palette, text and edges, not data). The substitute:

- **Declare each value once in the `.py`** (a table at the top of the script) and compute every centre, radius, box edge and tick from it with the stated scale. Never type a pixel position for a data mark.
- **Assert the type's invariants in code.** `bubble.py` asserts every computed centre and radius against the original's pixels (`scatter.py` does so for the focal point); `beeswarm.py` asserts the sample count and that no two dot centres are closer than `2r`; `box-plot.py` asserts the five-number order and that every outlier sits outside the whiskers and Tukey fences.
- **Name cells after what they encode** (`payments`, `req-4c1f`, `checkout-box`, `checkout-median`) so a reader of the XML can find a mark by name.
- **The "no transform" rule becomes "no rotation and no hand-dragging of data marks".** draw.io cells carry their position in `mxGeometry`; a `rotation` style or a manual drag moves the mark away from the number the script computed. Change data in the script and regenerate. The rotated value-axis caption is fine — it is neither data nor a bound label.

Every rule below still applies as written; only the enforcement moved from a verifier to the script.

### Bubble

**Best for:** three quantities per item — x, y, and a magnitude — where the *joint* reading is the story: which items combine a bad position with a big footprint. The shipped example plots services by p95 latency and error rate with area as request volume, and the point of the figure is exactly the multiplication a two-variable scatter cannot do — the slowest service barely matters and the risky one is not the slowest.

Not for: a third value that is really a category (use the focal accent or facet it); two variables (that is the parent scatter — size on everything is decoration); or magnitudes spanning several orders (the small bubbles vanish; bin, or plot the magnitude on an axis of its own).

#### Layout conventions

- **Same plot frame as the parent:** margins left 80, bottom 60, top 40, right 40 inside `0 0 1000 500`; X rule at `y=420`, Y rule at `x=80`; gridlines at the parent's positions; legend on the house rhythm (rule `y=462`, `LEGEND` at `478`, keys at `490`). Add `OY` on the page.
- **Item count:** 5–15. Below 5 a table says it better; above 15 the areas start stacking and the reading degrades to a density cloud — which is the parent's contour territory, not this.
- **Radius from area:** `r = K·√value` for one constant K across the figure, sized so the largest bubble stays inside the plot (the shipped example uses `K = 1.4` on requests-per-second, giving 10.8–42px). State the area scale in the source line.
- **Ticks:** 4–6 per axis at equal intervals, `arrow-label` role 8px, same placement as the parent. Compute their positions from the same scale as the bubbles.
- **Paper underlay per bubble**, same radius, painted immediately beneath — the translucent fill must not show gridlines through itself, because the fill's job is to read as one solid area.
- **Draw order: largest first.** A small bubble painted early is buried under a later giant and its area is unreadable. In ddio, cells in one layer paint in insertion order, so sort by value descending before the loop (`sorted(SERVICES, key=lambda s: -s[3])`) and emit each underlay just before its bubble.
- **Labels:** the focal bubble plus at most 2–3 outliers a reader will look for, `arrow-label` role 8px caps on a 64x12 paper mask (`d.text(..., mask=True)`), with an id naming the bubble. Never all of them.
- **Source line:** right-aligned at x=960 on the `LEGEND` baseline (478), `arrow-label` 8px `muted`, box width from `text_width(SOURCE, 8, mono=True)`.
- **4px grid** applies to the designed constants — axis rules, gridlines, tick baselines, legend rows. Bubble centres and radii are data-scaled and exempt; the `circle()` helper snaps only the enclosing box.

#### Colour

- **One accent bubble, and an `ink` opacity ramp for everything else** — never a hue per item. Every labelled bubble is named where it sits, so hue would re-encode what the labels already carry.
- **The accent marks the editorially focal item, not the biggest or the worst single number.** In the shipped example it marks the service whose *combination* is the risk: near-peak volume on the worst error rate.
- **The ramp runs faintest-on-largest** (`ink@0.14` on the largest fill up to `ink@0.35` on the smallest in the shipped example, same in both skins). This is ink-mass compensation, not an encoding: a giant bubble at the same opacity as a small one dominates the page by area alone. Tone is **not** a fourth variable — the legend must say which end of the ramp is which, in skin-neutral terms ("faintest fill is the largest bubble" survives both skins; "darkest" ships false on one of them).
- **Every bubble keeps a `muted` stroke** (6.11:1 on light paper, 7.07:1 on dark) — the fills sit at opacities well under 3:1, so the stroke carries WCAG 1.4.11 for the mark's edge. The focal bubble's accent stroke measures 4.71:1 on light paper with the default skin and may measure less on an onboarded one; its data is carried redundantly — position, label, and the legend naming it in words.
- **Labels stay `ink` or `muted`**, including the focal one. Accent text at 8px misses AA on light paper.

#### Honest-data rule

**Area encodes the third value — never radius.** Radius-proportional sizing squares the claim: a 6× value reads as 36× the ink.

- **One finite, nonzero linear scale per axis, every bubble on it.** A bubble nudged aside because two crowd each other reads as a different number; crowded bubbles are data, and the honest fixes are a hairline of separation (which the largest-first rule provides) or fewer items — never a moved centre.
- **Axes include zero, or the source line states the bounds.** No log scale without saying so — and area next to a log axis is a reading most audiences get wrong, so prefer not at all.
- **Omitted items are counted in the footnote.** A bubble chart with the inconvenient giant quietly missing is the same lie as a truncated axis.
- **A non-positive magnitude cannot be a bubble.** Area has no sign; omit the item and say so.
- **Round once, then draw from the rounded number** (the example rounds `r` to 0.1px), so the declared value and the drawn geometry are two statements of one number.

#### Declaring the values

```python
# x = 80 + 1.76·ms, y = 420 - 95·pct, r = 1.4·√(req/s); one row per bubble, declared once.
SERVICES = [('Gateway', 85, 0.5, 900, 0.14), ('Payments', 260, 2.8, 760, None), ...]
for name, ms, pct, rps, op in sorted(SERVICES, key=lambda s: -s[3]):      # largest first
    cx, cy, r = round(80 + 1.76 * ms, 1), round(420 - 95 * pct, 1), round(1.4 * math.sqrt(rps), 1)
    circle(d, f'{name.lower()}-under', cx, cy + OY, r, 'paper')
    if name == 'Payments':
        circle(d, 'payments', cx, cy + OY, r, 'accent@0.15', stroke='accent', width=1.2)
    else:
        circle(d, name.lower(), cx, cy + OY, r, f'ink@{op:.2f}', stroke='muted', width=1)
d.text(506, 99 + OY, 64, 12, 'PAYMENTS', role='arrow-label', color='ink', size=8, align='center',
       mask=True, id='payments-label')
```

What the original's bindings bought, and what stands in for them here:

| Original binding | Without it | draw.io port |
|---|---|---|
| `data-x` / `data-y` on the circle | A nudged centre could not be caught. | Centre computed from the declared value; asserted in the script. |
| `data-size` on the circle | Nothing pins area to the value. | `r = K·√value` in one place; one K for the figure. |
| `data-name` on the circle and label | Labels could swap between bubbles. | Cell ids `payments` / `payments-label`; label placed from the same row. |
| `data-tick` / `data-value` on a tick | The printed axis could be relabelled. | Tick positions computed from the same scale as the marks. |

#### Anti-patterns

- Radius proportional to the value — the type's one unforgivable error.
- Moving a bubble to stop it overlapping a neighbour, or drawing a small bubble under a large one.
- A hue per item instead of the ink ramp plus a single accent, or a legend that reads the ramp as data.
- A log axis the source line never states, or a truncated axis with no stated bounds.
- Labelling every bubble (the focal plus 2–3 outliers, no more).
- A `rotation` style on a bubble or a bound label, or hand-dragging a bubble in draw.io.
- A visible label or tick typed as a literal position instead of computed from the declared data.
- Size on a value nobody will read — if the areas do not change the story, this is the parent scatter wearing a costume.

### Beeswarm

**Best for:** a full distribution where every unit deserves its own mark — one dot per item on a single shared value axis, dodged perpendicular so nothing overlaps. Use when the *shape* of the crowd and its outliers are the story a summary number would hide: the shipped example plots 138 per-request latency samples for one endpoint, and the point of the figure is that a healthy median and an ugly p99 are the same dataset.

Not for: two variables (that is the parent scatter); comparing distributions across many groups (facet, a ridgeline, or the **box plot variant** below); more than ~300 items (the packing outgrows the band — bin into a histogram); or a handful of values (below 20 there is no distribution to swarm, and a table says it shorter).

#### Layout conventions

- **One value axis, horizontal, at the parent's baseline** (`y=420` inside `0 0 1000 500`, plot margins left 80, right 40), with 4–6 ticks at equal intervals in the `arrow-label` role at 8px and **vertical gridlines only** (`ink@0.08`, y 40→420) — the swarm axis has no scale to grid, and a horizontal rule through the band would invite reading the packing offsets as values. No y axis line and no y caption.
- **Dot count: 20–300**, one dot per item, all at one radius (the shipped example uses `r=4`). The original's verifier enforced both ends; here assert the count in the script.
- **Greedy dodge around a midline** (`y=230` in the shipped example): each dot takes the first free slot alternating above/below at a fixed pitch of `2r+2`. The dodge is packing, not data — any collision-free arrangement is legitimate. The example stores each sample as `(value, slot)` and draws it at `x = 80 + 2·ms`, `y = 230 + 10·slot`.
- **Labels: the focal dot plus the outliers a reader will look for, at most 6.** `arrow-label` role 8px caps on a 60x12 paper mask, one tier per label, alternating sides of the band, each tied to its dot by a hairline leader `d.line(x, y1, x, y2, color='ink@0.10', width=0.8)`.
- **Source line** right-aligned on the `LEGEND` baseline, as in the bubble.
- **4px grid** applies to the designed constants — the axis rule, gridlines, tick baselines, legend rows. Dot positions are data-scaled on the value axis and packing-scaled on the swarm axis, and both are exempt; the `circle()` helper snaps only the enclosing box.

#### Colour

- **One ink fill for every non-focal dot** (`ink@0.55` in the shipped example, both skins) plus a `muted` stroke 0.75 for the mark's edge, and **at most one accent dot** (`accent@0.55`, `accent` stroke 1.2). Density must read as swarm *thickness*, never as tone: every non-focal dot gets literally the same fill spec.
- **The accent marks the editorially focal item** — in the shipped example the single slowest request, the one the title is about — never a hue per group. Groups are a facet decision, not a palette decision.
- **The focal dot keeps the shared radius.** Its cues are the accent fill and stroke, its label, and the legend naming it in words; a bigger focal dot is a second encoding and breaks the packing.

#### Honest-data rule

**The value axis is exact and shared; the swarm axis carries no meaning — and says so.** The legend or source line states that the vertical spread is packing, states the axis bounds, and counts anything omitted.

- **No dot is dropped, binned, or jittered off its true value.** One dot = one item at exactly its value on one linear scale.
- **Overlap is resolved by the perpendicular dodge, never by moving a dot along the value axis.** Two items with one value share an x and dodge apart; crowding is data, and the honest rendering of a crowd is thickness.
- **No two dots overprint.** A dot painted over another turns density into darkness, which the eye reads as a value nobody declared. Assert that no two dot centres are closer than `2r` (as `beeswarm.py` does, pairwise).
- **Linear scale only in the shipped grammar.** If the spread demands log, say so in the source line.

#### Declaring the values

```python
# x = 80 + 2·ms (value); y = 230 + 10·slot (packing only, states nothing).
SAMPLES = [(52, 0), (53, -1), (55, 1), ..., (388, 0), (402, 0), (431, 0)]
NAMED = {388: 'req-77d3', 402: 'req-09aa', 431: 'req-4c1f'}
for i, (v, slot) in enumerate(SAMPLES):
    cx, cy = 80 + 2 * v, 230 + 10 * slot + OY
    key = NAMED.get(v, f'dot{i}')
    circle(d, f'{key}-under', cx, cy, 4, 'paper')
    if v == 431:
        circle(d, key, cx, cy, 4, 'accent@0.55', stroke='accent', width=1.2)
    else:
        circle(d, key, cx, cy, 4, 'ink@0.55', stroke='muted', width=0.75)
d.line(942, 222 + OY, 942, 128 + OY, color='ink@0.10', width=0.8, id='req-4c1f-leader')
d.text(912, 111 + OY, 60, 12, 'REQ-4C1F', role='arrow-label', color='ink', size=8, align='center',
       mask=True, id='req-4c1f-label')
```

| Original binding | Without it | draw.io port |
|---|---|---|
| `data-value` on the circle | A dot nudged along the value axis could not be caught. | x computed from the declared value. |
| `data-name` on focal/outlier circles | Swapped labels rename both dots silently. Names must be non-empty and unique. | Cell ids from `NAMED`; ddio raises `ValueError` on a duplicate id, so two dots cannot share a name. |
| `data-name` on a label | The label floats free. | Label and leader x computed from the same value as the dot. |
| `data-tick` / `data-value` on a tick | The printed axis could be relabelled. | Ticks computed from the same scale. |

**Nothing may position a mark except its own geometry.** In draw.io that means no `rotation` style and no manual drag on a dot, a label, a tick or a leader; change the data and regenerate.

#### Anti-patterns

- Moving a dot along the value axis to open up space — the type's one unforgivable error.
- Binning or averaging before plotting (that is a histogram wearing a costume), or quietly dropping the inconvenient outlier.
- Dot size as a second encoding (that is the **bubble variant**), or opacity as a value encoding while also dodging.
- Meaning smuggled into the swarm axis: sorting the dodge by a second variable, or a midline drawn as if it were a scale.
- A hue per group instead of one ink plus a single accent.
- Labelling more than the focal dot and a handful of outliers.
- Positioning a dot, a label, a tick or a leader by hand-drag or a `rotation` style.
- Two dots sharing a name, or an empty one: a name that identifies two marks identifies neither.
- A visible label or tick typed as a literal position instead of computed from the declared data.

### Box plot

**Best for:** comparing the *shape* of a few distributions when the five-number summary is the story — one box per group on a single shared value axis. Use it when a median would hide the spread, and when drawing every unit (the beeswarm) would hide the comparison: the shipped example plots per-request latency for five services, and the point of the figure is that Checkout's median still looks survivable while its box already runs 80–200 ms.

Not for: two continuous variables (that is the parent scatter); one distribution of individuals (that is the **beeswarm variant**); the silhouette of many distributions (that is the **ridgeline** on Line); a single number per category (that is a bar).

#### Layout conventions

- **Orientation:** horizontal only. Rows stack downward and the value axis runs left → right; a vertical box plot forces rotated category labels, which this variant does not.
- **Same plot frame as the parent:** value axis at `y=420` inside `0 0 1000 500`, `d.line(160, 420, 960, 420, color='ink@0.25', width=1)`. Category labels take a 160px left margin (right-aligned at `x=148`, `node-name` role 11px 600 `ink`), so the scale starts at `x=160`. The shipped example uses `x = 160 + 2·ms` on a 0–400 domain.
- **Gridlines:** vertical at each tick, y 56→400, `ink@0.08`, the two ends (0 and 400) `ink@0.06`. Tick labels centred on baseline 440. Axis caption 7px eyebrow centred at x=560, baseline 456.
- **Series count: 3–8.** Below 3 a table says it shorter; above 8 split an overview from per-series detail.
- **One box per series**, height 32px, centred on the row (the example's row centres are 80, 148, 216, 284, 352 — pitch 68). Paper underlay immediately beneath so gridlines do not show through the translucent fill: `d.shape(id+'-under', x_q1, top, x_q3 - x_q1, 32, fill='paper', stroke='none', rx=2)`, then the box with the same geometry. `shape()` works only when both box edges land on the 4px grid (in the example every q1 and q3 is even, so `160 + 2·ms` is a multiple of 4; q1=19 would give x=198 and a grid FAIL). Otherwise draw the box as a rounded-rect `path()` inside a snapped enclosing box, like the dots. Never fit the scale or a quartile to the grid.
- **Tukey fences, not the theoretical fence:** whiskers run to the last inlier inside `q1 - 1.5·IQR` and `q3 + 1.5·IQR`, with 16px caps — four `d.line()` cells in `ink@0.55` (0.40 dark), 1px, in the default `zones` layer so they sit under the box. Outliers are `r=4` `circle()` dots strictly outside those whiskers and fences, on paper underlays.
- **Median** is a vertical `ink` line through the box at q2, 1.5px. **It must go in `layer='top'`**: `line()` defaults to the `zones` layer, under every `nodes` cell, so a default median vanishes behind the box tint. It is the only mark that may sit on the `ink` token at full strength; the box fill stays a tint.
- **Labels:** the category name at the left of its row. The category axis has no scale to tick.
- **Legend:** keys are the original's 16x10 rounded rects. 10px is off the 4px grid, so the example draws each as a `path()` rounded rect inside a 16x12 grid box (`rounded_rect()` in `examples/src/box-plot.py`); a 12px `shape()` like the bar legend is the simpler alternative. The mark key (`BOX = IQR · LINE = MEDIAN · DOT = OUTLIER`) is right-aligned on the `LEGEND` baseline.
- **4px grid** applies to the designed constants — axis rule, gridlines, tick baselines, legend rows, box height, row centres. Positions on the value axis are data-scaled and exempt.

#### Colour

- **One accent series, and one muted treatment for everyone else.** The shipped example accents Checkout — the IQR that will page — not the series with the most outliers.
- **Fill weight, not hue, carries the pairing.** Non-focal boxes use an `ink @ 0.15` fill (`ink@0.14` dark) + `muted` stroke 1 (the original prose says `muted @ 0.15`; its example markup, which this port follows, uses ink); the focal box uses `accent @ 0.12` fill (0.18 dark) + `accent` stroke 1.2. Outliers inherit their series' stroke: `ink@0.55` / `muted` or `accent@0.55` / `accent`, 0.75px. The median stays `ink` on every row so it does not compete with the focal fill.
- **The value axis is exact and shared.** Crowded boxes mean the summaries really are close; never nudge a box along the value axis to open up space.
- **Checker note:** the focal box, its two outliers and the legend key all carry an accent stroke, so `check_drawio.py` prints `WARN focal accent outlines 4 boxes`. That is expected for this variant: it is one accent *series*, not four focal items.

#### Honest-data rule

**The five-number summary is ordered, and every mark sits on one linear scale.**

- **`wlo ≤ q1 ≤ q2 ≤ q3 ≤ whi`.** A median outside its box, or a whisker that grows inward, is not a five-number summary. Assert it in the script.
- **Box left is q1, box right is q3, median is q2, whiskers are wlo/whi.** Width encodes the IQR — never pad a box to fit a label.
- **Outliers sit strictly outside the whiskers and the Tukey fences.** Drawing an inlier as a dot, or parking an outlier on the fence, hides the tail. Assert it in the script.
- **Linear scale only, from a stated floor.** The shipped example includes zero. A truncated axis inflates every box the same way a truncated bar does.
- **Round once, then draw from the rounded number**, so the declared value and the drawn geometry are two statements of one number.

#### Declaring the values

```python
# x = 160 + 2·ms; category y is a label rail (row centre 80 + 68·i).
SERIES = [('Checkout', 80, 120, 200, 40, 280, (388, 396)), ...]   # name, q1, q2, q3, wlo, whi, outliers
for i, (name, q1, q2, q3, wlo, whi, outs) in enumerate(SERIES):
    assert wlo <= q1 <= q2 <= q3 <= whi
    cy = 80 + 68 * i + OY; top = cy - 16; vx = lambda ms: 160 + 2 * ms
    d.line(vx(wlo), cy, vx(q1), cy, color='ink@0.55', width=1, id=f'{name}-whisker-lo')
    d.line(vx(q3), cy, vx(whi), cy, color='ink@0.55', width=1, id=f'{name}-whisker-hi')
    # ...two 16px caps at vx(wlo) and vx(whi)
    d.shape(f'{name}-under', vx(q1), top, vx(q3) - vx(q1), 32, fill='paper', stroke='none', rx=2)
    d.shape(f'{name}-box', vx(q1), top, vx(q3) - vx(q1), 32, rx=2,
            fill='accent@0.12', stroke='accent', stroke_width=1.2)
    d.line(vx(q2), top, vx(q2), top + 32, color='ink', width=1.5, id=f'{name}-median', layer='top')
    for j, o in enumerate(outs):
        circle(d, f'{name}-out{j}-under', vx(o), cy, 4, 'paper')
        circle(d, f'{name}-out{j}', vx(o), cy, 4, 'accent@0.55', stroke='accent', width=0.75)
```

| Original binding | Without it | draw.io port |
|---|---|---|
| `data-q1`…`data-whi` on the group | A nudged box could not be caught. | Every edge computed from the declared summary; order asserted. |
| `data-role="box"` / `"median"` / whiskers | A gridline could pass for a whisker. | Cell ids `<name>-box`, `-median`, `-whisker-lo`, `-whisker-hi`, `-cap-lo`, `-cap-hi`. |
| `data-x` on an outlier circle | (Original: kept clear of the beeswarm contract.) | Outlier x computed from the declared value; ids `<name>-out<j>`. |
| `data-name` on the group and its label | Swapped labels rename both series. | Label drawn in the same loop iteration as its box. |
| `data-tick` / `data-value` on a tick | The printed axis could be relabelled. | Ticks computed from the same scale. |

**Nothing may position a mark except its own geometry** — no `rotation` style, no manual drag on a box, median, whisker, outlier or tick. The box and its underlay are separate cells, so dragging one leaves the other behind; regenerate instead.

#### Anti-patterns

- Moving a box along the value axis to open up space — the type's one unforgivable error.
- A median outside its box, or whiskers that grow inward.
- Parking an outlier on the fence, or drawing an inlier as a dot.
- A hue per series instead of one muted treatment plus a single accent.
- A median left in the default `zones` layer, hidden under the box.
- Positioning a mark, a label or a tick by hand-drag or a `rotation` style.
- Two series sharing a name, or an empty one.
- A category label or tick typed as a literal position instead of computed from the declared data.

## Dark theme

Build both skins from one `build(skin)` function and pass role specs, never hex. Opacity deltas taken from the original dark markup:

| Mark | Light | Dark |
|---|---|---|
| Scatter axes | `ink@0.25` | `ink@0.20` |
| Scatter trend line | `ink@0.18` | `ink@0.20` |
| Scatter quadrant captions | `ink` + textOpacity 25 | `ink` + textOpacity 22 |
| Scatter focal fill | `accent@0.15` | `accent@0.18` |
| Box-plot whiskers and caps | `ink@0.55` | `ink@0.40` |
| Box-plot non-focal box | `ink@0.15` | `ink@0.14` |
| Box-plot focal box | `accent@0.12` | `accent@0.18` |

Bubble and beeswarm use the same specs in both skins. Underlays and label masks are `paper`, which resolves to the dark paper.

## What draw.io cannot reproduce

- **The dot-grid paper pattern** (22px pattern of 0.9px dots at 55%) behind every original figure. ddio paints flat paper and no example in this repo draws the pattern, so these ports drop it too. It could be approximated with a grid of tiny `path()` dots, at the cost of hundreds of scenery cells.
- **Letter-spacing.** Tracked mono caps (axis captions 0.14em, labels 0.06em, `LEGEND` 0.18em) render untracked, so captions and source lines are slightly narrower than the original.
- **`data-*` bindings and the `verify-bubble.py` / `verify-beeswarm.py` / `verify-box-plot.py` gates.** See *How the honest-data contract carries over* above.
- **Translucent text** through `text()` (it composites to an off-palette hex); use `textOpacity` on a role colour instead.
- **One cell per mark.** A tinted circle needs a separate paper underlay cell (a stencil has one fill), so underlay and mark do not move together when dragged by hand.

## Examples

- `examples/example-scatter.drawio` — minimal light (deploy frequency vs. lead time, 12 teams, Platform focal); source `examples/src/scatter.py`
- `examples/example-scatter-dark.drawio` — minimal dark, same `build(skin)`
- `examples/example-bubble.drawio` — bubble, minimal light (nine services, area ∝ requests per second, Payments focal); source `examples/src/bubble.py`
- `examples/example-bubble-dark.drawio` — bubble, minimal dark
- `examples/example-beeswarm.drawio` — beeswarm, minimal light (138 requests, req-4c1f focal); source `examples/src/beeswarm.py`
- `examples/example-beeswarm-dark.drawio` — beeswarm, minimal dark
- `examples/example-box-plot.drawio` — box plot, minimal light (five services, Checkout focal); source `examples/src/box-plot.py`
- `examples/example-box-plot-dark.drawio` — box plot, minimal dark

The originals' `-full` (full editorial) variants are not ported. The original `example-scatter-dark.html` hard-codes the light paper `#f5f5f5` for its background rect and every point underlay, so it renders as a washed-out light chart; the port resolves `paper` from the dark skin, which matches the reference's dark intent.
