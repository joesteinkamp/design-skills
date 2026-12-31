# Service Blueprint

**Best for:** showing how a service actually runs across a few stages — what the customer does, what they can see, and what stays hidden. The **line of visibility** is the load-bearing element: customer and frontstage actions sit above it, backstage and support sit below it, on one shared stage grid. Use it when the reader needs to see that a failure is a billing job, a queue, or a fraud check even though the customer row still looks like a simple retry.

In draw.io: **no `edge()` calls.** Every cell is one vertex whose printed action is its value (or, for a two-line cell, child text cells), so a cell drags as a unit. The three horizontal rules are plain `line()` cells; stage headers are invisible vertices at the column origin with their two text lines as children.

**Not this type:**

- Sentiment across stages, no backstage → **User journey** (`type-journey.md`). A journey's load-bearing element is the feeling curve. If you cannot name a frontstage/backstage split, you are not drawing a blueprint.
- Flow with handoffs across named owners → **Swimlane** (`type-swimlane.md`). Arrows are the claim there. A blueprint is a census: stage order is the sequence, and wait times are cell text.
- Sequential nodes with data payloads → **Process** (`type-process.md`).
- One person's phases, waits, retries → **Lifecycle phase map** on State machine (`semantic-patterns.md` § 9).
- State census in columns, no visibility line → **Kanban** (`type-kanban.md`). Columns there are *states*, not narrative stages.
- Narrative backbone × release slices → **Story map** (`type-story-map.md`). The cut line is scope, not visibility.
- Abstraction bands with no stage columns → **Layer stack** (`type-layers.md`).

## Layout conventions

All coordinates below are the original `0 0 1280 720` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Trial to paid — what the customer never sees', eyebrow='Service blueprint · Diagram Design')`), so shift every y down by `OY = 80` and make the page `1280 x 800`.

- **Orientation:** stages as equal columns (left → right in narrative order), layers as labeled rows (top → bottom). No connector arrows in this version — that is swimlane territory.
- **Canvas:** `1280 x 720` (+80 for the title) for the minimal examples. Full editorial keeps the same grid and adds cards.
- **Left margin:** 96px for layer labels: `eyebrow` role (Geist Mono 8px), uppercase, `muted`, horizontal, right-aligned with the right edge at x=88. **Never** vertical text (`horizontal=0` or `rotation=-90` in draw.io).
- **Stage grid:** 4–6 columns. The worked example is 5 × 208px with 16px gutters (`col_x = 96 + i·224`). Each header is an invisible vertex at the column origin (`fill='none', stroke='none'`), 208 × 48 at y=24; every cell in that column uses the same `x`. Its children are `STAGE n` (`eyebrow`, 8px, `muted`, baseline 16px into the header) and the stage name (`node-name`, 12px, weight 600, `ink`, baseline 36px in), both centred.
- **Layer order, top to bottom:**
  1. Physical evidence (optional) — 48px
  2. Customer actions (required) — 64px
  3. Line of interaction (hairline)
  4. Frontstage actions — onstage staff or the visible product (required) — 64px
  5. **Line of visibility** (load-bearing; heavier than the other lines)
  6. Backstage actions (required) — 64px
  7. Line of internal interaction (hairline)
  8. Support processes (optional) — 48px

  In the worked example the rows sit at y = 80 (evidence), 128 (customer), 200 (frontstage), 272 (backstage), 344 (support). Evidence and customer abut with no hairline between them.
