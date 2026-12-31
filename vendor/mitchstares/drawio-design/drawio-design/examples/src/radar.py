"""Radar chart: port of diagram-design assets/example-radar.html (+ -dark).

Storage backends capability radar: 4 backends x 5 workload dimensions on a 0-10 scale, MinIO focal
(accent, 1.8px stroke, vertex dots), the other three in series-1..3 at 1.5px with no dots.

Geometry follows the original exactly (centre (500, 240), R = 160, N = 5, first axis at -90 deg,
clockwise), shifted down by OY = 80 for the on-canvas title. As in the original, every vertex is
integer-rounded from the rounded outer-ring vertex table: center + (v / S) * (outer_i - center).

Chart marks are plain geometry, not connected edges: rings and series polygons are closed path()
polygons, spokes are plain lines, focal dots are small path() circles. Each path sits in a
grid-aligned box that encloses it, with local coordinates offset so the drawn points stay exact.
Series colours are the style guide's series palette literals (light / dark values), because the
parser does not read that table.
"""
import math

from _common import run
from ddio import Diagram, text_width

OY = 80                                    # title band; every original y is shifted down by this
CX, CY, R, S = 500, 240 + OY, 160, 10
AXES = ['Small-file handling', 'Large-object reads', 'Write throughput',
        'Operational simplicity', 'Iceberg integration']
# (name, values, light colour, dark colour); non-focal smallest area first, focal last.
SERIES = [
    ('Ceph', [7, 7, 7, 4, 6], 'series-2', 'series-2'),                 # series-2 dusty-blue
    ('Google Cloud Storage', [6, 9, 8, 6, 7], 'series-3', 'series-3'),  # series-3 mustard
    ('Amazon S3', [6, 10, 9, 5, 8], 'series-1', 'series-1'),            # series-1 sage
]
FOCAL = ('MinIO', [9, 8, 9, 9, 9])
LEGEND = [('MinIO · recommended', None, 40), ('Amazon S3', 2, 220), ('Ceph', 0, 344),
          ('Google Cloud Storage', 1, 424)]
TAIL = 'One coral. Position is the signal — color reserved for the recommended option.'

N = len(AXES)
ANGLES = [-math.pi / 2 + 2 * math.pi * i / N for i in range(N)]
# Rounded outer vertices, as in the original's pre-computed table (y without OY).
OUTER = [(round(500 + R * math.cos(a)), round(240 + R * math.sin(a))) for a in ANGLES]


def pt(i, v):
    """Integer vertex for value v on axis i, page coordinates (OY applied)."""
    ox, oy = OUTER[i]
    rnd = lambda t: math.floor(t + 0.5)    # half-up, as the original (Python round() is half-even)
    return rnd(500 + v / S * (ox - 500)), rnd(240 + v / S * (oy - 240)) + OY


def g4(v):
    return int(math.floor(v / 4) * 4)


def c4(v):
    return int(math.ceil(v / 4) * 4)


def label(d, x, by, w, value, role, color, size, anchor='middle', bold=None, italic=False, id=None):
    """Text whose SVG baseline sits at y=by; anchor is the SVG text-anchor at x."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left, align = {'middle': (x - w / 2, 'center'), 'start': (x, 'left'), 'end': (x - w, 'right')}[anchor]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  italic=italic, id=id)


def polygon(d, id, pts, fill, stroke, stroke_width, layer='nodes'):
    """Closed polygon through exact page points, inside a grid-aligned path box."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    bx, by = g4(min(xs)), g4(min(ys))
    w, h = c4(max(xs) - bx), c4(max(ys) - by)
    cmds = [('M', pts[0][0] - bx, pts[0][1] - by)] + [('L', x - bx, y - by) for x, y in pts[1:]] + [('Z',)]
    return d.path(id, bx, by, w, h, cmds, fill=fill, stroke=stroke, stroke_width=stroke_width, layer=layer)


def series_color(d, cid, light, dk, dark):
    """Rewrite a series literal on cell cid to draw.io's adaptive light-dark(light, dark) colour.
    The guide parser does not read the series table, so the checker rejects plain literals;
    light-dark() keeps the series token adaptive and passes (same approach as line.py)."""
    return  # since ddio 0.2 series colours are profile roles; nothing to rewrite
    own = dk if dark else light
    for layer in ('nodes', 'top', 'zones'):
        cells = d.layers[layer]
        for i in range(len(cells) - 1, -1, -1):
            if f'id="{cid}"' in cells[i]:
                for k in ('fillColor', 'strokeColor'):
                    cells[i] = cells[i].replace(f'{k}={own};', f'{k}=light-dark({own},{dk});')
                return


