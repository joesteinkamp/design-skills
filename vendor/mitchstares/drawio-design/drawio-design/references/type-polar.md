# Polar Chart

**Best for:** one quantitative series across 4–8 categories whose clockwise order is meaningful.

A polar chart is a chart, not a schematic: rings, spokes, value rays and endpoint markers are plain `shape()`, `line()` and `path()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Input contract

```yaml
title: "Request demand by UTC window"
unit: "% of daily peak"
scale:
  min: 0
  max: 100
categories:
  - { label: "00–03", value: 32 }
  - { label: "03–06", value: 18 }
  - { label: "06–09", value: 24 }
  - { label: "09–12", value: 58 }
  - { label: "12–15", value: 100, focal: true }
  - { label: "15–18", value: 82 }
  - { label: "18–21", value: 76 }
  - { label: "21–24", value: 45 }
start_angle: -90
clockwise: true
source_note: "Illustrative normalized workload profile"
```

Validation rules:

1. `scale.min` is exactly `0`; truncated radial scales are invalid.
2. `scale.max` is finite and greater than `0`.
3. Every value is finite and satisfies `0 <= value <= scale.max`.
4. Category labels are unique after trimming and category count is 4–8.
5. At most one category is focal.
6. Categories retain input order; sorting by value would destroy circular meaning.

Missing values are out of scope for the first version. The agent must stop and ask whether to omit the category or supply a value; it must not coerce missing data to zero.

## Quantitative encoding

For category `i` of `N`, value `v`, center `(cx, cy)`, and outer radius `R`:

```text
theta_i = start_angle + clockwise_sign * 2π * i / N
radius_i = R * v / scale.max
x_i = cx + radius_i * cos(theta_i)
y_i = cy + radius_i * sin(theta_i)
```

Angles are expressed in radians for calculation; `start_angle` is supplied in degrees and defaults to `-90`, placing the first category at twelve o'clock. `clockwise_sign` is `+1` for the default clockwise order and `-1` otherwise. (draw.io page coordinates have y pointing down, like SVG, so the formula carries over unchanged.)

The value ray is the line segment from `(cx, cy)` to `(x_i, y_i)`. Its visible length is exactly proportional to `v`. Endpoint circles have constant radius and encode no additional quantity. No filled sector may sit behind or beneath a value ray, because its area would compete with the declared radius encoding.

### Allowed cells (the draw.io equivalent of the original's SVG allowlist)

The original fails closed on an SVG allowlist (`<line>`, `<circle>`, `<rect>`, `<text>` with `data-polar-*` roles, no paths or polygons). This skill has no polar-specific verifier, so hold the same contract by hand. A polar page contains only:

| Role | draw.io cell | Call |
|---|---|---|
| ring (5) | `ellipse` vertex, `fillColor=none`, 0.8 px stroke, centred on the chart centre, radii 20%…100% of `R`, each exactly once | `d.shape(..., shape='ellipse', fill='none', stroke='ink@0.10', stroke_width=0.8, layer='zones')` |
| spoke (N) | unconnected line, centre to `R`, 0.8 px, no arrowhead | `d.line(cx, cy, x, y, color='ink@0.16', width=0.8)` |
| value ray (≤ N) | unconnected line, centre to `(x_i, y_i)`, 2 px muted / 2.4 px accent | `d.line(..., color='muted', width=2, layer='edges')` |
| endpoint marker (≤ N) | `path()` circle, r = 4 (5 focal), 1.2 px stroke, `paper` fill | `circle()` helper below |
| rule | unconnected hairline above the source note | `d.line(40, 468, 960, 468, color='ink@0.10', width=0.8, layer='top')` |
| text | `html=0` text cells | `d.text()` via the `label()` helper |

The paper background is the library's locked page rect. No other vertex: no wedge `path()`, no filled sector, no donut hub, no `node()`. The `path()` stencil is used only for marker circles — never for anything with area that could read as magnitude.

### Zero

For `v = 0`, `radius_i = 0`. Render no value ray and no endpoint marker. Keep the faint full-radius category spoke, and render the category's numeric label as `0`. A single scale label at the center also marks the shared zero baseline. Do not add a minimum hub, minimum ray length, displaced marker, or other visible magnitude. `examples/src/polar.py` skips the ray and marker when `v == 0` and still writes the spoke and value label.

## Layout conventions

Version 1 supports:

- one quantitative series;
- 4–8 equally spaced categories in a meaningful clockwise order;
- a shared linear scale with `min = 0` and `max > 0`;
- five circular grid rings at 20%, 40%, 60%, 80%, and 100%;
- one optional focal category rendered with the accent token;
- minimal light and minimal dark examples (the full-editorial variant is not yet ported; see Examples);
- horizontal, upright category labels outside the outer ring;
- one numeric value label per category.

Version 1 excludes:

- DISC, personality, competency, and role-profile wheels whose sectors are qualitative;
- arbitrary point placement within sectors;
- filled quantitative wedges, gradient bands, or donut hubs;
- multiple series, negative values, logarithmic scales, unequal sector angles, and more than eight categories;
- animation or interaction.

Use Radar for multiple entities scored across common criteria, Line for more than eight ordered time buckets, and Bar when circular order adds no meaning.

## Geometry

The original uses `viewBox="0 0 1000 520"`, center `(500, 230)`, and `R = 160`. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Request demand by UTC window', eyebrow='Polar · Diagram Design')`), so shift every y down by `OY = 82` and make the page `1000 x 604`.

