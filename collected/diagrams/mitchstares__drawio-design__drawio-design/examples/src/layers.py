"""Layers: port of diagram-design assets/example-layers.html (and -dark)."""
from _common import run
from ddio import Diagram

# (index, name, note, light fill, dark fill)
LAYERS = [
    ('L5', 'UI surface', 'chat, editor, canvas', '#ffffff', 'paper-2'),        # top layer lifted
    ('L4', 'Agent harness', 'tools, memory, loop', None, None),                 # focal
    ('L3', 'Prompt layer', 'system, few-shot, caching', 'paper', 'paper'),
    ('L2', 'SDK / client', 'auth, retries, streaming', 'paper-2', 'ink-strong@0.55'),
    ('L1', 'Model weights', 'opus, sonnet, haiku', 'paper-2', 'ink-strong@0.55'),
]
FOCAL = 'L4'


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('layers' + ('-dark' if dark else ''), 1000, 580, skin=skin, profile='default')
    d.title('AI app stack · Where the work actually happens', eyebrow='Layer stack · Diagram Design')
    oy = 80
    x0, w, h, top = 120, 840, 64, 80 + oy

    # Bands: one vertex per layer; its labels are children, so a dragged band carries them.
    for i, (idx, name, note, lf, df) in enumerate(LAYERS):
        y = top + h * i
        focal = idx == FOCAL
        if focal:
            band = d.shape(f'band-{idx.lower()}', x0, y, w, h, fill='accent@0.12' if dark else 'accent@0.08',
                           stroke='accent')
        else:
            band = d.shape(f'band-{idx.lower()}', x0, y, w, h, fill=df if dark else lf, stroke='none')
        c = 'accent' if focal else 'muted'
        d.text(20, 0, 40, h, idx, role='eyebrow', color=c, bold=True if focal else None, parent=band,
               id=f'{idx.lower()}-idx')
        d.text(140, 0, 320, h, name, role='node-name', size=16, color='ink', parent=band, id=f'{idx.lower()}-name')
        d.text(520, 0, 300, h, note, role='sublabel', size=10, color=c, align='right', parent=band,
               id=f'{idx.lower()}-note')

    # Hairline dividers (rule) on top of the band fills. The L5/L4 seam is covered by the focal
    # stroke and L4 has no divider of its own, as in the original.
    for yy in (top, top + 3 * h, top + 4 * h, top + 5 * h):
        d.line(x0, yy, x0 + w, yy, color='rule', id=f'rule-{yy}', layer='top')

    # Direction column on the left margin: eyebrow, hairline spine, small up-arrow head.
    d.text(60, 60 + oy - 8, 100, 12, 'ABSTRACTION', role='eyebrow', color='muted', id='dir-top')
    d.line(80, top, 80, top + 5 * h, color='ink@0.30', id='dir-spine')
    d.shape('dir-head', 76, 72 + oy, 8, 8, shape='triangle', fill='muted', stroke='none', extra={'direction': 'north'})
    d.text(60, 416 + oy - 8, 100, 12, 'SILICON', role='eyebrow', color='muted', id='dir-bottom')

    # Caption
    d.text(120, 456 + oy - 9, 112, 12, 'FOCAL LAYER', role='eyebrow', color='muted', id='cap-eyebrow')
    d.text(240, 456 + oy - 9, 720, 12,
           'The harness is where most product differentiation actually lives — tools, memory, and the loop '
           'that stitches model calls into useful work.',
           role='node-name', size=8.5, bold=False, italic=True, color='muted', id='cap-text')
    return d


if __name__ == '__main__':
    run(build)
