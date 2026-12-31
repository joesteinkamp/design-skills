"""Flowchart: port of diagram-design assets/example-flowchart.html (and -dark).

Same 1000x600 layout as the original, pushed down 80px for the on-canvas eyebrow and title
(canvas 1000x680). Shape carries type: rounded-rect ovals (rx=20) for start/end, rx=6 rectangles
for steps, rhombi for decisions. The happy-path YES and the focal end oval are the only accent.
"""
import re
from xml.sax.saxutils import quoteattr
from _common import run
from ddio import Diagram, text_width, snap

OY = 80  # room for the eyebrow and title


def restyle(d, cid, layer='nodes', **kv):
    """Change style keys of a cell the library already wrote (label colour, name spacing)."""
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


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('flowchart' + ('-dark' if dark else ''), 1000, 600 + OY, skin=skin, profile='default')
    d.title('Should you write this as a skill?', eyebrow='Flowchart · Diagram Design')
    y = lambda v: v + OY

    # Nodes. Ovals use the 'external' treatment (ink@0.03 / ink@0.30), steps and decisions the
    # 'backend' treatment (white, or paper-2 in dark, with an ink stroke), the skill end oval 'focal'.
    start = d.node('start', 420, y(40), 160, 48, 'New workflow', kind='external', rx=20)
    step = d.node('step', 420, y(120), 160, 48, 'Do it manually once', kind='backend', rx=6)
    q1 = d.node('q1', 400, y(192), 200, 96, 'Will you repeat\nit >3 times?', kind='backend', shape='rhombus')
    oneoff = d.node('oneoff', 720, y(216), 160, 48, 'One-off', sub='keep manual', kind='external', rx=20)
    q2 = d.node('q2', 400, y(328), 200, 96, 'Reusable across\nprojects?', kind='backend', shape='rhombus')
    note = d.node('note', 720, y(352), 160, 48, 'Project note', sub='project-scoped', kind='external', rx=20)
    skill = d.node('skill', 420, y(464), 160, 56, 'Write a skill', sub='reusable + assets', kind='focal', rx=20)
    # Two-line decision names: first baseline 46px below the diamond top, as in the original.
    for n in (start, step):  # one-line names: baseline 4px below the box centre
        restyle(d, n, spacingTop='13')
    for q in (q1, q2):
        restyle(d, q, spacingTop='31', spacingLeft='0', spacingRight='0')
    # One-line ovals with a sublabel: name baseline at the box centre, sublabel 14px below.
    for n in (oneoff, note):
        restyle(d, n, spacingTop='9')
        restyle(d, f'{n}-sub1', **{'verticalAlign': 'top'})
    restyle(d, f'{skill}-sub1', verticalAlign='top')
    restyle(d, skill, spacingTop='13')

    # Arrows: all straight, port to port. Labels on paper masks, muted (accent on the happy path).
    muted = d._font_color('muted')
    down, up = (0.5, 1), (0.5, 0)
    d.edge(start, step, exit=down, entry=up, hop=False, id='e-start-step')
    d.edge(step, q1, exit=down, entry=up, hop=False, id='e-step-q1')
    e = d.edge(q1, oneoff, 'No', exit=(1, 0.5), entry=(0, 0.5), hop=False, label_offset=(-4, -14), id='e-q1-no')
    restyle(d, e, 'edges', fontColor=muted)
    e = d.edge(q1, q2, 'Yes', exit=down, entry=up, hop=False, label_offset=(24, -4), id='e-q1-yes')
    restyle(d, e, 'edges', fontColor=muted)
    e = d.edge(q2, note, 'No', exit=(1, 0.5), entry=(0, 0.5), hop=False, label_offset=(-4, -14), id='e-q2-no')
    restyle(d, e, 'edges', fontColor=muted)
    e = d.edge(q2, skill, 'Yes', exit=down, entry=up, kind='accent', width=1.4, hop=False,
               label_offset=(24, -4), id='e-q2-yes')
    restyle(d, e, 'edges', fontColor=d._font_color('accent'))

    # Legend: hairline, eyebrow, then five hand-drawn swatches (the library legend has no
    # oval or diamond swatch, and its eyebrow text is fixed to LEGEND).
    d.line(40, y(540), 960, y(540), color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, y(547), 240, 12, 'LEGEND · SHAPE CARRIES TYPE', role='eyebrow', color='muted', size=8,
           id='legend-title')
    ext, back = d.skin.treatment('external'), d.skin.treatment('backend')
    d.shape('lg-oval', 40, y(572), 24, 12, fill=ext[0], stroke=ext[1], rx=6, layer='top')
    d.shape('lg-step', 220, y(572), 24, 12, fill=back[0], stroke=back[1], rx=2, layer='top')
    d.shape('lg-diamond', 412, y(572), 24, 12, shape='rhombus', fill=back[0], stroke=back[1], layer='top')
    d.edge(None, None, src_point=(604, y(580)), dst_point=(632, y(580)), kind='accent', width=1.4, hop=False,
           id='lg-happy')
    d.edge(None, None, src_point=(768, y(580)), dst_point=(796, y(580)), hop=False, id='lg-branch')
    for i, (x, label) in enumerate(((72, 'Start / end (oval)'), (252, 'Step (rectangle)'), (448, 'Decision (diamond)'),
                                    (640, 'Happy path'), (804, 'Branch'))):
        d.text(x, y(572), snap(text_width(label, 8.5) + 8), 12, label, role='node-name', size=8.5, bold=False,
               color='muted', id=f'lg-t{i}')
    return d


if __name__ == '__main__':
    run(build)
