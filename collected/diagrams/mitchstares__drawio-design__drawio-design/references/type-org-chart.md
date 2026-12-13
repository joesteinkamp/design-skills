# Org Chart / Responsibility Map

**Best for:** human teams, agent teams, support escalation maps, role ownership, routing maps, and any hierarchy where the reader needs to know *who owns what* rather than just parent → child structure.

Use **Org Chart** instead of **Tree** when the nodes are people, agents, teams, roles, or accountable owners. A tree shows generic hierarchy. An org chart shows responsibility, invocation paths, and coverage gaps.

In draw.io every org node is a real `node()` vertex and every reporting line is a connected orthogonal `edge()`. Drag a pod and its trunk and drops follow it.

## Layout conventions
- Root owner or front door at top center. Use one coral focal node (`kind='focal'`) for the person/team/agent that receives ambiguous work.
- Tier 1 nodes are departments, pods, queues, or primary routing buckets. Keep them horizontally aligned (same `y`, same `h`).
- Tier 2 nodes are responsible owners or specialists. If there are more than 8 specialists, group them under pod nodes instead of making one giant row.
- Label each tier at the left margin in the `eyebrow` role (9px mono, `'muted'`), and separate tiers with a full-width hairline:

  ```python
  OY = 88   # eyebrow + title + a two-line subtitle above the figure
  d.title('Agent team responsibility map', eyebrow='Org chart · Diagram Design')
  d.text(40, 84, 960, 40, 'line one…\nline two…', role='node-name', size=14, bold=False,
         color='muted', valign='top', id='subtitle')             # explicit \n, never wrapping
  d.text(40, 64 + OY - 10, 160, 13, 'COMMAND CENTER',   # baseline 64: y = 64 - 0.35*9 - 13/2
         role='eyebrow', size=9, color='muted')
  d.line(36, 148 + OY, 1004, 148 + OY, color='ink@0.12', width=1)  # 'ink@0.14' in the dark skin
  ```

- Use orthogonal connectors: vertical drop from parent → horizontal bus → vertical drops to children. No diagonal lines. Reporting lines carry **no arrowheads** (`arrow=False`), 1px, `'muted'`.
  - Draw one edge per parent → child pair, with both bus bends given as explicit `points`. The sibling edges overlap on the parent's trunk and the bus, which reads as one tree.
  - Leave the parent **exit** floating (do not pass `exit=`). Siblings share the parent's bottom-centre trunk, and the checker fails two edges that name the same port. With no `exitX`, draw.io projects the first waypoint onto the perimeter, so the exit lands on the bottom edge directly above it. Keep `trunk_x` at the parent's centre x and every sibling leaves from the same bottom-centre point.
  - Give each child an `entry=(fx, 0)` port at the drop's x.
  - `edge()` rounds bends by default (`rounded=1`), which turns every T-junction on the bus into a forked curve. Pass `rounded=False` on reporting lines (0.2; the example predates it and patches `rounded=0` after `edge()`).

  ```python
  def link(src, dst, trunk_x, bus_y, drop_x, entry_fx=0.5):
      eid = d.edge(src, dst, entry=(entry_fx, 0), points=[(trunk_x, bus_y), (drop_x, bus_y)],
                   arrow=False, width=1, hop=False, kind='muted', rounded=False)   # square T-junctions
  ```

- Each node should answer three questions when space allows:
  1. **Name** — human-readable role/person/agent in the `node-name` role (`node(name=...)`).
  2. **How to invoke** — Slack handle, queue, issue prefix, or trigger in the `sublabel` role (`node(sub='@athena · route ambiguous work')`).
  3. **Scope** — 2–4 terse ownership words, not a paragraph (`sub='ads · analytics'`).
- A short type tag (`tag='POD'`, `tag='FRONT'`) marks the node kind at top left. The library draws 7px tags at (8, 6), sized to the text plus 12px, with the stroke at 0.40 opacity; `tag_color='accent'` / `tag_color='muted'` sets the text and stroke colour. The original uses 9px mono in a 48×12 (`FRONT`) or 32×12 (`POD`) box at (8, 8), with the stroke at 0.55 (accent) or 0.45 (muted) opacity, so matching it exactly still needs a style patch on the `<id>-tag` child cell, as the example does.
- Show non-Slack / not-yet-live owners with dashed optional styling rather than hiding them. Missing routes are operationally important.
- Put escalation / approval rules in a small side callout or footer strip, not as extra org nodes. The example's "setup gaps" strip is one dashed vertex with two child text cells (a bold `node-name` lead-in and a mono `sublabel` list on the same baseline), so the strip drags as one unit:

  ```python
  gaps = d.node('gaps', 72, 480 + OY, 896, 48, '', kind='optional',
                fill='ink@0.02', stroke='soft', dashed='4 4')        # fill 'ink@0.04' in dark
  d.text(24, 16, 200, 16, 'Setup gaps stay visible:', role='node-name', color='ink', bold=True, parent=gaps)
  d.text(172, 18, 560, 13, 'specialists without Slack bots · approval gates · …', role='sublabel', size=9, parent=gaps)
  ```

