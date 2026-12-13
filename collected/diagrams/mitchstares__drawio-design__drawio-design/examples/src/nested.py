"""Nested: port of diagram-design assets/example-nested.html."""
from _common import run
from ddio import Diagram

def build(skin='light'):
    d = Diagram('nested' + ('-dark' if skin == 'dark' else ''), 1000, 580, skin=skin, profile='default')
    d.title('The Project Guidance Hierarchy', eyebrow='Nested · Diagram Design')
    oy = 80
    focal_fill = 'accent@0.08' if skin == 'dark' else 'accent@0.06'
    # fillOpacity is a whole percent in draw.io, so 0.015/0.02/0.025 would all collapse to 2%;
    # 0.01/0.02/0.03 keeps the outer step-up visible.
    glyph_strokes = ['ink@0.35', 'ink@0.40', 'ink@0.50', 'muted']
    levels = [('~/.claude/ (global)', 'ink@0.01', 'ink@0.30', 'muted'), ('~/vault/ (notes)', 'ink@0.02', 'ink@0.35', 'muted'),
              ('/business', 'ink@0.03', 'ink@0.45', 'muted'), ('/marketing', 'ink@0.03', 'muted', 'ink'), ('/project', focal_fill, 'accent', 'accent')]
    for i, (label, fill, stroke, lc) in enumerate(levels):
        x, y = 40 + 32 * i, 60 + 36 * i + oy
        w, h = 920 - 64 * i, 380 - 72 * i
        d.zone(f'l{i}', x, y, w, h, fill=fill, stroke=stroke)
        from ddio import text_width, snap
        tw = snap(text_width(label, 8, mono=True) + 12)
        d.text(x + 16, y - 8, tw, 16, label, role='eyebrow', color=lc, mask=True, bold=(i == 4), id=f'l{i}-label')
        if i < 4:   # file glyph in the band below the next ring in, right-aligned with it
            gx, gy = x + w - 52, y + h - 32
            d.path(f'l{i}-file', gx, gy, 20, 20, [('M', 0, 0), ('L', 16, 0), ('L', 20, 4), ('L', 20, 20), ('L', 0, 20), ('Z',)],
                   fill='paper', stroke=glyph_strokes[i])
            d.path(f'l{i}-fold', gx + 16, gy, 4, 4, [('M', 0, 0), ('L', 0, 4), ('L', 4, 4)], fill='none', stroke=glyph_strokes[i])
    d.text(300, 236 + oy, 400, 20, 'PROJECT GUIDANCE', role='node-name', size=16, color='ink', align='center')
    d.text(300, 260 + oy, 400, 16, 'inherits every level above', role='sublabel', color='muted', align='center')
    d.text(600, 24 + oy - 8, 304, 20, 'no imports, no configuration', role='callout', italic=True, color='ink', align='right')
    # draw.io draws a one-waypoint curved edge as quadTo(waypoint, end): the waypoint IS the SVG Q control point.
    d.edge(None, None, src_point=(820, 44 + oy), dst_point=(522, 218 + oy), points=[(700, 84 + oy)], curved=True, dashed='4 3',
           kind='ink@0.40', arrow=False, hop=False, width=1)
    d.shape('lead-dot', 520, 216 + oy, 4, 4, shape='ellipse', fill='ink', stroke='none')
    d.text(40, 472 + oy, 300, 20, 'structure IS the index', role='callout', italic=True, color='muted')
    return d

if __name__ == '__main__':
    run(build)
