# Loop

**Best for:** reinforcing cycles, flywheels, feedback loops, and operating loops — anything where the last step feeds the first and a shared hub accumulates state. Use Loop when the reader must see both motions at once: work advances clockwise around the ring, while each pass writes durable state back to one common center.

Prefer **Flowchart** when the path ends, branches toward an outcome, or never truly returns to its first step. Prefer **Cycle** when the center does not accumulate shared state. The dashed write-back spokes are the defining signal here: remove them and the figure is only a circular process.

This type is **parametric**. The inputs in §1 determine station count, angles, edge intersections, connector ports and waypoints, and canvas bounds. Identical inputs should produce identical geometry.

In draw.io every station and the hub are real vertices (`d.node()`), and every ring arc and spoke is a **connected edge** (`d.edge(src, dst, ...)`), so the reader can select a station and its arrows stay attached. The ring arcs are curved edges whose waypoints are computed to follow the circle (§2.2); the spokes are straight connected edges aimed at the hub (§2.3).

---

## 1. Inputs — the parameter contract

```yaml
title: "The self-improving loop"
subtitle: "Every pass improves the shared operating record"

hub:                                  # exactly one
  name: "Shared memory"
  sublabel: "one record, every loop"

stations:                             # 5..8, clockwise from top
  - { name: "Capture",  sublabel: "signals in",       spoke_label: "SIGNALS" }
  - { name: "Research", sublabel: "evidence pulled" }
  - { name: "Decide",   sublabel: "human approves",   focal: true }
  - { name: "Act",      sublabel: "work ships",        spoke_label: "OUTCOMES" }
  - { name: "Measure",  sublabel: "outcomes logged" }
  - { name: "Learn",    sublabel: "playbook updated" }

station_w: 160
station_h: 64
hub_w: 200
hub_h: 104
radius: 240
margin: 64
dark: false
```

**Budget (hard):** **5–8 stations plus exactly one hub.** Above 8 stations, split the subject into an overview Loop and one or more detail diagrams. Exactly one hub — a loop with two hubs is two diagrams. At most one station may set `focal: true`; zero is allowed when no editorial gate deserves emphasis.

Station order is semantic. `stations[0]` is the top station, then entries proceed clockwise. The last station always connects back to station 0; if that return would be false, use a Flowchart instead.

In the port, `examples/src/loop.py` keeps these inputs as module constants (`STATIONS`, `SPOKES`, `CX`, `CY`, `R`, `SW`, `SH`) and one `build(skin)` function draws both skins.

---

## 2. Layout math — deterministic geometry

Page coordinates, positive y down (draw.io and SVG agree). Let the hub center be `C = (cx, cy)`, station count be `N`, station ring radius be `R`, station half-size be `a = station_w/2`, `b = station_h/2`, and hub half-size be `A = hub_w/2`, `B = hub_h/2`.

**Title band.** `d.title('…', eyebrow='Loop · Diagram Design')` occupies y=24..80. The canonical figure starts at y=68, so offset everything by `OY = 80` and grow the canvas from 1040×680 to **1040×760**. `cy = 340 + OY`.

### 2.1 Station centers

For zero-indexed station `k`:

```text
theta_k = -90deg + k * (360deg / N)
u_k     = (cos(theta_k), sin(theta_k))
P_k     = C + R * u_k

station_center_x(k) = cx + R * cos(theta_k)
station_center_y(k) = cy + R * sin(theta_k)
station_x(k)        = station_center_x(k) - station_w/2
station_y(k)        = station_center_y(k) - station_h/2
```

Thus station 0 sits at the top, and increasing `k` moves clockwise. Round station rectangles to the nearest 4px grid point after computing the ideal geometry (the checker requires top-level vertices on the 4px grid); preserve symmetry when rounding paired stations. The canonical six rects are `(440,68) (648,188) (648,428) (440,548) (232,428) (232,188)` before `OY`. Compute every ring intersection from the **rounded** rects, keeping three decimal places, so every arc stays on the same circle.

Station vertex (name is the vertex label, so it stays editable; the sublabel is a child cell that moves with the box):

```python
cid = d.node(sid, x, y + OY, 160, 64, name, kind='focal' if focal else 'backend',
             fill=None if focal else 'paper', stroke=None if focal else 'ink',
             name_color='accent' if focal else 'ink',
             name_top=17,                         # name baseline 28px below the box top
             stroke_width=1.2 if focal else 1)    # the original's focal stroke
d.text(8, 41, 144, 12, sub, role='sublabel', size=8, color='soft', align='center',
       id=f'{sid}-sub', parent=cid)
```

