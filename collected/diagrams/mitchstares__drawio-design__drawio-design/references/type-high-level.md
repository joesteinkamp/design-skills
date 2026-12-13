# High-Level

**Best for:** end-to-end data stack overviews — ingestion → storage → query → analytics → visualization — deployed on a container orchestrator (Kubernetes, ECS, Nomad). Combines a phase chevron banner, deployment boundary, orchestration bar, identity footer, and (optionally) a right-side vertical chevron strip for cross-cutting concerns (Orchestration, Security, Observability).

This type is **parametric**. The diagram is fully determined by a small list of inputs (chevrons, sources, components, connections). The formulas below tell you exactly where every shape lands given those inputs — two generations from the same inputs must produce visually identical `.drawio` files.

**draw.io coordinates.** All formulas below are in the original 1000-wide viewBox. A draw.io page also carries the title and eyebrow (`d.title(..., x=4)`), so the port adds **`OY = 80`** to every y, and the page height is `viewBox_h + 80`. x is unchanged. The helpers named below (`chevrons`, `component`, `bar`, `label`, `icon`, `set_style`, `adopt`, `svg_to_cmds`) are defined in `examples/src/high-level.py`. `high-level-vertical.py` imports them with `importlib`, so copy that file when you start a new diagram of this type.

---

## 1. Inputs — the parameter contract

Before drawing, collect these from the user (or accept them as a YAML/JSON block). Everything in this reference is derived from these inputs. Don't invent geometry on the fly.

```yaml
chevrons:                       # ordered left → right; reserved names auto-promote to vertical
  - { name: "Data sources",         columns: 1 }
  - { name: "Ingestion",            columns: 1 }
  - { name: "Storage",              columns: 1 }
  - { name: "Transformation",       columns: 1 }
  - { name: "Visualization",        columns: 1 }
  - { name: "Orchestration",        vertical: true }                     # reserved → pairs with the bar
  - { name: "Security",             vertical: true, color: accent }      # see §3.4: a profile role in draw.io
  - { name: "Observability",        vertical: true }                     # reserved → pairs with crosscut #2

sources:                        # external; rendered in the dashed zone on the left
  - { name: "PostgreSQL", type: "db",     connects_to: ["NiFi"] }
  - { name: "SFTP drop",  type: "ftp",    connects_to: ["NiFi"] }
  - { name: "Web forms",  type: "web",    connects_to: ["NiFi"] }
  - { name: "Legacy",     type: "legacy", connects_to: ["NiFi"] }

components:                     # inside the cluster, plus bars and cross-cutting rows
  - { name: "NiFi",       chevron: "Ingestion",      kind: node,          icon: nifi,     role: "COLL"  }
  - { name: "MinIO",      chevron: "Storage",        kind: node,          icon: minio,    role: "STORE", focal: true }
  - { name: "Trino",      chevron: "Storage",        kind: node,          icon: trino,    role: "VIRT"  }
  - { name: "Notebooks",  chevron: "Transformation", kind: node,          icon: jupyter,  role: "ANLZ"  }
  - { name: "Superset",   chevron: "Visualization",  kind: node,          icon: superset, role: "DASH" }
  - { name: "Airflow",    chevron: "Orchestration",  kind: bar,           icon: airflow,    subtitle: "Apache Airflow" }
  - { name: "Identity",   chevron: "Security",       kind: cross-cutting, icon: keycloak,   subtitle: "Keycloak · LDAP · OIDC",     color: accent }
  - { name: "Monitoring", chevron: "Observability",  kind: cross-cutting, icon: prometheus, subtitle: "Prometheus · Grafana · Loki" }

connections:                    # explicit edges; focal-touching ones become accent automatically
  - { from: "NiFi",    to: "MinIO",                style: "primary" }
  - { from: "NiFi",    to: "Trino",                style: "secondary" }
  - { from: "MinIO",   to: "Notebooks",            style: "primary" }
  - { from: "Trino",   to: "MinIO",                style: "query" }   # read-back (dashed)
  - { from: "Notebooks", to: "Superset",           style: "secondary" }
  - { from: "Airflow", to: ["NiFi", "Trino", "Notebooks"], style: "trigger" }

focal: "MinIO"                  # exactly one; defaults to first kind=node under "Storage"
dark: false
```

**Reserved chevron names** (always vertical, even if `vertical: true` is omitted): `Orchestration`, `Security`, `Observability`, `Governance`, `Backup`.

**Reserved `kind` values:**
- `node` — a standard box inside the cluster (default).
- `bar` — a horizontal strip spanning the cluster top. Typically one (Orchestration); see §5 for the pairing rule.
- `cross-cutting` — a horizontal strip spanning the body width (stops at the strip margin), stacked below the cluster. **Zero or more allowed**; each stacks 44 px below the previous (§2.5) and pairs 1:1 with a vertical chevron (§5).

**Optional `color`** (per component): tints the component's container and content while leaving connectors untouched. See §3.4. Use sparingly — a custom color is a semantic flag (e.g., red = security concern), not decoration. In draw.io it must be a **role of the active profile** (§3.4).