- **Hairlines:** 8px band including stroke. Interaction (y=196) and internal-interaction (y=340) are 1px `ink@0.18`; visibility (y=268) is 2px `ink@0.55`, which must clear 3:1 on paper — 0.45 fails that bar on light paper, so do not go thinner. `line()` puts the alpha on the whole cell (`opacity`), which is equivalent for a single stroke.
- **Cells:** one action per stage per layer. `node-name` role at 12px **weight 400** (`extra={'fontSize': '12', 'fontStyle': '0'}`), one line, centred in the cell. A second muted mono line is allowed for a system or wait (`dunning-job · 4h`) — use child `text()` cells then (see below). Empty required cells are allowed only with an explicit `—` or `Not applicable` as the printed text.
- **Fills:** customer, frontstage and evidence are `#ffffff` with an `ink` stroke (dark: `ink@0.04` with a `muted` stroke). Backstage and support take a light tint — `ink@0.06` (dark `ink@0.08`) with a `muted` stroke — so the below-the-line band reads as hidden work, not another onstage row. A band `shape(fill='ink@0.03', stroke='none', layer='zones')` (dark `ink@0.04`) spans 96..1200 × 272..392 behind both hidden rows. All cells `rx=4`.
- **Focal cell (≤1, optional):** the failure, wait, or handoff the figure exists to show — usually on or below the visibility line. `accent@0.12` fill (dark `accent@0.18`), `accent` stroke; name in `accent`, weight 600.
- **Legend:** horizontal strip after a hairline rule, three keys in this order — visibility line, backstage layer, focal cell.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (the `label()` helper in `examples/src/service-blueprint.py`, which also takes `parent=` for cell-relative text).

### Machine-readable data contract

The original tags every layer, cell, line and the focal cell with `data-layer`, `data-stage`, `data-name`, `data-role` and `data-focal`, and `scripts/verify-service-blueprint.py` checks them. draw.io cells have no free attributes in the ddio API, so the port carries the same contract in **cell ids** instead:

| Original | draw.io port |
|---|---|
| `data-stage="hit-limit"` on the header rect | header vertex id `<slug>-stage-hit-limit` |
| `data-layer="backstage"` + `data-stage="hit-limit"` on a cell | cell id `<slug>-backstage-hit-limit` |
| `data-name="Retry payment"` | the cell's `value` (or its `-name` child) — printed text and name are the same string by construction |
| `data-role="visibility"` / `interaction` / `internal-interaction` | line ids `<slug>-line-visibility`, `-line-interaction`, `-line-internal-interaction` |
| `data-focal="true"` | the only grid cell (`<slug>-<layer>-<stage>`) with an `accent` stroke; the legend's focal key repeats it, so the checker's `focal` rule counts 2 (within its 1-2 limit, no warning) |

There is no draw.io equivalent of `verify-service-blueprint.py`; `check_drawio.py` checks palette, text (html/wrap/fit), 4px grid, bounds, edges/ports, focal count, budget and overlap — not layer order, visibility-line placement or census completeness. Keep those honest in the data table of the build script.

### Service-blueprint element pattern

```python
OY = 80
COL_X = [96 + i * 224 for i in range(5)]

# Stage header at column origin; children are column-relative
hid = d.shape('stage-sign-up', 96, 24 + OY, 208, 48, fill='none', stroke='none')
label(d, 104, 16, 208, 'STAGE 1', 'eyebrow', 'muted', 8, align='center', bold=False, parent=hid)
label(d, 104, 36, 208, 'Sign up', 'node-name', 'ink', 12, align='center', bold=True, parent=hid)

# One-line cell: the printed action is the vertex value
d.shape('customer-hit-limit', 544, 128 + OY, 208, 64, fill='#ffffff', stroke='ink', rx=4,
        value='Retry payment', role='node-name', color='ink', extra={'fontSize': '12', 'fontStyle': '0'})

# Visibility line: 2px ink @ 0.55, between frontstage bottom (264) and backstage top (272)
d.line(96, 268 + OY, 1200, 268 + OY, color='ink@0.55', width=2, id='line-visibility')

# Focal two-line cell: shape + child text cells, so both lines drag with it
cid = d.shape('backstage-hit-limit', 544, 272 + OY, 208, 64, fill='accent@0.12', stroke='accent', rx=4)
label(d, 104, 28, 192, 'dunning-job timeout', 'node-name', 'accent', 12, align='center', bold=True, parent=cid)
label(d, 104, 46, 192, 'dunning-job · 4h', 'sublabel', 'muted', 8, align='center', parent=cid)
```

