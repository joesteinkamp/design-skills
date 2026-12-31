"""UML class diagram: port of diagram-design assets/example-uml-class.html (and -dark).

Each class is one top-level rounded rect vertex (rx=6, container). The stereotype, class name,
compartment hairlines and member lines are child cells, so a class drags as one piece with its
relationship edges. Compartment heights follow content (20px per member line plus 20px).

Relationships are connected orthogonal edges. The UML endings use draw.io's own markers, set by
patching the style ddio.edge() writes (ddio gap: edge() only offers the filled 'block' arrow):

    inheritance / realization   endArrow=block,  endFill=0  (hollow triangle)
    composition                 startArrow=diamondThin, startFill=1 (filled diamond, owner end)
    aggregation                 startArrow=diamondThin, startFill=0 (hollow diamond, owner end)
    association / dependency    endArrow=open (plain open arrowhead)

draw.io paints a marker in the edge's stroke colour. The original strokes the realization
triangles in ink (paper fill) on an accent line and fills the composition diamond in ink on a
muted line. So in the body those three markers are not draw.io markers: the edge ends bare and
end_marker() adds a two-colour shape (triangle / rhombus) as a child of the edge, with relative
geometry, so it moves with the line. Its orientation is fixed (it does not turn if the route
changes direction at that end). The legend samples keep the native markers (ink on ink lines).

ddio gap: edge() takes one label, so the multiplicities are masked child labels of their edge
(relative geometry), as in er.py. ddio gap: shape()/line()/path() take no parent, so _child()
re-parents the cell just emitted.
"""
import re

from _common import run
from ddio import Diagram

HDR = 40     # name compartment height
ROW = 20     # member line pitch
PAD = 20     # bottom padding per member compartment (original: 20n + 20)
OY = 80      # content offset below the on-canvas title


def _child(d, layer, cid):
    d.layers[layer][-1] = d.layers[layer][-1].replace(' parent="1"', f' parent="{cid}"', 1)


def _restyle(d, layer, **kv):
    """Merge style keys into the last cell on `layer` (draw.io marker names etc.)."""
    cell = d.layers[layer][-1]
    m = re.search(r'style="([^"]*)"', cell)
    st = {}
    for part in m.group(1).split(';'):
        if part:
            k, _, v = part.partition('=')
            st[k] = v
    st.update({k: str(v) for k, v in kv.items()})
    style = ''.join(f'{k}={v};' for k, v in st.items())
    d.layers[layer][-1] = cell[:m.start(1)] + style + cell[m.end(1):]


MARKERS = {
    'inheritance': dict(endArrow='block', endFill=0, endSize=16, startArrow='none'),
    'realization': dict(endArrow='block', endFill=0, endSize=16, startArrow='none'),
    'composition': dict(endArrow='none', startArrow='diamondThin', startFill=1, startSize=18),
    'aggregation': dict(endArrow='none', startArrow='diamondThin', startFill=0, startSize=18),
    'association': dict(endArrow='open', endSize=9, startArrow='none'),
    'dependency': dict(endArrow='open', endSize=9, startArrow='none'),
}
DASH = {'realization': '5 4', 'dependency': '4 3'}


def rel(d, kind, src, dst, color='muted', **kw):
    eid = d.edge(src, dst, kind=color, dashed=DASH.get(kind, False), width=1, hop=False, **kw)
    _restyle(d, 'edges', **MARKERS[kind])
    return eid


def mult(d, edge_id, key, rel_x, dx, dy, value):
    """A masked multiplicity (8px mono semibold, ink) as a child label of an edge. rel_x runs -1..1
    along the route; (dx, dy) is the label centre's offset from that point."""
    w = {'1': 12, '1..*': 28, '0..*': 28}.get(value, 8 * len(value) + 4)   # original mask widths
    d.text(0, 0, w, 12, value, role='arrow-label', bold=True, color='ink', align='center', mask=True,
           parent=edge_id, id=key)
    cell = d.layers['nodes'][-1]
    cell = cell.replace(' vertex="1"', ' vertex="1" connectable="0"', 1)
    cell = cell.replace(f'<mxGeometry x="0" y="0" width="{w}" height="12" as="geometry"/>',
                        f'<mxGeometry x="{rel_x:.4f}" width="{w}" height="12" relative="1" as="geometry">'
                        f'<mxPoint x="{dx - w / 2:g}" y="{dy - 6:g}" as="offset"/></mxGeometry>')
    d.layers['nodes'][-1] = cell


