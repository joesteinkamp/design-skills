# Data Flow

**Best for:** visualising how data moves through a pipeline *across organisational roles* — who initiates, who processes, who publishes, and who consumes. The canonical use case is a multi-role data platform (Admin → Engineers → Scientists → Consumers) with 4–6 process steps. Use when the reader needs to understand **who does what at each stage**, not just the technical components.

Prefer standard **Swimlane** for cross-functional business processes (HR approvals, support tickets). Use **Data flow** when the subject is a data pipeline with typed payloads (raw files, tables, reports) and role-scoped access boundaries.

This type is **parametric** — the inputs schema in §1 drives every coordinate via the formulas in §2. Two generations from the same inputs must produce identical `.drawio` geometry. The model script is `examples/src/data-flow.py`: its constant block (`LC, SLOT, NW, NH, HEAD, LANE, LEG`) and its `STEPS` / `LANES` / `NODES` tables are the §1 inputs in Python form.

---

## 1. Inputs — the parameter contract

```yaml
lanes:                              # 1..4 horizontal swimlanes (top to bottom)
  - { name: ["DATA", "ADMINS"],     key: "ADM" }
  - { name: ["DATA", "ENGINEERS"],  key: "ENG" }
  - { name: ["DATA", "SCIENTISTS"], key: "SCI" }
  - { name: ["DATA", "CONSUMERS"],  key: "CON" }

steps:                              # 1..6 columns (left to right)
  - { number: "01", label: "COLLECT" }
  - { number: "02", label: "STORE" }
  - { number: "03", label: "TRANSFORM" }
  - { number: "04", label: "ANALYZE",  focal: true }   # focal step header chip — accent fill
  - { number: "05", label: "PUBLISH" }

nodes:                              # explicit per-cell entries; empty cells render nothing
  - { lane: "ADM", step: 0, title: "Project Setup",   sub: "create · assign roles",     tool: "Platform console" }
  - { lane: "ADM", step: 1, title: "Access Control",  sub: "bucket policies · LDAP",    tool: "MinIO · LDAP console",
      color: "#b85450" }            # tinted rust-red to flag governance/identity concern
  - { lane: "ENG", step: 0, title: "Source Ingest",   sub: "ext. sources → raw",        tool: "NiFi · API · SFTP",
      chips: {in: "WB", out: "DB"} }                    # web payload in, dataset out
  - { lane: "ENG", step: 1, title: "Raw Store",       sub: "raw landing zones",         tool: "MinIO raw",
      chips: {in: "DB", out: "DB"} }                    # raw stays raw inside the landing zone
  - { lane: "ENG", step: 2, title: "Clean & Stage",   sub: "raw → staging → anon",      tool: "NiFi · Trino",
      chips: {in: "DB", out: "TB"} }                    # raw dataset → analysis-ready table
  - { lane: "SCI", step: 3, title: "Explore & Model", sub: "anon data → insights",      tool: "JupyterHub · Trino",
      chips: {in: "TB", out: "FL"}, focal: true }       # focal — table in, file/report out
  - { lane: "SCI", step: 4, title: "Publish Findings", sub: "models → dashboards",      tool: "Superset · Reports",
      chips: {in: "FL", out: "FL"} }                    # report in, report out (pass-through to publish)
  - { lane: "CON", step: 4, title: "Query Insights",   sub: "aggregated views",         tool: "Trino (read-only)",
      chips: {in: "TB", out: "TB"} }                    # consumers read tables, hand off tables

arrows:                             # explicit edges; styles bind to topology (see §3)
  - { from: {lane: "ADM", step: 0}, to: {lane: "ADM", step: 1}, style: "muted" }
  - { from: {lane: "ADM", step: 0}, to: {lane: "ENG", step: 0}, style: "trigger" }   # dashed governance
  - { from: {lane: "ADM", step: 1}, to: {lane: "ENG", step: 1}, style: "trigger" }
  - { from: {lane: "ENG", step: 0}, to: {lane: "ENG", step: 1}, style: "muted" }
  - { from: {lane: "ENG", step: 1}, to: {lane: "ENG", step: 2}, style: "muted" }
  - { from: {lane: "ENG", step: 2}, to: {lane: "SCI", step: 3}, style: "accent",     # focal cross-role
      label: "anon data" }
  - { from: {lane: "SCI", step: 3}, to: {lane: "SCI", step: 4}, style: "muted" }
  - { from: {lane: "SCI", step: 4}, to: {lane: "CON", step: 4}, style: "link" }     # teal: published

dark: false
```

