"""Dependency: port of diagram-design assets/example-dependency.html.

Ranked layers, fan-in badges, one accent back-edge (the cycle) routed around the outside.
"""
import re

from _common import run
from ddio import Diagram

OY = 80  # content offset below the on-canvas title


def restyle(d, cid, width=None, **keys):
    """Set style keys (and optionally the width) on a cell already added to the nodes layer.
    Workaround for ddio gaps: shape() has no parent=, text() has no stroke, node() has no tag
    colour override. Only touches the one cell whose id matches."""
    cells = d.layers['nodes']
    i = next(k for k, c in enumerate(cells) if f'id="{cid}"' in c)
    m = re.search(r'style="([^"]*)"', cells[i])
    st = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
    st.update(keys)
    style = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in st.items())
    cell = cells[i][:m.start(1)] + style + cells[i][m.end(1):]
    if width is not None:
        cell = re.sub(r'width="[^"]*"', f'width="{width:g}"', cell, count=1)
    cells[i] = cell


def chip(d, cid):
    """The original's chip treatment for tags and badges: ink text, ink@0.40 hairline, rx=2."""
    ink = d.skin.color('ink')[0]
    restyle(d, cid, strokeColor=ink, strokeOpacity='40', strokeWidth='0.8', fontColor=ink,
            rounded='1', arcSize='4', absoluteArcSize='1')


def badge(d, key, nid, text, w=160):
    """Fan-in badge in the node's top-right corner, as a child cell so it moves with the box."""
    cid = d.text(w - 36, 8, 28, 12, text, role='eyebrow', size=8, color='ink', align='center',
                 parent=nid, id=f'{key}-badge')
    chip(d, cid)
    return cid


