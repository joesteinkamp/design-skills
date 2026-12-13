# Sequence

**Best for:** request/response flows, protocol exchanges, multi-actor interactions over time, API call traces, incident reconstructions, auth/token refresh paths with branching.

All snippets below use the ddio API (`scripts/ddio.py`, see [library.md](library.md)). `oy` is the vertical offset that leaves room for `d.title()` at the top of the canvas (about 80px).

## Layout conventions
- Actors as boxes in a horizontal row at the top. Each actor is a real `d.node()` vertex, so it carries its tag and sublabel when dragged.
- **Lifelines**: dashed vertical lines descending from each actor to the bottom.
- Messages: horizontal arrows between lifelines; time flows top→down.
- **Activation bar**: narrow rectangle (`w=8`, muted fill, 0.8 hairline stroke) on a lifeline spanning the interval that actor holds control. Stack for nested calls.
- Self-messages: short U-shaped loop returning to the same lifeline; label right of the loop.
- Return messages: **dashed** stroke + **filled** marker (never open). Prefer muted; optionally match the originating call color when pairing multi-hop stacks. Headline success may use solid coral (see Message kinds).
- Coral on the primary success response or headline message — one, maybe two. Actor focal strokes do not count toward the coral message budget.
- When the flow **branches** (valid vs invalid token, retry, optional step), draw a **combined fragment** frame — do not invent free-floating if/else arrow clusters.

### draw.io structure
- Actors: `d.node(id, x, y + oy, w, 56, name, sub=..., kind=..., tag=...)`. Use the node treatments (`focal`, `external`, `input`, `optional`, ...) exactly as the original assigns them. Snap x/y/w to the 4px grid.
- Lifelines, activation bars and messages are **not** connected to the actor vertices. A message runs between lifelines, not between boxes, so it uses free ends (`src=None, dst=None, src_point=..., dst_point=...`). This means a dragged actor does not pull its lifeline or messages with it; in draw.io, select the column (actor + lifeline + bar) to move it. That is the accepted trade-off: connecting messages to the actor boxes would route them to the box edges and break the time axis.
- Give every message `hop=False`. Messages cross lifelines by design, and line-jump arcs on every crossing are noise.

## Message kinds

| Kind | Stroke | Marker | When | ddio |
|---|---|---|---|---|
| Call (sync) | solid muted or link-blue | filled | Request that expects a reply | `kind='default'` or `kind='link'` |
| Return | **dashed** muted (or match call color) | filled | Reply to a sync call — never solid | `dashed=True` (gives `5 4`) |
| Async / fire-and-forget | dashed muted | **open** arrowhead | Beacons, events, one-way notify | `dashed=True, end='open'` |
| Headline success | solid accent (≤1–2 messages) | accent filled | Primary happy-path response only | `kind='accent', width=1.4` |

