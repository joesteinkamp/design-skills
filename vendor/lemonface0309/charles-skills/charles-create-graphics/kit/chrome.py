# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Chrome type: a word or a numeral inflated into a smooth height field and lit as a mirror that reflects a painted
studio (sky above a hard horizon, dark ground below, softboxes), with a trace of thin-film colour at the grazing
edges. Writes an RGBA PNG to place in a piece as a picture. The rules for using it are in references/finishes.md,
"Chrome".

    uv run <kit>/chrome.py --text "2000" --font "Unbounded[wght].ttf" --size 900 --out <dir>/pic/chrome.png
    uv run <kit>/chrome.py --mask shape.png --out <dir>/pic/chrome.png          (white = the shape)

--font is a font file's path, or a file name in the kit's font cache (fetch the face first:
`node <kit>/print.mjs fonts unbounded`). --wght and --wdth set a variable font's axes.

  --profile bubble|bevel   bubble: fully inflated, pillow-round, a wavy horizon through the letters (liquid metal);
                           bevel: rounded edges and a flat face that sweeps from sky to a hard horizon (machined metal)
  --size px                the font size of the PNG. Render at twice the size the type is shown at: the kit renders
                           a piece at 2x. Try --size 400 --scale 1 first; the full size takes about a minute
  --env mirror|silver|night|ice|blue|lime|sunset
                           the world it reflects. mirror is the brightest silver, silver is colder, night is dark
                           (chrome that must hold against a pale ground), blue reads as glass
  --radius px              the rounding radius (bubble: from the stroke width; bevel: 3.2% of the size)
  --depth 0.5              the inflation's height against its radius. 0.5 is polished metal; 1 is a puffy 3D preset
  --round px               round the corners and cut terminals first (bubble: 1.5% of the size): poured metal has no
                           square ends
  --soften "2:94:0.6"      one glyph's outside corners rounded with a disc of that radius (output px), from that share
                           of its height down: a slab foot ends round like every other stroke. Keep the disc under
                           half the stroke's thickness, or the stroke breaks up
  --stretch "2:1.106"      widen one glyph, so stacked rows' columns stand flush (with --radius set to the other
                           row's, so the two rows puff alike)
  --parallax 0.2           the world at a finite distance: each spot sees it from where it is, so the same letter
                           twice never reflects alike. Rows rendered one at a time take --shift "0,<the row's offset
                           in output px>", so they reflect one world
  --tilt rad, --focal, --horizon   turn the world, the camera's distance in sheet widths, where the horizon crosses
  --iri 0.06               thin-film colour at the edges. Above 0.1 the fringe reads as a rainbow preset
  --tint "#cfe0ff" --tint-amount 0.15   colour the metal a little
  --tracking em, --text "A|B" for two rows (--leading: their pitch in em), --pad px, --scale 2 (work at 2x, then halve)

It prints the PNG's size and the pad: the ink sits pad px inside every edge, so a picture shown at half size has its
ink pad/2 CSS px in from its box.
"""
import argparse, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ENVS = {
    # zenith, sky at horizon, horizon line, ground near horizon, ground far, softbox
    'ice':    ['#0b2a8a', '#bfe3ff', '#ffffff', '#151827', '#4a5470', '#ffffff'],
    'night':  ['#05061a', '#6f7bd6', '#e9f0ff', '#07070c', '#2a2c40', '#f4f6ff'],
    'sunset': ['#2a1a6e', '#ffb3d9', '#fff4e6', '#1b1020', '#5a3b5e', '#fffaf0'],
    'lime':   ['#123c2a', '#d8ffb0', '#ffffff', '#12161a', '#46525a', '#ffffff'],
    'silver': ['#2a4cc0', '#eef6ff', '#ffffff', '#20253a', '#9aa6c2', '#ffffff'],
    'mirror': ['#5f7fd6', '#f7fbff', '#ffffff', '#141722', '#b9c2d6', '#ffffff'],
    'blue':   ['#4f7cff', '#eef6ff', '#ffffff', '#0e1846', '#a9c4ff', '#ffffff'],
}


def rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def font_path(name):
    """A path as given, or a file name in the kit's font cache (print.mjs keeps it at $XDG_CACHE_HOME or ~/.cache)."""
    if os.path.isfile(name):
        return name
    cache = os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.join(os.path.expanduser('~'), '.cache'), 'charles-print', 'fonts')
    p = os.path.join(cache, name)
    if not os.path.isfile(p):
        sys.exit(f'error: no font at {name} or {p}. Fetch the face first: node <kit>/print.mjs fonts <face> '
                 f'(kit/fonts.json lists each face and its files)')
    return p


