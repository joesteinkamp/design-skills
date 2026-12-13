# ER / Data Model

**Best for:** conceptual and logical data models, API resource relationships, domain models — anything where the story is *entities and cardinality*.

**Not for the physical schema.** ER is entity-level: relationship lines join *boxes* and carry cardinality at each end. When the point is real tables with SQL types, constraint chips, indexes, and foreign keys that anchor **column to column**, use [`type-db-schema.md`](type-db-schema.md) instead (example generator: `examples/src/db-schema.py`).

In draw.io each entity is **one top-level rounded rect vertex** with the entity name as its label. The header band, header hairline, type tag and field rows are child cells of that rect, so a person can drag an entity and its relationship lines follow. Relationships are connected orthogonal edges between the entity vertices.

## Layout conventions
- Each entity is a two-section box:
  - **Header** (40px): type tag (`ENTITY`, `JOIN`, `ENTITY · AGGREGATE ROOT`) in the `eyebrow` role at 8px, plus the entity name in the `node-name` role at 14px semibold.
  - **Body**: field list, one per 20px row, 10px mono (the `sublabel` family). Field name left in `'ink'`, field type right-aligned in `'muted'`, ending 40px before the right edge. PK prefixed with `#`, FK prefixed with `→`.

  ```python
  eid = d.shape(key, x, y, w, h, fill='#ffffff' if light else 'paper-2', stroke='ink', rx=6,
                value=name, role='node-name', color='ink',
                extra={'align': 'left', 'verticalAlign': 'top', 'spacingLeft': '16', 'spacingTop': '17',
                       'fontSize': '14', 'fontStyle': '1', 'container': '1', 'collapsible': '0'})
  # header band: ONE path with only the top corners rounded, re-parented into the entity
  d.path(f'{key}-hdr', 0, 0, w, 40, [('M',0,40), ('L',0,6), ('A',6,6,0,0,1,6,0), ('L',w-6,0),
                                     ('A',6,6,0,0,1,w,6), ('L',w,40), ('Z',)], fill='ink@0.04', stroke='none')
  _child(d, 'nodes', eid)
  d.line(0, 40, w, 40, color='ink@0.22', width=1, id=f'{key}-hline', layer='nodes'); _child(d, 'nodes', eid)
  d.text(16, 8, w - 32, 10, 'ENTITY', role='eyebrow', size=8, bold=False, color='muted', parent=eid)
  for i, (fname, ftype) in enumerate(fields):
      ry = 49 + 20 * i
      d.text(16, ry, w - 56, 14, fname, role='sublabel', size=10, color='ink', parent=eid)
      d.text(16, ry, w - 56, 14, ftype, role='sublabel', size=10, color='muted', align='right', parent=eid)
  ```

  `_child()` moves the cell just emitted into the entity (`shape()`, `path()` and `line()` have no `parent=` argument); see `examples/src/er.py`. Use a single `path()` for the header, not a rounded rect plus a square strip: two overlapping translucent fills double their opacity where they meet and show a seam.
- Entity treatments:

  | Entity | Fill | Stroke | Header band | Header rule | Tag colour |
  |---|---|---|---|---|---|
  | Entity | `'#ffffff'` light / `'paper-2'` dark | `'ink'` | `'ink@0.04'` | `'ink@0.22'` | `'muted'` |
  | Aggregate root (focal) | `'accent@0.04'` | `'accent'` | `'accent@0.10'` | `'accent@0.40'` | `'accent'` |
  | Join table | `'ink@0.04'` | `'muted'`, `dashed='4 3'` | `'ink@0.06'` | `'ink@0.22'` | `'muted'` |

- Relationships: connected edges between entities, **no arrowheads** (`arrow=False`), `width=1`, default (muted) colour, `hop=False` when nothing crosses. Pin both ends with `exit`/`entry` ports and give the bend points, so the route is exact:

  ```python
  d.edge(author, article, 'writes', exit=(1, 0.5), entry=(0, 0.5), arrow=False, width=1, hop=False,
         label_offset=(2, -13))
  d.edge(article, join, 'tagged', exit=(1, 200/240), entry=(0, 0.5), arrow=False, width=1, hop=False,
         points=[(710, 400), (710, 408)], label_offset=(6, -17))
  ```

