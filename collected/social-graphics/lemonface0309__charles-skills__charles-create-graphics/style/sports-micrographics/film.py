"""The photograph of a motion blur sports poster: fit it to the sheet, smear it on a slow shutter, grade it.

    python3 -I film.py fit   <frame> --out pic/fit.png   [--focus 0.5,0.5] [--zoom 1.0] [--sheet WxH]
    python3 -I film.py smear <in> --out pic/smear.png --angle 0 --len 0.03 [--spin 0] [--across 0.1] [--hold "x,y,rx,ry"]
                             [--hold-len 0.2] [--centre x,y]
    python3 -I film.py finish out/piece.png --out out/finished.png [--soften 0.4] [--bloom 0.07] [--grain 6]
    python3 -I film.py grade <in> --out pic/graded.png [--floor 0.16] [--top 0.90] [--mid 0.34] [--contrast 1]
                             [--sat 0.85] [--cap 0.11] [--shadow 0.15] [--white 0.35] [--cream] [--hue H --tint 0.03]
                             [--mono H --keep 0.3] [--grain 6 --grain-size 1.8] [--seed 1]

fit    crops the frame to the test sheet's shape (1781:2048, 0.870) round --focus (fractions of the frame), --zoom
       crops further in, and writes it 2160 px wide: the render's own size (1080 CSS px at 2x). On another sheet,
       --sheet gives its <print-canvas> w x h in CSS px (1214x2048): the crop takes its shape, at twice its width.
smear  the slow shutter, laid over a frame that came out too sharp: every pixel streaks --len of the width along
       --angle (degrees, 0 = horizontal, 90 = vertical, positive turns down to the right), averaged in linear light
       so highlights streak as light. --spin turns the streaks round --centre (default the --hold's centre), so they
       curve round the body; it fans a long straight implement (a javelin, an oar), so keep it 0 there. --across
       widens each streak into a ribbon (0.08 a thin implement, 0.12 a body; more turns the streaks to a haze).
       --hold keeps one soft ellipse streaking only --hold-len of --len: the head, a cap or a collar, the one part the
       set keeps firm. Its centre x,y is a fraction of the frame's width and height (as print.mjs grid reads them), its
       radii rx,ry fractions of the width. The streak's ends fade (a Hann window), and a hair of blur across the travel
       keeps the source's grain from turning into scanlines. Smear before grading: grade adds the grain.
grade  the set's grade, measured on the four originals: blacks lifted to --floor and never crushed, the deepest
       shadows near neutral (--shadow: what share of their colour they keep), one quiet colour world with a soft
       ceiling on chroma (--sat scales it, --cap is the ceiling), highlights rolled off below --top so only a glint
       clips, and white kit kept white (--white: what share of its colour it keeps; --cream adds a warm cream, hue
       88, on top). --contrast above 1 adds a soft S round the middle. --hue H --tint T pushes the mids and lights
       toward one hue by T (0.02 to 0.05), never the skin, the whites or the deep shadows. --mono H turns the whole
       picture to hue H (a monotone world), skin included; --keep is the share of the scene's own colour that
       survives (0.3: warm skin still shows under the blue; 0 makes a flat two-tone, which judges caught).
       --grain adds monochrome film grain (sigma in 8-bit levels at 2160 px wide), clumped like film's: drawn at
       1/--grain-size of the size and enlarged (1 is a fine, even digital noise, which judges caught), in the mid-tones, thinning to
       a sixteenth in the darks and a quarter in the lights (the set's darks carry 0.14-0.25 of the mids' grain, its
       lights about half). Its strength follows the world: sports-micrographics-pictures.md ("The worlds") gives --grain for each. Then it prints check.py's numbers for the photograph.
Needs Python 3 with Pillow and NumPy, nothing else.
"""
import argparse, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

OUT_W, ASPECT = 2160, 1781 / 2048


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def lin_to_oklab(c):
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklab_to_lin(L, a, b):
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                     -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                     -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def save(arr, p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(np.round(arr * 255), 0, 255).astype(np.uint8)).save(p)
    print(f"wrote {p} ({arr.shape[1]} x {arr.shape[0]})")