**Source `type` values** → icon mapping (draw them as `path()` stencils, §2.10; the shapes come from `references/primitive-icons.md`):
- `db` → `database`
- `ftp` → `bucket` or upload arrow
- `web` → `internet`
- `legacy` → `server`
- `api` → `api`
- Any explicit icon name in `primitive-icons.md` is also accepted.

---

## 2. Layout formulas — deterministic geometry

Every coordinate below is derived from the inputs. **No hardcoded numbers in examples that aren't justified here.** Every top-level vertex must also sit on the 4px grid (`check_drawio.py` fails anything else); when a formula yields an off-grid x (for example `chevron_cx - 76` with `cx = 866`), move the box by 2px and keep the chevron alignment within 2px.

### 2.1 Canvas

```
has_vertical       = any(c.vertical or c.name in reserved_names for c in chevrons)
right_strip_w      = 28  if has_vertical else 0
strip_margin       = 8   if has_vertical else 0   # gap between body and right strip
effective_w        = 1000 - right_strip_w - strip_margin     # 1000 or 964

n_cross            = count of components with kind == "cross-cutting"
strip_y_bot        = max(428, 388 + n_cross * 44 - 4)        # extends to last crosscut row
viewBox_h          = max(540, strip_y_bot + 112)             # 112 reserved for legend
page               = Diagram(slug, 1000, viewBox_h + 80, ...)   # +80 title band (OY)
```

Every horizontal element (chevron banner, cluster, orchestration bar, identity / cross-cutting bars) ends at `effective_w`. The right strip sits at `x = 1000 - right_strip_w` (= 972). The 8-px band between them is visual breathing room — never put content there.

`viewBox_h` grows when more than one cross-cutting bar is declared: 1 crosscut → 540, 2 → 600 (or 584 if you want it tight; the rule rounds to the next multiple of 20 for clean grids).

Title: `d.title(title, eyebrow=..., x=4)`. `x=4` aligns the title with the content's left edge (the original HTML title sits flush with the SVG), and it gives the long vertical-example title (59 characters at 28px ≈ 990px) a box wide enough for the text-fit check.

### 2.2 Horizontal chevron banner

```
y_banner           = 4            (+OY)
h_banner           = 28
horizontals        = [c for c in chevrons if not c.vertical and c.name not in reserved_names]
sum_columns        = sum(c.columns for c in horizontals)
base_unit          = floor_to_4(effective_w / sum_columns)        # multiple of 4
widths             = [max(120, base_unit * c.columns) for c in horizontals]
widths[-1]         += effective_w - sum(widths)                   # trailing absorbs remainder
x_boundaries       = cumulative_sum([0] + widths)                 # length sum_columns+1
chevron_cx(C)      = (x_boundaries[index(C)] + x_boundaries[index(C)+1]) / 2
```

**Polygon shapes** (in the original, page coordinates; in the port each chevron is one `path()` cell at `(x0, 4+OY, w, 28)` with the same points in local coordinates):
- First (leftmost): `(x0,4) (x1-12,4) (x1,18) (x1-12,32) (x0,32)`
- Middle: `(x0,4) (x1-12,4) (x1,18) (x1-12,32) (x0,32) (x0+12,18)`
- Last (rightmost): `(x0,4) (effective_w,4) (effective_w,32) (x0,32) (x0+12,18)`

```python
chevrons(d, skin, x_boundaries, ['DATA SOURCES', 'INGESTION', ...], effective_w, override={i: fill})
# per chevron:  d.path(f'chev-{i}', x0, 4 + OY, w, 28, [('M',0,0), ('L',w-12,0), ('L',w,14), ...,('Z',)], fill=band, layer='zones')
#               label(d, cx, 21 + OY, name, 7, role='eyebrow', color=BAND_LABEL, bold=False)
```

Fills alternate between two steps of the **phase-band palette** (§6.1): `band-1` / `band-2` in light mode, `band-2` / `band-3` in dark. Labels: `band-label` colour, `eyebrow` role (mono), size 7, centred at `chevron_cx`, baseline 21. draw.io has no letter-spacing, so the original's 0.14em tracking is dropped and the labels read slightly tighter.

**Color override** (per chevron, both horizontal and vertical): a chevron may declare an optional `color` that replaces the alternation fill for that one chevron (`override={index: fill}`). Use it to flag a phase that pairs with a custom-colored component (e.g., `Security` chevron when the Identity bar is tinted). Rules:

- Override applies to the polygon fill only. The label stays `band-label`; it never takes the active skin's `paper`.
- The alternation index doesn't shift; neighboring chevrons keep their natural fill, even if it produces two adjacent same-fill chevrons. Don't try to "fix" this — overrides should be rare (≤ 2 per diagram).
- In dark mode, use the same colour unless contrast against `band-label` falls below 4.5:1; if it does, pick a darker shade for dark mode and document it as a `color_dark` field on that chevron. With the default profile, an `accent` override uses the **light** accent hex `#bf4520` in both skins: the dark accent `#f08a59` gives `#f5f5f5` only ~2.3:1. Both hexes are profile roles, so the palette gate accepts either.
- A chevron color override is independent of any paired component's color, but pairing them (same role on chevron + bar) is the conventional way to make the column "read" as one concern.

### 2.3 Source zone (dashed, external)

```
sources_x          = 4
sources_y          = 40           (+OY)
sources_w          = x_boundaries[1] - 8           # width of the first chevron, minus 4px gutter each side
sources_h          = 336
```

