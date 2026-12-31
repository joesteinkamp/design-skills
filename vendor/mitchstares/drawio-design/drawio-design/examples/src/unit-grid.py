"""Unit grid: port of diagram-design assets/example-unit-grid.html (+ -dark).

Release readiness as a 10 x 10 waffle: 64 of 100 checks complete, filled in reading order, with
index 63 (the last completed cell) as the single accent cell. Every cell is one plain shape()
mark, one vertex per unit, no connectors. The original's chart panel (paper-2 card, 20px padding,
hairline border) is drawn as a zone-layer rect and the HTML subtitle sits in the title
band, so the canvas is 1120 wide. Every original SVG coordinate is shifted by (DX, OY).

Grid deviations: the original grid starts at (382, 86), which is 2px off the 4px grid after the
offset, so the whole grid moves 2px right and 2px down (cells stay 20px with a 4px gutter, so
relative geometry is exact). Legend swatches grow from 14 x 10 to 16 x 12 for the same reason.
"""
from _common import run
from ddio import Diagram

DX, OY = 60, 176          # SVG origin inside the panel (panel at 40,156 + 20px padding)
TOTAL, FILLED, FOCAL = 100, 64, 63
COLS = ROWS = 10
CELL, GAP = 20, 4
GX, GY = 382 + DX + 2, 86 + OY + 2   # 2px snap to the 4px grid


def label(d, x, by, w, value, role, color, size, align='left', bold=None, italic=False, id=None):
    """Text whose SVG baseline sits at original y=by (x/by already in page coordinates)."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    tx = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(tx, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  italic=italic, id=id)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('unit-grid' + ('-dark' if dark else ''), 1120, 628, skin=skin, profile='default')
    d.title('Release readiness', eyebrow='Unit Grid · Diagram Design')
    d.text(40, 88, 820, 48, '64 of 100 release checks are complete. Every cell is one check; the final coral cell\n'
           'directs attention but carries no extra value.', role='node-name', size=16, bold=False,
           color='muted', valign='top', id='subtitle')

    # Chart panel: .chart card (paper-2, 1px rule border, 8px radius) around the 1000 x 390 SVG.
    d.shape('panel', 40, 156, 1040, 432, fill='paper-2', stroke='ink@0.15' if dark else 'ink@0.14',
            rx=8, layer='zones')

    # Header block: eyebrow, the percentage and the exact count (left column, baselines 42 / 82 / 104).
    label(d, 40 + DX, 42 + OY, 320, 'RELEASE GATE · ILLUSTRATIVE CHECKLIST', 'eyebrow', 'muted', 9,
          bold=False, id='gate')
    label(d, 40 + DX, 82 + OY, 120, f'{FILLED}%', 'node-name', 'ink', 32, bold=True, id='percent')
    label(d, 40 + DX, 104 + OY, 200, f'{FILLED} complete · {TOTAL - FILLED} remaining', 'node-name', 'muted', 11,
          bold=False, id='count')

    # 100 cells in reading order: ink = completed, paper-2 + rule-solid hairline = remaining,
    # one accent completed cell (editorial emphasis, same size as every other unit).
    for i in range(TOTAL):
        r, c = divmod(i, COLS)
        x, y = GX + c * (CELL + GAP), GY + r * (CELL + GAP)
        if i == FOCAL:
            d.shape(f'cell-{i:02d}', x, y, CELL, CELL, fill='accent', stroke='accent', rx=2, stroke_width=1.2)
        elif i < FILLED:
            d.shape(f'cell-{i:02d}', x, y, CELL, CELL, fill='ink', stroke='ink', rx=2, stroke_width=0.8)
        else:
            d.shape(f'cell-{i:02d}', x, y, CELL, CELL, fill='paper-2', stroke='rule-solid', rx=2, stroke_width=0.8)

    # Legend: hairline at 344, three swatches + labels at baseline 369, provenance note right-aligned.
    d.line(40 + DX, 344 + OY, 960 + DX, 344 + OY, color='ink@0.16' if dark else 'ink@0.12', width=1,
           id='legend-rule', layer='top')
    sy = 360 + OY
    for sid, x, fill, stroke, text in (('lg-done', 40, 'ink', 'none', 'Completed check'),
                                       ('lg-left', 200, 'paper-2', 'rule-solid', 'Remaining check'),
                                       ('lg-focal', 360, 'accent', 'none', 'Editorial focal cell')):
        d.shape(sid, x + DX, sy, 16, 12, fill=fill, stroke=stroke, rx=2, stroke_width=0.8, layer='top')
        label(d, x + 24 + DX, 369 + OY, 120, text, 'node-name', 'muted', 9, bold=False, id=sid + '-text')
    label(d, 960 + DX, 369 + OY, 240, 'COUNT = ONE CHECK · ILLUSTRATIVE', 'arrow-label', 'muted', 8,
          align='right', id='source')
    return d


if __name__ == '__main__':
    run(build)
