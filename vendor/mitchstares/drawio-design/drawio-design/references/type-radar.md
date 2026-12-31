# Radar / Spider

**Best for:** comparing 3–5 entities across 3–5 quantitative criteria on a single normalized 0–N scale. Capability matrices, product or backend evaluations, framework/team scorecards. Where a comparison table starts running out of horizontal room, radar makes the shape of each option legible at a glance.

A radar is a chart, not a schematic: rings, spokes, series polygons and vertex dots are plain `path()` and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Layout conventions

- **N axes (3–5).** Equally spaced on a regular polygon-N. First axis at the top (`-90°`), going clockwise. **Above 5 → split or use a comparison table.**
- **Five concentric grid rings** at fractions `0.2 / 0.4 / 0.6 / 0.8 / 1.0` of the radius. Drawn as closed polygons connecting the axis vertices at that fraction. Inner four at `ink@0.10` 0.8px, outer ring at `ink@0.20` 1px (a hint stronger to anchor the chart). In draw.io: one closed `path()` polygon per ring, `fill='none'`, `layer='zones'`.
- **Axis spokes** from center to each outer vertex. `d.line(cx, cy, x, y, color='ink@0.20', width=1, layer='zones')`. **No arrowheads.**
- **Axis labels:** one word per spoke (Jobs-minimal). `node-name` role 11px weight 600 (`size=11, bold=True`), `ink`. Place 16px outside the outer ring along the axis vector. Top/bottom = middle; right side = start; left side = end. In draw.io, `start` is a left-aligned text box whose x is the anchor, `end` a right-aligned box ending at the anchor, `middle` a centred box (see `label()` below).
- **Scale ticks** (e.g. `2 4 6 8 10`) only on the **first (top) axis** — putting numbers on every spoke clutters the chart fast. `arrow-label` role 8px, `muted`, right edge at `cx − 6`.
- **Series polygon:** stroke 1.5px at the series color, fill the same color at `0.18` opacity (`0.22` in dark). Stroke 1.8px on the focal series — a subtle weight bump. In draw.io: a closed `path()` with `fill=f'{col}@0.18'`, `stroke=col`, `stroke_width=1.5`.
- **Vertex dots:** **only on the focal series**, `r=4` filled with the series color. Non-focal series are stroke-and-fill only. This is the load-bearing rule that keeps the chart readable at 4–5 series.
- **Drawing order:** grid rings → axis spokes → axis labels → scale ticks → non-focal series (smallest area first) → focal series → focal vertex dots → legend. The library's z-order is fixed (zones → edges → nodes → top), so pass layers explicitly: rings and spokes `layer='zones'`, polygons and dots on `nodes` in insertion order (non-focal smallest-area first, then focal, then dots), all text and the legend on `top`. That last part is a deviation: `d.text()` always writes to `top`, so ticks and axis labels draw over the series instead of under them (see below). (The original's dot-pattern background is dropped, as in every port.)
- **Legend:** horizontal strip at the bottom (per the global rule), built by hand because the original stacks `LEGEND` above the swatch row while `d.legend()` puts them in one row: hairline `ink@0.10` 0.8px, `LEGEND` in `arrow-label` 8px `muted`, then per entry a 16×8 rectangle swatch (`d.shape(..., 16, 8, fill=f'{col}@0.18', stroke=col, stroke_width=1.5)` — matches the polygon stroke+fill, not a circle) and the entity name in Geist sans 8.5px regular (`role='node-name', size=8.5, bold=False`, `muted`). ~140px between entries. Optional italic tail on the right with the rationale (`"One coral. Position is the signal — color reserved for the recommended option."`, same role with `italic=True`).

## Math

For axis `i` (0-indexed) of `N`, value `v` on scale `S`, center `(cx, cy)`, outer radius `R`:

```
angle = -π/2 + 2π · i / N
x = cx + (v / S) · R · cos(angle)
y = cy + (v / S) · R · sin(angle)
```

draw.io page coordinates have y pointing down, like SVG, so the formula carries over unchanged. A series with values `[v0, v1, ..., v(N-1)]` becomes one closed `path()` through those points.

### Pre-computed reference (N=5, cx=500, cy=240, R=160, S=10, integer-rounded)

