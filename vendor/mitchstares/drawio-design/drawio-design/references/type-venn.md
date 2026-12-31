# Venn / Set Overlap

**Best for:** intersection of concepts/domains, shared attributes between categories, "where A meets B", ikigai-style frames (desirable × feasible × viable).

In draw.io each set is a real ellipse vertex and the focal intersection is an arc-bounded `path()`. A Venn has no boxes and no connectors, so the checker reports `0 boxes, 0 connectors`. That is expected.

## Layout conventions
- **Prefer 2 or 3 circles.** Avoid 4+ (unreadable — use a matrix instead).
- Circle stroke: 1px hairline, colour per set (ink, muted, soft).
- Circle fill: very low-opacity tint — `ink@0.04` for the ink set, `muted@0.05` / `soft@0.05` for the others. Tints compound naturally in overlap regions (draw.io `fillOpacity` stacks the same way SVG rgba does).
- Radii: equal when sets are comparable in size; proportional when sets are meaningfully different. Don't fake equal sizes for aesthetics.
- **Set labels** placed outside the circle, NEVER crossing the stroke. `node-name` role 12–14px 600 for the set name, optional `sublabel` role 9px. (The light example places them inside each circle's own non-overlapping lobe instead, which also keeps them off the strokes.)
- **Intersection labels** placed inside the overlap region, `node-name` role 12px 600, centered. For small overlaps, use a leader line to a label in clear space.
- **Coral accent** on the ONE focal intersection — the "sweet spot". Either an `accent` label stroke OR an `accent@0.10` fill tint bounded to the region (in draw.io, an arc-bounded `path()`, see below, replacing the SVG clipPath). The dark example uses `accent@0.14` plus an accent label; the light example fills the region solid `ink` with `paper` text.
- Circle centres and radii divisible by 4.

## Building it in draw.io

Circles are real ellipse vertices, so a reader can drag a set and its tint together:

```python
R = 140
for name, color, tint in (('desirable', 'ink', 'ink@0.04'), ('feasible', 'muted', 'muted@0.05'),
                          ('viable', 'soft', 'soft@0.05')):
    cx, cy = CIRCLES[name]
    d.shape(name, cx - R, cy - R + oy, 2 * R, 2 * R, shape='ellipse', fill=tint, stroke=color)
```

**Focal region (replaces the SVG chained `clipPath`).** draw.io has no clipping, so the overlap region is drawn as its own `path()` bounded by circle arcs. Compute the pairwise intersection points of the circles (keep the one that lies inside the third circle), then trace the region with one minor arc (`large=0`) per side. Arc commands follow plain SVG semantics: trace the region anticlockwise on screen and every convex side takes `sweep=0`; trace it clockwise and they take `sweep=1`. Getting this wrong draws the concave curved triangle instead. Each side lies on the circle opposite it:

```python
cmds = [('M', *top), ('A', R, R, 0, 0, 0, *lower_left),    # left side: arc of the right circle
        ('A', R, R, 0, 0, 0, *lower_right),                 # bottom: arc of the top circle
        ('A', R, R, 0, 0, 0, *top), ('Z',)]                 # right side: arc of the left circle
d.path('sweet-spot', x0, y0, w, h, cmds, fill='ink', stroke='none')        # or 'accent@0.14'
```

Snap the path box (`x0, y0` floored, `w, h` via `snap()`) to the 4px grid and give the commands in local coordinates relative to that box; the stencil is declared at the box size, so the extra margin does not distort it. A two-circle lens is the same with two arcs. `examples/src/venn.py` has a `_meet()` helper that does the intersection maths.

Draw order: circles first, then the focal path (both in the `nodes` layer, insertion order), then labels (`text()` lands in `top`). The solid focal fill therefore sits over the circle tints but under its own label, as in the original.

**Labels** are free `text()` cells placed by the SVG anchor and baseline: `y = baseline - fs`, `h = fs + 4`, width from `text_width()`, and `align='center' | 'left' | 'right'` for `text-anchor` middle/start/end. White-on-ink focal text uses the `paper` role; a 75 % paper sublabel composited over ink is close to `rule-solid` (draw.io text is never translucent, so pick the composited role).

**Legend with ring swatches.** `legend()` only draws box and arrow swatches, so a Venn legend is built by hand after its pattern: a `ink@0.10` 0.8px `line()`, a `LEGEND` eyebrow, and 12x12 unfilled `ellipse` shapes (`stroke='accent', stroke_width=1.2` for the focal ring, `'muted'` for the rest) with 8.5px `node-name` (not bold) labels, plus an optional italic note.

## Anti-patterns
- Unlabeled regions — reader can't tell which set is which.
- Circles that don't overlap when overlap is the point.
- Equal-sized circles when sets are obviously different (dishonest).
- Coral on multiple overlap regions (focal signal dies).
- Labels sitting on top of circle strokes (illegible).
- 4+ circles where 2–3 would do.
- Building the focal region by stacking opaque circles or relying on draw.io's blending — it will not isolate the intersection. Use the arc-bounded `path()`.

## What draw.io cannot reproduce
- `clipPath` — replaced by the computed arc path above (geometrically identical).
- Letter-spacing on the mono caps sublabels (0.14em) — they render untracked.
- The dark original's 22px dot-grid background — one cell per dot is not worth it; the page is plain paper.
- The title and eyebrow live on the canvas (`d.title()`), so the figure is shifted down (80px light, 100px dark because the dark figure's top label sits 20px from the SVG top) and the canvas grows by the same amount.

## Examples
- `examples/example-venn.drawio` — minimal light: labels inside each lobe, solid-ink triple intersection with paper text.
- `examples/example-venn-dark.drawio` — minimal dark: set labels outside the circles, three named pairwise overlaps, coral-tinted triple intersection, ring-swatch legend.
- `examples/src/venn.py` — the generator for both (`cd examples/src && python3 venn.py`). The two originals are different figures, so `build()` branches on the skin rather than recolouring one layout.

The original HTML examples remain in the source skill: `assets/example-venn.html`, `assets/example-venn-dark.html` and `assets/example-venn-full.html` (full editorial, not yet ported).
