# Pyramid / Funnel

**Best for:** hierarchy of needs, prioritization ranks, value pyramids, conversion funnels, content importance stacks.

In draw.io each layer is one `path()` cell: a real trapezoid (or triangle at the apex) on the nodes layer. Its name and sublabel are child text cells (`text(..., parent=layer_id)`), so dragging a layer moves its labels. A pyramid has no boxes and no connectors, so the checker reports `0 boxes, 0 connectors`. That is expected.

## Two orientations — pick one
- **Pyramid** (point up) — narrow apex = most important / rarest / most valuable. Base is broadest / foundational.
- **Funnel** (point down) — narrow end = conversion (smallest group). Top is widest / audience.

Don't mix orientations on one diagram.

## Layout conventions
- 4–6 layers. Each layer is a trapezoid drawn with `path()` from 4 points in local coordinates (5 commands with the close). A true pyramid peak is a 3-point triangle with the same slope as the layers below it.

  ```python
  OY = 80                                  # title band; original SVG y + OY
  # (id, name, sub, note, note_x, top_y, top_half_w, bottom_half_w, focal)
  for key, name, sub, note, nx, ty, top_hw, bot_hw, focal in reversed(LAYERS):  # base first
      x, y, w, h = 500 - bot_hw, ty + OY, 2 * bot_hw, 128 if focal else 64
      inset = bot_hw - top_hw
      cmds = ([('M', w / 2, 0), ('L', w, h), ('L', 0, h), ('Z',)] if top_hw == 0 else
              [('M', inset, 0), ('L', w - inset, 0), ('L', w, h), ('L', 0, h), ('Z',)])
      lid = d.path(key, x, y, w, h, cmds,
                   fill=apex_fill if focal else layer_fill,
                   stroke='accent' if focal else 'rule', stroke_width=1)
  ```

  Keep `w` and `h` equal to the drawn extent: the stencil scales to its box. Put each layer's box corner on the 4px grid (centre the figure on an x that is a multiple of 4 and use even half-widths).
- Draw the base first and the apex last, so the focal hairline sits on top of the shared edge, as in the SVG.
- Consistent layer height (56–72px). The example uses 64px and a 64px half-width step, a shared 45° slope.
- Widths decrease linearly from base to apex (pyramid) or top to bottom (funnel). When showing real funnel data, widths must be honest (proportional to count/percentage). Compute half-widths from the data, never by eye.
- Each layer has:
  - **Name label** centered inside the trapezoid — `node-name` role, 12–14px 600, `'ink'`.
  - **Sublabel** below or beside the name — `sublabel` role, 9–10px, `'muted'`. The example puts it below, 16px under the name baseline.
  - Both are children of the layer. Child geometry is relative to the parent's top-left corner, so subtract the layer origin:

    ```python
    def label(d, cx, by, w, value, role, color, size, align='center', bold=None,
              italic=False, id=None, parent=None, ox=0, oy=0):
        """Text whose SVG baseline sits at page y=by; ox/oy = parent origin for child cells."""
        h = size + 4
        top = by - 0.35 * size - h / 2
        x = {'center': cx - w / 2, 'right': cx - w, 'left': cx}[align]
        return d.text(x - ox, top - oy, w, h, value, role=role, color=color, align=align,
                      size=size, bold=bold, italic=italic, id=id, parent=parent)

    nb = ty + OY + (96 if focal else 28)       # name baseline (apex: low in the triangle)
    label(d, 500, nb, 240, name, 'node-name', 'ink', 12, id=f'{key}-name', parent=lid, ox=x, oy=y)
    label(d, 500, nb + 16, 240, sub, 'sublabel', 'muted', 9, id=f'{key}-sub', parent=lid, ox=x, oy=y)
    ```

    In the apex triangle, put the labels in the lower third, where the triangle is wide enough to hold them.
  - **Side annotation** (right or left) — optional, a top-level mono `sublabel` with its baseline at the layer's mid-height, starting 16–28px right of the layer's bottom-right corner (so it stays clear of the slanted edge above it). The apex note sits beside the apex labels instead. `'soft'` in light, `'muted'` in dark; `'accent'` on the focal layer. For funnels: drop-off percentage here (`−40%`).