Pass `fill='paper'` explicitly: the `backend` treatment would otherwise turn a white fill into `paper-2` in dark, and the original's stations are plain `paper` in both skins. The original sublabel is 8px `soft` mono, one step smaller than the guide's 9px `sublabel` role, so it is drawn as a child `text()` rather than through `node(sub=…)`. The example predates 0.2 and sets `spacingTop` and `strokeWidth` with small `patch()` / `setkey()` helpers in `loop.py` that rewrite a style key on the cell just written; new diagrams should use `name_top=` and `stroke_width=`.

### 2.2 Solid ring-flow endpoints

Ring connectors travel from station `k` to station `j = (k + 1) mod N` along the station circle itself. Every segment uses the same center `C`, radius `R`, and clockwise direction. The station boxes interrupt the circle; connectors begin at the circle's clockwise exit from the source box and end at its counterclockwise entry into the destination box, so the arrow tip lands on the destination stroke.

Find the circle/rectangle intersections against all four edges of station `k`. For vertical edge `x = x_e`:

```text
y = cy +/- sqrt(R^2 - (x_e - cx)^2)
```

Keep only candidates whose `y` lies within the edge. For horizontal edge `y = y_e`:

```text
x = cx +/- sqrt(R^2 - (y_e - cy)^2)
```

Keep only candidates whose `x` lies within the edge. The two surviving points are classified by their normalized polar angles around `C`:

```text
q_entry(k) = circle/box intersection immediately before theta_k clockwise
q_exit(k)  = circle/box intersection immediately after  theta_k clockwise
```

**draw.io connector.** There is no circular-arc edge in draw.io. A `curved=1` edge draws `quadTo(p_i, mid(p_i, p_{i+1}))` through its waypoints, and the last piece as `quadTo(p_last, end)` (see type-nested.md). So place `n` waypoints on a slightly larger radius, `delta = span / n` apart in angle:

```text
a0    = polar angle of q_exit(k);   a1 = polar angle of q_entry(j)
span  = (a1 - a0) mod 2pi;          delta = span / n        # n = 3 in the example
rc    = R / cos(delta / 2)
w_i   = C + rc * (cos(a0 + (i + 0.5) delta), sin(a0 + (i + 0.5) delta)),  i = 0..n-1
```

Each waypoint is the tangent-intersection control point of one sub-arc, and the midpoint of two neighbouring waypoints lies exactly on the circle (`rc * cos(delta/2) = R`), as do both ends. The result is a chain of tangent quadratic pieces that tracks the true arc to well under a pixel, and the final control point gives the arrowhead the circle's tangent direction.

```python
d.edge(ids[sid], ids[tid], kind='default', width=1.2, curved=True, hop=False,
       exit=((q_exit[0] - x) / 160, (q_exit[1] - y) / 64),        # exact port on the source box
       entry=((q_entry[0] - tx) / 160, (q_entry[1] - ty) / 64),   # exact port on the target box
       points=arc_points(q_exit, q_entry), id=f'ring-{sid}')
```

**No marker-overhang correction.** The SVG pulls the path end back by `marker_overhang / R` because its marker's tip overhangs the path end by 1.2px. A draw.io `block` arrow puts its tip on the terminal point, so the entry port is `q_entry(j)` itself. The closing connector from station `N-1` to station 0 uses the identical formula.

Loop's circular ring arcs are a documented type-specific exception to the orthogonal-connector rule (primitives-core.md / SKILL.md §6 rule 1), following the same precedent as Medallion's promotion arcs. A Loop never mixes cubic, straight, or rounded-orthogonal segments into its ring: the six visible gaps must read as pieces of one continuous circle. Never let draw.io route a ring edge (no `edgeStyle`, always explicit waypoints).

### 2.3 Dashed write-back spoke endpoints

Each spoke runs inward from the station edge toward the hub. In geometry terms, using the ray/box intersection on the radial vector `u_k`:

```text
box_distance(v, half_w, half_h) = min(half_w / abs(v.x), half_h / abs(v.y))
                                        # ignore a term whose denominator is zero

d_station = box_distance(u_k, a, b)
d_hub     = box_distance(u_k, A, B)
marker_gap = 6                         # 4..8px; 6px canonical (the shipped example uses 8)

spoke_start(k) = P_k - d_station * u_k
hub_edge(k)    = C   + d_hub     * u_k
spoke_end(k)   = C   + (d_hub + marker_gap) * u_k
```

