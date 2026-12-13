"""Scatter: port of diagram-design assets/example-scatter.html (+ -dark).

Twelve engineering teams by deploy frequency (x) and lead time (y); Platform is the single focal point.
Points are path() circles with exact centres inside 4px-snapped boxes, each on its own paper
underlay so gridlines do not show through the 20% tint. Axes, gridlines and the trend line are plain
line() cells; nothing here is a connector.

Note: the original example-scatter-dark.html hard-codes light paper (#f5f5f5) for the background
rect and every underlay, so it renders as a washed-out light chart. This port builds the intended
dark skin from roles instead.
"""
import math

from _common import run
from ddio import Diagram

OY = 80                                   # title band; every original y is shifted down by this
# Scale: x = 80 + 44 * deploys/week (0..20), y = 420 - 380 * lead/24 (0..24 days), rounded like the original.
TEAMS = [(2, 20), (4, 18), (4, 16), (6, 14), (8, 12), (8, 10), (10, 8), (12, 6), (12, 10), (16, 4), (20, 2)]
FOCAL = ('Platform', 18, 3)
Y_TICKS = [(6, 325, 324), (12, 230, 234), (18, 135, 139), (24, 40, 44), (0, None, 424)]  # value, grid y, label baseline
X_TICKS = [(0, 80), (4, 256), (8, 432), (12, 608), (16, 784), (20, 960)]


def px(f, lt):
    return 80 + 44 * f, round(420 - 380 * lt / 24)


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


def ghost(d, cid, opacity):
    """Library gap: text() composites translucent text to an off-palette hex. Keep the role colour and
    add draw.io's textOpacity to the cell instead (the precedent in architecture.py)."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                layer[i] = cell.replace('fontColor=', f'textOpacity={round(opacity * 100)};fontColor=', 1)
                return cid
    raise KeyError(cid)


def rotated_caption(d, id, cx, cy, value, size=7):
    """Mono caption rotated -90 deg about (cx, cy). A text cell, so it may sit at the original x=24."""
    w = math.ceil(len(value) * 0.62 * size) + 8
    d.shape(id, cx - w / 2, cy - 6, w, 12, fill='none', stroke='none', value=value, role='eyebrow',
            color='muted', extra={'text': None, 'rotation': '-90', 'fontSize': f'{size:g}', 'fontStyle': '0'},
            layer='top')


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('scatter' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Deploy frequency vs. lead time · 12 teams', eyebrow='Scatter · Diagram Design')

    # Axis captions (7px mono eyebrow). The x caption sits at the original baseline 492, in the legend row.
    rotated_caption(d, 'ytitle', 24, 230 + OY, 'LEAD TIME (DAYS)')
    label(d, 520, 492 + OY, 120, 'DEPLOYS PER WEEK', 'eyebrow', 'muted', 7, id='xtitle')

    # Gridlines: horizontal (constant lead time), the top one fainter; vertical (constant deploy rate).
    for v, gy, _ in Y_TICKS:
        if gy is not None:
            d.line(80, gy + OY, 960, gy + OY, color='ink@0.06' if v == 24 else 'ink@0.08', width=0.8, id=f'hgrid{v}')
    for v, gx in X_TICKS[1:-1]:
        d.line(gx, 40 + OY, gx, 420 + OY, color='ink@0.08', width=0.8, id=f'vgrid{v}')
    axis = 'ink@0.20' if dark else 'ink@0.25'
    d.line(80, 40 + OY, 80, 420 + OY, color=axis, width=1, id='yaxis')
    d.line(80, 420 + OY, 960, 420 + OY, color=axis, width=1, id='xaxis')
    for v, _, by in Y_TICKS:
        label(d, 72, by + OY, 24, str(v), 'arrow-label', 'muted', 8, align='right', id=f'ytick{v}')
    for v, gx in X_TICKS:
        label(d, gx, 440 + OY, 24, str(v), 'arrow-label', 'muted', 8, id=f'xtick{v}')

    # Trend line: dashed 4 3, faint ink; drawn only because the trend is visually obvious.
    trend = 'ink@0.20' if dark else 'ink@0.18'
    d.line(168, 103 + OY, 900, 388 + OY, color=trend, width=1, dashed='4 3', id='trend')

    # Points: non-focal first, each on a paper underlay; the focal point last (r=6, accent).
    for i, (f, lt) in enumerate(TEAMS):
        cx, cy = px(f, lt)
        circle(d, f'pt{i}-under', cx, cy + OY, 5, 'paper')
        circle(d, f'pt{i}', cx, cy + OY, 5, 'muted@0.20', stroke='muted', width=1)
    name, f, lt = FOCAL
    cx, cy = px(f, lt)
    assert (cx, cy) == (872, 372)
    circle(d, 'focal-under', cx, cy + OY, 6, 'paper')
    circle(d, 'focal', cx, cy + OY, 6, 'accent@0.18' if dark else 'accent@0.15', stroke='accent', width=1.2)
    # Focal label on a paper mask (original rect 798,348 64x12; text centred at 830, baseline 357).
    d.text(798, 348 + OY, 64, 12, name.upper(), role='arrow-label', color='accent', align='center', size=8,
           id='focal-label', mask=True)

    # Quadrant guides: faint mono captions in the plot corners.
    q = 0.22 if dark else 0.25
    ghost(d, label(d, 88, 56 + OY, 96, 'HIGH LEAD TIME', 'arrow-label', 'ink', 8, align='left', id='q-high'), q)
    ghost(d, label(d, 88, 412 + OY, 96, 'LOW LEAD TIME', 'arrow-label', 'ink', 8, align='left', id='q-low'), q)

    # Legend: hairline, LEGEND eyebrow, then keys on the 490 row with 8.5px labels on baseline 494.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    ky = 490 + OY
    circle(d, 'legend-k0', 52, ky, 6, 'accent@0.18' if dark else 'accent@0.15', stroke='accent', width=1.2, layer='top')
    label(d, 68, 494 + OY, 160, 'Platform team · best performer', 'node-name', 'muted', 8.5, align='left',
          bold=False, id='legend-t0')
    circle(d, 'legend-k1', 256, ky, 5, 'muted@0.20', stroke='muted', width=1, layer='top')
    label(d, 272, 494 + OY, 96, 'Engineering team', 'node-name', 'muted', 8.5, align='left', bold=False, id='legend-t1')
    d.line(416, ky, 440, ky, color=trend, width=1, dashed='4 3', id='legend-k2', layer='top')
    label(d, 448, 494 + OY, 40, 'Trend', 'node-name', 'muted', 8.5, align='left', bold=False, id='legend-t2')
    return d


if __name__ == '__main__':
    run(build)
