"""Bring two sources into one print: grade a picture into the sheet's inks while keeping some of its own colour,
match one picture's tone to another's, and measure whether the hero stands off its field.

    python3 -I <kit>/fusion/tone.py probe <picture> [--box x,y,w,h]
    python3 -I <kit>/fusion/tone.py grade <picture> --out <out> --ramp "L C H;L C H;L C H" [--keep 0.25] [--contrast 1.1]
                                          [--gamma 1] [--box x,y,w,h] [--width 2160] [--soften 0]
    python3 -I <kit>/fusion/tone.py match <picture> --to <reference> --out <out> [--amount 0.8] [--chroma 1]
    python3 -I <kit>/fusion/tone.py value <render.png> [--hero x,y,w,h --field x,y,w,h]

Boxes are fractions of the picture (0..1). Colours are OKLCH: lightness 0..1, chroma, hue in degrees.

- probe: the picture's lightness at its 2nd, 50th and 98th percentile, its mean chroma and the hue it leans to. Read
  both sources with it before choosing the sheet's black and its light ink.
- grade: the ramp is shadow;mid;light. Every pixel takes the ramp's colour at its lightness, plus `keep` of its own
  colour (0 is one ink, 1 leaves the picture's colour whole on top of the ramp). `<print-photo>` prints one ink only;
  this is for a picture that has to stay in colour under a grade. `--soften` blurs by that many px first, to bring a
  sharp photograph down to a painting's softness at the size it prints.
- match: moves the picture's lightness and colour toward the reference's (mean and spread, in OKLab), by `amount`.
  It makes two sources sit in one tone and temperature. It does not relight anything: a picture lit from the left
  stays lit from the left. Alpha is kept, and clear pixels are left out of the measure.
- value: how far the render's big shapes stand apart at phone size (the spread of lightness once the sheet is
  reduced to 27 x 36 blocks), its range from dark to light, and how much of it is in a hot colour. Measured on eight
  sheets: the two a reviewer called murky and flat scored 0.12 and 0.15, the six that carried scored 0.17 to 0.21. With
  --hero and --field it also prints how far the lightest and darkest parts of the hero stand off the field's tone."""
import argparse, sys
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def rgb2lab(rgb): return np.cbrt(srgb2lin(rgb) @ M1.T) @ M2.T
def lab2rgb(lab): return lin2srgb(((lab @ np.linalg.inv(M2).T) ** 3) @ np.linalg.inv(M1).T)
def lch(s):
    L, C, H = [float(v) for v in s.replace(',', ' ').split()]
    return np.array([L, C * np.cos(np.radians(H)), C * np.sin(np.radians(H))])


def crop(im, box):
    if not box: return im
    x, y, w, h = [float(v) for v in box.split(',')]
    W, H = im.size
    return im.crop((round(x * W), round(y * H), round((x + w) * W), round((y + h) * H)))


def load(p, box=None):
    im = crop(Image.open(p), box)
    al = np.asarray(im.getchannel('A'), np.float64) / 255 if 'A' in im.getbands() else None
    return np.asarray(im.convert('RGB'), np.float64) / 255, al


def save(rgb, al, out):
    a8 = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
    if al is not None: Image.fromarray(np.dstack([a8, (al * 255 + 0.5).astype(np.uint8)]), 'RGBA').save(out)
    elif out.lower().endswith(('.jpg', '.jpeg')): Image.fromarray(a8).save(out, quality=94)
    else: Image.fromarray(a8).save(out)


def stats(lab, al):
    m = np.ones(lab.shape[:2], bool) if al is None else al > 0.5
    v = lab[m]
    return v.mean(axis=0), v.std(axis=0) + 1e-6, v


def probe(a):
    rgb, al = load(a.picture, a.box); mean, _, v = stats(rgb2lab(rgb), al)
    p2, p50, p98 = np.percentile(v[:, 0], [2, 50, 98]); c = np.hypot(v[:, 1], v[:, 2])
    print(f'lightness: darkest {p2:.2f}, middle {p50:.2f}, lightest {p98:.2f}; mean chroma {c.mean():.3f} (95th {np.percentile(c, 95):.3f}); '
          f'leans to hue {np.degrees(np.arctan2(mean[2], mean[1])) % 360:.0f} at chroma {np.hypot(mean[1], mean[2]):.3f}')


