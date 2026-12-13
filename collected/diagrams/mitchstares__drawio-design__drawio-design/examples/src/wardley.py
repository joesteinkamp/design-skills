"""Wardley map: port of diagram-design assets/example-wardley.html (+ -dark).

AI assistant product value chain (visible to the user at the top, invisible at the bottom) against
evolution (Genesis | Custom-built | Product | Commodity). Agent orchestration is the moving component:
its accent-tint dot and its dashed accent movement arrow are the two accent elements.

draw.io structure:
- Each component dot is a real vertex (an exact r=6 circle drawn as a path() in a 16x16 box on the
  4px grid) and its name label is a child cell, so dragging a dot carries its label.
- Dependency links are real connected edges (dot to dot), so they follow a dragged dot. They are the
  type's documented exemption from orthogonal elbows: ddio.edge() always writes orthogonalEdgeStyle,
  so the link cells are post-processed to edgeStyle=none (a straight connected segment), as fishbone
  does for its bones. Each end is pinned to a fixed port on the circle rim (towards the other dot),
  so the line touches the r=6 circle instead of the 16x16 box, and no two links share a port.
- The movement arrow is a connected edge from the moving dot's box edge (x=428, as in the original)
  to a free end at x=504.
Every original y is shifted down by OY for the title band.
"""
import math

from _common import run
from ddio import Diagram, text_width, snap

OY = 80

COMPONENTS = [  # (id, cx, cy, name) in the original 1000x460 frame
    ('need', 420, 92, 'Answer in the flow of work'),
    ('chat', 620, 124, 'Chat UI'),
    ('orch', 420, 156, 'Agent orchestration'),
    ('eval', 220, 188, 'Eval harness'),
    ('vector', 620, 220, 'Vector store'),
    ('llm', 680, 252, 'LLM API'),
    ('gpu', 820, 284, 'GPU compute'),
    ('storage', 820, 316, 'Object storage'),
]

LINKS = [  # (from, to) in the original's drawing order
    ('need', 'chat'), ('chat', 'orch'), ('orch', 'eval'), ('orch', 'vector'), ('orch', 'llm'),
    ('vector', 'storage'), ('llm', 'gpu'), ('eval', 'llm'),
]


