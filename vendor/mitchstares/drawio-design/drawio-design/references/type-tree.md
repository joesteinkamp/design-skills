# Tree / Hierarchy

**Best for:** org charts, dependency trees, taxonomy, file trees, decision breakdowns, skill trees. For hierarchical, ID-addressable block decomposition with per-block I/O, constraints, and implementation traceability, load [`semantic-patterns.md`](semantic-patterns.md) § Traceable block decomposition first — it specializes this layout without changing it.

In draw.io every tree node is a real `node()` vertex and every parent → child link is a connected orthogonal `edge()`. Drag a branch and its drop and bus follow it.

## Layout conventions
- Root at top, children fan out below (or root at left, children to right).
- Nodes are small labeled rectangles (`node(..., rx=6)`, the default), `node-name` role 12px 600 name + optional `sublabel` role 9px. Width 120–180px, height 40–52px. Keep every top-level `x`, `y`, `w`, `h` on the 4px grid (160×48 and 160×52 in the examples).
- Label each tier at the left margin in the `eyebrow` role (8px mono, `'muted'`):

  ```python
  OY = 80   # eyebrow + title above the figure; every original y is shifted down by this
  d = Diagram('tree', 1000, 480 + OY, skin=skin, profile='default')
  d.title('Claude Code skill taxonomy', eyebrow='Tree · Diagram Design')
  d.label(40, 108 + OY, 'TIER 0 · ROOT', role='eyebrow', color='muted', size=8, align='left', w=96)
  # label() (ddio 0.2) places a text cell so its baseline matches an SVG baseline:
  #   y = baseline - 0.35*size - (size+4)/2, h = size + 4
  # (the examples predate 0.2 and use their own text_at() helper, which does the same)
  ```

- **Connectors are orthogonal (elbow-style), never diagonal.** Parent drops a short vertical line, then a horizontal bus connects siblings, then each child has a short vertical drop into its top edge. 1px `'muted'` stroke, no arrowheads.
  - Draw one `edge()` per parent → child pair with both bus bends as explicit `points`. Sibling edges overlap on the parent's trunk and the bus, which reads as one tree.
  - Leave the parent **exit** floating (no `exit=`). With no `exitX`, draw.io projects the first waypoint onto the bottom edge, so every sibling leaves from the parent's bottom centre. The checker fails two edges that name the same port, so do not pass `exit=(0.5, 1)` on siblings.
  - Give each child `entry=(0.5, 0)` (top centre).
  - `edge()` writes `rounded=1` by default, which turns each T-junction into a forked curve. Pass `rounded=False` on tree links (ddio 0.2). The examples predate 0.2 and patch `rounded=0` with their `patch()` helper.

  ```python
  def link(src, dst, parent_cx, bus_y, child_cx):
      return d.edge(src, dst, entry=(0.5, 0), points=[(parent_cx, bus_y), (child_cx, bus_y)],
                    arrow=False, width=1, hop=False, kind='muted', rounded=False)
  ```

- Leaf indicator: thinner stroke (0.8) or different fill — OR let terminal position do the work. The example uses the store treatment (`fill='ink@0.05', stroke='muted'`) at 0.8px: pass `node(..., stroke_width=0.8)` (ddio 0.2; the example predates it and patches `strokeWidth=0.8`).
- Max depth: 4 (root + 3 tiers). Max breadth per level: 5.
- Coral on **one** node: root OR critical leaf. Not both (`kind='focal'` on exactly one node).
- Draw connectors before nodes. ddio's fixed z-order (zones, edges, nodes, top) already does this, so call order does not matter.

## Node treatments (as in the examples)
| Node | Call | Notes |
|---|---|---|
| Root (focal) | `node(..., kind='focal', tag='ROOT')` | `accent-tint` fill, `accent` stroke |
| Category branch | `node(..., kind='backend', tag='CAT', fill='#ffffff', stroke='ink')` | dark skin: `fill='ink@0.04'` (the original's dark fill, not the guide's `paper-2`) |
| Leaf | `node(..., kind='store', fill='ink@0.05', stroke='muted', stroke_width=0.8)` | |

- **Type tag chip.** `node(tag=...)` draws a 7px mono chip at (8, 6) in the stroke colour (or `tag_color=`, ddio 0.2), stroke at 40% opacity, width `snap(text_width + 12)`. The original tree chips sit at (8, 8) with a 0.8 stroke, 32×12 (`ROOT`, stroke `accent@0.50`) or 28×12 (`CAT`, `ink@0.40`). ddio 0.2 still has no tag size, position or stroke override, so patch the `<id>-tag` child: `patch(d, f'{cid}-tag', strokeWidth='0.8', strokeOpacity='50', _width=32, _y=8)`.
- **Name and sublabel position.** `node()` sets the name with `spacingTop`, and the name baseline lands at about `spacingTop + 16`. A sublabel child at `y` has its baseline at about `y + 11`. In ddio 0.2, `name_top=` sets `spacingTop`, and the sublabel's `y` is `name_top + 12 + sub_gap` (12 is the node-name size), so `sub_gap = y - spacingTop - 12`. To match the original baselines:

  | Box | Name baseline | `spacingTop` | Sublabel baseline | `<id>-sub1` y |
  |---|---|---|---|---|
  | 48px root, tag, no sublabel | +38 | 22 | — | — |
  | 48px category, tag | +32 | 16 | +44 | 33 |
  | 48px leaf, no tag | +24 | 8 | +36 | 25 |
  | 52px block, ID tag | +30 | 14 | +46 | 35 |

