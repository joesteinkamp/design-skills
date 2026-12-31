# Exploded axonometric

**Best for:** one object or system drawn in parallel projection with its parts pulled apart along one axis and labelled. A device teardown (what is inside a phone), an unboxing (lid, product, insert, box), assembly order, or the layers of a stack when the reader should see them as physical parts of one thing.

**Not this type:**

- Ordered abstraction levels with a note on each row → **layer stack** (`type-layers.md`). A layer stack is flat bands of text; an exploded view is the parts of one object. If nothing in the figure has a footprint or a thickness, use the layer stack.
- Components and the connections between them → **architecture** (`type-architecture.md`). An exploded view has no arrows; position along the axis is the only relationship.
- Containment without an order → **nested** (`type-nested.md`).
- Where software runs → **deployment** (`type-deployment.md`).
- One floor or site seen from above with what stands on it → **axonometric plan** (`type-axonometric-plan.md`). A plan has one plate and nothing explodes.

## How it is built in draw.io

ddio has no projection helpers, so every face is a `Diagram.path()` stencil computed in Python. The exploded kit lives in `examples/src/exploded.py` (it also builds the app-stack example) and reuses the `Axo` projection class from `examples/src/axonometric-plan.py`. The other four examples load the kit with `importlib` on the sibling file. To start a new exploded view, copy one of the example files: describe the object as data (`Figure`, `Part`, `Rect`), write one small detail function per part that needs top-face detail, and call `ex.draw(figure, skin)`.

| Kit piece | What it does |
|---|---|
| `Rect(x0, y0, x1, y1, r)` | A rounded-rectangle footprint in model units. `r = 0` box or slab, small `r` product corner, `r = w/2 = d/2` cylinder. `inset(m, r=None)` keeps the corner centres fixed. |
| `Part(key, name, sub, rect, t, kind, level, detail, over, grid)` | One part, listed bottom to top. `kind` is `slab` (default), `housing` (a container) or `grid` (many small pieces). Parts with the same `level` explode together. `detail(kit, part, z_top, focal)` paints top-face detail; `over=True` paints it after the part's outline strokes (chips and modules that stand on the face), otherwise before them (insets in the face). |
| `Figure(slug, title, parts, focus, gap_k, buttons, caption)` | The figure. `focus` is the key of the one focal part, `gap_k` the gap factor, `buttons` adds two side buttons to a housing, `caption` is the `(KEY, sentence)` pair under the figure. |
| `Kit.solid / finish / mini / chip` | A shaded prism (base silhouette plus face tints), its inner edge and silhouette strokes, a small inner solid with thin strokes, and a dark chip. |
| `Kit.fill(shape, colour)` / `Kit.stroke(shape, colour, width)` | One projected path as a ddio path cell (via `Axo.emit`: the cell snaps to the 4px grid and its local coordinates shift to match, so the stencil is never scaled). |
| `Kit.outline(rect, z)` / `Kit.prism(rect, z0, z1)` | Projected outlines; `prism` returns `top`, `left`, `right`, `sil`, `edge`, plus `poly`, `rx` and the label `anchor`. |
| `explode(parts, gap_k)` | Assigns `z` by level with the gap rule below. |

## Projection

2:1 dimetric. The ground axes run at 26.565 degrees, so every edge lands on whole pixels when model units are multiples of 4. World x runs right and down, y runs left and down, z runs up. Project every point with one function and never place a coordinate by hand:

```python
def iso(self, x, y, z):
    """Model point to page point. (ox, oy) is where model (0, 0, 0) lands."""
    return (self.ox + x - y, self.oy + (x + y) / 2 - z)
```

`oy` includes the 80px title offset (`TOP_PAD`), because the eyebrow and title sit on the canvas via `d.title()`.

A rounded-rectangle footprint of corner radius `r` projects to straight edges joined by quarter arcs of one ellipse with `rx = r * sqrt(2)` and `ry = r / sqrt(2)`. Use that one shape for everything. The kit writes the corners as `('A', rx, ry, 0, 0, sweep, x, y)` stencil arcs, which draw.io exports as real SVG arcs. Corner centres stay fixed when you inset an outline, so an inner rim is the same four centres at a smaller radius.

Faces are plain path cells with the projected points written in. There is no transform: draw.io's `rotation` style is not a shear, so content can never be laid flat on a face with a matrix. Everything that sits on a face (screens, wells, chips, lines of text glyphs) is itself a projected outline. Labels stay horizontal.

