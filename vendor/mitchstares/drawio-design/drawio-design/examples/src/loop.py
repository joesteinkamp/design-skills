"""Loop: port of diagram-design assets/example-loop.html.

Six stations on one r=240 circle around a single ink hub. Stations and hub are real vertices;
every ring arc and every spoke is a connected edge, so dragging a station drags its arrows.

Ring arcs: draw.io has no circular-arc connector. A curved=1 edge draws quadTo(p_i, mid(p_i, p_i+1))
through its waypoints, so waypoints placed on a radius of R / cos(delta/2), delta apart in angle,
put every midpoint (and both ends) exactly on the circle: a chain of tangent quadratic pieces that
tracks the true arc to well under a pixel. Ports are the exact circle/box intersections (§2.2).
draw.io ends an arrow with its tip on the terminal point, so the entry port is q_entry itself
(the SVG's 1.2px marker-overhang correction is not needed).

Spokes: exit on the station's inner edge at the original's start point, floating target on the
hub, so draw.io aims the spoke along the line to the hub centre (a true radius).
targetPerimeterSpacing grows the hub rect perpendicular to its sides, so spoke_spacing() scales the
gap by the radial direction: 8 on the vertical spokes, 4 on the diagonals, which puts every arrow tip
MARKER_GAP=8px along the radius outside the hub stroke, as in the original (§2.3 marker_gap).
"""
import math
import re
from _common import run
from ddio import Diagram

OY = 80                      # title band
CX, CY, R = 520, 340 + OY, 240
SW, SH = 160, 64
HUB_W, HUB_H = 200, 104
MARKER_GAP = 8               # the original example ends its spokes 8px (radially) short of the hub
STATIONS = [  # (id, x, y, name, sub, focal) - original rects, clockwise from the top
    ('capture', 440, 68, 'Capture', 'signals in / intake', False),
    ('research', 648, 188, 'Research', 'evidence pulled', False),
    ('decide', 648, 428, 'Decide', 'human approves', True),
    ('act', 440, 548, 'Act', 'work ships', False),
    ('measure', 232, 428, 'Measure', 'outcomes logged', False),
    ('learn', 232, 188, 'Learn', 'playbook updated', False),
]
# Spoke start points from the original (station inner edge), page coordinates before OY.
SPOKES = [(520, 132), (672, 252), (672, 428), (520, 548), (368, 428), (368, 252)]


