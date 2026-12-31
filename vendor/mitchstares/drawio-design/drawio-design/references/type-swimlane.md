# Swimlane

**Best for:** cross-functional processes, RACI-style flows, vendor handoffs, multi-team shipping workflows.

**Not this type:** what the customer sees vs what stays hidden, on one shared stage grid → **Service blueprint** (`type-service-blueprint.md`). A blueprint has no arrows; stage order is the sequence.

In draw.io every process step is a real vertex (`d.node()`) and every arrow is a connected orthogonal edge (`d.edge()`) with explicit ports, so a reader can drag a step to another position and its arrows follow. Lane dividers, the actor column rule and the lane labels are plain geometry (`d.line()`, `d.text()`): they frame the steps but are not connected to them.

## Layout conventions
- Horizontal lanes (or vertical columns) — one per actor/team. Label each lane in the left margin (or top) with an `eyebrow`-role label: `d.text(..., role='eyebrow', color='muted', size=9)` at x=60, vertically centred in the lane.
- Lane dividers: 1px hairlines. The outer top and bottom rules are `ink@0.22`, the inner dividers `ink@0.10`, and the actor column rule (x=160, between the labels and the steps) is `ink@0.22`. All are `d.line(..., width=1)` on the default `zones` layer, so they sit behind edges and steps.
- Process steps are rectangles placed inside the lane of the actor performing them; arrows show flow. In the example, steps are 48px tall and 16px inside their 80px lane (`y = lane_top + 16`), 80–140px wide.
- Handoffs (arrows crossing lane boundaries) are the most important edges — consider coral on the handoff that introduces the most coupling or latency (`kind='accent', width=1.4`, label in `accent`).
- Don't force equal step count per lane; a lane with one step is fine.
- Leave ~80px at the top for `d.title(text, eyebrow='Swimlane · …')` and grow the canvas by the same amount (the 1000x480 original becomes 1000x560). Top-level vertices sit on the 4px grid.

```python
d = Diagram('swimlane', 1000, 560, skin=skin, profile='default')
d.title('Publishing an article', eyebrow='Swimlane · Diagram Design')
for ly in (160, 240, 320, 400, 480):                       # original 80..400, +80
    d.line(40, ly, 960, ly, color='ink@0.22' if ly in (160, 480) else 'ink@0.10', width=1)
d.line(160, 160, 160, 480, color='ink@0.22', width=1)      # actor column rule
d.text(60, 194, 96, 13, 'AUTHOR', role='eyebrow', color='muted', size=9)
draft = d.node('draft', 180, 176, 120, 48, 'Draft MDX', kind='backend', rx=6, name_color='ink')
deploy = d.node('deploy', 800, 416, 120, 48, 'Deploy', kind='focal', rx=6, name_color='ink')
```

