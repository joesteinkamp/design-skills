# Event modeling

**Best for:** showing how commands, resulting domain events, and read models relate across ordered business stages. Use it when the supplied scenario names those elements and their links. The horizontal axis is scenario order unless timestamps or durations are supplied. An illustrative example must say so.

**Not this type:** Use [Sequence](type-sequence.md) for actor lifelines, message calls, and replies in temporal order. Use Data flow for movement or transformation between systems when commands and resulting events are not the question. Use Timeline for dated occurrences without command and projection roles. Do not infer an event store, broker, or persistence mechanism from this view.

All snippets below use the ddio API (`scripts/ddio.py`, see [library.md](library.md)). `OY = 80` is the vertical offset that leaves room for `d.title()` (and the one-line subtitle) at the top of the canvas. The original viewBox is 1200x720, so the draw.io canvas is 1200x800.

Keep the file static and plain: each role box is a real vertex with its labels as child cells, every label is `html=0` text in a house role colour, and each typed link is a connected orthogonal edge with a visible, nonzero straight segment.

## Layout grammar

- Arrange numbered stages left to right. Align **Command**, **Event**, and **Read model** in three fixed horizontal lanes. Within each stage, the command sits above the resulting event, and the read model sits below it.
- A command is an intent/request, named as an imperative. An event is a fact that occurred, named in past tense. A read model is a view or projection, not another event. Show each role explicitly in text (lane label plus the printed ID prefix `CMD-` / `EVT-` / `VIEW-`).
- Draw a directed `emits` link from command to event and a directed `projects` link from event to read model. The diagram claims these links only when supplied by the source. If a link is unknown, label the gap; do not silently connect unrelated marks.
- Stage order does not encode elapsed time. Do not space stages proportionally to time without a measured axis. If a stage branches, split the scenario or use a flowchart for the decision.

### Geometry (the shipped example)

| Element | Position (page px, before `OY`) | Treatment |
|---|---|---|
| Stage header | baseline y 71, x = 64 + 364·i | sans 16px bold, `muted` (focal stage `accent`), text `01  SUBMIT` |
| Stage rule | y 91, width 336 | 2px, `rule-solid` light / `rule` dark (focal stage `accent`) |
| Lane label | baseline 18px above its rule | sans 14px bold `muted`: `COMMAND`, `EVENT`, `READ MODEL` |
| Lane rule | y 191 / 353 / 515, x 64 → 1136 | 1px hairline, same colour as the stage rule |
| Role box | 336 x 92 at y 212 / 372 / 536, columns 364 apart | `paper` fill, 2px stroke, rx 4 |
| Box ID | +16, baseline +28 | sans 14px bold, coloured like the stroke (`CMD-01`) |
| Box name | +16, baseline +62 | sans 16px semibold `ink` (`Submit finding`) |
| Link | box bottom centre → next box top centre | 2px `muted`, open chevron, tip 6px short of the target |
| Footer | rule y 666, caption baseline 699 | sans 12px bold `muted`: `ILLUSTRATIVE FLOW  ·  TIME MOVES LEFT TO RIGHT` |

The original boxes are 90px tall at y 212/374/536. Those are off the 4px grid, so the port uses 92px boxes at 212/372/536 (+`OY`).

Role stroke colours:

| Role | Stroke and ID colour |
|---|---|
| Command | `link` |
| Event | `muted`; the focal event `accent` |
| Read model | stroke `rule-solid` light / `rule` dark; ID `muted` |

### draw.io structure

```python
d = Diagram('event-modeling', 1200, 720 + OY, skin=skin, profile='default')
d.title('From command to read model', eyebrow='Event modeling · Diagram Design')
d.text(40, 80, 680, 20, 'An illustrative three-stage information flow, ordered left to right.',
       role='node-name', size=16, bold=False, color='muted', id='subtitle')

hair = 'rule' if skin == 'dark' else 'rule-solid'

# Lane label + hairline (text_at places a text box so its baseline matches the SVG baseline)
text_at(d, 64, 191 - 18 + OY, 200, 'COMMAND', 14)
d.line(64, 191 + OY, 1136, 191 + OY, color=hair, width=1)

# Stage header + rule
text_at(d, x, 71 + OY, 336, '02  PUBLISH', 16, color='accent')
d.line(x, 91 + OY, x + 336, 91 + OY, color='accent', width=2)

# Role box: a plain rect vertex with the ID and name as child text cells, so they drag together
cmd = d.shape('s1-cmd', x, 212 + OY, 336, 92, fill='paper', stroke='link', rx=4, stroke_width=2)
d.text(16, 14, 200, 18, 'CMD-01', role='node-name', size=14, bold=True, color='link', parent=cmd)
d.text(16, 46, 300, 20, 'Submit finding', role='node-name', size=16, bold=True, color='ink', parent=cmd)

# emits / projects: connected edge, bottom centre -> top centre, open chevron 6px short
e = d.edge(cmd, evt, exit=(0.5, 1), entry=(0.5, 0), width=2, hop=False, id='s1-cmd-emits')
restyle(d, e, endArrow='open', endFill='0', endSize='8', entryDy='-6')
```

