# Nested Containment

**Best for:** hierarchy through containment — scope boundaries, trust zones, folder nesting, blast radius. Outer = broader, inner = more specific.

In draw.io each level is a `zone()`: a real rounded rectangle on the zones layer. Users can select and resize each ring on its own. A nested diagram usually has no boxes and no connectors, so the checker reports `0 boxes, 0 connectors`. That is expected.

## Layout conventions
- 3–5 rounded rectangles (`rx=8`), nested with consistent inset padding (24–32px horizontal, 32–36px vertical recommended). Compute every ring from one loop so the insets stay equal:

  ```python
  oy = 80                                   # title band (d.title() sits above the figure)
  for i, (label, fill, stroke, label_color) in enumerate(levels):
      x, y = 40 + 32 * i, 60 + 36 * i + oy  # 32px horizontal, 36px vertical inset
      w, h = 920 - 64 * i, 380 - 72 * i
      d.zone(f'l{i}', x, y, w, h, fill=fill, stroke=stroke)   # rx=8 is the default
  ```

  Keep the outer ring and the insets on the 4px grid (32 and 36 are both multiples of 4).
- Each level is labeled at the top-left in the `eyebrow` role (7–8px mono). The label sits on a paper-colored mask over the ring's top border. Do not use `zone(label=...)` here: it upper-cases the label, and folder paths (`~/.claude/`) must keep their case. Draw the label with `text(..., mask=True)` instead:

  ```python
  from ddio import text_width, snap
  tw = snap(text_width(label, 8, mono=True) + 12)          # 6px padding each side
  d.text(x + 16, y - 8, tw, 16, label, role='eyebrow', color=label_color,
         mask=True, bold=(i == innermost), id=f'l{i}-label')
  ```

  draw.io has no letter-spacing. The original tracks these labels at 0.14em; in draw.io they render untracked, so size the mask from `text_width` without tracking.
- Stroke hierarchy: outer rings faint (`'ink@0.30'` to `'ink@0.45'`), progressing to `'muted'`, to `'ink'`, to `'accent'` at the innermost focal. Label colour follows the same steps: `'muted'` on the faint rings, `'ink'` on the ring before the focal, `'accent'` (bold) on the focal.
- Fills step up in opacity from outer to inner. The original uses `0.015` → `0.02` → `0.025` → `0.03` (ink) → `accent` at `0.06` (light) / `0.08` (dark). draw.io stores `fillOpacity` as a whole percent, so the first three would all round to 2% and the step-up would vanish. Use `'ink@0.01'` → `'ink@0.02'` → `'ink@0.03'` → `'ink@0.03'` → `'accent@0.06'` (`'accent@0.08'` in the dark skin) instead. draw.io stacks the fills, so the inner rings read darker, the same as in the SVG.
- Optional file-icon glyph (folded-corner rect) inside each level hints at scope content. Build it from two `path()` cells, a 20×20 body and a fold line, placed in the band below the next ring in, right-aligned with that ring's right edge (32px in from this ring's right edge, 12px up from its bottom edge). Together the glyphs form a diagonal column. The glyph stroke is one step above each ring's own stroke:

  ```python
  glyph_strokes = ['ink@0.35', 'ink@0.40', 'ink@0.50', 'muted']   # rings 0-3
  # inside the ring loop, for i < innermost:
  gx, gy = x + w - 52, y + h - 32
  d.path(f'l{i}-file', gx, gy, 20, 20,
         [('M', 0, 0), ('L', 16, 0), ('L', 20, 4), ('L', 20, 20), ('L', 0, 20), ('Z',)],
         fill='paper', stroke=glyph_strokes[i])
  d.path(f'l{i}-fold', gx + 16, gy, 4, 4,
         [('M', 0, 0), ('L', 0, 4), ('L', 4, 4)], fill='none', stroke=glyph_strokes[i])
  ```

  The innermost (focal) ring gets no glyph.
- Center the focal label inside the innermost ring: a `node-name` line (16px, semibold, `'ink'`) and a mono `sublabel` line (`'muted'`) under it, both `align='center'`.
- Italic `callout`-role asides (see `references/primitive-annotation.md` in the original skill) — 1–2 max. Use `text(..., role='callout', italic=True)`. A leader from a callout to the focal is a free-standing dashed curve with no arrowhead, plus a 4px ink dot at the target end:

  ```python
  d.edge(None, None, src_point=(820, 44 + oy), dst_point=(522, 218 + oy),
         points=[(700, 84 + oy)], curved=True, dashed='4 3', kind='ink@0.40',
         arrow=False, hop=False, width=1)
  d.shape('lead-dot', 520, 216 + oy, 4, 4, shape='ellipse', fill='ink', stroke='none')
  ```

  The checker wants top-level vertices on the 4px grid, so a 4px dot cannot be centered on a grid point. Put the dot's corner on the grid and end the leader at the dot's center (2px off the original target).

  The SVG uses a quadratic Bézier (`M 820 44 Q 700 84 520 216`). draw.io draws a `curved=1` edge with one waypoint as `quadTo(waypoint, end)`, so the waypoint is the `Q` control point: copy it straight from the SVG (plus the title offset). Do not use the curve's midpoint, which flattens the bow. With two or more waypoints draw.io uses the midpoints between them as on-curve points, so keep leaders to one waypoint.
- Title and eyebrow go on the canvas with `d.title(text, eyebrow='Nested · Diagram Design')`. Shift the whole figure down about 80px and grow the canvas height to match.

## Anti-patterns
- More than 6 levels (information disappears inward).
- Irregular padding between levels — unaligned nesting looks accidental. Derive every ring from the loop index; never place rings by hand.
- Content inside rings that isn't part of the hierarchy — use a sibling diagram.
- Coral (`'accent'`) on multiple levels — hierarchy collapses.
- Using `zone(label=...)` for case-sensitive labels such as paths. It forces upper case.
- Turning the rings into connected boxes with edges. Containment is the relationship; arrows between levels add noise.

## What draw.io cannot reproduce
- **Letter-spacing.** Tracked mono labels (0.14em eyebrows, 0.08em sublabel) render untracked.
- **Fractional fill opacity.** `fillOpacity` is a whole percent, so 0.015 / 0.025 fills round away. See the fill step-up above.
- **The dotted paper background.** The SVG pattern fill (`url(#dots)`) has no draw.io equivalent on the page itself. The page uses a plain paper background.
- **Full editorial cards.** The original's `example-nested-full.html` adds HTML summary cards below the figure. Those can be built with `d.card()` under the figure, but no draw.io port of the full variant exists yet.

## Examples
- `examples/example-nested.drawio` — minimal light
- `examples/example-nested-dark.drawio` — minimal dark
- `examples/src/nested.py` — the generator for both (`cd examples/src && python3 nested.py`)

The original HTML examples remain in the source skill: `assets/example-nested.html`, `assets/example-nested-dark.html` and `assets/example-nested-full.html` (full editorial, not yet ported).
