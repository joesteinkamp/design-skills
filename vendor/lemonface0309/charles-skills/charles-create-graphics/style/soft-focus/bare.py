#!/usr/bin/env python3
"""Soft focus, the bare way: the photograph's tool. python3 with Pillow and NumPy.

One photograph of nature, blurred the way a camera blurs it, its tones held inside the look's range, with film
grain on it. Type and marks go on top in HTML, so they stay clean (the grain is on the photograph only).

  python3 <style>/bare.py ground <photo> --out pic/ground.png [--size 2160x2700] [--box x,y,w,h] [--flip] [--rot 90]
      [--sweep angle=-8,len=0.12,curve=0,tilt=0,pause=0.08,shake=0.004,seed=3]
      [--lens r=0.03]
      [--zoom amount=0.10,cx=0.5,cy=0.5]
      [--sat 1.0] [--gain 1.0] [--lo 0.035] [--hi 0.96] [--wb 1,1,1]
      [--grain fine|heavy|dark|none|sigma=7.5,clump=1.8] [--seed 7] [--dark]

  --dark   the dark ground (soft-focus-bare.md, "The two grounds"): the tones line checks the dark ground's ranges
           instead of daylight's, and the grain is `dark` unless --grain says otherwise.

  python3 <style>/bare.py tries <photo>... --out work/tries.jpg [--size 2160x2700] [--box x,y,w,h]
      [--sweep ... | --lens ... | --zoom ...]
      A contact sheet of the candidates, each cropped to the sheet's shape and blurred as given, numbered in the order
      given: choose the photograph on this sheet, never on the sharp frames.

The blurs (sizes are shares of the output's WIDTH; give one, or --lens with --sweep for a swept shot that was also
out of focus):
  --sweep  a slow shutter swept across the scene. angle: the streaks' direction in degrees from horizontal, positive
           rising to the right (0 a level pan, 90 a tilt up). len: how far the camera travelled during the exposure,
           0.04 to 0.20. curve: how many degrees the angle turns from the sheet's left edge to its right; tilt: from its
           top to its bottom (a swing, not a slide: real sweeps are never one straight angle). pause: the share of
           the exposure the camera held still at the start, so the scene's brightest points keep a sharper core
           (0 to 0.15; past 0.15 the sharp core reads as a second exposure). shake: the hand's wobble across the path, 0 to 0.008.
  --lens   a lens focused far off: a disc of radius r (0.015 to 0.06), softened at its rim.
  --zoom   a zoom pulled during the exposure: streaks radiate from (cx, cy), amount 0.05 to 0.2.
All three are done in linear light, as a camera's sensor adds light: highlights smear into bright streaks and keep
their colour, where a blur in screen values greys them.

The tones: --lo and --hi are where the photograph's black and white land, in sRGB 0..1 (default 0.035 and 0.96:
no pure black, no pure white; white is kept for the type). --sat and --gain move colour and exposure a little (0.85
to 1.15). --wb r,g,b takes a cast off, in linear light.

The grain (on the photograph only; the HTML type over it stays clean), tuned where people meet the poster: the
1080 px copy (measured after a JPEG save, a 1080 resize and a second save, as a phone or the blind set shows it):
  fine     sigma 7.5/255 at 2160 px wide, two clump sizes (0.9 and 2.4 px): at 1080 noise 6.3, clumping 0.69; the
           set's fine grain at 1080 (r1 to r3): noise 5.0 to 6.7, clumping 0.57 to 0.90
  heavy    sigma 18/255, clumped 1.2 px: coarse film grain. At 1080: noise 17, clumping 0.47; r13 at 1080: 16, 0.45
  dark     the dark ground's: finer and less clumped than fine, strong in the mid and dark tones and fading almost to
           nothing in the near-black, as the dark ground's original does (its grain, high-passed at 3 px at 1080:
           8 to 9.5 from sRGB luma 0.20 up, 6 at 0.14 to 0.20, 3 at 0.06 to 0.10, 1.3 under 0.06; clumping 0.42 to 0.51)
  none     the photograph's own surface
  (speckle, per-pixel noise, was cut after round 1: at 1080 its clumping is 0.1, under every original's 0.43, and a
  critic read it as digital noise.)
  Its strength follows the tone only a little, as the set's does: the shadows carry 0.75 to 0.85 of the mid-tones'
  grain and the highlights about 0.75 (the set at 1080: shadows 0.4 to 0.95 of the mids, highlights 0.8 to 1.2).
  `dark` is the exception: it fades out below sRGB luma 0.20 and is gone by 0.02. It is grey (no colour noise).

Every run also writes <name>-330.jpg, the sheet 330 px wide: name what the photograph is of there, before any type.
Needs python3 with Pillow and NumPy.
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw

GRAIN = {"fine": (7.5, ((0.9, 0.5), (2.4, 0.87))), "heavy": (18.0, ((1.2, 1.0),)), "none": (0.0, ()),
         "dark": (9.6, ((1.2, 1.0),))}
TONE_FADE = {"dark": (0.02, 0.20)}      # the grain fades in below the second sRGB luma and is gone at the first


def kv(s, **defaults):
    out = dict(defaults)
    if s:
        for part in s.split(","):
            k, v = part.split("=")
            out[k.strip()] = float(v)
    return out


def parse():
    a = sys.argv[1:]
    if not a or a[0] not in ("ground", "tries"):
        print(__doc__)
        sys.exit(1)
    o = {"cmd": a[0], "photos": []}
    flags = {"--flip", "--dark"}
    i = 1
    while i < len(a):
        if a[i] in flags:
            o[a[i][2:]] = True
            i += 1
        elif a[i].startswith("--"):
            if i + 1 >= len(a):
                sys.exit(f"{a[i]} needs a value")
            o[a[i][2:]] = a[i + 1]
            i += 2
        else:
            o["photos"].append(a[i])
            i += 1
    if not o["photos"] or "out" not in o:
        sys.exit("give a photograph and --out (bare.py with no arguments prints the help)")
    return o


def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def fftconv(img, k):
    """Convolve an (H, W, C) float image with a small 2-D kernel (summing to 1), reflect-padded, through the FFT."""
    kh, kw = k.shape
    py, px = kh // 2 + 2, kw // 2 + 2
    p = np.pad(img, ((py, py), (px, px), (0, 0)), mode="reflect")
    H, W = p.shape[:2]
    K = np.zeros((H, W), np.float32)
    K[:kh, :kw] = k
    K = np.roll(K, (-(kh // 2), -(kw // 2)), axis=(0, 1))
    F = np.fft.rfft2(K)
    out = np.fft.irfft2(np.fft.rfft2(p, axes=(0, 1)) * F[..., None], s=(H, W), axes=(0, 1))
    return out[py:py + img.shape[0], px:px + img.shape[1]].astype(np.float32)


def gauss1(n, sigma):
    """Gaussian blur of a float (H, W) array, sigma in px, through the FFT (periodic: used on noise only)."""
    if sigma <= 0:
        return n
    H, W = n.shape
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.rfftfreq(W)[None, :]
    k = np.exp(-2 * (math.pi ** 2) * (sigma ** 2) * (fx ** 2 + fy ** 2))
    return np.fft.irfft2(np.fft.rfft2(n) * k, s=(H, W)).astype(np.float32)


def splat(k, x, y, w):
    """Add weight w at a sub-pixel point of kernel k (bilinear)."""
    x0, y0 = int(math.floor(x)), int(math.floor(y))
    fx, fy = x - x0, y - y0
    for dx, dy, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        if 0 <= y0 + dy < k.shape[0] and 0 <= x0 + dx < k.shape[1]:
            k[y0 + dy, x0 + dx] += w * ww


def sweep_kernel(Lpx, angle, pause, shake_px, rng):
    """The camera's path during the exposure, drawn as a kernel: a line Lpx long at `angle` (degrees, positive rising
    to the right), with `pause` of the weight held at its start and a slow wobble of shake_px across it."""
    Lpx = max(Lpx, 1.0)
    R = int(math.ceil(Lpx / 2 + shake_px * 2 + 3))
    k = np.zeros((2 * R + 1, 2 * R + 1), np.float32)
    a = math.radians(angle)
    ux, uy = math.cos(a), -math.sin(a)                 # image y runs down
    nx, ny = -uy, ux
    n = max(int(Lpx * 3), 8)
    ph1, ph2 = rng.random() * 6.28, rng.random() * 6.28
    for i in range(n):
        t = i / (n - 1)
        s = (t - 0.5) * Lpx
        wob = shake_px * (0.65 * math.sin(6.28 * 0.8 * t + ph1) + 0.35 * math.sin(6.28 * 2.1 * t + ph2))
        splat(k, R + s * ux + wob * nx, R + s * uy + wob * ny, (1 - pause) / n)
    if pause > 0:                                       # the held start: the camera had not begun to move
        splat(k, R - 0.5 * Lpx * ux, R - 0.5 * Lpx * uy, pause)
    return k / k.sum()


def disc_kernel(rpx):
    rpx = max(rpx, 0.8)
    R = int(math.ceil(rpx + 2))
    y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    d = np.sqrt(x * x + y * y)
    k = np.clip(rpx + 0.5 - d, 0, 1)                    # a disc with an anti-aliased rim
    k = k * (1 - 0.18 * (d / rpx) ** 2)                 # a little lighter at the rim, as a real lens's disc is not
    k = np.clip(k, 0, None)
    return (k / k.sum()).astype(np.float32)


def zoom_blur(lin, amount, cx, cy, steps=28):
    """Average copies scaled about (cx, cy) from 1 to 1 + amount, in linear light."""
    H, W = lin.shape[:2]
    acc = np.zeros_like(lin)
    chans = [Image.fromarray(lin[..., c].astype(np.float32), mode="F") for c in range(3)]
    px, py = cx * W, cy * H
    for i in range(steps):
        s = 1 + amount * i / (steps - 1)
        # output pixel (x, y) samples input at p + (x - p) / s
        coeffs = (1 / s, 0, px - px / s, 0, 1 / s, py - py / s)
        for c in range(3):
            acc[..., c] += np.asarray(chans[c].transform((W, H), Image.AFFINE, coeffs, resample=Image.BILINEAR))
    return acc / steps


def cover(im, W, H, box=None):
    """The part of the photograph the sheet shows: --box first, then the sheet's shape from the centre."""
    if box:
        x, y, w, h = (float(v) for v in box.split(","))
        im = im.crop((int(x * im.width), int(y * im.height), int((x + w) * im.width), int((y + h) * im.height)))
    t = min(im.width / W, im.height / H)
    cw, ch = int(W * t), int(H * t)
    return im.crop(((im.width - cw) // 2, (im.height - ch) // 2, (im.width - cw) // 2 + cw, (im.height - ch) // 2 + ch))


def blur(lin, o, rng):
    """The camera's blur, in linear light, at the working size."""
    H, W = lin.shape[:2]
    if o.get("lens"):
        l = kv(o["lens"], r=0.03)
        lin = fftconv(lin, disc_kernel(l["r"] * W))
    if o.get("zoom"):
        z = kv(o["zoom"], amount=0.10, cx=0.5, cy=0.5)
        lin = zoom_blur(lin, z["amount"], z["cx"], z["cy"])
    if o.get("sweep"):
        s = kv(o["sweep"], angle=-8, len=0.12, curve=0, tilt=0, pause=0.08, shake=0.004, seed=3)
        krng = np.random.default_rng(int(s["seed"]))
        Lpx, sh = s["len"] * W, s["shake"] * W
        if abs(s["curve"]) < 0.5 and abs(s["tilt"]) < 0.5:
            lin = fftconv(lin, sweep_kernel(Lpx, s["angle"], s["pause"], sh, krng))
        else:
            # the angle swings across the sheet: blur at several angles and blend by each pixel's own angle
            xs = (np.arange(W, dtype=np.float32) / (W - 1) - 0.5)[None, :]
            ys = (np.arange(H, dtype=np.float32) / (H - 1) - 0.5)[:, None]
            field = s["angle"] + s["curve"] * xs + s["tilt"] * ys
            lo_a, hi_a = float(field.min()), float(field.max())
            n = max(2, min(7, int(math.ceil((hi_a - lo_a) / 4)) + 1))
            angles = np.linspace(lo_a, hi_a, n)
            outs = [fftconv(lin, sweep_kernel(Lpx, a, s["pause"], sh, krng)) for a in angles]
            pos = (field - lo_a) / max(hi_a - lo_a, 1e-6) * (n - 1)
            res = np.zeros_like(lin)
            for i in range(n):
                w = np.clip(1 - np.abs(pos - i), 0, 1)[..., None]
                res += outs[i] * w
            lin = res
    return lin


def tone(lin, o):
    """Colour and exposure, then the photograph's black and white set inside the range (sRGB out)."""
    Y = (lin * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    lin = np.clip(Y + (lin - Y) * float(o.get("sat", 1.0)), 0, None) * float(o.get("gain", 1.0))
    s = lin2srgb(np.clip(lin, 0, 1))
    lo, hi = float(o.get("lo", 0.035)), float(o.get("hi", 0.96))
    return lo + (hi - lo) * s


def grain(img, spec, rng):
    if spec == "speckle":
        sys.exit("--grain speckle was cut after round 1: per-pixel noise reads as digital at phone size; use fine or heavy")
    if spec in GRAIN:
        sigma, layers = GRAIN[spec]
    else:
        g = kv(spec, sigma=7.5, clump=1.8)
        sigma, layers = g["sigma"], ((g["clump"], 1.0),)
    if sigma <= 0:
        return img
    H, W = img.shape[:2]
    n = np.zeros((H, W), np.float32)
    for clump, w in layers:
        g = gauss1(rng.normal(0, 1, (H, W)).astype(np.float32), clump)
        n += w * g / (g.std() + 1e-9)
    n /= n.std() + 1e-9
    L = (img * [0.2126, 0.7152, 0.0722]).sum(-1)
    if spec in TONE_FADE:
        gone, full = TONE_FADE[spec]
        amp = (sigma / 255.0) * np.clip((L - gone) / (full - gone), 0, 1) * (1 - 0.15 * L)
    else:
        amp = (sigma / 255.0) * (0.6 + 0.4 * 4 * L * (1 - L))
    return img + (n * amp)[..., None]


def oklab_of(im, width):
    a = np.asarray(im.resize((width, round(width * im.height / im.width)), Image.LANCZOS), dtype=np.float32) / 255
    l = srgb2lin(a).reshape(-1, 3)
    M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]], np.float32)
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]], np.float32)
    return np.cbrt(l @ M1.T) @ M2.T


