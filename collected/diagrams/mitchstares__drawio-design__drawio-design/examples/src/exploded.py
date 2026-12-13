"""Exploded axonometric (app stack): port of diagram-design assets/example-exploded.html.

This file also holds the exploded-view kit that the phone, unboxing, ai-stack and keyboard
examples load. It is a port of the original's scripts/build-exploded-examples.py: the same
parts model, level and gap rule, paint order and label column, emitted as ddio path cells.

Projection: 2:1 dimetric, iso(x, y, z) = (ox + x - y, oy + (x + y) / 2 - z), via the Axo class
of axonometric-plan.py (rounded footprints = straight edges joined by quarter arcs of one
2:1 ellipse). Every coordinate comes from that function; nothing is placed by hand.

draw.io layers used: 'zones' = trace lines (paint under every part); 'nodes' = part faces in
the original's paint order (bottom level first, a container's back half before its contents
and its front walls after them); 'top' = leaders, dots, part labels and the caption.
SVG clip paths do not exist in draw.io: the container floor seen through the cavity is
clipped here in geometry (polygon and polyline clipping against the convex rim opening).
"""
from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from _common import run
from ddio import Diagram, snap, text_width

_spec = importlib.util.spec_from_file_location('axo_kit', Path(__file__).with_name('axonometric-plan.py'))
axo = sys.modules.get('axo_kit')
if axo is None:
    axo = sys.modules['axo_kit'] = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(axo)

EYEBROW = 'Exploded axonometric · Diagram Design'
TOP_PAD = 80          # room for the on-canvas eyebrow and title
WALL, FLOOR = 5, 3    # container wall and floor thickness
LABEL_PITCH = 36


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

    def inset(self, m, r=None):
        return Rect(self.x0 + m, self.y0 + m, self.x1 - m, self.y1 - m, max(0, self.r - m) if r is None else r)


@dataclass
class Part:
    key: str
    name: str
    sub: str
    rect: Rect
    t: float
    kind: str = 'slab'               # slab | housing | grid
    level: int | None = None         # parts sharing a level explode together
    detail: Callable | None = None   # detail(kit, part, z_top, focal) paints top-face detail
    over: bool = False               # True: detail paints after the outline strokes (on top of them)
    grid: Callable | None = None     # grid(kit, part, focal) paints a part made of many small pieces
    z: float = 0


@dataclass
class Figure:
    slug: str
    title: str
    parts: list
    focus: str
    gap_k: float = 0.5
    buttons: bool = False
    caption: tuple | None = None


# ------------------------------------------------------------------ face tones per skin
# Role specs that equal the original's rgba() values in each skin.

def skin_tones(skin):
    if skin == 'light':
        return dict(
            base='#ffffff', shade=(None, 'ink@0.07', 'ink@0.15'),
            focal=('accent@0.10', 'accent@0.20', 'accent@0.32'),
            cavity='ink@0.10', floor='ink@0.04', well='ink@0.14',
            screen='ink', island='ink-strong', chip_top='muted', chip_side='ink',
            sil='ink', inner='ink@0.55', trace='ink@0.30', lead='ink@0.40', lead_acc='accent@0.60',
            inner_acc='accent@0.70', lens='ink', lens_ring='paper@0.35',
            glyph='paper@0.85', glyph_dim='paper@0.40', mod_top='ink@0.12', line_dim='ink@0.30')
    return dict(
        base='paper-2', shade=('ink@0.10', None, 'paper@0.45'),
        focal=('accent@0.18', None, 'paper@0.45'),
        cavity='paper@0.55', floor='paper@0.25', well='paper@0.40',
        screen='ink-strong', island='paper', chip_top='soft', chip_side='paper',
        sil='ink', inner='ink@0.45', trace='ink@0.30', lead='ink@0.40', lead_acc='accent@0.60',
        inner_acc='accent@0.70', lens='ink-strong', lens_ring='ink@0.35',
        glyph='ink@0.85', glyph_dim='ink@0.40', mod_top='ink@0.12', line_dim='ink@0.30')


# ------------------------------------------------------------------ geometry helpers