**draw.io connector.** Give the spoke a fixed `exit` port at `spoke_start(k)` on the station and leave the hub end **floating** (no `entry`). With no `edgeStyle` (`edge(straight=True)`) draw.io aims a floating end at the target's center, so the spoke is a true radius through `C`. `targetPerimeterSpacing` grows the hub rectangle, so the arrowhead stops short of the hub stroke instead of colliding with it. That growth is perpendicular to the hub side, while `marker_gap` is measured along the radius, so scale it by the radial direction's component normal to the side the spoke hits:

```text
hits a left/right side  (A/|u.x| < B/|u.y|):  spacing = marker_gap * |u.x|   (= |cos theta_k|)
hits the top/bottom     otherwise:            spacing = marker_gap * |u.y|   (= |sin theta_k|)
```

For six stations and `marker_gap = 8` that is 8 on the two vertical spokes and 4 on the four diagonals (a flat 8 would leave the diagonals 16px short). Here `sx, sy` and `x, y` are page coordinates, both already offset by `OY`:

```python
e = d.edge(ids[sid], hub, kind='soft', dashed='5 4', width=1, hop=False,
           exit=((sx - x) / 160, (sy - y) / 64), id=f'spoke-{sid}',
           straight=True,                     # ddio defaults to orthogonalEdgeStyle
           extra={'targetPerimeterSpacing': str(spoke_spacing(k))})
```

Without `straight=True` the diagonal spokes get routed as orthogonal elbows: that breaks the type. `straight=True` drops `edgeStyle` and marks the edge `ddStraight=1`, which the checker accepts as exempt from the orthogonal rule. The example predates 0.2 and patches `edgeStyle=none` and `targetPerimeterSpacing` into the style with `patch()`; the result draws the same. The canonical example starts the spokes at `(520,132) (672,252) (672,428) (520,548) (368,428) (368,252)` (before `OY`), i.e. on each station's inner edge 24px in from the inner corner, as the original does. The original's end points fit `C + (d_hub + 8) * u_k` (rounded to integers), so the port uses `marker_gap = 8`; every arrow tip lands within 2px of the original's.

Radial spokes are the type-specific exception to the general ban on slanted straight connectors; they must remain true radii, must not cross one another, and may touch only their source station and the hub.

Labels are optional when the station sublabel already names the write-back. When used, they follow the `arrow-label` role, stay to one side of the spoke, and receive an opaque `paper` mask with a visible 6–10px gap from the stroke. Label a curated subset rather than forcing six labels into the hub halo. They are free `text()` cells, not edge labels, because they sit beside the stroke rather than on it:

```python
d.text(532, 200 + OY, 48, 16, 'SIGNALS',  role='arrow-label', color='soft', align='center', mask=True, id='lbl-signals')
d.text(460, 464 + OY, 52, 16, 'OUTCOMES', role='arrow-label', color='soft', align='center', mask=True, id='lbl-outcomes')
```

### 2.4 Canvas sizing

The canvas must include the full station rectangles, outer ring curves, arrowheads, the title band and at least `margin` breathing room:

```text
left   <= cx - R - station_w/2 - margin
right  >= cx + R + station_w/2 + margin
top    <= cy - R - station_h/2 - margin      (below the title band, y >= ~80)
bottom >= cy + R + station_h/2 + margin

canvas_w = right - left
canvas_h = bottom - top + OY
```

