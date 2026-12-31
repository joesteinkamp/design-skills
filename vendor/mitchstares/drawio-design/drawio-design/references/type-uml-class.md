# UML Class Diagram

**Best for:** the static structure of an object model — classes, what they own, what they inherit, and what they merely depend on. The distinguishing content is the **operations compartment** and the **typed relationship vocabulary** (the arrowheads carry meaning). ER cannot express either — use this type only when operations or the inheritance/composition vocabulary are the point of the diagram, and `type-er.md` when the story is entities and cardinality.

**Other UML diagrams — route elsewhere.** UML is a family; only the class diagram gets its own grammar here:

| UML diagram | Use instead |
|---|---|
| Sequence | [type-sequence.md](type-sequence.md) |
| State machine | [type-state.md](type-state.md) |
| Component | [type-architecture.md](type-architecture.md) |
| Deployment | [type-architecture.md](type-architecture.md) |
| Activity | [type-swimlane.md](type-swimlane.md) or [type-flowchart.md](type-flowchart.md) |
| Conceptual / domain ER | [type-er.md](type-er.md) |

## Layout conventions

- Each class is a **single top-level rounded rect vertex** (`rx=6`) made a container, divided by full-width hairlines into up to three compartments. Everything inside the box (stereotype, name, hairlines, member lines, the focal header band) is a **child cell** of that vertex, so the class drags as one piece with its relationship edges. Compartment heights follow content — never pad to a uniform height. The shipped example uses a 40px name compartment and `20 × lines + 20` px per member compartment.

  ```python
  cid = d.shape('card', 380, 320, 200, 120, fill='#ffffff' if light else 'paper-2', stroke='ink', rx=6,
                extra={'container': '1', 'collapsible': '0'})
  d.text(0, 13, 200, 14, 'Card', role='node-name', size=12, bold=True, color='ink', align='center',
         parent=cid, id='card-name')
  d.line(0, 40, 200, 40, color='ink@0.22', width=1, id='card-rule0', layer='nodes'); _child(d, 'nodes', cid)
  d.text(16, 51, 168, 12, '- number: String', role='sublabel', size=9, color='ink', parent=cid, id='card-m0-0')
  ```

  `shape()`, `line()` and `path()` take no `parent=`, so `_child()` moves the cell just emitted into the class. `_child()`, `_restyle()`, `rel()`, `mult()`, `end_marker()`, `MARKERS` and `DASH` are private helpers in `examples/src/uml-class.py`, which cannot be imported (the file name has a hyphen). Copy them into your script; `_child()` is only this:

  ```python
  def _child(d, layer, cid):
      d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{cid}"', 1)
  ```

  Child text is placed by its box, not its baseline: a 12px name with an SVG baseline at `y + 24` sits at child `y = 13`; a 9px member line with baseline `top + 20 + 20i` sits at `top + 11 + 20i`.

  1. **Name** — class name in the `node-name` role, 12px, weight 600 (`bold=True`), **centered**. An interface carries an `eyebrow`-role 8px `«interface»` stereotype line above the name (child text at `y = 8`, name moves down to `y = 22`). An abstract class sets the name in *italic* (`italic=True`).
  2. **Attributes** — one line each, `sublabel` role 9px, left-aligned at x=16: `+ name: Type`. Visibility markers: `+` public, `-` private, `#` protected.
  3. **Operations** — one line each, `sublabel` role 9px, left-aligned: `+ method(arg): Return`.
  Omit a compartment entirely when a class has no members in it (an interface with no attributes skips that compartment). The `uml_class()` helper in the example script does all of this from `attrs=` / `ops=` lists.