def end_marker(d, edge_id, key, at_end, w, h, dx, dy, shape, fill, stroke, extra=None):
    """A two-colour UML ending as a child shape of an edge. at_end picks the route end (x=1) or the
    start (x=-1); (dx, dy) is the shape's top-left offset from that end point."""
    d.shape(key, 0, 0, w, h, shape=shape, fill=fill, stroke=stroke, extra=extra)
    cell = d.layers['nodes'][-1]
    cell = cell.replace(' vertex="1" parent="1"', f' vertex="1" connectable="0" parent="{edge_id}"', 1)
    cell = cell.replace(f'<mxGeometry x="0" y="0" width="{w}" height="{h}" as="geometry"/>',
                        f'<mxGeometry x="{1 if at_end else -1}" width="{w}" height="{h}" relative="1" as="geometry">'
                        f'<mxPoint x="{dx:g}" y="{dy:g}" as="offset"/></mxGeometry>')
    d.layers['nodes'][-1] = cell


def uml_class(d, key, x, y, w, name, attrs=(), ops=(), stereotype=None, focal=False, abstract=False, light=True):
    """One class box. Compartments: name (40px), attributes, operations; empty ones are omitted."""
    comps = [c for c in (attrs, ops) if c]
    h = HDR + sum(ROW * len(c) + PAD for c in comps)
    if focal:
        fill, stroke, rule = 'accent@0.04', 'accent', 'accent@0.40'
    else:
        fill, stroke, rule = ('#ffffff' if light else 'paper-2'), 'ink', 'ink@0.22'
    cid = d.shape(key, x, y, w, h, fill=fill, stroke=stroke, rx=6,
                  extra={'container': '1', 'collapsible': '0'})
    if focal:
        # header band: one path with only the top corners rounded (no doubled tint at the seam)
        d.path(f'{key}-hdr', 0, 0, w, HDR, [('M', 0, HDR), ('L', 0, 6), ('A', 6, 6, 0, 0, 1, 6, 0), ('L', w - 6, 0),
                                           ('A', 6, 6, 0, 0, 1, w, 6), ('L', w, HDR), ('Z',)],
               fill='accent@0.10', stroke='none')
        _child(d, 'nodes', cid)
    if stereotype:
        d.text(0, 8, w, 10, f'«{stereotype}»', role='eyebrow', size=8, bold=False, color='accent' if focal else 'muted',
               align='center', parent=cid, id=f'{key}-st')
        ny = 22   # name baseline at y + 32
    else:
        ny = 13   # name baseline at y + 24
    d.text(0, ny, w, 14, name, role='node-name', size=12, bold=True, italic=abstract, color='ink', align='center',
           parent=cid, id=f'{key}-name')
    top = HDR
    for ci, comp in enumerate(comps):
        d.line(0, top, w, top, color=rule, width=1, id=f'{key}-rule{ci}', layer='nodes')
        _child(d, 'nodes', cid)
        for i, t in enumerate(comp):
            # member baseline at top + 20 + 20i (9px mono)
            d.text(16, top + 11 + ROW * i, w - 32, 12, t, role='sublabel', size=9, color='ink',
                   parent=cid, id=f'{key}-m{ci}-{i}')
        top += ROW * len(comp) + PAD
    return cid


