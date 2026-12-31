# Process

**Best for:** sequential business processes with multiple actors/divisions where the reader needs to see *who* does *what*, *what data* enters and leaves each step, and *which tools* are used — not just the step order. Covers responsibility audits, data-quality gate reviews, cross-divisional handoff maps, and end-to-end workflow documentation.

Prefer swimlane (simpler) when the data types and tools don't matter. Prefer process when each step's input/output payload and responsible team must be legible at a glance. Prefer **Service blueprint** (`type-service-blueprint.md`) when the claim is onstage vs offstage across stages — a line of visibility, not sequential handoffs.

This type is **parametric** — the inputs schema in §1 drives every coordinate via the formulas in §2. Two generations from the same inputs must produce identical `.drawio` geometry. The rule shapes mirror `type-data-flow.md` so color override, IN/OUT chip semantic, and reproducibility checklist read identically across types. The model script is `examples/src/process.py`: its constant block (`LC, SLOT, NW, NH, HEAD, LANE, LEG, OY`) and its `STEPS` / `LANES` / `NODES` / `EDGES` tables are the §1 inputs in Python form.

**Scale.** The original SVG uses a 1064-wide viewBox with 5-9px type. The port draws it at about 4/3, re-snapped to the 4px grid, so node titles land on the guide's 12px `node-name` role and sublabels on the 9px `sublabel` role. Original values appear in `[brackets]` where they help.

---

## 1. Inputs — the parameter contract

```yaml
lanes:                              # 1..6 horizontal swimlanes (top to bottom)
  - { name: ["RD&E"],                 key: "RDE" }
  - { name: ["IT"],                   key: "IT"  }
  - { name: ["FIELD", "SERVICES"],    key: "FLD" }
  - { name: ["SURVEY", "SERVICES"],   key: "SVY" }
  - { name: ["HOUSEHOLD", "UNIT"],    key: "HHU" }
  - { name: ["COMMS &", "MARKETING"], key: "CMM" }

steps:                              # 1..12 vertical step columns (left to right)
  - { number: "1",  label: "Design"   }
  - { number: "2",  label: "Build"    }
  - { number: "3",  label: "Test", focal: true }       # focal step header chip — accent fill
  - { number: "4",  label: "Train"    }
  # ... up to 12

nodes:                              # explicit per-cell entries; empty cells render nothing
  - { lane: "RDE", step: 0,  title: "Survey design",      sub: "questionnaire · sampling", tool: "Excel · CSPro",
      chips: {in: null,  out: "FL"} }              # first step has no input chip
  - { lane: "IT",  step: 1,  title: "Build app",          sub: "form + validation",        tool: "CSPro · scripts",
      chips: {in: "FL", out: "TB"}, color: "#5a7d9a" }    # slate-blue — data quality concern
  - { lane: "RDE", step: 2,  title: "Pilot test",         sub: "field debug",              tool: "tablet · script",
      chips: {in: "TB", out: "TB"}, focal: true }   # focal node — accent border
  - { lane: "FLD", step: 3,  title: "Train enumerators",  sub: "protocols · safety",       tool: "manual",
      chips: {in: "TB", out: "LS"}, color: "#b85450" }    # rust-red — governance / training
  # ... etc

arrows:                             # explicit edges; styles bind to topology (see §3)
  - { from: {lane: "RDE", step: 0}, to: {lane: "IT",  step: 1}, style: "normal" }
  - { from: {lane: "IT",  step: 1}, to: {lane: "RDE", step: 2}, style: "focal-in" }     # accent — into focal
  - { from: {lane: "RDE", step: 2}, to: {lane: "FLD", step: 3}, style: "focal-out" }    # accent — out of focal
  - { from: {lane: "RDE", step: 2}, to: {lane: "IT",  step: 1}, style: "trigger" }      # dashed trigger
  # ... etc

dark: false
```

In `process.py` the same contract is four tables: `LANES = [(name, key)]`, `STEPS = [label]` (numbers are `j + 1`), `FOCAL_STEP = j`, `NODES = [(id, lane, step, title, sub, tool, chip_in, chip_out, focal)]` and `EDGES = [(src_id, dst_id, focal)]`.

**Reserved field semantics:**
- `lanes[k].key` — the 3-letter role badge text shown inside every node in that lane.
- `lanes[k].name` — 1 or 2 line lane label; uppercase mono.
- `steps[j].focal: true` — exactly **one** step may declare this. Header chip renders in accent.
- `nodes[i].focal: true` — exactly **one** node may declare this. Renders with accent border (§5).
- `nodes[i].chips` — `{in: "<CODE>", out: "<CODE>"}` object (either side `null` to omit). Codes from §8. **Skip** the input chip on the first step's nodes, **skip** the output chip on the last step's nodes (no upstream / downstream).
- `nodes[i].color` — optional **per-node color override**. Any valid `"#hex"` string; the §4 palette is recommended for cross-diagram consistency (but see §14: literals fail the palette check).

---

## 2. Layout formulas — deterministic geometry