def load_font(path, size, wght, wdth):
    f = ImageFont.truetype(path, size)
    try:
        axes = f.get_variation_axes()
    except Exception:
        return f                                   # a static font
    vals = []
    for ax in axes:
        nm = ax.get('name', b'')
        nm = (nm.decode('latin-1') if isinstance(nm, bytes) else str(nm)).lower()
        want = wght if 'weight' in nm else wdth if 'width' in nm else None
        vals.append(min(ax['maximum'], max(ax['minimum'], want)) if want is not None else ax['default'])
    f.set_variation_by_axes(vals)
    return f


def open_disc(g, r, start=0.0):
    """A glyph's mask opened with a disc of r px: every outside corner takes the radius (a slab's square end becomes
    a round one), while straight edges, curves wider than r and inside corners stay where they are. With start, only
    from that share of the ink's height down (the 2's foot, not its top terminal): choose a row where a plain stroke
    crosses, more than r from any corner, so the two masks agree there and no step shows."""
    G = np.asarray(g)
    M = G > 127
    core = ndimage.distance_transform_edt(M) > r
    out = (ndimage.distance_transform_edt(~core) <= r) * 255
    if start > 0:
        rows = np.nonzero(M.any(1))[0]
        cut = int(rows[0] + start * (rows[-1] - rows[0]))
        if (out[cut] > 127).sum() != M[cut].sum():
            print(f'soften: the masks differ on the row where they join ({cut}): move the start')
        out[:cut] = G[:cut]
    return Image.fromarray(out.astype(np.uint8))


def text_mask(text, f, size, tracking, pad, lines_gap=0.9, stretch=None, soften=None):
    stretch = stretch or {}
    soften = soften or {}
    adv = lambda c: f.getlength(c) * stretch.get(c, 1.0)
    rows = text.split('|')
    widths = [sum(adv(c) for c in r) + tracking * size * (len(r) - 1) for r in rows]
    asc, desc = f.getmetrics()
    W = int(max(widths) + 2 * pad)
    H = int(asc + desc + (len(rows) - 1) * size * lines_gap + 2 * pad)
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for i, r in enumerate(rows):
        x = pad + (max(widths) - widths[i]) / 2
        y = pad + i * size * lines_gap
        for c in r:
            if c in stretch or c in soften:
                # a glyph widened to match its neighbours (a narrow 2 over a 0): drawn alone, scaled across, laid in
                k = stretch.get(c, 1.0)
                g = Image.new('L', (int(f.getlength(c) + 2 * size), H), 0)
                ImageDraw.Draw(g).text((size, y), c, font=f, fill=255)
                if k != 1.0:
                    g = g.resize((int(round(g.width * k)), H), Image.Resampling.LANCZOS)
                if c in soften:
                    # after the stretch, so the corners are arcs of a circle; --round's blur smooths the cut's edge
                    g = open_disc(g, *soften[c])
                m.paste(Image.eval(g, lambda v: v), (int(round(x - size * k)), 0), g)
            else:
                d.text((x, y), c, font=f, fill=255)
            x += adv(c) + tracking * size
    # trim to the ink plus pad
    bb = m.getbbox()
    m = m.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(W, bb[2] + pad), min(H, bb[3] + pad)))
    return np.asarray(m, np.float32) / 255


