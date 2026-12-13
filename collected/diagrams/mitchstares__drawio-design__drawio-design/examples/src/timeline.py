"""Timeline: port of diagram-design assets/example-timeline.html (+ -dark).

Product launch over fourteen months: five events on a hairline baseline, labels alternating
below/above, two accent milestones (Design v3, Schematic skill · now). Spacing follows real
elapsed time, so the timeline is a chart: dots are shape()/path() marks, the baseline, ticks and
leaders are plain line() cells, labels are text() cells. No node()/edge(): dragging a dot in
draw.io would falsify the time scale, so nothing is wired to drag together.

Geometry is the original 0 0 1000 420 frame shifted down by OY = 80 for the on-canvas title.
Every original x (dot centres 100/240/500/740/900, ticks 80/680/920) is already a multiple of 4.

- r=4 event dots are 8x8 ellipses (on grid). r=6 milestone dots would need a 12x12 box at
  x=734, which is off the 4px grid, so they are path() circles centred in a 16x16 on-grid box:
  the centre stays exact.
- Year watermarks (72px mono 600, ink at 0.06) use paper-2: text cannot be translucent and the
  composited hex is not a guide colour; paper-2 is within ~3 levels of it in both skins. They
  are shape() values in the zones layer so they paint behind the event labels, as in the original.
- The dot-grid background is dropped (as in every port).
"""
from _common import run
from ddio import Diagram, snap, text_width

OY = 80
BASE = 240  # baseline y in the original frame
# (cx, side, major, date, name, sub)
EVENTS = [
    (100, 'below', False, 'FEB 2025', 'First post', None),
    (240, 'above', False, 'APR 2025', 'Design v1', None),
    (500, 'below', False, 'SEP 2025', 'Design v2', 'typography pass'),
    (740, 'above', True, 'JAN 2026', 'Design v3', 'complexity budget'),
    (900, 'below', True, 'APR 2026 · NOW', 'Schematic skill', 'eight diagram types'),
]


def label(d, x, by, value, role, color, size, align='center', bold=None, italic=False, id=None, mono=None):
    """Text whose SVG baseline sits at by (page y). x is the anchor for the given align."""
    mono = role in ('sublabel', 'eyebrow', 'arrow-label') if mono is None else mono
    w = snap(text_width(value, size, mono=mono) + 8)
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  italic=italic, id=id)


def dot(d, id, cx, cy, r, color, layer='nodes'):
    """A filled circle with an exact centre. r=4 -> 8x8 ellipse; other radii -> path() in a 16x16 box."""
    if r == 4:
        return d.shape(id, cx - 4, cy - 4, 8, 8, shape='ellipse', fill=color, stroke='none', layer=layer)
    c = 8
    cmds = [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)]
    return d.path(id, cx - c, cy - c, 16, 16, cmds, fill=color, stroke='none', layer=layer)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('timeline' + ('-dark' if dark else ''), 1000, 520, skin=skin, profile='default')
    d.title('Product launch · fourteen months', eyebrow='Timeline · Diagram Design')

    # Year watermarks (background): baseline y=340, 72px mono 600, left-anchored at x=60 / 700.
    for yr, x in (('2025', 60), ('2026', 700)):
        top = 340 + OY - 0.35 * 72 - 38
        d.shape(f'year-{yr}', x, snap(top) - 4, 184, 76, fill='none', stroke='none', value=yr, role='sublabel',
                color='paper-2', extra={'fontSize': '72', 'fontStyle': '1', 'align': 'left'}, layer='zones')

    # Baseline, start/end caps and the year-boundary tick.
    y0 = BASE + OY
    d.line(80, y0, 920, y0, color='soft@0.45' if dark else 'muted@0.45', width=1, id='baseline')
    for x, nm in ((80, 'start'), (680, 'year'), (920, 'end')):
        d.line(x, y0 - 8, x, y0 + 8, color='ink@0.20', width=1, id=f'tick-{nm}')
    label(d, 680, 260 + OY, "JAN '26", 'arrow-label', 'soft', 8, id='tick-year-label')

    # Events. Below: leader 240->296, date 312, name 328, sub 344.
    # Above: leader ends at 184 (minor) / 160 (major); date, name, sub stacked above it.
    for i, (cx, side, major, date, name, sub) in enumerate(EVENTS, start=1):
        lead = 'accent' if major else 'ink@0.30'
        if side == 'below':
            d.line(cx, y0, cx, 296 + OY, color=lead, width=1, id=f'lead-{i}')
            ys = (312, 328, 344)
        else:
            d.line(cx, (160 if major else 184) + OY, cx, y0, color=lead, width=1, id=f'lead-{i}')
            ys = (128, 148, 164) if major else (156, 172, None)
        dot(d, f'dot-{i}', cx, y0, 6 if major else 4, 'accent' if major else 'ink')
        label(d, cx, ys[0] + OY, date, 'arrow-label', 'accent' if major else 'muted', 8, id=f'date-{i}')
        label(d, cx, ys[1] + OY, name, 'node-name', 'ink', 14 if (major and side == 'above') else 12,
              bold=True, id=f'name-{i}')
        if sub:
            label(d, cx, ys[2] + OY, sub, 'sublabel', 'muted', 9, id=f'sub-{i}')

    # Legend (hand-built, original metrics): rule at 376, LEGEND at 392, keys on 408/412.
    d.line(40, 376 + OY, 960, 376 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 392 + OY, 'LEGEND', 'eyebrow', 'muted', 8, align='left', id='legend-title')
    dot(d, 'legend-dot-event', 52, 408 + OY, 4, 'ink', layer='top')
    label(d, 68, 412 + OY, 'Event', 'node-name', 'muted', 8.5, align='left', bold=False, id='legend-t-event')
    dot(d, 'legend-dot-major', 148, 408 + OY, 6, 'accent', layer='top')
    label(d, 164, 412 + OY, 'Major milestone', 'node-name', 'muted', 8.5, align='left', bold=False,
          id='legend-t-major')
    label(d, 296, 412 + OY, 'Spacing is proportional to real elapsed time.', 'node-name', 'muted', 8.5,
          align='left', bold=False, italic=True, id='legend-note')
    return d


if __name__ == '__main__':
    run(build)
