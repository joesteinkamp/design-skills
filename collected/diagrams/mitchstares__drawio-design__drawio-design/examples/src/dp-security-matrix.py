"""DP security matrix: port of diagram-design assets/example-dp-security-matrix.html (+ -dark).

Five roles x five platform components. Every cell is a plain rounded rect vertex (no edges: the
matrix carries its meaning in cell text and styling only). Cell values live in the cell's own
label, and the two-line texts (header, role banners, focal cell, hint) are child cells, so any
cell drags as one piece. Geometry is the original viewBox (1084 x 400) shifted down by OY for the
on-canvas title, eyebrow and subtitle.
"""
from _common import run
from ddio import Diagram

OY = 64                                   # title band; every original y is shifted down by this
W, H = 1084, 400 + OY

# Layout constants from type-dp-security-matrix.md section 2.
LEFT, COMP_W, GAP_CR, ROLE_W, ROLE_GAP = 12, 208, 12, 148, 16
HEADER_Y, HEADER_H, ROW_Y0, ROW_H, STRIDE = 72, 52, 140, 36, 40

ROLES = [('Data Engineer', 'GRP-DATA-ENG'), ('Data Scientist', 'GRP-DATA-SCI'), ('Analyst', 'GRP-ANALYST'),
         ('Administrator', 'GRP-ADMIN'), ('External Partner', 'GRP-PARTNER')]
# (component, hint, [level per role]); levels: full | write | read | none | focal
ROWS = [
    ('Object storage', 'S3', ['write', 'read', 'none', 'full', 'none']),
    ('Query engine', 'SQL', ['write', 'read', 'read', 'full', 'read']),
    ('Notebooks', 'PY', ['write', 'write', 'none', 'full', 'none']),
    ('BI tool', 'DASH', ['write', 'read', 'write', 'full', 'focal']),
    ('Orchestrator', 'DAG', ['write', 'read', 'none', 'full', 'none']),
]
VALUE = {'full': 'Admin', 'write': 'Write', 'read': 'Read', 'none': 'None'}
FOCAL_VALUE, FOCAL_SUB = 'Read', 'shared dashboards'


def role_x(j):
    return LEFT + COMP_W + GAP_CR + j * (ROLE_W + ROLE_GAP)       # 232, 396, 560, 724, 888


