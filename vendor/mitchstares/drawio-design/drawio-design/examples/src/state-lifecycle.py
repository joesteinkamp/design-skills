"""State lifecycle phase map: port of diagram-design assets/example-state-lifecycle.html (and -dark).

Coordinates are the original SVG's (viewBox 1000x520), shifted down by OY for the on-canvas eyebrow and
title. Three horizontal bands (wait / recovery, primary phases, terminal outcomes), nine states as real
node() vertices, ten connected orthogonal transitions with explicit bend points.

Grid adjustments (the checker wants top-level vertices on the 4px grid):
- the original boxes are 150 wide; they are 148 here at the original x, except Approval (334 -> 336) and
  Failed (674 -> 676). Every transition keeps the original x/y of its bends; ports are computed from those
  coordinates, so each port stays collinear with its first bend.
- the start dot (r=6 at 34,256) is a child of a 16px transparent anchor vertex the first edge attaches to;
  the Sent ring icon is a child of the Sent box (so it drags with it and does not count as a second focal).

Library gaps worked around here (ddio is frozen):
- node() lays its name and sublabels out itself; the original uses fixed baselines (name +31 / +43,
  sub 8px at +50 on the rail / +58 on tagged states), so the name is restyled (spacingTop) and the sublabels are child text() cells.
- node() draws tags at (8, 6); the original WAIT / RECOVERY / TERMINAL tags sit at (10, 10) with
  per-tag widths and a 45% (dark 50%) muted stroke. Tags are child text() cells restyled with a stroke.
- edge() writes labels in soft at 8px; the original labels are 7px muted (DELIVER accent). Restyled.
- zone() puts its label on a mask across the top border; the band labels here sit inside the band at
  x=40, so the bands are unlabelled zones plus eyebrow text().
- shape() has no parent argument; the dots are reparented (geometry made relative).
Original quirks:
- Both originals (light and dark) set `svg text { font-family: Geist }`, which overrides the mono font attributes, so
  its sublabels and arrow labels render in sans. The port keeps the intended mono roles.
- The EXHAUSTED route runs under the START label mask at x=584, as in the original (no line jump).
- The dot-grid paper texture is omitted (no library support; other ports omit it too).
"""
import math
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram

OY = 80
W, H = 1000, 520 + OY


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


def dot(d, id, cx, cy, r, fill, stroke, anchor, ax, ay):
    """A circle (centre cx, cy, radius r) as a child of an on-grid anchor at (ax, ay)."""
    cid = d.shape(id, cx - r, cy - r, 2 * r, 2 * r, shape='ellipse', fill=fill, stroke=stroke)
    reparent(d, cid, anchor, ax, ay)
    return cid