def cmd_fit(a):
    out_w, aspect = OUT_W, ASPECT                 # the template's canvas, unless --sheet names another
    if a.sheet:
        sw, sh = (float(v) for v in a.sheet.lower().split("x"))
        out_w, aspect = round(2 * sw), sw / sh
    im = Image.open(a.frame).convert("RGB")
    w, h = im.size
    fx, fy = (float(v) for v in a.focus.split(","))
    cw, ch = (w, w / aspect) if w / h < aspect else (h * aspect, h)
    cw, ch = cw / a.zoom, ch / a.zoom
    x0 = min(max(fx * w - cw / 2, 0), w - cw)
    y0 = min(max(fy * h - ch / 2, 0), h - ch)
    out = im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((out_w, round(out_w / aspect)), Image.LANCZOS)
    if cw < out_w / 1.8:
        print(f"WARN the crop is {round(cw)} px wide, enlarged {out_w / cw:.1f} times: ask the model for a larger frame or zoom less")
    save(np.asarray(out).astype(np.float32) / 255.0, a.out)


def bilinear(img, X, Y):
    H, W = img.shape[:2]
    X = np.clip(X, 0, W - 1.001)
    Y = np.clip(Y, 0, H - 1.001)
    x0 = X.astype(np.int32)
    y0 = Y.astype(np.int32)
    fx = (X - x0)[..., None]
    fy = (Y - y0)[..., None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy)
            + (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)