**Reserved field semantics:**
- `lanes[k].key` — the 3-letter role chip text (e.g., `ADM`, `ENG`, `SCI`, `CON`). Used inside every node in that lane.
- `lanes[k].name` — two-line lane label; both lines use the uppercase `eyebrow` role.
- `steps[j].focal: true` — exactly **one** step may declare this. Header chip renders in accent.
- `nodes[i].focal: true` — exactly **one** node may declare this. Renders with accent border (§5).
- `nodes[i].chips` — data-type chips for the node. Either form accepted:
  - **Object form (preferred):** `{in: "<CODE>", out: "<CODE>"}` — explicit input/output semantic. Either side optional.
  - **Array form:** `["<INPUT_CODE>", "<OUTPUT_CODE>"]` — first item is input, second is output.
  - Codes from §8 (`WB`, `DB`, `TB`, `FL`, `LS`). Position is **fixed**: input chip on the node's bottom-**left**, output chip on the bottom-**right**.
- `nodes[i].color` — optional **per-node color override**. Any valid `"#hex"` string is accepted; the §4 palette is recommended for cross-diagram consistency but not required. Every node can carry its own color independently of others. (In draw.io, write the literal as draw.io's adaptive `light-dark(C,C_light)` so it passes the checker's palette test; see §4 and §13.)

---

## 2. Layout formulas — deterministic geometry

The original SVG uses a 728-wide viewBox with 5–9px type. The draw.io port draws the same formulas at **4/3 scale, re-snapped to the 4px grid**. At 4/3 the node title lands on the guide's 12px `node-name` role and the sublabels on the 9px `sublabel` role, so `d.node()` can draw nodes without size overrides, and every top-level vertex sits on the grid the checker enforces. Original values are in brackets.

```
oy               = 80                                                 # room for d.title(); everything below is offset by oy
label_col_w      = 188   [140]
step_slot_w      = 152   [112]
right_pad        = 36    [28]
n_steps          = len(steps)
n_lanes          = len(lanes)

# Canvas
canvas_w         = label_col_w + n_steps * step_slot_w + right_pad   # 5 steps → 984   [728]
header_h         = 48    [36]
lane_h           = 108   [80]
has_color_row    = any(node.color or step.color or lane.color in inputs)
legend_h         = 136 if has_color_row else 108                      [100 / 80]
canvas_h         = oy + header_h + n_lanes * lane_h + legend_h        # 3 lanes, no colors → 560

# Header strip (top)
step_chip_y      = oy + 8                                             # 40×20 pill, rx 10   [32×16 at y=6]
step_number_box  = (step_cx(j) - 20, oy + 8, 40, 16)                  # centred text, 9px bold mono
step_label_box   = (step_cx(j) - 56, oy + 28, 112, 16)                # centred text, 9px mono   [baseline y=29]

# Lane positions
lane_y_top(k)    = oy + header_h + k * lane_h                         # 128, 236, 344 (452 = legend top)
lane_y_mid(k)    = lane_y_top(k) + lane_h/2                           # 182, 290, 398
lane_label_box   = (14, lane_y_mid(k) - 17, 160, 16) and (14, lane_y_mid(k) - 1, 160, 16)

# Step / node center x
step_cx(j)       = label_col_w + j * step_slot_w + step_slot_w/2      # 264, 416, 568, 720, 872

# Nodes
node_w           = 136   [100]
node_h           = 84    [64]
node_x(j)        = step_cx(j) - node_w/2                              # 196, 348, 500, 652, 804
node_y(k)        = lane_y_top(k) + 12                                 # 140, 248, 356   [+8]

# Legend strip (bottom)
legend_y_top     = oy + header_h + n_lanes * lane_h                   # 452
legend_row_y     = [legend_y_top + 12, legend_y_top + 38, legend_y_top + 66]   # tops of 16px text rows
```

Every top-level shape and node position above is a multiple of 4; text cells (lane labels, legend rows, step labels) and child-cell offsets are exempt, as the checker allows. Pick constants for other lane/step counts the same way: scale the original by 4/3 and round to the nearest multiple of 4 that keeps `step_cx(j) ± node_w/2` on the grid.

