# Treemap

**Best for:** part-of-whole where the *relative sizes are the story* — disk and bundle usage, budget or spend breakdowns, market share, population, time allocation. Use when a single total decomposes into parts and the reader's question is "what dominates, and by how much?"

Not for: ranked lists where exact values matter more than proportion (use a **bar chart**), containment or scope relationships with no quantity (use **nested**), or a hierarchy you need to trace parent-to-child (use a **tree**).

A treemap is a chart, not a schematic: cells, info marks, legend swatches and the legend rule are plain `shape()` vertices and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow. Each cell's labels are child text of the cell, so they move with it.

## Layout conventions

All coordinates below are the original `0 0 1000 500` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title()`), so shift every y down by `OY = 80` and make the page `1000 x 600` (the original frame, the 80px title band, and a margin under the legend keys).

- **Plot area:** `x` 40 → 956, `y` 40 → 420 — the same vertical rhythm as bar, line and scatter, so the legend block sits where a reader of those types already expects it (rule at `y=462`, `LEGEND` at `478`, keys at `488`).
- **Squarified layout** (Bruls et al., 2000): sort descending, lay each row against the *shorter* side of the remaining rectangle. Aspect ratios stay near 1, which is what makes two areas comparable by eye. Never lay cells out in simple stripes — long thin cells cannot be compared.
- **Cell count:** 4–8. Past 8, the tail becomes unlabelable slivers — group the tail into a single explicit "Other" cell and name what it contains in the source line.
- **4px grid:** cell edges snap to the grid (the checker enforces it on every top-level vertex), with a 4px gutter between cells. Snapping and gutters both move area, so check the result — and check it as **relative** error (`(drawn − true) ÷ true`), not percentage points. A 0.1pp slip is nothing on a 59% cell and a quarter of a 0.5% cell; absolute error hides exactly the mistake you need to catch. Keep every cell within a few percent of its true share — the shipped example is within 3.3%, its worst case being the Oceania sliver, where the grid cannot do better — and state the encoding in the source line (`AREA = POPULATION`). The original ships `scripts/verify-treemap.py` (drawn share of the summed cell area against the declared share normalised by the share total, relative error, tolerance 8%). `check_drawio.py` does not check areas, so `examples/src/treemap.py` runs that same formula as an assert before it draws anything. (The original prose and example comment say 2.7%; its own verifier formula gives 3.27% for Oceania on the same geometry.)
- **Fill:** a rank-ordered `ink` opacity ramp (e.g. `0.16 → 0.04`), so the non-focal order survives greyscale printing and colour-blind readers. One accent cell only — the editorially focal one, not automatically the largest. Note what this does *not* buy you: the focal cell is painted off-ramp, so in greyscale it lands wherever its tint happens to fall, not at its rank. Identify it by the accent stroke, and never let tone carry meaning the area doesn't already carry. `ink` is a role, not a colour: it resolves near-black on light paper and near-white on dark, so one ramp of opacities composites *darker* as it strengthens in the light skin and *lighter* in the dark one. Write the ramp as `'ink@0.16'` specs and ddio resolves the role per skin. The shipped ramps are `0.16 / 0.13 / 0.10 / 0.07 / 0.04` light and `0.14 / 0.11 / 0.08 / 0.06 / 0.04` dark (the dark top is capped by the contrast ceiling below).
- **Stroke:** 1px `ink@0.30` hairline on every cell; the focal cell takes a 1.5px `accent` stroke (`stroke_width=1.5`). Corners `rx=2`.
- **Labels sit inside the cell**, top-left, 16px in from the edge: name in the `node-name` role 12–14px 600, value in the `sublabel` role 9px on the next line (baselines 28 and 48 below the cell top). Three tiers by cell size:
  - large — name + value + share (`4.78B · 59% of world`)
  - medium — name + value
  - small — a 3-letter mono abbreviation, if one reads honestly
  - sliver — **no text.** When the cell is at least 12×12px, use a filled `ink` disc, `r=5`, centred in the cell, carrying a `paper`-coloured `i`, with the cell's name and share spelled out in the legend. Below 12px on either axis, omit the in-cell mark and identify the sliver by position in the legend; a fixed-size disc must never cross the cell boundary. In draw.io, make the disc a **child** of the cell (it then stays inside it and drags with it, and the 10px disc is exempt from the 4px grid). Resist rotating a label to make it fit: a single sideways word among five upright ones reads as a mistake before it reads as data, and draw.io rotates a label about its box centre, which leaves nothing centring the cap-height band across the narrow axis.
  - Never shrink a cell to fit its label. The cell size is the data; the label is commentary.
- **Contrast:** compute the ceiling against the token you actually ship. The 9px value line is `muted`, not `ink`, and `muted` needs a lighter cell than `ink` does: measured against the composited fill, the top of the ramp can go to **0.16 on light paper and 0.14 on dark** before it drops under 4.5:1. (`ink` would tolerate 0.20 — which is exactly the number you will write down if you check the wrong token.) A mid-tone fill — solid accent, or 50% ink — fails against both light and dark text; use the tint-plus-stroke pattern instead. The source line takes `muted` too: `soft` measures 3.48:1 on paper and never reaches AA anywhere on this ramp.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (the `label()` helper in `examples/src/treemap.py`).

### Legend

The house block, built by hand (not `d.legend()`, which has no ramp or info-mark swatch):

- hairline `d.line(40, 462+OY, 960, 462+OY, color=f'ink@{0.08 if dark else 0.10}', width=0.8, layer='top')` (the treemap original uses 0.08 on dark paper; the marimekko keeps 0.10 in both skins)
- `LEGEND` eyebrow 8px at x=40, baseline 478; on the same baseline, right-aligned at x=960, the source line in `arrow-label` 8px `muted`, stating what area encodes plus the dataset and its date (`AREA = POPULATION · OUR WORLD IN DATA CONTINENTS (UN WPP) · MID-2023 · 8.09B TOTAL · PARTS ROUNDED, MAY NOT SUM`)
- keys at y=488: the focal swatch (`accent@0.16` fill, `accent` stroke), one ramp swatch (top-of-ramp ink, `ink@0.30` stroke), and an info disc for any sliver. Key text is `node-name` 8.5px at weight 400 (`bold=False`), `muted`, baseline 497
- The legend names the focal cell, the direction of the ink ramp, and any cell carrying an info mark. **Name that direction by contrast against the paper — `stronger contrast is larger` — never by lightness.** `darker is larger` is true only on light paper; ship it in the dark variant and the legend states the opposite of what the reader sees, because the ramp's lightness inverts with the skin while its opacity does not. Named by contrast, one sentence serves both skins, and since both are built by one `build(skin)` function, the string cannot rot apart.

### Cell pattern

The original draws every cell as two `<rect>`s: an opaque paper mask (so the dot pattern does not show through the tint), then the data rect. In draw.io the locked page background already paints flat `paper` behind every cell, so one vertex per cell gives the same composite. That holds for the treemap only because its cells are separated by 4px gutters and never share an edge; the marimekko keeps the mask (see its Colour section).

```python
OY = 80
# Non-focal cell: ink ramp fill, 1px ink@0.30 hairline, labels as child text (relative coords)
cid = d.shape('cell-africa', 576, 40 + OY, 252, 252, fill='ink@0.16', stroke='ink@0.30', stroke_width=1, rx=2)
label(d, 16, 28, 228, 'Africa', 'node-name', 'ink', 13, bold=True, parent=cid)
label(d, 16, 48, 228, '1.48B · 18%', 'sublabel', 'muted', 9, parent=cid)

