# IT current-state

**Best for:** documenting the *before* picture of a modernization proposal — the legacy IT landscape grouped by phase or department (Collection → Processing → Dissemination, or Frontend / Backend / Storage, or Survey → Analysts → Reports), with pain-points flagged, file-based hand-offs labelled (CSV / Excel / Email / Copy), and pre-platform tooling visible. The companion to `type-dp-integration.md`: this type shows the gap that a data-platform proposal is going to close.

Use when stakeholders need to see the friction in the current setup — siloed scripts, manual file shuffles, missing version control, single-points-of-failure — and the path from those to a target platform topology.

This type is **parametric** — the inputs schema in §1 drives every coordinate via the formulas in §2. The rule shape mirrors `type-dp-integration.md` (zones + cross-cutting footer bars), `type-process.md` (rounded right-angle connectors), and `type-medallion.md` (per-element `color` override) so the focal rule, color override, dark mode, and reproducibility checklist read identically across types.

All coordinates below are in the original SVG frame (`960 × viewBox_h`). In draw.io the eyebrow, title and subtitle sit on the canvas, so add `OY = 80` to every y and make the page `960 × (viewBox_h + 80)`:

```python
d = Diagram('it-state', 960, viewBox_h + 80, skin=skin, profile='default')
d.title(title, eyebrow=eyebrow, x=16)                       # aligns with the zones' left edge
d.text(16, 80, 800, 20, subtitle, role='node-name', size=14, bold=False, color='muted', id='subtitle')
```

---

## 1. Inputs — the parameter contract

```yaml
title:    "Current IT Landscape"
subtitle: "Data pipeline before the platform"
eyebrow:  "NatStat · Before the platform"

orientation: horizontal      # horizontal (default, zones L→R) | vertical (zones T→B)

zones:                       # 2..4 zones, ordered along the orientation axis
  - name: "COLLECTION"
    components:              # 1..5 components per zone
      - id: survey-solutions
        name: "Survey Solutions"
        sub:  "CAPI · PostgreSQL"
        icon: postgres               # any id from references/primitive-icons.md
        kind: standard               # standard | focal | external (external → dashed stroke)
      - { id: aspnet,    name: "ASP.NET Apps",    sub: "migration · admin portals", icon: server }
      - { id: civil-reg, name: "Civil Registry",  sub: "external · CRVS data",      icon: database, kind: external }
  - name: "PROCESSING"
    components:
      - { id: shared-drive,  name: "Shared Drive",     sub: "No version control · Windows file share", icon: file,      kind: focal }
      - { id: analyst-mach,  name: "Analyst Machines", sub: "SPSS · SAS · Stata · Excel",              icon: desktop }
      - { id: sql-server,    name: "SQL Server",       sub: "on-premises · core RDBMS",                icon: sqlserver, color: muted }  # survivor; see §4
  - name: "DISSEMINATION"
    components:
      - { id: legacy-portal,   name: "LegacyPortal",      sub: "manual bottleneck",     icon: cloud,    kind: focal }
      - { id: natstat-website, name: "NatStat Website",   sub: "public · static pages", icon: internet }
      - { id: ministry,        name: "Ministry Partners", sub: "~6 ministries",         icon: users,    kind: external }

connectors:                   # ordered list; each links two component ids
  - { from: survey-solutions, to: shared-drive,   label: "CSV",     icon: csv,   style: link }
  - { from: aspnet,           to: shared-drive,   label: "EMAIL",   icon: file,  style: link }      # `mail` MISSING in catalog → falls back to `file`
  - { from: civil-reg,        to: shared-drive,   label: "EXCEL",   icon: excel, style: link, dashed: true }
  - { from: shared-drive,     to: analyst-mach,   label: "COPY",                 style: accent, dashed: true }
  - { from: analyst-mach,     to: sql-server,     label: "LOAD",                 style: neutral }
  - { from: analyst-mach,     to: legacy-portal,   label: "EXCEL",  icon: excel, style: accent }
  - { from: legacy-portal,    to: natstat-website, label: "WEB",                 style: neutral }
  - { from: natstat-website,  to: ministry,        label: "CSV DL", icon: csv,   style: link, dashed: true }

footer:                       # 0..3 optional full-canvas-width bars (cross-cutting concerns)
  - { name: "Identity Manager", sub: "Active Directory · LDAP · SSO", icon: active-directory }
  - { name: "Observability",    sub: "logs · metrics · alerts",       icon: monitoring }

legend:                       # auto-generated from styles used; user can override labels
  - { swatch: link,    label: "data flow" }
  - { swatch: accent,  label: "pain-point" }
  - { swatch: dashed,  label: "external" }
  - { swatch: focal,   label: "bottleneck" }

dark: false
```

**Reserved field semantics:**