### 2.1 Background structure

- Paper fill across the full canvas: `Diagram(...)` adds the locked paper rect itself.
- Dot pattern: **not drawn** (see §13).
- Alternating lane tints: even-indexed lanes (0, 2, …) get a full-width rect behind everything:
  `d.shape(f'tint{k}', 0, lane_y_top(k), canvas_w, lane_h, fill='ink@0.018', stroke='none', layer='zones')` (`ink@0.025` in dark).
- Lane dividers: `d.line(0, y, canvas_w, y, color='ink@0.12', width=1)` at every `lane_y_top(k)` and at `legend_y_top`.
- Label column right border: `d.line(label_col_w, lane_y_top(0), label_col_w, legend_y_top, color='ink@0.12', width=1)`.

### 2.2 Step header chip

Per step `j`, an empty pill plus two text cells (keep the value off the pill so the checker does not count it as a box):

```python
d.shape(f'step{j}', step_cx(j) - 20, oy + 8, 40, 20, fill='ink@0.12', stroke='none', rx=10)
d.text(step_cx(j) - 20, oy + 8, 40, 16, '01', role='eyebrow', color='ink', align='center', size=9, bold=True)
d.text(step_cx(j) - 56, oy + 28, 112, 16, 'INGEST', role='eyebrow', color='muted', align='center', size=9)
```

Default fill: `ink@0.12`, number text `ink`, label text `muted`.
Focal fill: `accent@0.20` (`accent@0.22` dark), number + label text `accent`.
Per-step `color` override (§4): fill `C@0.20`, text `C`.

### 2.3 Lane labels

Two `d.text()` cells per lane, `role='eyebrow'`, uppercase, `color='muted'`, `size=10.5`, centred in the label column at `lane_y_mid(k) - 17` and `lane_y_mid(k) - 1` (16px boxes). Two cells rather than one `\n` label, because draw.io's line height (about 1.2em) is tighter than the original 12px line pitch.

Per-lane `color` override (§4): label colour `C`, lane tint `C@0.04` instead of `ink@0.018`.

### 2.4 Node content layout (inside the 136×84 box)

The box is a real `d.node()` vertex, so the title is its own label and edges connect to it. Everything inside is a **child** cell, so it moves when the node is dragged:

```python
def chip(parent, cid, x, y, w, h, value, fill, color, size, mark=False):   # a filled child shape
    return d.shape(cid, x, y, w, h, fill=fill, stroke='none', rx=4, value=value, role='eyebrow', color=color,
                   size=size, parent=parent, mark=mark, extra={'fontStyle': '1'})

nid = d.node('clean', node_x, node_y, 136, 84, 'Clean & Model', sub=['raw → trusted table', 'Trino · notebooks'],
             kind=None, fill='paper', stroke='ink@0.25', rx=8, name_top=15, sub_gap=10)   # title baseline at node_y + 27; sub lines stay at y+37 / y+52
restyle(d, f'{nid}-sub2', fontColor=d.skin.color('soft')[0])   # tool line is soft; sub line stays muted
chip(nid, 'clean-role', 5.33, 5.33, 24, 13.33, 'SCI', 'ink@0.12', 'ink', 8)       # role chip, top-left
chip(nid, 'clean-in',   5.33, 72,   24, 10.67, 'DB', CHIP['DB'], '#ffffff', 7)    # input chip, bottom-left
chip(nid, 'clean-out', 106.67, 72,  24, 10.67, 'TB', CHIP['TB'], '#ffffff', 7)    # output chip, bottom-right
```

| Element | Original (100×64) | Port (136×84, relative to the node) |
|---|---|---|
| role chip | 18×10 at (4,4), rx 3, text 6px/600 | 24×13.3 at (5.3,5.3), rx 4, text 8px bold mono |
| title | baseline +23, 9px | `node-name` 12px, `name_top=15` (with `sub_gap=10`, because `name_top` also moves the sub lines) |
| sub | baseline +35, 6.5px, muted | `sublabel` 9px child, muted |
| tool | baseline +47, 6.5px, soft | `sublabel` 9px child, recoloured `soft` |
| data chip IN | 16×8 at (4,54), rx 3 | 24×10.7 at (5.3,72), rx 4, text 7px bold white |
| data chip OUT | 16×8 at (80,54) | 24×10.7 at (106.7,72) |