These are the original's frame coordinates. On a draw.io page add `OY = 80` to every y for the on-canvas title (centre `(500, 320)`).

| Fraction `f` | i=0 (top) | i=1 | i=2 | i=3 | i=4 |
|---|---|---|---|---|---|
| 0.2 | 500,208 | 530,230 | 519,266 | 481,266 | 470,230 |
| 0.4 | 500,176 | 561,220 | 538,292 | 462,292 | 439,220 |
| 0.6 | 500,144 | 591,211 | 556,317 | 444,317 | 409,211 |
| 0.8 | 500,112 | 622,201 | 575,343 | 425,343 | 378,201 |
| 1.0 | 500,80  | 652,191 | 594,369 | 406,369 | 348,191 |

For an arbitrary value `v` on axis `i`, take the unit offset from the row above for that axis (e.g. axis 1: offset `(152, -49)` from center) and scale by `v/S`. **Drop coords as integers**, rounding half up. Python's `round()` is half-even and turns `304.5` into `304` where the original has `305`; use `math.floor(t + 0.5)`.

### Worked example (N=5)

Series `[9, 8, 9, 9, 9]` on a 0–10 scale becomes the frame points `500,96 622,201 585,356 415,356 363,196` (page y + 80). Each vertex: `center + (v/10) · (outer_i − center)`, rounded to the nearest pixel. In ddio:

```python
OY = 80
OUTER = [(round(500 + 160 * math.cos(a)), round(240 + 160 * math.sin(a))) for a in ANGLES]

def pt(i, v):
    ox, oy = OUTER[i]
    rnd = lambda t: math.floor(t + 0.5)
    return rnd(500 + v / 10 * (ox - 500)), rnd(240 + v / 10 * (oy - 240)) + OY

polygon(d, 'series-minio', [pt(i, v) for i, v in enumerate([9, 8, 9, 9, 9])],
        'accent@0.18', 'accent', 1.8)
```

### Polygons and dots on the 4px grid

The checker grid-tests every top-level vertex (x, y, width, height), but data vertices must stay exact. Put each polygon in a `path()` box snapped outward to the grid and offset the local coordinates; the stencil maps 1:1 to its box when `w`/`h` equal the box, so the drawn points land exactly:

```python
def polygon(d, id, pts, fill, stroke, stroke_width, layer='nodes'):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    bx, by = g4(min(xs)), g4(min(ys))                 # floor to 4
    w, h = c4(max(xs) - bx), c4(max(ys) - by)         # ceil to 4
    cmds = [('M', pts[0][0] - bx, pts[0][1] - by)] + [('L', x - bx, y - by) for x, y in pts[1:]] + [('Z',)]
    return d.path(id, bx, by, w, h, cmds, fill=fill, stroke=stroke, stroke_width=stroke_width, layer=layer)
```

Focal vertex dots are `path()` circles (two arcs) in a grid-aligned box around the exact centre — the `dot()` helper in `examples/src/radar.py`, same pattern as the polar and bar ports. Never use an 8×8 `ellipse` vertex at `(x − 4, y − 4)`: it is almost never on the grid, and snapping moves the dot off the vertex.

### Text placement

`d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, centre a box of height `fs + 4` at `by − 0.35·fs`:

```python
def label(d, x, by, w, value, role, color, size, anchor='middle', bold=None, italic=False, id=None):
    h = size + 4
    top = by - 0.35 * size - h / 2
    left, align = {'middle': (x - w / 2, 'center'), 'start': (x, 'left'), 'end': (x - w, 'right')}[anchor]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  italic=italic, id=id)
