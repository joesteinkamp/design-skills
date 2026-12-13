#!/usr/bin/env python3
"""Hard tech: the picture's tool. python3 with Pillow and NumPy.

The look's picture is an X-ray of the machine: neutral white on true black, with ONE safety orange where a joint is
lit. On the sheet it lies with mix-blend-mode: screen, so its black must be black or a box shows.

  xray.py xray <src> --out pic/machine.jpg [--from render|drawing|photo] [--fade l,t,r,b] [--floor 0.05] [--gamma 1.08]
      render   an X-ray render (white shells on black, glows of any warm colour): every warm pixel is turned to the
               one orange, every other pixel loses its colour, the blacks are crushed. The default.
      drawing  a line drawing or CAD screenshot: colour out, and a light ground inverted, so lines print white on black
      photo    a product photograph on a plain backdrop: the backdrop goes to black, the product to its edges and a
               dim body, like a radiograph. Its joints are then lit with `glow`.
      --fade   left, top, right, bottom: how far in the picture's own edges fade to black (fractions, default 0.05 each)
      --cut    photo only: how unlike the backdrop a pixel must be to count as product (default 0.09). Raise it when
               the backdrop's own shadow shows as a grey smear; lower it when the product's edge is eaten
  xray.py glows <pic>                          every glow: its centre (fractions and px), size and strength.
                                               Rings and leaders go on these centres, never on a guess.
  xray.py dim <pic> --at "x,y,r[,k];..."       quieten the glow inside each circle: k 0 (default) puts it out and
                                               leaves grey mechanism, 0.5 halves it. x, y are fractions of the picture,
                                               r a fraction of its width.
  xray.py glow <pic> --at "x,y,r[,k];..."      light a joint from within (a drawing or a photograph has no glows): an
                                               orange bloom with a near-white core; k is its strength (default 1)
  xray.py fade <pic> --side bottom --from 0.86 --to 0.91    the picture fades to black between two lines (fractions
                                               along the side's axis): a limb that would cross a rule, feet, a sleeve
  xray.py cap <pic> --at x,y --axes ax,ay --grain x0,y0,x1,y1    fill an ellipse (a lens, a socket) from the shell
                                               round it and put back the picture's grain, lifted from a plain box
  xray.py patch <pic> --src x0,y0,x1,y1 --to x,y    cover stamped lettering: copy the box src so its top left lands on
                                               the point, through a soft ellipse
  xray.py flip <pic>                           mirror it, so the side the labels need is free
  xray.py backdrop <photo> --out pic/product.jpg [--orange "#ee6018"]   a product photograph for the orange sheet: its
                                               plain backdrop becomes exactly the sheet's orange, its shadows kept

Every position is a fraction of the picture (read it off `print.mjs grid <pic>`); `glows` also prints pixels. A repair
overwrites <pic> unless --out is given; keep the untouched source in work/ and repair the copy in pic/.
"""
import argparse, colorsys, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ORANGE = '#ff5512'        # the X-ray's glow
SHEET_ORANGE = '#ee6018'  # the orange sheet's ground: a hair deeper, so white type holds on it
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


def hex_rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255


def save(a, p):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p, quality=93)


