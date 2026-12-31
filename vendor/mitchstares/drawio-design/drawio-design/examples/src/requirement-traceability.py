"""Requirement traceability: port of diagram-design assets/example-requirement-traceability.html (+ -dark).

Three illustrative requirements, one row each, across four fixed columns: SOURCE, REQUIREMENT,
SATISFIED BY, VERIFIED BY. The relationship is carried by the column and the row, never by a line
across rows, so the original draws no connectors and neither does this port. Each cell is one
paper rect vertex with its ID, name and relationship caps as child text cells, so a cell drags as
one unit. REQ-03 has no verification: its last cell is the single accent focal, an explicit
OPEN GAP / NO VERIFICATION cell instead of an empty box.

The HTML subtitle sits outside the SVG in the original; here it goes on the canvas under the title.
The original's data-trace-* attributes have no place on plain mxCells (ddio writes no <object>
wrappers), so the trace ID is kept in the cell id (trace-<ID>, gap-<REQ-ID>) and the row table
below is the single source for every printed ID and relationship.
"""
from _common import run
from ddio import Diagram

OY = 80                                   # title band; every original y is shifted down by this
COLS = [  # (heading, box x, box w)
    ('SOURCE', 64, 176),
    ('REQUIREMENT', 256, 280),
    ('SATISFIED BY', 552, 280),
    ('VERIFIED BY', 848, 288),
]
ROW_Y = [124, 300, 476]
BOX_H = 136
ROWS = [
    ('SRC-01', 'Review brief §1', 'REQ-01', 'Retain decision source', 'DES-01', 'Decision record', 'TST-01', 'Source link check'),
    ('SRC-02', 'Review brief §2', 'REQ-02', 'Show missing evidence', 'DES-02', 'Coverage report', 'TST-02', 'Gap display check'),
    ('SRC-03', 'Review brief §3', 'REQ-03', 'Export trace IDs', 'DES-03', 'Trace export', None, None),
]


def label(d, x, by, w, value, color, size, bold=True, id=None, parent=None, align='left'):
    """Geist sans text whose SVG baseline sits at by (parent-local when parent is set)."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    return d.text(x, top, w, h, value, role='node-name', color=color, size=size, bold=bold, align=align,
                  id=id, parent=parent)


def cell(d, cid, x, y, w, stroke, id_text, id_color, name, rel, rel_color, id_by=30, name_by=70):
    """One trace cell: rect + ID (16 bold) + name (16 semibold) + relationship caps (12 bold).
    Baselines are box-local: 30 / 70 / 108 (the gap cell uses 32 / 74 / 108, as in the original)."""
    pid = d.shape(cid, x, y + OY, w, BOX_H, fill='paper', stroke=stroke, rx=4, stroke_width=2)
    label(d, 16, id_by, w - 32, id_text, id_color, 16, id=f'{cid}-id', parent=pid)
    label(d, 16, name_by, w - 32, name, 'ink', 16, id=f'{cid}-name', parent=pid)
    label(d, 16, 108, w - 32, rel, rel_color, 12, id=f'{cid}-rel', parent=pid)
    return pid


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('requirement-traceability' + ('-dark' if dark else ''), 1200, 800, skin=skin, profile='default')
    d.title('From requirement to evidence', eyebrow='Requirement traceability · Diagram Design')
    d.text(40, 84, 800, 24, 'An illustrative trace with one explicit verification gap.', role='node-name',
           color='muted', size=16, bold=False, id='subtitle')

    rule = 'ink@0.12' if dark else 'rule-solid'   # light #bfc0c0 / dark rgba(245,245,245,0.12)

    # Column headings (baseline 64) and the solid header rule (y 88, 2px).
    for i, (head, x, w) in enumerate(COLS):
        label(d, x + 16 if i else x, 64 + OY, w, head, 'muted', 14, id=f'head-{i}')
    d.line(64, 88 + OY, 1136, 88 + OY, color=rule, width=2, id='head-rule', layer='top')

    for (src, cite, req, stmt, des, dname, tst, tname), y in zip(ROWS, ROW_Y):
        (_, x0, w0), (_, x1, w1), (_, x2, w2), (_, x3, w3) = COLS
        cell(d, f'trace-{src}', x0, y, w0, rule, src, 'muted', cite, 'SOURCE', 'muted')
        cell(d, f'trace-{req}', x1, y, w1, rule, req, 'muted', stmt, f'DERIVED FROM {src}', 'muted')
        cell(d, f'trace-{des}', x2, y, w2, 'link', des, 'link', dname, 'SATISFIES', 'muted')
        if tst:
            cell(d, f'trace-{tst}', x3, y, w3, 'link', tst, 'link', tname, 'VERIFIES', 'muted')
        else:
            # The single focal: an explicit missing verification, named in text, not by colour alone.
            cell(d, f'gap-{req}', x3, y, w3, 'accent', 'OPEN GAP', 'accent', 'No verification linked',
                 'NO VERIFICATION', 'accent', id_by=32, name_by=74)

    # Footer: hairline (y 668, 1px) and provenance note (baseline 700).
    d.line(64, 668 + OY, 1136, 668 + OY, color=rule, width=1, id='foot-rule', layer='top')
    label(d, 64, 700 + OY, 600, 'ILLUSTRATIVE TRACE  ·  ONE OPEN VERIFICATION GAP', 'muted', 12, id='foot-note')
    return d


if __name__ == '__main__':
    run(build)
