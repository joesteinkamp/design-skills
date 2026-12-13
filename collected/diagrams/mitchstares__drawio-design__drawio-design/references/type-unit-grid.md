# Unit Grid

**Best for:** one bounded whole expressed as equal, discrete units: completion, capacity, survey responses, inventory, or a checklist. Use the canonical waffle form when the reader needs to see an exact count out of 100.

Not for: category-by-category comparison (use a **bar chart**), a part-of-whole with unequal pieces (use a **treemap**), continuous change (use a **line chart**), or a matrix where row and column positions carry meaning (the future punch-card variant).

A unit grid is a chart, not a schematic: cells, legend swatches and the legend rule are plain `shape()` vertices and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Input contract

```yaml
title: "Release readiness"
total: 100
filled: 64
unit_label: "release check"
focal_index: 63
source_note: "Illustrative checklist"
```

Validation rules:

1. Version 1 is a 10 by 10 grid with exactly 100 cells.
2. `total` is exactly `100`; `filled` is an integer from `0` through `100`.
3. Every cell represents one unit. Do not use fractional cells, scaled cells, or merged cells.
4. At most one completed cell is focal. Accent is editorial emphasis, never a larger unit.
5. Cells fill in reading order, left to right and top to bottom. A different order needs an explicit future variant.
6. Rows and columns carry no category meaning in the canonical waffle form.

## Layout conventions

All coordinates below are the original `0 0 1000 390` chart frame. The original HTML puts the eyebrow, title and subtitle above a `.chart` card (`paper-2` fill, 1px rule border, 8px radius, 20px padding) that holds the SVG. A draw.io page holds all of it on the canvas:

- `d.title(title, eyebrow='Unit Grid · Diagram Design')` at the default `x=40, y=24`.
- The subtitle as one `d.text()` at `(40, 88)`, `node-name` role at `size=16, bold=False`, `muted`, `valign='top'`, two lines broken with `\n` (box 820 x 48: the checker budgets 0.60em per character, so give it room).
- The card as `d.shape('panel', 40, 156, 1040, 432, fill='paper-2', stroke='ink@0.14', rx=8, layer='zones')` (`ink@0.15` in dark). 432 is the 390px frame plus 2 x 20px padding, rounded up to the 4px grid.
- Every frame coordinate then shifts by `DX = 60, OY = 176` (card origin plus padding). The page is `1120 x 628`.

Inside the frame:

- Use a 10 by 10 grid of equal 20px cells with a 4px gutter (pitch 24). The original grid begins at `(382, 86)`, making the grid 236px square. After the offset that origin is 2px off the checker's 4px grid, so the shipped port moves the whole grid by `(+2, +2)`: `GX = 382 + DX + 2`, `GY = 86 + OY + 2`. Cell size and pitch are multiples of 4, so every cell lands on the grid and the relative geometry is exact. If you change `DX`/`OY`, re-snap the grid origin, never the cell size or the gutter.
- Every cell is one `shape()` vertex with the id `cell-NN`, where `NN` is its index 0 through 99 in reading order (`r, c = divmod(i, 10)`). The id carries the index the original stored in `data-unit-index`. draw.io has no `data-*` attributes, and `scripts/verify-unit-grid.py` does not run on `.drawio` files, so check the count, the order and the printed labels by eye against the export (see "What draw.io cannot reproduce").
- Use one ink fill for completed cells, a quieter paper-relative fill for remaining cells, and no more than one accent completed cell. The count, not colour, carries the value. Cell strokes stay at or under 2px and corner radii at or under a quarter of the cell (`rx=2` on a 20px cell). No opacity, gradients, shadows, rotation or other style tricks on cells:

```python
for i in range(100):
    r, c = divmod(i, 10)
    x, y = GX + c * 24, GY + r * 24
    if i == focal_index:      # one completed cell, editorial emphasis only
        d.shape(f'cell-{i:02d}', x, y, 20, 20, fill='accent', stroke='accent', rx=2, stroke_width=1.2)
    elif i < filled:          # completed
        d.shape(f'cell-{i:02d}', x, y, 20, 20, fill='ink', stroke='ink', rx=2, stroke_width=0.8)
    else:                     # remaining
        d.shape(f'cell-{i:02d}', x, y, 20, 20, fill='paper-2', stroke='rule-solid', rx=2, stroke_width=0.8)
```

  `paper-2` is the card fill, so remaining cells read as hollow squares outlined in `rule-solid` (silver in light, `rgba(191,192,192,0.25)` in dark). These are exactly the original's literal colours; the roles swap with the skin, so the same code draws both variants.