def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('state-lifecycle' + ('-dark' if dark else ''), W, H, skin=skin, profile='default')
    d.title('Newsletter publication lifecycle', eyebrow='State · Lifecycle phase map')
    y = lambda v: v + OY

    # Bands and their eyebrows (labels inside the band, not on the border)
    band_stroke = 'ink@0.14' if dark else 'ink@0.12'
    d.zone('wait-band', 24, y(44), 952, 120, fill='ink@0.035' if dark else 'muted@0.035', stroke=band_stroke)
    d.zone('terminal-band', 24, y(400), 952, 104, fill='ink@0.035', stroke=band_stroke)
    for k, (t, by) in enumerate((('WAIT / RECOVERY', 64), ('PRIMARY PHASES', 208), ('TERMINAL OUTCOMES', 420))):
        d.text(40, y(by) - 8, 120, 12, t, role='eyebrow', size=8, color='muted', id=f'band-label{k + 1}')

    # States: id, x, y, name, sub, kind, tag, tag width
    treat = {  # fill, stroke, dash, stroke width, name baseline, sub baseline (None fill = backend treatment)
        'phase': (None, None, None, 1, 31, 50),
        'focal': ('accent@0.08', 'accent', None, 1, 31, 50),
        'support': ('paper', 'muted', '5 4', 1, 43, 58),
        'terminal': ('ink@0.04', 'muted', None, 1, 43, 58),
        'failed': ('ink@0.04', 'muted', '3 3', 1.5, 43, 58),
    }
    STATES = [
        ('draft', 64, 220, 'Draft', 'content exists', 'phase', None, 0),
        ('editing', 244, 220, 'Editing', 'owner revises', 'phase', None, 0),
        ('scheduled', 424, 220, 'Scheduled', 'send time set', 'phase', None, 0),
        ('sending', 604, 220, 'Sending', 'provider active', 'phase', None, 0),
        ('sent', 800, 220, 'Sent', 'delivery complete', 'focal', None, 0),
        ('approval', 336, 68, 'Approval', 'editor decision', 'support', 'WAIT', 34),
        ('retry', 604, 68, 'Delivery Retry', 'attempt 1 of 3', 'support', 'RECOVERY', 52),
        ('cancelled', 424, 416, 'Cancelled', 'stopped by owner', 'terminal', 'TERMINAL', 54),
        ('failed', 676, 416, 'Failed', 'retries exhausted', 'failed', 'TERMINAL', 54),
    ]
    BW, BH = 148, 72
    ids, box = {}, {}
    for sid, x, sy, name, sub, kind, tag, tw in STATES:
        fill, stroke, dash, sw, nb, sb = treat[kind]
        cid = d.node(sid, x, y(sy), BW, BH, name, kind='backend' if fill is None else None, fill=fill, stroke=stroke,
                     dashed=dash, rx=8)
        # draw.io puts the baseline ~4px below an SVG baseline at spacingTop + size, hence baseline - size - 4
        restyle(d, cid, spacingTop=f'{nb - 16}', **({'strokeWidth': f'{sw:g}'} if sw != 1 else {}))
        d.text(8, sb - 8, BW - 16, 12, sub, role='sublabel', size=8, color='muted', align='center',
               parent=cid, id=f'{sid}-sub1')
        if tag:
            tc, ta = d.skin.color('muted@0.50' if dark else 'muted@0.45')
            t = d.text(10, 10, tw, 12, tag, role='eyebrow', size=7, color='muted', align='center', parent=cid,
                       id=f'{sid}-tag')
            restyle(d, t, strokeColor=tc, strokeOpacity=f'{round(ta * 100)}', rounded='1', arcSize='4',
                    absoluteArcSize='1')
        ids[sid], box[sid] = cid, (x, y(sy))

    # Sent: end-state ring icon (r=7 outline + r=4 dot at 824,244), children of the Sent box
    dot(d, 'sent-ring', 824, y(244), 7, 'none', 'accent', ids['sent'], *box['sent'])
    dot(d, 'sent-dot', 824, y(244), 4, 'accent', 'none', ids['sent'], *box['sent'])
    # Start: filled ink dot r=6 at (34, 256) inside an on-grid anchor
    ids['start'] = d.shape('start', 28, y(248), 16, 16, fill='none', stroke='none')
    box['start'] = (28, y(248))
    dot(d, 'start-dot', 34, y(256), 6, 'ink', 'none', ids['start'], 28, y(248))

    def port(sid, px, py, w=BW, h=BH):
        bx, by = box[sid]
        if sid == 'start':
            w = h = 16
        return (round((px - bx) / w, 4), round((py - by) / h, 4))

    # Transitions: src, dst, route (original coords), kind, dashed, label, label-mask centre.
    # EXHAUSTED goes before START so START's label mask paints over the EXHAUSTED vertical, as in the original.
    T = [
        ('start', 'draft', [(40, 256), (64, 256)], 'default', False, 'new', (43, 244)),
        ('draft', 'editing', [(212, 256), (244, 256)], 'default', False, 'write', (229, 244)),
        ('editing', 'approval', [(319, 220), (319, 176), (369, 176), (369, 140)], 'default', False, 'submit', (350, 164)),
        ('approval', 'scheduled', [(449, 140), (449, 176), (499, 176), (499, 220)], 'default', False, 'approve', (476, 164)),
        ('retry', 'failed', [(604, 104), (584, 104), (584, 380), (749, 380), (749, 416)], 'default', False, 'exhausted',
         (621, 368)),
        ('scheduled', 'sending', [(572, 256), (604, 256)], 'default', False, 'start', (589, 244)),
        ('sending', 'sent', [(752, 256), (800, 256)], 'accent', False, 'deliver', (777, 244)),
        ('sending', 'retry', [(649, 220), (649, 176), (639, 176), (639, 140)], 'default', True, 'error', (643, 164)),
        ('retry', 'sending', [(719, 140), (719, 188), (709, 188), (709, 220)], 'default', True, 'retry', (721, 186)),
        ('scheduled', 'cancelled', [(499, 292), (499, 416)], 'default', False, 'cancel', (500, 356)),
    ]
    for k, (s, t, route, kind, dash, label, (lx, ly)) in enumerate(T):
        pts = [(px, y(py)) for px, py in route]
        lp, off = label_at(pts, lx, y(ly))
        e = d.edge(ids[s], ids[t], label, points=pts[1:-1], exit=port(s, *pts[0]), entry=port(t, *pts[-1]), kind=kind,
                   width=1.4 if kind == 'accent' else 1.2, dashed=dash, label_pos=lp, label_offset=off, hop=False,
                   id=f't{k + 1}-{s}-{t}')
        # original bends are square (two 10px jogs cannot hold the library's r=8 rounding); labels 7px muted
        restyle(d, e, rounded='0', fontSize='7', fontColor=d.skin.color('accent' if kind == 'accent' else 'muted')[0])
    return d


if __name__ == '__main__':
    run(build)
