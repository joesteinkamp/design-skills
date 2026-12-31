# Architecture

**Best for:** system overviews, data-flow diagrams, integration maps, infra topology.

In draw.io every component is a real vertex (`d.node()`), every connection is a connected orthogonal edge (`d.edge()`), and zones are plain vertices drawn behind both (`d.zone()`). Boxes drag with their arrows, and a reader can re-route in the editor without breaking anything.

## Layout conventions
- Group components by tier or trust boundary (frontend → backend → data; public → private).
- Primary flow runs left→right or top→down. Pick one and hold it.
- Z-order is fixed by the library: zones, then edges, then nodes, then titles and legend. You do not need to "draw arrows first" — call `edge()` and `node()` in any order and connections still sit behind components.
- 1–2 accent focal nodes (`kind='focal'`): the primary integration point, the primary data store, or the key decision node.
- Dashed boundary rectangles mark regions (VPC, security group, trust zone): `d.zone(..., dashed=True)`. The zone label sits on a paper-coloured mask over the boundary line (the library does this for you).
- `d.title(text, eyebrow='Architecture · …')` takes the band from y=24 to about y=80. If the content already starts at y≈100 or lower (the example starts at y=128), keep the canvas as it is. Offset the content ~80px down and grow the canvas by the same amount only when content starts above y≈100. Top-level vertices sit on the 4px grid (`snap()`).

```python
d = Diagram('architecture', 1000, 480, skin='light', profile='default')
d.title('Content site in production', eyebrow='Architecture · Diagram Design')
d.zone('content', 616, 128, 164, 272)   # label drawn below, centred inside the top edge
d.text(672, 132, 52, 12, 'Content', role='eyebrow', color='soft', align='center', upper=True, mask=True)
astro = d.node('astro', 416, 240, 160, 64, 'Astro Origin', sub='SSR + MDX', kind='focal', tag='ORIG')
```

## Connector style

**Rounded right-angle (orthogonal) connectors are MANDATORY** for all non-horizontal/vertical connections — a diagonal between off-axis nodes is a hard fail (see SKILL.md §6 Mandatory connector rules). `d.edge()` always writes `edgeStyle=orthogonalEdgeStyle;rounded=1;arcSize=16`, which gives the original r=8 corner radius. Never pass `curved=True` on an architecture connector (it is for loop and annotation leaders only).

Give explicit bend `points` and `exit`/`entry` ports so the route is exact and does not depend on draw.io's router. A two-bend elbow from (x1,y1) to (x2,y2) with `mid = (x1+x2)/2`:

```python
# right then down: leave the source's right edge, run to mid, turn, run down, turn, enter the target's left edge
d.edge(a, b, 'LABEL', exit=(1, 0.5), entry=(0, 0.5),
       points=[(mid, y1), (mid, y2)], label_pos=0, label_offset=(0, 0))
```

Flip the vertical order of the points for right+up. Use a straight edge (no `points`) only when the two ports share the same x or y. On a two-bend elbow the label follows the original: it is centred on `mid` (`label_offset=(0, 0)`) between the two corners, and its paper mask interrupts the vertical stroke on purpose. On a horizontal segment, keep the label off the stroke with a 6–10px gap (`label_offset=(0, -12)` above, `(0, 12)` below). If you want a label beside a vertical segment instead, the offset must clear the whole label: `label_offset=(snap(text_width(label, 8, mono=True)) / 2 + 8, 0)`. Steer the position along the edge with `label_pos` (-1..1, 0 = the midpoint of the whole path).

**Port selection for vertical connectors.** When the destination is noticeably above or below the source, enter the destination through its top or bottom edge. Use a single-bend L-path: leave the source through the side edge that faces the destination's column, run horizontally, turn once, and run vertically into the destination:

```python
# destination above source: leave astro's right edge, enter mdx's bottom-centre
d.edge(astro, mdx, 'READ MDX', exit=(1, 0.3125), entry=(0.5, 1),
       points=[(700, 260)], label_pos=0.08, label_offset=(0, -14))
# destination below: enter the top edge
d.edge(astro, cms, 'QUERY', exit=(1, 0.6875), entry=(0.5, 0),
       points=[(700, 284)], label_pos=-0.02, label_offset=(0, 14))
```

Both edges are 160px long (124 horizontal + 36 vertical), so `label_pos=0` is at x=656. The values above put each label inside the zone, on the original's label centre, and clear of the zone border at x=616. Check that no edge label straddles a zone stroke: its paper mask cuts a gap in the border.

