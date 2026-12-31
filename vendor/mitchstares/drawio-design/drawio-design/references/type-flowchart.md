# Flowchart

**Best for:** decision logic, algorithms, user-facing branching flows ("Should I…?"), onboarding routing, support-triage trees.

In draw.io every start/end, step and decision is a real vertex (`d.node()`), and every arrow is a connected orthogonal edge (`d.edge()`) with explicit ports. A reader can drag a diamond in the editor and its Yes/No arrows follow.

## Layout conventions
- Shape carries type, not color:
  - **Oval** — start / end. A rounded rectangle with `rx=20`: `d.node(..., kind='external', rx=20)` (fill `ink@0.03`, stroke `ink@0.30`). Do not use `shape='ellipse'`: a true ellipse at 160x48 squeezes the label and no longer matches the original pill.
  - **Rectangle** (`rx=6`) — step / action: `d.node(..., kind='backend')` (white fill, `paper-2` in dark, `ink` stroke).
  - **Diamond** — decision (≤3 exits): `d.node(..., kind='backend', shape='rhombus')`, 200x96 for a two-line question.
  - **Small filled ink dot** (`r=4`) — merge point where branches rejoin: `d.shape('merge', cx - 4, cy - 4, 8, 8, shape='ellipse', fill='ink', stroke='none')`. Connect edges to it by id so the merge drags with its branches.
  - The focal end state (the outcome the chart argues for) is `kind='focal'` (`accent-tint` fill, `accent` stroke), 8px taller than the other ovals if it carries a sublabel.
- Flow runs top→down. From a diamond, conventional exits: Yes to the right, No below — but label every outgoing arrow regardless. (The shipped example inverts this, No right to the end ovals and Yes down the spine, because its happy path is the spine. Either is fine; hold one per chart.)
- Use coral on the happy path *or* on the single most consequential decision — never on every decision. In the example, coral is the last Yes arrow (`kind='accent', width=1.4`) plus its label and the focal end oval, nothing else.
- If two arrows must cross, use a small arc jump on one so the crossing is readable. draw.io draws it: every `d.edge()` defaults to `hop=True` (`jumpStyle=arc;jumpSize=16`). Pass `hop=False` on the more important arrow and create it first; the later, less important one carries the jump.
- Leave ~80px at the top for `d.title(text, eyebrow='Flowchart · …')` and grow the canvas by the same amount (the 1000x600 original becomes 1000x680). Top-level vertices sit on the 4px grid.

```python
d = Diagram('flowchart', 1000, 680, skin=skin, profile='default')
d.title('Should you write this as a skill?', eyebrow='Flowchart · Diagram Design')
start = d.node('start', 420, 120, 160, 48, 'New workflow', kind='external', rx=20)
step  = d.node('step', 420, 200, 160, 48, 'Do it manually once', kind='backend', rx=6)
q1    = d.node('q1', 400, 272, 200, 96, 'Will you repeat\nit >3 times?', kind='backend', shape='rhombus')
done  = d.node('oneoff', 720, 296, 160, 48, 'One-off', sub='keep manual', kind='external', rx=20)
skill = d.node('skill', 420, 544, 160, 56, 'Write a skill', sub='reusable + assets', kind='focal', rx=20)
```

### Arrows and labels
- Straight spine arrows connect bottom-centre to top-centre: `d.edge(a, b, exit=(0.5, 1), entry=(0.5, 0), hop=False)`. Side exits leave the diamond's right tip: `exit=(1, 0.5), entry=(0, 0.5)`. With aligned centres no `points` are needed; for any off-axis branch give explicit bend `points` (orthogonal, rounded r=8, never diagonal).
- Decision labels are mono caps (`arrow-label` role) on a paper mask, which `d.edge(label=...)` writes as `labelBackgroundColor`. Place them off the stroke: on a horizontal exit, centred above the line (`label_offset=(-4, -14)`); on a vertical exit, to the right of the line (`label_offset=(24, -4)`).
- The library colours arrow labels `soft`. The original uses `muted` for branch labels and `accent` for the happy-path label, so restyle the edge's `fontColor` (the example's `restyle()` helper, with `d._font_color('muted')` / `d._font_color('accent')`).

```python
e = d.edge(q2, skill, 'Yes', exit=(0.5, 1), entry=(0.5, 0), kind='accent', width=1.4, hop=False,
           label_offset=(24, -4))
restyle(d, e, 'edges', fontColor=d._font_color('accent'))
```

### Label placement inside shapes
`d.node()` centres a one-line name block as if it were a single 12px line and places it by `spacingTop`. Adjust `spacingTop` on the vertex (restyle) to hit the original baselines:
- one-line oval or step, 48px tall: `spacingTop=13` (baseline 4px below centre);
- oval with a sublabel, 48px: `spacingTop=9`, sublabel cell `verticalAlign=top`;
- focal oval with a sublabel, 56px: `spacingTop=13`;
- two-line diamond name (`'line one\nline two'`), 96px: `spacingTop=31`, and `spacingLeft=spacingRight=0` so the longest line has the full tip-to-tip width.

Keep diamond names to two short lines (≤16 characters each at 12px in a 200px diamond): the usable width shrinks toward the tips.

### Legend
The library `d.legend()` has no oval or diamond swatch and always titles itself `LEGEND`. Build the flowchart legend by hand at the original positions: an `ink@0.10` hairline (`d.line(..., width=0.8, layer='top')`), the eyebrow `LEGEND · SHAPE CARRIES TYPE`, then 24x12 swatches (`d.shape(..., rx=6)` oval, `rx=2` step, `shape='rhombus'` diamond) using `d.skin.treatment('external'/'backend')`, free-ended `d.edge(None, None, src_point=..., dst_point=...)` arrow samples for *Happy path* (accent, 1.4) and *Branch*, and 8.5px sans `muted` labels.

## Anti-patterns
- Using fill color to signal node type (shape does that).
- Decision diamond with 4+ exits — refactor into nested diamonds.
- Unlabeled decision branches.
- Coral on more than one decision or more than one path.
- Arrows drawn with `d.line()` between nodes: they do not follow the boxes when dragged. Use `d.edge()` with node ids; `d.line()` is for the legend hairline only.
- Relying on draw.io's auto-router (no `exit`/`entry`): it may leave a diamond from a side face instead of a tip.

## What draw.io cannot reproduce
- **Dotted paper.** The original's 22px dot pattern has no export-safe draw.io equivalent; the port uses plain paper (see primitives-core.md).
- **Letter-spacing.** The eyebrow, legend title and YES/NO labels render untracked.
- **Baselines.** Text is placed by box, so names sit within a pixel or two of the SVG baselines after the `spacingTop` adjustments above.
- **Arrowheads.** draw.io `block` markers at size 6 replace the 8x6 polygon markers; they read the same at 1x.

## Examples
- `examples/example-flowchart.drawio` — minimal light
- `examples/example-flowchart-dark.drawio` — minimal dark
- `examples/src/flowchart.py` — the generator for both (`cd examples/src && python3 flowchart.py`)

The original HTML examples remain in the source skill: `assets/example-flowchart.html`, `assets/example-flowchart-dark.html` and `assets/example-flowchart-full.html` (full editorial, not yet ported; build its frame with `d.zone()` and its summary cards with `d.card()`).