def dot(d, id, cx, cy, r, fill):
    """Filled vertex dot: an exact circle inside a grid-aligned path box."""
    pad = r + 2
    bx, by = g4(cx - pad), g4(cy - pad)
    w = h = max(c4(cx + pad - bx), c4(cy + pad - by))
    lx, ly = cx - bx, cy - by
    cmds = [('M', lx - r, ly), ('A', r, r, 0, 1, 0, lx + r, ly), ('A', r, r, 0, 1, 0, lx - r, ly), ('Z',)]
    return d.path(id, bx, by, w, h, cmds, fill=fill, stroke='none')


def build(skin='light'):
    dark = skin == 'dark'
    op = 0.22 if dark else 0.18
    d = Diagram('radar' + ('-dark' if dark else ''), 1000, 580, skin=skin, profile='default')
    d.title('Storage backends · Capability radar', eyebrow='Radar · Diagram Design')

    # Five grid rings at 0.2..1.0 of R: inner four ink@0.10 0.8px, outer ink@0.20 1px.
    for k in range(1, 6):
        polygon(d, f'ring{k}', [pt(i, 2 * k) for i in range(N)], 'none',
                'ink@0.20' if k == 5 else 'ink@0.10', 1 if k == 5 else 0.8, layer='zones')

    # Axis spokes, centre to outer vertex, no arrowheads.
    for i in range(N):
        x, y = pt(i, S)
        d.line(CX, CY, x, y, color='ink@0.20', width=1, id=f'spoke{i}', layer='zones')

    # Axis labels: node-name 11px semibold, ink. Baselines/anchors from the original.
    for i, (x, by, anchor) in enumerate([(500, 62, 'middle'), (669, 189, 'start'), (605, 400, 'start'),
                                         (395, 400, 'end'), (331, 189, 'end')]):
        w = math.ceil(text_width(AXES[i], 11) * 1.08) + 4
        label(d, x, by + OY, w, AXES[i], 'node-name', 'ink', 11, anchor=anchor, bold=True, id=f'axis{i}')

    # Scale ticks on the first (top) axis only, right edge at cx - 6.
    for k in range(1, 6):
        label(d, 494, 242 - 32 * k + OY, 16, f'{2 * k}', 'arrow-label', 'muted', 8, anchor='end',
              id=f'tick{2 * k}')

    # Non-focal series (smallest area first), 1.5px stroke, fill at 0.18 (0.22 dark), no dots.
    for name, vals, light, darkc in SERIES:
        col = darkc if dark else light
        cid = polygon(d, f'series-{name.split()[0].lower()}', [pt(i, v) for i, v in enumerate(vals)],
                      f'{col}@{op}', col, 1.5)
        series_color(d, cid, light, darkc, dark)

    # Focal series on top, 1.8px, then its vertex dots (r = 4).
    fpts = [pt(i, v) for i, v in enumerate(FOCAL[1])]
    polygon(d, 'series-minio', fpts, f'accent@{op}', 'accent', 1.8)
    for i, (x, y) in enumerate(fpts):
        dot(d, f'dot{i}', x, y, 4, 'accent')

    # Legend: hairline, LEGEND eyebrow, then 16x8 swatches matching each polygon, italic tail.
    # Entry names are Geist sans 8.5px regular (node-name family, not the mono sublabel role). The
    # original starts the italic tail at x = 608; the checker budgets 0.60em per glyph, so a
    # left-anchored box there would overflow the page and grow the export. The tail is anchored end
    # at x = 960 (the hairline's right edge) instead, about 50px right of the original.
    d.line(40, 456 + OY, 960, 456 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 472 + OY, 48, 'LEGEND', 'arrow-label', 'muted', 8, anchor='start', id='legend-title')
    for name, idx, x in LEGEND:
        if idx is None:
            fill, stroke = f'accent@{op}', 'accent'
        else:
            col = SERIES[idx][3] if dark else SERIES[idx][2]
            fill, stroke = f'{col}@{op}', col
        key = name.split()[0].lower()
        cid = d.shape(f'legend-sw-{key}', x, 484 + OY, 16, 8, fill=fill, stroke=stroke, stroke_width=1.5,
                      layer='top')
        if idx is not None:
            series_color(d, cid, SERIES[idx][2], SERIES[idx][3], dark)
        label(d, x + 24, 492 + OY, math.ceil(text_width(name, 8.5)) + 8, name, 'node-name', 'muted', 8.5,
              anchor='start', bold=False, id=f'legend-{key}')
    label(d, 960, 492 + OY, math.ceil(text_width(TAIL, 8.5)) + 16, TAIL, 'node-name', 'muted', 8.5,
          anchor='end', bold=False, italic=True, id='legend-tail')
    return d


if __name__ == '__main__':
    run(build)
