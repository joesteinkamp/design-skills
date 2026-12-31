"""Exploded axonometric (AI agent stack): port of diagram-design assets/example-exploded-ai-stack.html.

Five slabs: a secrets vault with a dial, tools with sockets and plugs, skills (focal) as six
small playbook cards, the agent harness with the model chip and its traces, and the chat or
terminal interface on top. Kit in exploded.py.
"""
import importlib.util
import sys
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('exploded_kit', Path(__file__).with_name('exploded.py'))
ex = sys.modules['exploded_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)
Rect, Part, Figure = ex.Rect, ex.Part, ex.Figure

AI = 160
SOCKETS = [(x, y) for y in (40, 80, 120) for x in (40, 80, 120)]
PLUGS = {(40, 40), (120, 40), (80, 80), (40, 120)}
CARDS = [(x, y) for y in (14, 86) for x in (14, 62, 110)]


def vault(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
    dial = Rect(cx - 18, cy - 18, cx + 18, cy + 18, 18)
    kit.stroke(kit.outline(r.inset(12), z), sk['inner'], 0.8)
    kit.mini(dial, z, z + 5, sk['shade'], sk['sil'], sk['inner'])
    kit.stroke(kit.outline(dial.inset(6), z + 5), sk['inner'], 0.8)
    kit.fill(kit.outline(Rect(cx - 4, cy - 4, cx + 4, cy + 4, 4), z + 5), sk['chip_top'])


def tools(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    for x, y in SOCKETS:
        o = kit.outline(Rect(r.x0 + x - 11, r.y0 + y - 11, r.x0 + x + 11, r.y0 + y + 11, 11), z)
        kit.fill(o, sk['well'])
        kit.stroke(o, sk['inner'], 0.6)
    for x, y in sorted(PLUGS, key=lambda c: (c[0] + c[1], c[0])):
        plug = Rect(r.x0 + x - 7, r.y0 + y - 7, r.x0 + x + 7, r.y0 + y + 7, 7)
        kit.mini(plug, z, z + 10, sk['shade'], sk['sil'], sk['inner'], sk['chip_top'])


def skills(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    for x, y in CARDS:
        card = Rect(r.x0 + x, r.y0 + y, r.x0 + x + 36, r.y0 + y + 60, 3)
        kit.mini(card, z, z + 5, sk['shade'], sk['sil'], sk['inner'])
        for i, w in enumerate((22, 26, 18, 24)):
            ly = card.y0 + 10 + i * 11
            kit.fill(kit.outline(Rect(card.x0 + 6, ly, card.x0 + 6 + w, ly + 3, 0), z + 5),
                     'accent' if i == 0 else sk['line_dim'])


def harness(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
    chip = Rect(cx - 30, cy - 30, cx + 30, cy + 30, 4)
    kit.stroke(kit.outline(chip.inset(-10, 8), z), sk['inner'], 0.8)
    for k in range(-24, 25, 12):
        for a, b in (((cx + k, r.y0 + 12), (cx + k, cy - 40)), ((cx + k, cy + 40), (cx + k, r.y1 - 12)),
                     ((r.x0 + 12, cy + k), (cx - 40, cy + k)), ((cx + 40, cy + k), (r.x1 - 12, cy + k))):
            kit.seg(kit.iso(a[0], a[1], z), kit.iso(b[0], b[1], z), sk['inner'], 0.6)
    kit.chip(chip, z, z + 6)
    kit.stroke(kit.outline(chip.inset(10), z + 6), sk['lens_ring'], 0.8)


def interface(kit, p, z, focal):
    sk = kit.sk
    screen = p.rect.inset(8)
    kit.fill(kit.outline(screen, z), sk['screen'])
    x0, y0 = screen.x0 + 12, screen.y0 + 14
    for i, w in enumerate((60, 84, 44, 72, 0)):
        ly = y0 + i * 18
        kit.fill(kit.outline(Rect(x0, ly, x0 + 6, ly + 4, 0), z), sk['glyph'])
        if w:
            kit.fill(kit.outline(Rect(x0 + 12, ly, x0 + 12 + w, ly + 4, 0), z), sk['glyph_dim'])
        else:   # the cursor block
            kit.fill(kit.outline(Rect(x0 + 12, ly - 2, x0 + 18, ly + 6, 0), z), sk['glyph'])


def figure() -> Figure:
    slab = Rect(0, 0, AI, AI, 10)
    return Figure(
        slug='exploded-ai-stack', title='AI agent stack · What sits under the prompt',
        parts=[Part('vault', 'Secrets vault', 'scoped service token', Rect(16, 16, AI - 16, AI - 16, 8), t=24, detail=vault, over=True),
               Part('tools', 'Tools', 'clis, apis, mcp, scripts', slab, t=14, detail=tools, over=True),
               Part('skills', 'Skills', 'markdown playbooks', slab, t=12, detail=skills, over=True),
               Part('harness', 'Agent harness', 'claude code, codex', slab, t=16, detail=harness, over=True),
               Part('interface', 'Interface', 'chat or terminal', slab, t=10, detail=interface, over=True)],
        focus='skills', gap_k=0.75,
        caption=('FOCAL LAYER', 'Skills are plain files the agent reads before it acts. Swap the harness or the model and they still work.'))


def build(skin='light'):
    return ex.draw(figure(), skin)


if __name__ == '__main__':
    run(build)
