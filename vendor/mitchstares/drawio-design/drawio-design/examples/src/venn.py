"""Venn: port of diagram-design assets/example-venn.html (light) and example-venn-dark.html (dark).

The two originals are not the same figure in two skins: the light one labels the three lobes
inside each circle and fills the triple intersection solid ink (white focal text), while the
dark one puts the set labels outside, names the three pairwise overlaps, tints the triple
intersection coral and adds a legend strip. build() follows each original.

- Set circles are real draw.io ellipse vertices (1px stroke, low-opacity tint). draw.io has no
  clipPath, so the triple intersection is a stencil path bounded by three circle arcs computed
  from the circle geometry (same region the original's chained clips isolate).
- The dark original's 22px dot-grid background is left out (one cell per dot). Plain paper.
"""
import math
from _common import run
from ddio import Diagram, text_width, snap

R = 140
CIRCLES = {'desirable': (500, 180), 'feasible': (428, 320), 'viable': (572, 320)}


def _meet(c1, c2, other):
    """Intersection point of circles c1, c2 (radius R) that lies inside circle `other`."""
    (x1, y1), (x2, y2) = c1, c2
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    a = d / 2
    h = math.sqrt(R * R - a * a)
    mx, my = x1 + dx / 2, y1 + dy / 2
    for s in (1, -1):
        px, py = mx - s * h * dy / d, my + s * h * dx / d
        if math.hypot(px - other[0], py - other[1]) < R:
            return px, py


def triple_region(d, id, fill, oy=0):
    A, B, C = [(x, y + oy) for x, y in (CIRCLES['desirable'], CIRCLES['feasible'], CIRCLES['viable'])]
    p_ab = _meet(A, B, C)   # lower-right vertex
    p_ac = _meet(A, C, B)   # lower-left vertex
    p_bc = _meet(B, C, A)   # top vertex
    pts = [p_bc, p_ac, p_ab]
    # Box on the 4px grid around the region (the bottom arc on circle A dips to A's lowest
    # point); the stencil is declared at the box size, so local coordinates stay 1:1.
    x0, y0 = 4 * math.floor(min(p[0] for p in pts) / 4), 4 * math.floor(min(p[1] for p in pts) / 4)
    w, h = snap(max(p[0] for p in pts) - x0), snap(A[1] + R - y0)
    loc = lambda p: (p[0] - x0, p[1] - y0)
    # Anticlockwise on screen (top, lower-left, lower-right), so each convex side is a minor arc
    # with sweep 0 (plain SVG semantics). Each side lies on the circle opposite it.
    cmds = [('M', *loc(p_bc)),
            ('A', R, R, 0, 0, 0, *loc(p_ac)),   # left side, on circle C (viable)
            ('A', R, R, 0, 0, 0, *loc(p_ab)),   # bottom, on circle A (desirable)
            ('A', R, R, 0, 0, 0, *loc(p_bc)),   # right side, on circle B (feasible)
            ('Z',)]
    d.path(id, x0, y0, w, h, cmds, fill=fill, stroke='none')


def label(d, cx, by, txt, fs, role, color, align='center', id=None, bold=None, italic=False, mono=False):
    """Text placed by its SVG anchor (x) and baseline (by)."""
    w = snap(text_width(txt, fs, mono=mono) + 8)
    x = {'center': cx - w / 2, 'left': cx, 'right': cx - w}[align]
    d.text(round(x), by - fs, w, fs + 4, txt, role=role, size=fs, color=color, align=align,
           id=id, bold=bold, italic=italic)


def build(skin='light'):
    dark = skin == 'dark'
    # The dark original sets "Desirable" 20px from the top of its SVG, so it gets a deeper title
    # offset to keep clear of the on-canvas title.
    oy = 100 if dark else 80
    d = Diagram('venn' + ('-dark' if dark else ''), 1000, (500 if dark else 480) + oy, skin=skin, profile='default')
    d.title('Good design · Desirable × Feasible × Viable', eyebrow='Venn · Diagram Design')
    for name, color, tint in (('desirable', 'ink', 'ink@0.04'), ('feasible', 'muted', 'muted@0.05'),
                              ('viable', 'soft', 'soft@0.05')):
        cx, cy = CIRCLES[name]
        d.shape(name, cx - R, cy - R + oy, 2 * R, 2 * R, shape='ellipse', fill=tint, stroke=color)

    triple_region(d, 'sweet-spot', 'accent@0.14' if dark else 'ink', oy)

    def two(cx, by, name, sub, name_col, sub_col, align='center', fs=14, track=True, pfx=''):
        label(d, cx, by + oy, name, fs, 'node-name', name_col, align, id=f'{pfx}-name')
        label(d, cx, by + 16 + oy, sub.upper() if track else sub, 9, 'sublabel', sub_col, align, id=f'{pfx}-sub', mono=True)

    if not dark:
        two(500, 96, 'Desirable', 'people want it', 'ink', 'muted', pfx='desirable')
        two(340, 386, 'Feasible', 'we can build it', 'ink', 'muted', pfx='feasible')
        two(660, 386, 'Viable', 'business sustains', 'ink', 'muted', pfx='viable')
        # Focal label on the solid-ink intersection: paper text; the 75% paper sublabel composites
        # over ink to ~#c3c4c8, which is the rule-solid role.
        two(500, 268, 'Shippable', 'the sweet spot', 'paper', 'rule-solid', pfx='shippable')
        return d

    two(500, 20, 'Desirable', 'people want it', 'ink', 'muted', pfx='desirable')
    two(152, 400, 'Feasible', 'we can build it', 'muted', 'muted', align='left', pfx='feasible')
    two(848, 400, 'Viable', 'business sustains', 'soft', 'muted', align='right', pfx='viable')
    two(360, 232, 'Prototype', 'no business model', 'muted', 'muted', fs=12, track=False, pfx='prototype')
    two(640, 232, 'Vaporware', "can't build it", 'muted', 'muted', fs=12, track=False, pfx='vaporware')
    two(500, 368, 'Internal tool', 'nobody wants it', 'muted', 'muted', fs=12, track=False, pfx='internal')
    two(500, 260, 'Shippable', 'the sweet spot', 'accent', 'muted', pfx='shippable')

    # Legend strip (custom ring swatches, so drawn by hand after legend()'s rule-and-eyebrow pattern)
    ly = 456 + oy
    d.line(40, ly, 960, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 60, 12, 'LEGEND', role='eyebrow', size=8, color='muted', id='legend-title')
    d.shape('legend-sw0', 48, ly + 28, 12, 12, shape='ellipse', fill='none', stroke='accent', stroke_width=1.2, layer='top')
    label(d, 68, 492 + oy, 'All three — ship it', 8.5, 'node-name', 'muted', 'left', id='legend-t0', bold=False)
    d.shape('legend-sw1', 188, ly + 28, 12, 12, shape='ellipse', fill='none', stroke='muted', layer='top')
    label(d, 208, 492 + oy, 'Two of three — incomplete', 8.5, 'node-name', 'muted', 'left', id='legend-t1', bold=False)
    label(d, 380, 492 + oy, 'Coral marks the intersection that earns the work. The others name the traps.', 8.5,
          'node-name', 'muted', 'left', id='legend-note', bold=False, italic=True)
    return d


if __name__ == '__main__':
    run(build)