```
oy               = 80                                 # room for d.title() eyebrow + title
label_col_w      = 188                                # [140]
step_slot_w      = 152                                # 136-px node + 16-px corridor   [112]
right_pad        = 36                                 # [28]
n_steps          = len(steps)
n_lanes          = len(lanes)

# Canvas
canvas_w         = label_col_w + n_steps * step_slot_w + right_pad   # 8 steps → 1440, 11 → 1896
header_h         = 48                                 # [36]
lane_h           = 108                                # [80]
has_color_row    = any(node.color or step.color or lane.color in inputs)
legend_h         = 136 if has_color_row else 108      # [100 / 80]
canvas_h         = oy + header_h + n_lanes * lane_h + legend_h       # 4 lanes, no colors → 668

# Header strip (top)
chip             = 24×24 at (step_cx(j) - 12, oy + 4), rx 12          # [16×16 at y=8, rx 8]

# Lane positions
lane_y_top(k)    = oy + header_h + k * lane_h         # 128, 236, 344, 452, ...
lane_y_mid(k)    = lane_y_top(k) + lane_h/2           # 182, 290, 398, 506, ...

# Step / node centers
node_x(j)        = label_col_w + 8 + j * step_slot_w  # 196, 348, 500, ... (8-px gutter inside content area)
step_cx(j)       = node_x(j) + node_w/2               # 264, 416, 568, 720, ...

# Nodes
node_w           = 136                                # [100]
node_h           = 84                                 # [64]
node_y(k)        = lane_y_top(k) + 12                 # 12-px top/bottom margin inside lane  [8]

# Legend strip (bottom)
legend_y_top     = oy + header_h + n_lanes * lane_h
legend_row_cy    = [legend_y_top + 20, + 44, + 72, + 100]   # row centre lines (4th only with CONCERN)
```

Every top-level vertex (tints, chips, nodes, legend swatches) must sit on the 4px grid; `check_drawio.py` fails anything else. That is why the header and legend step chips grow from the original 16 (scaled 21.3) to 24: a 24px chip centred on a grid-aligned `step_cx` stays on the grid, a 20px one does not.

### 2.1 Background structure

- Paper fill across the full canvas: `Diagram(...)` adds the locked paper rect itself.
- Dot pattern: **not drawn** (see §14).
- Alternating lane tints: even-indexed lanes (0, 2, …) get a tint over the **content area only** (from the label rule to the right edge), behind everything:
  `d.shape(f'tint{k}', label_col_w, lane_y_top(k), canvas_w - label_col_w, lane_h, fill='ink@0.018', stroke='none', layer='zones')` (`ink@0.025` in dark).
- Lane dividers: `d.line(0, y, canvas_w, y, color='ink@0.12', width=1)` at every `lane_y_top(k)` and at `legend_y_top` [0.8].
- Label column right border: `d.line(label_col_w, lane_y_top(0), label_col_w, legend_y_top, color='ink@0.20', width=1)` (`ink@0.22` in dark). It is slightly heavier than the lane dividers.

### 2.2 Step header chip + label

Per step `j`, an empty pill plus two text cells (keep the value off the pill so the checker does not count it as a box):

```python
d.shape(f'step{j}', step_cx(j) - 12, oy + 4, 24, 24, fill='ink@0.12', stroke='none', rx=12)
d.text(step_cx(j) - 12, oy + 4, 24, 24, str(j + 1), role='eyebrow', color='ink', align='center', size=9, bold=True)
d.text(step_cx(j) - 56, oy + 32, 112, 12, 'ORDER', role='eyebrow', color='muted', align='center', size=8)
```

**Chip:**
- Default fill: `ink@0.12`, number text `ink`.
- Focal fill: `accent@0.20` (`accent@0.22` dark), number text `accent` (§5).
- Per-step `color` override (§4): fill `C@0.20`, number text `C`.

**Label** (uppercase mono below the chip):
- `eyebrow` role at 8px [6px], uppercase, centred on `step_cx(j)`.
- Default colour `muted`; focal `accent`; per-step override `C`.
- Keep labels short (≤ 9 chars). Long labels collide with the neighbouring column; abbreviate.

### 2.3 Lane labels

`role='eyebrow'`, uppercase, `color='muted'`, `size=10.5` [8], centred in the label column:

- Single-line: one `d.text(12, lane_y_mid(k) - 8, label_col_w - 24, 16, name, ...)` cell.
- Two-line: two cells at `lane_y_mid(k) - 17` and `lane_y_mid(k) - 1` (16px boxes), as in `data-flow.py`. Two cells rather than one `\n` label, because draw.io's line height is tighter than the original line pitch.

Per-lane `color` override (§4): label colour `C`, lane tint `C@0.04`.

### 2.4 Node content layout (inside the 136×84 box)

The box is a real `d.node()` vertex, so the title is its own label and edges connect to it. Everything inside is a **child** cell, so it moves when the node is dragged:

