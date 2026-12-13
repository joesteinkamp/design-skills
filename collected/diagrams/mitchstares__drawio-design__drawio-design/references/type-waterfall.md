# Waterfall Chart

**Best for:** showing how a start total becomes an end total through signed contributions — a budget bridge (FY25 baseline → FY26 plan), headcount deltas (starting roster ± hires ± attrition), conversion leak/gain, P&L walk. Use when the running total is the story: every bar either anchors the total or bridges one running level to the next, and the reader traces the path from start to end.

A waterfall is a chart, not a schematic: bars, carries, gridlines and ticks are plain `shape()` / `path()` vertices and `line()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

**Not this type:**

- Two endpoints where only the *gap* matters → **dumbbell** (a Bar variant, `type-bar.md`). A dumbbell states two values and their distance; a waterfall states a path of signed steps that must reconcile. The types look adjacent but make opposite claims: the dumbbell hides what happened in between, the waterfall *is* what happened in between.
- Independent category comparisons → **bar** (`type-bar.md`).
- One quantity splitting and merging across stages → **Sankey** (`type-sankey.md`). A waterfall is strictly sequential and one-dimensional; the bars never branch.
- Ordered drop-off through stages of one funnel → **pyramid / funnel** (`type-pyramid.md`).

## Layout conventions

All coordinates below are the original `0 0 1000 500` plot frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Cloud budget bridge · FY25 → FY26', eyebrow='Waterfall · Diagram Design')`), so shift every y down by `OY = 80` and make the page `1000 x 600` (500 + 80 title band + 20 bottom margin).

