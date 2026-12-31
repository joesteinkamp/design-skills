# Git graph

**Best for:** branching models, release and hotfix flows, backports, and explaining a rebase versus a merge. Use it when the claim is *what happened on which branch*, with time reading left to right and a merge existing only as a commit that has two parents.

Prefer **Timeline** when events sit on a calendar with no branch topology, **Swimlane** when ownership and handoffs are the claim, **Gantt** when duration and overlap matter, and **Dependency graph** when the story is package fan-in rather than a commit DAG. Git graph has one horizontal lane per branch, a shared column grid for time, and merge semantics that those types cannot draw.

---

## How it maps to draw.io

| Element | ddio call | draw.io result |
|---|---|---|
| Lane rail | `d.line(x_first, y, x_last, y, color='muted', width=1.5, id='rail-<lane>')` | Plain edge on the `zones` layer, under everything |
| Lane label | `d.text(8, y - 8, 80, 16, lane, role='eyebrow', size=11, bold=True, color='muted', align='right')` | Mono 11/600, right edge at `lane_label_x = 88` (the original's `text-anchor="end"`) |
| Commit | `d.shape('commit-<id>', cx - 8, cy - 8, 16, 16, shape='ellipse', fill='ink', stroke='none')` | Real vertex; connectors attach to it |
| Focal commit | same with `fill='accent'` | At most two |
| Merge ring | `d.shape('ring-<id>', -4, -4, 24, 24, shape='ellipse', fill='none', stroke='ink', stroke_width=1.5, parent=dot)` | Child of the merge dot (`dot` is its id, so add the ring after the dot; coordinates are relative to it), so it follows a dragged dot. The ring sits outside the dot, so paint order does not matter |
| On-lane history | `d.edge(a, b, exit=(1, .5), entry=(0, .5), arrow=False, width=1.5, hop=False)` | Connected straight edge |
| Branch-off | `d.edge(p, c, points=[(px, cy)], exit=(.5, 1), entry=(0, .5), arrow=False, width=1.5, hop=False, rounded=False)` | Vertical at the parent column, then along the child lane |
| Merge | `d.edge(s, m, points=[(mx, sy)], exit=(1, .5), entry=(.5, 1), arrow=False, width=1.5, hop=False, rounded=False)` | Along the source lane, then vertical into the merge dot (use `entry=(.5, 0)` if the source lane sits above the merge lane) |
| Tag | `d.shape('tag-<id>', cx - 36, cy - 48, 72, 24, fill='paper', stroke='ink', rx=3, value='v1.2.0', role='sublabel', color='ink', size=10, extra={'fontStyle': '1'})` | Outlined chip whose label is the chip's own value |
| Sparse commit label | `d.text(cx - 40, cy + 23, 80, 13, 'merge', role='sublabel', size=9, color='muted', align='center')` | 9px mono centred under the dot; `color='accent'` for the hotfix label |
| `time →` cue | `d.text(280, 167 + OY, 80, 13, 'time →', role='eyebrow', size=9, bold=False, italic=True)` | Italic mono above the first column |

Every history segment is a connected edge between two commit vertices, so dragging a dot in draw.io keeps its connectors. Rails are plain lines and do not follow a dragged dot; regenerate from the script when the topology changes.

**Ports.** The checker fails two connectors that share a port on one vertex, so do not attach everything at the dot centre `(0.5, 0.5)`. Give each role its own perimeter port: runs leave right `(1, .5)` and arrive left `(0, .5)`; branches leave bottom `(.5, 1)` (top `(.5, 0)` for a lane above the parent); merges arrive bottom `(.5, 1)` (or top). The dot covers the 8px stub between centre and perimeter, so the result looks identical to the original's centre-to-centre paths. If a commit would need two connectors on the same side, the topology breaks the "no shared run" rule anyway.

**Sharp corners.** The original elbows are sharp, so pass `rounded=False` to `d.edge()` (0.2; the default writes `rounded=1`). The example predates 0.2 and patches the cell it just added: `d.layers['edges'][-1] = d.layers['edges'][-1].replace('rounded=1;', 'rounded=0;')`. New diagrams should use `rounded=False`.

---

## 1. Inputs

```yaml
lanes:                         # 2..5, main/trunk first (top)
  - id: main
  - id: release/1.2
  - id: feat/billing
commits:                       # 4..16, left to right
  - id: c0
    lane: main
    column: 0
  - id: c1
    lane: feat/billing
    column: 1
  - id: c2
    lane: feat/billing
    column: 2
  - id: m1
    lane: main
    column: 3
    merge: [c0, c2]            # exactly two earlier parents on different lanes
  - id: c3
    lane: main
    column: 4                  # later parent of the release cut; not m1
  - id: r0
    lane: release/1.2
    column: 5
  - id: h1
    lane: release/1.2
    column: 6
    focal: true                # hotfix
  - id: r1
    lane: release/1.2
    column: 7
    focal: true                # tagged release
    tag: v1.2.0
  - id: m2
    lane: main
    column: 8
    merge: [c3, r1]            # tagged commit, not a column shared with r1
dark: false
```

In the script these become a `LANES = {name: y}` dict, a `COMMITS = {id: (lane, column, fill_role)}` dict and a `LINKS = [(from, to, 'run'|'branch'|'merge')]` list; see `examples/src/git-graph.py`.

Rules:

- `lanes` contains 2–5 entries. Main/trunk is first and draws on top. One lane is a timeline; more than five is two diagrams.
- `commits` contains 4–16 entries on a shared column grid. Fewer than four cannot show a branch-off and a merge; more than sixteen needs an overview plus a zoom.
- A merge commit declares exactly two parents. Both parents sit on earlier columns and on different lanes. A merge drawn as a plain line with no merge commit is a different (wrong) grammar.
- At most two commits are `focal: true`. Typical focals are the hotfix and the tagged release.
- `tag` is optional and names an existing commit. Tags are small outlined labels above that commit, not a fifth lane.

---

## 2. Layout grammar

The canonical `doc-wide` figure is `1280×720`. In draw.io the title and eyebrow sit on the canvas (`d.title()`), so every figure y gets `OY = 80` added and the canvas is `1280×800`. All structural coordinates sit on the 4px grid (the checker enforces it for top-level vertices).

```text
outer_x          = 80
lane_label_x     = 88                   # right edge of the label box
lane_ys (2–3)    = 240, 380, 520        # 140px pitch   (+OY on the canvas)
lane_ys (4–5)    = 216, 312, 408, 504, 600   # 96px pitch, the minimum
col_origin       = 280
col_pitch        = 120                  # maximum; shrink for wide graphs (below)
col_x(i)         = col_origin + i * col_pitch
commit_r         = 8                    # 16x16 ellipse vertex
merge_ring_r     = 12                   # 24x24 ellipse vertex
tag_h            = 24                   # 22 in the original; 24 keeps the 4px grid
tag_gap          = 28                   # from commit centre up to tag baseline (tag box top = cy - 48)
```

Pick the lane pitch by lane count so every rail stays on the figure. Extending the 140px pitch past three lanes puts the fifth rail at y=800, off the 720 figure. With four or five lanes, move the `time →` cue up to y=160 and the legend strip down so its rule sits at y≥648, below the last rail's annotations; drop the legend if it does not fit.

Pick the column pitch from the largest column index so the last commit stays on the canvas: `col_x(max_col)` must be at most 1240. Use `col_pitch = min(120, (1240 - col_origin) / max_col)`, rounded down to the 4px grid. Eight columns keep the 120px pitch; fifteen (the most sixteen commits can use) drop it to 64px. If tags or merge rings collide at that pitch, split the graph into an overview plus a zoom (two pages of one `.drawio` file, or two files).

Time reads left to right on the column grid. Every commit sits on its lane's `y` and on `col_x(column)`. Do not nudge a dot "to open space"; the grid is the claim. Because a dot is a 16px vertex placed at `(cx - 8, cy - 8)`, keep `col_x` and lane `y` on the grid and the vertex corner stays on it too.

### Lanes

- Draw one muted horizontal rail per lane from the first commit on that lane to the last (`d.line`, `color='muted'`, `width=1.5`).
- Put the branch name at the lane start, right-aligned to `lane_label_x`, vertically centred on the rail, in mono 11/600 (`role='eyebrow', size=11, bold=True`).
- Rails share one muted stroke. Do not colour each lane a different hue.

### Commits

- A commit is a small filled dot at `(col_x(i), lane_y)`: an ellipse vertex, `stroke='none'`.
- A merge commit is the same dot plus a thin outline ring (a separate 24px ellipse vertex, `fill='none'`, `stroke='ink'`), and it is the only vertex with two incoming connectors. The ring is not a child of the dot; select both when moving a merge by hand.
- Leave most commits unlabelled. Name the merge, the hotfix, or the tag — not every hash.

### Connectors

- On-lane history is a straight `d.edge` between neighbouring dots on one lane.
- A **branch-off** leaves the parent at the parent's column: vertical first, then horizontal on the child lane. One bend point `(px, cy)`. Dropping after a run along the parent rail reads as branching from a column with no commit. The whole connector is that elbow: no extra points, no diagonal.
- A **merge** runs on the source lane and turns into the merge dot at the merge column: horizontal then vertical. One bend point `(mx, sy)`. Rising at the source column and then running along the destination rail is indistinguishable from that rail.
- No connector segment may be collinear with a lane line other than the source or child lane it is drawing. Two connectors may meet at a commit; they must not share a vertical or horizontal run. Cut a release branch from a later main commit than the feature merge so the two verticals do not occupy the same ink.
- Two commits must not share a lane and a column. Two commits must not share a column if a merge would have to pass through the other — move the merge one column later.
- Empty columns are allowed. Column `i` still sits at `col_origin + i × col_pitch`; an unused index does not stretch the gap between occupied dots.
- Always pass explicit `points` so the route never depends on draw.io's router; `edgeStyle=orthogonalEdgeStyle` keeps every segment orthogonal.
- Connectors never run right-to-left. Parent columns are strictly earlier than the child.
- Connectors paint under the dots automatically (ddio's `edges` layer sits below `nodes`). `arrow=False`: the grid already says "later". `hop=False`: a git graph has no crossings to hop. `rounded=False`: the elbows are sharp.

### Tags

- One small outlined chip above the tagged commit, centred on its column: `d.shape(..., fill='paper', stroke='ink', rx=3, value=tag)`. The chip's value is the tag text, so moving the chip moves the label.
- The visible text names the tag, and the cell id names the commit (`tag-r1`).

---

## 3. Focal and color rules

Coral (`accent`) goes on at most one or two commits, typically the release or the hotfix. Rails, ordinary commits (`ink`), and connectors (`muted`) stay ink / muted. The hotfix label may take `color='accent'` to match its dot.

Do not assign a rainbow of lane colours. Branch identity is the name at the rail start, not a hue.

---

## 4. Legend

Use a bottom strip when the focal dots need a key. `d.legend()` accepts dict swatches since 0.2 (`{'shape': 'ellipse', 'fill': 'ink', 'stroke': 'none', 'w': 12, 'h': 12}` for a dot, `{'fill': 'paper', 'stroke': 'ink', 'w': 44, 'h': 16}` for the chip), but its labels are 9px and it has no italic note, so to match the original's metrics build it by hand (rule at figure y=600, `LEGEND` eyebrow, items on one row):

- `d.line(40, ly, 1240, ly, color='ink@0.10', width=0.8, layer='top')` hairline
- muted dot (12px `ink` ellipse, `layer='top'`) — `Commit`
- coral dot (12px `accent` ellipse) — `Hotfix / release`
- outlined chip (44×16, `fill='paper'`, `stroke='ink'`, `rx=2`) — `Tag`
- optional italic note: `Columns are time; a merge is a dot with two parents.`

Legend text is `role='node-name', size=8.5, bold=False, color='muted'`.

If the title already names the tagged release and the coral dots are obvious, drop the legend.

---

## 5. Reproducibility checklist

1. Lane count is 2–5, main on top, rails at least 96px apart, every rail inside the figure (140px pitch for 2–3 lanes, 96px from y=216 for 4–5), all offset by `OY` below the title.
2. Commit count is 4–16. Every dot sits on its lane `y` and on the shared column grid. Two commits do not share a lane and a column. Unused column indices keep the same pitch.
3. Every merge commit has exactly two incoming connected edges from earlier columns on different lanes.
4. A branch is the whole parent-column-then-child-lane elbow (one bend point). A merge is the whole source-lane-then-merge-column elbow (one bend point). No extra points, no diagonal. No segment runs along a lane it is not drawing. Two connectors do not share a run. No connector runs right-to-left.
5. Each connector has its own port on each dot (`check_drawio.py` fails shared ports).
6. Tags attach to an existing commit. At most two commits wear `accent`.
7. Most commits are unlabelled. Lanes are not rainbow-coloured.
8. `check_drawio.py <file> --profile default` prints OK for light and dark.

---

## 6. Verification

The original ships `verify-git-graph.py`, which reads `data-commit`, `data-lane`, `data-column`, `data-from`/`data-to` and `data-tag` attributes on the SVG. draw.io has no equivalent of those attributes, so the drawio-design port encodes the bindings in cell ids and edge endpoints instead:

- **Commits** are `commit-<id>` ellipse vertices; their centre is `(col_x, lane_y)`.
- **Connectors** are `link-<from>-<to>` edges whose `source` and `target` attributes name the two commit vertices, so the DAG can be read back from the file. Bend points are explicit `mxPoint`s.
- **Rails** are `rail-<lane>`, labels `lane-<lane>`, rings `ring-<id>`, tags `tag-<commit>`.

`check_drawio.py` covers the generic contract (palette, grid, ports, html=0). It does not check the git-graph geometry rules (one shared pitch, elbow shape, no right-to-left, merge parents on different lanes); hold those in the script by deriving every coordinate from `LANES`, `COMMITS` and `col_x()` and the link kind, as the example does.

---

## 7. Anti-patterns

- Labelling every commit. The grid already orders them; extra hashes become noise.
- Rainbow lane colours. Branch names at the rail start carry identity.
- Crossing connectors, a connector that runs right-to-left, a connector that runs along a lane it is not drawing, or a feature merge and a release cut that share a vertical.
- Drawing a merge as a plain line with no merge commit (two parents must meet at a dot).
- Attaching every connector at the dot centre. It looks the same but fails the port check, and draw.io cannot tell the connectors apart when someone edits them.
- Leaving bend points to draw.io's router. It may route a branch along the parent rail first.
- Using Timeline or Swimlane for a branching model, a release cut, a hotfix backport, or rebase-versus-merge.
- More than two coral commits, or coral on a whole lane.

---

## What draw.io cannot reproduce

- **Letter-spacing.** The `time →` cue (0.12em) and the `LEGEND` eyebrow (0.18em) render untracked.
- **Dot-grid background.** The original paints a 22px dot pattern at 0.55 opacity behind the figure. draw.io has no pattern fill, and hundreds of dot vertices would bury the editable cells, so the port uses the flat paper background (as the other ports do).
- **Rings bound to dots (example only).** The example predates 0.2 and draws the merge ring as a separate top-level vertex, so its ring does not follow a dragged merge dot. New diagrams make the ring a child of the dot with `shape(parent=...)` (see the table).
- **Rails following dots.** Rails are plain lines; they stay put when a dot is dragged.
- **Odd sizes.** The 22px tag height becomes 24px, and the legend dots shift by up to 2px to sit on the 4px grid.
- **Baseline placement.** Text is placed by its box, so label positions are converted from SVG baselines (`y = by - fs`) and may sit a pixel off the original. 0.2's `d.label(cx, baseline, ...)` does the conversion for free text.

## Examples

- `examples/example-git-graph.drawio` (built by `examples/src/git-graph.py`): minimal light. The 1.2.0 release train: a billing feature merges into main, main moves one column, `release/1.2` is cut from that later commit, a timeout hotfix lands on it, `v1.2.0` is tagged, and the tagged commit merges back to main. Hotfix and release are the two coral commits.
- `examples/example-git-graph-dark.drawio`: minimal dark, same topology, same script with `skin='dark'`.
- The original's full editorial variant (`assets/example-git-graph-full.html`) has no draw.io port yet. It keeps the same geometry; build its frame and cards from `d.zone()` and `d.card()`.