def tones(arr, dark=False):
    """The numbers soft-focus-bare.md's rules ask for (step 3), on the finished ground (OKLCH, measured on a 540 px copy;
    the span of light and dark on a 270 px copy)."""
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    lab = oklab_of(im, 540)
    L, C = lab[:, 0], np.hypot(lab[:, 1], lab[:, 2])
    L270 = oklab_of(im, 270)[:, 0]
    span = np.percentile(L270, 95) - np.percentile(L270, 5)
    if not dark:
        print(f"tones: L mean {L.mean():.2f} (0.47 to 0.77), darker than L 0.40 {100 * (L < 0.40).mean():.0f}% (55% at most), "
              f"L p1 {np.percentile(L, 1):.2f} (0.12 or more: no black), L p99 {np.percentile(L, 99):.2f} (under 0.95: white is the type's), "
              f"C mean {C.mean():.3f} (0.04 to 0.13), C p99 {np.percentile(C, 99):.3f} (under 0.20), "
              f"span L p5 to p95 {span:.2f} (0.42 or more on leaves, a field or flowers; 0.25 or more on an open sky)")
        return
    # the dark ground: one original, so each range is its value with room either side (soft-focus-bare.md, step 3)
    h = (np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) + 360) % 360
    lit = L >= 0.25
    warm = lit & (C > 0.08) & (h > 20) & (h < 75)
    cool = lit & (h > 140) & (h < 240)
    print(f"tones (dark ground): L mean {L.mean():.2f} (0.36 to 0.47), darker than L 0.40 {100 * (L < 0.40).mean():.0f}% (40 to 60%), "
          f"near-black, under L 0.25, {100 * (~lit).mean():.0f}% (10 to 25%), L p1 {np.percentile(L, 1):.2f} (0.12 or more: no black), "
          f"L p99 {np.percentile(L, 99):.2f} (0.60 to 0.80: a glow, never white), C mean {C.mean():.3f} (0.06 to 0.11), "
          f"C p99 {np.percentile(C, 99):.3f} (0.15 to 0.20), the warm light {100 * warm.mean():.0f}% (30 to 50%), "
          f"the cool hue {100 * cool.mean():.0f}% (5 to 20%), span L p5 to p95 {span:.2f} (0.42 or more)")


