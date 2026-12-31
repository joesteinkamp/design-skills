# Steps

**Best for:** a short, ordered sequence of stages where the order is the claim and each stage needs a number, a compact visual cue, a title, and one brief explanation. Use it for methods, playbooks, onboarding paths, launch checklists, and “how it works” explainers.

Prefer **Timeline** when spacing encodes real elapsed time, **Flowchart** when the route branches, **Swimlane** when ownership and handoffs matter, and **Process** when each stage must expose actors, tools, or input/output payloads. Steps has one rail, no branches, no time scale, and no actor lanes.

---

## 1. Inputs

```yaml
steps:                         # 3..7, left to right
  - number: "01"
    title: "Frame"
    description: ["Define the decision", "and its success signal"]
    icon: file                 # optional; from primitive-icons.md
  - number: "02"
    title: "Research"
    description: ["Gather evidence from", "customers and operators"]
    icon: users
  - number: "03"
    title: "Synthesize"
    description: ["Turn observations into", "one testable direction"]
    icon: search
    focal: true
  - number: "04"
    title: "Decide"
    description: ["Commit the scope and", "name the trade-offs"]
    icon: database
  - number: "05"
    title: "Ship"
    description: ["Release, measure, and", "feed learning forward"]
    icon: container
dark: false
```

Rules:

- `steps` contains 3–7 entries. Fewer than three is a list; more than seven needs grouping or a second diagram.
- Exactly one step is `focal: true`. It is the decision, transformation, or risk the figure exists to emphasize.
- `number` is two digits for fewer than 100 steps (`01`, `02`, …) so the rail scans evenly.
- `description` is one or two short lines, each no longer than 26 characters at the standard ramp. Rewrite rather than shrink. draw.io never wraps (`html=0`, `nowrap`), so the two lines are two separate text cells or one value with an explicit `\n`.
- `icon` is optional and must come from [`primitive-icons.md`](primitive-icons.md). Omit icons from every step if a coherent set is unavailable; never mix line icons, emoji, and brand marks. In draw.io an icon is a `path()` stencil converted from the 24×24 icon markup (see §2, Icon medallion).

---

## 2. Layout grammar

The canonical `doc-wide` frame is `1280×720`. In draw.io the title and eyebrow sit on the canvas (`d.title()`), so every frame `y` below gets `OY = 80` added and the page is `1280×800`. All structural coordinates sit on the 4px grid.

```text
outer_x          = 80
rail_y           = 240          (+OY on the page)
rail_h           = 48
n                = len(steps)
usable_w         = 1280 - 2 * outer_x
stage_w          = min(224, 4 * floor(usable_w / (4 * n)))
content_w        = n * stage_w
start_x          = (1280 - content_w) / 2
stage_x(i)       = start_x + i * stage_w
stage_cx(i)      = stage_x(i) + stage_w / 2
medallion_cy     = rail_y + rail_h / 2
medallion_r      = 36
number_y         = 164          (baseline)
number_rule_y    = 184..220
title_y          = 360          (baseline)
description_y    = 388, 408     (baselines)
legend_rule_y    = 600
legend_y         = 636
```

This yields a 224px stage for 3–5 steps, 184px for 6, and 160px for 7. Keep `stage_w` on the 4px grid, center the combined rail, and preserve at least 24px between description columns. If copy does not fit the narrower six- or seven-stage columns, widen the canvas or rewrite the copy; do not reduce the type ramp.

draw.io places a text cell by its box, not its baseline. For a baseline `by` at font size `fs`, use a box at `y = by - fs` with `h = fs + 4`, centred on `stage_cx(i)` and `snap(text_width(...) + 8)` wide (`child_text()` in `examples/src/steps.py` does this).

### Rail

- One contiguous horizontal rail from `stage_x(0)` to `stage_x(n-1) + stage_w`, built from `n` touching `rect` vertices.
- Each stage owns one `stage_w × 48` segment. Alternate `ink@0.05` and `ink@0.09` fills to make the segmentation visible without introducing a series palette.
- The focal segment uses `accent-tint` with a 1px `accent` top and bottom rule. A rect stroke would also draw the sides, so the rules are two plain `line()` cells on the `nodes` layer, drawn after the segment.
- The rail itself expresses order. Do not add arrows (or `edge()` connectors) between adjacent stages; they duplicate the layout.

```python
for i, s in enumerate(steps):
    x = start_x + i * stage_w
    fill = 'accent-tint' if s.focal else ('ink@0.05' if i % 2 == 0 else 'ink@0.09')
    d.shape(f'rail-{s.id}', x, 240 + OY, stage_w, 48, fill=fill, stroke='none')
    if s.focal:
        d.line(x, 240 + OY, x + stage_w, 240 + OY, color='accent', id=f'rail-{s.id}-top', layer='nodes')
        d.line(x, 288 + OY, x + stage_w, 288 + OY, color='accent', id=f'rail-{s.id}-bottom', layer='nodes')
```

