"""Marimekko: port of diagram-design assets/example-marimekko.html (+ -dark).

10,000 CI minutes over 30 days, five pipelines wide (column width = pipeline share) by up to three
runner OSes tall (segment height = runner share within the pipeline). Geometry is the original's.

draw.io structure: each column is a transparent, grid-aligned holder vertex (x, w on the 4px grid,
full 380px plot height). Its segments are child rects, because segment boundaries are data and land
on whole pixels, off the grid; children are exempt from the grid and drag with their column. Each
segment's labels are children of the segment. Series order is Linux, macOS, Windows top to bottom in
every column; an absent series is omitted, never drawn at zero. One ink opacity per series
(0.16/0.10/0.05 light, 0.14/0.09/0.04 dark); mobile x macOS is the single accent segment. The docs
column is 24px wide: no text, an ink info disc and a legend entry. Each segment keeps the original's
opaque paper mask (a child rect drawn just before it): adjacent segments share an edge, and the lower
segment's mask paints over half of the upper segment's hairline, so a join weighs the same as an outer
edge. Without the masks the two ink@0.30 hairlines stack into a visibly heavier line. Captions are
computed from the amounts, never typed.
"""
from _common import run
from ddio import Diagram

OY = 80                        # title band; every original y is shifted down by this
PLOT_TOP, PLOT_H = 40, 380
SERIES = ['Linux', 'macOS', 'Windows']
RAMP = {'light': {'Linux': 0.16, 'macOS': 0.10, 'Windows': 0.05},
        'dark': {'Linux': 0.14, 'macOS': 0.09, 'Windows': 0.04}}
