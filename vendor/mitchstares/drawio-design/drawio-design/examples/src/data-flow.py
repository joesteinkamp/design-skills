"""Data flow: port of diagram-design assets/example-data-flow.html (and -dark).

The original viewBox is 728x356 with 5-9px type. This port draws it at 4/3 scale, re-snapped to the
4px grid, so node names and sublabels land on the guide's 12px node-name and 9px sublabel roles:
label column 188, step slot 152, node 136x84, header 48, lane 108, legend 108.
"""
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram, text_width, snap

# Data-type chip colours (type-data-flow.md section 8). They are the guide's series palette,
# light values, and stay the same in the dark skin (the original dark file keeps them too).
# They are written as draw.io's adaptive light-dark(hex,hex) with the same value twice: the checker
# accepts that form (as in line.py and radar.py) and the chip keeps its light colour in both skins.
CHIP = {'LS': 'series-1', 'DB': 'series-2', 'TB': 'series-3', 'FL': 'series-4'}  # profile roles

LC, SLOT, NW, NH, HEAD, LANE, LEG = 188, 152, 136, 84, 48, 108, 108
OY = 80                                   # room for the eyebrow and title
STEPS = [('01', 'INGEST'), ('02', 'STORE'), ('03', 'TRANSFORM'), ('04', 'ANALYZE'), ('05', 'PUBLISH')]
FOCAL_STEP = 2
LANES = [(('DATA', 'ENGINEER'), 'ENG'), (('DATA', 'SCIENTIST'), 'SCI'), (('ANALYTICS', 'ANALYST'), 'ANL')]
NODES = [  # id, lane, step, title, sub, tool, chip in, chip out, focal
    ('capture', 0, 0, 'Capture Events', 'shop events → batch', 'NiFi ingest', 'LS', 'DB', False),
    ('land', 0, 1, 'Land Records', 'events · orders', 'Object storage', 'DB', 'DB', False),
    ('clean', 1, 2, 'Clean & Model', 'raw → trusted table', 'Trino · notebooks', 'DB', 'TB', True),
    ('curate', 1, 3, 'Curate Metrics', 'conversion · revenue', 'Trino SQL', 'TB', 'TB', False),
    ('publish', 2, 4, 'Publish Dashboard', 'metrics → decisions', 'BI workspace', 'TB', 'FL', False),
]

W = LC + len(STEPS) * SLOT + 36           # 984
H = OY + HEAD + len(LANES) * LANE + LEG   # 560
cx = lambda j: LC + j * SLOT + SLOT // 2  # 264, 416, 568, 720, 872
lane_top = lambda k: OY + HEAD + k * LANE
lane_mid = lambda k: lane_top(k) + LANE // 2


def restyle(d, cid, layer='nodes', **kv):
    """Change style keys of a cell the library already wrote (fills on child chips, label colour)."""
    cells = d.layers[layer]
    for i, cell in enumerate(cells):
        if f'id="{cid}"' in cell:
            m = re.search(r' style="([^"]*)"', cell)
            st = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
            st.update({k.replace('_', ''): v for k, v in kv.items()})
            s = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in st.items())
            cells[i] = cell[:m.start()] + f' style={quoteattr(s)}' + cell[m.end():]
            return cid
    raise KeyError(cid)


