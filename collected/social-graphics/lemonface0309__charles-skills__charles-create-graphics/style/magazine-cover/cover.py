#!/usr/bin/env python3
"""Magazine cover: the photograph's layers, windows, strips and checks, for a cover of any shape.

The sheet is the print-canvas's w x h in CSS px: --sheet WxH on any command, or COVER_SHEET=WxH in the environment
(default 1080x1350, the rounds' 4:5 test sheet). Every layer this writes is the whole sheet at 2x, in register with
pic/photo.png, so a window is a clip of one layer laid over another and lines up with the photograph by
construction. Positions and sizes are shares of the sheet: x and widths of its width W, y and heights of its
height H (a number over 1 is read as sheet px instead).

    python3 -I <style>/cover.py photo --name a --person "..." --pose "..." --crop face|waist|full --clothes "..."
                                [--camera eye|above] [--backdrop "pale grey"] [--specs <dir>/pic/specs.json]
    python3 -I <style>/cover.py fit <photograph> --out <dir>/pic/photo.png [--focus 0.5,0.3] [--at 0.5,0.33]
                                [--zoom 1] [--mirror] [--neutral]
    python3 -I <style>/cover.py treat <dir>/pic/photo.png --as mono|halftone|map|blur --out <dir>/pic/<name>.png
                                [--black 0.19 --white 0.98] [--cell 0.007 --angle 52 --ink "#000" --paper "#fff"
                                --solid 0.22] [--stops "#230356,#FFF9E5"] [--radius 0.012] [--keep-colour]
    python3 -I <style>/cover.py cutout <dir>/pic/<layer>.png --matte <dir>/pic/matte.png --out <dir>/pic/<name>.png
                                [--edge pull|keep] [--floor 0.03] [--ceil 0.96]
    python3 -I <style>/cover.py stretch <dir>/out/piece.png --cut 0.62 --rows 0.07,1 --out <dir>/pic/stretch.png
                                [--to right] [--fade 0.4] [--grey mean] [--onset 0.15] [--ghost 0.04]
    python3 -I <style>/cover.py smear <dir>/pic/figure.png --out <dir>/pic/smear.png [--length 0.35] [--to right]
    python3 -I <style>/cover.py win <layer> --box x,y,w,h [--square] [--turn 45] [--frame] [--handles]
    python3 -I <style>/cover.py strip <source> --feature x0,y0,x1,y1 --at x,y --w 0.24 [--frame]
    python3 -I <style>/cover.py again <dir>/pic/photo-src.png --name <name> --now "<a new pose and crop>"
                                [--prompt "<a whole prompt instead>"] [--aspect 4:5]
    python3 -I <style>/cover.py check <dir>/out/piece.png

photo   Writes the request into pic/specs.json (GPT Image 2.6, $0.25 to $0.65, billed by tokens): a polished studio portrait of an invented person at
        the sheet's aspect. Send it with this session's image model. The light, the backdrop, the retouching and "no grain, no text" are built in; you give
        the person, the pose, the crop and the clothes. Never name or describe a real person.

fit     Crops a photograph to the sheet's shape at 2x (2160 x 2700 on the default sheet), in colour. --focus is a point of the photograph (fractions of it,
        read off `print.mjs grid`), --at is where on the sheet it lands, --zoom how much larger than just covering
        the sheet. Prints where the crop runs past the photograph (it stops at the edge instead), and a backdrop cast
        outside the set's; --neutral takes the backdrop's cast off every grey (a generated grey or white backdrop
        can come out cooler than any of the set's).
treat   One treatment of the whole sheet, in register:
          mono      neutral black and white, its darks at --black and lights at --white (OKLab L). The set's black
                    and white photographs keep lifted darks (hair at L 0.15 to 0.23) and near-white lights.
          halftone  one ink in dots on paper: a screen of --cell W (0.007, the set's 4.9 to 5.25 px at 710 wide),
                    its rows at +-angle degrees; darks under --solid print solid ink (the set's hair), the lights
                    fade to specks. --cell 0.0026 is the set's fine screen on small photographs.
          map       the photograph's tones replaced by colours, darkest first: two stops are a duotone (r3: deep
                    violet to cream), three or more a gradient map (r1: violet, magenta, amber).
          blur      a lens blur of --radius W (0.012 = 13 px), grey unless --keep-colour: the soft base round a
                    sharp window (r12).
cutout  A layer cut out by the person's matte (from the kit's matte.py, run on pic/photo.png): RGBA, for a figure
        on flat ground, a figure in front of a title, or a treated figure. The matte is solid from --ceil up (the
        kit's stops at 254, which leaves the person see-through) and empty under --floor; --edge pull (the default)
        recolours the soft edge from the person's own solid pixels nearby, so no pale fringe of the old backdrop
        shows on a dark ground or over a title; --edge keep for a dot-screen or map layer, whose edge is its own.
stretch r2's pixel-stretch: from the --cut line (a share of W, behind the face) every row's colour is dragged
        straight to the sheet's edge, over everything there (the figure, the ground, the title), between --rows
        (shares of H; r2's slab starts 0.07 H down, just under the title's cap top, so its last letters stream whole),
        flattening by --fade at the edge towards the bands' own mean (r2: rows vary 50 levels at the cut, 31 at the
        edge, round a warm grey). It fades in over --onset W from the cut and leaves --ghost of the picture under it
        (r2: the body's texture falls from 0.025 to 0.001 over 0.62 to 0.78 W). Render the cover once without it, run
        stretch on out/piece.png, lay the layer over the title and the figure and under the small type, render again.
smear   Not r2's device: a blurred ghost under a cut-out read as a filter (round 3). Use stretch.
win     Prints the HTML of a window: the box clipped out of <layer>, in register. --square makes its height its
        width; --turn rotates the box about its centre (the image stays put); --frame adds the thin stroke;
        --handles adds selection handles (r12).
strip   Prints the HTML of a feature strip: the feature (a box of <source> in fractions, the eyes or the lips) shown
        --w wide (a share of W) with its top left at --at. Prints its scale against the face's own and its ratio.
again   Writes the request into pic/specs.json: our own photograph made again by an image editor as another frame of
        the same shoot (another pose, another crop) or another photograph of the same person (another outfit). Send
        it with this session's image model, given only that photograph. Never a reference piece.
check   The render measured against the set's numbers: the sheet's shape, added hues and where they are, grain on
        flat ground, pure black and white, the greys' colour cast.
"""
import argparse
import base64
import io
import json
import math
import os

