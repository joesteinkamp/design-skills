# Medallion

**Best for:** documenting a multi-tier data-storage layout where each tier is a distinct *quality / access level* of the same dataset — typically raw landing zone, anonymised, staging/cleaned, aggregated business indicators, and cold archive. Used when the reader needs to see at a glance *what each bucket contains*, *who writes it*, *with what tool and format*, and *how data is promoted between tiers*.

Prefer **Process** if the subject is a workflow with role lanes. Prefer **High-Level** (the datalake example in §10 is one) if the subject is the cluster architecture rather than the storage tier organisation.

This type is **parametric** — the inputs schema in §1 drives every coordinate via the formulas in §2. Two generations from the same inputs must produce identical `.drawio` files. The rule shapes mirror `type-process.md` and `type-data-flow.md` so colour override, focal rule, and reproducibility checklist read identically across types.

## How it maps to draw.io

| Element | ddio call | draw.io result |
|---|---|---|
| Tier card | `d.shape(tid, x, y, 172, 380, fill=…, stroke=…, dashed=…, rx=6, stroke_width=1 or 1.6)` | rounded `rect` vertex; the edges connect to it |
| Header band | child `d.path(..., parent=card)` stencil (rounded top, square bottom), 172 x 50, filled with the band tint | child cell of the card, moves with it |
| Tier title, bucket, field labels, field values, example label and lines | `d.text(..., parent=card)` | `html=0` child text cells |
| Promotion arc | `d.edge(card_i, card_i1, label, exit=(…, 0), entry=(…, 0), points=[(a, 20+OY), (b, 20+OY)], curved=True, hop=False)` | connected curved edge with a block arrowhead; drag a card and its arcs follow |
| Path card | `d.shape(pid, x, y, 460, 56, fill=white, stroke='ink@0.20', rx=6)` | rounded `rect` vertex |
| Path tag chip | child `d.shape(..., rx=2, stroke_width=0.8, value=tag, parent=path_card)` (`rounded=1;arcSize=4;absoluteArcSize=1`) | 7px mono caps in a 12px-tall outlined chip |
| Path title / sub | `d.text(..., parent=path_card)` | child text cells |
| Title + eyebrow | `d.title('…', eyebrow='Medallion · Diagram Design')` | on the canvas; all content shifts down `OY = 80` |

ddio 0.2 arguments for the parts that need more than the defaults:

- Header band and path tag chip are children of their card: `d.path(f't{i}-band', 0, 0, 172, 50, BAND, fill=tint, parent=cid)` and `d.shape(f'p{k}-tag', 8, 6, tw, 12, fill='none', stroke='ink@0.30', stroke_width=0.8, rx=2, value=tag, role='eyebrow', size=7, parent=pid)`, with coordinates relative to the card.
- Promotion labels are 10px in the arc's own colour (muted or accent): `d.edge(..., label_size=10, label_color=role)`. The label still sits on a paper mask.

The example predates 0.2 and writes these by hand: `child_path()` and `chip()` in `examples/src/medallion.py` call the library's private `_vertex` / `_paint` / `_path_xml` / `stencil` helpers, and a `restyle()` helper patches the label's `fontSize` and `fontColor`. New diagrams should use `parent=`, `label_size=` and `label_color=`.

## 1. Inputs — the parameter contract

