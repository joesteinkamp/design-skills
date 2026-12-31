"""Beeswarm: port of diagram-design assets/example-beeswarm.html (+ -dark).

138 per-request latency samples for one endpoint, one dot per request on a shared linear value axis
(x = 80 + 2*ms, 0-440 ms). The vertical offset is greedy packing at pitch 10 (2r+2) around the y=230
midline and carries no value. Each sample is declared once as (ms, slot); x comes from the value and
y = 230 + 10*slot from the packing. Every dot is r=4, on a paper underlay, as a path() circle with an
exact centre in a 4px-snapped box. One ink fill for every non-focal dot; one accent dot (req-4c1f).
"""
import math

from _common import run
from ddio import Diagram, text_width

OY = 80
R = 4
MID, PITCH = 230, 10
# (value ms, packing slot) in the original paint order.
SAMPLES = [
    (52, 0), (53, -1), (55, 1), (56, -2), (60, 0), (61, -1), (61, 1), (67, 0), (69, -1), (73, 0), (76, -1), (76, 1),
    (77, -2), (80, 0), (80, 2), (82, -1), (82, 1), (83, -2), (84, -3), (84, 3), (84, -4), (85, 0), (85, 2), (86, 4),
    (87, -1), (88, 1), (88, -2), (88, -5), (89, -3), (89, 3), (90, 0), (90, 2), (90, -4), (91, 4), (94, -1), (95, 0),
    (99, -1), (99, 1), (99, -2), (103, 0), (103, 2), (105, -1), (105, 1), (106, -2), (106, -3), (106, 3), (106, -4),
    (106, 4), (107, -5), (107, 5), (108, 0), (109, 2), (110, -1), (110, 1), (110, -6), (113, 0), (114, -2), (114, 2),
    (115, -1), (115, 1), (116, -3), (117, 3), (117, -4), (117, 4), (118, 0), (118, -5), (119, -2), (120, -1), (122, 1),
    (123, 0), (123, 2), (127, -1), (127, 1), (127, -2), (127, -3), (128, 0), (131, 2), (132, -1), (135, 0), (137, -1),
    (141, 0), (143, -1), (145, 1), (145, -2), (146, 0), (148, -1), (150, 1), (151, 0), (152, -2), (152, 2), (153, -1),
    (155, 1), (155, -3), (157, 0), (157, -2), (161, -1), (162, 0), (164, 1), (174, 0), (182, 0), (187, 0), (189, -1),
    (190, 1), (194, 0), (195, -1), (195, 1), (196, -2), (196, 2), (197, -3), (201, 0), (204, -1), (206, 0), (207, 1),
    (214, 0), (215, -1), (217, 1), (219, 0), (225, 0), (229, -1), (233, 0), (233, 1), (238, 0), (249, 0), (255, 0),
    (256, -1), (264, 0), (268, -1), (277, 0), (280, -1), (283, 0), (285, -1), (286, 1), (289, 0), (289, -2), (312, 0),
    (388, 0), (402, 0), (431, 0),
]
NAMED = {388: 'req-77d3', 402: 'req-09aa', 431: 'req-4c1f'}
FOCAL = 431
# The p99 tail labels: one tier each, alternating sides; (value, leader y1, y2, mask x, mask y, colour)
LABELS = [(388, 222, 158, 826, 141, 'muted'), (402, 238, 298, 854, 301, 'muted'), (431, 222, 128, 912, 111, 'ink')]
X_TICKS = [(0, 80), (100, 280), (200, 480), (300, 680), (400, 880)]
SOURCE = ('ONE DOT = ONE REQUEST · VALUE AXIS 0–440 MS, LINEAR FROM ZERO · VERTICAL SPREAD IS PACKING, '
          'NOT A VALUE · ILLUSTRATIVE FIGURES, NOT MEASURED TRAFFIC')


def vx(ms):
    return 80 + 2 * ms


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


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('beeswarm' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('The median hides the tail', eyebrow='Beeswarm · Diagram Design')

    label(d, 520, 492 + OY, 160, 'PER-REQUEST LATENCY, MS', 'eyebrow', 'muted', 7, id='xtitle')

    # Vertical gridlines only: the swarm axis has no scale to grid. Value axis from zero; no y axis.
    for v, gx in X_TICKS[1:]:
        d.line(gx, 40 + OY, gx, 420 + OY, color='ink@0.08', width=0.8, id=f'vgrid{v}')
    d.line(80, 420 + OY, 960, 420 + OY, color='ink@0.25', width=1, id='xaxis')
    for v, gx in X_TICKS:
        label(d, gx, 440 + OY, 32, str(v), 'arrow-label', 'muted', 8, id=f'xtick{v}')

    # The swarm: one dot per request at exactly its value; the slot is packing only.
    assert len(SAMPLES) == 138 and len({(v, s) for v, s in SAMPLES}) == 138
    pts = [(vx(v), MID + PITCH * slot) for v, slot in SAMPLES]
    assert all((ax - bx) ** 2 + (ay - by) ** 2 >= (2 * R) ** 2
               for i, (ax, ay) in enumerate(pts) for bx, by in pts[i + 1:]), 'two dots overprint'
    for i, (v, slot) in enumerate(SAMPLES):
        cx, cy = vx(v), MID + PITCH * slot + OY
        key = NAMED.get(v, f'dot{i}')
        circle(d, f'{key}-under', cx, cy, R, 'paper')
        if v == FOCAL:
            circle(d, key, cx, cy, R, 'accent@0.55', stroke='accent', width=1.2)
        else:
            circle(d, key, cx, cy, R, 'ink@0.55', stroke='muted', width=0.75)

    # Tail labels: hairline leader (unbound), 60x12 paper mask, 8px mono caps; the focal label is ink.
    for v, y1, y2, mx, my, color in LABELS:
        d.line(vx(v), y1 + OY, vx(v), y2 + OY, color='ink@0.10', width=0.8, id=f'{NAMED[v]}-leader')
        d.text(mx, my + OY, 60, 12, NAMED[v].upper(), role='arrow-label', color=color, align='center', size=8,
               id=f'{NAMED[v]}-label', mask=True)

    # Legend: rule, LEGEND + source line on one baseline, then the two keys.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    sw = math.ceil(text_width(SOURCE, 8, mono=True)) + 8
    label(d, 960, 478 + OY, sw, SOURCE, 'arrow-label', 'muted', 8, align='right', id='legend-source')
    ky = 490 + OY
    circle(d, 'legend-k0', 52, ky, R, 'accent@0.55', stroke='accent', width=1.2, layer='top')
    label(d, 68, 494 + OY, 260, 'req-4c1f · focal, the slowest request in the window', 'node-name', 'muted', 8.5,
          align='left', bold=False, id='legend-t0')
    circle(d, 'legend-k1', 660, ky, R, 'ink@0.55', stroke='muted', width=0.75, layer='top')
    label(d, 676, 494 + OY, 220, 'request · vertical offset is packing only', 'node-name', 'muted', 8.5,
          align='left', bold=False, id='legend-t1')
    return d


if __name__ == '__main__':
    run(build)
