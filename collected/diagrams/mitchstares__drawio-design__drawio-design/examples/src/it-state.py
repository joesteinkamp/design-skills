"""IT current-state: port of diagram-design assets/example-it-state.html (and -dark).

Coordinates are the original SVG's (viewBox 960x500), shifted down by OY for the on-canvas eyebrow,
title and subtitle. Three phase zones, nine components, eight connected orthogonal edges, a hand-built
legend strip.

Library gaps worked around here (ddio is frozen):
- node() centres its label with 8px side spacing; it-state components are left-aligned beside a 24px
  icon. The node keeps its name as its own label (restyled: align=left, spacingLeft=44), and the sub
  lines are child text cells at x=44 in the original 10px mono.
- node() hardcodes strokeWidth=1; focal boxes are restyled to 1.4 as in the original.
- path() has no parent argument; the icons are reparented into their component box (geometry made
  relative) so they drag with it.
- edge() fixes labels to soft and regular weight; labels are recoloured to the stroke colour and set
  bold (the original's 600 weight).
- zone() puts its eyebrow at x+12; the original masks it at x+20, so the zone is drawn unlabelled and
  the label is a masked text(). The original label colour is ink@0.40; composited text colours fail
  the palette check, so it is ink with draw.io textOpacity=40.
- legend() draws arrowheads and node-kind swatches; the original strip has plain line samples and two
  box swatches, so it is built by hand.
- The survivor component (On-prem RDBMS) is sage (#7c8f6f / #9caf8f) in the original: a series-palette
  literal that is not a profile role and fails the palette check. It uses the muted family at the
  same opacities instead (fill 0.06 / 0.10, stroke 0.45 / 0.55, muted name and icon).
"""
import math
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram

OY = 80
W, H = 960, 500 + OY

ICONS = {  # original <symbol> paths (24x24 viewBox), as absolute commands; extents give the cell box
    'file': ((5, 3, 14, 18), [('M', 14, 3), ('L', 14, 7), ('Q', 14, 8, 15, 8), ('L', 19, 8),
                               ('M', 17, 21), ('L', 7, 21), ('Q', 5, 21, 5, 19), ('L', 5, 5), ('Q', 5, 3, 7, 3),
                               ('L', 14, 3), ('L', 19, 8), ('L', 19, 19), ('Q', 19, 21, 17, 21)]),
    'screen': ((3, 4, 18, 16), [('M', 4, 4), ('L', 20, 4), ('Q', 21, 4, 21, 5), ('L', 21, 15), ('Q', 21, 16, 20, 16),
                                 ('L', 4, 16), ('Q', 3, 16, 3, 15), ('L', 3, 5), ('Q', 3, 4, 4, 4), ('Z',),
                                 ('M', 7, 20), ('L', 17, 20), ('M', 9, 16), ('L', 9, 20), ('M', 15, 16), ('L', 15, 20)]),
    'db': ((4, 3, 16, 18), [('M', 4, 6), ('A', 8, 3, 0, 1, 1, 20, 6), ('A', 8, 3, 0, 1, 1, 4, 6),
                             ('M', 4, 6), ('L', 4, 12), ('C', 4, 13.7, 7.6, 15, 12, 15), ('C', 16.4, 15, 20, 13.7, 20, 12),
                             ('L', 20, 6), ('M', 4, 12), ('L', 4, 18), ('C', 4, 19.7, 7.6, 21, 12, 21),
                             ('C', 16.4, 21, 20, 19.7, 20, 18), ('L', 20, 12)]),
    'users': ((3, 4, 18, 17), [('M', 5, 8), ('A', 4, 4, 0, 1, 1, 13, 8), ('A', 4, 4, 0, 1, 1, 5, 8),
                                ('M', 3, 21), ('L', 3, 19), ('A', 4, 4, 0, 0, 1, 7, 15), ('L', 11, 15),
                                ('A', 4, 4, 0, 0, 1, 15, 19), ('L', 15, 21),
                                ('M', 16, 4.5), ('A', 4, 4, 0, 0, 1, 16, 11.5),
                                ('M', 18, 15), ('A', 4, 4, 0, 0, 1, 21, 19), ('L', 21, 21)]),
}