```yaml
title:    "Five-Tier Medallion Architecture"
subtitle: "Quarterly survey through Raw → Anonymized → Staging → Aggregated → Archive"

tiers:                                # 3..6 tier columns, ordered left → right
  - { name: "Raw",        bucket: "raw-bucket",        style: "outer",
      fields: { tool: "NiFi · raw write",          format: "CSV · Parquet · JSON", writer: "Data Engineer",
                example: ["Q1 dump · w/ PII", "verbatim CAPI export"] } }
  - { name: "Anonymized", bucket: "anon-bucket",       style: "default",
      fields: { tool: "Trino INSERT",              format: "Iceberg · partitioned", writer: "Data Engineer",
                example: ["no name · address", "stable household ID"] } }
  - { name: "Staging",    bucket: "staging-bucket",    style: "default",  color: "#c9a23a",   # warm yellow — analytical working zone
      fields: { tool: "Trino · JupyterHub",        format: "Iceberg · cleaned",     writer: "Data Scientist",
                example: ["weighted records", "harmonised codings"] } }
  - { name: "Aggregated", bucket: "aggregated-bucket", style: "focal",  focal: true,
      fields: { tool: "Trino INSERT · SAS JDBC",   format: "Iceberg · indicators",  writer: "Data Scientist",
                example: ["unemployment rate", "labour participation"] } }
  - { name: "Archive",    bucket: "archive-bucket",    style: "cold",
      fields: { tool: "MinIO lifecycle",           format: "cold tier · immutable", writer: "Data Administrator",
                example: ["historical Q1–Q4 sets", "5+ years retained"] } }

example_label: "Quarterly survey example" # bottom field label (varies per domain)

promotions:                           # adjacent-tier arrows; len = n_tiers - 1
  - { from: 0, to: 1, label: "PII REMOVE",    style: "normal"    }
  - { from: 1, to: 2, label: "CLEAN+WEIGHT",  style: "normal"    }
  - { from: 2, to: 3, label: "AGGREGATE",     style: "focal"     }    # auto-accent because target is focal
  - { from: 3, to: 4, label: "LIFECYCLE",     style: "lifecycle" }    # dashed

paths:                                # 0..2 write-method cards at the bottom (optional)
  - { tag: "SQL PATH",      title: "Trino INSERT INTO … SELECT",
      sub: "filter · reshape · join · aggregate — set-based transforms" }
  - { tag: "NOTEBOOK PATH", title: "DuckDB + Python/R in JupyterHub",
      sub: "stats · ML · interactive analysis — row-iterative work" }

dark: false
```

**Reserved field semantics:**
- `tiers[i].style` — one of `outer`, `default`, `focal`, `cold`. Drives the card's fill/stroke palette (§2.3).
- `tiers[i].focal: true` — exactly **one** tier may declare this. Overrides `style` to `focal` and switches the promotion arrow *into* this tier to `focal` automatically.
- `tiers[i].fields` — `{tool, format, writer, example}`. `example` is a 1- or 2-item list; the section heading uses `example_label`.
- `tiers[i].color` — optional `"#hex"` per-tier colour override. See §4 (and its draw.io caveat).
- `promotions[].style` — `normal` | `focal` | `lifecycle`. The connector rule (§3) binds each style to fixed stroke / dash / marker.
- `paths` — 0–2 entries. When 0 entries, the bottom row is omitted and the canvas height shrinks accordingly.

The shipped example (`examples/src/medallion.py`) uses the same shape with e-commerce content (MASK IDS / CLEAN + JOIN / AGGREGATE / LIFECYCLE, example label "E-commerce example"); its inputs are the `TIERS`, `PROMOTIONS` and `PATHS` constants at the top of the script.

---

## 2. Layout formulas — deterministic geometry

All coordinates below are the figure's own (the original SVG viewBox). In draw.io, add `OY = 80` to every top-level `y` for the on-canvas title, and grow the canvas by 80.

