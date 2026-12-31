"""Bubble: port of diagram-design assets/example-bubble.html (+ -dark).

Nine services by p95 latency (x) and error rate (y), bubble AREA proportional to requests per second.
Same plot frame as the scatter parent. Values are declared once in SERVICES and every centre and
radius is computed from them (x = 80 + 1.76*ms, y = 420 - 95*pct, r = 1.4*sqrt(req/s), rounded to
0.1 like the original), then asserted against the original pixels. Bubbles are drawn largest first,
each on a paper underlay, as path() circles with exact centres inside 4px-snapped boxes.
The ink ramp runs faintest-on-largest (0.14 -> 0.35): ink-mass compensation, not a fourth encoding.
"""
import math

from _common import run
from ddio import Diagram, text_width

OY = 80
K = 1.4
# name, p95 ms, error %, req/s, fill opacity (ink ramp; focal uses accent), original (cx, cy, r)
SERVICES = [
    ('Gateway', 85, 0.5, 900, 0.14, (229.6, 372.5, 42)),
    ('Payments', 260, 2.8, 760, None, (537.6, 154, 38.6)),
    ('Auth', 140, 0.9, 620, 0.17, (326.4, 334.5, 34.9)),
    ('Catalog', 180, 0.7, 540, 0.20, (396.8, 353.5, 32.5)),
    ('Search', 320, 1.1, 480, 0.23, (643.2, 315.5, 30.7)),
    ('Media', 230, 1.4, 330, 0.26, (484.8, 287, 25.4)),
    ('Recommender', 420, 1.6, 210, 0.29, (819.2, 268, 20.3)),
    ('Notifications', 95, 2.2, 150, 0.32, (247.2, 211, 17.1)),
    ('Reports', 460, 0.9, 60, 0.35, (889.6, 334.5, 10.8)),
]
FOCAL = 'Payments'
# Labels: the focal bubble plus the two poles of the area story. (name, mask x, mask y, colour)
LABELS = [('Payments', 506, 99, 'ink'), ('Gateway', 198, 316, 'muted'), ('Reports', 858, 347, 'muted')]
Y_TICKS = [(1, 325, 329), (2, 230, 234), (3, 135, 139), (4, 40, 44), (0, None, 424)]  # value, grid y, label baseline
X_TICKS = [(0, 80), (100, 256), (200, 432), (300, 608), (400, 784), (500, 960)]
SOURCE = ('P95 VS ERROR RATE, BUBBLE AREA ∝ REQUESTS PER SECOND · BOTH AXES START AT ZERO · '
          'ILLUSTRATIVE FIGURES, NOT MEASURED SERVICES')


def geom(ms, pct, rps):
    return round(80 + 1.76 * ms, 1), round(420 - 95 * pct, 1), round(K * math.sqrt(rps), 1)


def circle(d, id, cx, cy, r, fill, stroke='none', width=1, layer='nodes'):
    """A circle centred exactly on (cx, cy), drawn as two arcs in a 4px-grid box that encloses it
    (stroke included), so the data position survives the checker's grid rule."""
    x0, y0 = math.floor((cx - r - 2) / 4) * 4, math.floor((cy - r - 2) / 4) * 4
    x1, y1 = math.ceil((cx + r + 2) / 4) * 4, math.ceil((cy + r + 2) / 4) * 4
    lx, ly = cx - x0, cy - y0
    cmds = [('M', lx - r, ly), ('A', r, r, 0, 1, 1, lx + r, ly), ('A', r, r, 0, 1, 1, lx - r, ly), ('Z',)]
    return d.path(id, x0, y0, x1 - x0, y1 - y0, cmds, fill=fill, stroke=stroke, stroke_width=width, layer=layer)


