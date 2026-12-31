"""ER / data model: port of diagram-design assets/example-er.html (and -dark).

Each entity is one top-level rounded rect vertex (the entity name is its label). The header
band, header hairline, type tag and field rows are child cells of that rect, so an entity drags
as one piece with its relationship lines. Relationship lines are connected orthogonal edges
with no arrowheads (ER lines carry cardinality, not direction); the relationship verb
(WRITES, TAGGED) is the edge label.

ddio gap: shape() and line() take no parent, so _child() re-parents the cell just emitted.
ddio gap: edge() takes one label, so the cardinality marks (1 / N) at each end are extra
masked text cells parented to the edge with relative geometry (_edge_label patches the cell
text() emits). They move with the edge when an entity is dragged.
"""
from _common import run
from ddio import Diagram

HDR, ROW = 40, 20


def _child(d, layer, eid):
    """Re-parent the last cell emitted on `layer` to entity `eid` (its coordinates are already relative)."""
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{eid}"', 1)


def _edge_label(d, edge_id, key, rel_x, dy, value):
    """A masked cardinality mark as a child label of an edge (relative geometry: x runs -1..1 along the
    route; the offset moves the box's top-left corner, so -8/-6 centres the 16x12 box on the point).
    ddio gap: text() writes absolute geometry, so the emitted cell is patched here."""
    d.text(0, 0, 16, 12, value, role='sublabel', size=10, bold=True, color='muted', align='center', mask=True,
           parent=edge_id, id=key)
    cell = d.layers['nodes'][-1]
    # keep the 'text' style: draw.io's 'edgeLabel' default adds a white label background in dark skins
    cell = cell.replace(' vertex="1"', ' vertex="1" connectable="0"', 1)
    cell = cell.replace('<mxGeometry x="0" y="0" width="16" height="12" as="geometry"/>',
                        f'<mxGeometry x="{rel_x:.4f}" width="16" height="12" relative="1" as="geometry"><mxPoint x="-8" y="{dy - 6}" as="offset"/></mxGeometry>')
    d.layers['nodes'][-1] = cell


def entity(d, key, x, y, w, h, name, fields, tag='ENTITY', kind='entity', light=True):
    """fields: [(name, type)]. kind: 'entity' | 'focal' (aggregate root) | 'join'."""
    if kind == 'focal':
        fill, stroke, band, rule, tag_color, dash = 'accent@0.04', 'accent', 'accent@0.10', 'accent@0.40', 'accent', None
    elif kind == 'join':
        fill, stroke, band, rule, tag_color, dash = 'ink@0.04', 'muted', 'ink@0.06', 'ink@0.22', 'muted', '4 3'
    else:
        fill = '#ffffff' if light else 'paper-2'
        stroke, band, rule, tag_color, dash = 'ink', 'ink@0.04', 'ink@0.22', 'muted', None
    eid = d.shape(key, x, y, w, h, fill=fill, stroke=stroke, dashed=dash, rx=6, value=name, role='node-name',
                  color='ink', extra={'align': 'left', 'verticalAlign': 'top', 'spacingLeft': '16', 'spacingTop': '17',
                                      'fontSize': '14', 'fontStyle': '1', 'container': '1', 'collapsible': '0'})
    # header band: one path with only the top corners rounded (two overlapping rects would
    # double the translucent fill where they meet)
    d.path(f'{key}-hdr', 0, 0, w, HDR, [('M', 0, HDR), ('L', 0, 6), ('A', 6, 6, 0, 0, 1, 6, 0), ('L', w - 6, 0),
                                       ('A', 6, 6, 0, 0, 1, w, 6), ('L', w, HDR), ('Z',)], fill=band, stroke='none')
    _child(d, 'nodes', eid)
    d.line(0, HDR, w, HDR, color=rule, width=1, id=f'{key}-hline', layer='nodes'); _child(d, 'nodes', eid)
    d.text(16, 8, w - 32, 10, tag, role='eyebrow', size=8, bold=False, color=tag_color, parent=eid, id=f'{key}-tag')
    for i, (fname, ftype) in enumerate(fields):
        ry = 49 + ROW * i  # original baselines at y + 60 + 20i, 10px mono
        d.text(16, ry, w - 56, 14, fname, role='sublabel', size=10, color='ink', parent=eid, id=f'{key}-f{i}')
        d.text(16, ry, w - 56, 14, ftype, role='sublabel', size=10, color='muted', align='right', parent=eid,
               id=f'{key}-t{i}')
    return eid