Cells use `shape()` rather than `node()`: `node()` applies a node treatment and pads its label block, while the blueprint's fills are layer-driven and the one-line action must sit dead centre.

## Legend

Built by hand, not with `d.legend()` (which packs 12x8 keys after the label). Match the original row:

- hairline `d.line(96, 448 + OY, 1200, 448 + OY, color='ink@0.10', width=0.8, layer='top')` (dark `ink@0.14`)
- `LEGEND` eyebrow, 8px `muted`, baseline 468, x=96
- visibility key: `d.line(96, 492 + OY, 124, 492 + OY, color='ink@0.55', width=2, layer='top')`, label at x=132, baseline 496
- backstage key at x=280 and focal key at x=456: 16 × 8 rects at y=484, `rx=2`, in the backstage and focal treatments; labels at key x + 24, baseline 494
- labels in `node-name` 8.5px weight 400 `muted`: `Line of visibility`, `Backstage layer`, `Focal cell · timeout`

## Complexity budget

- From the original rules: 4–6 stages, at most two lines of cell text, at most one focal cell. Layers: the three required plus up to two optional (evidence, support).
- The worked example is 25 cells. `check_drawio.py` prints `WARN budget 24 labelled boxes (budget 9 for most types)`: expected for this type, because a blueprint is a census grid and the 9-box budget is for node-and-arrow types. (It counts 24, not 25, because it counts top-level filled vertices with a value, and the focal cell's text lives in child cells.)

## Anti-patterns

- **No visibility line**, or a line that sits in the wrong gap (not between frontstage and backstage). Without the line this is just a table of rows.
- **Sentiment curve on a blueprint.** That is a journey; split the figures.
- **Arrows crossing layers.** That is a swimlane. No `edge()` calls.
- **Accent on every failing cell.** One focal cell; the rest of the grid is census.
- **Empty required layers** with no `—` / `Not applicable` mark.
- **More than 6 stages**; more than two lines of cell text.
- **Vertical layer labels** (`horizontal=0`, `rotation`). Horizontal only, in the left margin.
- **Free-floating cell text.** A second line must be a child of its cell; top-level text stays behind when the cell is dragged.

## Honesty rules

- **The grid is a census, not a flow chart.** Stage order is the sequence. Wait times and system names are cell text, not edges.
- **Required layers are complete.** Every stage has a customer cell, a frontstage cell, and a backstage cell. An empty slot still occupies its column and says so.
- **The visibility line is checkable.** It spans the plot, sits in the frontstage/backstage gap, and its stroke clears 3:1 against paper.
- **Printed text matches the cell's name.** In the port the cell value *is* the name, so they cannot disagree; keep the id's stage slug in the same column as the printed action.

## What draw.io cannot reproduce

- The dotted paper pattern behind the original SVG is dropped (no pattern fills; the page is flat `paper`).
- Eyebrow tracking (0.12–0.18em on layer labels, `STAGE n` and `LEGEND`) renders untracked (no letter-spacing).
- The legend's rect keys are 16 × 8 instead of 16 × 10, to stay on the 4px grid the checker enforces.
- The `data-*` contract and `verify-service-blueprint.py` have no draw.io equivalent; ids carry the stage/layer mapping (see the table above).
- Line opacity is a whole-cell `opacity` on `line()` cells rather than an rgba stroke; it looks the same.

## Examples

- `examples/example-service-blueprint.drawio` — minimal light. *Trial to paid — what the customer never sees*, 5 stages, focal backstage `dunning-job timeout` under "Hit the limit". Source: `examples/src/service-blueprint.py`.
- `examples/example-service-blueprint-dark.drawio` — minimal dark, same data, from the same `build(skin)`.
- The original's full-editorial variant (`example-service-blueprint-full.html`: container framing + 3 varied-width summary cards + footer) is not ported; build it with `d.card()` for the summary cards if needed.
