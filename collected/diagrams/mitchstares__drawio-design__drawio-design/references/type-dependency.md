# Dependency Graph

**Best for:** what depends on what, across packages, modules, or services — specifically to show two things a **tree** cannot structurally express: (a) a node with **more than one parent** (a shared dependency that several things converge on), and (b) a **cycle**. If neither appears in the data — every node has exactly one parent and nothing points backward — use Tree instead; say so explicitly rather than forcing a graph layout on tree-shaped data.

For task durations, critical paths and total float, use Schedule network. Its fixed ES/EF/LS/LF grid and acyclic finish-to-start contract are separate from this view.

## How it maps to draw.io

A dependency graph is a schematic. Every package is a real vertex and every dependency is a connected orthogonal edge, so dragging a box in draw.io drags its arrows with it.

| Element | ddio call | draw.io result |
|---|---|---|
| Package node | `d.node(key, x, y, 160, 56, name, sub=path, kind=..., tag='PKG')` | rounded `rect` vertex (rx=6), name as its label, sublabel and type tag as child cells |
| Fan-in badge | `d.shape(..., value='4 IN', parent=nid)`, top right, with a hairline border (see Fan-in badge) | `html=0` child vertex of the node, so it moves with it |
| Dependency | `d.edge(src, dst, exit=..., entry=..., points=[...], width=1)` | `orthogonalEdgeStyle` edge, `rounded=1` (r=8), `jumpStyle=arc` |
| The cycle | `d.edge(src, dst, kind='accent', dashed='5 4', width=1.2, points=[...])` | same, accent, dashed, painted last |
| `CYCLE` label | `label='CYCLE', label_color='accent'` on the cycle `d.edge()` | edge label on a paper mask, follows the edge |
| Rank label | `d.text(40, ..., 'RANK n', role='eyebrow', color='muted')` | free text in the left margin |
| Legend | hand-built: `d.line()` hairline, `LEGEND` eyebrow, `d.shape()` swatches, `d.line()` dashed accent sample, italic `d.text()` aside | plain cells on the `top` layer |
| Title | `d.title('...', eyebrow='Dependency · Diagram Design')` | on-canvas title; offset content `oy = 80` and grow the canvas by 80 |

## Layout conventions

- **Ranked layers.** Nodes sit in horizontal rank rows by dependency depth: rank 0 (entry points nothing depends on) at the top, deeper ranks below. Forward edges point downward across ranks, or run horizontal within a single rank row when a dependency compresses to the same depth as its dependent (e.g. a shallow sibling dependency) — never upward outside the one marked cycle. Rank rows are 120px apart (the example uses `y = 80 + 120·rank + oy`).
- Nodes are the standard node box (`d.node()`): `rx=6`, 160px wide, 56px tall, on the 4px grid. Pass the type tag (`APP`, `SVC`, `PKG`, `EXT`) as `tag=`; ddio draws it top left as a 7px mono chip.
- **Fan-in badge.** Every node carries an `eyebrow`-role 8px badge in its top-right corner, inside a small `rx=2` box, showing how many nodes depend on it (`4 IN`). A mask fully inside a node is a badge chip, not a label. The node with the highest fan-in is the diagram's structural story; size nothing else to compete with it.

  ddio has no badge call. Since 0.2, `shape()` takes `parent=`, so the badge is a child shape of the node (coordinates relative to it) with the badge text as its own value, and it drags with the box. `node(tag_color='ink')` gives every type tag the original's single ink chip (ink text, `ink@0.40` hairline) instead of a colour taken from the node's stroke, and 0.2 sizes the tag to the text plus 12px, which is the original's 28px for `APP`/`SVC`/`PKG`/`EXT`:

  ```python
  def badge(d, key, nid, text, w=160):   # ink text, ink@0.40 hairline, rx=2
      return d.shape(f'{key}-badge', w - 36, 8, 28, 12, fill='none', stroke='ink@0.40', stroke_width=0.8, rx=2,
                     value=text, role='eyebrow', size=8, color='ink', parent=nid)

  # per node:
  nid = d.node(key, x, y, 160, 56, name, sub=sub, kind=kind, tag='PKG', tag_color='ink')
  badge(d, key, nid, '4 IN')
  ```

  The tag hairline is 1px, not the original's 0.8 (`node()` has no tag stroke-width argument). The example predates 0.2: it draws the badge as a child `d.text()` and patches the chip style and the tag's width and colour into `d.layers['nodes']` with local `restyle()` / `chip()` helpers. New diagrams should use `shape(parent=...)` and `tag_color=`.

  Relative coordinates `(w - 36, 8, 28, 12)` reproduce the original's badge at `x+124, y+8`.
