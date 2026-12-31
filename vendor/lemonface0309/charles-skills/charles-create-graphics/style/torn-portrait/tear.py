#!/usr/bin/env python3
"""Torn portrait: one piece of the collage, torn or cut out of a photograph and placed on the sheet.

    python3 -I tear.py piece <picture> --out <dir>/pic/<name>.png [--sheet 1240x1754]
        [--place FX,FY,AX,AY,ZOOM[,TURN]] [--mirror]
        --shape full | band:TL,TR,BL,BR | split:XT,XB,left|right | rect:X0,Y0,X1,Y1 | poly:"x,y x,y ..."
        [--ends X0,X1] [--rim top:1.2,bottom:0] [--hair 0] [--wander W] [--shadow 0.8]
        [--map mono | none | "#dark,#light" | "#dark,#mid,#light"] [--black 0.02] [--white 0.98]
        [--gamma 1] [--sat 0.6] [--soft 0.06] [--blur 0] [--screen PERIOD,ANGLE] [--grain 7] [--clump 0.5]
        [--rough 1] [--seed N]
    python3 -I tear.py sheet --ink "#hex" --out <dir>/pic/sheet.png [--sheet 1240x1754] [--dust 1] [--seed 1]
        A sheet of coloured paper in the ink, for the ground a tear reveals: a lightness ramp, cloudy mottle, paper
        texture, and fibres and specks of dust in a paler tint of the ink, few, uneven and clustered, as on the
        set's green paper (hairlines 1 to 2 px wide and 0.5 to 3% W long on a 1080 copy). It writes two files and
        prints two <img> lines: the sheet goes first, under every piece; <name>-dust.png (the same marks alone) goes
        over the type printed on the sheet and under the pieces, so the dust crosses the type as on a scan of a
        printed sheet. A flat CSS ground of the ink reads as a screen, not paper.
    python3 -I tear.py tone <dir>/out/piece.png --box X0,Y0,X1,Y1
        The face region's lit tones (90th percentile of L, unsaturated pixels below paper white): every real piece
        prints them at 0.83 to 0.94, a high-key print; at 0.67 to 0.76 a copy reads as a grey studio portrait.

It writes the piece as a PNG with transparency, cropped to the piece, at the render's 2x, and prints the <img> line
that places it on the sheet (CSS px). Stack those lines in piece.html in the order the pieces lie, lowest first, with
the type between them (template/poster.html). Every piece cut from one photograph lines up with the others, because
--place is given in the same fractions for all of them.

--place     the picture point FX,FY (fractions of the picture) lands on the sheet point AX,AY (fractions of the
            sheet). ZOOM is the picture's width in sheet widths (0 = just covers the sheet). TURN is in degrees,
            anticlockwise as seen. A strip of the same photograph laid back larger: same FX,FY, a ZOOM 1.3 to 2 times
            the base's, a TURN of 3 to 6 (up to 21).
--shape     the piece, in sheet fractions:
            full                the whole sheet: the base photograph.
            band:TL,TR,BL,BR    a band across the sheet: its top edge from (0,TL) to (1,TR), its bottom edge from
                                (0,BL) to (1,BR). Both edges torn. It runs off both sides unless --ends X0,X1 tears
                                its ends inside the sheet: each end torn, ragged, 4 to 18 degrees off plumb
                                (the set's eye strip: 2 to 3), the core on one end only (--rim left:,right: to
                                choose).
            split:XT,XB,SIDE    one side (left or right) of a tear that runs from (XT,0) down to (XB,1).
            rect:X0,Y0,X1,Y1    a clean-cut rectangle: a window or a tile. Straight edges, no rim, no shadow.
            poly:"x,y x,y ..."  a scrap: every edge torn.
--rim       the paper core along torn edges, its MEAN width in % of the sheet's width, per edge: top, bottom,
            left, right (a band's ends), edge (a split's tear), all. Give it to ONE long edge of a piece: the
            other shows no white, only the contact shadow (the set's eye strip: a core on top, none below),
            except that on most seeds the core crosses over to it for a short stretch or two where the tear
            turned; where that shows white on a strip's lower edge, tear it again with another --seed.
            The core is grey fibrous paper brightening to a lip a shade darker than white paper (the set's
            peak 228 to 233 against paper 242), its width swinging from almost nothing to twice its mean every 3
            to 10% W, with one or two stretches where it dies out (the tear turned). The set: 0.2 to 3.75
            (the set's eye strip 0.7 to 1).
--hair      a fringe of pale fibres on an edge given no rim (default 0: the bare side of a tear shows no white;
            a fringe there reads as a second deckle).
--wander    how far a torn edge strays from its straight line, in % W, in 2 to 4 slow bends (defaults: a split's
            tear 2.5, a band's edges 0.5). A tear by hand never runs straight.
--shadow    a contact shadow cast down from the piece (light from above), its width in % of the sheet's width.
            Default 0.8 on a band, split or scrap, 0 on full and rect. It darkens what lies below by about 16 to
            24% right at the edge, fading out within about 1% W, uneven where the paper lifts: the set's eye
            strip, measured on a 1080 copy. 0.5 to 1.1; a wider one reads as a drop shadow.
--map       the picture's inks: mono (black and white: L 0.17 to 0.95, never #000 or #fff), none (its own colour),
            or a gradient from darks to lights ("#470f0e,#6c1215" is a dark red monotone; "#91cd1c,#f6f8ef" lime on
            paper). --black and --white are the tones that print as the darkest and lightest stop.
            `none` keeps the photograph's colour, its chroma cut by --sat (default 0.6), its blacks and whites held
            off #000 and #fff.
--gamma     lifts (under 1) or deepens (over 1) the mid-tones before the map, the same value on every piece cut
            from one photograph. With --white 0.8 to 0.85 (lit skin prints at the paper's lightest stop), set it so
            `tone` reads 0.83 to 0.94 over the face (usually 0.75 to 0.85).
--sat       a colour photograph's chroma, as a share of its own (default 0.6): the set's colour is graded, never
            straight from the camera.
--soft      a print's softness, sigma in % W (default 0.06): pores and single hairs don't resolve at 1080 wide.
--blur      lens blur, sigma in % of the sheet's width. Not for a second treatment: a blurred half reads as a
            digital glow. Leave it at 0.
--screen    a halftone of round dots, PERIOD in sheet px (CSS) and ANGLE in degrees; ink is the map's first stop,
            paper its last (10, 45 is a coarse cover screen).
--grain     film grain on this piece's picture only, sigma in levels (default 7, clump 0.5: it still reads as the
            set's 4 to 7 once the poster is seen 780 wide; 0 on flat ink and dot screens). --clump is its lag-1
            correlation. The white core, the shadow and the type stay clean.
--rough     how ragged the torn edges are; 1 is the set's.
--seed      the tear's randomness. By default it comes from --out and --shape, so every piece tears its own way
            and two bands never repeat one tear; give a number only to repeat a tear exactly.
"""
import argparse
import math
import re
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
SCALE = 2                     # the kit renders at 2x
CORE_LIP = np.array([233, 232, 228], np.float32)    # the core's outer lip: a shade under white paper (set: 228-233)
CORE_IN = np.array([182, 183, 178], np.float32)     # the core next to the print: grey fibre in shadow (set: 150-200)