- Attribute/operation lines are a single combined string, not the two-column field/type layout ER uses — that visual distinction keeps the two types from reading the same.
- Coral (accent) is reserved for the class being implemented or extended (the focal type) — `fill='accent@0.04'`, `stroke='accent'`, a header band `path()` in `'accent@0.10'` with only the top corners rounded, and a header hairline in `'accent@0.40'`; the stereotype is `'accent'`. Use one `path()` for the band, not a rounded rect plus a square strip: two overlapping translucent fills double their opacity at the seam. Its inbound inheritance/realization edges count as **one** additional accent element (treated as a group), for 2 accent elements total per diagram.
- Plain classes: `'#ffffff'` fill in light (`'paper-2'` in dark), `'ink'` stroke, hairlines `'ink@0.22'`.
- Title and eyebrow go on the canvas: `d.title('Payments domain · class diagram', eyebrow='UML class · Diagram Design')`. Shift the figure down 80px and grow the canvas (980×664 becomes 980×744).

## Relationship vocabulary

Show all six in the legend, even the ones not used in the diagram body — the legend is this type's complete grammar reference.

| Relationship | Line | Ending (at the target/owner end) | draw.io style on the edge |
|---|---|---|---|
| Inheritance (`extends`) | solid | large **hollow triangle** | `endArrow=block;endFill=0;endSize=16` |
| Realization (`implements`) | dashed `5 4` | same hollow triangle | `dashed=1;dashPattern=5 4` + the above |
| Composition (owns, cascades) | solid | **filled diamond** at the OWNER end | `startArrow=diamondThin;startFill=1;startSize=18;endArrow=none` |
| Aggregation (has, independent) | solid | **hollow diamond** at the OWNER end | `startArrow=diamondThin;startFill=0;startSize=18;endArrow=none` |
| Association | solid | plain open arrowhead, multiplicity at BOTH ends | `endArrow=open;endSize=9` |
| Dependency (uses) | dashed `4 3` | plain open arrowhead | `dashed=1;dashPattern=4 3;endArrow=open;endSize=9` |

ddio's `edge()` only draws the filled `block` arrow, so the example patches the style of the edge it just wrote (`rel()` / `_restyle()` in `examples/src/uml-class.py`; copy them, with `MARKERS` and `DASH`, as above). Draw the edge from the part/child to the owner/parent for triangles (`src=child`, `dst=parent`, marker at the end) and from the owner to the part for diamonds (`src=owner`, marker at the start):

```python
rel(d, 'realization', card, pm, color='accent', exit=(0.5, 0), entry=(60/360, 1))
rel(d, 'dependency', svc, pm, exit=(1, 0.5), entry=(0, 0.6), label='uses', label_offset=(0, -14))
rel(d, 'composition', order, line, exit=(1, 0.5), entry=(0, 0.5))
rel(d, 'association', order, cust, exit=(0.5, 1), entry=(0.5, 1), points=[(160, 660), (760, 660)])
```

All relationship edges use `width=1`; default (muted) colour except the focal group in `'accent'`.

A native marker takes its edge's stroke colour. Where the ending must differ from the line (the paper/ink realization triangles on the accent lines, the ink composition diamond on a muted line), end the edge bare (`_restyle(d, 'edges', endArrow='none')` or `startArrow='none'`) and add the ending as a **child shape of the edge** with relative geometry, so it moves with the line (`end_marker()` in the example):

```python
end_marker(d, f'{d.slug}-real-card', 'real-card-tri', True, 12, 16, -6, 0, 'triangle', 'paper', 'ink',
           extra={'direction': 'north'})                    # tip on the interface's bottom edge
end_marker(d, f'{d.slug}-comp-lines', 'comp-lines-dia', False, 18, 10, 0, -5, 'rhombus', 'ink', 'none')
```

`at_end=True` puts it at the route end (`x=1`), `False` at the start (`x=-1`); `(dx, dy)` is the shape's top-left offset from that point. The shape's direction is fixed, so use this only on straight end segments whose direction will not change. The legend samples keep the native markers, because their line is already `ink`. Legend samples are the same `rel()` calls with free ends (`src=None, dst=None, src_point=..., dst_point=...`), 28px long, in `'ink'` for the four structural kinds and `'muted'` for association and dependency, each followed by an 8.5px `'muted'` label.