import numpy as np
from PIL import Image, ImageFilter, ImageOps

Image.MAX_IMAGE_PIXELS = None
K = 2                        # layers are written at 2x


def set_sheet(spec):
    """The sheet, CSS px, from 'WxH' (the print-canvas's w and h)."""
    global SW, SH, LW, LH
    SW, SH = (int(v) for v in spec.lower().split('x'))
    LW, LH = SW * K, SH * K


set_sheet(os.environ.get('COVER_SHEET', '1080x1350'))


def px(v, dim):
    """A share of a sheet side (up to 1) or sheet px (over 1), as sheet px."""
    return v * dim if abs(v) <= 1 else v


# ---------- colour ----------
def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def oklab(rgb):
    """rgb in 0..1 (sRGB), shape (..., 3) -> OKLab."""
    l = srgb_to_lin(rgb)
    M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    lms = np.cbrt(l @ M1.T)
    return lms @ M2.T


def from_oklab(lab):
    M2i = np.array([[1, 0.3963377774, 0.2158037573], [1, -0.1055613458, -0.0638541728], [1, -0.0894841775, -1.2914855480]])
    M1i = np.array([[4.0767416621, -3.3077115913, 0.2309699292], [-1.2684380046, 2.6097574011, -0.3413193965],
                    [-0.0041960863, -0.7034186147, 1.7076147010]])
    lms = (lab @ M2i.T) ** 3
    return lin_to_srgb(lms @ M1i.T)


def hexrgb(h):
    h = h.strip().lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float64)


def load_rgb(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float64) / 255


def save_rgb(a, p):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(p)


def lightness(rgb):
    return oklab(rgb)[..., 0]


def stretch(L, lo=0.5, hi=99.5):
    a, b = np.percentile(L, lo), np.percentile(L, hi)
    return np.clip((L - a) / max(b - a, 1e-6), 0, 1)


def pair(t):
    a, b = (float(v) for v in t.split(','))
    return a, b


def nums(t):
    return [float(v) for v in t.split(',')]


def grey_cast(rgb):
    """The backdrop's colour cast: mean OKLab a, b of the smooth, near-neutral, light pixels (C < 0.03, L > 0.55) in
    the two top outer corners (the top 30%, the outer 22% each side), where a studio backdrop shows; hair and skin
    highlights elsewhere would read as a cast. (None, None) when under 0.4% of the picture qualifies."""
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8))
    im = im.resize((540, max(1, round(540 * im.height / im.width))), Image.LANCZOS)
    lab = oklab(np.asarray(im, dtype=np.float64) / 255)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    blur = np.asarray(Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(4)),
                      dtype=np.float64) / 255
    h, w = L.shape
    zone = np.zeros_like(L, dtype=bool)
    zone[:int(0.3 * h), :int(0.22 * w)] = True
    zone[:int(0.3 * h), w - int(0.22 * w):] = True
    m = zone & (np.hypot(A, B) < 0.03) & (L > 0.55) & (np.abs(L - blur) < 0.012)
    if m.mean() < 0.004:
        return None, None
    return float(A[m].mean()), float(B[m].mean())