def _opacity(d, cid, pct):
    """draw.io textOpacity on one cell. ddio composites translucent text over paper, which is wrong
    on the ink banner, so the 0.85 opacity of the original is set on the cell style directly."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if f'id="{cid}"' in cell:
                layer[i] = cell.replace('style="', f'style="textOpacity={pct};', 1)
                return
    raise KeyError(cid)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('dp-security-matrix' + ('-dark' if dark else ''), W, H, skin=skin, profile='default')
    # Eyebrow drawn by hand: the HTML .eyebrow is 0.66rem (~10.5px), larger than ddio's 8px default.
    d.text(12, 24, 760, 12, 'DP SECURITY MATRIX · DIAGRAM DESIGN', role='eyebrow', size=10, color='muted', id='eyebrow')
    d.title('Data platform access matrix', x=12, y=40)
    d.text(12, 84, 760, 20, 'Five operating roles × five platform components, expressed as admin, write, read, or none.',
           role='node-name', size=14, bold=False, color='muted', id='subtitle')

    white = 'ink@0.06' if dark else '#ffffff'     # white cells become a faint ink tint in dark
    stroke = 'ink@0.18' if dark else 'ink@0.12'   # rgba(ink, .12) light, rgba(f5f5f5, .18) dark
    quiet = 'soft' if dark else 'muted'           # head-sub, hint, legend text
    fills = {'full': 'ink@0.10' if dark else 'ink@0.08', 'write': white,
             'read': 'soft@0.12' if dark else 'muted@0.08', 'none': 'ink@0.02' if dark else 'paper',
             'focal': 'accent@0.12' if dark else 'accent@0.07'}
    colors = {'full': 'ink', 'write': 'ink', 'read': 'soft' if dark else 'muted', 'none': 'muted' if dark else 'soft'}

    # Header: component-column cell (two-line label) and one ink banner per role.
    hy = HEADER_Y + OY
    head = d.shape('head', LEFT, hy, COMP_W, HEADER_H, fill=white, stroke=stroke, rx=6, stroke_width=0.8)
    d.text(0, 13, COMP_W, 14, 'Component', role='node-name', size=11, color='ink', align='center', parent=head, id='head-name')
    d.text(0, 32, COMP_W, 12, 'vs. AD group', role='sublabel', color=quiet, align='center', parent=head, id='head-sub')
    for j, (name, code) in enumerate(ROLES):
        r = d.shape(f'role{j}', role_x(j), hy, ROLE_W, HEADER_H, fill='ink', stroke='none', rx=6)
        d.text(0, 9, ROLE_W, 14, name, role='node-name', size=11, color='paper', align='center', parent=r, id=f'role{j}-name')
        d.text(0, 28, ROLE_W, 12, code, role='sublabel', color='paper', align='center', parent=r, id=f'role{j}-code')
        _opacity(d, f'{d.slug}-role{j}-code', 85)

    # Data rows: label cell (name left, hint right) then one value cell per role.
    for k, (comp, hint, levels) in enumerate(ROWS):
        y = ROW_Y0 + k * STRIDE + OY
        c = d.shape(f'comp{k}', LEFT, y, COMP_W, ROW_H, fill=white, stroke=stroke, rx=4, stroke_width=0.8,
                    value=comp, role='node-name', color='ink',
                    extra={'fontSize': '11', 'align': 'left', 'spacingLeft': '12'})
        d.text(COMP_W - 12 - 48, 11, 48, 14, hint, role='sublabel', color=quiet, align='right', parent=c, id=f'comp{k}-hint')
        for j, lv in enumerate(levels):
            x = role_x(j)
            if lv == 'focal':
                f = d.shape(f'cell{k}-{j}', x, y, ROLE_W, ROW_H, fill=fills['focal'], stroke='accent', rx=4, stroke_width=1.4)
                d.text(0, 6, ROLE_W, 14, FOCAL_VALUE, role='node-name', size=10, bold=True, color='accent',
                       align='center', parent=f, id=f'cell{k}-{j}-value')
                d.text(0, 21, ROLE_W, 12, FOCAL_SUB, role='sublabel', size=8, color='accent', align='center',
                       parent=f, id=f'cell{k}-{j}-sub')
                _opacity(d, f'{d.slug}-cell{k}-{j}-sub', 85)
            else:
                d.shape(f'cell{k}-{j}', x, y, ROLE_W, ROW_H, fill=fills[lv], stroke=stroke, rx=4, stroke_width=0.6,
                        value=VALUE[lv], role='node-name', color=colors[lv],
                        extra={'fontSize': '10', 'fontStyle': '1' if lv == 'full' else '0', 'verticalAlign': 'middle',
                               'spacingTop': '1'})

    # Legend: hairline at rows_bottom + 20, LEGEND eyebrow, one swatch per style actually used.
    ly = 356 + OY
    d.line(12, ly, 1072, ly, color='ink@0.12', width=0.8, id='legend-rule', layer='top')
    d.text(12, ly + 15, 64, 12, 'LEGEND', role='sublabel', color=quiet, id='legend-title')
    items = [('full', 96, 'Admin'), ('write', 200, 'Write'), ('read', 304, 'Read'), ('none', 408, 'None'),
             ('focal', 504, 'partner read boundary')]
    for i, (lv, sx, label) in enumerate(items):
        focal = lv == 'focal'
        d.shape(f'legend-sw{i}', sx, ly + 12, 16, 12, fill=fills[lv], stroke='accent' if focal else stroke, rx=2,
                stroke_width=1.4 if focal else 0.6, layer='top')
        d.text(sx + 24, ly + 15, 160 if focal else 64, 12, label, role='sublabel', color=quiet, id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
