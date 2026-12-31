"""Architecture delta: port of diagram-design assets/example-architecture-delta.html.

Two synchronized topology snapshots (Before, After) with a change ledger between them.
Both panels share one local 336x480 grid at 4px pitch; component and path coordinates are
written in panel-local units exactly as in the original and offset by the panel origin.
"""
from _common import run
from ddio import Diagram

OY = 80                       # canvas offset for the on-canvas eyebrow + title
BEFORE = (24, 96 + OY)        # panel origins (page coordinates)
AFTER = (840, 96 + OY)
CARD = (96, 0, 144, 64)

# Status treatments: marker glyph, dash pattern on the outline (None = solid)
DASH = {'unchanged': None, 'changed': None, 'added': None, 'removed': '4 4', 'moved': '1 4'}
MARK = {'unchanged': '=', 'changed': '~', 'added': '+', 'removed': '−', 'moved': '↔'}
REWIRED = '8 3 2 3'


def child_rect(d, parent, name, x, y, w, h, fill=None, stroke=None, width=1, rx=0):
    """A decoration (inset rule, inner border) as a child of a node so it moves with the box.
    ddio.shape() has no parent argument, so this writes the child cell with the library's own
    paint helpers."""
    cid = f'{parent}-{name}'
    d._ids.add(cid)
    st = {'rounded': '1' if rx else '0', 'arcSize': str(rx * 2), 'absoluteArcSize': '1',
          'strokeWidth': f'{width:g}', 'connectable': '0'}
    d._paint(st, 'fillColor', fill)
    d._paint(st, 'strokeColor', stroke)
    d._vertex(cid, '', st, x, y, w, h, parent=parent)
    return cid


def restyle(d, cid, **keys):
    """Adjust style keys on a cell the library already wrote (node() fixes the name inset at 8px
    and centres it vertically; the original card puts it 12px in, on a 36px baseline)."""
    import re
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}" '):
                for k, v in keys.items():
                    cell = re.sub(rf'(?<=[";]){k}=[^;"]*', f'{k}={v}', cell)
                layer[i] = cell
                return cid
    raise KeyError(cid)


