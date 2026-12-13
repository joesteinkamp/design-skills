"""Sequence: port of diagram-design assets/example-sequence.html."""
from _common import run
from ddio import Diagram, snap, text_width

def build(skin='light'):
    d = Diagram('sequence' + ('-dark' if skin == 'dark' else ''), 1000, 664, skin=skin, profile='default')
    d.title('Article request, cold cache', eyebrow='Sequence · Diagram Design')
    oy = 80
    actors = [(56, 144, 'reader', 'Reader', 'Browser', 'input', 'EXT'), (280, 144, 'cf', 'Cloudflare', 'Pages · cache', 'external', 'EDGE'),
              (504, 160, 'astro', 'Astro Origin', 'SSR + MDX', 'focal', 'ORIG'), (728, 144, 'an', 'Analytics', 'Beacon · async', 'optional', 'ASY')]
    xs = {}
    for x, w, i, name, sub, kind, tag in actors:
        d.node(i, x, 72 + oy, w, 56, name, sub=sub, kind=kind, tag=tag)
        xs[i] = x + w // 2
        d.line(xs[i], 128 + oy, xs[i], 488 + oy, color='ink@0.22', dashed='3 3', id=f'life-{i}')
    d.shape('act-cf', 348, 180 + oy, 8, 232, fill='ink@0.06', stroke='muted', stroke_width=0.8)
    d.shape('act-astro', 580, 236 + oy, 8, 120, fill='ink@0.06', stroke='muted', stroke_width=0.8)
    m = lambda x1, y, x2, label, **k: d.edge(None, None, label, src_point=(x1, y + oy), dst_point=(x2, y + oy), hop=False, label_offset=(0, -12), **k)
    def recolor(role):  # library gap: edge() has no label_color; the label takes the message's stroke colour
        soft = d._font_color('soft' if 'soft' in d.skin.roles else 'muted')
        d.layers['edges'][-1] = d.layers['edges'][-1].replace('fontColor=' + soft, 'fontColor=' + d._font_color(role))
    m(128, 176, 352, 'GET /articles/slug', kind='link')  # a call ends on the lifeline centre; the bar opens 4px below
    recolor('link')
    m(352, 232, 580, 'cache miss · origin')
    d.edge(None, None, 'render MDX', src_point=(588, 284 + oy), dst_point=(588, 316 + oy), points=[(624, 284 + oy), (624, 316 + oy)],
           hop=False, label_pos=0, label_offset=(48, 0))
    m(580, 352, 356, '200 · HTML + max-age', dashed=True)
    m(348, 408, 128, '200 · edge-cached', kind='accent', width=1.4)
    recolor('accent')
    m(128, 464, 800, 'pageview beacon', dashed=True, label_pos=0.69)  # label centred at x=696, between Astro and Analytics
    # Legend in the original order. legend() has no activation swatch, so the row after the
    # first item is built by hand with the same metrics legend() uses internally.
    ly, lx, gap = 616, 56, 24
    d.legend([('focal', 'Focal actor')], y=ly, x=lx, gap=gap)
    ls = d.skin.sizes['sublabel']
    lw = snap(text_width('LEGEND', d.skin.sizes['eyebrow'], mono=True, tracking_em=0.14) + 4)
    cx = lx + lw + gap + 20 + snap(text_width('Focal actor', ls) + 4) + gap
    d.shape('legend-act', cx, ly, 4, 16, fill='ink@0.06', stroke='muted', stroke_width=0.8, layer='top')
    tw = snap(text_width('Activation', ls) + 4)
    d.text(cx + 12, ly, tw, 16, 'Activation', role='node-name', size=ls, bold=False, color='muted', id='legend-t-act')
    cx += 12 + tw + gap
    for i, (kind, dashed, w, label) in enumerate([('link', False, 1.2, 'HTTP request'), ('default', True, 1.2, 'Return / async'),
                                                  ('accent', False, 1.4, 'Primary response')], start=1):
        d.edge(None, None, src_point=(cx, ly + 8), dst_point=(cx + 24, ly + 8), kind=kind, dashed=dashed, width=w,
               hop=False, id=f'legend-sw{i}')
        tw = snap(text_width(label, ls) + 4)
        d.text(cx + 32, ly, tw, 16, label, role='node-name', size=ls, bold=False, color='muted', id=f'legend-t{i}')
        cx += 32 + tw + gap
    return d

if __name__ == '__main__':
    run(build)