# id, x, y, w, h, name, sub lines, kind, icon, name baseline offset, sub baseline offsets
NODES = [
    ('pos', 36, 80, 216, 56, 'Point-of-Sale Exports', ['nightly · CSV'], 'standard', 'file', 26, [42]),
    ('web', 36, 168, 216, 56, 'Online Store Export', ['orders · flat file'], 'standard', 'file', 26, [42]),
    ('supplier', 36, 256, 216, 56, 'Supplier Price Lists', ['external · XLSX'], 'external', 'file', 26, [42]),
    ('drive', 340, 80, 264, 68, 'Shared Drive', ['no version control', 'department folders'], 'focal', 'file', 28, [44, 60]),
    ('sheets', 340, 232, 264, 72, 'Spreadsheet Handoffs', ['local workbooks · macros', 'manual reconciliation'],
     'standard', 'screen', 30, [46, 60]),
    ('rdbms', 340, 344, 264, 56, 'On-prem RDBMS', ['inventory · finance'], 'survivor', 'db', 26, [42]),
    ('portal', 704, 80, 208, 60, 'Reporting Portal', ['manual refresh'], 'focal', 'screen', 28, [44]),
    ('packs', 704, 216, 208, 56, 'Email Report Packs', ['weekly · PDF'], 'standard', 'file', 26, [42]),
    ('managers', 704, 344, 208, 56, 'Regional Managers', ['12 store regions'], 'external', 'users', 26, [42]),
]
ZONES = [('collection', 16, 256, 'COLLECTION', 92), ('processing', 292, 360, 'PROCESSING', 92),
         ('dissemination', 672, 272, 'DISSEMINATION', 116)]


def label_at(pts, cx, cy):
    """draw.io label_pos (-1..1 along the route) and offset that put a label centre at (cx, cy)."""
    segs = list(zip(pts, pts[1:]))
    total = sum(math.dist(a, b) for a, b in segs)
    best, run_len = None, 0.0
    for a, b in segs:
        L = math.dist(a, b)
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((cx - a[0]) * (b[0] - a[0]) + (cy - a[1]) * (b[1] - a[1])) / (L * L)))
        p = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        dd = math.dist(p, (cx, cy))
        if best is None or dd < best[0]:
            best = (dd, run_len + t * L, p)
        run_len += L
    _, s, p = best
    return round(2 * s / total - 1, 3), (round(cx - p[0]), round(cy - p[1]))


def _find(d, cid):
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if f'id="{cid}"' in cell:
                return layer, i
    raise KeyError(cid)


def restyle(d, cid, **kv):
    """Change style keys of a cell the library already wrote."""
    layer, i = _find(d, cid)
    cell = layer[i]
    m = re.search(r' style="([^"]*)"', cell)
    st = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
    st.update(kv)
    s = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in st.items())
    layer[i] = cell[:m.start()] + f' style={quoteattr(s)}' + cell[m.end():]
    return cid