```python
d.zone('sources', 4, 40 + OY, sources_w, 336, fill='ink@0.02', stroke='ink@0.20', dashed='6 3', rx=6)
label(d, sources_x + sources_w / 2, 52 + OY, 'SOURCES', 7, role='eyebrow', color='muted', bold=False)
```

Stroke: `ink @ 0.20`, width 0.8 (the `zone()` default), dash `6 3`, `rx=6`. Zone fill: `ink @ 0.02`. The `SOURCES` label sits **inside** the zone, centred at baseline 52, so pass `label=None` to `zone()` (its own label, even with `label_at='center'`, sits on a paper mask at `y+4`) and add the text separately.

### 2.4 Cluster boundary (solid)

```
cluster_x          = x_boundaries[1] + 4           # starts at end of source zone + 4px gutter
cluster_y          = 40           (+OY)
cluster_w          = effective_w - cluster_x       # extends to right strip / canvas edge
cluster_h          = 336
```

```python
k8s = d.zone('cluster', cluster_x, 40 + OY, cluster_w, 336, fill='ink@0.02', stroke='ink@0.18', rx=8, stroke_width=1.2)
icon(d, 'kubernetes', cluster_x + 16, 348 + OY, 20, 'muted', parent=k8s, origin=(cluster_x, 40 + OY))
label(d, cluster_x + 40, 362 + OY, 'Kubernetes', 8, role='node-name', color='muted', anchor='start', bold=False,
      parent=k8s, origin=(cluster_x, 40 + OY))
```

Stroke: `ink @ 0.18`, width 1.2, `rx=8`. Fill: `ink @ 0.02`. K8s icon + label at `(cluster_x + 16, 348)` (20px icon) and `(cluster_x + 40, 362)` (text baseline). Both are children of the cluster zone, so they move with it.

### 2.5 Cross-cutting bars (identity, observability, …)

Zero or more `kind: cross-cutting` components stack below the cluster. Each gets its own 40-px row with a 4-px gap.

```
crosscuts          = [c for c in components if c.kind == "cross-cutting"]   # ordered as declared
cross_x            = 4
cross_y(k)         = 388 + k * 44                  # 388, 432, 476, …   (+OY)
cross_w            = effective_w - 4               # spans body width, stops at the strip margin
cross_h            = 40
```

```python
b = bar(d, 'identity', 4, cross_y + OY, cross_w, 40, 'ink@0.05', 'ink@0.20', rx=6)   # node(name='') + strokeWidth 0.8
o = (4, cross_y + OY)
icon(d, 'shield', 16, cross_y + 10 + OY, 20, 'muted', parent=b, origin=o)
label(d, effective_w / 2, cross_y + 22 + OY, 'Identity Manager', 10, role='node-name', color='ink', parent=b, origin=o)
label(d, effective_w / 2, cross_y + 34 + OY, '(Active Directory)', 8, parent=b, origin=o)
```

Stroke: `ink @ 0.20`, width 0.8, `rx=6`. Fill: `ink @ 0.05`. Icon at `(16, cross_y(k) + 10)`, name centered at `(effective_w / 2, cross_y(k) + 22)`, subtitle at `(effective_w / 2, cross_y(k) + 34)` (baselines). The bar is a real vertex with an empty label; the icon and both text lines are its children.

Reserved cross-cutting *concerns* (informational; user can name the actual bar whatever they want):
- **Identity / Security** — Keycloak, LDAP/AD, Okta, Auth0, OIDC providers
- **Observability** — Prometheus + Grafana, Datadog, OpenTelemetry, Loki
- **Backup / DR** — Velero, Restic, snapshot orchestrators
- **Governance / Lineage** — OpenMetadata, DataHub, Apache Atlas
- **Secrets / config** — Vault, Sealed Secrets, External Secrets

Each cross-cutting bar pairs 1:1 with a vertical chevron in the right strip (§5).

### 2.6 Orchestration bar component (inside cluster)

```
bar_x              = cluster_x + 12
bar_y              = 52           (+OY)
bar_w              = cluster_w - 24
bar_h              = 44
```

Stroke: `ink @ 0.18`, width 0.8, `rx=4`. Fill: `ink @ 0.05`. Tool icon at the far right: `icon_x = bar_x + bar_w - 38`, `icon_y = 58` (24px icon, 14px inset, `muted`). The vertical example follows this rule; the horizontal original placed it at `- 34`, and its port keeps that position for fidelity; name centered at `(bar_x + bar_w/2, 71)` (size 10, semibold); subtitle at `(bar_x + bar_w/2, 84)` (mono 8, muted). Build it with `bar()` like a cross-cutting row: it must be a vertex, because the trigger drops (§4.4) connect to it.

### 2.7 Component nodes (inside cluster)

```
node_w             = 152
node_h             = 80                            # focal same height, accent border
node_cx(N)         = chevron_cx(N.chevron)         # ← non-negotiable (±2px for the 4px grid)
node_x(N)          = node_cx(N) - node_w/2
```

If a chevron has K nodes assigned, stack them vertically:

```
first_top_y        = 120 if any bar in this column else 64      (+OY)
gap                = 16
row_top(k)         = first_top_y + k * (node_h + gap)   # k = 0..K-1
```

