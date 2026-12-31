"""Deployment: port of diagram-design assets/example-deployment.html (+ -dark).

Three nesting levels: zone (dashed environment boundary) > infrastructure node (real
vertex, type tag) > artifact chip (child vertex of the node, version tag as a grandchild),
so dragging a node in draw.io carries its chips, badge and every connected network path.
"""
import re

from _common import run
from ddio import Diagram, snap, text_width

OY = 80  # the SVG's y=0 sits under the on-canvas eyebrow and title


def child_box(d, parent, lid, x, y, w, h, fill, stroke, rx=4, value='', role='node-name', color='ink',
              size=None, bold=None, align='left', spacing_left=8, stroke_width=0.8):
    """A filled rect that is a child of `parent` (geometry relative to it).

    Gap: ddio's shape() has no parent=, so chips and badges are built from the
    library's own style helpers here to keep them inside the node they belong to."""
    cid = d._id(lid)
    st = {}
    if value:
        st.update(d._text_style(role, color, size=size, bold=bold, align=align))
        del st['text']
        st['spacingLeft'] = str(spacing_left)
    st.update({'rounded': '1', 'arcSize': str(rx * 2), 'absoluteArcSize': '1'})
    d._paint(st, 'fillColor', fill)
    d._paint(st, 'strokeColor', stroke)
    st['strokeWidth'] = f'{stroke_width:g}'
    d._vertex(cid, value, st, x, y, w, h, parent=parent)
    return cid


def name_top(d, cid, top):
    """Gap: node() centres the name; the deployment node pins it to the top band (baseline y+40)."""
    layer = d.layers['nodes']
    for i, cell in enumerate(layer):
        if cell.startswith(f'<mxCell id="{cid}"'):
            layer[i] = re.sub(r'spacingTop=[^;"]*', f'spacingTop={top:g}', cell, count=1)
            return
    raise KeyError(cid)


def label_color(d, cid, role, layer='edges', opacity=None):
    """Gap: edge() always draws labels in `soft`; the original colours each label like its path.

    Also gap: text() composites translucent colours to an opaque (off-palette) hex. With
    `opacity` the cell gets the role's own colour plus draw.io's textOpacity instead
    (the zone labels' ink@0.40 / ink@0.35)."""
    cells = d.layers[layer]
    color = d._font_color(role)
    for i, cell in enumerate(cells):
        if cell.startswith(f'<mxCell id="{cid}"'):
            new = re.sub(r'fontColor=[^;"]*', f'fontColor={color}', cell, count=1)
            if opacity is not None:
                new = re.sub(r'(fontColor=[^;"]*)', rf'\1;textOpacity={round(opacity * 100)}', new, count=1)
            cells[i] = new
            return
    raise KeyError(cid)


