"""DP integration: port of diagram-design assets/example-dp-integration.html.

Coordinates are the original SVG's (viewBox 1200x664), shifted down by OY=80 for the on-canvas title.

Library gaps worked around here (ddio is frozen):
- edge() labels are always `soft`; the original's protocol labels are `accent`. relabel() recolours the
  label of the edge just added, so labels stay attached to their edges.
- zone() left-aligns its label; the original centres DATA PLATFORM, so it is a masked text().
- legend() is fixed to "LEGEND" + node kinds; the original's TYPE KEY strip is built by hand.
- path() icons cannot be child cells, so they are top-level 16x16 cells and do not follow a dragged box.
- The footers' custom colours (series-4 rust, series-2 slate) are not profile roles and fail the palette
  check. Accent is reserved for the two focal surfaces, so identity uses a neutral family (muted / ink) and
  logging the link family at the same opacities.
- node() fixes the name-to-sublabel pitch, so side and focal nodes get an empty name and child text cells
  placed at the original baselines.
- zone() fixes strokeWidth at 0.8; the original zone stroke is 1, so the zone cell is patched to 1.
- node(tag=) badges are narrower (36 / 24 px), at y=6 and 40% stroke opacity; the original is 44 / 32 px,
  y=8, 50%. Left as is.
- draw.io has no paper masks under translucent boxes: the Orchestrator bar is filled `paper-2`
  (a near match for ink@0.05 on paper) so the CRM route hides behind it, and the identity footer sits on
  a paper mask so the logging AUTH line passes under it, as in the original.
"""
import math
from _common import run
from ddio import Diagram, text_width, snap

OY = 80