Every segment leaves its box perpendicular to the edge it starts on. Never start a horizontal segment on a top or bottom edge (an `exit` with `fy` of 0 or 1 followed by a horizontal run): it runs along the border, hidden behind the node fill, and the arrow looks like it grows out of the corner. When two of these connectors leave the same side edge, fan their ports (primitives-core.md rule 4: `fy = k/(N+1)`, or pick y values on the 4px grid and divide by the box height, as above: 20/64 and 44/64) and keep each port at least 8px from a corner so it never lands on the corner radius.

Reserve left/right ports on the destination for connections that travel primarily horizontally. Entering a node from the side on a mainly-vertical path looks like the arrow punctures the node face rather than arriving from above or below.

**Edge kinds.** `kind='default'` is the muted stroke, `kind='accent'` the primary flow, `kind='link'` an HTTP/API call. Pass `width=1.4` on the primary accent flow: the original draws it, and its legend 'Primary flow' sample, at 1.4. The library default is 1.2. Labels default to `soft` (fallback `muted`); the original colours the HTTPS label `link` and the SSR label `accent`, which ties them to the legend's 'HTTP request' and 'Primary flow' entries, so pass `label_color='link'` / `label_color='accent'` (0.2) to match. The example predates 0.2 and keeps the neutral `soft` labels.

**Dashed paths — same routing rules.** Optional, return, async, and passive flows use `dashed='4 3'` and a lighter stroke (`width=1`). Apply the **same orthogonal routing, port-selection, and bridge/hop rules** as solid paths — the dash pattern only communicates semantic weight, not a different routing grammar. When a dashed path and a solid path must cross, bridge the dashed one (it is by definition the less important connection).

```python
d.edge(cf, reader, 'RESP', dashed='4 3', width=1, exit=(0, 0.75), entry=(1, 0.75), label_offset=(0, 12))
```

A request/response pair between the same two boxes uses two edges on fanned ports, never `both=True`. The original keeps the request on the centre line (0.5) and moves only the return to 0.75.