def save(arr, path):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)


def ground(o):
    W, H = (int(v) for v in o.get("size", "2160x2700").split("x"))
    rng = np.random.default_rng(int(o.get("seed", 7)))
    im = Image.open(o["photos"][0]).convert("RGB")
    if "rot" in o:
        im = im.rotate(-float(o["rot"]), expand=True)
    if o.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = cover(im, W, H, o.get("box"))
    W0, H0 = W // 2, H // 2                                    # blur at half size: detail across the streaks
    small = np.asarray(im.resize((W0, H0), Image.LANCZOS), dtype=np.float32) / 255     # stays 0.2 to 0.3% w
    lin = srgb2lin(small)
    if "wb" in o:
        lin = lin * np.array([float(v) for v in o["wb"].split(",")], np.float32)
    lin = blur(lin, o, rng)
    s = tone(lin, o)
    big = np.stack([np.asarray(Image.fromarray(s[..., c].astype(np.float32), mode="F").resize((W, H), Image.BICUBIC))
                    for c in range(3)], axis=-1)
    out = grain(np.clip(big, 0, 1), o.get("grain", "dark" if o.get("dark") else "fine"), rng)
    save(out, o["out"])
    tones(out, bool(o.get("dark")))
    base = o["out"].rsplit(".", 1)[0]
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((330, round(330 * H / W)), Image.LANCZOS) \
        .save(base + "-330.jpg", quality=90)
    print(o["out"], f"{W}x{H}", "and", base + "-330.jpg")


