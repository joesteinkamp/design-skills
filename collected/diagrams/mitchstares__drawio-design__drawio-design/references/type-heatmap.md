# Heatmap

**Best for:** cross-tabulated data where *which row × column combination stands out* is the story. Use when the reader needs to scan a full matrix at once — not compare individual bars or trace a trend line — and one cell (or a cluster of cells) is editorially distinct from the field. Common uses: CI failure rate by service and sprint, support ticket volume by team and week, confusion matrix for a classifier, correlation coefficients across many variables.

A heatmap is a chart, not a schematic: cells, ramp swatches and the legend rule are plain `shape()` vertices and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Layout conventions

All coordinates below are the original `0 0 1000 500` plot frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title()`), so shift every y down by `OY = 80` and make the page `1000 x 580` (the original viewBox plus the 80px title band).

- **Plot area:** left 160px (row labels), top 64px (column labels), right 40px, bottom 120px (legend area).
- **Cell size:** 116px wide × 56px tall, gap 4px (column step 120, row step 60). Every cell origin (`160 + 120j`, `64 + 60i`) and size is already on the checker's 4px grid. Maximum grid: 6 columns × 5 rows within the frame; smaller grids scale the cells up to fill the space — keep the scaled width, height and step multiples of 4.
- **Row count:** 3–7. Fewer → a table says it with less ink; more → the cells shrink below readability at the minimum frame width.
- **Column count:** 3–8. Same constraint: 8 × 116 = 928px exceeds the available 800px, so either reduce columns or reduce cell width proportionally (minimum cell width 80px).
- **Axes:** row labels right-aligned in the left gutter (`sublabel` role 9px, `ink`, right edge x=148); column labels centered above each column (`sublabel` role 9px, `muted`, baseline 52); axis titles in the `eyebrow` role 7px (weight 400, `bold=False`).
  - `SPRINT` (column axis): centered at x=518, baseline 36.
  - `SERVICE` (row axis): the original rotates it -90° about (24, 212). In draw.io use a no-paint labelled shape with a `rotation` style. draw.io rotates about the box centre, so centre the box on the original pivot: `d.shape('axis-service', 0, 204+OY, 48, 16, fill='none', stroke='none', value='SERVICE', role='eyebrow', color='muted', extra={'rotation': '-90', 'fontSize': '7', 'fontStyle': '0'})`.
- **Value text (optional):** `arrow-label` role 8px centered inside each cell. Flip text colour to `paper` when fill opacity ≥ 0.40 (the ramp becomes dark enough to carry it); keep `ink` below that threshold. The rule is the same in both skins, because `paper` and `ink` swap with the skin.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (see the `label()` helper in `examples/src/heatmap.py`).

### Cell pattern

The original draws every cell as two `<rect>`s: a paper underlay, then the data rect. In draw.io the locked page background already paints `paper` behind every cell, so one vertex per cell gives the same composite. Put the printed value in the cell's own label so the number moves with the cell:

```python
# Non-focal data cell: ink at the ramp opacity, value as the cell label
a = round(max(0.07, v / max_non_focal * 0.65), 2)
d.shape(f'cell-{row}-{col}', x, y, 116, 56, fill=f'ink@{a}', stroke='none',
        value=f'{v}%', role='arrow-label', color='paper' if a >= 0.40 else 'ink',
        extra={'fontSize': '8', 'fontStyle': '0'})

# Focal cell: accent fill at 0.85, 1.2px accent stroke, two-line label as child text
cid = d.shape('cell-payments-S4', 520, 124 + OY, 116, 56, fill='accent@0.85', stroke='accent', stroke_width=1.2)
d.text(18, 14.5, 80, 14, '47%', role='node-name', color='ink-strong', size=10, bold=True, align='center', parent=cid)
d.text(18, 31, 80, 11, 'REGRESSION', role='arrow-label', color='ink-strong', size=7, align='center', parent=cid)
```

Child text geometry is relative to the cell's top-left. Focal text uses `ink-strong` (`#111111` in both skins), the style guide's role for text on warm accent fills; it clears 4.5:1 against the 0.85 accent in both skins.

If a page ever paints something other than `paper` behind the grid (a zone fill, a pattern), add a `fill='paper', stroke='none'` underlay per cell on the `zones` layer, as the bar chart does with its masks. The underlay is then a separate cell that does not move with the data cell.

The original's `data-row`, `data-col`, `data-value` and `data-focal` attributes have no draw.io equivalent in the checker. Encode them in the cell id (`cell-<row>-<col>`) and keep the values in the script's data table, which is the single source for both the fill and the printed number.

## The fill ramp

**One ink ramp, one accent.** Non-focal cells use a single tonal ramp: `'ink@<opacity>'` where opacity is a non-decreasing function of the data value. The shipped example uses `opacity = max(0.07, value / max_non_focal × 0.65)`, rounded to two decimals. Any monotone formula (linear, sqrt, log) is honest as long as opacity never decreases with value. ddio writes the opacity as an integer `fillOpacity` percent, so keep neighbouring steps at least 0.01 apart.

**One focal cell only.** The accent marks the editorially focal cell — the one whose combination of row and column is the figure's argument. It is not the automatically highest value; choose the cell whose story the title is about. Only that cell and its legend swatch take `accent`.