def grade(a):
    im = crop(Image.open(a.picture), a.box)
    if a.width: im = im.resize((a.width, round(a.width * im.height / im.width)), Image.LANCZOS)
    if a.soften > 0: im = im.filter(ImageFilter.GaussianBlur(a.soften))
    al = np.asarray(im.getchannel('A'), np.float64) / 255 if 'A' in im.getbands() else None
    lab = rgb2lab(np.asarray(im.convert('RGB'), np.float64) / 255); L = lab[..., 0]
    lo, hi = np.percentile(L, 0.5), np.percentile(L, 99.7)
    t = np.clip((L - lo) / max(hi - lo, 1e-6), 0, 1); t = np.clip(0.5 + (t - 0.5) * a.contrast, 0, 1)
    t = (t * t * (3 - 2 * t) * 0.6 + t * 0.4) ** a.gamma
    s, m, h = [lch(x) for x in a.ramp.split(';')]
    k = t[..., None]
    out = np.where(k < 0.5, s + (m - s) * (k / 0.5), m + (h - m) * ((k - 0.5) / 0.5))
    out[..., 1:] += lab[..., 1:] * a.keep
    save(lab2rgb(out), al, a.out); print(f'graded {a.out}: {im.size[0]} x {im.size[1]}, keeping {a.keep:.2f} of its own colour')


def match(a):
    rgb, al = load(a.picture); ref, ral = load(a.to)
    lab = rgb2lab(rgb); m0, s0, _ = stats(lab, al); m1, s1, _ = stats(rgb2lab(ref), ral)
    tgt = (lab - m0) / s0 * s1 + m1
    tgt[..., 1:] = (tgt[..., 1:] - m1[1:]) * a.chroma + m1[1:]
    out = lab + (tgt - lab) * a.amount
    save(lab2rgb(out), al, a.out)
    print(f'matched {a.out}: lightness {m0[0]:.2f} -> {m0[0] + (m1[0] - m0[0]) * a.amount:.2f} (reference {m1[0]:.2f}), by {a.amount:.2f}')


def value(a):
    im = Image.open(a.render).convert('RGB')
    rgb = np.asarray(im, np.float64) / 255; lab = rgb2lab(rgb); H, W = lab.shape[:2]
    L = lab[..., 0]; C = np.hypot(lab[..., 1], lab[..., 2])
    small = rgb2lab(np.asarray(im.resize((27, round(27 * H / W)), Image.BOX), np.float64) / 255)[..., 0]
    p2, p98 = np.percentile(L, [2, 98]); hot = float((C >= 0.12).mean())
    print(f'check: big shapes at phone size differ by {small.std():.2f} of lightness; the sheet runs from {p2:.2f} to {p98:.2f}; {100 * hot:.1f}% of it is in a hot colour (chroma 0.12 or more)')
    if small.std() < 0.17: print('PROBLEM: at phone size the sheet reads as one mass (under 0.17). Give the hero the lightest or the darkest tone on the sheet and calm the field behind it')
    if a.hero and a.field:
        def box(b):
            x, y, w, h = [float(v) for v in b.split(',')]
            return L[round(y * H):round((y + h) * H), round(x * W):round((x + w) * W)].ravel()
        h, f = box(a.hero), box(a.field); lo, hi = np.percentile(h, [5, 95])
        print(f'check: the field sits at {f.mean():.2f} (spread {f.std():.2f}); the hero runs from {lo:.2f} to {hi:.2f}: {max(hi - f.mean(), 0):.2f} lighter and {max(f.mean() - lo, 0):.2f} darker than its field')
        if max(hi - f.mean(), f.mean() - lo) < 0.30: print('PROBLEM: no part of the hero is 0.30 lighter or darker than its field: it sinks in')
        if f.std() > 0.15: print('PROBLEM: the field is busy (its lightness spreads over 0.15): it competes with the hero. Check the box holds only field')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('probe'); p.add_argument('picture'); p.add_argument('--box'); p.set_defaults(fn=probe)
    p = sub.add_parser('grade'); p.add_argument('picture'); p.add_argument('--out', required=True); p.add_argument('--ramp', required=True)
    p.add_argument('--keep', type=float, default=0.25); p.add_argument('--contrast', type=float, default=1.1); p.add_argument('--gamma', type=float, default=1.0)
    p.add_argument('--box'); p.add_argument('--width', type=int, default=0); p.add_argument('--soften', type=float, default=0); p.set_defaults(fn=grade)
    p = sub.add_parser('match'); p.add_argument('picture'); p.add_argument('--to', required=True); p.add_argument('--out', required=True)
    p.add_argument('--amount', type=float, default=0.8); p.add_argument('--chroma', type=float, default=1.0); p.set_defaults(fn=match)
    p = sub.add_parser('value'); p.add_argument('render'); p.add_argument('--hero'); p.add_argument('--field'); p.set_defaults(fn=value)
    a = ap.parse_args(); a.fn(a)


if __name__ == '__main__':
    main()
