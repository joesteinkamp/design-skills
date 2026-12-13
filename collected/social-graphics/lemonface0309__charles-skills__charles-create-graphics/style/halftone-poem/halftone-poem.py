#!/usr/bin/env python3
"""Halftone poem: the photograph at the sheet's shape, its layers, where the word goes, and the render's measures.

    python3 -I <style>/halftone-poem.py again <dir>/takes/original.png --prompt "Make this photograph again ..." [--name sheet]
    python3 -I <style>/halftone-poem.py fit <dir>/takes/sheet.png --original <dir>/takes/original.png --out <dir>/pic/photo.jpg [--zoom 1]
                                        [--focus 0.5,0.5] [--at 0.5,0.5]
    python3 -I <style>/halftone-poem.py read <dir>/pic/photo.jpg <dir>/pic/matte.png [--word HUSH] [--w 1026] [--y 400]
    python3 -I <style>/halftone-poem.py layers <dir>/pic/photo.jpg <dir>/pic/matte.png --ink "#a8140c" --dot "#e05a4c"
                                        --fade 0.30,0.48 [--speckle] [--period 4.9] [--share 0.30] [--seed N]
    python3 -I <style>/halftone-poem.py check <dir>/out/piece.png

again   Writes the request that makes the sheet's photograph from the ORIGINAL (specs.json beside it, about $0.15; send
        it with this session's image model and save the picture as <name>.png beside it): the same subject and scene
        made again by an image editor, as the set's are: closer, re-posed or re-arranged, in warmer, sunnier light. It
        holds only our own ORIGINAL, never a reference piece.
fit     The photograph cropped to the sheet's 3:4 at 2160 x 2880 (the 1080 x 1440 sheet at 2x), and thumb.jpg beside it:
        the WHOLE ORIGINAL (--original), for the inset: the same scene, not the same picture. --focus is a
        point of the photograph (fractions of it), --at where on the sheet that point goes, --zoom how much larger than
        just covering the sheet. A crop that would run past the photograph is refused.
read    From the fitted photograph and its matte: the subject's top on the sheet, how light and how warm the photograph
        is (graded by --warm, as layers prints it), and three inks from its strongest reds and greens (the word, its
        dots, the small type). With --word: the tracking that
        packs its letters as the set does (data-track), its cap height when its ink is --w wide (default 1026, 95% of
        the sheet), where the couplets and the inset sit on this sheet, where its cap tops go (data-y) so the subject's top lands
        about 45% down the capitals, how much of each letter the subject hides, the fade to give layers, and how each
        ink stands against what lies behind the word's foot. --y tries a cap top of your own (data-y, sheet px from
        the top): use it when read's own place hides too much of a letter.
layers  pic/picture.webp: the photograph warmed a little (--warm, 0.6: cream lights, warm shadows, greens toward olive),
        printed through a soft stochastic grain (--print, 0.25: strongest in the middle tones), whole where the subject
        is; elsewhere it dissolves upward into the paper through a fine stochastic screen (--fade: the ramp's two ends,
        as fractions of the sheet's height): its darker parts come in higher than its light ones, pale soft specks
        first, then deeper ones and winding worms, then the photograph whole, the paper between them hazed with its
        colour. pic/backdrop.png: the mask that puts the word behind the subject. pic/screen.webp: the word's fill, the
        ink broken by lighter dots covering about 30% of it on a screen 4.9 px apart (sheet px) at 67 degrees, their
        rows bending a little, each dot off its place, its size wandering, its edge ragged and soft, as printed;
        --speckle fills it instead with fine lighter specks and no screen (an olive or leaf-green
        word, from grass, leaves or a field). pic/layers.json: what was used, for the render's checks. --seed is taken
        from the photograph unless given.
check   Measures a finished render as the set was measured: the paper's colour and grain, the share of bare paper,
        how heavy the poem is typed, and where the dissolve's first dots start and where the photograph is whole, read
        in the side margins.

The matte comes from the kit's cut-out tool, run on the FITTED photograph so the two line up:
    uv run <kit>/fusion/matte.py <dir>/pic/photo.jpg --out <dir>/work/figure.png --matte <dir>/pic/matte.png --pull 0
When the cut takes in more than the subject (its reflection in water, a second flower), add --box x0,y0,x1,y1: the
part of the photograph, as fractions of it, that the cut looks at.
"""
import argparse
import base64
import io
import json
import math
import os
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

Image.MAX_IMAGE_PIXELS = None
SW, SH = 1080, 1440            # the sheet in CSS px
K = 2                          # pictures are made at 2x
HERE = os.path.dirname(os.path.abspath(__file__))
FACE = os.path.join(HERE, 'fonts', 'DMSerifDisplay-Regular.ttf')
MIN_CAP, TALL = 0.25, 0.26     # capitals shorter than 25% of the width are drawn taller, to 26% (as halftone-poem.js)
FACE_STEM = 0.229              # the face's stems, a share of its capitals: a word drawn taller is stroked to keep it
PAPER = np.array([250, 242, 226], np.float32)   # #faf2e2, the template's paper


def fail(msg):
    sys.exit(f'halftone-poem: {msg}')


def pair(text):
    x, y = (float(v) for v in text.split(','))
    return x, y


# ---- colour: sRGB <-> OKLab / OKLCH ----
def to_lin(c):
    c = np.asarray(c, np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return 255.0 * np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055)


def oklab(rgb):
    r, g, b = np.moveaxis(to_lin(rgb), -1, 0)
    l = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def lab_to_lin(lab):
    L, a, b = np.moveaxis(np.asarray(lab, np.float64), -1, 0)
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                     -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                     -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1)


def lch_hex(L, C, h):
    """An OKLCH colour as hex, its chroma lowered until it fits sRGB."""
    for _ in range(60):
        lin = lab_to_lin([L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h))])
        if lin.min() >= -1e-4 and lin.max() <= 1 + 1e-4:
            break
        C *= 0.95
    rgb = np.round(to_srgb(lin)).astype(int)
    return '#%02x%02x%02x' % tuple(rgb)