def floats(text, n=None):
    v = [float(x) for x in re.split(r"[,\s]+", text.strip()) if x]
    if n and len(v) not in (n if isinstance(n, tuple) else (n,)):
        sys.exit(f"expected {n} numbers in {text!r}")
    return v


def hexrgb(h):
    h = h.strip().lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def noise1d(n, step, rng):
    """n samples 1 px apart of smooth value noise in [-1, 1], with a lattice point every `step` px."""
    step = max(step, 1.0)
    k = int(math.ceil(n / step)) + 3
    lat = rng.uniform(-1, 1, k)
    x = np.arange(n) / step
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return lat[i] * (1 - f) + lat[i + 1] * f


def gblur(a, r):
    """Gaussian blur of a float array in [0, 255] (PIL blurs 8-bit only, which is fine for masks and shading)."""
    if r <= 0:
        return a
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32)


def gblur_f(a, r):
    """Gaussian blur keeping float precision: through 16-bit-like split into two 8-bit planes."""
    if r <= 0:
        return a
    lo, hi = float(a.min()), float(a.max())
    if hi - lo < 1e-6:
        return a
    n = (a - lo) / (hi - lo) * 255.0
    coarse = np.floor(n)
    fine = (n - coarse) * 255.0
    c = gblur(coarse, r)
    f = gblur(fine, r) / 255.0
    return (c + f) / 255.0 * (hi - lo) + lo


class Edge:
    def __init__(self, p0, p1, name, torn):
        self.p0, self.p1, self.name, self.torn = np.array(p0, float), np.array(p1, float), name, torn


