"""Heatmap: port of diagram-design assets/example-heatmap.html (+ -dark).

CI failure rate by service and sprint, 5 rows x 6 columns, payments x S4 as the single focal
cell. Cells are plain shape() marks (no connectors): one vertex per cell, its value printed as the
cell's own label so the number moves with the cell. The original's paper underlay rect is dropped:
the page already paints paper behind every cell, so the translucent ink ramp composites the same.
"""
from _common import run
from ddio import Diagram

OY = 80                                  # title band; every original y is shifted down by this
X0, Y0, CW, CH, STEP_X, STEP_Y = 160, 64, 116, 56, 120, 60
COLS = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']
ROWS = [('auth', [4, 5, 6, 3, 2, 2]),
        ('payments', [3, 4, 5, 47, 6, 4]),
        ('api-gateway', [2, 3, 4, 2, 1, 1]),
        ('billing', [5, 7, 9, 6, 4, 3]),
        ('notifications', [1, 2, 2, 2, 1, 1])]
FOCAL = ('payments', 'S4')
# Ramp scale excludes the focal cell: max non-focal value is 9.
MAX_NF = max(v for r, vals in ROWS for c, v in zip(COLS, vals) if (r, c) != FOCAL)
RAMP = [0.07, 0.14, 0.22, 0.29, 0.36, 0.43, 0.51, 0.65]   # legend strip, low -> high


def ramp(v):
    """Monotone ink opacity: max(0.07, v / max_non_focal * 0.65), two decimals as in the original."""
    return round(max(0.07, v / MAX_NF * 0.65), 2)


def label(d, cx, by, w, value, role, color, size, align='center', bold=None, id=None, parent=None):
    """Text whose SVG baseline sits at y=by (page coordinates, or parent-local when parent is set)."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    x = {'center': cx - w / 2, 'right': cx - w, 'left': cx}[align]
    return d.text(x, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('heatmap' + ('-dark' if dark else ''), 1000, 580, skin=skin, profile='default')
    d.title('The week payments went dark', eyebrow='Heatmap · Diagram Design')

    # Axis titles. SERVICE is rotated -90 about (24, 212) in the original; draw.io rotates about the
    # box centre, so a 48x16 box at (0, 284+) centres on (24, 292) = (24, 212 + OY).
    d.shape('axis-service', 0, 204 + OY, 48, 16, fill='none', stroke='none', value='SERVICE',
            role='eyebrow', color='muted', extra={'rotation': '-90', 'fontSize': '7', 'fontStyle': '0'})
    label(d, 518, 36 + OY, 80, 'SPRINT', 'eyebrow', 'muted', 7, bold=False, id='axis-sprint')

    # Column headers (centred over each column, baseline 52) and row labels (right edge x=148).
    for j, c in enumerate(COLS):
        label(d, X0 + j * STEP_X + CW / 2, 52 + OY, 40, c, 'sublabel', 'muted', 9, id=f'col-{c}')
    for i, (r, _) in enumerate(ROWS):
        label(d, 148, Y0 + i * STEP_Y + 32 + OY, 128, r, 'sublabel', 'ink', 9, align='right', id=f'row-{r}')

    # Cells: one ink ramp; value text flips to paper once the fill reaches 0.40 opacity.
    for i, (r, vals) in enumerate(ROWS):
        for j, (c, v) in enumerate(zip(COLS, vals)):
            x, y = X0 + j * STEP_X, Y0 + i * STEP_Y + OY
            cid = f'cell-{r}-{c}'
            if (r, c) == FOCAL:
                d.shape(cid, x, y, CW, CH, fill='accent@0.85', stroke='accent', stroke_width=1.2)
                # Two-line focal label as child text (baselines 149 / 163 in the original, cell top 124).
                label(d, CW / 2, 25, 80, f'{v}%', 'node-name', 'ink-strong', 10, bold=True,
                      id='focal-value', parent=d.slug + '-' + cid)
                label(d, CW / 2, 39, 80, 'REGRESSION', 'arrow-label', 'ink-strong', 7,
                      id='focal-note', parent=d.slug + '-' + cid)
                continue
            a = ramp(v)
            d.shape(cid, x, y, CW, CH, fill=f'ink@{a}', stroke='none', value=f'{v}%', role='arrow-label',
                    color='paper' if a >= 0.40 else 'ink', extra={'fontSize': '8', 'fontStyle': '0'})

    # Legend: hairline, LEGEND eyebrow and right-aligned provenance note on one baseline (398).
    d.line(40, 382 + OY, 960, 382 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 398 + OY, 60, 'LEGEND', 'eyebrow', 'muted', 8, align='left', bold=False, id='legend-title')
    label(d, 960, 398 + OY, 400, 'ILLUSTRATIVE CI FAILURE RATES · NOT A MEASURED REGISTRY', 'arrow-label',
          'muted', 8, align='right', id='legend-source')
    # Discrete 8-step ink ramp strip. Swatches sit on the 4px grid: pitch 24 (original 22), y 384 (386).
    for k, a in enumerate(RAMP):
        d.shape(f'ramp-{k}', 120 + k * 24, 384 + OY, 20, 12, fill=f'ink@{a}', stroke='none', layer='top')
    label(d, 116, 396 + OY, 32, 'LOW', 'arrow-label', 'muted', 7.5, align='right', id='ramp-low')
    label(d, 316, 396 + OY, 32, 'HIGH', 'arrow-label', 'muted', 7.5, align='left', id='ramp-high')
    # Focal accent swatch (x 360 moved to 364 to keep the strip-to-swatch gap after the wider pitch).
    d.shape('legend-focal', 364, 384 + OY, 20, 12, fill='accent@0.85', stroke='accent', layer='top')
    label(d, 392, 396 + OY, 300, 'payments · S4 · 47% — deploy regression (now fixed)', 'node-name', 'muted',
          8.5, align='left', bold=False, id='legend-focal-t')
    # Scale note: states the non-focal bounds (1-9%) and that the accent is editorial.
    label(d, 40, 418 + OY, 520, 'NON-FOCAL SCALE: 1–9% · SINGLE INK RAMP · ACCENT IS EDITORIAL, NOT A DATA RANGE',
          'arrow-label', 'muted', 8, align='left', id='scale-note')
    return d


if __name__ == '__main__':
    run(build)
