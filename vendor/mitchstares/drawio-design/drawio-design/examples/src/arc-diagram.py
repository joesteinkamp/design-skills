"""Arc diagram: port of diagram-design assets/example-arc-diagram.html.

Seven packages on one rail; each import is a rising semicircle whose radius is span * pitch / 2.
Arcs, dots and the arrowhead are chart marks (stencil paths), not connectors.
"""
from _common import run
from ddio import Diagram

OY = 80                 # content offset below the on-canvas title
BASE = 400 + OY         # the rail (original y=400)
X0, PITCH = 80, 140     # seat 0 at x=80, 140px pitch
SEATS = ['Gateway', 'Auth', 'Catalog', 'Search', 'Billing', 'Ledger', 'Checkout']


def seat_x(name):
    return X0 + PITCH * SEATS.index(name)


def arc(d, id, a, b, stroke, width):
    """Rising semicircle between seats a and b. The stencil box snaps to the 4px grid and is
    taller than the arc where r is off-grid; the arc keeps its exact radius inside it."""
    x1, x2 = sorted((seat_x(a), seat_x(b)))
    r = (x2 - x1) / 2
    assert r == PITCH * abs(SEATS.index(a) - SEATS.index(b)) / 2  # honest-data rule
    top = int((BASE - r) // 4 * 4)
    h = BASE - top
    d.path(id, x1, top, 2 * r, h, [('M', 0, h), ('A', r, r, 0, 0, 1, 2 * r, h)],
           fill='none', stroke=stroke, stroke_width=width, layer='zones')


def circle(r, c):
    """Full circle of radius r centred at (c, c) in a 2c x 2c box."""
    return [('M', c - r, c), ('A', r, r, 0, 1, 1, c + r, c), ('A', r, r, 0, 1, 1, c - r, c), ('Z',)]


def build(skin='light'):
    d = Diagram('arc-diagram' + ('-dark' if skin == 'dark' else ''), 1000, 580, skin=skin, profile='default')
    d.title('Checkout still imports Auth', eyebrow='Arc diagram · Diagram Design')

    d.text(100, 448 + OY, 800, 10,
           'PACKAGES, LEFT TO RIGHT · EACH ARC: LEFT PACKAGE IMPORTS RIGHT · HEIGHT IS HOW MANY SEATS IT SKIPS',
           role='eyebrow', size=7, color='muted', align='center', id='caption')
    d.line(80, BASE, 920, BASE, color='ink@0.25', width=1, id='rail')

    # Paint back to front: span 3, span 2, neighbours, then the focal skip.
    arc(d, 'arc-gateway-search', 'Gateway', 'Search', 'ink@0.28', 1.2)
    arc(d, 'arc-auth-search', 'Auth', 'Search', 'ink@0.28', 1.2)
    for a, b in zip(SEATS, SEATS[1:]):
        arc(d, f'arc-{a.lower()}-{b.lower()}', a, b, 'ink@0.45', 1.2)
    arc(d, 'arc-checkout-auth', 'Checkout', 'Auth', 'accent', 1.6)
    # The one import against the rail: the arrowhead sits on Auth, the package it imports.
    ax = seat_x('Auth')
    d.path('arrow-auth', ax - 8, BASE - 20, 16, 12, [('M', 3, 2), ('L', 13, 2), ('L', 8, 12), ('Z',)],
           fill='accent', stroke='none')

    # Seats: a paper disc masks the arc ends, then the r=6 ink@0.55 dot; label under it.
    for name in SEATS:
        x = seat_x(name)
        key = name.lower()
        d.path(f'mask-{key}', x - 8, BASE - 8, 16, 16, circle(6, 8), fill='paper', stroke='none')
        d.path(f'seat-{key}', x - 8, BASE - 8, 16, 16, circle(6, 8), fill='ink@0.55', stroke='muted', stroke_width=0.75)
        d.text(x - 50, 417 + OY, 100, 14, name, role='node-name', size=11, color='ink', align='center', id=f'label-{key}')

    # Legend.
    ly = 462 + OY
    d.line(40, ly, 960, ly, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, ly + 8, 60, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    d.text(800, ly + 8, 160, 12, 'HEIGHT = SEATS SKIPPED', role='eyebrow', color='muted', align='right', id='legend-key')
    d.line(48, 489 + OY, 64, 489 + OY, color='accent', width=1.6, id='legend-accent', layer='top')
    d.text(72, 483 + OY, 420, 14, 'Checkout → Auth · five seats against the rail, the import that will hurt a split',
           role='node-name', size=8.5, bold=False, color='muted', id='legend-t0')
    d.line(520, 489 + OY, 536, 489 + OY, color='ink@0.45', width=1.2, id='legend-neighbour', layer='top')
    d.text(544, 483 + OY, 120, 14, 'neighbour · one seat', role='node-name', size=8.5, bold=False, color='muted',
           id='legend-t1')
    return d


if __name__ == '__main__':
    run(build)