A message helper keeps every call on one baseline and puts the label 12px above the stroke on a paper mask (the library's arrow-label default):

```python
m = lambda x1, y, x2, label, **k: d.edge(None, None, label,
        src_point=(x1, y + oy), dst_point=(x2, y + oy),
        hop=False, label_offset=(0, -12), **k)
m(128, 176, 352, 'GET /articles/slug', kind='link')        # call, link-blue
m(580, 352, 356, '200 · HTML + max-age', dashed=True)       # return, dashed + filled
m(348, 408, 128, '200 · edge-cached', kind='accent', width=1.4)  # headline success
```

**Label colour.** A message label takes the message's stroke colour when the stroke is `link` or `accent` (so `GET /ARTICLES/SLUG` is blue and `200 · EDGE-CACHED` is coral); otherwise it stays muted. Pass `label_color=` with the stroke role:

```python
m(128, 176, 352, 'GET /articles/slug', kind='link', label_color='link')
m(348, 408, 128, '200 · edge-cached', kind='accent', width=1.4, label_color='accent')
```

The example predates 0.2 and patches the label `fontColor` in `d.layers` with a `recolor()` helper; new diagrams should use `label_color=`.

A call ends on the lifeline centre (`CX`); the bar opens 4px below it, so the arrowhead meets the top of the bar. A return leaves from the bar edge (`CX±4`) and ends on the caller's bar edge or lifeline. The next call out of an active actor starts at `CX`.

Label position: `label_pos=0` centres the label on the message. When the midpoint sits on a third lifeline (long messages that cross other actors), move it into a clear gap with `label_pos` (−1..1 along the edge) rather than letting the mask cover a lifeline. The original places `PAGEVIEW BEACON` between the Astro and Analytics lifelines for this reason. In ddio: `m(128, 464, 800, 'pageview beacon', dashed=True, label_pos=0.69)` — the midpoint is x=464 and the half-length 336, so (696−464)/336 ≈ 0.69 centres the label at x=696.

### Self-message

A U-shaped loop to the right of the bar, with explicit bend points and the label right of the loop:

```python
d.edge(None, None, 'render MDX',
       src_point=(588, 284 + oy), dst_point=(588, 316 + oy),
       points=[(624, 284 + oy), (624, 316 + oy)],
       hop=False, label_pos=0, label_offset=(48, 0))
```

### Open arrowhead (async)

Use the open head for fire-and-forget only. Do not fill it — the hollow head is the async signal. Return messages keep the **filled** marker even when dashed.

Pass `end='open'` (it writes `endArrow=open;endFill=0`):

```python
eid = m(128, 464, 800, 'pageview beacon', dashed=True, end='open')
```

The shipped `example-sequence` keeps the filled head on `PAGEVIEW BEACON` to match the original example (which predates this rule); new diagrams should use the open head.

The draw.io `open` marker is a two-stroke chevron in the edge's stroke colour, the equivalent of the original `<polyline fill="none">` marker. Dark mode: `muted` inverts with the skin, so nothing else changes.

## Combined fragments (`alt` / `opt` / `loop`)

Use a rectangular **frame** that spans only the lifelines participating in the branch. Operator label uses the `eyebrow` role, uppercase, in a small tab at the top-left of the frame. Time still flows top→down inside the frame.

### Frame primitive (shared)

There is no fragment helper in ddio; build it from `shape()`, `text()` and `line()`. Put the frame on the `zones` layer so messages and activation bars draw over it.

```python
# Frame: light ink wash + hairline, rx=4
d.shape('frag', X, Y, W, H, fill='ink@0.04' if skin == 'dark' else 'ink@0.02',
        stroke='ink@0.22', rx=4, layer='zones')
# Operator tab, 40x16, paper fill, mono caps label centred in it
d.shape('frag-tab', X, Y, 40, 16, fill='paper', stroke='ink@0.22', rx=2,
        value='ALT', role='eyebrow', color='muted', layer='zones')
```

Dark mode: the roles invert with the skin, so only the frame fill changes, to `ink @ 0.04` from `ink @ 0.02`. Stroke stays `ink @ 0.22`, tab fill stays `paper`, tab text stays `muted`.

Do not use `d.zone()` for a fragment: a zone puts its label on a mask across the top border, not in a top-left tab, and its defaults (`ink@0.10` stroke, rx=8) do not match the fragment spec.

If the frame should drag as one piece, select frame, tab and guards and group them in draw.io (or give the tab and guards `parent=` the frame id: `shape()` and `text()` both take it, with coordinates relative to the frame; `line()` does not, so the divider stays a free cell).

### Operators

| Operator | Regions | Divider | Guard label |
|---|---|---|---|
| `opt` | 1 | none | `[if condition]` under the tab (`arrow-label` role, 8px) |
| `alt` | **2 max** | dashed horizontal hairline across the frame | `[guard]` on region 1; `[else]` (or a second guard) on region 2 |
| `loop` | 1 | none | `[for each item]` or `[retry ≤ 3]` under the tab |

### Guard + divider primitives

```python
# Guard: left-aligned inside the frame, mono, lower case kept (no upper=True)
d.text(X + 12, GUARD_Y - 8, text_width('[token valid]', 8, mono=True) + 4, 12,
       '[token valid]', role='arrow-label', color='muted')
# alt region divider
d.line(X + 8, DIV_Y, X + W - 8, DIV_Y, color='ink@0.20', dashed='4 3', layer='zones')
```

`text()` places a box, not a baseline: for an SVG baseline at `GUARD_Y` with an 8px font, the box top is `GUARD_Y - 8` (see library.md, draw.io facts).

### Fragment layout rules
- Frame left/right inset ≥12px from the outermost participating lifeline centers (so activation bars stay inside the frame).
- ≥24px between consecutive message y-levels inside a region (4px grid).
- Guard sits in the first ~20px under the tab; first message in that region is ≥24px below the guard baseline.
- Divider y on the 4px grid; ≥16px clear of messages above and below.
- Nested fragments: **max 1 level**. Prefer two separate diagrams over deep nesting.
- Default: **one** fragment per diagram. A second only if both stay under the complexity budget.
- Coral stays on **one** headline success message across the whole diagram (usually the happy-path return inside the first `alt` region, or the final success outside a loop). Do not coral both `alt` branches.

### Out of scope (do not invent)
- `par`, `critical`, `break`, `ref`, and other UML operators — second PR if needed.
- Participant create/destroy, found/lost messages, duration timing bars.
- draw.io's own UML sequence stencils (`umlLifeline`, `umlFrame`, `umlActor`). They carry their own geometry and look; build from the primitives here so the editorial style holds.

## Complexity budget (sequence-specific)
- Max lifelines: 5 (same as the §7 budget table in [layout-budget.md](layout-budget.md#complexity-budget-per-diagram)).
- Max messages (arrows): 12.
- Max combined fragments: 1 (hard default); 2 only if each is a single-region `opt`/`loop`.
- Max `alt` regions: 2.
- Max fragment nesting depth: 1.
- Max coral elements: 2 (prefer 1 for fragment diagrams).

If you exceed, split: overview (happy path) + detail (failure / refresh path). In draw.io the split can be two pages of one `.drawio` file, or two files.

## Lifeline primitive
```python
d.line(CX, TOP + oy, CX, BOTTOM + oy, color='ink@0.22', dashed='3 3', id=f'life-{i}')
```
`line()` goes on the `zones` layer by default, so activation bars and messages draw over it. Start it at the bottom edge of the actor box. (The original SVG uses `ink @ 0.20`; `0.22` matches the finished example and the difference is not visible.)

## Activation bar primitive
```python
d.shape('act-cf', CX - 4, TOP + oy, 8, H, fill='ink@0.06', stroke='muted', stroke_width=0.8)
```
The bar sits on the `nodes` layer, above the lifeline. Snap `TOP` and `H` to the 4px grid. A bar starts 4px below the message that opens it and ends 4px below the return that closes it, as in the original (`y=176` call, bar `180..412`, return at `y=408`).

## Legend

Use `d.legend()` for the standard swatches (`'focal'`, `'arrow-link'`, `'arrow-dashed'`, `'arrow-accent'`). The activation bar is not a legend kind, but `legend()` accepts a dict swatch, so the whole row keeps the original order (Focal actor, Activation, HTTP request, Return / async, Primary response) in one call:

```python
d.legend([('focal', 'Focal actor'),
          ({'fill': 'ink@0.06', 'stroke': 'muted', 'w': 4, 'h': 16, 'rx': 0}, 'Activation'),
          ('arrow-link', 'HTTP request'), ('arrow-dashed', 'Return / async'),
          ('arrow-accent', 'Primary response')], y=616, x=56)
```

The bar is 16 high, not the original 18, so it stays on the 4px grid. Two small differences from the original remain: a dict swatch draws a 1px stroke (the bar uses 0.8), and the `arrow-accent` sample is 1.2 wide, not the headline's 1.4. If those matter, build the row by hand with the metrics `legend()` uses: the bar is `shape(cx, y, 4, 16, fill='ink@0.06', stroke='muted', stroke_width=0.8, layer='top')` with its `text()` at `cx+12`; each arrow sample is a free-ended `edge()` from `(cx, y+8)` to `(cx+24, y+8)` with `hop=False` and its text at `cx+32`; advance `cx` by text width + 24. The example predates 0.2 and builds the row this way (`examples/src/sequence.py`). `legend()` has no open-head kind, so an async swatch, when the diagram uses one, is a free-ended `edge(..., dashed=True, end='open', hop=False)` placed by hand.

## Anti-patterns
- Message arrow pointing *upward* (reverses time — never). In draw.io, keep `src_point` and `dst_point` on the same y.
- Activation bars that never close.
- Labels sitting over another lifeline — shorten or shift y into a gap (or move the label with `label_pos`).
- Swimlane-style lanes instead of lifelines (different grammar).
- Drawing `if/else` as two free-floating arrow clusters with **no** fragment frame.
- Nested `alt` inside `alt` (split into two diagrams).
- Fragment operator label in the `node-name` sans family — must be mono (`eyebrow`): `ALT` / `OPT` / `LOOP`.
- Coral on both `alt` branches.
- Frame that covers actors with no messages inside the fragment.
- Filled arrowhead on async fire-and-forget (use open marker).
- Open arrowhead on return messages (returns stay filled + dashed).
- Messages connected to the actor vertices (`src=actor_id`): draw.io routes them to the box perimeter and breaks the time axis. Use free ends.
- Line-jump arcs on messages (`hop=True`, the default): every lifeline crossing gets an arc.
- Using draw.io's built-in UML lifeline/frame shapes instead of the primitives.

## What draw.io cannot reproduce
- **Letter-spacing.** Eyebrow tabs (`ALT`, tracked 0.12em), guards (0.04em) and arrow labels (0.06–0.08em) render untracked. Size tabs and masks without tracking.
- **Moving a column as one piece.** Lifelines, bars and messages are free cells, so dragging an actor leaves them behind. Group a column by hand in draw.io if the reader needs to rearrange actors.
- **Marker geometry.** The original 8x6 polygon markers become draw.io `block` markers at size 6; close but not identical.

## Examples
- `examples/example-sequence.drawio` — minimal light (cold-cache happy path); source `examples/src/sequence.py`
- `examples/example-sequence-dark.drawio` — minimal dark, same source with `skin='dark'`

Not yet ported (originals in the source skill's `assets/`):
- `example-sequence-full.html` — full editorial
- `example-sequence-oauth.html` / `-oauth-dark.html` / `-oauth-full.html` — bearer call + `alt` refresh fragment. Build from the frame, tab, guard and divider primitives above.
