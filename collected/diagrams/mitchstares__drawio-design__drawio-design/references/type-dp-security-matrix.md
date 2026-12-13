# DP security matrix

**Best for:** documenting per-role / per-component access permissions for a data platform — a grid where each row is a platform component (Keycloak, MinIO bucket, Trino catalog, JupyterHub, NiFi, …) and each column is a role / AD group (Data Administrators, Data Engineers, Data Scientists, Data Consumers, …). Each intersection cell holds a permission value (Admin / Full / R/W / Read / SELECT / Login / No access) with a visual category that matches the permission level. One cell may be marked focal to flag a critical access rule (e.g., "Data Consumers can ONLY `SELECT` from the aggregated catalog — sole consumer access").

Use when stakeholders need to audit *who can do what* across the platform. Prefer **DP integration** when the question is *who can talk to what* (topology/protocol) rather than *who can write/read what* (permissions).

This type is **parametric** — the inputs schema in §1 drives every coordinate via the formulas in §2. The rule shape mirrors `type-medallion.md` / `type-process.md` / `type-data-flow.md` so the focal rule, color override, dark mode, and reproducibility checklist read identically across types.

All snippets below use the ddio API (`scripts/ddio.py`, see [library.md](library.md)). `OY` is the vertical offset that leaves room for `d.title()` and a subtitle at the top of the canvas (the example uses `OY = 64`; every §2 y-coordinate is shifted down by it, and the canvas grows by it).

### draw.io structure

- **Every cell is a real vertex** — a rounded `d.shape()` rect. There are no edges at all (§3).
- **Text belongs to its cell.** Single-line values go in the cell's own label (`value=` on `d.shape()`), so the text is the cell. Two-line content (header cell, role banners, focal cell) and the right-aligned hint are **child** `d.text(..., parent=cid)` cells with coordinates relative to the cell, so dragging a cell in draw.io carries its text.
- Everything sits on the 4px grid: the §2 constants (12, 208, 148, 16, 52, 36, 40, 72, 140) are all multiples of 4, so with `OY` a multiple of 4 no snapping is needed.
- The checker's `budget` warning (one labelled box per cell, 29 for 5 × 5) is expected for this type: the matrix is bounded by the §8 caps (≤ 6 roles, ≤ 14 components), not by the 9-box node budget.

---

## 1. Inputs — the parameter contract

```yaml
title:    "Platform Access Matrix"
subtitle: "Four canonical groups × platform components"

roles:                                  # 2..6 columns, ordered left → right
  - { name: "Data Administrators", code: "DL-DataAdmins"      }
  - { name: "Data Engineers",      code: "DL-DataEngineers"   }
  - { name: "Data Scientists",     code: "DL-DataScientists"  }
  - { name: "Data Consumers",      code: "DL-DataConsumers"   }

components:                             # 2..14 rows, ordered top → bottom
  - { name: "Keycloak",                          hint: "SSO" }   # `hint` = right-aligned aside in label cell
  - { name: "MinIO · raw bucket" }
  - { name: "MinIO · anon · staging · agg" }
  - { name: "Trino · raw catalog" }
  - { name: "Trino · anon-staging" }
  - { name: "Trino · aggregated" }
  - { name: "JupyterHub" }
  - { name: "NiFi" }

cells:                                  # explicit (row, col) entries; omitted → defaults to "none"
  # value = displayed text (free-form)
  # level = visual category: full | rw | read | none  (closed vocabulary, drives styling)
  # focal: true (max 1)            — overrides level to focal styling
  # sub: "second-line text"        — used inside focal cell
  # color: "#hex"                  — optional per-cell color override (§4)
  - { row: 0, col: 0, value: "Admin", level: "full" }
  - { row: 0, col: 1, value: "Login", level: "read" }
  - { row: 0, col: 2, value: "Login", level: "read" }
  - { row: 0, col: 3, value: "Login", level: "read" }

  - { row: 1, col: 0, value: "Full",       level: "full" }
  - { row: 1, col: 1, value: "R/W",        level: "rw"   }
  - { row: 1, col: 2, value: "No access",  level: "none" }
  - { row: 1, col: 3, value: "No access",  level: "none" }

  # ... rows 2..4 follow the same pattern ...

  - { row: 5, col: 0, value: "Full",       level: "full" }
  - { row: 5, col: 1, value: "R/W",        level: "rw"   }
  - { row: 5, col: 2, value: "SELECT",     level: "read" }
  - { row: 5, col: 3, value: "SELECT only", sub: "sole consumer access", focal: true }

  # ... rows 6..7 ...

none_label: "No access"                 # default text rendered when a cell is omitted
dark: false
```