def outline(shape, W, H, ends, rng):
    """The piece's edges in sheet px (2x), traced clockwise as seen (y down), each named for --rim."""
    kind, _, arg = shape.partition(":")
    m = 0.03 * W
    if kind == "full":
        c = [(-m, -m), (W + m, -m), (W + m, H + m), (-m, H + m)]
        return [Edge(c[i], c[(i + 1) % 4], "off", False) for i in range(4)]
    if kind == "band":
        tl, tr, bl, br = floats(arg, 4)
        x0, x1 = ends if ends else (-0.03, 1.03)
        top = lambda x: (tl + (tr - tl) * x) * H
        bot = lambda x: (bl + (br - bl) * x) * H

        def slant(x):       # a torn end: ragged, 4 to 18 degrees off plumb either way (the set's eye strip: 2 to 3)
            if not 0 < x < 1:
                return 0.0
            h = abs(bot(x) - top(x))
            return math.tan(math.radians(rng.uniform(4, 18))) * h / 2 * rng.choice([-1, 1]) / W

        s0, s1 = slant(x0), slant(x1)
        a, b = ((x0 + s0) * W, top(x0 + s0)), ((x1 + s1) * W, top(x1 + s1))
        c, d = ((x1 - s1) * W, bot(x1 - s1)), ((x0 - s0) * W, bot(x0 - s0))
        return [Edge(a, b, "top", True), Edge(b, c, "right", 0 < x1 < 1), Edge(c, d, "bottom", True), Edge(d, a, "left", 0 < x0 < 1)]
    if kind == "split":
        parts = arg.split(",")
        xt, xb, side = float(parts[0]) * W, float(parts[1]) * W, parts[2].strip()
        t, bpt = (xt, -m), (xb, H + m)
        if side == "left":
            return [Edge((-m, -m), t, "off", False), Edge(t, bpt, "edge", True), Edge(bpt, (-m, H + m), "off", False), Edge((-m, H + m), (-m, -m), "off", False)]
        return [Edge(t, (W + m, -m), "off", False), Edge((W + m, -m), (W + m, H + m), "off", False), Edge((W + m, H + m), bpt, "off", False), Edge(bpt, t, "edge", True)]
    if kind == "rect":
        x0, y0, x1, y1 = floats(arg, 4)
        c = [(x0 * W, y0 * H), (x1 * W, y0 * H), (x1 * W, y1 * H), (x0 * W, y1 * H)]
        return [Edge(c[i], c[(i + 1) % 4], "cut", False) for i in range(4)]
    if kind == "poly":
        pts = [floats(p, 2) for p in arg.strip().strip('"').split()]
        pts = [(x * W, y * H) for x, y in pts]
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if area < 0:
            pts = pts[::-1]
        return [Edge(pts[i], pts[(i + 1) % len(pts)], "all", True) for i in range(len(pts))]
    sys.exit(f"unknown --shape {shape!r}")


def rims(text):
    out = {}
    if not text:
        return out
    for part in text.split(","):
        if ":" in part:
            k, v = part.split(":")
            k = k.strip()
            out["*" if k == "all" else k] = float(v)
        else:
            out["*"] = float(part)
    return out