## Layout conventions

- **Parts:** 2 to 5, listed bottom to top. Each part is a rounded prism (`rect`, thickness `t`) plus at most two levels of detail on its top face, because the top face is the one the reader sees.
- **Explode axis:** Vertical by default. Parts move straight up, nothing rotates, and the bottom part stays at `z = 0`.
- **Levels:** Parts that sit side by side in the assembled object share a level and explode together (`level=1` on both). A phone's logic board and battery sit next to each other inside the housing, so they lift as one level instead of stacking two gaps apart.
- **Gap:** One gap between every pair of levels, `gap = max(k x top-face height, 3 x thickness of the thickest solid part)`, rounded up to a multiple of 4. `k = 0.5` is the floor; raise it to `0.75` when a tall part would hide the focal part below it. Top-face height is `(w + d) / 2` of the largest footprint. Containers (a housing, a box) do not count toward thickness.
- **Clearance:** If a leader would cross another part, or two labels would sit closer than 36px, raise the gap in steps of 4 until neither happens (`explode()` does this). Two parts on one level that collide cannot be fixed by the gap: move one of them in plan (`explode()` raises an error).
- **Paint order:** Bottom level first. Inside a level, parts farther back (smaller `x + y`) paint first. `draw()` does not sort within a level: it paints in list order, so the order only matters when two parts on one level overlap on screen (the unboxing lists the cable before the speaker, as the original does; they do not overlap). A container is split: its back half (silhouette, rim, cavity, floor) paints before the parts that sit inside it, and its outer walls and front rim paint after them, just before the top part. In draw.io z-order within the `nodes` layer is insertion order, so `draw()` emits cells in exactly this order.
- **Frame:** The canvas is 1000 wide. The object, a 64px leader run and a 240px label column are centred together; the figure height follows the exploded object plus a 40px top margin, plus 72px below for a caption (32 without one). The draw.io page is that height plus 80 for the title block. Nothing is clipped at the closed frame either, because the closed object fits inside the exploded one.

### Faces and lines

| Element | Light | Dark |
|---|---|---|
| Face base (opaque, under every face) | `#ffffff` | `paper-2` |
| Top face | base | base + `ink@0.10` |
| Left face (lit side) | base + `ink@0.07` | base |
| Right face (shade side) | base + `ink@0.15` | base + `paper@0.45` |
| Focal part, top / left / right | `accent@0.10` / `@0.20` / `@0.32` over base | `accent@0.18` top, neutral sides |
| Silhouette | `ink`, 1.2 | `ink`, 1.2 |
| Inner edges (top-front rim, front corner) | `ink@0.55`, 0.8 (focal `accent@0.70`) | `ink@0.45`, 0.8 (focal `accent@0.70`) |
| Detail lines on a face | `ink@0.55`, 0.6 to 0.8 | same |
| Trace lines | `ink@0.30`, 0.8, dashed `4 3` | `ink@0.30`, 0.8, dashed `4 3` |
| Container cavity / floor | `ink@0.10` / `ink@0.04` | `paper@0.55` / `paper@0.25` |
| Well (moulded recess, socket) | `ink@0.14` | `paper@0.40` |
| Screen / camera island | `ink` / `ink-strong` | `ink-strong` / `paper` |
| Chip top / side | `muted` / `ink` | `soft` / `paper` |

`skin_tones(skin)` in `exploded.py` holds this table as role specs. Light comes from the top left, so the left face is lighter than the right. Always shade: an outline-only box flips between two readings like a Necker cube. Faces are an opaque base cell plus an `ink` overlay cell (`fillOpacity`), never a translucent fill on its own, so parts behind never show through. Trace lines run straight up through the left and right extremes of the bottom part's outline to the underside of the top part; they are `d.line(..., layer='zones')`, so every part covers them.

Each solid part paints as path cells in this order: silhouette filled with the base, top / left / right tints, (detail when `over=False`), the inner edge stroke, the silhouette stroke, (detail when `over=True`).

### Labels

- One label per part, in one column to the right of the object. A label is the part name (16px, 600, `ink`, one or two words) above a technical sublabel (10px Geist Mono, `muted`).
- A horizontal leader (0.8, `ink@0.40`) runs from 6px right of a 2px dot on the part's right extreme, at mid-thickness, to 12px left of the column. Leaders never bend, never cross a part, and never cross each other.
- The focal part's dot, leader (`accent@0.60`) and sublabel take the accent. Its name stays `ink`.
- No numbered callouts and no legend. The label is on the part it names.
- In draw.io: the leader is `d.line()` and the dot a small circle path, both in the `top` layer; the name and sublabel are `d.text()` cells placed from the SVG baselines (`y = baseline - size`). Labels sit in `top` rather than inside each part group, which is safe because leaders never cross a part.