def env_colour(rx, ry, rz, env, softboxes=True):
    zen, sky, hor, g_near, g_far, box = [rgb(c) for c in ENVS[env]]
    e = -ry                                  # elevation: + is up (screen y grows down)
    up = e > 0
    t = np.clip(e, 0, 1) ** 0.55
    skyc = sky[None, :] * (1 - t[..., None]) + zen[None, :] * t[..., None]
    # a bright band just above the horizon
    band = np.exp(-(e / 0.045) ** 2)[..., None]
    skyc = skyc * (1 - band) + hor[None, :] * band
    tg = np.clip(-e, 0, 1) ** 0.7
    grd = g_near[None, :] * (1 - tg[..., None]) + g_far[None, :] * tg[..., None]
    out = np.where(up[..., None], skyc, grd)
    if softboxes:
        az = np.arctan2(rx, rz)
        # key softbox upper left, a strip light upper right, a small kicker low right
        for (e0, e1, a0, a1, s) in [(0.30, 0.62, -1.05, -0.45, 1.0), (0.18, 0.80, 0.55, 0.70, 0.9), (-0.25, -0.12, 0.6, 1.0, 0.5)]:
            inside = (e > e0) & (e < e1) & (az > a0) & (az < a1)
            soft = ndimage.uniform_filter(inside.astype(np.float32), 5)
            out = out * (1 - soft[..., None] * s) + box[None, :] * soft[..., None] * s
    return out