def clip_polygon(subject, clip):
    """Sutherland-Hodgman: subject polygon clipped by a convex polygon (both lists of points)."""
    def side(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    sign = 1 if sum(side(clip[i], clip[(i + 1) % len(clip)], clip[(i + 2) % len(clip)]) for i in range(len(clip))) > 0 else -1
    out = subject
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            sp, sq = side(a, b, p) * sign, side(a, b, q) * sign
            if sq >= 0:
                if sp < 0:
                    out.append(_cut(p, q, sp, sq))
                out.append(q)
            elif sp >= 0:
                out.append(_cut(p, q, sp, sq))
    return out


def _cut(p, q, sp, sq):
    t = sp / (sp - sq)
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def clip_segment(p, q, clip, sign):
    """Cyrus-Beck: the part of segment p-q inside a convex polygon, as (t0, t1) or None."""
    t0, t1 = 0.0, 1.0
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        fp = ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) * sign
        fq = ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) * sign
        if fp < 0 and fq < 0:
            return None
        if fp < 0:
            t0 = max(t0, fp / (fp - fq))
        elif fq < 0:
            t1 = min(t1, fp / (fp - fq))
    return (t0, t1) if t1 - t0 > 1e-9 else None


def clip_polyline(pts, clip):
    """Runs of a closed sampled outline that fall inside a convex polygon, with exact ends."""
    def side(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    sign = 1 if sum(side(clip[i], clip[(i + 1) % len(clip)], clip[(i + 2) % len(clip)]) for i in range(len(clip))) > 0 else -1
    lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    runs, cur = [], []
    ring = pts + [pts[0]]
    for p, q in zip(ring, ring[1:]):
        c = clip_segment(p, q, clip, sign)
        if c is None:
            if cur:
                runs.append(cur)
                cur = []
            continue
        a, b = lerp(p, q, c[0]), lerp(p, q, c[1])
        if not cur:
            cur = [a]
        cur.append(b)
        if c[1] < 1 - 1e-9:
            runs.append(cur)
            cur = []
    if cur:
        if runs and runs[0][0] == ring[0]:
            runs[0] = cur + runs[0][1:]
        else:
            runs.append(cur)
    return [r for r in runs if len(r) > 1]


# ------------------------------------------------------------------ kit

class Kit:
    """Wraps axonometric-plan's Axo with the exploded view's tones and paint helpers."""

    def __init__(self, d: Diagram | None, skin: str, ox: float, oy: float):
        self.d, self.skin = d, skin
        self.ax = axo.Axo(d, skin, ox, oy)
        self.sk = skin_tones(skin)

    # geometry ------------------------------------------------------
    def iso(self, x, y, z):
        return self.ax.iso(x, y, z)

    def point(self, rect, th, z):
        return self.ax.point(rect, th, z)

    def outline(self, rect, z):
        return self.ax.outline(rect, z)

    def prism(self, rect, z0, z1):
        pr = self.ax.prism(rect, z0, z1)
        rt, rb = self.point(rect, -45, z1), self.point(rect, -45, z0)
        n = 24
        pr['poly'] = ([self.point(rect, 135 + 180 * i / n, z1) for i in range(n + 1)]
                      + [self.point(rect, -45 + 180 * i / n, z0) for i in range(n + 1)])
        pr['rx'] = rt[0]
        pr['anchor'] = (rt[0], (rt[1] + rb[1]) / 2)
        return pr

    def sample(self, rect, z, step=2):
        pts = [self.point(rect, th, z) for th in range(0, 360, step)]
        return [p for i, p in enumerate(pts) if i == 0 or abs(p[0] - pts[i - 1][0]) + abs(p[1] - pts[i - 1][1]) > 1e-6]

    def walk(self, rect, a, b, z, pts):
        return self.ax.walk(rect, a, b, z, pts)

    # paint ---------------------------------------------------------
    def fill(self, shape, colour, layer='nodes'):
        if colour:
            self.ax.emit(shape, fill=colour, layer=layer)

    def stroke(self, shape, colour, sw, layer='nodes'):
        self.ax.emit(shape, stroke=colour, sw=sw, layer=layer)

    def poly_shape(self, pts, closed=True):
        cmds = [('M', *pts[0])] + [('L', *p) for p in pts[1:]] + ([('Z',)] if closed else [])
        return cmds, list(pts)

    def seg(self, a, b, colour, sw):
        self.stroke(self.poly_shape([a, b], closed=False), colour, sw)

    def styles(self, focal):
        sk = self.sk
        return (sk['focal'] if focal else sk['shade'], 'accent' if focal else sk['sil'],
                sk['inner_acc'] if focal else sk['inner'])

    def solid(self, rect, z0, z1, tones):
        pr = self.prism(rect, z0, z1)
        self.fill(pr['sil'], self.sk['base'])
        for key, tone in zip(('top', 'left', 'right'), tones):
            self.fill(pr[key], tone)
        return pr

    def finish(self, pr, stroke, inner, sw=1.2):
        self.stroke(pr['edge'], inner, 0.8)
        self.stroke(pr['sil'], stroke, sw)

    def mini(self, rect, z0, z1, tones, stroke, inner, top=None):
        """A small solid inside a part: face tones, an optional top fill, a thin outline."""
        pr = self.solid(rect, z0, z1, tones)
        if top:
            self.fill(pr['top'], top)
        self.stroke(pr['edge'], inner, 0.5)
        self.stroke(pr['sil'], stroke, 0.8)
        return pr

    def chip(self, rect, z0, z1):
        c = self.prism(rect, z0, z1)
        self.fill(c['sil'], self.sk['chip_side'])
        self.fill(c['top'], self.sk['chip_top'])
        return c

    def dot(self, cx, cy, colour, r=2):
        cmds = [('M', cx + r, cy), ('A', r, r, 0, 1, 1, cx - r, cy), ('A', r, r, 0, 1, 1, cx + r, cy), ('Z',)]
        self.ax.emit((cmds, [(cx - r, cy - r), (cx + r, cy + r)]), fill=colour, layer='top')

    # parts ---------------------------------------------------------
    def housing_back(self, p: Part, focal):
        tones, stroke, inner = self.styles(focal)
        sk = self.sk
        z0, z1 = p.z, p.z + p.t
        pr = self.prism(p.rect, z0, z1)
        ir = p.rect.inset(WALL)
        self.fill(pr['sil'], sk['base'])
        self.fill(self.outline(p.rect, z1), sk['base'])
        self.fill(self.outline(p.rect, z1), tones[0])
        self.fill(self.outline(ir, z1), sk['base'])
        self.fill(self.outline(ir, z1), sk['cavity'])
        # clip-path stand-in: the floor outline cut to the rim opening, in geometry
        rim = self.sample(ir, z1)
        floor = self.sample(ir, z0 + FLOOR)
        area = clip_polygon(floor, rim)
        if len(area) > 2:
            self.fill(self.poly_shape(area), sk['base'])
            self.fill(self.poly_shape(area), sk['floor'])
        for run_ in clip_polyline(floor, rim):
            self.stroke(self.poly_shape(run_, closed=False), inner, 0.8)
        self.stroke(self.outline(ir, z1), inner, 0.8)
        pts = []
        back = self.ax._m(self.point(p.rect, 135, z1), pts) + self.walk(p.rect, 135, 315, z1, pts)
        self.stroke((back, pts), stroke, 1.2)
        return pr

    def housing_front(self, p: Part, focal, buttons):
        """Outer walls and the front half of the rim, painted after the parts inside."""
        tones, stroke, inner = self.styles(focal)
        sk = self.sk
        z0, z1 = p.z, p.z + p.t
        r, ir = p.rect, p.rect.inset(WALL)
        pr = self.prism(r, z0, z1)
        P, m, l, w = self.point, self.ax._m, self.ax._l, self.walk
        pts = []
        rim = m(P(r, 135, z1), pts) + w(r, 135, -45, z1, pts) + l(P(ir, -45, z1), pts) + w(ir, -45, 135, z1, pts) + [('Z',)]
        rim = (rim, pts)
        pts = []
        walls = m(P(r, 135, z1), pts) + w(r, 135, -45, z1, pts) + l(P(r, -45, z0), pts) + w(r, -45, 135, z0, pts) + [('Z',)]
        self.fill((walls, pts), sk['base'])
        self.fill(rim, sk['base'])
        self.fill(rim, tones[0])
        self.fill(pr['left'], tones[1])
        self.fill(pr['right'], tones[2])
        if buttons:
            for ya, yb in ((r.y0 + 60, r.y0 + 100), (r.y0 + 112, r.y0 + 132)):
                za, zb = z0 + p.t * 0.35, z0 + p.t * 0.75
                bar = [self.iso(r.x1 + 1.5, ya, zb), self.iso(r.x1 + 1.5, yb, zb),
                       self.iso(r.x1 + 1.5, yb, za), self.iso(r.x1 + 1.5, ya, za)]
                self.fill(self.poly_shape(bar), sk['base'])
                self.stroke(self.poly_shape(bar), inner, 0.8)
        pts = []
        self.stroke((m(P(ir, 135, z1), pts) + w(ir, 135, -45, z1, pts), pts), inner, 0.8)
        self.stroke(pr['edge'], stroke, 1.2)
        pts = []
        front = m(P(r, 135, z1), pts) + l(P(r, 135, z0), pts) + w(r, 135, -45, z0, pts) + l(P(r, -45, z1), pts)
        self.stroke((front, pts), stroke, 1.2)

    def part(self, p: Part, focal):
        if p.kind == 'housing':
            return self.housing_back(p, focal)
        if p.kind == 'grid':
            p.grid(self, p, focal)
            return self.prism(p.rect, p.z, p.z + p.t)   # envelope: declared, not painted
        tones, stroke, inner = self.styles(focal)
        pr = self.solid(p.rect, p.z, p.z + p.t, tones)
        if p.detail and p.over:
            self.finish(pr, stroke, inner)
            p.detail(self, p, p.z + p.t, focal)
            return pr
        if p.detail:
            p.detail(self, p, p.z + p.t, focal)
        self.finish(pr, stroke, inner)
        return pr

    def label(self, p: Part, anchor, col_x, focal):
        sk, d = self.sk, self.d
        ax_, ay = anchor
        d.line(ax_ + 6, ay, col_x - 12, ay, color=sk['lead_acc'] if focal else sk['lead'], width=0.8, layer='top')
        self.dot(ax_, ay, 'accent' if focal else 'ink')
        # SVG baselines: name at ay - 1 (16px, 600), sublabel at ay + 15 (10px mono).
        # Cells snap to the 4px grid; valign middle keeps each baseline within 2px.
        d.text(col_x, round((ay - 17) / 4) * 4, snap(text_width(p.name, 16) + 8), 20, p.name, role='node-name', size=16,
               bold=True, color='ink', valign='middle')
        d.text(col_x, round((ay + 4) / 4) * 4, snap(text_width(p.sub, 10, mono=True) + 8), 16, p.sub, role='sublabel', size=10,
               color='accent' if focal else 'muted', valign='middle')


# ------------------------------------------------------------------ layout

def levels_of(parts):
    idx, current, previous = [], -1, object()
    for p in parts:
        if p.level is None or p.level != previous:
            current += 1
        idx.append(current)
        previous = p.level if p.level is not None else object()
    return idx


def crosses(y, xa, xb, poly):
    xs = []
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 - y) * (y2 - y) < 0:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return any(xs[i] < xb and xs[i + 1] > xa for i in range(0, len(xs) - 1, 2))


