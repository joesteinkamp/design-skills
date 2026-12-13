"""Axonometric plan (campus): port of diagram-design assets/example-axonometric-plan-campus.html.

Site plate with two crossing roads (flat ink 0.07 fills, dashed centre lines), six buildings
tagged by phase on their roofs, and a row of trees along the roads. The library is focal.
The projection kit lives in axonometric-plan.py.
"""
import importlib.util
import sys
from pathlib import Path

from _common import run

_spec = importlib.util.spec_from_file_location('axo_kit', Path(__file__).with_name('axonometric-plan.py'))
axo = sys.modules['axo_kit'] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(axo)
Box, Rect, Plan = axo.Box, axo.Rect, axo.Plan

SW, SD = 420, 300
TREES = [(184, y) for y in (24, 64, 104, 200, 244, 284)] + [(x, 128) for x in (40, 90, 140, 260, 300, 334)]


def campus() -> Plan:
    buildings = [
        Box(Rect(30, 30, 120, 110), 40, 'building', focal=True, inset_top=True, name='Library', sub='phase 1'),
        Box(Rect(240, 24, 330, 72), 64, 'building', inset_top=True, name='Labs', sub='phase 1'),
        Box(Rect(30, 186, 170, 214), 44, 'building', inset_top=True, name='Dorm A', sub='phase 2', tag_at=(130, 200)),
        Box(Rect(30, 240, 170, 268), 44, 'building', inset_top=True, name='Dorm B', sub='phase 2', tag_at=(70, 254)),
        Box(Rect(248, 188, 392, 272), 28, 'building', inset_top=True, name='Sports hall', sub='phase 3'),
        Box(Rect(350, 24, 404, 120), 16, 'building', inset_top=True, name='Parking', sub='phase 3'),
    ]
    # A tree: canopy cylinder (r = w/2) 8 units up on a short trunk.
    trees = [Box(Rect(x - 10, y - 10, x + 10, y + 10, 10), 6, 'tree') for x, y in TREES]
    return Plan('axonometric-plan-campus', 'North campus · Three phases, six buildings',
                plate=Rect(0, 0, SW, SD, 6), plate_t=8, boxes=buildings + trees,
                flats=[Rect(0, 144, SW, 168, 0), Rect(196, 0, 220, SD, 0)],
                lines=[((0, 156), (SW, 156)), ((208, 0), (208, SD))],
                caption=('FOCAL BUILDING', 'The library opens in phase 1 and anchors the quad; '
                                           'housing and sport follow as enrolment grows.'))


def build(skin='light'):
    plan = campus()
    return axo.draw(plan, skin, plan.slug + ('-dark' if skin == 'dark' else ''))


if __name__ == '__main__':
    run(build)