```python
nid = d.node('allocate', node_x, node_y, 136, 84, 'Allocate stock', sub=['order → pick list', 'inventory system'],
             kind=None, fill='paper', stroke='ink@0.25', rx=8, sub_gap=9)
# title keeps the library's spacingTop (21): baseline ≈ node_y + 34 (scaled original +34.7)
# sub_gap=9 puts the sublabels at y 42 (in → out, baseline ≈ +52) and 57 (tool, baseline ≈ +67), just above the chips
restyle(d, nid, fillColor='#ffffff')                            # light-skin node fill is pure white
restyle(d, f'{nid}-sub2', fontColor=d.skin.color('soft')[0])    # tool line is soft; sub line stays muted
bold = {'fontStyle': '1'}
d.shape('allocate-role', 5.33, 5.33, 28, 13.33, fill='ink@0.10', stroke='none', rx=3, value='WHS',
        role='eyebrow', size=8, color='ink', extra=bold, parent=nid)                     # role chip, top-left
d.shape('allocate-in', 5.33, 72, 24, 10.67, fill=CHIP_FILL['DB'], stroke='none', rx=3, value='DB',
        role='eyebrow', size=7, color='#ffffff', extra=bold, parent=nid)                 # input chip, bottom-left
d.shape('allocate-out', 106.67, 72, 24, 10.67, fill=CHIP_FILL['LS'], stroke='none', rx=3, value='LS',
        role='eyebrow', size=7, color='#ffffff', extra=bold, parent=nid)                 # output chip, bottom-right
```

`CHIP_FILL` maps a chip code to its fill spec (§8).

| Element | Original (100×64) | Port (136×84, relative to the node) |
|---|---|---|
| node | rx 6, white / `ink@0.25` | rx 8, `#ffffff` / `ink@0.25` (dark: `ink@0.04` / `ink@0.20`) |
| role chip | 20×10 at (4,4), rx 2, text 6px/600 mono | 28×13.3 at (5.3,5.3), rx 3, text 8px bold mono, fill `ink@0.10` |
| title | baseline +26, 9px sans 600 | `node-name` 12px, library `spacingTop` 21, baseline ≈ +34 (scaled target +34.7) |
| in → out | baseline +40, 6.5px mono, muted | `sublabel` 9px child at y 42 (h 15, from `sub_gap=9`), muted, baseline ≈ +52 (scaled +53.3) |
| tool | baseline +52, 6.5px mono, soft | `sublabel` 9px child at y 57 (h 15), recoloured `soft`, baseline ≈ +67 (scaled +69.3) |
| data chip IN | 16×8 at (4,54), rx 2, text 5px/700 white | 24×10.7 at (5.3,72), rx 3, text 7px bold `#ffffff`, series fill (§8) |
| data chip OUT | 16×8 at (80,54) | 24×10.7 at (106.7,72) |

Chips are child `d.shape(..., parent=nid)` cells, so they move with the node; their coordinates are relative to the node and exempt from the grid check. `node()` still has a single `sub_color`, so the soft tool line needs the small `restyle()` helper from `examples/src/process.py` (the same as in `data-flow.py`). The example predates 0.2 and patches more by hand: its `chip()` helper draws each chip as a masked child `text()` and restyles the mask to the chip fill, and `regeom()` moves the sublabels to y 42 and 57. New diagrams should use `shape(parent=...)` and `node(sub_gap=9)`. `d.node(tag=...)` is **not** used for the role chip: it draws an outlined tag, and the original chip is filled. `white` (`#ffffff`) is the only literal the checker admits; it is the light-skin node fill.

**Role chip text rule:** the badge inside each node renders `lanes[k].key` where `k` is the node's lane index — **not** the step number (the step number already lives in the column header chip, §2.2). The lane key gives each node a self-contained "who" identifier that survives when a single node is excerpted out of context. Mirrors the same rule in `type-data-flow.md` §2.4.

Empty cells (no node entry) render **nothing**. No placeholder rect, no role chip, no label.

**Chip-vs-tool-text collision rule:** chips sit at `node_y + 72..83`; the tool line ends near `node_y + 70`. If a node has a two-line title (rare), grow `node_h` to 92 OR omit the chips for that node. Default behaviour: omit chips on collision.

---

## 3. Connector rules (mandatory)

Three styles, bound to topology. Every connector is a **connected** `d.edge(src, dst, ...)` with explicit ports, so nodes drag with their arrows. `save()` writes edges before nodes, which keeps the original z-order rule (node fills mask line ends).

| `style` | ddio call | Width | Dash | When required |
|---|---|---|---|---|
| `normal` | `d.edge(a, b, width=1.2, hop=False, ...)` | 1.2 [1.0] | — | Standard data hand-off between steps or actors. Unlabelled. |
| `focal-in` / `focal-out` | `d.edge(a, b, kind='accent', width=1.6, hop=False, ...)` | 1.6 [1.2] | — | Every edge whose endpoint is the focal node (`focal-in`) or origin is the focal node (`focal-out`). |
| `trigger` | `d.edge(a, b, width=1.2, dashed='4 3', hop=False, ...)` | 1.2 [1.0] | `4 3` | Orchestration trigger (scheduler → tool, manual override → upstream step). Unlabelled. |

