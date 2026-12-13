# SBGN

**Best for:** a biological process as a bipartite species/process graph — carotenoid cleavage, a signalling cascade, a metabolic map — where each reaction is a process node, each molecule is a species node, and every arc has a role (consumption, production, reversible, modulation). Use when the reader must see *what is consumed, what is produced, and inside which compartment*.

**Not this type:**

- Boxes and arrows of a runtime system → **Architecture** (`type-architecture.md`). Architecture has no species/process bipartition and no role-typed arcs.
- Decision logic with branches → **Flowchart** (`type-flowchart.md`).
- Containment without reactions → **Nested** (`type-nested.md`). Nested shows scope; it does not host process nodes or consumption/production.
- A quantity splitting across stages → **Sankey** (`type-sankey.md`). Sankey conserves width, not stoichiometry.

Authoring-only: the model arrives as text in the prompt. This type does not import SBML or SBGN-ML.

In draw.io every glyph is a real vertex and every arc is a connected orthogonal edge (`source`/`target` set), so dragging a species or a process in draw.io drags its arcs with it.

## Layout conventions

- **Bipartite.** Every reaction is a **process** glyph (a 32×32 square). Every molecule is a **macromolecule** (a rounded rectangle). Never attach two species directly; never attach two processes directly. Every `edge()` call has one species id and one process id.
- **Compartment first.** Draw the enclosing compartment (cytosol, chloroplast, nucleus) as a `zone()` before arrows and nodes (the zones layer always paints first). One compartment in the canonical budget. Label it on a paper mask on the top edge. The original puts the mask just inside the top border (y + 4), not straddling it. ddio 0.2's `zone(label=..., label_at='inside')` puts the eyebrow at that spot (x + 16, y + 4), but at the eyebrow role's 8px; for the original's 7px, draw it with `text(..., mask=True)` as below.
- **Primary flow left → right:** substrates, then processes, then products. Fan-in to a shared product uses a dedicated vertical trunk; do not stack two productions on one y.
- **Orthogonal connectors** with `r=8` elbows (`edge()` writes `rounded=1;arcSize=16`, which is r=8). Consumption and production take the filled arrow marker (`block`, size 6). A reversible pair is two-headed (`both=True`). Modulation takes the open-circle marker (see Modulation below).
- **Exact routes.** Give every bent arc its `exit`/`entry` ports and its bend `points`, copied from the SVG path data (plus the title offset). Do not leave routing to draw.io's router: it will re-route around glyphs and the trunks will drift.
- **1 coral focal:** the species or process the figure exists to show, at most two accent elements in all. In the worked fixture that is beta-carotene and its cleavage process v1; every arc stays in ink (`muted`).
- **House style, SBGN shapes.** Monochrome ink/muted, one accent. Keep SBGN's shape semantics (square process, rounded macromolecule, empty-set source/sink, circle-headed modulation) rather than colour-coding roles.
- **Title on canvas.** `d.title('Beta-carotene splits in two', eyebrow='SBGN · process description')`, shift the whole map down 80px and grow the canvas from 1000×600 to 1000×680.

### Glyphs (PD subset)

| Kind | Shape | ddio |
|---|---|---|
| Macromolecule | Rounded rect, `rx=16`, 144×64 (or 160×64) | `node(id, x, y, 144, 64, name, sub=id, kind=None, fill=…, stroke=…, rx=16)` |
| Process | Square 32×32, `rx=2` | `shape(id, x, y, 32, 32, fill='paper', stroke='ink', rx=2, value=id, role='eyebrow', color='ink', size=8, extra={'fontStyle': '0'})` |
| Compartment | Zone rect, `rx=8`, paper-mask label | `zone(id, x, y, w, h, fill='ink@0.02', stroke='ink@0.20')` + `text(..., role='eyebrow', size=7, color='soft', mask=True)` |
| Source / sink | Empty-set: circle r=12 plus a diagonal | one `path()` vertex (circle + diagonal), see below |
| Consumption | Filled arrow, species → process | `edge(species, process)` |
| Production | Filled arrow, process → species | `edge(process, species)` |
| Reversible | Two-headed, species ↔ process | `edge(species, process, both=True)` |
| Modulation | Open-circle head, species → process | `edge(species, process, end='oval', entry_d=…, extra={'endFill': '0', 'endSize': '8'})` |

Fills and strokes by role:

| Glyph | Fill | Stroke | Label colour |
|---|---|---|---|
| Focal macromolecule | `'accent@0.08'` | `'accent'` | name `ink`, sub `muted` |
| Substrate macromolecule | `'ink@0.05'` | `'muted'` | name `ink`, sub `muted` |
| Product macromolecule | `'#ffffff'` light / `'ink@0.04'` dark | `'ink'` | name `ink`, sub `muted` |
| Process | `'paper'` | `'ink'` (focal: `'accent'`) | same as stroke |
| Compartment | `'ink@0.02'` | `'ink@0.20'`, 0.8px | `soft` |
| Arc | — | `'muted'`, 1.2px | — |

