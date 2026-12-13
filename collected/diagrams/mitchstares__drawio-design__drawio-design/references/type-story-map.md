# User Story Map

**Best for:** the Jeff Patton user story map. It answers "what is the whole story, and where do we cut the first release?" Narrative order runs left to right; priority runs top to bottom. The **release cut** is the editorial point of the diagram: a map without one is just a backlog in a grid.

This is neither **Kanban** nor **User journey**, and the distinction is load-bearing:

- **Kanban** shows *state*. Columns are Todo/Doing/Done, there is no narrative order and nothing to slice.
- **User journey** shows *one persona's feelings* across stages via a sentiment curve.
- A **story map** has neither state nor sentiment. Its columns are **narrative order** and its rows are **release slices**. If you aren't slicing releases, use one of those two instead.

In draw.io: no `edge()` calls. Activities, steps and stories are plain `shape()` vertices; every card is **one vertex** whose title, sublabel and (on the risk card) `RISK` tag are child cells, so a story drags as a unit when someone moves it to another slice by hand. Bands, separators, the release cut and the legend are `shape()` / `line()` / `text()` cells.

## Layout conventions

All coordinates below are the original `0 0 1032 540` frame. On a draw.io page the title and eyebrow sit on the canvas (`d.title('Reporting, first release', eyebrow='User story map · Diagram Design', x=32)`), so shift every y down by `OY = 80` and make the page `1032 x 620`.

Vertical stack, top to bottom:

1. **Backbone** — up to 5 activities in left-to-right narrative order, as wide header cards (200 x 64, `rx=6`, `ink @ 0.05` fill, `muted` stroke), 24px gutters (x = 128, 352, 576, 800). Each card: the activity name in the `node-name` role, 12px, weight 600, centred at baseline 28px in, above an `eyebrow`-role 8px uppercase eyebrow (`ACTIVITY 1` … `ACTIVITY 5`) at baseline 48px in.
   ```python
   cid = d.shape(f'activity-{i+1}', x, 40 + OY, 200, 64, fill='ink@0.05', stroke='muted', rx=6)
   label(d, 100, 28, 184, name, 'node-name', 'ink', 12, align='center', bold=True, parent=cid)
   label(d, 100, 48, 184, f'ACTIVITY {i+1}', 'eyebrow', 'muted', 8, align='center', bold=False, parent=cid)
   ```
2. **Walking skeleton row** — directly under each activity, its user *steps* as smaller cards (168 x 32 at activity x + 16, `rx=4`, white fill, `ink` stroke at 0.8), `node-name` family 12px weight 400, left-anchored 12px in at baseline 20. One or two per activity at y = 120 and 160; reserve room for two so every activity's row bottom aligns even when it only has one step.
   ```python
   cid = d.shape(key, x + 16, 120 + 40*k + OY, 168, 32, fill=white, stroke='ink', stroke_width=0.8, rx=4)
   label(d, 12, 20, 150, 'Search datasets', 'node-name', 'ink', 12, bold=False, parent=cid)
   ```
3. **Release slices** — horizontal bands below the skeleton row (80px tall at y = 216, 296, 376; x=32, w=968), each with an `eyebrow`-role 8px uppercase label (`MVP`, `RELEASE 2`, `LATER`) at x=48 in the 96px left margin, baseline band y + 44. Band background alternates `ink @ 0.02` / none: `d.shape('band-mvp', 32, 216 + OY, 968, 80, fill='ink@0.02', stroke='none', layer='zones')`. Inside each band, story cards (168 x 48, `rx=4`, at band y + 16) sit in their activity's column: title in the `node-name` role, 12px, weight 600, baseline 18px in, plus a `sublabel`-role 9px estimate/ticket sublabel (e.g. `RPT-114 · 3pt`) at baseline 34.
   ```python
   cid = d.shape(key, x + 16, band_y + 16 + OY, 168, 48, fill=white, stroke='ink', rx=4)
   label(d, 12, 18, 160, 'Keyword search', 'node-name', 'ink', 12, bold=True, parent=cid)
   label(d, 12, 34, 100, 'RPT-101 · 3pt', 'sublabel', 'muted', 9, parent=cid)
   ```
   Whenever any slice has a gap (an activity with no card in that row), add `rule` hairline column separators (0.8px, dashed `4 4`, `ink@0.10`) running from just under the backbone (y=108) down to the bottom of the last slice (y=456), between columns (x = 116, 340, 564, 788, 1012). They go on the `zones` layer, so they draw before the cards: `d.line(x, 108 + OY, x, 456 + OY, color='ink@0.10', width=0.8, dashed='4 4')`. Without them a gappy grid reads as scattered rather than mapped to its activity.
4. **The release cut line** — a full-width horizontal `accent` rule (1.5px) immediately under the MVP band, with a masked `arrow-label`-role 8px label `RELEASE CUT` at its right end. This is accent element one.
   ```python
   d.line(32, 296 + OY, 1000, 296 + OY, color='accent', width=1.5, layer='top')
   d.text(736, 278 + OY, 104, 8, 'RELEASE CUT', role='arrow-label', color='accent', align='center', size=8,
          bold=False, mask=True)   # 104x8 paper strip: hides the separator, not the cut
   ```
