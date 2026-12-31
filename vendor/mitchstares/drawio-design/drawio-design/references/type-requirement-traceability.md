# Requirement traceability

**Best for:** answering which identified requirements come from a source, have a design element that satisfies them, and have a test or inspection that verifies them. The fixed source × requirement × design × verification trace makes an absent link visible. Use it only when the IDs and relationships come from supplied sources. An illustrative example must say so.

**Not this type:** A generic package dependency graph has no required requirement or verification column; use [Dependency graph](type-dependency.md) for that. Use [Heatmap](type-heatmap.md) when each cell encodes a value rather than a cited element ID and a typed relationship. Use [UML class](type-uml-class.md) for type structure and inheritance.

A trace is a ruled table of cells, not a graph. Every cell is one `shape()` vertex (paper fill, 2px stroke, `rx=4`) with its three text lines as child `text()` cells, so a cell drags as one unit. There are **no connectors**: the row and the column carry the relationship, exactly as in the original. Do not add `edge()`s between cells to "make it a draw.io diagram".

## Layout conventions

All coordinates below are the original `0 0 1200 720` frame. On a draw.io page the title, eyebrow and subtitle sit on the canvas, so shift every y down by `OY = 80` and make the page `1200 x 800`. `d.title()` draws the eyebrow and title; the subtitle is one extra `d.text(40, 84, 800, 24, ..., role='node-name', size=16, bold=False, color='muted')`.

- One row per requirement, in a stable source order. Four fixed columns: **Source**, **Requirement**, **Satisfied by**, **Verified by**. The latter two headings state the relationship direction without relying on arrow placement.
- Column geometry (box x, width): Source `64, 176`; Requirement `256, 280`; Satisfied by `552, 280`; Verified by `848, 288`. Gutter 16px. Box height 136, row tops at 124, 300, 476 (row pitch 176). All are on the 4px grid.
- Column headings: Geist sans 14px bold, `muted`, baseline 64. The Source heading starts at x=64 (the box edge); the others start at box x + 16 (the text inset). A 2px rule spans `64..1136` at y=88.
- Each source cell prints a source ID and citation. Each requirement cell prints a stable ID and short statement. Each linked cell prints its element ID and short name. Its relationship type is visible in the column heading and in the cell label (`SOURCE`, `DERIVED FROM SRC-nn`, `SATISFIES`, `VERIFIES`).
- Cell text, box-local (inset 16): ID 16px bold at baseline 30; name 16px semibold `ink` at baseline 70; relationship caps 12px bold at baseline 108. The gap cell uses baselines 32 / 74 / 108.
- Keep the three cells on the same horizontal row. Separate rows with a solid neutral rule. Do not draw links across rows or rely on color alone to imply coverage.
- The shipped example separates its three rows with 40px of whitespace between the header rule and the footer rule; with more rows, add a 1px `rule-solid` `d.line()` between rows (`'ink@0.12'` on the dark skin).
- If a relationship is absent in real input, show `No linked element` or `No verification` in its cell. Do not invent a link or turn a missing relationship into an empty box.
- Preserve one focal row at most. Accent may mark a coverage gap or an important requirement, but the text must name the condition.
- Footer: a 1px rule at y=668 (`64..1136`) and a 12px bold `muted` provenance note at baseline 700 (`ILLUSTRATIVE TRACE · ONE OPEN VERIFICATION GAP`).

### Colour roles

| Element | Light | Dark | ddio spec |
|---|---|---|---|
| Source / requirement stroke, header and footer rules | `#bfc0c0` | `rgba(245,245,245,0.12)` | `'rule-solid'` light, `'ink@0.12'` dark |
| Design / test stroke and ID | `link` | `link` | `'link'` |
| Gap stroke, `OPEN GAP` and `NO VERIFICATION` | `accent` | `accent` | `'accent'` |
| Source / requirement ID, headings, relationship caps, footer | `muted` | `muted` | `'muted'` |
| Cell names | `ink` | `ink` | `'ink'` |
| Cell fill | `paper` | `paper` | `'paper'` |

The original's light and dark neutral strokes are not the same role (`rule-solid` light, `rule` dark), so the port picks the spec per skin.

### Cell pattern

```python
OY = 80

def label(d, x, by, w, value, color, size, bold=True, id=None, parent=None):
    """Geist sans text whose SVG baseline sits at by (box-local when parent is set)."""
    h = size + 4
    return d.text(x, by - 0.35 * size - h / 2, w, h, value, role='node-name', color=color,
                  size=size, bold=bold, id=id, parent=parent)

def cell(d, cid, x, y, w, stroke, id_text, id_color, name, rel, rel_color, id_by=30, name_by=70):
    pid = d.shape(cid, x, y + OY, w, 136, fill='paper', stroke=stroke, rx=4, stroke_width=2)
    label(d, 16, id_by, w - 32, id_text, id_color, 16, id=f'{cid}-id', parent=pid)
    label(d, 16, name_by, w - 32, name, 'ink', 16, id=f'{cid}-name', parent=pid)
    label(d, 16, 108, w - 32, rel, rel_color, 12, id=f'{cid}-rel', parent=pid)
    return pid

rule = 'ink@0.12' if d.skin.polarity == 'dark' else 'rule-solid'   # light #bfc0c0 / dark rgba(245,245,245,0.12)

# One row
# y values are original-frame; cell() adds OY
cell(d, 'trace-SRC-01', 64, 124, 176, rule, 'SRC-01', 'muted', 'Review brief §1', 'SOURCE', 'muted')
cell(d, 'trace-REQ-01', 256, 124, 280, rule, 'REQ-01', 'muted', 'Retain decision source', 'DERIVED FROM SRC-01', 'muted')
cell(d, 'trace-DES-01', 552, 124, 280, 'link', 'DES-01', 'link', 'Decision record', 'SATISFIES', 'muted')
cell(d, 'trace-TST-01', 848, 124, 288, 'link', 'TST-01', 'link', 'Source link check', 'VERIFIES', 'muted')

# Missing verification: the single focal cell, named in text
cell(d, 'gap-REQ-03', 848, 476, 288, 'accent', 'OPEN GAP', 'accent', 'No verification linked',
     'NO VERIFICATION', 'accent', id_by=32, name_by=74)
```