- Legend goes in the standard bottom strip. The original uses 16×12 swatches with mono labels and a `soft` dashed `4 4` gap swatch. Since 0.2, `d.legend()` takes dict swatches (`{'fill': ..., 'stroke': 'soft', 'dashed': '4 4', 'w': 16, 'h': 12}`), but its labels are sans, so to match the mono labels hand-place it with `line()`, `shape()` and `text()` at one y.

## Node treatments
- **Front door / command center:** focal treatment (`kind='focal'`: `accent-tint` + `accent`).
- **Team / pod / department:** backend treatment (`kind='backend'`: white + `ink`; `paper-2` in the dark skin).
- **Individual agent / owner:** store or external treatment depending on whether it is active in the system (`kind='store'` or `kind='external'`). The original draws store owners with a 0.8px stroke, so pass `stroke_width=0.8`.
- **Gap / needs setup:** optional dashed treatment. The original uses a `soft` stroke dashed `4 4` (not the guide's `ink@0.20` dashed `4 3`), so pass `stroke='soft', dashed='4 4'`.
- **Approval gate:** security treatment (`kind='security'`), separate from reporting hierarchy.

## Complexity budget
- Max visible org nodes: 12. If more, create an overview org chart plus separate detail charts per pod. (The checker warns above 9 labelled boxes for most types. An org chart at 11 boxes, as in the example, is inside this type's budget.)
- Max depth: 4 tiers.
- Max direct reports under one parent: 5. If there are more, introduce grouping nodes.
- Max coral nodes: 1. The org chart's job is clarity, not highlighting everything.
- Max side callouts: 2.

## Anti-patterns
- Using a swimlane when the user's real question is "who does what?" Swimlanes explain process; org charts explain ownership.
- Drawing every person/agent as an identical box. It hides the front door, specialists, gaps, and escalation paths.
- Cramming full job descriptions into nodes. Keep scope phrases short and move detail to summary cards below.
- Showing unavailable / not-yet-wired agents as normal active owners. Use dashed optional styling so gaps are visible.
- Repeating Slack handles in body paragraphs when a node sublabel can carry the invocation path.
- Floating legends in the org area. Use the standard bottom legend strip.
- Fanning the parent exits (`exit=(k/(N+1), 1)`) to satisfy the port check. That draws parallel drops instead of one trunk. Leave the exit floating instead.
- Free-standing `line()` segments for the bus. They do not follow the boxes when someone drags a node in draw.io.

## Text placement notes
- The original places text by SVG baseline. In draw.io a text cell is placed by its box: for a baseline `by` and size `fs`, use `y = by - 0.35*fs - (fs+4)/2`, `h = fs + 4`, valign middle.
- `node()` sets the name with `spacingTop`, which renders about 4px lower than the same SVG offset. To match the original (name baseline at box + 32, sublabel at box + 44 on 48px boxes), use `node(name_top=16, sub_gap=5)`, which puts the `<id>-sub1` child at `y=33`. On the 56px specialist boxes (name baseline + 28, sublabel + 44) use `name_top=13, sub_gap=8` (also `y=33`). The example predates 0.2 and patches `spacingTop` and the child's `y` directly.

## What draw.io cannot reproduce
- **Letter-spacing.** The tracked mono tier labels, tags and `LEGEND` eyebrow (0.08–0.16em) render untracked.
- **Subtitle wrapping.** The HTML subtitle wraps at a 720px max-width. draw.io text never wraps (`html=0`), so the example breaks the line by hand where the browser does, in a box wide enough for the checker's width estimate.
- **Full editorial cards.** The original's `example-org-chart-full.html` adds HTML summary cards below the figure. They can be built with `d.card()` under the figure, but no draw.io port of the full variant exists yet.

## Library gaps (draw.io can do these; ddio 0.2 still cannot)
- **Shared trunks.** There is no bus/tree connector, and the checker fails sibling edges that name the same parent port, so parent exits are left floating.
- **Tag size, position and stroke opacity.** `node(tag=...)` draws 7px text at (8, 6) with a 40% stroke; `tag_color=` sets the colour, but the original's 9px tags at (8, 8) with 55% / 45% strokes still need a style patch.
- **Legend labels.** `legend()` takes custom dict swatches since 0.2, but its labels are always sans.

Solved in 0.2, though the example predates it and still patches the style: square bends (`edge(rounded=False)`), stroke width and name / sublabel position (`node(stroke_width=, name_top=, sub_gap=)`), and the subtitle (`title(subtitle=...)` draws a 14px muted line at the example's y=84; it is a 20px box, so a two-line subtitle may be clearer as the `text()` call above).

## Examples
- `examples/example-org-chart.drawio` — minimal light
- `examples/example-org-chart-dark.drawio` — minimal dark
- `examples/src/org-chart.py` — the generator for both (`cd examples/src && python3 org-chart.py`)

The original HTML examples remain in the source skill: `assets/example-org-chart.html`, `assets/example-org-chart-dark.html` and `assets/example-org-chart-full.html` (full editorial, not yet ported).

The original's specialist drops land 12px right of each box's centre (x = box + 80 on 136-wide boxes). The port keeps that offset (`entry=(80/136, 0)`) to stay faithful. In a new org chart, centre the drops (`entry=(0.5, 0)`).
