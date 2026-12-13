"""Tree: port of diagram-design assets/example-tree.html (minimal light + dark).

Claude Code skill taxonomy: one coral root, three category branches, five leaf skills, tier tags in the
left margin and a hand-placed bottom legend. Every parent -> child link is a real draw.io edge
(vertical drop -> horizontal bus -> vertical drop, no arrowheads, square bends), so every box drags
with its connectors. The original 1000x480 viewBox is shifted down by OY for the on-canvas title.
"""
import re

from _common import run
from ddio import Diagram

OY = 80  # eyebrow + title above the original viewBox


def patch(d, cid, **keys):
    """Library gap: node() has no stroke width, tag size/colour/position or name/sublabel position
    overrides, and edge() always rounds bends. Patch style keys (and geometry width / y) after writing."""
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


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('tree' + ('-dark' if dark else ''), 1000, 480 + OY, skin=skin, profile='default')
    d.title('Claude Code skill taxonomy', eyebrow='Tree · Diagram Design')

    # treatments as drawn in the original (dark category fill is ink@0.04, not the guide's paper-2)
    cat_fill = 'ink@0.04' if dark else '#ffffff'
    leaf_fill = 'ink@0.05'

    # tier tags in the left margin (8px mono, muted)
    for i, (label, by) in enumerate([('TIER 0 · ROOT', 108), ('TIER 1', 224), ('TIER 2', 324)]):
        text_at(d, 40, by + OY, 96, label, 8, role='eyebrow', color='muted', id=f'tier{i}')

    # root: the one coral focal node. Name baseline at box + 38 (no sublabel).
    root = d.node('skills', 420, 80 + OY, 160, 48, 'Skills', kind='focal', tag='ROOT')
    patch(d, root, spacingTop='22')
    patch(d, f'{root}-tag', strokeOpacity='50', strokeWidth='0.8', _width=32, _y=8)

    # tier 1: categories (white + ink, CAT tag). Name baseline box + 32, sublabel box + 44.
    cats = [('design', 140, 'Design', 'ui · visual · ux'),
            ('engineering', 420, 'Engineering', 'ship · review · test'),
            ('research', 700, 'Research', 'investigate · analyze')]
    for cid, x, name, sub in cats:
        d.node(cid, x, 208 + OY, 160, 48, name, sub=sub, kind='backend', tag='CAT', fill=cat_fill, stroke='ink')
        patch(d, f'{d.slug}-{cid}', spacingTop='16')
        patch(d, f'{d.slug}-{cid}-sub1', _y=33)
        patch(d, f'{d.slug}-{cid}-tag', strokeWidth='0.8', _width=28, _y=8)

    # tier 2: leaf skills (ink@0.05 + muted, 0.8 stroke, no tag). Name baseline + 24, sublabel + 36.
    leaves = [('polish', 60, 'polish', 'align · space · rhythm'),
              ('critique', 220, 'critique', 'hierarchy · density'),
              ('review', 400, 'review', 'pre-land diff · sql'),
              ('ship', 580, 'ship', 'merge · deploy · verify'),
              ('investigate', 760, 'investigate', 'root cause · evidence')]
    for cid, x, name, sub in leaves:
        d.node(cid, x, 336 + OY, 160, 48, name, sub=sub, kind='store', fill=leaf_fill, stroke='muted')
        patch(d, f'{d.slug}-{cid}', strokeWidth='0.8', spacingTop='8')
        patch(d, f'{d.slug}-{cid}-sub1', _y=25)

    # connectors: drop -> bus -> drop, one edge per parent/child pair. Siblings overlap on the parent's
    # trunk and the bus. The parent exit floats (draw.io projects the first waypoint onto the bottom
    # edge, which is the shared bottom-centre point); each child enters at its top centre.
    def link(src, dst, px, bus, cx):
        s, t = f'{d.slug}-{src}', f'{d.slug}-{dst}'
        eid = d.edge(s, t, entry=(0.5, 0), points=[(px, bus + OY), (cx, bus + OY)],
                     arrow=False, width=1, hop=False, kind='muted', id=f'e-{src}-{dst}')
        patch(d, eid, rounded='0')

    for cid, x, _, _ in cats:
        link('skills', cid, 500, 168, x + 80)
    for parent, px, child, cx in [('design', 220, 'polish', 140), ('design', 220, 'critique', 300),
                                  ('engineering', 500, 'review', 480), ('engineering', 500, 'ship', 660),
                                  ('research', 780, 'investigate', 840)]:
        link(parent, child, px, 296, cx)

    # legend strip (hand-placed: 8.5px sans labels, 16x12 swatches on the 4px grid for the original 14x10)
    ly = 412 + OY
    d.line(40, ly, 960, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    text_at(d, 40, 428 + OY, 64, 'LEGEND', 8, role='eyebrow', color='muted', id='legend-title')
    items = [(40, 'accent-tint', 'accent', 1, 'Root · focal'),
             (180, cat_fill, 'ink', 1, 'Category branch'),
             (340, leaf_fill, 'muted', 0.8, 'Leaf skill')]
    for i, (x, fill, stroke, sw, label) in enumerate(items):
        d.shape(f'legend-sw{i}', x, 444 + OY, 16, 12, fill=fill, stroke=stroke, rx=2, stroke_width=sw, layer='top')
        text_at(d, x + 20, 452 + OY, 100, label, 8.5, color='muted', bold=False, id=f'legend-t{i}')
    text_at(d, 500, 452 + OY, 460,
            'Orthogonal connectors only. Coral marks the root — every branch descends from one idea.',
            8.5, color='muted', bold=False, italic=True, id='legend-note')
    return d


if __name__ == '__main__':
    run(build)
