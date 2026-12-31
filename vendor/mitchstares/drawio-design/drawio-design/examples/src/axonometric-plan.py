"""Axonometric plan: port of diagram-design assets/example-axonometric-plan.html (office floor).

This file also holds the axonometric kit that the campus, coffee-shop and warehouse examples
load (ddio has no projection helpers, so the kit builds every face from Diagram.path()).

Projection: 2:1 dimetric, iso(x, y, z) = (ox + x - y, oy + (x + y) / 2 - z). A rounded-rectangle
footprint of corner radius r projects to straight edges joined by quarter arcs of one ellipse
(rx = r*sqrt(2), ry = r/sqrt(2)), so one prism function covers slab, wall, desk and cylinder.

draw.io layers used: 'zones' = plate, flat floor marks, road lines, focal room tint;
'nodes' = boxes back to front (each box is 5-7 path cells: silhouette fill, face tints,
inner edge, silhouette outline); 'top' = tags and caption, so walls never cut a tag.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from _common import run
from ddio import Diagram, snap, text_width

S2 = math.sqrt(2)
EYEBROW = 'Axonometric plan · Diagram Design'
T = 6        # wall thickness
TOP_PAD = 80  # room for the on-canvas eyebrow and title


# ------------------------------------------------------------------ model

@dataclass
class Rect:
    """A rounded-rectangle footprint. r = 0 is a box; r = w/2 = d/2 is a cylinder."""
    x0: float
    y0: float
    x1: float
    y1: float
    r: float = 0

    def centers(self):
        r = self.r
        return [(self.x1 - r, self.y1 - r), (self.x0 + r, self.y1 - r),
                (self.x0 + r, self.y0 + r), (self.x1 - r, self.y0 + r)]

    def inset(self, m):
        return Rect(self.x0 + m, self.y0 + m, self.x1 - m, self.y1 - m, max(0, self.r - m))


@dataclass
class Box:
    rect: Rect
    h: float
    kind: str = 'furniture'   # wall | furniture | building | tree | rack
    focal: bool = False
    inset_top: bool = False
    name: str = ''
    sub: str = ''
    tag_at: tuple | None = None


@dataclass
class Room:
    name: str
    sub: str
    rect: Rect
    tag_at: tuple
    focal: bool = False


@dataclass
class Plan:
    slug: str
    title: str
    plate: Rect
    plate_t: float
    boxes: list
    rooms: list = field(default_factory=list)
    flats: list = field(default_factory=list)   # flat floor marks (Rect) at ink 0.07
    lines: list = field(default_factory=list)   # dashed centre lines ((x, y), (x, y)) on the plate
    caption: tuple | None = None


def hwall(y, *spans):
    return [Box(Rect(a, y, b, y + T), 22, 'wall') for a, b in spans]


def vwall(x, *spans):
    return [Box(Rect(x, a, x + T, b), 22, 'wall') for a, b in spans]


# ------------------------------------------------------------------ face tones per skin
# Every value is a style-guide role spec (ink/accent/paper at an opacity), as in the original.

def tones(skin):
    light = skin == 'light'
    return dict(
        base='#ffffff' if light else 'paper-2',            # white box, container colour in dark
        shade=(None, 'ink@0.07', 'ink@0.15') if light else ('ink@0.10', None, 'paper@0.45'),
        focal=('accent@0.10', 'accent@0.20', 'accent@0.32') if light else ('accent@0.18', None, 'paper@0.45'),
        sil='ink', inner='ink@0.55' if light else 'ink@0.45', inner_acc='accent@0.70',
        trunk='ink' if light else 'paper',
        tree_top='rule-solid' if light else 'soft',
    )


# ------------------------------------------------------------------ projection kit

class Axo:
    def __init__(self, d: Diagram, skin: str, ox: float, oy: float):
        self.d, self.ox, self.oy, self.tk = d, ox, oy, tones(skin)

    def iso(self, x, y, z):
        return (self.ox + x - y, self.oy + (x + y) / 2 - z)

    @staticmethod
    def corner(theta):
        return int(math.floor(theta / 90)) % 4

    def point(self, rect, theta, z, k=None):
        k = self.corner(theta) if k is None else k
        cx, cy = rect.centers()[k]
        t = math.radians(theta)
        return self.iso(cx + rect.r * math.cos(t), cy + rect.r * math.sin(t), z)

    def walk(self, rect, a, b, z, pts):
        """Commands from outline angle a to b; each corner is a quarter of one 2:1 ellipse.
        Arc samples go into pts so the cell box covers the bulge."""
        cmds = []
        rx, ry = rect.r * S2, rect.r / S2
        rising = b > a
        th = a
        while (b - th) * (1 if rising else -1) > 1e-9:
            nxt = min(b, (math.floor(th / 90) + 1) * 90) if rising else max(b, (math.ceil(th / 90) - 1) * 90)
            k = self.corner((th + nxt) / 2)
            end = self.point(rect, nxt, z, k)
            if rect.r > 0:
                cmds.append(('A', rx, ry, 0, 0, 1 if rising else 0, *end))
                for i in range(1, 8):
                    pts.append(self.point(rect, th + (nxt - th) * i / 8, z, k))
            else:
                cmds.append(('L', *end))
            pts.append(end)
            th = nxt
            if (b - th) * (1 if rising else -1) > 1e-9:
                nx = self.point(rect, th, z, self.corner(th + (1 if rising else -1)))
                cmds.append(('L', *nx))
                pts.append(nx)
        return cmds

    def _m(self, p, pts):
        pts.append(p)
        return [('M', *p)]

    def outline(self, rect, z):
        pts = []
        return self._m(self.point(rect, 0, z, 0), pts) + self.walk(rect, 0, 360, z, pts) + [('Z',)], pts

    def prism(self, rect, z0, z1):
        """Top face, the two visible side bands, the silhouette and the inner top-front edge."""
        P = self.point
        lt, ft, rt = P(rect, 135, z1), P(rect, 45, z1), P(rect, -45, z1)
        fb, rb = P(rect, 45, z0), P(rect, -45, z0)
        out = {}
        pts = []
        out['top'] = self.outline(rect, z1)
        pts = []
        c = self._m(lt, pts) + self.walk(rect, 135, 45, z1, pts) + self._l(fb, pts) + self.walk(rect, 45, 135, z0, pts) + [('Z',)]
        out['left'] = (c, pts)
        pts = []
        c = self._m(ft, pts) + self.walk(rect, 45, -45, z1, pts) + self._l(rb, pts) + self.walk(rect, -45, 45, z0, pts) + [('Z',)]
        out['right'] = (c, pts)
        pts = []
        c = self._m(lt, pts) + self.walk(rect, 135, 315, z1, pts) + self._l(rb, pts) + self.walk(rect, -45, 135, z0, pts) + [('Z',)]
        out['sil'] = (c, pts)
        pts = []
        c = self._m(lt, pts) + self.walk(rect, 135, -45, z1, pts)
        if rect.r == 0:
            c += self._m(ft, pts) + self._l(fb, pts)
        out['edge'] = (c, pts)
        return out

    def _l(self, p, pts):
        pts.append(p)
        return [('L', *p)]

    def emit(self, shape, fill='none', stroke='none', sw=1, layer='nodes'):
        """One page-coordinate path as a ddio path cell on the 4px grid (local coords shifted
        so the stencil keeps its exact size: no scaling)."""
        cmds, pts = shape
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = math.floor(min(xs) / 4) * 4, math.floor(min(ys) / 4) * 4
        w, h = max(4, snap(max(xs) - x0)), max(4, snap(max(ys) - y0))
        loc = []
        for c in cmds:
            if c[0] in ('M', 'L'):
                loc.append((c[0], round(c[1] - x0, 2), round(c[2] - y0, 2)))
            elif c[0] == 'A':
                loc.append(('A', round(c[1], 3), round(c[2], 3), 0, c[4], c[5], round(c[6] - x0, 2), round(c[7] - y0, 2)))
            else:
                loc.append(c)
        return self.d.path(None, x0, y0, w, h, loc, fill=fill, stroke=stroke, stroke_width=sw, layer=layer)

    def solid(self, rect, z0, z1, face_tones, layer='nodes'):
        pr = self.prism(rect, z0, z1)
        self.emit(pr['sil'], fill=self.tk['base'], layer=layer)
        for key, tone in zip(('top', 'left', 'right'), face_tones):
            if tone:
                self.emit(pr[key], fill=tone, layer=layer)
        return pr

    def finish(self, pr, stroke, inner, sw=1.2, layer='nodes'):
        self.emit(pr['edge'], stroke=inner, sw=0.8, layer=layer)
        self.emit(pr['sil'], stroke=stroke, sw=sw, layer=layer)

    # -------------------------------------------------------------- boxes

    def box(self, b: Box, z):
        tk = self.tk
        if b.kind == 'tree':
            cx, cy = (b.rect.x0 + b.rect.x1) / 2, (b.rect.y0 + b.rect.y1) / 2
            trunk = self.prism(Rect(cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5, 0), z, z + 8)
            can = self.prism(b.rect, z + 8, z + 8 + b.h)
            self.emit(can['sil'], fill=tk['base'])
            self.emit(trunk['sil'], fill=tk['trunk'])
            self.emit(can['sil'], fill=tk['base'])
            self.emit(can['right'], fill='ink@0.12')
            self.emit(can['top'], fill=tk['tree_top'])
            self.emit(can['sil'], stroke=tk['sil'], sw=0.6)
            return
        if b.kind == 'rack':
            r = b.rect
            pr = self.solid(r, z, z + b.h, tk['shade'])
            for zz in range(int(z) + 14, int(z + b.h), 14):        # a shelf line every 14 units
                a, c, e = self.iso(r.x0, r.y1, zz), self.iso(r.x1, r.y1, zz), self.iso(r.x1, r.y0, zz)
                self.emit(([('M', *a), ('L', *c), ('L', *e)], [a, c, e]), stroke=tk['inner'], sw=0.6)
            n = max(1, round((r.x1 - r.x0) / 30))                    # an upright every 30
            for i in range(1, n):
                x = r.x0 + (r.x1 - r.x0) * i / n
                a, c = self.iso(x, r.y1, z), self.iso(x, r.y1, z + b.h)
                self.emit(([('M', *a), ('L', *c)], [a, c]), stroke=tk['inner'], sw=0.6)
            self.finish(pr, tk['sil'], tk['inner'], 0.8)
            return
        face = tk['focal'] if b.focal else tk['shade']
        stroke = 'accent' if b.focal else tk['sil']
        inner = tk['inner_acc'] if b.focal else tk['inner']
        pr = self.solid(b.rect, z, z + b.h, face)
        if b.inset_top:
            self.emit(self.outline(b.rect.inset(3), z + b.h), stroke=inner, sw=0.6)
        self.finish(pr, stroke, inner, 1.0 if b.kind in ('wall', 'building') else 0.8)

    def tag(self, name, sub, at, z, focal):
        """A horizontal tag on an opaque backing, centred on the plan point it names.
        The backing snaps to the 4px grid (at most 2px off the projected point)."""
        x, y = self.iso(at[0], at[1], z)
        wn = text_width(name, 12)
        ws = len(sub) * 8 * 0.62 + len(sub) * 0.64      # the original's budget (tracked 0.08em)
        bw = math.ceil((max(wn, ws) + 16) / 4) * 4
        rx, ry = round((x - bw / 2) / 4) * 4, round((y - 16) / 4) * 4
        tk = self.tk
        self.d.shape(None, rx, ry, bw, 32, fill=tk['base'], stroke='accent' if focal else 'rule', rx=2,
                     stroke_width=0.8, layer='top')
        self.d.text(rx, ry + 4, bw, 14, name, role='node-name', color='accent' if focal else 'ink', align='center')
        self.d.text(rx, ry + 20, bw, 10, sub, role='sublabel', size=8, color='accent' if focal else 'muted', align='center')


# ------------------------------------------------------------------ paint order

def behind(a: Rect, b: Rect) -> bool:
    """a is entirely farther from the viewer than b."""
    e = 1e-6
    return a.x1 <= b.x0 + e or a.y1 <= b.y0 + e


def poly(rect, z0, z1):
    """Screen outline samples of a prism with origin (0, 0), for bounds and overlap tests."""
    ax = Axo(None, 'light', 0, 0)
    n = 24
    return ([ax.point(rect, 135 + 180 * i / n, z1) for i in range(n + 1)]
            + [ax.point(rect, -45 + 180 * i / n, z0) for i in range(n + 1)])


def depth_sort(boxes, z):
    """Topological back-to-front order over boxes whose screen boxes overlap (not x + y)."""
    n = len(boxes)
    bb = []
    for b in boxes:
        p = poly(b.rect, z, z + b.h + (8 if b.kind == 'tree' else 0))
        bb.append((min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)))
    succ = {i: set() for i in range(n)}
    indeg = [0] * n
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            a, b = boxes[i].rect, boxes[j].rect
            ai, bj = bb[i], bb[j]
            overlap = ai[0] < bj[2] and bj[0] < ai[2] and ai[1] < bj[3] and bj[1] < ai[3]
            if overlap and behind(a, b) and not behind(b, a) and j not in succ[i]:
                succ[i].add(j)
                indeg[j] += 1
    key = lambda k: (boxes[k].rect.x0 + boxes[k].rect.y0, boxes[k].rect.x0)
    ready = sorted((i for i in range(n) if indeg[i] == 0), key=key)
    order = []
    while ready:
        i = ready.pop(0)
        order.append(i)
        for j in succ[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                ready.append(j)
        ready.sort(key=key)
    if len(order) != n:
        raise ValueError('boxes form a depth cycle; split one of them')
    return [boxes[i] for i in order]


# ------------------------------------------------------------------ figure

def draw(plan: Plan, skin: str, slug: str) -> Diagram:
    top = plan.plate_t
    pts = poly(plan.plate, 0, top)
    for b in plan.boxes:
        pts += poly(b.rect, top, top + b.h + (8 if b.kind == 'tree' else 0))
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    ox = round(((1000 - (maxx - minx)) / 2 - minx) / 4) * 4      # plate centred on a 1000 canvas
    oy = round((48 - miny) / 4) * 4                               # 48px top margin
    vh = math.ceil((oy + maxy + (72 if plan.caption else 32)) / 4) * 4

    d = Diagram(slug, 1000, vh + TOP_PAD, skin=skin, profile='default')
    d.title(plan.title, eyebrow=EYEBROW)
    ax = Axo(d, skin, ox, oy + TOP_PAD)
    tk = ax.tk

    # Plate, flat marks, centre lines and the focal floor tint sit in the zones layer.
    pr = ax.solid(plan.plate, 0, top, tk['shade'], layer='zones')
    ax.finish(pr, tk['sil'], tk['inner'], 1.2, layer='zones')
    for rect in plan.flats:
        ax.emit(ax.outline(rect, top), fill='ink@0.07', layer='zones')
    for a, b in plan.lines:
        pa, pb = ax.iso(a[0], a[1], top), ax.iso(b[0], b[1], top)
        d.line(pa[0], pa[1], pb[0], pb[1], color='ink@0.25', width=0.8, dashed='6 5', layer='zones')
    for r in plan.rooms:
        if r.focal:
            ax.emit(ax.outline(r.rect, top), fill='accent@0.12', layer='zones')

    tags = []
    for b in depth_sort(plan.boxes, top):
        ax.box(b, top)
        if b.kind == 'building':
            at = b.tag_at or ((b.rect.x0 + b.rect.x1) / 2, (b.rect.y0 + b.rect.y1) / 2)
            tags.append((b.name, b.sub, at, top + b.h, b.focal))
    tags += [(r.name, r.sub, r.tag_at, top, r.focal) for r in plan.rooms]
    for t in tags:          # tags paint after every box
        ax.tag(*t)

    if plan.caption:
        cy = vh - 28 + TOP_PAD           # SVG baseline
        x0 = ox + minx
        k, body = plan.caption
        d.text(x0, cy - 8, snap(text_width(k, 8, mono=True) + 4), 10, k, role='eyebrow', bold=False, color='muted')
        d.text(x0 + 120, cy - 9, snap(text_width(body, 8.5) + 8), 12, body, role='node-name', size=8.5,
               bold=False, italic=True, color='muted')
    return d


# ------------------------------------------------------------------ content: office floor

def office() -> Plan:
    W, D = 360, 240
    walls = (hwall(0, (0, W)) + vwall(0, (6, D))
             + hwall(D - 6, (6, 40), (76, W)) + vwall(W - 6, (6, D - 6))
             + vwall(214, (6, 50), (78, 160), (188, D - 6))
             + hwall(140, (6, 60), (92, 180), (204, 214))
             + vwall(164, (146, D - 6))
             + hwall(100, (220, 290), (318, W - 6)))
    desks = [Box(Rect(col, row, col + 44, row + 24), 10, inset_top=True) for row in (28, 84) for col in (24, 84, 144)]
    furniture = desks + [
        Box(Rect(246, 30, 330, 70), 10, inset_top=True),      # meeting table
        Box(Rect(330, 112, 348, 228), 16),                    # kitchen counter
        Box(Rect(250, 150, 298, 190), 14, inset_top=True),    # café table
        Box(Rect(28, 168, 92, 184), 14),                      # reception desk
    ]
    rooms = [
        Room('Open office', '24 desks', Rect(6, 6, 214, 140), (112, 124)),
        Room('Meeting room', '12 seats', Rect(220, 6, 354, 100), (288, 88), focal=True),
        Room('Kitchen', 'café, lockers', Rect(220, 106, 354, 234), (274, 214)),
        Room('Lobby', 'reception', Rect(6, 146, 164, 234), (96, 214)),
        Room('Booth', '1 person', Rect(170, 146, 214, 234), (192, 206)),
    ]
    return Plan('axonometric-plan', 'Level 3 office · Where the team actually sits',
                plate=Rect(0, 0, W, D, 0), plate_t=6, boxes=walls + furniture, rooms=rooms,
                caption=('FOCAL ROOM', 'Walls cut at desk height so every room reads from one view; '
                                       'the meeting room is the one under discussion.'))


def build(skin='light'):
    plan = office()
    return draw(plan, skin, plan.slug + ('-dark' if skin == 'dark' else ''))


if __name__ == '__main__':
    run(build)
