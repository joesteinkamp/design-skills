# DP integration

**Best for:** the integration topology of a data platform — which source systems plug in, which consumer surfaces plug out, and which protocol each one speaks. Hub-and-spoke layout wrapped in an explicit **Data platform** layer; no time/phase axis.

Use when the question is *"what surfaces does this platform expose, and over what wire?"* rather than *"how does data move through phases?"*.

This type is **parametric** — like `type-high-level.md`, every coord is derived from a small inputs schema. Two generations from the same inputs must produce visually identical `.drawio` files.

All coordinates below are in the original SVG frame (`1200 × viewBox_h`). In draw.io the title and eyebrow sit on the canvas (`d.title()`), so add `OY = 80` to every y and make the page `1200 × (viewBox_h + 80)`.

---

## 1. Inputs — the parameter contract

```yaml
sources:                            # left column, 0..6 nodes
  - { name: "Databases",  type: "db",        subtitle: "SQL · MariaDB",
      connects_to: [{to: "NiFi", label: "JDBC"},
                    {to: "Trino", label: "FEDERATE", style: "federated"}] }
  - { name: "SFTP drops", type: "sftp",      subtitle: "scheduled pulls",
      connects_to: [{to: "NiFi", label: "SFTP"}] }
  - { name: "Email",      type: "mail",      subtitle: "IMAP attachments",
      connects_to: [{to: "NiFi", label: "IMAP"}] }
  - { name: "IBM legacy", type: "mainframe", subtitle: "file export",
      connects_to: [{to: "NiFi", label: "FILE"}] }

platform:
  name: "DATA PLATFORM"             # zone label (paper-masked top border)
  rows:                             # ordered top→bottom; each is bar or row
    - { kind: bar, name: "Trino",   icon: trino,   subtitle: "federated query · push-down",
        role: "SQL", focal: true }
    - { kind: row, nodes: [
        { name: "Apache NiFi",  icon: nifi,    role: "INGEST",   subtitle: "flow-based ETL" },
        { name: "MinIO",        icon: minio,   role: "STORE",    subtitle: "S3 object store · medallion", focal: true },
        { name: "JupyterLab",   icon: jupyter, role: "NOTEBOOK", subtitle: "Python · R · pandas" }
      ]}
    - { kind: bar, name: "Apache Airflow", icon: airflow,
        subtitle: "scheduler · DAG triggers · backfill", role: "DAG" }

consumers:                          # right column, 0..6 nodes
  - { name: "Desktop apps",   type: "monitor", subtitle: "SPSS · SAS · Stata",
      connects_from: [{from: "Trino", label: "ODBC"}] }
  - { name: "BI & reports",   type: "chart",   subtitle: "Tableau · Power BI",
      connects_from: [{from: "Trino", label: "JDBC"}] }
  - { name: "Public website", type: "globe",   subtitle: "NatStat portal",
      connects_from: [{from: "Trino", label: "HTTPS"}] }
  - { name: "API gateway",    type: "api",     subtitle: "3rd-party / OAuth2",
      connects_from: [{from: "Trino", label: "REST"}] }

footer:                             # 0..N cross-cutting bars stacked below zone (full-canvas width)
  - { name: "Active Directory", icon: key,        subtitle: "LDAP · SSO · group RBAC",
      color: muted }                # see §4: a profile role, never `accent` (reserved for focal)
  # additional footer nodes (Observability, Backup, …) stack below this one

internal_connections:               # explicit platform-component edges
  - { from: "NiFi",        to: "MinIO",      style: "primary",   label: "WRITE" }
  - { from: "MinIO",       to: "JupyterLab", style: "secondary", label: "READ"  }
  - { from: "MinIO",       to: "Trino",      style: "secondary" }
  - { from: "JupyterLab",  to: "Trino",      style: "secondary", dashed: true }
  - { from: "Airflow",     to: ["Apache NiFi", "MinIO", "JupyterLab"], style: "trigger" }

focal_accent: accent                # one color for all focal components; the `accent` role
dark: false
```

**Reserved `kind` values for `platform.rows`:**
- `bar` — full-zone-width strip. Default height 44 px (focal bars get 56 px). Required fields: `name`, `icon`. Optional: `subtitle`, `role`, `color`, `focal`.
- `row` — N nodes evenly spaced across zone width. Required: `nodes` list. Each node has `name`, `icon`, optional `role`, `subtitle`, `color`, `focal`.

