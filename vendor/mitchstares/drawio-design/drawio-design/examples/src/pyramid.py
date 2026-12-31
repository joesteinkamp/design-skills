"""Pyramid: port of diagram-design assets/example-pyramid.html (+ -dark).

Content pyramid, four layers, point up. Each layer is a path() trapezoid (the apex a triangle)
with its name and sublabel as child text cells, so dragging a layer moves its labels. The side
annotation, left rarity axis, footnote and legend are top-level cells. A pyramid has no
connectors, so the checker reports 0 connectors; that is expected.

Every coordinate is the original's 1000x500 viewBox value shifted down by OY for the title band.
"""
from _common import run
from ddio import Diagram, text_width, snap

OY = 80
# (id, name, sublabel, side note, note x, top y, top half-width, bottom half-width, focal)
# Half-widths step by 64px per 64px layer: the 45 degree slope is shared by every layer.
LAYERS = [
    ('apex', 'Flagship book', 'every 3–5 years', 'the apex', 656, 24, 0, 128, True),
    ('guides', 'Long-form guides', 'quarterly · 4,000+ words', '~4/yr', 716, 152, 128, 192, False),
    ('essays', 'Essays', 'weekly · 800–1,500 words', '~48/yr', 776, 216, 192, 256, False),
    ('posts', 'Short posts', 'daily · ~200 words', '~240/yr', 836, 280, 256, 320, False),
]
CX = 500


def label(d, cx, by, w, value, role, color, size, align='center', bold=None, italic=False, id=None, parent=None, ox=0, oy=0):
    """Text whose SVG baseline sits at page y=by. ox/oy is the parent's origin for child cells."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    x = {'center': cx - w / 2, 'right': cx - w, 'left': cx}[align]
    return d.text(x - ox, top - oy, w, h, value, role=role, color=color, align=align, size=size,
                  bold=bold, italic=italic, id=id, parent=parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('pyramid' + ('-dark' if dark else ''), 1000, 580, skin=skin, profile='default')
    d.title('Content pyramid · what compounds', eyebrow='Pyramid · Diagram Design')

    layer_fill = 'ink@0.04' if dark else 'paper-2'
    apex_fill = 'accent@0.10' if dark else 'accent@0.08'
    side_color = 'muted' if dark else 'soft'

    # Left axis: direction of rarity. Shaft at ink@0.30, arrowhead a separate triangle at ink@0.45.
    d.line(100, 40 + OY, 100, 320 + OY, color='ink@0.30', width=1, id='axis')
    d.path('axis-head', 96, 28 + OY, 8, 12, [('M', 0, 12), ('L', 8, 12), ('L', 4, 0), ('Z',)],
           fill='ink@0.45', stroke='none')
    # Rotated eyebrow, centred on (80, 216) like the original. draw.io rotates about the box centre.
    d.shape('axis-label', 0, 208 + OY, 160, 16, fill='none', stroke='none', value='RARER · FEWER · COMPOUNDS ↑',
            role='eyebrow', color='muted', extra={'rotation': '-90', 'fontSize': '8', 'fontStyle': '0'})

    # Layers, base first so the apex hairline draws over the shared edge (as in the SVG).
    for key, name, sub, note, nx, ty, top_hw, bot_hw, focal in reversed(LAYERS):
        x, y, w, h = CX - bot_hw, ty + OY, 2 * bot_hw, 64 if not focal else 128
        inset = bot_hw - top_hw
        if top_hw == 0:
            cmds = [('M', w / 2, 0), ('L', w, h), ('L', 0, h), ('Z',)]
        else:
            cmds = [('M', inset, 0), ('L', w - inset, 0), ('L', w, h), ('L', 0, h), ('Z',)]
        lid = d.path(key, x, y, w, h, cmds, fill=apex_fill if focal else layer_fill,
                     stroke='accent' if focal else 'rule', stroke_width=1)
        # Name and sublabel: baselines 28/44px below the top of a trapezoid, 96/112px on the apex.
        nb = ty + OY + (96 if focal else 28)
        label(d, CX, nb, 240, name, 'node-name', 'ink', 12, id=f'{key}-name', parent=lid, ox=x, oy=y)
        label(d, CX, nb + 16, 240, sub, 'sublabel', 'muted', 9, id=f'{key}-sub', parent=lid, ox=x, oy=y)
        # Side annotation at the original x (16-28px right of the layer's bottom-right corner), mid-height (apex: beside the label).
        nby = ty + OY + (88 if focal else 36)
        nw = snap(text_width(note, 9, mono=True) + 8)
        label(d, nx, nby, nw, note, 'sublabel', 'accent' if focal else side_color, 9, align='left', id=f'{key}-note')

    # Footnote under the pyramid.
    label(d, CX, 384 + OY, 400, 'The base funds the apex. The apex defines the base.', 'node-name', 'muted', 8.5,
          bold=False, italic=True, id='footnote')

    # Legend: custom swatches (trapezoid layer treatments), built by hand.
    d.line(40, 436 + OY, 960, 436 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 452 + OY, 60, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    d.shape('legend-apex', 40, 464 + OY, 16, 12, fill=apex_fill, stroke='accent', layer='top')
    label(d, 64, 474 + OY, 200, 'Apex — rarest, highest leverage', 'node-name', 'muted', 8.5, align='left',
          bold=False, id='legend-t0')
    d.shape('legend-layer', 280, 464 + OY, 16, 12, fill=layer_fill, stroke='ink@0.25', layer='top')
    label(d, 304, 474 + OY, 220, 'Supporting layer — the volume work', 'node-name', 'muted', 8.5, align='left',
          bold=False, id='legend-t1')
    label(d, 560, 474 + OY, 300, 'Layer width is honest: narrower = rarer shipping cadence.', 'node-name', 'muted',
          8.5, align='left', bold=False, italic=True, id='legend-t2')
    return d


if __name__ == '__main__':
    run(build)
