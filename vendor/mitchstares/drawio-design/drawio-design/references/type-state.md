# State Machine

**Best for:** finite state logic — order status, auth state, connection lifecycle, form wizard, job queue status — and the [`Lifecycle phase map`](semantic-patterns.md#9-lifecycle-phase-map) pattern when one subject's progress, waits, retries, cancellation, and outcomes are the story.

All snippets below use the ddio API (`scripts/ddio.py`, see [library.md](library.md)). `OY` is the vertical offset (80px) that leaves room for `d.title()` at the top of the canvas; grow the canvas height by the same amount.

## Routing distinctions

- Use **Sequence** for time-ordered messages between actors, including request/message lifecycles.
- Use ordinary **State Machine** for dense transition logic where events, guards, and legal transitions dominate.
- Use the **Lifecycle phase map** semantic pattern for one subject moving through 4–5 primary phases with separate wait/recovery and terminal-outcome bands.

## Layout conventions
- States are rounded rectangles (`rx=8`), labeled in the `node-name` role.
- **Start**: filled ink dot (`r=6`). **End**: ringed dot (outer `r=8` outline, inner filled `r=5`).
- Transitions: arrows labeled in the `arrow-label` role as `event [guard] / action` (omit sections you don't need).
- Self-loops curve above the state.
- Orient along the dominant flow direction (left→right or top→down); rearrange before crossing transitions.
- Coral on the state the reader should notice — typically the error state, or "happy completion".

### draw.io structure

`restyle`, `reparent`, `dot` and `label_at` are helpers defined in `examples/src/state.py` (and repeated in `state-lifecycle.py`), not library functions. The examples predate ddio 0.2, which replaces most uses of `restyle()` and `reparent()` with arguments (shown below). `label_at` is still needed; copy it into your script.

**States** are real `d.node()` vertices so every transition stays attached when a state is dragged. Ordinary states use `kind='backend'` (white fill, ink stroke; the library turns the white into `paper-2` in dark). The other treatments are state-specific: pass `kind=None` with explicit `fill` / `stroke`. Always `rx=8`:

| State | Light fill | Dark fill | Stroke |
|---|---|---|---|
| Ordinary | `kind='backend'` (white) | `paper-2`, via the treatment | `ink`, via the treatment |
| Focal (coral) | `'accent@0.08'` | `'accent@0.08'` | `'accent'` |
| Settled / archived | `'ink@0.05'` | `'ink@0.05'` | `'muted'` |
| Wait / recovery (lifecycle) | `'paper'` | `'paper'` | `'muted'`, `dashed='5 4'` |
| Terminal (lifecycle) | `'ink@0.04'` | `'ink@0.04'` | `'muted'` |
| Failed terminal (lifecycle) | `'ink@0.04'` | `'ink@0.04'` | `'muted'`, `dashed='3 3'`, `stroke_width=1.5` |

Do not use `kind='focal'` for the coral state: the state examples use `accent@0.08` in both skins, while the focal treatment's dark tint differs.

`node()` lays out its own name and sublabels from the role sizes (name 12px, sub 9px, centred as a block). The state examples fix baselines instead (state: 14px name at +48, subs at +64 / +82; lifecycle: 12px name at +31 on the primary rail or +43 on tagged states; 8px sub baseline +50 on the primary rail (19px below the name), +58 on tagged states (15px below)), so set the name with `node(name_top=..., extra={'fontSize': '14'})` (ddio 0.2) and add sublabels and the `STATE` tag as child `text()` cells. The examples predate 0.2 and set the same keys with `restyle()`, which edits the cell the library just wrote. draw.io sets a top-aligned label's baseline about 4px lower than an SVG baseline at `spacingTop + size`, so use `spacingTop = baseline - size - 4`. A sublabel child `text()` of height 12–13 has its baseline about 8–9px below its top, so put its `y` at `baseline - 8` (8px) or `baseline - 9` (9px):

```python
c = d.node('published', 560, 160 + OY, 160, 80, 'Published', kind=None,
           fill='accent@0.08', stroke='accent', rx=8,
           name_top=30, extra={'fontSize': '14'})        # name baseline at +48 (spacingTop = baseline - size - 4)
d.text(8, 55, 144, 13, 'live on site', role='sublabel', color='muted', align='center',
       parent=c, id='published-sub1')
hexv, a = d.skin.color('accent@0.50')                     # tag outline: ink@0.40 / accent@0.50 / muted@0.50
d.text(8, 8, 40, 12, 'STATE', role='eyebrow', size=7, color='accent', align='center',
       parent=c, id='published-tag',
       extra={'strokeColor': hexv, 'strokeOpacity': f'{round(a * 100)}', 'strokeWidth': '0.8',
              'rounded': '1', 'arcSize': '4', 'absoluteArcSize': '1'})
```

The tag's text colour follows the state's stroke (ink, accent or muted). The library's own `tag=` draws at (8, 6) with a 40% outline in the stroke colour (or in `tag_color=`); use it when that is close enough.

**Start and end markers.** A 12px dot centred on an arrow cannot sit on the 4px grid (centre 60 → x=54), and the checker fails off-grid top-level vertices. Put a 16px on-grid anchor vertex where the dot goes and make the dot its child with `shape(..., parent=anchor)` (ddio 0.2; coordinates relative to the anchor); the first transition attaches to the anchor. The end ring is 16px and already on grid; its inner dot is a child.

```python
start = d.shape('start', 52, 192 + OY, 16, 16, fill='none', stroke='none')      # anchor
d.shape('start-dot', 2, 2, 12, 12, shape='ellipse', fill='ink', stroke='none', parent=start)  # r=6, child
end = d.shape('end', 632, 432 + OY, 16, 16, shape='ellipse', fill='none', stroke='ink')  # r=8 ring
d.shape('end-dot', 3, 3, 10, 10, shape='ellipse', fill='ink', stroke='none', parent=end)      # r=5, child
```

The examples predate 0.2 and draw these with `dot()`, which is `d.shape(..., shape='ellipse')` followed by `reparent()` (see `examples/src/state.py`); `parent=` gives the same cell. A marker inside a state (the lifecycle's Sent ring icon) is a child of the state box the same way, which also keeps it out of the checker's focal count.

**Transitions.** "Curved arrows" in the original skill map to two draw.io forms:

- **Forward transitions** are connected orthogonal edges: `d.edge(src, dst, label, exit=..., entry=..., points=[...])`. Give explicit ports and bend points; compute each port as `((px - box_x) / box_w, (py - box_y) / box_h)` from the same coordinates as the bends so the port and the first bend stay collinear.
- **Back-transitions and self-loops** use `curved=True`. A back-transition counts as the "loop" case of library.md's rule that `curved=True` is only for loops and annotation leaders. draw.io treats the waypoints of a curved edge as **control points**, not pass-through points, so put them at the height the curve should peak at (the original cubic `C 420 96, 200 96` peaks at y=112, so the waypoints sit at y=112):

```python
d.edge(review, draft, 'reject · revise', exit=(0.5, 0), entry=(0.5, 0),
       points=[(420, 112 + OY), (200, 112 + OY)], curved=True, dashed=True,
       label_pos=lp, label_offset=off, hop=False)
```

Self-loop above a state: leave and return on the top edge, with the control points relative to the box. For a box at (bx, by) with width bw, use `exit=(0.35, 0)`, `entry=(0.65, 0)` and `points=[(bx + bw/2 - 24, by - 48), (bx + bw/2 + 24, by - 48)]`. Control points that are not centred on the box give a lopsided loop.

```python
bx, by, bw = 160, 120, 80
s = d.node('s', bx, by, bw, 60, 'Connected', kind='backend', rx=8)
d.edge(s, s, 'heartbeat', exit=(0.35, 0), entry=(0.65, 0),
       points=[(bx + bw / 2 - 24, by - 48), (bx + bw / 2 + 24, by - 48)],
       curved=True, hop=False, label_offset=(0, -10))
```

**Transition kinds.**

| Kind | ddio |
|---|---|
| Ordinary | `kind='default'`, `width=1.2` |
| Happy path / focal transition (one) | `kind='accent'`, `width=1.4` |
| Back-transition, retry, revise | `dashed=True` (`5 4`) |

**Labels.** `edge()` writes labels in `soft` at 8px on a paper mask; the state examples use `muted` (and `accent` on the accent transition), 8px in the state example and 7px in the lifecycle. Pass `label_color='muted'` (or `'accent'`), and `label_size=7` for the lifecycle (ddio 0.2). A translucent spec such as `'ink@0.40'` also works: it is written as the role hex plus `textOpacity`. The examples predate 0.2 and patch `fontColor` with `restyle(d, e, fontColor=d.skin.color('muted')[0])`. Place a label by its mask centre: the examples' `label_at(points, cx, cy)` helper returns the `label_pos` and `label_offset` that put the label centre at a given point. Horizontal labels sit 10–12px above the stroke (centre to stroke); labels on short vertical segments sit centred on the stroke, masked.

Give every transition `hop=False`: the originals draw plain crossings. Edges paint in creation order, each with its label mask, so a later edge strikes through an earlier label; add the edge whose label should stay clean last.

## Lifecycle phase map

- Three full-width bands: `WAIT / RECOVERY` (top), `PRIMARY PHASES` (middle, no band rect), `TERMINAL OUTCOMES` (bottom). The bands are unlabelled `d.zone()` rects (`fill='muted@0.035'` top / `'ink@0.035'` bottom in light, `'ink@0.035'` both in dark; stroke `ink@0.12`, dark `ink@0.14`). Their eyebrows are `d.text()` inside the band at x=40 in the `eyebrow` role at 8px, not on a border mask (which is what `zone(label=...)` draws).
- Primary phases sit on one rail; supporting states sit in the top band over the phase they leave from; terminal outcomes sit in the bottom band under the phase that reaches them.
- Supporting and terminal states carry a `WAIT` / `RECOVERY` / `TERMINAL` tag (child text at (10, 10), outline `muted@0.45`, dark `muted@0.50`). Terminal outcomes differ by text, shape and dash, not colour.
- The final success state is the coral focal and carries the end-ring icon; the accent transition into it is the only accent edge.
- Bends are square: two 10px jogs (ERROR, RETRY) cannot hold the library's r=8 rounding, so pass `rounded=False` on every transition (the example predates 0.2 and sets `rounded='0'` with `restyle()`).
- Grid: 150px boxes become 148px at the original x (Approval 334 → 336, Failed 674 → 676); routes keep the original coordinates.

## Anti-patterns
- More transitions than states × 2 → likely two state machines.
- "From any state" transitions drawn from every state — use a single annotation (`* → Error on timeout`) instead.
- Unlabeled transitions (the whole point is *what triggers this*).
- A transition label whose mask sits inside a state box: the box paints over it. The original `example-state.html` has this bug on `CREATE` (start → Draft), so the label never renders there. The port keeps the label and moves it out of the box (centred on the 68–120 segment, 10px above the stroke) instead of dropping it.

## What draw.io cannot reproduce
- **Cubic Béziers.** A curved edge is draw.io's smoothed polyline through control points, close to but not exactly the original cubic. The REJECT · REVISE arc has a slightly flatter crown.
- **Letter-spacing.** Tracked mono caps (tags, arrow labels, band eyebrows) render untracked.
- **Dot-grid paper texture.** No library support; omitted, as in the other ports.
- **Off-grid circles.** Handled with on-grid anchors (above), so a dot is a child of an invisible 16px vertex.

## Examples
- `examples/example-state.drawio` — minimal light (source `examples/src/state.py`)
- `examples/example-state-dark.drawio` — minimal dark (same source, `skin='dark'`)
- `examples/example-state-lifecycle.drawio` — lifecycle phase map, minimal light (source `examples/src/state-lifecycle.py`)
- `examples/example-state-lifecycle-dark.drawio` — lifecycle phase map, minimal dark (same source)

The original's `-full` editorial variants are not ported. Both lifecycle originals (light and dark) set `svg text { font-family: Geist }`, which overrides their mono attributes so their sublabels and arrow labels render in sans; the port uses the intended mono roles.
