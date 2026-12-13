# Deployment

**Best for:** where the software actually *runs* — hosts, VMs, pods, and managed services placed inside environment or network-boundary zones, with replica counts and versioned artifacts called out. Architecture answers "what talks to what"; deployment answers "what is installed on which host, in which environment, behind which network boundary, at how many replicas." If the diagram has no physical-placement decision to show — no zone boundary, no replica count, no version that matters — use `type-architecture.md` instead; redrawing the logical architecture with hostnames bolted on is the most common deployment anti-pattern.

In draw.io every infrastructure node is a real vertex (`d.node()`), every network path is a connected orthogonal edge (`d.edge()`), and each artifact chip and replica badge is a **child vertex of its node**, so dragging a node in the editor carries its chips, its badge and every attached path. Zones are plain vertices behind everything.

## Layout conventions

Three nesting levels, outermost to innermost — reuses the containment grammar from `type-nested.md`, specialized for infrastructure:

1. **Zone** — an environment or network boundary (`edge`, `prod / eu-west-1`, `data`). A large rect, `rx=8`, fill `ink @ 0.02`, stroke `ink @ 0.20` dashed `4 4` (dark: fill `ink @ 0.03`, stroke `ink @ 0.10`). An `eyebrow`-role 7–8px uppercase label sits **inside** the top-left corner (4px below the border, 16px in), on a paper-coloured mask. The library fixes z-order (zones → edges → nodes → top), so labels and boxes always paint over zones whatever order you call things in.

   ```python
   d.zone('zone-prod', 280, 120, 280, 280, 'prod / eu-west-1', fill='ink@0.02', stroke='ink@0.20',
          dashed='4 4', label_at='inside', label_color='ink@0.40')   # dark: 'ink@0.35'
   ```

   The labels are `ink @ 0.40` (dark `ink @ 0.35`). Since 0.2 a text colour with an opacity is written as the `ink` hex plus draw.io's `textOpacity=40` (35 in dark), which the checker accepts. The paper mask stays opaque, because `textOpacity` affects only the text.

   `zone(label_at='inside')` puts the label inside the top-left corner (x + 16, y + 4) on a paper mask sized from `text_width(label, size, mono=True) + 12`, at the `eyebrow` role size (8px in the default guide). For the original's 7px, pass no `label` and place a masked `d.text(..., role='eyebrow', size=7, color='ink@0.40', mask=True)` at the same spot. The example predates 0.2: it places a masked `d.text()` and patches the colour with its `label_color()` helper; new diagrams should use the arguments.

2. **Infrastructure node** — a host, VM, pod, or managed service inside a zone. It carries a rectangular (`rx=2`, **not** a pill) type tag in the top-left corner: `POD` / `VM` / `MANAGED` / `CDN`. The tag is a fixed 32×12 (64×12 for `MANAGED`) box at (8, 8) inside the node, 0.8 stroke, no fill, 7px `eyebrow` text, with its stroke and text tinted per node (see the table). `d.node(tag=..., tag_color=...)` sets the tag's colour, but sizes the tag from its text plus 12px, places it at y+6 and strokes every tag at 40%, so for the fixed boxes call `d.node(..., tag=None)` and build the tag as a child shape: `d.shape('app-tag', 8, 8, 32, 12, fill='none', stroke='ink@0.40', stroke_width=0.8, rx=2, value='POD', role='eyebrow', size=7, color='ink', parent=node)`. The node name sits in a top band (12px, baseline at y+40), not centred, because chips fill the lower part of the box: pass `node(..., name_top=24)` (draw.io then puts the 12px baseline at y+40). The example predates 0.2 and builds these with its `child_box()` and `name_top()` helpers, which patch the style directly.

   | Role in the diagram | `kind` | Fill / stroke | Tag stroke / text |
   |---|---|---|---|
   | Focal (SPOF or new piece) | `focal` | `accent-tint` / `accent` | `accent @ 0.50` / `accent` |
   | Pod / VM you run | `backend` | white (dark: `paper-2`) / `ink` | `ink @ 0.40` / `ink` |
   | Standby / store | `store` | `ink @ 0.05` / `muted` | `muted @ 0.50` / `muted` |
   | Managed edge / CDN | `external` | `ink @ 0.03` / `ink @ 0.30` | `ink @ 0.22` / `soft` |

