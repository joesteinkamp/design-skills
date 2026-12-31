# Kanban Board

**Best for:** a snapshot of work-in-progress by state — what is queued, what is moving, what is stuck, and where the WIP limit is being breached. This is a *state census*, not a flow: a kanban board has **no connectors at all**. That is exactly what separates it from swimlane (lanes plus a flow crossing them, with handoffs as the load-bearing edges) and from process (ordered steps with directional handoffs). If the diagram needs an arrow anywhere, it isn't a kanban board anymore — reach for swimlane or process instead.

In draw.io: no `edge()` calls anywhere. Columns, chips and rules are plain `shape()` / `line()` cells; each card is **one vertex** whose title, sublabel and (when blocked) accent bar are child cells, so a card drags as a unit when someone moves it to another column by hand.

## Layout conventions

All coordinates below are the original `0 0 1120 440` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Platform team board', eyebrow='Kanban · Diagram Design', x=32)`, `x=32` so the title lines up with the first column), so shift every y down by `OY = 80` and make the page `1120 x 520`.

- **Up to 5 vertical columns of equal width (240px), 32px gutters** (x = 32, 304, 576, 848, 1120). Column background is `ink @ 0.02`, `rx=8`, no column border:
  `d.shape(f'col-{slug}', x, 40 + OY, 240, 324, fill='ink@0.02', stroke='none', rx=8, layer='zones')`.
- **Header band per column:** column name in the `node-name` role, 12px, weight 600, anchored left at `x + 16`, baseline y=60. A right-anchored **WIP chip** — a rectangular tag (`rx=2`, **never** a pill) holding `n/limit` in the `eyebrow` role at 8px — or bare `n` on a queue or terminal column, which carries no limit. Every in-process column states one. The chip is a single `shape()` whose value is the count, so the text moves with the box:
  `d.shape(f'wip-{slug}', x + 184, 48 + OY, 40, 16, fill='none', stroke='ink@0.40', stroke_width=0.8, rx=2, value='2/3', role='eyebrow', color='muted', extra={'fontSize': '8', 'fontStyle': '0'})`.
  A hairline rule sits directly under the header band, full column width: `d.line(x, 76 + OY, x + 240, 76 + OY, color='ink@0.20', width=1)`.
- **Cards:** the node-box pattern at `rx=6`, column width minus 16px padding on each side (208px), 56px tall, 12px vertical gap between cards (pitch 68, first card at y=88). Content: title in the `node-name` role, 12px, weight 600, baseline 22px into the card, and a `sublabel`-role 9px `muted` line for `TICKET-ID · owner` (e.g. `AVA-214 · nadia`), baseline 38px in. Text starts 12px from the card's left edge (16px on a blocked card, clearing the bar).
- **Drawing order:** ddio's z-order is fixed (zones → edges → nodes → top), so put column fills on `layer='zones'`, and the header rules on the default `zones` layer after them; cards, chips and their children go on `nodes`; the legend goes on `top`.
- **Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (the `label()` helper in `examples/src/kanban.py`, which also takes `parent=` for card-relative text).

### Card pattern

```python
STATES = {   # (fill, stroke, dash) — light skin; see the table below for dark
    'default': ('#ffffff', 'ink', None),          # 'paper-2' in dark
    'blocked': ('accent@0.05', 'accent', '4 4'),  # 'accent@0.10' in dark
    'waiting': ('ink@0.02', 'ink@0.20', '4 3'),
    'done':    ('ink@0.05', 'muted', None),
}
fill, stroke, dash = STATES[state]
cid = d.shape(key, x, y, 208, 56, fill=fill, stroke=stroke, dashed=dash, rx=6)
tx = 12
if state == 'blocked':
    d.shape(f'{key}-bar', 0, 0, 4, 56, fill='accent', stroke='none')   # card-relative coords
    _child(d, 'nodes', cid)   # re-parent: shape() has no parent= (see below)
    tx = 16
label(d, tx, 22, 208 - tx - 8, 'Postgres 16 upgrade', 'node-name', 'ink', 12, bold=True, parent=cid)
label(d, tx, 38, 208 - tx - 8, 'AVA-118 · sam', 'sublabel', 'muted', 9, parent=cid)
```

`_child(d, layer, pid)` rewrites the last cell on that layer from `parent="1"` to `parent="<pid>"`; coordinates given to it are already relative to the card. The same workaround is used in `db-schema.py`.

Cards use `shape()` plus child `text()` cells rather than `node()`: `node()` centres the name/sublabel block vertically and pads 8px, which puts the text about 3px low and 4px left of the original's left-anchored 12px inset.

## Card states — the type's semantic vocabulary