- `restyle()` and `text_at()` are small helpers in `examples/src/event-modeling.py`. `restyle()` patches style keys on an edge ddio has already written. ddio's `edge()` has no open-marker or end-gap option (gap: see below).
- The role boxes are drawn with `shape()`, not `node()`. `node()` centres a 12px name and draws a mono tag chip, while this type uses a left-aligned 14px ID line over a 16px name. The checker therefore counts 0 boxes for overflow checks. Size ID and name text with `text_width()` yourself (the child text boxes above are 200 and 300px wide).
- Edge IDs carry the relation (`…-emits`, `…-projects`) in place of the original's `data-event-rel`. Box IDs carry stage and role (`s1-cmd`, `s1-evt`, `s1-view`).

### Machine-readable contract

The original puts `data-diagram-type="event-modeling"`, `data-event-stage`, `data-stage-order`, `data-event-kind`, `data-event-id`, `data-event-rel`, `data-from` and `data-to` on the SVG groups, and `scripts/verify-event-modeling.py` checks them. draw.io cells have no arbitrary attributes in the ddio output, so the port carries the same contract in visible text and cell IDs:

- The stage order is the printed `01` / `02` / `03` header, and the `s1` / `s2` / `s3` ID prefix.
- The role is the lane and the printed ID prefix (`CMD-`, `EVT-`, `VIEW-`), which is unique and printed in the node.
- Each link is a real connected edge (`source` / `target` = the two role vertices of the same stage), and its cell ID ends in `emits` or `projects`.

The structure does not establish that an illustrated business event happened.

## Complexity budget

- At most six stages. The overview uses one command, one event, and one read model per stage. Split richer scenarios into overview and detail views instead of shrinking labels. At six stages on a 1200px canvas, shrink the box width (columns = 336 + 28 gutter), not the font.
- At most two accent uses (the example spends them on the focal stage header and its event). The event and link labels must carry meaning without colour.

## Anti-patterns

- Commands and events in the same lane, or an event named as a future instruction.
- A left-to-right stage layout presented as measured duration.
- A read model shown as proof of persistence, delivery guarantee, or test coverage.
- A generic producer-broker-consumer flow renamed as event modeling with no commands or projections.
- Links drawn as free lines (`d.line()`) instead of connected edges: the boxes then drag away from their arrows.

## What draw.io cannot reproduce

- **Letter-spacing.** The page eyebrow (tracked 0.14em in the original) renders untracked.
- **Page eyebrow and subtitle styling.** The original HTML eyebrow is 12px bold `accent` and the subtitle 20px. `d.title()` draws the library's mono `muted` eyebrow, and the subtitle sits on the canvas at 16px so it fits the 80px title band.
- **Open chevron and target gap.** ddio's `edge()` only writes filled `block` markers that touch the target. The example patches `endArrow=open;endFill=0;endSize=8;entryDy=-6` onto the edge style. draw.io's `open` marker is close to, but not exactly, the original 12x8 two-segment chevron.
- **Data attributes.** The `data-*` contract above has no draw.io equivalent in ddio output (see Machine-readable contract).
- **Off-grid geometry.** 90px boxes become 92px to stay on the 4px grid.

## Examples

- `examples/example-event-modeling.drawio` — minimal light, illustrative three-stage scenario; source `examples/src/event-modeling.py`
- `examples/example-event-modeling-dark.drawio` — the same scenario on the dark skin, same source with `skin='dark'`

Not yet ported (original in the source skill's `assets/`):
- `example-event-modeling-full.html` — full editorial page with reading notes. Add the notes as `d.card()` summaries below the footer.