**Why 82, not the usual 80.** Ring boxes are top-level vertices, so the checker grid-tests them. With `OY = 80` the centre lands on y = 310 and every ring box top (`310 − r`) is 2px off the 4px grid. `OY = 82` puts the centre on y = 312; since `cx = 500` and every radius (32, 64, 96, 128, 160) is a multiple of 4, all five ring boxes land on the grid with exact geometry. Never snap a ring or the centre instead: shift the whole figure.

- Grid rings: `r = 32, 64, 96, 128, 160`; inner four `ink@0.10`, outer `ink@0.20`, 0.8 px, `fill='none'`, zones layer.
- Category spokes: center to `R`, 0.8 px `ink@0.16`, no arrowhead.
- Non-focal value rays: 2 px `muted` stroke; endpoint marker radius 4.
- Focal value ray: 2.4 px `accent` stroke; endpoint marker radius 5.
- Endpoint markers: `paper` fill, 1.2 px stroke in the ray's colour.
- Ring labels: `0.2 × max` through `1.0 × max` on the first axis only, `arrow-label` role 8 px `muted`, right edge at x = 492 (8px left of the vertical spoke), baseline `cy − r + 3`; the example therefore shows `20, 40, 60, 80, 100`. The centre zero `0` starts at x = 508, baseline `cy + 3`.
- Category labels: at `R + 28`, `node-name` role 11 px semibold (`size=11, bold=True`), `ink`, horizontal and upright.
- Numeric labels: at `R + 44`, `arrow-label` role 8 px `muted`, including the unit in the chart's unit note rather than repeating it eight times. The original drops the value 16 px on the horizontal axis (3 and 9 o'clock) and 12 px on the lower diagonals so it clears the name; above the centre the value simply sits outward of the name.
- Label anchor: `middle` within 15 degrees of vertical, `start` on the right half, and `end` on the left half. In draw.io, `start` is a left-aligned box whose x is the anchor, `end` a right-aligned box ending at the anchor, `middle` a centred box.
- Unit note: `% OF DAILY PEAK · 0–100`, `arrow-label` 8 px `muted` caps, x = 40, baseline 28 (frame coordinates).
- Source note: hairline at y = 468 (x 40→960), text `arrow-label` 8 px `muted`, x = 40, baseline 488.
- Drawing order: rings, spokes (zones layer, insertion order), non-focal rays then the focal ray (`layer='edges'`), endpoint markers (nodes layer), then all text, the rule and the source note (top layer). The library's fixed z-order (zones → edges → nodes → top) does the stacking; pass the layers explicitly.

### Text placement

`d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by − 0.35·fs` with `valign='middle'`:

```python
def label(d, x, by, w, value, role, color, size, anchor='middle', bold=None, id=None):
    h = size + 4
    top = by - 0.35 * size - h / 2
    left, align = {'middle': (x - w / 2, 'center'), 'start': (x, 'left'), 'end': (x - w, 'right')}[anchor]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)
```

### Endpoint markers on the 4px grid

Marker centres are data coordinates (`520.365, 291.635` for 03–06) and must stay exact. A 8x8 `ellipse` vertex at `(cx − 4, cy − 4)` almost never lands on the grid, and snapping it moves the marker off the ray's end. Draw each marker as a `path()` circle inside a grid-aligned box that encloses it; the stencil's local coordinates map 1:1 to its box, so the centre stays exact and each marker remains a separate, selectable cell:

