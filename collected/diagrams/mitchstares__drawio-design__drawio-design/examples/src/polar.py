"""Polar chart: port of diagram-design assets/example-polar.html (+ -dark).

Request demand by UTC window: one series over eight clockwise 3-hour windows, 12-15 as the single
accent ray. Geometry follows the original exactly (centre (500, 230), R = 160, rings at 20%..100%,
labels at R+28 / R+44) shifted down by OY for the on-canvas title.

Chart marks are plain geometry, not connected edges: rings are ellipses, spokes and value rays are
plain lines, endpoint markers are small path() circles. OY = 82 (not 80) puts the centre on y = 312,
so every ring box lands on the 4px grid; each marker circle keeps its exact off-grid centre inside a
grid-aligned path box, so markers stay individually selectable.
"""
import math

from _common import run
from ddio import Diagram

OY = 82                       # title band; every original y is shifted down by this
CX, CY, R = 500, 230 + OY, 160
SCALE_MAX = 100
START_ANGLE, CLOCKWISE = -90, True
CATEGORIES = [('00–03', 32), ('03–06', 18), ('06–09', 24), ('09–12', 58),
              ('12–15', 100), ('15–18', 82), ('18–21', 76), ('21–24', 45)]
FOCAL = '12–15'
UNIT_NOTE = '% OF DAILY PEAK · 0–100'
SOURCE_NOTE = 'Illustrative normalized workload profile'


def g4(v):
    """Largest multiple of 4 not above v."""
    return int(math.floor(v / 4) * 4)


def label(d, x, by, w, value, role, color, size, anchor='middle', bold=None, id=None):
    """Text whose SVG baseline sits at y=by; anchor is the SVG text-anchor at x."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left, align = {'middle': (x - w / 2, 'center'), 'start': (x, 'left'), 'end': (x - w, 'right')}[anchor]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)


def circle(d, id, cx, cy, r, stroke, stroke_width=1.2):
    """Constant-size endpoint marker: an exact circle inside a grid-aligned path box."""
    pad = r + 2
    bx, by = g4(cx - pad), g4(cy - pad)
    w = h = max(int(math.ceil((cx + pad - bx) / 4) * 4), int(math.ceil((cy + pad - by) / 4) * 4))
    lx, ly = cx - bx, cy - by
    cmds = [('M', lx - r, ly), ('A', r, r, 0, 1, 0, lx + r, ly), ('A', r, r, 0, 1, 0, lx - r, ly), ('Z',)]
    return d.path(id, bx, by, w, h, cmds, fill='paper', stroke=stroke, stroke_width=stroke_width)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('polar' + ('-dark' if dark else ''), 1000, 604, skin=skin, profile='default')
    d.title('Request demand by UTC window', eyebrow='Polar · Diagram Design')

    # Unit/scale note top left (mono caps; draw.io drops the 0.14em tracking).
    label(d, 40, 28 + OY, 160, UNIT_NOTE, 'arrow-label', 'muted', 8, anchor='start', id='unit')

    # Grid rings at 20%..100%, the outer one stronger. Structural marks: zones layer, behind rays.
    for k in range(1, 6):
        r = R * k / 5
        d.shape(f'ring{k}', CX - r, CY - r, 2 * r, 2 * r, shape='ellipse', fill='none',
                stroke='ink@0.20' if k == 5 else 'ink@0.10', stroke_width=0.8, layer='zones')

    n = len(CATEGORIES)
    sign = 1 if CLOCKWISE else -1
    angles = [math.radians(START_ANGLE) + sign * 2 * math.pi * i / n for i in range(n)]

    # Category spokes, centre to R, no arrowheads.
    for i, th in enumerate(angles):
        d.line(CX, CY, CX + R * math.cos(th), CY + R * math.sin(th), color='ink@0.16', width=0.8, id=f'spoke{i}')

    # Ring scale labels on the first axis only, plus the shared zero at the centre.
    for k in range(1, 6):
        label(d, 492, 230 - 32 * k + 3 + OY, 24, f'{SCALE_MAX * k // 5:g}', 'arrow-label', 'muted', 8,
              anchor='end', id=f'scale{k}')
    label(d, 508, 233 + OY, 12, '0', 'arrow-label', 'muted', 8, anchor='start', id='scale0')

    # Value rays (non-focal first, focal last so it sits on top), then markers above every ray.
    order = sorted(range(n), key=lambda i: CATEGORIES[i][0] == FOCAL)
    for i in order:
        name, v = CATEGORIES[i]
        if v == 0:
            continue                       # zero: no ray, no marker; spoke and "0" label remain
        focal = name == FOCAL
        rv = R * v / SCALE_MAX
        x, y = CX + rv * math.cos(angles[i]), CY + rv * math.sin(angles[i])
        d.line(CX, CY, x, y, color='accent' if focal else 'muted', width=2.4 if focal else 2,
               id=f'ray{i}', layer='edges')
    for i in order:
        name, v = CATEGORIES[i]
        if v == 0:
            continue
        focal = name == FOCAL
        rv = R * v / SCALE_MAX
        x, y = CX + rv * math.cos(angles[i]), CY + rv * math.sin(angles[i])
        circle(d, f'marker{i}', x, y, 5 if focal else 4, 'accent' if focal else 'muted')

    # Category names at R+28 and values at R+44: horizontal, upright. Anchor middle within 15 deg
    # of vertical, start on the right half, end on the left. The original drops the value 16px
    # on the horizontal axis and 12px on the lower diagonals so it clears the name.
    for i, (name, v) in enumerate(CATEGORIES):
        th = angles[i]
        c, s = math.cos(th), math.sin(th)
        deg = (math.degrees(th) + 360) % 360
        near_vertical = min(abs(deg - 90), abs(deg - 270)) <= 15
        anchor = 'middle' if near_vertical else ('start' if c > 0 else 'end')
        if near_vertical:
            dy = 0
        elif abs(s) < 1e-6:
            dy = 16
        elif s > 0:
            dy = 12
        else:
            dy = 0
        label(d, CX + (R + 28) * c, CY + (R + 28) * s, 48, name, 'node-name', 'ink', 11,
              anchor=anchor, bold=True, id=f'cat{i}')
        label(d, CX + (R + 44) * c, CY + (R + 44) * s + dy, 28, f'{v:g}', 'arrow-label', 'muted', 8,
              anchor=anchor, id=f'val{i}')

    # Source note under a hairline.
    d.line(40, 468 + OY, 960, 468 + OY, color='ink@0.10', width=0.8, id='rule', layer='top')
    label(d, 40, 488 + OY, 240, SOURCE_NOTE, 'arrow-label', 'muted', 8, anchor='start', id='source')
    return d


if __name__ == '__main__':
    run(build)