**Source/consumer `type` values** → icon mapping (see §8 for the draw.io icon recipe):
- `db` → cylinder, `sftp` → folder-with-arrow, `mail` → envelope, `mainframe` → server-with-vents
- `monitor` → desktop screen, `chart` → bar-chart, `globe` → globe, `api` → curly braces
- `key` → key + ring (identity / IDP)
- Any icon you can draw as a 16×16 `path()` is also accepted.

**Per-component `color`** is optional on any node, bar, or footer entry. See §4.

---

## 2. Layout formulas — deterministic geometry

```
# Canvas
viewBox_w        = 1200
n_sources        = len(sources)
n_consumers      = len(consumers)
n_footer         = len(footer)

# Side columns (sources left, consumers right)
col_top          = 92
col_node_h       = 64
col_gap          = 24                    # stride = col_node_h + col_gap = 88
col_h_min        = 336                   # default fits 4 sources (4 * 88 - 24)
col_h            = max(col_h_min, max(n_sources, n_consumers) * 88 - 24)
left_x           = 40
left_w           = 160
right_x          = 1000
right_w          = 160
col_node_y(k)    = col_top + k * 88
col_node_cy(k)   = col_node_y(k) + col_node_h/2     # 124, 212, 300, 388 by default

# Platform zone
zone_x           = 260
zone_w           = 696
zone_y           = 72
zone_h           = col_h                            # zone always matches column height
zone_cx          = zone_x + zone_w/2                # 608
zone_pad_x       = 16                               # inside left/right padding for bars
zone_label_y     = zone_y - 4                       # paper-masked label box (16 high) across top border

# Footer bars (below zone — each cross-cutting concern is a full-width bar)
footer_top       = zone_y + zone_h + 52             # 52-px gap below zone
footer_bar_h     = 56
footer_bar_x     = 40                               # aligned with source column left edge
footer_bar_w     = viewBox_w - 80                   # = 1120 — spans from source col left to consumer col right
footer_gap       = 8
footer_y(k)      = footer_top + k * (footer_bar_h + footer_gap)
footer_bottom    = footer_top + n_footer * (footer_bar_h + footer_gap) - footer_gap

viewBox_h        = max(600, footer_bottom + 84)     # 84 reserved for legend
page_h (draw.io) = viewBox_h + 80                   # title band; every y below gets +80

# Platform.rows allocation inside zone
bar_h_focal      = 56
bar_h_default    = 44
row_h            = 72
row_gap          = 16
```

Every value above is already on the 4px grid, which the checker requires for top-level vertices. Keep it that way when you change inputs: round node widths from §2.2 with `snap()` (or use the fixed 160 px variant).

### 2.1 Row placement (cursor algorithm)

Allocate each `platform.rows` entry top-to-bottom. The single `row` (or first row when N>1) anchors to side-column row 2 so its connectors stay horizontal:

```
primary_row_idx  = index of first kind=row in platform.rows
primary_row_top  = col_node_y(1) - (row_h - col_node_h)/2     # 176 by default
                                                              # 4-px nudge so cy aligns with side row 2

# Place rows above primary
y = primary_row_top
for entry in platform.rows[:primary_row_idx] reversed:
    y -= row_gap
    entry.h     = bar_h_focal if (entry.kind == bar and entry.focal) else bar_h_default
    y          -= entry.h
    entry.y_top = y                                            # Trino bar lands at y=104

# Place primary row
platform.rows[primary_row_idx].y_top = primary_row_top         # NiFi/MinIO/Jupyter at y=176
platform.rows[primary_row_idx].h     = row_h

# Place rows below primary
y = primary_row_top + row_h
for entry in platform.rows[primary_row_idx+1:]:
    y          += row_gap
    entry.y_top = y
    entry.h     = bar_h_focal if (entry.kind == bar and entry.focal) else bar_h_default
    y          += entry.h

# Constraint: y <= zone_y + zone_h
```

This produces the canonical layout for the standard shape (top bar / 3-node row / bottom bar): Trino at `y=104 h=56`, primary row at `y=176 h=72`, Airflow at `y=324 h=44`. Bottom anchor of Airflow at y=368 (40-px clear from zone bottom at y=408). **Note**: with the canonical layout there's a 76-px gap between the primary row's bottom (y=248) and Airflow's top (y=324). That gap is intentional — Airflow visually sits at the same y-band as source/consumer row 4 (cy=388), so it reads as a sibling of the bottom side-column row.