Arrowheads are draw.io `block` markers at size 6, filled in the stroke colour; they replace the three SVG `<marker>` defs (`arrow`, `arrow-accent`, `arrow-sm`). The original's smaller trigger head (6×5) has no separate size in ddio; the dash carries the distinction. Colours resolve against the active skin automatically: `kind='default'` is `muted`, `kind='accent'` is `accent`.

### 3.1 Routing rules (non-negotiable)

**Single-bend right-angle:** exit RIGHT → corridor → enter TOP (↓ destination below) or BOTTOM (↑ destination above).

```python
# Downward (destination lane > source lane)
d.edge(src, dst, exit=(1, 0.5), entry=(0.5, 0), points=[(step_cx(j_dst), lane_y_mid(k_src))], ...)
# Upward (destination lane < source lane)
d.edge(src, dst, exit=(1, 0.5), entry=(0.5, 1), points=[(step_cx(j_dst), lane_y_mid(k_src))], ...)
# Same lane (adjacent step)
d.edge(src, dst, exit=(1, 0.5), entry=(0, 0.5), ...)
```

- Source side: the node's right edge, vertical centre. Destination side: `step_cx(j_dst)` at the node's top (downward) or bottom (upward).
- The single bend point at `(step_cx(j_dst), lane_y_mid(k_src))` makes the route exact, independent of draw.io's router. draw.io's `rounded=1` orthogonal edge gives the 8px rounded bend (the original Q-bezier `r=8`).
- **No diagonals.** **No left-side entry** on a cross-lane edge. **No exit from the top/bottom of a node.**
- **Z-order:** handled by `save()` (edges layer below nodes layer).
- **Markers:** exactly one arrowhead per edge (`both=False`, the default). Never a start marker.
- **Labels:** all process arrows are unlabelled by default. The step number + the actor lane carry the semantic; a label on every arrow is noise. Only label an arrow if it represents a non-step concept (re-test loop, escalation) — pass it as the edge `label` (6.5px mono → `arrow-label` role on a paper mask, `label_offset` 6-10px off the stroke).

### 3.2 Crossings

Avoid. The corridor at the destination centre line is the only routing column — if two arrows would cross there, **swap step assignments** or **split into two diagrams** rather than introducing a bend-around. Crossings hide the underlying control flow. Pass `hop=False` on every process edge; a hop arc would only advertise a crossing that should not exist.

---

## 4. Component color override

Any node, lane, or step accepts an optional `color: "#hex"`. Mirrors `type-data-flow.md` §4 and `type-high-level.md` §3.4 so the rule reads identically across types. In ddio a literal at an opacity is `'#b85450@0.06'`.

### 4.1 Per-node `color`

Applied to:

| Element | Light | Dark |
|---|---|---|
| Container fill | `C@0.06` | `C_light@0.10` |
| Container stroke | `C@0.35` (width 1) | `C_light@0.45` |
| Role chip fill | `C@0.18` | `C_light@0.22` |
| Role chip text | `C` | `C_light` |
| Title text | `name_color=C` | `C_light` |
| Sub-label (in → out) | **unchanged** (muted) | **unchanged** (muted) |
| Tool label | **unchanged** (soft) | **unchanged** (soft) |
| Data-type chips | **unchanged** | **unchanged** |
| Arrows touching this node | **unchanged** — topology-driven | **unchanged** |

`C_light` = the same hex lightened ~15% for dark-mode contrast (e.g., `#b85450` → `#d97a78`).

### 4.2 Per-step `color`

Replaces the step header chip's fill with `C@0.20` and the number text colour with `C`. The legend's matching step entry uses the same colours.

### 4.3 Per-lane `color`

Replaces the lane tint with `C@0.04` and the lane label text colour with `C`. Use sparingly — lane tints are easy to over-apply.

### 4.4 Rules

- **Never on focal nodes / focal steps.** The accent already carries that signal. A `color` on a focal element is ignored.
- **Never on arrows.** Arrows are topology-driven. If you want a colored edge, pick a different `style` from §3, not a color override.
- **Cap at 3 custom-colored elements** per diagram (nodes + lanes + steps combined), in addition to the focal pair (focal node + focal step header). Above 3 the visual signal starts to fragment.
- **Subtitle and tool labels stay muted** regardless of any component `color`.

### 4.5 Semantic palette (recommended)

Same palette as `type-high-level.md`, `type-dp-integration.md`, `type-data-flow.md`:

- `#b85450` rust-red — Security / Identity / Governance (access control, training, approvals)
- `#5a7d9a` slate-blue — Observability / Quality (data quality gates, validation, monitoring)
- `#7a8c47` olive-green — Data Products / Publication (consumer-ready outputs, releases)
- `#8c6d3f` warm-brown — Backup / DR / Archive