### Number and guide

- Number: `eyebrow` role (Geist Mono), 8px, bold, centered at `stage_cx(i)`. The original's `0.14em` tracking is lost (draw.io has no letter-spacing).
- Guide: 1px vertical `line()` from `y=184` to `y=220` (+OY), `rule-solid`; the focal guide uses `accent`. `rule-solid` resolves to `rgba(191,192,192,0.25)` in the dark skin, which matches the original dark guide.
- The number is `muted` by default and `accent` for the focal step.

### Icon medallion

- Ellipse vertex, centre `(stage_cx(i), 264 + OY)`, radius 36, so the box is `72×72` at `(stage_cx(i) - 36, 228 + OY)`.
- The original draws an opaque `paper` circle first so the rail does not show through, then the outline. In draw.io one vertex does both: `fill='paper'`, 1px stroke. It sits on the `nodes` layer after the rail segments and focal rules, so it covers them.
- Default outline and icon use `ink`; focal outline and icon use `accent`. The focal tint is a full-size child ellipse `fill='accent-tint', stroke='none'` over the parent's paper fill (a cell has only one fill, and a translucent tint alone would let the rail through). The parent's stroke still shows through the tint.
- Place one 24×24 icon at `(stage_cx(i)-12, 252 + OY)` as a `path()` stencil, `fill='none'`, `stroke_width=1.5`. `svg_to_cmds()` in `examples/src/high-level.py` converts SVG path data (relative commands, arcs) to ddio commands; `steps.py` loads it with `importlib`.
- Make the icon, number, title and description lines children of the medallion (`text(..., parent=mid)` with coordinates relative to the medallion box, or `adopt()` from high-level.py for paths). The stage then drags as one unit. Lines (`line()`) are edges and stay top-level.

```python
mid = d.shape(f'med-{s.id}', cx - 36, 228 + OY, 72, 72, shape='ellipse', fill='paper',
              stroke='accent' if s.focal else 'ink')
if s.focal:
    tid = d.shape(f'med-{s.id}-tint', 0, 0, 72, 72, shape='ellipse', fill='accent-tint', stroke='none')
    adopt(d, tid, mid, 0, 0)
cmds = [c for p in ICONS[s.icon] for c in svg_to_cmds(p)]
icid = d.path(f'ico-{s.id}', cx - 12, 252 + OY, 24, 24, cmds, fill='none',
              stroke='accent' if s.focal else 'ink', stroke_width=1.5)
adopt(d, icid, mid, cx - 36, 228 + OY)
```

### Copy block

- Title: `node-name` role, 12px, bold, centered at baseline `y=360` (+OY).
- Description: `sublabel` role (Geist Mono), 9px, centered, at most two lines at baselines `y=388` and `y=408` (+OY).
- Titles use `ink`; descriptions use `muted`. The focal title may use `accent`; the description remains `muted`.

---

## 3. Focal and color rules

One step is focal. Treat its number, guide, rail segment, medallion outline/icon, and title as one visual unit. All remaining steps stay neutral.

Do not assign a different hue to every step. The familiar five-color infographic treatment turns sequence into a legend-reading task and conflicts with the global 1–2 accent rule. If stages genuinely encode categories rather than order, use a chart or another type whose color carries data. Never pass the series palette to Steps.

---

## 4. Legend

Use a bottom strip only when the focal state needs explanation. The canonical examples show:

- neutral outlined medallion — `Stage`
- accent outlined medallion — `Focal stage`
- italic note — `Equal spacing shows order, not elapsed time.`

`d.legend()` only draws box and arrow swatches, so the strip is built by hand at the original coordinates: a `line()` hairline at `y=600` (`ink@0.10`, width 0.8), the `LEGEND` eyebrow (8px, muted) at baseline 620, 16px ellipse swatches centred at `(52, 640)` and `(148, 640)` (`paper`/`ink` and `accent-tint`/`accent`), and 8.5px Geist labels at x=68, 164 and 284 (the note italic). Add OY to every y.

If the title or subtitle already names the focal stage and the distinction is obvious, remove the legend.

---

## 5. Reproducibility checklist

1. Step count is 3–7 and exactly one entry is focal.
2. Step origins, segment widths, medallion centers, and copy anchors derive from §2.
3. The rail is contiguous; there are no gaps, arrowheads, connectors or diagonal lines.
4. Every medallion has an opaque `paper` fill under its outline (and the focal tint is a child over it).
5. Every step either has one icon from `primitive-icons.md` or all icons are omitted.
6. Titles stay at 12px and descriptions at 9px; long copy is rewritten, not shrunk.
7. The focal step is the only accent-bearing stage.
8. `check_drawio.py <file> --profile default` prints `OK` for both skins.

