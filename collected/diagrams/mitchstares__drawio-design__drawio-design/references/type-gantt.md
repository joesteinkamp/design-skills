# Gantt Chart

**Best for:** project plans and roadmaps — tasks with explicit start and end dates, grouped into phases. Use when the reader needs to see temporal overlap, parallel tracks, and milestone sequencing at a glance.

For task durations, critical paths and total float, use [Schedule network](type-schedule-network.md). Its fixed ES/EF/LS/LF grid and acyclic finish-to-start contract are separate from this view.

A Gantt is a chart, not a schematic: bars, gridlines, month labels and phase bands are plain `shape()` vertices, `line()` cells and `text()` cells, never `node()` boxes or connected `edge()`s. Nothing here drags with an arrow (v1 has no dependency arrows; see Anti-patterns).

## Layout conventions

All coordinates below are the original `0 0 1000 500` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Q2 product launch · 12-week plan', eyebrow='Gantt · Diagram Design')`), so shift every y down by `OY = 80` and make the page `1000 x 600` (500 + 80 title band + 20 bottom margin).

- **Left label column:** x=20–200 (180px). Task names in the `node-name` role at 11px 600 (`size=11, bold=True`). Phase labels as `eyebrow` 7px above each group.
- **Timeline area:** x=200–960 (760px). Time axis runs left→right.
- **Row height:** 40px per task. Each bar occupies h=24px centered in the row (8px top padding), `rx=4`.
- **Time axis:** `arrow-label` role 8px week/month labels at x=200+i×pitch, y=56 (just above first task row): `label(d, x, 56 + OY, 48, 'W3', 'arrow-label', 'muted', 8, align='center')` (see `label()` under Text placement below). A hairline separator at y=64: `d.line(200, 64 + OY, 960, 64 + OY, color='ink@0.20', width=0.8)` (`ink@0.15` in dark).
- **Phase grouping:** a subtle zone rect (same pattern as architecture zone) behind each phase's rows, with an eyebrow label in the top-left margin. Use `ink @ 0.02` fill, `ink @ 0.10` stroke (`ink @ 0.03` fill in dark): `d.shape(id, 12, zy, 976, zh, fill='ink@0.02', stroke='ink@0.10', stroke_width=0.8, rx=6, layer='zones')`. The zone must contain every bar of its phase. Use `shape()` plus a `text()` label rather than `zone()`: `zone()` always puts its label on a mask across the top border, while the Gantt eyebrow sits in the left margin.
- **Focal task bar:** 1 bar in accent fill/stroke (the key deliverable or critical path task): `fill='accent@0.12'` (`accent@0.14` in dark), `stroke='accent'`. All others: `fill='muted@0.15'`, `stroke='muted'`.
- **Today / milestone marker:** optional vertical dashed line in `muted` at the current week x-position (for example `d.line(x, 36 + OY, x, 416 + OY, color='muted', width=1, dashed='4 3')`; the weight and dash are a suggestion, the original does not fix them).

### draw.io additions

- **4px grid.** The checker grid-tests every top-level vertex (bars, masks, zones, swatches), and a pitch such as 760/12 or 63px is not on it. Round each week boundary half-up to the nearest 4px (`int(x / 4 + 0.5) * 4`) and use the *rounded* values for gridlines, axis labels **and** bar ends, so every bar still starts and ends exactly on its gridline (at most 2px off). Never round only the bars: a bar 2px off its own gridline reads as a wrong date. Lines and text are exempt from the grid, but keep them on the rounded boundaries anyway.
- **Gridlines.** The examples use month separators `d.line(x, 36, x, 416, color='ink@0.08', width=0.8, dashed='3 3')` and week gridlines `d.line(x, 60, x, 416, color='ink@0.05', width=0.6)` at every week boundary that is not a month boundary.
- **Masks.** A 15% tint shows the gridlines through it, so each bar gets an opaque `paper` mask of the same size in the `zones` layer, added after the zones and gridlines (z-order inside a layer is insertion order).
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` with `valign='middle'`. The `label()` helper in `examples/src/gantt.py` does this:

  ```python
  def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None):
      h = size + 4
      top = by - 0.35 * size - h / 2
      left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
      return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)
  ```
- **Bars are chart marks.** Use `shape()`, not `node()`; `node()` adds a sublabel/tag structure and a node treatment the bar does not need.

### Task bar pattern

The bar's label is the bar cell's own value, left-aligned 8px in, so it moves with the bar (verified: `extra` overrides the role's `align`).

```python
x, w = wx(start), wx(end) - wx(start)          # rounded week boundaries; duration = (end - start) x pitch
# Opaque paper mask (zones layer) so gridlines don't show through the tint
d.shape(f'mask-{slug}', x, ry + 8, w, 24, fill='paper', stroke='none', rx=4, layer='zones')

