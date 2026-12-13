"""Fishbone: port of diagram-design assets/example-fishbone.html (checkout p99 root-cause, Data confirmed).

Geometry follows type-fishbone.md: spine at CY, effect box at HEAD, bone k attaches at HEAD - 160 - 160k and
runs at 60 deg (dx -96, dy -/+168) to a category tag. Original viewBox is -40 0 1480 600, so x shifts +40
and y shifts +80 for the on-canvas title.

draw.io notes:
- The spine is a connected edge into the effect box. Each bone is a connected edge into its tag box, so a
  tag drags with its bone. ddio.edge() is always orthogonal, so the bone cells are switched to
  edgeStyle=none (a straight segment, the type's diagonal exemption) and given entryDy=+/-8 to keep the
  original 8px gap between the bone end and the tag.
- Sub-cause ticks are plain lines; their labels are right-aligned text boxes ending 4px past the tick.
"""
from _common import run
from ddio import Diagram, text_width, snap

DX, DY = 40, 80          # viewBox origin -40 -> 0, plus room for the title
HEAD, CY = 1200, 320     # original coordinates

CATEGORIES = [  # (name, sub-causes at m = 2, 4 or m = 3 for one)
    ('DEPLOY', ['canary skipped', 'config drift']),
    ('DATA', ['index missing on orders.created_at', 'table 3x forecast']),
    ('RUNTIME', ['connection pool cap 20', 'GC pauses']),
    ('OBSERVABILITY', ['no p99 alert', 'dashboard sampled at 5m']),
    ('PEOPLE', ['on-call handover mid-incident']),
]
ROOT = 'DATA'


def build(skin='light'):
    d = Diagram('fishbone' + ('-dark' if skin == 'dark' else ''), 1480, 680, skin=skin, profile='default')
    d.title('Checkout p99 latency · Root-cause fishbone', eyebrow='Fishbone · Diagram Design')
    X = lambda x: x + DX
    Y = lambda y: y + DY

    # Effect box (accent-tint / accent, the headline) with its EFFECT tag.
    effect = d.node('effect', X(HEAD), Y(272), 200, 96, 'Checkout p99 latency\n4x for 90 minutes', kind='focal',
                    tag='EFFECT', name_color='ink')

    # Spine: ink 1.2, arrowhead into the effect box.
    d.edge(None, effect, src_point=(X(120), Y(CY)), entry=(0, 0.5), kind='ink', width=1.2, hop=False, id='spine')

    for k, (name, subs) in enumerate(CATEGORIES, start=1):
        above = k % 2 == 1
        s = -1 if above else 1
        ax = HEAD - 160 - 160 * k
        fx, fy = ax - 96, CY + s * 168
        root = name == ROOT
        slug = name.lower()

        # Category tag: 120x28, rx 4, 8px clear of the bone end.
        ty = fy - 36 if above else fy + 8
        tag = d.node(f'cat-{slug}', X(fx - 60), Y(ty), 120, 28, name, kind=None,
                     fill='accent-tint' if root else 'paper', stroke='accent' if root else 'ink',
                     name_color='accent' if root else 'ink', rx=4)

        # Bone: straight 60 deg connector from the spine into the tag.
        d.edge(None, tag, src_point=(X(ax), Y(CY)), entry=(0.5, 1 if above else 0), kind='accent' if root else 'ink',
               width=1.2, arrow=False, hop=False, id=f'bone-{slug}')

        ms = [2, 4] if len(subs) == 2 else [3] if len(subs) == 1 else [2, 3, 4]
        for i, (m, label) in enumerate(zip(ms, subs)):
            tx, tyk = ax - 16 * m, CY + s * 28 * m
            d.line(X(tx), Y(tyk), X(tx - 32), Y(tyk), color='muted', width=1, id=f'tick-{slug}{i}', layer='edges')
            right = tx - 36
            w = snap(text_width(label, 9, mono=True) + 4)
            base = tyk - 4 if above else tyk + 12          # SVG baseline
            d.text(X(right - w), Y(base - 12), w, 16, label, role='sublabel', color='muted', align='right',
                   id=f'sub-{slug}{i}')

    # Post-process: bones are straight (edgeStyle=none) and keep the 8px gap before the tag.
    edges = d.layers['edges']
    for i, cell in enumerate(edges):
        if '-bone-' in cell:
            gap = '8' if 'entryY=1;' in cell else '-8'
            edges[i] = cell.replace('edgeStyle=orthogonalEdgeStyle', 'edgeStyle=none').replace('entryDy=0', f'entryDy={gap}')
    # Tag boxes use the original 0.8 stroke and centre the one-line name (node() top-aligns it a few px low).
    nodes = d.layers['nodes']
    for i, cell in enumerate(nodes):
        if '-cat-' in cell and 'vertex="1" parent="1"' in cell:
            nodes[i] = (cell.replace('strokeWidth=1;', 'strokeWidth=0.8;').replace('verticalAlign=top;', 'verticalAlign=middle;')
                        .replace('spacingTop=8;', 'spacingTop=0;'))

    # Legend: rule at 560, LEGEND at 576, samples on 588 at the original x positions.
    # Drawn by hand: legend() ties the rule's right end to W - x, and the original rule/eyebrow share x=40 with the samples.
    d.line(X(40), Y(560), X(1400), Y(560), color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(X(40), Y(568), snap(text_width('LEGEND', d.skin.sizes['eyebrow'], mono=True) + 4), 16, 'LEGEND', role='eyebrow',
           color='muted', id='legend-title')
    sy = Y(588)
    ls = d.skin.sizes['sublabel']
    for i, (x, color, width, label) in enumerate(((40, 'ink', 1.2, 'Category (bone)'), (260, 'accent', 1.2, 'Confirmed root cause'),
                                                   (480, 'muted', 1, 'Sub-cause'))):
        d.line(X(x), sy, X(x + 16), sy, color=color, width=width, id=f'lg-line{i}', layer='top')
        d.text(X(x + 24), sy - 8, snap(text_width(label, ls) + 4), 16, label, role='node-name', size=ls, bold=False,
               color='muted', id=f'lg-t{i}')
    d.shape('lg-effect', X(700), sy - 4, 16, 8, fill='accent-tint', stroke='accent', layer='top')
    d.text(X(724), sy - 8, snap(text_width('Observed effect', ls) + 4), 16, 'Observed effect', role='node-name', size=ls,
           bold=False, color='muted', id='lg-t3')
    return d


if __name__ == '__main__':
    run(build)