def explode(parts, gap_k):
    """Gap = max(k x top-face height, 3 x thickest solid part), rounded up to 4, then raised
    in steps of 4 until no leader crosses another part and labels sit LABEL_PITCH apart."""
    top_h = max((p.rect.x1 - p.rect.x0 + p.rect.y1 - p.rect.y0) / 2 for p in parts)
    tmax = max(p.t for p in parts if p.kind != 'housing')
    gap = math.ceil(max(gap_k * top_h, 3 * tmax) / 4) * 4
    lv = levels_of(parts)
    k0 = Kit(None, 'light', 0, 0)
    while True:
        z = 0
        for k in range(max(lv) + 1):
            members = [p for p, level in zip(parts, lv) if level == k]
            for p in members:
                p.z = z
            z += max(p.t for p in members) + gap
        prs = [k0.prism(p.rect, p.z, p.z + p.t) for p in parts]
        right = max(pr['rx'] for pr in prs) + 48
        bad = False
        for i, pr in enumerate(prs):
            for j, q in enumerate(prs):
                if i != j and crosses(pr['anchor'][1], pr['anchor'][0] + 1, right, q['poly']):
                    if lv[i] == lv[j]:
                        raise ValueError(f'leader of {parts[i].key} crosses {parts[j].key} on one level')
                    bad = True
        ys = sorted((pr['anchor'][1], lv[i], parts[i].key) for i, pr in enumerate(prs))
        for (y1, l1, k1), (y2, l2, k2) in zip(ys, ys[1:]):
            if y2 - y1 < LABEL_PITCH:
                if l1 == l2:
                    raise ValueError(f'labels of {k1} and {k2} collide on one level')
                bad = True
        if not bad:
            return gap
        gap += 4


