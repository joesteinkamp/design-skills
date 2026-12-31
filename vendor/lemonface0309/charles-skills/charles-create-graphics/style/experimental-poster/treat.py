#!/usr/bin/env python3
"""Experimental poster: the photograph, and the one hard treatment it is pushed through.

    python3 -I treat.py frame <dir>/pic/<found>.jpg --out <dir>/pic/a.png --box 810x1145 --focus 0.5,0.5 [--zoom 1]
    python3 -I treat.py <mode> <dir>/pic/a.png --out <dir>/pic/<name>.png [options] [--seed N]
    python3 -I treat.py photo ...   (a request for the session's image model; untested)

frame   A found photograph (experimental-poster-pictures.md, "Frame it") cut to the box it fills, before any treatment:
        --box WxH (the box in CSS px on the template's 810 x 1145 canvas: 810x1145 when it bleeds), --focus x,y (the
        point of the photograph to hold, as fractions of its width and height), --zoom 1 (1 the largest crop of that
        shape; 2 half as wide), --flip (mirror it), --width (out, default twice the box: it renders at 1.333). It
        prints the crop's size in the photograph and warns when the crop is under 1.5 times the box at 1080 (zoom
        less, or pick a larger photograph). A found photograph keeps its own texture: no grain is added. Its noise in
        the blind set's copy (0.9 to 3.9 at 1080 on a Commons photograph of fog and water) sits in the set's
        pictures' (0.8 to 5.4, median 2.1), and a fine grain laid over it vanishes in the copy's H.264 pass.

photo   Untested: no judged piece used a generated photograph. Writes a request for the image model into specs.json
        (GPT Image 2.6, about $0.25 a picture), its words built from the set's measured camera and light, never from
        a look's or a maker's name. Send it with this session's image model and save the plain photograph in pic/;
        every treatment is made here. --camera:
          flash    a snapshot at night with direct on-camera flash: the near thing white-hot, the background falling
                   to near-black, hard shadow, slight motion (the set's figures at night, the flash-lit kids)
          film     35 mm colour film in flat overcast daylight, muted, fine grain, a little soft (fields, houses)
          macro    a macro lens a hand's width away: one eye or one detail fills the frame, depth of field a few mm
          far      a long lens from far off: one small figure in a wide, plain field or sky
          window   one window or doorway the only light in a dark room; the rest falls to near-black
          night    a figure or a thing lit from behind by one bright source in the dark (for burn)
          studio   one person or one object against a plain, even backdrop (for cut, so the matte is clean)
        --crop says how the frame cuts the subject ("cropped at the brow and the lips", "turned away", "seen from
        behind, small in the lower third"). The set shows a person whole and plain on 3 of 49: crop, turn or shrink.

Modes (each writes a picture the size of its input unless --width; --seed moves every seeded mark; a cut-out on
transparency keeps its transparency through any mode after the cut):
  burn      The picture's lights, or a figure, burned to clipped white with light spilling round it. --matte a
            matte from the kit's fusion/matte.py burns that figure whole; without it the lights over --at burn.
            --halo 0.035 (the spill's reach, share of the width), --spill 0.8, --tint "#hex" (the spill's colour,
            white by default), --rest 0.8 (the rest of the picture darkened), --mono (the rest to grey), --ghost 0.2
            (how much spill falls inside the figure: at 1 a large figure saturates to one flat white mask, round 1's
            "featureless blob"; at 0.2 it keeps its folds and the screen or grain laid on before the burn), --clip 0.4
            (with --matte: the share of the figure's own tones that clip to white; the rest keep its form at L 0.70
            to 1.0, whatever it wore).
  threshold One ink, two levels: --ink "#hex" --paper "#hex" --level auto|0.0-1.0 (auto splits the figure from its
            backdrop) --soften 0.0012 (share of W, blurred before the cut, so edges round off like toner) --noise
            0.02 (seeded breakup where tones sit near the level) --invert (the lights print in ink).
  screen    A regular screen: --kind dots|mesh|checker --cell 0.006 (period, share of W) --angle 45 --ink --paper.
            dots: one ink in round dots on paper. mesh: a 0/90 lattice of rounded cells multiplied over the
            picture, its contrast rising with the light (a fixed mesh, cells half the period). checker: a 50%
            chessboard over the darks, fading above grey 190. --seed shifts the screen's phase.
  map       The tones replaced by colours, darkest first: --stops "#2A2A2A,#E1001E,#FCF4F4" (two stops a duotone, three
            a tint or gradient map) --black 0.05 --white 0.95 (levels first).
  blur      A lens blur of --radius 0.03 W, --grey; --window x,y,w,h (fractions) stays sharp, cut with a hard edge.
  pixel     Mosaic blocks of --cell 0.025 W, inside --region x,y,w,h (fractions; default the whole picture) and,
            with --matte, only the blocks the matte half covers, so the edge steps round the subject (11's tongue,
            15's figure; never a grid across the sheet), --levels 0 (posterise the blocks to N levels).
  wash      A washed print: --lift 0.35 (the blacks lifted) --fade 0.5 (the colour faded) --cool 0 (a cold cast).
  cut       From a matte: --fill "#hex" a flat silhouette on transparency; --hole "#hex" the figure's shape cut out
            of the picture and filled flat; --keep the figure alone on transparency. --fill and --hole make the
            matte's edge hard (one level, one pixel of antialiasing; experimental-poster.md, step 6) and grow it by
            --grow 0.002 (share of the width, about 2 px at 1080) so no rim of the photographed figure shows outside
            the flat; --soft keeps the matte as it is. Make the matte with matte.py's --box tight round the figure
            (the figure filling most of the box), or its fingers and hair come back as mittens; then look at the
            hands and head at 4x.
  dust      Wear, never a texture: never to give a smooth photograph its grain (a critic on an earlier piece: "specks
            sprinkled evenly over a smooth photo"). Film dust and hair-thin scratches laid INTO the picture, never on
            a flat or the type: --n 12 --colour "#hex" (white by default: light specks that show on the darks)
            --opacity 0.5, seeded (the marks never land in the same places twice).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
KEEP = {"alpha": None}   # a cut-out's transparency, carried through any treatment that follows the cut

CAMERA = {
    "flash": "An unretouched snapshot taken at night with a small camera's direct on-camera flash: the nearest surfaces "
             "flare almost white, the background falls off into a dark that still shows its own surface and texture "
             "to the edges of the frame (never an empty black), one hard shadow sits just behind the subject, slight "
             "motion blur at the edges, colour a little greenish in the shadows, visible film grain all over.",
    "film": "An unretouched photograph on 35 mm colour negative film in flat, overcast daylight: soft light from the "
            "whole sky, no hard shadows, muted, slightly faded colour, fine grain, focus a little soft, an ordinary "
            "found photograph rather than a styled one.",
    "macro": "An unretouched macro photograph taken a hand's width away with a macro lens: the subject fills the "
             "frame edge to edge, depth of field only a few millimetres so most of it falls soft, every pore and fibre "
             "visible where it is sharp, soft daylight from one side, no make-up look, no retouching.",
    "far": "An unretouched photograph taken with a long lens from far away: one small figure in a wide, plain field "
           "or open ground under an even, pale sky, the figure no more than a fifth of the frame's height, flat "
           "overcast light, muted colour, fine grain.",
    "window": "An unretouched photograph of a dark interior where one window or open doorway is the only light: it "
              "glows close to white, the light falls across the floor and fades out, everything else sinks to "
              "near-black with a little detail, fine grain.",
    "night": "An unretouched photograph at night: the subject stands in front of one very bright light source that "
             "flares and wraps round its edges so the outline glows, the surroundings dark but lit where they are "
             "nearest the light, fine grain, a little haze in the air.",
    "studio": "An unretouched photograph against a plain, even, seamless backdrop of one light grey, one hard light "
              "from the front left, a crisp outline all round the subject with clear space round it, no props, "
              "fine grain.",
}
SHAPES = {"tall": (1088, 1536), "wide": (1536, 1088), "square": (1280, 1280)}


def hexrgb(h):
    h = h.strip().lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def load(path):
    im = Image.open(path)
    im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "PA") else im.convert("RGB")
    return im


def arr(im):
    return np.asarray(im.convert("RGB"), float) / 255


def save(a, path, alpha=None):
    a = np.clip(a, 0, 1)
    out = (a * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(out, "RGB")
    if alpha is None and KEEP["alpha"] is not None and KEEP["alpha"].shape == a.shape[:2]:
        alpha = KEEP["alpha"]
    if alpha is not None:
        im.putalpha(Image.fromarray((np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8), "L"))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    print(f"wrote {path} ({im.width} x {im.height})")


def luma(a):
    return a @ np.array([0.299, 0.587, 0.114])


def _box(a, k, axis):
    if k <= 1:
        return a
    pad = [(0, 0)] * a.ndim
    pad[axis] = (k // 2, k - 1 - k // 2)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis)
    zero = np.zeros_like(np.take(c, [0], axis=axis))
    c = np.concatenate([zero, c], axis=axis)
    n = a.shape[axis]
    return (np.take(c, np.arange(k, k + n), axis=axis) - np.take(c, np.arange(n), axis=axis)) / k


def blur(a, sigma):
    """A Gaussian blur of sigma px (three box passes each way), for a grey or a colour array."""
    if sigma < 0.3:
        return a
    w = max(1, int(round(math.sqrt(4 * sigma * sigma + 1))))
    out = np.asarray(a, float)
    for _ in range(3):
        out = _box(_box(out, w, 0), w, 1)
    return out


def smooth(e0, e1, x):
    t = np.clip((x - e0) / max(e1 - e0, 1e-6), 0, 1)
    return t * t * (3 - 2 * t)


def matte_of(path, shape):
    m = Image.open(path)
    m = m.getchannel("A") if m.mode in ("RGBA", "LA") else m.convert("L")
    m = m.resize((shape[1], shape[0]), Image.LANCZOS)
    return np.asarray(m, float) / 255


def box_of(spec, W, H):
    x, y, w, h = (float(v) for v in spec.split(","))
    return round(x * W), round(y * H), round((x + w) * W), round((y + h) * H)


# ---- the photograph's request --------------------------------------------------------------------------------

def cmd_photo(a):
    w, h = SHAPES[a.shape]
    words = (f"{a.subject.strip().rstrip('.')}. {('Framing: ' + a.crop.strip().rstrip('.') + '. ') if a.crop else ''}"
             f"{CAMERA[a.camera]} The frame holds one picture only. No text, no letters, no numbers, no signage, no "
             "logo, no watermark, no border, no collage.")
    path = Path(a.specs)
    specs = json.loads(path.read_text()) if path.exists() else {}
    specs[a.name] = {"prompt": words, "width": w, "height": h}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(specs, indent=1) + "\n")
    print(f"{path}: {a.name} ({w} x {h})\n  {words}")


# ---- treatments ----------------------------------------------------------------------------------------------

def cmd_burn(a, im):
    x = arr(im)
    H, W = x.shape[:2]
    g = luma(x)
    if a.matte:
        light = matte_of(a.matte, (H, W))
        light = smooth(0.15, 0.85, light)
    else:
        light = smooth(a.at - 0.12, a.at + 0.04, g)
    rest = x * a.rest
    if a.mono:
        rest = np.repeat(luma(rest)[..., None], 3, -1)
    # the burned thing: its own detail pushed past white, so it clips with only a ghost of its shape left
    hot = np.clip(x * 0.35 + 0.85, 0, 1)
    if a.matte:
        # a figure: its own tones stretched so its lightest --clip share clips to white and its darkest folds sit at
        # L 0.70, whatever it wore (a dark coat under the old fixed curve came out one flat grey or, with the spill,
        # one flat white: round 1)
        fig = g[light > 0.5]
        if fig.size > 100:
            lo, hi = np.percentile(fig, [2, 100 * (1 - a.clip)])
            t = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
            hot = np.repeat((0.70 + 0.30 * t)[..., None], 3, -1)
    out = rest * (1 - light[..., None]) + hot * light[..., None]
    # the spill: three reaches, so it falls off like light, not like one blur
    R = a.halo * W
    spill = 0.5 * blur(light, R * 0.25) + 0.3 * blur(light, R * 0.6) + 0.2 * blur(light, R * 1.4)
    spill = np.clip(spill * a.spill * 1.6, 0, 1)
    # the spill lights what is beside the figure; inside it the figure keeps its ghost (--ghost: how much of the
    # spill reaches inside). Round 1: the full spill inside saturated a large figure to one flat white mask, "a
    # featureless blob", "the screen and grain stop dead at its edge", where the set's burned figures keep their form
    spill = spill * (1 - (1 - a.ghost) * light)
    tint = hexrgb(a.tint) if a.tint else np.ones(3)
    out = 1 - (1 - out) * (1 - spill[..., None] * tint)
    save(out, a.out)


def otsu(g):
    """The level that best splits the picture's tones in two (Otsu): a figure from its backdrop."""
    h, e = np.histogram(np.clip(g, 0, 1), bins=256, range=(0, 1))
    h = h.astype(float)
    w0 = np.cumsum(h)
    w1 = w0[-1] - w0
    m = np.cumsum(h * (e[:-1] + e[1:]) / 2)
    mu0 = m / np.maximum(w0, 1)
    mu1 = (m[-1] - m) / np.maximum(w1, 1)
    k = int(np.argmax(w0 * w1 * (mu0 - mu1) ** 2))
    return float(e[k + 1])


