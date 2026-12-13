# Axonometric plan

**Best for:** one floor or one site seen from above at an angle, with what stands on it. An office floor with its rooms and furniture, a campus with its buildings and roads, a warehouse with its zones, a store layout. Use it when the reader needs to see rooms or buildings in relation to each other and how they are used, in a single view.

**Not this type:**

- Parts of one object pulled apart along an axis → **exploded axonometric** (`type-exploded.md`). A plan has one plate and nothing explodes.
- Containment without geography → **nested** (`type-nested.md`).
- Where software runs → **deployment** (`type-deployment.md`).
- A list of rooms and capacities → a table.

## How it is built in draw.io

ddio has no projection helpers, so every face is a `Diagram.path()` stencil computed in Python. The kit lives in `examples/src/axonometric-plan.py` and the other three examples load it (`importlib` on the sibling file). Copy that file to start a new plan: describe the plan as data (`Plan`, `Box`, `Room`, `Rect`) and call `draw(plan, skin, slug)`.

| Kit piece | What it does |
|---|---|
| `Rect(x0, y0, x1, y1, r)` | A rounded-rectangle footprint in plan units. `r = 0` box, `r = w/2` cylinder. |
| `Box(rect, h, kind, focal, inset_top, name, sub, tag_at)` | A prism standing on the plate. `kind` is `wall`, `furniture`, `building`, `tree`, `rack`. |
| `Room(name, sub, rect, tag_at, focal)` | A named floor area. Only its tag and (if focal) its floor tint are drawn. |
| `Plan(slug, title, plate, plate_t, boxes, rooms, flats, lines, caption)` | The figure. `flats` are floor marks, `lines` dashed centre lines, `caption` the `(KEY, sentence)` pair under the figure. |
| `hwall(y, *spans)`, `vwall(x, *spans)` | Wall runs 6 units thick and 22 high; the gaps between spans are doors. |
| `Axo.emit(shape, fill, stroke, sw, layer)` | One projected path as a ddio path cell. The cell's x, y snap down to the 4px grid and the local coordinates shift to match, so the stencil is never scaled. Arc samples are included so the box covers the corner bulge. |
| `depth_sort(boxes, z)` | The topological back-to-front order (below). |

## Projection

The same 2:1 dimetric projection as the exploded axonometric, from one function:

```python
def iso(self, x, y, z):
    """Model point to page point. (ox, oy) is where model (0, 0, 0) lands."""
    return (self.ox + x - y, self.oy + (x + y) / 2 - z)
```

`oy` includes the 80px title offset (`TOP_PAD`), because the eyebrow and title sit on the canvas via `d.title()`.

Every element is a rounded prism standing on the plate: `r = 0` for walls, furniture and buildings, `r = w / 2` for a tree canopy, a round table or a queue post. A rounded footprint projects to straight edges joined by quarter arcs of one ellipse (`rx = r·√2`, `ry = r/√2`); the kit writes them as `('A', rx, ry, 0, 0, sweep, x, y)` stencil arcs, which draw.io exports as real SVG arcs.

Each box paints as five to seven path cells in the `nodes` layer, in this order (the same as the original `<g data-box>`):

1. silhouette filled with the base (`#ffffff` light, `paper-2` dark),
2. face tints: top / left / right (light `none` / `ink@0.07` / `ink@0.15`; dark `ink@0.10` / `none` / `paper@0.45`),
3. the optional inset top outline (`inset_top=True`, 3 units in, `inner` at 0.6),
4. the inner top-front edge (`ink@0.55` light, `ink@0.45` dark, 0.8),
5. the silhouette outline in `ink` (1.0 for walls and buildings, 0.8 for furniture and racks, 1.2 for the plate).

A focal box swaps the tints for `accent@0.10 / 0.20 / 0.32` (dark `accent@0.18 / none / paper@0.45`), its outline for `accent` and its inner edge for `accent@0.70`.

## Layout conventions

- **Plate:** One floor slab (6 units) or one site (8 units, small corner radius). Everything stands on it, and nothing extends past its edge. In draw.io the plate, flat marks, centre lines and the focal floor tint go in the `zones` layer, so they always paint under the boxes.
- **Walls:** 6 units thick and cut at desk height, about 22 units, so no wall hides a room. Doors are gaps in a wall. Walls meet without overlapping: run one wall through a junction and stop the other at its face.
- **Furniture and buildings:** Boxes on the plate with the house face shading above. Heights are to scale with each other. Two footprints never overlap.
- **Flat marks:** Roads, paths, docks and floor tints sit on the plate's top face as flat fills (`ink@0.07`) with no thickness: `ax.emit(ax.outline(rect, top), fill='ink@0.07', layer='zones')`. A dashed centre line may mark a road: `d.line(..., color='ink@0.25', width=0.8, dashed='6 5', layer='zones')`.
- **Racks:** Tall shelving is a box of kind `rack` with the house shading, a shelf line every 14 units, and an upright every 30 (stroke-only path cells, `inner` at 0.6). Run rack rows along x so the reader sees the lit face and the aisles between rows.
- **Trees:** A canopy cylinder 8 units up on a short trunk (`ink` light, `paper` dark), canopy right face `ink@0.12`, canopy top in `rule-solid` light or `soft` dark, outline `ink` at 0.6. Trees are planting, so keep them small and off every footprint.
- **Paint order:** The plate first, then flat marks, then every box back to front. Sort with a topological order: box A paints before box B when A lies entirely behind B (`A.x1 <= B.x0` or `A.y1 <= B.y0`) and their screen outlines overlap. A plain `x + y` sort fails on long walls. In draw.io, z-order within the `nodes` layer is insertion order, so `draw()` emits boxes in `depth_sort` order.
- **Frame:** The canvas is 1000 wide and the plate is centred (`ox` rounded to 4). The figure height follows the plate and its tallest box plus a 48px top margin, plus 72px below for the caption (32 without one). The draw.io page is that height plus 80 for the title block.