def build(skin='light'):
    d = Diagram('architecture-delta' + ('-dark' if skin == 'dark' else ''), 1200, 680 + OY, skin=skin, profile='default')
    d.title('Order fulfilment, before and after', eyebrow='Architecture delta · Diagram Design', x=24, y=20)

    def T(x, base, w, value, size=12, color='muted', role='node-name', bold=False, align='left', id=None, mask=False):
        """Text placed by its SVG baseline (page coordinates)."""
        return d.text(x, base - size, w, size + 4, value, role=role, size=size, bold=bold, color=color,
                      align=align, id=id, mask=mask)

    # -- panel headers and dividers -------------------------------------------------------
    for x, head, sub, key in ((24, 'Before', 'Synchronous dispatch · v1', 'before'),
                              (424, 'Changes', 'Four components · three relationships', 'changes'),
                              (840, 'After', 'Queued fulfilment · v2', 'after')):
        T(x, 28 + OY, 320, head, size=14, color='ink', bold=True, id=f'head-{key}')
        T(x, 52 + OY, 320, sub, size=10, id=f'headsub-{key}')
    d.line(392, 8 + OY, 392, 576 + OY, color='rule', id='div-1')
    d.line(808, 8 + OY, 808, 576 + OY, color='rule', id='div-2')

    # -- snapshots --------------------------------------------------------------------------
    ids = {}
    def component(snap, origin, oid, x, y, name, sub, status):
        ox, oy = origin
        changed = status == 'changed'
        cid = d.node(f'{snap}-{oid}', ox + x, oy + y, CARD[2], CARD[3], name,
                     kind='focal' if changed else 'backend', stroke='accent' if changed else 'muted',
                     dashed=DASH[status], align='left')
        restyle(d, cid, spacingTop=22, spacingLeft=12, strokeWidth=1.2)
        ids[(snap, oid)] = cid
        d.text(12, 7.5, 128, 11, f'{MARK[status]} {oid} · {status.upper()}', role='eyebrow', size=7.5,
               color='muted', parent=cid, id=f'{cid}-status')
        d.text(12, 43, 128, 13, sub, role='sublabel', size=9, color='muted', parent=cid, id=f'{cid}-sub')
        if changed:   # inset rule on the left edge
            child_rect(d, cid, 'inset', -0.5, 12, 3, 40, fill='accent')
        if status == 'added':   # inner border = "plus a frame" marker
            child_rect(d, cid, 'inner', 4, 4, 136, 56, stroke='muted', width=0.8, rx=4)
        return cid

    def rel(snap, origin, rid, src, dst, local_pts=(), dashed=False, width=1.2):
        ox, oy = origin
        pts = [(ox + px, oy + py) for px, py in local_pts]
        return d.edge(ids[(snap, src)], ids[(snap, dst)], points=pts,
                      exit=(0.5, 1), entry=(0.5, 0), dashed=dashed, width=width, hop=False, id=f'{snap}-{rid}')

    def rel_label(origin, x, y, w, value, right=False, key=None):
        ox, oy = origin   # mask rect at local (x, y, w, 16); text inset 4px like the original
        d.text(ox + x, oy + y, w, 16, value, role='arrow-label', size=8, color='muted',
               align='right' if right else 'left', mask=True, id=key)

    def note(origin, x, lines, key):
        ox, oy = origin
        for i, t in enumerate(lines):
            T(ox + x, oy + 332 + 20 * i, 128, t, size=12, id=f'{key}-{i}')

    # Before
    B = BEFORE
    for oid, x, y, name, sub, st in (('storefront', 96, 0, 'Storefront', 'web:v1', 'unchanged'),
                                     ('api', 96, 96, 'Orders API', '/orders · v1', 'changed'),
                                     ('legacy', 96, 192, 'Legacy dispatcher', 'dispatcher:v1', 'removed'),
                                     ('worker', 8, 304, 'Fulfilment worker', 'fulfilment:v1', 'moved'),
                                     ('db', 96, 416, 'Orders database', 'PostgreSQL', 'unchanged')):
        component('before', B, oid, x, y, name, sub, st)
    rel('before', B, 'r1', 'storefront', 'api')
    rel('before', B, 'r2', 'api', 'legacy', dashed=REWIRED)
    rel('before', B, 'r3', 'legacy', 'worker', [(168, 280), (80, 280)], dashed='4 4')
    rel('before', B, 'r5', 'worker', 'db', [(80, 392), (168, 392)])
    rel_label(B, 176, 72, 92, 'r1 · HTTPS', key='before-r1-label')
    rel_label(B, 176, 168, 92, 'r2 · REWIRED', key='before-r2-label')
    rel_label(B, 176, 260, 92, 'r3 · REMOVED', key='before-r3-label')
    rel_label(B, 176, 396, 68, 'r5 · SQL', key='before-r5-label')
    note(B, 192, ['Same worker,', 'moves right →'], 'before-note')

    # After: Before coordinates copied, only the worker moves (MOVED entry 04)
    A = AFTER
    for oid, x, y, name, sub, st in (('storefront', 96, 0, 'Storefront', 'web:v1', 'unchanged'),
                                     ('api', 96, 96, 'Orders API', '/orders · v2', 'changed'),
                                     ('queue', 96, 192, 'Order queue', 'durable · at-least-once', 'added'),
                                     ('worker', 184, 304, 'Fulfilment worker', 'fulfilment:v1', 'moved'),
                                     ('db', 96, 416, 'Orders database', 'PostgreSQL', 'unchanged')):
        component('after', A, oid, x, y, name, sub, st)
    rel('after', A, 'r1', 'storefront', 'api')
    rel('after', A, 'r2', 'api', 'queue', dashed=REWIRED)
    rel('after', A, 'r4', 'queue', 'worker', [(168, 280), (256, 280)], width=2)
    rel('after', A, 'r5', 'worker', 'db', [(256, 392), (168, 392)])
    rel_label(A, 176, 72, 92, 'r1 · HTTPS', key='after-r1-label')
    rel_label(A, 176, 168, 92, 'r2 · REWIRED', key='after-r2-label')
    rel_label(A, 68, 260, 92, 'r4 · ADDED', right=True, key='after-r4-label')
    rel_label(A, 92, 396, 68, 'r5 · SQL', right=True, key='after-r5-label')
    note(A, 16, ['Same worker,', 'new placement.'], 'after-note')

    # -- change ledger ----------------------------------------------------------------------
    ledger = [('CHANGED', 'api', 'Orders API v1 → v2'),
              ('REMOVED', 'legacy', 'Retire legacy dispatcher'),
              ('ADDED', 'queue', 'Introduce durable order queue'),
              ('MOVED', 'worker', 'Fulfilment worker: left → right'),
              ('REWIRED', 'r2', 'Orders API: dispatcher → queue'),
              ('REMOVED', 'r3', 'Dispatcher → worker'),
              ('ADDED', 'r4', 'Queue → worker')]
    for i, (change, target, desc) in enumerate(ledger):
        y0 = 108 + 60 * i + OY
        T(424, y0 + 2, 28, f'{i + 1:02d}', size=9, role='sublabel', id=f'ledger-{i + 1}-n')
        T(456, y0, 320, f'{change} · {target}', size=8, role='arrow-label', id=f'ledger-{i + 1}-change')
        T(456, y0 + 23, 320, desc, size=12, color='ink', id=f'ledger-{i + 1}-desc')
        if i < len(ledger) - 1:
            d.line(456, y0 + 40, 776, y0 + 40, color='rule', width=0.8, id=f'ledger-{i + 1}-rule')
    T(424, 544 + OY, 200, 'PRESERVED', size=8, role='eyebrow', id='preserved-h')
    T(424, 564 + OY, 320, 'Storefront · database · r1 · r5', size=11, id='preserved')

    # -- legend -----------------------------------------------------------------------------
    ly = 624 + OY
    d.line(24, 608 + OY, 1176, 608 + OY, color='rule', id='legend-rule', layer='top')
    items = [(24, 'unchanged', '= Unchanged'), (220, 'added', '+ Added'), (416, 'removed', '− Removed'),
             (612, 'changed', '~ Changed'), (808, 'moved', '↔ Moved')]
    for x, st, label in items:
        d.shape(f'legend-{st}', x, ly, 20, 16, fill='none', stroke='muted', dashed=DASH[st], rx=3, layer='top')
        if st == 'added':
            d.shape('legend-added-inner', x + 4, ly + 4, 12, 8, fill='none', stroke='muted', stroke_width=0.8, rx=1, layer='top')
        if st == 'changed':
            d.line(x + 1, ly + 4, x + 1, ly + 12, color='muted', width=3, id='legend-changed-rule', layer='top')
        T(x + 32, 636 + OY, 140, label, size=11, id=f'legend-{st}-t')
    d.line(1004, 632 + OY, 1024, 632 + OY, color='muted', width=1.2, dashed=REWIRED, arrow=True, id='legend-rewired', layer='top')
    T(1036, 636 + OY, 140, '⇢ Rewired', size=11, id='legend-rewired-t')
    T(24, 660 + OY, 600, 'IDs persist across snapshots. Dashed and dotted strokes encode change, not protocol.', size=9,
      id='foot-note')
    T(776, 660 + OY, 400, '6 components · 5 relationships · 7 changes', size=9, role='sublabel', align='right', id='foot-count')
    return d


if __name__ == '__main__':
    run(build)
