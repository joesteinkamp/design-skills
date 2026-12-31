# Sankey / Flow-Quantity

**Best for:** showing where a *quantity* goes as it splits and merges across a small number of stages: CI compute budgets, funnel-adjacent volume flows, cost or headcount allocation. This is the one type where band **thickness carries data**. If the reader doesn't need to compare magnitudes, use process or pyramid instead.

Printed node quantities preserve their complete numeric token, including finite decimal or scientific notation before the unit suffix. A quantity must be positive for a visible node bar; signs and exponents must not be discarded while checking its scale.
The resulting pixels-per-unit scale and relative comparisons must also be finite; a quantity outside that arithmetic range is rejected rather than certified.

## How it maps to draw.io

A Sankey is a chart, not a schematic. Its marks are plain cells, not connected edges:

| Element | ddio call | draw.io result |
|---|---|---|
| Node bar | `d.shape(id, x, y, 12, h, fill='ink', stroke='none')` | plain `rect` vertex, solid ink, no stroke |
| Ribbon | `d.path(id, x0, top, w, h, cmds, fill='muted@0.18', stroke='none', layer='zones')` | `stencil(...)` vertex holding one closed filled path |
| Focal ribbon | same, `fill='accent@0.28'` | same, painted after the ordinary ribbons |
| Column header | `d.text(..., role='eyebrow', color='muted', align='center', upper=True)` | `html=0` text cell |
| Node name / quantity | `d.text(..., role='node-name', color='ink')` / `d.text(..., role='sublabel', color='muted')` | two `html=0` text cells |
| Legend | `d.legend([...])` rule + `LEGEND` eyebrow, ribbon and bar swatches added by hand with `d.shape()` / `d.text()` | see Legend below |

Ribbons are **not** edges, so they do not follow a bar when someone drags it in draw.io. That is accepted: a Sankey is regenerated from data, not rearranged by hand. If an editable figure must stay together, select everything and group it in draw.io after generation (ddio has no group call).

The checker reports `0 boxes, 0 connectors` for this type. That is correct: no cell is a schematic node or edge.

## Layout conventions

- **Exactly 3 stage columns**, left to right. No more, no less. Above 3 stages, split into two linked diagrams.
- **Nodes are vertical bars**, `w=12`, solid `ink` fill, `stroke='none'`. Height is proportional to the quantity passing through, rounded to the nearest 4px so it stays on-grid. The rounding is a rendering step, not a data change: the true value still prints in the quantity sublabel. Keep bar `x`, `y` and `h` on the 4px grid (top-level vertices must be).
- **Flows are filled ribbons**, not stroked lines: one `d.path()` per flow with a single closed path. The top edge is a cubic Bézier from the source node's top offset to the target node's top offset. The bottom edge is the same curve run in reverse, from target bottom back to source bottom. **Both** control points sit at the horizontal midpoint between the two columns, each at the y of the end it belongs to: `('C', mx, y0, mx, y1, w, y1)`. That makes the band leave and arrive **horizontally**, so it plugs into each bar square-on. Putting the second control on the target's x instead (`('C', mx, y0, w, y1, w, y1)`) collapses it onto the endpoint, the arrival tangent degenerates, and every ribbon meets its bar at a visible slant, so the band looks detached.

  `d.path()` takes local coordinates in a box (0..w, 0..h) and the stencil scales to that box, so the box must be exactly the ribbon's extent: `x = source bar right edge`, `w = target bar left edge - x`, `top = min(a0, a1)`, `h = max(b0, b1) - top`. Subtract `top` from every y:

  ```python
  def ribbon(d, id, x0, a0, b0, x1, a1, b1, fill):
      """Band from (x0, a0..b0) to (x1, a1..b1); controls at the horizontal midpoint."""
      top, bot = min(a0, a1), max(b0, b1)
      w, h = x1 - x0, bot - top
      mx = w / 2
      cmds = [('M', 0, a0 - top),
              ('C', mx, a0 - top, mx, a1 - top, w, a1 - top),
              ('L', w, b1 - top),
              ('C', mx, b1 - top, mx, b0 - top, 0, b0 - top),
              ('Z',)]
      d.path(id, x0, top, w, h, cmds, fill=fill, stroke='none', layer='zones')
  ```

  A ribbon's box can start off-grid when its attach offsets do; that is fine for a chart mark. The bars carry the grid.