def cast_ok(da, db):
    """The set's backdrops (11 covers measured; r1's lavender ground aside): a -3.7 to +3.7, b -2.8 to +2.7, x1000."""
    return -0.004 <= da <= 0.004 and -0.0035 <= db <= 0.0035


# ---------- fit ----------
def cmd_fit(a):
    im = ImageOps.exif_transpose(Image.open(a.photograph)).convert('RGB')
    if a.mirror:
        im = ImageOps.mirror(im)
    W, H = im.size
    cw = min(W, H * SW / SH) / a.zoom
    ch = cw * SH / SW
    (fx, fy), (ax, ay) = a.focus, a.at
    x0, y0 = fx * W - ax * cw, fy * H - ay * ch
    nx0 = min(max(x0, 0), W - cw)
    ny0 = min(max(y0, 0), H - ch)
    if abs(nx0 - x0) > 1 or abs(ny0 - y0) > 1:
        lands = f'{(fx * W - nx0) / cw:.2f}, {(fy * H - ny0) / ch:.2f}'
        if a.zoom <= 1.001 and abs(W / H - SW / SH) < 0.01:
            print(f'note: a photograph of the sheet\'s shape at --zoom 1 is the whole sheet and cannot move: the focus lands at {lands}. '
                  f'Use --zoom 1.1 or more to place it')
        else:
            print(f'PROBLEM the crop ran past the photograph by {abs(nx0 - x0):.0f} px across and {abs(ny0 - y0):.0f} '
                  f'px down: it was moved back inside, so the focus lands at {lands} instead of {ax:.2f}, {ay:.2f}. '
                  f'Zoom in, or accept it')
    crop = im.crop((round(nx0), round(ny0), round(nx0 + cw), round(ny0 + ch))).resize((LW, LH), Image.LANCZOS)
    da, db = grey_cast(np.asarray(crop, dtype=np.float64) / 255)
    if a.neutral and da is not None:
        lab = oklab(np.asarray(crop, dtype=np.float64) / 255)
        wgt = np.clip(1 - np.hypot(lab[..., 1], lab[..., 2]) / 0.06, 0, 1)     # greys move fully, skin barely
        lab[..., 1] -= da * wgt
        lab[..., 2] -= db * wgt
        crop = Image.fromarray((np.clip(from_oklab(lab), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')
        print(f'neutral: took the backdrop\'s cast of a {da * 1000:+.1f}, b {db * 1000:+.1f} (OKLab x1000) off the greys')
    elif da is not None and not cast_ok(da, db):
        print(f'PROBLEM the backdrop carries a cast of a {da * 1000:+.1f}, b {db * 1000:+.1f} (OKLab x1000), outside '
              f'the set\'s a -3.7 to +3.7, b -2.8 to +2.7: run fit again with --neutral')
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    crop.save(a.out)
    scale = LW / cw
    note = '' if scale <= 1.25 else f' (enlarged {scale:.2f}x: soft at full size, fine at the size a cover is seen)'
    print(f'{a.out}: {LW} x {LH}, from {cw:.0f} x {ch:.0f} px of the photograph{note}. The focus is at sheet '
          f'x {((fx * W - nx0) / cw) * SW:.0f}, y {((fy * H - ny0) / ch) * SH:.0f}')


# ---------- treat ----------
def screen(L, cell, angle, solid, aa=0.9):
    """Ink coverage 0..1 of a dot screen over lightness L (0..1, already stretched). cell in layer px."""
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    t = math.radians(angle)
    e1 = np.array([math.cos(t), math.sin(t)]) * cell
    e2 = np.array([math.cos(t), -math.sin(t)]) * cell
    inv = np.linalg.inv(np.stack([e1, e2], axis=1))
    u = inv[0, 0] * xx + inv[0, 1] * yy
    v = inv[1, 0] * xx + inv[1, 1] * yy
    fu, fv = u - np.round(u), v - np.round(v)
    thr = 0.5 - (np.cos(2 * np.pi * fu) + np.cos(2 * np.pi * fv)) / 4       # 0 at a dot's centre, 1 at the gap
    cover = 1 - L
    width = aa / cell * 2.2                                                   # about one px of soft edge
    ink = np.clip((cover - thr) / width + 0.5, 0, 1)
    ink *= np.clip(cover / 0.04, 0, 1)                                        # clean paper: no speck where L is over 0.96 (r8)
    ink[L < solid] = 1.0
    return ink


def cmd_treat(a):
    rgb = load_rgb(a.src)
    if rgb.shape[:2] != (LH, LW):
        print(f'note: {a.src} is {rgb.shape[1]} x {rgb.shape[0]}, not the sheet at 2x ({LW} x {LH}); treated at its own size')
    L = lightness(rgb)
    kind = a.kind
    if kind == 'mono':
        Ls = stretch(L, 0.5, 99.9) ** a.gamma          # the top kept: r11's p95 0.80, 1.5% over L 0.93
        out_L = a.black + (a.white - a.black) * Ls
        out = from_oklab(np.stack([out_L, np.zeros_like(out_L), np.zeros_like(out_L)], -1))
    elif kind == 'halftone':
        Ls = stretch(L) ** a.gamma
        cell = px(a.cell, SW) * rgb.shape[1] / SW
        ink = screen(Ls, cell, a.angle, a.solid)[..., None]
        out = hexrgb(a.paper) * (1 - ink) + hexrgb(a.ink) * ink
    elif kind == 'map':
        stops = [s.strip() for s in a.stops.split(',') if s.strip()]
        if len(stops) < 2:
            raise SystemExit('map needs two or more --stops, darkest first')
        labs = np.stack([oklab(hexrgb(s)[None, :])[0] for s in stops])
        Ls = stretch(L) ** a.gamma
        pos = Ls * (len(stops) - 1)
        i = np.clip(np.floor(pos).astype(int), 0, len(stops) - 2)
        f = (pos - i)[..., None]
        lab = labs[i] * (1 - f) + labs[i + 1] * f
        out = from_oklab(lab)
    elif kind == 'blur':
        r = a.radius * rgb.shape[1]
        img = Image.fromarray((rgb * 255 + 0.5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
        out = np.asarray(img, dtype=np.float64) / 255
        if not a.keep_colour:
            Lb = lightness(out)
            Lb = a.black + (a.white - a.black) * stretch(Lb, 0.5, 99.9)
            out = from_oklab(np.stack([Lb, np.zeros_like(Lb), np.zeros_like(Lb)], -1))
    else:
        raise SystemExit(f'unknown treatment {kind}')
    save_rgb(out, a.out)
    print(f'{a.out}: {kind}, {out.shape[1]} x {out.shape[0]}, in register with {os.path.basename(a.src)}')


# ---------- cutout ----------
def box(a, r):
    """The mean over a (2r+1)-px square at every pixel, edges clamped; a float array (h, w) or (h, w, c)."""
    if r < 1:
        return a
    p = np.pad(a, [(r + 1, r), (r + 1, r)] + [(0, 0)] * (a.ndim - 2), mode='edge')
    c = p.cumsum(0).cumsum(1)
    k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def pull_edge(rgb, alpha, solid=0.92):
    """The soft edge's colours (0 < alpha < solid) taken from the person's own solid pixels nearby, nearest first."""
    wgt = (alpha >= solid).astype(np.float32)
    acc = rgb.astype(np.float32) * wgt[..., None]
    edge = (alpha > 0) & (alpha < solid)
    done = np.zeros_like(edge)
    out = rgb.astype(np.float32).copy()
    for r in (2, 5, 12, 30, 70):
        sw = box(wgt, r)
        ok = edge & ~done & (sw > 1e-3)
        if ok.any():
            sa = box(acc, r)
            out[ok] = sa[ok] / sw[ok][:, None]
            done |= ok
    return out, int(done.sum())


def cmd_cutout(a):
    rgb = Image.open(a.layer).convert('RGB')
    m = Image.open(a.matte).convert('L')
    if m.size != rgb.size:
        print(f'PROBLEM the matte is {m.size[0]} x {m.size[1]} and the layer {rgb.size[0]} x {rgb.size[1]}: matte the '
              f'FITTED photograph (pic/photo.png), or the cut-out no longer lines up. Resized for now')
        m = m.resize(rgb.size, Image.LANCZOS)
    arr = np.asarray(m, dtype=np.float64) / 255
    if a.floor > 0:
        arr = np.where(arr < a.floor, 0, arr)
    if a.ceil < 1:
        arr = np.where(arr >= a.ceil, 1, arr)
    m = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), 'L')
    out = rgb.copy()
    if a.edge == 'pull':
        col, n = pull_edge(np.asarray(rgb, dtype=np.float32) / 255, arr)
        out = Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')
        print(f'edge: {n} soft-edge px recoloured from the person (--edge keep for a dot-screen or map layer)')
    out.putalpha(m)
    out.save(a.out)
    print(f'{a.out}: the person covers {arr.mean() * 100:.0f}% of the sheet. Check the hair and hands on the cover\'s '
          f'own ground at full size (print.mjs look)')


# ---------- smear ----------
def cmd_smear(a):
    im = Image.open(a.figure).convert('RGBA')
    arr = np.asarray(im, dtype=np.float64) / 255
    if a.to in ('left', 'up'):
        arr = arr[:, ::-1] if a.to == 'left' else arr[::-1]
    if a.to in ('up', 'down'):
        arr = np.transpose(arr, (1, 0, 2))
    rgb, al = arr[..., :3], arr[..., 3:4]
    pre = np.concatenate([rgb * al, al], -1)
    n = max(2, int(a.length * im.size[0]))
    c = np.cumsum(pre, axis=1)
    c = np.concatenate([np.zeros_like(c[:, :1]), c], axis=1)
    idx = np.arange(pre.shape[1])
    lo = np.clip(idx - n + 1, 0, None)
    trail = (c[:, idx + 1] - c[:, lo]) / n
    trail_a = np.clip(trail[..., 3:4] * a.strength, 0, 1)
    trail_rgb = trail[..., :3] / np.maximum(trail[..., 3:4], 1e-6)
    out = np.concatenate([trail_rgb, trail_a], -1)
    if a.to in ('up', 'down'):
        out = np.transpose(out, (1, 0, 2))
    if a.to == 'left':
        out = out[:, ::-1]
    elif a.to == 'up':
        out = out[::-1]
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(a.out)
    print(f'{a.out}: a trail {a.length:g} W long towards {a.to}. Lay it UNDER the figure, over the title it should '
          f'wash out')

def cmd_stretch(a):
    src = load_rgb(a.render)
    h, w = src.shape[:2]
    xi = int(round(px(a.cut, SW) * w / SW))
    r0, r1 = a.rows
    y0, y1 = int(round(px(r0, SH) * h / SH)), int(round(px(r1, SH) * h / SH))
    col = src[y0:y1, max(xi - 1, 0):xi + 2].mean(1)                  # the colours on the cut line, 3 px wide
    sig = max(0.5, a.soft * w / LW)
    kern = np.exp(-0.5 * (np.arange(-int(3 * sig) - 1, int(3 * sig) + 2) / sig) ** 2); kern /= kern.sum()
    col = np.stack([np.convolve(np.pad(col[:, c], len(kern) // 2, mode='edge'), kern, 'valid') for c in range(3)], 1)
    n = (w - xi) if a.to == 'right' else (xi + 1)
    t = np.arange(n) / max(n - 1, 1)
    mix = a.fade * t ** 1.2
    grey = col.mean(0) if a.grey == 'mean' else np.array(hexrgb(a.grey), dtype=np.float64) / 255
    band = col[:, None, :] * (1 - mix[None, :, None]) + grey[None, None, :] * mix[None, :, None]
    d = np.arange(n) / w                                              # distance from the cut, a share of W
    alpha = (1 - a.ghost) * (1 - (1 - np.clip(d / max(a.onset, 1e-6), 0, 1)) ** 2)
    out = np.zeros((h, w, 4))
    if a.to == 'right':
        out[y0:y1, xi:, :3], out[y0:y1, xi:, 3] = band, alpha[None, :]
    else:
        out[y0:y1, :xi + 1, :3], out[y0:y1, :xi + 1, 3] = band[:, ::-1], alpha[::-1][None, :]
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(a.out)
    print(f'{a.out}: rows {r0:g} to {r1:g} H dragged {a.to} from x {a.cut:g} W, fading in over {a.onset:g} W with '
          f'{a.ghost:g} of the picture left under it, fading {a.fade:g} towards {a.grey}. Lay it '
          f'as <img class="layer" src="pic/{os.path.basename(a.out)}" alt=""> over the title and the figure and under the '
          f'small type and marks, then render again; the face stays left of the cut, sharp')



# ---------- win ----------
def cmd_win(a):
    x, y, w, h = nums(a.box)
    x, y, w, h = px(x, SW), px(y, SH), px(w, SW), px(h, SH)
    if a.square:
        h = w
    cls = 'win' + (' framed' if a.frame else '')
    src = a.layer
    if a.turn:
        ox, oy = x + w / 2, y + h / 2
        print(f'<div class="{cls}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;'
              f'transform:rotate({a.turn:g}deg)"><img src="{src}" alt="" style="left:{-x:.0f}px;top:{-y:.0f}px;'
              f'transform-origin:{ox:.0f}px {oy:.0f}px;transform:rotate({-a.turn:g}deg)"></div>')
    else:
        print(f'<div class="{cls}" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px">'
              f'<img src="{src}" alt="" style="left:{-x:.0f}px;top:{-y:.0f}px"></div>')
    if a.handles:
        t = f';transform:rotate({a.turn:g}deg)' if a.turn else ''
        print(f'<div class="handles" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px{t}">'
              f'<i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>')
    if a.turn and not 0 < w / max(h, 1) < 5:
        print('PROBLEM a box this narrow turned is a stripe, not a window')


# ---------- strip ----------
def cmd_strip(a):
    im = Image.open(a.source)
    W, H = im.size
    x0, y0, x1, y1 = nums(a.feature)
    fw, fh = (x1 - x0), (y1 - y0)
    sw = px(a.w, SW)
    disp_w = sw / fw                           # the source's whole width as shown, css px
    disp_h = disp_w * H / W
    hh = disp_h * fh
    x, y = px(a.at[0], SW), px(a.at[1], SH)
    cls = 'strip' + (' framed' if a.frame else '')
    print(f'<div class="{cls}" style="left:{x:.0f}px;top:{y:.0f}px;width:{sw:.0f}px;height:{hh:.0f}px">'
          f'<img src="{a.source if not a.src else a.src}" alt="" style="width:{disp_w:.0f}px;height:{disp_h:.0f}px;'
          f'left:{-x0 * disp_w:.0f}px;top:{-y0 * disp_h:.0f}px"></div>')
    ratio = sw / max(hh, 1)
    same = (W, H) == (LW, LH)
    scale = disp_w / SW if same else None
    msg = f'ratio {ratio:.1f}:1'
    if scale is not None:
        msg += f', {scale:.2f}x the face on the sheet'
    print(f'check: {msg}. The set: 1.8 to 4.5:1, eyes at 1.25 to 1.6x and lips at 0.5 to 0.8x when cut from the '
          f'cover\'s own photograph')
    if not 1.6 <= ratio <= 5:
        print('PROBLEM a strip outside 1.8 to 4.5:1 reads as a photograph, not a strip: widen or shorten the feature box')


# ---------- again ----------
def cmd_again(a):
    if not (a.now or a.prompt):
        raise SystemExit('again needs --now "<a new pose and crop>" (or a whole --prompt)')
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
    aspect = a.aspect or min(ASPECTS, key=lambda r: abs(math.log((int(r.split(':')[0]) / int(r.split(':')[1])) / (SW / SH))))
    prompt = a.prompt or ("Make this photograph again as another frame from the same studio shoot: the same person, "
                          "the same face, hair, jewellery, clothes and backdrop in the same soft light. Now "
                          f"{a.now.strip().rstrip('.')}. Crisp, clean, in colour, no grain, no text.")
    specs[a.name] = {'prompt': prompt, 'endpoint': 'fal-ai/nano-banana-pro/edit',
                     'extra': {'image_urls': [uri], 'aspect_ratio': aspect, 'resolution': '2K'}, 'cost': 0.15}
    with open(path, 'w') as f:
        json.dump(specs, f, indent=1)
    print(f'{path}: "{a.name}" makes {os.path.basename(a.original)} again (about $0.15). Send it with this '
          f'session\'s image model, given only {os.path.basename(a.original)}, and save the picture as {a.name}.png '
          f'beside it')


# ---------- photo ----------
ASPECTS = ['21:9', '16:9', '3:2', '4:3', '5:4', '1:1', '4:5', '3:4', '2:3', '9:16']
CROPS = {'face': "Head and shoulders, close: the face fills about half of the frame's width, the top of the head just "
                 "inside the frame",
         'waist': "From the waist up, the top of the head about a tenth of the frame below its top edge",
         'full': "Three-quarter to full length, the whole figure inside the frame: the top of the head about a tenth "
                 "of the frame below its top edge, a little floor below the feet"}
CAMERAS = {'eye': 'eye height, an 85mm lens, everything sharp from the nose to the ears',
           'above': "arm's length above the sitter, a 24mm lens, the near hand large and sharp"}


def cmd_photo(a):
    w = int(round(SW * 1.72 / 16)) * 16                     # 1856 x 2320 on the test sheet, the size that was tested
    h = int(round(w * SH / SW / 16)) * 16
    if max(w, h) > 2400:
        f = 2400 / max(w, h)
        w, h = int(w * f) // 16 * 16, int(h * f) // 16 * 16
    clean = lambda t: t.strip().rstrip('.')
    cap = lambda t: t[:1].upper() + t[1:]
    prompt = ("A high-end editorial studio portrait from a magazine photo shoot. The sitter is invented and "
              f"resembles no real person: {clean(a.person)}. {cap(clean(a.pose))}. {CROPS.get(a.crop, clean(a.crop))}. "
              f"Camera at {CAMERAS.get(a.camera, clean(a.camera))}. Soft light from a large softbox at the front left, "
              "soft-edged shadows, the shadow side about one stop darker, a soft catchlight in each eye, no hard shadow "
              f"on the backdrop. A plain seamless {clean(a.backdrop)} studio backdrop. Styled for the shoot: "
              f"{clean(a.clothes)}. Directed and styled like a fashion editorial, never a corporate or stock portrait. "
              "Retouched like a magazine beauty shot: smooth, even skin that still shows fine "
              "pores, natural asymmetry; real hands with five relaxed fingers; every sleeve, cuff and glove ending in a "
              "clear edge at the wrist, and anything held whole and shaded. Crisp, clean and in colour: no grain, "
              "no blur, no text, no logos, no watermark, no border.")
    path = a.specs
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    specs = {}
    if os.path.exists(path):
        with open(path) as f:
            specs = json.load(f)
    specs[a.name] = {'prompt': prompt, 'width': w, 'height': h, 'cost': 0.5}   # billed by tokens: $0.25 to $0.65
    with open(path, 'w') as f:
        json.dump(specs, f, indent=1)
    print(f'{path}: "{a.name}" at {w} x {h} ($0.25 to $0.65, billed by tokens). Send it with this session\'s image '
          f'model and save the picture as {a.name}.png beside it. Then open it at full size: hands, rings, earrings and '
          f'teeth whole, cloth ending cleanly where it meets skin (cuffs, gloves, collars), anything held whole and shaded')


# ---------- check ----------
def cmd_check(a):
    im = Image.open(a.render).convert('RGB')
    w, h = im.size
    print(f'shape {w} x {h}, {w / h:.3f} (the sheet: {SW} x {SH}, {SW / SH:.3f})' +
          ('' if abs(w / h - SW / SH) < 0.006 else '  PROBLEM not the sheet\'s shape: pass --sheet WxH'))
    im = im.resize((SW, round(SW * h / w)), Image.LANCZOS)
    rgb = np.asarray(im, dtype=np.float64) / 255
    lab = oklab(rgb)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(A, B)
    hue = (np.degrees(np.arctan2(B, A)) + 360) % 360
    col = C > 0.07
    skin = col & (hue > 25) & (hue < 85) & (C < 0.13) & (L > 0.45)
    added = col & ~skin
    bins = {}
    for name, lo, hi in [('red', 15, 40), ('orange/amber', 40, 100), ('green', 100, 190), ('blue', 190, 275),
                         ('violet', 275, 320), ('magenta/pink', 320, 360), ('red', 0, 15)]:
        m = added & (hue >= lo) & (hue < hi)
        bins[name] = bins.get(name, 0) + m.mean()
    shown = {k: v for k, v in bins.items() if v > 0.003}
    print('saturated colour outside skin, as a share of the cover: ' +
          (', '.join(f'{k} {v * 100:.1f}%' for k, v in sorted(shown.items(), key=lambda kv: -kv[1])) or 'none') +
          ' (the set, measured by this check: one family, 4 to 7% as type, frames and stars, 16 to 43% as a tint, '
          'veil or duotone, none on 3 of 13)')
    big = [k for k, v in bins.items() if v > 0.02]
    if len(big) > 2:
        print('PROBLEM ' + str(len(big)) + ' colour families over 2% of the cover: the set adds one hue (only a '
              'gradient map, r1, shows three)')
    g = L * 255
    best = None
    for yy in range(0, g.shape[0] - 48, 24):
        for xx in range(0, g.shape[1] - 48, 24):
            p = g[yy:yy + 48, xx:xx + 48]
            s = p.std()
            if best is None or s < best[0]:
                best = (s, xx, yy, p)
    s, xx, yy, p = best
    hp = p - np.asarray(Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), dtype=np.float64)
    print(f'flattest patch at x {xx}, y {yy}: noise {hp.std():.2f} levels (the set, on reel copies: 0 to 0.24; a '
          f'generated backdrop reads 0.4 to 0.5 at full size and 0 after the round\'s reel pass, so only over 0.6 is '
          f'added grain)' +
          ('  PROBLEM grain on the flat ground: take it off' if hp.std() > 0.6 else ''))
    flat = (np.abs(np.asarray(im.filter(ImageFilter.FIND_EDGES).convert('L'), dtype=np.float64)) < 3).mean()
    print(f'smooth areas (no edge) {flat * 100:.0f}% of the cover (the set: 60 to 80%, median 70%)' +
          ('  PROBLEM busier than any cover in the set' if flat < 0.55 else '') +
          ('  PROBLEM emptier than any cover in the set' if flat > 0.84 else ''))
    print(f'pure black {(g < 3).mean() * 100:.1f}%, pure white {(g > 252).mean() * 100:.1f}% (the set: pure black 15 '
          f'to 17% only under a coarse dot screen, else under 1%; pure white 0.3 to 35%)')
    da, db = grey_cast(rgb)
    if da is not None:
        lav = oklab(hexrgb('#EEEDF9')[None, :])[0]
        on_lav = abs(da - lav[1]) < 0.005 and abs(db - lav[2]) < 0.005
        print(f'the backdrop\'s cast (top corners): a {da * 1000:+.1f}, b {db * 1000:+.1f} (OKLab x1000; the set: a -3.7 '
              f'to +3.7, b -2.8 to +2.7)' + ('' if cast_ok(da, db) else '  the lavender-white ground (r1): fine'
              if on_lav else '  PROBLEM a cast none of the set has: fit the photograph again with --neutral'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--sheet', default=os.environ.get('COVER_SHEET', '1080x1350'),
                        help="the print-canvas's w x h in CSS px, as WxH")
    _add = sub.add_parser
    sub.add_parser = lambda *x, **kw: _add(*x, parents=[common], **kw)
    ph = sub.add_parser('photo')
    ph.add_argument('--name', required=True)
    ph.add_argument('--person', required=True)
    ph.add_argument('--pose', required=True)
    ph.add_argument('--crop', default='face')
    ph.add_argument('--camera', default='eye')
    ph.add_argument('--backdrop', default='pale grey')
    ph.add_argument('--clothes', required=True)
    ph.add_argument('--specs', default='pic/specs.json')
    f = sub.add_parser('fit')
    f.add_argument('photograph')
    f.add_argument('--out', required=True)
    f.add_argument('--focus', type=pair, default=(0.5, 0.35))
    f.add_argument('--at', type=pair, default=(0.5, 0.35))
    f.add_argument('--zoom', type=float, default=1.0)
    f.add_argument('--mirror', action='store_true')
    f.add_argument('--neutral', action='store_true')
    t = sub.add_parser('treat')
    t.add_argument('src')
    t.add_argument('--as', dest='kind', required=True, choices=['mono', 'halftone', 'map', 'blur'])
    t.add_argument('--out', required=True)
    t.add_argument('--black', type=float, default=0.19)
    t.add_argument('--white', type=float, default=0.95)
    t.add_argument('--gamma', type=float, default=1.0)
    t.add_argument('--cell', type=float, default=0.007)
    t.add_argument('--angle', type=float, default=52)
    t.add_argument('--ink', default='#000000')
    t.add_argument('--paper', default='#ffffff')
    t.add_argument('--solid', type=float, default=0.22)
    t.add_argument('--stops', default='#230356,#FFF9E5')
    t.add_argument('--radius', type=float, default=0.012)
    t.add_argument('--keep-colour', action='store_true')
    c = sub.add_parser('cutout')
    c.add_argument('layer')
    c.add_argument('--matte', required=True)
    c.add_argument('--out', required=True)
    c.add_argument('--floor', type=float, default=0.03)
    c.add_argument('--ceil', type=float, default=0.96)
    c.add_argument('--edge', default='pull', choices=['pull', 'keep'])
    s = sub.add_parser('smear')
    s.add_argument('figure')
    s.add_argument('--out', required=True)
    s.add_argument('--length', type=float, default=0.35)
    s.add_argument('--to', default='right', choices=['right', 'left', 'up', 'down'])
    s.add_argument('--strength', type=float, default=1.6)
    sr = sub.add_parser('stretch')
    sr.add_argument('render')
    sr.add_argument('--cut', type=float, required=True, help='the cut line, a share of W (behind the face)')
    sr.add_argument('--rows', type=pair, default=(0.07, 1.0), help='top,bottom as shares of H')
    sr.add_argument('--out', required=True)
    sr.add_argument('--to', default='right', choices=['right', 'left'])
    sr.add_argument('--fade', type=float, default=0.4)
    sr.add_argument('--grey', default='mean', help="what the bands fade towards: 'mean' (their own warm grey) or a hex")
    sr.add_argument('--soft', type=float, default=1.5, help='px of softening across the rows, at 2x')
    sr.add_argument('--onset', type=float, default=0.15, help="the share of W over which the streak fades in from the cut (r2's)")
    sr.add_argument('--ghost', type=float, default=0.04, help="the share of the picture left showing under the streak (r2's)")
    w = sub.add_parser('win')
    w.add_argument('layer')
    w.add_argument('--box', required=True)
    w.add_argument('--square', action='store_true')
    w.add_argument('--turn', type=float, default=0)
    w.add_argument('--frame', action='store_true')
    w.add_argument('--handles', action='store_true')
    st = sub.add_parser('strip')
    st.add_argument('source')
    st.add_argument('--feature', required=True)
    st.add_argument('--at', type=pair, required=True)
    st.add_argument('--w', type=float, required=True)
    st.add_argument('--frame', action='store_true')
    st.add_argument('--src', help='the path to print in the HTML, when it differs from the file measured')
    g = sub.add_parser('again')
    g.add_argument('original')
    g.add_argument('--name', required=True)
    g.add_argument('--now', help='the new pose and crop, e.g. "she stands at three-quarter length, one hand in a pocket"')
    g.add_argument('--prompt', help='a whole prompt instead of --now')
    g.add_argument('--aspect', help='default: the nearest the editor takes to the sheet\'s')
    g.add_argument('--specs')
    k = sub.add_parser('check')
    k.add_argument('render')
    a = ap.parse_args()
    set_sheet(a.sheet)
    {'photo': cmd_photo, 'fit': cmd_fit, 'treat': cmd_treat, 'cutout': cmd_cutout, 'smear': cmd_smear, 'stretch': cmd_stretch, 'win': cmd_win, 'strip': cmd_strip,
     'again': cmd_again, 'check': cmd_check}[a.cmd](a)


if __name__ == '__main__':
    main()
