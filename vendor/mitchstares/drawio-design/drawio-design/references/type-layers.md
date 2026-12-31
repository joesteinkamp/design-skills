# Layer Stack

**Best for:** OSI model, CSS cascade, context hierarchy, tech stack, abstraction layers, memory hierarchy.

In draw.io each layer is one `shape()` vertex (a full-width band), and its index tag, name and note are child text cells, so dragging a band carries its labels. A layer stack has no boxes and no connectors, so the checker reports `0 boxes, 0 connectors`. That is expected.

## Layout conventions
- Horizontal bands stacked vertically. Each layer is a full-width rectangle (same x, same width). 4–6 layers total.
- Layer height 56–72px, width typically 800–880px inside a 1000px canvas. Keep x, y, width and height on the 4px grid (the example uses x=120, w=840, h=64).
- Leave about 80px at the top for `d.title()` and offset the figure by that amount (`oy = 80`; a 1000x500 viewBox becomes a 1000x580 canvas).
- Each row contains (left→right), as child text cells of the band, each spanning the band height with `valign='middle'`:
  1. **Index tag** on the far left (`L3`, `07`, `APPLICATION`) — `eyebrow` role, 8–9px.
  2. **Layer name** slightly right of center-left — `node-name` role, 14–16px 600.
  3. **Sublabel / note** on the far right — `sublabel` role, 9–10px, `muted`, right-aligned.

  ```python
  band = d.shape(f'band-{idx}', x0, y, w, h, fill=fill, stroke='none')
  d.text(20, 0, 40, h, 'L3', role='eyebrow', color='muted', parent=band)              # child coords
  d.text(140, 0, 320, h, 'Prompt layer', role='node-name', size=16, color='ink', parent=band)
  d.text(520, 0, 300, h, 'system, few-shot, caching', role='sublabel', size=10,
         color='muted', align='right', parent=band)                                   # right edge at x0+820
  ```

- Border between layers: 1px hairline `'rule'` (ink @ 0.12). Draw dividers with `d.line(..., color='rule', layer='top')` so they sit above the opaque band fills (a line on the default `zones` layer is hidden under the bands). The bands themselves have `stroke='none'`, because a stroked band would also draw side borders the original does not have. Top and bottom container hairlines are `rule` lines too.
- Fills: either alternating subtle shades (paper / paper-2) OR all paper with hairline dividers. Pick one and hold it. In the example the top layer is lifted (`'#ffffff'`, which ddio turns into `paper-2` in the dark skin), the middle sits on `paper`, and the lower layers use `paper-2` (light) / `'ink-strong@0.55'` (dark: a sunk shade below `paper`).
- Direction indicator on the LEFT margin (outside the stack): small up/down arrow + `eyebrow`-role label (`abstraction ↑`, `packets ↓`). Build it from a hairline spine and a separate head, so the head can be `muted` while the spine stays faint:

  ```python
  d.text(60, 52 + oy, 100, 12, 'ABSTRACTION', role='eyebrow', color='muted')
  d.line(80, 80 + oy, 80, 400 + oy, color='ink@0.30')
  d.shape('dir-head', 76, 72 + oy, 8, 8, shape='triangle', fill='muted', stroke='none',
          extra={'direction': 'north'})
  d.text(60, 408 + oy, 100, 12, 'SILICON', role='eyebrow', color='muted')
  ```

  (`line(arrow=True)` would paint the head in the spine's faint colour.)
- Coral on **one** focal layer (stroke + subtle tint fill) — the bottleneck, the pay-rent layer, the one under discussion: `fill='accent@0.08'` (`'accent@0.12'` dark), `stroke='accent'`. Its index tag is `accent` and bold, its note `accent`, the name stays `ink`. The focal stroke covers the divider above it, so skip that divider and the one below.
- Optional caption under the stack: an `eyebrow` label (`FOCAL LAYER`) followed by one italic sans line (`node-name` role, `size=8.5`, `bold=False`, `italic=True`, `muted`). Break long captions with `\n` — draw.io text never wraps here.

## Anti-patterns
- Layers that aren't actually hierarchical (use swimlane or architecture).
- Skipped numbering (missing L4 between L3 and L5 without explanation).
- Every layer a different color — hierarchy invisible.
- Inconsistent layer heights without reason.
- Stroked bands for the dividers (adds vertical side borders) or divider lines on the `zones` layer (hidden under the band fills).
- Free-floating label text instead of band children: the labels stay behind when someone drags a layer.

## What draw.io cannot reproduce
- **Letter-spacing.** The index tags (0.14em), eyebrows (0.18em) and notes (0.08em) render untracked.
- **Dot-grid background.** The original paints a 22px dot pattern at low opacity behind the figure. ddio has no pattern fill, and the port leaves the paper plain, as the other ported examples do.
- **Dark sunk shade.** The original dark example fills L1/L2 with `#221f1c`, a colour outside the style guide. The port uses `'ink-strong@0.55'` over `paper`, which matches its depth but reads slightly cooler.

## Examples
- `examples/example-layers.drawio` — minimal light (source: `examples/src/layers.py`)
- `examples/example-layers-dark.drawio` — minimal dark (same `build(skin)` in `examples/src/layers.py`)
- The original's full editorial variant (`example-layers-full.html`) is not ported yet.