`CHIP` maps each code to its fill (§8). Since 0.2 a chip is a real child shape (`shape(..., parent=node)`), so it drags with its node. With `parent=None` the helper draws a top-level chip, which the legend uses; pass `mark=True` there so its fractional size and its text stay out of the grid and box checks. `restyle()` is still needed for the tool line, because `node()` takes one `sub_color` for all sublabel lines. The example predates 0.2: its `chip()` is a `d.text(..., mask=True)` cell whose paper mask is restyled to the chip fill, and its `restyle()` also patches `spacingTop` and the focal stroke width; new diagrams should use `shape(parent=)` and `node(name_top=15, sub_gap=10, stroke_width=...)` instead. `d.node(tag=...)` is **not** used for the role chip: it draws an outlined tag, and the original chip is filled.

Empty cells (no node entry) render **nothing**. No placeholder rect, no role chip, no label — the cell is invisible.

---

## 3. Arrow rules (mandatory)

Four styles, bound to topology. Every schematic arrow is a **connected** `d.edge(src, dst, ...)` with explicit ports, so nodes drag with their arrows. `save()` writes edges before nodes, which keeps the original z-order rule (node fills mask line ends).

| `style` | ddio call | Width | Dash | When required |
|---|---|---|---|---|
| `muted` | `d.edge(a, b, width=1.33)` | 1.33 [1.0] | — | Standard data hand-off between steps or within a lane. |
| `trigger` | `d.edge(a, b, width=1.33, dashed='4 3')` | 1.33 [1.0] | `4 3` | Governance trigger — an admin action enables downstream work. Unlabelled. |
| `accent` | `d.edge(a, b, label, kind='accent', width=1.6)` | 1.6 [1.2] | — | Focal cross-role handoff. **Exactly one per diagram**, labeled. |
| `link` | `d.edge(a, b, kind='link', width=1.33)` | 1.33 [1.0] | — | Published / externally-consumed output. |

Widths are the original's at 4/3 (1.0 → 1.33, 1.2 → 1.6); the legend FLOW samples use the same widths. Arrowheads are draw.io `block` markers at size 6, filled in the stroke colour; they replace the three SVG `<marker>` defs. Pass `hop=False` on all of them: data-flow arrows never cross.

### 3.1 Routing rules (non-negotiable)

- **Single-bend routing:** horizontal-first, then vertical. Exit a node from the **right edge**; enter from the **left** (same-lane horizontal) or **top/bottom** (cross-lane vertical).
  - Same lane: `exit=(1, 0.5), entry=(0, 0.5)`, no points.
  - Cross-lane cross-step: `exit=(1, 0.5), entry=(0.5, 0), points=[(step_cx(j_to), lane_y_mid(k_from))]`. The edge runs right past the source to the target's centre line, then drops into its top.
  - Same-step cross-lane (vertical, e.g. admin → engineers trigger): `exit=(0.5, 1), entry=(0.5, 0)`, no points.
- **No diagonals.** draw.io's `rounded=1` orthogonal edge gives the 8px rounded bend (the original Q-bezier `r=8`).
- **Labels:** only the `accent` arrow gets a label. Pass it as the edge `label` so it travels with the edge; the library puts it on a paper `labelBackgroundColor` mask. The original label is accent-coloured at 8px, so pass `label_color='accent', label_size=10.5` to `edge()` (the example predates 0.2 and restyles the edge after creating it). Place it on the horizontal run above the stroke: `label_pos≈-0.48, label_offset=(0, -19)` for the example route.
- Other arrows are unlabelled.

---

## 4. Component color override

Any node, lane, or step may declare an optional `color: "#hex"`. Mirrors high-level §3.4 and dp-integration §4 so the rule reads identically across types.

### 4.1 Per-node `color`

Applied to (`C@0.06` means the literal at that opacity, e.g. `'#b85450@0.06'`):

| Element | Light | Dark |
|---|---|---|
| Container fill | `C@0.06` | `C_light@0.10` |
| Container stroke | `C@0.35` (width 1) | `C_light@0.45` |
| Role chip fill | `C@0.18` | `C_light@0.22` |
| Role chip text | `C` | `C_light` |
| Title text | `name_color=C` | `C_light` |
| Sub-label | **unchanged** (muted) | **unchanged** (muted) |
| Tool label | **unchanged** (soft) | **unchanged** (soft) |
| Data-type chips | **unchanged** | **unchanged** |
| Arrows touching this node | **unchanged** — topology-driven | **unchanged** |