# Non-focal task
d.shape(f'bar-{slug}', x, ry + 8, w, 24, fill='muted@0.15', stroke='muted', rx=4,
        value='Task name', role='node-name', color='ink',
        extra={'fontSize': '10', 'align': 'left', 'spacingLeft': '8'})

# Focal task
d.shape(f'bar-{slug}', x, ry + 8, w, 24, fill='accent@0.12', stroke='accent', rx=4,
        value='Key task', role='node-name', color='accent',
        extra={'fontSize': '10', 'align': 'left', 'spacingLeft': '8'})
```

Duration in pixels: `(end_week - start_week) × pitch`. Pitch = timeline_width / total_weeks, then round each boundary as above.

The mask and bar are separate cells, so moving a bar in draw.io leaves its mask behind; select both (or group them) before editing by hand.

### How the shipped example departs from these conventions

`examples/src/gantt.py` reproduces the original `example-gantt.html`, which itself differs from the reference conventions above. Follow the conventions for new diagrams; the example keeps the original's choices:

- Task names are 10px 600, in the left column only (baseline `ROW_Y + 24`), not inside the bars. The focal row's name is `accent`.
- The pitch is 63px for 12 weeks, so the timeline ends at x=956 instead of 960.
- The time axis shows months, not weeks: `node-name` 9px 600 `ink`, centred over each month, baseline y=52. The header rule is at y=60, and a left divider runs x=200, y 36→416.
- Phase eyebrows sit inside their zone, 13px below its top edge, in the left margin.
- The focal bar carries a short mono tag instead of its name: `value='GATE', role='arrow-label', color='accent', extra={'fontSize': '9', 'fontStyle': '0', 'spacingTop': '2'}`.

### Legend

The Gantt legend is its own row under the chart, not `d.legend()` (which puts 12x8 keys on the LEGEND line). Build it by hand:

- hairline `d.line(40, 430, 960, 430, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow 8px `muted`, baseline 446, x=40
- 20x12 keys at y=456, `rx=3`, `layer='top'`, each with an 8.5px `node-name` label (weight 400, `muted`) at x+28, baseline 466: focal bar (`accent@0.12` / `accent`) at x=40, task bar (`muted@0.15` / `muted`) at x=280, phase band (`ink@0.02` / `ink@0.10`, stroke 0.8) at x=368.

## Anti-patterns

- More than 12 tasks (splits into sub-plans or collapses into phase-level view).
- More than 5 parallel tracks per phase (illegible overlap).
- Dependency arrows between tasks in v1 (add only when essential; use the annotation primitive for labels). If you do add one, make it a connected `edge()` between the two bar cells with explicit `exit`/`entry` ports, so it follows the bars when they are dragged.
- Start/end dates in the bar label (put them in the x-axis instead).
- Equal visual weight for all bars (the focal task must stand out).
- A phase zone shorter than its rows (a bar crossing the zone border reads as belonging to the next phase).
- Snapping only the bars to the 4px grid and leaving the gridlines at the exact pitch.

## What draw.io cannot reproduce

- **Letter-spacing.** The tracked eyebrows (`LEGEND` 0.18em, phase labels 0.14em) render untracked.
- **Translucent text.** The original sets phase labels in `ink @ 0.40` (`0.35` dark). draw.io text is composited and the checker only accepts guide colours, so they use the `soft` role (`#5a6580` light / `#949eb2` dark), the guide's quiet-label role and the one `zone()` uses. This is noticeably darker than the original `ink@0.40` (about `#a5a7ad`), but it meets the guide's 4.5:1 text contrast rule, which `ink@0.40` fails.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`.
- **Sub-grid week pitch.** Week boundaries round to the 4px grid (63px pitch → 60/64px columns), at most 2px from the original.
- **Mask grouping.** The paper mask under each bar is a separate cell and does not move with the bar.

## Examples

- `examples/example-gantt.drawio` — minimal light (Q2 product launch, 12 weeks, 3 phases, Design review as the focal gate); source `examples/src/gantt.py`
- `examples/example-gantt-dark.drawio` — minimal dark, built by the same `build(skin)` function

Port notes:

- The original `example-gantt-dark.html` paints its SVG background and label/bar masks in the light paper `#f5f5f5`, so its white task labels, month headers and phase labels vanish. The port resolves `paper` from the dark skin, which matches the reference's dark theme intent.
- The original DESIGN zone is 120px tall and its bottom (y=292) cuts through the Design review bar (272–296). The port makes it 128px so the zone contains all three rows.
- The original paints a `#f5f5f5` rect behind every row label in the left column; on top of the zone tint these show as lighter bands. The port keeps them: one `paper` shape per row (`labelbg-*`, x=20, y=ROW_Y+8+OY, 176×24) on the `zones` layer.
- The original's `example-gantt-full.html` (full editorial) is not ported yet.