- **No arrowheads, ever.** Direction is implied by the left-to-right column order. This is a deliberate, explicit exemption from SKILL.md §6's orthogonal-elbow-and-arrowhead rule and from the drawio-design rule that schematic links are connected orthogonal edges: ribbons are area encodings, not connectors, and a marker on a filled band reads as clutter, not information. Never draw a ribbon with `d.edge()` or `d.line()`.
- **Ribbon fill:** `'muted@0.18'` light, `'muted@0.22'` dark for ordinary flows (ddio writes `fillColor` = muted with `fillOpacity=18` or `22`; pick it from `skin` in `build()`). The accent path is `'accent@0.28'` in both skins. The one editorial focal path uses `'accent@0.28'`. A focal path may span more than one ribbon segment (for example two flows that both feed the same downstream node as halves of one story). Accenting every ribbon that belongs to that single path still counts as **one** focal element, not one per ribbon. Never per-flow rainbow colouring: colour is reserved for the one path that deserves attention. Do not use series-palette literals here even though this is a chart type.
- **Node ordering minimizes crossings.** Order nodes within each column so that flows converging on (or diverging from) the same node stay in a consistent top-to-bottom sequence across columns. If two ribbons still cross more than once, reorder the nodes; don't let them tangle.
- **Labels:** node name in the `node-name` role (12px 600, `color='ink'`), quantity directly under it in the `sublabel` role (9px mono, `color='muted'`). Placement is column-specific:
  - column 1 sits outside the bar, right-aligned: `d.text(bar_x - 16 - w, ..., w, 16, name, align='right')`;
  - column 2 sits in the gutter above its bar, `align='center'` on a box centred on the bar, **vertically centred in that gutter** rather than flush to the top, or the cap line grazes the bar above;
  - column 3 sits outside the bar, `align='left'`, starting 16px right of the bar's right edge.

  draw.io places a text cell by its box, not its baseline. To match an SVG baseline `by` at size `fs`, use `y = by - fs`, `h = fs + 4` (the library reference has the rule). For a name/quantity pair at baselines `by` / `by + 16`, the example uses two 16px boxes at `y = by - 12` and `y = by + 4`, which keeps every box on the 4px grid and fills a 32px gutter exactly. Check that neither box overlaps a bar: overlap draws the ink bar straight through the glyphs. Use a box narrower than 120 for column 1 (the example uses 96) so `bar_x - 16 - w` does not go off the canvas.

  Centring the column-2 label in its gutter is what makes it legible. The gutter is the gap the bands themselves leave between two nodes, so a centred label sits on clean paper and needs no backing at all. Don't use `mask=True` here: over a filled band the paper background reads as a hole punched in the diagram, and if the label already sits on paper it is solving nothing. If a label genuinely has nowhere clear to sit, the column is over budget: drop a node or split the diagram.