def infra(d, lid, x, y, w, h, name, kind, tag, chips, replicas=None):
    """Infrastructure node: node-box + rectangular type tag + stacked artifact chips.

    tag = (text, width, stroke, color). Gap: node(tag=) sizes the tag from its text, puts it at
    y+6 and strokes every tag at 40%; the original uses fixed 32/64px tags at (8, 8) with a
    per-node stroke, so the tag is built here as a child_box instead."""
    cid = d.node(lid, x, y, w, h, name, kind=kind, tag=None)
    ttext, tw, tstroke, tcolor = tag
    child_box(d, cid, f'{lid}-tag', 8, 8, tw, 12, fill='none', stroke=tstroke, rx=2, value=ttext,
              role='eyebrow', size=7, color=tcolor, align='center', spacing_left=0)
    name_top(d, cid, 24)  # 12px name; draw.io baseline lands at y+40 as in the original
    for i, (artifact, version) in enumerate(chips):
        chip = child_box(d, cid, f'{lid}-chip{i + 1}', 8, 52 + 32 * i, w - 16, 24,
                         fill='ink@0.05', stroke='muted', rx=4, value=artifact, bold=False)
        vw = snap(text_width(version, 9, mono=True) + 4)
        d.text(w - 16 - 8 - vw, 0, vw, 24, version, role='sublabel', color='muted', align='right',
               id=f'{lid}-chip{i + 1}-ver', parent=chip)
    if replicas:
        child_box(d, cid, f'{lid}-replicas', w - 36, 8, 28, 12, fill='none', stroke='ink@0.40', rx=2,
                  value=replicas, role='eyebrow', color='ink', size=8, align='center', spacing_left=0)
    return cid


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('deployment' + ('-dark' if dark else ''), 1040, 496, skin=skin, profile='default')
    d.title('Checkout service, production', eyebrow='Deployment · Diagram Design')

    # Zones: environment / network boundaries, dashed 4 4, label inside the top-left corner.
    # Labels are ink@0.40 (dark ink@0.35): ink fontColor + textOpacity, set by label_color() below.
    zfill, zstroke = ('ink@0.03', 'ink@0.10') if dark else ('ink@0.02', 'ink@0.20')
    for lid, x, w, label, mw in (('edge', 40, 208, 'EDGE', 48), ('prod', 280, 280, 'PROD / EU-WEST-1', 140),
                                 ('data', 600, 240, 'DATA', 40)):
        d.zone(f'zone-{lid}', x, 40 + OY, w, 280, fill=zfill, stroke=zstroke, dashed='4 4')
        zl = d.text(x + 16, 44 + OY, mw, 12, label, role='eyebrow', size=7, color='ink', align='center',
                    mask=True, id=f'zone-{lid}-label')
        label_color(d, zl, 'ink', layer='top', opacity=0.35 if dark else 0.40)

    # Infrastructure nodes with their artifact chips.
    cdn = infra(d, 'cdn', 64, 156 + OY, 160, 84, 'Cloudflare', 'external',
                ('CDN', 32, 'ink@0.22', 'soft'), [('edge-cache', 'v1.2')])
    ingress = infra(d, 'ingress', 304, 80 + OY, 232, 84, 'ingress', 'backend',
                    ('POD', 32, 'ink@0.40', 'ink'), [('nginx-ingress', 'v1.11')])
    app = infra(d, 'app', 304, 196 + OY, 232, 116, 'app', 'backend', ('POD', 32, 'ink@0.40', 'ink'),
                [('checkout-api', 'v2.4.1'), ('sidecar-otel', 'v0.9')], replicas='x3')
    primary = infra(d, 'rds-primary', 624, 80 + OY, 192, 84, 'rds-primary', 'focal',
                    ('MANAGED', 64, 'accent@0.50', 'accent'), [('postgres', '16.2')])
    standby = infra(d, 'rds-standby', 624, 212 + OY, 192, 84, 'rds-standby', 'store',
                    ('MANAGED', 64, 'muted@0.50', 'muted'), [('postgres', '16.2')])

    # Network paths: cross-zone = link, in-zone = muted, replication = accent dashed.
    e = d.edge(cdn, ingress, 'HTTPS:443', kind='link', exit=(1, 40 / 84), entry=(0, 40 / 84),
           points=[(296, 196 + OY), (296, 120 + OY)], label_pos=-0.6, label_offset=(0, -14))
    label_color(d, e, 'link')
    e = d.edge(ingress, app, 'HTTP:8080', exit=(0.5, 1), entry=(0.5, 0), label_offset=(40, 0))
    label_color(d, e, 'muted')
    e = d.edge(app, primary, 'TLS:5432', kind='link', exit=(1, 56 / 116), entry=(0, 40 / 84),
           points=[(580, 252 + OY), (580, 120 + OY)], label_offset=(40, 0), hop=False)
    label_color(d, e, 'link')
    e = d.edge(primary, standby, 'WAL STREAM', kind='accent', dashed=True, width=1, exit=(0.5, 1), entry=(0.5, 0),
           label_offset=(44, 0))
    label_color(d, e, 'accent')

    # Legend: LEGEND eyebrow on its own row, swatches at the original's fixed columns.
    ly = 340 + OY
    d.line(40, ly, 1000, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 60, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    sy = ly + 36  # swatch row centre line
    for i, (x, kind, label) in enumerate(((40, 'focal', 'Focal / primary'), (180, 'backend', 'Infra node'),
                                          (320, 'store', 'Store / standby'), (460, 'external', 'Managed / CDN'))):
        f, s, _ = d.skin.treatment(kind)
        d.shape(f'legend-sw{i}', x, sy - 4, 16, 8, fill=f, stroke=s, rx=2, layer='top')
        d.text(x + 20, sy - 8, snap(text_width(label, 8.5) + 4), 16, label, role='node-name', size=8.5, bold=False,
               color='muted', id=f'legend-t{i}')
    for i, (x, kind, dashed, w, label) in enumerate(((600, 'link', False, 1.2, 'Cross-zone'),
                                                     (740, 'accent', True, 1, 'Replication'),
                                                     (880, 'default', False, 1.2, 'In-zone call')), start=4):
        d.edge(None, None, src_point=(x, sy), dst_point=(x + 28, sy), kind=kind, dashed=dashed, width=w,
               id=f'legend-sw{i}', hop=False)
        d.text(x + 36, sy - 8, snap(text_width(label, 8.5) + 4), 16, label, role='node-name', size=8.5, bold=False,
               color='muted', id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
