# Quadrant

**Best for:** prioritization (Impact × Effort), positioning (Reach × Frequency), portfolio maps, 2×2 decision frames.

The standard quadrant is a chart: the axes are `line()` cells, the items are plain `shape()` / `path()` dots. Nothing connects, so there are no `edge()`s between items. Make each item label a **child** of its dot (`d.text(..., parent=dot_id)`, coordinates relative to the dot box) so dragging a dot in draw.io carries its label with it.

All coordinates below are the original SVG frame (`0 0 1000 500` for the standard quadrant, `0 0 1000 660` for the consultant special). On a draw.io page the title and eyebrow sit on the canvas (`d.title()`), so shift every y down by `OY = 80` and grow the page by 80 (1000 x 580 and 1000 x 740).

## Layout conventions
- 2×2 grid. Axis lines: 1px ink cross through the center: `d.line(120, 250, 880, 250, color='ink@0.45', width=1)` and `d.line(500, 80, 500, 420, color='ink@0.45', width=1)` (the example's values; the rule says ink, and 45% ink is what the shipped example draws).
- **Axis labels: Jobs-minimal.** One single word at each arrow tip — no glyphs baked into the label (no `↑` / `→` / `←` / `↓`), no parentheticals, no "HIGH / LOW" modifiers. `eyebrow` role at 9px regular weight (`role='eyebrow', size=9, bold=False`), uppercase. (The original tracks it 0.18em; draw.io has no letter-spacing.) Flank the arrow tips — never sit labels on top of the axis line. Shorten the arrow enough (~60–80px inside the viewBox edge) to leave breathing room for the labels beyond the tips.
- Never label at the midpoint.
- Items: small labeled dots (`r=4`) positioned in the quadrants: `d.shape(id, cx-4, cy-4, 8, 8, shape='ellipse', fill='ink', stroke='none')` (pass `stroke='none'`; the `shape()` default stroke is `muted`). Labels 8–10px away (the example puts the label's left edge 12px right of the dot centre, baseline `cy+4`, `node-name` 11px weight 400 `muted`); don't let labels cross axis lines.
- Coral on the "do first" item (typically top-right; the shipped example uses top-left DO FIRST, Impact up × Effort right): an r=6 `accent` dot with its label in `ink` at weight 600 (`bold=True`), plus a whole-quadrant tint `accent@0.03` in the `zones` layer behind the axes. Quadrant corner tags are `eyebrow` 9px: the focal one `accent` bold, the rest `muted` regular, inset 20px from the quadrant corner (`x=140` / right edge `x=860`, baselines 104 and 412).
- Limit to ~12 items; cluster or split beyond that.

### draw.io element pattern

```python
OY = 80
def label(d, x, by, w, value, role, color, size, align='left', bold=None, italic=False, id=None,
          parent=None, origin=(0, 0)):
    """Text whose SVG baseline is page y=by. With parent, origin = the parent's page (x, y)."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    bx = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(bx - origin[0], top - origin[1], w, h, value, role=role, color=color, align=align,
                  size=size, bold=bold, italic=italic, id=id, parent=parent)

def disc(d, id, cx, cy, r, fill, box=16):
    """Exact circle centred on (cx, cy) inside a box on the 4px grid (cx, cy multiples of 4)."""
    x0, y0, c = cx - box // 2, cy - box // 2, box / 2
    cid = d.path(id, x0, y0, box, box,
                 [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)], fill=fill)
    return cid, (x0, y0)       # use the RETURNED id as parent (ddio prefixes the slug)

# Candidate item: r=4 dot, child label
did = d.shape('item-og', 356, 376 + OY, 8, 8, shape='ellipse', fill='ink', stroke='none')
label(d, 372, 384 + OY, 96, 'Update OG tags', 'node-name', 'muted', 11, bold=False,
      parent=did, origin=(356, 376 + OY))

# Focal item: r=6 accent dot (a 12x12 ellipse at cx-6 would be off the 4px grid)
fid, org = disc(d, 'item-schematic', 220, 140 + OY, 6, 'accent')
label(d, 232, 144 + OY, 124, 'Schematic skill v4', 'node-name', 'ink', 11, bold=True, parent=fid, origin=org)
```

**4px grid.** The checker grid-tests every top-level vertex. r=4 dots on 4px-multiple centres land on the grid as 8x8 ellipses. r=6 dots do not (`cx-6`), so draw them as `path()` circles in a 16x16 box, and draw any off-grid rect (the example's 380x170 DO FIRST tint) as a `path()` inside the next on-grid box (380x172) so the drawn geometry stays exact. Child text is exempt.

### Legend

Build it by hand, not with `d.legend()` (which puts rectangular 12x8 swatches on the LEGEND line):

- hairline `d.line(40, 456+OY, 960, 456+OY, color='ink@0.10', width=0.8, layer='top')`
- `LEGEND` eyebrow 8px `muted`, baseline 472, x=40
- round keys on the next row: the r=6 accent `disc()` at (52, 488) with "Start tomorrow", an r=4 ink dot at (192, 488) with "Candidate project", both 8.5px `node-name` weight 400 `muted`, baseline 492
- an italic 8.5px `muted` note at x=336 on the same row ("Position is the signal. Colour is reserved for the single action item.")

## Anti-patterns
- Four filled quadrants in different colors — position + label does the work; color noise weakens it.
- Items placed on axis lines (ambiguous quadrant).
- Missing axis names.
- Connecting items with `edge()`s — a quadrant has no flow; connectors would snap to dot perimeters and drift off the plotted position.

## Examples
- `examples/example-quadrant.drawio` — minimal light (content ideas, Impact × Effort, eight items, "Schematic skill v4" focal); source `examples/src/quadrant.py`
- `examples/example-quadrant-dark.drawio` — minimal dark, same `build(skin)` function
- `examples/example-quadrant-consultant.drawio` — consultant special (Workplace 2030, Remote × AI automation); source `examples/src/quadrant-consultant.py`
- `examples/example-quadrant-consultant-dark.drawio` — consultant special dark, derived by role flip (the original ships no dark consultant example)

The original's `example-quadrant-full.html` (full editorial) is not ported yet.

**Note on the shipped standard example.** The original `example-quadrant.html` predates the Jobs-minimal rule above: its axis labels read `HIGH EFFORT →`, `← LOW EFFORT`, `↑ HIGH IMPACT`, `↓ LOW IMPACT` (8px mono, `muted`, set beside the axis ends rather than at arrow tips), and its axes have no arrowheads. The port reproduces the example as drawn. For a new quadrant follow the rule: one word per tip, e.g. `IMPACT` / `EFFORT`, with arrowheads (`d.line(..., arrow=True)` for a single-ended axis).

---

## Consultant special (2×2 scenario matrix)

A **layout variant** of the standard quadrant — same house skin (paper, `title` serif, mono `eyebrow`s, one accent focal). The grammar shifts: axes hold a **range** rather than a measurement; cells hold **named scenarios** rather than positioned items.

**Use when:** you're framing four futures, archetypes, or strategic options across two independent drivers — classic scenario planning, positioning frames, or 2×2 strategy decks (BCG/McKinsey territory). The reader should come away with four named bets, not a point cloud.

**Do not use** for prioritization, density maps, or anything where the *position inside* a cell carries meaning — that's the standard quadrant above.

Here the cells are schematic elements: each is a real vertex (`d.shape(..., rx=6)`) with its corner tag, title and description lines as **child text**, so a cell drags as one piece. The axes are double-ended free edges.

### What makes it the consultant variant

| Move | Standard quadrant | Consultant special |
|---|---|---|
| Axis arrows | single-ended | **double-ended** — `d.edge(None, None, src_point=..., dst_point=..., both=True)` |
| Cell content | small dots with labels | **named scenario + 1–3 line description** |
| Quadrant corner | short tag (e.g. DO FIRST) | **numbered tag + axis combination** (`01 · DIMENSION-A / DIMENSION-B`) |
| Focal accent | coral on one *item* | coral on one *quadrant* — tinted bg + coral stroke + coral corner tag |
| Axes | 1px muted ink | **1.2px ink** (slightly heavier — the axes carry more of the figure) |

Both variants use the same Jobs-minimal axis labels: one word at each arrow tip, no glyphs, no parentheticals. The only axis difference is that the consultant variant uses double-ended arrows instead of single-ended.

Everything else — paper, typography, legend strip, 4px grid, complexity budget — is the house default. Don't invent new colors or fonts for this variant.

### Style tokens (in-house) and ddio calls

- **Paper / bg**: `paper` from `style-guide.md` (the `Diagram` background rect). The original skill's 22×22 dot pattern cannot be drawn in draw.io (see below); note that the shipped consultant example itself omits it ("clean paper background").
- **Axis lines**: `ink`, width 1.2, heads at both ends pointing outward:
  ```python
  d.edge(None, None, src_point=(200, 300+OY), dst_point=(800, 300+OY), both=True, kind='ink', width=1.2, hop=False)
  d.edge(None, None, src_point=(500, 60+OY),  dst_point=(500, 540+OY), both=True, kind='ink', width=1.2, hop=False)
  ```
  `line()` only draws an end arrow, hence `edge()` with free ends.
- **Focal quadrant tint**: `accent @ 0.04` full rect behind the focal cell, in the `zones` layer so it sits under the axes: `d.shape('tint-focal', 500, 80+OY, 400, 220, fill='accent@0.04', stroke='none', layer='zones')`.
- **Focal cell**: accent tint fill (the example uses `accent@0.06`) with `accent` stroke at 1.2px: `d.shape('cell-agents', 560, 120+OY, 300, 160, rx=6, fill='accent@0.06', stroke='accent', stroke_width=1.2)`. Corner tag in `accent`, weight 600 (`bold=True`).
- **Non-focal cells**: `store` treatment (`fill='ink@0.04'`, `stroke='muted@0.28'`, width 1).
- **Cell title**: `node-name` role, 16px, weight 600, `ink` — child text, left edge 16px in, baseline 60px below the cell top.
- **Cell description**: `node-name` role, 11px, weight 400 (`bold=False`), `muted`, 1–3 lines, left-aligned inside the cell; one child text per line, baselines 96 / 112 / 128 below the cell top. Never rely on wrapping.
- **Corner tag**: `eyebrow` role, 8px, uppercase, `muted` (or `accent` on focal) — child text, baseline 24px below the cell top. (The original tracks it 0.18em; draw.io has no letter-spacing.) Format: `NN · DIMENSION-A / DIMENSION-B` — the two axis-dimension words must match the axis labels exactly.
- **Focal bullet**: the original appends an accent `●` to the focal title as a `<tspan>`. An `html=0` label has one colour, so it is a separate child text (9px `accent`) placed just past the title's drawn width (`x = 16 + 104` for "Agent teams" at 16px/600). Re-measure if the title changes.
- **Axis labels**: `eyebrow` role 9px **regular weight** (`bold=False`), uppercase, `ink`. **One word per tip.** No arrow glyphs in the label, no `HIGH / LOW` parentheticals, no multi-line sublabels. The word itself *is* the label. Position labels *beyond* the arrow tips (not on the axis line):
  - Top tip: centred (`align='center'`), baseline ~12px above the arrow tip
  - Bottom tip: centred, baseline ~20px below the arrow tip
  - Left tip: right-aligned (`align='right'`), right edge ~12px left of the arrow tip, box vertically centred on the axis
  - Right tip: left-aligned, left edge ~12px right of the arrow tip, box vertically centred on the axis

### Layout conventions

- Four cells, equal size (240×160 or 280×180 are good defaults; the example uses 300×160), arranged with a 40–60px gap from the axis cross. Keep cell x, y, w, h on the 4px grid.
- Axis cross passes *between* the cells, not through them. (draw.io draws edges under vertices; because the cross runs through the gaps, nothing is hidden.)
- Arrow tips live ~20–40px outside the outermost cell edge; single-word axis labels sit ~12px beyond each tip (see Axis labels above).
- Exactly one focal cell. Picking none makes it a placeholder template; picking two erases the signal.
- Keep the legend strip + horizontal rule at the bottom — same as the standard quadrant. Legend swatches should show both "headline bet" (coral) and "candidate future" (neutral). Build it by hand: rule `d.line(40, 604+OY, 960, 604+OY, color='ink@0.10', width=0.8, layer='top')`, 16×16 `rx=3` swatches at x=40 (accent tint + accent stroke) and x=160 (store), 8.5px `muted` labels at x+24 on baseline 628, and an italic note at x=304. The example has no `LEGEND` eyebrow.

### Anti-patterns (variant-specific)

- Plain white background — the warm paper is load-bearing across the skill; dropping it to "look consultant" turns the diagram generic. (Use the `paper` role; never a literal `#ffffff` page.)
- Sans-serif H1 — keep the `title` role's serif for the page title (`d.title()` does this). The title/diagram contrast is the house signature.
- Unnamed cells ("Scenario 1/2/3/4") in a shipped diagram — OK as a blank template; not OK as a finished artifact.
- Coral on more than one cell — same focal rule as everywhere else in the skill.
- 3×3 or 2×3 grids — those are different diagrams, not this variant.
- Positioning dots *inside* the cells — if position matters, use the standard quadrant.
- Bolded axis labels, arrow glyphs in the text (`↑ DRIVER`), or "HIGH / LOW" parentheticals — all forbidden. Jobs-minimal is non-negotiable on this variant.
- Corner tags that disagree with the axis labels (e.g. axis says `REMOTE / IN-PERSON` but the tag reads `HIGH REMOTE / LOW AI`). Reader parses this as a bug in three seconds.
- Cell text as free page-level text — put the tag, title and description lines inside the cell as children, or the cell drags away from its words.

## What draw.io cannot reproduce

- **Letter-spacing.** Tracked eyebrows (axis labels, corner tags, `LEGEND`, 0.14–0.18em) render untracked.
- **The dot-grid background.** The standard example's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`. draw.io has no pattern fill, and its page grid is editor-only.
- **Axis arrowhead size.** ddio edges use draw.io `block` heads at size 6; the consultant original's axis markers are 9×7, so the heads read slightly smaller.
- **Mixed-colour text runs.** The focal title's accent `●` is a second text cell, not a `<tspan>`; it is positioned by measured width and does not reflow if the title text is edited.
- **Off-grid geometry.** The r=6 dots and the 170px-tall tint are drawn as paths inside on-grid boxes, so their bounding boxes in the editor are a few px larger than the visible shape.
- **Page furniture.** The consultant original's subtitle paragraph and the three editorial cards under the figure are HTML outside the SVG; the port carries only the eyebrow, title and figure.
