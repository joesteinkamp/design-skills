#!/usr/bin/env python3
"""Soft focus: one photograph, read four ways, as the ground of a poster.

  ground : the photograph defocused until its edges are gone and its shapes are not (blurred in linear light, as a lens does it)
  dots   : a halftone of small white squares cut from the SAME photograph, bigger where it is brighter, in patches
  lines  : hairline white contours, rings from one point bent by the defocused picture's brightness
  grain  : fine film grain over all of it

  python3 <style>/ground.py <photo> --out pic/ground.png [--size 2160x2880] [--box x,y,w,h] [--flip] [--rot 90]
      [--blur 0.03] [--sat 1.1] [--gain 1.05] [--lift 0.06] [--gamma 1.0] [--wb 1,1,1] [--fade top=0.16,bottom=0]
      [--dots pitch=0.022,max=0.48,alpha=0.28,detail=0.014,floor=0.0,curve=1.0,vfrom=0,vto=0,vend=0,vgone=0,patch=0.5,invert=0,round=0.18]
      [--lines gap=0.036,w=0.0015,alpha=0.5,cx=1.08,cy=-0.06,bend=0.5,calm=0.02,wave=0,r0=0.25,r1=1.1,soft=0.2,y0=-1,y1=2,ysoft=0.08]
      [--keep x,y,w,h,soft;x,y,w,h,soft] [--grain 0.035] [--seed 7] [--layers] [--no-dots] [--no-lines]

  python3 <style>/ground.py --tries work/a.jpg work/b.jpg ... --out work/tries.jpg [--blur 0.03] [--box x,y,w,h]
      a contact sheet of the candidates, each cropped to the sheet's shape and defocused, numbered in the order given:
      choose the photograph on this sheet, never on the sharp frames.

  Sizes given as fractions are shares of the output's WIDTH (cy, y0, y1, vfrom..vgone and the y and h of --keep are
  shares of its height). --size is the output in device px: 2160x2880 for the 1080 x 1440 sheet rendered at 2x.
  --box is the part of the photograph to use, as fractions of the photograph; it is then cropped to the output's
  shape from its centre.
  --dots: pitch is the screen's cell, max the largest square as a share of the cell, patch how much of the screen
          thins out and stops (0 is one even sheet); vfrom..vto is where the dots fade in down the sheet and
          vend..vgone where they fade out again, so they can keep to a band.
  --lines: rings round (cx, cy), which may lie off the sheet; gap between rings, w their thickness, bend how far the
          photograph's brightness pushes them (0.1 a record's grooves, 1.2 isobars), calm how far that brightness is
          smoothed first, wave slow swells; r0..r1 the nearest and farthest ring, y0..y1 the band they keep to.
  --keep clears the dots and lines from behind type: boxes in shares of the sheet, each with a soft edge in shares of
          the width (0.03 if left out). Dots shrink away whole, never cut.
  --layers also writes <name>-ground.png, <name>-dots.png and <name>-lines.png (the last two white on transparent).
  Every run also writes <name>-330.jpg, the ground 330 px wide: judge it there before any type is set.

  Needs python3 with Pillow and NumPy.
"""
import sys, math
import numpy as np
from PIL import Image

def kv(s, **defaults):
    out = dict(defaults)
    if s:
        for part in s.split(","):
            k, v = part.split("="); out[k.strip()] = float(v)
    return out

def args():
    a = sys.argv[1:]
    if not a or (a[0].startswith("--") and a[0] != "--tries"): print(__doc__); sys.exit(1)
    if a[0] == "--tries":
        n = 1
        while n < len(a) and not a[n].startswith("--"): n += 1
        o = {"tries": a[1:n], "photo": None}; i = n
    else:
        o = {"photo": a[0]}; i = 1
    flags = {"--flip", "--layers", "--no-dots", "--no-lines"}
    while i < len(a):
        if a[i] in flags: o[a[i][2:]] = True; i += 1
        else: o[a[i][2:]] = a[i + 1]; i += 2
    return o