These are literals, not profile roles: `check_drawio.py` fails them (§14). When the file must pass the checker, map each concern to a non-accent role family (`link`, `muted`, `soft`) at the same opacities instead, since `accent` is reserved for the focal slots, and say so in the script docstring, as `examples/src/dp-integration.py` and `it-state.py` do.

---

## 5. Focal rule

The process diagram has three focal slots, exactly one entry each:

- **One focal step** (`steps[j].focal: true`) — typically the analytical or decision pivot (Test, Approve, Validate, Allocate). Header chip and legend chip render in accent (`accent@0.20` fill, `accent` number and label).
- **One focal node** (`nodes[i].focal: true`) — the node that *receives* the critical handoff. `fill='accent@0.08'` (`accent@0.12` dark), `stroke='accent'`, `stroke_width=1.6` [1.2], role chip `accent@0.25` (`accent@0.26` dark) with accent text, **ink** title (the title stays readable; only the border + role chip carry the accent).
- **One focal arrow set** (`focal-in` and `focal-out`, `kind='accent', width=1.6`) — edges into and out of the focal node.

If zero or >1 of any focal slot are declared, halt and ask the user.

---

## 6. Dark mode

Build both skins from one `build(skin)` function. `paper`, `ink`, `muted`, `soft`, `link` and `accent` take their dark values from [`style-guide.md`](style-guide.md) automatically, so `ink@0.12` resolves to dark ink on light paper and light ink on dark paper. Only these differ between modes, and only in opacity:

| Element | Light | Dark | Why it differs |
|---|---|---|---|
| Lane tint | `ink@0.018` | `ink@0.025` | A wash needs slightly more presence on dark paper |
| Label col divider | `ink@0.20` | `ink@0.22` | ditto |
| Focal chip fill | `accent@0.20` | `accent@0.22` | ditto |
| Focal role chip fill | `accent@0.25` | `accent@0.26` | ditto |
| Focal node fill | `accent@0.08` | `accent@0.12` | ditto |
| Default node fill | `#ffffff` (white) | `ink@0.04` | White is opaque; on dark paper the node lifts off the ground instead |
| Default node stroke | `ink@0.25` | `ink@0.20` | Light ink on dark paper reads stronger at equal opacity |

Unchanged across modes: dividers `ink@0.12`, default chip fill `ink@0.12`, role chip `ink@0.10`, focal node stroke `accent`, the §8 data-chip fills and their white text (the original dark file keeps the light series values too), and custom component colors (`C` light → `C_light`, lightened ~15%).

---

## 7. Reproducibility checklist (taste gate)

Before saving, verify **every** item:

1. Canvas `canvas_w × canvas_h` derived via §2, with `oy = 80` for `d.title()`.
2. Header strip at `oy..oy+48`; legend strip at `legend_y_top..canvas_h` (`legend_y_top = oy + 48 + n_lanes * 108`).
3. Every node at `(step_cx(j) - 68, lane_y_top(k) + 12)` size `136×84`, on the 4px grid.
4. Empty cells render nothing — no placeholder rect, no text.
5. Exactly **one** focal step.
6. Exactly **one** focal node.
7. Focal-touching arrows use `kind='accent'` (focal-in / focal-out).
8. All other arrows `normal` (muted solid) or `trigger` (muted dashed `4 3`). Unlabelled by default.
9. Every arrow is a connected `d.edge()` with explicit `exit`/`entry` (and one bend point when it changes lane).
10. Single-bend right-angle routing only — exit right, enter top/bottom (left only for same-lane). No diagonals.
11. Custom component colors ≤ 3 (in addition to the focal pair). Arrows never recolored by component `color`.
12. Subtitle and tool labels stay muted / soft regardless of any component `color`. Input chip skipped on first step's nodes, output chip skipped on last step's nodes.
13. Role chips and data chips are child cells of their node (drag the node in draw.io: everything inside follows).
14. `check_drawio.py --profile default` prints `OK` for both skins.

---

## 8. Data-type chips reference (input + output)

Same codes, positions and paint as `type-data-flow.md` §8, so the two types read identically.

- **Input chip** at `(5.33, 72)` relative to the node — bottom-**left**. Payload entering the node.
- **Output chip** at `(node_w - 29.33, 72)` — bottom-**right**. Payload leaving the node.
- Either chip may be omitted (first/last step, unknown payload).

### Chip codes

| Code | Colour (both skins) | Meaning |
|------|---------------------|---------|
| `DB` | `#5e7a9b` dusty-blue (= `series-2`) | Dataset / tabular records |
| `LS` | `#7c8f6f` sage (= `series-1`) | List / assignment / task |
| `FL` | `#9c6b50` rust-brown (= `series-4`) | File / document / report |
| `TB` | `#b8915a` mustard (= `series-3`) | Table (analysis-ready) / transaction |
| `WB` | `#6e6479` slate (= `series-5`) | Web / press / public release |
| N/A | omit chip entirely | Unknown or not applicable |