```
# Tier dimensions
tier_w           = 172
tier_h           = 380
tier_gap         = 16
left_pad         = 16
right_pad        = 100
n_tiers          = len(tiers)

# Canvas
canvas_w         = left_pad + n_tiers * tier_w + (n_tiers - 1) * tier_gap + right_pad
                                                    # 5 tiers → 16 + 860 + 64 + 100 = 1040
arc_band_h       = 80                               # space above tiers reserved for promotion arcs
path_h           = 56
path_gap         = 16                               # gap between tier row and path row
bottom_pad       = 16
figure_h         = arc_band_h + tier_h + (path_gap + path_h if paths else 0) + bottom_pad
                                                    # with paths → 80+380+72+16 = 548
                                                    # without paths → 80+380+16 = 476
canvas_h         = figure_h + OY                    # 548 + 80 = 628 → Diagram('medallion', 1040, 628)

# Tier positions
tier_x(i)        = left_pad + i * (tier_w + tier_gap)    # 16, 204, 392, 580, 768
tier_y           = arc_band_h                            # 80 (+OY = 160 on the canvas)
tier_cx(i)       = tier_x(i) + tier_w/2                  # 102, 290, 478, 666, 854

# Promotion arcs (between adjacent tiers — over the top, anchored at tier top-centres)
arc_src_x(i)     = tier_cx(i) + 2                        # departure, 2px right of centre (see §2.4)
arc_dst_x(i)     = tier_cx(i+1) - 2                      # arrival,   2px left of centre
arc_peak_x(i)    = (tier_cx(i) + tier_cx(i+1)) / 2       # midpoint  (196, 384, 572, 760)
arc_peak_y       = 20                                    # waypoint y for both bends
arc_label_y      = 50                                    # label baseline, 30px below the peak

# Path row (bottom)
path_y           = tier_y + tier_h + path_gap            # 476
path_w           = (canvas_w - 2*left_pad - path_gap) / 2 if len(paths) == 2 else (canvas_w - 2*left_pad)
                                                          # Canonical 5-tier shape uses path_w=460 explicitly (see §2.5)
```

Every value above is a multiple of 4, so every top-level vertex lands on the 4px grid after the +80 shift. Child cells (bands, labels, chips) are exempt from the grid check.

### 2.1 Background

