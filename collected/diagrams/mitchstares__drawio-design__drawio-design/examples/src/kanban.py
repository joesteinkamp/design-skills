"""Kanban: port of diagram-design assets/example-kanban.html (+ -dark).

Platform-team board: Backlog (3), In progress (4/3, over limit), Review (2/3), Done (2).
A kanban board is a state census, so there are no edges at all. Columns, chips, rules and
cards are plain vertices; every card is one draw.io vertex whose title, sublabel and (blocked)
accent bar are child cells, so dragging a card moves all of it.

Geometry is the original 0 0 1120 440 frame shifted down by OY = 80 for the on-canvas title.

ddio gap: shape() has no parent=, so the blocked card's 4px accent bar is emitted with shape()
and then re-parented to its card (_child), as in db-schema.py.
"""
from _common import run
from ddio import Diagram

OY = 80
COL_X = [32, 304, 576, 848]   # 240 wide, 32 gutters
COL_W, CARD_W, CARD_H, PITCH = 240, 208, 56, 68

# (column, chip text, over limit?, [(title, sublabel, state)])
COLUMNS = [
    ('Backlog', '3', False, [
        ('API rate limiting', 'AVA-201 · priya', 'default'),
        ('Terraform module cleanup', 'AVA-205 · leo', 'default'),
        ('Onboarding docs refresh', 'AVA-209 · maya', 'default'),
    ]),
    ('In progress', '4/3', True, [
        ('Postgres 16 upgrade', 'AVA-118 · sam', 'blocked'),
        ('K8s node pool migration', 'AVA-142 · priya', 'default'),
        ('Auth token rotation', 'AVA-150 · leo', 'default'),
        ('Observability dashboards', 'AVA-161 · dara', 'default'),
    ]),
    ('Review', '2/3', False, [
        ('Feature flag cleanup', 'AVA-176 · nadia', 'default'),
        ('Vendor SSO integration', 'AVA-183 · sam', 'waiting'),
    ]),
    ('Done', '2', False, [
        ('Log retention policy', 'AVA-090 · leo', 'done'),
        ('CI cache warmup', 'AVA-097 · maya', 'done'),
    ]),
]


def states(dark):
    """Card state -> (fill, stroke, dash). The four-state vocabulary from type-kanban.md."""
    return {
        'default': ('paper-2' if dark else '#ffffff', 'ink', None),
        'blocked': ('accent@0.10' if dark else 'accent@0.05', 'accent', '4 4'),
        'waiting': ('ink@0.02', 'ink@0.20', '4 3'),
        'done': ('ink@0.05', 'muted', None),
    }


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None, parent=None):
    """Text whose SVG baseline sits at by. x is the anchor for the given align.
    With parent, x/by are relative to the parent cell."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent)


def _child(d, layer, pid):
    """Re-parent the last cell emitted on `layer` to `pid` (its coordinates are already relative)."""
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{pid}"', 1)


def card(d, key, x, y, title, sub, state, st):
    fill, stroke, dash = st[state]
    cid = d.shape(key, x, y, CARD_W, CARD_H, fill=fill, stroke=stroke, dashed=dash, rx=6)
    tx = 12
    if state == 'blocked':
        d.shape(f'{key}-bar', 0, 0, 4, CARD_H, fill='accent', stroke='none')
        _child(d, 'nodes', cid)
        tx = 16
    label(d, tx, 22, CARD_W - tx - 8, title, 'node-name', 'ink', 12, bold=True, id=f'{key}-title', parent=cid)
    label(d, tx, 38, CARD_W - tx - 8, sub, 'sublabel', 'muted', 9, id=f'{key}-sub', parent=cid)
    return cid


def swatch(d, key, x, y, fill, stroke, dash=None, rx=0, sw=1):
    return d.shape(key, x, y, 16, 8, fill=fill, stroke=stroke, dashed=dash, rx=rx, stroke_width=sw, layer='top')


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('kanban' + ('-dark' if dark else ''), 1120, 520, skin=skin, profile='default')
    d.title('Platform team board', eyebrow='Kanban · Diagram Design', x=32)
    st = states(dark)

    for ci, (name, chip, over, cards) in enumerate(COLUMNS):
        x = COL_X[ci]
        slug = name.lower().replace(' ', '-')
        d.shape(f'col-{slug}', x, 40 + OY, COL_W, 324, fill='ink@0.02', stroke='none', rx=8, layer='zones')
        label(d, x + 16, 60 + OY, 140, name, 'node-name', 'ink', 12, bold=True, id=f'head-{slug}')
        # WIP chip: rectangle at rx=2 (never a pill), 8px mono; accent when over the limit.
        d.shape(f'wip-{slug}', x + 184, 48 + OY, 40, 16, fill='none', stroke='accent' if over else 'ink@0.40',
                stroke_width=0.8, rx=2, value=chip, role='eyebrow', color='accent' if over else 'muted',
                extra={'fontSize': '8', 'fontStyle': '0'})
        d.line(x, 76 + OY, x + COL_W, 76 + OY, color='ink@0.20', width=1, id=f'rule-{slug}')
        for k, (title, sub, state) in enumerate(cards):
            card(d, f'card-{slug}-{k + 1}', x + 16, 88 + OY + k * PITCH, title, sub, state, st)

    # Legend: hand-built to match the original (16x8 keys, labels 24px right of each key, 200px pitch).
    d.line(32, 388 + OY, 1088, 388 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 32, 404 + OY, 80, 'LEGEND', 'eyebrow', 'muted', 8, id='legend-title')
    items = [('Default', *st['default'], 0, 1), ('Blocked', *st['blocked'], 0, 1),
             ('Waiting / external', *st['waiting'], 0, 1), ('Done', *st['done'], 0, 1),
             ('Over WIP limit', 'none', 'accent', None, 2, 0.8)]
    for i, (text, fill, stroke, dash, rx, sw) in enumerate(items):
        lx = 32 + 200 * i
        swatch(d, f'legend-sw{i}', lx, 416 + OY, fill, stroke, dash, rx, sw)
        label(d, lx + 24, 424 + OY, 160, text, 'node-name', 'muted', 8.5, bold=False, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
