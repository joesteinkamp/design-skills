# Database Schema

**Best for:** the *physical* schema: real tables, real SQL types, real constraints, real indexes, and foreign keys that join one column to another column. It is the DDL made legible. Use it for migrations, for a review of a real database, and wherever the column type or the `ON DELETE` behaviour is the point.

**Not for domain modelling.** [ER / data model](type-er.md) works at entity level: relationship lines join *boxes* and carry cardinality, and fields are a plain list. It is the right tool for a conceptual or domain conversation. Database schema works at column level: the FK connector attaches to the specific column row at both ends. ER cannot do that, and it is the reason this type exists. If you are discussing what an Order *is*, use ER. If you are discussing what happens when a row is deleted, use this.

## How a table is built in draw.io

A table is **one top-level rect vertex** that holds every other part of the table as a child cell. When someone drags the table in draw.io, its header, rows, chips and index compartment move with it, and the FK connectors stay attached.

```python
tid = d.shape('orders', x, y, 240, h, fill='#ffffff',          # 'paper-2' in dark
              stroke='ink', rx=6, value='public.orders', role='node-name', color='ink',
              extra={'align': 'left', 'verticalAlign': 'top', 'spacingLeft': '12',
                     'spacingTop': '4', 'fontStyle': '1', 'container': '1', 'collapsible': '0'})
```

- The table name is the vertex label, so it counts as a labelled box and stays editable in draw.io.
- Height = `28 + 24 * rows`, plus `20 + 16 * indexes` when there is an index compartment.
- Every part inside the table uses coordinates relative to the table's top-left corner.
- **ddio gap:** `text()` takes `parent=`, but `shape()` and `line()` do not. The example re-parents the cell it has just created with a small local helper:

```python
def _child(d, layer, tid):
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{tid}"', 1)

d.shape('orders-hdr', 0, 0, 240, 28, fill='ink@0.04', stroke='none', rx=6); _child(d, 'nodes', tid)
d.line(0, 28, 240, 28, color='ink@0.22', layer='nodes', id='orders-hline'); _child(d, 'nodes', tid)
```

Create the child line with `layer='nodes'`, so that it comes after its parent in the file.

## Layout conventions

### Table box

- **Header band.** Shows `schema.table` (for example `public.orders`) as the vertex label in the `node-name` role, 12px bold. Paint the band as two children: a 240x28 `rx=6` rect, plus a 240x8 square strip at y=20 so that only the top corners are round. The fill is `ink@0.04`. Draw a hairline child `line()` at y=28 in `ink@0.22`.
- **Type tag.** A rectangular tag (`rx=2`, NOT a pill) reading `TABLE`: `shape(..., 188, 8, 40, 12, fill='none', stroke='ink@0.40', stroke_width=0.8, rx=2, value='TABLE', role='eyebrow', color='muted')`.
- **Column rows.** Rows have a fixed 24px height, so connectors attach at predictable points. Each row holds these parts:
  - The column name as child `text()` at x=12, `node-name` 12px, not bold, `ink`.
  - The SQL type as child `text()`, right-aligned to end at x=228, in the `sublabel` role, 9px `muted` (`uuid`, `text`, `numeric(12,2)`, `timestamptz`).
  - Constraint chips at x=120, 144 and so on, as small `rx=2` 20x12 shapes in the `eyebrow` role at 8px: `PK`, `FK`, `UQ`, `NN` (`stroke='ink@0.35'`, `stroke_width=0.8`, `color='muted'`).
  - Rows 1, 3 and 5 get an `ink@0.02` background child, no stroke, to make the table easier to scan.
- **Overflow row.** When a table has more columns than the budget allows, the last row is a `sublabel`-role 9px `muted` line: `+ N more columns`. Never truncate a table without saying so.
- **Index compartment.** An optional last compartment. Separate it with a child hairline in `ink@0.12` at 0.8 width. Label it with an `eyebrow`-role 8px uppercase `INDEXES` text, then list the index names in the `sublabel` role at 9px, 16px apart (`idx_orders_customer_id`, `uq_products_sku`). List only the indexes that matter to the story, not every index on the table.

### Foreign-key connectors (the defining rule)

Each FK edge starts at the **vertical centre of its source column row** and ends at the **vertical centre of the referenced column row**. In draw.io this is a connected `d.edge(src_table, dst_table, ...)`. Its ports put each end on the row:

```python
# all y values are page coordinates; items/orders tables at (items_y, items_h), (orders_y, orders_h)
d.edge(items, orders, exit=(1, (384 - items_y) / items_h), entry=(1, (88 - orders_y) / orders_h),
       points=[(668, 384), (668, 88)], kind='accent', width=1.2, hop=False)
```