`C_light` = the same hex lightened ~15% for dark-mode contrast (e.g., `#b85450` → `#d97a78`).

**In draw.io:** a literal hex is not a role colour, so the checker rejects it. After creating each coloured cell, rewrite every `fillColor=`, `strokeColor=` and `fontColor=` literal to draw.io's adaptive `light-dark(C,C_light)` (the opacity stays in `fillOpacity`/`opacity`), the same way `examples/src/line.py` and `radar.py` recolour series strokes. The checker accepts that form and must still print OK.

### 4.2 Per-step `color`

Replaces the step header pill's fill with `C@0.20` and the number + label text colour with `C`. The legend's matching step entry uses the same colours.

### 4.3 Per-lane `color`

Replaces the lane tint with `C@0.04` (only for even-indexed lanes that receive a tint by default — or extend to all lanes if explicitly chosen) and the lane label text colour with `C`. Use sparingly; lane tints are easy to over-apply.

### 4.4 Rules

- **Never on focal nodes / focal steps.** The accent already carries that signal. A `color` on a focal element is ignored.
- **Never on arrows.** Arrows are topology-driven. If you want a colored edge, pick a different `style` from §3, not a color override.
- **Cap at 3 custom-colored elements** per diagram (nodes + lanes + steps combined), in addition to the focal pair (focal node + focal step header). Above 3 the visual signal starts to fragment — if you need more, split the diagram or rethink whether each color carries distinct meaning.
- **Subtitles and tool labels stay muted.** Only the primary identity (border + role chip + title + icon) carries the color signal.

### 4.5 Semantic palette (recommended)

Same palette as high-level / dp-integration so a reader scanning multiple diagrams sees the same colors meaning the same thing:

- `#b85450` rust-red — Security / Identity / Governance (admin nodes, LDAP, access control)
- `#5a7d9a` slate-blue — Observability / Quality (monitoring, data-quality gates, lineage)
- `#7a8c47` olive-green — Governance / Lineage (catalog, metadata)
- `#8c6d3f` warm-brown — Backup / DR / Archive

---

## 5. Focal rule

The data-flow diagram is built around **one cross-role handoff** that defines its central claim. Three focal slots, exactly one entry each:

- **One focal step** (`steps[j].focal: true`) — typically the analytical pivot (Analyze, Model, …). Header pill and legend pill both render in accent.
- **One focal node** (`nodes[i].focal: true`) — the node that *receives* the focal handoff. `fill='accent@0.07'` (`accent@0.12` dark), `stroke='accent'`, `stroke_width=1.6`, accent role chip (`accent@0.20` fill, accent text), ink title.
- **One focal arrow** (`kind='accent'`) — the cross-role handoff into the focal node. Solid accent stroke + labeled with a short payload descriptor (e.g., `anon data`).

If zero or >1 of any focal slot are declared, halt and ask the user.

---

## 6. Dark mode

Build both skins from one `build(skin)` function. Role specs flip automatically (`ink` is light in the dark skin), so most calls are identical; only the opacities below differ.

| Token | Light | Dark |
|---|---|---|
| Paper | `paper` | `paper` (dark value) |
| Ink / Muted / Soft / Accent / Link | role | role (dark values) |
| Dot pattern | not drawn | not drawn |
| Lane tint | `ink@0.018` | `ink@0.025` |
| Dividers | `ink@0.12` | `ink@0.12` |
| Default chip fill | `ink@0.12` | `ink@0.12` |
| Focal chip fill | `accent@0.20` | `accent@0.22` |
| Default node fill | `paper` | `ink@0.04` |
| Default node stroke | `ink@0.25` | `ink@0.20` |
| Focal node fill | `accent@0.07` | `accent@0.12` |
| Focal node stroke | `accent` | `accent` |
| Data-type chips | §8 literals | same literals (the original dark file keeps them) |
| Custom component colors | `C` | `C_light` (lighten ~15%) |

---

## 7. Reproducibility checklist (taste gate)

Before saving, verify **every** item:

