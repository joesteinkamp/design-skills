"""Database schema: port of diagram-design assets/example-db-schema.html.

Each table is one top-level rect vertex (the table name is its label). The header band, row
stripes, column text, constraint chips, hairlines and the index compartment are child cells
of that rect, so a table drags as one piece with its FK connectors. FK edges connect table to
table, with exit/entry ports set to the vertical centre of the source and referenced column rows.

ddio gap: shape() and line() take no parent, so _child() re-parents the cell just emitted.
ddio gap: edge labels are always painted 'soft', so the accent CASCADE label is a masked free text.
"""
from _common import run
from ddio import Diagram

HDR, ROW, TW = 28, 24, 240


def _child(d, layer, tid):
    """Re-parent the last cell emitted on `layer` to table `tid` (its coordinates are already relative)."""
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{tid}"', 1)


def table(d, key, x, y, name, rows, indexes=(), focal=False, light=True):
    """rows: [(column, [chips], sql_type)] or ('+ N more columns',) for the overflow row."""
    h = HDR + ROW * len(rows) + ((20 + 16 * len(indexes)) if indexes else 0)
    tid = d.shape(key, x, y, TW, h, fill='#ffffff' if light else 'paper-2', stroke='ink', rx=6, value=name,
                  role='node-name', color='ink',
                  extra={'align': 'left', 'verticalAlign': 'top', 'spacingLeft': '12', 'spacingTop': '4',
                         'fontStyle': '1', 'container': '1', 'collapsible': '0'})
    band = 'accent@0.08' if focal else 'ink@0.04'
    # header band: rounded top + square strip so only the top corners round
    d.shape(f'{key}-hdr', 0, 0, TW, HDR, fill=band, stroke='none', rx=6); _child(d, 'nodes', tid)
    d.shape(f'{key}-hdr2', 0, HDR - 8, TW, 8, fill=band, stroke='none'); _child(d, 'nodes', tid)
    d.line(0, HDR, TW, HDR, color='ink@0.22', width=1, id=f'{key}-hline', layer='nodes'); _child(d, 'nodes', tid)
    d.shape(f'{key}-tag', 188, 8, 40, 12, fill='none', stroke='ink@0.40', stroke_width=0.8, rx=2, value='TABLE',
            role='eyebrow', color='muted'); _child(d, 'nodes', tid)
    for i, r in enumerate(rows):
        ry = HDR + ROW * i
        if i % 2 == 0:
            d.shape(f'{key}-r{i}-bg', 0, ry, TW, ROW, fill='ink@0.02', stroke='none'); _child(d, 'nodes', tid)
        if len(r) == 1:  # overflow row
            d.text(12, ry, 200, ROW, r[0], role='sublabel', color='muted', parent=tid, id=f'{key}-r{i}-more')
            continue
        col, chips, typ = r
        d.text(12, ry, 104, ROW, col, role='node-name', bold=False, color='ink', parent=tid, id=f'{key}-r{i}-name')
        for j, c in enumerate(chips):
            d.shape(f'{key}-r{i}-c{j}', 120 + 24 * j, ry + 8, 20, 12, fill='none', stroke='ink@0.35', stroke_width=0.8,
                    rx=2, value=c, role='eyebrow', color='muted'); _child(d, 'nodes', tid)
        d.text(148, ry, 80, ROW, typ, role='sublabel', color='muted', align='right', parent=tid, id=f'{key}-r{i}-type')
    if indexes:
        iy = HDR + ROW * len(rows)
        d.line(0, iy, TW, iy, color='ink@0.12', width=0.8, id=f'{key}-iline', layer='nodes'); _child(d, 'nodes', tid)
        d.text(12, iy + 4, 120, 12, 'INDEXES', role='eyebrow', color='muted', parent=tid, id=f'{key}-ix')
        for k, ix in enumerate(indexes):
            d.text(12, iy + 22 + 16 * k, 200, 12, ix, role='sublabel', color='muted', parent=tid, id=f'{key}-ix{k}')
    return tid, y, h