5. **Legend** — horizontal strip at the bottom per the global rule, built by hand (16 x 8 keys, 200px pitch, like the original rather than `d.legend()`): hairline `d.line(32, 480 + OY, 1000, 480 + OY, color='ink@0.10', width=0.8, layer='top')`, `LEGEND` eyebrow at baseline 496, then a key for the default story card, one for the highest-risk treatment, and a 32px accent line for the release cut, labels in `node-name` 8.5px weight 400 `muted` 24px right of the key (48px for the line).

**Text placement.** `d.text()` places a box, not a baseline. For an SVG baseline `by` and size `fs`, use a box of height `fs + 4` centred at `by - 0.35*fs` (the `label()` helper in `examples/src/story-map.py`, which takes `parent=` for card-relative text).

**White fill.** Card fill is `'#ffffff'` in light and `'paper-2'` in dark (the original's `#393e53`).

## Focal rule

Exactly 2 accent elements: the release cut line with its `RELEASE CUT` label (counts as one), and the single riskiest story card — drawn with `accent @ 0.05` fill (`accent @ 0.10` in dark), `accent` dashed `'4 4'` stroke, and a small rectangular `RISK` tag (`rx=2`, matching the type-tag primitive) — counts as the other. Nothing else on the map is `accent`.

```python
cid = d.shape(key, 816, 312 + OY, 168, 48, fill='accent@0.05', stroke='accent', dashed='4 4', rx=4)
...title / ticket children as above...
d.shape(f'{cid}-risk', 120, 24, 40, 12, fill='none', stroke='accent', stroke_width=0.8, rx=2,
        value='RISK', role='eyebrow', color='accent', extra={'fontSize': '8', 'fontStyle': '0'})
_child(d, 'nodes', cid)   # shape() has no parent=: re-parent the tag to the card
```

`_child(d, layer, pid)` rewrites the last cell on that layer from `parent="1"` to `parent="<pid>"`; the coordinates given to it are already card-relative (same workaround as `kanban.py` and `db-schema.py`).

## Complexity budget

- Max 5 activities, max 3 release slices, max 12 story cards total, max 4 cards per slice.
- Max 2 accent elements (the release cut counts as one; the riskiest card counts as the other).
- Over budget on a single activity or slice → split into one map per activity, or collapse a slice into a count card rather than listing every item.
- Story titles fit about 26 characters at 12px weight 600 in a 168px card (the checker's 0.60em budget wants ~158px for `Natural-language query`; the title box is 160 wide, 12px inset). Longer titles → shorten them, not the font.

## Anti-patterns

- **No release cut.** A map with no cut line is a backlog in a grid, not a map — the cut is the whole point.
- **Columns ordered by priority instead of narrative sequence.** The backbone is a story, left to right, in the order the user experiences it — not a ranked list.
- **Story cards that are features, not user-visible outcomes.** "Add a chart" is a story; "Refactor the charting service" is not — it belongs in a backlog ticket, not the map.
- **Slices named by date instead of by outcome.** `MVP` / `RELEASE 2` / `LATER` describe scope; `Q3` / `Q4` describe a calendar and drift the moment the schedule slips.
- **More than 3 slices.** Beyond MVP, next, and later, nobody believes the ordering — collapse the tail into "Later."
- **Mixing two personas in one map.** One map per persona, same as user journey.
- **Adding state columns.** That turns it into a kanban board — this type has no state.
- **Adding a sentiment curve.** That turns it into a user journey — this type has no feelings axis.
- **Connectors between cards.** Order is carried by position (column = narrative, row = slice); no `edge()` calls.
- **Free-floating card text.** Titles, tickets and the `RISK` tag must be children of their card vertex, or they stay behind when a story is dragged into another slice.

## What draw.io cannot reproduce

- The dotted paper pattern behind the original SVG is dropped (no pattern fills; the page is flat `paper`).
- Letter-spacing on the eyebrows (`ACTIVITY n`, slice labels, `RELEASE CUT`, `RISK`, `LEGEND`) renders untracked.
- The bands, separators and release cut are free-standing cells, not a draw.io table or swimlane: dragging a story to another slice is a manual move with no snapping to the band.

## Examples

- `examples/example-story-map.drawio` — minimal light. *Reporting, first release*: four activities (`Find the data`, `Build the report`, `Share it`, `Trust it`), MVP/Release 2/Later slices, release cut under MVP, `Row-level permissions` flagged as the riskiest story. Source: `examples/src/story-map.py`.
- `examples/example-story-map-dark.drawio` — minimal dark, same data, from the same `build(skin)`.
- The original's full-editorial variant (`example-story-map-full.html`: container framing + 3 summary cards of varied widths + footer) is not ported; build it with `d.card()` for the summary cards if needed.
