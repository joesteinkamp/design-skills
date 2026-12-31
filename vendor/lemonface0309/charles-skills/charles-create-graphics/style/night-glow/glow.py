#!/usr/bin/env python3
"""Night glow: the picture's tool. Run with python3 -I (Pillow and NumPy only).

The look's picture is a night photograph graded to one hue, built from several layers, in which one subject is the
light. The sheet's picture comes in two files: pic/ground.png (everything but the subject, with its texture) and,
for a cut-out subject, pic/subject.png (the light on a transparent sheet, laid over the ground and the ghost word).
Every command reads and writes PNG. Fractions are of the sheet: 2160 x 2880 px, the kit's 1080 x 1440 sheet at 2x.

  glow.py fit <src> --out <png> [--w 2160 --h 2880] [--focus 0.5,0.5]
      Cover-crop and resize to the sheet's pixels.
  glow.py grade <src> --out <png> --stops "#0b0a14,#3e3481,#cfc8ff" [--at 0,0.6,1] [--median 0.27]
                [--black 1] [--white 99.7] [--light "#e4b460"] [--light-above 0.8]
                [--light-box x0,y0,x1,y1]
      Re-colour the picture by its lightness: the darkest tones take the first stop, the lightest the last, the tones
      between run through the stops in OKLab. Stops of one hue make a one-hue grade; three hues make a gradient map
      (violet darks, teal mids, cream lights). --median sets the finished picture's median lightness (OKLab L) by
      bending the tones, so a dark photograph's tones don't all crowd into the first stop. --at places the stops
      (default: even). --black and --white are the lightness percentiles that land on the first and last stop.
      --light "#e4b460" keeps a light inside a thing in its own colour: tones lighter than --light-above (0.8) in the
      photograph take that hue, so the glowing thing is warm and everything round it stays in the ground's one hue.
      --light-box x0,y0,x1,y1 (fractions) keeps that colour inside the box round the light, so lit hands or a glint
      elsewhere above --light-above stay in the ground's hue.
  glow.py light <src> --out <png> [--key auto] [--cut 0.1] [--fill "#ffffff"] [--halo "#ffffff"]
                [--radius 0.01] [--edge 0.003] [--placed 1] [--pad 0.15] [--strength 0.9] [--inside 0]
      A cut-out subject as the light. A subject shot on a plain backdrop is cut from it and becomes a light: its core
      is --fill (keep it white: the set's cut-outs burn to L 0.97 and above), it turns to the --halo colour over its
      last --edge of the sheet's width inside the outline, and a halo of that colour spreads --radius of the sheet's
      width past it. Give --placed the width you will give it in `place` (a share of the sheet), so --radius and
      --edge are true on the sheet. The picture is first padded by --pad of its width on every side with the
      backdrop, so the halo has room: the output is that much bigger, which `place`'s x, y, w include.
      --inside 0.15 lets 15% of the subject's own shading show through the core. Output is transparent.
  glow.py spill <src> --out <png> (--layer <subject-placed.png> | --above 0.85) [--reach 0.04] [--tint "#ffffff"]
                [--strength 1.5]
      The light falling on what is near it: every surface within --reach of the sheet's width from the light gives
      back light of the --tint colour in proportion to its own lightness, strongest at the light's edge and gone by
      --reach, so grass blades, ripples or the hands round it catch it and the gaps between stay dark. The light is
      the opaque part of --layer (a cut-out placed with `place blank`) or, for a light inside the picture, its tones
      above --above (the light itself is left as it is). Run it on the ground before `grain`. --reach 0.03 --strength 1 lifts a dark ground (L 0.29) by
      0.11 within 1% of the width of the light, 0.05 at 1 to 2% and nothing past 2.5%; with a cut-out's halo on top,
      that is Love Heavy's fall round its figure (L +0.30 within 1%, +0.07 to 0.09 at 1 to 2%, nothing past 3%).
  glow.py bloom <src> --out <png> [--above 0.78] [--radius 0.015] [--tint "#ffffff"] [--strength 0.8]
      For a light inside a photographed thing (a clock in an eye, a flower on fire) or a map's lightest band: tones
      above --above (OKLab L) glow past their edges, by --radius of the picture's width, weighted up to the picture's
      own lightest tones (its 99.9th percentile), so a band graded to L 0.75 blooms as fully as a white light. A light
      inside a thing, burned near white: two passes, --above 0.6 --radius 0.01 --strength 1.2, then --above 0.8
      --radius 0.06 (on a white disc: L 0.90 at its edge, 0.46 at 1.5% of the width, 0.26 at 4%; the set's clock:
      0.83, 0.41, 0.26). A map's band: one pass, --above 0.2 under the band's L, --radius 0.04, --strength 1.5 (a
      cream band at L 0.72 on a ground at 0.25 stays 0.72, and round it the air reads 0.53 at its edge, 0.42 at 1 to
      2% of the width, 0.28 at 4 to 5%). One pass at 0.78 and 0.015 adds under 0.03 of L, which reads as no glow.
      The glow falls round the light, never on it, so a map's band keeps its L.
  glow.py dim <src> --out <png> --box x0,y0,x1,y1 [--box ...] [--above 0.5] [--keep 0.3] [--feather 0.02]
      Paints down a light that isn't the subject: inside each box (fractions, its edge feathered over --feather of
      the width) tones lighter than --above (OKLab L) keep --keep of their height over it, colour in step. For glints,
      surf or a lamp before a map's `grade`; never the hands or surface a light inside a thing lights (rule 1 keeps them).
  glow.py place <ground|blank> --out <png> --add "<png>,x,y,w[,normal|screen[,opacity[,flip|mirror]]]" [--add ...]
                [--w --h]
      Lay pictures on the ground: x, y the top-left corner and w the width, as fractions of the ground. With `blank`
      for the ground, they go on a transparent sheet of --w x --h: that is how pic/subject.png is made. `flip` turns
      a picture upside down (a figure ghosted dark and upside down, like a reflection), `mirror` left to right.
  glow.py sink <layer.png> --ground <ground.png> --out <png> --y 0.71 [--depth 0.012] [--seed 2]
      Sets the subject into the scene: below --y (a share of the height) the layer fades out through a ragged band
      --depth of the height deep that follows the ground's own bright detail, so grass, water or ash cross its foot.
  glow.py screen <src> --out <png> --boxes "x0,y0,x1,y1;..." [--cell 6.5] [--angle 45] [--ink "#160f33"]
                 [--haze 50] [--light] [--opacity 0.8] [--feather 0.45] [--seed 1]
      Halftone dots in ragged patches inside the lit haze: each box (fractions) holds an ellipse that fades out over
      --feather of its radius, and only the parts of it lighter than the --haze percentile of the picture take dots.
      Dots sit on a grid --cell px apart at --angle (6.5 px on a 2160 sheet: the set's 0.27 to 0.31% of the width),
      grow with the tone under them, vary in size and drop out here and there. Dark --ink dots, or with --light pale
      ones.
  glow.py contour <src> --out <png> --levels 0.45,0.62 [--within <png>] [--blur 0.006] [--width 1.5]
                  [--colour "#ffffff"] [--opacity 0.5] [--dust 0] [--seed 1]
      Hairlines tracing the picture's lightness at each level, on transparent ground, for `place ... screen`. Trace
      the graded photograph at 2 or 3 of its own tones (`--blur` 0.004, `--dust` 0.3), so the lines run across the
      picture faint and broken, as the set's do; never trace a cut-out's layer, whose lines come out as neat
      outlines round the subject. A transparent layer is traced as if laid on black. --within keeps only the lines
      where that picture (same size) is opaque. --dust 0.5 breaks each line into specks.
  glow.py wear --out <png> [--w 2160 --h 2880] [--scratches 10] [--specks 500] [--seed 3]
      White scratches and dust on transparent ground, laid over the ground at 30 to 60% opacity. The dust gathers
      in drifts rather than spreading evenly.
  glow.py grain <src> --out <png> [--sigma 11] [--clump 0.4] [--seed 5]
      Monochrome grain over the whole picture: per-pixel noise of --sigma (0 to 255), with --clump 0 to 1 of each
      speck bleeding into its neighbours like film (0 leaves digital noise). Sigma 11 at clump 0.4 measured σ 7.0 to
      7.6 on the picture and 5.3 to 7.0 on three renders (`check`). Run it on the ground, after place, screen and
      wear, and before the subject goes on.
  glow.py check <ground.png> [<layer.png> ...]
      The light, the ground, the second hue and the grain, with the layers laid on the ground in order: how much is
      above L 0.85 and how much of that the biggest patch holds, the cut-out's core, the ground's median lightness,
      spread and chroma, the share in a second hue, and the grain's σ on the flattest patches. Run it on the pictures
      before the type goes on; white type would count as light.
"""
import argparse, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def load(p):
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0