# ------------------------------------------------------------------ figure

def draw(fig: Figure, skin: str) -> Diagram:
    parts = fig.parts
    explode(parts, fig.gap_k)
    k0 = Kit(None, 'light', 0, 0)
    pts = [pt for p in parts for pt in k0.prism(p.rect, p.z, p.z + p.t)['poly']]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    lead_w, label_w = 64, 240
    left = math.floor((1000 - (maxx - minx + lead_w + label_w)) / 2 / 4) * 4
    ox, oy = round((left - minx) / 4) * 4, round((40 - miny) / 4) * 4
    vh = math.ceil((oy + maxy + (72 if fig.caption else 32)) / 4) * 4
    col_x = math.floor((ox + maxx + lead_w) / 4) * 4

    d = Diagram(fig.slug + ('-dark' if skin == 'dark' else ''), 1000, vh + TOP_PAD, skin=skin, profile='default')
    d.title(fig.title, eyebrow=EYEBROW)
    kit = Kit(d, skin, ox, oy + TOP_PAD)
    sk = kit.sk

    b, t = parts[0], parts[-1]
    for th in (135, -45):     # trace lines through the bottom part's outer corners
        pa, pb = kit.point(b.rect, th, b.z + b.t), kit.point(b.rect, th, t.z)
        d.line(pa[0], pa[1], pb[0], pb[1], color=sk['trace'], width=0.8, dashed='4 3', layer='zones')

    labels = []
    housing = b if b.kind == 'housing' else None
    order = list(range(len(parts)))
    for i in order:
        p = parts[i]
        focal = p.key == fig.focus
        if housing and i == len(parts) - 1:
            kit.housing_front(housing, housing.key == fig.focus, fig.buttons)
        pr = kit.part(p, focal)
        labels.append((p, pr['anchor'], focal))
    for p, anchor, focal in labels:
        kit.label(p, (anchor[0], anchor[1]), col_x, focal)

    if fig.caption:
        cy = vh - 28 + TOP_PAD       # SVG baseline
        key, body = fig.caption
        d.text(left, cy - 8, snap(text_width(key, 8, mono=True) + 4), 10, key, role='eyebrow', bold=False, color='muted')
        d.text(left + 104, cy - 8, snap(text_width(body, 8.5) + 8), 12, body, role='node-name', size=8.5,
               bold=False, italic=True, color='muted')
    return d


# ------------------------------------------------------------------ content: app stack

def figure() -> Figure:
    a = 200
    return Figure(
        slug='exploded', title='App stack · Three layers, one product',
        parts=[Part('data', 'Data', 'postgres, object store', Rect(0, 0, a, a, 12), t=16),
               Part('logic', 'Logic', 'api, workers, queue', Rect(0, 0, a, a, 12), t=16),
               Part('interface', 'Interface', 'web app, mobile', Rect(0, 0, a, a, 12), t=16)],
        focus='logic',
        caption=('FOCAL LAYER', 'Logic is where the product decisions live; the other two layers are swappable.'))


def build(skin='light'):
    return draw(figure(), skin)


if __name__ == '__main__':
    run(build)
