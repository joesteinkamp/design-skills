# ddio library reference

`scripts/ddio.py` builds `.drawio` files in the Diagram Design style from Python. It reads colours, fonts and sizes from the active profile, so the same code draws the default skin, a dark skin, or a client profile.

The API below is frozen. If a diagram needs something the library cannot do, build it from `shape()`, `path()`, `text()` and `line()` in the example script, and note the gap.

```python
import sys; sys.path.insert(0, '<skill-dir>/scripts')
from ddio import Diagram, text_width, snap
d = Diagram('slug', 960, 600, skin='light', profile=None)
```

## Diagram(slug, width, height, skin='light', profile=None, background=True, page_name=None)

- `slug` is the page id and the prefix of every cell id. Use the file stem, with `-dark` for the dark variant.
- `width` and `height` are the canvas (the size preset viewBox, for example 960x600 doc-inline). Every exported image keeps this size, because a locked paper rect fills the page.
- `skin` reads the light or dark column of the style guide. A white fill in a node treatment becomes `paper-2` in dark.
- `profile` is a profile slug. `None` resolves the project `.diagram-design` marker, then the skill's own default style guide. Examples in this repo pass `profile='default'`.

## Colour specs

Every `fill`, `stroke`, `color` and `kind` argument takes a colour spec:

| Spec | Meaning |
|---|---|
| `'ink'`, `'muted'`, `'soft'`, `'accent'`, `'link'`, `'paper'`, `'paper-2'`, `'rule'`, `'rule-solid'`, `'accent-tint'`, `'ink-strong'`, `'series-1'`..`'series-5'` (if the guide has them) | A role from the style guide |
| `'ink@0.10'` | A role at an opacity. Fills and strokes become `fillOpacity` or `strokeOpacity`. Text colours are composited over paper, because text is never translucent. |
| `'#ffffff'` | A literal colour. Avoid: the checker flags colours outside the profile. |
| `'none'` / `None` | No paint |

Series colours: since 0.2 the guide's series palette is parsed, so pass `'series-1'` to `'series-5'` like any role, and the dark value is picked automatically.

## Methods

### title(text, eyebrow=None, x=40, y=24)
Page title in the `title` role (Instrument Serif by default), with an optional mono eyebrow above it (`'Architecture · Diagram Design'`). The original HTML puts these outside the SVG. A draw.io page holds them on the canvas, so leave about 80px at the top.

### node(id, x, y, w, h, name, sub=None, kind='backend', tag=None, fill=None, stroke=None, dashed=None, name_color=None, sub_color=None, shape='rect', rx=6, align='center') -> id
A component box. The name uses `node-name`, and each sublabel line uses `sublabel`. Sublabels and the tag are child cells, so they move with the box.
- `kind` is a node treatment: `focal`, `backend`, `store`, `external`, `input`, `optional`, `security`.
- `sub` is a string or a list of lines.
- `tag` is a short type tag drawn top left (`'API'`).
- `shape` is `rect`, `ellipse`, `rhombus`, `hexagon`, `cylinder`, `parallelogram` or `doubleEllipse`.
- `fill`, `stroke` and `dashed` override the treatment.