- **Orientation:** vertical columns only, left → right in narrative order: start total, then each signed bridge, optional subtotal, end total. A horizontal waterfall reads as a Gantt.
- **Plot area:** left 80px (y-axis labels), bottom 60px (category labels), top 40px, right 40px — inside the 1000x500 frame, same as the bar chart. Plot band x 80→960, y 40→420.
- **Bar count:** 3–8 bars total, including both totals and at most one subtotal. More contributions than that → merge the tail into one named "Other" bridge (disclose what it contains) or split the walk into two charts.
- **Bar width / pitch:** equal-width bars on an even pitch, bar ≥ 50% of the pitch. Six bars fit as width=96 on a 144px pitch starting at x=112 — all multiples of 4, so bar x and width satisfy the checker's grid rule with no rounding.
- **Totals anchor, bridges float.** The start total, any subtotal, and the end total are drawn from the domain floor (the x-axis baseline) up to their value. Bridge bars span exactly the running total before and after their contribution — an increase rises from the previous level, a decrease falls from it.
- **Carry rules (the bridge grammar).** A horizontal connector carries the running total across each gap between adjacent bars, at the shared level: from the right edge of one bar to the left edge of the next, `d.line(x_right, y, x_right + 48, y, color='ink@0.55', width=1)` on light paper (`'ink@0.40'` on dark) — the dumbbell's connector weight, because the carry is load-bearing and must clear 3:1, not the 0.25 axis hairline. Give each carry an id (`carry0`…) in walk order. The transported value lives in the script's walk, not on the cell (see the data contract).
- **Data contract.** The original declares `data-role` / `data-value` / `data-name` on each SVG rect and verifies them with `scripts/verify-waterfall.py`. draw.io itself can hold custom cell properties (Edit Data, stored as an `<object>` wrapper around the `mxCell`), but `ddio` (0.2 included) writes bare `mxCell`s and this skill ships no waterfall verifier, so the contract moves into the example script: declare the walk once as `(name, role, value)` tuples (totals unsigned, deltas signed), resolve the running totals with exact `Decimal` arithmetic, and derive every bar edge, carry level and printed label from that one list. Roles are `total`, `subtotal` (anchored at the floor like a total, must equal the walk so far) and `delta`. `resolve()` in `examples/src/waterfall.py` raises on a non-conserving total or subtotal, a zero bridge, or a degenerate start — copy it.
- **Sign is encoded by fill weight, not hue.** Increases take the bar family's default tint (`fill='muted@0.15', stroke='muted'`). Decreases are hollow — `fill='paper', stroke='muted'` — so the two directions survive greyscale and colour-vision deficiency without leaning on the accent. The geometry (which end of the bar meets the carry) and the signed printed value are the second and third encodings of the same fact.
- **Totals are the heaviest marks:** `fill='ink@0.08', stroke='ink'`, 1px. The reader's eye should land on the two anchors first, then walk the bridges.
- **Focal bridge (≤1, optional):** the one contribution the chart exists to show gets the bar family's focal treatment — `fill='accent@0.12'` (`'accent@0.14'` dark), `stroke='accent'`, bold value label. It replaces that bar's sign fill; the signed label and geometry still carry the direction. In the shipped example the focal value and category label are `ink` on light and `accent` on dark (as in the original).
- **Value labels:** `arrow-label` role 8px `muted`. Totals and increases print above the bar top (baseline `top − 8`); decreases print below the bar bottom (baseline `bottom + 12`), because the space above a decrease is where its carry arrives. Deltas print with an explicit sign (`+64`, `−38`, using U+2212 for minus); totals print unsigned.
- **Gridlines / axes:** identical to the bar chart — 4–6 faint horizontal gridlines `d.line(80, y, 960, y, color='ink@0.08', width=0.8)` (top one `'ink@0.06'`), y-axis line and x-axis baseline `color='ink@0.25'` 1px (`'ink@0.20'` dark), tick labels `arrow-label` 8px `muted` right-aligned with the right edge at x=72, rotated y-axis title `eyebrow` role 7px, centred on the original (24, 230): in new scripts `d.text(..., rotation=-90)` (ddio 0.2); the example predates it and uses `rotated_caption()`, a `text`-styled shape with `rotation=-90`.
- **Category labels:** centred under each bar at baseline y=440, `node-name` role 11px bold `ink`; the focal bar's label may take accent.
- **Legend:** horizontal bottom strip after a hairline rule, one key per treatment used: total, increase, decrease, focal. Built by hand like the bar legend (not `d.legend()`): hairline at y=462, `LEGEND` eyebrow baseline 478, 16x12 `rx=2` swatches at y=488 with 8.5px `muted` labels at x+24, baseline 497 (keys at x=40, 200, 340, 480).
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by − 0.35·fs`. ddio 0.2's `d.label(cx, baseline, value, role=, color=, size=, align=, w=)` does this; the example's own `label()` helper predates it.

### Exact geometry vs the 4px grid

Endpoint positions round to the nearest integer pixel and never snap to the 4px grid — data coordinates are exempt in the original, exactly as in the dumbbell. The checker, however, requires every top-level non-text vertex to sit on multiples of 4, unless it is a data mark (`mark=True`, ddio 0.2). Do **not** round bar tops to 4 (up to 2px, which breaks the ±0.75px bridge rule below). Instead:

- Bar x and width are layout and already on the grid.
- A bar whose top and bottom are both on the grid (both totals here: 192→420, 196→420) is a plain `d.shape()`.
- A bar with an off-grid edge is a `d.path()` rectangle drawn at its exact local coordinates inside a box snapped outward to the grid (`floor(top/4)*4` to `ceil(bottom/4)*4`). The stencil has the box's own size, so it draws 1:1 and the edges land on the exact data pixels.
- Lines (carries, gridlines, axes) and text are exempt and keep exact y.
- Since 0.2, a bar with an off-grid edge can instead be a plain `d.shape(..., mark=True)` at its exact top and bottom, because data marks are exempt from the grid check. The example predates 0.2 and uses the path rectangle below; both draw the same pixels.

### Waterfall element pattern

```python
OY = 80
def ypos(v):                       # domain 0–400, k = 0.95 px/unit, nearest pixel
    return int((Decimal(420) - Decimal('0.95') * Decimal(v)).quantize(Decimal('1'), rounding='ROUND_HALF_UP'))

def rect(d, id, x, y0, y1, w, fill, stroke, layer='nodes'):
    if y0 % 4 == 0 and y1 % 4 == 0:
        return d.shape(id, x, y0, w, y1 - y0, fill=fill, stroke=stroke, layer=layer)
    b0, b1 = math.floor(y0 / 4) * 4, math.ceil(y1 / 4) * 4
    cmds = [('M', 0, y0 - b0), ('L', w, y0 - b0), ('L', w, y1 - b0), ('L', 0, y1 - b0), ('Z',)]
    return d.path(id, x, b0, w, b1 - b0, cmds, fill=fill, stroke=stroke, layer=layer)

# Start total 240: anchored at the baseline. Paper mask (zones layer) under the tint so gridlines don't show.
rect(d, 'mask-fy25', 112, 192 + OY, 420 + OY, 96, 'paper', 'none', layer='zones')
rect(d, 'bar-fy25',  112, 192 + OY, 420 + OY, 96, 'ink@0.08', 'ink')
d.label(160, 184 + OY, '240', role='arrow-label', color='muted', size=8, w=40)

# Carry: the running total (240) crosses the gap at its own level
d.line(208, 192 + OY, 256, 192 + OY, color='ink@0.55', width=1, id='carry0')

# Increase bridge +64: rises from 240 (y=192) to 304 (y=131) — off-grid top, so a path rectangle
rect(d, 'mask-headcount', 256, 131 + OY, 192 + OY, 96, 'paper', 'none', layer='zones')
rect(d, 'bar-headcount',  256, 131 + OY, 192 + OY, 96, 'muted@0.15', 'muted')
d.label(304, 123 + OY, '+64', role='arrow-label', color='muted', size=8, w=40)

