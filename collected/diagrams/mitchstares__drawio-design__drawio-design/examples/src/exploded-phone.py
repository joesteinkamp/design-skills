"""Exploded axonometric (phone): port of diagram-design assets/example-exploded-phone.html.

The display lifts off the housing; the logic board (focal) and the battery share one level
inside it, so they explode together. The housing is a tray: its back half paints before the
board and battery, its outer walls (with two side buttons) after them. Kit in exploded.py.
"""
import importlib.util
import sys
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('exploded_kit', Path(__file__).with_name('exploded.py'))
ex = sys.modules['exploded_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)
Rect, Part, Figure = ex.Rect, ex.Part, ex.Figure

PW, PD, PR = 140, 280, 24


def display(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    kit.fill(kit.outline(r.inset(4), z), sk['screen'])
    cx = (r.x0 + r.x1) / 2
    kit.fill(kit.outline(Rect(cx - 16, r.y0 + 12, cx + 16, r.y0 + 22, 5), z), sk['island'])


def battery(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    kit.stroke(kit.outline(r.inset(8), z), kit.styles(focal)[2], 0.8)
    kit.fill(kit.outline(Rect(r.x0 + 12, r.y0 + 4, r.x0 + 36, r.y0 + 10, 0), z), sk['chip_top'])


def board(kit, p, z, focal):
    """Camera module with two lenses, then three chips. Painted over the board's outline."""
    r, sk = p.rect, kit.sk
    cam = Rect(r.x0 + 8, r.y0 + 8, r.x0 + 52, r.y0 + 52, 8)
    cpr = kit.solid(cam, z, z + 6, sk['shade'])
    kit.finish(cpr, sk['sil'], sk['inner'], 1)
    for lx, ly in ((r.x0 + 21, r.y0 + 21), (r.x0 + 39, r.y0 + 39)):
        lens = Rect(lx - 8, ly - 8, lx + 8, ly + 8, 8)
        kit.fill(kit.prism(lens, z + 6, z + 9)['sil'], sk['lens'])
        kit.stroke(kit.outline(lens.inset(3), z + 9), sk['lens_ring'], 0.8)
    for ax, ay, bx, by, h in ((64, 16, 100, 52, 3), (20, 64, 44, 92, 2), (64, 64, 108, 84, 2)):
        kit.chip(Rect(r.x0 + ax, r.y0 + ay, r.x0 + bx, r.y0 + by, 1), z, z + h)


def figure() -> Figure:
    body = Rect(0, 0, PW, PD, PR)
    return Figure(
        slug='exploded-phone', title='Phone teardown · What sits under the glass',
        parts=[Part('housing', 'Housing', 'aluminium frame', body, t=20, kind='housing'),
               Part('board', 'Logic board', 'soc, cameras', Rect(8, 8, PW - 8, 112, 4), t=4, level=1, detail=board, over=True),
               Part('battery', 'Battery', 'li-ion cell', Rect(10, 136, PW - 10, PD - 12, 6), t=8, level=1, detail=battery),
               Part('display', 'Display', 'oled, cover glass', body, t=6, detail=display)],
        focus='board', gap_k=0.75, buttons=True)


def build(skin='light'):
    return ex.draw(figure(), skin)


if __name__ == '__main__':
    run(build)
