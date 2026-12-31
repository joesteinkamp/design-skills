"""Bar chart: port of diagram-design assets/example-bar.html (+ -dark).

Sprint velocity over eight sprints, Sprint 5 as the single accent bar. Chart marks are plain
shapes and lines (no connectors). Bar x positions round the original 110px pitch to the 4px grid
(at most 2px off), so gaps alternate 36/40px; heights and tops are the original values.
"""
from _common import run
from ddio import Diagram

OY = 80                      # title band; every original y is shifted down by this
FLOOR, CEIL = 0, 120         # value domain (y-axis starts at 0: never truncate)
PLOT_TOP, PLOT_BOT = 40, 420  # original plot band inside the 1000x500 viewBox
# (sprint, value, bar top in the original viewBox). The original rounds each top to the 4px grid
# (scale 380px / 120 = 3.17px per point, so 88 -> 278.7px is drawn 280px); keep its exact geometry.
SPRINTS = [('S1', 72, 192), ('S2', 88, 140), ('S3', 95, 120), ('S4', 78, 172),
           ('S5', 110, 72), ('S6', 102, 96), ('S7', 85, 152), ('S8', 93, 124)]
TICKS = [(20, 357), (40, 293), (60, 230), (80, 167), (100, 103), (120, 40)]  # gridline y per tick
FOCAL = 'S5'
PITCH, BAR_W, X0 = 110, 72, 80 + 19  # original geometry: first bar at x=99


def g4(v):
    """Nearest multiple of 4 (the checker's grid for top-level vertices)."""
    return int(round(v / 4) * 4)


def label(d, cx, by, w, value, role, color, size, align='center', bold=None, id=None):
    """Text whose baseline sits at SVG y=by (page coordinates already offset)."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    x = {'center': cx - w / 2, 'right': cx - w, 'left': cx}[align]
    return d.text(x, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('bar' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Sprint velocity · 8-sprint view', eyebrow='Bar · Diagram Design')

    # Y-axis title: rotated mono eyebrow. draw.io rotates about the box centre but bounds-checks the
    # unrotated box, so the centre sits at (28, 230) rather than the original (24, 230).
    d.shape('ytitle', 0, 224 + OY, 56, 12, fill='none', stroke='none', value='STORY POINTS',
            role='eyebrow', color='muted', extra={'rotation': '-90', 'fontSize': '7', 'fontStyle': '0'})

    # Gridlines (drawn behind bars), the top one a touch fainter as in the original.
    for v, gy in TICKS:
        d.line(80, gy + OY, 960, gy + OY, color='ink@0.06' if v == CEIL else 'ink@0.08', width=0.8, id=f'grid{v}')
        label(d, 72, gy + 4 + OY, 32, str(v), 'arrow-label', 'muted', 8, align='right', id=f'tick{v}')

    axis = 'ink@0.20' if dark else 'ink@0.25'
    d.line(80, PLOT_TOP + OY, 80, PLOT_BOT + OY, color=axis, width=1, id='yaxis')
    d.line(80, PLOT_BOT + OY, 960, PLOT_BOT + OY, color=axis, width=1, id='xaxis')

    focal_fill = 'accent@0.14' if dark else 'accent@0.12'
    for i, (name, v, top) in enumerate(SPRINTS):
        focal = name == FOCAL
        x = g4(X0 + i * PITCH)
        h = PLOT_BOT - top
        cx = x + BAR_W / 2
        # Opaque paper mask so the gridlines don't show through the tinted bar.
        d.shape(f'mask-{name}', x, top + OY, BAR_W, h, fill='paper', stroke='none', layer='zones')
        d.shape(f'bar-{name}', x, top + OY, BAR_W, h,
                fill=focal_fill if focal else 'muted@0.15', stroke='accent' if focal else 'muted')
        label(d, cx, top - 8 + OY, 40, str(v), 'arrow-label', 'accent' if focal else 'muted', 8,
              bold=True if focal else False, id=f'val-{name}')
        label(d, cx, 440 + OY, 40, name, 'node-name', 'accent' if focal else 'ink', 11, bold=True, id=f'cat-{name}')

    # Legend: hairline, LEGEND eyebrow, then two bar swatches on their own row (original layout).
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    for i, (sx, fill, stroke, text) in enumerate(((40, focal_fill, 'accent', 'Sprint 5 · record high'),
                                                  (220, 'muted@0.15', 'muted', 'Other sprints'))):
        d.shape(f'legend-sw{i}', sx, 488 + OY, 16, 12, fill=fill, stroke=stroke, rx=2, layer='top')
        label(d, sx + 24, 497 + OY, 140, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