# (column, x, width, [(series, amount, height)]) -- heights are the original whole pixels.
COLUMNS = [
    ('web', 40, 280, [('Linux', 2140, 259), ('macOS', 380, 46), ('Windows', 620, 75)]),
    ('api', 324, 252, [('Linux', 2460, 334), ('Windows', 340, 46)]),
    ('mobile', 580, 216, [('Linux', 420, 66), ('macOS', 1980, 314)]),
    ('infra', 800, 128, [('Linux', 1120, 304), ('Windows', 280, 76)]),
    ('docs', 932, 24, [('Linux', 260, 380)]),
]
FOCAL = ('mobile', 'macOS')
TOTAL = 10000


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None, parent=None):
    """Text whose SVG baseline sits at by. With parent, x/by are relative to the parent cell."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent)


def child(d, layer, pid):
    """Re-parent the last cell emitted on `layer` to `pid` (its coordinates are already relative)."""
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{pid}"', 1)


def info_disc(d, id, x, y, layer='nodes', parent=None):
    """Filled ink disc r=5 (box 10x10 at x,y) carrying a paper-coloured mono 'i'."""
    d.shape(id, x, y, 10, 10, shape='ellipse', fill='ink', stroke='none', value='i', role='sublabel',
            color='paper', extra={'fontSize': '7', 'fontStyle': '1', 'spacing': '0', 'spacingTop': '1'},
            layer=layer)
    if parent:
        child(d, layer, parent)


def caption(col, segs):
    """Column caption: name and share of the whole, computed from the amounts (half-up)."""
    return f'{col} · {int(sum(a for _, a, _ in segs) / TOTAL * 100 + 0.5)}%'


def check(columns):
    """The original verify-marimekko.py checks: width, height and area shares within 8% relative,
    exact tiling, fixed series order, a constant 4px gutter across the 40 -> 956 plot, one accent."""
    widths = sum(c[2] for c in columns)
    assert sum(a for *_, segs in columns for _, a, _ in segs) == TOTAL
    assert columns[0][1] == 40 and columns[-1][1] + columns[-1][2] == 956
    for a, b in zip(columns, columns[1:]):
        assert b[1] - (a[1] + a[2]) == 4, ('gutter', a[0], b[0])
    focal = [(col, s) for col, _, _, segs in columns for s, *_ in segs if (col, s) == FOCAL]
    assert len(focal) == 1, focal
    for col, _, w, segs in columns:
        ctot = sum(a for _, a, _ in segs)
        assert abs(w / widths - ctot / TOTAL) / (ctot / TOTAL) <= 0.08, col
        assert sum(h for *_, h in segs) == PLOT_H, col
        order = [s for s, *_ in segs]
        assert order == [s for s in SERIES if s in order], col
        for s, a, h in segs:
            assert abs(h / PLOT_H - a / ctot) / (a / ctot) <= 0.08, (col, s)
            area = w * h / (sum(c[2] for c in columns) * PLOT_H)
            assert abs(area - a / TOTAL) / (a / TOTAL) <= 0.08, (col, s, 'area')


def build(skin='light'):
    dark = skin == 'dark'
    check(COLUMNS)
    d = Diagram('marimekko' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('One pipeline on one runner is a fifth of all CI time', eyebrow='Marimekko · Diagram Design')
    ramp = RAMP[skin]

    for col, x, w, segs in COLUMNS:
        ctot = sum(a for _, a, _ in segs)
        holder = d.shape(f'col-{col}', x, PLOT_TOP + OY, w, PLOT_H, fill='none', stroke='none')
        y = 0
        for s, amount, h in segs:
            focal = (col, s) == FOCAL
            sid = f'{col}-{s.lower()}'
            if focal:
                fill, stroke, sw = 'accent@0.16', 'accent', 1.5
            else:
                fill, stroke, sw = f'ink@{ramp[s]}', 'ink@0.30', 1
            # Opaque paper mask first, so this segment's top hairline covers half of the one above.
            d.shape(f'mask-{sid}', 0, y, w, h, fill='paper', stroke='none', rx=2)
            child(d, 'nodes', holder)
            seg = d.shape(f'seg-{sid}', 0, y, w, h, fill=fill, stroke=stroke, stroke_width=sw, rx=2)
            child(d, 'nodes', holder)
            pct = int(amount / ctot * 100 + 0.5)  # half-up: 1,980 / 2,400 = 82.5% prints 83%
            if w <= 24:
                # Too narrow for a label in either direction: the info mark, original centre 24px down.
                info_disc(d, f'{sid}-info', (w - 10) / 2, 24 - 5, parent=seg)
            elif h >= 56:
                size = 14 if focal else 12
                value = f'{amount:,} min · {pct}%' + (f' of {col}' if focal else '')
                label(d, 16, 28, w - 24, s, 'node-name', 'ink', size, bold=True, id=f'{sid}-name', parent=seg)
                label(d, 16, 46, w - 24, value, 'sublabel', 'muted', 9, id=f'{sid}-value', parent=seg)
            elif h >= 32:
                label(d, 16, 17, w - 24, s, 'node-name', 'ink', 11, bold=True, id=f'{sid}-name', parent=seg)
                label(d, 16, 32, w - 24, f'{amount:,} min · {pct}%', 'sublabel', 'muted', 9, id=f'{sid}-value',
                      parent=seg)
            y += h
        # Column caption: name and share of the whole, centred under the column (baseline 438).
        label(d, x + w / 2, 438 + OY, 96, caption(col, segs), 'sublabel', 'muted', 9, align='center', id=f'cap-{col}')

    # Legend: hairline, LEGEND eyebrow and right-aligned source line on one baseline (478).
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 60, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    label(d, 960, 478 + OY, 860,
          'WIDTH = PIPELINE SHARE · HEIGHT = RUNNER SHARE WITHIN PIPELINE · AREA = SHARE OF ALL CI MINUTES · '
          '30 DAYS · 10,000 MIN · ILLUSTRATIVE FIGURES',
          'arrow-label', 'muted', 8, align='right', id='legend-source')

    ky = 488 + OY
    d.shape('key-focal', 40, ky, 16, 12, fill='accent@0.16', stroke='accent', rx=2, layer='top')
    label(d, 64, 497 + OY, 176, 'mobile × macOS · the focal segment', 'node-name', 'muted', 8.5, bold=False,
          id='key-focal-t')
    for s, kx in zip(SERIES, (248, 320, 396)):
        d.shape(f'key-{s.lower()}', kx, ky, 16, 12, fill=f'ink@{ramp[s]}', stroke='ink@0.30', rx=2, layer='top')
        label(d, kx + 24, 497 + OY, 48, s, 'node-name', 'muted', 8.5, bold=False, id=f'key-{s.lower()}-t')
    # Info disc key, original centre (500, 493): a 10px disc is off the 4px grid, so it is a child of a
    # transparent 16x16 grid-aligned holder at (492, 484).
    holder = d.shape('key-info', 492, 484 + OY, 16, 16, fill='none', stroke='none', layer='top')
    info_disc(d, 'key-info-disc', 3, 4, layer='top', parent=holder)
    label(d, 516, 497 + OY, 260, 'docs · 260 min on Linux, 2.6% — too narrow to label', 'node-name', 'muted',
          8.5, bold=False, id='key-info-t')
    return d


if __name__ == '__main__':
    run(build)