**Reserved field semantics:**
- `roles[j].name` — primary role label (`node-name` role at 11px, paper-coloured text on the ink banner)
- `roles[j].code` — secondary AD-group identifier (`sublabel` role, paper text at 0.85 opacity)
- `components[i].hint` — optional right-aligned `sublabel` text in the label cell (e.g., `"SSO"`, `"S3 API"`)
- `cells[k].level` — closed vocabulary `full | rw | read | none`. Drives fill/stroke/text-color per §2.4.
- `cells[k].value` — free-form display text. Domain-specific labels (`"R/W"`, `"SELECT"`, `"Login"`) work without inventing new levels.
- `cells[k].focal: true` — exactly **one** cell may declare this. Overrides `level` to focal styling.
- `cells[k].sub` — optional 2nd-line text (used with focal). Renders in the `sublabel` role at 8px below the primary value.
- `cells[k].color: "#hex"` — optional per-cell color override (§4).

---

## 2. Layout formulas — deterministic geometry

```
# Constants
left_pad         = 12
right_pad        = 48
comp_col_w       = 208
comp_role_gap    = 12
role_col_w       = 148
role_col_gap     = 16
header_h         = 52
row_h            = 36
row_stride       = 40

# Counts
n_roles          = len(roles)        # 2..6
n_components     = len(components)   # 2..14

# Canvas (draw.io page = Diagram(width, height))
width            = left_pad + comp_col_w + comp_role_gap
                   + n_roles * role_col_w + (n_roles - 1) * role_col_gap
                   + right_pad
                   # 4 roles → 920; 5 roles → 1084

header_y         = 72  + OY
row_y(k)         = 140 + OY + k * row_stride
rows_bottom      = row_y(n_components - 1) + row_h
legend_y_top     = rows_bottom + 20
height           = legend_y_top + 44            # 8 rows → 520 + OY; 5 rows → 400 + OY

# Column positions
comp_col_x       = left_pad                                                       # 12
role_col_x(j)    = left_pad + comp_col_w + comp_role_gap
                   + j * (role_col_w + role_col_gap)
                                                                                  # 232, 396, 560, 724, 888
role_col_cx(j)   = role_col_x(j) + role_col_w / 2                                 # 306, 470, 634, 798, 962
```

### 2.0 Title band

The original HTML puts the eyebrow, H1 and subtitle above the SVG. In draw.io they go on the canvas:

```python
d = Diagram('dp-security-matrix', W, 400 + OY, skin=skin, profile='default')
d.text(12, 24, 760, 12, 'DP SECURITY MATRIX · DIAGRAM DESIGN', role='eyebrow', size=10, color='muted', id='eyebrow')
d.title('Data platform access matrix', x=12, y=40)
d.text(12, 84, 760, 20, 'Five operating roles × five platform components, …',
       role='node-name', size=14, bold=False, color='muted', id='subtitle')
```

`x=12` aligns the title with the component column. The eyebrow is a hand-drawn `d.text()` at 10px rather than `d.title(eyebrow=...)`, because the HTML `.eyebrow` is 0.66rem (about 10.5px) and ddio's eyebrow default is 8px. The title then starts at `y=40` and the subtitle at `y=84`. There is no subtitle helper in ddio; a 14px sans `d.text()` in `muted` stands in for the HTML `.subtitle`.

### 2.1 Background

Solid paper fill across the full page (the `Diagram` background rect). No dot pattern.

### 2.2 Header row (`y = 72 + OY, h = 52`)

**Component-column header cell:** white rect, `ink @ 0.12` stroke 0.8, `rx=6`, two-line centred label as children.