Include the full circle extrema `cx +/- R`, `cy +/- R` plus station bounds and marker clearance when checking these limits. Never shrink the canvas until a station stroke, marker, or ring arc clips. For the six-station canonical example: canvas `1040×760` (the original's `1040×680` plus the 80px title band), `C=(520,420)`, `R=240`, station size `160×64`, and hub size `200×104`.

---

## 3. Visual grammar

| Element | Treatment | ddio |
|---|---|---|
| Station | Standard node: `paper` fill, `ink` stroke, `radius-md`; name in `node-name`, sublabel in `sublabel` (8px `soft`) | `node(..., kind='backend', fill='paper', stroke='ink')` + child `text(size=8, color='soft')` |
| Hub | The one dark element: `ink` fill, `paper` text; slightly larger than a station | `node('hub', ..., kind=None, fill='ink', stroke='none', name_color='paper', rx=8, name_top=34, extra={'fontSize': '16'})`; child sublabel `text(size=8, color='paper@0.72')` |
| Focal station | At most one: `accent-tint` fill, `accent` stroke (1.2); station name in `accent` | `node(..., kind='focal', name_color='accent', stroke_width=1.2)` |
| Ring flow | Circular arcs on the station circle, solid `muted` stroke 1.2, default arrowhead at the destination; clockwise only | connected `edge(curved=True, points=arc_points(...), exit=, entry=)` |
| Write-back spoke | Dashed `soft` stroke at reduced emphasis, dash `5 4`, width 1, `soft` arrowhead | connected `edge(kind='soft', dashed='5 4', width=1, exit=, straight=True)`, floating target, per-spoke `targetPerimeterSpacing` via `extra=` (§2.3) |
| Spoke label | `arrow-label` role, `soft`, uppercase, paper mask, 6–10px clear of the connector | `text(role='arrow-label', color='soft', mask=True)` |

The hub sublabel is `paper` at 72% opacity in the original. Pass `color='paper@0.72'`: ddio writes the role hex plus draw.io's `textOpacity=72`, which the checker accepts. The example predates 0.2 and patches `textOpacity=72` into the style by hand.

**Draw order.** ddio fixes z-order by layer: zones, then edges, then nodes, then top. Ring arcs and spokes land on `edges`, stations and the hub on `nodes` above them, spoke labels on `top`. That matches the original order (ring → spokes → labels → stations → hub → text) except that the spoke labels sit above the stations; they never overlap a station, so nothing changes visually. The nodes still mask any microscopic connector overshoot, while every intended endpoint lands on an edge.

The hub is not a seventh process step. It is accumulated state: memory, standards, evidence, policy, or a shared operating record. Keep its copy to one name plus one short sublabel.

---

## 4. Connector rules (mandatory)

The general connector rules (primitives-core.md) apply in full except for the two Loop-specific connector primitives: circular ring arcs (§2.2) and straight radial spokes (§2.3). Like Medallion's promotion arcs, these replace the orthogonal-routing rule for this diagram type:

- Ring arrows are same-radius circular arcs, solid, and clockwise. Every ring edge uses the §2.2 waypoint construction on the same `R`; arrow tips land on station edges (exact `exit`/`entry` ports) and no connector ends at a center point.
- Spokes are dashed and point inward. A solid spoke destroys the visual distinction between operating flow and write-back.
- Labels use opaque masks and maintain a visible 6–10px connector gap. Never place text on the stroke.
- No ring connector or spoke may overlap another connector. Ring paths remain outside the hub; spokes occupy distinct radial routes. Set `hop=False` on all of them: nothing crosses, and a stray jump arc would break the circle.
- When two spokes must leave the same station edge, fan their attach points by the primitives-core formula (`fx = k/(N+1)`) with at least 12px separation. The normal Loop has one spoke per station; use a second only when the semantics cannot be merged.
- If a ring route would cross the hub, increase `R` or split the diagram. Do not thread flow through shared state or substitute an orthogonal route.

---

## 5. Dark variant — token swap

Apply the style-guide inversion rule; do not invent a second palette. In the port this is one `build(skin)` function: `Diagram(..., skin='dark')` reads the dark column, and the same role names give the dark values.

| Role | Light | Dark |
|---|---|---|
| Canvas and station fill | `paper` | dark `paper` |
| Primary text and station stroke | `ink` | inverted `ink` |
| Hub fill / hub text | `ink` / `paper` | inverted `ink` / dark `paper` |
| Ring flow | `muted` | dark `muted` |
| Write-back spokes and labels | `soft` | dark `soft` |
| Focal fill / stroke | `accent-tint` / `accent` | dark `accent-tint` / brighter dark `accent` |
| Rule and dot grid | `rule` | inverted `rule` at the same opacity (dot grid not drawn in draw.io) |

The semantic relationship stays unchanged in dark mode: one `ink`-filled hub (light in the dark skin), one optional `accent` station, neutral solid ring arrows, and lighter dashed write-backs.

---

## 6. Reproducibility checklist

1. Station count is 5–8 and hub count is exactly one.
2. Station 0 is at `-90deg`; all others use equal `360/N` steps clockwise; rects on the 4px grid.
3. Every solid ring arrow connects adjacent stations as a connected `curved=1` edge whose waypoints follow §2.2 on the same `R`; the last returns to the first.
4. Every ring arrow's `exit` / `entry` port is the exact circle/box intersection on a station edge, not its center.
5. Every dashed spoke is a connected edge that exits a station's inner edge, is straight (`straight=True`, no `edgeStyle`; the example's `edgeStyle=none` draws the same), a floating hub end and a `targetPerimeterSpacing` scaled by §2.3 so the tip stops `marker_gap` along the radius before the hub stroke.
6. Ring connectors stay outside the hub; spokes do not cross or overlap.
7. At most one station uses `accent-tint` + `accent`; the hub alone uses the dark `ink` fill.
8. Spoke labels, if present, use `arrow-label`, an opaque mask, and a 6–10px gap.
9. The canvas includes the title band, station boxes, strokes, curves, markers, and margins without clipping.
10. `check_drawio.py --profile default` prints OK (the canonical example reports `7 boxes, 12 connectors` and no warnings).