ICONS = {  # original <g id="ico-*"> paths, shifted +8 into a 16x16 local box
    'db': [('M', 1, 3), ('A', 7, 3, 0, 1, 1, 15, 3), ('A', 7, 3, 0, 1, 1, 1, 3), ('M', 1, 3), ('L', 1, 13),
           ('C', 1, 15, 15, 15, 15, 13), ('L', 15, 3), ('M', 1, 8), ('C', 1, 10, 15, 10, 15, 8)],
    'file': [('M', 2, 0), ('L', 10, 0), ('L', 14, 4), ('L', 14, 16), ('L', 2, 16), ('Z',),
             ('M', 10, 0), ('L', 10, 4), ('L', 14, 4)],
    'stream': [('M', 0, 3), ('L', 10, 3), ('M', 4, 8), ('L', 16, 8), ('M', 0, 13), ('L', 10, 13),
               ('M', 8, 0), ('L', 11, 3), ('L', 8, 6), ('M', 14, 5), ('L', 17, 8), ('L', 14, 11),
               ('M', 8, 10), ('L', 11, 13), ('L', 8, 16)],
    'chart': [('M', 0, 16), ('L', 16, 16), ('M', 2, 14), ('L', 2, 8), ('L', 6, 8), ('L', 6, 14),
              ('M', 8, 14), ('L', 8, 1), ('L', 12, 1), ('L', 12, 14), ('M', 14, 14), ('L', 14, 5), ('L', 17, 5)],
    'notebook': [('M', 3, 0), ('L', 13, 0), ('Q', 15, 0, 15, 2), ('L', 15, 14), ('Q', 15, 16, 13, 16), ('L', 3, 16),
                 ('Q', 1, 16, 1, 14), ('L', 1, 2), ('Q', 1, 0, 3, 0), ('Z',),
                 ('M', 5, 0), ('L', 5, 16), ('M', 8, 5), ('L', 12, 5), ('M', 8, 9), ('L', 12, 9)],
    'api': [('M', 5, 0), ('C', 2, 0, 2, 2, 2, 4), ('L', 2, 6), ('C', 2, 8, 1, 8, -1, 8), ('C', 1, 8, 2, 8, 2, 10),
            ('L', 2, 12), ('C', 2, 14, 2, 16, 5, 16),
            ('M', 11, 0), ('C', 14, 0, 14, 2, 14, 4), ('L', 14, 6), ('C', 14, 8, 15, 8, 17, 8), ('C', 15, 8, 14, 8, 14, 10),
            ('L', 14, 12), ('C', 14, 14, 14, 16, 11, 16)],
    'key': [('M', 0, 8), ('A', 4, 4, 0, 1, 1, 8, 8), ('A', 4, 4, 0, 1, 1, 0, 8),
            ('M', 8, 8), ('L', 17, 8), ('M', 14, 8), ('L', 14, 11), ('M', 11, 8), ('L', 11, 10)],
    'log': [('M', 0, 14), ('L', 16, 14), ('M', 2, 11), ('L', 5, 7), ('L', 8, 9), ('L', 12, 2), ('L', 15, 4)],
}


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


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('dp-integration' + ('-dark' if dark else ''), 1200, 664 + OY, skin=skin, profile='default')
    d.title('Generic data platform integration topology', eyebrow='DP Integration · Diagram Design')
    accent_hex = d.skin.color('accent')[0]

    def relabel(eid):
        """Recolour an edge label to accent (edge() fixes labels to soft)."""
        lyr = d.layers['edges']
        i = next(k for k, c in enumerate(lyr) if f'id="{eid}"' in c or f"id='{eid}'" in c)
        new = lyr[i].replace(f'fontColor={d._font_color("soft")};', f'fontColor={accent_hex};')
        assert new != lyr[i], f'relabel: no soft label colour found on {eid}'
        lyr[i] = new

    def icon(name, x, y, color):
        d.path(f'ico-{name}-{x}-{y}', x, y, 16, 16, ICONS[name], fill='none', stroke=color, stroke_width=1.2)

    def named(cid, name, sub, ny, sy, w=160):
        """Centred name + sublabel as child cells at the original baselines (node() fixes the pitch)."""
        d.text(8, ny, w - 16, 16, name, role='node-name', color='ink', align='center', parent=cid, id=f'{cid}-name')
        d.text(8, sy, w - 16, 12, sub, role='sublabel', color='muted', align='center', parent=cid, id=f'{cid}-sub')

    # Mode-dependent treatments (type reference §6)
    side_fill, side_stroke = ('ink@0.06', 'ink@0.30') if dark else ('muted@0.06', 'soft')
    zone_fill = 'ink@0.04' if dark else 'ink@0.025'
    focal_fill = 'accent@0.12' if dark else 'accent@0.08'

    # Platform zone, label centred and paper-masked across the top border
    zone = d.zone('platform', 260, 72 + OY, 696, 336, fill=zone_fill, stroke='ink@0.32')
    zl = d.layers['zones']  # zone() fixes strokeWidth=0.8; the original zone stroke is 1
    zi = next(k for k, c in enumerate(zl) if f'id="{zone}"' in c)
    assert 'strokeWidth=0.8;' in zl[zi], 'zone stroke patch: strokeWidth=0.8 not found'
    zl[zi] = zl[zi].replace('strokeWidth=0.8;', 'strokeWidth=1;')
    # Paper masks under the REST / EVENTS labels break the zone border behind them, as in the original
    d.shape('rest-mask', 252, 104 + OY, 44, 12, fill='paper', stroke='none', rx=2, layer='zones')
    d.shape('events-mask', 248, 280 + OY, 56, 12, fill='paper', stroke='none', rx=2, layer='zones')
    d.text(548, 68 + OY, 120, 16, 'DATA PLATFORM', role='eyebrow', color='soft', align='center', mask=True,
           id='platform-label')

    # Sources and consumers (160x64, stride 88)
    sources = [('crm', 'CRM', 'customer records', 'db'), ('pos', 'POS exports', 'daily CSV batches', 'file'),
               ('events', 'Event stream', 'near-real-time events', 'stream')]
    consumers = [('bi', 'BI tool', 'dashboards · reports', 'chart'), ('nb', 'Notebooks', 'Python · exploration', 'notebook'),
                 ('api', 'Partner API', 'scoped data products', 'api')]
    ids = {}
    for col_x, items in ((40, sources), (1000, consumers)):
        for k, (nid, name, sub, ico) in enumerate(items):
            y = 92 + k * 88 + OY
            ids[nid] = d.node(nid, col_x, y, 160, 64, '', kind=None, fill=side_fill, stroke=side_stroke)
            named(ids[nid], name, sub, 16, 39)
            icon(ico, col_x + 16, y + 24, 'muted')

    # Platform: orchestration bar (not focal) over the two focal surfaces
    bar = d.node('orch', 276, 116 + OY, 664, 44, 'Orchestrator', sub='schedules · retries · lineage', kind=None,
                 fill='paper-2', stroke='ink@0.32')
    d.shape('orch-tag', 288, 128 + OY, 32, 12, fill='none', stroke='soft@0.5', rx=2, value='DAG', role='eyebrow',
            color='soft', extra={'fontSize': '7'})
    store = d.node('store', 400, 176 + OY, 160, 72, '', kind='focal', fill=focal_fill, tag='STORE')
    named(store, 'Object storage', 'versioned data objects', 26, 47)
    query = d.node('query', 656, 176 + OY, 160, 72, '', kind='focal', fill=focal_fill, tag='SQL')
    named(query, 'Query engine', 'federated SQL access', 26, 47)

    # Layer-wide footer services (identity on a paper mask so the logging AUTH line passes under it)
    footers = [('idp', 'Identity provider', 'SSO · service identities · policy groups', 'key', 'neutral'),
               ('logs', 'Centralized logging', 'platform events · audit trail · retention', 'log', 'link')]
    fids = []
    for k, (fid, name, sub, ico, c) in enumerate(footers):
        y = 460 + k * 64 + OY
        if k == 0:
            d.shape(f'{fid}-mask', 40, y, 1120, 56, fill='paper', stroke='none', rx=6)
        if c == 'neutral':  # identity: a non-accent family (accent is reserved for the focal pair)
            fill, stroke, tc = ('ink@0.06', 'ink@0.30', 'ink') if dark else ('muted@0.06', 'muted@0.35', 'ink')
        else:
            fill, stroke, tc = f'{c}@{0.10 if dark else 0.06}', f'{c}@{0.45 if dark else 0.35}', c
        cid = d.node(fid, 40, y, 1120, 56, '', kind=None, fill=fill, stroke=stroke)
        fids.append(cid)
        d.text(56, 15, 400, 16, name, role='node-name', color=tc, parent=cid, id=f'{fid}-name')
        d.text(56, 33, 400, 12, sub, role='sublabel', color='muted', parent=cid, id=f'{fid}-sub')
        icon(ico, 64, y + 20, tc)

    # Connectors: every source -> object storage, every query engine -> consumer is primary (accent 1.4)
    def primary(src, dst, pts, label, lc, exit, entry, eid):
        lp, off = label_at(pts, *lc)
        e = d.edge(src, dst, label, points=pts[1:-1], exit=exit, entry=entry, kind='accent', width=1.4,
                   label_pos=lp, label_offset=off, hop=False, id=eid)
        relabel(e)

    y = lambda v: v + OY
    primary(ids['crm'], store, [(200, y(124)), (368, y(124)), (368, y(188)), (400, y(188))], 'REST', (274, y(110)),
            (1, 0.5), (0, 1 / 6), 'e-crm')
    primary(ids['pos'], store, [(200, y(212)), (400, y(212))], 'CSV', (296, y(198)), (1, 0.5), (0, 0.5), 'e-pos')
    primary(ids['events'], store, [(200, y(300)), (368, y(300)), (368, y(236)), (400, y(236))], 'EVENTS', (276, y(286)),
            (1, 0.5), (0, 5 / 6), 'e-events')
    primary(store, query, [(560, y(212)), (656, y(212))], 'READ', (608, y(198)), (1, 0.5), (0, 0.5), 'e-read')
    primary(query, ids['bi'], [(816, y(188)), (968, y(188)), (968, y(124)), (1000, y(124))], 'JDBC', (880, y(174)),
            (1, 1 / 6), (0, 0.5), 'e-bi')
    primary(query, ids['nb'], [(816, y(212)), (1000, y(212))], 'KERNEL', (900, y(198)), (1, 0.5), (0, 0.5), 'e-nb')
    primary(query, ids['api'], [(816, y(236)), (968, y(236)), (968, y(300)), (1000, y(300))], 'HTTPS', (884, y(222)),
            (1, 5 / 6), (0, 0.5), 'e-api')

    # Trigger drops from the bar (muted, dashed 4 3, unlabelled)
    for tgt, x in ((store, 480), (query, 736)):
        d.edge(bar, tgt, exit=((x - 276) / 664, 1), entry=(0.5, 0), dashed='4 3', width=1, hop=False,
               id=f'e-trig-{x}')

    # AUTH: each footer to the zone's bottom edge, never to a component
    for k, (fid, x, lx) in enumerate(((fids[0], 592, 564), (fids[1], 624, 652))):
        fy = 460 + k * 64 + OY
        pts = [(x, fy), (x, y(408))]
        lp, off = label_at(pts, lx, y(426))
        e = d.edge(fid, zone, 'AUTH', exit=((x - 40) / 1120, 0), entry=((x - 260) / 696, 1), kind='accent',
                   dashed='5 4', width=1.2, label_pos=lp, label_offset=off, hop=False, id=f'e-auth-{k}')
        relabel(e)

    # TYPE KEY strip
    d.line(40, y(608), 1160, y(608), color='rule', width=0.8, id='key-rule', layer='top')
    d.text(40, y(618), 80, 12, 'TYPE KEY', role='eyebrow', color='muted', id='key-title')
    swatches = [(128, side_fill, side_stroke, 'Source / consumer'), (296, focal_fill, 'accent', 'Focal platform surface'),
                (492, 'paper-2', 'ink@0.32', 'Orchestration')]
    for i, (sx, f, s, label) in enumerate(swatches):
        d.shape(f'key-sw{i}', sx, y(620), 16, 12, fill=f, stroke=s, rx=2, layer='top')
        d.text(sx + 24, y(620), snap(text_width(label, 8) + 4), 12, label, role='node-name', size=8, bold=False,
               color='muted', id=f'key-t{i}')
    for i, (ax, dash, w, label) in enumerate(((640, None, 1.4, 'Primary data path'), (824, '5 4', 1.0, 'Layer-wide service'))):
        d.edge(None, None, src_point=(ax, y(626)), dst_point=(ax + 32, y(626)), kind='accent', dashed=dash or False,
               width=w, hop=False, id=f'key-arrow{i}')
        d.text(ax + 44, y(620), snap(text_width(label, 8) + 4), 12, label, role='node-name', size=8, bold=False,
               color='muted', id=f'key-ta{i}')
    return d


if __name__ == '__main__':
    run(build)