def build(skin='light'):
    light = skin == 'light'
    d = Diagram('er' + ('' if light else '-dark'), 1000, 560, skin=skin, profile='default')
    d.title('Content platform · data model', eyebrow='ER · Diagram Design')
    oy = 80

    author = entity(d, 'author', 60, 160 + oy, 200, 160, 'Author', [
        ('# id', 'uuid'), ('handle', 'text'), ('name', 'text'), ('bio', 'text'), ('site_url', 'text')], light=light)
    article = entity(d, 'article', 400, 120 + oy, 240, 240, 'Article', [
        ('# id', 'uuid'), ('title', 'text'), ('slug', 'text · unique'), ('body_mdx', 'text'),
        ('published_at', 'timestamp'), ('→ author_id', 'uuid'), ('status', 'enum'), ('og_image', 'text · url')],
        tag='ENTITY · AGGREGATE ROOT', kind='focal', light=light)
    tag = entity(d, 'tag', 780, 120 + oy, 200, 128, 'Tag', [
        ('# id', 'uuid'), ('slug', 'text · unique'), ('name', 'text'), ('description', 'text')], light=light)
    join = entity(d, 'articletag', 780, 280 + oy, 200, 96, 'ArticleTag', [
        ('→ article_id', 'uuid'), ('→ tag_id', 'uuid')], tag='JOIN', kind='join', light=light)

    # Relationship lines: plain (no arrowheads), muted, 1px
    d.edge(author, article, 'writes', exit=(1, 0.5), entry=(0, 0.5), arrow=False, width=1, hop=False,
           label_offset=(2, -13), id='rel-writes')
    d.edge(article, join, 'tagged', exit=(1, 200 / 240), entry=(0, 0.5), arrow=False, width=1, hop=False,
           points=[(710, 320 + oy), (710, 328 + oy)], label_offset=(6, -17), id='rel-tagged')
    d.edge(tag, join, exit=(0.5, 1), entry=(0.5, 0), arrow=False, width=1, hop=False, id='rel-tag')

    # Cardinality marks: 10px mono semibold on a paper mask, about 12px from the entity edge.
    # Each mark is an edgeLabel child of its relationship edge, so it rides along when an
    # entity is dragged. (edge, relative position -1..1 along the route, y offset from the line)
    rels = {'rel-writes': 140, 'rel-tagged': 148, 'rel-tag': 32}  # route lengths in px
    marks = [('rel-writes', 12, -2, '1'), ('rel-writes', -16, -2, 'N'), ('rel-tagged', 12, 2, '1'),
             ('rel-tagged', -12, 2, 'N'), ('rel-tag', 10, 0, '1'), ('rel-tag', -6, 0, 'N')]
    for i, (rel, dist, dy, t) in enumerate(marks):
        ln = rels[rel]
        rx = (-1 + 2 * dist / ln) if dist > 0 else (1 + 2 * dist / ln)  # negative dist: from the target end
        _edge_label(d, f'{d.slug}-{rel}', f'card{i}', rx, dy, t)

    # Legend, built by hand to match the original's swatches
    ly = 404 + oy
    d.line(40, ly, 960, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 60, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    sy = 436 + oy

    def lab(x, t, i):
        d.text(x, sy - 4, 120, 16, t, role='node-name', size=8.5, bold=False, color='muted', id=f'legend-t{i}')

    d.shape('legend-sw0', 40, sy, 16, 12, fill='accent@0.04', stroke='accent', rx=2, layer='top')
    lab(60, 'Aggregate root', 0)
    d.shape('legend-sw1', 180, sy, 16, 12, fill='#ffffff' if light else 'paper-2', stroke='ink', rx=2, layer='top')
    lab(200, 'Entity', 1)
    d.shape('legend-sw2', 268, sy, 16, 12, fill='ink@0.04', stroke='muted', dashed='3 2', rx=2, layer='top')
    lab(288, 'Join table', 2)
    d.text(372, sy - 4, 12, 16, '#', role='sublabel', size=10, bold=True, color='ink', id='legend-pk')
    lab(388, 'Primary key', 3)
    d.text(476, sy - 4, 12, 16, '→', role='sublabel', size=10, bold=True, color='ink', id='legend-fk')
    lab(492, 'Foreign key', 4)
    d.text(584, sy - 4, 32, 16, '1 / N', role='sublabel', size=10, bold=True, color='muted', id='legend-card')
    lab(620, 'Cardinality', 5)
    return d


if __name__ == '__main__':
    run(build)