### 2.2 Node placement inside a `row` entry

```
N            = len(row.nodes)
node_w       = (zone_w - 2*zone_pad_x - (N-1) * 16) / N
node_x(j)    = zone_x + zone_pad_x + j * (node_w + 16)
node_cx(j)   = node_x(j) + node_w/2
```

For the canonical 3-node row: `node_w = (696 - 32 - 32) / 3 = 210.67`, which is off the 4px grid — use `snap()`-ed widths (208) and recompute the gap so the row still spans the zone. The shipped example uses fixed `node_w=160` with custom x positions (`400, 656` for a 2-node row) chosen so connector corridors stay clean while the centres (480, 736) remain evenly spaced about `zone_cx`. **Both layouts are valid**; the formula above is the default for new diagrams. Document any deviation in a comment in the `src/*.py` script.

### 2.3 Bar (full-zone-width) placement

```
bar_x      = zone_x + zone_pad_x         # 276
bar_w      = zone_w - 2*zone_pad_x       # 664
bar_cx     = zone_cx                     # 608
```

Bars span the full zone width minus 16-px padding on each side. Bars marked `focal: true` use `bar_h_focal=56` and accent styling (fill `focal_accent @ 0.08`, stroke `focal_accent`). Non-focal bars use `bar_h_default=44` with muted styling (fill `ink @ 0.05`, stroke `ink @ 0.32`).

**draw.io note:** the original hides any connector that runs behind a bar with a paper mask under the translucent fill. draw.io has no mask, so a translucent bar shows the line through it. When a route passes behind a non-focal bar (the CRM elbow in the example does), fill the bar `paper-2` instead: it is opaque and a near match for `ink @ 0.05` on `paper` in both skins.

```python
bar = d.node('orch', 276, 116 + OY, 664, 44, 'Orchestrator', sub='schedules · retries · lineage',
             kind=None, fill='paper-2', stroke='ink@0.32')
```

### 2.4 Source / consumer placement (side columns)

```
source_y(k)       = col_top + k * 88            # 92, 180, 268, 356, …
source_cy(k)      = source_y(k) + col_node_h/2  # 124, 212, 300, 388, …
consumer_y(k)     = source_y(k)                 # mirrored
consumer_cy(k)    = source_cy(k)
```

All side-column nodes use fixed `w=160 h=64`. Same fill / stroke pattern: fill `muted @ 0.06`, stroke `soft`, stroke-width 1. Name and sublabel centred in the box; icon 16×16 at `(x+16, y+24)`.

`node()` puts the sublabel close under the name by default (about 12.5 px between centres; the original has about 20). Since 0.2, `node(..., name_top=..., sub_gap=...)` sets the name position and the name-to-sublabel gap, so the name can stay in the node cell. The example predates 0.2 and instead gives the node an empty name and adds the two lines as centred child cells, so they still drag with the box. Side nodes: name box `y=16`, sublabel box `y=39`. Focal 72-px row nodes: name `y=26`, sublabel `y=47` (keep `tag=` on the node).

```python
cid = d.node('crm', 40, 92 + OY, 160, 64, '', kind=None,
             fill='muted@0.06', stroke='soft')    # dark: fill='ink@0.06', stroke='ink@0.30'
d.text(8, 16, 144, 16, 'CRM', role='node-name', color='ink', align='center', parent=cid)
d.text(8, 39, 144, 12, 'customer records', role='sublabel', color='muted', align='center', parent=cid)
```

### 2.5 Role badges