```python
head = d.shape('head', 12, hy, 208, 52, fill=white, stroke=stroke, rx=6, stroke_width=0.8)
d.text(0, 13, 208, 14, 'Component', role='node-name', size=11, color='ink', align='center', parent=head)
d.text(0, 32, 208, 12, 'vs. AD group', role='sublabel', color=quiet, align='center', parent=head)
```

**Role banners (one per role):** `ink` fill, no stroke, `rx=6`. Name at baseline `header_y + 20`, code at `header_y + 36`.

```python
r = d.shape(f'role{j}', role_x(j), hy, 148, 52, fill='ink', stroke='none', rx=6)
d.text(0, 9, 148, 14, name, role='node-name', size=11, color='paper', align='center', parent=r, id=f'role{j}-name')
d.text(0, 28, 148, 12, code, role='sublabel', color='paper', align='center', parent=r, id=f'role{j}-code')
```

The code line's 0.85 opacity is set as draw.io `textOpacity=85` on the child's style. ddio composites translucent text colours over *paper*, which is wrong on the ink banner, so the example patches the style string after `d.text()` (see `_opacity()` in `examples/src/dp-security-matrix.py`).

### 2.3 Data row (`y = row_y(k), h = 36`)

**Component label cell:** white rect, stroke `ink @ 0.12` 0.8, `rx=4`. The name is the cell's own label (left-aligned, 12px inset); the hint is a right-aligned child ending 12px from the right edge.

```python
c = d.shape(f'comp{k}', 12, y, 208, 36, fill=white, stroke=stroke, rx=4, stroke_width=0.8,
            value=comp, role='node-name', color='ink',
            extra={'fontSize': '11', 'align': 'left', 'spacingLeft': '12'})
d.text(208 - 12 - 48, 11, 48, 14, hint, role='sublabel', color=quiet, align='right', parent=c)
```

**Value cells (one per role × component):** `rx=4`, stroke `ink @ 0.12` 0.6, fill and text per §2.4, value as the cell label at 10px, vertically centred (baseline ≈ `row_y + 22`).

```python
d.shape(f'cell{k}-{j}', role_x(j), y, 148, 36, fill=fills[lv], stroke=stroke, rx=4, stroke_width=0.6,
        value=text, role='node-name', color=colors[lv],
        extra={'fontSize': '10', 'fontStyle': '1' if lv == 'full' else '0', 'spacingTop': '1'})
```

**Focal cell:** empty rect with accent stroke 1.4, primary value (10px bold accent) and sub-line (`sublabel` at 8px, accent, `textOpacity=85`) as children placed so their baselines land at `row_y + 18` and `row_y + 30`:

```python
f = d.shape(cid, x, y, 148, 36, fill='accent@0.07', stroke='accent', rx=4, stroke_width=1.4)
d.text(0, 6, 148, 14, 'Read', role='node-name', size=10, bold=True, color='accent', align='center', parent=f)
d.text(0, 21, 148, 12, 'shared dashboards', role='sublabel', size=8, color='accent', align='center', parent=f)
```

### 2.4 Cell style table

| `level` | Fill | Stroke | Text color | Text weight | ddio fill spec (light) |
|---|---|---|---|---|---|
| `full` | `ink @ 0.08` | `ink @ 0.12` | `ink` | 600 | `'ink@0.08'` |
| `rw` | `#FFFFFF` | `ink @ 0.12` | `ink` | 400 | `'#ffffff'` (the checker allows white) |
| `read` | `muted @ 0.08` | `ink @ 0.12` | `muted` | 400 | `'muted@0.08'` |
| `none` | `paper` | `ink @ 0.12` | `soft` | 400 | `'paper'` |
| **focal** | `accent @ 0.07` | `accent` (1.4) | `accent` | 600 | `'accent@0.07'` |

The focal cell can carry a 2nd line (`sub:`) rendered in `accent` with the `sublabel` role at 8px and 0.85 opacity (`textOpacity=85`).

### 2.5 Legend (`y_top = legend_y_top, h ≈ 30`)

Hairline separator at `legend_y_top`. Below the separator, one row of style swatches with their labels — only the styles actually used in the diagram appear in the legend.