---

## 6. Structural bindings (replaces `verify-steps.py`)

The original skill ships `verify-steps.py`, which reads `data-role` / `data-step` / `data-index` / `data-focal` attributes on the SVG. draw.io cells have no data attributes and this skill has no Steps verifier, so the bindings live in the cell ids and the build code:

- **Ids.** Each stage `s` has `rail-{s}`, `med-{s}`, `num-{s}`, `guide-{s}`, `title-{s}`, `desc-{s}-0/1` (all prefixed with the page slug), and `ico-{s}` when icons are used. Only the focal stage has `rail-{s}-top`, `rail-{s}-bottom` and `med-{s}-tint`.
- **Geometry.** Rails share `y`, width and height and touch end to end (`stage_x(i+1) = stage_x(i) + stage_w`). Medallions are centered on their segment with one shared radius; numbers are centered on the same `stage_cx(i)` and print the two-digit index. Every cell stays inside the page.
- **Paint and type.** Colours are role specs only (`ink`, `muted`, `accent`, `accent-tint`, `rule-solid`, `paper`, `ink@0.05/0.09/0.10`); the checker flags anything else. Rails fill with ink above zero alpha; medallion outlines and numbers use full-strength `ink`/`muted`/`accent`. Numbers are at least 8px, mono, centred. Strokes are at most 4 wide (1px outlines, 1.5px icons).
- **Paper.** The locked full-page paper rect (`Diagram(background=True)`) is the first cell, `#f5f5f5` light and `#2d3142` dark.

A minimal three-stage figure, second stage focal (no icons):

```python
from ddio import Diagram
OY = 80
STEPS = [('plan', '01', False), ('build', '02', True), ('ship', '03', False)]
d = Diagram('steps-min', 1280, 800, skin='light', profile='default')
d.title('Plan, build, ship', eyebrow='Steps · Diagram Design')
for i, (sid, num, focal) in enumerate(STEPS):           # rail first, so medallions cover it
    x = 304 + 224 * i
    d.shape(f'rail-{sid}', x, 240 + OY, 224, 48, fill='accent-tint' if focal else 'ink@0.05', stroke='none')
    if focal:
        d.line(x, 240 + OY, x + 224, 240 + OY, color='accent', id=f'rail-{sid}-top', layer='nodes')
        d.line(x, 288 + OY, x + 224, 288 + OY, color='accent', id=f'rail-{sid}-bottom', layer='nodes')
for i, (sid, num, focal) in enumerate(STEPS):
    cx = 416 + 224 * i
    d.shape(f'med-{sid}', cx - 36, 228 + OY, 72, 72, shape='ellipse', fill='paper',
            stroke='accent' if focal else 'ink')
    d.text(cx - 16, 156 + OY, 32, 12, num, role='eyebrow', size=8, bold=True,
           color='accent' if focal else 'muted', align='center', id=f'num-{sid}')
d.save('steps-min.drawio')
```

(`examples/src/steps.py` is the complete, checked version, including the focal tint child, icons and copy.)

---

## 7. Anti-patterns

- Rainbow stage bands with no categorical meaning.
- Using Steps for dated events, branching decisions, actor handoffs, or feedback loops.
- Paragraphs under each stage; two short lines is the ceiling.
- A different icon style per stage, emoji mixed with line icons, or icons that repeat the title without adding recognition.
- Arrowheads (or `edge()` connectors) between every adjacent segment. The left-to-right rail already says “next.”

---

## What draw.io cannot reproduce

- **Letter-spacing.** The number labels (0.14em), the `LEGEND` eyebrow (0.18em) and the page eyebrow render untracked.
- **Round line caps on icons.** Stencil paths have flat caps, so the Tabler icons' round caps and joins are slightly squarer at 1.5px. Not visible at 1×.
- **The dot-grid background.** The original's 22px dot pattern at 55% is dropped (as in every port); the page is flat `paper`.
- **Accessible SVG contract.** `<title>`/`<desc>` and `aria-hidden` have no draw.io equivalent; the page title cell carries the name.
- **Guides do not drag with the stage.** The guide rule and focal rail rules are `line()` edges, which cannot be children of the medallion vertex; everything else in a stage moves with its medallion.

## Examples

- `examples/example-steps.drawio` — minimal light (five stages, “From question to shipped decision”, Synthesize focal); source `examples/src/steps.py`
- `examples/example-steps-dark.drawio` — minimal dark, built by the same `build(skin)` function

The original's `example-steps-full.html` (full editorial) is not ported yet.