- **Column headers:** `eyebrow` role 8px, `upper=True`, centred above each column: "CI COMPUTE BUDGET / TEST STAGE / OUTCOME" style eyebrows, not full sentences. draw.io has no letter-spacing, so the headers render untracked.
- **Drawing order:** background → column headers → ordinary ribbons → the accent path's ribbon(s) → node bars → node labels → legend. ddio's z-order is fixed by layer (zones, edges, nodes, top) and then by call order within a layer. Put every ribbon on `layer='zones'`, add the accent ribbons **after** the ordinary ones so they paint on top, then add bars with `d.shape()` (default `layer='nodes'`). `d.text()` and `d.legend()` land on `top`.
- **Legend:** horizontal strip at the bottom per the global rule, canvas grown ~60-100px to fit it (a Sankey's ribbons need more bottom clearance than a typical diagram because node stacks run tall). Swatches are 16×8 rectangles matching each ribbon treatment: `muted@0.18` fill with a `muted` 1px stroke, `accent@0.28` fill with an `accent` stroke, and a solid `ink` swatch for the node bar. Add an optional italic aside stating the editorial read (`d.text(..., italic=True)`). `d.legend()` only knows node kinds and arrow swatches, and an `'arrow'` swatch contradicts the no-arrowheads rule. So call `d.legend([], y=LY)` for the hairline and `LEGEND` eyebrow, then put the swatches on their own row 20px below it (the `LEGEND` eyebrow occupies x=40 on the first row, as in the original): `sy = LY + 20`, each swatch `d.shape(id, x, sy, 16, 8, fill=..., stroke=..., layer='top')` and its label `d.text(x + 24, sy - 4, w, 16, label, role='node-name', size=<sublabel size>, bold=False, color='muted')`. The reference example uses x = 40 / 220 / 420 for the three swatches and x = 600 for the italic aside. The node swatch uses `stroke='none'`.
- **Title:** `d.title(text, eyebrow='Sankey · Diagram Design')` puts the title on the canvas. Offset every content y by ~80px (`oy = 80`) and grow the canvas height by the same amount.

## Scale rule

Pick **one px-per-unit constant `k`** for the whole diagram and apply it to every node and ribbon thickness, never a different scale per column. Round each resulting thickness to the nearest 4px (grid compliance) and reconcile the rounding at the node level, not the flow level, so a node's outgoing ribbons still sum exactly to its (rounded) height. Compute heights in Python from the data (`h = round(q * k / 4) * 4`) rather than typing pixel numbers, so the script itself shows the scale.

**When you control the numbers, choose ones that land on the grid.** At `k`, a 4px step is `4/k` units; pick quantities that are whole multiples of it and the drawn area is then exactly the printed number. Rounding is the fallback for real data you cannot choose, and it is a real cost: at `k = 0.02` a 4px step is 200 minutes, so a rounded bar can misstate its own label by up to 100. In a chart whose entire premise is that area encodes quantity, a bar that disagrees with the number printed beside it spends credibility to buy grid compliance. Never let the rounding exceed one 4px step, and never round a flow so far that a node's ribbons no longer sum to its bar.

**Minimum rendered ribbon thickness: 4px.** Anything that would round to less gets folded into an "other" band rather than drawn as an invisible hairline: a Sankey ribbon the reader can't see isn't communicating anything.

### Worked reference (k = 0.02 px/unit, budget = 12,000 CI minutes)

| Node | Quantity | Height (px) |
|---|---|---|
| CI minutes (col 1) | 12,000 | 240 |
| Unit tests | 5,200 | 104 |
| E2E | 4,000 | 80 |
| Build | 2,000 | 40 |
| Lint | 800 | 16 |
| Passed | 9,400 | 188 |
| Failed | 1,600 | 32 |
| Flaked | 1,000 | 20 |

Each column's node heights sum to the same 240px total. That invariant (total in equals total out) is what makes the diagram trustworthy at a glance. If your columns don't sum to the same total, the data has a leak or the layout has a bug. Assert it in the script.

## Complexity budget

| Limit | Rule |
|---|---|
| Max stage columns | 3 |
| Max nodes | 8 |
| Max flows (ribbons) | 12 |
| Max accent elements | 2 (a focal path's ribbons count as one, regardless of how many segments it spans) |

Over budget → split into two linked Sankeys (for example an overview stage-1→stage-2 diagram plus a detail stage-2→stage-3 diagram) rather than cramming a fourth column or a ninth node into one canvas. In draw.io the two can be two pages of one `.drawio` file or two files.

## Anti-patterns

- **Ribbons that meet the bar at a slant.** The single most common way to get this type wrong, and it is a control-point mistake, not a layout one: both controls belong on the midpoint x. A band arriving at an angle reads as detached from its node, which undermines the one thing the diagram is asserting: that this quantity flows into that node.
- **A ribbon whose path box is not its drawn extent.** The stencil scales to the cell box, so a box taller or wider than the commands stretches the band off its bars. Compute `top`/`h` from the four attach offsets, as in the `ribbon()` helper.
- **Ribbons drawn as edges or thick lines.** They pick up arrowheads, rounded joins and a uniform width; a Sankey band is a filled area.
- **An opaque mask behind a column-2 label** (`mask=True` or a paper rect). Over a filled band it reads as a hole punched in the diagram, and it erases any bar it overlaps. Centre the label in the gutter instead, where it sits on clean paper and needs nothing behind it.
- **Column-2 labels flush to the top of their gutter, or overlapping a bar.** Centre them, or the cap line touches the bar above and the label looks like it belongs to the wrong node.
- **A bar whose height disagrees with the number printed beside it.** See the scale rule: choose grid-friendly quantities when the data is yours to choose.
- **Ribbons crossing more than once.** Reorder the nodes in the offending column; a Sankey with a tangle in the middle is unreadable.
- **Ribbons thinner than 4px.** Merge them into an "other" band instead of drawing a sliver no one can see.
- **Per-flow rainbow colouring.** One `muted@0.18` treatment for ordinary flows, one `accent@0.28` treatment for the flow that carries the editorial point, never a distinct hue per ribbon.
- **Arrow swatches in the legend.** The legend shows ribbon rectangles and a bar swatch, matching what is drawn.
- **Using Sankey for a simple funnel.** A single narrowing quantity with no splits or merges is a pyramid/funnel, not a Sankey.
- **Using Sankey for a plain step sequence.** If nothing splits, merges, or varies in thickness, it's a process diagram: the whole point of Sankey is quantity that branches.
- **Stacking two flows at the same node-edge offset.** Every flow gets its own offset range within the node's height, in a consistent top-to-bottom order, never two ribbons overlapping at the same attach point.
- **Percentages or quantities that don't sum to the source total.** Every node's outgoing (or incoming) flows must sum to that node's own height. A Sankey that doesn't balance reads as an error, not a design choice.

## What draw.io cannot reproduce

- **Letter-spacing.** Eyebrow column headers and the `LEGEND` label render untracked.
- **Ribbons attached to bars.** Ribbons are free stencil vertices, so moving a bar in the editor leaves its bands behind. Regenerate from the script, or group after generation.
- **Ribbon editing.** A stencil path is not editable point by point in draw.io's UI (Edit Style shows the encoded stencil). Change the data in the script.
- **Baseline placement.** Text is placed by its box, so label positions are converted from SVG baselines (`y = by - fs`) and may sit a pixel or two off the original.

## Examples

- `examples/example-sankey.drawio` (built by `examples/src/sankey.py`): minimal light. A month of CI compute (12,000 minutes) splitting into test/build/lint stages, merging into passed/failed/flaked outcomes; the flaky-rerun path is the one accent flow.
- `examples/example-sankey-dark.drawio`: minimal dark, same data, same script with `skin='dark'`.
- The original's full editorial variant (`assets/example-sankey-full.html`: container framing, 3 summary cards of varied widths, footer) has no draw.io port yet. Build it from `d.zone()` for the frame and `d.card()` for the summary cards.