# Decrease bridge −38: hollow, label below the bottom (baseline bottom + 12)
rect(d, 'bar-reserved', 400, 131 + OY, 167 + OY, 96, 'paper', 'muted')
d.label(448, 179 + OY, '−38', role='arrow-label', color='muted', size=8, w=40)
```

The mask and bar are separate cells, so moving a bar in draw.io leaves its mask (and its carries) behind; select them together before editing by hand — and remember that hand-dragging a bridge breaks conservation, so change the walk in the script and regenerate instead.

## Anti-patterns

- **A floating bar with no carry.** The connector is the claim that the total is conserved across the gap; without it the chart is bars at odd heights.
- **Sign by hue alone** (green up / red down, or accent on every decrease). Hue is the one channel that does not survive greyscale or CVD; fill weight and geometry carry the sign here, and the accent stays editorial.
- **A truncated value axis.** The domain follows the data's range, never its observed extremes — the same rule, cases, and all-zero fallback as the dumbbell (`type-bar.md` § Dumbbell honesty rules). A waterfall on a clipped domain inflates every bridge.
- **Rounding bar edges to the 4px grid** to satisfy the checker. Use the snapped-box `path()` rectangle instead; never move a data edge, never snap the domain.
- **More than one subtotal.** A walk that needs several resting points is two walks; split it.
- **Mixing units mid-walk.** Every bar is in the start total's unit or the reconciliation is fiction.
- **3-D, shadows, rounded bridge bars** — same editorial rules as every chart here (`shadow=0`, `rx=0` on bars; only legend swatches take `rx=2`).

## Waterfall honesty rules

- **Decimal declarations conserve exactly.** Fractional budgets use exact decimal arithmetic (`decimal.Decimal`) for totals, carries, and printed-value identity; geometry retains its pixel-rounding allowance. A binary floating point accumulation error must not reject a reconciled dollar-and-cent walk, and an actual decimal discrepancy is still a failure.
- **The running total must conserve.** Start + every signed bridge = each subtotal and the end total, exactly — the declared values must reconcile before geometry is even considered. A waterfall that doesn't add up is not approximately right, it is wrong.
- **Bridges span exactly their two running levels.** Each bar's drawn top and bottom must sit where the shared scale puts the running totals before and after it (±0.75px for integer rounding). Stretching one bridge "for legibility" moves money that doesn't exist — and so does rounding it to the grid.
- **Every carry sits at the level it transports,** spanning its full gap. A carry drawn at the wrong height reconnects the walk to a different total.
- **Every bar prints its value, deltas with an explicit sign.** An unsigned bridge asks the reader to infer direction from geometry alone; print `+`/`−`.
- **Zero bridges are dropped, never drawn.** A zero-height bar is invisible ink that still occupies a column; state it in prose or the source line instead.
- **A degenerate start (zero or negative total) is a named failure,** not a silently rescaled chart — the scale is derived from the start anchor.

In the original skill these rules are executable (`scripts/verify-waterfall.py` plus `scripts/test-verify-waterfall.py`). This skill's `scripts/` has no waterfall verifier and `check_drawio.py` cannot see the walk, so enforce them in the example script: derive all geometry from one declared walk and let `resolve()` raise on conservation, zero-bridge and degenerate-start failures. If a profile changes `ink` or `muted`, re-check by hand that the carry (55% / 40% ink) still clears 3:1 against paper.

## What draw.io cannot reproduce

- **`data-*` declarations (library gap, not a draw.io limit).** draw.io supports custom cell properties via `<object>` wrappers, but `ddio` 0.2 still cannot emit them, so the cells carry no machine-readable role/value/name; the walk lives in the Python source.
- **Letter-spacing.** The tracked eyebrows (`LEGEND` 0.18em, `CLOUD SPEND · $K / MO` 0.14em) render untracked.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`.
- **Off-grid bars as plain rects (example only).** In the example, bridges with off-grid edges are `path()` stencils, not `rect` vertices: they look identical and export as real `<path>` rectangles, but in the draw.io editor their selection box is the snapped (slightly larger) box, and resizing scales the drawn rectangle with it. New scripts can avoid this with `shape(..., mark=True)`.
- **Legend key height.** The original 10px keys become 12px to sit on the 4px grid.

## Examples

- `examples/example-waterfall.drawio` — minimal light (source `examples/src/waterfall.py`)
- `examples/example-waterfall-dark.drawio` — minimal dark (same source, `skin='dark'`)
- The original's full editorial variant (`assets/example-waterfall-full.html`) is not ported yet.
