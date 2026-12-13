"""Streamgraph: port of diagram-design assets/example-streamgraph.html (+ -dark).

Weekly CI build minutes by pipeline over twelve weeks, stacked on a symmetric baseline (every
period centred on y=230) at one shared 1.25px per minute, so the envelope height is the weekly
total. Boundaries are Catmull-Rom smoothed (control points at 1/6 chord, end points duplicated)
with every on-curve vertex on its true stacked value. End-to-end is the focal layer (accent);
the rest ride an ink opacity ramp, strongest tone on the largest layer. Totals live in the legend.
"""
from _common import run
from ddio import Diagram
from line import OY, label, rotated_caption

XS = [80 + 80 * i for i in range(12)]
MID, SCALE = 230, 1.25
# Stack order bottom -> top (largest totals innermost, fixed for the whole figure): name, values, fill.
LAYERS = [
    ('Docs', [8, 9, 7, 6, 0, 0, 5, 7, 8, 8, 9, 9], 'ink@0.30', 'paused'),
    ('Integration', [34, 36, 38, 42, 44, 47, 49, 52, 54, 56, 59, 61], 'ink@0.62', None),
    ('Unit', [58, 60, 62, 61, 64, 66, 65, 68, 70, 69, 72, 74], 'ink@0.78', None),
    ('End-to-end', [12, 15, 19, 26, 34, 45, 58, 72, 85, 96, 108, 118], 'accent', 'focal'),
    ('Lint', [12, 12, 13, 12, 13, 14, 13, 14, 14, 15, 15, 16], 'ink@0.46', None),
]
LEGEND = [('End-to-end', 40), ('Unit', 264), ('Integration', 424), ('Lint', 624), ('Docs', 784)]
SOURCE = ('BUILD MINUTES PER WEEK BY PIPELINE · WEEKLY BUCKETS · SYMMETRIC BASELINE, '
          'ENVELOPE HEIGHT = WEEKLY TOTAL · ILLUSTRATIVE FIGURES, NOT A MEASURED PROJECT')


def boundaries():
    """Boundary y per period, from the stack bottom (index 0) up to the envelope top (index 5)."""
    totals = [sum(v[i] for _, v, *_ in LAYERS) for i in range(len(XS))]
    out = [[MID + t * SCALE / 2 for t in totals]]
    for _, vals, *_ in LAYERS:
        out.append([y - v * SCALE for y, v in zip(out[-1], vals)])
    return [[round(y, 1) for y in row] for row in out]  # vertices rounded first, as the original


def catmull(pts):
    """Cubic segments through pts, control points at 1/6 chord, end points duplicated."""
    n, segs = len(pts), []
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        segs.append((c1, c2, p2))
    return segs


def layer_path(d, id, top, bot, fill):
    """Closed region: top boundary left to right, then the bottom boundary back. Absolute page
    coordinates go into a stencil box spanning the full plot band (x 80..960, y 40..420)."""
    bx, by, bw, bh = 80, 40 + OY, 880, 380
    loc = lambda p: (round(p[0] - bx, 1), round(p[1] + OY - by, 1))
    tp = [(x, y) for x, y in zip(XS, top)]
    bp = [(x, y) for x, y in zip(XS, bot)][::-1]
    cmds = [('M', *loc(tp[0]))]
    for c1, c2, p in catmull(tp):
        cmds.append(('C', *loc(c1), *loc(c2), *loc(p)))
    cmds.append(('L', *loc(bp[0])))
    for c1, c2, p in catmull(bp):
        cmds.append(('C', *loc(c1), *loc(c2), *loc(p)))
    cmds.append(('Z',))
    d.path(id, bx, by, bw, bh, cmds, fill=fill, stroke='paper', stroke_width=1)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('streamgraph' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Where the extra build minutes went', eyebrow='Streamgraph · Diagram Design')

    rotated_caption(d, 'ytitle', 24, 230 + OY, 'BUILD MINUTES PER WEEK')

    b = boundaries()
    assert [round(b[k][0], 1) for k in range(6)] == [307.5, 297.5, 255, 182.5, 167.5, 152.5]  # original W01
    for k, (name, _, fill, _) in enumerate(LAYERS):
        layer_path(d, f'layer-{name}', b[k + 1], b[k], fill)

    # One landmark: the week End-to-end passes Unit (W08).
    d.line(640, 52 + OY, 640, 92 + OY, color='ink@0.35', width=1, id='landmark', layer='top')
    label(d, 640, 44 + OY, 120, 'END-TO-END PASSES UNIT', 'eyebrow', 'muted', 7, bold=False, id='landmark-t')

    for i, x in enumerate(XS):
        label(d, x, 440 + OY, 32, f'W{i + 1:02d}', 'arrow-label', 'muted', 8, id=f'period{i}')

    # Legend: 16x8 area keys, one per layer with its total (sum of the declared values).
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    label(d, 960, 478 + OY, 760, SOURCE, 'arrow-label', 'muted', 8, align='right', id='source')
    spec = {name: (vals, fill, note) for name, vals, fill, note in LAYERS}
    for i, (name, x) in enumerate(LEGEND):
        vals, fill, note = spec[name]
        d.shape(f'legend-k{i}', x, 488 + OY, 16, 8, fill=fill, stroke='none', layer='top')
        text = f'{name} · {sum(vals)} min' + (f' · {note}' if note else '')
        label(d, x + 24, 496 + OY, 152, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