Solid paper fill across the full canvas (ddio's locked background rect). No dot pattern.

### 2.2 Tier card (172 × 380)

Each tier renders as a rounded-rect card with a tinted header band, a centred tier title and bucket name, three labelled field rows, and a separated `example_label` section near the bottom.

```
tier_x(i), tier_y        = card top-left
header band              = child path at (0, 0) size 172 x 50, rounded top (r 6), square bottom
                           (the original's 40px band plus its 10px extension, as one 50px shape)

# Inside the card, as child text cells (x, y relative to the card; y = baseline - size, h = size + 4):
title     (0, 13, 172, 17)   node-name 13px bold, ink, centred          # SVG baseline 106
bucket    (0, 55, 172, 13)   sublabel 9px mono, muted (accent on focal), centred   # baseline 144
field labels  (16, 89 / 129 / 169, 140, 15)   node-name 11px bold, ink  # baselines 180 / 220 / 260
field values  (16, 105 / 145 / 185, 140, 13)  sublabel 9px mono, muted  # foreignObject tops 186 / 226 / 266
example label (16, 272, 140, 12)  eyebrow 8px mono caps, soft           # baseline 360
example lines (16, 285 / 299, 140, 13)  sublabel 9px mono, muted (accent on focal)  # baselines 374 / 388
```

```python
cid = d.shape(f't{i}', x, 80 + OY, 172, 380, fill=fill, stroke=stroke, dashed=dash, rx=6, stroke_width=sw)
d.path(f't{i}-band', 0, 0, 172, 50, BAND, fill=tint, parent=cid)   # BAND = rounded-top path cmds
d.text(0, 13, 172, 17, name, role='node-name', size=13, color='ink', align='center', parent=cid)
d.text(0, 55, 172, 13, bucket, role='sublabel', color='accent' if focal else 'muted', align='center', parent=cid)
```

**Field-value rule (replaces the original foreignObject wrap):** draw.io exports `whiteSpace=wrap` labels as images, so field values never auto-wrap. Each value is one `html=0` line in a 140px box. If `text_width(value, 9, mono=True) > 140` (about 25 characters), split it by hand with `\n` into two lines and give the box `h = 24`; the 26px gap to the next field label absorbs the second line. The checker fails any line that overflows its box.

Field labels use the `node-name` role at 11px in ink. Field values use the `sublabel` role in muted. Bucket and example values can be retinted by `color` override (§4).

### 2.3 Tier styles

Four canonical styles, picked per tier via `tiers[i].style`. Default mapping if `style` is omitted: tier 0 → `outer`, last tier → `cold`, focal tier (if any) → `focal`, others → `default`.

| `style` | Card fill | Card stroke | Header band fill | Bucket text | Example value text |
|---|---|---|---|---|---|
| `outer` | `'#ffffff'` | `'muted'` 1.0 solid | `'muted@0.10'` | `muted` | `muted` |
| `default` | `'#ffffff'` | `'ink'` 1.0 solid | `'ink@0.06'` | `muted` | `muted` |
| `focal` | `'accent@0.07'` | `'accent'` 1.6 solid | `'accent@0.14'` | `accent` | `accent` |
| `cold` | `'paper-2'` | `'muted'` 1.0 `dashed='5 3'` | `'muted@0.18'` | `muted` | `muted` |

`rx=6` on all card shapes (`arcSize=12;absoluteArcSize=1`). Use `d.shape()` for cards, not `d.node()`: every line of card text is its own child `text()` cell, so `node()`'s centred name layout does not apply. Pass the focal card's 1.6 stroke as `stroke_width=1.6`.

**Focal styling note:** the focal tier's accent treatment cascades — its bucket text and its example-value lines render in accent. Other field values (tool/format/writer) stay muted; only the bucket name and the example payload carry the focal signal so the tier card doesn't fully drown in coral.

### 2.4 Promotion arcs (over the top of the tiers)

Each promotion is a **connected curved edge** from tier *i* to tier *i+1*, leaving and entering the **top** of the cards, rising into the 80px arc band and peaking at y = 20.

```python
lo, hi = (172/2 - 2) / 172, (172/2 + 2) / 172            # 0.4884, 0.5116
a, b = tier_cx(k) + 2, tier_cx(k + 1) - 2
eid = d.edge(cards[k], cards[k + 1], label, exit=(hi, 0), entry=(lo, 0),
             points=[(a, 20 + OY), (b, 20 + OY)], curved=True,
             kind='accent' if focal else 'muted', width=1.6 if focal else 1.4,
             dashed='4 3' if lifecycle else False, hop=False, label_pos=0, label_offset=(0, 26),
             label_size=10, label_color='accent' if focal else 'muted')
```

**Arc geometry in draw.io.** The original is a cubic `M a,80 C a,0 b,0 b,80` (peak y ≈ 20). draw.io has no cubic edge, but a curved edge with waypoints draws a quadratic spline through the midpoints between waypoints. With two waypoints at `(a, 20)` and `(b, 20)` it draws `M a,80 Q a,20 mid,20 Q b,20 b,80`: same anchors, same y = 20 peak at the midpoint, horizontal tangent at the peak, and a straight-down tangent at landing, so the arrowhead enters the header band vertically. The shoulders are marginally narrower than the cubic's. Do not put the waypoints at y = 0: the peak would then sit at y = 0, touching the title.

**Chained anchors.** The original shares one joint per card (arc 0→1 lands at the exact point where arc 1→2 leaves). The checker forbids two edges on one port, so the arrival lands 2px left of centre and the departure leaves 2px right of it (4px apart on a 172px card). It still reads as one payload-handoff motion.

| `style` | `kind` | `width` | `dashed` | Arrowhead |
|---|---|---|---|---|
| `normal` | `'muted'` | 1.4 | — | block 6, muted |
| `focal` | `'accent'` | 1.6 | — | block 6, accent |
| `lifecycle` | `'muted'` | 1.4 | `'4 3'` | block 6, muted |

**Auto-style rules:**
- If `promotions[k].to` references the **focal tier**, the style auto-promotes to `focal` (accent, width 1.6).
- If `promotions[k].to` references a tier with a **`color` override** (§4), the arrow inherits that colour (stroke, label, arrowhead; draw.io colours the block marker with the stroke). Width stays at 1.4 — the colour override is a "concern" signal, not a focal promotion. Lifecycle/dashed arrows keep their dash but adopt the colour.
- Focal wins if both apply (a coloured tier marked focal still uses accent).

**Label inside the arc:**
- Edge label at `label_pos=0` (the middle of the waypoint route, which is the peak) with `label_offset=(0, 26)`: the label centre sits about y = 46, so its baseline lands on the original's y = 50.
- `arrow-label` role at `label_size=10`, uppercase. Colour matches the arrow stroke. draw.io has no letter-spacing, so the 0.08em tracking is lost.
- The label keeps ddio's paper `labelBackgroundColor`; it is invisible here because the label sits 26px below the curve, in the open space the arc encloses. It is part of the edge, so it moves with the arc.

### 2.5 Path row (bottom, optional)

Up to **2** write-method cards. The canonical 5-tier shape (with `arc_band_h = 80`):

```
path_y      = 476       # tier_y + tier_h + path_gap = 80 + 380 + 16   (+OY = 556)
path_h      = 56
path_x[0]   = 16
path_w[0]   = 460
path_x[1]   = 16 + 460 + 16 = 492
path_w[1]   = 460
```

(Both paths land 460-wide although the canvas is 1040 — the right pad is taken from the card's tier strip, not the path strip. Keep `path_w=460` for the canonical 5-tier shape. For other tier counts, derive `path_w = (canvas_w - 2*left_pad - path_gap) / 2`.)

Per-card content (child cells; x, y relative to the card):
- Container: `d.shape(pid, x, 476 + OY, 460, 56, fill='#ffffff', stroke='ink@0.20', rx=6)`.
- Tag chip at `(8, 6)`, `h=12`, width per tag (64 for `SQL PATH`, 96 for `NOTEBOOK PATH`): a child `shape()` with the tag as its value (see the 0.2 notes above), 7px mono caps in ink, `strokeColor` ink at 30%, `strokeWidth=0.8`, `rounded=1;arcSize=4;absoluteArcSize=1`, no fill.
- Title at `(80, 19, 360, 15)`: `node-name` role at 11px, ink (SVG baseline 30).
- Sub at `(80, 37, 360, 13)`: `sublabel` role, muted (baseline 46).

---

## 3. Connector rules (mandatory)

Three styles, bound to topology. Mirror §3 of `type-process.md` so the rule reads identically. The arrowheads are draw.io `block` markers at size 6, which take the edge's stroke colour; there are no per-colour marker definitions to declare.

**Z-order:** ddio writes the edges layer before the nodes layer, so promotion arcs always sit **behind** the tier cards and any arc overshoot is hidden inside the cards. Nothing to do by hand.

**Arc shape rule:** medallion promotions are always **curved arcs over the top** of the tier strip, connected to the **top** of source and target tiers, with both waypoints at y = 20 directly above the anchors. No horizontal "through the gap" lines — the arc-over-top is what makes connector and label both clearly visible.

Because the arcs are connected edges, dragging a tier card in draw.io drags its incoming and outgoing arcs with it. The waypoints stay where they are, so after a big move, re-run the script or move the waypoints by hand.

---

## 4. Component colour override

Any tier or path entry accepts an optional `color: "#hex"`. Mirrors `type-process.md` §4 / `type-data-flow.md` §4.

**draw.io caveat:** `check_drawio.py` fails any colour that is not a role of the active profile. The semantic hexes below are not roles of the default profile, so a coloured tier fails the palette check. Either add the colour to the project's profile (`profiles.md`) or map the concern to an existing role (for example `link` for observability, as `examples/src/dp-integration.py` does). The shipped example uses no override.

### 4.1 Per-tier `color`

Applied to:

| Element | Light | Dark |
|---|---|---|
| Card fill | `C@0.07` | `C_light@0.10` |
| Card stroke | `C` (width 1.4) | `C_light` (width 1.4) |
| Header band fill | `C@0.14` | `C_light@0.18` |
| Title text | ink (unchanged — title stays readable) | ink (unchanged) |
| Bucket text | `C` | `C_light` |
| Example values | `C` | `C_light` |
| Field labels / field values | **unchanged** (ink / muted) | **unchanged** |
| Connectors touching this tier | **unchanged** — topology-driven | **unchanged** |

`C_light` = the same hex lightened ~15% for dark-mode contrast.

### 4.2 Per-path `color`

Replaces the path card's stroke with `C@0.45` and the tag chip stroke with `C@0.55`. Tag text and title text use `C`. Sub stays muted.

### 4.3 Rules

- **Never on focal tiers.** The accent already carries that signal — a `color` on the focal tier is ignored.
- **Never on the `cold` tier in addition to its dashed treatment.** Pick either dashed-cold or a custom colour, not both.
- **Cap at 2 custom-coloured elements** per diagram (tier or path), in addition to the focal tier.
- **Promotion arrows inherit the target tier's colour** (§2.4 auto-style rule). A `color: "#c9a23a"` on the Staging tier means the CLEAN+WEIGHT arc landing in Staging is also rendered in yellow — connector, label, and arrowhead match. This keeps visual coherence: the coloured tier and its incoming flow read as a single "concern" group. Arrows do **not** inherit colour from the source tier — only the target — so the arc *out of* a coloured tier reverts to muted (or to the next target's colour/style).

### 4.4 Semantic palette (recommended)

Same palette as the other parametric types so a reader scanning multiple diagrams sees the same colours meaning the same thing:

- `#b85450` rust-red — Security / Identity / Governance (PII-bearing tiers, audit tiers)
- `#5a7d9a` slate-blue — Observability / Quality (validated tiers, monitored zones)
- `#7a8c47` olive-green — Data Products / Publication (consumer-facing aggregates, public-release tiers)
- `#c9a23a` warm yellow / gold — Analytical / Working zones (staging tier, scientist sandbox, intermediate computation surface)
- `#8c6d3f` warm-brown — Backup / DR / Archive (alternative cold-tier styling)

---

## 5. Focal rule

Exactly **one** focal tier per diagram. Defaults to the tier marked `focal: true` in inputs; if none is marked, defaults to the analytical pivot tier (typically `Aggregated` or whichever tier downstream consumers query).

The focal tier:
- Uses `style: focal` (accent fill + stroke 1.6 + accent header band).
- Renders bucket text and example-value lines in accent.
- Has its **incoming** promotion arrow auto-promoted to `style: focal` (accent).
- Has its **outgoing** promotion arrow (if any) — typically into the cold archive — kept at the user-declared style (usually `lifecycle` dashed).

If zero or >1 tiers carry `focal: true`, halt and ask the user.

---

## 6. Dark mode

Build both skins from one `build(skin)` function. ddio swaps the role hexes (`ink`, `muted`, `soft`, `accent`, `paper`, `paper-2`) itself; pick these specs per skin:

| Element | Light | Dark |
|---|---|---|
| Default / outer card fill (white) | `'#ffffff'` | `'ink@0.04'` (paper-white at 4%) |
| Cold tier fill | `'paper-2'` | `'ink@0.06'` |
| Card stroke, default style | `'ink'` | `'ink@0.30'` |
| Card stroke, outer / cold | `'muted'` | `'muted'` |
| Header band, default | `'ink@0.06'` | `'ink@0.08'` |
| Header band, outer | `'muted@0.10'` | `'soft@0.16'` |
| Header band, cold | `'muted@0.18'` | `'soft@0.24'` |
| Focal card fill | `'accent@0.07'` | `'accent@0.12'` |
| Focal header band | `'accent@0.14'` | `'accent@0.20'` |
| Path card fill / stroke | `'#ffffff'` / `'ink@0.20'` | `'ink@0.04'` / `'ink@0.20'` |
| Custom component colours | `C` | `C_light` (lighten ~15%) |

draw.io's `fillOpacity` is a whole percent, so these tints carry over exactly.

---

## 7. Reproducibility checklist (taste gate)

Before saving, verify **every** item:

1. Canvas `Diagram(slug, canvas_w, figure_h + 80)` derived via §2 (5 tiers + 2 paths → 1040 × 628), title and eyebrow via `d.title()`.
2. Each tier card at `(tier_x(i), 80 + OY)` size `172 × 380`, `rx=6`, drawn with `d.shape()`.
3. Header band is a child of its card at `(0, 0, 172, 50)`, rounded top only.
4. Exactly **one** focal tier; its incoming arc auto-styled to `focal`.
5. Promotion arcs are connected curved edges from card top to card top (`exit` 2px right of centre, `entry` 2px left), two waypoints at y = 20 + OY above the anchors. Label at `label_pos=0`, `label_offset=(0, 26)`, 10px, stroke colour.
6. Bottom path row only present when `len(paths) > 0`. Cards at `y = 476 + OY`, height 56.
7. Custom component colours ≤ 2 in addition to the focal tier, and only if the profile has them (§4 caveat).
8. Every label is a child cell of its card, so cards drag as one unit.
9. The focal tier's bucket text and example values render in accent; the rest stay muted.
10. `rx=6` on every tier and path card; `rx=2` (`arcSize=4`) on tag chips.
11. `check_drawio.py --profile default` prints OK for both skins.

---

## 8. Anti-patterns

- **More than one focal tier** — focal exists to mark the central analytical surface; >1 erases the signal.
- **Cold styling on a non-archive tier** — the dashed fog look is reserved for retention/archive tiers.
- **Bidirectional promotion arrows** — promotions always flow left → right. Backflow (e.g., an aggregate writing back to raw) is wrong for this type; use a different diagram.
- **Custom-coloured arrows** — connectors are topology-driven; colour on a tier never spreads to its edges except the inherited target colour of §4.3.
- **Path cards explaining tier semantics** — paths describe *write methods* (how data moves between tiers), not what each tier holds. If you find yourself writing "Raw stores …" in a path card, that content belongs in the Raw tier's fields.
- **Missing `example_label` content** — every tier should show a concrete example payload (quarterly survey rows, customer records, claims, …). Without it the diagram becomes abstract and stops earning its space.
- **Promotion arrow label too long** — keep labels to ≤ 14 chars in the uppercase `arrow-label` role. Long verbs ("CALCULATE & SUMMARIZE") break the rhythm; shorten to "AGGREGATE" or split into two diagrams.
- **Straight or orthogonal promotions** — do not draw promotions as orthogonal edges through the 16px tier gap, and do not draw them as free `d.line()`s: they must be connected so the cards drag with their arcs.
- **Free text for arc labels** — keep the label on the edge so it moves with the arc.
- **Auto-wrapped field values** — never `whiteSpace=wrap`; split long values with `\n` (§2.2).

---

## 9. What draw.io cannot reproduce

- **Cubic arcs.** Curved edges are quadratic splines through the waypoints; the arc keeps the original's anchors, peak and landing tangent but has slightly narrower shoulders (§2.4).
- **Shared joints.** Arrival and departure on a card are 4px apart instead of one shared point (§2.4), because two edges may not share a port.
- **Clipped header band.** There is no clip path; the band is its own rounded-top stencil shape inside the card. It sits over the card's top stroke, which the faint tint barely changes.
- **foreignObject auto-wrap** for field values (§2.2).
- **Letter-spacing** on the eyebrow, arc labels, example label and tag chips.

---

## 10. Examples

- `examples/example-medallion.drawio` — light: e-commerce analytics storage, 5 tiers (Raw outer, Anonymized and Staging default, Aggregated focal, Archive cold), 4 promotion arcs (MASK IDS, CLEAN + JOIN, AGGREGATE in accent, LIFECYCLE dashed), 2 path cards. Source: `examples/src/medallion.py`.
- `examples/example-medallion-dark.drawio` — same, dark skin, from the same `build(skin)` function.
- `examples/example-datalake.drawio` / `examples/example-datalake-dark.drawio` — not a Medallion example. In the original skill it belongs to **High-Level**: an unclustered five-phase data stack (sources → ingest → MinIO lake (focal) → query → consume, with a dashed write-back), light and dark. It is listed here until `type-high-level.md` §Examples carries it. It shows how brand icons port: each inline-SVG icon becomes a child stencil of its box (`svg_path()` in `examples/src/datalake.py`). The 22px dot grid is one `path()` stencil. Not reproduced: the write-back arrowhead takes the edge's 30% opacity instead of staying solid muted.

The original `-full` (editorial-card frame) variants of both examples are not ported.

---

## 11. Worked YAML

The YAML in §1 is the **complete** inputs definition for the parametric type. Every coordinate in `examples/src/medallion.py` is derivable from §2 applied to inputs of that shape (the shipped example swaps in e-commerce content). The inputs live as constants at the top of the script so the source shows the parametric inputs immediately above the build code.