**Focal node:** fill `accent @ 0.08`, stroke `accent`, width 1.2, `rx=8`. Title text in `accent`, size 12; subtitle in `accent` at 75% (`color='accent@0.75'`, which ddio writes as the `accent` hex plus `textOpacity=75`; give the focal box `node(stroke_width=1.2)`). All other nodes: white fill, stroke `ink @ 0.25`, width 1.

```python
component(d, 'nifi', x, y + OY, 152, 80, 'Apache NiFi', 'Collect · route · transform', 'COLL', 'nifi', skin,
          name_dy=46, ico_xy=(x + 120, y + 6 + OY))
component(d, 'minio', x, y + OY, 152, 80, 'MinIO / S3', 'Object store · S3-API', 'STORE', 'minio', skin,
          focal=True, rx=8, name_dy=46, ico_xy=(x + 120, y + 6 + OY))
```

`component()` is `d.node(cid, ..., name='', tag=ROLE)` plus children: the 24×24 icon (a `path()` child of the box), the name (`label(..., size=11, role='node-name')` at baseline `node_y + name_dy`) and the subtitle (mono 8, `sub_dy` px lower: default 12, 14 for the focal; pass `sub_dy=` to match the original, e.g. 16 for the horizontal MinIO). Do not pass `name=`/`sub=` to `node()`: it centres a 12/9px block that collides with the icon and sits ~8px higher than the original.