- `orientation` — `horizontal` (zones run L→R, components stack vertically inside each zone) or `vertical` (zones stack T→B, components run L→R inside each zone).
- `zones[i].name` — uppercase short label (≤ 14 chars). Rendered at the top-left of the zone box in the `eyebrow` role, on a paper-masked break in the zone border. (draw.io has no letter-spacing; the original's 0.14em tracking is dropped.)
- `components[i][k].id` — globally unique slug; referenced by `connectors[].from/to`. In draw.io it is also the local cell id (`d.node(id, …)`).
- `components[i][k].name` — `node-name` role (the human-readable label). It is the node cell's own label, so it edits in place in draw.io.
- `components[i][k].sub` — `sublabel` role at 10px in muted (the technical sub-label; up to 2 lines when the component height grows to 72). Each line is a child text cell with an explicit line, never wrapped.
- `components[i][k].icon` — any id from `references/primitive-icons.md`. If missing → no icon, the name shifts left (`spacingLeft = 12`, sub x = 12). (`mail` is currently missing from the catalog — use `icon: file` as fallback for email hand-offs.)
- `components[i][k].kind` — `standard | focal | external`. `focal` triggers the accent palette (§5); `external` switches to a 4-3 dashed stroke and muted ink to signal "this is outside our scope."
- `components[i][k].color` — optional per-component colour override (§4). Must be a profile role family in draw.io. Ignored on `kind: focal` (accent wins).
- `connectors[k].from` / `connectors[k].to` — refer to a component `id`. Cross-zone, cross-row, same-zone vertical, and same-zone horizontal all legal; routing chosen by §3.
- `connectors[k].label` — uppercase short text (≤ 8 chars). `arrow-label` role at 8px, bold (the original's weight 600).
- `connectors[k].icon` — optional inline icon to the left of the text. Same catalog as component icons. draw.io edge labels cannot hold an icon; see §12.
- `connectors[k].style` — `neutral | link | accent`. Drives stroke colour + marker.
- `connectors[k].dashed` — `true | false`.
- `footer[k]` — optional cross-cutting bar. Spans full canvas width minus margins. No connectors drawn from a footer.
- `legend[k].swatch` — `link | accent | dashed | focal | neutral`. Auto-curated based on what the diagram actually uses; user can re-order or rename.

---

## 2. Layout formulas — deterministic geometry

```
# Horizontal orientation (default)
left_pad        = 16
right_pad       = 16
zone_gap        = 20
zone_y          = 52
zone_h          = 360
n_zones         = len(zones)

# Zone widths: base 200 + 24 per component to give vertical room for icons + 2-line subs.
# In the canonical example (3 / 3 / 3 components) the widths are 256 / 360 / 272 —
# the formula approximates that with hand-picked widths in the worked YAML (§10).
zone_w(i)       = base + n_components_i * comp_slack             # base ≈ 200, slack ≈ 24
viewBox_w       = left_pad + Σ zone_w(i) + (n_zones-1) * zone_gap + right_pad

# Component placement within zone i
comp_pad_x      = 20                                              # x-inset from zone border
comp_h          = 56                                              # 68 for focal (2-line sub), 72 if both sub lines present
comp_gap        = 32
comp_y(i, k)    = zone_y + 28 + k * (comp_h + comp_gap)

# Component centerlines (used for connector routing)
comp_x(i)       = zone_x(i) + comp_pad_x
comp_w(i)       = zone_w(i) - 2 * comp_pad_x
comp_cx(i)      = comp_x(i) + comp_w(i)/2
comp_cy(i, k)   = comp_y(i, k) + comp_h/2

# Footer bars (if present)
footer_bar_h    = 56
footer_gap      = 8
footer_top      = zone_y + zone_h + 24
footer_y(k)     = footer_top + k * (footer_bar_h + footer_gap)
footer_bottom   = footer_top + N_footer * (footer_bar_h + footer_gap) - footer_gap

# Total canvas height
legend_block_h  = 40
content_bottom  = N_footer > 0 ? footer_bottom : zone_y + zone_h
viewBox_h       = content_bottom + legend_block_h + 24
page_h          = viewBox_h + OY                                  # OY = 80 for the on-canvas title band
```

Every top-level vertex must sit on the 4px grid (the checker fails otherwise). All formula outputs above are multiples of 4 when the inputs are; snap any hand-picked width with `snap()`.

### 2.1 Background and zone frame

Solid paper fill across the page (the library's locked background rect). No dot pattern. Each zone box is a `zone()` without a label, plus a masked text for the label (the library's `zone()` places its border label at `x+12`, or at `x+16` with `label_at='inside'`; this type uses `x+20` on the border):

```python
d.zone(zid, zone_x, zone_y + OY, zone_w, 360,
       fill='ink@0.04' if dark else 'ink@0.02', stroke='ink@0.10' if not dark else 'ink@0.14')   # rx 8, stroke 0.8
d.text(zone_x + 20, zone_y - 8 + OY, label_w, 16, name, role='eyebrow', color='ink@0.40', mask=True)
```

`label_w = snap(text_width(name, 8, mono=True) + 12)` (92 for COLLECTION / PROCESSING, 116 for DISSEMINATION). The original's label colour is `ink @ 0.40`; since 0.2, `color='ink@0.40'` is written as the `ink` hex plus draw.io's `textOpacity=40`, which the palette check accepts. (The example predates 0.2 and patches `textOpacity` onto an `ink` label with its local `restyle()` helper.)

### 2.2 Component box

Three visual kinds (plus the survivor colour override of §4):

| `kind` | Fill | Stroke | Stroke width | Stroke dash | Name ink | Sub ink |
| --- | --- | --- | --- | --- | --- | --- |
| `standard` | `#ffffff` | `ink` | 1 | — | `ink` | `muted` |
| `focal` | `accent@0.07` | `accent` | 1.4 | — | `ink` | `accent` (line 1) + `muted` (line 2) |
| `external` | `#ffffff` | `muted` | 1 | `4 3` | `ink` | `muted` |

```python
cid = d.node(id, comp_x, comp_y + OY, comp_w, comp_h, name, kind=None, fill=fill, stroke=stroke,
             dashed='4 3' if external else None, name_color=name_ink, align='left',
             stroke_width=1.4 if focal else 1, name_top=name_baseline - 16,
             extra={'spacingLeft': '44'})                    # pad= would inset both sides
for k, line in enumerate(subs):
    d.text(44, sub_baseline[k] - 11, comp_w - 52, 14, line, role='sublabel', size=10,
           color='accent' if focal and k == 0 else 'muted', parent=cid, id=f'{id}-sub{k+1}')
```

`node()` insets its label by `pad=8` on both sides, so it cannot clear the icon on its own; `extra={'spacingLeft': '44'}` moves the name to `x+44` and `name_top=` pins its band. The sub lines are child cells, so they drag with the box. The example predates 0.2 and sets `spacingLeft`, `spacingTop` and `strokeWidth` with `restyle()`, a small local helper in `examples/src/it-state.py` that rewrites style keys on a cell the library already wrote; new diagrams should use `stroke_width=`, `name_top=` and `extra=`.

**Icon placement** (24 × 24 icon box, monochrome stroke 1.5 in the kind's ink — see `references/primitive-icons.md`):

The icon is a `path()` stencil from the catalog's SVG path, converted to absolute commands and cropped to its drawn extent (the stencil scales to its box), and made a child of the component (`parent=`, coordinates relative to the box) so it moves with it:

```python
(ex, ey, ew, eh), cmds = ICONS['file']                   # extent inside the 24x24 viewBox
d.path(f'{id}-icon', 12 + ex, icon_dy + ey, ew, eh, local_cmds,
       fill='none', stroke=ink_for_kind, stroke_width=1.5, parent=cid)
```

The `ICONS` table (catalog path converted to absolute M/L/Q/C/A commands, cropped to its extent) is local to `examples/src/it-state.py`; copy it. The example predates 0.2: it draws the icon at page coordinates and moves it into the box with a local `reparent()` helper. New diagrams should pass `parent=` to `path()`.

`icon_dy` is `(comp_h − 24)/2` rounded to the grid used by the original: 16 for 56-high, 20 for 60- and 68-high, 24 for 72-high. Icon takes 24 × 24 → 36-px total horizontal footprint with the 12-px left pad. Name and sub-label start 44 px from the box's left edge.

**Name + sub baselines** (left-aligned, with icon to the left; offsets from `comp_y`):

```
name_x        = comp_x + 44
name_baseline = comp_h/2 - 2           (26 for 56, 28 for 60/68, 30 for 72)
sub_baseline  = name_baseline + 16     (second line + 14 or + 16; 72-high uses 46 / 60, 68-high 44 / 60)
draw.io:  node spacingTop = name_baseline - 16;  sub text cell y = sub_baseline - 11, h = 14
```

### 2.3 Connector geometry (§3 holds the routing rules)

```
src_right  = comp_x(i_src) + comp_w(i_src)
src_left   = comp_x(i_src)
src_top    = comp_y(i_src, k_src)
src_bot    = src_top + comp_h_src
src_cy     = src_top + comp_h_src/2

dst_left   = comp_x(i_dst)
dst_right  = comp_x(i_dst) + comp_w(i_dst)
dst_top    = comp_y(i_dst, k_dst)
dst_bot    = dst_top + comp_h_dst
dst_cx     = comp_cx(i_dst)
dst_cy     = dst_top + comp_h_dst/2

# Corridor x for cross-zone H+V routing
corridor_x = dst_cx                            # land arrow on dst horizontal center, enter via top/bot
```

In draw.io these become ports and waypoints: `exit = ((x − src_x)/src_w, (y − src_y)/src_h)` and the same for `entry`, with the bends as `points` in page coordinates (`y + OY`).

### 2.4 Footer bar

```python
fid = d.node(f'footer{k}', left_pad, footer_y(k) + OY, 960 - 2*left_pad, 56, '', kind=None, rx=8,
             fill='ink@0.05' if dark else 'ink@0.03', stroke='ink@0.20' if dark else 'ink@0.18')
# name baseline at +24 (14px), sub baseline at +40 (12px): cell y = baseline - ~14 / - 11, as in §2.2
d.text(56, 10, 400, 18, name, role='node-name', size=14, bold=False, color='ink', parent=fid)
d.text(56, 29, 400, 14, sub,  role='sublabel', size=12, color='muted', parent=fid)
# icon: path(..., parent=fid) at (20, 16) relative to the bar, stroke 'ink'
```

Footer bars are layer-wide services. **No connectors emerge from them.** They sit visually below the zones and let the reader see the cross-cutting concerns at a glance. (The shipped example has no footer bars.)

### 2.5 Legend strip

Hairline divider at `y = content_bottom + 28`, then a row of swatches + labels centred on `y = content_bottom + 44` (440 / 456 in the canonical example). Only the styles actually used by `connectors[]` (plus `focal` and `external` if those component kinds are present) appear in the legend.

The library's `legend()` line samples (`'line'`, `'line-dashed'`) are always `muted`, and this type's strip needs `link` and `accent` line samples with `eyebrow` labels, so build it by hand:

```python
d.line(16, 440 + OY, 944, 440 + OY, color='rule', width=0.8, id='legend-rule', layer='top')
d.text(16, 452 + OY, 48, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
d.line(80, 456 + OY, 104, 456 + OY, color='link', width=1.2, layer='top')            # data flow
d.line(208, 456 + OY, 232, 456 + OY, color='accent', width=1.4, layer='top')         # pain-point
d.shape('legend-ext', 372, 452 + OY, 16, 12, fill='ink@0.04' if dark else '#ffffff', stroke='muted', dashed='4 3', rx=2,
        stroke_width=0.8, layer='top')                                               # external
d.shape('legend-focal', 492, 452 + OY, 16, 12, fill=focal_fill, stroke='accent', rx=2, layer='top')  # bottleneck
# each label: d.text(swatch_x + 24 or + 32, 452 + OY, w, 12, label, role='eyebrow', color='muted')
```

The original box swatches sit at y = 450, off the 4px grid; the port uses 452.

---

## 3. Connector rules (mandatory)

### 3.1 Path shape — rounded right-angle, r = 8

Every connector is a real draw.io edge, `d.edge(src, dst, …)`, connected to both boxes so they drag together. The library writes `edgeStyle=orthogonalEdgeStyle;rounded=1` (r ≈ 8). No diagonals — ever (the checker fails a diagonal waypoint pair).

```python
# Same zone, adjacent component (same vertical column): straight vertical, no points
d.edge(src, dst, label, exit=(0.5, 1), entry=(0.5, 0), kind=kind, width=w)

# Cross-zone or cross-row: exit right → H → bend → V → enter top (or a side edge)
d.edge(src, dst, label, exit=(1, 0.5), entry=(0.5, 0), points=[(dst_cx, src_cy + OY)], kind=kind, width=w)
```

- Enter the destination's top edge when it lies BELOW the source, the bottom edge when it lies ABOVE.
- Always pass explicit `points`, `exit` and `entry`, so the route does not depend on draw.io's router; pass `hop=False` (this type never crosses edges).

### 3.2 Exit / entry sides (configurable; defaults below)

| Topology | Default exit side of source | Default entry side of destination |
| --- | --- | --- |
| Same zone, dst below | bottom | top |
| Same zone, dst above | top | bottom |
| Cross-zone, horizontal flow | right | top (or bottom, whichever is closer to src_cy) |
| Vertical-orientation diagram | bottom | top |

A connector can override via `connectors[k].from_side` / `connectors[k].to_side` (`top | right | bottom | left`). **Backward references** (right→left in horizontal orientation, up in vertical orientation) are permitted only when at least one endpoint has `kind: external`, and must be `dashed: true`.

When two or more connectors land on one edge of a box, fan the ports (`L*k/(N+1)` or the 16-px spacing of §10.1). The checker fails two edges that share one port on one box.

### 3.3 Markers MUST touch the destination rectangle

The original ends the path at the rectangle edge and relies on `refX=7`. In draw.io the edge ends at its `entry` port on the box perimeter and the `block` marker (size 6) is drawn with its tip on that port, so the arrow always touches the box when the entry is on an edge (`fx` or `fy` is 0 or 1). Never set an entry inside the box, and never leave `entry` to the router on a box that already has another arrow on that side.

Edges draw below nodes (fixed z-order, §3.6), so an arrow whose last segment runs *into* the box it enters is hidden by the box fill. Approach each entry from outside: down into a top edge, right into a left edge, left into a right edge, up into a bottom edge. That is the draw.io form of the original's marker-visibility rule (§10.1).

### 3.4 Style → stroke + marker

| `style` | `edge(kind=…)` | Stroke colour | `width` | Marker |
| --- | --- | --- | --- | --- |
| `neutral` | `'default'` | `muted` | 1.0 | block 6, muted |
| `link` | `'link'` | `link` | 1.2 | block 6, link |
| `accent` | `'accent'` | `accent` | 1.4 | block 6, accent |

Pass `dashed='4 3'` when `dashed: true`. The marker takes the stroke colour automatically; there is no `<defs>` block to emit.

### 3.5 Connector label = text, placed at the START of the connector with a perpendicular margin

The label sits **near the source end** of the connector (not at the mid-segment) and is **offset perpendicular to the line** so it never overlaps the stroke. In draw.io it is the edge's own label (so it moves with the edge), on a paper `labelBackgroundColor`:

```python
lp, off = label_at(pts, label_cx, label_cy + OY)     # helper in examples/src/it-state.py
e = d.edge(src, dst, label, points=pts[1:-1], exit=…, entry=…, kind=kind, width=w,
           label_pos=lp, label_offset=off, hop=False,
           label_color=<stroke role>, extra={'fontStyle': '1', 'spacing': '4'})   # bold, as in the original
```

`label_at()` converts the original label centre into draw.io's `label_pos` (−1..1 along the route) and an `offset` from the nearest point on the route. `<stroke role>` is `muted`, `link` or `accent` (§3.4). The example predates 0.2 and patches `fontColor`, `fontStyle` and `spacing` with `restyle()`; new diagrams should use `label_color=` and `extra=`.

**Placement formulas** (label box is 16px tall × `w` wide; centred on `{label_cx, label_cy}`):

| Segment exiting source | `label_cx` | `label_cy` | Effect |
| --- | --- | --- | --- |
| Horizontal (right exit) | `src_right + 8 + w/2` | `src_cy − 14` | Label sits 8 px past the source, 6 px above the line |
| Horizontal (left exit, backward) | `src_left − 8 − w/2` | `src_cy − 14` | Label sits 8 px before the source, 6 px above the line |
| Vertical (bottom exit) | `src_cx + 6 + w/2` | `src_bot + 16` | Label sits 6 px right of the line, 8 px below the source edge |
| Vertical (top exit, backward) | `src_cx + 6 + w/2` | `src_top − 16` | Label sits 6 px right of the line, 8 px above the source edge |

Values follow the shipped example's masks; the original prose said 6 px / 14 px with an 18 px box.

For cross-zone H+V routes the label binds to the **horizontal** segment, since that segment is anchored at the source. Place the label early on that horizontal run — never on the bend or the vertical tail.

- `w = text_w + 12` — auto-fit (`text_width(label, 8, mono=True)`).
- The paper background resolves to `paper` in either skin. It is kept as a safety pad — the label no longer sits on the line, but it can graze zone backgrounds.
- Label colour follows §3.4 (accent / link / muted).

### 3.6 Z-order

The library fixes z-order: zones, then edges, then nodes, then top (title, legend, free text). Edges therefore draw under component boxes, as in the original. Edge labels belong to their edge and draw at the edge's level, i.e. **under** the nodes, so a label must never overlap a box — the placement rules in §3.5 keep them clear.

---

## 4. Component colour override (per-component `color`)

Per-component, same shape as every other parametric type in this skill.

| Element | Light | Dark |
| --- | --- | --- |
| Container fill | `C@0.06` | `C@0.10` |
| Container stroke | `C@0.45` (width 1) | `C@0.55` |
| Component name text | `C` | `C` (the role's dark value) |
| Icon glyph | `C` in the canonical example | `C` |
| Sub-label | muted (unchanged) | muted (unchanged) |
| Connectors touching this component | **unchanged** — topology-driven | **unchanged** |

**draw.io port rule:** `C` must be a role of the active profile (`muted`, `soft`, `link`, …), written as a role spec (`'muted@0.06'`). Literal hexes outside the profile — including the original's cross-type palette below and the series palette — fail the checker's palette rule. The role's dark value replaces the original's hand-lightened `C_light`. Avoid `accent` (reserved for focal) and `link` when link already means "data flow" in the legend.

The canonical example's survivor (On-prem RDBMS) is sage `#7c8f6f` / `#9caf8f` in the original; the port draws it in the `muted` family at the same opacities (fill 0.06 / 0.10, stroke 0.45 / 0.55, muted name and icon).

**Rules:**
- **Never on focal components.** `kind: focal` always renders accent; `color` is silently ignored.
- **Never on connectors.** Connector style is topology-driven; if you want a coloured edge, pick `style: accent` / `link` / `neutral`, not a component colour.
- **Cap: ≤ 3 custom-coloured components per diagram** (in addition to focal components). Above 3 the visual signal fragments.

**Original cross-type palette** (same as `type-medallion.md` / `type-process.md` / `type-dp-integration.md` / `type-dp-security-matrix.md`) — meanings to map onto profile roles, or onto a client profile that defines them as roles:

- `#b85450` rust-red — security / governance / pain-point that isn't focal
- `#5a7d9a` slate-blue — observability / quality / monitoring gate
- `#7a8c47` olive-green — survivor system (the one tool the new platform keeps)
- `#c9a23a` warm yellow — sandbox / dev / scratch
- `#8c6d3f` warm-brown — archive / cold / DR

---

## 5. Focal rule

- `kind: focal` components: **≤ 2 per diagram** (zero is also valid for diagrams without a single dominant pain-point).
- Auto-styling: accent stroke 1.4 (`node(stroke_width=1.4)`), accent-tinted fill 7 %, ink `node-name`, accent line-1 `sublabel`.
- Any connector with a focal endpoint should render in `style: accent`. (The shipped example keeps two link connectors that touch focal boxes — Shared Drive's inputs and Reporting Portal → Email Report Packs — and the port keeps the example's colours.)
- Custom `color` on a focal component is silently ignored — accent always wins.

If your diagram needs more than 2 focal components, you've collapsed two narratives. Split: one "collection pain-points" diagram + one "dissemination pain-points" diagram.

The checker counts every top-level cell with an accent stroke (boxes, accent edges and the legend's bottleneck swatch) and warns `focal accent outlines N boxes` above 2. With 2 focal boxes plus the accent legend swatch the canonical example prints `N = 3`; that WARN is expected for this type.

---

## 6. Dark mode

Build both skins from one `build(skin)` function. Role specs resolve to the dark column automatically; only the opacities and the white fill change:

| Role | Light | Dark |
| --- | --- | --- |
| paper | `paper` | `paper` (dark value `#2d3142`) |
| ink | `ink` | `ink` (dark value `#f5f5f5`) |
| muted | `muted` | `muted` |
| accent | `accent` | `accent` |
| link | `link` | `link` |
| zone background | `ink@0.02` | `ink@0.04` |
| zone border | `ink@0.10` | `ink@0.14` |
| standard / external component fill | `#ffffff` | `none` (the zone's `ink@0.04` shows through, which reproduces the original's paper mask + `ink@0.04`) |
| standard component stroke | `ink` | `ink@0.32` |
| focal fill | `accent@0.07` | `accent@0.12` |
| focal stroke | `accent` | `accent` |
| external stroke | `muted` (dashed) | `muted` (dashed) |
| footer fill | `ink@0.03` | `ink@0.05` |
| footer stroke | `ink@0.18` | `ink@0.20` |
| label background | `paper` | `paper` |
| custom-colour components | `C@0.06` / `C@0.45` | `C@0.10` / `C@0.55` |

---

## 7. Reproducibility checklist (taste gate)

Before saving, verify **every** item:

1. Eyebrow + title (`d.title(…, x=16)`) + subtitle (`node-name` 14px muted at y = 80) on the canvas; diagram content shifted down by `OY = 80`.
2. 2..4 zones; each has its uppercase label at the top-left of its zone box, on a paper-masked break in the border.
3. Every component has `id`, `name`. `sub`, `icon`, `kind`, `color` are optional.
4. ≤ 2 components with `kind: focal`; focal styling applied (accent fill 7 %, accent stroke 1.4, accent line-1 sub).
5. Every connector is a connected edge with explicit `exit`, `entry` and `points`; it exits the right (or bottom) of source and enters the top (or left) of destination from outside the box; no diagonals.
6. Connector labels sit at the **start** of the connector (not mid-segment) and are offset **perpendicular** to the line (6 px gap above horizontal segments, 6 px right of vertical segments, 8 px below the source edge) — never overlapping the stroke or a box. Paper label background kept; label in the stroke colour, bold.
7. ≤ 3 custom-coloured components; none on focal; every colour a profile role.
8. ≤ 3 footer bars; each spans `960 − 2*left_pad`; no connectors emerge from any footer.
9. Legend at bottom: hairline separator + one swatch per style actually used.
10. `arrow-label` for connector labels, `eyebrow` for the page eyebrow, zone labels and legend text, `title` for the page title, `node-name` for the subtitle and component names, and `sublabel` (10px) for technical sub-labels.
11. Sub lines, tags and icons are children of their component, so the box drags as one piece.
12. Dark variant: same `build(skin)`, opacities per §6.
13. `check_drawio.py --profile default` prints OK (the `focal` WARN of §5 is expected).

---

## 8. Anti-patterns

- **Diagonal arrows.** The NatStat replication had one (analyst → LegacyPortal). The type forbids it — always rounded right-angle routes with explicit waypoints.
- **Marker not touching the target.** Entry port inside the box, or a last segment that runs inside the box it enters and hides the arrowhead under the fill.
- **Unconnected lines for connectors.** A `line()` or a free-ended `edge()` between two components does not follow the boxes when they are dragged. Use `edge(src, dst, …)`.
- **Labels sitting on top of the connector line, mid-segment.** Labels belong at the *start* of the connector with a perpendicular margin (see §3.5) — burying them in the middle of the line hides the source-to-destination direction.
- **Tiny text badges as icons.** The source uses 7-px `DB` / `APP` / `EXT` badges; this type uses real 24-px catalog icons. Text badges are only acceptable as the label text, not as the component "icon."
- **Custom colour on a focal component.** Focal always wins; user-set `color` silently ignored on `kind: focal`.
- **Off-profile hex for a custom colour.** Fails the palette check; map the meaning onto a role (§4).
- **Footer bar wired to one component.** Footer = cross-cutting layer-wide concern; a connector from a footer to a specific component is a category error (use `type-dp-integration.md`'s AUTH-line pattern only when the footer service truly authenticates *all* components, and even then the line lands at the zone bottom edge, not at a specific tool).
- **> 16 total components or > 5 per zone.** Density cap; split into two diagrams.
- **Mixing orientations within one diagram.** Pick one — `horizontal` or `vertical` — and apply it to every zone.
- **Using `kind: focal` to flag every painful thing.** Focal exists for ≤ 2 narrative pain-points; for "this is bad but not headline-bad", use a role-family colour override instead.
- **Connector labels without a background.** An edge label with no `labelBackgroundColor` (or a free `text()` label with no `mask=True`) lets the line or zone tint bleed through; keep the paper background of §3.5.
- **Wrapped text.** Never rely on `whiteSpace=wrap`; break long sub-labels into explicit lines (max 2).

---

## 9. Budget

The canonical example has 9 labelled boxes and 8 connectors, which is exactly the default budget (9 boxes, 12 connectors; see `layout-budget.md`). Each extra component or footer bar pushes the checker's `budget` WARN; stay ≤ 16 components only when the zones genuinely need it, and explain the WARN.

---

## 10. Worked YAML — the shipped example

The original reference's worked YAML describes a NatStat landscape, but the shipped `example-it-state.html` (and this port) draw a Northwind Retail landscape with the same geometry. The YAML below matches the shipped example:

```yaml
title:    "Legacy retail reporting landscape"
subtitle: "File exports, desktop spreadsheets, and manual publication before a shared data platform."
eyebrow:  "IT current-state · Northwind Retail"

orientation: horizontal

zones:
  - name: "COLLECTION"
    components:
      - { id: pos,      name: "Point-of-Sale Exports", sub: "nightly · CSV",      icon: file }
      - { id: web,      name: "Online Store Export",   sub: "orders · flat file", icon: file }
      - { id: supplier, name: "Supplier Price Lists",  sub: "external · XLSX",    icon: file, kind: external }
  - name: "PROCESSING"
    components:
      - { id: drive,  name: "Shared Drive",         sub: ["no version control", "department folders"],        icon: file,   kind: focal }
      - { id: sheets, name: "Spreadsheet Handoffs", sub: ["local workbooks · macros", "manual reconciliation"], icon: screen }
      - { id: rdbms,  name: "On-prem RDBMS",        sub: "inventory · finance", icon: db, color: muted }   # survivor
  - name: "DISSEMINATION"
    components:
      - { id: portal,   name: "Reporting Portal",   sub: "manual refresh",   icon: screen, kind: focal }
      - { id: packs,    name: "Email Report Packs", sub: "weekly · PDF",     icon: file }
      - { id: managers, name: "Regional Managers",  sub: "12 store regions", icon: users,  kind: external }

connectors:
  - { from: pos,      to: drive,    label: "CSV",    style: link }
  - { from: web,      to: drive,    label: "EXPORT", style: link }
  - { from: supplier, to: drive,    label: "XLSX",   style: link, dashed: true }
  - { from: drive,    to: sheets,   label: "COPY",   style: accent, dashed: true }
  - { from: sheets,   to: rdbms,    label: "LOAD",   style: neutral }
  - { from: sheets,   to: portal,   label: "XLSX",   style: accent }
  - { from: portal,   to: packs,    label: "PDF",    style: link }
  - { from: packs,    to: managers, label: "EMAIL",  style: link, dashed: true }

dark: false
```

### 10.1 What this YAML proves

- `n_zones = 3`, components per zone `= [3, 3, 3]`, custom colour count = 1 (On-prem RDBMS), focal count = 2 (Shared Drive, Reporting Portal), external count = 2 (Supplier Price Lists, Regional Managers).
- Zone widths: 256 / 360 / 272 ⇒ `viewBox_w = 16 + 256 + 20 + 360 + 20 + 272 + 16 = 960` ✓
- The §2 formula gives `viewBox_h = 52 + 360 + 40 + 24 = 476`; the shipped example uses 500 (legend rule at 440, swatch row at 456, 40 px bottom margin), and the port keeps it: page `960 × 580` with `OY = 80`. (The original reference states 500 for the same sum; the legend offsets in §2.5 follow the shipped example, not the original's +16 / +36.)
- Shared Drive (focal) at zone 2, row 0: `x = 340, y = 80, w = 264, h = 68` (focal stretches to 68 to fit the 2-line sub) ✓
- Reporting Portal (focal) at zone 3, row 0: `x = 704, y = 80, w = 208, h = 60` ✓
- Spreadsheet Handoffs at `y = 232, h = 72` (two sub lines); On-prem RDBMS at `y = 344, h = 56` ✓
- Connectors 4, 5 (within zone 2) and 7, 8 (within zone 3) are straight verticals at the box centre (`exit (0.5, 1)`, `entry (0.5, 0)`). Cross-zone connectors take rule-compliant routes:
  - **All three Collection → Shared Drive connectors enter Shared Drive's LEFT edge**, fanned at y = 108 / 124 / 140 (entries `(0, 28/68)`, `(0, 44/68)`, `(0, 60/68)`). A top-edge entry approached from below would run the arrow inside the box, under its fill.
  - **C1** (POS → Shared Drive): source y matches landing y, a single horizontal `252,108 → 340,108`. No points.
  - **C2** (Online Store → Shared Drive) detours up through zone-2 background at `x = 316`: points `(316, 196)`, `(316, 124)`.
  - **C3** (Supplier → Shared Drive) detours up at `x = 332` (clear of Spreadsheet Handoffs at `x = 340`): points `(332, 284)`, `(332, 140)`.
  - **C6** (Spreadsheet Handoffs → Reporting Portal) cannot run straight into the Portal — the direct horizontal at `y = 268` would cross Email Report Packs. It detours through the zone gap and **over** the Portal: points `(662, 268)`, `(662, 64)`, `(808, 64)`, entry `(0.5, 0)`. The arrow comes down into the Portal's top edge, so the head sits above the box.
- (Add `OY = 80` to every y above in draw.io.)

**Marker-visibility rule of thumb (draw.io):** the block marker's tip sits on the entry port and its body extends back along the last segment. Edges draw under nodes, so the body is visible only when the last segment approaches from outside the box:
- Entering a **TOP edge going DOWN** (box below) → visible. ✓
- Entering a **LEFT edge going RIGHT** → visible. ✓
- Entering a **RIGHT edge going LEFT** → visible. ✓
- Entering a **BOTTOM edge going UP** (box above) → visible. ✓
- Entering a top edge going up, or a bottom edge going down → the segment runs through the box and the head is hidden. **Avoid.**

When the source row matches the destination row's y range, prefer **side-edge** entry — a single horizontal edge with a fully visible arrow. When the source row is offset, detour through the destination's nearest zone background to enter a side edge rather than approaching a top/bottom edge from the wrong side.

When footer bars are added (`N_footer > 0`), `viewBox_h` grows according to the canvas formula in §2.

---

## 11. Examples

- `examples/example-it-state.drawio` — light (Northwind Retail canonical: 3 zones, 9 components, 8 connectors, 0 footer bars, On-prem RDBMS as the survivor). Source: `examples/src/it-state.py`.
- `examples/example-it-state-dark.drawio` — same, dark skin, from the same `build(skin)` function.

The original `-full` (editorial-card frame with summary cards) variant is not ported; `d.card()` builds its cards if needed.

---

## 12. What the port cannot reproduce

- **Letter-spacing.** Zone labels, the eyebrow, `LEGEND` and arrow labels render untracked (0.14em / 0.08em / 0.18em in the original).
- **Off-profile colours.** The sage survivor tint (`#7c8f6f` / `#9caf8f`) fails the palette check; the port uses the `muted` family (§4).
- **Icons inside connector labels.** draw.io edge labels hold plain text only. The canonical example has no label icons; if a diagram needs them, put a 12px `path()` icon beside the label as a separate top-level cell (it will not follow the edge).
- **Paper masks under nodes.** The original paints a paper rect under every component so the zone tint does not show through translucent fills. The port has no mask. For the dark standard / external fill this is adjusted: the fill is `none`, so the zone's `ink@0.04` tint shows through and matches the original's paper + `ink@0.04` exactly (an `ink@0.04` fill would stack on the zone tint and read ~8 %). The focal and survivor tints still draw over the zone tint, so they come out ~2–4 % darker than the original. No edge passes under a node in this type, so nothing else shows.
- **Label masks.** The edge label background is draw.io's `labelBackgroundColor` with `spacing=4`, a little tighter than the original 16-px rounded mask, and square-cornered.
- **Exact marker shape.** draw.io `block` markers at size 6 stand in for the original 8 × 6 polygons with `refX = 7`.