- **Node treatments** (`kind=`, from style-guide.md § Node type → treatment):
  - Internal package/service → `kind='backend'` (white fill + `ink` stroke). In the dark skin the original fills these with `ink@0.04` over paper, not `paper-2`, so pass `fill='ink@0.04'` when `skin == 'dark'`.
  - External / third-party → `kind='external'` (`ink@0.03` fill + `ink@0.30` stroke).
  - Leaf with no outgoing edges → `kind='store'` (`ink@0.05` fill + `muted` stroke).
- **The cycle.** At most one back-edge points upward against rank order. It is the editorial point of the diagram: `kind='accent'`, `dashed='5 4'`, `width=1.2`, routed **around the outside** of the node stack with explicit `points=` — never straight through the middle, and never behind a node it doesn't connect to — with a masked `arrow-label`-role 8px `CYCLE` label at its visible end. Add the cycle edge **last** so it carries the hop where it crosses a muted edge (draw.io draws the jump on the later edge). The two nodes the cycle touches stay in their normal node treatment — no accent stroke or fill on the nodes themselves, or the 2-accent budget is blown on the wrong elements.

  An edge label from `d.edge(label=...)` uses the `soft` colour by default, but `CYCLE` must be accent. Since 0.2, pass `label='CYCLE', label_color='accent'` on the cycle edge and centre it on the bottom run with `label_pos=` / `label_offset=`; it then follows the edge when someone re-routes it in the editor. The example predates 0.2 and places a free `d.text(..., role='arrow-label', color='accent', align='center', mask=True)`, which does not follow the edge.