def load_rgba(p):
    return np.asarray(Image.open(p).convert("RGBA"), dtype=np.float32) / 255.0


def save_rgb(a, p):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(p)
    print(p)


def save_rgba(rgb, alpha, p):
    out = np.concatenate([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)[..., None]], -1)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA").save(p)
    print(p)


def hexrgb(h):
    h = h.strip().lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def gam(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def to_oklab(rgb):
    r, g, b = (lin(rgb[..., i]) for i in range(3))
    l = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def from_oklab(lab):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                    -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1)
    return gam(rgb)


def boxblur(a, r):
    for ax in (0, 1):
        pad = [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)]
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax, dtype=np.float64)
        n = a.shape[ax]
        hi, lo = [slice(None)] * a.ndim, [slice(None)] * a.ndim
        hi[ax], lo[ax] = slice(2 * r + 1, 2 * r + 1 + n), slice(0, n)
        a = ((c[tuple(hi)] - c[tuple(lo)]) / (2 * r + 1)).astype(np.float32)
    return a


def gblur(a, sigma):
    """Three box passes: a Gaussian of this sigma, in px."""
    if sigma < 0.5:
        return a
    r = max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
    for _ in range(3):
        a = boxblur(a, r)
    return a


def mask_filter(m, f):
    return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(f), np.float32) / 255


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def field(shape, scale, seed):
    """Low-frequency noise, mean 0 and std 1, with features about `scale` px across."""
    n = np.random.default_rng(seed).random(shape).astype(np.float32)
    n = gblur(n, scale)
    return (n - n.mean()) / (n.std() + 1e-6)