## Legend
The original legend is a hand-drawn strip, not `d.legend()`: an `ink@0.10` 0.8px hairline, an 8px `LEGEND` eyebrow, rx=2 swatches with each node treatment, 8.5px sans `'muted'` labels, and one italic note on the same baseline. Build it with `line()`, `shape()` and `text()`:

```python
ly = 412 + OY
d.line(40, ly, 960, ly, color='ink@0.10', width=0.8, layer='top')
d.label(40, 428 + OY, 'LEGEND', role='eyebrow', color='muted', size=8, align='left', w=64)
d.shape('legend-sw0', 40, 444 + OY, 16, 12, fill='accent-tint', stroke='accent', rx=2, layer='top')
d.label(60, 452 + OY, 'Root · focal', role='node-name', color='muted', size=8.5, align='left', w=100, bold=False)
d.label(500, 452 + OY, 'Orthogonal connectors only. …', role='node-name', color='muted', size=8.5,
        align='left', w=460, bold=False, italic=True)
```

The original swatches are 14×10. The checker wants top-level vertices on the 4px grid, so the port uses 16×12 at the same x and y.

## Traceable block decomposition (semantic pattern)
Same layout grammar, with three additions (see [`semantic-patterns.md`](semantic-patterns.md) § 8):
- The stable dotted ID (`PAY-001-02`) goes in the type-tag chip: `node(..., tag='PAY-001-02')`. Patch the chip to the original 62×12 (46×12 for `PAY-001`), 0.8 stroke (0.2 has no chip override).
- At most one short flow-port sublabel (`'card → token'`) in the sublabel slot.
- The full record is **never visible text**. The original carries it in `data-block-*` attributes on the node. The draw.io equivalent is custom properties on the vertex: an `<object>` wrapper whose attributes appear in **Edit > Edit Data** (Ctrl/Cmd+M) and survive round-trips. ddio (0.2 included) writes plain `mxCell`s, so the example wraps each block after it is built:

  ```python
  cid = d.node('pay-001-02', 420, 180 + OY, 160, 52, 'Fraud Screening', sub='token → score',
               kind='backend', tag='PAY-001-02', fill='#ffffff', stroke='ink')
  # ... chip patch first (patch() looks for the bare <mxCell id=...>) ...
  attach_record(d, cid, {'data-block-id': 'PAY-001-02', 'data-block-name': 'Fraud Screening',
                         'data-block-parent': 'PAY-001', 'data-block-input': 'Authorization token',
                         'data-block-output': 'Risk score and hold/release decision',
                         'data-block-constraint': 'Blocks release above the configured risk threshold',
                         'data-block-impl': 'src/payments/fraud/'})
  # -> <object id="…" label="Fraud Screening" data-block-id="PAY-001-02" …><mxCell style=… vertex="1" parent="1">…</mxCell></object>
  ```

  Keep the `data-block-*` names so a sidecar registry can read the same keys from the `.drawio` XML.
- The tree connectors carry no labels.

## Anti-patterns
- Tree 5+ levels deep on a single page (illegible — split).
- Nodes of wildly varying widths — pick 2 widths max.
- Diagonal connector lines (any two consecutive `points` that differ in both x and y; the checker fails them).
- Skipped levels (parent connected to grandchild with no middle).
- Coral on root AND a leaf.
- Free-standing `line()` segments for the trunk or bus. They do not follow the boxes when someone drags a node.
- Fanning parent exits (`exit=(k/(N+1), 1)`) to satisfy the port check. That draws parallel drops instead of one trunk.
- Block records written as visible sublabels or notes instead of properties.

## What draw.io cannot reproduce
- **Letter-spacing.** Tier tags, chips and the `LEGEND` eyebrow (0.08–0.18em tracking) render untracked.
- **The dotted paper background.** The SVG `url(#dots)` pattern has no page-level equivalent. The page uses plain paper.
- **Sub-grid swatches.** 14×10 legend swatches become 16×12 to stay on the 4px grid.

## Library gaps that remain (draw.io can do these; ddio 0.2 cannot)
- **Shared trunks.** No bus/tree connector, and the checker fails sibling edges that name the same parent port, so parent exits float.
- **Tag size, position and stroke.** `node(tag=...)` sizes the chip to the text plus 12px and draws it at (8, 6) with a 1px stroke at 40%; `tag_color=` changes only its colour.
- **Custom properties.** ddio cannot write `<object>` wrappers; `attach_record()` in `examples/src/tree-block-decomposition.py` does it. Since 0.2, `check_drawio.py` reads wrapped cells, so grid, bounds and text-width checks cover the blocks.

Solved in 0.2 (the examples predate it and still patch): square bends (`edge(rounded=False)`), leaf stroke width (`node(stroke_width=0.8)`) and name position (`node(name_top=, sub_gap=)`).

## Examples
- `examples/example-tree.drawio` — minimal light
- `examples/example-tree-dark.drawio` — minimal dark
- `examples/example-tree-block-decomposition.drawio` — traceable block decomposition, light, with `data-block-*` properties on each block
- `examples/example-tree-block-decomposition-dark.drawio` — the same in the dark skin (the original ships no dark variant; it follows tree-dark's treatments)
- `examples/src/tree.py`, `examples/src/tree-block-decomposition.py` — the generators (`cd examples/src && python3 tree.py`)

The original HTML examples remain in the source skill: `assets/example-tree.html`, `assets/example-tree-dark.html`, `assets/example-tree-full.html` and `assets/example-tree-block-decomposition-full.html` (full editorial variants, not ported).