### Tags

- Rooms and buildings are named by a horizontal tag: the name in the `node-name` role (600, 12px) above a sublabel in the `sublabel` role at 8px, on an opaque base-colour backing (`#ffffff` light, `paper-2` dark) with a `rule` hairline (0.8), 32px tall, `rx=2`, width rounded up to a multiple of 4. In ddio: `d.shape(None, x, y, bw, 32, fill=base, stroke='rule', rx=2, stroke_width=0.8, layer='top')` plus two `d.text()` cells (name in a 14px box at `y+4`, sub in a 10px box at `y+20`, both centred).
- A room's tag sits on open floor inside the room. A building's tag sits on its roof. Tags go in the `top` layer, so walls never cut them.
- The backing snaps to the 4px grid, so it can sit up to 2px from the projected point.
- Tags never overlap each other. Move a tag to open floor before you shorten its name.
- One or two words per name. No leader lines and no numbered key.

### Focal element

One room or one building wears the accent. A focal room gets an `accent@0.12` tint on its floor and an accent tag (accent stroke, name and sub); a focal building gets the accent face ramp and an accent tag. Furniture inside a focal room stays neutral, so the accent marks one thing.

The checker counts every accent-stroked cell, so a focal building (silhouette, inner edge, inset top and tag backing) prints `WARN focal accent outlines 4 boxes`. All four cells belong to one building; the warning is expected for this type.

### Caption

Under the figure, left-aligned with the plate's left extreme: the key (`FOCAL ROOM`, `FOCAL BUILDING`, `FOCAL ZONE`) as an `eyebrow` text at 8px, weight 400, `muted`; the sentence 120px to the right in sans italic 8.5px, `muted`. The SVG baseline is 28px above the figure's bottom; the text box top is the baseline minus the font size.

## Optional motion

The original reveals a phased site (or a floor zone by zone) with the pinned motion controller. draw.io has no reveal motion, so the ports show only the finished, static plan. If phases matter, put them in the tag sublabel (as the campus does with `phase 1`..`phase 3`) or make one draw.io page per phase.

## Metadata contract

The original's `data-axo-plan`, `data-plate`, `data-box`, `data-room` and `data-role="tag"` attributes, and the verifier that reprojects them, have no draw.io equivalent. The plan data (`Plan`/`Box`/`Room` in the example script) is the source of truth. Regenerate from it and run `check_drawio.py`; do not hand-edit faces in draw.io and then regenerate over them.

## Anti-patterns

- Full-height walls that hide the rooms behind them.
- Boxes that overlap on the plate, or a box hanging past the plate edge.
- Painting by `x + y` alone, which draws long walls over the furniture in front of them.
- Tags tilted onto the floor plane, tags that overlap, or a numbered key under the figure.
- Accent on the focal room and on its furniture as well.
- Gradients, shadows, or glow on the plate or the boxes (keep `shadow=0`; never set `gradientColor`).

## What draw.io cannot reproduce

- **Letter-spacing:** the eyebrow, caption key and tag sublabels render untracked. Tag widths still use the original's tracked budget, so tags keep their size.
- **One group per box:** each box is five to seven separate path cells. To move a desk in draw.io, drag-select its cells (or select them and group with Ctrl+G); moving one face alone breaks the solid. Boxes are illustration marks, not connected vertices, so there are no edges to keep attached.
- **Motion:** no phase reveal (see above).
- **Round line joins:** stencil outlines use draw.io's default join; at these stroke widths the difference is not visible.

## Examples

- `examples/example-axonometric-plan.drawio`, `-dark.drawio`: office floor (`examples/src/axonometric-plan.py`, which also holds the kit)
- `examples/example-axonometric-plan-campus.drawio`, `-dark.drawio`: campus site plan with roads, trees, and buildings tagged by phase (`examples/src/axonometric-plan-campus.py`)
- `examples/example-axonometric-plan-coffee-shop.drawio`, `-dark.drawio`: a coffee shop with an entrance and queue posts, an espresso bar, round tables, a kitchen, and a restroom (`examples/src/axonometric-plan-coffee-shop.py`)
- `examples/example-axonometric-plan-warehouse.drawio`, `-dark.drawio`: a fulfillment floor with dock doors, tall storage racks, a pick zone, packing stations, and shipping docks (`examples/src/axonometric-plan-warehouse.py`)

The full-editorial (`-full`) and animated originals are not ported.

Generate with `cd examples/src && python3 <name>.py`, then check with `python3 <skill-dir>/scripts/check_drawio.py examples/example-<name>.drawio --profile default`.
