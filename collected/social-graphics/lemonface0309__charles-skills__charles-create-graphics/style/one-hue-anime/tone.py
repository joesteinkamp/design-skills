#!/usr/bin/env python3
"""One-hue anime: the picture printed in one ink, the ground's grit, and a check. python3 -I, Pillow and NumPy.

Every texture is made at the size it is shown in the render (the kit renders at 2x: a 1080 x 1527 sheet comes out
2160 x 3054), so give --width the picture's shown width x 2. Grain or a screen that is resized afterwards changes.

  tone.py cut <pic> --out work/fig.png [--tol 0.10] [--sides tlr] [--islands 0] [--feather 0.7] [--defringe 3]
      Lifts a plain backdrop (asked for in the prompt) off a figure: an RGBA cut-out, so the figure can stand in front
      of the title. Cut first, then print or grade the cut-out: both keep its alpha. The backdrop is flooded in from
      the borders named in --sides (t, b, l, r; tlr by default, so a bust cut by the picture's foot keeps its chest;
      add b only when the backdrop shows along the foot). --islands N also clears enclosed pockets of backdrop of N
      to 40 x N px (the gaps between hair strands: try 60; 0 = off; check that no grey clothing went). --feather (px)
      softens the edge: keep it under 1, since everything round it prints hard. --defringe (px) gives the rim the
      darkest colour beside it (the figure's outline), so no pale halo prints round it over a dark title, and thin
      parts (antennae, hair ends) stay; 0 leaves the rim as cut.

  tone.py print <pic> --out pic/x.png --ink "#1D1717" --width 2160 [--fill none|HEX] [--light none|HEX]
                [--solid 0.30] [--white 0.78] [--merge 0] [--period 0.0035] [--sheet 2160] [--angle 45]
                [--chew 0.5] [--grain 4] [--seed 1]
      MANGA INK. An ink drawing printed as one ink: tones under --solid print solid, tones between --solid and
      --white print as a dot screen whose dots grow with the tone, tones above --white are --light (none = the ground
      shows through). --fill puts a flat colour under the dots (none = the ground). --period is the screen's pitch as
      a share of the SHEET's rendered width, --sheet px (2160 for the 2x render), whatever the picture's own width:
      the set's 0.0023 to 0.0043 is 5 to 9 px. --chew roughens the solids' edges and adds the photocopy's specks
      (0 = clean). --grain (sigma) puts the ground's grain on everything the print lays down, the solid ink included:
      give it the ground's own --sigma (4 on grit, 1 on stock), so the figure's black and the ground's black are one
      grained black with no seam round the hair, and an opaque cut-out never shows as a flatter or grainier patch.
      If the drawing's own paper texture speckles the lit skin, lower --white (0.66). --merge (px) blurs the tone
      before the cut, so hatching and fine lines merge into masses and the ink breaks into shapes, as a frame pushed
      through a hard threshold does: 3 to 6 on a 2160-wide picture.

  tone.py grade <pic> --out pic/x.png --hue "#5A1EA4" --width 2160 [--dark "#1C1818"] [--light "#E2D9EE"]
                [--mid 0.5] [--steps 0] [--grain 5] [--clump 0.9] [--seed 1]
      CEL STILL. The picture's lightness mapped onto --dark (its darkest 1%), --hue (at --mid) and --light (its
      lightest 1%). --steps 4 to 6 posterizes into hard bands first. --grain is film grain (sigma, in 0-255 units)
      on the mid-tones only: it fades to nothing in the darkest and lightest tenth, as in the set.

  tone.py grit --size 2160x3054 --out pic/ground.png --color "#E32727" [--sigma 4] [--clump 0.7] [--blotch 0.03]
               [--specks 0.0015] [--seed 1]
      THE GROUND: a sheet of one colour with clumped grain (sigma 0-255, clumping set by --clump in px), soft blotches
      (--blotch, a share of the colour's lightness) and pale and dark specks. Flat ground: --sigma 0 --blotch 0.
      --sigma 4 is the hue or charcoal ground (press brings it to about 5.5 at 1080 px); stock is --sigma 1.

  tone.py press <render.png> --out <subject>.png [--sigma 3] [--clump 0.7] [--seed N]
      THE PRESS, after the render: one grain through every ink and the paper alike, the darkest black included, as a
      print carries it. In the set the darkest ink measures 1.5 to 15 at 1080 px wide (median 3.5) in 13 of 18; the 5
      flat ones are mostly upscaled or soft files. All of round 2's copies had flat, grain-free ink (0.0 to 0.5) and
      were caught by it. --sigma 3 on the 2x render measures 3.3 at 1080 px on charcoal, the hue and stock alike; the
      ground's grit and the picture's screen keep their own texture under it.

  tone.py check <pressed.png> [--hue HEX] [--ground BOX] [--title BOX] [--picture BOX] [--box BOX ...]
      Run it on the pressed sheet. The sheet's lightness and chroma against the set's limits (PROBLEM past either
      end); the grain in its darkest ink (and with --hue in the hue's flat ink) measured at 1080 px wide, as the
      critics see it (PROBLEM under 1.5: flat ink); with --hue the share of the sheet in that flat ink (the set:
      20-55%, median 35%, on a sheet whose ink is the hue). Each box (x0,y0,x1,y1 as fractions, or px of the 2x render)
      prints the noise (sigma of the fine detail, at full size) and clumping r of one surface: put it inside one
      surface, away from every edge (a box across an edge reads 10 to 20): --ground on plain
      ground, --title inside one letter's stroke, --picture on a mid-tone of the picture.
"""
import argparse, math, sys
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
               [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
               [0.0259040371, 0.7827717662, -0.8086757660]])