# Focal cell: accent tint + 1.5px accent stroke
cid = d.shape('cell-asia', 40, 40 + OY, 532, 380, fill='accent@0.16', stroke='accent', stroke_width=1.5, rx=2)

# Sliver: info disc as a child of the cell (re-parent the shape, its x/y are already relative)
cid = d.shape('cell-oceania', 940, 296 + OY, 16, 124, fill='ink@0.04', stroke='ink@0.30', rx=2)
d.shape('oceania-info', 3, 19, 10, 10, shape='ellipse', fill='ink', stroke='none', value='i',
        role='node-name', color='paper', extra={'fontSize': '7', 'fontStyle': '1', 'spacing': '0', 'spacingTop': '1'})
d.layers['nodes'][-1] = d.layers['nodes'][-1].replace(' parent="1"', f' parent="{cid}"', 1)
```

`shape()` has no `parent` argument, so the examples re-parent the last emitted cell with a small `child()` helper (the same trick as `story-map.py`). For the legend's info disc, which is not inside any cell, hang it on a transparent 16×16 grid-aligned holder (`fill='none', stroke='none'`) so the 10px disc can sit at its original centre.

### Declaring the share

The original requires `data-share` on every `<rect>`, including cells too small to label, and cross-checks it against the printed percentage — because a verifier that infers shares from the label text quietly exempts the one cell with no text, the sliver the grid distorts most. A shipped treemap once had its smallest cell drawn 50% oversized with every gate green for exactly this reason.

draw.io cells carry no `data-*` attributes and `check_drawio.py` has no treemap gate. Keep the binding in the script instead: one data table (`CELLS` in `examples/src/treemap.py`) holds every cell's id, geometry, share and printed value line, including the sliver's, and the script asserts the relative area error for **every** row before drawing. Printed percentages must agree with the table's shares (a label and the share are two statements of one fact): the script also asserts that the percentage in every value line equals the row's share rounded half-up, so a hand-typed label that drifts from its share fails the build.

## Honest-data rule

**Area is the only encoding.** Never clip, floor, or log-scale a cell to make it visible, and never drop a cell because it is small — a treemap claims to show a whole, so an omitted part makes the picture a lie. A part too small to label gets a legend entry and, only when the cell can contain it, an info mark; parts too small to draw get merged into one honest, named "Other". If several cells are invisible at the target size, the data wants a bar chart.

Watch the smallest cell hardest: it is the one that grid snapping and gutters distort most, and the one nobody checks. Beware, too, the rounding you *display*: six values each rounded up can sum past the total you printed underneath them. Either carry enough precision that the parts reconcile, or say plainly in the source line that they don't (`PARTS ROUNDED, MAY NOT SUM`). Round displayed percentages half-up in the script (`int(x + 0.5)`), not with Python's `round()`, which rounds halves to even (82.5% would print 82%).

## Anti-patterns

- More than 8 cells without an "Other" bucket (unlabelable slivers).
- A stated total the cells contradict by more than display rounding — or rounding that is never disclosed. Rounded parts that miss the total by a hair are honest once the source line says so; silently printing figures that don't reconcile is not.
- Stripe layout instead of squarified — defeats area comparison.
- Rainbow fills: one hue per cell destroys the rank reading and the one-accent rule.
- Nesting more than two levels deep in a static diagram; a second level needs a heavier border and its own label tier, and a third is unreadable without interaction.
- 3-D or shadowed cells (`shadow=1`, `glass=1`) — area is already the message.
- Rotating a cell or its label (`rotation` style) to fit text.
- Laying cells out by hand in the draw.io editor without re-running the area check; compute the squarified layout in the script.

## Variants

- **Marimekko:** the same area encoding on a grid — column width is the category's share, segment height is the series' share within it, so area is the joint share. Full spec below.

### Marimekko

**Best for:** a **two-way part-of-whole** where both splits matter and the reader's question is "which cell of the cross-tab dominates?" — CI minutes by pipeline × runner OS, bundle bytes by package × chunk, spend by team × vendor, incidents by service × severity. The treemap above answers one question (what dominates the whole); a marimekko answers three at once: read across for the category mix, down for the series mix within a category, and by area for the joint share. A stacked bar with equal-width bars shows the within-category mix and throws the category sizes away; a treemap shows the joint sizes and throws the grid away.

Not for: a one-way split (that is the parent treemap, and a marimekko with one series is a bar chart); more than ~5 series or ~8 categories, past which the small cells become unlabelable slivers in *both* directions; series measured in different units, which cannot share one column; or a comparison of the series' totals across categories, which the height encoding deliberately hides — if that is the reading, the data wants a grouped bar.

#### Layout conventions

- **Plot area:** the treemap's — `x` 40 → 956, `y` 40 → 420 (plus `OY`), legend block at `y=462`/`478`/`488`, page `1000 x 600`. Column captions sit under the plot at baseline `y=438`, `sublabel` role 9px `muted`, centred on their column. The shipped example spends 900px of column width across five columns with four 4px gutters.
- **Column width is category share** of the whole, over the sum of column widths. Column edges snap to the 4px grid, so the gutters do; keep the gutter constant — a widened gap reads as a narrower column.
- **Every column is the full plot height**, and its segments tile it top to bottom with no gaps and no gutters, separated by the hairline stroke alone. **Segment height is the series' share within its column**, so the same height means the same within-category share whatever the column's width. Segment boundaries are data and land on whole pixels, exempt from the 4px grid as the waterfall's bar tops are.
- **draw.io structure for that exemption:** the checker fails any top-level vertex off the 4px grid. So each column is a transparent, grid-aligned holder vertex (`fill='none', stroke='none'`, full plot height), and its segments are **child** rects at relative `y` with whole-pixel heights. Children are exempt from the grid, and a dragged column carries its segments and their labels with it.
- **One series order, top to bottom, in every column** — the order of the series' overall totals, largest at the top. A series absent from a category is omitted from that column, never drawn at zero height; the rows do not align across columns and are not meant to, which is why every segment prints its own share.
- **Column and series budgets:** 3–8 columns, 2–5 series. Widths under ~24px cannot hold a label in either direction and take the treemap's information mark instead (child disc, centred across the column, 24px down).
- **Labels sit inside the segment**, top-left, 16px in, in the treemap's tiers by height: 56px and above takes the name in the `node-name` role 12px 600 with the amount and within-column share in the `sublabel` role 9px on the next line (`2,140 min · 68%`, baselines 28/46 below the segment top); 32–55px takes the same pair at 11px/9px on a tighter pitch (baselines 17/32); below that, the mark or nothing. The focal segment may add what its share is *of* (`83% of mobile`) because that is the one number a reader is most likely to misread as a share of the whole; it takes a 14px name. Never shrink or widen a segment to fit a label.
- **Column captions** print the column's name and its share of the whole (`web · 31%`), so the width can be read as a number without a ruler.
- **Canvas width.** The original holds a 760px minimum width in a local scroller on narrow screens. A `.drawio` page has a fixed size, so this does not apply.

#### Colour

The treemap's colour section holds here with one change: the ramp runs **per series, not per cell**. Every segment of one series takes one `ink` opacity — strongest on the series with the largest overall total (`0.16 → 0.10 → 0.05` on light paper, `0.14 → 0.09 → 0.04` on dark) — so a row reads as one thing across the figure and the legend needs one key per series, not a direction word. One accent segment, marked by its `accent` stroke at 1.5px and the `accent@0.16` tint, on the editorially focal cell. Labels stay `ink` (names) and `muted` (amounts) everywhere, and the top of the ramp stays at the treemap's contrast ceiling for the same reason.

Adjacent segments share an edge, so their two `ink@0.30` hairlines would stack into a visibly heavier line at every join. The original avoids that by drawing an opaque paper mask before each segment: the lower segment's mask paints over half of the upper segment's stroke, so a join weighs the same as an outer edge. The port keeps the mask for exactly this reason: before each segment, emit `d.shape(f'mask-{sid}', 0, y, w, h, fill='paper', stroke='none', rx=2)` as a child of the column holder, then the segment. (The treemap can drop its masks because its 4px gutters keep cells apart.)

#### Honest-data rule

**Width, height and area are three statements of one table, and every one of them is checked.** A column widened to fit its label lies about the category; a segment padded for headroom lies about the series; either lies about the joint share, which is the reading the type exists to give. The original's `scripts/verify-marimekko.py` recomputes all three from the amount every segment declares, as relative error. `check_drawio.py` has no marimekko gate, so `examples/src/marimekko.py` runs the core of the same checks in a `check()` function before drawing, at the original's 8% relative tolerance: column width against category share, segment height against within-column share, segment area against joint share, segment heights tiling the plot height exactly, the fixed series order, a constant 4px gutter between adjacent columns with the plot running exactly 40 → 956, amounts summing to the stated total, and exactly one accent segment (the `FOCAL` pair exists once). Column captions are computed from the amounts (`f'{col} · {int(ctot / TOTAL * 100 + 0.5)}%'`), never typed.

- **Never drop a category or a series to tidy the grid.** A marimekko claims to show a whole; a missing column makes every other width a lie, and a missing segment makes every other height in its column one. Merge the tail into a named "Other" column or series instead.
- **A series absent from a category is omitted, not drawn at zero.** A zero-height rect is a cell that claims to exist; an omitted one is a gap the legend can explain.
- **Say what the amounts are** in the source line — the unit, the period, the total — and say when they are illustrative. The checks verify internal consistency only; a figure wrong by the same factor everywhere is self-consistent.

#### Declaring the values

The original binds every segment `<rect>` and every visible string with `data-column`, `data-segment`, `data-amount` and `data-role`. draw.io cells carry no such attributes. In the port, one data table (`COLUMNS`: column, x, width, and `(series, amount, height)` per segment) drives every segment's id (`seg-<column>-<series>`), geometry, fill and printed label, and every caption and key, so a label prints the segment's amount and its within-column share and nothing else numeric; a caption prints its column's name and share of the whole; a key names its series.

```python
holder = d.shape('col-mobile', 580, 40 + OY, 216, 380, fill='none', stroke='none')
d.shape('mask-mobile-macos', 0, 66, 216, 314, fill='paper', stroke='none', rx=2)
child(d, 'nodes', holder)                       # paper mask first: keeps the join at one hairline
seg = d.shape('seg-mobile-macos', 0, 66, 216, 314, fill='accent@0.16', stroke='accent', stroke_width=1.5, rx=2)
child(d, 'nodes', holder)                       # re-parent: segment y is relative to the column
label(d, 16, 28, 192, 'macOS', 'node-name', 'ink', 14, bold=True, parent=seg)
label(d, 16, 46, 192, '1,980 min · 83% of mobile', 'sublabel', 'muted', 9, parent=seg)
label(d, 688, 438 + OY, 96, caption('mobile', segs), 'sublabel', 'muted', 9, align='center')   # 'mobile · 24%'
```

**No rotation on any of it** — no `rotation` style on a segment, a label or a holder. A rotated mark no longer sits at the coordinates the script checked.

#### Anti-patterns

- Equal-width columns — that is a 100% stacked bar, and the category sizes are gone.
- Columns of different heights, or a gutter between segments — height stops being a share of anything.
- A series in a different order in one column, or one drawn at zero height where it is absent.
- One hue per series instead of the ink ramp plus a single accent; a legend that names the ramp by tone instead of by series.
- A column widened, or a segment padded, to fit its label.
- A category or series silently dropped from the grid.
- More than 5 series or 8 categories without an "Other".
- A stated total the segments contradict by more than display rounding.
- Snapping segment boundaries to the 4px grid to satisfy the checker — use child segments instead; the boundaries are data.

## What draw.io cannot reproduce

- **Letter-spacing.** The tracked `LEGEND` eyebrow (0.18em), source line and column captions (0.06em) render untracked.
- **The dot-grid background.** The original's 22px dot pattern is dropped (as in every port); the page is flat `paper`, so the treemap's per-cell paper masks become redundant. The marimekko keeps its per-segment masks, because they also set the weight of the joins between touching segments.
- **Sub-grid legend swatches.** The 16×10 key swatches become 16×12 so they sit on the 4px grid. The legend's 10px info disc keeps its size and centre by hanging on a transparent grid-aligned holder.
- **SVG data attributes and the verify scripts.** `data-share`, `data-column`, `data-segment`, `data-amount` and `data-role` have no place in draw.io cells, and `verify-treemap.py` / `verify-marimekko.py` / `verify-skin-polarity.py` have no `.drawio` equivalent. The binding and the area checks live in the example scripts.
- **The 760px narrow-screen scroller.** Not applicable to a fixed-size page.
- **Baseline placement.** Text is placed by its box, so labels converted from SVG baselines may sit a pixel off the original.

## Examples

- `examples/example-treemap.drawio` — minimal light (world population by continent, Asia focal, Oceania sliver with info mark); source `examples/src/treemap.py`
- `examples/example-treemap-dark.drawio` — minimal dark, built by the same `build(skin)` function
- `examples/example-marimekko.drawio` — marimekko, minimal light (CI minutes by pipeline × runner OS, mobile × macOS focal, docs column with info mark); source `examples/src/marimekko.py`
- `examples/example-marimekko-dark.drawio` — marimekko, minimal dark

The original's `example-treemap-full.html` and `example-marimekko-full.html` (full editorial variants) are not ported. Build them from `d.zone()` for the frame and `d.card()` for summary cards.