def trace(edges, W, rimw, rough, rng, hair=0.15, wander=None):
    """Two outlines: the paper's edge and the print's edge (inside it by the white core's width).

    A torn edge: slow bends (--wander), a ragged line with no repeating tooth (1/f noise over five scales), loose
    fibres standing out of the lip, and a core that runs the whole tear, lumpy, thinning only at the tear's ends.
    The print's edge shares the tear's shape but not its fine detail, so the core's two sides differ."""
    paper, printed = [], []
    long_rim = max([rimw.get(k, 0.0) for k in ("top", "bottom", "edge", "*")] + [0.0])
    cored_end = "left" if rng.random() < 0.5 else "right"    # a band's ends: the core on one end only

    def stretches(n, L, k_max, lo, hi):
        """0 to k_max stretches along an edge, each lo to hi (fractions of W) long: 1 inside, 0 outside, soft ends."""
        m = np.zeros(n)
        for _ in range(int(rng.integers(0, k_max + 1))):
            ln = rng.uniform(lo, hi) * W
            if ln >= L * 0.8:
                continue
            c = rng.uniform(ln / 2, L - ln / 2)
            x = np.arange(n) / max(n - 1, 1) * L
            m = np.maximum(m, np.clip(1 - np.abs(x - c) / (ln / 2), 0, 1) ** 0.35)
        return m

    for e in edges:
        v = e.p1 - e.p0
        L = float(np.hypot(*v))
        n = max(int(L), 2)
        t = np.linspace(0, 1, n)
        base = e.p0[None, :] + t[:, None] * v[None, :]
        nin = np.array([-v[1], v[0]]) / max(L, 1e-9)          # inward normal of a clockwise outline
        if not e.torn:
            paper.append(base)
            printed.append(base)
            continue
        end = e.name in ("left", "right")
        wv = wander if wander is not None else (2.5 if e.name == "edge" else 0.9 if end else 0.5)
        settle = np.clip(np.minimum(t * L, (1 - t) * L) / (0.05 * W), 0, 1)
        big = wv / 100.0 * W * noise1d(n, L / 2.5 if end else max(0.16 * W, L / 3.2), rng) * settle
        # lumps a few % W long carry the tear's shape; the fine tooth stays small, so it never reads as a zigzag
        shape = rough * W * (0.0032 * noise1d(n, 0.10 * W, rng) + (0.0030 if end else 0.0018) * noise1d(n, 0.035 * W, rng)
                             + 0.0012 * noise1d(n, 0.018 * W, rng))
        fine_p = rough * W * (0.00055 * noise1d(n, 0.012 * W, rng) + 0.00035 * noise1d(n, 0.0042 * W, rng)
                              + 0.00025 * noise1d(n, 0.0016 * W, rng))
        mean = rimw.get(e.name, rimw.get("*", (0.7 * long_rim if e.name == cored_end else 0.0) if end else 0.0)) / 100.0 * W
        fib = np.zeros(n)                                     # loose fibres at a cored lip: few, uneven, clustered
        if mean > 0:
            for c in rng.integers(0, n, rng.poisson(L / (0.022 * W))):
                for cc in (c + rng.normal(0, 0.004 * W, int(rng.integers(1, 4)))).astype(int):
                    if not 0 <= cc < n:
                        continue
                    wd = rng.uniform(0.0005, 0.0014) * W
                    j = np.arange(max(0, int(cc - 3 * wd)), min(n, int(cc + 3 * wd) + 1))
                    hgt = min(rng.lognormal(math.log(0.0012), 0.6), 0.004) * W * rough
                    fib[j] = np.maximum(fib[j], hgt * np.exp(-0.5 * ((j - cc) / wd) ** 2))
            # the width swings from almost nothing to twice the mean every 3 to 10% W, and dies out where the tear turned
            w = mean * np.clip(1.0 + 0.8 * noise1d(n, 0.05 * W, rng) + 0.35 * noise1d(n, 0.015 * W, rng)
                               + 0.18 * noise1d(n, 0.005 * W, rng) + 0.10 * noise1d(n, 0.0018 * W, rng), 0.06, None)
            w = w * (1 - 0.94 * stretches(n, L, 2, 0.02, 0.06))
        elif hair > 0:                                        # a fringe of pale fibres on the bare side, if asked
            w = hair / 100.0 * W * np.clip(1.0 + 1.3 * noise1d(n, 0.025 * W, rng) + 0.5 * noise1d(n, 0.006 * W, rng), 0, None)
        elif long_rim > 0 and not end:                        # the bare side: no white, but where the tear turned
            w = 0.6 * long_rim / 100.0 * W * stretches(n, L, 2, 0.02, 0.05) * np.clip(
                1.0 + 0.5 * noise1d(n, 0.008 * W, rng), 0.1, None)   # the core crosses over for a short stretch
        else:
            w = np.zeros(n)
        w = w * np.clip(np.minimum(t * L, (1 - t) * L) / (0.012 * W), 0, 1)
        fine_q = rough * W * (0.0006 * noise1d(n, 0.009 * W, rng) + 0.00035 * noise1d(n, 0.0025 * W, rng))
        p = base + (big + shape + fine_p - fib)[:, None] * nin[None, :]
        q = base + (big + shape + w + np.where(w > 0, fine_q, fine_p))[:, None] * nin[None, :]
        paper.append(p)
        printed.append(q)
    return np.vstack(paper), np.vstack(printed)


def oklab_l(rgb):
    """OKLab lightness of sRGB values in 0-255."""
    c = np.clip(rgb / 255.0, 0, 1)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = [np.cbrt(c @ np.array(r)) for r in ([0.4122214708, 0.5363325363, 0.0514459929],
                                               [0.2119034982, 0.6806995451, 0.1073969566],
                                               [0.0883024619, 0.2817188376, 0.6299787005])]
    return 0.2104542553 * lms[0] + 0.7936177850 * lms[1] - 0.0040720468 * lms[2]