M1i, M2i = np.linalg.inv(M1), np.linalg.inv(M2)


def hexrgb(h):
    h = h.strip().lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def lab(rgb):                                   # sRGB 0-255 -> OKLab
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(c @ M1.T) @ M2.T


def rgb(lab_):                                  # OKLab -> sRGB 0-255
    l = np.clip((lab_ @ M2i.T) ** 3 @ M1i.T, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255.0


def load(p, width=None):
    im = Image.open(p)
    im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
    if width and im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    return (a[..., :3], a[..., 3] / 255.0) if a.shape[2] == 4 else (a, None)


def tone_of(px, alpha):                         # the picture's lightness, stretched over its own 1st to 99th percentile
    L = lab(px.reshape(-1, 3))[:, 0].reshape(px.shape[:2])
    m = alpha > 0.5 if alpha is not None else np.ones(L.shape, bool)
    lo, hi = np.percentile(L[m], 1), np.percentile(L[m], 99)
    return np.clip((L - lo) / max(hi - lo, 1e-6), 0, 1)


def noise(shape, clump, rng):                   # grain whose fine detail measures 1 (check's "noise"); clump = blur in px
    n = rng.standard_normal(shape).astype(np.float32)
    if clump > 0:                               # separable Gaussian, in float
        r = max(1, int(math.ceil(clump * 3)))
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / clump) ** 2)
        k = (k / k.sum()).astype(np.float32)
        p = np.pad(n, r, mode='reflect')
        p = sum(k[i] * p[:, i:i + shape[1]] for i in range(2 * r + 1))
        n = sum(k[i] * p[i:i + shape[0], :] for i in range(2 * r + 1))
    return n / max(float((n - box_blur(n, 3)).std()), 1e-6)