def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c):
    c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def gauss(img, sigma):
    """Gaussian blur of a float array (H, W) or (H, W, C), reflect-padded, through the FFT."""
    if sigma <= 0: return img
    pad = int(min(max(8, 3 * sigma), min(img.shape[:2]) - 1))
    squeeze = img.ndim == 2
    if squeeze: img = img[..., None]
    p = np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode="reflect")
    H, W = p.shape[:2]
    fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.rfftfreq(W)[None, :]
    k = np.exp(-2 * (math.pi ** 2) * (sigma ** 2) * (fx ** 2 + fy ** 2))[..., None]
    out = np.fft.irfft2(np.fft.rfft2(p, axes=(0, 1)) * k, s=(H, W), axes=(0, 1))[pad:-pad, pad:-pad]
    return (out[..., 0] if squeeze else out).astype(np.float32)

def up(arr, size):
    """Bicubic resize of a float array to (W, H)."""
    if arr.ndim == 2: return np.asarray(Image.fromarray(arr.astype(np.float32), mode="F").resize(size, Image.BICUBIC))
    return np.stack([up(arr[..., c], size) for c in range(arr.shape[2])], axis=-1)

def smooth(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)

def value_noise(rng, size, cells):
    g = rng.random((max(2, int(cells * size[1] / size[0]) + 2), cells + 2)).astype(np.float32)
    return np.clip(up(g, size), 0, 1)

def keep_mask(spec, w, h):
    """1 where the texture may sit, falling to 0 inside each box of 'x,y,w,h[,soft];...' (shares of the sheet)."""
    m = np.ones((h, w), np.float32)
    if not spec: return m
    xs = (np.arange(w, dtype=np.float32) + 0.5) / w; ys = (np.arange(h, dtype=np.float32) + 0.5) / h
    for box in spec.split(";"):
        v = [float(t) for t in box.split(",")]
        x, y, bw, bh = v[:4]; soft = v[4] if len(v) > 4 else 0.03
        dx = np.maximum(np.maximum(x - xs, xs - (x + bw)), 0)[None, :]
        dy = (np.maximum(np.maximum(y - ys, ys - (y + bh)), 0) * h / w)[:, None]
        m = m * smooth(np.sqrt(dx * dx + dy * dy), 0.0, soft)
    return m

