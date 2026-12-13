"""Architecture: port of diagram-design assets/example-architecture.html."""
from _common import run
from ddio import Diagram

def ghost(d, cid, opacity):
    """Library gap: text() has no translucent text. Add textOpacity to the cell just written."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                layer[i] = cell.replace('fontColor=', f'textOpacity={opacity};fontColor=', 1)
                return cid
    raise KeyError(cid)

def build(skin='light'):
    slug = 'architecture' + ('-dark' if skin == 'dark' else '')
    d = Diagram(slug, 1000, 480, skin=skin, profile='default')
    d.title('Content site in production', eyebrow='Architecture · Diagram Design')
    oy = 0
    d.zone('content', 616, 128 + oy, 164, 272)
    # original centres the zone eyebrow inside the top edge (mask y = zone y + 4)
    d.text(672, 132 + oy, 52, 12, 'Content', role='eyebrow', color='soft', align='center', upper=True, mask=True)
    reader = d.node('reader', 40, 240 + oy, 128, 64, 'Reader', sub='Browser', kind='input', tag='EXT')
    cf = d.node('cloudflare', 220, 240 + oy, 144, 64, 'Cloudflare', sub='Pages · cache', kind='external', tag='EDGE')
    astro = d.node('astro', 416, 240 + oy, 160, 64, 'Astro Origin', sub='SSR + MDX', kind='focal', tag='ORIG')
    mdx = d.node('mdx', 628, 160 + oy, 144, 64, 'MDX Bundle', sub='src/content/*.mdx', kind='backend', tag='BUN')
    cms = d.node('cms', 628, 320 + oy, 144, 64, 'Content CMS', sub='assets · og images', kind='store', tag='CMS')
    d.edge(reader, cf, 'HTTPS', kind='link', exit=(1, 0.5), entry=(0, 0.5), label_offset=(0, -12))
    d.edge(cf, astro, 'SSR', kind='accent', width=1.4, label_offset=(0, -12))
    d.edge(astro, mdx, 'READ MDX', exit=(1, 0.3125), entry=(0.5, 1), points=[(700, 260 + oy)], label_pos=0.08, label_offset=(0, -14))
    d.edge(astro, cms, 'QUERY', exit=(1, 0.6875), entry=(0.5, 0), points=[(700, 284 + oy)], label_pos=-0.02, label_offset=(0, 14))
    d.edge(cf, reader, 'RESP', dashed='4 3', exit=(0, 0.75), entry=(1, 0.75), width=1, label_offset=(0, 12))
    # faint ghost step numerals, right-aligned, baseline near y=300 (x/y relative to the parent node)
    # ddio composites text opacity over paper (an off-palette hex), so draw the role colour and add
    # draw.io's textOpacity instead: the numeral stays translucent over the node fill, as in the original.
    ghost(d, d.text(80, 28, 56, 36, '01', size=32, bold=True, color='ink', align='right', parent=cf), 6)
    ghost(d, d.text(96, 28, 56, 36, '02', size=32, bold=True, color='accent', align='right', parent=astro), 10)
    d.legend([('focal', 'Focal / origin'), ('backend', 'Backend / bundle'), ('store', 'Store'),
              ('external', 'Cloud'), ('input', 'External'), ('arrow-link', 'HTTP request'),
              ('arrow-accent', 'Primary flow'), ('arrow-dashed', 'Return / async')], y=432)
    return d

if __name__ == '__main__':
    run(build)
