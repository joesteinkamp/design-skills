"""SBGN: port of diagram-design assets/example-sbgn.html (Bruno carotenoid cleavage, PD subset).

Species are macromolecule vertices (node(), rx=16), processes are 32x32 square vertices (shape()),
and every arc is a connected orthogonal edge species -> process or process -> species, so the
glyphs drag with their arcs. Routes copy the original path data exactly through explicit ports
and bend points. The one forced crossing (v3's product route over v4's) is drawn with draw.io's
arc jump: only that edge has hop=True, and it is emitted after the edge it hops.

Not ported: the 22px dot-grid background (one cell per dot). The page is plain paper.
"""
from _common import run
from ddio import Diagram

OY = 80   # room for the on-canvas eyebrow and title


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('sbgn' + ('-dark' if dark else ''), 1000, 600 + OY, skin=skin, profile='default')
    d.title('Beta-carotene splits in two', eyebrow='SBGN · process description')
    y0 = OY

    # Compartment glyph first, label on a paper mask just inside the top edge (as in the original).
    d.zone('cyt', 40, 24 + y0, 920, 552, fill='ink@0.02', stroke='ink@0.20')
    d.text(56, 28 + y0, 64, 12, 'CYTOSOL', role='eyebrow', size=7, color='soft', align='center', mask=True,
           id='cyt-label')

    # Macromolecules: substrates (left), intermediates (middle), products (right).
    product_fill = 'ink@0.04' if dark else '#ffffff'   # white in light, faint ink tint in dark (original)
    species = [
        ('bcar', 80, 80, 'B-carotene', 'accent@0.08', 'accent'),     # focal species
        ('bcry', 80, 168, 'B-crypto', 'ink@0.05', 'muted'),
        ('zea', 80, 320, 'Zeaxanthin', 'ink@0.05', 'muted'),
        ('b10', 480, 80, 'B-10-apo', product_fill, 'ink'),
        ('ohb10', 480, 280, 'OH-B-10', product_fill, 'ink'),
        ('bio', 800, 80, 'B-ionone', product_fill, 'ink'),
        ('ohbio', 800, 280, 'OH-B-ionone', product_fill, 'ink'),
    ]
    for sid, x, y, name, fill, stroke in species:
        d.node(sid, x, y + y0, 144, 64, name, sub=sid, kind=None, fill=fill, stroke=stroke, rx=16)

    # Processes: 32x32 squares, rx=2, paper fill; id label in mono 8px in the stroke colour.
    procs = [('v1', 280, 96, 'accent'), ('v3', 280, 184, 'ink'), ('v4', 280, 248, 'ink'),
             ('v6', 280, 336, 'ink'), ('v2', 680, 96, 'ink'), ('v5', 680, 296, 'ink')]
    for pid, x, y, col in procs:
        d.shape(pid, x, y + y0, 32, 32, fill='paper', stroke=col, rx=2, value=pid, role='eyebrow', color=col,
                extra={'fontSize': '8', 'fontStyle': '0'})

    S = d.slug + '-'
    def arc(a, b, exit=None, entry=None, pts=(), hop=False, kind='production'):
        return d.edge(S + a, S + b, exit=exit, entry=entry, points=[(px, py + y0) for px, py in pts], hop=hop,
                      id=f'{kind}-{a}-{b}')

    L, R, T, B = (0, 0.5), (1, 0.5), (0.5, 0), (0.5, 1)
    arc('bcar', 'v1', R, L, kind='consumption')
    arc('v1', 'b10', R, L)
    arc('v1', 'bio', T, T, [(296, 56), (872, 56)])
    arc('b10', 'v2', R, L, kind='consumption')
    arc('v2', 'bio', R, L)
    arc('bcry', 'v3', R, L, kind='consumption')
    arc('v3', 'b10', (1, 0.25), (0, 0.75), [(360, 192), (360, 128)])
    arc('bcry', 'v4', B, L, [(152, 264)], kind='consumption')
    arc('v4', 'ohb10', B, L, [(296, 312)])
    arc('v4', 'bio', R, (24 / 144, 1), [(824, 264)])
    # v3 -> ohbio crosses v4 -> bio at x=824: emitted after it so draw.io puts the jump on this edge.
    arc('v3', 'ohbio', (1, 0.75), (48 / 144, 0), [(848, 208)], hop=True)
    arc('zea', 'v6', R, L, kind='consumption')
    arc('v6', 'ohb10', (1, 0.75), (0, 0.875), [(360, 360), (360, 336)])
    arc('v6', 'ohbio', B, (56 / 144, 1), [(296, 432), (856, 432)])
    arc('ohb10', 'v5', R, L, kind='consumption')
    arc('v5', 'ohbio', R, L)

    # Legend, by hand at the original coordinates (macromolecule / process / arc / compartment).
    ly = y0
    d.line(72, 512 + ly, 928, 512 + ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(72, 520 + ly, 60, 12, 'LEGEND', role='eyebrow', size=8, color='muted', id='legend-title')
    d.shape('legend-sw-macro', 72, 536 + ly, 28, 16, fill='ink@0.05', stroke='muted', rx=6, layer='top')
    d.shape('legend-sw-proc', 220, 536 + ly, 12, 12, fill='paper', stroke='ink', rx=2, layer='top')
    d.edge(None, None, src_point=(300, 544 + ly), dst_point=(328, 544 + ly), hop=False, id='legend-sw-arc')
    d.shape('legend-sw-cyt', 520, 536 + ly, 28, 16, fill='ink@0.02', stroke='ink@0.20', rx=4, stroke_width=0.8,
            layer='top')
    for i, (x, label) in enumerate([(108, 'Macromolecule'), (240, 'Process'), (336, 'Consumption / production'),
                                    (556, 'Compartment')]):
        d.text(x, 538 + ly, 160, 12, label, role='node-name', size=8.5, bold=False, color='muted', id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