def tries(o):
    W, H = (int(v) for v in o.get("size", "2160x2700").split("x"))
    cw = 300
    ch = round(cw * H / W)
    gap = 14
    cols = min(4, len(o["photos"]))
    rows = math.ceil(len(o["photos"]) / cols)
    sheet = Image.new("RGB", (gap + cols * (cw + gap), gap + rows * (ch + gap)), (24, 24, 24))
    rng = np.random.default_rng(7)
    for k, path in enumerate(o["photos"]):
        im = cover(Image.open(path).convert("RGB"), W, H, o.get("box")).resize((cw, ch), Image.LANCZOS)
        lin = srgb2lin(np.asarray(im, dtype=np.float32) / 255)
        tile = Image.fromarray((np.clip(tone(blur(lin, o, rng), o), 0, 1) * 255 + 0.5).astype(np.uint8))
        x, y = gap + (k % cols) * (cw + gap), gap + (k // cols) * (ch + gap)
        sheet.paste(tile, (x, y))
        d = ImageDraw.Draw(sheet)
        d.rectangle((x, y, x + 30, y + 22), fill=(24, 24, 24))
        d.text((x + 7, y + 5), str(k + 1), fill=(255, 255, 255))
        print(f"{k + 1}  {path}")
    sheet.save(o["out"], quality=90)
    print(o["out"])


if __name__ == "__main__":
    opts = parse()
    ground(opts) if opts["cmd"] == "ground" else tries(opts)