### edge(src, dst, label=None, points=(), exit=None, entry=None, kind='default', dashed=False, both=False, arrow=True, label_pos=0.0, label_offset=(0, -12), id=None, hop=True, width=1.2, src_point=None, dst_point=None, curved=False) -> id
A connected orthogonal edge with rounded bends.
- `points` are explicit bend points in page coordinates. Give them so routes are exact and don't depend on draw.io's router.
- `exit` and `entry` are ports, `(fx, fy)` from 0 to 1. Fan them whenever two edges share a box edge (`L*k/(N+1)`).
- `kind` is `'default'` (muted), `'accent'`, `'link'`, or any colour spec.
- `dashed=True` gives `5 4`, or pass a pattern such as `'4 3'`.
- `label` is mono caps by default (the guide's `arrow-label` role) on a paper mask. `label_pos` runs from -1 to 1 along the edge, and `label_offset` moves the label off the stroke (keep a 6-10px gap).
- `src_point` / `dst_point` with `src=None` / `dst=None` make free ends, for sequence messages and legend samples.
- `hop` draws an arc where this edge crosses another. Set `hop=False` on the more important edge.
- `curved=True` only for loop and annotation leaders.

### line(x1, y1, x2, y2, color='rule-solid', width=1, dashed=None, arrow=False, id=None, layer='zones')
Plain line: axes, gridlines, baselines, lifelines, separators.

### shape(id, x, y, w, h, shape='rect', fill='ink@0.05', stroke='muted', dashed=None, rx=0, value='', role='node-name', color='ink', stroke_width=1, extra=None, layer='nodes') -> id
Any built-in draw.io shape: `rect`, `ellipse`, `rhombus`, `triangle`, `hexagon`, `cylinder3`, `process`, `step`, `document`, `mxgraph.*`. Use it for chart marks, activation bars, dots and cells. `extra` is a dict of extra style keys (for example `{'rotation': '45'}` or `{'direction': 'south'}`).

### path(id, x, y, w, h, cmds, fill='accent@0.30', stroke='none', stroke_width=1, layer='nodes') -> id
A custom vector shape (ribbon, area, wedge, arc, polygon) from SVG-like commands in local coordinates (0..w, 0..h): `('M',x,y)`, `('L',x,y)`, `('Q',x1,y1,x,y)`, `('C',x1,y1,x2,y2,x,y)`, `('A',rx,ry,rot,large,sweep,x,y)`, `('Z',)`. It exports as a real `<path>`. Keep `w` and `h` equal to the drawn extent, because the stencil scales to its box.

### text(x, y, w, h, value, role='sublabel', color='muted', align='left', valign='middle', size=None, bold=None, italic=False, upper=False, id=None, parent=None, mask=False) -> id
Free text. `role` sets family, size and weight. `mask=True` puts a paper background behind the text, for labels on lines and zone borders. Break lines with `\n`. Never rely on wrapping.

### zone(id, x, y, w, h, label=None, fill='ink@0.02', stroke='ink@0.10', dashed=False, rx=8, label_color='soft') -> id
Grouping container drawn behind edges and nodes, with an uppercase eyebrow label on a paper mask across the top border.

### band(id, x, y, w, h, label=None, fill='ink@0.03', stroke='ink@0.10', header=24) -> id
Full-width administrative band (architecture containment).

### legend(items, y=None, x=40, gap=24)
Horizontal legend strip with a hairline and a `LEGEND` eyebrow. `items` is `[(swatch, text)]`, where swatch is a node kind or `'arrow'`, `'arrow-accent'`, `'arrow-link'` or `'arrow-dashed'`. Custom swatches (ribbons, dots) go in by hand with `shape()` and `text()` at the same y.

### card(id, x, y, w, h, heading, body_lines=(), dot='accent') -> id
Summary card for the full-editorial variant.

### save(path)
Writes uncompressed XML. Z-order is fixed: zones, then edges, then nodes, then top (titles, legend, free text).

## Helpers

- `text_width(text, size, mono=False)` is the width budget (0.60em sans, 0.62em mono, wide characters 1em). Use it to size boxes and masks.
- `snap(v)` rounds up to the 4px grid.

## draw.io facts that shape the port

- There is no letter-spacing. Tracked caps render untracked, so size masks without tracking.
- `html=1` or `whiteSpace=wrap` labels export as images or foreignObject. The library always writes `html=0` and `nowrap`.
- Opacity works on fills and strokes (`fillOpacity`, `strokeOpacity`), so the default skin's rgba tints carry over.
- A text cell is placed by its box: `y` is the top of the box, not the baseline. To match an SVG baseline at `by` with font size `fs`, use `y = by - fs` and `h ≈ fs + 4`, or centre in a known box.
- Arrowheads are draw.io `block` markers at size 6. They are close to the original 8x6 polygons.

## Additions in 0.2 (from the port's gap reports)

All are optional keyword arguments. Calls written for 0.1 behave the same, except that tag chips now size to the text plus 12px and translucent text keeps its role colour with `textOpacity`.

| Where | New arguments | Use |
|---|---|---|
| Colour specs | `'series-1'`..`'series-5'` | The style guide's series palette is now parsed for both skins and accepted by the checker. Don't pass series hex literals any more. |
| Text colours | `'ink@0.40'` etc. | Written as the role hex plus `textOpacity`, which the checker accepts. |
| `title()` | `size=`, `subtitle=` | Larger H1 (for example 32), and a 14px muted subtitle line |
| `text()` | `rotation=`, `extra=`, `mask='paper-2'` | Rotated axis titles; any style keys; a mask in another role |
| `label(cx, baseline, value, role=, color=, size=, align=, w=)` | new | Places text by its SVG baseline, for faithful ports |
| `node()` | `stroke_width=`, `tag_color=`, `name_top=`, `pad=`, `sub_gap=`, `extra=`, `live=True` | Focal boxes at 1.2-1.4; tag colour; pin the name to a top band; text inset; name-to-sublabel gap; any style keys; an 8px dot in the profile's `live` role in the top-right corner |
| `edge()` | `label_color=`, `label_upper=`, `label_size=`, `end='open'/'block'/'none'`, `start_end=`, `rounded=False`, `straight=True`, `exit_d=(dx,dy)`, `entry_d=(dx,dy)`, `extra=` | Labels coloured like their stroke; case-sensitive labels; open async arrowheads; sharp git-graph elbows; connected straight edges (fishbone bones, checked as exempt from the orthogonal rule); ports offset in px |
| `zone()` | `stroke_width=`, `label_at='border'/'inside'/'center'` | Eyebrow inside the top-left corner (containment, deployment) or centred |
| `shape()` | `parent=`, `size=`, `mark=True` | Child shapes that drag with their node (coordinates relative to the parent); label font size; data marks exempt from the 4px grid |
| `path()` | `parent=`, `dashed=`, `mark=True`, `extra=` | Same, for stencil shapes |
| `line()` | `extra=` | Any style keys |
| `legend()` | `title=`, dict swatches `{'fill','stroke','dashed','shape','w','h','rx'}`, `'line'`, `'line-dashed'` | Custom heading such as `'TYPE KEY'`; custom swatches; plain line samples |

Checker changes: data marks (`ddMark=1`), legend cells and tag chips are left out of the focal count, the box count and the grid rule. A box whose name sits in child text counts as a box. An edge whose `source` or `target` id does not exist fails. Cells wrapped in `<object>` (custom properties) are read.

Many examples were written against 0.1 and patch styles by hand where 0.2 now has an argument. Those patches still work. Prefer the arguments in new diagrams.

## Profiles and previews (0.2)

- `DDIO_PROFILE=<slug>` in the environment overrides the `profile` argument of every `Diagram`. The example runner sets it: `python3 <skill-dir>/examples/src/<type>.py --profile <slug> --out <dir> [--skin light|dark|both]`. The runner refuses `--profile` without `--out`, so the shipped default examples are never overwritten.
- With `Font source: web` in the guide, text cells for families named in its Google Fonts link get draw.io's `fontSource` key. SVG exports then carry an `@import` of the stylesheet. PNG and PDF exports from the CLI use installed fonts only.
- `scripts/check_profile.py` and `scripts/brand_sheet.py`: see SKILL.md §0.