### Steps
- Steps use `kind='backend'` (white fill, `paper-2` in dark, `ink` stroke). The one focal outcome is `kind='focal'` (`accent-tint` fill, `accent` stroke); keep its name `ink`, as the original does (`name_color='ink'`).
- The original names are 11px semibold with an 8px mono sublabel (`src/content/…`, `gh pr create`). The library node defaults are 12px and 9px, so restyle the vertex (`fontSize=11`, `spacingTop=10` puts the name baseline 22px into the box) and add the sublabel as a child text cell at the 36px baseline instead of passing `sub=` (the example's `label(..., parent=cid)` helper). The child cell moves with the step.

### Arrows and labels
- Within-lane arrows join right-middle to left-middle: `d.edge(a, b, exit=(1, 0.5), entry=(0, 0.5), hop=False)`.
- A cross-lane handoff that drops straight down joins bottom to top. When the target is not centred below the source, put the exit/entry port at the shared x as a fraction of the box width, so the edge stays one straight vertical: Approve → Build uses `exit=(40/140, 1), entry=(0.5, 0)`.
- A handoff that must turn once leaves the source's right edge and enters the target's top, with one explicit bend point: `d.edge(pr, review, 'Handoff', exit=(1, 0.5), entry=(20/140, 0), points=[(520, 200)])`. draw.io rounds the corner (the original's `Q` r=8 bend).
- A revision or rework loop is dashed `5 4` (`dashed='5 4'`); the legend sample uses `4 3`, as in the original.
- Arrow labels are mono caps (`arrow-label` role) on a mask, written by `d.edge(label=...)`. Place them beside the vertical segment with `label_offset` (the offset is from the edge midpoint): `(34, 0)` for REVISE, `(48, 0)` for DEPLOY TRIGGER, `(40, 25)` for HANDOFF on the turned edge.
- The library colours arrow labels `soft`; the original uses `muted`, and `accent` on the coral handoff. Restyle the edge `fontColor` (`d._font_color('muted' | 'accent')`). The REVISE label mask is `paper-2` in the original because it straddles the lane divider: restyle `labelBackgroundColor=d.skin.color('paper-2')[0]`.
- Pass the ids that `d.node()` returns to `d.edge()`. The library prefixes every id with the slug, so a bare `'draft'` leaves a dangling edge that draws nothing (and the checker still counts it as a connector).

```python
e = d.edge(approve, build, 'Deploy trigger', exit=(40 / 140, 1), entry=(0.5, 0), kind='accent', width=1.4,
           hop=False, label_offset=(48, 0))
restyle(d, e, 'edges', fontColor=d._font_color('accent'))
```

### Legend
Build it by hand at the original positions (the library legend spaces keys itself and uses 9px labels): an `ink@0.10` hairline (`d.line(..., width=0.8, layer='top')`), the `LEGEND` eyebrow, rect keys from `d.skin.treatment('backend' / 'focal')` (`d.shape(..., 16, 12, rx=2, layer='top')`), free-ended arrow samples `d.edge(None, None, src_point=..., dst_point=...)` for *Within-lane step*, *Revision loop* (dashed `4 3`) and *Critical handoff* (accent, 1.4), and 8.5px sans `muted` labels.

## Anti-patterns
- Lanes without labels.
- A step drawn across two lanes (pick one owner).
- Arrows that snake back and forth — reorder steps so the flow is mostly straight.
- Arrows drawn with `d.line()` between steps: they do not follow the boxes when dragged. Use `d.edge()` with node ids and explicit `exit`/`entry` ports.
- Lane backgrounds drawn as one draw.io container per lane with the steps as children: dragging a lane then drags its steps, but moving a step to another lane breaks the parenting. Keep lanes as plain rules unless the diagram is meant to be edited lane by lane.

## What draw.io cannot reproduce
- **Dotted paper.** The original's 22px dot pattern has no export-safe draw.io equivalent; the port uses plain paper (see primitives-core.md).
- **Letter-spacing.** Lane labels (`0.18em`), the legend title and arrow labels (`0.12em`) render untracked.
- **Key size.** Legend rect keys are 16x12 on the 4px grid instead of the original 14x10.
- **Baselines.** Text is placed by box, so names and sublabels sit within a pixel or two of the SVG baselines.
- **Arrowheads.** draw.io `block` markers at size 6 replace the 8x6 polygon markers.
- **Dark accent tint.** The dark focal fill uses the guide's `accent-tint` (`0.10`); the original dark example uses `0.08`.

## Examples
- `examples/example-swimlane.drawio` — minimal light
- `examples/example-swimlane-dark.drawio` — minimal dark
- `examples/src/swimlane.py` — the generator for both (`cd examples/src && python3 swimlane.py`)

The original HTML examples remain in the source skill: `assets/example-swimlane.html`, `assets/example-swimlane-dark.html` and `assets/example-swimlane-full.html` (full editorial, not yet ported; build its frame with `d.zone()` and its summary cards with `d.card()`).