- "LEGEND" eyebrow at `(left_pad, legend_y_top + 20)` baseline: `sublabel`-sized mono, muted. (letter-spacing 0.14em in the original; draw.io renders it untracked.)
- Each style: swatch rect (16×12 `rx=2`, same fill/stroke as the cell style it stands for) followed by a `sublabel` label 24px to the right.
- Item x-positions are tabulated left-to-right with ~104–120-px stride; legend wraps onto a second visual row only if `n_roles ≥ 6` (otherwise fits in one line).
- Build it by hand rather than with `d.legend()`: the library legend only knows node kinds and arrows, and its swatches are 12×8.

```python
d.line(12, ly, W - 12, ly, color='ink@0.12', width=0.8, id='legend-rule', layer='top')
d.text(12, ly + 15, 64, 12, 'LEGEND', role='sublabel', color=quiet, id='legend-title')
d.shape('legend-sw0', 96, ly + 12, 16, 12, fill=fills['full'], stroke=stroke, rx=2, stroke_width=0.6, layer='top')
d.text(120, ly + 15, 64, 12, 'Admin', role='sublabel', color=quiet, id='legend-t0')
```

---

## 3. Cells, not connectors

A matrix diagram has **no connectors** — there are no arrows between cells, no flow lines. The diagram's information is entirely in the cell content + cell styling. The only "connector-like" element is the focal cell's accent border, which visually "calls out" a specific intersection.

Cells emit **no edges**. Don't call `d.edge()` here — arrows pointing into cells or between cells belong in a different diagram type. The checker should report `0 connectors`.

---

## 4. Color overrides

Three independent override axes — per-cell, per-component (row), per-role (column). All optional, all use the same `color: "#hex"` field, all draw from the same recommended palette. Mirrors §3.4 of `type-high-level.md`, §4 of `type-process.md`, §4 of `type-medallion.md`.

In ddio, pass the hex with an opacity, e.g. `fill='#b85450@0.08'`, `stroke='#b85450@0.45'`. These are literals outside the style guide. Under `--profile default`, `check_drawio.py` FAILs on its palette rule for them (for example `FAIL palette ... fillColor=#b85450 is not a colour of profile default`); it is a hard failure, not a warning. So a matrix that uses a §4 override cannot print OK under the default profile. Either accept the failing check for a deliberate override and say so when you hand the file over, or use a profile or style guide that lists the override colours as roles. The cap below keeps overrides rare. For text colours ddio composites translucency over paper, which is correct on these light tints.

### 4.1 Per-cell `color`

Tints a specific intersection cell. Applied to:

| Element | Light | Dark |
|---|---|---|
| Cell fill | `rgba(C, 0.08)` | `rgba(C_light, 0.12)` |
| Cell stroke | `rgba(C, 0.45)` width 1.0 | `rgba(C_light, 0.55)` width 1.0 |
| Value text | `C` | `C_light` |
| Sub text (if present) | `rgba(C, 0.85)` | `rgba(C_light, 0.95)` |

`C_light` = the same hex lightened ~15% for dark-mode contrast.

### 4.2 Per-component `color`  (`components[i].color`)

Tints the row's **label cell only** (left column). The data cells in that row keep their per-cell `level` styling — the row color flags *what* this component is, not *what permissions live in it*.

| Element | Light | Dark |
|---|---|---|
| Label cell fill | `rgba(C, 0.06)` | `rgba(C_light, 0.10)` |
| Label cell stroke | `rgba(C, 0.45)` width 0.8 | `rgba(C_light, 0.55)` width 0.8 |
| Component name | `C` | `C_light` |
| Hint text | unchanged (muted) | unchanged (muted) |

### 4.3 Per-role `color`  (`roles[j].color`)

Tints the **column banner only** (top row). Cells underneath keep their `level` styling. Replaces the default navy banner fill with the chosen hex.

| Element | Light & Dark (banner is the same in both modes) |
|---|---|
| Banner fill | `C` |
| Role name + code text | `#FFFFFF` if `C` is dark (luminance ≤ 0.5), else `ink` |

If you pick a mid-luminance hex (e.g., yellow `#c9a23a`), the text auto-flips to ink for contrast. Pair `roles[j].text_color: "#hex"` to override this auto-pick.

### 4.4 Rules

