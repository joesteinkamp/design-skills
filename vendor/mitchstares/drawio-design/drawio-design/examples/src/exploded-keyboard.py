"""Exploded axonometric (keyboard): port of diagram-design assets/example-exploded-keyboard.html.

A case tray (container), the PCB with a hot-swap socket per key, the steel plate with a cutout
per key, a switch per key (focal), and the keycaps. Switches and keycaps are grid parts: the
part box is the envelope of the grid, and one small prism is painted per key, back to front.
Kit in exploded.py.
"""
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('exploded_kit', Path(__file__).with_name('exploded.py'))
ex = sys.modules['exploded_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)
Rect, Part, Figure = ex.Rect, ex.Part, ex.Figure

U, KPAD = 16, 10  # key unit and the case margin around the key field
KEY_ROWS = ([1] * 13, [1.5] + [1] * 10 + [1.5], [1.75] + [1] * 9 + [2.25],
            [2.25] + [1] * 8 + [2.75], [1.5, 1.5, 7, 1.5, 1.5])
KW, KD = 13 * U + 2 * KPAD, 5 * U + 2 * KPAD


@dataclass
class Key:
    rect: Rect
    mod: bool

    def center(self):
        return (self.rect.x0 + self.rect.x1) / 2, (self.rect.y0 + self.rect.y1) / 2


def key_layout():
    keys = []
    for row, widths in enumerate(KEY_ROWS):
        x = 0.0
        for w in widths:
            keys.append(Key(Rect(KPAD + x * U + 1, KPAD + row * U + 1, KPAD + (x + w) * U - 1, KPAD + (row + 1) * U - 1, 2),
                            mod=w != 1 or (row == 0 and x == 0)))
            x += w
    return keys


KEYS = key_layout()


def plate(kit, p, z, focal):
    inner = kit.styles(focal)[2]
    for k in KEYS:
        cx, cy = k.center()
        o = kit.outline(Rect(cx - 7, cy - 7, cx + 7, cy + 7, 1), z)
        kit.fill(o, kit.sk['cavity'])
        kit.stroke(o, inner, 0.5)


def pcb(kit, p, z, focal):
    for k in KEYS:
        cx, cy = k.center()
        kit.fill(kit.outline(Rect(cx - 3, cy - 3, cx + 3, cy + 3, 3), z), kit.sk['chip_top'])
    for ax, ay, bx, by, h in ((64, 76, 92, 90, 2), (128, 78, 144, 88, 1.5), (104, 6, 124, 14, 4)):
        kit.chip(Rect(ax, ay, bx, by, 1), z, z + h)


def key_grid(kit, p, focal):
    """Keycaps or switches: one small solid per key, back to front."""
    tones, stroke, inner = kit.styles(focal)
    z0, z1 = p.z, p.z + p.t
    for k in sorted(KEYS, key=lambda k: (k.rect.y0, k.rect.x0)):
        if p.key == 'keycaps':
            kit.mini(k.rect, z0, z1, tones, stroke, inner, kit.sk['mod_top'] if k.mod else None)
            kit.stroke(kit.outline(k.rect.inset(2.5), z1), inner, 0.5)
        else:
            cx, cy = k.center()
            kit.mini(Rect(cx - 6, cy - 6, cx + 6, cy + 6, 1), z0, z1, tones, stroke, inner)
            for stem in (Rect(cx - 1, cy - 3.5, cx + 1, cy + 3.5, 0), Rect(cx - 3.5, cy - 1, cx + 3.5, cy + 1, 0)):
                kit.fill(kit.outline(stem, z1), 'accent' if focal else kit.sk['chip_top'])


def figure() -> Figure:
    return Figure(
        slug='exploded-keyboard', title='Mechanical keyboard · Five layers under your fingers',
        parts=[Part('case', 'Case', 'aluminium tray', Rect(0, 0, KW, KD, 6), t=22, kind='housing'),
               Part('pcb', 'PCB', 'hot-swap sockets', Rect(6, 6, KW - 6, KD - 6, 3), t=4, detail=pcb, over=True),
               Part('plate', 'Plate', 'steel, one cutout per key', Rect(6, 6, KW - 6, KD - 6, 3), t=3, detail=plate),
               Part('switches', 'Switches', 'mechanical, linear', Rect(KPAD + 2, KPAD + 2, KW - KPAD - 2, KD - KPAD - 2, 1),
                    t=9, kind='grid', grid=key_grid),
               Part('keycaps', 'Keycaps', 'pbt, 51 keys', Rect(KPAD + 1, KPAD + 1, KW - KPAD - 1, KD - KPAD - 1, 2),
                    t=9, kind='grid', grid=key_grid)],
        focus='switches', gap_k=0.7)


def build(skin='light'):
    return ex.draw(figure(), skin)


if __name__ == '__main__':
    run(build)