def soft(shape, radius, rng):                   # low-frequency noise for blotches, unit sigma
    h, w = shape
    s = max(1, int(radius // 4))
    small = rng.standard_normal((h // s + 2, w // s + 2)).astype(np.float32)
    im = Image.fromarray(((small * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    im = im.resize((w, h), Image.BICUBIC)
    n = np.asarray(im).astype(np.float32) - 128
    return n / max(n.std(), 1e-6)


def save(px, alpha, out):
    px = np.clip(px, 0, 255).astype(np.uint8)
    if alpha is not None:
        Image.fromarray(np.dstack([px, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)]), 'RGBA').save(out)
    else:
        Image.fromarray(px, 'RGB').save(out)
    print(out, f'{px.shape[1]}x{px.shape[0]}')


def cmd_cut(a):
    from collections import deque
    px, _ = load(a.pic)
    L = lab(px.reshape(-1, 3)).reshape(px.shape)
    h, w = L.shape[:2]
    edges = {'t': [(0, x) for x in range(w)], 'b': [(h - 1, x) for x in range(w)],
             'l': [(y, 0) for y in range(h)], 'r': [(y, w - 1) for y in range(h)]}
    starts = [p for k in dict.fromkeys(a.sides.lower()) if k in edges for p in edges[k]]
    if not starts:
        sys.exit('cut: --sides needs one or more of t, b, l, r')
    border = np.array([L[y, x] for y, x in starts])
    near = np.linalg.norm(L - np.median(border, axis=0), axis=2) < a.tol
    seen = np.zeros_like(near)
    q = deque(p for p in starts if near[p])
    for y, x in q:
        seen[y, x] = True
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and near[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    if a.islands > 0:                           # enclosed pockets of backdrop: the gaps between hair strands
        cand, done, cleared = near & ~seen, np.zeros_like(near), 0
        for y0, x0 in zip(*np.nonzero(cand)):
            if done[y0, x0]:
                continue
            comp, i = [(y0, x0)], 0
            done[y0, x0] = True
            while i < len(comp):
                y, x = comp[i]
                i += 1
                for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not done[ny, nx]:
                        done[ny, nx] = True
                        comp.append((ny, nx))
            if a.islands <= len(comp) <= 40 * a.islands:
                ys, xs = zip(*comp)
                seen[list(ys), list(xs)] = True
                cleared += 1
        print(f'{cleared} enclosed pockets of backdrop cleared ({a.islands:g} to {40 * a.islands:g} px each)')
    alpha = np.asarray(Image.fromarray(((~seen) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(a.feather))) / 255.0
    if a.defringe > 0:                          # both sides of the edge take the darkest figure colour beside them
        k = 2 * int(round(a.defringe)) + 1      # (the outline), so the feathered rim never carries the backdrop's grey
        figure = np.where(seen[..., None], 255.0, px)
        darkest = np.asarray(Image.fromarray(np.clip(figure, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(k))).astype(float)
        grow = lambda m: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(k))) > 0
        band = grow(seen) & grow(~seen)
        px = np.where(band[..., None], darkest, px)
    save(px, alpha, a.out)
    print(f'backdrop cleared from {seen.mean():.0%} of the picture')


def cmd_print(a):
    px, alpha = load(a.pic, a.width)
    rng = np.random.default_rng(a.seed)
    t = tone_of(px, alpha)
    h, w = t.shape
    if a.merge > 0:                             # hatching merges into tone before the cut: the ink breaks into shapes
        t = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(a.merge))).astype(float) / 255.0
    if a.chew > 0:                              # photocopy: chewed solid edges and specks where the tone is near a cut
        t = t + noise(t.shape, 1.1, rng) * 0.05 * a.chew + (rng.random(t.shape) < 0.002 * a.chew) * rng.choice([-0.5, 0.5], t.shape)
    p = max(2.0, a.period * a.sheet)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = math.radians(a.angle)
    u, v = xx * math.cos(th) + yy * math.sin(th), -xx * math.sin(th) + yy * math.cos(th)
    spot = 0.5 - (np.cos(2 * np.pi * u / p) + np.cos(2 * np.pi * v / p)) / 4      # 0 at a dot's centre, 1 between dots
    cover = np.clip((a.white - t) / max(a.white - a.solid, 1e-6), 0, 1)
    ink = (t < a.solid) | ((t < a.white) & (spot < cover * 0.98))
    out = np.zeros((h, w, 3))
    op = np.zeros((h, w))
    zones = [((t >= a.solid) & (t < a.white), a.fill), (t >= a.white, a.light)]
    for m, col in zones:
        if col != 'none':
            out[m] = hexrgb(col)
            op[m] = 1
    out[ink] = hexrgb(a.ink)
    op[ink] = 1
    if a.grain > 0:                             # the ground's grain on everything laid down, the solid ink included,
        out += (noise(t.shape, a.clump, rng) * a.grain)[..., None]    # so figure and ground are one grained black
    if alpha is not None:
        op = op * alpha
    if a.fill == 'none' and a.light == 'none' or alpha is not None or op.min() < 1:
        save(out, op, a.out)
    else:
        save(out, None, a.out)
    print(f'ink {ink.mean():.0%} of the picture; screen {p:.1f} px at {a.angle:g} degrees')


def cmd_grade(a):
    px, alpha = load(a.pic, a.width)
    rng = np.random.default_rng(a.seed)
    t = tone_of(px, alpha)
    if a.steps > 1:
        t = np.clip(np.floor(t * a.steps) / (a.steps - 1), 0, 1)
    D, Hh, Li = (lab(hexrgb(c)[None])[0] for c in (a.dark, a.hue, a.light))
    mid = a.mid
    lo = (t < mid)[..., None]
    f1, f2 = (t / mid)[..., None], ((t - mid) / (1 - mid))[..., None]
    out = np.where(lo, D + (Hh - D) * f1, Hh + (Li - Hh) * f2)
    out = rgb(out.reshape(-1, 3)).reshape(out.shape)
    if a.grain > 0:                             # film grain on the mid-tones only: none in the darkest and lightest tenth
        wgt = np.clip(np.sin(np.pi * np.clip((t - 0.1) / 0.8, 0, 1)), 0, 1) ** 0.8
        out = out + (noise(t.shape, a.clump, rng) * a.grain * wgt)[..., None]
    save(out, alpha, a.out)


def cmd_grit(a):
    w, h = (int(v) for v in a.size.lower().split('x'))
    rng = np.random.default_rng(a.seed)
    base = hexrgb(a.color)
    L0 = lab(base[None])[0]
    out = np.broadcast_to(base, (h, w, 3)).astype(np.float32).copy()
    if a.blotch > 0:                            # soft blotches: the stock's lightness wanders by --blotch
        b = soft((h, w), 90, rng) * 0.6 + soft((h, w), 28, rng) * 0.4
        dl = np.zeros((h, w, 3), np.float32)
        dl[..., 0] = b * a.blotch * max(L0[0], 0.15)
        out = rgb((lab(out.reshape(-1, 3)) + dl.reshape(-1, 3))).reshape(h, w, 3).astype(np.float32)
    if a.sigma > 0:
        out += (noise((h, w), a.clump, rng) * a.sigma)[..., None]
    if a.specks > 0:                            # pale and dark specks, a few px each
        m = rng.random((h, w)) < a.specks
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
        sign = np.where(rng.random((h, w)) < 0.5, -1, 1)
        out += (m * sign * rng.uniform(18, 46, (h, w)))[..., None]
    save(out, None, a.out)


def new_seed(a):
    return a.seed if a.seed is not None else int(np.random.default_rng().integers(1, 1000000))


def cmd_press(a):
    px, _ = load(a.render)
    seed = new_seed(a)
    rng = np.random.default_rng(seed)
    save(px + (noise(px.shape[:2], a.clump, rng) * a.sigma)[..., None], None, a.out)
    print(f'pressed: grain {a.sigma:g} (clump {a.clump:g}) through every ink and the paper; seed {seed}')


def box_blur(g, k):
    p = np.pad(g, k // 2, mode='edge')
    c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def lag1(g):
    rs = []
    for u, v in ((g[:, :-1], g[:, 1:]), (g[:-1], g[1:])):
        u, v = u.ravel() - u.mean(), v.ravel() - v.mean()
        d = math.sqrt((u * u).sum() * (v * v).sum())
        rs.append((u * v).sum() / d if d else float('nan'))
    return float(np.mean(rs))


def cmd_check(a):
    im = Image.open(a.render).convert('RGB')
    W, H = im.size
    small = np.asarray(im.resize((W // 4, H // 4), Image.BOX)).astype(float)
    L = lab(small.reshape(-1, 3))
    C, hue = np.hypot(L[:, 1], L[:, 2]), np.degrees(np.arctan2(L[:, 2], L[:, 1])) % 360
    l5, l95, c95 = np.percentile(L[:, 0], 5), np.percentile(L[:, 0], 95), np.percentile(C, 95)
    print(f'{a.render}: {W}x{H}, aspect {W / H:.3f}')
    print(f'  lightness  p5 {l5:.3f} (set 0.10-0.29)   p95 {l95:.3f} (set 0.59-0.93: never above 0.93)'
          + ('   PROBLEM darks too black' if l5 < 0.09 else '') + ('   PROBLEM no dark' if l5 > 0.32 else '')
          + ('   PROBLEM lights too bright' if l95 > 0.93 else '')
          + ('   PROBLEM no lights: give the picture its tint or stock' if l95 < 0.59 else ''))
    print(f'  chroma     p95 {c95:.3f} (set 0.04-0.255: never above 0.255)' + ('   PROBLEM ink too saturated' if c95 > 0.255 else ''))
    print(f'  pure black {np.mean(L[:, 0] < 0.08):.1%}   white {np.mean(L[:, 0] > 0.96):.1%}   (set: 0 in 16 of 18)')
    chrom = C > 0.04
    if chrom.mean() > 0.005:
        hs = hue[chrom]
        hist = np.bincount((hs // 5).astype(int) % 72, minlength=72)
        k = int(np.argmax(np.convolve(np.r_[hist, hist[:12]], np.ones(12), 'valid')[:72]))
        win = np.abs((hs - (k * 5 + 30) + 180) % 360 - 180) <= 30
        centre = round(math.degrees(math.atan2(np.sin(np.radians(hs[win])).mean(), np.cos(np.radians(hs[win])).mean())) % 360)
        near = np.abs((hs - centre + 180) % 360 - 180) <= 30
        print(f'  one hue    {near.mean():.0%} of the chromatic area within 30 deg of h {centre} (set: 93-100%);'
              f' other hues {(~near).sum() / len(L):.1%} of the sheet (set: at most 5.3%)')
    if a.hue:
        share = float(np.mean(np.linalg.norm(L - lab(hexrgb(a.hue)[None])[0], axis=1) < 0.06))
        print(f'  hue ink    {share:.0%} of the sheet within 0.06 of {a.hue} (set 20-55%, median 35%)')
    # the grain in the solid inks, at 1080 px wide as the critics see them (robust: sparse wear marks don't count)
    s1 = im.resize((1080, round(H * 1080 / W)), Image.LANCZOS)
    a1 = np.asarray(s1).astype(float)
    g1 = a1 @ np.array([0.2126, 0.7152, 0.0722])
    hf = g1 - box_blur(g1, 3)
    inside = lambda m: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(11))) > 0
    dense = lambda v: 1.4826 * float(np.median(np.abs(v - np.median(v))))
    sm = np.asarray(Image.fromarray(np.clip(g1, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float)
    inks = [('dark ink', inside(sm <= np.percentile(sm, 12) + 6))]
    if a.hue:
        L1 = lab(a1.reshape(-1, 3)).reshape(a1.shape)
        inks.append(('hue ink', inside(np.linalg.norm(L1 - lab(hexrgb(a.hue)[None])[0], axis=2) < 0.08)))
    for name, m in inks:
        if m.sum() > 400:
            d = dense(hf[m])
            print(f'  {name:9s}  grain {d:.2f} at 1080 px wide (set 1.5-15, median 3.5)'
                  + ('   PROBLEM flat ink: press the render (tone.py press)' if d < 1.5 else ''))
    g = np.asarray(im).astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    want = {'ground': (lambda n: 3 <= n <= 10, 'grit 4.5-10, or stock 3-4.5, both pressed'),
            'title': (lambda n: n >= 1.5, 'the press grain through the stroke: 1.5 or more'),
            'picture': (lambda n: True, 'its screen or its mid-tone grain')}
    named = [(k, getattr(a, k)) for k in ('ground', 'title', 'picture') if getattr(a, k)] + [('box', b) for b in a.box or []]
    seen_n = {}
    for name, b in named:
        v = [float(x) for x in b.split(',')]
        if max(v) <= 1:
            v = [v[0] * W, v[1] * H, v[2] * W, v[3] * H]
        x0, y0, x1, y1 = (int(round(x)) for x in v)
        p = g[y0:y1, x0:x1]
        n = float((p - box_blur(p, 3)).std())
        seen_n[name] = n
        verdict = ''
        if name in want:
            ok, text = want[name]
            verdict = f'   ({text})' + ('' if ok(n) else '   PROBLEM')
        print(f'  {name} {x0},{y0},{x1},{y1}: noise {n:.2f}, clumping r {lag1(p - box_blur(p, 9)):.2f},'
              f' tone {np.percentile(p, 2):.0f}-{np.percentile(p, 98):.0f}{verdict}')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest='cmd', required=True)
s = sub.add_parser('cut'); s.add_argument('pic'); s.add_argument('--out', required=True)
s.add_argument('--tol', type=float, default=0.10); s.add_argument('--feather', type=float, default=0.7)
s.add_argument('--defringe', type=float, default=3); s.add_argument('--sides', default='tlr')
s.add_argument('--islands', type=float, default=0)
s = sub.add_parser('print'); s.add_argument('pic'); s.add_argument('--out', required=True); s.add_argument('--ink', required=True)
s.add_argument('--width', type=int); s.add_argument('--fill', default='none'); s.add_argument('--light', default='none')
s.add_argument('--solid', type=float, default=0.30); s.add_argument('--white', type=float, default=0.78)
s.add_argument('--period', type=float, default=0.0035); s.add_argument('--sheet', type=int, default=2160)
s.add_argument('--angle', type=float, default=45)
s.add_argument('--chew', type=float, default=0.5); s.add_argument('--seed', type=int, default=1)
s.add_argument('--grain', type=float, default=4); s.add_argument('--clump', type=float, default=0.7)
s.add_argument('--merge', type=float, default=0)
s = sub.add_parser('grade'); s.add_argument('pic'); s.add_argument('--out', required=True); s.add_argument('--hue', required=True)
s.add_argument('--width', type=int); s.add_argument('--dark', default='#1C1818'); s.add_argument('--light', default='#E2DCD8')
s.add_argument('--mid', type=float, default=0.5); s.add_argument('--steps', type=int, default=0)
s.add_argument('--grain', type=float, default=5); s.add_argument("--clump", type=float, default=0.7); s.add_argument('--seed', type=int, default=1)
s = sub.add_parser('grit'); s.add_argument('--size', required=True); s.add_argument('--out', required=True); s.add_argument('--color', required=True)
s.add_argument('--sigma', type=float, default=4); s.add_argument("--clump", type=float, default=0.7)
s.add_argument("--blotch", type=float, default=0.03); s.add_argument('--specks', type=float, default=0.0015); s.add_argument('--seed', type=int, default=1)
s = sub.add_parser('press'); s.add_argument('render'); s.add_argument('--out', required=True)
s.add_argument('--sigma', type=float, default=3); s.add_argument('--clump', type=float, default=0.7); s.add_argument('--seed', type=int)
s = sub.add_parser('check'); s.add_argument('render'); s.add_argument('--box', action='append')
s.add_argument('--ground'); s.add_argument('--title'); s.add_argument('--picture'); s.add_argument('--hue')
a = ap.parse_args()
{'cut': cmd_cut, 'print': cmd_print, 'grade': cmd_grade, 'grit': cmd_grit, 'press': cmd_press,
 'check': cmd_check}[a.cmd](a)
