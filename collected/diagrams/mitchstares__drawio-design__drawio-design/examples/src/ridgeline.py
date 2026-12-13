"""Ridgeline: port of diagram-design assets/example-ridgeline.html (+ -dark).

Request-latency distributions for five services, one ridge per row at a fixed 56px pitch, on ONE
shared amplitude (1% of a service's own requests = 2.4px on every ridge) and one x-scale (13 bins of
40 ms, 30px apart, x 320 -> 680). Straight segments, unsmoothed, closed along the baseline.
checkout-api is focal (accent, 2.4px) for its second peak past 300 ms. Helpers come from line.py.
"""
from _common import run
from ddio import Diagram
from line import OY, label, poly, rotated_caption

X0, PITCH_X, AMP = 320, 30, 2.4
# (name, baseline y, bins in %, printed range, ramp opacity or None for focal); ramp top row to bottom.
RIDGES = [
    ('static-cdn', 152, [0, 26, 34, 21, 11, 5, 2, 1, 0, 0, 0, 0, 0], '40–280 ms', 0.80),
    ('auth-api', 208, [0, 6, 28, 36, 18, 7, 3, 1, 1, 0, 0, 0, 0], '40–320 ms', 0.74),
    ('search-api', 264, [0, 1, 9, 22, 27, 19, 11, 6, 3, 1, 1, 0, 0], '40–400 ms', 0.68),
    ('checkout-api', 320, [0, 1, 6, 17, 21, 14, 8, 6, 7, 9, 7, 4, 0], '40–440 ms', None),
    ('report-export', 376, [0, 0, 1, 3, 7, 12, 17, 19, 16, 12, 9, 4, 0], '80–440 ms', 0.62),
]
TICKS = [(0, 0), (3, 120), (6, 240), (9, 360), (12, 480)]  # (bin index, lower edge in ms)
SOURCE = ("SHARE OF EACH SERVICE'S OWN REQUESTS PER 40 MS BIN · 1% = 2.4PX ON EVERY RIDGE · "
          'UNSMOOTHED · ILLUSTRATIVE FIGURES')


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('ridgeline' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Checkout is slow in two different ways', eyebrow='Ridgeline · Diagram Design')

    rotated_caption(d, 'ytitle', 24, 264 + OY, 'SHARE OF REQUESTS · 1% = 2.4PX ON EVERY RIDGE')

    # Baseline rules first (full bin run on each declared row), then ridges in the original order.
    for name, base, *_ in RIDGES:
        d.line(X0, base + OY, X0 + 12 * PITCH_X, base + OY, color='ink@0.25', width=1, id=f'base-{name}')
    for name, base, bins, rng, op in RIDGES:
        focal = op is None
        pts = [(X0 + i * PITCH_X, round(base - AMP * b, 1) + OY) for i, b in enumerate(bins)]
        poly(d, f'ridge-{name}', pts, closed=True, fill='accent@0.16' if focal else 'ink@0.12',
             stroke='accent' if focal else f'ink@{op:.2f}', width=2.4 if focal else 1.2)
        by = base + 3.5 + OY
        label(d, 304, by, 104, name, 'node-name', 'ink', 11, align='right', bold=focal, id=f'name-{name}')
        label(d, 696, by, 64, rng, 'sublabel', 'muted', 9, align='left', id=f'range-{name}')

    for i, ms in TICKS:
        label(d, X0 + i * PITCH_X, 400 + OY, 32, str(ms), 'eyebrow', 'muted', 9, bold=False, id=f'tick{i}')
    label(d, 500, 424 + OY, 200, 'REQUEST LATENCY (MS), BIN LOWER EDGE', 'eyebrow', 'muted', 7, bold=False, id='xtitle')

    # Legend: rule 462, LEGEND + source 478; keys are a 24x10 fill with its stroke along the top.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    label(d, 960, 478 + OY, 600, SOURCE, 'arrow-label', 'muted', 8, align='right', id='source')
    ky = 486 + OY
    for i, (x, fill, col, w, text) in enumerate((
            (40, 'accent@0.16', 'accent', 2.4, 'checkout-api · focal, second peak past 300 ms'),
            (360, 'ink@0.12', 'ink@0.80', 1.2, 'Other services · strongest tone is the fastest median'))):
        poly(d, f'legend-k{i}', [(x, ky), (x + 24, ky), (x + 24, ky + 10), (x, ky + 10)], closed=True,
             fill=fill, stroke='none', layer='top')
        d.line(x, ky, x + 24, ky, color=col, width=w, id=f'legend-k{i}-line', layer='top')
        label(d, x + 32, 496 + OY, 280, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