Multiplicities (`1`, `0..*`, `1..*`) sit in the `arrow-label` role at 8px, semibold (`bold=True`), `'ink'`, 10–12px off the box edge, on an opaque paper mask over the line — same convention as ER cardinality labels. `edge()` takes one label, so each multiplicity is a masked text cell **parented to the edge** with relative geometry (`mult()` in the example, the same patch as `_edge_label()` in `er.py`), so it travels with the line when a class is dragged. Mask widths: 12px for `1`, 28px for `1..*` / `0..*` (the checker needs ~20px of text room inside the mask).

## Connector rules

All six SKILL.md §6 connector rules apply in full — orthogonal rounded elbows (ddio edges use `orthogonalEdgeStyle` with `rounded=1;arcSize=16`, i.e. r=8), no diagonals, bridge/hop for unavoidable crossings (`hop=True` on the less important edge), fanned attach points ≥12px apart when several relationships share an edge (pin `exit`/`entry` ports at `L*k/(N+1)`), masked labels with the 6–10px gap (`label_offset`), and ddio's fixed z-order already draws connectors before boxes. Prefer laying classes out so relationships resolve to straight lines or single-elbow routes; give explicit `points` for any route with bends so it does not depend on draw.io's router. A class diagram with every edge bridging is over budget — split by package instead.

## Complexity budget

Max 7 classes, max 8 relationships, max 5 members per compartment (overflow becomes a `sublabel`-role `…` line), max 2 accent elements. Over budget → split by package.

Seven is the ceiling rather than the target. Three compartments per box makes a class diagram dense fast, so treat 4–5 classes as the normal size; the shipped example uses all seven only because it doubles as the legend for the full relationship vocabulary.

## Anti-patterns

- Getters and setters listed as operations — they're noise; show behavior that matters.
- Every attribute and method dumped in — a class diagram is an argument, not a header file.
- Composition and aggregation used interchangeably — the filled diamond means the part dies with the whole. Say so, or use the hollow diamond.
- Association arrows with no multiplicity.
- Drawing a class diagram when there's no inheritance and no operations — that's ER.
- Stereotype guillemets on everything, not just the interfaces/abstracts that need them.
- Boxes padded to equal height.
- Member lines, hairlines or the name as top-level cells — they stop moving with the class when someone drags it in draw.io.
- Using draw.io's built-in UML class shape (`swimlane` + `text` rows): it wraps HTML labels, cannot take the editorial treatments, and exports text as foreignObject.

## What draw.io cannot reproduce

- **Two-colour markers.** draw.io paints a native arrowhead in its edge's stroke colour. The original strokes the realization triangles in `ink` (with a `paper` fill) on accent lines and fills the composition diamond in `ink` on a muted line. The port draws those three endings as child shapes of their edges (see Relationship vocabulary), so the colours match, but the shapes do not turn when a route changes direction at that end; re-orient them by hand (`direction`) if you re-route.
- **Marker fill.** Native hollow markers (`endFill=0` / `startFill=0`, used in the legend) are unfilled rather than filled with `paper`; the line stops at the marker base, so they read the same on a plain paper page.
- **Letter-spacing.** The tracked stereotype (0.08em), `USES` label (0.06em) and legend eyebrow (0.18em) render untracked.
- **Exact multiplicity positions after a re-route.** Multiplicities ride their edge by fraction of its length, not a fixed px distance from the box; a large drag can make them drift.
- **Full editorial variant.** `example-uml-class-full.html` adds HTML summary cards below the figure. They can be built with `d.card()`, but no draw.io port of the full variant exists yet.

## Examples

- `examples/example-uml-class.drawio` — minimal light
- `examples/example-uml-class-dark.drawio` — minimal dark
- `examples/src/uml-class.py` — the generator for both (`cd examples/src && python3 uml-class.py`)

The original HTML examples remain in the source skill: `assets/example-uml-class.html`, `assets/example-uml-class-dark.html` and `assets/example-uml-class-full.html` (full editorial, not yet ported).