def thin_film(cos_t, strength):
    # a cheap thin-film interference: phase grows toward grazing angles
    ph = (1 - cos_t) * 2.4 + 0.15
    r = 0.62 + 0.38 * np.cos(2 * np.pi * (ph + 0.00))
    g = 0.55 + 0.30 * np.cos(2 * np.pi * (ph + 0.38))
    b = 0.70 + 0.30 * np.cos(2 * np.pi * (ph + 0.70))
    w = np.clip((1 - cos_t) * 1.5, 0, 1) ** 1.6 * strength
    return np.stack([r, g, b], -1), w


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--text'); ap.add_argument('--font', default='Unbounded[wght].ttf')
    ap.add_argument('--wght', type=float, default=900); ap.add_argument('--wdth', type=float, default=100)
    ap.add_argument('--size', type=int, default=800); ap.add_argument('--tracking', type=float, default=0.0)
    ap.add_argument('--mask'); ap.add_argument('--pad', type=int, default=80)
    ap.add_argument('--profile', default='bubble', choices=['bubble', 'bevel'])
    ap.add_argument('--radius', type=float, default=0)
    ap.add_argument('--env', default='mirror', choices=sorted(ENVS)); ap.add_argument('--iri', type=float, default=0.06)
    ap.add_argument('--tint', default=None); ap.add_argument('--tint-amount', type=float, default=0.15)
    ap.add_argument('--depth', type=float, default=0.5)
    ap.add_argument('--tilt', type=float, default=None); ap.add_argument('--focal', type=float, default=None)
    ap.add_argument('--horizon', type=float, default=None)
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--leading', type=float, default=0.9)
    ap.add_argument('--round', type=float, default=None)
    ap.add_argument('--parallax', type=float, default=0.2); ap.add_argument('--shift', default='0,0')
    ap.add_argument('--stretch', default=''); ap.add_argument('--soften', default='')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if not a.text and not a.mask:
        sys.exit('error: give --text (with --font) or --mask')
    bubble = a.profile == 'bubble'
    # each profile's own defaults: the settings that read as poured metal, and as machined metal
    if a.tilt is None: a.tilt = 0.22 if bubble else 0.0
    if a.focal is None: a.focal = 0.8 if bubble else 0.9
    if a.horizon is None: a.horizon = 0.56 if bubble else 0.55
    if a.round is None: a.round = round(a.size * 0.015, 1) if bubble and not a.mask else 0
    if not a.radius and not bubble and not a.mask: a.radius = round(a.size * 0.032, 1)
    S = a.scale
    if a.mask:
        im = Image.open(a.mask).convert('L')
        im = im.resize((im.width * S, im.height * S), Image.Resampling.LANCZOS)
        A = np.asarray(im, np.float32) / 255
    else:
        st = {kv.split(':')[0]: float(kv.split(':')[1]) for kv in a.stretch.split(',')} if a.stretch else None
        so = {kv.split(':')[0]: (float(kv.split(':')[1]) * S, float((kv.split(':') + ['0'])[2]))
              for kv in a.soften.split(',')} if a.soften else None
        f = load_font(font_path(a.font), a.size * S, a.wght, a.wdth)
        A = text_mask(a.text, f, a.size * S, a.tracking, a.pad * S, a.leading, st, so)
    if a.round:
        # blur, then cut again at half: corners round off, and the edge stays as crisp as the type's own (a ramp of
        # about 1.5 px; a softer cut leaves a blurred rim that reads as a clipped edge where a dark reflection meets it)
        sg = a.round * S
        A = np.clip((ndimage.gaussian_filter(A, sg) - 0.5) * (sg * 2.5066 / (1.5 * S)) + 0.5, 0, 1)
    M = A > 0.5
    D = ndimage.distance_transform_edt(M)
    R = a.radius * S if a.radius else max(4.0, np.percentile(D[M], 99) * 0.95)
    if bubble:
        g = ndimage.gaussian_filter(M.astype(np.float32), R * 0.55)
        h = np.sqrt(np.clip((g - 0.5) / 0.5, 0, 1))
        h = ndimage.gaussian_filter(h, R * 0.08) * R * a.depth
    else:  # bevel: round the edge over R, then a flat top
        # the distance from a mask twice as fine, averaged back: a pixel-stepped distance ripples the bevel like a comb
        M2 = ndimage.zoom(A, 2, order=1) > 0.5
        D2 = ndimage.distance_transform_edt(M2)
        D = D2[:2 * A.shape[0], :2 * A.shape[1]].reshape(A.shape[0], 2, A.shape[1], 2).mean((1, 3)) / 2
        t = np.clip(D / R, 0, 1)
        h = np.sqrt(1 - (1 - t) ** 2) * R * a.depth
        h = ndimage.gaussian_filter(h, max(1.0, R * 0.09))
    gy, gx = np.gradient(h)
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # reflect the view: a perspective camera above the sheet, so a flat face sweeps from sky (top) to ground
    Hh, Ww = h.shape
    F = a.focal * max(Hh, Ww)
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    cx, cy = Ww * 0.5, Hh * a.horizon
    v = np.stack([cx - xx, cy - yy, np.full_like(xx, F)], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    ndv = (n * v).sum(-1)
    r = 2 * ndv[..., None] * n - v
    if a.tilt:
        c, s = math.cos(a.tilt), math.sin(a.tilt)
        rx = r[..., 0] * c - r[..., 1] * s; ry = r[..., 0] * s + r[..., 1] * c
        r = np.stack([rx, ry, r[..., 2]], -1)
    if a.parallax:
        sx, sy = [float(q) * S for q in a.shift.split(',')]
        px = (xx + sx - cx) / Ww; py = (yy + sy - cy) / Ww
        r = r + a.parallax * np.stack([px, py, np.zeros_like(px)], -1)
        r /= np.linalg.norm(r, axis=-1, keepdims=True)
    col = env_colour(r[..., 0], r[..., 1], r[..., 2], a.env)
    # thin film at grazing angles
    film, w = thin_film(ndv, a.iri)
    col = col * (1 - w[..., None]) + (col * 0.35 + film * 0.75) * w[..., None]
    if a.tint:
        tc = rgb(a.tint)
        col = col * (1 - a.tint_amount) + col * tc[None, None, :] * a.tint_amount * 1.6
    # a little occlusion in the inner corners
    occ = ndimage.gaussian_filter(M.astype(np.float32), R * 0.9)
    col *= (0.80 + 0.20 * np.clip(occ * 1.4, 0, 1))[..., None]
    # the key light's highlight (upper left, toward the viewer), softened a little: at this power a pixel's worth of
    # ripple in the normals turns a highlight into a dotted line
    L = np.array([-0.45, -0.55, 0.70], np.float32); L /= np.linalg.norm(L)
    spec = np.clip((r * L).sum(-1), 0, 1) ** 60 * M
    col = np.clip(col + ndimage.gaussian_filter(spec, 1.2 * S)[..., None] * 0.6, 0, 1)
    out = Image.fromarray((np.dstack([col, A[..., None]]) * 255 + 0.5).astype(np.uint8))
    if S > 1:
        out = out.resize((out.width // S, out.height // S), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out.save(a.out)
    pad = 0 if a.mask else a.pad
    print(f'{a.out}: {out.width} x {out.height} px, the ink {pad} px inside each edge '
          f'(ink {out.width - 2 * pad} x {out.height - 2 * pad}), radius {R / S:.1f} px')


if __name__ == '__main__':
    main()
