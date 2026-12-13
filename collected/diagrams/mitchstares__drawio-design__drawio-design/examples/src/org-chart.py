"""Org chart: port of diagram-design assets/example-org-chart.html (minimal light + dark).

A responsibility map: one focal front door (Athena), four pods on a horizontal tier, six specialists
below, a dashed "setup gaps" strip and a bottom legend. Connectors are real draw.io edges (vertical
drop -> horizontal bus -> vertical drop, no arrowheads), so every box drags with its lines.
"""
import re

from _common import run
from ddio import Diagram, text_width, snap

OY = 88  # eyebrow + title + two-line subtitle above the original 1040x620 viewBox


def patch(d, cid, **keys):
    """Library gap: node() has no stroke width, tag size/colour or sublabel position overrides, and
    edge() always rounds bends. Patch style keys (and optionally geometry width / y) on a cell already written."""
    geo = {k[1:]: keys.pop(k) for k in ('_width', '_y') if k in keys}
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                head, rest = cell.split('style="', 1)
                style, tail = rest.split('"', 1)
                kv = dict(p.split('=', 1) if '=' in p else (p, None) for p in style.split(';') if p)
                kv.update(keys)
                style = ';'.join(k if v is None else f'{k}={v}' for k, v in kv.items()) + ';'
                for k, v in geo.items():
                    tail = re.sub(rf' {k}="[^"]*"', f' {k}="{v:g}"', tail, count=1)
                layer[i] = f'{head}style="{style}"{tail}'
                return cid
    raise KeyError(cid)


def text_at(d, x, baseline, w, value, size, role='node-name', **kw):
    """Text whose baseline matches an SVG baseline (box centred ~0.35em above it)."""
    h = size + 4
    return d.text(x, baseline - 0.35 * size - h / 2, w, h, value, role=role, size=size, **kw)