def raster(pts, box):
    bx, by, bw, bh = box
    im = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(im).polygon([(float(x - bx), float(y - by)) for x, y in pts], fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.55)), np.float32) / 255.0


def apply_map(rgb, spec, black, white, gamma=1.0, sat=0.6):
    y = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    y = np.clip((y - black) / max(white - black, 1e-6), 0, 1) ** gamma
    if spec == "none":                                        # graded colour, its blacks and whites held off the ends
        c = np.clip((rgb - black) / max(white - black, 1e-6), 0, 1) ** gamma
        yy = (0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2])[..., None]
        c = np.clip(yy + (c - yy) * sat, 0, 1)
        return (0.07 + 0.88 * c) * 255.0, y, None
    stops = [hexrgb(h) for h in (["#141513", "#f0f0ec"] if spec == "mono" else spec.split(","))]
    k = len(stops) - 1
    pos = y * k
    i = np.clip(np.floor(pos).astype(int), 0, k - 1)
    f = (pos - i)[..., None]
    S = np.stack(stops)
    out = S[i] * (1 - f) + S[i + 1] * f
    return out, y, stops


def screen(tone, period, angle, ink, paper, box):
    bx, by, bw, bh = box
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    xx += bx
    yy += by
    a = math.radians(angle)
    u = (xx * math.cos(a) + yy * math.sin(a)) / period
    v = (-xx * math.sin(a) + yy * math.cos(a)) / period
    spot = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + 0.5      # 1 at a cell's centre
    g = 1.2 / period
    cover = np.clip((spot - tone) / g + 0.5, 0, 1)[..., None]           # ink where the spot rises above the tone
    return paper[None, None, :] * (1 - cover) + ink[None, None, :] * cover