- Give explicit `points` for the vertical run, so the route is exact. Edges bend with rounded corners (see [type-architecture.md](type-architecture.md)).
- Use `width=1` on the muted edges and `width=1.2` on the accent edge.
- **Hops.** Where two FKs cross, `hop=True` (a draw.io jump arc) goes on the edge you create last, and `hop=False` on the others. draw.io draws the arc on the later edge in z-order.
- Label each edge with its referential action, `ON DELETE CASCADE`, `ON DELETE RESTRICT` or `ON DELETE SET NULL`, in the `arrow-label` role at 8px on a paper mask. Leave a 6–10px gap: use `label_pos` (-1..1 along the path) and `label_offset` to place the label.
- **ddio gap:** an edge label is always painted `soft`. The accent CASCADE label is therefore a free `text(..., role='arrow-label', color='accent', mask=True)`. It does not move with its edge. A masked text needs about 8px more width than the text itself (allow 96px for `ON DELETE CASCADE`).
- **Separate attach points.** The fixed 24px row height keeps attach points ≥12px apart only when two FKs attach to *different* rows on the same table edge. The row spacing itself fans them out. Sometimes two or more FKs attach to the *same* row on the same edge, for example when two child tables both reference the parent's primary key. If all of them attached at the exact row centre, they would meet at one point, which SKILL.md §6 rule 4 forbids. The checker also fails two edges that share a port. Instead, move each attach point the same distance above or below the row's centre, ±8px for two edges. Every point stays inside the row's 24px band and ≥12px from its neighbour. In the example, `orders.id` (row centre 80) takes FK4 at 72 and FK2 at 88.

### Schema grouping

Tables in a non-default schema sit inside a containment rect: `d.zone(id, x, y, w, h, fill='ink@0.02', stroke='ink@0.20', dashed='4 4')` (`rx=8`). Don't use `zone(label=)`. It puts a masked label across the top border. Put the schema name inside the top-left corner instead, as a separate `text()` in the `eyebrow` role, 8px uppercase, `muted`, 12px in from the corner. ddio draws zones first, so tables paint over the group.

### Focal rule

The 2 accent elements are:

1. The one destructive FK (`ON DELETE CASCADE`). The edge and its label count together, because a labelled edge is one thing.
2. The table that the FK cascades into. It carries `accent-tint` on its **header band only**, never on the whole box. The example passes `accent@0.08`, because the original hard-codes 0.08 in both skins. With a client profile, use `'accent-tint'`.

Nothing else on the diagram is `accent`.

If a schema has no destructive FK, it has no focal element. Leave it without accent rather than promoting an arbitrary table.

### Legend

`d.legend()` does not fit this type. The original has two rows (the `LEGEND` eyebrow, then the swatches), custom swatches and plain lines with no arrowheads. Build the legend by hand:

- a `line()` rule in `ink@0.10`;
- a table swatch (`'#ffffff'` / `paper-2`, `ink` stroke, `rx=2`);
- a dashed `3 3` schema-group swatch;
- a `PK` chip swatch;
- a `muted` 1px line for "Foreign key (column to column)";
- an `accent` 1.2px line for "Destructive delete (CASCADE)";
- labels as `node-name` 8.5px, not bold, `muted`.

## Complexity budget

At most 5 tables, 8 column rows shown per table, 6 FK edges and 2 accent elements. Over budget, show the subsystem, not the database, and say so in a caption.

## Anti-patterns

- Drawing every column of every table. A schema diagram is an argument about a subsystem, not a `\d+` dump.
- FK lines that connect box to box instead of column to column. That is ER, so use ER instead. In draw.io, an edge with no `exit`/`entry` ports attaches to the middle of the box. Always set the ports.
- Missing SQL types. The type is half the content.
- FK edges with no label. The `ON DELETE` behaviour is what a reviewer is looking for.
- Constraint chips on every row, until the chips become the noise.
- Index compartments that list every index rather than the ones that matter to the story.
- Mixing conceptual entity names with physical table names in one diagram.
- Header bands, rows or chips left as top-level cells. When the table is dragged in draw.io, they stay behind. Make every part a child of the table rect.

## What draw.io cannot reproduce

- **No letter-spacing.** The tracked `TABLE`, `INDEXES`, `BILLING` and `LEGEND` caps render untracked.
- **No translucent text.** The original sets chips and the `TABLE` tag in `ink` at 0.75–0.8 opacity. A composited colour is not a profile colour, so the port uses `muted`, which looks almost the same in both skins.
- **Label colour.** Edge labels render in `soft` instead of the original `muted`, because ddio fixes the label colour. The accent label is a free text that does not follow its edge when the edge is moved.
- **Waypoints stay fixed.** When a table is dragged, draw.io keeps the explicit waypoints, so a far move can need the route tidied by hand.

## Examples

- `examples/example-db-schema.drawio`: minimal light (source: `examples/src/db-schema.py`)
- `examples/example-db-schema-dark.drawio`: minimal dark (same source, `build('dark')`)
- The original's full editorial variant (`example-db-schema-full.html`) is not ported yet.

Both files use a 1080x640 canvas. That is the original 1080x560 viewBox, with the content moved 80px down to make room for the on-canvas eyebrow and title.
