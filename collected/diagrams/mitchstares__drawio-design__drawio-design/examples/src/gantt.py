"""Gantt: port of diagram-design assets/example-gantt.html (+ -dark).

Q2 product launch, twelve weeks in three phases, Design review as the single accent bar.
Bars, gridlines and labels are chart marks: plain shape()/line()/text() cells, no connectors.

Geometry follows the original 0 0 1000 500 frame shifted down by OY = 80 for the on-canvas title.
The original week pitch is 63px (W_x = 200 + i*63), which is off the 4px grid the checker needs
for top-level vertices. Every week boundary is rounded half-up to the nearest 4px
(200 264 328 388 452 516 580 640 704 768 832 892 956), and the gridlines, month labels and bars
all use the rounded values, so bar ends still sit exactly on their gridlines (at most 2px off).
"""
from _common import run
from ddio import Diagram

OY = 80
LEFT, RIGHT = 200, 956
WEEKS = 12
MONTHS = [('April', 0), ('May', 4), ('June', 8)]   # each month spans 4 weeks
# (phase, zone y, zone h, [(task, start week index, end week index)]) in original coordinates.
# The original DESIGN zone is 120px tall and its bottom (292) cuts through the Design review bar
# (272-296); it is 128px here so the zone holds all three rows.
PHASES = [
    ('DISCOVERY', 72, 84, [('Market research', 0, 2), ('User interviews', 1, 3)]),
    ('DESIGN', 172, 128, [('Wireframes', 3, 5), ('Prototype', 4, 7), ('Design review', 7, 8)]),
    ('LAUNCH', 312, 88, [('Development', 6, 10), ('Beta testing', 9, 11)]),
]
FOCAL = 'Design review'
ROW_Y = {'Market research': 84, 'User interviews': 124, 'Wireframes': 184, 'Prototype': 224,
         'Design review': 264, 'Development': 324, 'Beta testing': 364}


def wx(i):
    """Week boundary i, rounded half-up to the 4px grid."""
    return int((200 + i * 63) / 4 + 0.5) * 4


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None):
    """Text whose SVG baseline sits at by (page y). x is the anchor for the given align."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('gantt' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('Q2 product launch · 12-week plan', eyebrow='Gantt · Diagram Design')

    zone_fill = 'ink@0.03' if dark else 'ink@0.02'
    for name, zy, zh, _ in PHASES:
        d.shape(f'zone-{name.lower()}', 12, zy + OY, 976, zh, fill=zone_fill, stroke='ink@0.10',
                stroke_width=0.8, rx=6, layer='zones')

    # Paper band behind each row label (original: x=20, y=ROW_Y+8, 176x24); lighter over the zone tint.
    for task, ry in ROW_Y.items():
        slug = task.lower().replace(' ', '-')
        d.shape(f'labelbg-{slug}', 20, ry + 8 + OY, 176, 24, fill='paper', stroke='none', layer='zones')

    # Month headers (9px 600 ink, centred over each month) and dashed month separators.
    for m, i in MONTHS:
        label(d, wx(i + 2), 52 + OY, 60, m, 'node-name', 'ink', 9, align='center', bold=True, id=f'month-{m}')
    for i in (4, 8):
        d.line(wx(i), 36 + OY, wx(i), 416 + OY, color='ink@0.08', width=0.8, dashed='3 3', id=f'msep{i}')
    # Week gridlines (hairline), skipping month boundaries.
    for i in range(1, WEEKS):
        if i % 4:
            d.line(wx(i), 60 + OY, wx(i), 416 + OY, color='ink@0.05', width=0.6, id=f'week{i}')

    axis = 'ink@0.15' if dark else 'ink@0.20'
    d.line(LEFT, 60 + OY, RIGHT, 60 + OY, color=axis, width=0.8, id='header-rule')
    d.line(LEFT, 36 + OY, LEFT, 416 + OY, color=axis, width=0.8, id='left-divider')

    phase_color = 'soft'  # text cannot be translucent; soft is the guide's quiet-label role
    focal_fill = 'accent@0.14' if dark else 'accent@0.12'
    for name, zy, _, tasks in PHASES:
        label(d, 20, zy + 13 + OY, 80, name, 'eyebrow', phase_color, 7, id=f'phase-{name.lower()}')
        for task, s, e in tasks:
            focal = task == FOCAL
            ry = ROW_Y[task]
            slug = task.lower().replace(' ', '-')
            label(d, 20, ry + 24 + OY, 176, task, 'node-name', 'accent' if focal else 'ink', 10, bold=True,
                  id=f'name-{slug}')
            x, w = wx(s), wx(e) - wx(s)
            # Opaque paper mask so the gridlines don't show through the tinted bar.
            d.shape(f'mask-{slug}', x, ry + 8 + OY, w, 24, fill='paper', stroke='none', rx=4, layer='zones')
            if focal:
                d.shape(f'bar-{slug}', x, ry + 8 + OY, w, 24, fill=focal_fill, stroke='accent', rx=4,
                        value='GATE', role='arrow-label', color='accent',
                        extra={'fontSize': '9', 'fontStyle': '0', 'spacingTop': '2'})
            else:
                d.shape(f'bar-{slug}', x, ry + 8 + OY, w, 24, fill='muted@0.15', stroke='muted', rx=4)

    # Legend: hairline, LEGEND eyebrow, then swatches on their own row (original layout).
    d.line(40, 430 + OY, 960, 430 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 446 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, id='legend-title')
    keys = ((40, focal_fill, 'accent', 1, 'Design review · critical gate'),
            (280, 'muted@0.15', 'muted', 1, 'Task'),
            (368, zone_fill, 'ink@0.10', 0.8, 'Phase'))
    for i, (sx, fill, stroke, sw, text) in enumerate(keys):
        d.shape(f'legend-sw{i}', sx, 456 + OY, 20, 12, fill=fill, stroke=stroke, stroke_width=sw, rx=3, layer='top')
        label(d, sx + 28, 466 + OY, 160, text, 'node-name', 'muted', 8.5, bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
