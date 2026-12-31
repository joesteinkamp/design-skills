"""Exploded axonometric (unboxing): port of diagram-design assets/example-exploded-unboxing.html.

Read top down it is the unboxing: a telescoping printed lid, the speaker (focal) and its cable
on one level, the moulded insert with wells that match them, and the rigid box (a container:
back half before its contents, front walls after). Kit in exploded.py.
"""
import importlib.util
import sys
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('exploded_kit', Path(__file__).with_name('exploded.py'))
ex = sys.modules['exploded_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)
Rect, Part, Figure = ex.Rect, ex.Part, ex.Figure

BW, BD = 180, 180
SPK = Rect(36, 52, 128, 144, 46)
CABLE = Rect(138, 40, 170, 72, 4)


def insert(kit, p, z, focal):
    inner = kit.styles(focal)[2]
    for well in (Rect(SPK.x0 - 4, SPK.y0 - 4, SPK.x1 + 4, SPK.y1 + 4, SPK.r + 4),
                 Rect(CABLE.x0 - 3, CABLE.y0 - 3, CABLE.x1 + 3, CABLE.y1 + 3, 5)):
        o = kit.outline(well, z)
        kit.fill(o, kit.sk['well'])
        kit.stroke(o, inner, 0.8)


def speaker(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    inner = kit.styles(focal)[2]
    for zz in range(int(p.z) + 10, int(p.z + p.t * 0.72), 8):     # grille rings on the front
        pts = []
        cmds = kit.ax._m(kit.point(r, 135, zz), pts) + kit.walk(r, 135, -45, zz, pts)
        kit.stroke((cmds, pts), inner, 0.6)
    kit.stroke(kit.outline(r.inset(10), z), inner, 0.8)
    dot = Rect(r.x0 + 36, r.y0 + 36, r.x1 - 36, r.y1 - 36, 10)
    kit.fill(kit.outline(dot, z), 'accent' if focal else sk['chip_top'])


def cable(kit, p, z, focal):
    inner = kit.styles(focal)[2]
    for k in (6, 11):
        kit.stroke(kit.outline(p.rect.inset(k, 4), z), inner, 0.8)


def lid(kit, p, z, focal):
    r, sk = p.rect, kit.sk
    kit.stroke(kit.outline(r.inset(14), z), kit.styles(focal)[2], 0.8)
    cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
    mark = Rect(cx - 14, cy - 14, cx + 14, cy + 14, 14)
    kit.stroke(kit.outline(mark, z), sk['sil'], 1.2)
    kit.fill(kit.outline(mark.inset(9), z), sk['sil'])


def figure() -> Figure:
    return Figure(
        slug='exploded-unboxing', title='Unboxing · What you see, in the order you see it',
        parts=[Part('box', 'Box', 'rigid board', Rect(0, 0, BW, BD, 4), t=72, kind='housing'),
               Part('insert', 'Insert', 'moulded pulp', Rect(6, 6, BW - 6, BD - 6, 2), t=12, detail=insert),
               Part('cable', 'Cable', 'usb-c, 1 m', CABLE, t=14, level=2, detail=cable),
               Part('speaker', 'Speaker', 'the product', SPK, t=60, level=2, detail=speaker),
               Part('lid', 'Lid', 'printed sleeve', Rect(-3, -3, BW + 3, BD + 3, 6), t=28, detail=lid)],
        focus='speaker')


def build(skin='light'):
    return ex.draw(figure(), skin)


if __name__ == '__main__':
    run(build)
