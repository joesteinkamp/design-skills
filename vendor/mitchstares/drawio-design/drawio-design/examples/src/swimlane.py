"""Swimlane: port of diagram-design assets/example-swimlane.html (+ -dark).

Publishing an article. Four horizontal lanes (Author, Reviewer, Editor, CI / CD) with the actor
labels in a left column, seven steps placed in the lane of the actor doing them, and six arrows.
Two cross-lane handoffs carry labels: HANDOFF (Author -> Reviewer, one rounded turn) and the
coral DEPLOY TRIGGER (Editor -> CI / CD), the one accent edge; Deploy is the one focal box.
REVISE marks the dashed revision loop from Reviewer to Editor.

Steps are real draw.io vertices and every arrow is a connected orthogonal edge with explicit
ports, so a step drags with its arrows. Lane dividers and the actor column rule are plain lines
(layer 'zones'), lane labels are free text.

Geometry is the original 0 0 1000 480 viewBox shifted down by OY = 80 for the on-canvas title.
The original's faint dot-grid background is not reproduced (no draw.io equivalent that exports
cleanly; other ports drop it too).
"""
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram, text_width, snap

OY = 80

# lane id, label, label baseline (original coordinates)
LANES = [('author', 'AUTHOR', 124), ('reviewer', 'REVIEWER', 204), ('editor', 'EDITOR', 284),
         ('cicd', 'CI / CD', 364)]

# id, x, y, w, name, sublabel  (all steps are 48px tall, original coordinates)
STEPS = [
    ('draft', 180, 96, 120, 'Draft MDX', 'src/content/…'),
    ('open-pr', 340, 96, 120, 'Open PR', 'gh pr create'),
    ('review', 500, 176, 140, 'Review content', 'fact-check · voice'),
    ('polish', 500, 256, 140, 'Polish copy', 'style · line edits'),
    ('approve', 680, 256, 140, 'Approve merge', 'squash · main'),
    ('build', 680, 336, 80, 'Build', 'astro build'),
    ('deploy', 800, 336, 120, 'Deploy', 'cloudflare pages'),
]
FOCAL = 'deploy'


def restyle(d, cid, layer='nodes', **kv):
    """Change style keys of a cell the library already wrote (label colour, mask colour, spacing)."""
    cells = d.layers[layer]
    for i, cell in enumerate(cells):
        if f'id="{cid}"' in cell:
            m = re.search(r' style="([^"]*)"', cell)
            st = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
            st.update(kv)
            s = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in st.items())
            cells[i] = cell[:m.start()] + f' style={quoteattr(s)}' + cell[m.end():]
            return cid
    raise KeyError(cid)


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None, parent=None):
    """Text whose SVG baseline sits at by. x is the anchor for the given align.
    With parent, x/by are relative to the parent cell."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('swimlane' + ('-dark' if dark else ''), 1000, 480 + OY, skin=skin, profile='default')
    d.title('Publishing an article', eyebrow='Swimlane · Diagram Design')
    y = lambda v: v + OY
    muted = d._font_color('muted')
    accent = d._font_color('accent')

    # Lane dividers: outer rules at ink@0.22, inner hairlines at ink@0.10; actor column rule at x=160.
    for ly in (80, 160, 240, 320, 400):
        outer = ly in (80, 400)
        d.line(40, y(ly), 960, y(ly), color='ink@0.22' if outer else 'ink@0.10', width=1, id=f'lane-rule-{ly}')
    d.line(160, y(80), 160, y(400), color='ink@0.22', width=1, id='actor-rule')

    # Lane labels: mono eyebrow, 9px, muted, in the left actor column.
    for lid, text, by in LANES:
        label(d, 60, y(by), 96, text, 'eyebrow', 'muted', 9, bold=False, id=f'lane-{lid}')

    # Steps: name 11px semibold (baseline 22px into the box), mono sublabel 8px (baseline 36px).
    n = {}
    for sid, x, sy, w, name, sub in STEPS:
        kind = 'focal' if sid == FOCAL else 'backend'
        cid = n[sid] = d.node(sid, x, y(sy), w, 48, name, kind=kind, rx=6, name_color='ink')
        restyle(d, cid, fontSize='11', spacingTop='10')
        label(d, w / 2, 36, w - 8, sub, 'sublabel', 'muted', 8, align='center', id=f'{sid}-sub', parent=cid)

    # Arrows, port to port. Handoffs are the cross-lane edges; DEPLOY TRIGGER is the one accent edge.
    right, left, top, bottom = (1, 0.5), (0, 0.5), (0.5, 0), (0.5, 1)
    d.edge(n['draft'], n['open-pr'], exit=right, entry=left, hop=False, id='e-draft-pr')
    # Open PR right edge -> one rounded turn at x=520 -> down into Review's top (x=520 is 20px in).
    e = d.edge(n['open-pr'], n['review'], 'Handoff', exit=right, entry=(20 / 140, 0), points=[(520, y(120))],
               hop=False, label_offset=(40, 25), id='e-pr-review')
    restyle(d, e, 'edges', fontColor=muted)
    # Revision loop: dashed, straight down from Review to Polish. Label mask is paper-2 as in the original.
    e = d.edge(n['review'], n['polish'], 'Revise', exit=bottom, entry=top, dashed='5 4', hop=False,
               label_offset=(34, 0), id='e-review-polish')
    restyle(d, e, 'edges', fontColor=muted, labelBackgroundColor=d.skin.color('paper-2')[0])
    d.edge(n['polish'], n['approve'], exit=right, entry=left, hop=False, id='e-polish-approve')
    # Approve -> Build: x=720 is 40px into Approve and the centre of Build.
    e = d.edge(n['approve'], n['build'], 'Deploy trigger', exit=(40 / 140, 1), entry=top, kind='accent', width=1.4,
               hop=False, label_offset=(48, 0), id='e-approve-build')
    restyle(d, e, 'edges', fontColor=accent)
    d.edge(n['build'], n['deploy'], exit=right, entry=left, hop=False, id='e-build-deploy')

    # Legend: hairline, eyebrow, five hand-built keys at the original x positions. Rect keys are 16x12
    # on the 4px grid (the original's are 14x10).
    d.line(40, y(428), 960, y(428), color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, y(444), 80, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    back, foc = d.skin.treatment('backend'), d.skin.treatment('focal')
    d.shape('legend-sw-step', 40, y(460), 16, 12, fill=back[0], stroke=back[1], rx=2, layer='top')
    d.shape('legend-sw-focal', 132, y(460), 16, 12, fill=foc[0], stroke=foc[1], rx=2, layer='top')
    d.edge(None, None, src_point=(268, y(466)), dst_point=(296, y(466)), hop=False, id='legend-sw-step-arrow')
    d.edge(None, None, src_point=(444, y(466)), dst_point=(472, y(466)), dashed='4 3', hop=False,
           id='legend-sw-loop')
    d.edge(None, None, src_point=(608, y(466)), dst_point=(636, y(466)), kind='accent', width=1.4, hop=False,
           id='legend-sw-handoff')
    for i, (x, text) in enumerate([(60, 'Step'), (152, 'Focal outcome'), (304, 'Within-lane step'),
                                   (480, 'Revision loop'), (644, 'Critical handoff')]):
        label(d, x, y(468), snap(text_width(text, 8.5) + 8), text, 'node-name', 'muted', 8.5, bold=False,
              id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