def hex_rgb(text):
    t = text.strip().lstrip('#')
    if len(t) != 6:
        fail(f'"{text}" is not a #rrggbb colour')
    return np.array([int(t[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def lch(rgb):
    L, a, b = oklab(np.asarray(rgb, np.float64))
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def warm_grade(rgb, amount=1.0):
    """The sheet's photograph is a re-render of its ORIGINAL in warmer, sunnier light: whites drawn to cream, shadows
    warmed and a little lifted, greens drawn toward olive and a little less acid, blues softened. The set's sheets
    against their insets: highlights b +0.02 to +0.10, never neutral or blue."""
    if amount <= 0:
        return np.asarray(rgb, np.float32)
    lab = oklab(np.asarray(rgb, np.float32))
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    C, h = np.hypot(A, B), np.degrees(np.arctan2(B, A)) % 360
    hi, lo = smoothstep((L - 0.55) / 0.4), smoothstep((0.5 - L) / 0.4)
    g = np.clip(1 - np.abs(h - 140) / 45, 0, 1) * amount            # greens
    bl = np.clip(1 - np.abs(h - 245) / 45, 0, 1) * amount           # blues
    rot = np.radians(-10 * g)                                       # toward yellow
    C2 = C * (1 - 0.12 * g) * (1 - 0.2 * bl)
    h2 = np.radians(h) + rot
    A2 = C2 * np.cos(h2) + amount * (0.005 * hi + 0.008 * lo)
    B2 = C2 * np.sin(h2) + amount * (0.032 * hi + 0.018 * lo + 0.008)
    L2 = L + amount * 0.035 * lo
    out = to_srgb(lab_to_lin(np.stack([L2, A2, B2], -1)))
    return np.clip(out, 0, 255).astype(np.float32)


# ---- pictures ----
def load_pair(photo, matte):
    p = Image.open(photo).convert('RGB')
    m = Image.open(matte).convert('L')
    if p.size != (SW * K, SH * K):
        fail(f'{photo} is {p.size[0]} x {p.size[1]}: make it with `fit` first ({SW * K} x {SH * K})')
    if m.size != p.size:
        m = m.resize(p.size, Image.BILINEAR)
    return p, m


def blur(a, r):
    """Gaussian blur of a float array (any range) through 16-bit-free PIL: scaled into 0-255 per call."""
    lo, hi = float(a.min()), float(a.max())
    if hi - lo < 1e-9:
        return a.copy()
    u8 = Image.fromarray(np.round((a - lo) / (hi - lo) * 255).astype(np.uint8))
    return np.asarray(u8.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 * (hi - lo) + lo


def smooth_noise(h, w, scale, seed):
    """Smooth noise in -1..1, features about `scale` px across."""
    rng = np.random.default_rng(seed)
    gh, gw = max(2, int(h / scale) + 2), max(2, int(w / scale) + 2)
    g = Image.fromarray(np.round((rng.random((gh, gw)) * 255)).astype(np.uint8))
    n = np.asarray(g.resize((w, h), Image.BICUBIC), np.float32) / 255
    return np.clip((n - 0.5) * 2.2, -1, 1)


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def cell_hash(iu, iv, seed):
    v = np.sin(iu * 12.9898 + iv * 78.233 + seed * 37.719) * 43758.5453
    return v - np.floor(v)


def lattice(h, w, period, angle):
    th = math.radians(angle)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (x * math.cos(th) + y * math.sin(th)) / period
    v = (-x * math.sin(th) + y * math.cos(th)) / period
    iu, iv = np.floor(u + 0.5), np.floor(v + 0.5)
    return u - iu, v - iv, iu, iv


def wobbly_lattice(h, w, period, angle, seed):
    """The lattice, its rows bent a little over 40 px so it reads as a printed screen, never a ruled grid."""
    th = math.radians(angle)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x = x + smooth_noise(h, w, 40 * K, seed) * 0.18 * period
    y = y + smooth_noise(h, w, 40 * K, seed + 1) * 0.18 * period
    u = (x * math.cos(th) + y * math.sin(th)) / period
    v = (-x * math.sin(th) + y * math.cos(th)) / period
    iu, iv = np.floor(u + 0.5), np.floor(v + 0.5)
    return u - iu, v - iv, iu, iv


def family(h):
    """The set's inks are reds (crimson, scarlet, rust) or greens (olive to deep teal); no other hue is an ink."""
    if h <= 50 or h >= 345:
        return 'red'
    if 95 <= h <= 190:
        return 'green'
    return None


def erf(x):
    """Abramowitz and Stegun 7.1.26, good to 1.5e-7: numpy has no erf."""
    s = np.sign(x)
    x = np.abs(x)
    t = 1 / (1 + 0.3275911 * x)
    y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return s * y


def maze(h, w, period, seed):
    """Stochastic screen: white noise kept only near one wavelength (`period` px), spread evenly over 0..1. Cut at a
    low level it gives fine separate dots, near half it gives the winding worms of a stochastic print screen, high it
    gives paper-coloured holes: one texture from the first dots to the whole photograph, as in the set's dissolves."""
    rng = np.random.default_rng(seed)
    F = np.fft.rfft2(rng.standard_normal((h, w)).astype(np.float32))
    fy = np.fft.fftfreq(h).astype(np.float32)[:, None]
    fx = np.fft.rfftfreq(w).astype(np.float32)[None, :]
    f0 = 1.0 / period
    ring = np.exp(-((np.sqrt(fx * fx + fy * fy) - f0) ** 2) / (2 * (0.28 * f0) ** 2)).astype(np.float32)
    n = np.fft.irfft2(F * ring, s=(h, w)).astype(np.float32)
    n /= n.std() + 1e-9
    return (0.5 * (1 + erf(n / math.sqrt(2)))).astype(np.float32)


def fade_alpha(cover, screen, soft=0.07):
    """Where the photograph shows through the stochastic screen: a pixel shows when the screen is under its cover
    (0..1), with a soft edge `soft` wide so the dots are round at 2x. cover 0 is bare paper, 1 the whole photograph."""
    a = np.clip((cover - screen) / soft + 0.5, 0, 1)
    return np.where(cover >= 0.999, 1.0, np.where(cover <= 0.001, 0.0, a)).astype(np.float32)


# ---- fit ----
def cmd_fit(a):
    im = Image.open(a.photo).convert('RGB')
    W0, H0 = im.size
    fx, fy = pair(a.focus)
    ax, ay = pair(a.at)
    k = max(SW * K / W0, SH * K / H0) * a.zoom          # output px per photograph px
    cw, ch = SW * K / k, SH * K / k
    left, top = fx * W0 - ax * cw, fy * H0 - ay * ch
    over = {'left': -left, 'top': -top, 'right': left + cw - W0, 'bottom': top + ch - H0}
    bad = {s: v for s, v in over.items() if v > 0.5}
    if bad:
        fail('the crop runs past the photograph (' + ', '.join(f'{s} by {v:.0f} px' for s, v in bad.items()) +
             '): move --at or --focus, or raise --zoom')
    left, top = min(max(left, 0.0), W0 - cw), min(max(top, 0.0), H0 - ch)   # a hair over the edge is rounding
    out = im.resize((SW * K, SH * K), Image.LANCZOS, box=(left, top, left + cw, top + ch))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out.save(a.out, quality=95)
    # the ORIGINAL inset: the whole of the photograph the sheet's was made again from (--original), at 3:4 (another
    # shape is cut to 3:4 at its centre). Every sheet in the set shows the same scene in its inset but not the same
    # picture: the sheet's is the ORIGINAL made again, closer, re-posed or re-arranged, in warmer, sunnier light
    PW, PH = W0, H0                                      # the sheet's photograph, for fit.json
    if a.original:
        im = Image.open(a.original).convert('RGB')
        W0, H0 = im.size
    else:
        print('PROBLEM no --original: the inset would be the sheet\'s own photograph uncropped. Every sheet in the set '
              'shows the ORIGINAL there, and its own photograph is that one made again (closer, re-posed or re-arranged, '
              'warmer): make the sheet\'s photograph from the ORIGINAL with `again`, and give the ORIGINAL as --original')
    if abs(W0 / H0 - 0.75) < 0.01:
        box = (0, 0, W0, H0)
    elif W0 / H0 > 0.75:
        tw = H0 * 0.75
        box = ((W0 - tw) / 2, 0, (W0 + tw) / 2, H0)
    else:
        th = W0 / 0.75
        box = (0, (H0 - th) / 2, W0, (H0 + th) / 2)
    thumb = os.path.join(os.path.dirname(os.path.abspath(a.out)), 'thumb.jpg')
    im.resize((480, 640), Image.LANCZOS, box=box).save(thumb, quality=92)
    with open(os.path.join(os.path.dirname(os.path.abspath(a.out)), 'fit.json'), 'w') as f:
        json.dump({'photo': os.path.abspath(a.photo), 'size': [PW, PH], 'box': [left, top, left + cw, top + ch]}, f)
    print(f'photo  {a.out}: {SW * K} x {SH * K}, from {cw:.0f} x {ch:.0f} px of the {PW} x {PH} photograph at '
          f'{left:.0f},{top:.0f} ({k:.2f} x{"; enlarged past 1.8x: soft at full size" if k > 1.8 else ""})')
    print(f'thumb  {thumb}: the whole {"ORIGINAL" if a.original else "photograph"}'
          f'{"" if box == (0, 0, W0, H0) else ", cut to 3:4 at its centre"}')


# ---- read ----
def subject_top(m1, x0=0, x1=SW, need=4):
    rows = (m1[:, x0:x1] > 0.5).sum(1)
    hit = np.where(rows >= need)[0]
    return int(hit[0]) if len(hit) else None


def inks(photo):
    """Three ink sets from the photograph's strongest colours: the cluster with the most chroma for its area."""
    small = np.asarray(photo.resize((216, 288), Image.BILINEAR), np.float64).reshape(-1, 3)
    lab = oklab(small)
    rng = np.random.default_rng(3)
    cen = lab[rng.choice(len(lab), 8, replace=False)]
    for _ in range(25):
        lab_d = ((lab[:, None, :] - cen[None]) ** 2).sum(2)
        lbl = lab_d.argmin(1)
        cen = np.array([lab[lbl == i].mean(0) if (lbl == i).any() else cen[i] for i in range(len(cen))])
    out = []
    for i, c in enumerate(cen):
        share = float((lbl == i).mean())
        L, C = float(c[0]), float(math.hypot(c[1], c[2]))
        h = math.degrees(math.atan2(c[2], c[1])) % 360
        if share < 0.03 or C < 0.03:
            continue
        out.append((C * math.sqrt(share), share, L, C, h))
    out.sort(reverse=True)
    sets, seen, other = [], [], []
    for score, share, L, C, h in out:
        fam = family(h)
        if fam is None:                                # a blue, a yellow, an ochre or a brown is never the word's ink
            other.append(lch_hex(L, C, h))
            continue
        # the set prints its word as deep and full as the photograph's colour or deeper: a red at L 0.44 to 0.58 with
        # all the chroma it can hold (fuller than the wall or scarf it came from), a green darkened to L 0.23 to 0.43
        # an olive stays mid-deep (GATHER #4D5310, L 0.42); only a teal goes near-black green (DRIFT #072F22, L 0.27).
        # Round 5's olive, deepened like a teal to L 0.25, read as "a flat near-black" and fought its subject
        if fam == 'red':
            Li, Ci = min(max(L + 0.03, 0.46), 0.56), min(max(C * 1.2, 0.18), 0.22)
        elif h < 140:
            Li, Ci = min(max(L - 0.15, 0.38), 0.45), min(max(C, 0.075), 0.10)
        else:
            Li, Ci = min(max(L - 0.3, 0.25), 0.32), min(max(C, 0.045), 0.07)
        lab_i = np.array([Li, Ci * math.cos(math.radians(h)), Ci * math.sin(math.radians(h))])
        if any(np.sqrt(((lab_i - s) ** 2).sum()) < 0.05 for s in seen):
            continue                                   # one colour the photograph is full of is one ink, not three
        seen.append(lab_i)
        sets.append({'from': lch_hex(L, C, h), 'share': share, 'family': fam, 'olive': fam == 'green' and h < 140,
                     'ink': lch_hex(Li, Ci, h),
                     'dot': lch_hex(min(Li + 0.28, 0.82), min(max(Ci * 0.65, 0.05), 0.15), (h + 3) % 360),
                     # typing lightens the small colour about 0.07 (set at 0.39, a red typed at 0.46), so it is set
                     # darker than the set's typed cores (a red's L 0.39 to 0.44, chroma about 0.12; a green's 0.33
                     # to 0.36)
                     'small': (lch_hex(min(max(Li - 0.21, 0.32), 0.36), min(max(Ci * 0.65, 0.12), 0.15), h)
                               if fam == 'red' else lch_hex(min(max(Li - 0.12, 0.25), 0.29), max(Ci * 0.7, 0.045), h))})
        if len(sets) == 3:
            break
    return sets, other


def word_shape(word, wpx, track=0.0):
    """The word's size, cap height, each letter's ink span (x from the word's ink start) and the narrowest gap between
    each pair of neighbours, row by row, when its ink is wpx wide and it is tracked `track` em (as fit.js sets it)."""
    if not os.path.exists(FACE):
        fail(f'no {FACE}: the style folder must keep its fonts/')
    S0 = 400
    font = ImageFont.truetype(FACE, S0)
    text = word.upper().replace(' ', '')
    pad = 100
    Wc, Hc = int(S0 * 1.3 * max(1, len(text))) + 2 * pad, int(S0 * 1.6)
    def ink(t, x):
        img = Image.new('L', (Wc, Hc), 0)
        ImageDraw.Draw(img).text((x, pad), t, font=font, fill=255)
        return np.asarray(img) > 127
    # each letter where its pen starts, kerned against the letter before it and tracked, as the browser sets the word
    masks = [ink(ch, pad + font.getlength(text[:i + 1]) - font.getlength(ch) + i * track * S0) for i, ch in enumerate(text)]
    cols = np.where(np.any(masks, 0).any(0))[0]
    x0, ink_w = cols[0], cols[-1] - cols[0] + 1
    hr = np.where(ink('H', pad).any(1))[0]
    k = wpx / ink_w
    cap = (hr[-1] - hr[0] + 1) * k
    letters, gaps = [], []
    for i, (ch, mk) in enumerate(zip(text, masks)):
        cc = np.where(mk.any(0))[0]
        letters.append((ch, (cc[0] - x0) * k, (cc[-1] - x0 + 1) * k))
        if i:
            a_, b_ = masks[i - 1], mk
            rows = np.where(a_.any(1) & b_.any(1))[0]
            if len(rows):
                right = np.array([np.where(a_[r])[0][-1] for r in rows])
                left = np.array([np.where(b_[r])[0][0] for r in rows])
                gaps.append((text[i - 1] + ch, float((left - right - 1).min()) * k))
    # the set's longer words keep their capitals a quarter of the width tall or more: their letters are drawn narrower.
    # The face's own proportions give a long word short capitals, so the word is drawn taller, as halftone-poem.js does
    tall = TALL * SW / cap if cap < MIN_CAP * SW else 1.0
    # drawn taller, its stems would keep their width while its capitals grow, and it reads as a light Didone (round 5):
    # the sheet strokes it by wt px, filled by the screen, to give back the face's stem share. Each letter grows wt / 2
    # a side, so each pair closes by wt, and the stroked capitals stand (cap + wt) * tall tall from data-y
    wt = (tall - 1) * FACE_STEM * cap
    letters = [(ch, l0 - wt / 2, l1 + wt / 2) for ch, l0, l1 in letters]
    gaps = [(pr, g - wt) for pr, g in gaps]
    return S0 * k, (cap + wt) * tall, letters, tall, gaps, wt


def set_solid(word, wpx):
    """The tracking (em) that packs the word as the set does: its neighbours' serifs nearly touch, the median pair
    about 1.2% of the capitals' height apart and the closest pair 1.5 px apart, never meeting."""
    track = 0.0
    for _ in range(4):
        size, cap, letters, tall, gaps, wt = word_shape(word, wpx, track)
        if not gaps:
            return 0.0
        g = np.array([v for _, v in gaps])
        want = 0.012 * cap / tall
        step = min(np.median(g) - want, g.min() - 1.5)    # px to take out of every pair; the closest pair never meets
        track = round(track - step / size, 4)
        if abs(step) < 0.5:
            break
    return track


def cmd_read(a):
    photo, matte = load_pair(a.photo, a.matte)
    photo = Image.fromarray(np.round(warm_grade(np.asarray(photo, np.float32), a.warm)).astype(np.uint8))   # as layers prints it
    m1 = np.asarray(matte.resize((SW, SH), Image.BILINEAR), np.float32) / 255
    top = subject_top(m1)
    if top is None:
        fail('the matte is empty: no subject was cut')
    cols = np.where(m1[top:top + 40].max(0) > 0.5)[0]
    print(f'subject: its top at y = {top} ({top / SH:.3f} of the height), across x {cols[0]} to {cols[-1]}')
    if top < 0.19 * SH:
        print(f'PROBLEM the subject rises to {top / SH:.3f} of the height, into the top band: the top 18% of the sheet holds '
              f'only the poem and the inset, and the set\'s highest subject stops at 0.20. Refit it lower (fit --zoom and '
              f'--at), or make the photograph again with the subject\'s top lower in the frame')
    for d in (60, 160, 300):
        y = min(SH - 1, top + d)
        c = np.where(m1[y] > 0.5)[0]
        if len(c):
            print(f'         {d} px lower (y = {y}): {len(c)} px of {SW} wide ({100 * len(c) / SW:.0f}%), x {c[0]} to {c[-1]}')
    # the set's photographs are sunlit and light: the lower half averages L 0.47 to 0.71, and at most a fifth of it is
    # darker than L 0.3 (deep shade, black water). A dark one makes a black slab under the word
    low = oklab(np.asarray(photo.resize((270, 360), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)), np.float64))[180:, :, 0]
    print(f'light: the lower half averages L {low.mean():.2f}, {100 * (low < 0.30).mean():.0f}% of it darker than L 0.3 '
          f'(the set: 0.47 to 0.71, at most 21%)')
    if low.mean() < 0.45 or (low < 0.30).mean() > 0.25:
        print('PROBLEM the photograph is too dark: the set\'s are in full sun, light to mid-tone below the word, never a black '
              'slab. Make it again in brighter, warmer light (a sunlit wall, bright water, a pale sky), not shade or dusk')
    if low.mean() > 0.73:
        print('PROBLEM the photograph is too light: near the paper\'s own lightness its dissolve barely shows and the sheet '
              'reads washed out. The set\'s are mid-tone and full in colour below the word (a red wall, teal water, a '
              'green field in sun): make it again with a stronger colour filling the lower half')
    # the set's photographs are re-made in warmer, sunnier light than their ORIGINALs: their lights lean to cream
    # (oklab b +0.02 to +0.10 in the lightest tenth below the word), never neutral or blue-white
    lab = oklab(np.asarray(photo.resize((270, 360), Image.BILINEAR), np.float64))[180:]
    lit = lab[lab[..., 0] >= np.quantile(lab[..., 0], 0.9)]
    print(f'warmth: its lights at oklab b {lit[:, 2].mean():+.3f} (the set: +0.02 to +0.10), graded with --warm {a.warm}')
    if lit[:, 2].mean() < 0.015:
        print('PROBLEM the lights are cool: the set\'s sheets are re-made in warm sun, their whites cream. Make the photograph '
              'again in lower, warmer sun (golden afternoon light), or raise --warm in read and layers alike')
    if lit[:, 2].mean() > 0.105:
        print('PROBLEM the lights are gold, past cream: the set\'s are +0.02 to +0.10. Make it again with "creamy '
              'highlights" and the background\'s own colour named, or lower --warm in read and layers alike')
    # and their greens are fields and leaves in that warm sun: yellow-greens and olives (hue 98 to 115), never an acid
    # lawn green (r3's horse: hue 121, chroma 0.144, L 0.63 below the word)
    flat = lab.reshape(-1, 3)
    C, h = np.hypot(flat[:, 1], flat[:, 2]), np.degrees(np.arctan2(flat[:, 2], flat[:, 1])) % 360
    gr = (h >= 95) & (h <= 190) & (C > 0.05)
    if gr.mean() > 0.1:
        gh, gc, gl = float(np.median(h[gr])), float(np.quantile(C[gr], 0.9)), float(np.median(flat[gr, 0]))
        print(f'greens: {100 * gr.mean():.0f}% of the lower half, hue {gh:.0f}, chroma {gc:.3f}, L {gl:.2f} (the set: hue 98 to '
              f'115, chroma 0.07 to 0.125, L 0.42 to 0.61)')
        if gh > 116 or gc > 0.135 or gl > 0.6:
            print('PROBLEM the greens are acid: the set\'s are yellow-greens and olives in warm, low sun, mid-tone, never a '
                  'bright lawn green. Make the photograph again in golden afternoon light')
    sets, other = inks(photo)
    for i, s in enumerate(sets, 1):
        print(f'inks {i}: a {s["family"]}, from {s["from"]} ({100 * s["share"]:.0f}% of the photograph): --ink {s["ink"]}  '
              f'--dot {s["dot"]}  small type {s["small"]}' + ('  (an olive: add --speckle)' if s.get('olive') else ''))
    if other:
        print(f'      not inks: {", ".join(other)} (the set prints its word only in a red or a green)')
    if not sets:
        print('PROBLEM no red or green in the photograph strong enough for the word: make it again with one (a red wall, '
              'a scarf, leaves, green water)')
    if not a.word:
        return
    track = set_solid(a.word, a.w)
    size, cap, letters, tall, gaps, wt = word_shape(a.word, a.w, track)
    pl = places(a.word)
    high = pl['min_one'] if a.one else pl['min_two']                 # the word's cap tops clear the inset by 22 px
    x0 = (SW - a.w) / 2
    tw = subject_top(m1, int(x0), int(x0 + a.w))
    if tw is None:
        fail('no subject under the word: the matte is empty there')

    def judge(y):
        base = y + cap
        depth = (tw - y) / cap
        hid = []
        for ch, l0, l1 in letters:
            band = m1[int(y):int(base), int(round(x0 + l0)):int(round(x0 + l1))]
            hid.append((ch, float((band > 0.5).mean()) if band.size else 0.0))
        ends, mid = max(hid[0][1], hid[-1][1]), max(h for _, h in hid)
        ok = (0.432 * SH <= base <= 0.538 * SH and ends <= 0.30 and mid <= 0.70 and (0.22 <= depth <= 0.77 or depth < 0)
              and y >= high)
        cost = abs(depth - 0.45) if depth >= 0 else 0.3 + mid
        return {'y': y, 'base': base, 'depth': depth, 'hid': hid, 'ok': ok, 'cost': cost, 'ends': ends, 'mid': mid}

    if a.y is not None:
        j = judge(round(a.y))
    else:
        tries = [judge(y) for y in range(int(0.20 * SH), int(0.35 * SH) + 1, 2)]
        good = [t for t in tries if t['ok']]
        j = min(good, key=lambda t: t['cost']) if good else min(tries, key=lambda t: abs(t['depth'] - 0.45) + t['ends'])
    y, base, depth = j['y'], j['base'], j['depth']
    print(f'word {a.word.upper()}: ink {a.w} px wide from x = {x0:.0f} (data-x {x0:.0f}, data-w {a.w}, data-track {track}), '
          f'size {size:.0f} px, capitals {cap:.0f} px tall ({100 * cap / SW:.1f}% of the width)'
          + (f', drawn {tall:.2f}x taller than the face and stroked {wt:.1f} px to keep its weight (the sheet does the '
             f'same)' if tall > 1 else ''))
    print('      set solid: ' + ', '.join(f'{pr} {g:.0f} px' for pr, g in gaps) + ' apart at the closest (the set\'s '
          'neighbouring serifs nearly touch: give the word data-track ' + f'"{track}")')
    if tall > 1.45:
        print(f'PROBLEM {a.word.upper()} would be drawn {tall:.2f}x taller than the face: past 1.45x its letters read as '
              f'stretched. Choose a word of 4 or 5 letters, or one with narrow letters (I, L, T, F, E)')
    print(f'      data-y {y}: cap tops at {y / SH:.3f}, baseline {base:.0f} ({base / SH:.3f}) of the height. The subject\'s '
          f'top over the word is at y = {tw}, {100 * depth:.0f}% down the capitals')
    print('      hidden by the subject: ' + ', '.join(f'{ch} {100 * h:.0f}%' for ch, h in j['hid']))
    if depth < 0 and j['ok']:
        print(f'      the subject rises {y - tw:.0f} px above the word and stays thin where it crosses: a stem or a branch')
    if not j['ok']:
        why = []
        if 0 <= depth < 0.22 or 0.77 < depth:
            why.append(f'its top is {100 * depth:.0f}% down the capitals (22 to 77%, or rising above the word)')
        if j['ends'] > 0.30:
            why.append(f'it hides {100 * j["ends"]:.0f}% of the first or last letter (30% at most)')
        if j['mid'] > 0.70:
            why.append(f'it hides {100 * j["mid"]:.0f}% of a letter (70% at most)')
        if not 0.432 * SH <= base <= 0.538 * SH:
            why.append(f'the baseline is at {base / SH:.3f} (0.43 to 0.54)')
        if y < high:
            why.append(f'its cap tops at {y} run into the {"mat" if a.one else "inset"} (they must be at {high:.0f} or '
                       f'lower)')
        print('      PROBLEM no place for the word works with this crop: ' + '; '.join(why) + '.')
        fj = os.path.join(os.path.dirname(os.path.abspath(a.photo)), 'fit.json')
        if os.path.exists(fj):
            fit = json.load(open(fj))
            W0, H0 = fit['size']
            l, t, r, b = fit['box']
            want = 0.27 * SH + 0.45 * cap                      # cap tops at 0.27, the subject's top 45% down them
            oy = (t + tw / SH * (b - t)) / H0                  # the subject's top as a fraction of the photograph
            ya = want / SH
            ch_max = min(oy * H0 / ya if ya > 0 else H0, (1 - oy) * H0 / (1 - ya), H0, W0 / 0.75)
            base_k = max(SW * K / W0, SH * K / H0)
            z = max(1.0, SH * K / (ch_max * base_k))
            cw = SW * K / (base_k * z)
            fx = min(max((l + r) / 2, cw / 2), W0 - cw / 2) / W0
            if oy * H0 >= ya * (SH * K / (base_k * z)) - 0.5 and z * base_k <= 2.6:
                print(f'      refit so the subject\'s top lands at y = {want:.0f}: fit {fit["photo"]} --out {a.photo} '
                      f'--zoom {z + 0.005:.2f} --focus {fx:.3f},{oy:.3f} --at 0.5,{ya:.3f}; then cut the matte again'
                      f'{" (enlarged %.1fx: soft at full size)" % (z * base_k) if z * base_k > 1.8 else ""}')
            else:
                print('      the photograph has too little above or below its subject to move it there: make a new one with '
                      'the subject\'s top about a third of the way down the frame and more of it below')
    # the set's dissolve, read in the side margins: the first dots from 0.32 to 0.40 of the height, near the cap tops,
    # and the margin covered from 0.37 to 0.51, about two thirds down the capitals; its haze then runs on, deepening
    # to the photograph's full colour a fifth to a quarter of the height below the first dots. Measured on renders,
    # the ramp's first end sits about 0.03 above the first dots, and the margin is covered about 0.42 of the way down it
    first = min(max(y / SH + 0.2 * cap / SH, 0.36), 0.39)
    whole = min(max((y + 0.65 * cap) / SH, first + 0.05), 0.50)
    f0 = first - 0.03
    f1 = f0 + min(max((whole - f0) / 0.42, 0.23), 0.30)
    print(f'      fade: --fade {f0:.2f},{f1:.2f} (the ramp\'s two ends; the eye reads the first dots about 0.03 lower, near '
          f'{first:.2f}, the margin covered near {whole:.2f}, and the haze deepening to full colour by {f1:.2f}: the set '
          f'has the first two at 0.32 to 0.40 and 0.37 to 0.51, near the cap tops and about two thirds down the '
          f'capitals. `check` measures them on the render)')
    # what the word's foot stands on once the fade is made: the photograph's colour mixed with the paper's as its dots
    # thin out, outside the subject. The foot is where the photograph is densest, so it is where a word vanishes
    p1 = np.asarray(photo.resize((SW, SH), Image.BILINEAR), np.float64)
    ya, yb, xa, xb = int(base - 0.2 * cap), int(base), int(x0), int(x0 + a.w)
    rows = (np.arange(ya, yb) + 0.5) / SH
    cov = smoothstep((rows - f0) / (f1 - f0)) ** 1.4
    cov = (cov + (1 - cov) * 0.3 * cov)[:, None, None]       # the dots and the tint between them, as layers makes them
    seen = p1[ya:yb, xa:xb] * cov + np.array([250, 242, 226], np.float64) * (1 - cov)
    sel = m1[ya:yb, xa:xb] < 0.1
    off = {i: True for i in range(1, len(sets) + 1)}
    if sel.sum() > 500:
        back = seen[sel].mean(0)
        bl = oklab(back)
        hx = '#%02x%02x%02x' % tuple(int(v) for v in back)
        print(f"      behind the word's foot (its lowest fifth), with that fade: {hx} (oklch {bl[0]:.2f} "
              f"{math.hypot(bl[1], bl[2]):.3f})")
        for i, s in enumerate(sets, 1):
            il = oklab(hex_rgb(s['ink']))
            dE = float(np.sqrt(((il - bl) ** 2).sum()))
            off[i] = dE >= 0.10
            note = ('stands off it' if dE >= 0.10 else 'too close: the foot will vanish into the photograph. Take another '
                    'ink, or raise the word (--y) or lower the fade so the foot stands on paper')
            print(f'      inks {i} against it: dL {il[0] - bl[0]:+.2f}, difference {dE:.2f} ({note})')
    # what crosses the word: the subject inside the capitals' band. The set's crosses its word in another value or hue
    # (white petals, white geese, a face); a subject in the ink's own colour fuses with the letters into one shape
    # (round 5's red rose over a red DAWN, round 2's red beret over GAZE)
    cross = m1[int(y):int(base), xa:xb] > 0.5
    if cross.mean() > 0.02:
        px = oklab(p1[int(y):int(base), xa:xb][cross])
        for i, s in enumerate(sets, 1):
            near = float((np.sqrt(((px - oklab(hex_rgb(s['ink']))) ** 2).sum(1)) < 0.10).mean())
            if near > 0.35:
                off[i] = False
            print(f"      inks {i} against the subject where it crosses the word: {100 * near:.0f}% of it within 0.10 "
                  + ('(stands off it)' if near <= 0.35 else '(too close: it fuses with the letters into one shape. Take '
                     'another ink, or a subject in another colour where it crosses)'))
    pick = next((i for i in range(1, len(sets) + 1) if off[i]), None)
    if pick:
        print(f"      the word's ink: inks {pick}, the strongest red or green that stands off the foot's ground and the "
              f"subject (its --dot and small colour come with it)")
    elif sets:
        print("      PROBLEM no ink stands off both the foot's ground and the subject: make the photograph again with the "
              "red or green in its background (a wall, the water, a field), and the subject in another colour")
    print_places(pl, a.one)


def places(word):
    """Where this sheet's couplets and inset sit. The set's never sit in the same place twice: each is drawn from the
    set's own range (measured on its five two-couplet sheets and two one-couplet ones), the same for the same word.
    Also the highest the word's cap tops may go under each form's inset (its label or mat foot, then 22 px of paper)."""
    r = np.random.default_rng(zlib.crc32(word.upper().encode()))
    u = lambda lo, hi: int(round(r.uniform(lo, hi)))
    p = {'iw': u(150, 167), 'ir': u(32, 38), 'it': u(24, 31)}        # the inset: 150 to 167 px wide, 32 to 38 from the right
    p['c1l'], p['c1t'] = u(47, 62), u(97, 119)                       # couplet 1's box: the set's first line ink tops 100 to 122
    p['c2t'] = min(max(p['c1t'] + u(64, 86), 172), 197)              # couplet 2 lower by 64 to 86 px
    p['c2r'] = p['ir'] + p['iw'] + u(23, 43)                         # its longest line ending 23 to 43 px short of the inset
    p['lh'] = u(29, 32)                                              # the line pitch: 29 to 32 px
    p['ol'], p['ot'] = u(58, 66), u(118, 128)
    p['mw'], p['mr'], p['mt'] = u(206, 214), u(42, 48), u(44, 50)
    p['min_two'] = p['it'] + p['iw'] * 4 / 3 + 28 + 22               # the inset, its label under it
    p['min_one'] = p['mt'] + 7 + (p['mw'] - 14) * 4 / 3 + 40 + 22    # the mat, its label in its foot
    return p


def print_places(p, one):
    print('places (the set never puts its couplets and inset in the same place twice: these are drawn from its own '
          'ranges for this word. Paste them into the piece\'s <style>):')
    if one:
        print(f'      one couplet:  #c1 {{ left: {p["ol"]}px; top: {p["ot"]}px; }}  .hp-inset.mat {{ top: {p["mt"]}px; '
              f'right: {p["mr"]}px; width: {p["mw"]}px; }}')
    else:
        print(f'      two couplets: #c1 {{ left: {p["c1l"]}px; top: {p["c1t"]}px; }}  #c2 {{ right: {p["c2r"]}px; top: '
              f'{p["c2t"]}px; }}  .hp-poem {{ line-height: {p["lh"]}px; }}  .hp-inset {{ top: {p["it"]}px; right: '
              f'{p["ir"]}px; width: {p["iw"]}px; }}')


# ---- layers ----
def cmd_layers(a):
    photo, matte = load_pair(a.photo, a.matte)
    W, H = photo.size
    f0, f1 = pair(a.fade)
    if not 0 <= f0 < f1 <= 1:
        fail('--fade is two fractions of the height, the first dots above where the photograph is whole: --fade 0.30,0.50')
    p = warm_grade(np.asarray(photo, np.float32), a.warm)
    m = np.asarray(matte, np.float32) / 255
    # a firmer edge: the cut's faint outer fringe (flyaway hair, a soft petal rim) would carry the old background's
    # light over a dark word as a glow; the set's subjects cross the word with a clean edge
    m = np.clip((m - 0.5) * 1.5 + 0.5, 0, 1)
    if a.seed is None:            # each photograph its own dots and its own wandering edge
        a.seed = int.from_bytes(np.asarray(photo.resize((16, 16), Image.BILINEAR)).tobytes()[:4096:97], 'big') % 9973
    rng = np.random.default_rng(a.seed)
    # a fine colour grain, one sheet px across
    if a.grain > 0:
        g = rng.normal(0, a.grain, (SH, SW, 3)).astype(np.float32)
        g = np.repeat(np.repeat(g, K, 0), K, 1)
        p = np.clip(p + g, 0, 255)
    # the subject's soft edge (hair, petals) loses the old background: each part-clear pixel's own colour is solved
    # from the photograph, its matte and the background measured just outside it (I = aF + (1 - a)B), so strands keep
    # their colour and no rim of sky or wall follows them onto the paper
    bgm = (m < 0.03).astype(np.float32)
    bden = blur(bgm, 10 * K)
    fig = p.copy()
    edge = (m > 0.003) & (m <= 0.97)
    al = np.maximum(m, 0.2)
    for ch in range(3):
        bnum = blur(p[..., ch] * bgm, 10 * K)
        back = np.divide(bnum, bden, out=p[..., ch].copy(), where=bden > 1e-3)
        fore = np.clip((p[..., ch] - (1 - al) * back) / al, 0, 255)
        fig[..., ch] = np.where(edge, fore, p[..., ch])
    # the faintest strands are the least certain: their solved colour drifts to stray hues, so they keep only its value
    grey = (fig @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    w = smoothstep((m - 0.08) / 0.32)[..., None]
    fig = np.where(edge[..., None], fig * w + grey * (1 - w), fig)
    # the fade: a ramp down the sheet whose edge wanders and follows the photograph: its darker parts come in higher
    # and its light parts (a sky, bright water) later, so the edge is the picture's, never a ruled line. The ramp is
    # cut through a stochastic screen, so the first dots are fine and few, then worms, then the photograph whole
    t = (np.arange(H, dtype=np.float32) + 0.5) / H
    wob = smooth_noise(H, W, 90 * K, a.seed + 5) * a.wander + smooth_noise(H, W, 18 * K, a.seed + 6) * a.wander * 0.35
    lum = blur(p @ np.array([0.2126, 0.7152, 0.0722], np.float32), 6 * K) / 255
    band = slice(int(f0 * H), int(f1 * H))
    dark = (1 - lum) - float((1 - lum[band]).mean())
    ramp = smoothstep((t[:, None] + wob + a.follow * dark - f0) / (f1 - f0))
    cover = ramp ** 1.1
    screen = maze(H, W, a.fade_period * K, a.seed + 11)
    # soft specks, not crisp ones: the set's dissolve is a hazy speckle, each speck bled into the paper
    dots = blur(fade_alpha(cover, screen, soft=0.3), 0.4 * K)
    # the first specks are pale, the photograph's colour thinned with the paper's, and they deepen as they thicken;
    # and from the first specks on, the paper between them takes the photograph's colour as a haze: the set's sheets
    # go pink over a red wall, grey-blue under a sky, gold over a field long before the photograph is whole
    ab = dots * (0.5 + 0.5 * cover ** 0.6) + (1 - dots) * a.tint * ramp ** 0.7
    del ramp
    # the solved edge colours are needed only where the old background goes; where the photograph is whole it keeps its
    # own pixels, or the solve draws rims round reflections and along a waterline
    fig = fig * (1 - ab)[..., None] + p * ab[..., None]
    A = m + ab * (1 - m)
    rgb = (fig * m[..., None] + p * (ab * (1 - m))[..., None]) / np.maximum(A, 1e-4)[..., None]
    # the photograph printed: the set runs one coarse print grain through the whole picture, subject and all, and it is
    # the dissolve's own stochastic screen: winding worms in the middle tones, a few lighter specks in the darks and
    # full colours, a few darker ones in the lights. Each pixel moves toward the paper or away from it by how far its
    # colour is from the paper's (chroma counted twice: a full red is all ink), so the mean colour stays the
    # photograph's; the grain is strongest in the middle tones and faint at either end, as a screen prints
    if a.print > 0:
        lp = oklab(PAPER)
        lab = oklab(rgb)
        dl = lab[..., 0] - lp[0]
        dab = np.hypot(lab[..., 1] - lp[1], lab[..., 2] - lp[2])
        cov_p = np.clip(np.sqrt(dl * dl + 4 * dab * dab) / 0.55, 0.03, 0.97).astype(np.float32)
        del lab, dl, dab
        sp = blur(fade_alpha(cov_p, screen, soft=0.25), 0.4 * K)
        amp = a.print * (0.45 + 2.2 * cov_p * (1 - cov_p))
        rgb = rgb + (amp * (cov_p - sp))[..., None] * (PAPER - rgb)
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(A * 255, 0, 255)]).astype(np.uint8)
    d = os.path.dirname(os.path.abspath(a.photo))
    Image.fromarray(out, 'RGBA').save(os.path.join(d, 'picture.webp'), quality=92, alpha_quality=100, method=4)
    # the backdrop mask: white where the word may show (everything but the subject)
    bd = np.dstack([np.full((H, W), 255, np.uint8), np.round((1 - m) * 255).astype(np.uint8)])
    Image.fromarray(bd, 'LA').save(os.path.join(d, 'backdrop.png'), optimize=True)
    # the word's fill: the ink broken by lighter dots
    ink, dot = hex_rgb(a.ink), hex_rgb(a.dot)
    P = a.period * K
    # the lighter dots cover about a third of the letter (the set: 0.29 to 0.37 on five of its sheets), more in some
    # places and less in others, so the word's tone moves like a printed solid, never one flat value
    tone = 0.75 * smooth_noise(H, W, 70 * K, a.seed + 7) + 0.45 * smooth_noise(H, W, 260 * K, a.seed + 8)
    if a.speckle:
        # leaves and grass (GATHER, BLOOM): no screen, the ink speckled with fine lighter specks, a few darker ones
        share = np.clip(0.10 * (1 + 0.45 * tone), 0.04, 0.22)
        da = fade_alpha(share, maze(H, W, 3.2 * K, a.seed + 3), soft=0.1)[..., None]
        dk = fade_alpha(np.full((H, W), 0.04, np.float32), maze(H, W, 3.2 * K, a.seed + 13), soft=0.1)[..., None]
        bright = np.ones((H, W, 1), np.float32)
    else:
        share = np.clip(a.share * (1 + 0.28 * tone), 0.12, 0.6)
        du, dv, iu, iv = wobbly_lattice(H, W, P, a.angle, a.seed + 12)
        du = du - (cell_hash(iu, iv, a.seed + 5) - 0.5) * 0.24       # each dot off its place and its size,
        dv = dv - (cell_hash(iu, iv, a.seed + 6) - 0.5) * 0.24       # as a printed screen, never a ruled grid
        rr = np.sqrt(share / math.pi) * P * (0.78 + 0.44 * cell_hash(iu, iv, a.seed + 4))
        # and ragged, not round, with a soft edge: the press squeezes each dot out of shape and the ink bleeds into it
        rag = smooth_noise(H, W, 1.3 * K, a.seed + 15) * 0.32 * K
        da = np.clip((rr - np.sqrt(du * du + dv * dv) * P + rag) / (1.3 * K) + 0.5, 0, 1)[..., None]
        del rag
        bright = (0.6 + 0.4 * cell_hash(iu, iv, a.seed + 14))[..., None].astype(np.float32)   # some dots fainter
        dk = np.zeros((H, W, 1), np.float32)
    # the ink itself varies in density like press ink, in slow patches
    mott = (1 + 0.07 * smooth_noise(H, W, 60 * K, a.seed + 9) + 0.05 * smooth_noise(H, W, 220 * K, a.seed + 10))[..., None]
    dcol = ink + (dot - ink) * bright
    base = ink * mott * (1 - dk) + ink * 0.72 * dk
    scr = np.clip(base * (1 - da) + dcol * mott * da + rng.normal(0, 2.5, (H, W, 1)), 0, 255).astype(np.uint8)
    Image.fromarray(scr, 'RGB').save(os.path.join(d, 'screen.webp'), quality=94, method=4)
    info = {'sheet': [SW, SH], 'scale': K, 'fade': [f0, f1], 'fade_period': a.fade_period, 'ink': a.ink, 'dot': a.dot, 'period': a.period,
            'angle': a.angle, 'share': a.share, 'speckle': bool(a.speckle), 'follow': a.follow, 'tint': a.tint, 'grain': a.grain,
            'print': a.print, 'warm': a.warm, 'seed': a.seed}
    with open(os.path.join(d, 'layers.json'), 'w') as f:
        json.dump(info, f, indent=1)
    Lk, Ck, hk = lch(ink)
    Ld, Cd, hd = lch(dot)
    print(f'picture.webp  the photograph, printed through the dissolve\'s screen ({a.print}), dissolving from {f0:.2f} to '
          f'{f1:.2f} of the height; the subject whole')
    print(f'backdrop.png  the word shows everywhere but the subject')
    print(f'screen.webp   ink {a.ink} (oklch {Lk:.2f} {Ck:.3f} {hk:.0f}) broken by dots {a.dot} (oklch {Ld:.2f} {Cd:.3f} {hd:.0f}), '
          + ('speckled, about 10% of the letter' if a.speckle else
             f'{a.period} px apart, covering {100 * a.share:.0f}% of the letter at {a.angle} deg'))
    print(f'              seed {a.seed}')
    fam = family(hk)
    if fam is None:
        print(f'PROBLEM the ink\'s hue ({hk:.0f}) is neither a red nor a green: the set prints its word only in those')
    elif fam == 'red' and not (0.435 <= Lk <= 0.585 and Ck >= 0.125):
        print(f'PROBLEM a red ink at oklch {Lk:.2f} {Ck:.3f}: the set\'s reds sit at L 0.44 to 0.58 with chroma 0.13 or more, '
              f'its crimsons and scarlets 0.18 or more (a duller or darker red reads as dusty). Use the ink read gives')
    elif fam == 'green' and not (0.225 <= Lk <= 0.435):
        print(f'PROBLEM a green ink at L {Lk:.2f}: the set\'s greens are deep, L 0.23 to 0.43 (a lighter one reads pale and '
              f'flat). Use the ink read gives')
    if not (0.18 <= Ld - Lk <= 0.40):
        print(f'PROBLEM the dots are {Ld - Lk:.2f} lighter than the ink: the set\'s are 0.2 to 0.36 lighter (fewer and they '
              f'vanish; more and the word turns to polka dots)')
    bare = float((A[::K, ::K] < 0.03).mean())
    print(f'paper         {100 * bare:.0f}% of the sheet is bare paper before the word and the small type go on it '
          f'(the set\'s finished sheets: 26 to 38% bare; `check` measures the render)')


# ---- check ----
# ---- again ----
def cmd_again(a):
    """The sheet's photograph is the ORIGINAL made again, as the set's are: the same subject and scene, closer,
    re-posed or re-arranged, in warmer, sunnier light. Writes the request for an image editor: our own ORIGINAL
    (never a reference piece) with the prompt, to send with this session's image model."""
    src = Image.open(a.original).convert('RGB')
    src.thumbnail((1024, 1024), Image.LANCZOS)
    buf = io.BytesIO()
    src.save(buf, 'JPEG', quality=88)
    uri = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    path = a.specs or os.path.join(os.path.dirname(os.path.abspath(a.original)), 'specs.json')
    specs = {}
    if os.path.exists(path):
        with open(path) as f:
            specs = json.load(f)
    specs[a.name] = {'prompt': a.prompt, 'endpoint': 'fal-ai/nano-banana-pro/edit',
                     'extra': {'image_urls': [uri], 'aspect_ratio': '3:4', 'resolution': '2K'}, 'cost': 0.15}
    with open(path, 'w') as f:
        json.dump(specs, f, indent=1)
    print(f'{path}: "{a.name}" makes {os.path.basename(a.original)} again (about $0.15). Send it with this session\'s '
          f'image model, given only this ORIGINAL, and save the picture as {a.name}.png beside it')
    print('then fit the new picture as the sheet\'s photograph with --original ' + os.path.abspath(a.original))


def cmd_check(a):
    """Measures the finished render the way the set was measured: its paper, the share of bare paper, and where the
    photograph's dots start and where it is whole, read in the side margins (outside the word and the inset)."""
    im = Image.open(a.render).convert('RGB').resize((SW, SH), Image.LANCZOS)
    lab = oklab(np.asarray(im, np.float64))
    top = lab[6:30, 8:SW - 8].reshape(-1, 3)
    paper = np.median(top, 0)
    pL, pC = paper[0], math.hypot(paper[1], paper[2])
    d = np.sqrt(((lab - paper) ** 2).sum(-1))
    share = float((d < 0.025).mean())
    print(f'check: paper oklch {pL:.3f} {pC:.3f}, bare over {100 * share:.0f}% of the sheet (the set: L 0.94 to 0.97, '
          f'chroma 0.02 to 0.05, bare over 26 to 38%)')
    if not 0.93 <= pL <= 0.975 or not 0.015 <= pC <= 0.055:
        print(f'PROBLEM the paper is oklch {pL:.3f} {pC:.3f}: the set\'s is warm ivory to cream, L 0.94 to 0.97 and chroma '
              f'0.02 to 0.05 (#FAF2E2 is 0.963 0.023)')
    if not 0.25 <= share <= 0.40:
        print(f'PROBLEM bare paper covers {100 * share:.0f}% of the sheet: the set\'s cover 26 to 38%. '
              + ('Start the fade lower' if share < 0.25 else 'Start the fade higher') + ', within rule 1\'s heights')
    # the paper's own grain: fine detail left in the bare top band once a 4 px blur is taken out, between the first
    # couplet and the inset or its mat, wherever read put them (the set's sheets 0.8 to 4.8; a flat digital fill is 0)
    g = np.asarray(im.convert('L'), np.float64)
    hp = (g - np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(4)), np.float64))[10:90, 400:800]
    raw = g[10:90, 400:800]
    keep = (raw.max(1) - raw.min(1)) < 40
    if keep.sum() > 5:
        gs = float(hp[keep].std())
        print(f'check: paper grain {gs:.1f} (the set: 0.8 to 4.8 grey levels; a flat fill is 0)')
        if gs < 0.6:
            print('PROBLEM the paper is flat: the set\'s paper has a fine grain and a faint mottle. Keep the template\'s '
                  '<print-paper class="hp-paper"> as the sheet\'s first child')
    # the poem's weight: twice its ink's area over its outline, in the top left where the first couplet hangs (the
    # set's typing: 2.3 to 2.7 px strokes; the face's regular alone types 1.9)
    q = im.convert('L').crop((40, 80, 560, 260))
    q = np.asarray(q.resize((q.width * 4, q.height * 4), Image.BICUBIC), np.float64)
    ink = q < (np.percentile(q, 80) + np.percentile(q, 0.5)) / 2
    pad = np.pad(ink, 1)
    edge = ink & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    if edge.sum() > 200:
        sw = 2 * ink.sum() / edge.sum() / 4
        print(f'check: the poem\'s strokes {sw:.2f} px (the set: 2.3 to 2.7)')
        if sw < 2.2:
            print('PROBLEM the poem is typed too light: keep the style\'s stroke on .hp-poem (the set types with a full '
                  'ribbon, never the thin face alone)')
    # read in the side margins, outside the word and the inset: the first rows where 5% of the margin is no longer
    # paper (the first dots), and where 80% is (the photograph whole), each held for 6 rows
    side = np.concatenate([d[:, 2:24], d[:, SW - 24:SW - 2]], 1) > 0.04
    rows = side.mean(1)
    y0 = int(0.18 * SH)
    first = next((y for y in range(y0, SH) if rows[y:y + 6].min() >= 0.05), None)
    whole = next((y for y in range(first or y0, SH) if rows[y:y + 6].min() >= 0.80), None)
    if first is None or whole is None:
        print('PROBLEM no dissolve read in the side margins: the photograph must reach both side edges below the word')
        return
    print(f'check: fade in the side margins: first dots at {first / SH:.3f}, the photograph whole at {whole / SH:.3f} '
          f'of the height (the set: 0.32 to 0.40, and 0.37 to 0.51)')
    # rule 1's ranges, a hair inside them; a fade outside moves both of --fade's figures by the same amount
    f, wh = first / SH, whole / SH
    move = (0.33 - f if f < 0.325 else 0.39 - f if f > 0.395 else 0) or (0.38 - wh if wh < 0.375 else 0.50 - wh if wh > 0.505 else 0)
    if not 0.325 <= f <= 0.395:
        print(f'PROBLEM the first dots at {f:.3f}: rule 1 starts them from 0.32 to 0.40')
    if not 0.375 <= wh <= 0.505:
        print(f'PROBLEM the photograph whole at {wh:.3f}: rule 1 has it whole from 0.37 to 0.51')
    if move:
        print(f'      move both of --fade\'s figures by {move:+.3f} (later is +), run layers again and render')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fit')
    f.add_argument('photo')
    f.add_argument('--out', required=True)
    f.add_argument('--zoom', type=float, default=1.0)
    f.add_argument('--focus', default='0.5,0.5')
    f.add_argument('--at', default='0.5,0.5')
    f.add_argument('--original')
    r = sub.add_parser('read')
    r.add_argument('photo')
    r.add_argument('matte')
    r.add_argument('--word')
    r.add_argument('--w', type=int, default=1026)
    r.add_argument('--y', type=float)
    r.add_argument('--one', action='store_true')
    r.add_argument('--warm', type=float, default=0.6)
    l = sub.add_parser('layers')
    l.add_argument('photo')
    l.add_argument('matte')
    l.add_argument('--ink', required=True)
    l.add_argument('--dot', required=True)
    l.add_argument('--fade', required=True)
    l.add_argument('--period', type=float, default=4.9)
    l.add_argument('--angle', type=float, default=67)
    l.add_argument('--share', type=float, default=0.30)
    l.add_argument('--tint', type=float, default=0.55)
    l.add_argument('--fade-period', type=float, default=3.5)
    l.add_argument('--follow', type=float, default=0.12)
    l.add_argument('--wander', type=float, default=0.02)
    l.add_argument('--grain', type=float, default=5)
    l.add_argument('--speckle', action='store_true')
    l.add_argument('--print', type=float, default=0.25)
    l.add_argument('--warm', type=float, default=0.6)
    l.add_argument('--seed', type=int, default=None)
    g = sub.add_parser('again')
    g.add_argument('original')
    g.add_argument('--prompt', required=True)
    g.add_argument('--name', default='sheet')
    g.add_argument('--specs')
    c = sub.add_parser('check')
    c.add_argument('render')
    a = ap.parse_args()
    {'fit': cmd_fit, 'read': cmd_read, 'layers': cmd_layers, 'again': cmd_again, 'check': cmd_check}[a.cmd](a)


if __name__ == '__main__':
    main()