def tag(d, cid, width, role_color, opacity):
    """Original tags are 9px mono in a 48/32 x 12 box; the library draws 7px. Restyle the child cell."""
    hexc = d.skin.color(role_color)[0]
    patch(d, f'{cid}-tag', fontSize='9', fontColor=hexc, strokeColor=hexc, strokeOpacity=str(opacity), _width=width, _y=8)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('org-chart' + ('-dark' if dark else ''), 1040, 620 + OY, skin=skin, profile='default')
    d.title('Agent team responsibility map', eyebrow='Org chart · Diagram Design')
    # break where the original's 720px max-width wraps in the browser (the estimate needs a wider box)
    d.text(40, 84, 960, 40, 'A responsibility map for teams, agents, and escalation paths. Unlike a generic tree, it makes the front door,\n'
           'owners, invocation paths, and setup gaps visible.',
           role='node-name', size=14, bold=False, color='muted', valign='top', id='subtitle')
    hair = 'ink@0.14' if dark else 'ink@0.12'

    # tier labels + hairlines between tiers
    for i, (label, by) in enumerate([('COMMAND CENTER', 64), ('WORKSTREAMS', 196), ('SPECIALISTS', 348)]):
        text_at(d, 40, by + OY, 160, label, 9, role='eyebrow', color='muted', id=f'tier{i}')
    d.line(36, 148 + OY, 1004, 148 + OY, color=hair, width=1, id='tier-rule-1')
    d.line(36, 300 + OY, 1004, 300 + OY, color=hair, width=1, id='tier-rule-2')

    # root: the one focal front door
    root = d.node('athena', 420, 72 + OY, 200, 48, 'Athena', sub='@athena · route ambiguous work', kind='focal', tag='FRONT')
    tag(d, root, 48, 'accent', 55)
    # draw.io sets the name ~4px lower than an SVG baseline for the same spacingTop: match the original
    # name baseline (box + 32) and sublabel baseline (box + 44)
    patch(d, root, spacingTop='16')
    patch(d, f'{root}-sub1', _y=33)

    # tier 1: pods
    pods = [('growth', 120, 'Growth', 'ads · analytics'), ('content', 332, 'Content', 'email · blog · SEO'),
            ('commerce', 548, 'Commerce', 'shopify · CRO'), ('systems', 760, 'Systems', 'agents · runtime')]
    for pid, x, name, sub in pods:
        cid = d.node(pid, x, 220 + OY, 160, 48, name, sub=sub, kind='backend', tag='POD')
        tag(d, cid, 32, 'muted', 45)
        patch(d, cid, spacingTop='16')
        patch(d, f'{cid}-sub1', _y=33)

    # tier 2: specialists (store treatment, 0.8 stroke)
    specs = [('media-buyer', 40, 'Media Buyer', 'Google · Meta'), ('maximo', 200, 'Maximo', 'offers · strategy'),
             ('rory', 360, 'Rory', 'copy · newsletter'), ('porter', 520, 'Porter', 'Shopify admin'),
             ('atlas', 680, 'Atlas', 'theme · APIs'), ('hermes', 840, 'Hermes', 'Paperclip health')]
    for sid, x, name, sub in specs:
        cid = d.node(sid, x, 372 + OY, 136, 56, name, sub=sub, kind='store')
        patch(d, cid, strokeWidth='0.8', spacingTop='13')  # name baseline 28 / sublabel baseline 44, as in the original
        patch(d, f'{cid}-sub1', _y=33)

    # connectors: drop -> bus -> drop. One edge per parent/child pair; trunks overlap on the bus.
    # Siblings share the parent's bottom-centre trunk, so the exit is left floating (no exitX): draw.io
    # projects the first waypoint onto the perimeter, which lands on the same point. Bends are made
    # square (rounded=0) so the bus reads as T-junctions, as in the original.
    def link(src, dst, sx, bus, dx, entry_fx=0.5):
        tail = lambda n: n.split(d.slug + '-', 1)[-1]
        src, dst = f'{d.slug}-{tail(src)}', f'{d.slug}-{tail(dst)}'
        eid = d.edge(src, dst, entry=(entry_fx, 0), points=[(sx, bus + OY), (dx, bus + OY)],
               arrow=False, width=1, hop=False, kind='muted', id=f'e-{tail(src)}-{tail(dst)}')
        patch(d, eid, rounded='0')

    for pid, x, _, _ in pods:
        link(root, pid, 520, 172, x + 80)
    # the original drops land 12px right of each specialist's centre (x = box + 80 on 136-wide boxes)
    fx = 80 / 136
    for parent, px, child, cx in [('growth', 200, 'media-buyer', 40), ('growth', 200, 'maximo', 200),
                                  ('content', 412, 'rory', 360), ('commerce', 628, 'porter', 520),
                                  ('commerce', 628, 'atlas', 680), ('systems', 840, 'hermes', 840)]:
        link(parent, child, px, 324, cx + 80, fx)

    # setup gaps strip: dashed optional box, not an org node
    gaps = d.node('gaps', 72, 480 + OY, 896, 48, '', kind='optional', fill='ink@0.04' if dark else 'ink@0.02',
                  stroke='soft', dashed='4 4')
    text_at(d, 24, 28, 200, 'Setup gaps stay visible:', 12, color='ink', bold=True, id='gaps-lead', parent=gaps)
    text_at(d, 172, 28, 560, 'specialists without Slack bots · approval gates · backend name mismatches', 9,
            role='sublabel', color='muted', id='gaps-text', parent=gaps)

    # legend strip (hand-placed: mono labels, 16x12 swatches, dashed 4 4 gap swatch as in the original)
    ly = 560 + OY
    d.line(40, ly, 1000, ly, color=hair, width=1, id='legend-rule', layer='top')
    text_at(d, 40, ly + 24, 72, 'LEGEND', 9, role='eyebrow', color='muted', id='legend-title')
    items = [(132, 'accent-tint', 'accent', None, 'front door'),
             (288, *d.skin.treatment('backend')[:2], None, 'pod / owner'),
             (452, 'ink@0.04' if dark else 'ink@0.02', 'soft', '4 4', 'needs setup / gap')]
    for i, (x, fill, stroke, dash, label) in enumerate(items):
        d.shape(f'legend-sw{i}', x, ly + 12, 16, 12, fill=fill, stroke=stroke, dashed=dash, rx=2, layer='top')
        text_at(d, x + 24, ly + 22, snap(text_width(label, 9, mono=True) + 4), label, 9, role='sublabel',
                color='muted', id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
