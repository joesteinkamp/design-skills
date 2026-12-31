"""Waterfall chart: port of diagram-design assets/example-waterfall.html (+ -dark).

Cloud budget bridge FY25 -> FY26 ($K / month): 240 + 64 - 38 + 22 - 52 = 236, storage tiering as
the single focal bridge. A chart, not a schematic: bars are plain shapes / paths, carries and axes
are plain line() cells (nothing needs to drag with an arrow).

Honesty: every bar top and bottom sits exactly where the shared scale y = 420 - 0.95 v puts its
running totals (the original rounds to the nearest pixel). Bar x and width are layout and sit on
the 4px grid already (pitch 144, width 96, first bar x=112). A bar whose top or bottom is off the
grid is drawn as a path() rectangle at its exact page coordinates inside a box snapped outward to
the grid, so the checker's grid rule never moves money.
"""
import math
from decimal import Decimal

from _common import run
from ddio import Diagram

OY = 80                          # title band; every original y is shifted down by this
FLOOR, CEIL = 0, 400             # value domain: anchored at 0, never truncated
PLOT_TOP, PLOT_BOT = 40, 420     # original plot band inside the 1000x500 viewBox
K = Decimal('0.95')              # px per unit: (420 - 40) / 400
PITCH, BAR_W, X0 = 144, 96, 112
# (name, role, declared value). role is 'total', 'subtotal' or 'delta'; totals/subtotals unsigned,
# deltas signed. A subtotal anchors at the floor like a total and must equal the walk so far.
WALK = [('FY25 base', 'total', 240), ('Headcount', 'delta', +64), ('Reserved inst.', 'delta', -38),
        ('ML workloads', 'delta', +22), ('Storage tiering', 'delta', -52), ('FY26 plan', 'total', 236)]
FOCAL = 'Storage tiering'
TICKS = [100, 200, 300, 400]


def ypos(v):
    """Page-free y of value v in the original viewBox, rounded to the nearest integer pixel."""
    return int((Decimal(PLOT_BOT) - K * Decimal(v)).quantize(Decimal('1'), rounding='ROUND_HALF_UP'))


def resolve(walk):
    """Running totals -> (name, role, value, lo_level, hi_level) per bar. Asserts conservation."""
    if walk[0][1] != 'total' or walk[0][2] <= 0:
        raise ValueError('degenerate start: the first bar must be a positive total')
    run_total, out = Decimal(0), []
    for name, role, v in walk:
        v = Decimal(v)
        if role in ('total', 'subtotal'):
            if out and v != run_total:
                raise ValueError(f'{name}: declared {v} but the walk reaches {run_total}')
            run_total = v
            out.append((name, role, v, Decimal(0), v))
        else:
            if v == 0:
                raise ValueError(f'{name}: zero bridges are dropped, never drawn')
            before, run_total = run_total, run_total + v
            out.append((name, role, v, min(before, run_total), max(before, run_total)))
    return out