def label(d, x, by, w, value, role, color, size, align='center', bold=None, id=None, mask=False):
    """Text whose SVG baseline is at by (page coordinates); x is the anchor point."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id,
                  mask=mask)


def rotated_caption(d, id, cx, cy, value, size=7):
    """Mono caption rotated -90 deg about (cx, cy). A text cell, so it may sit at the original x=24."""
    w = math.ceil(len(value) * 0.62 * size) + 8
    d.shape(id, cx - w / 2, cy - 6, w, 12, fill='none', stroke='none', value=value, role='eyebrow',
            color='muted', extra={'text': None, 'rotation': '-90', 'fontSize': f'{size:g}', 'fontStyle': '0'},
            layer='top')


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('bubble' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('The biggest risk is not the slowest service', eyebrow='Bubble · Diagram Design')

    rotated_caption(d, 'ytitle', 24, 230 + OY, 'ERROR RATE, %')
    label(d, 520, 492 + OY, 120, 'P95 LATENCY, MS', 'eyebrow', 'muted', 7, id='xtitle')

    # Gridlines at the parent scatter's positions; both axes start at zero.
    for v, gy, _ in Y_TICKS:
        if gy is not None:
            d.line(80, gy + OY, 960, gy + OY, color='ink@0.06' if v == 4 else 'ink@0.08', width=0.8, id=f'hgrid{v}')
    for v, gx in X_TICKS[1:-1]:
        d.line(gx, 40 + OY, gx, 420 + OY, color='ink@0.08', width=0.8, id=f'vgrid{v}')
    d.line(80, 40 + OY, 80, 420 + OY, color='ink@0.25', width=1, id='yaxis')
    d.line(80, 420 + OY, 960, 420 + OY, color='ink@0.25', width=1, id='xaxis')
    for v, _, by in Y_TICKS:
        label(d, 72, by + OY, 24, str(v), 'arrow-label', 'muted', 8, align='right', id=f'ytick{v}')
    for v, gx in X_TICKS:
        label(d, gx, 440 + OY, 32, str(v), 'arrow-label', 'muted', 8, id=f'xtick{v}')

    # Bubbles, LARGEST FIRST so a small bubble is never buried; paper underlay immediately beneath each.
    for name, ms, pct, rps, op, orig in sorted(SERVICES, key=lambda s: -s[3]):
        cx, cy, r = geom(ms, pct, rps)
        assert (cx, cy, r) == orig, (name, (cx, cy, r), orig)
        key = name.lower()
        circle(d, f'{key}-under', cx, cy + OY, r, 'paper')
        if name == FOCAL:
            circle(d, key, cx, cy + OY, r, 'accent@0.15', stroke='accent', width=1.2)
        else:
            circle(d, key, cx, cy + OY, r, f'ink@{op:.2f}', stroke='muted', width=1)

    # Labels: 8px mono caps on a 64x12 paper mask; the focal label stays ink (accent text misses AA at 8px).
    for name, mx, my, color in LABELS:
        d.text(mx, my + OY, 64, 12, name.upper(), role='arrow-label', color=color, align='center', size=8,
               id=f'{name.lower()}-label', mask=True)

    # Legend: rule, LEGEND eyebrow with the source line right-aligned on the same baseline, then keys.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    sw = math.ceil(text_width(SOURCE, 8, mono=True)) + 8
    label(d, 960, 478 + OY, sw, SOURCE, 'arrow-label', 'muted', 8, align='right', id='legend-source')
    ky = 490 + OY
    circle(d, 'legend-k0', 52, ky, 6, 'accent@0.15', stroke='accent', width=1.2, layer='top')
    label(d, 68, 494 + OY, 300, 'Payments · focal, highest error rate at near-peak traffic', 'node-name', 'muted',
          8.5, align='left', bold=False, id='legend-t0')
    circle(d, 'legend-k1', 660, ky, 5, 'ink@0.23', stroke='muted', width=1, layer='top')
    label(d, 676, 494 + OY, 240, 'Service · faintest fill is the largest bubble', 'node-name', 'muted', 8.5,
          align='left', bold=False, id='legend-t1')
    return d


if __name__ == '__main__':
    run(build)