def chip(d, parent, cid, x, y, w, h, value, fill, color, size, rx=4):
    """A filled chip as a text cell: a child of its node (moves with it), or top-level when parent is None.
    A '#hex' fill is a series literal and is written as light-dark(hex,hex) so it passes the checker."""
    d.text(x, y, w, h, value, role='eyebrow', color=color, align='center', size=size, bold=True,
           id=cid, parent=parent, mask=True)
    if fill.startswith('#'):
        hexv, a = f'light-dark({fill},{fill})', 1
    else:
        hexv, a = d.skin.color(fill)
    kv = dict(fillColor=hexv, rounded='1', arcSize=str(rx * 2), absoluteArcSize='1', spacingLeft='0', spacingRight='0')
    if a < 1:
        kv['fillOpacity'] = str(round(a * 100))
    return restyle(d, f'{d.slug}-{cid}', 'nodes' if parent else 'top', **kv)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('data-flow' + ('-dark' if dark else ''), W, H, skin=skin, profile='default')
    d.title('Role-scoped analytics pipeline', eyebrow='Data flow · Diagram Design')

    # Background structure: tints on lanes 0 and 2, hairline dividers, label-column border.
    tint = 'ink@0.025' if dark else 'ink@0.018'
    for k in range(0, len(LANES), 2):
        d.shape(f'tint{k}', 0, lane_top(k), W, LANE, fill=tint, stroke='none', layer='zones')
    legend_top = lane_top(len(LANES))
    for k in range(len(LANES) + 1):
        d.line(0, lane_top(k), W, lane_top(k), color='ink@0.12', width=1, id=f'div{k}')
    d.line(LC, lane_top(0), LC, legend_top, color='ink@0.12', width=1, id='div-col')

    # Step header: pill chip with the number, label below. The focal step is accent.
    pill_focal = 'accent@0.22' if dark else 'accent@0.20'
    for j, (num, label) in enumerate(STEPS):
        f = j == FOCAL_STEP
        d.shape(f'step{j}', cx(j) - 20, OY + 8, 40, 20, fill=pill_focal if f else 'ink@0.12', stroke='none', rx=10)
        d.text(cx(j) - 20, OY + 8, 40, 16, num, role='eyebrow', color='accent' if f else 'ink', align='center',
               size=9, bold=True, id=f'step{j}-n')
        d.text(cx(j) - 56, OY + 28, 112, 16, label, role='eyebrow', color='accent' if f else 'muted', align='center',
               size=9, id=f'step{j}-l')

    # Lane labels: two uppercase eyebrow lines centred in the label column.
    for k, ((l1, l2), _) in enumerate(LANES):
        d.text(14, lane_mid(k) - 17, 160, 16, l1, role='eyebrow', color='muted', align='center', size=10.5, id=f'lane{k}-1')
        d.text(14, lane_mid(k) - 1, 160, 16, l2, role='eyebrow', color='muted', align='center', size=10.5, id=f'lane{k}-2')

    # Nodes. Empty cells draw nothing.
    ids = {}
    for nid, k, j, title, sub, tool, cin, cout, focal in NODES:
        x, y = cx(j) - NW // 2, lane_top(k) + 12
        if focal:
            fill, stroke = ('accent@0.12', 'accent') if dark else ('accent@0.07', 'accent')
        else:
            fill, stroke = ('ink@0.04', 'ink@0.20') if dark else ('paper', 'ink@0.25')
        ids[nid] = d.node(nid, x, y, NW, NH, title, sub=[sub, tool], kind=None, fill=fill, stroke=stroke, rx=8)
        restyle(d, f'{ids[nid]}-sub2', fontColor=d.skin.color('soft')[0])    # tool line is soft, sub is muted
        restyle(d, ids[nid], spacingTop='15', **({'strokeWidth': '1.6'} if focal else {}))  # title baseline at y+27
        role_fill = pill_focal if focal else 'ink@0.12'
        chip(d, ids[nid], f'{nid}-role', 5.33, 5.33, 24, 13.33, LANES[k][1], role_fill, 'accent' if focal else 'ink', 8, rx=4)
        chip(d, ids[nid], f'{nid}-in', 5.33, 72, 24, 10.67, cin, CHIP[cin], '#ffffff', 7)
        chip(d, ids[nid], f'{nid}-out', NW - 5.33 - 24, 72, 24, 10.67, cout, CHIP[cout], '#ffffff', 7)

    # Connectors: right edge out, left edge in (same lane) or top in (cross-lane), one bend.
    d.edge(ids['capture'], ids['land'], exit=(1, 0.5), entry=(0, 0.5), width=1.33, hop=False, id='e-capture-land')
    focal_edge = d.edge(ids['land'], ids['clean'], 'raw table', exit=(1, 0.5), entry=(0.5, 0), points=[(cx(2), lane_mid(0))],
                        kind='accent', width=1.6, hop=False, label_pos=-0.48, label_offset=(0, -19), id='e-land-clean')
    restyle(d, focal_edge, 'edges', fontColor=d.skin.color('accent')[0], fontSize='10.5')
    d.edge(ids['clean'], ids['curate'], exit=(1, 0.5), entry=(0, 0.5), width=1.33, hop=False, id='e-clean-curate')
    d.edge(ids['curate'], ids['publish'], exit=(1, 0.5), entry=(0.5, 0), points=[(cx(4), lane_mid(1))],
           kind='link', width=1.33, hop=False, id='e-curate-publish')

    # Legend: three rows (STEPS / DATA TYPE / FLOW), category label right-aligned at x=218.
    def row_label(y, text, i):
        d.text(98, y, 120, 16, text, role='eyebrow', color='muted', align='right', size=9, id=f'leg-l{i}')

    def leg_text(x, y, text, i):
        d.text(x, y, snap(text_width(text, 9) + 8), 16, text, role='node-name', size=9, bold=False, color='muted', id=f'leg-t{i}')

    ry = [legend_top + 12, legend_top + 38, legend_top + 66]
    row_label(ry[0], 'STEPS', 0)
    for j, ((num, label), x) in enumerate(zip(STEPS, (240, 364, 480, 624, 756))):
        f = j == FOCAL_STEP
        d.shape(f'leg-step{j}', x, ry[0], 32, 16, fill=pill_focal if f else 'ink@0.12', stroke='none', rx=8)
        d.text(x, ry[0], 32, 16, num, role='eyebrow', color='accent' if f else 'ink', align='center', size=9, bold=True,
               id=f'leg-step{j}-n')
        leg_text(x + 44, ry[0], label.title(), f's{j}')

    row_label(ry[1], 'DATA TYPE', 1)
    for code, label, x in (('LS', 'Stream', 240), ('DB', 'Dataset', 336), ('TB', 'Table', 444), ('FL', 'Dashboard', 540)):
        # Same size as the node chips (24x10.67), so the legend matches the chips it explains.
        chip(d, None, f'leg-chip-{code}', x, ry[1] + 2.67, 24, 10.67, code, CHIP[code], '#ffffff', 7)
        leg_text(x + 30, ry[1], label, f'c{code}')
    leg_text(668, ry[1], 'left chip = input · right chip = output', 'hint')

    row_label(ry[2], 'FLOW', 2)
    for i, (x, kind, w, label) in enumerate(((240, 'default', 1.33, 'Standard handoff'), (432, 'accent', 1.6, 'Focal handoff'),
                                             (612, 'link', 1.33, 'Published output'))):
        d.edge(None, None, src_point=(x, ry[2] + 8), dst_point=(x + 32, ry[2] + 8), kind=kind, width=w, hop=False,
               id=f'leg-flow{i}')
        leg_text(x + 43, ry[2], label, f'f{i}')
    return d


if __name__ == '__main__':
    run(build)