def grain_field(bw, bh, sigma, clump, rng):
    """Film grain built on the 1x sheet and enlarged to 2x, so a 1080-wide copy measures about sigma."""
    w1, h1 = max(bw // SCALE, 2), max(bh // SCALE, 2)
    g = rng.standard_normal((h1, w1)).astype(np.float32)
    if clump > 0:
        sb = math.sqrt(-1.0 / (4.0 * math.log(min(max(clump, 0.05), 0.95))))
        g = gblur_f(g, sb)
        g = (g - g.mean()) / (g.std() + 1e-6)
    im = Image.fromarray(g).resize((bw, bh), Image.BILINEAR)
    return np.asarray(im, np.float32) * sigma


def cmd_piece(a):
    sw, sh = (int(v) for v in a.sheet.lower().split("x"))
    W, H = sw * SCALE, sh * SCALE
    seed = a.seed if a.seed is not None else zlib.crc32(f"{Path(a.out).name}|{a.shape}".encode())
    rng = np.random.default_rng(seed)
    pic = Image.open(a.picture).convert("RGB")
    if a.mirror:
        pic = pic.transpose(Image.FLIP_LEFT_RIGHT)
    pw, ph = pic.size

    edges = outline(a.shape, W, H, floats(a.ends, 2) if a.ends else None, rng)
    paper_pts, print_pts = trace(edges, W, rims(a.rim), a.rough, rng, a.hair, a.wander)
    if a.shadow is None:                                      # every torn piece lying over another casts one
        a.shadow = 0.8 if a.shape.partition(":")[0] in ("band", "split", "poly") else 0.0
    shadow = a.shadow / 100.0 * W
    pad = int(shadow * 2.5) + 6
    x0, y0 = np.floor(paper_pts.min(0)) - pad
    x1, y1 = np.ceil(paper_pts.max(0)) + pad
    bx, by = int(max(0, x0)), int(max(0, y0))
    bw, bh = int(min(W, x1)) - bx, int(min(H, y1)) - by
    if bw < 2 or bh < 2:
        sys.exit("the piece lies off the sheet")
    box = (bx, by, bw, bh)

    # the picture, placed: picture point F lands on sheet point A, ZOOM sheet widths wide, turned TURN anticlockwise
    p = floats(a.place, (5, 6)) if a.place else [0.5, 0.5, 0.5, 0.5, 0]
    fx, fy, ax, ay, zoom = p[:5]
    turn = p[5] if len(p) > 5 else 0.0
    if zoom <= 0:
        zoom = max(W / pw, H / ph) * pw / W
    s = pw / (zoom * W)
    th = math.radians(turn)
    c, si = math.cos(th), math.sin(th)
    Ax, Ay, Fx, Fy = ax * W, ay * H, fx * pw, fy * ph
    coef = (s * c, -s * si, Fx + s * (c * (bx - Ax) - si * (by - Ay)),
            s * si, s * c, Fy + s * (si * (bx - Ax) + c * (by - Ay)))
    placed = pic.transform((bw, bh), Image.AFFINE, coef, resample=Image.BICUBIC, fillcolor=(128, 128, 128))
    cover = np.asarray(Image.new("L", (pw, ph), 255).transform((bw, bh), Image.AFFINE, coef, resample=Image.BILINEAR, fillcolor=0), np.float32) / 255.0
    rgb = np.asarray(placed, np.float32) / 255.0

    r = (a.blur + (a.soft if not a.screen else 0.0)) / 100.0 * W   # a print's softness, plus any lens blur
    if r > 0:
        rgb = np.stack([gblur_f(rgb[..., k], r) for k in range(3)], -1)

    out, tone, stops = apply_map(rgb, a.map, a.black, a.white, a.gamma, a.sat)
    if a.screen:
        period, angle = floats(a.screen, 2)
        ink, paper = (stops[0], stops[-1]) if stops else (hexrgb("#141513"), hexrgb("#f0f0ec"))
        out = screen(tone, period * SCALE, angle, ink, paper, box)

    a_paper = raster(paper_pts, box)
    a_print = raster(print_pts, box)
    if np.any(paper_pts != print_pts):                       # torn emulsion: a softer, fibrous inner edge
        a_print = np.minimum(gblur(a_print * 255, 0.8) / 255.0, a_paper)

    if a.grain > 0:
        g = grain_field(bw, bh, a.grain, a.clump, rng)
        wgt = 0.55 + 0.45 * (4 * tone * (1 - tone))
        out = out + (g * wgt)[..., None]
        if a.map == "none":                                   # a colour photograph's grain carries a little colour
            out = out + 0.35 * np.stack([grain_field(bw, bh, a.grain, a.clump, rng) for _ in range(3)], -1) * wgt[..., None]

    # a torn print's own edge: a hairline a shade darker where the emulsion stops (a clean cut has none)
    if any(e.torn for e in edges):
        edge = np.clip((1.0 - gblur(a_print * 255, 0.9) / 255.0) * a_print * 2.2, 0, 1)
        out = out * (1 - 0.13 * edge[..., None])

    # the white core: greyer next to the print, brightening to a fibrous lip that shades again at its very edge;
    # lumpy fibre bundles big enough to survive a 780-wide copy; never grained
    core_mask = np.clip(a_paper - a_print, 0, 1)
    near = np.clip(gblur(a_print * 255, max(2.0, 0.006 * W)) / 255.0 * 1.5, 0, 1)

    def unit(sig):
        f = gblur_f(rng.standard_normal((bh, bw)).astype(np.float32), sig)
        return (f - f.mean()) / (f.std() + 1e-6)

    mott = 7.0 * unit(1.2) + 12.0 * unit(0.0016 * W) + 12.0 * unit(0.005 * W)
    lip = np.clip((1.0 - gblur(a_paper * 255, max(1.0, 0.0005 * W)) / 255.0) * 2.4, 0, 1)
    core = CORE_LIP[None, None, :] * (1 - 0.65 * near[..., None]) + CORE_IN[None, None, :] * (0.65 * near[..., None])
    core = np.minimum((core + mott[..., None]) * (1 - 0.12 * lip[..., None]), 238.0)
    rgbp = out * a_print[..., None] + core * core_mask[..., None]
    rgbp = rgbp / np.maximum(a_paper, 1e-4)[..., None]

    # the contact shadow: cast down, outside the paper only; a soft grey that darkens what lies below by about 16 to
    # 24% at the edge and fades out within about 1% W (the set's eye strip on a 1080 copy), uneven where the paper lifts
    A = a_paper
    if shadow > 0:
        sh_src = np.zeros_like(a_paper)
        dy = max(1, int(round(shadow * 0.2)))
        sh_src[dy:, :] = a_paper[:-dy, :]
        lift = np.clip(0.75 + 0.35 * noise1d(bw, 0.08 * W, rng), 0.35, 1.0)[None, :]
        sh = (0.27 * gblur(sh_src * 255, shadow * 0.55) / 255.0
              + 0.12 * gblur(sh_src * 255, max(1.0, shadow * 0.15)) / 255.0) * lift
        sh = sh * (1 - a_paper)
        A = a_paper + sh
        rgbp = (rgbp * a_paper[..., None]) / np.maximum(A, 1e-4)[..., None]

    inside = a_print > 0.5
    miss = float(((cover < 0.5) & inside).sum()) / max(int(inside.sum()), 1)
    img = np.dstack([np.clip(rgbp, 0, 255), np.clip(A * 255, 0, 255)]).astype(np.uint8)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img, "RGBA").save(a.out, optimize=False, compress_level=3)

    core_px = core_mask > 0.5
    share = float((a_paper > 0.5).sum()) / (W * H)
    bleed = " data-bleed" if a.shape == "full" else ""
    print(f'<img class="tp"{bleed} src="pic/{Path(a.out).name}" style="left:{bx / SCALE:.1f}px;top:{by / SCALE:.1f}px;width:{bw / SCALE:.1f}px" alt="">')
    print(f"check: the piece covers {share * 100:.0f}% of the sheet; white core {core_px.sum() / max(1, (W * H)) * 100:.2f}% of the sheet")
    if not a.screen:
        lt = oklab_l(out[::4, ::4][inside[::4, ::4]].reshape(-1, 3))
        if lt.size:
            print(f"check: this piece's picture: L {np.percentile(lt, 50):.2f} median, {np.percentile(lt, 90):.2f} at its 90th"
                  f" percentile. Measure the finished poster's face with `tear.py tone` (the set: 0.83 to 0.94)")

    if miss > 0.002:
        print(f"PROBLEM the picture does not reach {miss * 100:.1f}% of the piece (grey shows): lower ZOOM or move it")


