# User Journey Map

**Best for:** what a person does across the stages of an experience and how it *feels* at each one. The sentiment curve is the load-bearing element — without it this is just a process diagram with extra rows, so if you can't name a sentiment for every stage, use **Process** or **Timeline** instead.

**Not this type:** frontstage vs backstage on a shared stage grid, with a line of visibility → **Service blueprint** (`type-service-blueprint.md`). A blueprint is a census of what the customer can see versus what the service hides; it has no sentiment curve.

A journey map is a chart, not a schematic: the curve, dots, hairlines and pain tags are plain `line()`, `path()` and `shape()` cells, never `node()` boxes or connected `edge()`s. Nothing here needs to drag with an arrow.

## Layout conventions

All coordinates below are the original `0 0 1200 520` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Trial to paid: the first week', eyebrow='User journey · Diagram Design')`), so shift every y down by `OY = 80` and make the page `1200 x 600`.

Vertical stack, top to bottom, for one persona:

- **Stage headers** — 5 equal columns, 200px wide, 24px gutters (max 6 stages). Each column: an `eyebrow`-role 8px uppercase eyebrow (`STAGE 1` … `STAGE 5`, baseline y=40) over the stage name in the `node-name` role, 12px, weight 600 (baseline y=60), both centred on the column.
- **Sentiment band (the differentiator)** — a 160px-tall plot area directly under the headers (y 100→260). 3 horizontal reference hairlines `d.line(64, y, 1160, y, color='ink@0.10', width=0.8)` mark the levels `HIGH` / `NEUTRAL` / `LOW` — `eyebrow` role 8px `muted`, right-aligned with the right edge at x=56 in the 64px left margin. **Never emoji, never rotated vertical text for these labels** (no `rotation` / `horizontal=0` style). A `muted` 1.5px polyline runs through one r=5 dot per stage, each value snapped to one of five ordinal levels (`HIGH`, `MED-HIGH`, `NEUTRAL`, `MED-LOW`, `LOW`) — only the three that are actually used need a labelled hairline. The trough stage's dot and its incoming segment are `accent`; everything else on the curve is `muted`.
- **Content rows** — up to 3 labelled bands below the sentiment band, each with an `eyebrow`-role 8px uppercase row label sitting in the left margin (same column as the sentiment level labels, never rotated):
  - `ACTIONS` — what the user does, `node-name` family 12px weight 400 (`bold=False`), one short line per stage, baseline y=300.
  - `TOUCHPOINTS` — the surface the action happens on (email, app, docs…), `sublabel` role 9px `muted` (Geist Mono), baseline y=412.
  - An optional third row for a metric or owner, same treatment as touchpoints.
  Rows are separated by hairlines that span the full plot width (x 64 → 1160, at y=280 and y=376 in the example).
  The example anchors `ACTIONS` at x=56 (baseline 328) and `TOUCHPOINTS` at x=72 (baseline 408): the longer label is wider than the 64px margin, so the original lets it overhang by 8px. Keep that, or shorten the label.
- **Pain markers** — on stages where sentiment drops, a small dashed-stroke tag box (184 x 16, `rx=2`, `accent@0.50` stroke dashed `3 3` at 0.8px, fill `accent@0.08` light / `accent@0.10` dark) sits under that stage's actions cell, with an `arrow-label`-role 8px `accent` label naming the friction. Stack them 20px apart (y=312, 332). Max 2 per diagram, and only on the trough — tagging every stage erases the signal.
- **Legend** — horizontal strip at the bottom per the global rule (hairline separator above at y=464, `LEGEND` eyebrow at baseline 480, keys on the row below at y=496, 160–180px between entries): three keys, in order — the sentiment line, the trough-stage highlight, and the pain-marker tag. The trough key is not optional: the dip is the finding, so the reader needs the highlight named.

### Text placement

`d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` with `valign='middle'`. `examples/src/journey.py` wraps this as `label(d, anchor_x, baseline_y, w, value, role, color, align=...)`, where `align='right'` puts the box's right edge on the anchor (the SVG `text-anchor="end"` labels in the margin).

## Connector note

The sentiment polyline is a **data curve**, not a connector between nodes — §6 rule 1 (mandatory orthogonal elbows) does not apply to it. In draw.io it is one `d.line()` per stage pair (an unconnected straight edge cell), not `d.edge()`: a connected edge would snap to the dots' perimeters and route orthogonally. This exemption covers the sentiment curve **only**; any other connector in a journey map (there normally are none) still follows the standard connector rules and uses `d.edge()`.

### Curve element pattern

```python
OY = 80
def col_cx(i):                       # centre of stage column i
    return 64 + i * 224 + 100

def circle(r, c):                    # circle of radius r centred at (c, c) in a 2c x 2c stencil box
    return [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)]

pts = [(col_cx(i), LEVELS[lvl] + OY) for i, lvl in enumerate(levels)]
for i in range(len(pts) - 1):        # segments first (edges layer) so the dots cap them
    (x1, y1), (x2, y2) = pts[i], pts[i + 1]
    d.line(x1, y1, x2, y2, color='accent' if i + 1 == TROUGH else 'muted', width=1.5, layer='edges')
for i, (x, y) in enumerate(pts):     # r=5 dot in a 16x16 grid-aligned box
    d.path(f'dot{i}', x - 8, y - 8, 16, 16, circle(5, 8), fill='accent' if i == TROUGH else 'muted', stroke='none')
```