### Detail

Three levels at most: the form (the rounded prism), insets on its top face (a screen, a cell outline, a moulded well), and micro detail (chips, lenses, a logo mark). A part made of many identical pieces, such as keycaps or switches, is `kind='grid'`: it declares the envelope of its grid as its `rect` (which sets the label anchor and the gap) and its `grid(kit, part, focal)` function paints one small prism per piece, back to front, instead of the envelope. Clip any inset that could reach a face edge to that face. draw.io has no clip path, so clip it in geometry with `clip_polygon()` for fills and `clip_polyline()` for strokes, against the face outline sampled with `Kit.sample()`. Keep it 4 units or more inside the edge, and stop at three levels. No contact shadow: shadows are out in this skin. If the object needs grounding, the bottom part already provides it.

### Focal part

One part at most wears the accent, under the rule of 1 to 2 focal elements. The other parts stay neutral; do not fade them with opacity, because a translucent part shows the edges behind it.

The checker counts every accent-stroked path cell as a focal box, so a focal part warns `focal accent outlines N boxes` (8 for the speaker, its grille rings and top inset; 102 for 51 switches). That warning is expected here: it is still one focal part.

## What draw.io cannot reproduce

- **Clip paths.** The original clips a container's floor to its rim opening with `<clipPath>`. draw.io has none, so the kit clips in geometry: the floor fill is the floor outline clipped to the rim opening (Sutherland-Hodgman against the convex sampled rim), and the floor stroke keeps only the runs of the floor outline inside it (Cyrus-Beck). The clipped floor is a polyline sampled every 2 degrees rather than true arcs.
- **Letter-spacing.** The sublabels and caption key are untracked (the original tracks them 0.08em and 0.18em).
- **Motion.** The original's optional assembled-then-exploded reveal (`data-motion-item`, `--lift`) has no draw.io equivalent. Ship the exploded frame, which is also the original's static, print and export state. If motion matters, use the HTML original.
- **Metadata contract.** The original's `data-part`, `data-rect`, `data-z` attributes and `verify-exploded.py` have no counterpart; the model lives in the example's Python, and `explode()` enforces the gap and clearance rules at build time.
- **Grouping.** Each part is many path cells, not one draggable group. Moving a part in draw.io means selecting its cells; regenerate from the script instead of editing geometry by hand.

## Anti-patterns

- Hand-placed coordinates, or a draw.io `rotation` standing in for projected geometry.
- Outline-only parts with no face shading.
- Parts that rotate, slide sideways, or explode along two axes in one figure.
- Unequal gaps, or a gap shrunk to fit the canvas. Raise `k` or cut a part.
- Labels on the parts, angled with a face, or spread across two columns.
- Numbered callouts with a key underneath.
- More than one part in the accent, or the other parts faded to show which one matters.
- Blurred contact shadows, gradients on solid faces, or glow (draw.io's `shadow=1` included).
- An exploded view of something with no physical sense of parts. If the layers are just a list, use the layer stack.

## Examples

- `examples/example-exploded.drawio`, `-dark` (`examples/src/exploded.py`, which also holds the kit): app stack, three slabs, logic focal, with a caption
- `examples/example-exploded-phone.drawio`, `-dark` (`examples/src/exploded-phone.py`): phone teardown with a housing (side buttons), a shared board and battery level, and a display
- `examples/example-exploded-unboxing.drawio`, `-dark` (`examples/src/exploded-unboxing.py`): packaging with a telescoping lid, a product and cable on one level, an insert with matching wells, and a box
- `examples/example-exploded-ai-stack.drawio`, `-dark` (`examples/src/exploded-ai-stack.py`): an AI agent stack with a secrets vault, tools, skills as small cards on one layer, the agent harness around the model chip, and the interface, with a caption
- `examples/example-exploded-keyboard.drawio`, `-dark` (`examples/src/exploded-keyboard.py`): a mechanical keyboard with a case tray, PCB, plate, a grid of switches, and a grid of keycaps

Generate with `cd examples/src && python3 exploded-phone.py` (writes the light and dark files). The original's `-full` (editorial cards) and `-animated` variants are not ported.