def cmd_tone(a):
    """The test the set passes and grey copies fail: the face region's lit tones (90th percentile of OKLab L, over
    unsaturated pixels below paper white) print at 0.83 to 0.94 on every real piece; copies at 0.67 to 0.76 read
    as a grey digital studio portrait."""
    im = Image.open(a.poster).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = floats(a.box, 4)
    reg = np.asarray(im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))), np.float32).reshape(-1, 3)[::3]
    c = np.clip(reg / 255.0, 0, 1)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(c @ np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                                [0.0883024619, 0.2817188376, 0.6299787005]]).T)
    lab = lms @ np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                          [0.0259040371, 0.7827717662, -0.8086757660]]).T
    L, C = lab[:, 0], np.hypot(lab[:, 1], lab[:, 2])
    m = (C < 0.05) & (L < 0.95)
    if m.sum() < 100:
        sys.exit("too few unsaturated pixels in the box: give the box over the face")
    p50, p90 = np.percentile(L[m], [50, 90])
    verdict = ("in range" if 0.83 <= p90 <= 0.94 else
               "too grey: rebuild every piece of this photograph with a lower --white, 0.04 at a time (0.60 to 0.70 is"
               " common for a generated photograph), and --black 0.08 to 0.14 to keep the darks at L 0.14 to 0.26"
               if p90 < 0.83 else "too bright: --gamma 1.1")
    print(f"face region: L {p50:.2f} median, {p90:.2f} at the 90th percentile (the set: 0.83 to 0.94): {verdict}")