def build(skin='light'):
    light = skin == 'light'
    d = Diagram('db-schema' + ('' if light else '-dark'), 1080, 640, skin=skin, profile='default')
    d.title('Commerce schema · public + billing', eyebrow='Database schema · Diagram Design')
    oy = 80

    # BILLING schema group, drawn first so the table paints over it; label sits inside the corner
    d.zone('billing', 744, 332 + oy, 272, 152, fill='ink@0.02', stroke='ink@0.20', dashed='4 4')
    d.text(756, 340 + oy, 80, 12, 'BILLING', role='eyebrow', color='muted', id='billing-label')

    cust = table(d, 'customers', 40, 80 + oy, 'public.customers', [
        ('id', ['PK'], 'uuid'), ('email', ['UQ', 'NN'], 'text'), ('created_at', ['NN'], 'timestamptz')], light=light)
    orders = table(d, 'orders', 400, 40 + oy, 'public.orders', [
        ('id', ['PK'], 'uuid'), ('customer_id', ['FK', 'NN'], 'uuid'), ('status', ['NN'], 'text'),
        ('total', ['NN'], 'numeric(12,2)'), ('placed_at', ['NN'], 'timestamptz')],
        indexes=['idx_orders_customer_id', 'idx_orders_status'], light=light)
    items = table(d, 'order_items', 400, 320 + oy, 'public.order_items', [
        ('id', ['PK'], 'uuid'), ('order_id', ['FK', 'NN'], 'uuid'), ('product_id', ['FK', 'NN'], 'uuid'),
        ('qty', ['NN'], 'integer'), ('unit_price', ['NN'], 'numeric(12,2)')], focal=True, light=light)
    prods = table(d, 'products', 760, 40 + oy, 'public.products', [
        ('id', ['PK'], 'uuid'), ('sku', ['UQ', 'NN'], 'text'), ('name', ['NN'], 'text'),
        ('price', ['NN'], 'numeric(12,2)'), ('+ 3 more columns',)], indexes=['uq_products_sku'], light=light)
    inv = table(d, 'invoices', 760, 368 + oy, 'billing.invoices', [
        ('id', ['PK'], 'uuid'), ('order_id', ['FK', 'NN'], 'uuid'), ('issued_at', ['NN'], 'timestamptz')], light=light)

    def port(t, yc):  # fractional port for a page y (original coordinates, before oy)
        return (yc + oy - t[1]) / t[2]

    # FK1 orders.customer_id -> customers.id  ON DELETE RESTRICT
    d.edge(orders[0], cust[0], 'ON DELETE RESTRICT', exit=(0, port(orders, 104)), entry=(1, port(cust, 120)),
           points=[(340, 104 + oy), (340, 120 + oy)], width=1, hop=False, label_pos=-0.118, label_offset=(0, -16), id='fk1')
    # FK2 order_items.order_id -> orders.id  ON DELETE CASCADE (focal)
    d.edge(items[0], orders[0], exit=(1, port(items, 384)), entry=(1, port(orders, 88)), kind='accent',
           points=[(668, 384 + oy), (668, 88 + oy)], width=1.2, hop=False, id='fk2')
    d.text(568, 274 + oy, 96, 12, 'ON DELETE CASCADE', role='arrow-label', color='accent', align='center', mask=True,
           id='fk2-label')
    # FK3 order_items.product_id -> products.id  ON DELETE RESTRICT
    d.edge(items[0], prods[0], 'ON DELETE RESTRICT', exit=(1, port(items, 408)), entry=(0, port(prods, 80)),
           points=[(716, 408 + oy), (716, 80 + oy)], width=1, hop=False, label_pos=0.009, label_offset=(64, 0), id='fk3')
    # FK4 invoices.order_id -> orders.id  ON DELETE RESTRICT (drawn last: it hops FK3)
    d.edge(inv[0], orders[0], 'ON DELETE RESTRICT', exit=(0, port(inv, 432)), entry=(1, port(orders, 72)),
           points=[(692, 432 + oy), (692, 72 + oy)], width=1, hop=True, label_pos=-0.75, label_offset=(0, 14), id='fk4')

    # Legend (two rows: eyebrow, then swatches), built by hand to match the original
    ly = 500 + oy
    d.line(40, ly, 1040, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 60, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    sy = 532 + oy

    def lab(x, t, i):
        d.text(x, sy - 2, 200, 16, t, role='node-name', size=8.5, bold=False, color='muted', id=f'legend-t{i}')

    d.shape('legend-sw0', 40, sy, 20, 12, fill='#ffffff' if light else 'paper-2', stroke='ink', rx=2, layer='top')
    lab(68, 'Table', 0)
    d.shape('legend-sw1', 180, sy, 20, 12, fill='ink@0.02', stroke='ink@0.35', stroke_width=0.8, dashed='3 3', rx=2, layer='top')
    lab(208, 'Schema group', 1)
    d.shape('legend-sw2', 340, sy, 20, 12, fill='none', stroke='ink@0.35', stroke_width=0.8, rx=2, value='PK',
            role='eyebrow', color='muted', layer='top')
    lab(368, 'Constraint chip', 2)
    d.line(500, sy + 6, 520, sy + 6, color='muted', width=1, id='legend-sw3', layer='top')
    lab(528, 'Foreign key (column to column)', 3)
    d.line(740, sy + 6, 760, sy + 6, color='accent', width=1.2, id='legend-sw4', layer='top')
    lab(768, 'Destructive delete (CASCADE)', 4)
    return d


if __name__ == '__main__':
    run(build)
