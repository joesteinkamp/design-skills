# Core primitives in draw.io

The draw.io forms of diagram-design's SVG primitives. Build them with `scripts/ddio.py` (see [library.md](library.md)). The same rules apply, and the six connector rules are in SKILL.md §6.

## Background

The library adds a locked `paper` rect the size of the page, so exports keep the canvas margins and nobody drags the background by accident. The dotted-paper variant has no draw.io equivalent that survives export cleanly. Use plain paper. For an editorial hero, a draw.io page grid (`grid=1`) is a viewer aid only and does not export.

## Arrows

| Arrow | Call | When |
|---|---|---|
| Default | `d.edge(a, b)` (muted) | Internal, generic |
| Accent | `d.edge(a, b, kind='accent')` | Primary, headline path |
| Link | `d.edge(a, b, kind='link')` | HTTP/API calls, external systems |
| Dashed | `dashed=True` (`5 4`) or `dashed='4 3'` | Optional, passive, return, async |

Arrowheads are draw.io `block` markers at size 6. Edges sit behind nodes because the library writes all edges before all nodes.

### Exact routes

draw.io re-routes an orthogonal edge when someone moves a box, which is what makes the file editable. For the first render, give every bend as an explicit point so the route is the one you designed:

```python
d.edge(src, dst, points=[(700, 260)], exit=(1, 0.3125), entry=(0.5, 1))   # one bend: right, then up into the bottom
d.edge(src, dst, points=[(236, 76), (236, 144)], exit=(1, 0.5), entry=(0, 1/6))   # two bends
```

`exit` and `entry` are ports as fractions of the box (0..1). A connector leaves and enters perpendicular to the edge it touches, at least 8px from a corner.

### Crossings

`hop=True` (the default) sets `jumpStyle=arc;jumpSize=16`, so draw.io draws an arc where the edge crosses an earlier one. Set `hop=False` on the more important edge so only the less important one hops.

### Labels

Edge labels use the `arrow-label` role (mono caps in the default skin) with `labelBackgroundColor` set to `paper`: that is the mask. `label_pos` (-1..1) moves the label along the edge, and `label_offset=(dx, dy)` moves it off the stroke. Keep a visible 6-10px gap, and put labels beside vertical segments. Labels have 14 characters at most.

## Node box

`d.node(id, x, y, w, h, name, sub=..., kind=..., tag=...)` draws:
1. the box with the treatment's fill and stroke, at radius 6;
2. the name in `node-name`, as the box's own label, so it moves and edits with the box;
3. each sublabel line as a child text cell;
4. the type tag as a child rect at radius 2 (not a pill), with 7px mono text.

Draw.io has no mask under the box, because the fill is opaque or a tint over the locked paper. Edges never show through a filled box, because edges are drawn first.

## Arrow labels on free lines

Sequence messages and legend samples are free edges: `d.edge(None, None, label, src_point=(x1, y), dst_point=(x2, y))`.

## Legend

`d.legend([(swatch, text), ...], y=...)`: a hairline, a `LEGEND` eyebrow, and a horizontal row of swatches. It is never inside the diagram area. Add about 60px of canvas for it.

## Zones and bands

`d.zone(...)` draws a container behind edges and nodes, with an uppercase eyebrow label on a paper mask across its top border. Leave 16px or more between the label and the first node. `d.band(...)` draws a full-width administrative band with a header strip, for architecture containment. A draw.io zone is a plain rect, not a container, so moving a zone does not move its nodes. Select them together to move a group.

## Accessibility

There is no `<title>`/`<desc>` contract in draw.io. The page name states the subject, and alt text travels with each exported image (see SKILL.md §12).