**Ramp bounds:** the lowest-value non-focal cell should land at ≥ 0.05 opacity (the cell must be visually distinct from the paper background) and the highest-value non-focal cell at ≤ 0.70 (the ramp must not bleed into the focal accent's territory).

## Legend

The heatmap legend is built by hand under the grid, not with `d.legend()`:

- hairline `d.line(40, 382+OY, 960, 382+OY, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow 8px at x=40, baseline 398; on the same baseline, right-aligned at x=960, the provenance note in `arrow-label` 8px (`ILLUSTRATIVE CI FAILURE RATES · NOT A MEASURED REGISTRY`)
- the discrete ramp strip: 8 swatches 20×12 at the ramp's own opacities, `LOW` (7.5px, right-aligned to the left of the strip) and `HIGH` (7.5px, after it). The original uses a 22px pitch at y=386; the port uses a 24px pitch at y=384 (`120 + 24k`) so each swatch sits on the 4px grid
- the focal swatch `fill='accent@0.85', stroke='accent'` with an 8.5px `node-name` label (weight 400, `muted`) naming the focal cell and its value
- the scale note on its own line (baseline 418): `NON-FOCAL SCALE: 1–9% · SINGLE INK RAMP · ACCENT IS EDITORIAL, NOT A DATA RANGE`

## Anti-patterns

- A hue per row or per column — hue is not a continuous variable; it maps "which series" (slopegraph contract), not "how much". The ramp carries quantity; the label carries category identity.
- A multi-hue diverging ramp (e.g. blue–white–red) — these read as two variables (negative and positive deviation from center) and are only honest when the data is signed and the center is meaningful. For unsigned rates or counts, the single ink ramp is the honest encoding.
- Focal accent on more than one cell — if two cells are both focal the figure needs a different title; hue-coding two things is a palette decision masquerading as an editorial one. The checker's `focal` WARN fires above 2 accent-outlined vertices; the focal cell plus its legend swatch make exactly 2.
- A value axis (color bar with a continuous legend) instead of a discrete ramp strip — the ink ramp is not a gradient legend; it encodes comparative reading ("S4 is much darker than S3"), not precise magnitude retrieval. If readers need the exact value, the number printed inside the cell carries it. Never use draw.io's `gradientColor` for the legend.
- Rows or columns dropped because they made the pattern less clean — omitted rows and columns are invisible to the reader and look like "the services that didn't have this problem". Name everything included and say in the footnote if anything is excluded.
- Rotating, flipping or grouping-and-scaling cells. In the original a `transform` silently moved marks off their verified positions; in draw.io keep every cell an unrotated vertex at its computed `x`/`y` so the grid reads true. (The rotated axis title is text, not a data mark.)

## Honest-data rule

**Row × column labels are complete and stated.** A heatmap that quietly drops a service with a high rate is a filtered view the reader cannot see. State every included row and column; note any exclusions in the footnote or source line.

**The ramp scale is declared.** The legend strip shows the range the ramp covers for non-focal cells, stated as "LOW" to "HIGH" rather than a continuous scale — because the ramp's job is comparative, not absolute. If the footnote states bounds, those bounds must match the actual minimum and maximum non-focal values in the figure.

**The focal cell is excluded from the ramp's scale.** Its value (often an outlier) would collapse every other cell into near-identical opacity if included. The footnote must state the focal cell's value explicitly. Compute `max_non_focal` in the script with the focal cell excluded, as `examples/src/heatmap.py` does.

## Declaring the values

**Every drawn cell is bound to its row, column, and value.** Declared data values are finite and nonnegative. In the port the binding lives in the script: one data table (`ROWS`, `COLS`, `FOCAL`) drives the cell id, the fill opacity and the printed value, so they cannot drift apart.

| Binding | In the port | Without it |
|---|---|---|
| row | cell id `cell-<row>-<col>` + row label from the same table | A swapped row passes silently. |
| column | same id + column header from the same table | A shuffled column is invisible. |
| value | fill opacity and printed label from the same number | Any opacity passes. |
| focal | the one `(row, col)` in `FOCAL`, excluded from the ramp | The focal cell reads as an unexplained accent. |

The original ships `scripts/verify-heatmap.py`, which checks the complete `rows × cols` grid, the monotone ramp and the single focal cell from SVG `data-*` attributes. `check_drawio.py` does not perform these heatmap-specific checks; it checks grid, bounds, palette, text mode and the accent budget. Neither checker verifies cell geometry, because both axes are categorical — position encodes "which row/column", carried by the label.

Contrast: printed values flip to `paper` at opacity ≥ 0.40; focal text is `ink-strong` on the 0.85 accent in both skins (WCAG AA 4.5:1).

## Budget note

`check_drawio.py` prints `WARN budget  29 labelled boxes (budget 9 ...)` for the example: every cell carries its value as a label. The 9-box budget is for schematics; a heatmap's budget is the 3–7 × 3–8 grid above. Leave that WARN and say so.

## What draw.io cannot reproduce

- **Letter-spacing.** The tracked eyebrows (`LEGEND` 0.18em, `SERVICE`/`SPRINT` and column headers 0.14em, the 0.06em `arrow-label` notes) render untracked.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`, so the paper underlays become redundant.
- **Sub-grid legend geometry.** The ramp swatches move from a 22px to a 24px pitch and from y=386 to y=384; `HIGH` and the focal swatch shift right by 16px and 4px.
- **SVG data attributes.** `data-row`/`data-col`/`data-value`/`data-focal` have no place in draw.io cells; the binding is kept in the script and the cell ids.
- **Baseline placement.** Text is placed by its box, so labels converted from SVG baselines may sit a pixel off the original.

## Examples

- `examples/example-heatmap.drawio` — minimal light (CI failure rate, 5 services × 6 sprints, payments · S4 = 47% as the focal deploy regression); source `examples/src/heatmap.py`
- `examples/example-heatmap-dark.drawio` — minimal dark, built by the same `build(skin)` function

The original's `example-heatmap-full.html` (full editorial variant) is not ported yet. Build it from `d.zone()` for the frame and `d.card()` for summary cards.
