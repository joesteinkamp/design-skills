"""Process: port of diagram-design assets/example-process.html (and -dark).

The original viewBox is 1064x436 with 5-9px type. Like data-flow.py, this port draws it at about 4/3
scale, re-snapped to the 4px grid, so node names and sublabels land on the guide's 12px node-name and
9px sublabel roles: label column 188, step slot 152, node 136x84, header 48, lane 108, legend 108.
"""
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram, text_width, snap

# Data-type chips (type-process.md section 8). The original fills them with the guide's series palette
# (DB dusty-blue, LS sage, FL rust-brown, TB mustard, WB slate) with white code text, and its dark file
# keeps the same light values. Same policy as data-flow.py: the literals are written as draw.io's
# adaptive light-dark(hex,hex) with the same value twice, which the checker accepts, so each chip keeps
# its hue in both skins. Accent stays focal-only.
CHIP = {'DB': 'series-2', 'LS': 'series-1', 'FL': 'series-4', 'TB': 'series-3', 'WB': 'series-5'}  # profile roles

LC, SLOT, NW, NH, HEAD, LANE, LEG = 188, 152, 136, 84, 48, 108, 108
OY = 80                                   # room for the eyebrow and title
STEPS = ['ORDER', 'VERIFY', 'ALLOCATE', 'PICK', 'PACK', 'PAY', 'RECEIVE', 'CLOSE']
FOCAL_STEP = 2
LANES = [('CUSTOMER', 'CUS'), ('SUPPORT', 'SUP'), ('WAREHOUSE', 'WHS'), ('FINANCE', 'FIN')]
NODES = [  # id, lane, step, title, sub, tool, chip in, chip out, focal
    ('place', 0, 0, 'Place order', 'cart → order', 'storefront', None, 'DB', False),
    ('verify', 1, 1, 'Verify order', 'order → cleared', 'service desk', 'DB', 'DB', False),
    ('allocate', 2, 2, 'Allocate stock', 'order → pick list', 'inventory system', 'DB', 'LS', True),
    ('pick', 2, 3, 'Pick items', 'list → picked', 'handheld scanner', 'LS', 'LS', False),
    ('pack', 2, 4, 'Pack order', 'picked → shipment', 'packing station', 'LS', 'FL', False),
    ('pay', 3, 5, 'Capture payment', 'shipment → receipt', 'payment gateway', 'FL', 'TB', False),
    ('receive', 0, 6, 'Receive shipment', 'receipt → confirmed', 'delivery portal', 'TB', 'WB', False),
    ('close', 1, 7, 'Close order', 'confirmed → closed', 'service desk', 'WB', None, False),
]
EDGES = [  # src, dst, focal
    ('place', 'verify', False), ('verify', 'allocate', True), ('allocate', 'pick', True),
    ('pick', 'pack', False), ('pack', 'pay', False), ('pay', 'receive', False), ('receive', 'close', False),
]

W = LC + len(STEPS) * SLOT + 36           # 1440
H = OY + HEAD + len(LANES) * LANE + LEG   # 668
cx = lambda j: LC + 8 + j * SLOT + NW // 2  # 264, 416, 568, ... (8px gutter inside the content area)
lane_top = lambda k: OY + HEAD + k * LANE
lane_mid = lambda k: lane_top(k) + LANE // 2
ox = lambda x: snap(196 + (x - 148) * SLOT / 112 - 3)   # original content x -> port x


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


def regeom(d, cid, layer='nodes', **kv):
    """Rewrite mxGeometry attributes (x, y, width, height) of a cell the library already wrote."""
    cells = d.layers[layer]
    for i, cell in enumerate(cells):
        if f'id="{cid}"' in cell:
            for k, v in kv.items():
                cell = re.sub(rf'(<mxGeometry[^>]*\b{k}=")[^"]*(")', rf'\g<1>{v}\2', cell, count=1)
            cells[i] = cell
            return cid
    raise KeyError(cid)