The small role badge (`SQL`, `STORE`, `DAG`) is `node(..., tag='STORE')` on 72-px row nodes: a child cell, so it drags with the box. On a 44-px bar, `tag=` pushes the name down to y+20 and the sublabel falls out of the bar, so draw the badge as its own child cell at `(12, 12)` inside the bar (`bar` is the bar's cell id), so it drags with the bar:

```python
d.shape('orch-tag', 12, 12, 32, 12, fill='none', stroke='soft@0.5', rx=2, value='DAG',
        role='eyebrow', color='soft', size=7, parent=bar)
```

The example predates 0.2 and draws this badge as a top-level cell at `(bar_x+12, bar_y+12)`.

---

## 3. Connector rules (mandatory)

Five styles, bound to topology. Don't let user override style on focal-touching, bar-originating, or Trino → consumer edges — those are fixed by rule.

| `style` | `d.edge(...)` arguments | When required |
|---|---|---|
| `primary` | `kind='accent', width=1.4` | Every edge whose endpoint is a `focal: true` component. Also every Trino → consumer edge (serve-flow rule). |
| `secondary` | `kind='default', width=1.2` (muted) | Default for internal platform-component edges and source → platform edges that don't touch focal. |
| `federated` | `kind='link', width=1.0, dashed='4 3'` | Federation queries (e.g., source DB → Trino). |
| `trigger` | `kind='default', width=1.0, dashed='4 3'`, no label | Every edge originating from a `kind: bar` component (Airflow drops). Unlabelled. |
| `auth` | `kind='accent', width=1.2, dashed='5 4'` | Every edge from a footer node up to the zone bottom edge. **Never to a specific component.** |

**Arrowheads:** draw.io has no `<defs>` marker block. Every `edge()` gets a draw.io `block` end arrow at size 6 in the stroke colour, which stands in for all six original markers (`arrow`, `arrow-accent`, `arrow-focal`, `arrow-link`, `arrow-sm`, `arrow-dim`). The colour follows `kind`, so no marker bookkeeping is needed.

**Label colour:** the original protocol labels use the `accent` role. Pass `label_color='accent'` to `edge()`, so the label keeps its colour and stays attached to its edge:

```python
d.edge(src, dst, 'JDBC', kind='accent', width=1.4, label_color='accent')
```

The example predates 0.2: its `relabel()` helper patches each label's `fontColor` in `d.layers` after adding the edge. New diagrams should use `label_color=`.

### 3.1 Exit / entry sides (non-negotiable)

| Edge kind | Exit side of source | Entry side of target |
|---|---|---|
| Source → platform component | **right** of source | **left** of target |
| Platform → platform (same row) | **right** | **left** |
| Bar → row node (vertical drop) | **bottom** of bar at `node_cx(target)` | **top** of target |
| Platform → consumer | **right** of source platform component | **left** of consumer |
| Footer → zone | **top** of footer (at `footer_auth_x(k)`) | zone bottom edge `y = zone_y + zone_h` |
| Footer → component (any specific one) | **forbidden** |

In draw.io these are `exit` / `entry` ports, `(fx, fy)` from 0 to 1. Fan points on one box edge must differ (the checker fails two edges on the same port):
- bar drop: `exit=((node_cx - bar_x) / bar_w, 1), entry=(0.5, 0)`
- 72-px row node with three edges on one side: ports at `1/6`, `0.5`, `5/6` (y = 188, 212, 236)
- footer → zone: `exit=((x - 40) / 1120, 0), entry=((x - zone_x) / zone_w, 1)`. The zone is a real cell (`d.zone()` returns its id), so the AUTH edge is connected at both ends.

### 3.2 Routing

- Orthogonal elbows with at most two bends; draw.io rounds every bend (`rounded=1`, arc ≈ r=8). Pass the bend points explicitly with `points=[...]` so the route never depends on draw.io's router. The example's elbow corridors are x=368 (sources side) and x=968 (consumers side).
- **Fan-out staggering:** when one node fans out to N targets on the same side, stagger the exit y by ±4 px per index (as `exit` ports) so arrows don't overlap (e.g., Trino → 4 consumers exits at y=124, 132, 140, 148). The vertical segments run in the corridor between the zone edge and the consumer column, also staggered.
- **Z-order:** `save()` writes zones, then edges, then nodes, then top-layer text, so node fills sit over line ends automatically. Translucent fills still show a line that runs *behind* a box — see §2.3 and §3.3.
- **Markers:** exactly one end arrow per edge. Never `both=True`.
- **Labels:** every `primary`, `secondary`, `federated`, `auth` edge gets a protocol label (the `arrow-label` role at 8 px on a paper `labelBackgroundColor`, with 6–10 px clear gap from the stroke, coloured `accent` with `label_color=` per §3). `trigger` edges are unlabelled. Place a label by `label_pos` (−1..1 along the route) and `label_offset`; the example's `label_at(points, cx, cy)` helper converts a target label centre into those two values.
- **Labels on the zone border:** the label background pads the text by only about 3 px, so a label that sits on the zone's left border (`REST`, `EVENTS`) touches the stroke. Add a paper mask the size of the original label mask in the `zones` layer, after the zone, so it breaks the border but stays under edges and labels: `d.shape('rest-mask', 252, 104 + OY, 44, 12, fill='paper', stroke='none', rx=2, layer='zones')`.
- Set `hop=False` when no real crossing exists, so draw.io adds no jump arcs.

```python
d.edge(crm, store, 'REST', points=[(368, 124 + OY), (368, 188 + OY)], exit=(1, 0.5), entry=(0, 1/6),
       kind='accent', width=1.4, label_pos=lp, label_offset=off, hop=False)
d.edge(bar, store, exit=((480 - 276) / 664, 1), entry=(0.5, 0), dashed='4 3', width=1, hop=False)
```

### 3.3 Footer → zone trunk

When N=1 footer: single vertical line at `x = zone_cx` from `footer_y(0)` to `zone_y + zone_h`.

When N≥2 footers: stagger AUTH lines so they don't overlap stacked footers. For footer index `k`:

```
footer_auth_x(k) = zone_cx + (k - (N-1)/2) * 32     # 32-px stride per footer
```

Examples:
- N=1 → 608
- N=2 → 592, 624
- N=3 → 576, 608, 640

Each AUTH line goes from `(footer_auth_x(k), footer_y(k))` up to `(footer_auth_x(k), zone_y + zone_h)`. AUTH labels sit just below the arrowhead at the zone bottom edge (label box `y = zone_y + zone_h + 12`, 12 high), beside the line: left of the first line, right of the last.

**draw.io note:** the AUTH line from footer k ≥ 1 passes behind footers 0..k−1. The original hides it with each footer's paper mask. In draw.io, put a `paper` rect under every footer that a later AUTH line passes behind:

```python
d.shape('idp-mask', 40, 460 + OY, 1120, 56, fill='paper', stroke='none', rx=6)   # before the footer node
```

The mask is a separate cell, so it does not follow the footer if someone drags it.

### 3.4 Crossings

Avoid. Re-route via the corridor x positions before accepting a crossing. If unavoidable, leave `hop=True` on the edge drawn second so draw.io adds the arc hop over the first, and `hop=False` on the more important one.

---

## 4. Component color override (mirrors `type-high-level.md` §3.4)

Any source, consumer, platform component (node or bar), or footer node accepts an optional `color`. Mirrors high-level so the rule reads identically across types.

**draw.io constraint:** the checker's palette gate accepts only colours that are roles of the active profile. The original's semantic hexes (`#b85450`, `#5a7d9a`, …) fail it. Pick the custom colour from the profile's roles instead. With the default profile that means a neutral family (`muted` / `ink`) for security / identity and `link` for observability. Since 0.2 the series palette is parsed as roles too (`'series-1'`..`'series-5'`), so `'series-4'` (rust-brown) and `'series-2'` (dusty-blue) are also accepted, and a text colour at an opacity is written as the role hex plus `textOpacity`, which the checker accepts. **Never use `accent` for a custom component colour:** it is reserved for the focal pair (§5, §11).

**Where the color is applied** (`C = color role`):

| Element | Light | Dark |
|---|---|---|
| Container fill | `C @ 0.06` | `C @ 0.10` |
| Container stroke | `C @ 0.35` (`stroke_width` 1 for nodes, 0.8 for bars) | `C @ 0.45` (same widths) |
| Role badge stroke | `C @ 0.40` | `C @ 0.55` |
| Role badge text | `C` | `C` |
| Icon stroke | `C` | `C` |
| Name text | `C` | `C` |
| Subtitle text | **unchanged** (`muted`) | **unchanged** |
| Connectors touching this component | **unchanged** — topology-driven | **unchanged** |

The neutral identity family is the exception to the `C` rows: its name and icon are `ink`, and its dark fill / stroke are `ink@0.06` / `ink@0.30`, matching the side columns (§6).

For a 0.8 px bar stroke, pass `node(..., stroke_width=0.8)` (0.2), or draw the bar with `shape(..., stroke_width=0.8)`.

The dark value of each role comes from the style guide's dark column, so no separate `C_light` is needed.

```python
fid = d.node('idp', 40, 460 + OY, 1120, 56, '', kind=None, fill='muted@0.06', stroke='muted@0.35')
d.text(56, 15, 400, 16, 'Identity provider', role='node-name', color='ink', parent=fid)
d.text(56, 33, 400, 12, 'SSO · service identities · policy groups', role='sublabel', color='muted', parent=fid)
```

Footer names are left-aligned 56 px in (after the icon). Since 0.2, `node(..., align='left', pad=56, name_top=..., sub_gap=...)` can place them; the example predates 0.2, so the footer box has an empty name and the two text lines are child cells (`parent=`) that move with it.

**Rules:**

- **Never on focal components.** `focal_accent` always wins — a `color` on a focal component is ignored.
- **Never on connectors.** If you want a colored edge, pick a different `style` from §3, not a color override.
- **Cap at 2 custom-colored components** per diagram (in addition to the focal pair).
- **Never `accent`.** A custom colour in the focal hue makes a third focal element. Use a neutral role or a client-profile role.

**Semantic palette** (intent; map each to a profile role):
- Security / Identity (AD, Keycloak, Vault) — original `#b85450` rust-red → neutral in the default profile (light: fill `muted@0.06`, stroke `muted@0.35`, name `ink`; dark: `ink@0.06` / `ink@0.30` / `ink`), or a rust role in a client profile
- Observability (Prometheus, Datadog, OpenTelemetry) — original `#5a7d9a` slate-blue → `link`
- Governance / Lineage (OpenMetadata, DataHub) — original `#7a8c47` olive-green → no default role; use `muted`, or add a role to a client profile
- Backup / DR (Velero, Restic) — original `#8c6d3f` warm-brown → no default role; use `soft`, or add a role to a client profile

---

## 5. Focal rule

**Exactly two focal components.** Default: the storage hub (MinIO / S3 / similar) and the federation engine (Trino / Dremio / similar). These two surfaces distinguish a "platform" from a pile of tools. Everything else (NiFi, Jupyter, Airflow, AD, all sources, all consumers) stays ink / muted.

- Mark with `focal: true` on the component entry; in draw.io, `node(..., '', kind='focal', fill='accent@0.08', tag=...)` with the name and sublabel as child cells (§2.4).
- A focal `kind: bar` uses `bar_h_focal=56` (taller) and accent styling.
- A focal `kind: row` node keeps `row_h=72` but uses accent styling.
- The **Trino → all consumers** edges are always `primary` (accent), regardless of focal flag on each consumer — this is the serve-flow rule.
- If fewer than 2 or more than 2 components are marked `focal: true`, halt and ask the user.

The checker's `focal` warning counts every top-level cell with an accent stroke, including the TYPE KEY's focal swatch. Expect a count of 3 (the two focal nodes and that swatch) with the example's hand-built strip; a strip built with `d.legend()` (0.2) is left out of the focal count, so expect 2. Any higher count means accent is on a non-focal element: fix it.

---

## 6. Dark mode

`paper`, `ink`, `muted`, `soft`, `accent`, and `link` invert with the skin: `Diagram(..., skin='dark')` reads the dark column of [`style-guide.md`](style-guide.md). A **role at an opacity** needs no dark-mode handling, since `ink@0.32` resolves against whichever ink is active. Build light and dark from one `build(skin)` function.

Only these differ between modes:

| Element | Light | Dark | Why it differs |
|---|---|---|---|
| Side-column fill | `muted@0.06` | `ink@0.06` | The slate tint reads as mud on dark paper; plain ink stays neutral |
| Side-column stroke | `soft` | `ink@0.30` | ditto |
| Zone fill | `ink@0.025` | `ink@0.04` | A wash needs slightly more presence on dark paper |
| Non-focal bar fill | `ink@0.05` (`paper-2` when a line runs behind it) | `ink@0.06` (`paper-2`) | ditto |
| Focal fill | `accent@0.08` | `accent@0.12` | ditto |
| Custom component fill / stroke | `C@0.06` / `C@0.35` | `C@0.10` / `C@0.45` | §4 |

Unchanged across modes: zone stroke `ink@0.32`, focal stroke `accent`.

---

## 7. Reproducibility checklist (taste gate)

Before saving, verify **every** item, then run `scripts/check_drawio.py <file> --profile <slug>` until it prints OK:

1. Page `1200 × (viewBox_h + 80)` where `viewBox_h = max(600, footer_bottom + 84)`; title via `d.title()`, every y offset by +80.
2. Platform zone at `x=260 y=72 w=696 h=col_h` (+80). Zone label centred at `zone_cx` on a paper mask across the top border (`d.text(..., mask=True)`; `zone(label_at='center')` centres the label inside the top edge, not across the border, so pass `label=None`).
3. Left column at `x=40..200`, right column at `x=1000..1160` — both 160 wide.
4. Source / consumer rows top at `y=92` (+80), stride 88 px.
5. `platform.rows` entries stack inside zone via the §2.1 cursor algorithm; total y-span ≤ `zone_h`.
6. Inside each `kind: row`, node x-centers are evenly spaced across zone width (§2.2), on the 4px grid.
7. **Exactly 2** focal components.
8. Every edge originating from a `kind: bar` component uses `style: trigger` (dashed, unlabelled).
9. Every Trino → consumer edge uses `style: primary` (the serve-flow rule).
10. Footer nodes connect only to the zone cell's bottom edge via `auth` style. **No** edge from a footer to a specific component.
11. Custom component colors ≤ 2 (in addition to the focal pair), each a profile role. Connectors never recolored by component `color`.
12. Every schematic connector is a connected `edge()` (source and target ids), so boxes drag with their arrows; any line that runs behind a box has an opaque fill or paper mask over it.

---

## 8. Sources and consumers — icon library

draw.io has no `<symbol>` / `<use>`, so each icon is a `d.path()` cell: the original 16×16 icon path, shifted +8 into local coordinates `0..16`, `fill='none'`, `stroke='muted'` (or the component's custom colour), `stroke_width=1.2`. Put the 16×16 box on the 4px grid at `(x+16, y+24)` for side nodes and `(64, footer_y+20)` for footers. The example's `ICONS` dict holds ready-made command lists:

- `db` (cylinder) — relational sources
- `file` (page with folded corner) — file drops / CSV exports
- `stream` (three arrows) — event streams
- `chart` (bars) — BI / report tools
- `notebook` — notebooks / exploration
- `api` (braces `{}`) — gateways and 3rd-party clients
- `key` — identity / IDP
- `log` (chart-line) — logging / observability

```python
d.path('ico-db', 16, 24, 16, 16, ICONS['db'], fill='none', stroke='muted', stroke_width=1.2, parent=cid)
```

`sftp`, `mail`, `mainframe`, `monitor` and `globe` are not in the example yet. Draw them the same way from the original `assets/icons.html` paths: convert relative commands to absolute `M/L/Q/C/A`, and turn `<ellipse>` / `<circle>` / `<rect rx>` into two arcs or a rounded path.

Pass `parent=<node id>` to `path()` (0.2), with coordinates relative to the node (`(16, 24)` on a side node), so the icon follows its box when someone drags the box in draw.io. The example predates 0.2 and draws icons as top-level cells, which stay behind when a box is dragged.

---

## 9. Identity, common services → connect to the layer, not to components

**Active Directory** (or Keycloak, IAM, OPA, any cross-cutting identity / policy / secrets store) authenticates *every* component in the platform. Wiring it to one specific tool would understate the trust scope. Connect it instead with a single arrow to the bottom edge of the platform zone, labeled `AUTH` (§3.3).

The same rule applies to any other layer-wide service: centralized logging, secrets vault, observability stack, audit sink, mTLS root. Each goes in the `footer` list, each gets its own row, each gets its own AUTH line up to the zone bottom edge (staggered by index per §3.3). The visual reading is "the platform layer delegates to all of these," which is the architectural truth.

---

## 10. Budget — this type exceeds the default

This is the one type where the default 9-node / 12-arrow budget is intentionally exceeded. A realistic platform integration shows:

- 4–6 source nodes
- 5 platform components
- 4–6 consumer nodes
- 1–3 footer nodes (identity, observability, backup, …)

That's **14–20 nodes**. The complexity is the point — the diagram is making a claim about the *number of distinct integration surfaces*. Compressing them collapses the claim. The checker's `budget` WARNs are expected for a full-size integration diagram; leave them and say why.

When this gets unwieldy:
- Combine clearly-identical source rows (e.g., four MariaDB databases → one `Databases` node with sublabel `4 × MariaDB`)
- Split into two diagrams (one per integration plane: data vs. identity vs. observability)

---

## 11. Anti-patterns

- **Sources or consumers as a single collapsed node** when ≥3 distinct items exist — defeats the whole point of this type. Use Architecture or High-level if you want collapsing.
- **One bus arrow from "sources" to "the platform"** — every wire is labeled with its protocol; this is how integration teams read the diagram.
- **Per-tool color coding** (teal-NiFi, magenta-MinIO, yellow-Jupyter) inside the zone — collapses hierarchy; only the two focal accents earn accent, plus up to 2 custom colors on cross-cutting components (§4 cap).
- **More than 2 focal components** — focal exists to distinguish "platform" from "pile of tools"; >2 erases the signal (same rule as SKILL.md §1).
- **`color` override on a focal component** — ignored. Focal_accent always wins.
- **Footer wired to one specific tool** (e.g., AD → Airflow only) — wrong unless that service truly only protects one tool. The default is the layer-wide connection.
- **Footer or identity inside the zone** — identity gates the layer from outside. Drawing it inside misrepresents the trust model.
- **Phase chevrons across the top** — those belong on `high-level`.
- **Custom-colored connectors** — connectors are topology-driven. Style picks the color; `color` on a component never spreads to its edges.
- **Free lines instead of edges** (`d.line()` for a protocol wire) — the arrow stops following its boxes when someone edits the file. Use connected `edge()` cells.
- **Literal hex colours** — they fail the checker's palette gate. Map every custom colour to a profile role (§4).

---

## 12. What the port cannot reproduce

**draw.io limits**

- **Dot-grid background** (the original's `pattern id="dots"`): omitted; the page is plain `paper`.
- **Letter-spacing:** the tracked mono caps (zone label, role badges, edge labels, TYPE KEY) render untracked.
- **Paper masks under translucent boxes:** a translucent fill shows any line behind it. Replaced by an opaque `paper-2` bar fill and a separate paper rect under the identity footer (§2.3, §3.3).
- **Icons as `<symbol>` / `<use>`:** each icon is its own `path()` cell (§8).

**ddio gaps solved in 0.2** (the example predates 0.2 and still patches the style directly or keeps the old layout; new diagrams should use the arguments)

- **Custom colours:** the series palette is now parsed, so `'series-4'` / `'series-2'` (the `#9c6b50` / `#5e7a9b` footers) pass the palette gate as roles (§4). Other literal hexes still fail it.
- **Checker coverage:** a box whose name sits in child text now counts as a box, so empty-name nodes with child text cells are in the `budget` count and the box `overlap` check.
- **Zone stroke width:** `zone(..., stroke_width=1)`. The example patches the zone cell to 1 after adding it.
- **Edge label colour:** `edge(..., label_color='accent')`. The example recolours labels after the fact (§3).
- **Icons and badges as children:** `path(..., parent=)` and `shape(..., parent=)` (§2.5, §8). The example's icons and bar badge are top-level and do not move with a dragged box.
- **Legend:** `d.legend(title='TYPE KEY', ...)` with dict swatches and `'line'` / `'line-dashed'` samples. The example's strip is built by hand from `line()`, `shape()`, `text()` and free-ended `edge()` samples.
- **Text pitch:** `node(name_top=, sub_gap=)` sets the name position and name-to-sublabel gap (§2.4). The example uses an empty node name and child text cells at the original baselines.

**Still open**

- **Role badges:** `node(tag=)` sizes the badge to the text plus 12px, at `y=6` with 40% stroke opacity (`tag_color=` sets only the hue); the original is 44 / 32 px at `y=8` with 50%. Left as drawn.
- **Zone label alignment:** `zone(label_at='center')` centres the label inside the top edge; the original's centred label sits across the border, so it is a masked `text()`.
- **Legend layout:** `d.legend()` is one auto-spaced row; for the original's exact strip positions, build it by hand.

---

## 13. Examples

- `examples/example-dp-integration.drawio` — light: 3 sources, a 2-focal platform (Orchestrator bar over Object storage + Query engine), 3 consumers, 2 footers (identity, logging). Source: `examples/src/dp-integration.py`.
- `examples/example-dp-integration-dark.drawio` — same, dark skin, from the same `build(skin)` function.

The original `-full` (editorial-card frame) variant is not ported.