def label(d, cx, by, w, value, role, color, size, align='center', bold=None, id=None):
    """Text whose SVG baseline sits at by (page coordinates); cx is the anchor point."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    x = {'center': cx - w / 2, 'right': cx - w, 'left': cx}[align]
    return d.text(x, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)


def rect(d, id, x, y0, y1, w, fill, stroke, layer='nodes'):
    """Rectangle with exact page top/bottom. On-grid -> shape(); off-grid -> path() rectangle in a
    box snapped outward to the 4px grid (the drawn edges keep their exact data positions)."""
    if y0 % 4 == 0 and y1 % 4 == 0:
        return d.shape(id, x, y0, w, y1 - y0, fill=fill, stroke=stroke, layer=layer)
    b0, b1 = math.floor(y0 / 4) * 4, math.ceil(y1 / 4) * 4
    cmds = [('M', 0, y0 - b0), ('L', w, y0 - b0), ('L', w, y1 - b0), ('L', 0, y1 - b0), ('Z',)]
    return d.path(id, x, b0, w, b1 - b0, cmds, fill=fill, stroke=stroke, layer=layer)


def rotated_caption(d, id, cx, cy, value, size=7):
    """Mono caption rotated -90 deg about (cx, cy). A text cell (style 'text'), so it may centre on
    the original x=24 even though its unrotated box starts left of the page."""
    w = math.ceil(len(value) * 0.62 * size) + 8
    d.shape(id, cx - w / 2, cy - 6, w, 12, fill='none', stroke='none', value=value, role='eyebrow',
            color='muted', extra={'text': None, 'rotation': '-90', 'fontSize': f'{size:g}', 'fontStyle': '0'},
            layer='top')


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('waterfall' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Cloud budget bridge · FY25 → FY26', eyebrow='Waterfall · Diagram Design')

    rotated_caption(d, 'ytitle', 24, 230 + OY, 'CLOUD SPEND · $K / MO')

    # Gridlines (behind bars), top one a touch fainter, and right-aligned tick labels at x=72.
    for v in TICKS:
        gy = ypos(v)
        d.line(80, gy + OY, 960, gy + OY, color='ink@0.06' if v == CEIL else 'ink@0.08', width=0.8, id=f'grid{v}')
        label(d, 72, gy + 4 + OY, 32, str(v), 'arrow-label', 'muted', 8, align='right', id=f'tick{v}')

    axis = 'ink@0.20' if dark else 'ink@0.25'
    d.line(80, PLOT_TOP + OY, 80, PLOT_BOT + OY, color=axis, width=1, id='yaxis')
    d.line(80, PLOT_BOT + OY, 960, PLOT_BOT + OY, color=axis, width=1, id='xaxis')

    bars = resolve(WALK)
    carry = 'ink@0.40' if dark else 'ink@0.55'
    focal_fill = 'accent@0.14' if dark else 'accent@0.12'
    total_fill = 'ink@0.08'
    up_fill = 'muted@0.15'

    # Carries: the running total after bar i crosses the gap to bar i+1 at its own level.
    level = Decimal(0)
    for i, (name, role, v, lo, hi) in enumerate(bars[:-1]):
        level = v if role != 'delta' else level + v
        cy = ypos(level) + OY
        x1 = X0 + i * PITCH + BAR_W
        d.line(x1, cy, x1 + PITCH - BAR_W, cy, color=carry, width=1, id=f'carry{i}')

    for i, (name, role, v, lo, hi) in enumerate(bars):
        x = X0 + i * PITCH
        cx = x + BAR_W / 2
        top, bot = ypos(hi) + OY, ypos(lo) + OY
        slug = name.lower().replace(' ', '-').replace('.', '')
        focal = name == FOCAL
        if role != 'delta':
            fill, stroke = total_fill, 'ink'
        elif focal:
            fill, stroke = focal_fill, 'accent'
        elif v > 0:
            fill, stroke = up_fill, 'muted'
        else:
            fill, stroke = 'paper', 'muted'          # decrease: hollow, same muted stroke
        # Opaque paper mask (zones layer) so gridlines don't show through the tint.
        rect(d, f'mask-{slug}', x, top, bot, BAR_W, 'paper', 'none', layer='zones')
        rect(d, f'bar-{slug}', x, top, bot, BAR_W, fill, stroke)

        # Value label: totals and increases above (baseline top-8), decreases below (bottom+12).
        txt = str(v) if role != 'delta' else (f'+{v}' if v > 0 else f'−{-v}')
        by = top - 8 if (role != 'delta' or v > 0) else bot + 12
        vcol = ('accent' if dark else 'ink') if focal else 'muted'
        label(d, cx, by, 40, txt, 'arrow-label', vcol, 8, bold=True if focal else False, id=f'val-{slug}')
        ccol = 'accent' if (focal and dark) else 'ink'
        label(d, cx, 440 + OY, 120, name, 'node-name', ccol, 11, bold=True, id=f'cat-{slug}')

    # Legend: hairline, LEGEND eyebrow, then one key per treatment on its own row.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    keys = ((40, total_fill, 'ink', 'Start / end total', 120),
            (200, up_fill, 'muted', 'Cost added', 100),
            (340, 'paper', 'muted', 'Cost removed', 100),
            (480, focal_fill, 'accent', 'Storage tiering · largest saving', 200))
    for i, (sx, fill, stroke, text, tw) in enumerate(keys):
        d.shape(f'legend-sw{i}', sx, 488 + OY, 16, 12, fill=fill, stroke=stroke, rx=2, layer='top')
        label(d, sx + 24, 497 + OY, tw, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