- **Focal rule:** the 2 accent elements permitted per diagram are the back-edge and its `CYCLE` label. Nothing else in a dependency graph is accent. The checker's focal count stays at 0 (no accent-stroked vertex), which is correct.
- **Connector rules, all in force:**
  - rounded right-angle elbows (`r=8`, ddio's `rounded=1;arcSize=16`) between off-axis nodes. Give every elbow explicit `points=`, so routes are exact and do not depend on draw.io's router. Waypoints must share x or y with their neighbours (the checker fails diagonals).
  - 6–10px label margin.
  - no overlapping connectors. ddio sets `jumpStyle=arc;jumpSize=16` on every edge, so draw.io bridges each crossing on the later-drawn edge. Order the `d.edge()` calls so the hop lands on the edge you want it on.
  - fanned attach points (≥12px apart) where several edges share a box edge, via `exit=` / `entry=` fractions (e.g. `x = 360` on a box at `x = 320` is `exit=(0.25, 1)`). The checker fails two edges on the same port.
  - no connector passing behind a non-endpoint box.
  - no label mask clipped by a later-painted node.
- Connectors are 1px (`width=1`); the cycle is 1.2px.
- **Legend:** `d.legend()` puts swatches on the `LEGEND` line, its labels are 9px, and its `'line-dashed'` sample is muted (0.2 adds `title=`, dict swatches and plain line samples). The original puts `LEGEND` on its own line with the swatches below, and its cycle sample is a dashed line without an arrowhead, so build it by hand: a `d.line(40, y, 960, y, color='ink@0.10', width=0.8, layer='top')` hairline, the eyebrow 8px below it, then 16×12 `rx=2` swatches from `d.skin.treatment(kind)` with 8.5px `node-name` labels (`bold=False`, `color='muted'`), the cycle sample as `d.line(..., color='accent', width=1.2, dashed='5 4', layer='top')`, and the italic aside "Badges show fan-in — a tree can't express convergence."

## Complexity budget

| Limit | Rule |
|---|---|
| Max nodes | 9 |
| Max edges | 14 |
| Max rank layers | 4 |
| Max highlighted cycles | 1 |
| Max accent elements | 2 |

The checker warns above 12 connectors; this type allows 14, so a `budget` WARN between 13 and 14 edges is expected and fine.

Over budget: collapse a leaf cluster into one aggregate node labelled with its count (e.g. `+6 leaves`), and say so in a caption — don't silently drop nodes.

## Anti-patterns

- Drawing a dependency graph when the data is actually a tree (single parent everywhere, no cycles) — use Tree instead.
- Forward edges that point upward without being the one marked cycle.
- A hairball layout with no rank ordering — rank first, always; ranking is what makes the graph readable, not an optional polish pass.
- One node per file instead of per package/module/service — the graph is about dependency structure, not the filesystem.
- Unlabelled external dependencies — version or registry belongs in the sublabel (`v3.23 · npm`), not left implicit.
- Highlighting more than one cycle in a single diagram — pick the one that matters editorially; a second cycle competes with the first and neither reads.
- Omitting the fan-in badges — without them the reader can't see at a glance where dependencies concentrate, which is the entire reason this type exists over a plain tree.
- Drawing dependencies with `d.line()` or leaving `points=` to draw.io's router. Plain lines do not follow the boxes, and auto-routing moves elbows on every edit.
- Adding the cycle edge before the muted edges it crosses — the hop then lands on the muted edge instead of the back-edge.

### Arc diagram

**Best for:** pairwise imports among a handful of packages when the *skip* is the story — nodes on one baseline, each edge a rising semicircle whose height is how many seats it jumps. Use it when a ranked dependency graph would bury a skip-layer import inside the hairball: the shipped example lines seven packages left to right, and Checkout still importing Auth is the tallest arc.

Not for: a node with many parents that need rank rows (that is the parent dependency graph); a tree (every node has one parent — use Tree); a cycle that has to be routed around the stack (the parent marks that with one dashed back-edge). An arc diagram has no ranks and no back-edge grammar.

#### How it maps to draw.io

An arc diagram is a chart. Its marks are plain cells, not connected vertices and edges: draw.io has no semicircular connector (a `curved=1` edge is a spline through waypoints, not a true arc), and the seats are dots, not boxes.

| Element | ddio call | draw.io result |
|---|---|---|
| Rail | `d.line(80, base, 920, base, color='ink@0.25', width=1)` | plain line |
| Arc | `d.path(id, x1, top, 2r, h, [('M',0,h), ('A',r,r,0,0,1,2r,h)], fill='none', stroke=..., layer='zones')` | stencil vertex with one stroked arc |
| Accent arrowhead | `d.path(id, ax-8, base-20, 16, 12, [('M',3,2),('L',13,2),('L',8,12),('Z',)], fill='accent', stroke='none')` | filled triangle stencil |
| Seat dot | two `d.path()` circles in a 16×16 box: a `paper` disc, then the `ink@0.55` dot with a 0.75px `muted` stroke | stencil vertices |
| Seat label | `d.text(x-50, ..., 100, 14, name, role='node-name', size=11, color='ink', align='center')` | `html=0` text |
| Caption | `d.text(..., role='eyebrow', size=7, color='muted', align='center')` | `html=0` text |

The checker reports `0 boxes, 0 connectors` for this type. That is correct. Arcs do not follow a dot dragged in the editor; regenerate from the script.

#### Layout conventions

- **One rail, left to right.** Nodes are `r=6` dots on a shared baseline (the original's `y=400` inside `0 0 1000 500`; `400 + oy` in the port, canvas `1000×580`), equally spaced (the shipped example uses a 140px pitch from `x=80`). Labels sit under the dots, centred.
- **Node count: 4–9.** Below 4 there is no rail to skip along; above 9 split an overview from a cluster.
- **Rising semicircles only.** Each import is `('M', 0, h), ('A', r, r, 0, 0, 1, 2*r, h)` with `fill='none'`. Sweep 1 rises (draw.io stencils use SVG's y-down convention, same as the original); sweep 0 would draw the import under the seats. `r` is half the endpoint distance, so height equals span × pitch / 2 — a neighbour cannot wear a skip's arc.
- **Grid vs exact radius.** A path box is a top-level vertex, so its `x`, `y`, `w`, `h` must be on the 4px grid. With a 140px pitch, `r = 70·span` is often off-grid (70, 210). Keep the arc exact and make the box taller instead: `top = floor((base - r) / 4) * 4`, `h = base - top`, and start the arc at local `(0, h)`. The stencil's declared size equals the box, so nothing scales; the arc's crown just sits a pixel or two below the box top. Seat dots use a 16×16 box at `x-8` for the same reason (a 12px box at `x-6` is off-grid).
- **Span is the seat count.** The span is `|i−j|` on the rail. A five-seat skip is five times a neighbour, not a decorative taller curve.
- **Paint back to front:** longer arcs first, neighbours next, the focal skip last so it is the stroke the eye hits. Put every arc on `layer='zones'` in that call order; the arrowhead and dots go on `nodes` after them, the paper disc before each dot so the arc ends stop at the dot's edge.
- **4px grid** applies to the designed constants — baseline, label boxes, legend rows, node boxes. Positions on the rail are pitch-scaled; pick a pitch that keeps every seat `x - 8` on the grid (140 from 80 does).

#### Colour

- **One accent arc, and one muted treatment for everyone else.** The shipped example accents Checkout → Auth — the skip that will hurt a split — not the package with the most edges. Neighbour arcs are `ink@0.45`; longer muted skips are `ink@0.28`; all 1.2px. The accent arc is 1.6px.
- **Stroke, not fill.** An arc is a line: `fill='none'`. Filling it turns a skip into a wedge.
- **The nodes stay ink.** Accent lives on the skip, matching the parent's rule that the cycle is the accent and the nodes it touches are not.

#### Honest-data rule

**Arc height is the seat count, on one shared pitch.**

- **One baseline, one pitch.** A node off the rail, or a seat that is a different width from its neighbours, makes two spans of the same count draw at two heights.
- **The span equals `|i−j|`.** Drawing a neighbour at a skip's radius is the type's unforgivable error.
- **Endpoints are the named nodes.** An arc that names Auth and Checkout but lands on Catalog is a different import.
- **Direction reads off the rail.** Every muted arc runs left to right: its left seat imports its right one, so order the rail by import direction and say so in the caption. The one import against the rail is the accent arc, with a small accent arrowhead on the package it imports. Arrowheads on every arc would pile up at shared seats, where each arc lands vertically.

#### Declaring the values

draw.io cells carry no `data-*` attributes, and the original's `verify-arc-diagram.py` reads SVG, so it does not apply to a `.drawio` file. The binding moves into the script instead: arcs are drawn from **seat names**, never from pixel coordinates, and the script derives `x` and `r` from the seat order and asserts the honest-data rule.

```python
X0, PITCH = 80, 140
SEATS = ['Gateway', 'Auth', 'Catalog', 'Search', 'Billing', 'Ledger', 'Checkout']

def seat_x(name):
    return X0 + PITCH * SEATS.index(name)

def arc(d, id, a, b, stroke, width):
    x1, x2 = sorted((seat_x(a), seat_x(b)))
    r = (x2 - x1) / 2
    assert r == PITCH * abs(SEATS.index(a) - SEATS.index(b)) / 2  # height = span x pitch / 2
    top = int((BASE - r) // 4 * 4)
    h = BASE - top
    d.path(id, x1, top, 2 * r, h, [('M', 0, h), ('A', r, r, 0, 0, 1, 2 * r, h)],
           fill='none', stroke=stroke, stroke_width=width, layer='zones')

arc(d, 'arc-checkout-auth', 'Checkout', 'Auth', 'accent', 1.6)   # span 5, r = 350
```

| Binding | Without it |
|---|---|
| Arc drawn from seat names | A path that names two packages but lands on two others still looks like their import. |
| `assert r == pitch · span / 2` | A decorative tall arc on a neighbour could not be caught — the drawn radius would be the only statement of the skip. |
| Labels drawn from the same `SEATS` list | Two labels exchanged along the rail rename both packages, with every span still correct in isolation. |
| Cell ids `arc-<from>-<to>` | Someone reading the `.drawio` XML cannot tell which import an anonymous stencil draws. |

Bake every offset into the coordinates. Do not move a mark with a draw.io `rotation` or by grouping and transforming it afterwards; the script is the only source of position.

#### Anti-patterns

- Drawing a neighbour at a skip's height — the type's one unforgivable error.
- A ranked layout, a cycle routed around the stack, or fan-in badges (those are the parent).
- Filling an arc, or using sweep 0 so the import hangs under the seats.
- Uneven spacing so that height no longer equals span.
- A hue per edge instead of one muted treatment plus a single accent.
- Approximating arcs with `curved=1` edges or Bézier waypoints — the curve is then not a semicircle and its height no longer encodes the span.
- Shrinking an arc's box to the 4px grid instead of growing it — the stencil scales to its box, so the radius changes.
- Typing pixel coordinates for arcs or labels instead of deriving them from the seat list.

## What draw.io cannot reproduce

- **Letter-spacing.** Rank labels, badges, tags, `CYCLE`, the arc caption and `LEGEND` render untracked.
- **Dot-grid backdrop.** The original arc diagram paints a faint 22px dot pattern behind the figure. draw.io has no pattern fill (its page grid is editor-only and does not export), so the port leaves the paper plain.
- **Tag hairline width (ddio, not draw.io).** `node(tag=...)` writes a 1px tag border; the original's 0.8px needs a style patch on the `<id>-tag` cell (see Fan-in badge).
- **Hop direction and coverage.** draw.io draws a jump on the later edge at **every** crossing, bulging to its own side. The port therefore bridges admin → api where it crosses admin → ui-kit, which the original left plain; that is closer to the connector rule, not a regression.
- **Arcs and dots attached to each other.** Arc-diagram marks are free stencils; moving a dot in the editor leaves its arcs behind.
- **Baseline placement.** Text is placed by its box, so positions converted from SVG baselines may sit a pixel or two off the original (0.2's `d.label()` places free text by its SVG baseline). ddio's node layout puts the sublabel about 3px higher than the original's `y+50` baseline; raise `node(sub_gap=...)` (default 4) by about 3px to match.

## Examples

- `examples/example-dependency.drawio` — minimal light (source: `examples/src/dependency.py`)
- `examples/example-dependency-dark.drawio` — minimal dark (same source, `skin='dark'`)
- `examples/example-arc-diagram.drawio` — arc diagram, minimal light (source: `examples/src/arc-diagram.py`)
- `examples/example-arc-diagram-dark.drawio` — arc diagram, minimal dark (same source)

The original's full-editorial variants (`example-dependency-full.html`, `example-arc-diagram-full.html`) are not ported. Build one from the minimal script plus `d.card()` summary cards if needed.
