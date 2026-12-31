# Wardley Map

**Best for:** positioning the components of a value chain against how evolved (commoditised) each one is, so a reader can see what to build, what to buy, and what is about to move. A strategy artefact, not an architecture diagram — it says nothing about how components connect at runtime, only where each one sits on the genesis-to-commodity curve.

In draw.io every component is a real vertex (a dot) with its name as a **child** text cell, and every dependency link is a **connected edge** between two dots, so dragging a dot in draw.io carries its label and its links. Axes, band separators and band labels are plain `line()` / `text()` cells.

All coordinates below are the original SVG frame (`0 0 1000 460`). On a draw.io page the title and eyebrow sit on the canvas (`d.title()`), so shift every y down by `OY = 80` and grow the page to 1000 x 540.

## Layout conventions

- **Y axis — value chain.** `Visible to the user` at the top, down to `Invisible` at the bottom. Label the axis as stacked separate text cells flanking the axis endpoints — **never rotate a label** (no `rotation` / `horizontal=0` style, the draw.io equivalent of `writing-mode`). The example: `VISIBLE TO` / `THE USER` at baselines 44 / 56 and `INVISIBLE` at 352, right-aligned at x=112, `eyebrow` role 9px, `ink`. Axis line: `d.line(120, 60+OY, 120, 340+OY, color='ink@0.20', width=1)` (the guide's `rule-solid` role is a fixed silver; the example draws ink at 0.20, which also flips correctly in dark).
- **X axis — evolution.** Four bands separated by three vertical hairlines: `Genesis | Custom-built | Product | Commodity`. Separators: `d.line(x, 60+OY, x, 340+OY, color='ink@0.10', width=0.8, dashed='4 4')` at x = 320, 520, 720 (pass `'4 4'` explicitly; the `line()` default is `'4 3'`). Band labels sit along the bottom axis, centred in each band at baseline 356: `eyebrow` role 8px, uppercase, `muted`. Axis line `d.line(120, 340+OY, 920, 340+OY, color='ink@0.20', width=1)`.
- **Components** are a small circle `r=6`, filled `paper` with an `ink` 1px stroke. Label in the `node-name` role, 12px, weight 600 (`bold=True`), baseline 12px above the dot centre, centred. An optional `sublabel`-role 9px `muted` sublabel can sit under the dot for a technical qualifier — use sparingly. A label that would collide may sit beside the dot instead (the example's `Object storage` starts at `cx+16`, baseline `cy+4`).
- **Dependency links** are thin `muted` 0.8px straight lines from a component down to the component it depends on. **These are the one documented exemption from §6 rule 1 (mandatory orthogonal elbows) — dependency links only.** A component's y/x position on this map *is* the data; forcing it onto an axis to make an elbow route work would misplace it. No arrowhead — the line itself states the dependency. In draw.io they are still connected edges (see the element pattern): `d.edge(..., arrow=False, width=0.8, hop=False)`, post-processed to `edgeStyle=none`. `hop=False` matters: links cross near the LLM API dot, and the default 16px jump arc is an artefact the original doesn't have.
- **Movement** — a component that is evolving carries a short right-pointing arrow: `accent`, dashed `5 4`, 1.5px, block arrowhead, running from the dot's edge toward the next band: `d.edge(moving_dot, None, exit=(1, 0.5), dst_point=(504, 156+OY), kind='accent', dashed='5 4', width=1.5, hop=False)`. The arrow needs no on-arrow text label: the legend's "Evolving" swatch (accent dot + dashed accent arrow) already names what accent + dashes mean, and since arrows on this map can only ever point right (see Anti-patterns — a left-pointing movement arrow is a contradiction, not a design choice), the direction itself already says "toward commodity." A bare word like `COMMODITISING` restates what shape and color already signal — apply §1's remove test: can I remove this label, does color or shape already carry it? Here it does, so the label is the thing that goes, not its position.
  An on-arrow label is legitimate only when it qualifies something the arrow *can't* express on its own — a timeframe (`BY Q3`), a driver (`VENDOR LOCK-IN`) — never a restatement of direction. If you add one, use the edge's own `label=` (masked, `arrow-label` role 8px), with `label_offset` giving 6–10px clear of the stroke, same masking rule as any arrow label (§6 rule 2), and confirm there's runway for the mask first: the space directly around a component's dot is usually the most congested spot on the map, because that's also where its own dependency links fan out. Worked example (original frame; add 80 to every y on the page) — the moving component in `example-wardley` sits at `(420,156)` with links fanning to `(620,220)` and `(680,252)`; at the mandatory 6–10px gap band below the arrow (`y=164–176`), those two lines cross at `x=441.7–482.5` and `x=445–482.5` respectively — almost the full width of the arrow's own span (`x=428–504`), leaving no clear pocket wide enough for a label. Above the dot is no better: the component's own name label already occupies that band per the 12px-above-dot convention. Check both bands for interference before adding a movement label; if neither is clear, don't add one — the legend already covers it.
- **Focal rule:** the 2 accent elements on this type are the moving component's dot (`accent-tint` fill, `accent` 1.5px stroke) and its movement arrow — or two moving components sharing those 2 accent slots with no other accent anywhere else on the map.
- **Legend:** horizontal strip at the bottom, hairline separator above it, canvas extended ~60px — same as every other type. Build it by hand (see below), not with `d.legend()`, whose swatches are rectangles.

### draw.io element pattern

```python
import math
OY = 80

def label(d, x, by, w, value, role, color, size, align='left', bold=None, italic=False, id=None,
          parent=None, origin=(0, 0)):
    """Text whose SVG baseline is page y=by. With parent, origin = the parent's page (x, y)."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    bx = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(bx - origin[0], top - origin[1], w, h, value, role=role, color=color, align=align,
                  size=size, bold=bold, italic=italic, id=id, parent=parent)

def disc(d, id, cx, cy, r, fill, stroke, stroke_width=1, box=16):
    """Exact r-px circle centred on (cx, cy) inside a 16x16 box on the 4px grid."""
    x0, y0, c = cx - box // 2, cy - box // 2, box / 2
    cid = d.path(id, x0, y0, box, box,
                 [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)],
                 fill=fill, stroke=stroke, stroke_width=stroke_width)
    return cid, (x0, y0)            # use the RETURNED id (ddio prefixes the slug)

def rim_port(a, b, r=6, box=16):
    """Port (fx, fy) on the r=6 circle of a 16px dot centred at a, aimed at b."""
    th = math.atan2(b[1] - a[1], b[0] - a[0])
    return (round(0.5 + r * math.cos(th) / box, 4), round(0.5 + r * math.sin(th) / box, 4))

# Component: dot + child name label
did, org = disc(d, 'comp-chat', 620, 124 + OY, 6, 'paper', 'ink')
label(d, 620, 112 + OY, 60, 'Chat UI', 'node-name', 'ink', 12, align='center', bold=True,
      parent=did, origin=org)
# Moving component
oid, org = disc(d, 'comp-orch', 420, 156 + OY, 6, 'accent-tint', 'accent', stroke_width=1.5)

# Dependency link: connected, attached at the circle rim, then made straight
eid = d.edge(did, oid, arrow=False, width=0.8, hop=False,
             exit=rim_port((620, 204), (420, 236)), entry=rim_port((420, 236), (620, 204)))
for i, cell in enumerate(d.layers['edges']):
    if f'id="{eid}"' in cell:
        d.layers['edges'][i] = cell.replace('edgeStyle=orthogonalEdgeStyle', 'edgeStyle=none')

# Before returning: keep absolute dash lengths (draw.io multiplies dashPattern by strokeWidth)
for layer in d.layers.values():
    for i, cell in enumerate(layer):
        if 'dashed=1;' in cell:
            layer[i] = cell.replace('dashed=1;', 'dashed=1;fixDash=1;')
```

- **4px grid.** Component centres in the example are multiples of 4, so a 12x12 ellipse at `cx-6` would be off-grid. Draw the dot as a `path()` circle inside a 16x16 box at `cx-8` (on-grid); the circle stays exact. Child label cells are exempt.
- **Straight connected links.** `ddio.edge()` always writes `orthogonalEdgeStyle`, which would turn a diagonal into an L. Rewrite only the dependency-link cells to `edgeStyle=none` (a straight connected segment; the checker accepts any explicit `edgeStyle`), as `fishbone` does for its bones. Never use `d.line()` for links: the line would not follow a dragged dot.
- **Rim ports.** Without ports draw.io clips a floating link at the 16x16 box's rectangular perimeter, leaving a visible gap to the r=6 circle (larger on diagonals). Pin each end to the point on the circle rim towards the other dot (`rim_port`). Every link at a dot has its own direction, so no two links share a port (the checker fails shared ports). The original runs links to the dot centres and lets the dot cover them; the only visible difference is that links no longer show faintly through the 8% tint of the moving dot. Ports are fixed fractions of the box: when a reader drags a dot in draw.io its links stay attached, but their ends keep their old angle on the rim rather than re-aiming at the other dot.
- **The movement arrow** leaves the moving dot's box at `exit=(1, 0.5)`, which is x=428, exactly where the original starts it, and ends at a free point.

### Legend

- hairline `d.line(40, 396+OY, 960, 396+OY, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow 8px `muted`, baseline 412, x=40
- keys on the next row (centre y=428, labels 8.5px `node-name` weight 400 `muted` at baseline 432):
  - r=4 component dot: `d.shape(..., 44, 424+OY, 8, 8, shape='ellipse', fill='paper', stroke='ink', layer='top')`, text at x=64
  - dependency sample: `d.line(220, 428+OY, 248, 428+OY, color='muted', width=0.8, layer='top')`, text at x=256
  - evolving: an r=4 `accent-tint` / `accent` 1.5px dot at (404, 428) and a dashed `5 4` 1.5px accent line 416–440 (no arrowhead), text at x=448
- an italic 8.5px `muted` note at x=560: "One coral. Position along evolution is the signal — the arrow marks what's about to commoditise." On the checker's 0.60em width budget the note needs ~490px, which runs past a 1000px page from x=560, so the port breaks it after "signal —" into two lines (the original sets it on one).

## Complexity budget

| Limit | Rule |
|---|---|
| Max components | 9 |
| Max dependency links | 12 |
| Max movement arrows | 2 |
| Max accent elements | 2 |

The checker counts connected edges against 12, so the movement arrows count too: 9 in the example (8 links + 1 arrow).

## Anti-patterns

- **Treating the x axis as a maturity score.** Evolution is four qualitative bands (genesis / custom-built / product / commodity), not a 0–10 slider. Don't plot a component at "6.5" — place it in a band.
- **A component with no dependency link.** If nothing in the value chain depends on it and it depends on nothing, it isn't part of the chain — delete it or wire it in.
- **Arrows drawn right-to-left.** Evolution only moves toward commodity. A left-pointing movement arrow is a contradiction, not a design choice.
- **Using the map as an architecture diagram.** No request/response direction, no protocols, no runtime topology — that's the architecture type. This type answers "what's worth building vs. buying," not "how does traffic flow."
- **Numbering the y axis.** Value-chain visibility is ordinal (more visible to the user, less visible), not a quantity. Numeric ticks imply a measurement that doesn't exist.
- **More than 2 movement arrows.** Beyond that the map stops making a single point and turns into a forecast nobody can act on.
- **Rotated vertical axis text** (`rotation=-90` or `horizontal=0`, the draw.io form of `writing-mode`). Stack the words as separate horizontal text cells instead — see Layout conventions above.
- **Orthogonal dependency links.** Leaving `ddio.edge()`'s default elbow routing on a link draws an L-shaped path that implies a route the map doesn't have. Post-process links to `edgeStyle=none`.
- **Plain `line()` links.** They look right in the export but stay behind when a reader drags a dot in draw.io.

## Examples

- `examples/example-wardley.drawio` — minimal light. AI assistant product, agent orchestration commoditising toward Product. Source `examples/src/wardley.py`.
- `examples/example-wardley-dark.drawio` — minimal dark, same map, same `build(skin)` function.

The original's `example-wardley-full.html` (full editorial: framed container + 3 varied-width cards for the moving component, a genesis-stage build and the commodity base) is not ported yet.

## What draw.io cannot reproduce

- **Letter-spacing.** The original tracks the band labels (0.18em) and value-chain labels (0.14em); draw.io renders them untracked.
- **Weight 500.** The value-chain axis labels are weight 500 in the original; draw.io has only regular and bold, so they render regular.
- **Dot-grid background.** The original paints a 22px dot pattern at 0.55 opacity behind the map; ddio has no page pattern, so the port omits it.
- **Links to dot centres.** See Rim ports above: links stop at the rim of the moving dot instead of showing through its tint.