- **Focal cell wins.** A focal cell ignores `color` overrides — accent always.
- **Per-cell `color` overrides `level` styling** for that one cell.
- **Per-component / per-role overrides are scoped:** component → row label only; role → banner only. They do **not** spread into the matrix body. To flag a specific intersection, use per-cell.
- **Cap:** keep total custom-colored entities ≤ 5 per diagram (combining cells + components + roles). Above 5, the matrix reads as colored noise — split into multiple diagrams or rethink which color carries which concern.

### 4.5 Recommended palette (same as the other parametric types)

- `#b85450` rust-red — Security elevation / break-glass / SoX-flagged
- `#5a7d9a` slate-blue — Quality / monitoring / observability gate
- `#7a8c47` olive-green — Approved / governance-cleared / publication-ready
- `#c9a23a` warm yellow — Working / sandbox / data-scientist zone
- `#8c6d3f` warm-brown — Archive / cold / DR

---

## 5. Focal rule

Exactly **one** focal cell per diagram (or zero). The focal cell:
- Uses focal styling (accent fill + accent stroke 1.4 + accent text bold)
- May carry a 2-line content: primary `value` at baseline `row_y(k) + 18`, `sub` at baseline `row_y(k) + 30` (child text boxes at `y=6, h=14` and `y=21, h=12`)
- Calls out the diagram's central security claim — the *one* access rule that distinguishes this platform's posture from a generic permissions table

If zero or >1 `focal: true` cells are declared, halt and ask the user.

---

## 6. Dark mode

Build both skins from one `build(skin)` function. ddio's `ink`/`paper`/`muted`/`soft` roles already flip with the skin, so most specs are the same string in both; the table lists what the code actually switches.

| Token | Light | Dark | ddio (light → dark) |
|---|---|---|---|
| Paper | `paper` | `ink` | automatic |
| Ink | `ink` | `paper` | automatic (`'ink'`) |
| Muted text (head-sub, hint, legend) | `muted` | `soft` | `'muted'` → `'soft'` |
| Read value text | `muted` | `soft` | `'muted'` → `'soft'` |
| Soft (no-access text) | `soft` | `muted` | `'soft'` → `'muted'` |
| Accent | `accent` | `accent` | automatic |
| Role-banner fill | `ink` | `ink` (light banner, dark text) | `'ink'` both; text `'paper'` both |
| Header / row stroke | `ink @ 0.12` | `paper @ 0.18` | `'ink@0.12'` → `'ink@0.18'` |
| Legend hairline | `ink @ 0.12` | `paper @ 0.12` | `'ink@0.12'` both |
| Header / label cell fill | `#FFFFFF` | `paper @ 0.06` | `'#ffffff'` → `'ink@0.06'` |
| Full / Admin fill | `ink @ 0.08` | `paper @ 0.10` | `'ink@0.08'` → `'ink@0.10'` |
| R/W fill | `#FFFFFF` | `paper @ 0.06` | `'#ffffff'` → `'ink@0.06'` |
| Read fill | `muted @ 0.08` | `soft @ 0.12` | `'muted@0.08'` → `'soft@0.12'` |
| No-access fill | `paper` | `paper @ 0.02` | `'paper'` → `'ink@0.02'` |
| Focal fill | `accent @ 0.07` | `accent @ 0.12` | `'accent@0.07'` → `'accent@0.12'` |
| Focal stroke | `accent` | `accent` | automatic |
| Custom component colors | `C` | `C_light` (lighten ~15%) | literal per skin |