**How the series colours pass the checker.** A plain `#hex` fill fails `check_drawio.py` (`FAIL palette`), so do not pass the series hex literals. Since 0.2, ddio parses the series palette, so pass the role: `'series-2'` for `DB`, `'series-1'` for `LS`, and so on. The dark skin then takes each series' dark value from the style guide. The original dark file keeps the light hues instead; to match it exactly, write the fill as draw.io's adaptive `light-dark(hex,hex)` with the light value twice (`shape(..., extra={'fillColor': 'light-dark(#5e7a9b,#5e7a9b)'})`), which the checker also accepts. The example uses the series roles, so it follows any profile. In the dark skin it shows the dark series values, which differ slightly from the original's dark file. The legend swatches (§9) use the same fills. Text: `#ffffff`, `eyebrow` role (mono) at 7px, bold. `accent` is never a chip colour (it is reserved for the focal slots).

`process.py` holds this as `CHIP = {code: 'series-N'}`.

Data-type chip colors are a **separate semantic axis** from the per-node color override (§4). Chip colors describe *payload format*; node color describes *concern type*. A node can have both an `out: TB` chip and a rust-red border simultaneously.

---

## 9. Legend (3- or 4-row strip)

Each row is introduced by a category key left-aligned under the label rule at `x ≈ label_col_w + 4` [144]: `d.text(x, row_cy - 8, w, 16, 'STEPS', role='eyebrow', color='muted', size=9)`. The default legend has **3 rows** (`STEPS` / `DATA TYPE` / `FLOW`); when one or more nodes carry a `color` override (§4), add a `CONCERN` row and grow `legend_h` to 136.

Do not use `d.legend()` for this type: it draws a single `LEGEND` row, and process needs labelled rows. Put legend shapes on the grid first, then centre the text on them.

- **Row 1 — `STEPS`** (`row_cy = legend_y_top + 20`): repeat the header chips (24×24 at `row_cy - 12`, number 9px bold mono) with their uppercase labels in 10px sans `muted`, centred about 40px to the right. Focal step keeps the accent fill and an accent label.
- **Row 2 — `DATA TYPE`** (`legend_y_top + 44`): one swatch (24×12, rx 3, at `row_cy - 4`) per chip type actually used, painted as in §8 (`d.shape(..., fill='series-N')`; the example restyles a hex fill to `light-dark(hex,hex)`), with `CODE · meaning` 32px to the right. The swatch centre is `row_cy + 2`, so the labels and both eyebrow keys (`DATA TYPE` and the sub-hint `LEFT IN · RIGHT OUT`) are centred on `row_cy + 2` too: one shared centre line.
- **Row 3 — `CONCERN`** (only when color overrides are present): one mini-rect per custom color used, with its semantic label.
- **Last row — `FLOW`** (`legend_y_top + 72`, or `+ 100` with a CONCERN row): a ~38px free-ended sample edge per arrow style actually used, `d.edge(None, None, src_point=(x, y), dst_point=(x + 38, y), kind=..., width=..., hop=False)`, with its label about 54px after the start (`Critical handoff`, `Sequential handoff`, `Trigger`).

All legend items align on a single horizontal strip per row. In `process.py` the legend x positions are the original's, mapped through `ox(x) = snap(196 + (x - 148) * 152/112 - 3)`.

---

## 10. Complexity budget

| Dimension | Max |
|---|---|
| Lanes (actors) | 6 |
| Steps | 12 |
| Nodes per lane | Nodes = active steps only — empty cells are invisible |
| Labelled arrows | 0 by default (label only for non-step concepts) |
| Data-type chips per node | 2 (input + output) |
| Custom-colored elements (§4) | 3 (in addition to focal node + focal step) |

Above 6 lanes or 12 steps: split into two diagrams (overview + detail). The checker's generic budget (9 boxes, 12 connectors) is advisory here: an 11-step process exceeds 9 boxes and is still within this type's budget; explain the WARN.

---

## 11. Anti-patterns

- **Placeholder empty cells** — if an actor doesn't participate in a step, leave the cell empty (no box, no text).
- **Diagonal arrows** — every cross-lane connector has exactly one right-angle bend. No straight lines between nodes in different lanes.
- **Left/right port entry on a vertical-dominant arrow** — always exit right, enter top or bottom.
- **More than one focal step / focal node** — pick the single most critical operation.
- **Unlabelled lanes** — every swimlane must identify its actor.
- **All arrows the same style** — orchestration triggers must be dashed to distinguish them from data-flow connectors.
- **`color` override on a focal element** — ignored. Accent always wins.
- **Custom-colored arrows** — connectors are topology-driven; `color` on a node never spreads to its edges.
- **Lane tints over-applied** — a tint on every lane reads as decoration, not signal. Apply to ≤1 lane beyond the default alternation.
- **Data-type chips in a double-line-name node** — skip the chips or shorten the name to one line.
- **More than 12 steps without splitting** — use an overview + detail pair.
- **Chips or labels as top-level cells** — they stay behind when someone drags a node in draw.io. Make them children of the node.
- **Free lines instead of edges** — an unconnected `d.line()` arrow does not follow its nodes. Use connected `d.edge()` calls.
- **Text on the pills** — giving header or legend pills a `value` makes the checker count them as boxes; put the number in a separate text cell.
- **Off-grid chips** — a 20px chip centred on a grid-aligned column lands on a 2px offset and fails the grid check. Use 24 (or 16).

