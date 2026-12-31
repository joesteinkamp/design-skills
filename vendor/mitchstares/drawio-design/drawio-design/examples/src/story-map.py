"""Story map: port of diagram-design assets/example-story-map.html (+ -dark).

Reporting, first release: four backbone activities in narrative order, a walking-skeleton row of
user steps, three release slices (MVP / Release 2 / Later), the accent release-cut line under MVP
and one accent risk card (Row-level permissions). A story map has no edges: every card is one
draw.io vertex whose title, sublabel and RISK tag are child cells, so dragging a card moves all of it.

Geometry is the original 0 0 1032 540 viewBox shifted down by OY = 80 for the on-canvas title.

ddio gap: shape() has no parent=, so the RISK tag is emitted with shape() and re-parented to its
card (_child), as in kanban.py / db-schema.py.
"""
from _common import run
from ddio import Diagram

OY = 80
COL_X = [128, 352, 576, 800]          # activity cards, 200 wide, 24 gutters
SEPARATORS = [116, 340, 564, 788, 1012]
ACTIVITIES = ['Find the data', 'Build the report', 'Share it', 'Trust it']
STEPS = [['Search datasets', 'Preview rows'], ['Pick columns', 'Add a chart'], ['Send a link'], ['Check freshness']]
# slice: (label, band y, band filled?, {column: (title, ticket, risky?)})
SLICES = [
    ('MVP', 216, True, {0: ('Keyword search', 'RPT-101 · 3pt'), 1: ('Table + one chart', 'RPT-102 · 5pt'),
                        2: ('Public link', 'RPT-103 · 2pt'), 3: ('Last-updated stamp', 'RPT-104 · 1pt')}),
    ('RELEASE 2', 296, False, {0: ('Saved filters', 'RPT-110 · 3pt'), 2: ('Scheduled email', 'RPT-112 · 5pt'),
                               3: ('Row-level permissions', 'RPT-114 · 3pt', True)}),
    ('LATER', 376, True, {0: ('Natural-language query', 'RPT-120 · 8pt'), 3: ('Alerting on anomalies', 'RPT-121 · 5pt')}),
]


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None, parent=None, mask=False):
    """Text whose SVG baseline sits at by. x is the anchor for the given align.
    With parent, x/by are relative to the parent cell."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent, mask=mask)


def _child(d, layer, pid):
    """Re-parent the last cell emitted on `layer` to `pid` (its coordinates are already relative)."""
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{pid}"', 1)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('story-map' + ('-dark' if dark else ''), 1032, 620, skin=skin, profile='default')
    d.title('Reporting, first release', eyebrow='User story map · Diagram Design', x=32)
    white = 'paper-2' if dark else '#ffffff'
    risk_fill = 'accent@0.10' if dark else 'accent@0.05'

    # Release slice bands (alternating ink@0.02 / none) and their 96px-margin eyebrows.
    for name, by, filled, _ in SLICES:
        slug = name.lower().replace(' ', '-')
        if filled:
            d.shape(f'band-{slug}', 32, by + OY, 968, 80, fill='ink@0.02', stroke='none', layer='zones')
        label(d, 48, by + 44 + OY, 80, name, 'eyebrow', 'muted', 8, bold=False, id=f'slice-{slug}')

    # Column separators: needed because Release 2 and Later have gaps.
    for i, x in enumerate(SEPARATORS):
        d.line(x, 108 + OY, x, 456 + OY, color='ink@0.10', width=0.8, dashed='4 4', id=f'col-sep-{i}')

    # Backbone activities.
    for i, (x, name) in enumerate(zip(COL_X, ACTIVITIES)):
        cid = d.shape(f'activity-{i + 1}', x, 40 + OY, 200, 64, fill='ink@0.05', stroke='muted', rx=6)
        label(d, 100, 28, 184, name, 'node-name', 'ink', 12, align='center', bold=True, id=f'{cid}-name', parent=cid)
        label(d, 100, 48, 184, f'ACTIVITY {i + 1}', 'eyebrow', 'muted', 8, align='center', bold=False,
              id=f'{cid}-eyebrow', parent=cid)

    # Walking skeleton: user steps (two slots reserved per activity).
    for i, steps in enumerate(STEPS):
        for k, step in enumerate(steps):
            cid = d.shape(f'step-{i + 1}-{k + 1}', COL_X[i] + 16, 120 + 40 * k + OY, 168, 32, fill=white,
                          stroke='ink', stroke_width=0.8, rx=4)
            label(d, 12, 20, 150, step, 'node-name', 'ink', 12, bold=False, id=f'{cid}-name', parent=cid)

    # Story cards per slice.
    for name, by, _, cards in SLICES:
        slug = name.lower().replace(' ', '-')
        for col, card in cards.items():
            title, ticket = card[0], card[1]
            risky = len(card) > 2
            cid = d.shape(f'story-{slug}-{col + 1}', COL_X[col] + 16, by + 16 + OY, 168, 48,
                          fill=risk_fill if risky else white, stroke='accent' if risky else 'ink',
                          dashed='4 4' if risky else None, rx=4)
            label(d, 12, 18, 160, title, 'node-name', 'ink', 12, bold=True, id=f'{cid}-title', parent=cid)
            label(d, 12, 34, 100, ticket, 'sublabel', 'muted', 9, id=f'{cid}-sub', parent=cid)
            if risky:
                d.shape(f'{cid}-risk', 120, 24, 40, 12, fill='none', stroke='accent', stroke_width=0.8, rx=2,
                        value='RISK', role='eyebrow', color='accent', extra={'fontSize': '8', 'fontStyle': '0'})
                _child(d, 'nodes', cid)

    # Release cut: accent element one, immediately under the MVP band.
    d.line(32, 296 + OY, 1000, 296 + OY, color='accent', width=1.5, id='release-cut', layer='top')
    # Mask kept to the original's 104x8 strip so it hides the column separator but not the MVP band.
    d.text(736, 278 + OY, 104, 8, 'RELEASE CUT', role='arrow-label', color='accent', align='center', size=8,
           bold=False, id='release-cut-label', mask=True)

    # Legend.
    d.line(32, 480 + OY, 1000, 480 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 32, 496 + OY, 80, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    d.shape('legend-sw-story', 32, 508 + OY, 16, 8, fill=white, stroke='ink', layer='top')
    label(d, 56, 516 + OY, 140, 'Story card', 'node-name', 'muted', 8.5, bold=False, id='legend-t-story')
    d.shape('legend-sw-risk', 232, 508 + OY, 16, 8, fill=risk_fill, stroke='accent', dashed='4 4', layer='top')
    label(d, 256, 516 + OY, 140, 'Highest risk', 'node-name', 'muted', 8.5, bold=False, id='legend-t-risk')
    d.line(432, 512 + OY, 464, 512 + OY, color='accent', width=1.5, id='legend-sw-cut', layer='top')
    label(d, 480, 516 + OY, 140, 'Release cut', 'node-name', 'muted', 8.5, bold=False, id='legend-t-cut')
    return d


if __name__ == '__main__':
    run(build)