Every card renders in exactly one of four states. Document and use all four when the board has enough cards to show them:

| State | Fill (light / dark) | Stroke | Extra |
|---|---|---|---|
| `default` | `#ffffff` / `paper-2` | `ink` | — |
| `blocked` | `accent@0.05` / `accent@0.10` | `accent` (full opacity) dashed `'4 4'` | 4px `accent` bar on the card's left edge (child cell) |
| `waiting / external` | `ink@0.02` | `ink@0.20` dashed `'4 3'` | — |
| `done` | `ink@0.05` | `muted` | — |

These map directly onto the node-treatment table in [style-guide.md](style-guide.md#node-type--treatment) (`security` → blocked, `optional` → waiting/external, `store` → done) — the board reuses the system's existing semantic fills rather than inventing new ones. Note blocked uses a **full-opacity** accent stroke, not the `security` treatment's `accent@0.50`, so pass the colours explicitly rather than `d.skin.treatment('security')`.

## Over-limit column

When a column's card count `n` exceeds its stated `limit`, the WIP chip's stroke and text go `accent` (`stroke='accent', color='accent'`). That plus one blocked card is the full 2-accent budget for the diagram — don't spend the budget anywhere else.

Chip text on a within-limit column is `muted`. The original paints it `ink @ 0.80`; draw.io text is never translucent and the checker rejects the composited colour as off-palette, and `muted` is the nearest role in both skins.

## Legend

Built by hand, not with `d.legend()` (which uses 12x8 keys packed after the label). Match the original row:

- hairline `d.line(32, 388 + OY, 1088, 388 + OY, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow, 8px `muted`, baseline 404, x=32
- five 16x8 keys at y=416, x = 32 + 200·i, `layer='top'`, each in the matching card state (default, blocked, waiting / external, done) plus the over-limit chip key (`fill='none', stroke='accent', rx=2, stroke_width=0.8`); labels in `node-name` 8.5px weight 400 `muted` at key x + 24, baseline 424.

## Complexity budget

- Max 5 columns, max 4 cards per column, max 12 cards total.
- Max 2 accent elements (the over-limit chip counts as one; a blocked card counts as one).
- Over budget on a single column → aggregate the backlog into one count card (`+14 more`) rather than listing every item.

The checker's `focal` rule counts every accent-stroked vertex, so the legend's blocked and over-limit keys push it to 4 and it prints `WARN focal accent outlines 4 boxes`. That warning is expected for this type when the legend shows both accent states; the diagram itself still spends only 2.

## Anti-patterns

- **Drawing arrows between cards.** A board shows state, not flow — if the flow itself needs to be visible, use swimlane or process instead. No `edge()` calls.
- **More than 4 cards in a column.** Aggregate into a count card; don't let a column run off the canvas.
- **One card per person.** That's an org chart wearing a kanban skin.
- **In-process columns without WIP limits.** The limit is half the point of the type — a column work flows *through* with no stated limit can't show that it's over budget. The entry queue and the terminal column are the exception: nothing is constrained by holding more done work, so they show a bare count.
- **Accenting every blocked card.** One or two blocked cards read as signal; a column full of accent reads as noise and erases the focal rule.
- **A "Done" column that grows without bound.** Cap it and note the archive point in the sublabel or a footnote — an unbounded Done column just becomes a second Backlog.
- **Pill-shaped WIP tags.** The chip is a rectangle at `rx=2` (`arcSize=4; absoluteArcSize=1`), matching the type-tag primitive in the node box — pills read as status badges from an unrelated design language. Never `rounded=1` without `absoluteArcSize`, which draw.io turns into a near-pill on a 16px-tall box.
- **Free-floating card text.** Title and sublabel cells must be children of the card vertex; top-level text stays behind when the card is dragged to another column.

## What draw.io cannot reproduce

- The dotted paper pattern behind the original SVG is dropped (no pattern fills; the page is flat `paper`).
- The `LEGEND` eyebrow's 0.18em tracking renders untracked (no letter-spacing).
- `ink @ 0.80` chip text becomes `muted` (text cannot be translucent).
- The blocked bar is a separate child rect, as in the original; moving the card moves it, but resizing the card in draw.io does not stretch the bar's height.

## Examples

- `examples/example-kanban.drawio` — minimal light. Platform-team board: Backlog (3), In progress (4/3, over limit), Review (2/3), Done (2), one blocked card, one waiting card. Source: `examples/src/kanban.py`.
- `examples/example-kanban-dark.drawio` — minimal dark, same data, from the same `build(skin)`.
- The original's full-editorial variant (`example-kanban-full.html`: container framing + 3 summary cards + footer) is not ported; build it with `d.card()` for the summary cards if needed.