All text uses the `node-name` role (Geist sans) with size overrides: the original uses sans throughout, never mono. draw.io has one bold weight, so the 700 IDs and 600 names both render as bold.

### Machine-readable contract

The original wraps each row in `<g data-trace-row="REQ-ID" data-trace-source="source reference">` with `data-trace-kind`, `data-trace-id`, `data-trace-rel`, `data-trace-from`, `data-trace-to` and `data-trace-missing` on each cell, and ships `scripts/verify-requirement-traceability.py` to check them. Each row holds:

- one source and one requirement, each with a unique ID visible in the cell;
- an optional design and test element;
- one `derives` relationship from source to requirement;
- one `satisfies` relationship from design to requirement, or an explicit missing relationship;
- one `verifies` relationship from test to requirement, or an explicit missing relationship.

ddio writes plain `mxCell`s, not `<object>` wrappers, so these attributes have no place in the `.drawio` file, and `check_drawio.py` does not run the trace checks. In the port the contract lives in the script:

| Contract | In the port |
|---|---|
| Row ID and source | one `ROWS` tuple per requirement: `(SRC, citation, REQ, statement, DES, name, TST, name)` |
| Kind and ID | cell id `trace-<ID>`; the printed ID comes from the same tuple, so they cannot disagree |
| `derives` | the requirement cell's `DERIVED FROM <SRC>` caption, built from the row's source ID |
| `satisfies` / `verifies` | column position plus the `SATISFIES` / `VERIFIES` caption |
| Missing relationship | `None` in the tuple draws the `gap-<REQ-ID>` cell (`OPEN GAP` / `No verification linked` / `NO VERIFICATION`) |
| Every endpoint authored in the same drawing | every ID named in a `DERIVED FROM` caption or gap cell must be a `ROWS` entry with its own `trace-<ID>` cell in the same `.drawio` |
| Missing relationship has a target, no source | the `gap-<REQ-ID>` cell id names the requirement it is missing for, and no from-ID is printed |

An ID is not evidence that the relationship is true; the source reference and visible label are still required. When a real trace must be machine-checked, keep the `ROWS` table (or its source file) next to the `.drawio` and verify that, not the drawing.

## Complexity budget

- At most 6 requirement rows, each with one primary design link and one primary verification link in this overview. Split complex many-to-many trace data into an overview and a detail or use a table. Six rows at the 176px pitch need about 1056px of rows; grow the page height, do not shrink the boxes.
- At most one focal row. Do not shrink text to fit more rows.
- `check_drawio.py` counts 0 boxes and 0 connectors for the example, because the cells are `shape()` vertices with child text, not `node()`s. The schematic box budget does not apply; the 6-row budget above does.

## Anti-patterns

- Anonymous boxes, untyped lines, or a design-to-test arrow presented as proof that a test verifies the requirement.
- Connectors between cells added only because draw.io makes them easy. A row-to-row line implies a relationship the trace does not claim.
- A green status that hides a missing test ID or source reference.
- Repeating one test across requirements without checking that it actually verifies each requirement.
- Treating an illustrative specimen as evidence of a real system's compliance.
- Accent on more than the one gap cell. The checker's `focal` WARN fires above 2 accent-outlined vertices.

## What draw.io cannot reproduce

- **Accent eyebrow and 40px title.** The original page header uses an accent eyebrow (tracked 0.14em) and a 40px H1. `d.title()` draws the library's mono `muted` eyebrow and the `title` role at 28px, as in every port. The 20px subtitle is drawn at 16px to fit the 80px title band.
- **Letter-spacing.** The tracked eyebrow renders untracked. The cell text in the original is untracked, so it matches.
- **Weights 600 vs 700.** draw.io has one bold; IDs and names render at the same weight.
- **SVG data attributes.** The `data-trace-*` contract and its verifier have no draw.io equivalent; see the table above.
- **Baseline placement.** Text is placed by its box, so labels converted from SVG baselines may sit a pixel off the original.

## Examples

- `examples/example-requirement-traceability.drawio` — minimal light, illustrative review-brief trace (three rows; REQ-03 has an open verification gap as the single focal); source `examples/src/requirement-traceability.py`
- `examples/example-requirement-traceability-dark.drawio` — the same illustrative trace on the dark skin, built by the same `build(skin)` function

The original's `example-requirement-traceability-full.html` (full editorial page with reading notes) is not ported yet. Build its notes from `d.card()` under the trace.
