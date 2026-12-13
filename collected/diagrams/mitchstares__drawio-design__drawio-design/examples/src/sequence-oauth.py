"""Sequence (special): port of diagram-design assets/example-sequence-oauth.html.

Bearer call with an ALT fragment: [token valid] 200, or [else · 401] refresh via Auth and retry.
"""
from _common import run
from ddio import Diagram

OY = 80  # title / eyebrow band above the original 960x720 viewBox


def restyle(d, cid, **keys):
    """Patch style keys on an edge the library already wrote (message label colour, open arrowhead).
    The frozen edge() API has no label colour or open-marker option."""
    edges = d.layers['edges']
    for i, cell in enumerate(edges):
        if f'id="{cid}"' in cell:
            head, rest = cell.split('style="', 1)
            style, tail = rest.split('"', 1)
            kv = dict(p.split('=', 1) if '=' in p else (p, None) for p in style.split(';') if p)
            kv.update(keys)
            style = ';'.join(k if v is None else f'{k}={v}' for k, v in kv.items()) + ';'
            edges[i] = f'{head}style="{style}"{tail}'
            return
    raise KeyError(cid)


def text_at(d, x, baseline, w, value, size, role='sublabel', color='muted', align='left', **kw):
    """Place text so its baseline matches an SVG baseline (box centred ~0.35em above it)."""
    h = 12
    return d.text(x, baseline - 0.35 * size - h / 2, w, h, value, role=role, color=color, align=align, size=size, **kw)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('sequence-oauth' + ('-dark' if dark else ''), 960, 720 + OY, skin=skin, profile='default')
    d.title('Bearer call with refresh', eyebrow='Sequence · Diagram Design · Special')

    # Actors (drawn on the node layer, so above lifelines and messages)
    actors = [('client', 88, 'Client', 'SPA · SDK', 'input', 'APP'),
              ('api', 408, 'Resource API', 'Bearer gate', 'focal', 'API'),
              ('auth', 728, 'Auth', 'token · refresh', 'backend', 'AUTH')]
    for i, x, name, sub, kind, tag in actors:
        d.node(i, x, 72 + OY, 144, 56, name, sub=sub, kind=kind, tag=tag)

    # Lifelines: Client 160 · API 480 · Auth 800
    for i, cx in (('client', 160), ('api', 480), ('auth', 800)):
        d.line(cx, 128 + OY, cx, 624 + OY, color='ink@0.22', dashed='3 3', id=f'life-{i}')

    # ALT combined fragment spanning all three lifelines
    d.shape('alt-frame', 88, 208 + OY, 752, 360, fill='ink@0.04' if dark else 'ink@0.02', stroke='ink@0.22', rx=4,
            layer='zones')
    d.shape('alt-tab', 88, 208 + OY, 40, 16, fill='paper', stroke='ink@0.22', rx=2, value='ALT', role='eyebrow',
            color='muted', extra={'fontSize': '8'}, layer='zones')
    text_at(d, 100, 244 + OY, 120, '[token valid]', 8, role='arrow-label', id='guard-1')
    d.line(96, 312 + OY, 832, 312 + OY, color='ink@0.20', dashed='4 3', id='alt-divider')
    text_at(d, 100, 336 + OY, 120, '[else · 401]', 8, role='arrow-label', id='guard-2')

    # Activation bars
    for i, (cx, top, h) in enumerate([(480, 180, 104), (160, 360, 200), (800, 400, 64), (480, 496, 64)]):
        d.shape(f'act-{i + 1}', cx - 4, top + OY, 8, h, fill='ink@0.06', stroke='muted', stroke_width=0.8)

    # Messages: (id, x1, x2, y, label, label centre x, kind, dashed, width, open arrowhead)
    msgs = [('m1', 160, 476, 176, 'GET /resource + bearer', 312, 'link', False, 1.2, False),
            ('m2', 476, 168, 272, '200 · body', 300, 'accent', False, 1.4, False),
            ('m3', 476, 168, 368, '401', 300, 'default', True, 1.2, False),
            ('m4', 164, 796, 416, 'POST /token · refresh', 472, 'link', False, 1.2, False),
            ('m5', 796, 168, 456, '200 · new access', 472, 'default', True, 1.2, False),
            ('m6', 164, 476, 504, 'GET /resource · retry', 304, 'link', False, 1.2, False),
            ('m7', 476, 168, 544, '200 · body', 300, 'default', True, 1.2, False),
            ('m8', 164, 796, 600, 'audit · async', 472, 'default', True, 1.2, True)]
    for mid, x1, x2, y, label, lcx, kind, dashed, width, open_head in msgs:
        cid = d.edge(None, None, label, src_point=(x1, y + OY), dst_point=(x2, y + OY), kind=kind, dashed=dashed,
                     width=width, hop=False, label_offset=(lcx - (x1 + x2) / 2, -10), id=mid)
        role = {'default': 'muted'}.get(kind, kind)
        keys = {'fontColor': d._font_color(role)}
        if open_head:
            keys.update({'endArrow': 'open', 'endFill': '0'})
        restyle(d, cid, **keys)

    # Legend (hand-built: fragment swatch and open arrowhead are not library swatches)
    ly = 648 + OY
    d.line(56, ly, 904, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    text_at(d, 56, 664 + OY, 60, 'LEGEND', 8, role='eyebrow', id='legend-title')
    f, s, _ = d.skin.treatment('focal')
    d.shape('legend-focal', 56, 680 + OY, 16, 12, fill=f, stroke=s, rx=2, layer='top')
    legend_text = dict(role='node-name', bold=False)
    text_at(d, 76, 688 + OY, 100, 'Focal / success', 8.5, id='legend-t1', **legend_text)
    d.shape('legend-frag', 200, 676 + OY, 28, 16, fill='ink@0.04' if dark else 'ink@0.02', stroke='ink@0.22', rx=2,
            value='ALT', role='eyebrow', color='muted', extra={'fontSize': '7'}, layer='top')
    text_at(d, 236, 688 + OY, 64, 'Fragment', 8.5, id='legend-t2', **legend_text)
    samples = [(320, 'link', False, 1.2, False, 'HTTP call'), (448, 'default', True, 1.2, False, 'Return'),
               (560, 'default', True, 1.2, True, 'Async open'), (696, 'accent', False, 1.4, False, 'Headline')]
    for i, (x, kind, dashed, width, open_head, label) in enumerate(samples):
        cid = d.edge(None, None, src_point=(x, 684 + OY), dst_point=(x + 28, 684 + OY), kind=kind, dashed=dashed,
                     width=width, hop=False, id=f'legend-sw{i + 3}')
        if open_head:
            restyle(d, cid, endArrow='open', endFill='0')
        text_at(d, x + 36, 688 + OY, 80, label, 8.5, id=f'legend-t{i + 3}', **legend_text)
    return d


if __name__ == '__main__':
    run(build)
