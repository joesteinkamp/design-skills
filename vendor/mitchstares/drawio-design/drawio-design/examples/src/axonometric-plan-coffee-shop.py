"""Axonometric plan (coffee shop): port of diagram-design assets/example-axonometric-plan-coffee-shop.html.

One room with a kitchen and restroom behind it: an espresso bar (focal), queue posts by the
door, round tables (cylinders), a window bench and a long table. The projection kit lives in
axonometric-plan.py.
"""
import importlib.util
import sys
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('axo_kit', Path(__file__).with_name('axonometric-plan.py'))
axo = sys.modules['axo_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(axo)
Box, Rect, Room, Plan, hwall, vwall = axo.Box, axo.Rect, axo.Room, axo.Plan, axo.hwall, axo.vwall


def post(x, y):
    return Box(Rect(x - 3, y - 3, x + 3, y + 3, 3), 18)


def coffee_shop() -> Plan:
    W, D = 360, 260
    walls = (hwall(0, (0, W)) + vwall(0, (6, D))
             + hwall(D - 6, (6, 150), (190, W)) + vwall(W - 6, (6, D - 6))
             + hwall(80, (6, 30), (64, 290), (322, W - 6))
             + vwall(250, (6, 80)))
    kitchen = [Box(Rect(12, 12, 64, 26), 34, 'rack'),
               Box(Rect(84, 12, 124, 36), 18),
               Box(Rect(136, 12, 164, 30), 16, inset_top=True),
               Box(Rect(100, 48, 196, 66), 14, inset_top=True)]
    restroom = [Box(Rect(264, 12, 288, 26), 16, inset_top=True),
                Box(Rect(320, 12, 340, 36), 12)]
    bar = [Box(Rect(10, 96, 32, 118), 30),                    # fridge
           Box(Rect(10, 122, 32, 162), 26, inset_top=True),   # espresso machine
           Box(Rect(10, 166, 32, 180), 28),
           Box(Rect(10, 184, 32, 208), 16, inset_top=True),
           Box(Rect(78, 100, 94, 140), 20, inset_top=True),   # counter, order point
           Box(Rect(78, 144, 94, 212), 16)]                   # counter, pickup
    queue = [post(118, y) for y in (126, 158, 190, 222)]
    seating = [Box(Rect(x - 12, y - 12, x + 12, y + 12, 12), 12, inset_top=True)
               for x, y in ((222, 114), (290, 114), (222, 186), (290, 186))]
    seating += [Box(Rect(330, 100, 348, 240), 8),                       # window bench
                Box(Rect(206, 216, 306, 236), 12, inset_top=True)]      # long table
    rooms = [
        Room('Entrance', 'door, queue', Rect(100, 86, 196, 254), (148, 170)),
        Room('Espresso bar', 'order, pickup', Rect(6, 86, 100, 254), (42, 228), focal=True),
        Room('Seating', '22 seats', Rect(196, 86, 354, 254), (252, 150)),
        Room('Kitchen', 'back of house', Rect(6, 6, 250, 80), (46, 60)),
        Room('Restroom', '1 stall', Rect(256, 6, 354, 80), (296, 50)),
    ]
    return Plan('axonometric-plan-coffee-shop', 'Corner coffee shop · From the door to a seat',
                plate=Rect(0, 0, W, D, 0), plate_t=6, boxes=walls + kitchen + restroom + bar + queue + seating,
                rooms=rooms,
                caption=('FOCAL ROOM', 'Every customer passes the espresso bar twice, once to order and once '
                                       'to pick up, so it sits beside the door.'))


def build(skin='light'):
    plan = coffee_shop()
    return axo.draw(plan, skin, plan.slug + ('-dark' if skin == 'dark' else ''))


if __name__ == '__main__':
    run(build)
