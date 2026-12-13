"""Medallion: port of diagram-design assets/example-medallion.html (five-tier e-commerce storage).

Coordinates are the original SVG's (viewBox 1040x548), shifted down by OY=80 for the on-canvas title.

Library gaps worked around here (ddio is frozen):
- shape()/path() take no parent, so the tier header band (a rounded-top stencil path) is written with the
  library's own _vertex/_paint/_path_xml helpers as a child of its card, and moves with it.
- edge() labels are fixed to soft, 8px, on a paper mask. restyle() sets the promotion labels to the
  original's 10px and the arc's own colour (muted or accent).
- The tag chip on a path card is a text cell with a stroke (as node() draws its tag), via _vertex.

Deviations:
- The original chains the arcs at one joint per card (arrival and next departure share the top-centre).
  check_drawio forbids two edges on one port, so each arrival lands 2px left of centre and each
  departure leaves 2px right of it (4px apart on a 172px card).
- Each promotion arc is a draw.io curved edge with two waypoints at y=20 above the anchors, which draws
  two quadratics through the peak. Same anchors, same y=20 peak, same vertical landing as the
  original cubic `M a,80 C a,0 b,0 b,80`; the shoulders are marginally narrower.
- Field values are single lines (draw.io has no foreignObject wrap); all fit the 140px field width.
"""
import re
from _common import run
from ddio import Diagram, stencil, _path_xml

OY = 80
TIER_W, TIER_H, STRIDE = 172, 380, 188

TIERS = [  # name, bucket, style, tool, format, writer, examples
    ('Raw', 'raw-commerce', 'outer', 'NiFi ingest', 'JSON · Parquet', 'Data Engineer',
     ('clickstream events', 'order records')),
    ('Anonymized', 'anon-commerce', 'default', 'Trino SQL', 'Iceberg · partitioned', 'Data Engineer',
     ('session pseudonyms', 'masked customer IDs')),
    ('Staging', 'staging-commerce', 'default', 'Trino · notebooks', 'Iceberg · cleaned', 'Data Scientist',
     ('joined order facts', 'validated event rows')),
    ('Aggregated', 'analytics-marts', 'focal', 'Trino INSERT', 'Iceberg · metrics', 'Data Scientist',
     ('daily conversion rate', 'revenue by channel')),
    ('Archive', 'archive-commerce', 'cold', 'Object storage lifecycle', 'Cold tier · immutable', 'Data Engineer',
     ('retained clickstream', 'closed order snapshots')),
]
EXAMPLE_LABEL = 'E-commerce example'
PROMOTIONS = [('MASK IDS', 'normal'), ('CLEAN + JOIN', 'normal'), ('AGGREGATE', 'focal'), ('LIFECYCLE', 'lifecycle')]
PATHS = [('SQL PATH', 64, 'Trino INSERT INTO … SELECT', 'filter · join · aggregate — repeatable transforms'),
         ('NOTEBOOK PATH', 96, 'Python notebooks on object storage', 'explore · validate · model — interactive analysis')]


