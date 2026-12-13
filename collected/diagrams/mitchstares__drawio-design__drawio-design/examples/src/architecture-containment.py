"""Architecture · containment: port of diagram-design assets/example-architecture-containment.html.

Admin scopes (subscription, resource group) are dashed rx=4 bands; traffic scopes (vnets, subnets)
are solid rx=8 boxes. Managed PaaS sits in the resource group, outside every traffic scope; only the
private endpoints live in the subnet.
"""
import re
from _common import run
from ddio import Diagram


def label_color(d, edge_id, spec):
    """ddio paints every edge label in `soft`; the original colours each label like its stroke."""
    hexv = d._font_color(spec)
    for i, cell in enumerate(d.layers['edges']):
        if f'id="{edge_id}"' in cell:
            d.layers['edges'][i] = re.sub(r'fontColor=#[0-9a-fA-F]{6}', f'fontColor={hexv}', cell)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('architecture-containment' + ('-dark' if dark else ''), 1000, 784, skin=skin, profile='default')
    d.title('The database is not in the subnet', eyebrow='Architecture · containment')
    oy = 80

    # Scopes, outer first. (id, x, y, w, h, label, label_w, fill, stroke, admin)
    scopes = [
        ('subscription', 40, 24, 920, 600, 'Subscription', 108, 'ink@0.015', 'ink@0.22', True),
        ('rg', 56, 56, 888, 552, 'Resource group', 116, 'ink@0.02', 'ink@0.28', True),
        ('vnet-hub', 80, 168, 400, 400, 'vnet-hub', 64, 'ink@0.02', 'ink@0.20', False),
        ('vnet-spoke', 520, 168, 400, 400, 'vnet-spoke', 80, 'ink@0.02', 'ink@0.20', False),
        ('snet-app', 104, 208, 352, 336, 'snet-app', 64, 'ink@0.03', 'ink@0.28', False),
        ('snet-pe', 544, 208, 352, 336, 'snet-pe', 56, 'ink@0.03', 'ink@0.28', False),
    ]
    ids = {}
    for sid, x, y, w, h, label, lw, fill, stroke, admin in scopes:
        # Admin band = dashed, rx 4. Traffic box = solid, rx 8. Shape, not colour, tells them apart.
        ids[sid] = d.zone(sid, x, y + oy, w, h, fill=fill, stroke=stroke, dashed='4 4' if admin else False, rx=4 if admin else 8)
        # Eyebrow sits just inside the top border, on a paper mask (as in the original).
        d.text(x + 16, y + 4 + oy, lw, 12, label, role='eyebrow', size=7, color='soft', align='center',
               upper=True, mask=True, id=f'{sid}-label')

    # Managed PaaS: inside the resource group, outside every traffic scope.
    sql = d.node('sql', 80, 80 + oy, 160, 64, 'SQL', sub='managed', kind='store', tag='DB')
    kv = d.node('kv', 264, 80 + oy, 160, 64, 'Key Vault', sub='managed', kind='store', tag='KV')
    # Compute inside the app subnet (the one focal box).
    app = d.node('app', 200, 344 + oy, 160, 64, 'Checkout API', sub='snet-app', kind='focal', tag='APP',
                 fill='accent@0.08')
    # Private endpoints inside the spoke subnet.
    pe_fill = 'ink@0.04' if dark else None
    pe_sql = d.node('pe-sql', 564, 280 + oy, 144, 64, 'PE · SQL', sub='snet-pe', kind='backend', tag='PE', fill=pe_fill)
    pe_kv = d.node('pe-kv', 732, 280 + oy, 144, 64, 'PE · Vault', sub='snet-pe', kind='backend', tag='PE', fill=pe_fill)

    # Peering joins the two traffic scopes (connected to both vnet boxes).
    e = d.edge(ids['vnet-hub'], ids['vnet-spoke'], 'peering', exit=(1, 0.07), entry=(0, 0.07), dashed='4 3', arrow=False,
               width=1.2, hop=False, label_offset=(0, -14), id='peering')
    label_color(d, e, 'muted')
    # Primary flow: Checkout API -> PE · SQL on port 1433.
    e = d.edge(app, pe_sql, 'SQL:1433', kind='accent', exit=(1, 0.5), entry=(0, 0.5), width=1.4, hop=False,
               points=[(504, 376 + oy), (504, 312 + oy)], label_pos=-0.42, label_offset=(0, -14), id='sql-flow')
    label_color(d, e, 'accent')
    # Private links: each endpoint reaches its managed target.
    e = d.edge(pe_sql, sql, 'private', kind='link', dashed='4 3', width=1, exit=(0.5, 0), entry=(0.5, 1),
               points=[(636, 152 + oy), (160, 152 + oy)], label_pos=-0.76, label_offset=(40, 0), id='pe-sql-link')
    label_color(d, e, 'link')
    # The original runs this path along y=136 into Key Vault's right side and ends it hidden under the
    # opaque box; draw.io fills are translucent, so the edge enters the right side at that height instead.
    e = d.edge(pe_kv, kv, 'private', kind='link', dashed='4 3', width=1, exit=(0.5, 0), entry=(1, 0.875),
               points=[(804, 136 + oy)], label_pos=-0.72, label_offset=(40, 0), id='pe-kv-link')
    label_color(d, e, 'link')

    # Legend (hand-built: admin band and traffic box swatches are not node kinds).
    ly = 640 + oy
    d.line(80, ly, 920, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(80, ly + 8, 48, 12, 'LEGEND', role='eyebrow', size=8, color='muted', id='legend-title')
    sw = [
        (80, 28, 'ink@0.015', 'ink@0.22', '4 4', 0.8, 'Admin band', 116),
        (220, 28, 'ink@0.02', 'ink@0.20', None, 0.8, 'Traffic box', 256),
        (360, 16, 'ink@0.05', 'muted', None, 1, 'Managed PaaS', 380),
        (500, 16, 'ink@0.04' if dark else '#ffffff', 'ink', None, 1, 'Private endpoint', 520),
        (656, 16, 'accent@0.08', 'accent', None, 1, 'Workload', 676),
    ]
    for i, (x, w, fill, stroke, dash, sw_w, label, tx) in enumerate(sw):
        d.shape(f'legend-sw{i}', x, ly + 24, w, 12, fill=fill, stroke=stroke, dashed=dash, rx=2, stroke_width=sw_w,
                layer='top')
        d.text(tx, ly + 22, 120, 16, label, role='node-name', size=8.5, bold=False, color='muted', id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