1. Canvas `canvas_w × canvas_h` derived from `n_steps` and `n_lanes` via §2, with `oy` for the title.
2. Header strip at `oy..oy+48`; legend strip at `legend_y_top..canvas_h`.
3. Every node at `(step_cx(j) - 68, lane_y_top(k) + 12)` size `136×84`, all on the 4px grid.
4. Empty cells render nothing — no placeholder rect, no text.
5. Exactly **one** focal step.
6. Exactly **one** focal node.
7. Exactly **one** focal arrow (`kind='accent'`). Labeled, on a paper label mask.
8. All other arrows unlabelled.
9. Every arrow is a connected edge with explicit `exit`/`entry` (and one bend point when it changes lane and step).
10. Single-bend routing only — no diagonals.
11. Custom component colors ≤ 3 (in addition to the focal pair). Arrows never recolored by component `color`.
12. Subtitle and tool labels stay muted / soft regardless of any component `color`.
13. Role chips and data chips are child cells of their node (drag the node in draw.io: everything inside follows).
14. `check_drawio.py --profile default` prints OK (chip fills are series roles; per-node override literals are written as `light-dark()`, §13).

---

## 8. Data-type chips reference (input + output)

Small badges at the bottom of each node, one for input and one for output, 24×10.7 rx 4 in the port [16×8 rx 3]. Position is **non-negotiable**:

- **Input chip** at `(5.33, 72)` relative to the node — bottom-**left**. Represents the payload format *entering* the node from upstream.
- **Output chip** at `(node_w - 29.33, 72)` — bottom-**right**. Represents the payload format *leaving* the node toward downstream.

Either chip may be omitted (e.g., a sink node has only an input chip; a source-only node has only an output chip). Reading the diagram becomes a payload-transformation trace: scan a row, read each node's input → output, and you see exactly what shape the data takes at each hand-off.

### Chip codes

| Code | Color | Meaning |
|------|-------|---------|
| `WB` | `#6e6479` (mauve, = `series-5`) | Web / Public data |
| `DB` | `#5e7a9b` (steel-blue, = `series-2`) | Dataset / Raw file |
| `TB` | `#b8915a` (amber, = `series-3`) | Table / Analysis-ready |
| `FL` | `#9c6b50` (sienna, = `series-4`) | File / Report / Export |
| `LS` | `#7c8f6f` (sage, = `series-1`) | Live stream / Event |

The original reference lists `LS` as `#4a7c59` (forest), but its shipped example draws `LS` in `#7c8f6f`. The port follows the example, which keeps all five codes inside the guide's series palette.

Text inside chip: `#ffffff`, `eyebrow` role (mono) at 7px, bold.

Data-type chip colors are a **separate semantic axis** from the per-node color override (§4). The chip colors describe *payload format*; the node color override describes *concern type* (governance, observability, …). Don't conflate them — a node can have both an `out: TB` amber chip and a rust-red border color simultaneously.

---

## 9. Legend (3- or 4-row strip)

Each row is introduced by a category label right-aligned to `x = 218` [164]: `d.text(98, row_y, 120, 16, 'STEPS', role='eyebrow', color='muted', align='right', size=9)`. The default legend has **3 rows** (`STEPS` / `DATA TYPE` / `FLOW`); when one or more nodes carry a `color` override (§4), add a `CONCERN` row and grow `legend_h` to 136.

Do not use `d.legend()` for this type: it draws a single `LEGEND` row, and data flow needs labelled rows.

- **Row 1 — `STEPS`**: repeat the header pills (32×16, rx 8, number 9px bold mono) with sentence-case labels in 9px sans `muted` 44px to the right. Focal step keeps the accent fill.
- **Row 2 — `DATA TYPE`**: one chip per chip type actually used, label 30px to the right. The chip is the same size as the node chips (24×10.67, rx 4), drawn with the same `chip()` helper as a top-level cell (`parent=None`, `mark=True`, so its fractional size is exempt from the grid), vertically centred on the row (`row_y + 2.67`). **Append the sub-hint** `left chip = input · right chip = output` in 9px `muted` after the chips. This makes the position-based input/output convention explicit for first-time readers.
- **Row 3 — `CONCERN`** (only when color overrides are present): one mini-rect per custom color used, with its semantic label (e.g., `Identity · Governance`, `Data Quality · Observability`). The focal accent swatch is also shown here so the reader sees all three colored axes side-by-side.
- **Row 4 — `FLOW`** (last row): a 32px free-ended sample edge per arrow style actually used, `d.edge(None, None, src_point=(x, y), dst_point=(x + 32, y), kind=..., width=..., hop=False)`, with its label 43px after the start.

