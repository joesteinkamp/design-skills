# Timeline

**Best for:** release history, project milestones, incident timelines, roadmaps, changelog visualizations.

A timeline is a chart, not a schematic. The x position of every dot encodes a date, so the baseline, ticks and leaders are plain `line()` cells, the dots are `shape()`/`path()` marks and the labels are `text()` cells. Never use `node()` or connected `edge()`s here: dragging a dot in draw.io would silently falsify the time scale. Move an event by editing its x in the source.

## Layout conventions

All coordinates below are the original `0 0 1000 420` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Product launch · fourteen months', eyebrow='Timeline · Diagram Design')`), so shift every y down by `OY = 80` and make the page `1000 x 520` (420 + 80 title band + 20 bottom margin).

- **Baseline:** horizontal hairline across the middle (`stroke-width=1`): `d.line(80, 240 + OY, 920, 240 + OY, color='muted@0.45', width=1, id='baseline')` (`soft@0.45` in dark).
- **Ticks:** short verticals at time boundaries (quarters, months, sprints, years) and at the start/end caps: `d.line(x, 232 + OY, x, 248 + OY, color='ink@0.20', width=1)`. Date labels go below in the `arrow-label` role (8px mono caps, `soft`): `label(d, x, 260 + OY, "JAN '26", 'arrow-label', 'soft', 8)`.
- **Events:** small filled circles (`r=4`) on the baseline: `d.shape(id, cx - 4, cy - 4, 8, 8, shape='ellipse', fill='ink', stroke='none')`. Labels alternate above and below to prevent collision, connected to the circle with a 1px hairline drop: `d.line(cx, 240 + OY, cx, 296 + OY, color='ink@0.30', width=1)`.
  - Below: leader 240→296, date (8px mono, `muted`) at baseline 312, name (`node-name` 12px 600, `ink`) at 328, optional sublabel (9px mono, `muted`) at 344.
  - Above: leader 184→240, date at 156, name at 172.
- **Major milestones:** `accent` circle (`r=6`) + bold `node-name`-role label; the leader and date turn `accent`, the name stays `ink`. A raised milestone may use a 14px name and a longer leader (160→240; date 128, name 148, sublabel 164).
- **Time scale must be honest:** if intervals are non-equal, space the circles non-equally. Don't fake linear spacing for aesthetics. Break the axis visibly if a region is too dense.
- **Year watermarks (optional):** huge faint year numerals behind the baseline (72px mono 600) mark which side of a year boundary an event sits on. See draw.io additions for how to paint them.

### draw.io additions

- **4px grid.** The checker grid-tests every top-level vertex, dots included. Choose the time→x mapping so dot centres are multiples of 4, or round each event's x half-up to 4px (`int(x / 4 + 0.5) * 4`, at most 2px off) and move its leader and labels with it. An `r=4` dot is then an 8x8 box at `cx - 4`, which is on grid.
- **Off-grid radii.** An `r=6` dot needs a 12x12 box at `cx - 6`, which is off grid. Draw it as a `path()` circle centred in a 16x16 on-grid box so the centre stays exact:

  ```python
  cmds = [('M', 2, 8), ('A', 6, 6, 0, 1, 1, 14, 8), ('A', 6, 6, 0, 1, 1, 2, 8), ('Z',)]
  d.path(id, cx - 8, cy - 8, 16, 16, cmds, fill='accent', stroke='none')
  ```

  Keep `stroke='none'` on milestone dots: the checker's focal counter counts accent *outlines*, and the accent fill is the milestone signal.
- **Z-order.** Lines are in the `zones` layer and dots in `nodes`, so a leader that starts at the baseline is hidden under its dot, as in the original. Legend dots go in `top` (`layer='top'`) with the legend text.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` with `valign='middle'`, width `snap(text_width(...) + 8)`, centred on the dot x. See the `label()` helper in `examples/src/timeline.py`.
- **Year watermarks.** `text()` always lands in the `top` layer, which would paint the watermark over the event labels, and text cannot be translucent (`ink@0.06` composites to a hex that is not a guide colour). Use a `shape()` value in the `zones` layer with the `paper-2` role, which is within a few levels of the original tint in both skins:

  ```python
  d.shape('year-2025', 60, 356, 184, 76, fill='none', stroke='none', value='2025', role='sublabel',
          color='paper-2', extra={'fontSize': '72', 'fontStyle': '1', 'align': 'left'}, layer='zones')
  ```

  Add the watermarks before any line so they sit behind the baseline.

### Legend

Build the legend by hand: `d.legend()` draws 12x8 rect keys, and a timeline needs dot keys.

- hairline `d.line(40, 376 + OY, 960, 376 + OY, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow 8px `muted`, baseline 392, x=40
- key dots centred on y=408: event `r=4` `ink` at x=52, milestone `r=6` `accent` at x=148 (16x16 `path()` box)
- labels 8.5px `node-name` weight 400 (`bold=False`) `muted` at baseline 412: "Event" at x=68, "Major milestone" at x=164
- the honesty note in italics at x=296: "Spacing is proportional to real elapsed time." (`italic=True`)

## Anti-patterns

- Equal-spacing events that aren't equally spaced in time.
- Missing axis labels ("what unit is this?").
- Crowded labels without vertical offset — illegible.
- Wiring dots and labels with `node()`/`edge()` so they drag: a moved dot is a wrong date.
- Rounding a dot to the grid but leaving its leader and labels at the exact x.

## What draw.io cannot reproduce

- **Letter-spacing.** The tracked dates (0.14em) and `LEGEND` (0.18em) render untracked.
- **Translucent text.** The year watermarks (`ink @ 0.06`) use the opaque `paper-2` role instead.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`.
- **Off-grid circles as ellipses.** `r=6` dots are stencil paths rather than draw.io ellipses, so in the editor they resize as a path, not as an ellipse.

## Examples

- `examples/example-timeline.drawio` — minimal light (product launch over fourteen months, five events, two accent milestones); source `examples/src/timeline.py`
- `examples/example-timeline-dark.drawio` — minimal dark, built by the same `build(skin)` function

Port notes:

- The dark original strokes the baseline in `rgba(150,146,138,0.45)`, which is not a guide colour; the port uses `soft@0.45`.
- In the original the Design v3 leader starts at y=160, just above the "complexity budget" baseline (164), so it touches the sublabel. The port keeps that geometry.
- The original's `example-timeline-full.html` (full editorial) is not ported yet.