def label(d, x, by, w, value, role, color, size, align='left', bold=None, italic=False, id=None,
          parent=None, origin=(0, 0)):
    """Text whose SVG baseline sits at page y=by; x is the anchor (left/centre/right edge).
    With parent, origin is the parent's page position and the box is placed relative to it."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    bx = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(bx - origin[0], top - origin[1], w, h, value, role=role, color=color, align=align, size=size,
                  bold=bold, italic=italic, id=id, parent=parent)


def disc(d, id, cx, cy, r, fill, stroke, stroke_width=1, box=16, layer='nodes'):
    """Exact circle of radius r centred on (cx, cy), inside a box on the 4px grid. Returns (id, origin)."""
    x0, y0 = cx - box // 2, cy - box // 2
    c = box / 2
    cid = d.path(id, x0, y0, box, box,
                 [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)],
                 fill=fill, stroke=stroke, stroke_width=stroke_width, layer=layer)
    return cid, (x0, y0)


def rim_port(a, b, r=6, box=16):
    """(fx, fy) port on the r-px circle inside a box-px vertex centred at a, pointing at b."""
    th = math.atan2(b[1] - a[1], b[0] - a[0])
    return (round(0.5 + r * math.cos(th) / box, 4), round(0.5 + r * math.sin(th) / box, 4))


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('wardley' + ('-dark' if dark else ''), 1000, 540, skin=skin, profile='default')
    d.title('AI assistant product · Wardley map', eyebrow='Wardley map · Diagram Design')

    # Axes: value chain (vertical) and evolution (horizontal), ink at 20%
    d.line(120, 60 + OY, 120, 340 + OY, color='ink@0.20', width=1, id='axis-y')
    d.line(120, 340 + OY, 920, 340 + OY, color='ink@0.20', width=1, id='axis-x')

    # Evolution band separators: ink at 10%, 0.8px, dashed 4,4
    for i, x in enumerate((320, 520, 720)):
        d.line(x, 60 + OY, x, 340 + OY, color='ink@0.10', width=0.8, dashed='4 4', id=f'band-sep{i}')

    # Band labels along the bottom axis: 8px mono caps, muted, centred in each band
    for i, (cx, txt) in enumerate([(220, 'GENESIS'), (420, 'CUSTOM-BUILT'), (620, 'PRODUCT'), (820, 'COMMODITY')]):
        label(d, cx, 356 + OY, snap(text_width(txt, 8, mono=True) + 8), txt, 'eyebrow', 'muted', 8,
              align='center', bold=False, id=f'band-label{i}')

    # Value-chain axis labels: stacked horizontal lines (never rotated), 9px mono, ink, right-anchored
    for i, (by, txt) in enumerate([(44, 'VISIBLE TO'), (56, 'THE USER'), (352, 'INVISIBLE')]):
        label(d, 112, by + OY, snap(text_width(txt, 9, mono=True) + 8), txt, 'eyebrow', 'ink', 9,
              align='right', bold=False, id=f'chain-label{i}')

    # Components: paper dot with 1px ink stroke; the moving one in accent-tint with a 1.5px accent stroke
    pos, ids = {}, {}
    for cid, cx, cy, name in COMPONENTS:
        moving = cid == 'orch'
        pid, org = disc(d, f'comp-{cid}', cx, cy + OY, 6,
                        'accent-tint' if moving else 'paper', 'accent' if moving else 'ink',
                        stroke_width=1.5 if moving else 1)
        pos[cid], ids[cid] = (cx, cy + OY), pid
        w = snap(text_width(name, 12) + 8)
        if cid == 'storage':  # the original sets this one beside the dot (start-anchored at x=836)
            label(d, 836, 320 + OY, w, name, 'node-name', 'ink', 12, align='left', bold=True,
                  id=f'comp-{cid}-label', parent=pid, origin=org)
        else:  # centred, baseline 12px above the dot centre
            label(d, cx, cy - 12 + OY, w, name, 'node-name', 'ink', 12, align='center', bold=True,
                  id=f'comp-{cid}-label', parent=pid, origin=org)

    # Dependency links: muted 0.8px straight connected edges, no arrowheads, no line hops
    link_ids = set()
    for a, b in LINKS:
        eid = d.edge(ids[a], ids[b], arrow=False, width=0.8, hop=False, id=f'dep-{a}-{b}',
                     exit=rim_port(pos[a], pos[b]), entry=rim_port(pos[b], pos[a]))
        link_ids.add(eid)

    # Movement arrow (2nd accent element): dashed 5,4 accent, 1.5px, toward the next band, no label
    d.edge(ids['orch'], None, exit=(1, 0.5), dst_point=(504, 156 + OY), kind='accent', dashed='5 4',
           width=1.5, hop=False, id='move-orch')

    # Post-process: dependency links are straight segments (the type's diagonal exemption)
    edges = d.layers['edges']
    for i, cell in enumerate(edges):
        if any(f'id="{eid}"' in cell for eid in link_ids):
            edges[i] = cell.replace('edgeStyle=orthogonalEdgeStyle', 'edgeStyle=none')

    # Legend (by hand: round and line keys, LEGEND eyebrow on its own line, as in the original)
    d.line(40, 396 + OY, 960, 396 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 412 + OY, 48, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    ly = 428 + OY
    d.shape('legend-comp', 44, ly - 4, 8, 8, shape='ellipse', fill='paper', stroke='ink', layer='top')
    label(d, 64, 432 + OY, snap(text_width('Component', 8.5) + 8), 'Component', 'node-name', 'muted', 8.5,
          bold=False, id='legend-t0')
    d.line(220, ly, 248, ly, color='muted', width=0.8, id='legend-dep', layer='top')
    label(d, 256, 432 + OY, snap(text_width('Dependency', 8.5) + 8), 'Dependency', 'node-name', 'muted', 8.5,
          bold=False, id='legend-t1')
    d.shape('legend-evolving', 400, ly - 4, 8, 8, shape='ellipse', fill='accent-tint', stroke='accent',
            stroke_width=1.5, layer='top')
    d.line(416, ly, 440, ly, color='accent', width=1.5, dashed='5 4', id='legend-move', layer='top')
    label(d, 448, 432 + OY, snap(text_width('Evolving', 8.5) + 8), 'Evolving', 'node-name', 'muted', 8.5,
          bold=False, id='legend-t2')
    # The note runs ~490px on the checker's 0.60em budget, past the page edge from x=560, so it breaks
    # into two lines at the same x (the original sets it on one line).
    note = "One coral. Position along evolution is the signal —\nthe arrow marks what's about to commoditise."
    nw = snap(max(text_width(t, 8.5) for t in note.split('\n')) + 8)
    d.text(560, 432 + OY - 0.35 * 8.5 - 9.25, nw, 26, note, role='node-name', color='muted', size=8.5,
           bold=False, italic=True, valign='top', id='legend-note')

    # draw.io scales a dashPattern by the stroke width; fixDash=1 keeps the original's absolute
    # 4,4 (separators, 0.8px) and 5,4 (movement arrow and its legend key, 1.5px) dash lengths.
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if 'dashed=1;' in cell:
                layer[i] = cell.replace('dashed=1;', 'dashed=1;fixDash=1;')
    return d


if __name__ == '__main__':
    run(build)