Role badge top-left at `(node_x+8, node_y+6)`, 12 high — this is `node(tag=...)`. Its width comes from `text_width` (24–36px; the original's hand-sized 22–36px). Icon top-right at `(node_x+node_w-32, node_y+6)`, 24×24, filled in `ink` (focal: `accent`). Name centered at `(node_cx, node_y+44..46)` size 11 sans semibold. Subtitle at `(node_cx, node_y+56..58)` size 8 mono muted.

### 2.8 Source nodes (inside dashed zone)

```
src_node_w         = sources_w - 8
src_node_h         = 64                            # uniform; chosen to fit ≤ 4 sources
src_node_x         = sources_x + 4
src_first_top_y    = 60           (+OY)
src_gap            = 16
src_row_top(k)     = src_first_top_y + k * (src_node_h + src_gap)
```

Same role-badge / icon / name / subtitle pattern as cluster nodes (`component(..., stroke='ink@0.22', name_dy=42, ico_xy=(src_node_x+54, row_top(k)+6))`; name centered at `src_node_x+src_node_w/2, row_top(k)+42`; subtitle one line below). Source icons are outline icons in `ink` at stroke 1.5. Role badge text: `EXT`. Caps at 4 sources; for more, split into a separate diagram.

### 2.9 Right strip — vertical chevrons

```
strip_x            = 1000 - right_strip_w       # 972 when present
strip_w            = 28
verticals          = [c for c in chevrons if c.vertical or c.name in reserved_names]
strip_y_top        = 40
strip_y_bot        = max(428, 388 + n_cross * 44 - 4)   # extends to last crosscut row (see §2.1)
strip_h_total      = strip_y_bot - strip_y_top
heights            = [floor_to_4(strip_h_total / len(verticals))] * len(verticals)
heights[-1]       += strip_h_total - sum(heights)       # last absorbs remainder
```

Examples:
- 2 verticals (Orchestration + Security), 1 crosscut → `heights = [192, 196]`, layout `[40..232, 232..428]`.
- 3 verticals (Orchestration + Security + Observability), 2 crosscuts → `strip_y_bot = 472`, `strip_h_total = 432`, `heights = [144, 144, 144]`, layout `[40..184, 184..328, 328..472]`.

Adjacent edges share the same y (no gap), like horizontal chevrons share x at their boundary.

**Polygon shapes** (top-to-bottom flow, mirrors horizontal §2.2; each is a `path()` at `(972, y0+OY, 28, y1-y0)`):
- First (topmost): flat top, point at bottom — `(strip_x, y0) (strip_x+strip_w, y0) (strip_x+strip_w, y1-12) (strip_x+strip_w/2, y1) (strip_x, y1-12)`
- Middle: notch on top, point on bottom — `(strip_x, y0) (strip_x+strip_w/2, y0+12) (strip_x+strip_w, y0) (strip_x+strip_w, y1-12) (strip_x+strip_w/2, y1) (strip_x, y1-12)`
- Last (bottommost): notch on top, flat bottom — `(strip_x, y0) (strip_x+strip_w/2, y0+12) (strip_x+strip_w, y0) (strip_x+strip_w, y1) (strip_x, y1)`

Fills alternate `band-1` / `band-2` (same phase-band palette as the horizontals, §6.1). Labels: `band-label` colour, `eyebrow` role (mono), size 7, **rotated −90°** (reads bottom-to-top), centred at `(strip_x + strip_w/2, (y0+y1)/2)`.

```python
cy = (y0 + y1) / 2 + OY
d.text(944, cy - 6, 84, 12, 'ORCHESTRATION', role='eyebrow', color=BAND_LABEL, size=7, bold=False, align='center',
       rotation=-90)
```

Pass `rotation=-90` to `text()` (0.2). The example predates 0.2 and patches `rotation=-90` into the cell with `set_style()`. Lay the box out **unrotated** (84 × 12, centred on `(986, cy)`): the checker measures text fit against the unrotated width, so `horizontal=0` on a 28px-wide box would fail.

Vertical chevrons honor the per-chevron `color` override documented in §2.2 — apply it to the polygon fill, leave the rotated label `band-label`. Pair the override with the same role on the chevron's paired bar/crosscut to bind them visually as one concern.

### 2.10 Icons (draw.io)

draw.io has no `<svg>` / `<symbol>` / `<use>`. Each icon is one `path()` stencil cell, converted from the original 24×24 markup by `svg_to_cmds(d, k)` in `high-level.py`. It handles relative commands, implicit repeats, `H/V/S/T`, compact numbers (`.396.396`) and arcs; `<circle>` and `<line>` are pre-written as path strings. `k = size/24` pre-scales the commands, because `path()` uses the same `w`/`h` for the stencil and the cell (20px icons for the K8s label and the bars, 24px in nodes). Outline icons are `fill='none', stroke=<role>, stroke_width=1.5*k`; brand marks are `fill=<role>, stroke='none'`. To make an icon move with its box, pass `parent=box` to `path()` with coordinates relative to the box (0.2). The example's `icon(..., parent=box, origin=(box_x, box_y))` predates 0.2 and re-parents the cell with `adopt()`; new diagrams should use `path(parent=...)`.

---

## 3. Connector rules (mandatory)

These are non-negotiable. Pick the style **automatically** from the topology — do not let the user override style on focal-touching or bar-originating edges.

| `style` | ddio call | When required |
|---|---|---|
| `primary` | `kind='accent'` (width 1.2), `hop=False` | Every edge whose endpoint is the `focal` node. |
| `secondary` | `width=1` (muted) | Default for source→component and component→component when neither endpoint is focal. |
| `trigger` | `width=1, dashed='4 3', extra={'endSize': '5'}` (the original's smaller `arrow-sm`; the example patches it with `set_style()`) | Every edge originating from a `kind: bar` component. |
| `query` | `kind='ink@0.30', dashed='4 3', width=1` | Read-back edges (e.g., focal ↔ Trino). |

**Arrowheads:** draw.io has no `<defs>` marker block. Every `edge()` gets a `block` end arrow at size 6 in the stroke colour, which stands in for `arrow`, `arrow-accent` and `arrow-dim`; `arrow-sm` is the same marker at `endSize=5`. A role at an opacity (`ink@0.30`) becomes the edge's `opacity`, so the arrowhead dims with the line, as `arrow-dim` did.

All connectors are real draw.io edges (`source`/`target` set), so boxes drag with their arrows. Take `exit` / `entry` fractions and `points` straight from the routed path: e.g. the original `M 168,124 Q 168,132 176,132 H 212` from PostgreSQL `(8,60,176,64)` to NiFi `(212,120,152,80)` is

```python
d.edge(pg, nifi, exit=(160/176, 1), entry=(0, 0.15), points=[(168, 132 + OY)], width=1)
```

### 3.1 Exit / entry sides (non-negotiable)

| Edge kind | Exit side of source | Entry side of target |
|---|---|---|
| Source → cluster node | **right** of source node | **left** of target |
| Component → component (within cluster) | **right** | **left** |
| Bar component → node | **bottom** of bar | **top** of node |
| Cross-cutting bar | — (emits no edges) | — |
| Vertical chevron | — (labels only; emits no edges) | — |

(The shipped examples also bring the first source down out of its **bottom** edge and the last two sources up into NiFi's **bottom** edge, to keep four arrowheads off one side; see §4.5.)

### 3.2 Routing

- Orthogonal elbows, **at most two bends** per path. Give the bends as `points` so the route doesn't depend on draw.io's router.
- ddio's edges use `rounded=1;arcSize=16`, an 8-px corner radius at every bend (the original's Q-bezier corners).
- Z-order: ddio writes all edges before node vertices (zones → edges → nodes → top), so node fills mask the line ends.
- Exactly one end arrow per edge. Never `both=True`.
- Labels: the rule is that every `primary` and `secondary` connector gets a label (`edge(label=...)`, mono on a paper mask); `trigger` and `query` connectors are unlabelled. **The shipped high-level examples carry no edge labels** (the chevron banner names every hop), and the port keeps them unlabelled.

### 3.3 Crossings

- Avoid. Re-route via the chevron divider trunk (§4) before accepting a crossing.
- If unavoidable, the edge drawn second carries a hop: leave `hop=True` (draw.io `jumpStyle=arc`) on it and set `hop=False` on the more important (accent) edge.

### 3.4 Component color override

A component may declare an optional `color`. The override **only** retints the component's container and content — connectors are never recolored. Edges keep their topology-driven style from §3.

**draw.io constraint:** the checker's palette gate accepts only colours that are roles of the active profile (either polarity). The original's semantic hexes (`#b85450`, `#5a7d9a`, `#7a8c47`, `#8c6d3f`) fail it, so pick the custom colour from the profile's roles, as `type-dp-integration.md` does. With the default profile that means `accent` for security / identity and `link` for observability. A text colour may be a role at an opacity (`C@0.75`): ddio writes the role hex plus `textOpacity`, which the checker accepts.

**Where the color is applied** (given `C` = the role):

| Element | Light mode | Dark mode |
|---|---|---|
| Container fill (`bar()` / `node()` body) | `C@0.06` | `C@0.10` |
| Container stroke | `C@0.35` (width 1 for nodes, 0.8 for bars) | `C@0.45` |
| Role badge stroke (nodes) | `C` at 40% (`node(tag=)` default) | same |
| Role badge text (nodes) | `soft` when the container stroke is `C` at an opacity (e.g. `C@0.35` above); `C` only when the node gets a full-strength stroke. This is ddio's rule: `node(tag=)` uses the stroke role as badge text only at alpha ≥ 0.99 (`tag_color=` overrides it) | same |
| Icon fill / stroke | `C` | `C` (the role's dark value is already lighter) |
| Name text | `C` | `C` |
| Subtitle text | **unchanged** (`muted`) | **unchanged** (`muted`) |
| Connectors touching this component | **unchanged** (still topology-driven) | **unchanged** |

The subtitle stays muted because it's parenthetical metadata — only the primary identity (name + icon + border) carries the color signal.

**Rules**:

- **Never on the focal node.** The focal node is already colored with the accent (§2.7). A `color` on the focal node is ignored — accent wins.
- **Never on source nodes.** Sources live outside the cluster and stay neutral.
- **Cap at 2 custom-colored components** per diagram (in addition to the focal). Three or more colored things erases the signal — the same reason §1 limits accent to 1–2 elements.
- **No color on connectors.** If you find yourself wanting a colored edge, the right move is to pick a different `style` from §3, not to override.
- With the default profile an `accent` identity bar shares the focal hue. Keep its tint at the low opacities above so the focal node still reads as the strongest accent surface. The checker's `focal` rule counts every top-level vertex with an accent stroke (focal node, accent bar, the legend's focal swatch), so expect `WARN focal ... 3 boxes` and count the components yourself.

**Semantic uses** (original hex → default-profile role):
- `#b85450` (rust-red) — Security / Identity (Keycloak, Vault) → `accent`
- `#5a7d9a` (slate-blue) — Observability (Prometheus, Datadog) → `link`
- `#7a8c47` (olive-green) — Governance / Lineage (OpenMetadata) → no role in the default profile; leave neutral or add a role to a client profile
- `#8c6d3f` (warm-brown) — Backup / DR → same

Stick to these unless the user's brand demands otherwise. Random hex per component is exactly the failure mode this skill avoids. A client profile that defines its own semantic roles can use them directly.

---

## 4. Block branching rules (fan-out)

The single biggest reproducibility hazard. Fix these rules and the diagram becomes predictable.

### 4.1 Source fan-out (one source → N components)

```
exit_x   = source.right
trunk_x  = cluster_x - 8                     # 4-px gutter before cluster border
```

Path per target: `M exit_x,source_cy → H trunk_x → V target_cy → H target.left`, i.e. `points=[(trunk_x, source_cy), (trunk_x, target_cy)]`.

### 4.2 Component fan-out (one component → N components)

```
exit_x   = node.right
trunk_x  = x_boundaries[index(source.chevron) + 1] + 4   # 4 px past the chevron divider
```

Path per target: `M exit_x,source_cy → H trunk_x → V target_cy → H target.left`. Fan the exit ports (`exit=(1, k/(N+1))`) so two edges never share an attach point (`check_drawio.py` fails a shared port).

### 4.3 Fan-out cap

**Max 3 outgoing edges per node.** Above 3, introduce a hub (usually the `focal` node). The chevron banner is the legend; if a node is fanning out to four downstream targets, it's secretly the hub — make it explicit.

### 4.4 Bar drops (Airflow → N nodes)

```
drop_x(target) = target.cx
drop_y_start   = bar.bottom
drop_y_end     = target.top
```

Straight vertical edge, `style: trigger`: `exit=((drop_x - bar_x)/bar_w, 1), entry=((drop_x - target.x)/target.w, 0)`, no `points`. One per target. No bends — bar drops never elbow.

### 4.5 Source vertical staggering

When multiple sources connect to the same single target (e.g. four sources → NiFi), stagger their entry y on the target:

```
entry_y(k) = target.top + 8 + k * (target_h - 16) / (N - 1)   # k = 0..N-1, evenly spaced
```

This avoids overlapping arrowheads at the target's left edge. In draw.io, `entry=(0, (entry_y - target.top)/target_h)`.

---

## 5. Vertical chevrons — semantics

Reserved names `Orchestration`, `Security`, `Observability`, `Governance`, `Backup` always render in the right strip (§2.9). Any chevron with `vertical: true` is treated as a reserved-style vertical regardless of name. The rules:

- **Pairing rule (mandatory, 1:1):** every vertical chevron pairs with exactly one cross-spanning component, and every cross-spanning component pairs with exactly one vertical chevron. The two component kinds that pair:
  - `kind: bar` — lives inside the cluster (top row). Conventionally paired with `Orchestration`.
  - `kind: cross-cutting` — lives below the cluster, one row per component. Paired with `Security`, `Observability`, `Governance`, etc.

  If the inputs declare a vertical chevron without a paired component (or vice versa), halt and ask the user — the diagram is incomplete.

- **Count constraint:** `len(verticals) == len(bars) + len(crosscuts)`. The right strip is split evenly among all verticals (§2.9), so visual alignment between a chevron and its bar/row is approximate — the *label* is what matters, not the y-pixel match.

- **Ordering convention:** declare verticals top-down in the order: bar-paired first (Orchestration), then crosscut-paired in the same order the crosscuts appear below the cluster. This keeps the visual reading order consistent.

- **No edges:** vertical chevrons emit no connectors themselves. They are *labels for a column of cross-cutting concern*.

- **No node placement:** no `kind: node` may be assigned to a vertical chevron. Nodes always belong to a horizontal phase.

- **Right strip presence:** if any vertical chevron exists, the right strip is reserved (`effective_w = 964`) and **all** horizontal chevron widths and cluster geometry shrink accordingly. Do not draw a vertical chevron on top of the cluster.

The visual contract: the vertical chevron's column visually "owns" the bar/cross-cutting row at its approximate y-band. Orchestration (top of strip) ↔ Airflow bar (top of cluster). Security ↔ Identity bar. Observability ↔ monitoring bar (below identity). And so on.

---

## 6. Dark mode

`paper`, `ink`, `muted`, and `accent` invert with the skin: `Diagram(..., skin='dark')` reads the dark column of [`style-guide.md`](style-guide.md). Every derived value in this reference is a **role at an opacity**, so `ink@0.18` resolves to dark ink on light paper and light ink on dark paper with no extra handling. Build light and dark from one `build(skin)` function.

Only these differ between modes:

| Element | Light | Dark | Why it differs |
|---|---|---|---|
| Muted text | `muted` | original: `ink @ 0.65`. Port: `muted` (dark `#bfc0c0`, which the original's dark subtitles also use); the badge text the original sets at `ink @ 0.45–0.65` becomes `soft` (ddio's default tag colour; since 0.2, `node(tag_color='ink@0.55')` keeps the role at that opacity) | Dark mode softens secondary text by opacity rather than by hue |
| Dashed border | `ink@0.20` | `ink@0.22` | A hairline needs marginally more presence on dark paper |
| Zone fill | `ink@0.02` | `ink@0.03` | ditto |
| Node fill | `'#ffffff'` (white) | `ink@0.06` | White is opaque; on dark paper the node lifts off the ground instead |
| Node stroke | `ink@0.25` (sources `ink@0.22`) | `ink@0.20` | Light ink on dark paper reads stronger at equal opacity |
| Bar fill | `ink@0.05` | `ink@0.06` | ditto |
| Focal fill | `accent@0.08` | `accent@0.12` | ditto |
| Legend hairline | `ink@0.10` | `ink@0.18` | ditto |
| Phase bands | `band-1` / `band-2` | `band-2` / `band-3` | The alternation shifts one step lighter (§6.1) |

Unchanged across modes: cluster border `ink@0.18`, focal stroke `accent`, accent connector `accent`, and the chevron label, which is always `band-label`.

### 6.1 Phase-band palette

The chevron banner needs a **dark band with a light label in both modes**. `ink` and `paper` swap places between modes, so the banner can't be built from them by role name. It uses four fixed tokens that ignore the light/dark flip:

| Token | Original | Port (default profile) | Use |
|---|---|---|---|
| `band-1` | `#2d3142` | `#2d3142` (light `ink` / dark `paper`) | Darkest step: odd chevrons, light mode |
| `band-2` | `#3d4460` | `#393e53` (dark `paper-2`) | Middle step: even chevrons light, odd chevrons dark |
| `band-3` | `#4a5270` | `#4f5d75` (light `muted`) | Lightest step: even chevrons, dark mode |
| `band-label` | `#f5f5f5` | `#f5f5f5` (light `paper` / dark `ink`) | Fixed label color: ≥ 6:1 against all three port bands |

**These are type-scoped tokens, not skin roles, and they do not invert.** `check_drawio.py` accepts only colours that are roles of the active profile (in either polarity), and `#3d4460` / `#4a5270` are not, so the port uses the nearest role hexes (`BAND_1..BAND_LABEL` in `high-level.py`, passed as literals so they stay fixed across skins). The alternation stays visible and every step is within a few levels of the original. Phase labels always use `band-label`, and `band-label` has to hold at least 4.5:1 against every band, because these are 7px labels in either mode. When you re-skin, derive three analogous steps from the new profile's roles and pick a fixed label color that holds 4.5:1 against all three.

---

## 7. Reproducibility checklist (the taste gate)

Before saving, verify **every** item, then run `check_drawio.py --profile <slug>` until it prints OK. If any fails, fix it — don't ship.

1. Every cluster `node.cx` equals its chevron's `cx` (§2.2 + §2.7), within 2px where the 4px grid forces it. This is what makes the chevron banner a real legend.
2. Every chevron `width` is a multiple of 4 and ≥ 120.
3. The reserved right strip (28 px) exists **iff** any vertical chevron is declared. If yes, `effective_w = 964`; if no, `effective_w = 1000`.
4. Exactly **one** `focal` node. If `focal` is unset in inputs, default to the first `kind: node` under chevron "Storage".
5. Every edge whose endpoint is the focal node uses `style: primary` (`kind='accent'`).
6. Every edge originating from a `kind: bar` component uses `style: trigger` (dashed `4 3`, `endSize=5`).
7. The cross-cutting bar (if any) emits **no** edges.
8. No node has > 3 outgoing edges, or if it does, it is the declared `focal` / hub.
9. All connectors are real edges with `source`/`target` and explicit ports, so they follow their boxes (ddio writes them below node vertices).
10. Each vertical chevron pairs **1:1** with exactly one `bar` or `cross-cutting` component (§5 pairing rule). `len(verticals) == len(bars) + len(crosscuts)`.
11. `viewBox_h = max(540, strip_y_bot + 112)`, page height `viewBox_h + 80` — grow the canvas when multiple crosscuts are declared so the legend still fits.
12. Custom component colors (§3.4) apply only to container + icon + name, and are profile roles; connectors stay topology-driven. Cap at 2 custom-colored components in addition to the focal.
13. The diagram passes SKILL.md §9 (4-px grid; ≤ 2 accent elements; mono only for technical content; hairlines; no shadows; no large radii).

**Expected checker warnings for this type:** `budget ... connectors` when sources + drops + flows exceed 12 (the horizontal example has 14: 4 source edges, 3 trigger drops, 7 flows; the type is a whole-stack overview, like dp-integration), and `focal ... 3 boxes` when an `accent` identity bar and the legend's focal swatch join the focal node (§3.4).

---

## 8. Anti-patterns

- Chevron banner omitted — it's the key that maps visual columns to functional phases.
- Node x-center off-chevron (§7 #1) — breaks the "banner-as-legend" contract.
- Vertical chevron drawn on the cluster (overlay) instead of in a reserved right strip.
- More than one focal node — MinIO/S3 (or whichever storage hub) is *the* focal point.
- External zone with solid border — dashed border is the signal that these components are outside the cluster.
- Identity bar inside the cluster boundary — it applies to all components and must span the full canvas width.
- Vertical chevron without a paired bar/cross-cutting component — see §5 pairing rule.
- Bar-component edges drawn solid — orchestration triggers must be dashed.
- Source fanning out to >3 components without a hub.
- (draw.io) Free-floating `line()` connectors between components — they don't follow the boxes. Use `edge()` with `source`/`target`.
- (draw.io) Names and subtitles passed to `node(name=, sub=)` — they collide with the icon; use `component()` children (§2.7).
- (draw.io) Off-palette hex fills for bands or semantic colours — the palette gate fails them; use profile roles (§3.4, §6.1).

---

## 9. What draw.io cannot reproduce (accepted)

- **Letter-spacing.** The chevron and zone eyebrows (0.14em), badges (0.08em) and the `LEGEND` eyebrow (0.18em) render untracked.
- **Dot-grid background.** The original paper carries a 22px dot pattern at `ink@0.10 × 0.55`. ddio has no pattern fill; the page is plain `paper`.
- **Band and semantic hexes.** `band-2` / `band-3` and the rust-red security colour become the nearest profile roles (§6.1, §3.4). In the vertical example, Security's chevron, Identity bar, Keycloak icon and name use `accent` instead of `#b85450` / `#d97a78`, so they share the focal hue.
- **Round line caps.** Stencil paths have flat caps, so the server icon's zero-length "LED" dots are drawn as tiny circles.
- **Badge widths** are computed from the text budget (24–36px) instead of the original's hand-sized 22–36px.
- **Off-grid x.** In the vertical example Superset sits at x=788 (cx 864) instead of 790 (cx 866), to keep the 4px grid.
- **Example patches that predate 0.2** (`high-level.py`): `set_style()` patches style keys onto written cells (`strokeWidth`, `rotation`, `endSize`, `textOpacity`) and `adopt()` re-parents `path()` icons so they move with their box. Both reach into `d.layers`. New diagrams should use `node(stroke_width=)` / `zone(stroke_width=)`, `text(rotation=)`, `edge(extra={'endSize': '5'})`, translucent text colours such as `'accent@0.75'`, and `path(parent=)`. The examples' badge text stays `soft` rather than the original's `ink@0.55` (`tag_color=` can match it). `svg_to_cmds()`, which converts SVG icon markup to `path()` commands, remains a local helper: ddio has no SVG import.

---

## 10. Examples

- `examples/example-high-level.drawio` — horizontal-only, 5 phases, light skin (source `examples/src/high-level.py`).
- `examples/example-high-level-dark.drawio` — same, dark skin (same source, `skin='dark'`).
- `examples/example-high-level-vertical.drawio` — adds vertical Orchestration + Security + Observability chevrons, Airflow bar, Identity (Keycloak) and Monitoring cross-cutting bars. **Reference render of the full parametric pattern** (source `examples/src/high-level-vertical.py`, which imports the helpers from `high-level.py`).
- `examples/example-high-level-vertical-dark.drawio` — vertical pattern, dark skin.
- `examples/example-datalake.drawio` and `examples/example-datalake-dark.drawio` — unclustered five-phase data stack with the MinIO lake as focal and vertical concerns flattened into the banner (source `examples/src/datalake.py`).

Not yet ported (the originals live in the diagram-design skill under `assets/`): `example-high-level-full.html` and `example-high-level-vertical-full.html` (editorial-card frame; use `d.card()` for the summary cards).
