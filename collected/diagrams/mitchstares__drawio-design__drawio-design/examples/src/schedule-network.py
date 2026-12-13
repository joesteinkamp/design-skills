"""Schedule network: port of diagram-design assets/example-schedule-network.html (+ -dark).

Activity-on-node schedule: A branches into B and C, which join at D before E. Finish is 9 days;
C carries one day of total float. Every task is one draw.io vertex (paper fill, rx 4, 2px ink border
when critical, 1px otherwise) with its eight schedule fields as child text cells, so a task drags as
one piece. Precedence links are real connected orthogonal edges with the original's explicit bend
points (r=8 elbows), 2px ink when critical and 1px muted otherwise, ending in an open arrowhead.

Geometry is the original 0 0 1200 720 viewBox shifted down by OY for the on-canvas eyebrow, title
and subtitle. The schedule values are the original's, recomputed below as a guard (ES/EF/LS/LF/TF).
"""
import re

from _common import run
from ddio import Diagram, text_width, snap

OY = 96          # eyebrow + title + subtitle above the original viewBox
W, H = 240, 176  # task box (equal across the view)
UNIT = 'days'

# id, name, duration, original box origin
TASKS = [
    ('A', 'Scope', 2, (48, 240)),
    ('B', 'Build', 4, (336, 96)),
    ('C', 'Prepare', 3, (336, 384)),
    ('D', 'Integrate', 2, (624, 240)),
    ('E', 'Release', 1, (912, 240)),
]
# from, to, source port y, target port y, bend x (None = straight) in original coordinates
LINKS = [
    ('A', 'B', 300, 184, 312),
    ('A', 'C', 356, 472, 312),
    ('B', 'D', 184, 300, 600),
    ('C', 'D', 472, 356, 600),
    ('D', 'E', 328, 328, None),
]


def schedule():
    """Forward/backward pass (finish-to-start, zero lag), in task order (already topological)."""
    dur = {t: dv for t, _, dv, _ in TASKS}
    preds = {t: [a for a, b, *_ in LINKS if b == t] for t in dur}
    succs = {t: [b for a, b, *_ in LINKS if a == t] for t in dur}
    es, ef = {}, {}
    for t in dur:
        es[t] = max((ef[p] for p in preds[t]), default=0)
        ef[t] = es[t] + dur[t]
    finish = max(ef.values())
    ls, lf = {}, {}
    for t in reversed(list(dur)):
        lf[t] = min((ls[s] for s in succs[t]), default=finish)
        ls[t] = lf[t] - dur[t]
    tf = {t: ls[t] - es[t] for t in dur}
    crit = {t: tf[t] == 0 for t in dur}
    edge_crit = {(a, b): crit[a] and crit[b] and ef[a] == es[b] for a, b, *_ in LINKS}
    return es, ef, ls, lf, tf, crit, edge_crit, finish


def patch(d, cid, **keys):
    """Library gap: edge() always writes filled block markers. Patch style keys on a written cell."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                m = re.search(r'style="([^"]*)"', cell)
                kv = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
                kv.update(keys)
                style = ''.join(k + ';' if v is None else f'{k}={v};' for k, v in kv.items())
                layer[i] = cell[:m.start(1)] + style + cell[m.end(1):]
                return cid
    raise KeyError(cid)


def mono(d, x, baseline, value, size=12, parent=None, id=None, grid=False):
    """Mono ink text whose SVG baseline is at `baseline` (box centred ~0.35em above it)."""
    h = size + 4
    top = baseline - 0.35 * size - h / 2
    if grid:
        top = round(top / 4) * 4
    w = snap(text_width(value, size, mono=True) + 4)
    return d.text(x, top, w, h, value, role='sublabel', size=size, color='ink', parent=parent, id=id)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('schedule-network' + ('-dark' if dark else ''), 1200, 720 + OY, skin=skin, profile='default')
    d.title('The parallel task has one day of float', eyebrow='Schedule network · Diagram Design')
    d.text(40, 80, 800, 20, 'An illustrative task plan. Follow precedence, then read the schedule in each box.',
           role='node-name', size=16, bold=False, color='muted', valign='top', id='subtitle')

    es, ef, ls, lf, tf, crit, edge_crit, finish = schedule()
    assert finish == 9 and tf['C'] == 1, 'example schedule changed'

    mono(d, 48, 48 + OY, f'PROJECT FINISH {finish} {UNIT}', size=16, id='summary-finish', grid=True)

    # Tasks: one paper rect, then eight bound fields as child cells (relative to the task origin).
    box = {}
    for tid, name, dur, (x, y) in TASKS:
        c = crit[tid]
        sid = d.shape(f'task-{tid}', x, y + OY, W, H, fill='paper', stroke='ink', rx=4, stroke_width=2 if c else 1)
        box[tid] = (sid, y)
        fields = [
            ('name', 16, 24, f'{tid}: {name}'),
            ('duration', 16, 48, f'DUR {dur} {UNIT}'),
            ('es', 16, 76, f'ES {es[tid]}'), ('ef', W // 2 + 8, 76, f'EF {ef[tid]}'),
            ('ls', 16, 104, f'LS {ls[tid]}'), ('lf', W // 2 + 8, 104, f'LF {lf[tid]}'),
            ('tf', 16, 132, f'TF {tf[tid]}'),
            ('status', 16, 156, 'CRITICAL' if c else 'FLOAT'),
        ]
        for field, fx, fy, value in fields:
            mono(d, fx, fy, value, parent=sid, id=f'task-{tid}-{field}')

    # Precedence: right edge of the source to the left edge of the target, explicit elbows.
    for a, b, sy, ty, bx in LINKS:
        (src, ay), (dst, by) = box[a], box[b]
        c = edge_crit[(a, b)]
        pts = [] if bx is None else [(bx, sy + OY), (bx, ty + OY)]
        eid = d.edge(src, dst, exit=(1, (sy - ay) / H), entry=(0, (ty - by) / H), points=pts,
                     kind='ink' if c else 'muted', width=2 if c else 1, hop=False, id=f'link-{a}-{b}')
        # Open chevron head, 8px long x 12px wide like the original polyline.
        patch(d, eid, endArrow='open', endFill='0', endSize='8')

    mono(d, 48, 660 + OY, f'ILLUSTRATIVE SCHEDULE · {UNIT} · ORIGIN 0 · FINISH-TO-START · ZERO LAG',
         id='summary-assumptions', grid=True)
    mono(d, 48, 688 + OY, 'Task widths and spacing are not proportional to time.', id='summary-scale', grid=True)
    return d


if __name__ == '__main__':
    run(build)