def cmd_fit(a):
    im = Image.open(a.src)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA") or "transparency" in im.info else "RGB")
    s = max(a.w / im.width, a.h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    fx, fy = (float(v) for v in a.focus.split(","))
    x0, y0 = int(round((im.width - a.w) * fx)), int(round((im.height - a.h) * fy))
    im.crop((x0, y0, x0 + a.w, y0 + a.h)).save(a.out)
    print(a.out)


def grade_map(t, stops, at):
    out = np.zeros(t.shape + (3,), np.float32)
    for i in range(len(stops) - 1):
        t0, t1 = at[i], at[i + 1]
        m = (t >= t0) & ((t <= t1) if i == len(stops) - 2 else (t < t1))
        u = ((t[m] - t0) / max(t1 - t0, 1e-6))[:, None]
        out[m] = stops[i] * (1 - u) + stops[i + 1] * u
    return out


def cmd_grade(a):
    rgb = load(a.src)
    L = to_oklab(rgb)[..., 0]
    lo, hi = np.percentile(L, a.black), np.percentile(L, a.white)
    t = np.clip((L - lo) / max(hi - lo, 1e-6), 0, 1)
    stops = [to_oklab(hexrgb(s)[None, None, :])[0, 0] for s in a.stops.split(",")]
    at = [float(v) for v in a.at.split(",")] if a.at else list(np.linspace(0, 1, len(stops)))
    if len(at) != len(stops):
        raise SystemExit("--at needs one position per stop")
    if a.median is not None:                      # bend the tones (t ** g) until the median lands on --median
        tm = float(np.median(t))
        Lat = lambda g: float(grade_map(np.array([tm ** g], np.float32), stops, at)[0, 0])
        G0, G1 = 0.25, 4.0                        # past these the bend posterizes the blacks or burns the lights
        if tm <= 1e-4 or not (Lat(G1) <= a.median <= Lat(G0)):
            black = float((t <= 1e-4).mean()) * 100
            print(f"can't land the median on L {a.median:.2f}: {black:.0f}% of the picture sits at the black point, and "
                  f"the median stays L {Lat(1):.2f} unbent. A picture more than half black has its median on the first "
                  f"stop: generate the ground with more faint ambient light, or lay the second scene on before grading.")
        else:
            lo_g, hi_g = G0, G1
            for _ in range(40):
                g = math.sqrt(lo_g * hi_g)
                if Lat(g) > a.median:
                    lo_g = g
                else:
                    hi_g = g
            t = t ** g
            print(f"tones bent by {g:.2f}: the median is L {Lat(g):.2f}")
    out = grade_map(t, stops, at)
    if a.light:                                   # a light inside a thing keeps its own colour; nothing else turns warm
        lt = to_oklab(hexrgb(a.light)[None, None, :])[0, 0]
        x = np.clip((L - (a.light_above - 0.06)) / 0.12, 0, 1)
        if a.light_box:                           # only inside the box (fractions), feathered over 2% of the width
            x0, y0, x1, y1 = (float(v) for v in a.light_box.split(","))
            Hh, Ww = L.shape
            yy, xx = np.mgrid[0:Hh, 0:Ww]
            f = 0.02 * Ww
            inside = np.minimum.reduce([xx - x0 * Ww, x1 * Ww - xx, yy - y0 * Hh, y1 * Hh - yy])
            x = x * np.clip(inside / f, 0, 1)
        w = (x * x * (3 - 2 * x))[..., None]
        out[..., 1:] = out[..., 1:] * (1 - w) + lt[1:] * w
        print(f"the light's colour on {(w[..., 0] > 0.5).mean() * 100:.2f}% of the picture (tones above L "
              f"{a.light_above:.2f} in the photograph)")
    save_rgb(from_oklab(out), a.out)


def cmd_light(a):
    src = Image.open(a.src).convert("RGB")
    rgb0 = np.asarray(src, np.float32) / 255
    if a.key == "auto":
        key = np.median(np.concatenate([rgb0[0], rgb0[-1], rgb0[:, 0], rgb0[:, -1]]), axis=0)
    else:
        key = hexrgb(a.key)
    p = int(round(a.pad * src.width))
    rgb = np.pad(rgb0, ((p, p), (p, p), (0, 0)), mode="constant")
    if p > 0:
        rgb[:p], rgb[-p:], rgb[:, :p], rgb[:, -p:] = key, key, key, key
    H, W, _ = rgb.shape
    m = (np.sqrt(((rgb - key) ** 2).sum(-1) / 3) > a.cut).astype(np.float32)
    m = mask_filter(mask_filter(m, ImageFilter.MinFilter(3)), ImageFilter.MaxFilter(3))      # specks off the backdrop go
    m = mask_filter(mask_filter(m, ImageFilter.MaxFilter(5)), ImageFilter.MinFilter(5))      # pinholes in the body close
    m = gblur(m, 0.8)
    px = W / max(a.placed, 1e-6)                  # this picture's px per sheet width, once placed
    r = a.radius * px
    halo = np.clip(gblur(m, r / 2) * 0.9 + gblur(m, r) * 0.7, 0, 1) * a.strength
    fill, hc = hexrgb(a.fill), hexrgb(a.halo)
    e = max(a.edge * px, 0.6)
    core = smooth((gblur(m, e) - 0.5) * 2.2)       # 0 at the outline, 1 a little inside it
    body = hc * (1 - core[..., None]) + fill * core[..., None]
    if a.inside > 0:
        shade = to_oklab(rgb)[..., 0][..., None]
        body = body * (1 - a.inside) + body * shade * a.inside
    ring = halo * (1 - m)
    alpha = np.clip(m + ring, 0, 1)
    colour = (body * m[..., None] + hc * ring[..., None]) / np.maximum(alpha[..., None], 1e-6)
    save_rgba(colour, alpha, a.out)
    print(f"subject covers {m.mean() * 100:.1f}% of this picture; padded by {p} px a side "
          f"({W} x {H}: give `place` the width this whole picture should span)")


def cmd_bloom(a):
    rgb = load(a.src)
    W = rgb.shape[1]
    L = to_oklab(rgb)[..., 0]
    top = max(float(np.percentile(L, 99.9)), a.above + 0.05)   # the light's own top, so a band graded to L 0.75 blooms
    hot = np.clip((L - a.above) / (top - a.above), 0, 1)[..., None]
    src = rgb * hot * hexrgb(a.tint)
    r = a.radius * W
    g = np.clip((gblur(src, r / 2) * 0.6 + gblur(src, r) * 0.4) * 2 * a.strength, 0, 1)
    g = g * (1 - hot)                                 # the glow falls round the light, not on it: a band keeps its L
    out = 1 - (1 - rgb) * (1 - g)
    lab = to_oklab(out)                               # and never outshines it: right at its edge and in a gap it
    cap = top - 0.03                                  # encloses (legs, fingers) the glow stops 0.03 under the light
    over = lab[..., 0] > np.maximum(cap, L)
    lab[..., 0] = np.where(over, np.maximum(cap, L), lab[..., 0])
    save_rgb(np.where(over[..., None], np.clip(from_oklab(lab), 0, 1), out), a.out)


def cmd_spill(a):
    rgb = load(a.src)
    H, W, _ = rgb.shape
    if a.layer:
        lay = load_rgba(a.layer)
        if lay.shape[:2] != (H, W):
            raise SystemExit(f"spill: {a.layer} is not the picture's size")
        src = lay[..., 3] > 0.5
    else:
        src = to_oklab(rgb)[..., 0] >= a.above
    if not src.any():
        raise SystemExit("spill: no light found (give --layer, or lower --above)")
    k = 4                                            # the distance from the light, on a quarter-size grid
    small = Image.fromarray((src * 255).astype(np.uint8)).resize((W // k, H // k), Image.BOX)
    m = np.asarray(small) > 60
    R = max(1, int(round(a.reach * W / k)))
    d = np.full(m.shape, R + 1, np.float32); d[m] = 0
    cur = m
    for i in range(1, R + 1):
        nxt = np.asarray(Image.fromarray((cur * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 127
        d[nxt & ~cur] = i
        cur = nxt
    d = np.asarray(Image.fromarray(d).resize((W, H), Image.BILINEAR), np.float32) * k
    f = np.clip(1 - d / (a.reach * W), 0, 1) ** 2
    Y = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]   # what a surface gives back: its own lightness
    f = np.where(src, 0, f)                          # what's round the light catches it; the light itself stays as it is
    lit = rgb + a.strength * f[..., None] * Y * hexrgb(a.tint)              # light of the tint's colour, falling on it
    save_rgb(lit, a.out)


def cmd_dim(a):
    rgb = load(a.src)
    H, W, _ = rgb.shape
    lab = to_oklab(rgb)
    L = lab[..., 0]
    yy, xx = np.mgrid[0:H, 0:W]
    f = max(a.feather * W, 1.0)
    w = np.zeros((H, W), np.float32)
    for b in a.box:
        x0, y0, x1, y1 = (float(v) for v in b.split(","))
        inside = np.minimum.reduce([xx - x0 * W, x1 * W - xx, yy - y0 * H, y1 * H - yy])
        w = np.maximum(w, np.clip(inside / f, 0, 1))
    newL = L - w * np.clip(L - a.above, 0, None) * (1 - a.keep)
    k = np.where(L > 1e-4, newL / np.maximum(L, 1e-4), 1.0)
    out = lab.copy()
    out[..., 0] = newL
    out[..., 1] *= k                                  # chroma in step with the lightness, so nothing turns grey or neon
    out[..., 2] *= k
    save_rgb(np.clip(from_oklab(out), 0, 1), a.out)


def cmd_place(a):
    blank = a.ground == "blank"
    if blank:
        out, alpha = np.zeros((a.h, a.w, 3), np.float32), np.zeros((a.h, a.w), np.float32)
    else:
        out, alpha = load(a.ground), None
    H, W, _ = out.shape
    for spec in a.add:
        parts = spec.split(",")
        x, y, w = (float(v) for v in parts[1:4])
        blend = parts[4] if len(parts) > 4 else "normal"
        op = float(parts[5]) if len(parts) > 5 else 1.0
        im = Image.open(parts[0]).convert("RGBA")
        turn = parts[6].strip() if len(parts) > 6 else ""
        if turn not in ("", "flip", "mirror"):
            raise SystemExit(f"place: the 7th field is flip or mirror, not {turn!r}")
        if turn == "flip":
            im = im.transpose(Image.FLIP_TOP_BOTTOM)
        elif turn == "mirror":
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        tw = max(1, int(round(w * W)))
        im = im.resize((tw, max(1, int(round(im.height * tw / im.width)))), Image.LANCZOS)
        lay = np.asarray(im, np.float32) / 255
        x0, y0 = int(round(x * W)), int(round(y * H))
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        dx1, dy1 = min(W, x0 + lay.shape[1]), min(H, y0 + lay.shape[0])
        if dx1 <= dx0 or dy1 <= dy0:
            continue
        piece = lay[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
        rgb, al = piece[..., :3], piece[..., 3] * op
        base = out[dy0:dy1, dx0:dx1]
        if blank:                                  # "over" on a transparent sheet, keeping the alpha
            ba = alpha[dy0:dy1, dx0:dx1]
            na = al + ba * (1 - al)
            out[dy0:dy1, dx0:dx1] = (rgb * al[..., None] + base * (ba * (1 - al))[..., None]) / np.maximum(na[..., None], 1e-6)
            alpha[dy0:dy1, dx0:dx1] = na
        else:
            mixed = 1 - (1 - base) * (1 - rgb) if blend == "screen" else rgb
            out[dy0:dy1, dx0:dx1] = base * (1 - al[..., None]) + mixed * al[..., None]
    if blank:
        save_rgba(out, alpha, a.out)
    else:
        save_rgb(out, a.out)


def cmd_sink(a):
    lay = load_rgba(a.src)
    g = to_oklab(load(a.ground))[..., 0]
    H, W = g.shape
    if lay.shape[:2] != (H, W):
        raise SystemExit("sink: the layer and the ground must be the same size (make the layer with `place blank`)")
    detail = g - gblur(g, 3)                        # the ground's own small bright things: blades, ripples, ash
    detail = detail / (np.percentile(np.abs(detail), 99) + 1e-6)
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    d = a.depth
    u = (yy - a.y) / max(d, 1e-6)                  # 0 at --y, 1 at the bottom of the band
    u = u + 0.35 * field((H, W), W * 0.004, a.seed) - 0.6 * np.clip(detail, 0, 1)
    keep = 1 - smooth(u)
    lay[..., 3] *= keep
    save_rgba(lay[..., :3], lay[..., 3], a.out)


def cmd_screen(a):
    rgb = load(a.src)
    H, W, _ = rgb.shape
    L = gblur(to_oklab(rgb)[..., 0], a.cell / 2)
    tone = L if a.light else 1 - L
    lo, hi = np.percentile(tone, 5), np.percentile(tone, 95)
    tone = np.clip((tone - lo) / max(hi - lo, 1e-6), 0, 1)
    rng = np.random.default_rng(a.seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = math.radians(a.angle)
    u = (xx * math.cos(ang) + yy * math.sin(ang)) / a.cell
    v = (-xx * math.sin(ang) + yy * math.cos(ang)) / a.cell
    iu, iv = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
    cell_rand = ((iu * 73856093) ^ (iv * 19349663) ^ (a.seed * 83492791)) % 10007 / 10007.0   # one draw per dot
    size = 0.48 * a.cell * np.sqrt(tone) * (0.75 + 0.5 * cell_rand)                          # dots vary in size
    size = np.where(((cell_rand * 7.31) % 1) < 0.12, 0, size)                                 # and some drop out
    d = np.hypot(u - iu - 0.5, v - iv - 0.5) * a.cell
    dot = np.clip(size - d + 0.5, 0, 1)
    mask = np.zeros((H, W), np.float32)
    for box in a.boxes.split(";"):
        x0, y0, x1, y1 = (float(v) for v in box.split(","))
        cx, cy, rx, ry = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H, max((x1 - x0) / 2 * W, 1), max((y1 - y0) / 2 * H, 1)
        e = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        mask = np.maximum(mask, np.clip((1 - e) / max(a.feather, 1e-3), 0, 1))
    mask = np.clip(mask * (1 + 0.45 * field((H, W), a.cell * 2.5, a.seed)), 0, 1)
    Lp = gblur(to_oklab(rgb)[..., 0], W * 0.01)
    if a.haze > 0:                                  # only the lit haze takes dots: none in the blacks
        th = np.percentile(Lp, a.haze)
        mask = mask * smooth((Lp - th) / 0.06 + 0.5)
    al = (dot * mask * a.opacity)[..., None]
    save_rgb(rgb * (1 - al) + hexrgb(a.ink) * al, a.out)


def cmd_contour(a):
    src = load_rgba(a.src)                            # a transparent layer (pic/subject.png) is traced as if on black
    rgb = src[..., :3] * src[..., 3:]
    H, W, _ = rgb.shape
    L = gblur(to_oklab(rgb)[..., 0], a.blur * W)
    lines = np.zeros((H, W), np.float32)
    for lv in (float(v) for v in a.levels.split(",")):
        m = (L > lv).astype(np.float32)
        lines = np.maximum(lines, m - mask_filter(m, ImageFilter.MinFilter(3)))
    if a.width > 1:                                   # 1 = one pixel; 3 = three, blended between (it jumped at 1.6)
        lines = lines + (mask_filter(lines, ImageFilter.MaxFilter(3)) - lines) * min((a.width - 1) / 2, 1)
    lines = gblur(lines, 0.6) * 1.6
    if a.within:
        w = load_rgba(a.within)
        if w.shape[:2] != (H, W):
            raise SystemExit("contour: --within must be the same size as the picture")
        lines = lines * np.clip(w[..., 3] * 1.5, 0, 1)
    if a.dust > 0:
        lines = lines * (np.random.default_rng(a.seed).random(lines.shape) > a.dust)
    save_rgba(np.broadcast_to(hexrgb(a.colour), (H, W, 3)), np.clip(lines, 0, 1) * a.opacity, a.out)


def cmd_wear(a):
    W, H = a.w, a.h
    im = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(im)
    rng = np.random.default_rng(a.seed)
    base = rng.uniform(0, math.pi)
    k = W / 1080
    for _ in range(a.scratches):
        ang = base + rng.normal(0, 0.4)
        ln = rng.uniform(0.02, 0.1) * H
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        segs = int(ln / (14 * k)) + 1
        shade = rng.uniform(60, 180)
        for s in range(segs):
            if rng.random() < 0.35:
                continue
            p0 = (x + math.cos(ang) * ln * s / segs, y + math.sin(ang) * ln * s / segs)
            p1 = (x + math.cos(ang) * ln * (s + 1) / segs, y + math.sin(ang) * ln * (s + 1) / segs)
            dr.line([p0, p1], fill=int(shade * rng.uniform(0.6, 1)), width=max(1, int(round(k))))
    dens = field((H // 8, W // 8), max(W // 8 * 0.08, 2), a.seed + 1)      # dust drifts: dense here, bare there
    dens = np.clip(dens + 0.3, 0, None) ** 2
    dens = dens / dens.max()
    placed = 0
    while placed < a.specks:
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if rng.random() > dens[min(int(y // 8), dens.shape[0] - 1), min(int(x // 8), dens.shape[1] - 1)]:
            continue
        r = rng.choice([0.6, 0.9, 1.4, 2.2, 3.4], p=[0.45, 0.3, 0.15, 0.07, 0.03]) * k
        dr.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.uniform(70, 230)))
        placed += 1
    al = np.asarray(im.filter(ImageFilter.GaussianBlur(0.5 * k)), np.float32) / 255
    save_rgba(np.ones((H, W, 3), np.float32), al, a.out)


def cmd_grain(a):
    rgb = load(a.src)
    n = np.random.default_rng(a.seed).standard_normal(rgb.shape[:2]).astype(np.float32)
    if a.clump > 0:                                   # each speck bleeds into its neighbours, like film grain
        n = (1 - min(a.clump, 1)) * n + min(a.clump, 1) * 3 * boxblur(n, 1)
        n = n / (n.std() + 1e-6)
    save_rgb(rgb + (n * a.sigma / 255)[..., None], a.out)


def patches(mask):
    """Sizes of the 8-connected patches of a small boolean mask, largest first."""
    H, W = mask.shape
    lab = np.zeros((H, W), np.int32)
    parent = [0]

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for y, x in zip(*np.nonzero(mask)):
        ns = [lab[y + dy, x + dx] for dy, dx in ((-1, -1), (-1, 0), (-1, 1), (0, -1))
              if 0 <= y + dy and 0 <= x + dx < W and lab[y + dy, x + dx]]
        if not ns:
            parent.append(len(parent))
            lab[y, x] = len(parent) - 1
        else:
            r = min(find(n) for n in ns)
            lab[y, x] = r
            for n in ns:
                rn = find(n)
                if rn != r:
                    parent[rn] = r
    roots = np.array([find(v) for v in lab[mask]])
    return np.sort(np.unique(roots, return_counts=True)[1])[::-1] if len(roots) else np.array([])


def cmd_check(a):
    rgb = load(a.src)
    H, W, _ = rgb.shape
    first_alpha = None
    for p in a.layers:                               # the subject and anything else, laid on in order
        lay = load_rgba(p)
        if first_alpha is None:
            first_alpha = lay[..., 3]
        if lay.shape[:2] != (H, W):
            raise SystemExit(f"check: {p} is not the ground's size")
        al = lay[..., 3:]
        rgb = rgb * (1 - al) + lay[..., :3] * al
    lab = to_oklab(rgb)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    hot = L >= 0.85
    print(f"lightest (L >= 0.85): {hot.mean() * 100:.2f}% of the picture   (the set's dark sheets: 0 to 2.5%)")
    if hot.any():
        small = np.asarray(Image.fromarray((hot * 255).astype(np.uint8)).resize((270, round(270 * H / W)), Image.BOX)) > 40
        sizes = patches(np.asarray(Image.fromarray((small * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0)
        if len(sizes):
            print(f"  the biggest patch of it holds {sizes[0] / sizes.sum() * 100:.0f}%, in {len(sizes)} patches   "
                  f"(the set: 40 to 97%; the rest specks, bokeh or a sparkle)")
    if first_alpha is not None:                      # a cut-out comes as a layer; a light in the ground has no core
        # its core is the subject layer's opaque part, 0.4% of the width in from its edge, so the halo and the lit
        # ground round it never count (the old L >= 0.9 core read one cut-out at 84% or 87% as the ground moved)
        core = gblur((first_alpha >= 0.98).astype(np.float32), 0.002 * W) > 0.97
        if core.sum() > 200:
            inner = mask_filter(core.astype(np.float32), ImageFilter.MinFilter(5)) > 0.5
            g = L * 255
            res = g - boxblur(g, 1)
            sig = res[inner].std() if inner.sum() > 50 else float("nan")
            print(f"  the cut-out's core (its layer's opaque part, 0.4% of the width in): "
                  f"{(L[core] >= 0.97).mean() * 100:.0f}% at L 0.97 or more, grain σ {sig:.1f} inside   "
                  f"(the set's two cut-outs: 87 and 94%, σ under 1)")
    q25, q75 = np.percentile(L, [25, 75])
    print(f"ground: median L {np.median(L):.2f} (the set: 0.23 to 0.34, the grey sheet 0.68); "
          f"median chroma {np.median(C):.3f}")
    print(f"spread: a quarter of the picture under L {q25:.2f} and a quarter over {q75:.2f}, {q75 - q25:.2f} apart (the "
          f"set's dark sheets: over 0.42 to 0.67 and 0.18 to 0.43 apart on 4 of 5, Love Heavy's sea 0.33 and 0.09; "
          f"round 4's muddy sheets 0.31 to 0.37 and 0.06 to 0.13)")
    inc = C >= 0.03
    r = max(1, round(W * 0.0014))                    # an accent is a patch: colour noise scattered through grain is not one
    solid = lambda m: m & (boxblur(m.astype(np.float32), r) > 0.5)
    if inc.mean() < 0.03:                            # a neutral ground: whatever has colour is the second hue
        print(f"second hue: {solid(inc).mean() * 100:.2f}% of the picture in colour on a neutral ground   "
              f"(the set: 0.15 to 17.5% on 5 sheets of 6; the warm monotone sheet 0.01%)")
    else:
        sel = C >= 0.04
        hist = np.bincount((hue[sel] // 10).astype(int) % 36, weights=C[sel], minlength=36)
        hist = hist + np.roll(hist, 1) + np.roll(hist, -1)
        h0 = (int(np.argmax(hist)) * 10 + 5) % 360
        near = sel & (np.abs(((hue - h0 + 180) % 360) - 180) <= 25)     # the main hue: the chroma-weighted mean near the peak
        rad = np.radians(hue[near])
        h1 = float(np.degrees(np.arctan2((np.sin(rad) * C[near]).sum(), (np.cos(rad) * C[near]).sum())) % 360)
        dist = np.abs(((hue - h1 + 180) % 360) - 180)
        sec = solid(sel & (dist >= 60))
        away = f", its median {np.median(dist[sec]):.0f} degrees away" if sec.any() else ""
        print(f"second hue: {sec.mean() * 100:.2f}% of the picture 60 degrees or more from the main hue {h1:.0f}{away}   "
              f"(the set: 0.15 to 17.5% on 5 sheets of 6, at least 100 degrees away: 103 to 166; the warm monotone sheet "
              f"0.01%)")
    g = (rgb @ np.array([0.299, 0.587, 0.114], np.float32)) * 255
    res, shape = g - boxblur(g, 1), boxblur(g, 4)
    B = max(32, W // 22)
    rows, cols = H // B, W // B
    blk = lambda x: x[:rows * B, :cols * B].reshape(rows, B, cols, B)
    flat, sig, mean = blk(shape).std(axis=(1, 3)), blk(res).std(axis=(1, 3)), blk(g).mean(axis=(1, 3))
    ok = (mean > 18) & (mean < 237)
    pick = np.argsort(np.where(ok, flat, np.inf).ravel())[:6]
    print(f"grain: σ {np.median(sig.ravel()[pick]):.1f} on the flattest patches "
          f"(the set's two full-size sheets: 5.1 and 9.0; a clean generated photograph: 1.5 to 3)")


def main():
    ap = argparse.ArgumentParser(description="Night glow: the picture's tool")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fit"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--w", type=int, default=2160); s.add_argument("--h", type=int, default=2880)
    s.add_argument("--focus", default="0.5,0.5")
    s = sub.add_parser("grade"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--stops", required=True); s.add_argument("--at"); s.add_argument("--median", type=float)
    s.add_argument("--black", type=float, default=1); s.add_argument("--white", type=float, default=99.7)
    s.add_argument("--light"); s.add_argument("--light-above", type=float, default=0.8); s.add_argument("--light-box")
    s = sub.add_parser("light"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--key", default="auto"); s.add_argument("--cut", type=float, default=0.1)
    s.add_argument("--fill", default="#ffffff"); s.add_argument("--halo", default="#ffffff")
    s.add_argument("--radius", type=float, default=0.01); s.add_argument("--edge", type=float, default=0.003)
    s.add_argument("--placed", type=float, default=1.0); s.add_argument("--pad", type=float, default=0.15)
    s.add_argument("--strength", type=float, default=0.9); s.add_argument("--inside", type=float, default=0.0)
    s = sub.add_parser("spill"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--layer"); s.add_argument("--above", type=float, default=0.85)
    s.add_argument("--reach", type=float, default=0.04); s.add_argument("--tint", default="#ffffff")
    s.add_argument("--strength", type=float, default=1.5)
    s = sub.add_parser("bloom"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--above", type=float, default=0.78); s.add_argument("--radius", type=float, default=0.015)
    s.add_argument("--tint", default="#ffffff"); s.add_argument("--strength", type=float, default=0.8)
    s = sub.add_parser("dim"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--box", action="append", required=True); s.add_argument("--above", type=float, default=0.5)
    s.add_argument("--keep", type=float, default=0.3); s.add_argument("--feather", type=float, default=0.02)
    s = sub.add_parser("place"); s.add_argument("ground"); s.add_argument("--out", required=True)
    s.add_argument("--add", action="append", default=[])
    s.add_argument("--w", type=int, default=2160); s.add_argument("--h", type=int, default=2880)
    s = sub.add_parser("sink"); s.add_argument("src"); s.add_argument("--ground", required=True)
    s.add_argument("--out", required=True); s.add_argument("--y", type=float, required=True)
    s.add_argument("--depth", type=float, default=0.012); s.add_argument("--seed", type=int, default=2)
    s = sub.add_parser("screen"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--boxes", required=True); s.add_argument("--cell", type=float, default=6.5)
    s.add_argument("--angle", type=float, default=45); s.add_argument("--ink", default="#160f33")
    s.add_argument("--haze", type=float, default=50); s.add_argument("--light", action="store_true")
    s.add_argument("--opacity", type=float, default=0.8); s.add_argument("--feather", type=float, default=0.45)
    s.add_argument("--seed", type=int, default=1)
    s = sub.add_parser("contour"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--levels", required=True); s.add_argument("--within")
    s.add_argument("--blur", type=float, default=0.006)
    s.add_argument("--width", type=float, default=1.5); s.add_argument("--colour", default="#ffffff")
    s.add_argument("--opacity", type=float, default=0.5); s.add_argument("--dust", type=float, default=0)
    s.add_argument("--seed", type=int, default=1)
    s = sub.add_parser("wear"); s.add_argument("--out", required=True)
    s.add_argument("--w", type=int, default=2160); s.add_argument("--h", type=int, default=2880)
    s.add_argument("--scratches", type=int, default=10); s.add_argument("--specks", type=int, default=500)
    s.add_argument("--seed", type=int, default=3)
    s = sub.add_parser("grain"); s.add_argument("src"); s.add_argument("--out", required=True)
    s.add_argument("--sigma", type=float, default=11); s.add_argument("--clump", type=float, default=0.4)
    s.add_argument("--seed", type=int, default=5)
    s = sub.add_parser("check"); s.add_argument("src"); s.add_argument("layers", nargs="*")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
