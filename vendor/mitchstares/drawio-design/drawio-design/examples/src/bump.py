"""Bump chart: port of diagram-design assets/example-bump.html (+ -dark).

Rank by weekly downloads for six packages across four quarters. Rank is ordinal, so every vertex
sits exactly on a rank row (y = 88 + 56 * (rank - 1)) and every snapshot is a permutation of 1..6.
Straight segments, dots at every vertex. legacy-http is focal (accent, 2.4px, r=4): the package
that fell. Ink ramp ordered by Q1 rank. Chart-mark helpers come from line.py.
"""
from _common import run
from ddio import Diagram
from line import OY, dot, label, poly, rotated_caption

AXES = [320, 440, 560, 680]
QUARTERS = ['Q1', 'Q2', 'Q3', 'Q4']
# (name, ranks per quarter, ramp opacity or None for focal). Non-focal first, focal drawn last.
SERIES = [('authx', [2, 3, 3, 2], 0.80), ('fetch-kit', [3, 1, 1, 1], 0.75), ('queuelib', [4, 5, 5, 4], 0.70),
          ('logfmt', [5, 4, 2, 3], 0.66), ('schema-gen', [6, 6, 6, 5], 0.62), ('legacy-http', [1, 2, 4, 6], None)]
SOURCE = ('RANKED BY WEEKLY DOWNLOADS, TIES KEEP PRIOR ORDER · SAME MEASURE EVERY QUARTER · '
          'ILLUSTRATIVE FIGURES, NOT A MEASURED REGISTRY')


def ry(rank):
    return 88 + 56 * (rank - 1)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('bump' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('The default everyone stopped choosing', eyebrow='Bump chart · Diagram Design')
    for q in range(len(AXES)):  # each snapshot's ranks must be a permutation of 1..N
        assert sorted(r[q] for _, r, _ in SERIES) == list(range(1, len(SERIES) + 1))

    rotated_caption(d, 'ytitle', 24, 228 + OY, 'RANK BY WEEKLY DOWNLOADS · 1 = MOST')
    for x, q in zip(AXES, QUARTERS):
        d.line(x, 64 + OY, x, 392 + OY, color='ink@0.25', width=1, id=f'axis-{q}')
        label(d, x, 416 + OY, 32, q, 'eyebrow', 'muted', 9, bold=False, id=f'state-{q}')

    for name, ranks, op in SERIES:
        focal = op is None
        col = 'accent' if focal else f'ink@{op:.2f}'
        pts = [(x, ry(r) + OY) for x, r in zip(AXES, ranks)]
        poly(d, f's-{name}', pts, stroke=col, width=2.4 if focal else 1.2)
        for i, (x, y) in enumerate(pts):
            dot(d, f'd{i}-{name}', x, y, 4 if focal else 3, col)
        # Labels at first and last appearance, each in the gutter outboard of the end it names.
        b0, b1 = pts[0][1] + 3.5, pts[-1][1] + 3.5
        label(d, 272, b0, 88, name, 'node-name', 'ink', 11, align='right', bold=focal, id=f'n0-{name}')
        label(d, 304, b0, 24, f'#{ranks[0]}', 'sublabel', 'muted', 9, align='right', id=f'r0-{name}')
        label(d, 696, b1, 24, f'#{ranks[-1]}', 'sublabel', 'muted', 9, align='left', id=f'r1-{name}')
        label(d, 728, b1, 88, name, 'node-name', 'ink', 11, align='left', bold=focal, id=f'n1-{name}')

    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    label(d, 960, 478 + OY, 660, SOURCE, 'arrow-label', 'muted', 8, align='right', id='source')
    ky = 492 + OY
    for i, (x, col, w, r, text) in enumerate(((40, 'accent', 2.4, 4, 'legacy-http · focal, first to sixth in a year'),
                                              (320, 'ink@0.80', 1.2, 3, 'Other packages · opacity records the Q1 order'))):
        d.line(x, ky, x + 24, ky, color=col, width=w, id=f'legend-k{i}', layer='top')
        dot(d, f'legend-k{i}-dot', x + 12, ky, r, col, layer='top')
        label(d, x + 32, 496 + OY, 260, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
