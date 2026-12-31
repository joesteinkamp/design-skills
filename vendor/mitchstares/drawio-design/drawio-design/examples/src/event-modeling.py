"""Event modeling: port of diagram-design assets/example-event-modeling.html.

Three illustrative stages left to right. Each stage stacks a command (imperative), the event it
emits (past tense) and the read model the event projects, in three fixed horizontal lanes.
Stage 02 is the focal stage (accent header and accent event); that is the diagram's two accent uses.
"""
from _common import run
from ddio import Diagram

OY = 80  # title / eyebrow / subtitle band above the original 1200x720 viewBox

STAGES = [  # (header, accent?, (cmd id, cmd name), (evt id, evt name), (view id, view name))
    ('01  SUBMIT', False, ('CMD-01', 'Submit finding'), ('EVT-01', 'FindingSubmitted'), ('VIEW-01', 'Open findings')),
    ('02  PUBLISH', True, ('CMD-02', 'Publish review'), ('EVT-02', 'ReviewPublished'), ('VIEW-02', 'Published reviews')),
    ('03  CLOSE', False, ('CMD-03', 'Close case'), ('EVT-03', 'CaseClosed'), ('VIEW-03', 'Closed cases')),
]
LANES = [('COMMAND', 191), ('EVENT', 353), ('READ MODEL', 515)]  # label baseline = rule y - 18
ROW_Y = (292, 452, 616)  # role box tops (original 212/374/536 + OY, snapped to the 4px grid)
BOX_W, BOX_H = 336, 92


def restyle(d, cid, **keys):
    """Patch style keys on an edge the library already wrote. The frozen edge() API has no
    open-chevron marker or target gap; the original draws an open 12x8 chevron 6px short of the box."""
    edges = d.layers['edges']
    for i, cell in enumerate(edges):
        if f'id="{cid}"' in cell:
            head, rest = cell.split('style="', 1)
            style, tail = rest.split('"', 1)
            kv = dict(p.split('=', 1) if '=' in p else (p, None) for p in style.split(';') if p)
            kv.update(keys)
            style = ';'.join(k if v is None else f'{k}={v}' for k, v in kv.items()) + ';'
            edges[i] = f'{head}style="{style}"{tail}'
            return
    raise KeyError(cid)


def text_at(d, x, baseline, w, value, size, color='muted', bold=True, **kw):
    """Sans text whose baseline matches an SVG baseline (box centred ~0.35em above it)."""
    h = size + 4
    return d.text(x, baseline - 0.35 * size - h / 2, w, h, value, role='node-name', color=color,
                  size=size, bold=bold, **kw)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('event-modeling' + ('-dark' if dark else ''), 1200, 720 + OY, skin=skin, profile='default')
    d.title('From command to read model', eyebrow='Event modeling · Diagram Design')
    d.text(40, 80, 680, 20, 'An illustrative three-stage information flow, ordered left to right.',
           role='node-name', size=16, bold=False, color='muted', id='subtitle')
    hair = 'rule' if dark else 'rule-solid'  # the original's light #bfc0c0 / dark rgba(245,245,245,.12)

    # Lanes: label + full-width hairline
    for i, (label, ry) in enumerate(LANES):
        text_at(d, 64, ry - 18 + OY, 200, label, 14, id=f'lane{i}')
        d.line(64, ry + OY, 1136, ry + OY, color=hair, width=1, id=f'lane{i}-rule')

    for s, (header, focal, cmd, evt, view) in enumerate(STAGES):
        x = 64 + s * 364
        n = s + 1
        text_at(d, x, 71 + OY, BOX_W, header, 16, color='accent' if focal else 'muted', id=f's{n}-head')
        d.line(x, 91 + OY, x + BOX_W, 91 + OY, color='accent' if focal else hair, width=2, id=f's{n}-rule')
        roles = [('cmd', cmd, 'link', 'link'),
                 ('evt', evt, 'accent' if focal else 'muted', 'accent' if focal else 'muted'),
                 ('view', view, hair, 'muted')]
        ids = []
        for r, (key, (eid, name), stroke, idc) in enumerate(roles):
            cid = d.shape(f's{n}-{key}', x, ROW_Y[r], BOX_W, BOX_H, fill='paper', stroke=stroke, rx=4, stroke_width=2)
            # ID (14px bold, stroke colour) and name (16px semibold ink): children, so they drag with the box
            d.text(16, 28 - 4.9 - 9, 200, 18, eid, role='node-name', size=14, bold=True, color=idc,
                   id=f'{cid}-id', parent=cid)
            d.text(16, 62 - 5.6 - 10, 300, 20, name, role='node-name', size=16, bold=True, color='ink',
                   id=f'{cid}-name', parent=cid)
            ids.append(cid)
        for a, b, rel in ((ids[0], ids[1], 'emits'), (ids[1], ids[2], 'projects')):
            eid = d.edge(a, b, exit=(0.5, 1), entry=(0.5, 0), width=2, hop=False, id=f'{a}-{rel}')
            restyle(d, eid, endArrow='open', endFill='0', endSize='8', entryDy='-6')

    d.line(64, 666 + OY, 1136, 666 + OY, color=hair, width=1, id='foot-rule')
    text_at(d, 64, 699 + OY, 500, 'ILLUSTRATIVE FLOW  ·  TIME MOVES LEFT TO RIGHT', 12, id='foot')
    return d


if __name__ == '__main__':
    run(build)