3. **Artifact chip** — what is deployed onto that node. A 24px-tall rect `rx=4`, fill `ink @ 0.05`, stroke `muted` at 0.8, holding the image or service name in the `node-name` family at 12px, weight 400, left-aligned (8px padding), plus a `sublabel`-role 9px mono version tag right-aligned 8px from the chip's right edge (`v2.4.1`). Chips start 8px in from the node's sides and 52px below its top. A node can carry more than one chip, stacked on a 32px pitch (24px chip + 8px gap) when more than one artifact is co-located (a sidecar, for example). Make the chip a child of the node (geometry relative to the node) and the version text a child of the chip:

   ```python
   chip = d.shape('app-chip1', 8, 52, 232 - 16, 24, fill='ink@0.05', stroke='muted', stroke_width=0.8, rx=4,
                  value='checkout-api', parent=app, extra={'align': 'left', 'spacingLeft': '8', 'fontStyle': '0'})
   d.text(232 - 16 - 8 - 40, 0, 40, 24, 'v2.4.1', role='sublabel', color='muted', align='right',
          id='app-chip1-ver', parent=chip)
   ```

   `shape(parent=...)` takes coordinates relative to the parent. The example predates 0.2 and builds chips with its own `child_box()` helper instead.

**Replica badge.** A node running N copies carries a right-aligned `eyebrow`-role 8px badge (`x3`) inside its own small `rx=2` box (28×12, stroke `ink @ 0.40`, no fill) in the node's top-right corner (8px in from top and right). Build it as a child of the node with `d.shape(..., parent=node)`. Because it is a child, the checker's overlap test skips it, and it moves with the node — the draw.io equivalent of the original's "a mask fully inside a node is a badge chip" exception to SKILL.md §6 rule 6.

**Network paths.** Orthogonal elbows between nodes (SKILL.md §6, elbow formula and port-selection rules in `type-architecture.md`), labelled with protocol and port in the `arrow-label` role at 8px (`HTTPS:443`, `TLS:5432`). A path that crosses a zone boundary is `kind='link'`; a path that stays inside one zone is the default `muted`. Async or replication paths are `dashed=True` (`5 4`). Give explicit `exit`/`entry` ports and bend `points` so routes are exact:

```python
# cross-zone: leave the CDN's right edge at its name band, climb to ingress's left edge
d.edge(cdn, ingress, 'HTTPS:443', kind='link', exit=(1, 40/84), entry=(0, 40/84),
       points=[(296, 276), (296, 200)], label_pos=-0.6, label_offset=(0, -14))
# in-zone, straight down
d.edge(ingress, app, 'HTTP:8080', exit=(0.5, 1), entry=(0.5, 0), label_offset=(40, 0))
# replication (one of the two accent elements)
d.edge(primary, standby, 'WAL STREAM', kind='accent', dashed=True, width=1,
       exit=(0.5, 1), entry=(0.5, 0), label_offset=(44, 0))
```

The original colours each path label like its path (link-blue, muted, accent): pass `label_color='link'` / `'muted'` / `'accent'` to `edge()`. The example predates 0.2 and re-colours each label's `fontColor` with a small `label_color()` helper. Labels beside a vertical segment use `label_offset=(gap + half the label width, 0)`; labels on a horizontal segment use `label_pos` to slide along the edge and `label_offset=(0, -14)` to lift off the stroke.

**Focal rule.** The 2 accent elements are the single-point-of-failure or the newly-introduced piece — never more than 2. In the canonical example: the RDS primary (`kind='focal'`) and the replication path to its standby (`kind='accent', dashed=True`).

**Legend.** The original legend has its `LEGEND` eyebrow on its own row and the swatches on fixed 140px columns. `d.legend()` lays everything in one auto-spaced row (0.2 adds `title=` and dict swatches, not the layout), so the example builds the strip by hand: a `d.line(..., color='ink@0.10', width=0.8, layer='top')` hairline, a `d.text()` eyebrow, 16×8 `d.shape()` swatches from `d.skin.treatment(kind)`, free-ended `d.edge(None, None, src_point=..., dst_point=...)` samples for the three path kinds, and 8.5px `node-name` labels (weight 400, `muted`).

