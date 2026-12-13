"""Service blueprint: port of diagram-design assets/example-service-blueprint.html (+ -dark).

Trial to paid — what the customer never sees. Five stages x five layers (evidence, customer,
frontstage, backstage, support), a 2px line of visibility between frontstage and backstage, and
one focal backstage cell (dunning-job timeout under "Hit the limit").

A blueprint is a census, not a flow: there are no edges. Every cell is one draw.io vertex whose
printed text is its value (or, for the two-line focal cell, child text cells), so a cell drags as
a unit. Stage headers are invisible vertices at the column origin with their two text lines as
children, matching the original's `data-stage` rects.

Geometry is the original 0 0 1280 720 viewBox shifted down by OY = 80 for the on-canvas title.
"""
from _common import run
from ddio import Diagram

OY = 80
COL_W = 208
COL_X = [96 + i * 224 for i in range(5)]      # 5 x 208 with 16px gutters
STAGES = ['Sign up', 'Activate', 'Hit the limit', 'Upgrade', 'First invoice']
STAGE_IDS = ['sign-up', 'activate', 'hit-limit', 'upgrade', 'invoice']
FOCAL = ('backstage', 2)                       # (layer, stage index)

# (layer id, label, label baseline, row y, row h, above the visibility line?, cells)
LAYERS = [
    ('evidence', 'EVIDENCE', 107, 80, 48, True,
     ['Welcome email', 'Product UI', 'Paywall', 'Checkout form', 'PDF invoice']),
    ('customer', 'CUSTOMER', 163, 128, 64, True,
     ['Create account', 'Use product', 'Retry payment', 'Pick plan', 'Read bill']),
    ('frontstage', 'FRONTSTAGE', 235, 200, 64, True,
     ['Welcome', 'In-app nags', 'Pay modal', 'Checkout', 'Receipt']),
    ('backstage', 'BACKSTAGE', 307, 272, 64, False,
     ['CRM write', 'Usage meter', 'dunning-job timeout', 'Tax calc', 'Ledger']),
    ('support', 'SUPPORT', 371, 344, 48, False,
     ['Email', 'Analytics', 'Card processor', '—', 'GL']),
]


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None, parent=None):
    """Text whose SVG baseline sits at by. x is the anchor for the given align.
    With parent, x/by are relative to the parent cell."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent)


def treatments(dark):
    """Cell treatment -> (fill, stroke). Above the line reads as onstage, below as hidden work."""
    return {
        'above': ('ink@0.04' if dark else '#ffffff', 'muted' if dark else 'ink'),
        'below': ('ink@0.08' if dark else 'ink@0.06', 'muted'),
        'focal': ('accent@0.18' if dark else 'accent@0.12', 'accent'),
    }


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('service-blueprint' + ('-dark' if dark else ''), 1280, 800, skin=skin, profile='default')
    d.title('Trial to paid — what the customer never sees', eyebrow='Service blueprint · Diagram Design')
    tr = treatments(dark)

    # Below-the-line band: a light tint behind backstage + support so hidden work reads as one region.
    d.shape('band-hidden', 96, 272 + OY, 1104, 120, fill='ink@0.04' if dark else 'ink@0.03', stroke='none',
            layer='zones')

    # Stage headers: invisible column-origin vertex, eyebrow + name as children.
    for i, (name, sid) in enumerate(zip(STAGES, STAGE_IDS)):
        hid = d.shape(f'stage-{sid}', COL_X[i], 24 + OY, COL_W, 48, fill='none', stroke='none')
        label(d, COL_W / 2, 16, COL_W, f'STAGE {i + 1}', 'eyebrow', 'muted', 8, align='center', bold=False,
              id=f'stage-{sid}-n', parent=hid)
        label(d, COL_W / 2, 36, COL_W, name, 'node-name', 'ink', 12, align='center', bold=True,
              id=f'stage-{sid}-name', parent=hid)

    # The three horizontal lines. Visibility is the load-bearing one: 2px ink @ 0.55 (clears 3:1).
    d.line(96, 196 + OY, 1200, 196 + OY, color='ink@0.18', width=1, id='line-interaction')
    d.line(96, 268 + OY, 1200, 268 + OY, color='ink@0.55', width=2, id='line-visibility')
    d.line(96, 340 + OY, 1200, 340 + OY, color='ink@0.18', width=1, id='line-internal-interaction')

    for layer, lab, lby, y, h, above, cells in LAYERS:
        label(d, 88, lby + OY, 80, lab, 'eyebrow', 'muted', 8, align='right', bold=False, id=f'{layer}-label')
        for i, text in enumerate(cells):
            key = f'{layer}-{STAGE_IDS[i]}'
            if (layer, i) == FOCAL:
                fill, stroke = tr['focal']
                cid = d.shape(key, COL_X[i], y + OY, COL_W, h, fill=fill, stroke=stroke, rx=4)
                label(d, COL_W / 2, 28, COL_W - 16, text, 'node-name', 'accent', 12, align='center', bold=True,
                      id=f'{key}-name', parent=cid)
                label(d, COL_W / 2, 46, COL_W - 16, 'dunning-job · 4h', 'sublabel', 'muted', 8, align='center',
                      id=f'{key}-sub', parent=cid)
                continue
            fill, stroke = tr['above' if above else 'below']
            # One-line cell: the printed action is the vertex value, centred in the cell.
            d.shape(key, COL_X[i], y + OY, COL_W, h, fill=fill, stroke=stroke, rx=4, value=text,
                    role='node-name', color='ink', extra={'fontSize': '12', 'fontStyle': '0'})

    # Legend: hand-built to the original metrics (line key, 16x8 rect keys on the 4px grid — the original is 16x10, 8.5px labels).
    d.line(96, 448 + OY, 1200, 448 + OY, color='ink@0.14' if dark else 'ink@0.10', width=0.8, id='legend-rule',
           layer='top')
    label(d, 96, 468 + OY, 80, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    d.line(96, 492 + OY, 124, 492 + OY, color='ink@0.55', width=2, id='legend-sw0', layer='top')
    label(d, 132, 496 + OY, 140, 'Line of visibility', 'node-name', 'muted', 8.5, bold=False, id='legend-t0')
    for k, (sx, key, text) in enumerate([(280, 'below', 'Backstage layer'), (456, 'focal', 'Focal cell · timeout')], 1):
        fill, stroke = tr[key]
        d.shape(f'legend-sw{k}', sx, 484 + OY, 16, 8, fill=fill, stroke=stroke, rx=2, layer='top')
        label(d, sx + 24, 494 + OY, 160, text, 'node-name', 'muted', 8.5, bold=False, id=f'legend-t{k}')
    return d


if __name__ == '__main__':
    run(build)
