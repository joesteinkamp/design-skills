"""Treemap: port of diagram-design assets/example-treemap.html (+ -dark).

World population by continent, mid-2023. Squarified layout on the 4px grid, geometry copied from
the original. Every cell is within 3.3% of its true share as relative error (the original's own
verify-treemap.py formula; the original prose says 2.7%, but its verifier gives 3.27% for Oceania). Cells are plain shape()
marks; each cell's name and value lines are child text, so they move with the cell. Asia is the
single focal cell (accent tint + 1.5px accent stroke); the rest run a rank-ordered ink ramp whose
opacities differ by skin (0.16 top on light paper, 0.14 on dark: the muted-text contrast ceiling).
Oceania is a 16px sliver: no text, an ink info disc (child of the cell, so it stays contained and
drags with it) and a legend entry. The original's paper underlay rect is dropped: the page already
paints paper behind every cell, so the translucent ramp composites the same.
"""
import re

from _common import run
from ddio import Diagram

OY = 80  # title band; every original y is shifted down by this

# (id, name, x, y, w, h, share %, value line, name size, light opacity, dark opacity)
CELLS = [
    ('asia', 'Asia', 40, 40, 532, 380, 59.04, '4.78B · 59% of world', 14, None, None),
    ('africa', 'Africa', 576, 40, 252, 252, 18.29, '1.48B · 18%', 13, 0.16, 0.14),
    ('europe', 'Europe', 832, 40, 124, 252, 9.23, '0.75B · 9%', 13, 0.13, 0.11),
    ('north-america', 'North America', 576, 296, 208, 124, 7.52, '0.61B · 8%', 12, 0.10, 0.08),
    ('south-america', 'South America', 788, 296, 148, 124, 5.35, '0.43B · 5%', 12, 0.07, 0.06),
    ('oceania', None, 940, 296, 16, 124, 0.56, None, None, 0.04, 0.04),
]
FOCAL = 'asia'
TOTAL_B = 8.09


def label(d, x, by, w, value, role, color, size, align='left', bold=None, id=None, parent=None):
    """Text whose SVG baseline sits at by. With parent, x/by are relative to the parent cell."""
    h = size + 4
    top = by - 0.35 * size - h / 2
    left = {'center': x - w / 2, 'right': x - w, 'left': x}[align]
    return d.text(left, top, w, h, value, role=role, color=color, align=align, size=size, bold=bold,
                  id=id, parent=parent)


def child(d, layer, pid):
    """Re-parent the last cell emitted on `layer` to `pid` (its coordinates are already relative)."""
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{pid}"', 1)


def info_disc(d, id, x, y, layer='nodes', parent=None):
    """Filled ink disc r=5 (box 10x10 at x,y) carrying a paper-coloured 'i'."""
    d.shape(id, x, y, 10, 10, shape='ellipse', fill='ink', stroke='none', value='i', role='node-name',
            color='paper', extra={'fontSize': '7', 'fontStyle': '1', 'spacing': '0', 'spacingTop': '1'},
            layer=layer)
    if parent:
        child(d, layer, parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('treemap' + ('-dark' if dark else ''), 1000, 600, skin=skin, profile='default')
    d.title('World population · six continents', eyebrow='Treemap · Diagram Design')

    # Area gate, the original verify-treemap.py formula: drawn share of the summed cell area against the
    # declared share normalised by the share total, as relative error, tolerance 8%. Worst: Oceania +3.3%.
    area = sum(c[4] * c[5] for c in CELLS)
    shares = sum(c[6] for c in CELLS)
    assert 99.0 <= shares <= 101.0, shares
    for cid, _, x, y, w, h, share, *_ in CELLS:
        declared = share / shares * 100
        rel = (w * h / area * 100 - declared) / declared
        assert abs(rel) <= 0.08, (cid, rel)
    # Label binding: a printed percentage must equal the row's share, rounded half-up.
    for cid, _, _, _, _, _, share, value, *_ in CELLS:
        if value:
            assert int(re.search(r'(\d+)%', value).group(1)) == int(share + 0.5), (cid, value, share)

    for cid, name, x, y, w, h, share, value, nsize, a_l, a_d in CELLS:
        focal = cid == FOCAL
        if focal:
            fill, stroke, sw = 'accent@0.16', 'accent', 1.5
        else:
            fill, stroke, sw = f'ink@{a_d if dark else a_l}', 'ink@0.30', 1
        full = d.shape(f'cell-{cid}', x, y + OY, w, h, fill=fill, stroke=stroke, stroke_width=sw, rx=2)
        if name:
            label(d, 16, 28, w - 24, name, 'node-name', 'ink', nsize, bold=True, id=f'{cid}-name', parent=full)
            label(d, 16, 48, w - 24, value, 'sublabel', 'muted', 9, id=f'{cid}-value', parent=full)
        else:
            # Sliver: info disc centred across the 16px width, at the original cy=320 (24px down).
            info_disc(d, f'{cid}-info', (w - 10) / 2, 24 - 5, parent=full)

    # Legend: hairline, LEGEND eyebrow and right-aligned source line on one baseline (478).
    d.line(40, 462 + OY, 960, 462 + OY, color=f'ink@{0.08 if dark else 0.10}', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 478 + OY, 60, 'LEGEND', 'eyebrow', 'muted', 8, bold=False, id='legend-title')
    label(d, 960, 478 + OY, 720,
          'AREA = POPULATION · OUR WORLD IN DATA CONTINENTS (UN WPP) · MID-2023 · 8.09B TOTAL · PARTS ROUNDED, MAY NOT SUM',
          'arrow-label', 'muted', 8, align='right', id='legend-source')

    ky = 488 + OY
    d.shape('key-focal', 40, ky, 16, 12, fill='accent@0.16', stroke='accent', rx=2, layer='top')
    label(d, 64, 497 + OY, 168, 'Asia · the focal share', 'node-name', 'muted', 8.5, bold=False, id='key-focal-t')
    d.shape('key-ramp', 240, ky, 16, 12, fill=f'ink@{0.14 if dark else 0.16}', stroke='ink@0.30', rx=2, layer='top')
    label(d, 264, 497 + OY, 236, 'Other continents · stronger contrast is larger', 'node-name', 'muted', 8.5,
          bold=False, id='key-ramp-t')
    # Info disc key, original centre (516, 493). A 10px disc is off the 4px grid, so it sits as a child
    # of a transparent 16x16 grid-aligned holder at (508, 484).
    holder = d.shape('key-info', 508, 484 + OY, 16, 16, fill='none', stroke='none', layer='top')
    info_disc(d, 'key-info-disc', 3, 4, layer='top', parent=holder)
    label(d, 532, 497 + OY, 240, 'Oceania · 0.05B, 0.6% — too small to label', 'node-name', 'muted', 8.5,
          bold=False, id='key-info-t')
    return d


if __name__ == '__main__':
    run(build)