def path_blur(lin, length, angle, spin=0.0, centre=(0.5, 0.5), across=0.2):
    """The slow shutter: every pixel is averaged along its own path, a pan of `length` px along `angle` plus a turn of
    `spin` degrees round `centre` (fractions of the width and height), so the streaks curve round the body instead of
    combing the frame in one even direction. Weighted by a Hann window so the ends fade, in linear light. Then a blur
    across the travel of `across` times the length, so highlights melt into broad soft ribbons, not fine parallel
    lines. Works at half size when the streak is long (the blur keeps no detail that size would lose)."""
    if length < 1.5 and not spin:
        return lin
    H0, W0 = lin.shape[:2]
    half = length >= 24
    if half:
        img = lin[:H0 // 2 * 2, :W0 // 2 * 2].reshape(H0 // 2, 2, W0 // 2, 2, 3).mean(axis=(1, 3))
        length = length / 2
    else:
        img = lin
    H, W = img.shape[:2]
    n = int(min(48, max(9, round(length * 0.8 + abs(spin) * 2))))
    dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    cx, cy = centre[0] * W, centre[1] * H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    acc = np.zeros_like(img)
    wsum = 0.0
    for i in range(n):
        u = (i + 0.5) / n
        wgt = 0.5 - 0.5 * math.cos(2 * math.pi * u)
        t = (u - 0.5) * 1.3
        th = math.radians(spin) * t
        c, s_ = math.cos(th), math.sin(th)
        X = cx + c * (xx - cx) - s_ * (yy - cy) + t * length * dx
        Y = cy + s_ * (xx - cx) + c * (yy - cy) + t * length * dy
        acc += wgt * bilinear(img, X, Y)
        wsum += wgt
    acc /= wsum
    sig = max(0.6, across * length / 2.5)               # across the travel: a soft Gaussian, sigma from the length
    px, py = -dy, dx
    taps = [k for k in range(-int(3 * sig), int(3 * sig) + 1)]
    ws = np.array([math.exp(-0.5 * (k / sig) ** 2) for k in taps])
    ws /= ws.sum()
    out = np.zeros_like(acc)
    for k, wgt in zip(taps, ws):
        out += wgt * bilinear(acc, xx + k * px, yy + k * py)
    if half:
        big = np.zeros((H0, W0, 3), np.float32)
        for ch in range(3):
            big[..., ch] = np.asarray(Image.fromarray(out[..., ch].astype(np.float32), "F").resize((W0, H0), Image.BICUBIC))
        out = big
    return out


def cmd_smear(a):
    rgb = load(a.input)
    H, W = rgb.shape[:2]
    lin = srgb_to_lin(rgb)
    centre = (0.5, 0.5)
    if a.hold:
        x, y, rx, ry = (float(v) for v in a.hold.split(","))
        centre = (x, y)
    if a.centre:
        centre = tuple(float(v) for v in a.centre.split(","))
    full = path_blur(lin, a.len * W, a.angle, a.spin, centre, a.across)
    out = full
    if a.hold:
        short = path_blur(lin, a.len * a.hold_len * W, a.angle, a.spin * a.hold_len, centre, a.across)
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot((xx / W - x) / rx, (yy / W - y * H / W) / ry)   # x of the width, y of the height, radii of the width
        m = (1 - smoothstep(0.55, 1.0, d))[..., None]
        out = short * m + full * (1 - m)
    save(lin_to_srgb(out), a.out)


def cmd_grade(a):
    rgb = load(a.input)
    H, W = rgb.shape[:2]
    L, A, B = lin_to_oklab(srgb_to_lin(rgb))
    C0 = np.hypot(A, B)
    hue = np.arctan2(B, A)

    # tone: the source's 0.5% and 99.8% points go to the floor and the top, the median to --mid
    lo, hi, md = (float(np.percentile(L, p)) for p in (0.5, 99.8, 50))
    x = np.clip((L - lo) / max(1e-6, hi - lo), 0, 1)
    xm = min(0.95, max(0.05, (md - lo) / max(1e-6, hi - lo)))
    gamma = math.log((a.mid - a.floor) / (a.top - a.floor)) / math.log(xm)
    clamped = not 0.35 <= gamma <= 2.4
    gamma = min(2.4, max(0.35, gamma))
    x = x ** gamma
    if a.contrast != 1.0:                       # a soft S round the middle
        s = 1 / (1 + np.exp(-(x - 0.5) * 6 * a.contrast))
        s0, s1 = 1 / (1 + math.exp(3 * a.contrast)), 1 / (1 + math.exp(-3 * a.contrast))
        x = (s - s0) / (s1 - s0) * 0.5 + x * 0.5
    L2 = a.floor + (a.top - a.floor) * x

    # chroma: the source's own colour scaled, turned (--mono) or pushed (--hue/--tint), capped once, then neutral in
    # the deep shadows, kept low on white kit and rolled off in the highlights
    hdeg = np.degrees(hue) % 360
    skin = smoothstep(0.025, 0.05, C0) * ((hdeg > 22) & (hdeg < 78))
    white = smoothstep(0.50, 0.75, L2) * (1 - smoothstep(0.035, 0.09, C0))
    A2, B2 = A * a.sat, B * a.sat
    if a.mono is not None:
        h = math.radians(a.mono)
        Cs = np.hypot(A2, B2)
        k0 = a.keep                              # the share of the scene's own colour that survives (warm skin under blue)
        A2, B2 = k0 * A2 + (1 - k0) * Cs * math.cos(h), k0 * B2 + (1 - k0) * Cs * math.sin(h)
    if a.hue is not None and a.tint:
        h = math.radians(a.hue)
        wt = smoothstep(a.floor + 0.03, a.floor + 0.25, L2) * (1 - 0.6 * smoothstep(0.75, 0.95, L2))
        wt = wt * (1 - 0.8 * white) * (1 - (0.0 if a.mono is not None else 0.75) * skin)
        A2, B2 = A2 + a.tint * wt * math.cos(h), B2 + a.tint * wt * math.sin(h)
    Cn = np.hypot(A2, B2)
    k = np.where(Cn > 1e-6, a.cap * np.tanh(Cn / a.cap) / np.maximum(Cn, 1e-6), 1)
    k = k * (a.shadow + (1 - a.shadow) * smoothstep(a.floor + 0.01, a.floor + 0.20, L2))
    k = k * (1 - white * (1 - a.white))
    k = k * (1 - 0.45 * smoothstep(0.80, 0.96, L2))
    A2, B2 = A2 * k, B2 * k
    if a.cream:
        A2 = A2 + 0.024 * white * math.cos(math.radians(88))
        B2 = B2 + 0.024 * white * math.sin(math.radians(88))
    out = lin_to_srgb(oklab_to_lin(L2, A2, B2))

    if a.grain > 0:
        rng = np.random.default_rng(a.seed)          # film grain clumps: noise drawn at 1/--grain-size and enlarged
        gh, gw = max(8, round(H / a.grain_size)), max(8, round(W / a.grain_size))
        n0 = rng.standard_normal((gh, gw)).astype(np.float32)
        n = np.asarray(Image.fromarray(n0, "F").resize((W, H), Image.BICUBIC)).astype(np.float32)
        n = (n - n.mean()) / n.std()
        bell = 0.06 + 0.94 * smoothstep(a.floor + 0.02, a.floor + 0.22, L2)   # the set's darks: 0.14-0.25 of the mids
        bell *= 1 - 0.75 * smoothstep(0.62, 0.88, L2)                         # and its lights about half
        out = out + (n * bell * a.grain / 255.0)[..., None]
    save(np.clip(out, 0, 1), a.out)
    print(f"grade: source L 0.5% {lo:.3f}, median {md:.3f}, 99.8% {hi:.3f}; gamma {gamma:.2f}")
    if clamped:
        print("WARN --mid is out of reach for this frame (gamma held at its limit): change --floor or --top, or --contrast")
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    import check
    o = check.measure(a.out, True)
    g, gr, bl = o["grade"], o["grain"], o["blur"]
    print(f"check: darkest 1% L {g['L_p1']} | median {g['L_p50']} | lightest 0.1% {g['L_top']} | deepest 2% C {g['deep_C']} | C p95 {g['C_p95']} | C top {g['C_top']} | hue {g['hue_mean']} +-{g['hue_sd']}")
    print(f"       lightest 3% L {g['top3_L']} C {g['top3_C']} at hue {g['top3_hue']} | whites {g['whites_share']:.1%}" + (f" lean C {g['whites_C']} at hue {g['whites_hue']}" if 'whites_C' in g else "") + f" | grain mids {gr['mids']} darks {gr['darks']} | crisp edges {bl['sharp_share']:.2%}")
    P, Wn = check.problems(o, True)
    for w in Wn:
        print("WARN " + w)
    for p in P:
        print("PROBLEM " + p)


def cmd_finish(a):
    """The type printed into the photograph: the white type and marks bloom a little into the dark round them, their
    light spreads a little past their edges (10-90% about 1.8-2 px at 1080 wide, not a rendered 1.6), and a fine
    grain runs through their soft edges and through small type. Every stroke 5 px or wider keeps its inside exactly as
    set: flat #FFFFFF, no grain (the set's numerals and codes measure L 0.996-1.0, SD under 0.005; judges caught our
    speckled, off-white numerals twice). Nothing gets darker, so no ring forms round the type, and the photograph
    keeps its own grain. --soften is the size the sheet is shrunk to and enlarged from for the spread: smaller spreads
    further (0.4 the set's; 0.55 crisper). Run on the render (out/piece.png); never on the photograph alone."""
    from PIL import ImageFilter
    rgb = load(a.input)
    H, W = rgb.shape[:2]
    lin = srgb_to_lin(rgb)
    L, A, B = lin_to_oklab(lin)
    ink = smoothstep(0.88, 0.96, L) * (1 - smoothstep(0.04, 0.08, np.hypot(A, B)))   # white and cream type
    m8 = Image.fromarray(np.clip(ink * 255, 0, 255).astype(np.uint8), "L")
    glow = np.asarray(m8.filter(ImageFilter.GaussianBlur(a.bloom_r * W))).astype(np.float32) / 255.0
    near = np.asarray(m8.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255.0
    near = np.clip(near * 1.5, 0, 1)[..., None]                 # the type and about 4 px round it
    lin = lin + a.bloom * glow[..., None] * (1 - lin)
    im = Image.fromarray(np.clip(np.round(lin_to_srgb(lin) * 255), 0, 255).astype(np.uint8))
    sharp = np.asarray(im).astype(np.float32) / 255.0
    if a.soften < 1:
        soft = np.asarray(im.resize((round(W * a.soften), round(H * a.soften)), Image.LANCZOS)
                          .resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
        out = np.maximum(soft, sharp) * near + sharp * (1 - near)   # the letters' light spreads into the dark round
                                                                    # them; nothing gets darker: no ring, no halo
    else:
        out = sharp
    # the cores: white ink 2 px in from every edge (strokes 5 px and wider) stays exactly as set, flat and grainless
    solid = Image.fromarray(((ink > 0.5) * 255).astype(np.uint8), "L").filter(ImageFilter.MinFilter(5))
    core = np.asarray(solid) > 127
    corew = np.asarray(solid.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32) / 255.0
    out = out * a.ink
    if a.grain > 0:                                           # grain in the letters' soft edges and in small type only;
        rng = np.random.default_rng(a.seed)                   # the photograph keeps its own, from film.py grade
        n = rng.standard_normal((H, W)).astype(np.float32)
        wgt = near[..., 0] * (1 - corew)
        out = out + (n * wgt * a.grain / 255.0)[..., None]
    out = np.where(core[..., None], sharp, out)
    save(np.clip(out, 0, 1), a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fit")
    s.add_argument("frame")
    s.add_argument("--out", required=True)
    s.add_argument("--focus", default="0.5,0.5")
    s.add_argument("--zoom", type=float, default=1.0)
    s.add_argument("--sheet", help="the <print-canvas>'s w x h in CSS px, as 1214x2048 (default: the template's canvas)")
    s = sub.add_parser("smear")
    s.add_argument("input")
    s.add_argument("--out", required=True)
    s.add_argument("--angle", type=float, default=0.0)
    s.add_argument("--len", type=float, default=0.03)
    s.add_argument("--hold")
    s.add_argument("--hold-len", type=float, default=0.2)
    s.add_argument("--spin", type=float, default=0.0)
    s.add_argument("--centre")
    s.add_argument("--across", type=float, default=0.1)
    s = sub.add_parser("grade")
    s.add_argument("input")
    s.add_argument("--out", required=True)
    s.add_argument("--floor", type=float, default=0.16)
    s.add_argument("--top", type=float, default=0.90)
    s.add_argument("--mid", type=float, default=0.34)
    s.add_argument("--contrast", type=float, default=1.0)
    s.add_argument("--sat", type=float, default=0.85)
    s.add_argument("--cap", type=float, default=0.11)
    s.add_argument("--shadow", type=float, default=0.15)
    s.add_argument("--white", type=float, default=0.35)
    s.add_argument("--cream", action="store_true")
    s.add_argument("--hue", type=float)
    s.add_argument("--tint", type=float, default=0.0)
    s.add_argument("--mono", type=float)
    s.add_argument("--grain", type=float, default=6.0)
    s.add_argument("--grain-size", type=float, default=1.8)
    s.add_argument("--keep", type=float, default=0.3)
    s.add_argument("--seed", type=int, default=1)
    s = sub.add_parser("finish")
    s.add_argument("input")
    s.add_argument("--out", required=True)
    s.add_argument("--bloom", type=float, default=0.07)
    s.add_argument("--bloom-r", type=float, default=0.002)
    s.add_argument("--soften", type=float, default=0.4)
    s.add_argument("--ink", type=float, default=1.0)
    s.add_argument("--grain", type=float, default=6.0)
    s.add_argument("--seed", type=int, default=2)
    a = ap.parse_args()
    {"fit": cmd_fit, "smear": cmd_smear, "grade": cmd_grade, "finish": cmd_finish}[a.cmd](a)


if __name__ == "__main__":
    main()
