"""State machine: port of diagram-design assets/example-state.html (and -dark).

Coordinates are the original SVG's (viewBox 1000x460), shifted down by OY for the on-canvas eyebrow and
title. Four states are real node() vertices; the start dot and the end ring are on-grid anchor vertices
with the visible dot as a child, so every transition is a connected edge and drags with its states.

Library gaps worked around here (ddio is frozen):
- node() centres the name in the node-name role (12px) and lays sublabels out itself. The original names
  are 14px with fixed baselines (+48, subs +64 / +82), so names are restyled (fontSize, spacingTop =
  baseline - size - 4, which matches the SVG baseline) and the sublabels are child text() cells.
- node() draws its tag at (8, 6) with 40% stroke; the original STATE tag sits at (8, 8), 40x12, 0.8px stroke
  at 40% (ink) or 50% (accent, muted). Tags are child text() cells restyled with a stroke.
- edge() writes label colour soft; the original arrow labels are muted (APPROVE accent). Restyled.
- shape() has no parent argument; the dots are reparented into their anchor (geometry made relative).
- A 12px dot centred on the arrow (cx=60) cannot sit on the 4px grid, hence the 16px transparent anchor.
Original quirks:
- The CREATE label (start -> Draft) has its mask inside the Draft box and is painted over by it, so it
  never renders. The port keeps the label and centres it on the 68-120 segment, clear of the box.
- The dot-grid paper texture is omitted (no library support; other ports omit it too).
"""
import math
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram

OY = 80
W, H = 1000, 460 + OY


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
    d = Diagram('state' + ('-dark' if dark else ''), W, H, skin=skin, profile='default')
    d.title('Article lifecycle', eyebrow='State machine · Diagram Design')
    y = lambda v: v + OY

    # States: id, x, y, h, name, subs, fill, stroke, tag stroke, tag text colour
    STATES = [
        ('draft', 120, 160, 80, 'Draft', ['unpublished'], None, None, 'ink@0.40', 'ink'),
        ('review', 340, 160, 80, 'In Review', ['awaiting approval'], None, None, 'ink@0.40', 'ink'),
        ('published', 560, 160, 80, 'Published', ['live on site'], 'accent@0.08', 'accent', 'accent@0.50', 'accent'),
        ('archived', 560, 300, 100, 'Archived', ['noindex · hidden', 'redirect retained'], 'ink@0.05', 'muted',
         'muted@0.50', 'muted'),
    ]
    ids = {}
    for sid, x, sy, h, name, subs, fill, stroke, tstroke, tcol in STATES:
        # ordinary states use the backend treatment (white; paper-2 in dark); the rest are state-specific
        cid = d.node(sid, x, y(sy), 160, h, name, kind='backend' if fill is None else None, fill=fill, stroke=stroke,
                     rx=8)
        restyle(d, cid, fontSize='14', spacingTop='30')  # name baseline at +48 (draw.io: baseline - size - 4)
        for k, (t, sb) in enumerate(zip(subs, (64, 82))):
            d.text(8, sb - 9, 144, 13, t, role='sublabel', color='muted', align='center', parent=cid, id=f'{sid}-sub{k + 1}')
        tc, ta = d.skin.color(tstroke)
        tag = d.text(8, 8, 40, 12, 'STATE', role='eyebrow', size=7, color=tcol, align='center', parent=cid, id=f'{sid}-tag')
        restyle(d, tag, strokeColor=tc, strokeOpacity=f'{round(ta * 100)}', strokeWidth='0.8', rounded='1', arcSize='4',
                absoluteArcSize='1')
        ids[sid] = cid

    # Start: filled ink dot r=6 at (60, 200). End: ring r=8 + filled r=5 at (640, 440).
    ids['start'] = d.shape('start', 52, y(192), 16, 16, fill='none', stroke='none')
    dot(d, 'start-dot', 60, y(200), 6, 'ink', 'none', ids['start'], 52, y(192))
    ids['end'] = d.shape('end', 632, y(432), 16, 16, shape='ellipse', fill='none', stroke='ink')
    dot(d, 'end-dot', 640, y(440), 5, 'ink', 'none', ids['end'], 632, y(432))

    # Transitions: src, dst, route (original coords), exit, entry, kind, width, dashed, label, label centre, curved
    T = [
        # CREATE: the original's mask sits inside the Draft box (painted over); the port moves it onto the
        # 68-120 segment, clear of the box, instead of dropping it.
        ('start', 'draft', [(68, 200), (120, 200)], (1, 0.5), (0, 0.5), 'default', 1.2, False, 'create', (94, 190), False),
        ('draft', 'review', [(280, 200), (340, 200)], (1, 0.5), (0, 0.5), 'default', 1.2, False, 'submit', (312, 190), False),
        ('review', 'published', [(500, 200), (560, 200)], (1, 0.5), (0, 0.5), 'accent', 1.4, False, 'approve', (530, 190), False),
        ('published', 'archived', [(640, 240), (640, 300)], (0.5, 1), (0.5, 0), 'default', 1.2, False, 'expire', (640, 270), False),
        ('archived', 'end', [(640, 400), (640, 432)], (0.5, 1), (0.5, 0), 'default', 1.2, False, 'purge', (640, 422), False),
        # back-transition: the original cubic M420 160 C420 96, 200 96, 200 160 peaks at y=112; draw.io's
        # curved edge uses the waypoints as control points, so they sit at the cubic's peak height.
        ('review', 'draft', [(420, 160), (420, 112), (200, 112), (200, 160)], (0.5, 0), (0.5, 0), 'default', 1.2, True,
         'reject · revise', (316, 98), True),
    ]
    for k, (s, t, route, ex, en, kind, wd, dash, label, lc, curved) in enumerate(T):
        pts = [(px, y(py)) for px, py in route]
        lp, off = label_at(pts, lc[0], y(lc[1])) if label else (0, (0, 0))
        e = d.edge(ids[s], ids[t], label, points=pts[1:-1], exit=ex, entry=en, kind=kind, width=wd, dashed=dash,
                   label_pos=lp, label_offset=off, hop=False, curved=curved, id=f't{k + 1}-{s}-{t}')
        if label:
            restyle(d, e, fontColor=d.skin.color('accent' if kind == 'accent' else 'muted')[0])
    return d


if __name__ == '__main__':
    run(build)