def reparent(d, cid, parent, px, py):
    """Make a top-level cell a child of `parent` (geometry relative to the parent's origin)."""
    layer, i = _find(d, cid)
    cell = layer[i].replace('parent="1"', f'parent={quoteattr(parent)}', 1)
    cell = re.sub(r'<mxGeometry x="([-\d.]+)" y="([-\d.]+)"',
                  lambda m: f'<mxGeometry x="{float(m.group(1)) - px:g}" y="{float(m.group(2)) - py:g}"', cell, count=1)
    layer[i] = cell


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('it-state' + ('-dark' if dark else ''), W, H, skin=skin, profile='default')
    d.title('Legacy retail reporting landscape', eyebrow='IT current-state · Northwind Retail', x=16)
    d.text(16, 80, 800, 20, 'File exports, desktop spreadsheets, and manual publication before a shared data platform.',
           role='node-name', size=14, bold=False, color='muted', id='subtitle')
    y = lambda v: v + OY

    # Phase zones (labels on a paper-masked break in the top border)
    for zid, zx, zw, label, mw in ZONES:
        d.zone(zid, zx, y(52), zw, 360, fill='ink@0.04' if dark else 'ink@0.02',
               stroke='ink@0.14' if dark else 'ink@0.10')
        restyle(d, d.text(zx + 20, y(44), mw, 16, label, role='eyebrow', color='ink', mask=True, id=f'{zid}-label'),
                textOpacity='40')

    # Component treatments (type-it-state.md section 2.2 / 6)
    # Dark: 'none' lets the zone tint (ink@0.04) show through, which equals the original's
    # paper node-mask + ink@0.04 fill; ink@0.04 here would stack on the zone tint (~8%).
    white = 'none' if dark else '#ffffff'
    treat = {  # fill, stroke, dashed, name colour, icon colour, first sub colour
        'standard': (white, 'ink@0.32' if dark else 'ink', None, 'ink', 'ink', 'muted'),
        'external': (white, 'muted', '4 3', 'ink', 'muted', 'muted'),
        'focal': ('accent@0.12' if dark else 'accent@0.07', 'accent', None, 'ink', 'accent', 'accent'),
        'survivor': ('muted@0.10' if dark else 'muted@0.06', 'muted@0.55' if dark else 'muted@0.45', None,
                     'muted', 'muted', 'muted'),
    }
    ids = {}
    for nid, x, ny, w, h, name, subs, kind, ico, nb, sbs in NODES:
        fill, stroke, dash, nc, ic, sc0 = treat[kind]
        cid = d.node(nid, x, y(ny), w, h, name, kind=None, fill=fill, stroke=stroke, dashed=dash or None,
                     name_color=nc, align='left')
        restyle(d, cid, spacingLeft='44', spacingTop=f'{nb - 16:g}', **({'strokeWidth': '1.4'} if kind == 'focal' else {}))
        ids[nid] = cid
        for k, (t, sb) in enumerate(zip(subs, sbs)):
            d.text(44, sb - 11, w - 52, 14, t, role='sublabel', size=10, color=sc0 if k == 0 else 'muted',
                   parent=cid, id=f'{nid}-sub{k + 1}')
        (ex, ey, ew, eh), cmds = ICONS[ico]
        local = [(c[0],) + tuple(v - (ex if j % 2 == 0 else ey) for j, v in enumerate(c[1:])) if c[0] in 'MLQC'
                 else (c[:6] + (c[6] - ex, c[7] - ey) if c[0] == 'A' else c) for c in cmds]
        iid = d.path(f'{nid}-icon', x + 12 + ex, y(ny) + {56: 16, 60: 20, 68: 20, 72: 24}[h] + ey, ew, eh, local, fill='none', stroke=ic,
                     stroke_width=1.5)
        reparent(d, iid, cid, x, y(ny))

    # Connectors: (src, dst, route in original coords, exit, entry, style, dashed, label, label centre)
    stroke = {'link': ('link', 1.2), 'accent': ('accent', 1.4), 'neutral': ('default', 1.0)}
    CONN = [
        ('pos', 'drive', [(252, 108), (340, 108)], (1, 0.5), (0, 28 / 68), 'link', False, 'CSV', (280, 94)),
        ('web', 'drive', [(252, 196), (316, 196), (316, 124), (340, 124)], (1, 0.5), (0, 44 / 68), 'link', False,
         'EXPORT', (286, 182)),
        ('supplier', 'drive', [(252, 284), (332, 284), (332, 140), (340, 140)], (1, 0.5), (0, 60 / 68), 'link', True,
         'XLSX', (282, 270)),
        ('drive', 'sheets', [(472, 148), (472, 232)], (0.5, 1), (0.5, 0), 'accent', True, 'COPY', (498, 164)),
        ('sheets', 'rdbms', [(472, 304), (472, 344)], (0.5, 1), (0.5, 0), 'neutral', False, 'LOAD', (498, 320)),
        ('sheets', 'portal', [(604, 268), (662, 268), (662, 64), (808, 64), (808, 80)], (1, 0.5), (0.5, 0), 'accent',
         False, 'XLSX', (634, 254)),
        ('portal', 'packs', [(808, 140), (808, 216)], (0.5, 1), (0.5, 0), 'link', False, 'PDF', (832, 156)),
        ('packs', 'managers', [(808, 272), (808, 344)], (0.5, 1), (0.5, 0), 'link', True, 'EMAIL', (838, 288)),
    ]
    for k, (s, t, route, ex, en, sty, dash, label, (lx, ly)) in enumerate(CONN):
        pts = [(px, y(py)) for px, py in route]
        lp, off = label_at(pts, lx, y(ly))
        kind, wd = stroke[sty]
        e = d.edge(ids[s], ids[t], label, points=pts[1:-1], exit=ex, entry=en, kind=kind, width=wd,
                   dashed='4 3' if dash else False, label_pos=lp, label_offset=off, hop=False, id=f'e{k + 1}-{s}-{t}')
        restyle(d, e, fontColor=d._font_color({'default': 'muted'}.get(kind, kind)), fontStyle='1', spacing='4')

    # Legend strip (only the styles the diagram uses)
    d.line(16, y(440), 944, y(440), color='rule', width=0.8, id='legend-rule', layer='top')
    d.text(16, y(452), 48, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    d.line(80, y(456), 104, y(456), color='link', width=1.2, id='legend-flow', layer='top')
    d.text(112, y(452), 64, 12, 'data flow', role='eyebrow', color='muted', id='legend-flow-t')
    d.line(208, y(456), 232, y(456), color='accent', width=1.4, id='legend-pain', layer='top')
    d.text(240, y(452), 72, 12, 'pain-point', role='eyebrow', color='muted', id='legend-pain-t')
    d.shape('legend-ext', 372, y(452), 16, 12, fill='ink@0.04' if dark else white, stroke='muted', dashed='4 3', rx=2, stroke_width=0.8, layer='top')
    d.text(396, y(452), 64, 12, 'external', role='eyebrow', color='muted', id='legend-ext-t')
    d.shape('legend-focal', 492, y(452), 16, 12, fill='accent@0.12' if dark else 'accent@0.07', stroke='accent', rx=2,
            layer='top')
    d.text(516, y(452), 72, 12, 'bottleneck', role='eyebrow', color='muted', id='legend-focal-t')
    return d


if __name__ == '__main__':
    run(build)
