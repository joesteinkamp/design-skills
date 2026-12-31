"""Tree / traceable block decomposition: port of diagram-design assets/example-tree-block-decomposition.html.

A payment gateway root (coral, PAY-001) with three child blocks. Each block shows its stable dotted ID
in the type-tag chip, a noun-phrase name and one short flow-port sublabel. The full record (parent,
input, output, constraint, assumption, implementation path) is not drawn: it rides on the vertex as
draw.io custom properties (an <object> wrapper, Edit > Edit Data), the native equivalent of the
original's data-block-* attributes. The original ships no dark variant; the dark one follows the
tree-dark treatments. The 1000x320 viewBox is shifted down by OY for the on-canvas title.
"""
import re
from xml.sax.saxutils import quoteattr

from _common import run
from ddio import Diagram

OY = 80  # eyebrow + title above the original viewBox

BLOCKS = [  # (local id, x, y, kind, ID, name, port sublabel, record)
    ('pay-001', 420, 40, 'focal', 'PAY-001', 'Payment Gateway', 'request → settlement', {
        'data-block-output': 'Settled transaction record',
        'data-block-constraint': 'Every transaction reaches exactly one terminal state',
        'data-block-impl': 'src/payments/gateway/'}),
    ('pay-001-01', 200, 180, 'backend', 'PAY-001-01', 'Card Authorization', 'card → token', {
        'data-block-parent': 'PAY-001',
        'data-block-input': 'Raw card details from checkout',
        'data-block-output': 'Authorization token or decline',
        'data-block-constraint': 'Never persists a raw card number',
        'data-block-assumption': 'Runs behind the PCI-scoped boundary',
        'data-block-impl': 'src/payments/authorization/'}),
    ('pay-001-02', 420, 180, 'backend', 'PAY-001-02', 'Fraud Screening', 'token → score', {
        'data-block-parent': 'PAY-001',
        'data-block-input': 'Authorization token',
        'data-block-output': 'Risk score and hold/release decision',
        'data-block-constraint': 'Blocks release above the configured risk threshold',
        'data-block-impl': 'src/payments/fraud/'}),
    ('pay-001-03', 640, 180, 'backend', 'PAY-001-03', 'Settlement Ledger', 'release → ledger', {
        'data-block-parent': 'PAY-001',
        'data-block-input': 'Released authorization',
        'data-block-output': 'Settled transaction record',
        'data-block-constraint': 'Append-only, no ledger row is ever mutated after write',
        'data-block-impl': 'src/payments/ledger/'}),
]


def patch(d, cid, **keys):
    """Library gap: node() has no stroke width, tag size/colour/position or name/sublabel position
    overrides, and edge() always rounds bends. Patch style keys (and geometry width / y) after writing."""
    geo = {k[1:]: keys.pop(k) for k in ('_width', '_y') if k in keys}
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                head, rest = cell.split('style="', 1)
                style, tail = rest.split('"', 1)
                kv = dict(p.split('=', 1) if '=' in p else (p, None) for p in style.split(';') if p)
                kv.update(keys)
                style = ';'.join(k if v is None else f'{k}={v}' for k, v in kv.items()) + ';'
                for k, v in geo.items():
                    tail = re.sub(rf' {k}="[^"]*"', f' {k}="{v:g}"', tail, count=1)
                layer[i] = f'{head}style="{style}"{tail}'
                return cid
    raise KeyError(cid)


def attach_record(d, cid, record):
    """Library gap: ddio writes plain mxCells, so it cannot carry custom properties. Wrap the vertex in
    a draw.io <object> (the same shape draw.io writes after Edit Data): the label moves to the object,
    the record keys become properties, children and edges keep pointing at the same id.
    Call this last for a cell, because patch() looks for the bare <mxCell id=...> form."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            m = re.match(r'<mxCell id="([^"]*)" value="([^"]*)" (.*)$', cell, re.S)
            if m and m.group(1) == cid:
                props = ''.join(f' {k}={quoteattr(v)}' for k, v in record.items())
                layer[i] = (f'<object id="{cid}" label="{m.group(2)}"{props}>'
                            f'<mxCell {m.group(3)}</object>')
                return cid
    raise KeyError(cid)


def text_at(d, x, baseline, w, value, size, role='node-name', **kw):
    """Text whose baseline matches an SVG baseline (box centred ~0.35em above it)."""
    h = size + 4
    return d.text(x, baseline - 0.35 * size - h / 2, w, h, value, role=role, size=size, **kw)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('tree-block-decomposition' + ('-dark' if dark else ''), 1000, 320 + OY, skin=skin, profile='default')
    d.title('Payment gateway block decomposition', eyebrow='Semantic pattern · Traceable block decomposition')

    # tier tags in the left margin (8px mono, muted)
    for i, (label, by) in enumerate([('TIER 0 · ROOT', 70), ('TIER 1', 210)]):
        text_at(d, 40, by + OY, 96, label, 8, role='eyebrow', color='muted', id=f'tier{i}')

    # blocks: 160x52, ID chip at (8, 6), name baseline box + 30, flow-port sublabel baseline box + 46
    for lid, x, y, kind, bid, name, port, record in BLOCKS:
        focal = kind == 'focal'
        fill = None if focal else ('ink@0.04' if dark else '#ffffff')
        cid = d.node(lid, x, y + OY, 160, 52, name, sub=port, kind=kind, tag=bid,
                     fill=fill, stroke=None if focal else 'ink')
        patch(d, cid, spacingTop='14')
        patch(d, f'{cid}-sub1', _y=35)
        patch(d, f'{cid}-tag', strokeWidth='0.8', strokeOpacity='50' if focal else '40',
              _width=46 if focal else 62)
        attach_record(d, cid, {'data-block-id': bid, 'data-block-name': name, **record})

    # parent -> child: drop -> bus -> drop, no arrowheads, square bends, one edge per pair.
    # The root exit floats so all three share its bottom-centre trunk; each child enters top centre.
    root = f'{d.slug}-pay-001'
    for lid, x, *_ in BLOCKS[1:]:
        cx = x + 80
        eid = d.edge(root, f'{d.slug}-{lid}', entry=(0.5, 0), points=[(500, 130 + OY), (cx, 130 + OY)],
                     arrow=False, width=1, hop=False, kind='muted', id=f'e-pay-001-{lid}')
        patch(d, eid, rounded='0')
    return d


if __name__ == '__main__':
    run(build)