def patch(d, cid, fn):
    """Library gap: node()/text()/edge() take no extra style keys. Rewrite the cell just written."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                layer[i] = fn(cell)
                return cid
    raise KeyError(cid)


def setkey(key, value):
    def fn(cell):
        if f'{key}=' in cell:
            return re.sub(rf'{key}=[^;"]*', f'{key}={value}', cell, count=1)
        return cell.replace('style="', f'style="{key}={value};', 1)
    return fn


def box_hits(x, y):
    """Circle/rectangle intersections for one station box, as polar angles around C (radians)."""
    hits = []
    for xe in (x, x + SW):
        dx = xe - CX
        if abs(dx) <= R:
            for s in (-1, 1):
                yy = CY + s * math.sqrt(R * R - dx * dx)
                if y <= yy <= y + SH:
                    hits.append((xe, yy))
    for ye in (y, y + SH):
        dy = ye - CY
        if abs(dy) <= R:
            for s in (-1, 1):
                xx = CX + s * math.sqrt(R * R - dy * dy)
                if x <= xx <= x + SW:
                    hits.append((xx, ye))
    return hits


def entry_exit(k, x, y, n):
    """(q_entry, q_exit) for station k: the hits just before / after theta_k, clockwise."""
    theta = math.radians(-90 + k * 360 / n)
    def rel(p):  # signed angle from theta, in (-pi, pi]
        a = math.atan2(p[1] - CY, p[0] - CX) - theta
        return (a + math.pi) % (2 * math.pi) - math.pi
    hits = sorted(box_hits(x, y), key=rel)
    return hits[0], hits[-1]


def spoke_spacing(k, n=6):
    """targetPerimeterSpacing that leaves MARKER_GAP along the radius (not perpendicular to the hub side).
    draw.io grows the hub rect by the spacing, so scale the gap by the radial direction's component
    normal to the side the spoke hits: |sin| on top/bottom, |cos| on the left/right sides."""
    t = math.radians(-90 + k * 360 / n)
    ux, uy = abs(math.cos(t)), abs(math.sin(t))
    hits_side = ux > 1e-9 and (uy < 1e-9 or HUB_W / 2 / ux < HUB_H / 2 / uy)
    return round(MARKER_GAP * (ux if hits_side else uy), 2)


def arc_points(p0, p1, pieces=3):
    """Waypoints for a curved=1 edge that follows the circle clockwise from p0 to p1."""
    a0 = math.atan2(p0[1] - CY, p0[0] - CX)
    a1 = math.atan2(p1[1] - CY, p1[0] - CX)
    span = (a1 - a0) % (2 * math.pi)
    step = span / pieces
    rc = R / math.cos(step / 2)
    return [(round(CX + rc * math.cos(a0 + (i + 0.5) * step), 3), round(CY + rc * math.sin(a0 + (i + 0.5) * step), 3))
            for i in range(pieces)]


def build(skin='light'):
    d = Diagram('loop' + ('-dark' if skin == 'dark' else ''), 1040, 680 + OY, skin=skin, profile='default')
    d.title('The self-improving loop', eyebrow='Loop · Diagram Design')
    n = len(STATIONS)
    boxes = [(sid, x, y + OY) for sid, x, y, *_ in STATIONS]
    ends = [entry_exit(k, x, y, n) for k, (_, x, y) in enumerate(boxes)]

    # Stations: name is the vertex label (editable), 8px soft mono sublabel is a child cell.
    ids = {}
    for sid, x, y, name, sub, focal in STATIONS:
        cid = d.node(sid, x, y + OY, SW, SH, name, kind='focal' if focal else 'backend',
                     fill=None if focal else 'paper', stroke=None if focal else 'ink',
                     name_color='accent' if focal else 'ink')
        ids[sid] = cid
        patch(d, cid, setkey('spacingTop', 17))           # name baseline 28px below the box top
        if focal:
            patch(d, cid, setkey('strokeWidth', 1.2))
        d.text(8, 41, SW - 16, 12, sub, role='sublabel', size=8, color='soft', align='center', id=f'{sid}-sub', parent=cid)

    # Hub: the one ink-filled element; 16px paper name, 8px paper sublabel at 72% opacity.
    hub = d.node('hub', 420, 288 + OY, 200, 104, 'Shared memory', kind=None, fill='ink', stroke='none',
                 name_color='paper', rx=8)
    patch(d, hub, setkey('fontSize', 16))
    patch(d, hub, setkey('spacingTop', 34))               # name baseline 48px below the hub top
    sub = d.text(8, 64, 184, 12, 'one record, every loop', role='sublabel', size=8, color='paper', align='center',
                 id='hub-sub', parent=hub)
    patch(d, sub, lambda c: c.replace('fontColor=', 'textOpacity=72;fontColor=', 1))

    # Solid clockwise ring: station k's clockwise exit to station k+1's counter-clockwise entry.
    for k, (sid, x, y) in enumerate(boxes):
        j = (k + 1) % n
        tid, tx, ty = boxes[j]
        q_exit, q_entry = ends[k][1], ends[j][0]
        d.edge(ids[sid], ids[tid], kind='default', width=1.2, curved=True, hop=False,
               exit=((q_exit[0] - x) / SW, (q_exit[1] - y) / SH),
               entry=((q_entry[0] - tx) / SW, (q_entry[1] - ty) / SH),
               points=arc_points(q_exit, q_entry), id=f'ring-{sid}')

    # Dashed write-back spokes: station inner edge -> MARKER_GAP along the radius outside the hub stroke.
    for k, ((sid, x, y), (sx, sy)) in enumerate(zip(boxes, SPOKES)):
        e = d.edge(ids[sid], hub, kind='soft', dashed='5 4', width=1, hop=False,
                   exit=((sx - x) / SW, (sy + OY - y) / SH), id=f'spoke-{sid}')
        patch(d, e, setkey('targetPerimeterSpacing', spoke_spacing(k)))
        patch(d, e, setkey('edgeStyle', 'none'))          # a straight radius, not an orthogonal route

    # Curated spoke labels beside the line on paper masks (original 48x16 / 52x16 rects).
    d.text(532, 200 + OY, 48, 16, 'SIGNALS', role='arrow-label', color='soft', align='center', mask=True, id='lbl-signals')
    d.text(460, 464 + OY, 52, 16, 'OUTCOMES', role='arrow-label', color='soft', align='center', mask=True, id='lbl-outcomes')
    return d


if __name__ == '__main__':
    run(build)