def cmd_threshold(a, im):
    x = arr(im)
    H, W = x.shape[:2]
    g = blur(luma(x), a.soften * W)
    if a.noise:
        rng = np.random.default_rng(a.seed)
        n = rng.normal(0, 1, (H // 2 + 1, W // 2 + 1))
        n = np.asarray(Image.fromarray(n.astype(np.float32), "F").resize((W, H), Image.BILINEAR), float)[:H, :W]
        g = g + a.noise * n
    lvl = otsu(g) if a.level == "auto" else float(a.level)
    ink = 1 - smooth(lvl - 0.015, lvl + 0.015, g)          # the darks print
    if a.invert:
        ink = 1 - ink
    inkc, paper = hexrgb(a.ink), hexrgb(a.paper)
    out = paper * (1 - ink[..., None]) + inkc * ink[..., None]
    save(out, a.out)


def rotate(xx, yy, deg):
    t = math.radians(deg)
    return xx * math.cos(t) + yy * math.sin(t), -xx * math.sin(t) + yy * math.cos(t)


def cmd_screen(a, im):
    x = arr(im)
    H, W = x.shape[:2]
    P = max(3.0, a.cell * W)
    rng = np.random.default_rng(a.seed)
    ox, oy = rng.uniform(0, P, 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    g = luma(x)
    if a.kind == "dots":
        u, v = rotate(xx + ox, yy + oy, a.angle)
        spot = (np.cos(2 * np.pi * u / P) + np.cos(2 * np.pi * v / P)) / 4 + 0.5     # 0..1, 1 at the dot centres
        dark = 1 - blur(g, P * 0.15)
        ink = smooth(-0.06, 0.06, dark - (1 - spot))
        inkc, paper = hexrgb(a.ink), hexrgb(a.paper)
        out = paper * (1 - ink[..., None]) + inkc * ink[..., None]
    elif a.kind == "mesh":
        u, v = xx + ox, yy + oy
        fu, fv = (u % P) / P, (v % P) / P
        cell = smooth(0.18, 0.26, np.minimum(fu, 1 - fu)) * smooth(0.18, 0.26, np.minimum(fv, 1 - fv))
        k = 0.38 * smooth(0.05, 0.6, g)                    # the mesh shows in the lights, vanishes in the blacks
        out = x * (1 - k[..., None] * cell[..., None])
    else:  # checker
        u, v = rotate(xx + ox, yy + oy, a.angle)
        c = ((np.floor(u / P) + np.floor(v / P)) % 2).astype(float)
        c = blur(c, 0.6)
        k = 0.45 * (1 - smooth(0.62, 0.78, g))
        out = x * (1 - k[..., None] * c[..., None])
    save(out, a.out)


def cmd_map(a, im):
    x = arr(im)
    g = luma(x)
    g = np.clip((g - a.black) / max(a.white - a.black, 1e-6), 0, 1)
    stops = [hexrgb(s) for s in a.stops.split(",")]
    pos = np.linspace(0, 1, len(stops))
    out = np.zeros(x.shape)
    for c in range(3):
        out[..., c] = np.interp(g, pos, [s[c] for s in stops])
    save(out, a.out)


def cmd_blur(a, im):
    x = arr(im)
    H, W = x.shape[:2]
    soft = blur(x, a.radius * W)
    if a.grey:
        soft = np.repeat(luma(soft)[..., None], 3, -1)
        sharp = np.repeat(luma(x)[..., None], 3, -1)
    else:
        sharp = x
    out = soft
    if a.window:
        x0, y0, x1, y1 = box_of(a.window, W, H)
        out = soft.copy()
        out[y0:y1, x0:x1] = sharp[y0:y1, x0:x1]
    save(out, a.out)


def cmd_pixel(a, im):
    x = arr(im)
    H, W = x.shape[:2]
    c = max(2, round(a.cell * W))
    small = Image.fromarray((x * 255).astype(np.uint8)).resize((max(1, W // c), max(1, H // c)), Image.BOX)
    big = np.asarray(small.resize((W, H), Image.NEAREST), float) / 255
    if a.levels:
        big = np.round(big * (a.levels - 1)) / (a.levels - 1)
    keep = np.zeros((H, W), bool)
    x0, y0, x1, y1 = box_of(a.region, W, H) if a.region else (0, 0, W, H)
    keep[y0:y1, x0:x1] = True
    if a.matte:
        m = Image.fromarray((matte_of(a.matte, (H, W)) * 255).astype(np.uint8)).resize(small.size, Image.BOX)
        keep &= np.asarray(Image.fromarray(((np.asarray(m) >= 128) * 255).astype(np.uint8)).resize((W, H), Image.NEAREST)) > 127
    out = np.where(keep[..., None], big, x)
    save(out, a.out)


def cmd_wash(a, im):
    x = arr(im)
    g = luma(x)[..., None]
    x = g + (x - g) * (1 - a.fade)
    x = a.lift + x * (1 - a.lift)
    if a.cool:
        x = x * np.array([1 - a.cool * 0.06, 1, 1 + a.cool * 0.04])
    save(x, a.out)


def hard_edge(m, W, grow):
    """A flat part's edge from a soft matte: one level, about one pixel of antialiasing, then grown outward by `grow`
    (a share of the width) so the fill covers the figure's own rim in the photograph under it. An earlier silhouette
    kept the model's soft, short edge: a critic saw "a dark fringe at the head and shoulder where the mask misses"."""
    r = int(round(grow * W))
    if r > 0:
        g = Image.fromarray((np.clip(m, 0, 1) * 255 + 0.5).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(2 * r + 1))
        m = np.asarray(g, float) / 255
    m = blur(m, max(0.6, 0.0006 * W))
    return np.clip(smooth(0.42, 0.58, m), 0, 1)


def cmd_cut(a, im):
    x = arr(im)
    H, W = x.shape[:2]
    m = matte_of(a.matte, (H, W))
    if (a.fill or a.hole) and not a.soft:
        m = hard_edge(m, W, a.grow)
    if a.fill:
        save(np.ones(x.shape) * hexrgb(a.fill), a.out, alpha=m)
    elif a.hole:
        out = x * (1 - m[..., None]) + hexrgb(a.hole) * m[..., None]
        save(out, a.out)
    else:
        save(x, a.out, alpha=m)


def cmd_frame(a, im):
    """A found photograph cut to the shape of the box it fills, at a focus and a zoom, then sized for the render."""
    bw, bh = (float(v) for v in a.box.lower().split("x"))
    shape = bw / bh
    W, H = im.size
    cw, ch = (W, W / shape) if W / H <= shape else (H * shape, H)
    cw, ch = cw / max(a.zoom, 1.0), ch / max(a.zoom, 1.0)
    fx, fy = (float(v) for v in a.focus.split(","))
    x0 = min(max(fx * W - cw / 2, 0), W - cw)
    y0 = min(max(fy * H - ch / 2, 0), H - ch)
    im = im.convert("RGB").crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))
    if a.flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out_w = a.width or round(2 * bw)
    out_h = round(out_w * bh / bw)
    need = 1.5 * bw * 1.3333
    print(f"crop {round(cw)} x {round(ch)} px of the {W} x {H} photograph, at x {round(x0)}, y {round(y0)}")
    if cw < need:
        print(f"WARNING the crop is {round(cw)} px wide, under 1.5 times the box at 1080 ({round(need)} px): it will "
              "render soft. Zoom less, or pick a larger photograph")
    save(arr(im.resize((out_w, out_h), Image.LANCZOS)), a.out)


def cmd_dust(a, im):
    x = arr(im)
    W, H = im.size
    rng = np.random.default_rng(a.seed)
    lay = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lay)
    for _ in range(a.n):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
        L = rng.uniform(0.01, 0.05) * W
        t = rng.uniform(0, math.pi)
        bend = rng.uniform(-0.15, 0.15)
        pts = []
        for k in range(8):
            s = k / 7
            pts.append((x0 + math.cos(t + bend * s) * L * s, y0 + math.sin(t + bend * s) * L * s))
        d.line(pts, fill=int(255 * rng.uniform(0.5, 1)), width=max(1, round(rng.uniform(0.0012, 0.0028) * W)))
    for _ in range(a.n * 4):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.0006, 0.002) * W
        d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=int(255 * rng.uniform(0.4, 1)))
    alpha = (np.asarray(lay.filter(ImageFilter.GaussianBlur(0.6)), float) / 255 * a.opacity)[..., None]
    save(x * (1 - alpha) + hexrgb(a.colour) * alpha, a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("photo")
    p.add_argument("--subject", required=True)
    p.add_argument("--camera", choices=sorted(CAMERA), required=True)
    p.add_argument("--crop", default="")
    p.add_argument("--name", required=True)
    p.add_argument("--specs", required=True)
    p.add_argument("--shape", choices=sorted(SHAPES), default="tall")

    def add(name):
        s = sub.add_parser(name)
        s.add_argument("src")
        s.add_argument("--out", required=True)
        s.add_argument("--width", type=int)
        s.add_argument("--seed", type=int, default=1)
        return s
    s = add("burn")
    s.add_argument("--matte")
    s.add_argument("--at", type=float, default=0.78)
    s.add_argument("--halo", type=float, default=0.035)
    s.add_argument("--spill", type=float, default=0.8)
    s.add_argument("--tint")
    s.add_argument("--rest", type=float, default=0.8)
    s.add_argument("--mono", action="store_true")
    s.add_argument("--ghost", type=float, default=0.2)
    s.add_argument("--clip", type=float, default=0.4)
    s = add("threshold")
    s.add_argument("--ink", default="#2A2A2A")
    s.add_argument("--paper", default="#FEFDF7")
    s.add_argument("--level", default="auto")
    s.add_argument("--soften", type=float, default=0.0012)
    s.add_argument("--noise", type=float, default=0.02)
    s.add_argument("--invert", action="store_true")
    s = add("screen")
    s.add_argument("--kind", choices=["dots", "mesh", "checker"], default="dots")
    s.add_argument("--cell", type=float, default=0.006)
    s.add_argument("--angle", type=float, default=45)
    s.add_argument("--ink", default="#2A2A2A")
    s.add_argument("--paper", default="#FEFDF7")
    s = add("map")
    s.add_argument("--stops", required=True)
    s.add_argument("--black", type=float, default=0.05)
    s.add_argument("--white", type=float, default=0.95)
    s = add("blur")
    s.add_argument("--radius", type=float, default=0.03)
    s.add_argument("--grey", action="store_true")
    s.add_argument("--window")
    s = add("pixel")
    s.add_argument("--cell", type=float, default=0.025)
    s.add_argument("--region")
    s.add_argument("--matte", help="a matte (matte.py's): only the blocks it half covers")
    s.add_argument("--levels", type=int, default=0)
    s = add("wash")
    s.add_argument("--lift", type=float, default=0.35)
    s.add_argument("--fade", type=float, default=0.5)
    s.add_argument("--cool", type=float, default=0.0)
    s = add("cut")
    s.add_argument("--matte", required=True)
    s.add_argument("--fill")
    s.add_argument("--hole")
    s.add_argument("--keep", action="store_true")
    s.add_argument("--grow", type=float, default=0.002)
    s.add_argument("--soft", action="store_true")
    s = add("frame")
    s.add_argument("--box", default="810x1145")
    s.add_argument("--focus", default="0.5,0.5")
    s.add_argument("--zoom", type=float, default=1.0)
    s.add_argument("--flip", action="store_true")
    s = add("dust")
    s.add_argument("--n", type=int, default=12)
    s.add_argument("--colour", default="#FFFFFF")
    s.add_argument("--opacity", type=float, default=0.5)
    a = ap.parse_args()
    if a.mode == "photo":
        return cmd_photo(a)
    im = load(a.src)
    if a.width and a.width != im.width and a.mode != "frame":
        im = im.resize((a.width, round(im.height * a.width / im.width)), Image.LANCZOS)
    if im.mode == "RGBA" and a.mode != "cut":
        KEEP["alpha"] = np.asarray(im.getchannel("A"), float) / 255
    {"burn": cmd_burn, "threshold": cmd_threshold, "screen": cmd_screen, "map": cmd_map, "blur": cmd_blur,
     "pixel": cmd_pixel, "wash": cmd_wash, "cut": cmd_cut, "dust": cmd_dust, "frame": cmd_frame}[a.mode](a, im)


if __name__ == "__main__":
    main()
