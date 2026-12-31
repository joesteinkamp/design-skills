"""Quadrant: port of diagram-design assets/example-quadrant.html (+ -dark).

Impact x Effort matrix of eight content projects; "Schematic skill v4" in DO FIRST is the single
accent item. Dots are chart marks (plain shapes); each item label is a child of its dot, so dragging
a dot in draw.io carries its label. Every original y is shifted down by OY for the title band.

The original example's axis labels carry arrow glyphs and HIGH/LOW modifiers and its axes are
ink@0.45 hairlines. The type reference's Jobs-minimal rule forbids those labels, but this is a port
of the example as drawn, so they are kept (see references/type-quadrant.md).
"""
from _common import run
from ddio import Diagram, text_width, snap

OY = 80

ITEMS = [  # (id, cx, cy, label) in the original 1000x500 frame
    ('changelog', 320, 200, 'Update changelog'),
    ('design', 620, 140, 'Design v4 refresh'),
    ('publication', 760, 180, 'New publication'),
    ('footer', 260, 320, 'Fix footer link'),
    ('og', 360, 380, 'Update OG tags'),
    ('pipeline', 640, 380, 'Rewrite build pipeline'),
    ('nuxt', 780, 320, 'Port to Nuxt'),
]


def label(d, x, by, w, value, role, color, size, align='left', bold=None, italic=False, id=None,
          parent=None, origin=(0, 0)):
    """Text whose SVG baseline sits at page y=by; x is the anchor (left/centre/right edge).
    With parent, origin is the parent's page position and the box is placed relative to it."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    bx = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(bx - origin[0], top - origin[1], w, h, value, role=role, color=color, align=align, size=size,
                  bold=bold, italic=italic, id=id, parent=parent)


def disc(d, id, cx, cy, r, fill, box=16):
    """Exact circle of radius r centred on (cx, cy), drawn inside a box on the 4px grid.
    Returns (id, box origin)."""
    x0, y0 = cx - box // 2, cy - box // 2
    c = box / 2
    cid = d.path(id, x0, y0, box, box,
                 [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)], fill=fill)
    return cid, (x0, y0)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('quadrant' + ('-dark' if dark else ''), 1000, 580, skin=skin, profile='default')
    d.title('Content ideas · Impact × Effort', eyebrow='Quadrant · Diagram Design')

    # DO FIRST tint (accent at 3%). 380x170 is off the 4px grid, so the exact rect is drawn inside a
    # 380x172 path box. Zones layer: behind the axes.
    d.path('tint-do-first', 120, 80 + OY, 380, 172, [('M', 0, 0), ('L', 380, 0), ('L', 380, 170), ('L', 0, 170), ('Z',)],
           fill='accent@0.03', layer='zones')

    # Axis cross
    d.line(120, 250 + OY, 880, 250 + OY, color='ink@0.45', width=1, id='axis-x')
    d.line(500, 80 + OY, 500, 420 + OY, color='ink@0.45', width=1, id='axis-y')

    # Axis end labels (8px mono, muted), as drawn in the original
    for i, (x, by, txt, al) in enumerate([(880, 266, 'HIGH EFFORT →', 'right'), (120, 266, '← LOW EFFORT', 'left'),
                                          (512, 80, '↑ HIGH IMPACT', 'left'), (512, 432, '↓ LOW IMPACT', 'left')]):
        w = snap(text_width(txt, 8, mono=True) + 8)
        label(d, x, by + OY, w, txt, 'eyebrow', 'muted', 8, align=al, bold=False, id=f'axis-label{i}')

    # Quadrant corner labels (9px mono); DO FIRST in accent, bold
    for qid, x, by, txt, al, col, b in [('q-do-first', 140, 104, 'DO FIRST', 'left', 'accent', True),
                                        ('q-major', 860, 104, 'MAJOR PROJECTS', 'right', 'muted', False),
                                        ('q-quick', 140, 412, 'QUICK WINS', 'left', 'muted', False),
                                        ('q-avoid', 860, 412, 'AVOID', 'right', 'muted', False)]:
        w = snap(text_width(txt, 9, mono=True) + 8)
        label(d, x, by + OY, w, txt, 'eyebrow', col, 9, align=al, bold=b, id=qid)

    # Focal item: r=6 accent dot, label in ink at 600
    fid, forg = disc(d, 'item-schematic', 220, 140 + OY, 6, 'accent')
    t = 'Schematic skill v4'
    label(d, 232, 144 + OY, snap(text_width(t, 11) + 8), t, 'node-name', 'ink', 11, bold=True,
          id='item-schematic-label', parent=fid, origin=forg)

    # Candidate items: r=4 ink dots, labels 12px right of centre in muted
    for iid, cx, cy, t in ITEMS:
        x0, y0 = cx - 4, cy - 4 + OY
        did = d.shape(f'item-{iid}', x0, y0, 8, 8, shape='ellipse', fill='ink', stroke='none')
        label(d, cx + 12, cy + 4 + OY, snap(text_width(t, 11) + 8), t, 'node-name', 'muted', 11, bold=False,
              id=f'item-{iid}-label', parent=did, origin=(x0, y0))

    # Legend (by hand: round keys and the LEGEND eyebrow on its own line, as in the original)
    d.line(40, 456 + OY, 960, 456 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 472 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    disc(d, 'legend-focal', 52, 488 + OY, 6, 'accent')
    label(d, 68, 492 + OY, snap(text_width('Start tomorrow', 8.5) + 8), 'Start tomorrow', 'node-name', 'muted', 8.5,
          bold=False, id='legend-t0')
    d.shape('legend-item', 188, 484 + OY, 8, 8, shape='ellipse', fill='ink', stroke='none', layer='top')
    label(d, 208, 492 + OY, snap(text_width('Candidate project', 8.5) + 8), 'Candidate project', 'node-name', 'muted',
          8.5, bold=False, id='legend-t1')
    note = 'Position is the signal. Colour is reserved for the single action item.'
    label(d, 336, 492 + OY, snap(text_width(note, 8.5) + 8), note, 'node-name', 'muted', 8.5, bold=False,
          italic=True, id='legend-note')
    return d


if __name__ == '__main__':
    run(build)