- Header block, left column, all plain text (baselines in frame coordinates):
  - eyebrow `RELEASE GATE · ILLUSTRATIVE CHECKLIST`: `eyebrow` role, `size=9, bold=False`, `muted`, x=40, baseline 42.
  - percentage `64%`: `node-name` role, `size=32, bold=True`, `ink`, x=40, baseline 82. It must read `round(filled)%` exactly.
  - count `64 complete · 36 remaining`: `node-name` role, `size=11, bold=False`, `muted`, x=40, baseline 104. It must read `{filled} complete · {100 - filled} remaining`.
  - Derive both strings from `filled` in code (`f'{FILLED}%'`), so the labels can never drift from the cells.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (see the `label()` helper in `examples/src/unit-grid.py`). Every label stays at least 8px, painted `ink` or `muted`, inside the frame.
- Put the exact count in text near the grid and state the unit in the source line. The grid must remain understandable in grayscale.
- Keep the legend block below the grid. Label the focal cell as editorial emphasis, so it cannot be mistaken for a special unit.

## Legend

- Hairline: `d.line(40+DX, 344+OY, 960+DX, 344+OY, color='ink@0.12', width=1, layer='top')` (`ink@0.16` in dark, as in the original).
- Three swatches at y=360: `shape(..., 16, 12, rx=2, layer='top')` at x = 40, 200, 360 (plus `DX`). The original swatches are 14 x 10 at x = 40, 198, 358; draw.io's grid check needs multiples of 4, so they grow to 16 x 12 and the second and third move 2px right.
  - `Completed check`: `fill='ink', stroke='none'`.
  - `Remaining check`: `fill='paper-2', stroke='rule-solid', stroke_width=0.8`.
  - `Editorial focal cell`: `fill='accent', stroke='none'`.
- Swatch labels 24px right of each swatch's left edge, `node-name` role `size=9, bold=False`, `muted`, baseline 369.
- Provenance note right-aligned to x=960, baseline 369: `COUNT = ONE CHECK · ILLUSTRATIVE` in the `arrow-label` role (8px mono), `muted`.
- `d.legend()` is not used: its swatch kinds are node treatments and arrows, not cell squares, and the original has no `LEGEND` eyebrow here.

## Honest-data rule

A unit grid claims that one mark equals one unit. Never round a 63.4% result to 64 filled cells without saying that the display is rounded. Never use a partial fill, larger focal cell, gradient, or area-sized mark to recover precision. If the denominator is not naturally bounded to 100, choose a number of whole cells that makes the unit honest or choose a different chart.

## Complexity budget

- Exactly 100 cells in a 10 by 10 grid.
- One count and one optional focal completed cell.
- One legend and one source note.
- Static output only.
- No categorical row or column axes in version 1.

The checker's box budget counts only labelled filled vertices, so the 100 unlabelled cells do not trip it. Its `focal` count includes the one accent-stroked cell; a second accent cell is a data error, not just a warning.

## Anti-patterns

- Partial, merged, oversized, or differently shaped cells.
- Rainbow status fills or multiple accent cells.
- Using the grid for a denominator other than 100 without an explicit future variant.
- Treating rows and columns as categories. That is the later punch-card variant, not this canonical waffle form.
- Gradients, heatmap ramps, 3-D treatments, or shadows (`shadow=1`, `gradientColor`, `opacity` on a cell).
- Filling in a non-reading order without explaining that order.
- Grouping cells into one draw.io container or one `path()`: each unit stays its own vertex so the count is inspectable in the editor.

## What draw.io cannot reproduce

- **Machine verification.** The original's `data-unit-grid`, `data-unit-cell`, `data-unit-index`, `data-unit-percent` and `data-unit-count` attributes, and `scripts/verify-unit-grid.py` that reads them, have no draw.io equivalent. The port encodes the index in the cell id and derives the printed labels from the same `FILLED` constant as the cells. `check_drawio.py` checks palette, grid and text budgets only, not the count.
- **Letter-spacing.** The tracked mono eyebrow and provenance note render untracked.
- **Exact grid origin.** The grid moves 2px right and down to sit on the 4px grid, and the legend swatches grow by 2px each way (see above).
- **Card scaling.** In the browser the SVG scales to the card width (about 1.04x at the shipped frame width). The port draws the frame at 1:1 inside a fixed 1040 x 432 card.
- **Title size.** `d.title()` uses the guide's 28px `title` role and its 7-8px eyebrow, smaller than the original's 48px H1 and 10px eyebrow. All ports share this.

## Examples

- `examples/example-unit-grid.drawio` — minimal light (release readiness, 64 of 100 checks complete, index 63 as the accent cell); source `examples/src/unit-grid.py`.
- `examples/example-unit-grid-dark.drawio` — minimal dark with the same dataset and geometry, built by the same `build(skin)` function.

The original's `example-unit-grid-full.html` (full editorial with unchanged grid geometry) is not ported yet. Build its extra framing from `d.zone()` and `d.card()`, and keep the grid code above unchanged.
