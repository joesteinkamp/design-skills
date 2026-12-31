# Schedule network

**Best for:** which precedence chain determines completion, and where the slack is.
Use activity-on-node boxes when task durations and finish-to-start dependencies
are supplied. Use [Gantt](type-gantt.md) for dates and calendar overlap, or
[Dependency graph](type-dependency.md) for undated package/service dependencies
and cycles. A schedule network's box grid carries computed timings, not fan-in.

## How it maps to draw.io

A schedule network is a schematic. Every task is one real vertex and every precedence link is a
connected orthogonal edge, so dragging a task in draw.io drags its arrows and its eight schedule
fields with it.

| Element | ddio call | draw.io result |
|---|---|---|
| Task box | `d.shape(f'task-{id}', x, y, 240, 176, fill='paper', stroke='ink', rx=4, stroke_width=2 if critical else 1)` | rounded `rect` vertex (`arcSize=8;absoluteArcSize=1`), paper fill |
| Schedule field (×8) | `d.text(fx, top, w, 16, value, role='sublabel', size=12, color='ink', parent=task)` | `html=0` mono text cell parented to the task |
| Precedence link | `d.edge(src, dst, exit=(1, fy), entry=(0, fy), points=[(bx, sy), (bx, ty)], kind='ink' or 'muted', width=2 or 1, hop=False, end='open', extra={'endSize': '8'})` | `orthogonalEdgeStyle` edge, `rounded=1` (r=8), open chevron head |
| Finish summary | `d.text(48, ..., 'PROJECT FINISH 9 days', role='sublabel', size=16, color='ink')` | free mono text |
| Assumptions / scale summaries | same, `size=12` | free mono text |
| Title + subtitle | `d.title('...', eyebrow='Schedule network · Diagram Design')` and a 16px muted `node-name` `d.text()` at y=80 | on-canvas title; offset content `OY = 96` and grow the canvas by 96 |

Use `d.shape()` rather than `d.node()` for the task: `node()` centres a name label and adds a
sublabel stack, while this type needs a bare box with a fixed left-aligned field grid.

## Input and calculation

The initial contract is a connected DAG of 2–8 tasks, at most 12 directed links
and five precedence ranks. Durations are positive decimals, with at most nine
integer digits and six fractional digits; one lowercase unit of 1–8 letters is
explicit. No calendars, resource constraints, deadlines, lag/lead, probabilistic
PERT estimates or zero-duration milestones. Reject these rather than guessing.
A task's name has at most 18 ASCII letters/digits/spaces/hyphens; split a dense
view rather than abbreviate evidence silently.

Time starts at zero. For every task:

- `ES = max(predecessors' EF)`, or 0 at a start; `EF = ES + duration`.
- Project finish is the maximum terminal EF.
- `LF = min(successors' LS)`, or project finish at an end; `LS = LF − duration`.
- Total float `TF = LS − ES`. All and only zero-float tasks are critical.
- An edge is critical only if both endpoints are critical and
  `EF(source) = ES(target)`. A shortcut between critical tasks is not necessarily
  a critical edge. Preserve every tied critical branch, not just one path.

Compute every displayed value in the build script, never by hand. The example's `schedule()`
function does the forward and backward pass in task order (tasks listed topologically) and derives
task and edge criticality from the rule above; the build asserts the expected finish so a changed
input cannot silently ship stale labels. For non-integer durations use `decimal.Decimal`, not
floats, so `2.1 + 0.2` prints as `2.3`.

The original skill's `verify-schedule-network.py` checks the HTML bindings; it does not read
`.drawio` files. In this port the computed values live in the script, and `check_drawio.py` checks
grid, text fit, palette, ports and connector geometry. Neither checks whether durations are
credible, dependencies complete or a real project feasible.

## Layout grammar

Use a 1200-wide canvas whose diagram area is H between 368 and 1248 (the example: 720, plus
`OY = 96` for eyebrow, title and subtitle, so the page is 1200×816). Tasks of one precedence
rank share x; rank is the longest predecessor chain, increasing left to right. Rank spacing is at
least box width plus 40px (the example: x = 48, 336, 624, 912 for 240px boxes). Multiple
starts/ends are valid. All task origins sit on the 4px grid.

Every task is one paper rectangle: width 192–240px (equal across the view), height 176px, `rx=4`.
Text is Geist Mono (`role='sublabel'`, overriding the 9px size to 12) in explicit `ink`. The
repeated labelled schedule grid, as baselines relative to the task origin:

| Field | Text | Baseline relative to task origin | Size |
|---|---|---|---|
| name | `A: Scope` | 16,24 | 12 |
| duration | `DUR 2 days` | 16,48 | 12 |
| es / ef | `ES 0` / `EF 2` | 16,76 / width÷2+8,76 | 12 |
| ls / lf | `LS 0` / `LF 2` | 16,104 / width÷2+8,104 | 12 |
| tf | `TF 0` | 16,132 | 12 |
| status | `CRITICAL` or `FLOAT` | 16,156 | 12 |

A draw.io text cell is placed by its box, not its baseline. To land on baseline `by` at size `fs`,
use a box `fs + 4` tall with `top = by − 0.35·fs − (fs + 4)/2` and `valign='middle'`. The
example's helper:

```python
def mono(d, x, baseline, value, size=12, parent=None, id=None, grid=False):
    h = size + 4
    top = baseline - 0.35 * size - h / 2
    if grid:                      # top-level cells must sit on the 4px grid
        top = round(top / 4) * 4
    w = snap(text_width(value, size, mono=True) + 4)
    return d.text(x, top, w, h, value, role='sublabel', size=size, color='ink', parent=parent, id=id)
```

Field cells are children of the task (`parent=task_id`), so their coordinates are relative and may
sit off the grid. Values must fit the bounded cell; no shrinking or rounding to make a claim fit
(the checker fails a line that overruns its box by the 0.62em mono budget). Do not merge fields
into one multi-line cell: one cell per field keeps each value individually editable.

Critical boxes use 2px `ink` borders (`stroke_width=2`); others 1px `ink`. Critical arrows use
2px `ink`, others 1px `muted`. This identifies the whole critical set without spending an accent
on each task. Keep the normal accent budget for page hierarchy; colour is not the sole encoding.
The checker's focal count is 0, which is correct.

Links attach to the source's right edge and target's left edge, at least 16px from corners: pass
`exit=(1, (sy − task_y)/176)` and `entry=(0, (ty − task_y)/176)`. Fan ports at least 12px apart
(the example: A leaves at +60 and +116, D receives at +60 and +116); the checker fails two edges on
one port. Give every elbow explicit `points=[(bx, sy), (bx, ty)]` with the vertical run in the
40px gutter between ranks (the example: x = 312 and 600, 24px past the source edge); ddio's
`rounded=1;arcSize=16` gives the original's perpendicular 8px elbows. A straight link between
aligned ports takes no points. Pass `hop=False`: the routes are designed not to cross, so no
bridge should ever appear.

Pass `end='open'` (it writes `endArrow=open;endFill=0`) and `extra={'endSize': '8'}`, because
ddio's default marker size is 6. That gives an open chevron about 8px long whose tip lands on the
target border, close to the original's `(tipX−8,tipY±6)` polyline. The example predates 0.2 and
patches these style keys directly with a `patch()` helper that rewrites the cell in `d.layers`;
new diagrams should use `end='open'` and `extra=`.

## Printed bindings

The original binds each value to `data-*` attributes on SVG groups. draw.io has no equivalent
that survives editing, so the bindings become cell ids and visible text:

- Task vertex id `<slug>-task-<ID>`; field cells `<slug>-task-<ID>-<field>` with field one of
  `name duration es ef ls lf tf status`. All eight fields are required once per task.
- Link edge id `<slug>-link-<FROM>-<TO>`; critical links are the 2px `ink` ones.
- IDs are unique uppercase identifiers of 1–6 letters/digits/hyphens, starting with a letter.

Three visible text cells are required, start-aligned in `ink`, clear of every task box and inside
the page:

- `PROJECT FINISH 9 days` at baseline 48,48 (+OY) in 16px mono.
- `ILLUSTRATIVE SCHEDULE · days · ORIGIN 0 · FINISH-TO-START · ZERO LAG` at 48,660 (+OY) in 12px mono.
- `Task widths and spacing are not proportional to time.` at 48,688 (+OY) in 12px mono.

Substitute the supplied unit and recomputed finish. Task width and spacing never encode elapsed
time; there is no time axis. A task's TF is total float, not free float. The example's durations
are illustrative, not a measured project plan.

## Verification

Run `python3 <skill-dir>/scripts/check_drawio.py <file> --profile default` (must print OK) and look at an
export. Check by eye that every displayed value, every `CRITICAL`/`FLOAT` status and every
2px link matches the script's computed schedule. The original's bounded-SVG refusals (no
transforms, clips, masks, hidden text, extra lines painted over summaries) map to: no extra cells
on top of a task or summary, no opacity on task borders or field text, and no `d.line()` marks in
this type.

## What draw.io cannot reproduce

- **Machine-readable `data-*` bindings** and the HTML-only `verify-schedule-network.py` gate. The
  values are computed in the build script and carried by cell ids instead.
- **Shaft gap.** The original stops the shaft 12px before the target and draws a separate open
  head. draw.io draws one edge with an `open` end marker; the line runs into the chevron.
- **Eyebrow styling.** The original page eyebrow is 12px bold accent; `d.title()` draws it in the
  library's muted 8px eyebrow role, as in every other port. No letter-spacing.
- Edited links are re-routed by draw.io if someone moves a task far enough; keep explicit points.

## Anti-patterns

- A generic dependency graph called a critical path without duration/float cells.
- Correct values in the script next to incorrect visible labels (hand-typed numbers).
- Treating every edge between critical tasks as critical, or hiding tied paths.
- Calendar dates derived from elapsed durations without actual calendar rules.
- A pseudo-time axis, proportional task-box widths or more data than the budget.
- Confusing total float with free float or a positive-duration task with a milestone.
- Drawing links with `d.line()` or leaving elbows to draw.io's router: plain lines do not follow
  the boxes, and auto-routing moves elbows on every edit.
- Putting the eight fields in one multi-line label, or as top-level cells that do not move with
  the task.

## Examples

- `examples/example-schedule-network.drawio` — minimal light; finish 9 days, C float 1.
- `examples/example-schedule-network-dark.drawio` — the same task graph on dark paper.
- Source: `examples/src/schedule-network.py` (one `build(skin)` for both).
- The original's `example-schedule-network-full.html` (same graph with reading notes) is not
  ported yet.