```python
def circle(d, id, cx, cy, r, stroke, stroke_width=1.2):
    pad = r + 2
    g4 = lambda v: math.floor(v / 4) * 4
    ceil4 = lambda v: math.ceil(v / 4) * 4
    bx, by = g4(cx - pad), g4(cy - pad)
    w = h = max(ceil4(cx + pad - bx), ceil4(cy + pad - by))
    lx, ly = cx - bx, cy - by
    cmds = [('M', lx - r, ly), ('A', r, r, 0, 1, 0, lx + r, ly), ('A', r, r, 0, 1, 0, lx - r, ly), ('Z',)]
    return d.path(id, bx, by, w, h, cmds, fill='paper', stroke=stroke, stroke_width=stroke_width)
```

Rays and spokes are lines, which the checker does not grid-test, so their endpoints use the exact computed coordinates.

## Visual treatment

- One accent category maximum. All other value rays use the muted token.
- Circular rings and spokes are structural grid marks, never category colors.
- Endpoint markers are constant-size lollipop heads, not bubbles.
- Category labels remain horizontal; tangent rotation is intentionally excluded because it lowers scanability and belongs to the rejected qualitative wheel direction. Do not use draw.io's `rotation` style on labels.
- The chart must remain understandable in grayscale: position and numeric labels carry the data; accent only directs attention.
- **Accessible description.** The original carries an SVG `<title>`/`<desc>` naming the peak category, the scale, and the clockwise category order. draw.io has no figure-level description in its SVG export; carry that sentence in the page's surrounding prose or alt text (e.g. "Polar chart on a 0–100% scale identifying 12–15 UTC as the 100% peak, with the other seven UTC windows proceeding clockwise.") without narrating geometry.
- **Dark theme.** Build both skins from one `build(skin)` function with role specs only. The dark column of [`style-guide.md`](style-guide.md) resolves `ink@0.10` to `rgba(245,245,245,0.10)`, `muted` to `#bfc0c0`, `accent` to `#f08a59` and the marker fill `paper` to `#2d3142`, which is exactly the original dark example. No hex literals.

## Complexity budget

- 4–8 categories.
- Exactly one quantitative series.
- At most one focal category.
- Five grid rings and one numeric value label per category. Every numeric label must be visible: no zero-opacity text, no `visible=0` cells, no hidden layer.
- Static output only; split or change type rather than adding interaction or another encoding.

## When not to use

- Multiple series → use Radar.
- Non-cyclic categories → use Bar.
- More than eight ordered time buckets → use Line.
- Qualitative profiles, arbitrary sector placement, negative values, or logarithmic scales → choose a truthful non-polar representation.

## Anti-patterns

- Donut hubs or any non-zero inner baseline.
- Filled wedges, sectors, or gradient bands that imply area encodes magnitude (including a `path()` wedge, or a draw.io `mxgraph.basic.pie` / `partialRectangle` shape).
- Tangent or rotated category labels.
- Multiple series on the same polar chart.
- Truncated scales whose minimum is not zero.
- Categories sorted by value instead of retaining their meaningful circular order.
- Treating a missing value as zero.
- Snapping marker centres or rings to the 4px grid — shift the whole figure (`OY`) and enclose markers in grid-aligned path boxes instead.
- Drawing value rays as connected `edge()`s to marker vertices: the orthogonal router bends diagonal rays and the connection points snap to the marker perimeter, so the ray length no longer equals the value.

## What draw.io cannot reproduce

- **Letter-spacing.** The unit note (0.14em) and source note (0.08em) render untracked.
- **The fail-closed allowlist.** The original's `data-polar-*` attributes and verifier have no draw.io equivalent; the allowed-cells table above is a convention held by hand.
- **`<title>` / `<desc>`.** No figure-level accessible description in the export; put it in the surrounding document.
- **Exact 4px-grid rings at OY = 80.** Hence `OY = 82` (see Geometry).

## Examples

- `examples/example-polar.drawio` — minimal light (source `examples/src/polar.py`).
- `examples/example-polar-dark.drawio` — minimal dark with the same dataset and geometry, built from the same `build(skin)`.
- Not yet ported: the original's full-editorial variant (`assets/example-polar-full.html` in diagram-design), which places the same chart in the editorial frame with three unequal summary cards (`d.card()`) and unchanged chart geometry.

Generate with `cd examples/src && python3 polar.py`; check with `python3 <skill-dir>/scripts/check_drawio.py examples/example-polar.drawio --profile default` (prints OK with no WARN lines).