All legend items align on a single horizontal strip per row. Do not stack vertically inside a box.

---

## 10. Complexity budget

| Dimension | Max |
|---|---|
| Lanes (roles) | 4 |
| Steps | 6 |
| Nodes per lane | Nodes = active steps only — empty cells are invisible (no placeholder box) |
| Labelled arrows | 1 (focal accent only) |
| Data-type chips per node | 2 |
| Custom-colored elements (§4) | 3 (in addition to focal node + focal step) |

Above 4 lanes or 6 steps: split into two diagrams (e.g., ingestion pipeline / analytics pipeline). The checker's generic budget (9 boxes, 12 connectors) is advisory here: a full 4×6 grid can exceed it, and that is still within this type's budget.

---

## 11. Anti-patterns

- **Placeholder empty cells** — if a role doesn't participate in a step, leave the cell empty (no box, no text).
- **More than one labelled arrow** — only the focal cross-role handoff gets a label.
- **Diagonal arrows** — always horizontal-first, then vertical; single right-angle bend.
- **`title` role for node titles** — node titles use the `node-name` role (technical context). Only the page title (`d.title()`) uses `title`.
- **Accent on more than one node, one step, one arrow** — focal = one node + one step + one arrow, max.
- **`node-name` role for role labels** — lane labels always use the uppercase `eyebrow` role (they are identifiers, not prose).
- **`color` override on a focal element** — ignored. Accent always wins.
- **Custom-colored arrows** — arrows are topology-driven. Color on a node never spreads to its edges.
- **Lane tints over-applied** — a tint on every lane reads as decoration, not signal. Apply to ≤1 lane (beyond the default alternation).
- **Chips or labels as top-level cells** — they stay behind when someone drags a node in draw.io. Make them children of the node.
- **Free lines instead of edges** — an unconnected `d.line()` arrow does not follow its nodes. Use connected `d.edge()` calls.
- **Text on the pills** — giving header or legend pills a `value` makes the checker count them as boxes; put the number in a separate text cell.

---

## 12. Examples

- `examples/example-data-flow.drawio` — light: the analytics pipeline, 3 roles × 5 steps (Data Engineer, Data Scientist, Analytics Analyst), focal step 03 Transform, focal node Clean & Model, focal arrow `RAW TABLE`.
- `examples/example-data-flow-dark.drawio` — same, dark skin.
- `examples/src/data-flow.py` — the generator for both, with the `restyle()` and `chip()` helpers.

The original also ships `example-data-flow-full.html` (editorial-card frame). It has no draw.io port yet; build it from the same script plus `d.card()` for the summary cards.

---

## 13. What draw.io cannot reproduce

- **Dot pattern background.** draw.io has no pattern fill that exports; 1,000+ dot shapes would swamp the file. The paper is plain.
- **Letter-spacing.** Step labels, lane labels, legend labels and the arrow label are tracked caps in the original and render untracked.
- **Chip colours vs the checker.** The data-type chip fills are the guide's series palette, which 0.2 parses as roles, so the checker accepts them with no `light-dark()` rewrite. `'series-2'` etc. pick the dark value in the dark skin; the original keeps the light chip colours there, so to match it pass the light hex (`'#5e7a9b'`), which the checker also accepts because it allows both skins' series values. The example predates 0.2 and still writes chip fills as `light-dark(hex,hex)`. Per-node `color` overrides (§4) with hexes outside the profile still need `light-dark(C,C_light)`.
- **Exact SVG baselines.** draw.io places text by box, not baseline. The port centres each line in a box so it lands within about 1px of the original baseline; step numbers sit centred in their pill, slightly lower than the original's raised number.
- **Library gaps.** Solved in 0.2: chips as child shapes (`shape(parent=)`), the focal label colour (`edge(label_color='accent')`) and the focal stroke width (`node(stroke_width=1.6)`). The example predates 0.2 and patches the style directly (masked child `text()` chips with a restyled fill, a restyled label and stroke). Still open: `node()` takes a single sublabel colour, so the soft tool line is restyled.