def build(skin='light'):
    light = skin == 'light'
    d = Diagram('uml-class' + ('' if light else '-dark'), 980, 664 + OY, skin=skin, profile='default')
    d.title('Payments domain · class diagram', eyebrow='UML class · Diagram Design')

    pm = uml_class(d, 'paymentmethod', 420, 40 + OY, 360, 'PaymentMethod',
                   ops=['+ authorize(amount: Money): AuthResult', '+ capture(ref: String): void'],
                   stereotype='interface', focal=True, light=light)
    card = uml_class(d, 'card', 380, 240 + OY, 200, 'Card',
                     attrs=['- number: String', '- expiry: Date', '- cvv: String'], light=light)
    bank = uml_class(d, 'banktransfer', 660, 240 + OY, 200, 'BankTransfer',
                     attrs=['- iban: String', '- accountHolder: String'], light=light)
    svc = uml_class(d, 'paymentservice', 40, 60 + OY, 280, 'PaymentService',
                    ops=['+ charge(order: Order): Receipt'], light=light)
    order = uml_class(d, 'order', 60, 420 + OY, 200, 'Order',
                      attrs=['- id: String', '- placedAt: Date', '- total: Money'], light=light)
    line = uml_class(d, 'orderline', 380, 420 + OY, 200, 'OrderLine',
                     attrs=['- sku: String', '- qty: Int', '- price: Money'], light=light)
    cust = uml_class(d, 'customer', 660, 420 + OY, 200, 'Customer',
                     attrs=['- id: String', '- name: String', '- email: String'], light=light)

    # Relationships. The two realizations into the focal interface are its one accent group.
    rel(d, 'realization', card, pm, color='accent', exit=(0.5, 0), entry=(60 / 360, 1), id='real-card')
    _restyle(d, 'edges', endArrow='none')
    rel(d, 'realization', bank, pm, color='accent', exit=(0.5, 0), entry=(340 / 360, 1), id='real-bank')
    _restyle(d, 'edges', endArrow='none')
    rel(d, 'dependency', svc, pm, exit=(1, 0.5), entry=(0, 0.6), label='uses', label_offset=(0, -14), id='dep-uses')
    _restyle(d, 'edges', fontColor=d.skin.color('muted')[0])   # original label is muted, ddio default is soft
    rel(d, 'composition', order, line, exit=(1, 0.5), entry=(0, 0.5), id='comp-lines')
    _restyle(d, 'edges', startArrow='none')
    # Order -> Customer association, routed below OrderLine
    rel(d, 'association', order, cust, exit=(0.5, 1), entry=(0.5, 1),
        points=[(160, 580 + OY), (760, 580 + OY)], id='assoc-customer')

    # Two-colour endings (original markers): paper/ink realization triangles with the tip on the
    # interface's bottom edge, and the ink composition diamond starting at Order's right edge.
    for e in ('real-card', 'real-bank'):
        end_marker(d, f'{d.slug}-{e}', f'{e}-tri', True, 12, 16, -6, 0, 'triangle', 'paper', 'ink',
                   extra={'direction': 'north'})
    end_marker(d, f'{d.slug}-comp-lines', 'comp-lines-dia', False, 18, 10, 0, -5, 'rhombus', 'ink', 'none')

    # Multiplicities (masked, 10-12px off the box edge). Route lengths: composition 120, association 680.
    mult(d, f'{d.slug}-comp-lines', 'm-comp-1', -1 + 2 * 34 / 120, 0, 0, '1')
    mult(d, f'{d.slug}-comp-lines', 'm-comp-n', 1 - 2 * 20 / 120, 0, 0, '1..*')
    mult(d, f'{d.slug}-assoc-customer', 'm-assoc-n', -1 + 2 * 14 / 680, 18, 0, '0..*')
    mult(d, f'{d.slug}-assoc-customer', 'm-assoc-1', 1 - 2 * 14 / 680, 0, 0, '1')

    # Legend: the full six-relationship grammar, including the two not used above
    ly = 604 + OY
    d.line(40, ly, 940, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 200, 12, 'LEGEND · RELATIONSHIPS', role='eyebrow', size=8, bold=False, color='muted',
           id='legend-title')
    sy = 636 + OY
    items = [('inheritance', 'Inheritance', 'ink'), ('realization', 'Realization', 'ink'),
             ('composition', 'Composition · owns', 'ink'), ('aggregation', 'Aggregation · has', 'ink'),
             ('association', 'Association', 'muted'), ('dependency', 'Dependency · uses', 'muted')]
    for i, (kind, label, color) in enumerate(items):
        x = 40 + 148 * i
        rel(d, kind, None, None, color=color, src_point=(x, sy), dst_point=(x + 28, sy), id=f'legend-sw{i}')
        d.text(x + 36, sy - 8, 108, 16, label, role='node-name', size=8.5, bold=False, color='muted',
               id=f'legend-t{i}')
    return d


if __name__ == '__main__':
    run(build)
