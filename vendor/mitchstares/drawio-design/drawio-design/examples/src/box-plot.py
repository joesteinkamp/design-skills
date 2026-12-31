"""Box plot: port of diagram-design assets/example-box-plot.html (+ -dark).

Per-request latency for five services, one horizontal box per row on a shared linear value axis
(x = 160 + 2*ms over 0-400 ms). Each series is declared once as its five-number summary plus outliers;
every box, median, whisker, cap and outlier position is computed from it. Checkout is the single focal
series. Boxes are plain shape() rects on a paper underlay; whiskers and caps are line() cells under the
box; the median is a line() in the top layer so it paints over the box tint.
"""
import math

from _common import run
from ddio import Diagram, text_width

OY = 80
ROW0, ROW_PITCH, BOX_H, CAP = 80, 68, 32, 16
# name, q1, q2 (median), q3, whisker lo, whisker hi (last inliers), outliers (ms)
SERIES = [
    ('Auth', 18, 22, 28, 12, 40, ()),
    ('Catalog', 30, 46, 70, 16, 90, ()),
    ('Checkout', 80, 120, 200, 40, 280, (388, 396)),
    ('Search', 22, 28, 40, 8, 64, ()),
    ('Billing', 36, 42, 50, 20, 70, (96,)),
]
FOCAL = 'Checkout'
X_TICKS = [(0, 160), (100, 360), (200, 560), (300, 760), (400, 960)]
SOURCE = 'BOX = IQR · LINE = MEDIAN · DOT = OUTLIER'


def vx(ms):
    return 160 + 2 * ms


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


def rounded_rect(d, id, x, y, w, h, box_h, rx, fill, stroke, width, layer='top'):
    """A w x h rounded rect drawn at the top of a w x box_h grid box (exact size for an off-grid swatch)."""
    cmds = [('M', rx, 0), ('L', w - rx, 0), ('A', rx, rx, 0, 0, 1, w, rx), ('L', w, h - rx),
            ('A', rx, rx, 0, 0, 1, w - rx, h), ('L', rx, h), ('A', rx, rx, 0, 0, 1, 0, h - rx), ('L', 0, rx),
            ('A', rx, rx, 0, 0, 1, rx, 0), ('Z',)]
    return d.path(id, x, y, w, box_h, cmds, fill=fill, stroke=stroke, stroke_width=width, layer=layer)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('box-plot' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title("Checkout's box is the incident", eyebrow='Box plot · Diagram Design')

    label(d, 560, 456 + OY, 160, 'PER-REQUEST LATENCY, MS', 'eyebrow', 'muted', 7, id='xtitle')

    # Vertical gridlines over the row band (56..400), fainter at both ends; value axis from zero.
    for v, gx in X_TICKS:
        d.line(gx, 56 + OY, gx, 400 + OY, color='ink@0.06' if v in (0, 400) else 'ink@0.08', width=0.8,
               id=f'vgrid{v}')
    d.line(160, 420 + OY, 960, 420 + OY, color='ink@0.25', width=1, id='xaxis')
    for v, gx in X_TICKS:
        label(d, gx, 440 + OY, 32, str(v), 'arrow-label', 'muted', 8, id=f'xtick{v}')

    whisker = 'ink@0.40' if dark else 'ink@0.55'
    for i, (name, q1, q2, q3, wlo, whi, outliers) in enumerate(SERIES):
        assert wlo <= q1 <= q2 <= q3 <= whi
        iqr = q3 - q1
        assert all(o > whi and (o > q3 + 1.5 * iqr or o < q1 - 1.5 * iqr) for o in outliers)
        focal = name == FOCAL
        key = name.lower()
        cy = ROW0 + i * ROW_PITCH + OY
        top = cy - BOX_H // 2
        # Whiskers to the last inlier, 16px caps (under the box).
        d.line(vx(wlo), cy, vx(q1), cy, color=whisker, width=1, id=f'{key}-whisker-lo')
        d.line(vx(q3), cy, vx(whi), cy, color=whisker, width=1, id=f'{key}-whisker-hi')
        d.line(vx(wlo), cy - CAP / 2, vx(wlo), cy + CAP / 2, color=whisker, width=1, id=f'{key}-cap-lo')
        d.line(vx(whi), cy - CAP / 2, vx(whi), cy + CAP / 2, color=whisker, width=1, id=f'{key}-cap-hi')
        # Box q1..q3 on a paper underlay.
        d.shape(f'{key}-under', vx(q1), top, vx(q3) - vx(q1), BOX_H, fill='paper', stroke='none', rx=2)
        if focal:
            d.shape(f'{key}-box', vx(q1), top, vx(q3) - vx(q1), BOX_H, rx=2,
                    fill='accent@0.18' if dark else 'accent@0.12', stroke='accent', stroke_width=1.2)
        else:
            d.shape(f'{key}-box', vx(q1), top, vx(q3) - vx(q1), BOX_H, rx=2,
                    fill='ink@0.14' if dark else 'ink@0.15', stroke='muted', stroke_width=1)
        # Median: full-strength ink, 1.5px, over the box tint.
        d.line(vx(q2), top, vx(q2), top + BOX_H, color='ink', width=1.5, id=f'{key}-median', layer='top')
        # Outliers inherit the series stroke.
        for j, o in enumerate(outliers):
            circle(d, f'{key}-out{j}-under', vx(o), cy, 4, 'paper')
            if focal:
                circle(d, f'{key}-out{j}', vx(o), cy, 4, 'accent@0.55', stroke='accent', width=0.75)
            else:
                circle(d, f'{key}-out{j}', vx(o), cy, 4, 'ink@0.55', stroke='muted', width=0.75)
        label(d, 148, cy + 4, 120, name, 'node-name', 'ink', 11, align='right', bold=True, id=f'{key}-label')

    # Legend: rule, LEGEND + key to the marks on one baseline, then 16x10 box swatches.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    sw = math.ceil(text_width(SOURCE, 8, mono=True)) + 8
    label(d, 960, 478 + OY, sw, SOURCE, 'arrow-label', 'muted', 8, align='right', id='legend-source')
    rounded_rect(d, 'legend-k0', 44, 484 + OY, 16, 10, 12, 2, 'accent@0.18' if dark else 'accent@0.12', 'accent', 1.2)
    label(d, 68, 494 + OY, 240, 'Checkout · focal, the IQR that will page', 'node-name', 'muted', 8.5,
          align='left', bold=False, id='legend-t0')
    rounded_rect(d, 'legend-k1', 360, 484 + OY, 16, 10, 12, 2, 'ink@0.14' if dark else 'ink@0.15', 'muted', 1)
    label(d, 384, 494 + OY, 260, 'service · box is q1–q3, whisker to the last inlier', 'node-name', 'muted', 8.5,
          align='left', bold=False, id='legend-t1')
    return d


if __name__ == '__main__':
    run(build)