---

## 12. Worked example — full YAML for an extended process variant

The following input block describes an extended process workflow with custom colors and lanes. Every coordinate in the rendered file is derivable from this block via §2 + §3 + §4, demonstrating the parametric layout contract end-to-end.

```yaml
# Quarterly survey — end-to-end workflow (extended variant)
# 6 lanes × 11 steps, 1 focal step + 1 focal node + 3 custom-colored nodes

lanes:
  - { name: ["RD&E"],                 key: "RDE" }
  - { name: ["IT"],                   key: "IT"  }
  - { name: ["FIELD", "SERVICES"],    key: "FLD" }
  - { name: ["SURVEY", "SERVICES"],   key: "SVY" }
  - { name: ["HOUSEHOLD", "UNIT"],    key: "HHU" }
  - { name: ["COMMS &", "MARKETING"], key: "CMM" }

steps:
  - { number: "1",  label: "Design"   }
  - { number: "2",  label: "Assign"   }
  - { number: "3",  label: "Collect",  focal: true }    # focal step header chip
  - { number: "4",  label: "Review"   }
  - { number: "5",  label: "Validate" }
  - { number: "6",  label: "Weight"   }
  - { number: "7",  label: "Clean"    }
  - { number: "8",  label: "Tabulate" }
  - { number: "9",  label: "Approve"  }
  - { number: "10", label: "Publish"  }
  - { number: "11", label: "Upload"   }

nodes:
  - { lane: "RDE", step: 0,  title: "Sample Design",     sub: "Census data → Sample",
      tool: "SAS · Survey Solutions",      chips: {in: null, out: "LS"} }                # first step: no input chip
  - { lane: "IT",  step: 1,  title: "Field Assignment",  sub: "Sample → Field tasks",
      tool: "Survey Solutions",            chips: {in: "LS", out: "LS"} }
  - { lane: "FLD", step: 2,  title: "Data Collection",   sub: "→ 10,464 dwellings",
      tool: "Survey Solutions",            chips: {in: "LS", out: "DB"},  focal: true }   # focal node
  - { lane: "SVY", step: 3,  title: "HQ Review",         sub: "Submissions → Approved",
      tool: "Survey Sol. HQ",              chips: {in: "DB", out: "DB"},  color: "#b85450" }   # rust-red · governance
  - { lane: "IT",  step: 4,  title: "Error Checks",      sub: "Approved → Cleaned",
      tool: "SAS · Scripts",               chips: {in: "DB", out: "DB"},  color: "#5a7d9a" }   # slate-blue · data quality
  - { lane: "RDE", step: 5,  title: "Weight Calculation", sub: "Cleaned → Weighted",
      tool: "SAS",                         chips: null }                                  # 2-line title — chips skipped
  - { lane: "HHU", step: 6,  title: "2° Cleaning",       sub: "Weighted → Analysis",
      tool: "SAS · R · SPSS",              chips: {in: "DB", out: "TB"} }
  - { lane: "HHU", step: 7,  title: "Tables + Brief",    sub: "Analysis → Tables",
      tool: "Excel · SAS",                 chips: {in: "TB", out: "FL"} }
  - { lane: "CMM", step: 8,  title: "Stats Review",      sub: "Tables → Approved",
      tool: "Internal review",             chips: {in: "FL", out: "FL"} }
  - { lane: "CMM", step: 9,  title: "Public Release",    sub: "Approved → Public",
      tool: "Press conference",            chips: {in: "FL", out: "WB"}, color: "#7a8c47" }   # olive-green · data products
  - { lane: "IT",  step: 10, title: "Upload NatStat / SDMX", sub: "Results → Published",
      tool: "Web · SDMX API",              chips: null }                                  # 2-line title — chips skipped

arrows:
  - { from: {lane: "RDE", step: 0}, to: {lane: "IT",  step: 1},  style: "normal"    }
  - { from: {lane: "IT",  step: 1}, to: {lane: "FLD", step: 2},  style: "focal-in"  }     # → focal
  - { from: {lane: "FLD", step: 2}, to: {lane: "SVY", step: 3},  style: "focal-out" }     # ← focal
  - { from: {lane: "SVY", step: 3}, to: {lane: "IT",  step: 4},  style: "normal"    }     # upward
  - { from: {lane: "IT",  step: 4}, to: {lane: "RDE", step: 5},  style: "normal"    }     # upward
  - { from: {lane: "RDE", step: 5}, to: {lane: "HHU", step: 6},  style: "normal"    }     # downward, skips 2 lanes
  - { from: {lane: "HHU", step: 6}, to: {lane: "HHU", step: 7},  style: "normal"    }     # same lane
  - { from: {lane: "HHU", step: 7}, to: {lane: "CMM", step: 8},  style: "normal"    }
  - { from: {lane: "CMM", step: 8}, to: {lane: "CMM", step: 9},  style: "normal"    }     # same lane
  - { from: {lane: "CMM", step: 9}, to: {lane: "IT",  step: 10}, style: "normal"    }     # upward, skips 4 lanes

dark: false
```

