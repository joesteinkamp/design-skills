"""Sankey: port of diagram-design assets/example-sankey.html (curved ribbons as stencil paths)."""
from _common import run
from ddio import Diagram

def ribbon(d, id, x0, a0, b0, x1, a1, b1, fill):
    """A band from (x0, a0..b0) to (x1, a1..b1) with cubic ends at the horizontal midpoint."""
    top, bot = min(a0, a1), max(b0, b1)
    w, h = x1 - x0, bot - top
    mx = w / 2
    cmds = [('M', 0, a0 - top), ('C', mx, a0 - top, mx, a1 - top, w, a1 - top), ('L', w, b1 - top),
            ('C', mx, b1 - top, mx, b0 - top, 0, b0 - top), ('Z',)]
    d.path(id, x0, top, w, h, cmds, fill=fill, stroke='none', layer='zones')

def build(skin='light'):
    d = Diagram('sankey' + ('-dark' if skin == 'dark' else ''), 1000, 640, skin=skin, profile='default')
    d.title('CI compute budget · a month of pipeline minutes', eyebrow='Sankey · Diagram Design')
    oy = 80
    flow_fill = 'muted@0.22' if skin == 'dark' else 'muted@0.18'  # style guide: 0.18 light, 0.22 dark
    flows = [(132, 120, 224, 500, 120, 224), (132, 224, 304, 500, 256, 336), (132, 304, 344, 500, 368, 408), (132, 344, 360, 500, 440, 456),
             (512, 136, 224, 880, 148, 236), (512, 260, 336, 880, 236, 312), (512, 368, 384, 880, 312, 328), (512, 384, 408, 880, 344, 368),
             (512, 440, 448, 880, 328, 336), (512, 448, 456, 880, 368, 376)]
    for i, (x0, a0, b0, x1, a1, b1) in enumerate(flows):
        ribbon(d, f'flow{i}', x0, a0 + oy, b0 + oy, x1, a1 + oy, b1 + oy, flow_fill)
    ribbon(d, 'flaky1', 512, 120 + oy, 136 + oy, 880, 120 + oy, 136 + oy, 'accent@0.28')
    ribbon(d, 'flaky2', 512, 256 + oy, 260 + oy, 880, 136 + oy, 140 + oy, 'accent@0.28')
    bars = [(120, 120, 240), (500, 120, 104), (500, 256, 80), (500, 368, 40), (500, 440, 16), (880, 120, 20), (880, 148, 188), (880, 344, 32)]
    for i, (x, y, h) in enumerate(bars):
        d.shape(f'bar{i}', x, y + oy, 12, h, fill='ink', stroke='none')
    # Column headers: original baseline 76, centred on 124 / 504 / 884.
    for x, t in ((64, 'Budget'), (444, 'Test stage'), (824, 'Outcome')):
        d.text(x, 76 + oy - 8, 120, 12, t, role='eyebrow', color='muted', align='center', upper=True)

    def lab(x, by, name, val, align, sb=None, w=96):
        """Name at SVG baseline by (12px), quantity at baseline sb (9px, default by + 16)."""
        sb = by + 16 if sb is None else sb
        tx = x - w if align == 'right' else x
        d.text(tx, by + oy - 12, w, 16, name, role='node-name', color='ink', align=align)
        d.text(tx, sb + oy - 12, w, 16, val, role='sublabel', color='muted', align=align)

    lab(104, 236, 'CI minutes', '12,000 min', 'right')  # bar_x - 16
    # Column 2 sits in the gutters above each bar (304..336, 416..448, 488..520 after offset).
    for by, n, v in ((96, 'Unit tests', '5,200 min'), (236, 'E2E', '4,000 min'), (348, 'Build', '2,000 min'), (420, 'Lint', '800 min')):
        lab(444, by, n, v, 'center', w=120)
    lab(908, 124, 'Flaked', '1,000 min', 'left', sb=136)  # bar right edge + 16
    lab(908, 236, 'Passed', '9,400 min', 'left')
    lab(908, 356, 'Failed', '1,600 min', 'left')

    # Legend: rule + LEGEND eyebrow, then ribbon and bar swatches on their own row (original 492 / 508 / 520).
    LY = 492 + oy + 8
    d.legend([], y=LY)
    sy = 520 + oy
    ls = d.skin.sizes['sublabel']
    for sid, x, fill, stroke, label in (('lg-flow', 40, flow_fill, 'muted', 'Flow · stage routing'),
                                        ('lg-flaky', 220, 'accent@0.28', 'accent', 'Flaked path · reruns'),
                                        ('lg-node', 420, 'ink', 'none', 'Node · stage total')):
        d.shape(sid, x, sy, 16, 8, fill=fill, stroke=stroke, layer='top')
        d.text(x + 24, sy - 4, 152, 16, label, role='node-name', size=ls, bold=False, color='muted')
    d.text(600, sy - 4, 360, 16, 'Two coral ribbons — flaky reruns burn ~8% of the monthly CI budget.',
           role='node-name', size=ls, bold=False, italic=True, color='muted')
    return d

if __name__ == '__main__':
    run(build)
