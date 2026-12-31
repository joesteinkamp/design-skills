"""Axonometric plan (warehouse): port of diagram-design assets/example-axonometric-plan-warehouse.html.

A fulfillment floor read left to right: receiving docks, tall storage racks (shelf line every
14 units, upright every 30), a pick zone, packing stations (focal) and shipping docks. Dock
doors are wall gaps with a flat apron; dashed lines split the zones. The projection kit lives
in axonometric-plan.py.
"""
import importlib.util
import sys
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('axo_kit', Path(__file__).with_name('axonometric-plan.py'))
axo = sys.modules['axo_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(axo)
Box, Rect, Room, Plan, hwall, vwall = axo.Box, axo.Rect, axo.Room, axo.Plan, axo.hwall, axo.vwall


def warehouse() -> Plan:
    W, D = 460, 300
    walls = (hwall(0, (0, W)) + vwall(0, (6, 30), (70, 120), (160, 210), (250, D))
             + hwall(D - 6, (6, W - 6))
             + vwall(W - 6, (6, 40), (80, 130), (170, 220), (260, D - 6)))
    dock = lambda y: Rect(6, y, 18, y + 40, 0)
    receiving = [Box(Rect(36, y, 64, y + 28), h, inset_top=True) for y, h in ((36, 14), (126, 18), (216, 12))]
    racks = [Box(Rect(x0, y, x0 + 84, y + 14), 52, 'rack') for y in (20, 72, 124) for x0 in (110, 214)]
    pick = [Box(Rect(110, 214, 298, 228), 24, 'rack')]                                   # flow rack
    pick += [Box(Rect(x, 242, x + 16, 266), 14, inset_top=True) for x in (122, 162, 202)]  # carts
    packing = [Box(Rect(318, y, 354, y + 44), 14, inset_top=True) for y in (30, 110, 190)]
    packing += [Box(Rect(362, 20, 372, 236), 8)]                                         # conveyor
    shipping = [Box(Rect(392, y, 420, y + 28), h, inset_top=True) for y, h in ((46, 20), (136, 16), (226, 22))]
    rooms = [
        Room('Receiving', '3 dock doors', Rect(6, 6, 96, 294), (74, 174)),
        Room('Storage', '6 racks', Rect(96, 6, 306, 196), (204, 162)),
        Room('Pick zone', 'carts, flow rack', Rect(96, 196, 306, 294), (254, 272)),
        Room('Packing', '3 stations', Rect(306, 6, 380, 294), (338, 262), focal=True),
        Room('Shipping', '3 dock doors', Rect(380, 6, 454, 294), (424, 186)),
    ]
    return Plan('axonometric-plan-warehouse', 'Fulfillment floor · Dock to dock',
                plate=Rect(0, 0, W, D, 0), plate_t=6, boxes=walls + receiving + racks + pick + packing + shipping,
                rooms=rooms, flats=[dock(30), dock(120), dock(210)],
                lines=[((96, 6), (96, 294)), ((306, 6), (306, 294)), ((380, 6), (380, 294)), ((96, 196), (306, 196))],
                caption=('FOCAL ZONE', 'Goods move left to right; packing is where most orders wait, '
                                       'so it gets the accent.'))


def build(skin='light'):
    plan = warehouse()
    return axo.draw(plan, skin, plan.slug + ('-dark' if skin == 'dark' else ''))


if __name__ == '__main__':
    run(build)