- Cardinality: relationship lines carry a mark at each end:
  - `1`, `N`, `0..1`, `1..*` in the `arrow-label` role, 8px, placed 10–12px from the entity edge. (The shipped example, like the original example HTML, draws them at 10px mono semibold `'muted'` on a paper mask.)
  - `edge()` takes one label, so each mark is an extra text cell **parented to the edge** with relative geometry: `x` runs -1..1 along the route, and the offset moves the box's top-left corner. Then the marks travel with the line when someone drags an entity. ddio's `text()` writes absolute geometry, so patch the emitted cell (`_edge_label()` in `examples/src/er.py`):

  ```python
  d.text(0, 0, 16, 12, '1', role='sublabel', size=10, bold=True, color='muted', align='center',
         mask=True, parent=edge_id, id='card0')
  # then rewrite its geometry to:
  # <mxGeometry x="{-1 + 2*dist/route_len}" width="16" height="12" relative="1" as="geometry">
  #   <mxPoint x="-8" y="{dy - 6}" as="offset"/></mxGeometry>       (and add connectable="0")
  ```

  Measure `dist` from the source end (for the target end use `1 - 2*dist/route_len`). Keep the plain `text` style: draw.io's `edgeLabel` default style paints a white label background, which shows as white boxes in the dark skin.

- Optional relationship label ("has", "belongs to", "writes") is the edge label itself: mono caps 8px on a paper mask, centred on the line and lifted off it with `label_offset` (6–10px gap). ddio paints edge labels `'soft'`, very close to the original's `muted`.
- Group related entities close; lay out so most relationships are straight lines, not tangles. Align entity centres (or a field row) so a 1:N line runs straight; a short jog (8px here) is acceptable where it can't.
- Coral on the aggregate root or central entity of the model, and nowhere else.
- Legend: build it by hand (the `legend()` helper has no text-glyph swatches). Swatches 16×12 `rx=2` for aggregate root, entity and join table (`dashed='3 2'`), then the glyphs `#` (primary key), `→` (foreign key) and `1 / N` (cardinality) as 10px mono semibold text, each followed by an 8.5px label in `'muted'`.
- Title and eyebrow go on the canvas with `d.title('Content platform · data model', eyebrow='ER · Diagram Design')`. Shift the figure down 80px and grow the canvas to match (1000×480 becomes 1000×560).

## Anti-patterns
- Drawing an arrow for every FK on a model with dozens — lay out by cluster instead.
- Inconsistent cardinality notation between ends of the same relationship.
- Fields padded to equal-height boxes — natural height by content is fine (header 40px + 20px per field + bottom padding).
- Arrowheads on relationship lines. ER lines show cardinality, not direction.
- Field rows and header as top-level cells. They stop moving with the entity when someone drags it in draw.io.
- Anchoring a relationship to a field row. That is the db-schema type's column-to-column convention; ER edges join the boxes.

## What draw.io cannot reproduce
- **Letter-spacing.** The tracked tags (0.14em) and relationship labels (0.12em) render untracked.
- **Exact mark positions after a re-route.** The cardinality marks ride the edge by fraction of its length, not by a fixed px distance from the entity. If a drag makes the route much longer or shorter, a mark can drift away from (or onto) the entity edge. (draw.io itself supports this fine; ddio just has no API for edge-child labels yet.)
- **Quadratic jog.** The original's 8px jog uses a `Q` curve; draw.io rounds the two orthogonal bends instead (`arcSize=16`), which reads almost the same.
- **The dotted paper background.** The SVG pattern fill has no draw.io equivalent on the page. The page uses a plain paper background.
- **Full editorial cards.** `example-er-full.html` adds HTML summary cards below the figure. They can be built with `d.card()`, but no draw.io port of the full variant exists yet.

## Examples
- `examples/example-er.drawio` — minimal light
- `examples/example-er-dark.drawio` — minimal dark
- `examples/src/er.py` — the generator for both (`cd examples/src && python3 er.py`)

The original HTML examples remain in the source skill: `assets/example-er.html`, `assets/example-er-dark.html` and `assets/example-er-full.html` (full editorial, not yet ported).