def cmd_sheet(a):
    """A sheet of coloured paper in the ink: a ramp, clouds, paper texture, and fibres and dust in a paler tint of
    the ink (the set's green paper ramps L 0.674 to 0.742 and carries pale hairlines 1 to 2 px wide and 5 to 30 px
    long on a 957 copy, a few specks, uneven and clustered). It also writes <name>-dust.png, the same marks alone,
    to lay over the type printed on the sheet."""
    sw, sh = (int(v) for v in a.sheet.lower().split("x"))
    W, H = sw * SCALE, sh * SCALE
    rng = np.random.default_rng(a.seed)
    ink = hexrgb(a.ink)

    def field(sig):                                           # smooth noise, std 1, built small and enlarged
        f = max(1, int(sig / 4))
        g = rng.standard_normal((H // f + 2, W // f + 2)).astype(np.float32)
        g = gblur_f(g, max(sig / f, 0.6))
        g = (g - g.mean()) / (g.std() + 1e-6)
        return np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC), np.float32)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = rng.uniform(0, 2 * math.pi)
    ramp = (xx / W - 0.5) * math.cos(ang) + (yy / H - 0.5) * math.sin(ang)
    shade = 1.0 + 0.12 * ramp + 0.06 * field(0.08 * W) + 0.035 * field(0.012 * W) + 0.018 * field(0.0016 * W)
    im = Image.fromarray(np.clip(ink[None, None, :] * shade[..., None], 0, 255).astype(np.uint8))
    dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(dust, "RGBA")
    white = np.array([246, 246, 240], np.float32)

    def tint(lo, hi):                                         # a paler tint of the ink, never white
        k = rng.uniform(lo, hi)
        return tuple(int(v) for v in ink * (1 - k) + white * k)

    # where the marks gather: a few loose clusters plus a thin scatter, so they never sit evenly
    centres = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.04, 0.14) * W) for _ in range(int(rng.integers(5, 10)))]

    def spot():
        if rng.random() < 0.55:
            cx, cy, r = centres[int(rng.integers(len(centres)))]
            return cx + rng.normal(0, r), cy + rng.normal(0, r)
        return rng.uniform(0, W), rng.uniform(0, H)

    for _ in range(int(110 * a.dust)):                        # hairlines: mostly straight, lengths very uneven
        x, y = spot()
        ln = min(rng.lognormal(math.log(0.008), 0.6), 0.03) * W
        th = rng.normal(0, 0.5) if rng.random() < 0.6 else rng.uniform(0, math.pi)
        cur = rng.normal(0, 0.15)
        pts = [(x + math.cos(th + cur * (u - 0.5)) * ln * (u - 0.5), y + math.sin(th + cur * (u - 0.5)) * ln * (u - 0.5))
               for u in np.linspace(0, 1, 6)]
        wd = max(1, int(round(rng.uniform(0.0007, 0.0016) * W)))
        d.line(pts, fill=tint(0.30, 0.70) + (int(rng.uniform(70, 200)),), width=wd)
    for _ in range(int(140 * a.dust)):                        # specks, pale, of very uneven size
        x, y = spot()
        r = min(rng.lognormal(math.log(0.0006), 0.5), 0.0022) * W
        d.ellipse((x - r, y - r, x + r, y + r), fill=tint(0.35, 0.80) + (int(rng.uniform(80, 220)),))
    for _ in range(int(30 * a.dust)):                         # a few dark specks
        x, y = spot()
        r = rng.uniform(0.0004, 0.0010) * W
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * 0.4) for v in ink) + (int(rng.uniform(110, 210)),))
    dust = dust.filter(ImageFilter.GaussianBlur(0.6))
    im = Image.alpha_composite(im.convert("RGBA"), dust).convert("RGB")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.out, optimize=False, compress_level=3)
    dpath = Path(a.out).with_name(Path(a.out).stem + "-dust.png")
    dust.save(dpath, optimize=False, compress_level=3)
    print(f'<img class="tp" data-bleed src="pic/{Path(a.out).name}" style="left:0px;top:0px;width:{sw}px" alt="">')
    print(f'<img class="tp" data-bleed src="pic/{dpath.name}" style="left:0px;top:0px;width:{sw}px" alt="">'
          "   <- over the type printed on the sheet, under the pieces")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet")
    s.add_argument("--ink", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--sheet", default="1240x1754")
    s.add_argument("--dust", type=float, default=1.0)
    s.add_argument("--seed", type=int, default=1)
    t = sub.add_parser("tone")
    t.add_argument("poster")
    t.add_argument("--box", default="0.2,0.2,0.8,0.65")
    p = sub.add_parser("piece")
    p.add_argument("picture")
    p.add_argument("--out", required=True)
    p.add_argument("--sheet", default="1240x1754")
    p.add_argument("--place")
    p.add_argument("--mirror", action="store_true")
    p.add_argument("--shape", default="full")
    p.add_argument("--ends")
    p.add_argument("--rim", default="")
    p.add_argument("--hair", type=float, default=0.0)
    p.add_argument("--wander", type=float)
    p.add_argument("--shadow", type=float, default=None)
    p.add_argument("--map", default="mono")
    p.add_argument("--black", type=float, default=0.02)
    p.add_argument("--white", type=float, default=0.98)
    p.add_argument("--gamma", type=float, default=1.0)
    p.add_argument("--sat", type=float, default=0.6)
    p.add_argument("--soft", type=float, default=0.06)
    p.add_argument("--blur", type=float, default=0.0)
    p.add_argument("--screen")
    p.add_argument("--grain", type=float, default=7.0)
    p.add_argument("--clump", type=float, default=0.5)
    p.add_argument("--rough", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    if a.cmd == "sheet":
        return cmd_sheet(a)
    if a.cmd == "tone":
        return cmd_tone(a)
    if a.shadow is not None and a.shadow > 1.2:
        print("note: the set's contact shadows are 0.5 to 1.1% of the width; a wider one reads as a drop shadow")
    cmd_piece(a)


if __name__ == "__main__":
    main()
