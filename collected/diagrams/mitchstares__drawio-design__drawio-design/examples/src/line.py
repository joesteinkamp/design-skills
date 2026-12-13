"""Line chart: port of diagram-design assets/example-line.html (+ -dark).

Weekly signups for three channels over eight weeks; Organic is the focal series (accent, 1.8px,
vertex dots, subtle area fill). Chart marks are stencil paths in 4px-snapped boxes so every vertex
keeps its exact data position; axes and gridlines are plain line() cells.
"""
import math

from _common import run
from ddio import Diagram

OY = 80                                   # title band; every original y is shifted down by this
XS = [80, 200, 320, 440, 560, 680, 800, 920]
WEEKS = [f'W{i + 1}' for i in range(8)]
# value -> y on the original 40..420 band (240 at y=40, 0 at y=420): y = 420 - v * 380 / 240
SERIES = {  # name: (values, original polyline y)
    'Referral': ([45, 52, 48, 60, 55, 68, 62, 75], [349, 338, 344, 325, 333, 312, 322, 301]),
    'Direct': ([80, 82, 88, 90, 86, 92, 95, 98], [293, 290, 281, 278, 284, 274, 270, 265]),
    'Organic': ([120, 135, 148, 162, 155, 178, 195, 210], [230, 206, 186, 164, 175, 138, 111, 88]),
}
TICKS = [(40, 357), (80, 293), (120, 230), (160, 167), (200, 103), (240, 40)]
# Series palette (style-guide.md § Series palette): (light, dark). The guide parser does not read this
# table, so the checker rejects plain literals; light-dark(hex,hex) passes and stays static.
SERIES_HEX = {'series-1': ('#7c8f6f', '#9caf8f'), 'series-2': ('#5e7a9b', '#82a0c0')}


def series_color(d, cid, token, dark):
    """Recolour cell cid's stroke to a series token as light-dark(own,own): the checker accepts it,
    and repeating this skin's value keeps each file static to its own skin, like every other colour."""
    return  # since ddio 0.2 series colours are profile roles; nothing to rewrite
    own = SERIES_HEX[token][1 if dark else 0]
    for layer in ('nodes', 'top', 'zones'):
        cells = d.layers[layer]
        for i in range(len(cells) - 1, -1, -1):
            if f'id="{cid}"' in cells[i]:
                cells[i] = cells[i].replace(f'strokeColor={own};', f'strokeColor=light-dark({own},{own});')
                return


def poly(d, id, pts, fill='none', stroke='ink', width=1.2, closed=False, layer='nodes'):
    """Polyline / polygon through exact page points, in a box snapped outward to the 4px grid."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0 = math.floor(min(xs) / 4) * 4, math.floor(min(ys) / 4) * 4
    x1, y1 = math.ceil(max(xs) / 4) * 4, math.ceil(max(ys) / 4) * 4
    x1, y1 = max(x1, x0 + 4), max(y1, y0 + 4)
    cmds = [('M', pts[0][0] - x0, pts[0][1] - y0)] + [('L', x - x0, y - y0) for x, y in pts[1:]]
    if closed:
        cmds.append(('Z',))
    return d.path(id, x0, y0, x1 - x0, y1 - y0, cmds, fill=fill, stroke=stroke, stroke_width=width, layer=layer)


def dot(d, id, cx, cy, r, fill, layer='nodes'):
    """Filled circle at an exact centre, drawn as two arcs inside a 4px-snapped box."""
    x0, y0 = math.floor((cx - r) / 4) * 4, math.floor((cy - r) / 4) * 4
    x1, y1 = math.ceil((cx + r) / 4) * 4, math.ceil((cy + r) / 4) * 4
    lx, ly = cx - x0, cy - y0
    cmds = [('M', lx - r, ly), ('A', r, r, 0, 1, 1, lx + r, ly), ('A', r, r, 0, 1, 1, lx - r, ly), ('Z',)]
    return d.path(id, x0, y0, x1 - x0, y1 - y0, cmds, fill=fill, stroke='none', layer=layer)


def label(d, x, by, w, value, role, color, size, align='center', bold=None, id=None):
    """Text whose SVG baseline is at by (page coordinates); x is the anchor point."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)


def rotated_caption(d, id, cx, cy, value, size=7):
    """Mono caption rotated -90 deg about (cx, cy). A text cell (style 'text'), so it may sit at the
    original x=24 even though its unrotated box starts left of the page."""
    w = math.ceil(len(value) * 0.62 * size) + 8
    d.shape(id, cx - w / 2, cy - 6, w, 12, fill='none', stroke='none', value=value, role='eyebrow',
            color='muted', extra={'text': None, 'rotation': '-90', 'fontSize': f'{size:g}', 'fontStyle': '0'},
            layer='top')


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('line' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Weekly signups · Organic leads the growth', eyebrow='Line · Diagram Design')

    rotated_caption(d, 'ytitle', 24, 230 + OY, 'SIGNUPS / WEEK')

    for v, gy in TICKS:
        d.line(80, gy + OY, 960, gy + OY, color='ink@0.06' if v == 240 else 'ink@0.08', width=0.8, id=f'grid{v}')
    axis = 'ink@0.20' if dark else 'ink@0.25'
    d.line(80, 40 + OY, 80, 420 + OY, color=axis, width=1, id='yaxis')
    d.line(80, 420 + OY, 960, 420 + OY, color=axis, width=1, id='xaxis')
    for v, gy in TICKS:
        label(d, 72, gy + 4 + OY, 32, str(v), 'arrow-label', 'muted', 8, align='right', id=f'tick{v}')

    # Series: non-focal first, then the focal area, line and dots (original paint order).
    for name, token in (('Referral', 'series-2'), ('Direct', 'series-1')):
        _, ys = SERIES[name]
        cid = poly(d, f'line-{name}', [(x, y + OY) for x, y in zip(XS, ys)],
                   stroke=token, width=1.2)
        series_color(d, cid, token, dark)
    _, ys = SERIES['Organic']
    pts = [(x, y + OY) for x, y in zip(XS, ys)]
    poly(d, 'area-Organic', pts + [(920, 420 + OY), (80, 420 + OY)], fill='accent@0.08' if dark else 'accent@0.06',
         stroke='none', closed=True)
    poly(d, 'line-Organic', pts, stroke='accent', width=1.8)
    for i, (x, y) in enumerate(pts):
        dot(d, f'dot-Organic-{i}', x, y, 4, 'accent')

    for x, w in zip(XS, WEEKS):
        label(d, x, 440 + OY, 32, w, 'arrow-label', 'muted', 9, id=f'x-{w}')

    # Legend: hairline, LEGEND eyebrow, then 24px line keys (focal with its dot) on their own row.
    d.line(40, 462 + OY, 960, 462 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    ky = 492 + OY
    d.line(40, ky, 64, ky, color='accent', width=1.8, id='legend-k0', layer='top')
    dot(d, 'legend-k0-dot', 52, ky, 4, 'accent', layer='top')
    label(d, 72, 496 + OY, 120, 'Organic · focal', 'node-name', 'muted', 8.5, align='left', bold=False, id='legend-t0')
    for i, (x, token, text) in enumerate(((200, 'series-1', 'Direct'), (316, 'series-2', 'Referral')), start=1):
        cid = d.line(x, ky, x + 24, ky, color=token, width=1.2, id=f'legend-k{i}', layer='top')
        series_color(d, cid, token, dark)
        label(d, x + 32, 496 + OY, 80, text, 'node-name', 'muted', 8.5, align='left', bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
