"""Quadrant, consultant special: port of diagram-design assets/example-quadrant-consultant.html.

A 2x2 scenario matrix: four named futures across Remote/In-person x Human/AI, with "Agent teams"
(top right) as the single accent cell. Cells are real vertices with their tag, title and
description as child text, so each cell drags as one piece. The axes are double-ended free edges.

The original page also carries a subtitle paragraph and three editorial cards under the figure;
like the other ports, only the figure plus eyebrow and title are carried onto the canvas.
There is no dark original; the dark variant is the same build resolved against the dark skin.
"""
from _common import run
from ddio import Diagram, text_width, snap

OY = 80

CELLS = [  # (id, x, y, tag, title, description lines, focal) in the original 1000x660 frame
    ('distributed', 140, 120, '01 · REMOTE / HUMAN', 'Distributed humans',
     ['Async-first, global hiring,', 'Slack-heavy. Human-centric', 'workflows, low AI leverage.'], False),
    ('agents', 560, 120, '02 · REMOTE / AI', 'Agent teams',
     ['Humans orchestrate; AI', 'handles the routine layer.', 'Small, high-leverage teams.'], True),
    ('office', 140, 320, '03 · IN-PERSON / HUMAN', 'Office classic',
     ['Return-to-office mandates,', 'manual work. Techlash', 'prolongs the status quo.'], False),
    ('hybrid', 560, 320, '04 · IN-PERSON / AI', 'In-person + AI',
     ['Smart offices, AI-augmented', 'staff. Physical presence is', 'the moat, AI is the lever.'], False),
]
CELL_W, CELL_H = 300, 160


def label(d, x, by, w, value, role, color, size, align='left', bold=None, italic=False, id=None,
          parent=None, origin=(0, 0)):
    """Text whose SVG baseline sits at page y=by; x is the anchor (left/centre/right edge).
    With parent, origin is the parent's page position and the box is placed relative to it."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    bx = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(bx - origin[0], top - origin[1], w, h, value, role=role, color=color, align=align, size=size,
                  bold=bold, italic=italic, id=id, parent=parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('quadrant-consultant' + ('-dark' if dark else ''), 1000, 740, skin=skin, profile='default')
    d.title('Workplace 2030 · Remote × AI automation', eyebrow='Quadrant · Consultant special')

    # Focal quadrant tint (top right, accent at 4%), behind the axes.
    d.shape('tint-focal', 500, 80 + OY, 400, 220, fill='accent@0.04', stroke='none', layer='zones')

    # Scenario cells: store treatment (ink 4% / muted 28%); the focal cell accent 6% + 1.2px accent.
    for cid, x, y, tag, title, desc, focal in CELLS:
        px, py = x, y + OY
        c = d.shape(f'cell-{cid}', px, py, CELL_W, CELL_H, rx=6,
                    fill='accent@0.06' if focal else 'ink@0.04',
                    stroke='accent' if focal else 'muted@0.28', stroke_width=1.2 if focal else 1)
        o = (px, py)
        label(d, px + 16, py + 24, snap(text_width(tag, 8, mono=True) + 8), tag, 'eyebrow',
              'accent' if focal else 'muted', 8, bold=focal, id=f'cell-{cid}-tag', parent=c, origin=o)
        tw = snap(text_width(title, 16) + 8)
        label(d, px + 16, py + 60, tw, title, 'node-name', 'ink', 16, bold=True, id=f'cell-{cid}-title',
              parent=c, origin=o)
        if focal:  # the coral bullet after the focal title (a tspan in the original)
            label(d, px + 16 + 104, py + 59, 12, '●', 'node-name', 'accent', 9, bold=False,
                  id=f'cell-{cid}-dot', parent=c, origin=o)
        for i, line in enumerate(desc):
            label(d, px + 16, py + 96 + 16 * i, snap(text_width(line, 11) + 8), line, 'node-name', 'muted', 11,
                  bold=False, id=f'cell-{cid}-d{i + 1}', parent=c, origin=o)

    # Axis cross: double-ended, 1.2px ink. Drawn as free edges so draw.io gives both ends a head.
    d.edge(None, None, src_point=(200, 300 + OY), dst_point=(800, 300 + OY), both=True, kind='ink', width=1.2,
           hop=False, id='axis-x')
    d.edge(None, None, src_point=(500, 60 + OY), dst_point=(500, 540 + OY), both=True, kind='ink', width=1.2,
           hop=False, id='axis-y')

    # Axis labels: one word beyond each tip, 9px mono regular, ink.
    for aid, x, by, txt, al in [('axis-top', 500, 48, 'REMOTE', 'center'), ('axis-bottom', 500, 560, 'IN-PERSON', 'center')]:
        label(d, x, by + OY, snap(text_width(txt, 9, mono=True) + 8), txt, 'eyebrow', 'ink', 9, align=al,
              bold=False, id=aid)
    for aid, x, txt, al in [('axis-left', 188, 'HUMAN', 'right'), ('axis-right', 812, 'AI', 'left')]:
        w = snap(text_width(txt, 9, mono=True) + 8)
        d.text(x - w if al == 'right' else x, 300 + OY - 6.5, w, 13, txt, role='eyebrow', color='ink', size=9,
               bold=False, align=al, id=aid)

    # Legend strip (no LEGEND eyebrow in the original): headline bet, candidate future, note.
    d.line(40, 604 + OY, 960, 604 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.shape('legend-focal', 40, 616 + OY, 16, 16, rx=3, fill='accent@0.06', stroke='accent', layer='top')
    label(d, 64, 628 + OY, snap(text_width('Headline bet', 8.5) + 8), 'Headline bet', 'node-name', 'muted', 8.5,
          bold=False, id='legend-t0')
    d.shape('legend-store', 160, 616 + OY, 16, 16, rx=3, fill='ink@0.04', stroke='muted@0.28', layer='top')
    label(d, 184, 628 + OY, snap(text_width('Candidate future', 8.5) + 8), 'Candidate future', 'node-name', 'muted',
          8.5, bold=False, id='legend-t1')
    note = 'Every cell is named. The axes carry the range; the coral quadrant carries the commitment.'
    label(d, 304, 628 + OY, snap(text_width(note, 8.5) + 8), note, 'node-name', 'muted', 8.5, bold=False,
          italic=True, id='legend-note')
    return d


if __name__ == '__main__':
    run(build)