**Title.** `d.title('Checkout service, production', eyebrow='Deployment · Diagram Design')`. Shift the figure down 80px (`OY = 80`) and grow the canvas by the same: the 1040×416 viewBox becomes a 1040×496 page.

## Complexity budget

| Limit | Rule |
|---|---|
| Max zones | 3 |
| Max infrastructure nodes | 6 |
| Max artifact chips | 9 |
| Max network paths | 8 |
| Max accent elements | 2 |

Over budget → split into one deployment diagram per environment (one draw.io page or file each).

The checker counts only top-level labelled boxes, so chips and badges (children) do not count against its generic 9-box budget; hold the chip limit above yourself.

## Anti-patterns

- Redrawing the logical architecture with hostnames bolted on. If no placement decision is visible (which host, which zone, how many replicas), use `type-architecture.md` instead.
- Zones that are just visual grouping with no boundary meaning — a zone must be a real environment or network boundary, not a layout convenience.
- Artifact chips without a version tag. The version is why the diagram exists; an unversioned chip is a wasted box.
- One node drawn per replica instead of a single node with a replica badge.
- Cloud-vendor icon soup standing in for named nodes — name the host or service, don't decorate it. (draw.io's `mxgraph.aws4.*` / `mxgraph.azure.*` stencil libraries make this especially tempting. Don't.)
- Unlabelled network paths. Protocol and port are the content of a deployment diagram, not decoration.
- Mixing two environments in one diagram (e.g. staging and production nodes side by side without a zone boundary that actually separates them).
- Chips or badges as top-level vertices laid over a node. They look right in the export but stay behind when someone drags the node in draw.io. Make them children of the node.

## What draw.io cannot reproduce

- **Letter-spacing.** Tracked mono labels (0.14em zone labels, 0.08em tags and path labels, 0.18em `LEGEND`) render untracked.
- **Opaque-under-tint nodes.** The SVG paints a paper rect under each tinted node so the zone fill does not show through. draw.io's `fillOpacity` tints are translucent over the zone's 2% fill; the difference is invisible at these opacities.
- **The dotted paper background.** The SVG pattern fill (`url(#dots)`) has no draw.io page equivalent. The page uses plain paper.
- **Legend swatch size.** The original's 14×10 swatches are off the 4px grid; the port uses 16×8.

## Library gaps

Solved in ddio 0.2 (the example predates 0.2 and still patches the style directly with its own helpers; new diagrams should use the arguments):

- Chips, badges and fixed tags as child vertices: `shape(..., parent=node)` (the example's `child_box()`).
- Name pinned to a top band: `node(..., name_top=24)` (the example's `name_top()`).
- Path label colour: `edge(..., label_color=...)` (the example's `label_color()` on edges).
- Translucent text: role colours with an opacity (`'ink@0.40'`) are written as the role hex plus `textOpacity` (the example's `label_color(..., opacity=...)`).
- Zone label inside the corner: `zone(..., label_at='inside')`, at the `eyebrow` role size.

Still open:

- `node(tag=...)` sizes the tag from its text plus 12px, puts it at y+6 instead of y+8, and strokes every tag at 40% of its colour; `tag_color=` changes only the hue. The original uses fixed 32px and 64px boxes and varies the stroke per node (`ink @ 0.22` CDN, `ink @ 0.40` POD, `accent @ 0.50` focal, `muted @ 0.50` standby). Use `node(..., tag=None)` plus a child `shape()` tag, 32×12 or 64×12, at (8, 8).
- `zone(label_at='inside')` has no label size argument; for 7px labels use a masked `d.text()`.

## Examples

- `examples/example-deployment.drawio` — minimal light
- `examples/example-deployment-dark.drawio` — minimal dark
- `examples/src/deployment.py` — the generator for both (`cd examples/src && python3 deployment.py`)

The original HTML examples remain in the source skill: `assets/example-deployment.html`, `assets/example-deployment-dark.html` and `assets/example-deployment-full.html` (full editorial, not yet ported; its summary cards can be built with `d.card()` under the figure).