def restyle(d, cid, **kv):
    """Library gap: patch style keys on a cell already written (edge-label colour and size)."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                m = re.search(r'style="([^"]*)"', cell)
                parts = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
                parts.update(kv)
                new = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in parts.items())
                layer[i] = cell[:m.start(1)] + new + cell[m.end(1):]
                return cid
    raise KeyError(cid)


def child_path(d, parent, id, x, y, w, h, cmds, fill):
    """Library gap: a filled stencil path as a child cell (path() has no parent)."""
    cid = d._id(id)
    st = {'shape': f'stencil({stencil(_path_xml(cmds, w, h, True, False))})'}
    d._paint(st, 'fillColor', fill)
    d._paint(st, 'strokeColor', None)
    d._vertex(cid, '', st, x, y, w, h, parent=parent)
    return cid


def chip(d, parent, id, x, y, w, h, label, stroke, color):
    """A tag chip (rx=2, 0.8 stroke, 7px mono caps) as a child text cell with a border."""
    st = d._text_style('eyebrow', color, size=7)
    st.pop('text')
    d._paint(st, 'strokeColor', stroke)
    st.update({'strokeWidth': '0.8', 'rounded': '1', 'arcSize': '4', 'absoluteArcSize': '1'})
    return d._vertex(d._id(id), label, st, x, y, w, h, parent=parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('medallion' + ('-dark' if dark else ''), 1040, 548 + OY, skin=skin, profile='default')
    d.title('Five-tier e-commerce analytics storage', eyebrow='Medallion · Diagram Design', x=16)
    white = 'ink@0.04' if dark else '#ffffff'
    # style -> card fill, card stroke, stroke width, dash, header band tint, accent text?   (type ref §2.3 / §6)
    styles = {
        'outer': (white, 'muted', 1, None, 'soft@0.16' if dark else 'muted@0.10', False),
        'default': (white, 'ink@0.30' if dark else 'ink', 1, None, 'ink@0.08' if dark else 'ink@0.06', False),
        'focal': ('accent@0.12' if dark else 'accent@0.07', 'accent', 1.6, None, 'accent@0.20' if dark else 'accent@0.14', True),
        'cold': ('ink@0.06' if dark else 'paper-2', 'muted', 1, '5 3', 'soft@0.24' if dark else 'muted@0.18', False),
    }
    band = [('M', 0, 50), ('L', 0, 6), ('A', 6, 6, 0, 0, 1, 6, 0), ('L', 166, 0), ('A', 6, 6, 0, 0, 1, 172, 6),
            ('L', 172, 50), ('Z',)]
    cards = []
    for i, (name, bucket, style, tool, fmt, writer, examples) in enumerate(TIERS):
        fill, stroke, sw, dash, tint, focal = styles[style]
        x, y = 16 + i * STRIDE, 80 + OY
        tid = f't{i}'
        cid = d.shape(tid, x, y, TIER_W, TIER_H, fill=fill, stroke=stroke, dashed=dash, rx=6, stroke_width=sw)
        cards.append(cid)
        child_path(d, cid, f'{tid}-band', 0, 0, TIER_W, 50, band, tint)
        # Text: original baselines relative to the card top (y=80): title 26, bucket 64, fields 100/140/180,
        # values ~114/154/194, example label 280, example lines 294/308. Box y = baseline - size, h = size + 4.
        d.text(0, 13, TIER_W, 17, name, role='node-name', size=13, color='ink', align='center', parent=cid, id=f'{tid}-name')
        d.text(0, 55, TIER_W, 13, bucket, role='sublabel', color='accent' if focal else 'muted', align='center',
               parent=cid, id=f'{tid}-bucket')
        for k, (lab, val) in enumerate((('Tool', tool), ('Format', fmt), ('Writer', writer))):
            d.text(16, 89 + 40 * k, 140, 15, lab, role='node-name', size=11, color='ink', parent=cid, id=f'{tid}-f{k}')
            d.text(16, 105 + 40 * k, 140, 13, val, role='sublabel', color='muted', parent=cid, id=f'{tid}-v{k}')
        d.text(16, 272, 140, 12, EXAMPLE_LABEL, role='eyebrow', color='soft', upper=True, parent=cid, id=f'{tid}-exl')
        for k, ex in enumerate(examples):
            d.text(16, 285 + 14 * k, 140, 13, ex, role='sublabel', color='accent' if focal else 'muted',
                   parent=cid, id=f'{tid}-ex{k}')

    # Promotion arcs over the top, tier i top-centre -> tier i+1 top-centre, peak y=20, label at (mid, 50).
    lo, hi = (TIER_W / 2 - 2) / TIER_W, (TIER_W / 2 + 2) / TIER_W
    for k, (label, style) in enumerate(PROMOTIONS):
        a, b = 16 + k * STRIDE + TIER_W / 2 + 2, 16 + (k + 1) * STRIDE + TIER_W / 2 - 2
        role = 'accent' if style == 'focal' else 'muted'
        eid = d.edge(cards[k], cards[k + 1], label, exit=(hi, 0), entry=(lo, 0), points=[(a, 20 + OY), (b, 20 + OY)],
                     curved=True, kind=role, width=1.6 if style == 'focal' else 1.4,
                     dashed='4 3' if style == 'lifecycle' else False, hop=False, label_pos=0, label_offset=(0, 26),
                     id=f'arc{k}')
        restyle(d, eid, fontSize='10', fontColor=d._font_color(role))

    # Write-method path cards
    for k, (tag, tw, title, sub) in enumerate(PATHS):
        x = 16 + k * 476
        pid = d.shape(f'p{k}', x, 476 + OY, 460, 56, fill=white, stroke='ink@0.20', rx=6)
        chip(d, pid, f'p{k}-tag', 8, 6, tw, 12, tag, 'ink@0.30', 'ink')
        d.text(80, 19, 360, 15, title, role='node-name', size=11, color='ink', parent=pid, id=f'p{k}-title')
        d.text(80, 37, 360, 13, sub, role='sublabel', color='muted', parent=pid, id=f'p{k}-sub')
    return d


if __name__ == '__main__':
    run(build)
