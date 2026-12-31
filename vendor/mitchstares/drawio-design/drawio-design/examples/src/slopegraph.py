"""Slopegraph: port of diagram-design assets/example-slopegraph.html (+ -dark).

p95 response time per service, before and after a caching layer, on ONE shared 100-550 ms scale
(y 420 -> 40, 0.844px per ms) on both axes. Four services improve; Recommender (focal, accent,
2.4px) regresses and crosses three of them. No gridlines: every endpoint prints its value.
Endpoint y values are data-scaled and never snapped; the chart-mark helpers come from line.py.
"""
from _common import run
from ddio import Diagram
from line import OY, dot, label, poly, rotated_caption

LO, HI, TOP, BOT = 100, 550, 40, 420
X_FROM, X_TO = 320, 680
# (name, before, after, ink-ramp opacity or None for the focal series), ramp ordered by before value
SERIES = [('Search', 512, 208, 0.80), ('Catalog', 376, 164, 0.74), ('Checkout', 291, 143, 0.68),
          ('Auth', 154, 121, 0.62), ('Recommender', 238, 431, None)]
SOURCE = ('P95 RESPONSE TIME IN MS, LOWER IS BETTER · SAME 100-550 SCALE ON BOTH AXES · '
          'ILLUSTRATIVE FIGURES, NOT A MEASURED RELEASE')


def vy(v):
    """One scale for both axes: the whole claim of the type."""
    return round(BOT - (v - LO) * (BOT - TOP) / (HI - LO), 1)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('slopegraph' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('One service went the other way', eyebrow='Slopegraph · Diagram Design')
    assert vy(512) == 72.1 and vy(238) == 303.5 and vy(431) == 140.5  # original coordinates

    rotated_caption(d, 'ytitle', 24, 230 + OY, 'P95 RESPONSE TIME, MS')
    for x, state in ((X_FROM, 'BEFORE'), (X_TO, 'AFTER')):
        d.line(x, TOP + OY, x, BOT + OY, color='ink@0.25', width=1, id=f'axis-{state}')
        label(d, x, 440 + OY, 64, state, 'eyebrow', 'muted', 9, bold=False, id=f'state-{state}')

    # Non-focal series first, the focal one last so it crosses over the others.
    for name, a, b, op in SERIES:
        focal = op is None
        col = 'accent' if focal else f'ink@{op:.2f}'
        r = 4 if focal else 3
        y1, y2 = vy(a) + OY, vy(b) + OY
        poly(d, f's-{name}', [(X_FROM, y1), (X_TO, y2)], stroke=col, width=2.4 if focal else 1.2)
        dot(d, f'd0-{name}', X_FROM, y1, r, col)
        dot(d, f'd1-{name}', X_TO, y2, r, col)
        # Names ink, values muted on every series (never accent text); baselines 3.5px below the point.
        label(d, 272, y1 + 3.5, 96, name, 'node-name', 'ink', 11, align='right', bold=focal, id=f'n0-{name}')
        label(d, 304, y1 + 3.5, 28, str(a), 'sublabel', 'muted', 9, align='right', id=f'v0-{name}')
        label(d, 696, y2 + 3.5, 28, str(b), 'sublabel', 'muted', 9, align='left', id=f'v1-{name}')
        label(d, 728, y2 + 3.5, 96, name, 'node-name', 'ink', 11, align='left', bold=focal, id=f'n1-{name}')

    # Legend: house rhythm (rule 462, LEGEND + source line 478, keys 492 with text at 496).
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    label(d, 960, 478 + OY, 600, SOURCE, 'arrow-label', 'muted', 8, align='right', id='source')
    ky = 492 + OY
    for i, (x, col, w, r, text) in enumerate(((40, 'accent', 2.4, 4, 'Recommender · focal, the only regression'),
                                              (320, 'ink@0.80', 1.2, 3, 'Other services · strongest tone was slowest before'))):
        d.line(x, ky, x + 24, ky, color=col, width=w, id=f'legend-k{i}', layer='top')
        dot(d, f'legend-k{i}-dot', x + 12, ky, r, col, layer='top')
        label(d, x + 32, 496 + OY, 280, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