### 12.1 What this YAML proves

Run §2 of this reference with these inputs:

- `n_lanes = 6`, `n_steps = 11`, `has_color_row = true` (3 nodes carry `color`).
- `canvas_w = 188 + 11 * 152 + 36 = 1896`.
- `legend_h = 136`, `canvas_h = 80 + 48 + 6 * 108 + 136 = 912`.
- Lane y_top = [128, 236, 344, 452, 560, 668]; lane mid = [182, 290, 398, 506, 614, 722].
- Step cx = [264, 416, 568, 720, 872, 1024, 1176, 1328, 1480, 1632, 1784].
- Node 4 (HQ Review): step=3, lane="SVY" (k=3) → x = 720-68 = 652, y = 452+12 = 464.
- Node 5 (Error Checks): step=4, lane="IT" (k=1) → x = 872-68 = 804, y = 236+12 = 248.
- Node 10 (Public Release): step=9, lane="CMM" (k=5) → x = 1632-68 = 1564, y = 668+12 = 680.

(The original reference lists the last two cx values as 1208 and 1320; the formula gives 1206 and 1318 at the original scale. The port follows the formula.)

A fresh generation from this YAML produces deterministic coordinates directly from the formula without manual tweaking. Two-line titles in this variant (`Weight Calculation`, `Upload NatStat / SDMX`) need `node_h = 92` or a shorter name; at 12px the port fits about 17 characters per line in a 136px node. The custom colours fail the palette check unless remapped (§4.5).

### 12.2 Adapting this YAML to a different process

To document a different process, change only the value of these inputs (in `process.py`: the `LANES`, `STEPS`, `FOCAL_STEP`, `NODES`, `EDGES` tables):

- **Lanes**: rename `lanes[k].name` to your team names; update each `nodes[i].lane` to match. Up to 6 lanes.
- **Steps**: rename `steps[j].label`, move `focal: true` to the step that defines the diagram's central claim. Up to 12 steps.
- **Nodes**: write one entry per `(lane, step)` cell that has work. Leave cells empty (no entry) to render nothing.
- **Colors**: choose `color` on at most 3 nodes (§4 cap).
- **Arrows**: declare every edge explicitly with `style: normal | focal-in | focal-out | trigger`. The routing rule (§3.1) fills in the geometry.

Everything else — canvas sizing, chip positions, legend layout, dark-mode opacities — is derivable. The YAML is the **source of truth**; the `.drawio` is one rendering of it (light and dark derive from the same inputs through `build(skin)`).

---

## 13. Examples

- `examples/example-process.drawio` — light: order fulfillment across four teams (Customer, Support, Warehouse, Finance), 8 steps, focal step 3 Allocate, focal node Allocate stock, focal-in from Verify order and focal-out to Pick items, data-type chips DB/LS/FL/TB/WB.
- `examples/example-process-dark.drawio` — same, dark skin.
- `examples/src/process.py` — the generator for both, with the `restyle()`, `regeom()` and `chip()` helpers (written before 0.2) and the `CHIP` series table.

The original also ships `example-process-full.html` (editorial-card frame). It has no draw.io port yet; build it from the same script plus `d.card()` for the summary cards.

---

## 14. What draw.io cannot reproduce

- **Dot pattern background.** draw.io has no pattern fill that exports; hundreds of dot shapes would swamp the file. The paper is plain.
- **Letter-spacing.** Step labels, lane labels and legend keys are tracked caps in the original and render untracked.
- **Colour literals.** `check_drawio.py` only accepts parsed profile roles (now including `series-1`..`series-5`), white and `light-dark(...)` values. The data-type chips use the series roles or `light-dark(hex,hex)` (§8). Per-node / per-step / per-lane `color` overrides (§4) written as plain `#hex` fail the check.
- **Exact SVG baselines.** draw.io places text by box, not baseline. The port centres each line in a box so it lands within about 1px of the original baseline; step numbers sit centred in their chip.
- **Chip and step sizes.** The 4px grid forces the step chips to 24px (the original 16 scales to 21.3) and nodes to 136×84 (scaled 133×85).
- **Smaller trigger arrowhead.** ddio has one arrowhead size; the trigger's dash carries the distinction.
- **One sublabel colour per node.** `node()` takes a single `sub_color`, so the soft tool line is restyled after the call (§2.4). (Chips as child shapes and the focal stroke width are ddio 0.2 arguments, `shape(parent=...)` and `node(stroke_width=...)`; the example predates 0.2 and still patches them.) The light node fill is `#ffffff` (the `paper` role is white-smoke); white is a valid spec the checker admits, not a gap.