def cover(im, W, H, box=None):
    """The part of the photograph the sheet shows: --box first, then the sheet's shape from the centre."""
    if box:
        x, y, w, h = (float(v) for v in box.split(","))
        im = im.crop((int(x * im.width), int(y * im.height), int((x + w) * im.width), int((y + h) * im.height)))
    t = min(im.width / W, im.height / H); cw, ch = int(W * t), int(H * t)
    return im.crop(((im.width - cw) // 2, (im.height - ch) // 2, (im.width - cw) // 2 + cw, (im.height - ch) // 2 + ch))

def tries(o):
    """A contact sheet of candidates as the sheet would show them: cropped to its shape and defocused."""
    from PIL import ImageDraw
    W, H = (int(v) for v in o.get("size", "2160x2880").split("x"))
    cw = 300; ch = round(cw * H / W); gap = 14; cols = min(4, len(o["tries"])); rows = math.ceil(len(o["tries"]) / cols)
    sheet = Image.new("RGB", (gap + cols * (cw + gap), gap + rows * (ch + gap)), (24, 24, 24))
    for k, path in enumerate(o["tries"]):
        small = np.asarray(cover(Image.open(path).convert("RGB"), W, H, o.get("box")).resize((cw, ch), Image.LANCZOS), dtype=np.float32) / 255
        g = lin2srgb(gauss(srgb2lin(small), float(o.get("blur", 0.03)) * cw))
        tile = Image.fromarray((np.clip(g, 0, 1) * 255 + 0.5).astype(np.uint8))
        x, y = gap + (k % cols) * (cw + gap), gap + (k // cols) * (ch + gap)
        sheet.paste(tile, (x, y))
        d = ImageDraw.Draw(sheet); d.rectangle((x, y, x + 30, y + 22), fill=(24, 24, 24)); d.text((x + 7, y + 5), str(k + 1), fill=(255, 255, 255))
        print(f"{k + 1}  {path}")
    sheet.save(o["out"], quality=90); print(o["out"])

def main():
    o = args()
    if o.get("tries"): return tries(o)
    W, H = (int(v) for v in o.get("size", "2160x2880").split("x"))
    seed = int(o.get("seed", 7)); rng = np.random.default_rng(seed)
    im = Image.open(o["photo"]).convert("RGB")
    if "rot" in o: im = im.rotate(-float(o["rot"]), expand=True)
    if o.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = cover(im, W, H, o.get("box"))
    W0 = 432; H0 = round(W0 * H / W)
    small = np.asarray(im.resize((W0, H0), Image.LANCZOS), dtype=np.float32) / 255
    lin = srgb2lin(small)
    if "wb" in o: lin = lin * np.array([float(v) for v in o["wb"].split(",")], np.float32)      # white balance, in linear light

    # ---- ground: defocus in linear light, then clean the colour
    g = gauss(lin, float(o.get("blur", 0.03)) * W0)
    Y = (g * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    g = np.clip(Y + (g - Y) * float(o.get("sat", 1.1)), 0, None) * float(o.get("gain", 1.05))
    lift = float(o.get("lift", 0.06)); g = lift + (1 - lift) * g
    g = np.clip(g, 0, 1) ** float(o.get("gamma", 1.0))
    ground = lin2srgb(up(g, (W, H)))
    fade = kv(o.get("fade"), top=0, bottom=0)
    yy = (np.arange(H, dtype=np.float32) / H)[:, None, None]
    if fade["top"] > 0: ground = ground + (1 - ground) * (1 - smooth(yy, 0.0, fade["top"])) ** 1.5
    if fade["bottom"] > 0: ground = ground + (1 - ground) * smooth(yy, 1 - fade["bottom"], 1.0) ** 1.5
    out = ground.copy()

    # ---- dots: a square halftone of the photograph itself
    dots_a = np.zeros((H, W), np.float32)
    if not o.get("no-dots"):
        d = kv(o.get("dots"), pitch=0.022, max=0.48, alpha=0.28, detail=0.014, floor=0.0, curve=1.0, vfrom=0, vto=0, vend=0, vgone=0, patch=0.5, invert=0, round=0.18)
        lum = (lin2srgb(lin) * [0.2126, 0.7152, 0.0722]).sum(-1)
        f = gauss(lum, d["detail"] * W0)
        lo, hi = np.percentile(f, [3, 97]); f = np.clip((f - lo) / (hi - lo + 1e-6), 0, 1)
        if d["invert"]: f = 1 - f
        f = d["floor"] + (1 - d["floor"]) * f ** d["curve"]
        if d["patch"] > 0:      # patches where the screen thins out and stops, never one even sheet
            n = value_noise(rng, (W0, H0), 5); f = f * (1 - d["patch"] + d["patch"] * smooth(n, 0.30, 0.72))
        if d["vto"] != d["vfrom"]:
            v = (np.arange(H0, dtype=np.float32) / H0)[:, None]; f = f * smooth(v, d["vfrom"], d["vto"])
        if d["vgone"] > d["vend"] > 0:
            v = (np.arange(H0, dtype=np.float32) / H0)[:, None]; f = f * (1 - smooth(v, d["vend"], d["vgone"]))
        if o.get("keep"): f = f * keep_mask(o["keep"], W0, H0)
        p = d["pitch"] * W
        ny, nx = int(math.ceil(H / p)) + 1, int(math.ceil(W / p)) + 1
        ox = (W - (nx - 1) * p) / 2 - p / 2; oy = (H - (ny - 1) * p) / 2 - p / 2     # the screen is centred on the sheet
        # each cell's size, read at its centre
        cx = np.clip(((np.arange(nx) + 0.5) * p + ox) / W * W0, 0, W0 - 1).astype(int)
        cy = np.clip(((np.arange(ny) + 0.5) * p + oy) / H * H0, 0, H0 - 1).astype(int)
        half = 0.5 * p * d["max"] * f[np.ix_(cy, cx)]
        half[half < 0.9] = 0
        X = (np.arange(W, dtype=np.float32) - ox) / p; Yp = (np.arange(H, dtype=np.float32) - oy) / p
        ix = np.clip(np.floor(X).astype(int), 0, nx - 1); iy = np.clip(np.floor(Yp).astype(int), 0, ny - 1)
        dx = np.abs((X - ix - 0.5) * p)[None, :]; dy = np.abs((Yp - iy - 0.5) * p)[:, None]
        h = half[np.ix_(iy, ix)]; r = h * d["round"]
        qx = np.maximum(dx - (h - r), 0); qy = np.maximum(dy - (h - r), 0)
        sd = np.sqrt(qx * qx + qy * qy) - r + np.minimum(np.maximum(dx - (h - r), dy - (h - r)), 0)
        dots_a = (np.clip(0.5 - sd, 0, 1) * (h > 0)).astype(np.float32) * d["alpha"]
        out = out + (1 - out) * dots_a[..., None]

    # ---- lines: rings from a point, bent by the defocused picture's brightness
    lines_a = np.zeros((H, W), np.float32)
    if not o.get("no-lines"):
        l = kv(o.get("lines"), gap=0.036, w=0.0015, alpha=0.5, cx=1.08, cy=-0.06, bend=0.5, r0=0.25, r1=1.1, soft=0.2, wave=0.0, y0=-1, y1=2, ysoft=0.08, calm=0.02)
        xs = (np.arange(W, dtype=np.float32) / W)[None, :]; ys = (np.arange(H, dtype=np.float32) / W)[:, None]
        R = np.sqrt((xs - l["cx"]) ** 2 + (ys - l["cy"] * H / W) ** 2)
        Lb = gauss((lin2srgb(g) * [0.2126, 0.7152, 0.0722]).sum(-1), l["calm"] * W0)      # calm: how far the brightness is smoothed before it bends the rings
        Lb = (Lb - Lb.mean()) / (Lb.std() + 1e-6)
        fld = R + l["bend"] * 0.06 * up(Lb, (W, H))
        if l["wave"] > 0: fld = fld + l["wave"] * 0.09 * (value_noise(rng, (W, H), 3) - 0.5)      # slow swells, never a wobble
        G = fld / l["gap"]
        gy, gx = np.gradient(G)
        dist = np.abs(G - np.round(G)) / (np.sqrt(gx * gx + gy * gy) + 1e-6)
        wpx = l["w"] * W
        a = np.clip(0.5 + wpx / 2 - dist, 0, 1)
        m = smooth(R, l["r0"], l["r0"] + l["soft"]) * (1 - smooth(R, l["r1"] - l["soft"], l["r1"]))
        yf = (np.arange(H, dtype=np.float32) / H)[:, None]      # a band of the sheet the lines keep to (y0..y1, shares of the height)
        m = m * smooth(yf, l["y0"], l["y0"] + l["ysoft"]) * (1 - smooth(yf, l["y1"] - l["ysoft"], l["y1"]))
        if o.get("keep"): m = m * keep_mask(o["keep"], W, H)
        lines_a = (a * m * l["alpha"]).astype(np.float32)
        out = out + (1 - out) * lines_a[..., None]

    # ---- grain
    amt = float(o.get("grain", 0.035))
    if amt > 0:
        n = rng.normal(0, 1, (H, W)).astype(np.float32)
        n = 0.62 * n + 0.38 * np.asarray(Image.fromarray(n, mode="F").resize((W // 2, H // 2), Image.BILINEAR).resize((W, H), Image.BICUBIC)) * 1.6
        lumo = out.mean(-1, keepdims=True)
        out = out + n[..., None] * amt * (0.55 + 0.45 * 4 * lumo * (1 - lumo))
        tint = rng.normal(0, 1, (H, W, 3)).astype(np.float32) * amt * 0.22
        out = out + tint

    def save(arr, path): Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)
    save(out, o["out"])
    base = o["out"].rsplit(".", 1)[0]
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((330, round(330 * H / W)), Image.LANCZOS).save(base + "-330.jpg", quality=90)
    if o.get("layers"):
        save(ground, base + "-ground.png")
        for nm, al in (("dots", dots_a), ("lines", lines_a)):
            rgba = np.dstack([np.ones((H, W, 3), np.float32), al]); Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(f"{base}-{nm}.png")
    print(o["out"], f"{W}x{H}", "and", base + "-330.jpg")

if __name__ == "__main__":
    main()