def build(skin='light'):
    d = Diagram('dependency' + ('-dark' if skin == 'dark' else ''), 1000, 680, skin=skin, profile='default')
    d.title('TypeScript monorepo dependency graph', eyebrow='Dependency · Diagram Design')
    o = OY

    # Rank labels in the left margin, one per rank row (rows 120px apart).
    for r in range(4):
        d.text(40, 98 + 120 * r + o, 64, 12, f'RANK {r}', role='eyebrow', color='muted', id=f'rank{r}')

    # Nodes: internal = backend (white + ink), leaf = store (ink@0.05 + muted), external = external.
    nodes = [
        ('web', 320, 80, 'web', 'apps/web', 'backend', 'APP', '0 IN'),
        ('admin', 520, 80, 'admin', 'apps/admin', 'backend', 'APP', '0 IN'),
        ('api', 320, 200, 'api', 'services/api', 'backend', 'SVC', '2 IN'),
        ('uikit', 520, 200, 'ui-kit', 'packages/ui-kit', 'backend', 'PKG', '2 IN'),
        ('shared', 320, 320, 'shared-types', 'packages/shared-types', 'backend', 'PKG', '4 IN'),
        ('db', 520, 320, 'db', 'services/db', 'backend', 'SVC', '1 IN'),
        ('tokens', 220, 440, 'tokens', 'packages/tokens', 'store', 'PKG', '1 IN'),
        ('utils', 420, 440, 'utils', 'packages/utils', 'backend', 'PKG', '1 IN'),
        ('zod', 620, 440, 'zod', 'v3.23 · npm', 'external', 'EXT', '1 IN'),
    ]
    n = {}
    for key, x, y, name, sub, kind, tag, fan in nodes:
        # Dark original fills internal nodes with ink@0.04 (near paper), not ddio's paper-2.
        fill = 'ink@0.04' if skin == 'dark' and kind == 'backend' else None
        n[key] = d.node(key, x, y + o, 160, 56, name, sub=sub, kind=kind, tag=tag, fill=fill)
        # ddio colours the tag from the node stroke (muted/soft on leaf and external nodes) and
        # sizes it 24px; the original uses one ink chip, 28px wide, on every node.
        chip(d, f'{n[key]}-tag')
        restyle(d, f'{n[key]}-tag', width=28)
        badge(d, key, n[key], fan)

    # Connectors (1px muted, rounded r=8 elbows). Order matters: draw.io draws the hop on the
    # later edge where two cross, matching the original's bridges.
    e = dict(width=1)
    d.edge(n['web'], n['api'], exit=(0.5, 1), entry=(0.5, 0), id='web-api', **e)
    d.edge(n['web'], n['uikit'], exit=(0.25, 1), entry=(0.25, 0),
           points=[(360, 160 + o), (560, 160 + o)], id='web-uikit', **e)
    d.edge(n['admin'], n['uikit'], exit=(0.5, 1), entry=(0.5, 0), id='admin-uikit', **e)
    d.edge(n['admin'], n['api'], exit=(0.75, 1), entry=(0.75, 0),
           points=[(640, 176 + o), (440, 176 + o)], id='admin-api', **e)
    d.edge(n['api'], n['shared'], exit=(0.5, 1), entry=(0.5, 0), id='api-shared', **e)
    d.edge(n['api'], n['db'], exit=(0.75, 1), entry=(0.5, 0),
           points=[(440, 304 + o), (600, 304 + o)], id='api-db', **e)
    d.edge(n['uikit'], n['shared'], exit=(0.325, 1), entry=(0.25, 0),
           points=[(572, 288 + o), (360, 288 + o)], id='uikit-shared', **e)
    d.edge(n['uikit'], n['tokens'], exit=(0.675, 1), entry=(0, 0.5),
           points=[(628, 272 + o), (180, 272 + o), (180, 468 + o)], id='uikit-tokens', **e)
    d.edge(n['db'], n['shared'], exit=(0, 0.5), entry=(1, 0.5), id='db-shared', **e)
    d.edge(n['shared'], n['utils'], exit=(0.325, 1), entry=(0.5, 0),
           points=[(372, 408 + o), (500, 408 + o)], id='shared-utils', **e)
    d.edge(n['shared'], n['zod'], exit=(0.675, 1), entry=(0.5, 0),
           points=[(428, 396 + o), (700, 396 + o)], id='shared-zod', **e)

    # The cycle: utils -> shared-types, accent, dashed 5 4, around the outside of the stack.
    # Drawn last so it carries the hop where it crosses ui-kit -> tokens at x=196.
    d.edge(n['utils'], n['shared'], kind='accent', dashed='5 4', width=1.2, exit=(0.125, 1), entry=(0, 0.5),
           points=[(440, 508 + o), (196, 508 + o), (196, 348 + o)], id='cycle')
    # CYCLE label in accent on a paper mask at the visible end of the back-edge (accent element 2).
    d.text(204, 502 + o, 40, 12, 'CYCLE', role='arrow-label', color='accent', align='center', mask=True, id='cycle-label')

    # Legend: hairline, eyebrow on its own line, then swatches in one row.
    ly = 524 + o
    d.line(40, ly, 960, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 60, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    sy = 556 + o
    for i, (x, kind, label) in enumerate(((40, 'backend', 'Internal package'), (192, 'external', 'External / third-party'),
                                          (380, 'store', 'Leaf (no outgoing)'))):
        f, s, _ = d.skin.treatment(kind)
        if skin == 'dark' and kind == 'backend':
            f = 'ink@0.04'
        d.shape(f'legend-sw{i}', x, sy, 16, 12, fill=f, stroke=s, rx=2, layer='top')
        d.text(x + 24, sy, 140, 12, label, role='node-name', size=8.5, bold=False, color='muted', id=f'legend-t{i}')
    d.line(552, sy + 6, 580, sy + 6, color='accent', width=1.2, dashed='5 4', id='legend-cycle', layer='top')
    d.text(588, sy, 100, 12, 'Cycle (back-edge)', role='node-name', size=8.5, bold=False, color='muted', id='legend-t3')
    d.text(700, sy, 292, 12, "Badges show fan-in — a tree can't express convergence.", role='node-name', size=8.5,
           bold=False, italic=True, color='muted', id='legend-note')
    return d


if __name__ == '__main__':
    run(build)