```python
OY = 80
d = Diagram('sbgn', 1000, 600 + OY, skin=skin, profile='default')
d.title('Beta-carotene splits in two', eyebrow='SBGN · process description')

# Compartment
d.zone('cyt', 40, 24 + OY, 920, 552, fill='ink@0.02', stroke='ink@0.20')
d.text(56, 28 + OY, 64, 12, 'CYTOSOL', role='eyebrow', size=7, color='soft',
       align='center', mask=True, id='cyt-label')

# Macromolecule (the name is the node label, the mono id is the sublabel child cell)
d.node('bcar', 80, 80 + OY, 144, 64, 'B-carotene', sub='bcar', kind=None,
       fill='accent@0.08', stroke='accent', rx=16)

# Process
d.shape('v1', 280, 96 + OY, 32, 32, fill='paper', stroke='accent', rx=2, value='v1',
        role='eyebrow', color='accent', size=8, extra={'fontStyle': '0'})

# Consumption / production (ids carry the diagram slug prefix)
S = d.slug + '-'
d.edge(S + 'bcar', S + 'v1', exit=(1, 0.5), entry=(0, 0.5), hop=False, id='consumption-bcar-v1')
d.edge(S + 'v1', S + 'b10', exit=(1, 0.5), entry=(0, 0.5), hop=False, id='production-v1-b10')
# a bent production: SVG "M 296,96 V 64 Q … H 864 Q … V 80"
d.edge(S + 'v1', S + 'bio', exit=(0.5, 0), entry=(0.5, 0),
       points=[(296, 56 + OY), (872, 56 + OY)], hop=False, id='production-v1-bio')
```

Name the edge ids `consumption-…` / `production-…` / `modulation-…` so the arc role survives in the file: draw.io has no `data-kind` attribute, and the cell id is the only machine-readable place left for it. Ports on a 144-wide macromolecule are fractions: an arc that lands at x = 824 on a box at x = 800 uses `entry=(24 / 144, 1)`.

**Source / sink (empty set).** One `path()` vertex holding the circle and the diagonal, so edges can connect to it and it drags as one glyph:

```python
sink = d.path('sink', x, y, 28, 28,
              [('M', 2, 14), ('A', 12, 12, 0, 1, 1, 26, 14), ('A', 12, 12, 0, 1, 1, 2, 14), ('Z',),
               ('M', 0, 28), ('L', 28, 0)], fill='paper', stroke='ink')
d.edge(S + 'v9', sink, exit=(0, 0.5), entry=(1, 0.5), hop=False)
```

The edge stops on the 28×28 box edge, 2px short of the r=12 circle.

**Modulation.** ddio 0.2's `edge(end=...)` writes the value as draw.io's `endArrow`, so pass `end='oval'`. Only `'open'` gets a hollow fill automatically, so set `endFill=0` and the 8px size with `extra=`, and pull the end point off the box with `entry_d=`:

```python
d.edge(S + 'enz', S + 'v1', exit=(1, 0.5), entry=(0.5, 0), points=[(296, 52 + OY)],
       hop=False, id='modulation-enz-v1', end='oval', extra={'endFill': '0', 'endSize': '8'},
       entry_d=(0, -4))   # top entry; use (-4, 0) / (4, 0) or (0, 4) on other sides
```

draw.io centres the `oval` marker on the edge's end point, and the process square (nodes layer, above edges) then hides the inner half of the circle. Pulling the end point 4px off the box (half the 8px marker) with `entryDx`/`entryDy` leaves a full hollow circle tangent to the box, close to the SVG's r=3.5 marker. The shipped example has no modulation arc; this recipe was render-checked separately at scale 3.

**Machine-readable contract.** The original ships `scripts/verify-sbgn.py`, which checks the `data-*` attributes of the SVG. There is no draw.io equivalent here. Keep the contract by construction instead: species, processes and the compartment carry stable cell ids (`<slug>-bcar`, `<slug>-v1`, `<slug>-cyt`); every arc is a connected edge with `source` and `target`, one species and one process; every arc's id names its role. `check_drawio.py` still checks the grid, palette, text and budget. The rules the verifier enforced still apply when you author:

- No duplicate ids, no unresolved endpoints (an edge with a missing `source`/`target` is a free line, not an arc).
- Each arc starts on its source glyph's edge and ends on its target glyph's edge (`exit`/`entry` ports, never free `src_point`/`dst_point` on a map arc).
- An arc touches no other glyph and meets its own glyphs only at its two ends.
- No arc is hidden (no `opacity=0`, no `strokeColor=none`).
- Every macromolecule sits inside the compartment's rect.
- Place glyphs with `x`, `y`, `w`, `h` only; no rotation.
- Legend samples are plain cells on the top layer, clear of every glyph, and are not map arcs (give them ids that start with `legend-`).
- Arcs never cross, touch, stack, or end on one another; two arcs may share only a port on a glyph's edge. Route around first, and where the layout forces a single crossing, bridge it with a hop (see [type-architecture.md](type-architecture.md)). The shipped map has one, where v3's product route hops v4's.

**Hops in draw.io.** draw.io draws the jump on the edge that has `jumpStyle=arc`, over edges that come *before* it in z-order. So pass `hop=False` on every arc except the one that should carry the bridge, and emit that arc after the arc it crosses. In the example, `v4 → bio` (the vertical trunk at x = 824) is written before `v3 → ohbio` (`hop=True`), so the bridge sits on v3's horizontal run, as in the original. Leaving `hop=True` on everything risks jumps at port joins.

### Legend

Build the legend by hand. ddio 0.2's `legend()` takes dict swatches (`{'fill','stroke','w','h','rx'}`) that can draw these keys, but it places keys by a fixed gap at its own text size and has no swatch stroke width (the compartment key is 0.8px), so the strip below keeps the original coordinates. Keep the original coordinates: hairline at y = 512, `LEGEND` eyebrow below it, then macromolecule swatch (28×16, `rx=6`, `'ink@0.05'`/`'muted'`), process swatch (12×12, `rx=2`, `'paper'`/`'ink'`), a 28px free-ended `edge()` for consumption/production, and a compartment swatch (28×16, `rx=4`, `'ink@0.02'`/`'ink@0.20'`, 0.8px), each with 8.5px sans `muted` text. Swatches are 16px tall, not the original 14, because top-level vertices must sit on the 4px grid. Add a modulation sample only when the map has a modulation arc.

## Budget

≤7 macromolecules, ≤6 processes, ≤1 compartment, ≤2 source/sink glyphs, ≤16 arcs, 2 accent elements. This ceiling replaces the 9 nodes and 12 arrows rows for SBGN only (see the SBGN row in [layout-budget.md](layout-budget.md)); the other universal rows still apply. That ceiling is the Bruno_JExpBot2016 fixture: seven carotenoid species, six cleavage reactions, one cytosol. More species → split the map (overview of the pools, then one cleavage family).

`check_drawio.py` applies the general budget, so a full map prints `WARN budget 13 labelled boxes` and `WARN budget 16 connectors`. Those warnings are expected for SBGN up to the ceiling above (the processes count as labelled boxes in draw.io, because their id label sits on the vertex).

## Anti-patterns

- A species–species arrow with no process node — that is a flowchart, and it hides the reaction.
- A database or architecture box used as a macromolecule (`node(..., kind='store', shape='cylinder')` and the like).
- Colour as the only distinction between consumption and modulation — the markers must differ, because greyscale still has to tell them apart.
- Importing SBML or SBGN-ML in this skill — author from the prompt; an extractor is a later, separate surface.
- Flattening the compartment into a caption (`all of this is cytosol`) — the compartment is a glyph (a `zone()`).
- Leaving arcs unconnected (free `src_point`/`dst_point`) or without bend points. The first breaks dragging; the second hands the route to draw.io's router.

## What draw.io cannot reproduce

- **Letter-spacing.** The tracked `CYTOSOL` and `LEGEND` eyebrows render untracked.
- **The open-circle modulation marker** is draw.io's `oval` (`end='oval'` plus `endFill=0` through `extra=`). draw.io's oval is centred on the end point, so the end point must be pulled 4px off the glyph, and it is hollow (transparent), not paper-filled like the SVG marker; on a plain paper page the two look the same.
- **The dotted paper background** (`url(#dots)`) is not drawn: it would be one cell per dot. The page is plain paper.
- **`data-*` attributes and `verify-sbgn.py`.** The machine-readable contract lives in cell ids and edge `source`/`target` instead, and nothing re-checks the topology automatically.
- **14px legend swatches** become 16px to stay on the 4px grid.
- **The full editorial variant** (`example-sbgn-full.html`) is not ported yet.

## Examples

- `examples/example-sbgn.drawio` — Bruno carotenoid cleavage, minimal light
- `examples/example-sbgn-dark.drawio` — identical ids, topology and coordinates, dark
- `examples/src/sbgn.py` — the generator for both (`cd examples/src && python3 sbgn.py`)

The original HTML examples remain in the source skill: `assets/example-sbgn.html`, `assets/example-sbgn-dark.html` and `assets/example-sbgn-full.html` (full editorial, not yet ported).