("paper @ x" in the dark column means the light-skin paper colour, i.e. the dark skin's `ink`.)

---

## 7. Reproducibility checklist (taste gate)

Before saving, verify **every** item:

1. Page `width × height` derived via §2 plus `OY` (4 roles × 8 components → 920 × (520 + OY); 5 × 5 → 1084 × (400 + OY)).
2. Header row at `y = 72 + OY, h = 52`. Component header cell white-filled with two-line `Component / vs. AD group` label as children. Role banners filled `ink` with name + AD-group code in paper colour as children.
3. Data rows start at `y = 140 + OY`, stride 40, height 36.
4. Component label cell `rx=4`, name left-aligned 12px in (`spacingLeft=12`), optional `hint` right-aligned at `comp_col_w − 12`.
5. Every value cell `rx=4`, stroke `ink @ 0.12` 0.6, fill + text matching §2.4 for its `level`.
6. Exactly **one** focal cell (or zero). Focal cell stroke `accent` width 1.4. Primary value baseline `row_y(k) + 18`; `sub` baseline `row_y(k) + 30`.
7. Cells omitted from `cells:` render as `level: "none"` with `none_label` text (default `"No access"`).
8. Custom-colored cells ≤ 2 (in addition to the focal cell).
9. No connector elements anywhere (`check_drawio.py` reports `0 connectors`).
10. Legend strip at `legend_y_top`, one swatch per `level` actually used, hairline separator above.
11. `height` grows with `n_components`; `width` grows with `n_roles`.
12. With no §4 overrides, `check_drawio.py --profile default` prints OK for both skins (any §4 hex override makes the palette rule FAIL); the `budget` WARN is expected for a matrix.

---

## 8. Anti-patterns

- **More than one focal cell** — focal exists to mark *the* critical access rule; >1 erases the signal.
- **Connectors anywhere** — matrix is value-driven; arrows belong in DP integration / process diagrams.
- **Freeform `level` values** — closed vocabulary is `full | rw | read | none`. Use `value` for free-form displayed text + `color` override for arbitrary tinting.
- **Per-row or per-column color tints** — apply `color` per cell only. Whole-row or whole-column highlighting tends to over-emphasize and collapses the matrix into a list.
- **Using `none_label` as a placeholder for "TBD"** — `none` means *no access*. If the permission is unknown, leave the cell empty in inputs but document it elsewhere; don't render an ambiguous state.
- **More than 6 roles** — split into two matrices (e.g., human roles vs service accounts) before exceeding 6 columns.
- **More than 14 components** — split by domain (storage / compute / observability / governance) before exceeding 14 rows.
- **Using the matrix to document *how* permissions are granted** — that belongs in a process or sequence diagram. The matrix shows *what* each role can do, not the grant flow.
- **Free-floating text over cells** (draw.io specific) — a value placed as a top-level `d.text()` on top of a cell stays behind when the cell is dragged. Put it in the cell label or make it a child (`parent=cid`).
- **A draw.io table shape** (draw.io specific) — draw.io's `shape=table` rows/cells would give one-click row editing, but they don't carry per-cell rounded corners, gaps between cells, or the per-level styling. Use separate rect vertices.

---

## 9. Examples

- `examples/example-dp-security-matrix.drawio` — light, 5 roles × 5 components (Data Engineer / Data Scientist / Analyst / Administrator / External Partner × Object storage / Query engine / Notebooks / BI tool / Orchestrator), focal at External Partner × BI tool ("Read · shared dashboards"). Port of the original `assets/example-dp-security-matrix.html`.
- `examples/example-dp-security-matrix-dark.drawio` — same, dark skin.
- `examples/src/dp-security-matrix.py` — the generator for both (one `build(skin)`).

The original also ships `assets/example-dp-security-matrix-full.html` (editorial-card frame with subtitle + summary cards); it is not ported here. Build that variant with `d.card()` below the legend if needed.

Note: the shipped example uses the 5 × 5 inputs above, labels its levels Admin / Write / Read / None, and names the focal swatch "partner read boundary" in the legend. The worked YAML in §10 is the 4 × 8 NatStat canonical; it produces a 920-wide page with the same formulas.

### What draw.io cannot reproduce

- **Letter-spacing.** The `LEGEND` eyebrow (0.14em) and the HTML eyebrow (0.18em) render untracked.
- **Translucent text on a non-paper surface.** ddio composites `color@alpha` over paper; the role-code and focal sub-line use a `textOpacity=85` style key patched onto the cell instead.
- **Subtitle.** `d.title()` has no subtitle argument; the subtitle is a separate `d.text()`.
- **H1 size (library default, not a draw.io limit).** `d.title()` uses the guide's 28px `title` size and takes no `size=`; the HTML H1 clamps up to 32px. The port keeps the library default so titles match across examples.

---

## 10. Worked YAML — full inputs for the 4 × 8 canonical

The complete inputs for the NatStat canonical matrix. Every coordinate is derivable from §2 applied to these inputs.

```yaml
title:    "Platform Access Matrix"
subtitle: "Four canonical groups × platform components"

roles:
  - { name: "Data Administrators", code: "DL-DataAdmins"      }
  - { name: "Data Engineers",      code: "DL-DataEngineers"   }
  - { name: "Data Scientists",     code: "DL-DataScientists"  }
  - { name: "Data Consumers",      code: "DL-DataConsumers"   }

components:
  - { name: "Keycloak",                          hint: "SSO" }
  - { name: "MinIO · raw bucket" }
  - { name: "MinIO · anon · staging · agg" }
  - { name: "Trino · raw catalog" }
  - { name: "Trino · anon-staging" }
  - { name: "Trino · aggregated" }
  - { name: "JupyterHub" }
  - { name: "NiFi" }

cells:
  # Row 0 — Keycloak
  - { row: 0, col: 0, value: "Admin", level: "full" }
  - { row: 0, col: 1, value: "Login", level: "read" }
  - { row: 0, col: 2, value: "Login", level: "read" }
  - { row: 0, col: 3, value: "Login", level: "read" }
  # Row 1 — MinIO raw
  - { row: 1, col: 0, value: "Full", level: "full" }
  - { row: 1, col: 1, value: "R/W",  level: "rw"   }
  - { row: 1, col: 2, value: "No access", level: "none" }
  - { row: 1, col: 3, value: "No access", level: "none" }
  # Row 2 — MinIO anon/staging/agg
  - { row: 2, col: 0, value: "Full", level: "full" }
  - { row: 2, col: 1, value: "R/W",  level: "rw"   }
  - { row: 2, col: 2, value: "Read", level: "read" }
  - { row: 2, col: 3, value: "No access", level: "none" }
  # Row 3 — Trino raw catalog
  - { row: 3, col: 0, value: "Full", level: "full" }
  - { row: 3, col: 1, value: "R/W",  level: "rw"   }
  - { row: 3, col: 2, value: "No access", level: "none" }
  - { row: 3, col: 3, value: "No access", level: "none" }
  # Row 4 — Trino anon-staging
  - { row: 4, col: 0, value: "Full",   level: "full" }
  - { row: 4, col: 1, value: "R/W",    level: "rw"   }
  - { row: 4, col: 2, value: "SELECT", level: "read" }
  - { row: 4, col: 3, value: "No access", level: "none" }
  # Row 5 — Trino aggregated (focal cell at col 3)
  - { row: 5, col: 0, value: "Full",        level: "full" }
  - { row: 5, col: 1, value: "R/W",         level: "rw"   }
  - { row: 5, col: 2, value: "SELECT",      level: "read" }
  - { row: 5, col: 3, value: "SELECT only", sub: "sole consumer access", focal: true }
  # Row 6 — JupyterHub
  - { row: 6, col: 0, value: "Admin", level: "full" }
  - { row: 6, col: 1, value: "R/W",   level: "rw"   }
  - { row: 6, col: 2, value: "R/W",   level: "rw"   }
  - { row: 6, col: 3, value: "No access", level: "none" }
  # Row 7 — NiFi
  - { row: 7, col: 0, value: "Admin", level: "full" }
  - { row: 7, col: 1, value: "R/W",   level: "rw"   }
  - { row: 7, col: 2, value: "Read",  level: "read" }
  - { row: 7, col: 3, value: "No access", level: "none" }

dark: false
```

### 10.1 What this YAML proves

Run §2 with these inputs:
- `n_roles = 4`, `n_components = 8`, no color overrides, one focal cell.
- `width = 12 + 208 + 12 + 4·148 + 3·16 + 48 = 920` ✓
- `row_y(k) − OY` produces `140, 180, 220, 260, 300, 340, 380, 420` ✓
- `rows_bottom − OY = 420 + 36 = 456`; `legend_y_top − OY = 476`; `height = 520 + OY` ✓
- `role_col_x(j) = [232, 396, 560, 724]` ✓
- Focal cell at `(row=5, col=3)` → rect `(724, 340 + OY, 148, 36)` with accent stroke 1.4 ✓

To generate it, swap `ROLES` / `ROWS` / `VALUE` in `examples/src/dp-security-matrix.py` for these inputs (per-cell values instead of a level → text map) and set `W = 920`, `H = 520 + OY`.