```

Example axis-label anchors (frame coordinates): top `(500, 62)` middle, right `(669, 189)` start, lower right `(605, 400)` start, lower left `(395, 400)` end, left `(331, 189)` end. Ticks: right edge `x = 494`, baselines `82, 114, 146, 178, 210` for `10 … 2`. Legend: hairline y = 456, `LEGEND` baseline 472, swatches at y = 484, names baseline 492, entries at x = 40 / 220 / 344 / 424, tail at x = 608 in the original (the port anchors it end at x = 960; see below).

## Series palette

The skill's "1-focal" rule still holds: `accent` is reserved for the focal series, and a small editorial palette (`series-1` through `series-5`, defined in [`style-guide.md`](style-guide.md)) covers the non-focal series. Don't reach for free-form colors.

| Slot | Token | Hue | Light | Dark |
|---|---|---|---|---|
| Focal | `accent` | the skin's accent | role | role |
| 1 | `series-1` | sage | `#7c8f6f` | `#9caf8f` |
| 2 | `series-2` | dusty-blue | `#5e7a9b` | `#82a0c0` |
| 3 | `series-3` | mustard | `#b8915a` | `#d3ad7a` |
| 4 | `series-4` | rust-brown | `#9c6b50` | `#b88670` |
| 5 | `series-5` | slate | `#6e6479` | `#8d8298` |

**draw.io note.** Since ddio 0.2 the series palette is parsed, so pass the role: `fill=f'{role}@0.18'` (0.22 dark) and `stroke=role`, for example `'series-2'`. Each skin takes its own value from the style guide, and a brand profile restyles the series. The focal series uses `accent`. `examples/src/radar.py` does this.

## Anti-patterns

- **More than 5 series** → mush. Split into two charts (e.g. "best by latency" + "best by ops") or switch to a comparison table.
- **Axes on inconsistent native scales** (one 0–100, another 0–1) without normalization. **Always normalize to 0–N first** — radar polygons compare *shapes*, not absolute values.
- **Zero-baseline tricks** — starting the inner ring at v=5 to amplify differences. The grid starts at 0; if differences look small, that's the truthful reading.
- **Dots on every series.** Only the focal carries dots. Adding them to all 4–5 series turns the chart into a bead curtain.
- **Radar with 2 series** — a comparison bar chart or a 2-row table is clearer.
- **Non-quantitative axes.** All axes must be measurable on the same normalized scale. "Speed" + "color" + "year" mixes don't belong on a radar.
- **Mono-font axis labels.** Names go in the `node-name` sans family (the global rule). Mono is for technical sublabels only. In ddio this includes the legend entry names: the `sublabel` role is Geist Mono, so use `role='node-name', size=8.5, bold=False`.
- **Rainbow palette.** Even with the `series-*` tokens, you don't need all 5 in one chart — use only as many as you have non-focal entities.
- **Snapping data vertices to the grid**, or drawing the polygons with built-in draw.io shapes (`hexagon`, `triangle`, regular-polygon stencils) sized by their box: both move vertices off their values. Use grid-aligned `path()` boxes with exact local coordinates.
- **Connected edges for spokes or polygon sides.** The orthogonal router bends diagonals; spokes are `line()` cells and polygons are single `path()` cells.

## What draw.io cannot reproduce

- **Letter-spacing.** The `LEGEND` eyebrow (0.18em) and the page eyebrow render untracked.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`.
- **`<title>` / `<desc>`.** No figure-level accessible description in the export; put "Radar chart comparing MinIO, Amazon S3, Ceph, and Google Cloud Storage across five storage capabilities." in the surrounding document or alt text.
- **Legend tail position.** The checker budgets 0.60em per glyph, wider than Geist renders, so a left-anchored tail box at x = 608 would run past the page edge and grow the export (and hang a cell off the page in draw.io). The port anchors the tail `end` at x = 960, the hairline's right edge, which sits it about 50px right of the original.
- **Text under the series.** The original draws axis labels and scale ticks before the series, so the 2/4/6/8 ticks sit under the translucent fills. `d.text()` has no `layer` argument and always lands on `top`, so in the port the ticks sit over the polygons. The difference is barely visible at 0.18 fill.

## Examples

- `examples/example-radar.drawio` — minimal light. 4 storage backends × 5 workload dimensions, MinIO focal. Source `examples/src/radar.py`.
- `examples/example-radar-dark.drawio` — minimal dark, same data, built by the same `build(skin)` function.
- Not yet ported: the original's full-editorial variant (`assets/example-radar-full.html` in diagram-design) — container framing + 4 cards (one per backend, `d.card()`) with varied widths + footer, unchanged chart geometry.

Generate with `cd examples/src && python3 radar.py`; check with `python3 <skill-dir>/scripts/check_drawio.py examples/example-radar.drawio --profile default` (prints OK with no WARN lines).
