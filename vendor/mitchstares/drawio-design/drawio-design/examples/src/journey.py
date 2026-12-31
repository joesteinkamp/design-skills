"""User journey map: port of diagram-design assets/example-journey.html (+ -dark).

Trial to paid: the first week. One persona, 5 stages, sentiment curve dips at "Hit the limit".
The sentiment curve is a data curve (plain lines and stencil dots), not a set of connectors, so
the orthogonal-connector rule does not apply to it. Every coordinate is the original viewBox
value shifted down by OY for the on-canvas title.
"""
from _common import run
from ddio import Diagram

OY = 80                                   # title band; every original y is shifted down by this
LEFT, RIGHT = 64, 1160                    # plot width: left margin edge to the last stage's right edge
LEVELS = {'HIGH': 100, 'NEUTRAL': 180, 'LOW': 260}  # sentiment hairlines (original y)
# (stage name, sentiment level, action, touchpoint)
STAGES = [('Sign up', 'HIGH', 'Create workspace', 'signup form'),
          ('First run', 'NEUTRAL', 'Import first dataset', 'onboarding wizard'),
          ('Invite team', 'HIGH', 'Add 3 teammates', 'email invite'),
          ('Hit the limit', 'LOW', 'Export blocked mid-report', 'in-app modal'),
          ('Upgrade', 'NEUTRAL', 'Pick annual plan', 'billing page')]
TROUGH = 3                                # index of the trough stage (accent dot + incoming segment)
PAINS = ['NO WARNING AT 80%', 'PRICING PAGE IS 3 CLICKS AWAY']  # max 2, trough only


def col_cx(i):
    """Centre of stage column i: left margin 64, 200px columns, 24px gutters."""
    return LEFT + i * 224 + 100


def label(d, cx, by, w, value, role, color, size=None, align='center', bold=None, id=None):
    """Text whose SVG baseline sits at page y=by (x is the anchor: centre, left or right edge)."""
    size = size or d.skin.sizes[role]
    h = size + 4
    top = by - 0.35 * size - h / 2
    x = {'center': cx - w / 2, 'right': cx - w, 'left': cx}[align]
    return d.text(x, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold, id=id)


def circle(r, c):
    """Full circle of radius r centred at (c, c) in a 2c x 2c stencil box (keeps the box on the 4px grid)."""
    return [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)]


def build(skin='light'):
    d = Diagram('journey' + ('-dark' if skin == 'dark' else ''), 1200, 600, skin=skin, profile='default')
    d.title('Trial to paid: the first week', eyebrow='User journey · Diagram Design')
    pain_fill = 'accent@0.10' if skin == 'dark' else 'accent@0.08'  # original tag tint per skin

    # Stage headers: eyebrow over the stage name, both centred on the column.
    for i, (name, *_rest) in enumerate(STAGES):
        cx = col_cx(i)
        label(d, cx, 40 + OY, 64, f'STAGE {i + 1}', 'eyebrow', 'muted', id=f'stage-eb{i}')
        label(d, cx, 60 + OY, 120, name, 'node-name', 'ink', id=f'stage-name{i}')

    # Sentiment band: three reference hairlines with level labels in the left margin (anchored end at x=56).
    for lvl, y in LEVELS.items():
        d.line(LEFT, y + OY, RIGHT, y + OY, color='ink@0.10', width=0.8, id=f'level-{lvl.lower()}')
        label(d, 56, y + 4 + OY, 48, lvl, 'eyebrow', 'muted', align='right', id=f'level-t-{lvl.lower()}')

    # Sentiment curve: one segment per stage pair; the trough's incoming segment is accent.
    pts = [(col_cx(i), LEVELS[lvl] + OY) for i, (_n, lvl, *_r) in enumerate(STAGES)]
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        d.line(x1, y1, x2, y2, color='accent' if i + 1 == TROUGH else 'muted', width=1.5, id=f'curve{i}', layer='edges')
    for i, (x, y) in enumerate(pts):
        d.path(f'dot{i}', x - 8, y - 8, 16, 16, circle(5, 8), fill='accent' if i == TROUGH else 'muted', stroke='none')

    # Content rows: separators span the full plot width; labels sit in the left margin, horizontal.
    for y in (280, 376):
        d.line(LEFT, y + OY, RIGHT, y + OY, color='ink@0.10', width=0.8, id=f'row-rule{y}')
    label(d, 56, 328 + OY, 56, 'ACTIONS', 'eyebrow', 'muted', align='right', id='row-actions')
    # The original anchors TOUCHPOINTS' end at x=72 (it is wider than the 64px margin).
    label(d, 72, 408 + OY, 72, 'TOUCHPOINTS', 'eyebrow', 'muted', align='right', id='row-touch')

    for i, (_n, _l, action, touch) in enumerate(STAGES):
        cx = col_cx(i)
        label(d, cx, 300 + OY, 196, action, 'node-name', 'ink', bold=False, id=f'action{i}')
        label(d, cx, 412 + OY, 196, touch, 'sublabel', 'muted', id=f'touch{i}')

    # Pain markers: dashed accent tags stacked under the trough's action (184 x 16, 4px apart).
    tx = col_cx(TROUGH)
    for k, text in enumerate(PAINS):
        y = 312 + 20 * k
        d.shape(f'pain{k}', tx - 92, y + OY, 184, 16, fill=pain_fill, stroke='accent@0.50',
                dashed='3 3', rx=2, stroke_width=0.8)
        label(d, tx, y + 12 + OY, 180, text, 'arrow-label', 'accent', id=f'pain-t{k}')

    # Legend: hairline, LEGEND eyebrow, then three keys in the original order and positions.
    # legend() has no line+dot or tag swatch, so the strip is built by hand with the original metrics.
    d.line(40, 464 + OY, RIGHT, 464 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 480 + OY, 48, 'LEGEND', 'eyebrow', 'muted', align='left', id='legend-title')
    for k, (sx, color, text) in enumerate(((40, 'muted', 'Sentiment curve'), (220, 'accent', 'Trough stage'))):
        d.line(sx, 496 + OY, sx + 16, 496 + OY, color=color, width=1.5, id=f'legend-line{k}', layer='top')
        d.path(f'legend-dot{k}', sx + 4, 492 + OY, 8, 8, circle(3, 4), fill=color, stroke='none', layer='top')
        label(d, sx + 24, 500 + OY, 120, text, 'node-name', 'muted', size=8.5, align='left', bold=False, id=f'legend-t{k}')
    d.shape('legend-pain', 384, 492 + OY, 16, 8, fill=pain_fill, stroke='accent@0.50', dashed='3 3', rx=2,
            stroke_width=0.8, layer='top')
    label(d, 408, 500 + OY, 120, 'Pain marker', 'node-name', 'muted', size=8.5, align='left', bold=False, id='legend-t2')
    return d


if __name__ == '__main__':
    run(build)