**Zone label margin.** Leave ≥16px between the bottom of the zone eyebrow label and the top of the first enclosed node. `d.zone(..., label)` places its label top-left (`x + 12`), vertically centred on the border (`y - 6` to `y + 6`). The original instead centres the label horizontally inside the top edge, with its mask at `y + 4` to `y + 16`. To match the original, pass `label_at='center'`: `d.zone(id, x, y, w, h, 'Content', label_at='center')` puts the `soft` mono-caps label at `y + 4` on a paper mask `snap(text_width(label.upper(), d.skin.sizes['eyebrow'], mono=True) + 12)` wide, centred on the zone. The example predates 0.2 and draws the label with a masked `d.text(cx - w/2, y + 4, w, 12, label, role='eyebrow', color='soft', align='center', upper=True, mask=True)` (with the original's mask width, 52px for CONTENT). With that placement, zone `y` = first node top − 32 leaves 16px clear.

## Crossing arrows — bridge / hop

When two orthogonal arrows must cross, add a small arc (hop/bridge) on the **less important** arrow at the crossing point. The more important arrow is drawn uninterrupted.

draw.io draws the hop itself: every `d.edge()` defaults to `hop=True`, which writes `jumpStyle=arc;jumpSize=16` (an 8px-radius semicircle, the same as the original `a 8,8 0 0,1 16,0`). draw.io puts the jump on the edge that is **later in z-order** (drawn on top). So:

```python
d.edge(src_a, dst_a, 'PRIMARY', kind='accent', hop=False)   # important: uninterrupted
d.edge(src_b, dst_b, 'WRITE-BACK', dashed='4 3', width=1)    # less important: hops
```

Decide which arrow to bridge: bridge the one that is less semantically important (passive, secondary, write-back), or the one with lighter stroke weight (dashed, muted). Never bridge both — set `hop=False` on the important edge and create it **before** the one that should hop. Check the export: if the arc lands on the wrong edge, swap the creation order.

## Zone grouping

Group 2+ nodes that serve the same tier or trust boundary with a zone. The library writes it on the zones layer, behind edges and nodes:

```python
d.zone('content', x, y, w, h, 'Content')                    # fill ink@0.02, stroke ink@0.10, rx 8, label soft
d.zone('vpc', x, y, w, h, 'VPC', dashed=True)               # dashed trust boundary ('4 4', or pass a pattern)
```

Style written: `rounded=1;arcSize=16;absoluteArcSize=1;strokeWidth=0.8;fillColor=<ink>;fillOpacity=2;strokeColor=<ink>;strokeOpacity=10`. The label is a separate `html=0` mono-caps text cell with a `paper` fill, sized from `text_width()` + 12px.

Rules:
- Leave 12–16px above the first enclosed node — the eyebrow label sits in this margin.
- Zone fill: `ink@0.02` (2% ink wash). Any stronger competes with node fills.
- **Zone label: `soft`, never ink at an opacity.** A zone eyebrow is a boundary label, and `soft` is the boundary-label role in [`style-guide.md`](style-guide.md). An opacity such as `ink@0.40` composites differently on every `paper`; on a light warm paper it falls near 2.2:1, unreadable at 7px. The role carries its own contrast contract under any skin. (`zone()` defaults to `label_color='soft'`; do not override it.)
- Max 3 **flat** zones per diagram. More and it reads like a swimlane (use that type instead). Nested administrative and traffic scopes under **Containment** below are not this cap — they nest, so the cap is sibling traffic scopes at one level.
- Dark mode: build with `skin='dark'`. The roles invert with the skin, so nothing is swapped by hand; opacities stay the same.
- The zone is a plain vertex (`container=0`), not a draw.io container. Moving it does not move the nodes inside; select them together. This keeps edges and nodes in the fixed z-order.

## Containment

Use this section when **the network hierarchy itself carries the meaning** — the reader must see what sits inside which scope, and a flattened zone label (`VNET · SNET-APP`) would lie about that hierarchy. Connectors stay Architecture; containment geometry comes from Nested (consistent insets, eyebrow per level, fills stepping up inward). This is a variant of Architecture, not a new type and not a provider-specific grammar.

Two scope kinds, never interchangeable:

| Kind | What it is | Shape | ddio call |
|---|---|---|---|
| **Administrative** | Billing, permissions, lifecycle. Holds no traffic. | Horizontal **band** — a full-width square-cornered rect with a 24px header | `d.band(id, x, y, w, h, label)` |
| **Traffic** | A boundary packets do not cross without an explicit rule. | **Box** — the zone rect (`rx=8`) | `d.zone(id, x, y, w, h, label)` |

```python
d.band('sub-prod', 40, 112, 920, 360, 'Subscription · prod')           # admin: rx 0, header label inside
d.zone('vnet', 64, 152, 560, 300, 'VNet hub')                           # traffic box
d.zone('snet-app', 88, 192, 240, 236, 'Subnet · app', fill='ink@0.04')  # nested: fill steps up inward
d.node('pe-sql', 112, 232, 144, 64, 'SQL endpoint', kind='security', tag='PE')
d.node('sql', 680, 232, 144, 64, 'Azure SQL', kind='store', tag='PAAS')  # managed: in the band, not the subnet
```

**Metadata.** The original carries provider-neutral `data-*` attributes (`data-grammar="architecture-containment"`, `data-scope-id`, `data-scope-kind`, `data-parent`, `data-node-id`, `data-kind` of `compute`/`endpoint`/`managed`, `data-target`, `data-peering`/`data-from`/`data-to`). ddio has no API for draw.io custom properties (`<object>` wrappers), so in a port:
- Use the scope or node id as the ddio `id` (cell ids become `<slug>-<id>`), so the hierarchy is readable from the file.
- Keep the semantics by geometry and shape alone: admin = `band()` (square, header strip), traffic = `zone()` (rounded box).
- `scripts/verify-architecture-containment.py` has no draw.io counterpart; `check_drawio.py` does not check containment. Check the rules below by eye on the export.

**PaaS placement (normative).** A managed service is never inside a traffic scope. It sits in the administrative band that owns it. What lives in the subnet is its private endpoint. Drawing a database inside a subnet tells the reader it sits behind that subnet's security rules, which it does not. An endpoint is always inside a traffic scope and has an edge to the managed node it reaches.

**Sibling axis.** Sibling traffic scopes at one level share one axis. Directly under an administrative band the parent's aspect chooses it: wider than tall (or square) → a row sharing one `y`; taller than wide → a column sharing one `x`. Nested children take the perpendicular axis: siblings inside a traffic scope that sits in a row form a column, and their own children form a row again. Do not mix axes at one level.

**Budget** (tightens Architecture's flat 3-zone cap; see `layout-budget.md`): ≤2 administrative bands, ≤4 traffic scopes, ≤8 nodes, 2 accent elements. Split per subscription when a figure exceeds that.

**Draw scopes in place.** Give every band, zone and node its absolute page `x`, `y`, `w`, `h`. Do not parent scopes or nodes to each other, do not use draw.io containers or groups, and do not add `rotation` or other moving style keys through `extra`. Containment is read from each cell's own geometry.

**Peering** between two traffic scopes is an edge between two nodes in them (or a free-end edge with `src_point`/`dst_point` on the two scope borders), labelled `PEERING`.

## Node treatments

Pick the `kind` by role, as in the original legend:

| Role | `kind` |
|---|---|
| Focal / origin (1–2 max) | `focal` |
| Backend / bundle / service | `backend` |
| Store / database | `store` (or `shape='cylinder'` only when the reader needs the database glyph) |
| Cloud / edge / managed provider | `external` |
| External actor (browser, user, partner) | `input` |
| Optional / planned | `optional` |
| Security boundary component (WAF, endpoint, gateway) | `security` |

`tag` is the short mono type tag top left (`'API'`, `'EDGE'`). Sublabels go in `sub` (string or list of lines); never rely on wrapping.

## Legend

Below the figure, outside every zone: `d.legend([(kind_or_arrow, text), ...], y=...)` with swatches `'focal'`, `'backend'`, `'store'`, `'external'`, `'input'`, `'arrow'`, `'arrow-accent'`, `'arrow-link'`, `'arrow-dashed'`. Note the legend's dashed sample uses `5 4` while return edges use `4 3`; the difference is not visible at legend size.

## Anti-patterns
- Every box `kind='focal'` ("this is important too") — hierarchy collapses.
- Bidirectional arrow (`both=True`) when one direction is obvious from context.
- Legend floating inside the diagram area.
- Flattening two containment levels into one zone eyebrow (`VNET · SNET-APP`) — the hierarchy is the claim.
- A managed PaaS box drawn inside a subnet or VPC — only its private endpoint belongs there.
- Colour as the only distinction between an administrative band and a traffic box — the shapes must differ (`band()` vs `zone()`), because greyscale still has to tell them apart.
- Leaving routing to draw.io (no `points`, no ports) on off-axis edges — the auto-router can enter a node from the side on a vertical path, or pick a different route after a small drag.
- Free text cells used as arrows or arrow labels for schematic connections — use `edge()` so the label travels with the edge. (Zone eyebrows and ghost numerals drawn with `d.text()` are not arrow labels, so they are fine.)
- Making a zone a draw.io container (`container=1`) or parenting nodes to it — it breaks the fixed z-order and containment-by-geometry.

## What draw.io cannot reproduce (accepted)
- **Letter-spacing.** Tracked caps (eyebrows, tags, arrow labels at 0.08–0.14em) render untracked.
- **Ghost step numerals (reproduced since 0.2).** The minimal example has faint 32px mono "01"/"02" numerals (ink@0.06, accent@0.10) inside the Cloudflare and Astro nodes, right-aligned, baseline near the node's bottom. Draw them with `d.text(80, 28, 56, 36, '01', size=32, bold=True, color='ink@0.06', align='right', parent=cf)` (and `(96, 28, 56, 36, '02', color='accent@0.10', parent=astro)` in the 160px Astro node). With `parent=`, x/y are **relative to the parent node**, not page coordinates. A colour with an opacity keeps the role hex and gets draw.io's `textOpacity`, which `check_drawio.py` accepts. The example predates 0.2 and adds `textOpacity` to the cell after it is written (the `ghost()` helper in `examples/src/architecture.py`).
- **Dot-grid background.** The original's 22px dot pattern is not drawn; the locked paper rect is plain. draw.io's own editor grid is not exported.
- **Hop placement** is decided by draw.io z-order, not by an explicit arc on a chosen path. Control it with creation order and `hop=False`.
- **Containment metadata** and its verifier (see Containment).

## Examples
- `examples/example-architecture.drawio` — minimal light (source `examples/src/architecture.py`)
- `examples/example-architecture-dark.drawio` — minimal dark (same source, `skin='dark'`)

Not yet ported (the originals live in the diagram-design skill under `assets/`): `example-architecture-full.html` (full editorial, use `d.card()` for the summary cards), `example-architecture-containment*.html` (nested admin/traffic scopes), `example-architecture-delta*.html`.