- Fill: subtle graded tints OR all `paper-2` with hairline dividers (cleaner). Pick one. The example uses `'paper-2'` in light and `'ink@0.04'` in dark (the original's `rgba(245,245,245,0.04)`).
- Stroke: 1px hairline between layers (`'rule'`); outer silhouette 1px muted or ink. Adjacent layers share an edge, so the divider is the two hairlines drawn on top of each other.
- **Coral on ONE layer only**: apex of pyramid, conversion layer of funnel, or critical bottleneck. Focal fill `'accent@0.08'` light / `'accent@0.10'` dark, stroke `'accent'`.
- Optional left-margin axis arrow + `eyebrow`-role label (`rarer ↑`, `drop-off ↓`). Build it as a plain `line()` shaft plus a separate `path()` triangle for the head, because the original head is darker than the shaft (`ink@0.45` vs `ink@0.30`) and `line(arrow=True)` paints both one colour:

  ```python
  d.line(100, 40 + OY, 100, 320 + OY, color='ink@0.30', width=1, id='axis')
  d.path('axis-head', 96, 28 + OY, 8, 12, [('M', 0, 12), ('L', 8, 12), ('L', 4, 0), ('Z',)],
         fill='ink@0.45', stroke='none')
  ```

  The label is a rotated `shape()` with a value. draw.io rotates about the box centre, so centre the unrotated box on the original rotation point and keep its x at 0 or more:

  ```python
  d.shape('axis-label', 0, 208 + OY, 160, 16, fill='none', stroke='none',
          value='RARER · FEWER · COMPOUNDS ↑', role='eyebrow', color='muted',
          extra={'rotation': '-90', 'fontSize': '8', 'fontStyle': '0'})
  ```
- Optional italic footnote under the figure: `node-name` role at 8.5px, `bold=False, italic=True`, `'muted'`, centred.
- Legend: the layer swatches are custom (focal tint + accent hairline; `paper-2` + `'ink@0.25'`), so build the strip by hand rather than with `d.legend()`: a `line(..., color='ink@0.10', width=0.8, layer='top')` rule, a `LEGEND` eyebrow, 16×12 `shape()` swatches on the top layer, and 8.5px `node-name` (not bold) labels in `'muted'`. An italic note can close the row.
- Title and eyebrow go on the canvas with `d.title(text, eyebrow='Pyramid · Diagram Design')`. Shift the whole figure down 80px and grow the canvas height to match (1000×500 → 1000×580).

## Anti-patterns
- 7+ layers (illegible — compress or split).
- Pyramid for non-hierarchical data (use a tree or bar chart).
- Dishonest widths (fake equal spacing when drops are unequal).
- Coral on the base layer (dilutes the "apex = rare" signal).
- Building layers from `node()` boxes or connecting them with edges. Stacking is the relationship; arrows between layers add noise.
- Top-level label cells for the layer name and sublabel. They then stay behind when someone drags a layer. Make them children of the layer.

## What draw.io cannot reproduce
- **Letter-spacing.** The tracked axis label (0.18em) and side notes (0.08em) render untracked, so the rotated axis label is shorter than the original.
- **The dotted paper background.** The SVG pattern fill (`url(#dots)`) has no draw.io equivalent on the page. The page uses plain paper.
- **Layers as editable polygons.** A `path()` stencil scales with its box but its points are not editable handles in draw.io. To change a layer's slope, regenerate from the script (or use draw.io's `trapezoid` shape by hand, which has only a symmetric `size` handle).
- **Full editorial cards.** The original `example-pyramid-full.html` adds HTML summary cards. They can be built with `d.card()` under the figure, but no draw.io port of the full variant exists yet.

## Examples
- `examples/example-pyramid.drawio` — minimal light
- `examples/example-pyramid-dark.drawio` — minimal dark
- `examples/src/pyramid.py` — the generator for both (`cd examples/src && python3 pyramid.py`)

The original HTML examples remain in the source skill: `assets/example-pyramid.html`, `assets/example-pyramid-dark.html` and `assets/example-pyramid-full.html` (full editorial, not yet ported).