**4px grid.** The checker grid-tests every top-level vertex, and a 10x10 `ellipse` at `(cx-5, cy-5)` is never on it. Draw each dot as a `path()` circle centred in a 16x16 box at `(cx-8, cy-8)`; the stencil's local coordinates map 1:1 to the box, so the dot keeps its exact centre and radius. Column centres (`164, 388, 612, 836, 1060`) and level ys are multiples of 4, so the boxes land on the grid. An unlabelled level (`MED-HIGH`, `MED-LOW`) interpolates to y=140 / 220, also on the grid.

### Pain marker pattern

```python
pain_fill = 'accent@0.10' if skin == 'dark' else 'accent@0.08'
d.shape('pain0', 836 - 92, 312 + OY, 184, 16, fill=pain_fill, stroke='accent@0.50',
        dashed='3 3', rx=2, stroke_width=0.8)
label(d, 836, 324 + OY, 180, 'NO WARNING AT 80%', 'arrow-label', 'accent')
```

The tag and its text are separate cells; select both before moving them by hand.

### Legend

`d.legend()` has no line-with-dot or dashed-tag swatch and puts keys on the `LEGEND` line, so build the strip by hand with the original metrics:

- hairline `d.line(40, 464+OY, 1160, 464+OY, color='ink@0.10', width=0.8, layer='top')`, `LEGEND` eyebrow baseline 480 at x=40;
- sentiment key at x=40: `d.line(40, 496+OY, 56, 496+OY, color='muted', width=1.5, layer='top')` plus `d.path(..., 44, 492+OY, 8, 8, circle(3, 4), fill='muted', stroke='none', layer='top')`;
- trough key at x=220, same with `accent`;
- pain key at x=384: `d.shape(..., 384, 492+OY, 16, 8, fill=pain_fill, stroke='accent@0.50', dashed='3 3', rx=2, stroke_width=0.8, layer='top')`;
- each label 8.5px `node-name` weight 400 `muted`, left-aligned at key x + 24, baseline 500.

## Geometry

- Stage grid: left margin 64px, then 5 columns of 200px with 24px gutters (`col_left = 64 + i·224`, centre `col_left + 100`).
- Sentiment band: 160px tall. Hairlines at the top (`HIGH`), middle (`NEUTRAL`), and bottom (`LOW`) of the band, 80px apart.
- Dot x = the horizontal centre of its stage column. Dot y = the snapped level's hairline y (or the interpolated position for an unlabelled level).
- Row height: enough for one line of text plus, in the `ACTIONS` row only, up to two stacked 16px-tall pain-marker boxes (96px in the example).

## Focal rule

Exactly 2 accent elements: the trough dot + its incoming curve segment (counts as one), and its pain marker(s) (counts as the other). Nothing else on the map is `accent`.

The checker counts accent-outlined vertices and prints `WARN focal accent outlines 3 boxes` for the example: two pain tags plus the pain legend key. That WARN is expected — the two tags are one focal element by this rule, and the legend key is a swatch, not content. A third pain tag would be a real violation.

## Complexity budget

Max 6 stages · max 3 content rows · 5 sentiment levels (ordinal, named — never numeric) · max 2 pain markers · max 2 accent elements.

Port note: the 1200px example frame holds 5 stages (plot right edge 64 + 5·224 − 24 = 1160). A sixth stage at the same pitch needs 224px more page width.

## Anti-patterns

- **No sentiment curve.** If every stage feels the same, or you can't name a feeling, you're drawing a process — use **Process** or **Timeline**.
- **More than 6 stages.** Split into two journeys (e.g. acquisition and retention) rather than cramming a wide funnel into one map.
- **Numeric sentiment axis** (a 0–100 score). Sentiment here is ordinal — five named levels, not a chart of a continuous metric.
- **Emoji as sentiment markers.** Use the named levels and hairlines; emoji don't localize, print, or hold up at small sizes.
- **Multiple personas on one map.** Overlaying two sentiment curves erases both. One map per persona.
- **Pain markers on every stage.** If nothing is un-marked, nothing is focal.
- **Vertical row labels** (`rotation=-90` or `horizontal=0`). Horizontal only, in the left margin — same rule as every other type in this skill.
- **Using it for an internal system flow with no human in it.** No person, no sentiment, no journey map — that's an architecture or data-flow diagram.
- **Connected `edge()`s for the curve.** They snap to dot perimeters, reroute orthogonally when a dot moves, and draw arrowheads. The curve is data; use `line()`.

## What draw.io cannot reproduce

- **Letter-spacing.** The original tracks the eyebrows (0.10–0.18em) and the pain labels (0.02–0.04em). draw.io renders them untracked, so they read slightly tighter; size boxes without tracking.
- **One polyline with round joins.** The original draws the muted curve as a 3-point polyline with `stroke-linejoin="round"`. The port uses one line cell per segment; at the 1.5px width the joins sit under the r=5 dots, so nothing visible changes.
- **Dragging a dot does not bend the curve.** Curve segments are free lines; moving a dot in draw.io leaves the line ends behind. Re-run the script to change a sentiment level.

## Examples

- `examples/example-journey.drawio` — minimal light. *Trial to paid: the first week*, 5 stages, trough at "Hit the limit"; source `examples/src/journey.py`.
- `examples/example-journey-dark.drawio` — minimal dark, same data, built by the same `build(skin)` function.

Not yet ported (original in the source skill's `assets/`):
- `example-journey-full.html` — full editorial: container framing + 3 varied-width summary cards + footer. Build from `d.card()` and the zone primitives.