def chip(d, parent, cid, x, y, w, h, value, fill, color, size, rx=4):
    """A filled chip as a child text cell, so it moves with its node.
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
    return restyle(d, f'{d.slug}-{cid}', **kv)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('process' + ('-dark' if dark else ''), W, H, skin=skin, profile='default')
    d.title('Order fulfillment across four teams', eyebrow='Process · Diagram Design')

    # Background structure: tints on lanes 0 and 2 (content area only), hairline dividers across the
    # full width, and a stronger label-column border.
    tint = 'ink@0.025' if dark else 'ink@0.018'
    for k in range(0, len(LANES), 2):
        d.shape(f'tint{k}', LC, lane_top(k), W - LC, LANE, fill=tint, stroke='none', layer='zones')
    legend_top = lane_top(len(LANES))
    for k in range(len(LANES) + 1):
        d.line(0, lane_top(k), W, lane_top(k), color='ink@0.12', width=1, id=f'div{k}')
    d.line(LC, lane_top(0), LC, legend_top, color='ink@0.22' if dark else 'ink@0.20', width=1, id='div-col')

    # Step header: round chip with the number, label below. The focal step is accent.
    pill_focal = 'accent@0.22' if dark else 'accent@0.20'
    for j, label in enumerate(STEPS):
        f = j == FOCAL_STEP
        d.shape(f'step{j}', cx(j) - 12, OY + 4, 24, 24, fill=pill_focal if f else 'ink@0.12', stroke='none', rx=12)
        d.text(cx(j) - 12, OY + 4, 24, 24, str(j + 1), role='eyebrow', color='accent' if f else 'ink', align='center',
               size=9, bold=True, id=f'step{j}-n')
        d.text(cx(j) - 56, OY + 32, 112, 12, label, role='eyebrow', color='accent' if f else 'muted', align='center',
               size=8, id=f'step{j}-l')

    # Lane labels: one uppercase eyebrow line centred in the label column.
    for k, (name, _) in enumerate(LANES):
        d.text(12, lane_mid(k) - 8, LC - 24, 16, name, role='eyebrow', color='muted', align='center', size=10.5,
               id=f'lane{k}')

    # Nodes. Empty cells draw nothing.
    ids = {}
    for nid, k, j, title, sub, tool, cin, cout, focal in NODES:
        x, y = cx(j) - NW // 2, lane_top(k) + 12
        if focal:
            fill, stroke = ('accent@0.12', 'accent') if dark else ('accent@0.08', 'accent')
        else:
            fill, stroke = ('ink@0.04', 'ink@0.20') if dark else ('paper', 'ink@0.25')
        ids[nid] = d.node(nid, x, y, NW, NH, title, sub=[sub, tool], kind=None, fill=fill, stroke=stroke, rx=8)
        if not dark and not focal:
            restyle(d, ids[nid], fillColor='#ffffff')                          # light node fill is pure white
        restyle(d, f'{ids[nid]}-sub2', fontColor=d.skin.color('soft')[0])    # tool line is soft, sub is muted
        if focal:
            restyle(d, ids[nid], strokeWidth='1.6')
        # Title keeps the library's spacingTop (baseline ~ +34, scaled original +34.7); the two mono lines
        # move down 5px so their baselines land near +52 and +67 (scaled +53.3 / +69.3), just above the chips.
        regeom(d, f'{ids[nid]}-sub1', y=42)
        regeom(d, f'{ids[nid]}-sub2', y=57)
        role_fill = ('accent@0.26' if dark else 'accent@0.25') if focal else 'ink@0.10'
        chip(d, ids[nid], f'{nid}-role', 5.33, 5.33, 28, 13.33, LANES[k][1], role_fill, 'accent' if focal else 'ink', 8, rx=3)
        for code, side, cxl in ((cin, 'in', 5.33), (cout, 'out', NW - 5.33 - 24)):
            if code:
                chip(d, ids[nid], f'{nid}-{side}', cxl, 72, 24, 10.67, code, CHIP[code], '#ffffff', 7, rx=3)

    # Connectors: exit right, one r=8 bend in the corridor, enter top (down) or bottom (up);
    # same-lane neighbours are a straight right-to-left line. Accent on edges touching the focal node.
    where = {n[0]: (n[1], n[2]) for n in NODES}
    for src, dst, focal in EDGES:
        (ks, js), (kd, jd) = where[src], where[dst]
        kw = dict(kind='accent', width=1.6) if focal else dict(kind='default', width=1.2)
        if ks == kd:
            d.edge(ids[src], ids[dst], exit=(1, 0.5), entry=(0, 0.5), hop=False, id=f'e-{src}-{dst}', **kw)
        else:
            d.edge(ids[src], ids[dst], exit=(1, 0.5), entry=(0.5, 0 if kd > ks else 1),
                   points=[(cx(jd), lane_mid(ks))], hop=False, id=f'e-{src}-{dst}', **kw)

    # Legend: three rows (STEPS / DATA TYPE / FLOW), category keys left-aligned under the label rule.
    def key(y, text, i, x=ox(144)):
        d.text(x, y - 8, snap(text_width(text, 9, mono=True) + 8), 16, text, role='eyebrow', color='muted', size=9,
               id=f'leg-k{i}')

    def leg_text(x, y, text, i, color='muted', align='left', w=None):
        w = w or snap(text_width(text, 10) + 8)
        d.text(x - (w / 2 if align == 'center' else 0), y - 8, w, 16, text, role='node-name', size=10, bold=False,
               color=color, align=align, id=f'leg-t{i}')

    ry = [legend_top + 20, legend_top + 44, legend_top + 72]   # row centre lines (shapes sit on the grid)
    key(ry[0], 'STEPS', 0)
    chips_x = (208, 300, 392, 496, 576, 656, 736, 832)
    labels_x = (248, 340, 432, 532, 612, 692, 780, 872)
    for j, (label, x, tx) in enumerate(zip(STEPS, chips_x, labels_x)):
        f = j == FOCAL_STEP
        d.shape(f'leg-step{j}', ox(x), ry[0] - 12, 24, 24, fill=pill_focal if f else 'ink@0.12', stroke='none', rx=12)
        d.text(ox(x), ry[0] - 12, 24, 24, str(j + 1), role='eyebrow', color='accent' if f else 'ink', align='center',
               size=9, bold=True, id=f'leg-step{j}-n')
        leg_text(ox(tx) + 4, ry[0], label, f's{j}', color='accent' if f else 'muted', align='center', w=80)

    key(ry[1] + 2, 'DATA TYPE', 1)        # share the swatch / label centre line (ry + 2)
    for code, label, x in (('DB', 'DB · records', 220), ('LS', 'LS · task', 328), ('FL', 'FL · document', 428),
                           ('TB', 'TB · transaction', 552), ('WB', 'WB · web status', 688)):
        sid = d.shape(f'leg-chip-{code}', ox(x), ry[1] - 4, 24, 12, fill=CHIP[code], stroke='none', rx=3)
        leg_text(ox(x) + 32, ry[1] + 2, label, f'c{code}')
    key(ry[1] + 2, 'LEFT IN · RIGHT OUT', 'hint', x=ox(856))

    key(ry[2], 'FLOW', 2)
    for i, (x, tx, kind, w, label) in enumerate(((200, 240, 'accent', 1.6, 'Critical handoff'),
                                                 (360, 400, 'default', 1.2, 'Sequential handoff'))):
        d.edge(None, None, src_point=(ox(x), ry[2]), dst_point=(ox(x) + 38, ry[2]), kind=kind, width=w, hop=False,
               id=f'leg-flow{i}')
        leg_text(ox(tx), ry[2], label, f'f{i}')
    return d


if __name__ == '__main__':
    run(build)
