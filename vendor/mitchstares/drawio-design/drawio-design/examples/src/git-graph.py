"""Git graph: port of diagram-design assets/example-git-graph.html (and -dark).

One rail per branch, a shared column grid for time, commits as dots. Commits are real
vertices and every history segment is a connected orthogonal edge between two dots (centre
ports, explicit bend points), so a dragged dot keeps its connectors. Rails are plain lines.
"""
from _common import run
from ddio import Diagram

OY = 80                                  # content offset below the on-canvas title
COL0, PITCH = 280, 120                   # col_x(i) = 280 + 120 i
LANES = {'main': 240, 'release/1.2': 380, 'feat/billing': 520}
# id: (lane, column, fill role)
COMMITS = {
    'c0': ('main', 0, 'ink'), 'c1': ('feat/billing', 1, 'ink'), 'c2': ('feat/billing', 2, 'ink'),
    'm1': ('main', 3, 'ink'), 'c3': ('main', 4, 'ink'), 'r0': ('release/1.2', 5, 'ink'),
    'h1': ('release/1.2', 6, 'accent'), 'r1': ('release/1.2', 7, 'accent'), 'm2': ('main', 8, 'ink'),
}
MERGES = ('m1', 'm2')
# (from, to, shape): 'run' = on-lane, 'branch' = parent column then child lane, 'merge' = source lane then merge column
LINKS = [('c0', 'm1', 'run'), ('m1', 'c3', 'run'), ('c3', 'm2', 'run'), ('c1', 'c2', 'run'),
         ('r0', 'h1', 'run'), ('h1', 'r1', 'run'), ('c0', 'c1', 'branch'), ('c2', 'm1', 'merge'),
         ('c3', 'r0', 'branch'), ('r1', 'm2', 'merge')]


def pos(cid):
    lane, col, _ = COMMITS[cid]
    return COL0 + col * PITCH, LANES[lane] + OY


def build(skin='light'):
    d = Diagram('git-graph' + ('-dark' if skin == 'dark' else ''), 1280, 720 + OY, skin=skin, profile='default')
    d.title('1.2.0 release train', eyebrow='Git graph · Diagram Design')

    d.text(280, 167 + OY, 80, 13, 'time →', role='eyebrow', size=9, bold=False, italic=True, color='muted', id='time-cue')

    # Rails: from the first commit on the lane to the last (muted, 1.5).
    for lane, y in LANES.items():
        xs = [pos(c)[0] for c, v in COMMITS.items() if v[0] == lane]
        d.line(min(xs), y + OY, max(xs), y + OY, color='muted', width=1.5, id=f'rail-{lane.replace("/", "-")}')
        d.text(8, y + OY - 8, 80, 16, lane, role='eyebrow', size=11, bold=True, color='muted', align='right',
               id=f'lane-{lane.replace("/", "-")}')

    # Merge rings (r=12, ink outline), drawn before the dots so the dot sits on top.
    for m in MERGES:
        x, y = pos(m)
        d.shape(f'ring-{m}', x - 12, y - 12, 24, 24, shape='ellipse', fill='none', stroke='ink', stroke_width=1.5)

    ids = {}
    for cid, (lane, col, fill) in COMMITS.items():
        x, y = pos(cid)
        ids[cid] = d.shape(f'commit-{cid}', x - 8, y - 8, 16, 16, shape='ellipse', fill=fill, stroke='none')

    # Connectors: centre to centre, no arrowheads, painted under the dots (edges layer).
    for a, b, kind in LINKS:
        (ax, ay), (bx, by) = pos(a), pos(b)
        # Perimeter ports, one per role, so no two connectors share a point on a dot:
        # run right->left, branch bottom->left, merge right->bottom (sources always sit below main here).
        pts, ex, en = {'run': ([], (1, 0.5), (0, 0.5)), 'branch': ([(ax, by)], (0.5, 1), (0, 0.5)),
                       'merge': ([(bx, ay)], (1, 0.5), (0.5, 1))}[kind]
        d.edge(ids[a], ids[b], points=pts, exit=ex, entry=en, arrow=False, width=1.5, hop=False, id=f'link-{a}-{b}')
        # The original elbows are sharp (stroke-linejoin round, no corner radius); edge() always rounds.
        d.layers['edges'][-1] = d.layers['edges'][-1].replace('rounded=1;', 'rounded=0;')

    # Sparse commit labels: name the merge, the cut and the hotfix only.
    for cid, label, color in (('m1', 'merge', 'muted'), ('r0', 'cut', 'muted'), ('h1', 'hotfix', 'accent')):
        x, y = pos(cid)
        d.text(x - 40, y + 23, 80, 13, label, role='sublabel', size=9, color=color, align='center', id=f'label-{cid}')

    # Tag v1.2.0 above r1: outlined paper chip, centred on the column.
    tx, ty = pos('r1')
    d.shape('tag-r1', tx - 36, ty - 48, 72, 24,  # 22 in the original; 24 keeps the 4px grid
            fill='paper', stroke='ink', rx=3, value='v1.2.0', role='sublabel',
            color='ink', extra={'fontSize': '10', 'fontStyle': '1'})

    # Legend strip.
    ly = 600 + OY
    d.line(40, ly, 1240, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 12, 80, 10, 'LEGEND', role='eyebrow', size=8, color='muted', id='legend-title')
    d.shape('legend-commit', 48, ly + 32, 12, 12, shape='ellipse', fill='ink', stroke='none', layer='top')
    d.text(64, ly + 34, 60, 12, 'Commit', role='node-name', size=8.5, bold=False, color='muted', id='legend-t0')
    d.shape('legend-focal', 144, ly + 32, 12, 12, shape='ellipse', fill='accent', stroke='none', layer='top')
    d.text(160, ly + 34, 100, 12, 'Hotfix / release', role='node-name', size=8.5, bold=False, color='muted', id='legend-t1')
    d.shape('legend-tag', 300, ly + 32, 44, 16, fill='paper', stroke='ink', rx=2, layer='top')
    d.text(352, ly + 34, 40, 12, 'Tag', role='node-name', size=8.5, bold=False, color='muted', id='legend-t2')
    d.text(420, ly + 34, 320, 12, 'Columns are time; a merge is a dot with two parents.', role='node-name', size=8.5,
           bold=False, italic=True, color='muted', id='legend-note')
    return d


if __name__ == '__main__':
    run(build)
