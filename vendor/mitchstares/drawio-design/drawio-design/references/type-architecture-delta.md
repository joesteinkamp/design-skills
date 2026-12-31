# Architecture delta

**Best for:** explaining a system migration, service extraction, infrastructure redesign, or integration change through two synchronized topology snapshots. Show which components and relationships survive, appear, disappear, change their properties, move, or reconnect.

**Not this type:**

- One system snapshot → **Architecture** (`type-architecture.md`).
- Attribute-only differences without a topology story → a **comparison table**. Two versions of a configuration do not need two node maps.
- Requests over time → **Sequence** (`type-sequence.md`); deployment phases → **Timeline** (`type-timeline.md`). A delta has exactly two states and does not establish migration order, downtime, or causality.
- Host/container placement in one environment → **Deployment** (`type-deployment.md`).

## Layout conventions

- **Three panels, one reading order: Before · Changes · After.** Both topology panels use the same width, height, and internal grid pitch. The center panel is a short change ledger, not a third topology. Name the two snapshots with meaningful versions or dates. Each panel gets a 14px semibold `ink` header and a 10px `muted` sans subline; `rule` hairlines (`d.line(..., color='rule')`) divide the panels.
- **Keep the mental map stable.** Start by copying the Before coordinates into After. Move a retained component only when its movement is part of the story and receives a `MOVED` entry. Do not independently run a layout algorithm on each panel, and do not let draw.io's auto-layout or router rearrange either panel.
- **Panel positions are not component positions.** draw.io has no `<g transform>` groups in a ddio page, so keep the same discipline in the script: hold each panel origin as a tuple (`BEFORE = (24, 96 + OY)`, `AFTER = (840, 96 + OY)`), write every component bound and bend point in **panel-local** coordinates, and add the origin once when calling `d.node()` / `d.edge(points=...)`. The two origins share one y-coordinate, with the ledger occupying the horizontal gap.
- **Shared grid:** 4px pitch. Every component's local x, y, width and height is a multiple of 4, and so is each panel origin, so page coordinates stay on the draw.io 4px grid (`gridSize="4"`) and pass the checker's grid rule. The shipped example uses two 336×480 panels on a 1200×760 canvas (the original 1200×680 viewBox plus 80px for the on-canvas title).
- **Budget:** at most **8 unique components**, **10 unique relationships**, and **8 ledger entries** across the complete comparison. A retained ID counts once, not once per snapshot. A component that is both changed and moved consumes two ledger entries. Split larger migrations into named subsystems or phases; never drop edges to fit. The checker counts drawn boxes, not unique IDs, so a delta at budget prints `WARN budget N labelled boxes`: the example shows 10 boxes for 6 unique components. That warning is expected for this type; check the unique counts by hand.
- **Connectors:** use Architecture's rounded orthogonal routing and port rules: real connected edges, `d.edge(src, dst, exit=(0.5, 1), entry=(0.5, 0), points=[...])`, with explicit bend points so routes never depend on draw.io's router. The example has no crossings and passes `hop=False`; where a crossing is unavoidable, keep `hop=True` on the less important edge so draw.io draws the small arc bridge (the original allows a small cubic crossing bridge). Edges are drawn below nodes automatically (ddio's z-order: zones, edges, nodes, top). A stable relationship may take a different route to meet a moved component without becoming `REWIRED`.
- **Nodes:** print the same stable ID in both states along with the human-readable name. Treat names, responsibilities, implementation versions, and protocols as semantic attributes; identities survive a rename when the underlying object survives. Card anatomy (144×64, rx 6): a 7.5px mono status line at the top (`= storefront · UNCHANGED`), the 12px semibold name, and a 9px mono sublabel carrying the signature-bearing attribute (`web:v1`, `/orders · v2`). All three are left-aligned 12px from the box edge.
- **Ledger:** one brief entry per `(object ID, change)` pair. Begin with the uppercase change word, name the object, and state the actual difference. Do not describe unchanged objects in the ledger. Each entry is a 9px mono index (`01`), an 8px mono `CHANGE · target` line, and a 12px `ink` sentence, with a 0.8 `rule` separator between entries; pitch 60px. Close with a `PRESERVED` eyebrow listing the unchanged objects. Break long sentences with explicit `\n` (never rely on wrapping; ddio writes `html=0`, `nowrap`).
- **Presentation:** a draw.io page is a fixed canvas, so the three-panel comparison is always exported whole. Do not shrink labels to fit a narrower page or stack the snapshots into separately scaled pictures; if a slide needs it smaller, scale the exported image.

## Change vocabulary and redundant encoding

Color is secondary. Every change is readable from text plus a shape or line treatment; unchanged objects remain quiet context. Use the existing skin tokens and reserve the accent for the editorial focus, rather than assigning five status colors.

| State | Meaning | Non-color treatment | ddio (the shipped example's choice) |
|---|---|---|---|
| `unchanged` | Same identity, semantics, position, and endpoints | Plain solid outline; no ledger entry | `node(..., kind='backend', stroke='muted')` |
| `added` / **ADDED** | Present only in After | `+` badge or plus-shaped marker; solid outline | example: `+` marker, plus a child rect inset 4px (`rx 4`, `muted`, width 0.8); added edges at width 2 |
| `removed` / **REMOVED** | Present only in Before | `−` badge and dashed outline/path | `−` marker, `dashed='4 4'` on the node and on its edges |
| `changed` / **CHANGED** | Retained object whose semantic signature differs | `Δ` badge or inset rule, plus an explicit old → new ledger description | example: `~` marker, `kind='focal'` (accent-tint fill, accent stroke) plus a child rect `(-0.5, 12, 3, 40)` filled `accent` |
| `moved` / **MOVED** | Retained component whose local x or y differs | Direction/position marker and a ledger entry naming the relocation | `↔` marker, dotted `dashed='1 4'` outline, plus a short `muted` sans note beside the card in both panels |
| `rewired` / **REWIRED** | Retained relationship whose ordered source/target IDs differ | Distinct dash treatment or endpoint marker, with old → new endpoints written in the ledger | `d.edge(..., dashed='8 3 2 3')` |

Do not use a missing After node to stand for a removal without a `REMOVED` entry. Do not substitute an `ADDED` edge for a `REWIRED` edge just to avoid explaining endpoint identity. A replacement component gets a new stable ID and separate removal/addition entries; its location alone cannot establish continuity.

The changed card is the diagram's focal element. With one changed component the accent outlines exactly two boxes (its Before and After copies), which is the checker's focal limit.

## Building it with ddio

```python
OY = 80
BEFORE, AFTER = (24, 96 + OY), (840, 96 + OY)
DASH = {'unchanged': None, 'changed': None, 'added': None, 'removed': '4 4', 'moved': '1 4'}
MARK = {'unchanged': '=', 'changed': '~', 'added': '+', 'removed': '−', 'moved': '↔'}

d = Diagram('architecture-delta', 1200, 760, skin=skin, profile='default')
d.title('Order fulfilment, before and after', eyebrow='Architecture delta · Diagram Design', x=24, y=20)

def component(snap, origin, oid, x, y, name, sub, status):
    ox, oy = origin
    changed = status == 'changed'
    cid = d.node(f'{snap}-{oid}', ox + x, oy + y, 144, 64, name, align='left',
                 kind='focal' if changed else 'backend', stroke='accent' if changed else 'muted',
                 dashed=DASH[status], stroke_width=1.2, pad=12, name_top=22)   # 12px inset, 36px name baseline
    d.text(12, 7.5, 128, 11, f'{MARK[status]} {oid} · {status.upper()}', role='eyebrow', size=7.5,
           color='muted', parent=cid, id=f'{cid}-status')
    d.text(12, 43, 128, 13, sub, role='sublabel', size=9, color='muted', parent=cid, id=f'{cid}-sub')
    if changed:   # child shapes: coordinates relative to the card, and they drag with it
        d.shape(f'{snap}-{oid}-inset', -0.5, 12, 3, 40, fill='accent', stroke='none', parent=cid,
                extra={'connectable': '0'})
    if status == 'added':
        d.shape(f'{snap}-{oid}-inner', 4, 4, 136, 56, fill='none', stroke='muted', stroke_width=0.8, rx=4, parent=cid,
                extra={'connectable': '0'})
    return cid

# relationship r3 (removed), bend points in panel-local units + origin
d.edge(legacy, worker, exit=(0.5, 1), entry=(0.5, 0), dashed='4 4', hop=False,
       points=[(24 + 168, 176 + 280), (24 + 80, 176 + 280)], id='before-r3')
```

- **Identity in draw.io.** Cell ids carry the snapshot and the stable object ID: `<slug>-before-api`, `<slug>-after-api`, `<slug>-before-r2`, `<slug>-after-r2`. Use the same object ID in both panels and never reuse a component ID for a relationship. The visible status line repeats the ID for readers.
- **Relationship labels** (`r1 · HTTPS`, `r4 · ADDED`) are case-sensitive, so new diagrams pass them as edge labels with `d.edge(..., label='r1 · HTTPS', label_color='muted', label_upper=False)`; the label then travels with its edge. The example predates 0.2 (when ddio always upper-cased mono edge labels) and draws them as free `d.text(..., role='arrow-label', size=8, color='muted', mask=True)` cells, whose 4px mask spacing matches the original's mask rect; right-align those that sit left of their path (`align='right'`). Free labels do not travel with their edge when a card is dragged; move them with it.
- **Legend** is hand-built. Since 0.2, `d.legend()` takes dict swatches (`{'stroke': 'muted', 'dashed': '4 4', 'w': 20, 'h': 16, 'rx': 3}`) that cover the plain outlined treatments, but not the inner rect, the inset rule, the `8 3 2 3` rewired arrow sample or the footnote row, so the example keeps the hand-built strip: 20×16 `rx 3` unfilled `muted` rects carrying each treatment (`dashed='4 4'`, `'1 4'`, an inner 12×8 rect, a 3px `line` inset rule), a `d.line(..., dashed='8 3 2 3', arrow=True)` sample for rewired, 11px `muted` labels prefixed with each marker glyph, a `rule` hairline above, and a 9px footnote row (`IDs persist across snapshots…` left, mono counts right).
- **Text by baseline.** The original places text by SVG baseline; a draw.io text cell is placed by its box. Since 0.2, `d.label(cx, baseline, value, role=..., size=..., align=..., w=...)` places text by its baseline. The example predates it: its `T(x, baseline, w, value, size)` helper uses `y = baseline - size`, `h = size + 4`.

## Metadata contract (original) and what carries over

The original HTML type defines a machine-checked contract: `data-diagram="architecture-delta"`, two `data-snapshot` groups with `data-grid` and a `translate()` origin, components and relationships with `data-object-id`, `data-status`, `data-signature`, `data-from` / `data-to`, and ledger `<text>` elements with `data-change` / `data-target`, all validated by `scripts/verify-architecture-delta.py`. That verifier reads HTML and does not run on `.drawio` files.

The semantic rules still bind the author, and you check them by hand (or by reading the cell ids) before publishing:

- IDs are case-sensitive, match `[A-Za-z][A-Za-z0-9_.:-]*`, and contain no whitespace. Each ID is unique within a snapshot.
- Component statuses are one lowercase state or the combination `changed moved`. `unchanged`, `added` and `removed` never combine with another token.
- An ID present only in Before is exactly `removed`; an ID present only in After is exactly `added`.
- A retained ID keeps its kind and the same status set in both snapshots.
- A retained object's semantic signature (the attributes you compare, such as `orders:v1` → `orders:v2`) differs **if and only if** it is `changed`. Signatures exclude ID, snapshot, status, coordinates, styles and endpoints; movement or a rewire alone must not change it. Show the signature-bearing attribute in the sublabel so the change is visible.
- Construct signatures deterministically from the semantic attributes you want to compare, such as `orders-api:v2;mode=enqueue` or `protocol=https;operation=create-order`. Include a changed display name if renaming is part of the story. Preserve attribute order and spelling when values are unchanged.
- A retained component's local `(x, y)` differs **if and only if** it is `moved`. A width/height change additionally requires `changed` and a changed signature. A changed signature alone does not require different bounds.
- Component bounds have nonnegative local position, positive size, sit on the pitch, and stay inside the panel's local grid; bend points stay inside it too. Each edge starts on its source's perimeter and ends on its target's (draw.io guarantees this for connected edges with ports).
- A retained relationship's ordered `(source, target)` pair differs **if and only if** it is `rewired`. In draw.io that pair is the edge's `source` / `target` cells, so a rewire is visible in the file itself. Its path may reroute while the pair stays the same.
- Relationship statuses are `unchanged`, `added`, `removed`, `changed`, `rewired`, or `changed rewired`; `moved` is for components only.
- The ledger is an exact set of `(target, change)` pairs implied by the statuses: no missing entries, duplicates, unknown targets, or entries for unchanged objects. Every diagram has at least one ledger entry, one component per snapshot, and one relationship.
- Every edge inside a panel is a relationship with a stable ID. Decorations (inset rules, inner frames) are child cells of their component, never free paths in the panel.

## Verification

```
cd examples/src && python3 architecture-delta.py
python3 <skill-dir>/scripts/check_drawio.py examples/example-architecture-delta.drawio --profile default
python3 <skill-dir>/scripts/export.py examples/example-architecture-delta.drawio /tmp/delta.png --scale 1
```

The checker must print `OK`. Expect one advisory `WARN budget … labelled boxes`, because retained components are drawn twice (see Budget). The checker is not a proof of the source system and knows nothing of the delta semantics: authors remain responsible for honest signatures, labels matching those signatures, readable shape/dash treatments, an accurate migration story, connector crossings, segment clearance, and ledger placement. Review the export at `--scale 3` too, because the dash treatments that carry the change vocabulary do not resolve at scale 1.

Then review the export: both panels on one baseline, retained boxes at identical local coordinates except the moved one, every ledger entry matching a visible treatment, and no label crossing a path.

## draw.io limits for this type

- **No custom data attributes through ddio.** draw.io can hold properties on `<object>` cells, and the checker reads such cells, but ddio writes plain `mxCell`s, so the original `data-*` contract and its verifier do not carry over. Identity lives in the cell ids and the visible status line.
- **No snapshot groups.** Panel origins are a script convention; in the editor the two panels are not grouped, so moving one panel means selecting its cells together.
- **Dash patterns scale with stroke width** in draw.io (`dashPattern` is multiplied by the stroke width: `4 4` at width 1.2 exports as `stroke-dasharray="4.8 4.8"`, and `8 3 2 3` as `9.6 3.6 2.4 3.6`), so dashes run 20% longer than the SVG. The treatments stay distinct; the 20px legend sample for rewired shows one dash before its arrowhead. Arrowheads on width-2 added edges also scale with the stroke, unlike the original's fixed 8×6 marker. The dotted `1 4` outline draws as short dashes with the default cap, not the original's round dots.
- **No letter-spacing.** The tracked uppercase status lines and ledger change words render untracked.
- **Card text inset and child decorations (solved in 0.2).** Use `node(..., stroke_width=1.2, pad=12, name_top=22)` for the original 12px inset, 36px name baseline and 1.2 stroke, and `shape(..., parent=cid)` for inset rules and inner frames. The example predates 0.2 and patches the style directly with `restyle()` and `child_rect()` helpers in `examples/src/architecture-delta.py` that reach into ddio internals (`_vertex`, `_paint`, `_ids`, `layers`); new diagrams should use the arguments.
- The original's mobile scroll region and scroll hint do not apply to a fixed draw.io page.

## Anti-patterns

- Two independently arranged snapshots that manufacture apparent movement (including running draw.io's Arrange › Layout on one panel).
- A center ledger that says only "updated" without naming the object and difference.
- Color-only statuses or a separate bright color for every kind of change.
- Unchanged node positions drifting to make room, with no `MOVED` entry.
- Semantic edits hidden behind an unchanged signature, or all signatures regenerated just because the snapshot changed.
- Redrawing an edge to a different component while keeping its endpoint metadata unchanged (in draw.io: reconnecting an edge's target without a `REWIRED` entry).
- Counting retained objects twice to justify dropping other objects from the comparison.
- Decorations drawn as free top-level shapes that stay behind when a card is dragged.
- Treating this comparison as an executable migration plan. Ordering, rollback, availability, and data consistency need their own explanation.

## Examples

- `examples/example-architecture-delta.drawio`: light order-fulfilment migration; all five component/relationship change kinds.
- `examples/example-architecture-delta-dark.drawio`: dark, identical IDs, topology, and coordinates.
- `examples/src/architecture-delta.py`: the script that builds both from one `build(skin)` function.

The original's full editorial variant (`assets/example-architecture-delta-full.html` in diagram-design) is not ported here.

The example retains the storefront and order store, changes the order API to enqueue work, removes the legacy dispatcher, adds a durable order queue, moves the fulfilment worker, and rewires order submission. Stable relationships follow the worker's new location while preserving their IDs and endpoint semantics.