---

## 7. Anti-patterns

| Anti-pattern | Why it fails / correction |
|---|---|
| Two hubs | Two accumulated states create two systems. Draw two diagrams. |
| Solid spokes | They look like primary flow and kill the dashed return signal. Use dashed `soft` write-backs. |
| Stations at uneven angles without reason | The ring stops reading as one operating cadence. Use equal `360/N` spacing unless a documented phase grouping requires a deliberate gap. |
| Mixed arc + orthogonal ring segments | The ring becomes a rounded rectangle. Every segment must be a circular arc of the same radius so the ring reads as one continuous circle. In draw.io: never leave a ring edge on ddio's default `orthogonalEdgeStyle`, and never a `curved=1` edge with hand-picked waypoints. |
| Spokes on the default orthogonal router | Diagonal spokes turn into elbows and stop reading as radii. Pass `straight=True`. |
| Ring arcs as free `path()` stencils | They look right but stay behind when a station is dragged. Use connected edges with exact ports. |
| Connectors crossing the hub | Flow becomes confused with state. Route the ring outside or enlarge the radius. |
| Accent on multiple stations | The editorial gate disappears. Keep one focal station at most. |
| More than 8 stations | Labels and spokes crowd the hub. Split into overview + detail. |
| A cycle that never actually returns | That is a Flowchart arranged in a circle. Use Flowchart and show the real endpoint. |

---

## 8. What draw.io cannot reproduce

- **True circular arcs.** draw.io has no arc connector. The §2.2 quadratic chain matches the circle to well under a pixel, but the waypoints are fixed page points: if a reader drags a station far, its two ring edges stay attached at the ports while their waypoints stay put, so the arc deforms until it is re-run from the script. Small nudges read fine. Spokes re-aim at the hub automatically.
- **Dot-grid background.** The original's 22px dot pattern (`url(#dots)` at 0.55 opacity) is not drawn; the locked paper rect is plain. draw.io's editor grid is not exported.
- **Letter-spacing.** The `arrow-label` tracking (0.06em) and the eyebrow tracking render untracked. Mask widths keep the original 48/52px rects, which leave a little extra paper either side.
- **Rounded label masks.** The original's spoke-label masks have `rx=4`; `text(mask=True)` paints a square-cornered background. Invisible on `paper`.
- **8px sublabels.** ddio's `sublabel` role is 9px; the original's 8px sublabels use `text(size=8)` children. (The example's `patch()` helper predates 0.2; its node `spacingTop`, hub `fontSize`, focal `strokeWidth`, hub-sublabel `textOpacity` and spoke `edgeStyle` / `targetPerimeterSpacing` patches are now `name_top=`, `extra=`, `stroke_width=`, `'paper@0.72'`, `straight=True` and `extra=`.)
- **Full editorial and terminal variants.** `example-loop-full.html` (loop plus three summary cards and colophon) and `example-loop-terminal.html` are not ported yet; the full variant can be built with `d.card()` under the figure.

---

## 9. Examples

- `examples/example-loop.drawio` — minimal light: six-station self-improving operating loop.
- `examples/example-loop-dark.drawio` — the same geometry under the dark token inversion.
- `examples/src/loop.py` — the generator for both (`cd examples/src && python3 loop.py`).

The original HTML examples remain in the source skill: `assets/example-loop.html`, `assets/example-loop-dark.html`, `assets/example-loop-full.html` (full editorial, not yet ported) and `assets/example-loop-terminal.html` (not yet ported).