def blur(m, r):
    """Gaussian blur of a 0..1 plane."""
    im = Image.fromarray((np.clip(m, 0, 1) * 255 + 0.5).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def warmth(a):
    """0..1: how orange a pixel of a prepared picture is."""
    return np.clip(((a[..., 0] - a[..., 2]) - 0.05) / 0.12, 0, 1)


def circles(spec, W, H, default_k):
    out = []
    for part in spec.split(';'):
        v = [float(t) for t in part.split(',') if t.strip()]
        if len(v) < 3: sys.exit(f'error: "{part}" needs x,y,r (fractions of the picture; r of its width)')
        out.append((v[0] * W, v[1] * H, v[2] * W, v[3] if len(v) > 3 else default_k))
    return out


def soft_disc(W, H, cx, cy, r, feather=0.18):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip((r - np.hypot(xx - cx, yy - cy)) / max(1.0, r * feather), 0, 1)


def edge_fade(a, fade):
    H, W = a.shape[:2]; xs = np.linspace(0, 1, W); ys = np.linspace(0, 1, H)
    e = lambda t, lo, hi: np.clip(t / lo if lo else 1, 0, 1) * np.clip((1 - t) / hi if hi else 1, 0, 1)
    return a * (e(xs, fade[0], fade[2])[None, :, None] * e(ys, fade[1], fade[3])[:, None, None])


def backdrop_matte(a, cut=0.035):
    """0 on the plain backdrop, 1 on the product. The backdrop's colour is the median of the picture's border; a
    coloured backdrop is told from the product by chromaticity (its shadows keep the hue), a grey or white one by
    plain distance."""
    H, W = a.shape[:2]; b = max(4, int(0.03 * min(W, H)))
    border = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    bg = np.median(border, 0)
    sat = (bg.max() - bg.min()) / max(bg.max(), 1e-4)
    if sat > 0.25:
        an = a / (a.sum(2, keepdims=True) + 1e-3); bn = bg / (bg.sum() + 1e-3)
        d = np.sqrt(((an - bn) ** 2).sum(2)); m = np.clip((d - cut) / 0.07, 0, 1)
        dark = np.clip((0.16 - a.max(2)) / 0.08, 0, 1)            # near-black has no chromaticity to read: it is product
        m = np.maximum(m, dark)
    else:
        d = np.sqrt(((a - bg) ** 2).sum(2)); m = np.clip((d - 0.06) / 0.10, 0, 1)
    return blur(m, 1.2), bg


def cmd_xray(o):
    a = load(o.src); fade = [float(t) for t in o.fade.split(',')]
    orange = hex_rgb(o.orange); h, s, _ = colorsys.rgb_to_hsv(*orange); pure = np.array(colorsys.hsv_to_rgb(h, s, 1.0), np.float32)
    if o.source == 'render':
        r, b = a[..., 0], a[..., 2]; v = a.max(2); sat = np.where(v > 0, (v - a.min(2)) / np.maximum(v, 1e-6), 0)
        w = blur(((r > b * 1.25) & (sat > 0.22) & (v > 0.18)).astype(np.float32), 2.5)[..., None]     # the glows, whatever warm colour they came in
        grey = np.clip((a @ LUM - o.floor) / (1 - o.floor), 0, 1) ** o.gamma                          # crushed, colourless
        gv = np.clip(v * 1.05, 0, 1)[..., None]; hot = (np.clip((v - 0.86) / 0.14, 0, 1) * 0.55)[..., None]   # a glow's very centre stays near white
        oc = pure * gv; oc = oc + (1 - oc) * hot
        out = grey[..., None] * (1 - w) + oc * w
    elif o.source == 'drawing':
        g = a @ LUM; H, W = g.shape; b = max(4, int(0.03 * min(W, H)))
        if np.median(np.concatenate([g[:b].ravel(), g[-b:].ravel(), g[:, :b].ravel(), g[:, -b:].ravel()])) > 0.5: g = 1 - g
        floor = max(o.floor, 0.12)                                                                    # a scan's paper is never pure white
        out = np.repeat((np.clip((g - floor) / (1 - floor), 0, 1) ** o.gamma)[..., None], 3, 2)
    else:                                                                                             # photo
        m, _ = backdrop_matte(a, o.cut); g = a @ LUM
        gs = blur(g, 1.0); gy, gx = np.gradient(gs); mag = np.hypot(gx, gy)
        mag = np.clip(mag / max(np.percentile(mag[m > 0.5], 99.3) if (m > 0.5).any() else mag.max(), 1e-4), 0, 1) ** 0.8
        inside = m > 0.5; lo, hi = (np.percentile(g[inside], 2), np.percentile(g[inside], 98)) if inside.any() else (0, 1)
        body = np.clip((g - lo) / max(hi - lo, 1e-4), 0, 1)
        shell = blur(m, 6); rim = np.clip(m - shell, 0, 1) * 1.6                                        # a shell is brightest where it turns away
        out = np.clip(m * (0.10 + 0.34 * body) + 0.95 * mag * blur(m, 2.5) + rim, 0, 1) ** o.gamma
        out = np.repeat(out[..., None], 3, 2)
    save(edge_fade(out, fade), o.out)
    print(f'{o.out}: {out.shape[1]} x {out.shape[0]}, from a {o.source}')
    if o.source == 'render': report_glows(load(o.out), o.out)
    else: print('no glows yet: light the joints the sheet names with `glow`')


def blobs(a, min_share=0.00012):
    """Connected warm areas of a prepared picture, on a quarter-size grid: [(area share, cx, cy, strength, r)]."""
    w = warmth(a) * (a.max(2) > 0.25); H, W = w.shape; k = 4; heat = w * a.max(2)
    small = w[:H - H % k, :W - W % k].reshape(H // k, k, W // k, k).mean((1, 3)); on = small > 0.35
    seen = np.zeros_like(on); out = []
    for y0, x0 in zip(*np.nonzero(on)):
        if seen[y0, x0]: continue
        stack = [(y0, x0)]; seen[y0, x0] = True; cells = []
        while stack:
            y, x = stack.pop(); cells.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < on.shape[0] and 0 <= xx < on.shape[1] and on[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True; stack.append((yy, xx))
        c = np.array(cells); wt = small[c[:, 0], c[:, 1]]
        share = len(cells) / on.size
        if share < min_share: continue
        r = float(np.sqrt(len(cells) / np.pi)) * k
        # the centre is the glow's hottest part (the joint's own disc), not the centroid of every cable joined to it
        y0, y1, x0, x1 = c[:, 0].min() * k, (c[:, 0].max() + 1) * k, c[:, 1].min() * k, (c[:, 1].max() + 1) * k
        hot = blur(heat[y0:y1, x0:x1], max(3.0, 0.3 * r)); j, i = np.unravel_index(int(hot.argmax()), hot.shape)
        out.append((share, float(x0 + i), float(y0 + j), float(wt.mean()), r))
    return sorted(out, reverse=True)


def report_glows(a, name):
    H, W = a.shape[:2]; found = blobs(a)
    print(f'{name}: {len(found)} glows (largest first). A ring goes on the centre; a leader ends at the ring.')
    for i, (share, cx, cy, st, r) in enumerate(found[:24], 1):
        print(f'  {i:2d}  centre {cx / W:.3f},{cy / H:.3f}  ({cx:.0f}, {cy:.0f} px)  radius {r / W:.3f} ({r:.0f} px)  strength {st:.2f}')
    if len(found) > 24: print(f'  ... and {len(found) - 24} smaller')


def cmd_glows(o):
    report_glows(load(o.pic), o.pic)


def cmd_dim(o):
    a = load(o.pic); H, W = a.shape[:2]; g = (a @ LUM)[..., None]
    wm = np.maximum(warmth(a), np.clip((a @ LUM - 0.72) / 0.12, 0, 1) * blur(warmth(a), 9).clip(0, 1) * 3).clip(0, 1)   # the orange, and the white-hot core inside it
    for cx, cy, r, k in circles(o.at, W, H, 0.0):
        m = (soft_disc(W, H, cx, cy, r) * wm)[..., None] * (1 - k)
        grey = np.clip(0.62 * g + 0.10, 0, 0.78)                  # what an unlit joint is: plain shell
        a = a * (1 - m) + grey * m
    save(a, o.out or o.pic); print(f'{o.out or o.pic}: quietened {len(o.at.split(";"))} glows')


def cmd_glow(o):
    a = load(o.pic); H, W = a.shape[:2]; orange = hex_rgb(o.orange)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for cx, cy, r, k in circles(o.at, W, H, 1.0):
        d = np.hypot(xx - cx, yy - cy) / r
        body = np.exp(-(d / 0.55) ** 2) * 0.95 * k + np.exp(-(d / 1.0) ** 2) * 0.35 * k      # the bloom, and its halo
        core = np.exp(-(d / 0.16) ** 2) * 0.8 * k                                             # the near-white centre
        g = np.clip(body[..., None] * orange + core[..., None] * (1 - orange) * 0.9, 0, 1)
        a = 1 - (1 - a) * (1 - g)                                                              # screened: light adds
    save(a, o.out or o.pic); print(f'{o.out or o.pic}: lit {len(o.at.split(";"))} joints')


def cmd_fade(o):
    a = load(o.pic); H, W = a.shape[:2]; n = H if o.side in ('top', 'bottom') else W
    t = np.arange(n, dtype=np.float32) / n
    if o.side in ('top', 'left'): t = 1 - t
    lo, hi = sorted((o.start, o.end)) if o.side in ('bottom', 'right') else sorted((1 - o.start, 1 - o.end))
    u = np.clip((t - lo) / max(hi - lo, 1e-6), 0, 1); m = 1 - u * u * (3 - 2 * u)
    a = a * (m[:, None, None] if o.side in ('top', 'bottom') else m[None, :, None])
    save(a, o.out or o.pic); print(f'{o.out or o.pic}: fades to black toward the {o.side}, {o.start} to {o.end}')


def cmd_cap(o):
    a = load(o.pic) * 255; H, W = a.shape[:2]
    cx, cy = [float(t) for t in o.at.split(',')]; ax, ay = [float(t) for t in o.axes.split(',')]
    cx, cy, ax, ay = cx * W, cy * H, ax * W, ay * H
    x0, y0, x1, y1 = int(cx - ax - 12), int(cy - ay - 12), int(cx + ax + 13), int(cy + ay + 13)
    sub = a[y0:y1, x0:x1].copy(); yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2 <= 1
    bl = lambda im, r: np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
    wsum = np.maximum(bl(Image.fromarray(((~mask) * 255).astype(np.uint8)), 2.0) / 255, 1e-3)
    edge = np.dstack([bl(Image.fromarray((sub[..., c] * ~mask).astype(np.uint8)), 2.0) / wsum for c in range(3)])
    u = edge.copy(); u[mask] = edge[~mask & (bl(Image.fromarray((mask * 255).astype(np.uint8)), 3) > 8)].mean(0)
    for _ in range(9000):                                         # each masked pixel takes its neighbours' mean, so the face's shading carries across
        n = (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1)) / 4
        u[mask] = n[mask]
    gx0, gy0, gx1, gy1 = [float(t) for t in o.grain.split(',')]
    g = a[int(gy0 * H):int(gy1 * H), int(gx0 * W):int(gx1 * W)]
    g = g - np.dstack([bl(Image.fromarray(g[..., c].astype(np.uint8)), 5) for c in range(3)])
    g = np.concatenate([g, g[::-1]], 0); g = np.concatenate([g, g[:, ::-1]], 1)
    g = np.tile(g, (-(-sub.shape[0] // g.shape[0]), -(-sub.shape[1] // g.shape[1]), 1))[:sub.shape[0], :sub.shape[1]]
    soft = (bl(Image.fromarray((mask * 255).astype(np.uint8)), 1.5) / 255 * mask)[..., None]
    a[y0:y1, x0:x1] = sub * (1 - soft) + (u + g) * soft
    save(a / 255, o.out or o.pic); print(f'{o.out or o.pic}: capped the socket at {o.at}')


def cmd_patch(o):
    im = Image.open(o.pic).convert('RGB'); W, H = im.size
    x0, y0, x1, y1 = [float(t) for t in o.src.split(',')]; tx, ty = [float(t) for t in o.to.split(',')]
    box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)); w, h = box[2] - box[0], box[3] - box[1]; f = max(4, int(min(w, h) * 0.14))
    mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).ellipse((f, f, w - f, h - f), fill=255)
    im.paste(im.crop(box), (int(tx * W), int(ty * H)), mk.filter(ImageFilter.GaussianBlur(f / 2)))
    im.save(o.out or o.pic, quality=93); print(f'{o.out or o.pic}: patched {o.src} -> {o.to}')


def cmd_flip(o):
    Image.open(o.pic).convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).save(o.out or o.pic, quality=93)
    print(f'{o.out or o.pic}: mirrored (read every position again)')


def cmd_backdrop(o):
    a = load(o.src); m, bg = backdrop_matte(a); orange = hex_rgb(o.orange)
    shade = np.clip((a @ LUM) / max(float(bg @ LUM), 1e-3), 0.25, 1.12)[..., None]            # the backdrop's own shadows and falloff, kept
    out = a * m[..., None] + orange * shade * (1 - m[..., None])
    save(out, o.out)
    print(f'{o.out}: backdrop {tuple(round(float(c), 2) for c in bg)} -> {o.orange}; the product covers {100 * float(m.mean()):.0f}% of the frame. '
          'Walk its edge at full size: a fringe of the old backdrop means the product shares its colour.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('xray'); p.add_argument('src'); p.add_argument('--out', required=True)
    p.add_argument('--from', dest='source', choices=['render', 'drawing', 'photo'], default='render')
    p.add_argument('--orange', default=ORANGE); p.add_argument('--floor', type=float, default=0.05); p.add_argument('--gamma', type=float, default=1.08)
    p.add_argument('--fade', default='0.05,0.05,0.05,0.05'); p.add_argument('--cut', type=float, default=0.09); p.set_defaults(fn=cmd_xray)
    p = sub.add_parser('glows'); p.add_argument('pic'); p.set_defaults(fn=cmd_glows)
    for name, fn in (('dim', cmd_dim), ('glow', cmd_glow)):
        p = sub.add_parser(name); p.add_argument('pic'); p.add_argument('--at', required=True); p.add_argument('--out')
        p.add_argument('--orange', default=ORANGE); p.set_defaults(fn=fn)
    p = sub.add_parser('fade'); p.add_argument('pic'); p.add_argument('--side', choices=['top', 'bottom', 'left', 'right'], default='bottom')
    p.add_argument('--from', dest='start', type=float, required=True); p.add_argument('--to', dest='end', type=float, required=True)
    p.add_argument('--out'); p.set_defaults(fn=cmd_fade)
    p = sub.add_parser('cap'); p.add_argument('pic'); p.add_argument('--at', required=True); p.add_argument('--axes', required=True)
    p.add_argument('--grain', required=True); p.add_argument('--out'); p.set_defaults(fn=cmd_cap)
    p = sub.add_parser('patch'); p.add_argument('pic'); p.add_argument('--src', required=True); p.add_argument('--to', required=True)
    p.add_argument('--out'); p.set_defaults(fn=cmd_patch)
    p = sub.add_parser('flip'); p.add_argument('pic'); p.add_argument('--out'); p.set_defaults(fn=cmd_flip)
    p = sub.add_parser('backdrop'); p.add_argument('src'); p.add_argument('--out', required=True); p.add_argument('--orange', default=SHEET_ORANGE)
    p.set_defaults(fn=cmd_backdrop)
    o = ap.parse_args(); o.fn(o)


if __name__ == '__main__':
    main()
