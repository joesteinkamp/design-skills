# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""The echo: a number or a short word drawn in parallel lines whose contours ripple out to every edge of the sheet
(the op-art line of Mexico '68, with your own glyphs and colours). Writes a PNG at twice the sheet's size, on white,
to multiply into the sheet's paper.

  uv run <style>/echo.py --text 7 --size 2000 --at 0.5,0.41 --period 52 --out <dir>/pic/echo.png

--text       one glyph, or two that close up into one shape; rows split by |
--font       a font file (default: Jost from the kit's cache; fetch it with `node <kit>/print.mjs fonts jost`)
--wght       the weight axis (default 900: the lines need a heavy glyph to wrap)
--w, --h     the picture in px (default 2480 x 3508, a 1240 x 1754 sheet at 2x)
--size       the glyphs' font size in px; --at their centre as fractions of the picture
--tracking   in em; for two figures, negative, until they touch (about -0.14 for a 74) and the PROBLEM line goes
--period     one line plus one gap, in px (52 = 26 px on the sheet, about 48 lines across: the fewest that still read
             as lines when the sheet is 300 px wide)
--ink        the share of each period that is ink (0.5)
--inside     the lines inside the glyphs, one colour or several from the edge inward
--outside    the lines outside, cycling from the edge outward
--paper      the ground it is drawn on (white, so the picture multiplies into the kit's paper)
--mask-out   also write the glyphs' mask, to see whether they touch

Distances are signed (outside > 0). A band k = floor(d / period) takes colour k (cycling) where its phase is under
--ink. Edges are anti-aliased over one pixel.

It prints where a seam reaches an edge of the picture. A seam is a column of Vs: the line where the echoes of two
parts of the glyphs meet (two figures, or the two ends of one figure's hollow, such as a 7's notch or an 8's waist).
One figure sends a short seam from its hollow to the nearest side. Two figures side by side send one up and one down
the middle of the sheet; past a 24 degree turn at the top edge that is a PROBLEM (under it, a ripple).
"""
import argparse
import os
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

CACHE = pathlib.Path(os.environ.get('XDG_CACHE_HOME') or pathlib.Path.home() / '.cache') / 'charles-print' / 'fonts'


def hexrgb(h):
    h = h.strip().lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def glyph_mask(text, font, wght, size, w, h, at, tracking):
    f = ImageFont.truetype(str(font), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    rows = text.split('|')

    def row_w(s):
        return sum(f.getlength(c) for c in s) + tracking * size * (len(s) - 1)

    asc, _ = f.getmetrics()
    lh = size * 0.92
    y0 = at[1] * h - (lh * (len(rows) - 1) + asc) / 2
    for i, s in enumerate(rows):
        x = at[0] * w - row_w(s) / 2
        for c in s:
            d.text((x, y0 + i * lh), c, font=f, fill=255)
            x += f.getlength(c) + tracking * size
    return np.asarray(m) > 127


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--text', required=True)
    ap.add_argument('--font', default=str(CACHE / 'Jost[wght].ttf'))
    ap.add_argument('--wght', type=float, default=900)
    ap.add_argument('--w', type=int, default=2480)
    ap.add_argument('--h', type=int, default=3508)
    ap.add_argument('--size', type=int, default=1640)
    ap.add_argument('--tracking', type=float, default=0.0)
    ap.add_argument('--at', default='0.5,0.41')
    ap.add_argument('--period', type=float, default=52)
    ap.add_argument('--ink', type=float, default=0.5)
    ap.add_argument('--inside', default='#3a2117')
    ap.add_argument('--outside', default='#f4c23e,#ec6f2a,#da4a2b,#7c2433')
    ap.add_argument('--paper', default='#ffffff')
    ap.add_argument('--out', required=True)
    ap.add_argument('--mask-out')
    a = ap.parse_args()
    if not pathlib.Path(a.font).exists():
        raise SystemExit(f'error: no font at {a.font}. Fetch it (node <kit>/print.mjs fonts jost) or pass --font.')
    at = tuple(float(v) for v in a.at.split(','))
    m = glyph_mask(a.text, a.font, a.wght, a.size, a.w, a.h, at, a.tracking)
    if not m.any():
        raise SystemExit('error: the glyphs are off the picture (check --size and --at)')
    d_in = ndimage.distance_transform_edt(m)
    d_out = ndimage.distance_transform_edt(~m)
    d = np.where(m, -(d_in - 0.5), d_out - 0.5).astype(np.float32)
    p = a.period
    ph = d / p
    k = np.floor(ph).astype(np.int64)
    x = ph - k                      # 0..1 inside the band
    aa = 1.0 / p                    # one pixel, in band units
    cov = np.clip(x / aa + 0.5, 0, 1) * np.clip((a.ink - x) / aa + 0.5, 0, 1)
    paper = hexrgb(a.paper)
    ins = [hexrgb(c) for c in a.inside.split(',')]
    outs = [hexrgb(c) for c in a.outside.split(',')]
    col = np.zeros(d.shape + (3,), np.float32)
    inside = d < 0
    ki = np.mod(-k - 1, len(ins))   # bands counted outward from the glyph's edge, both ways
    ko = np.mod(k, len(outs))
    for i, c in enumerate(ins):
        col[inside & (ki == i)] = c
    for i, c in enumerate(outs):
        col[(~inside) & (ko == i)] = c
    img = paper * (1 - cov[..., None]) + col * cov[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(a.out)
    if a.mask_out:
        Image.fromarray((m * 255).astype(np.uint8)).save(a.mask_out)

    H, W = d.shape
    ys, xs = np.nonzero(m)
    across = int(W / p)
    print(f'{a.out}: {W} x {H}; the glyphs take {100 * (xs.max() - xs.min()) / W:.0f}% of the width and '
          f'{100 * (ys.max() - ys.min()) / H:.0f}% of the height; {across} lines across')
    several = len(a.text.replace('|', '').replace(' ', '')) > 1
    for edge, angle, where in seams(d):
        if several and edge == 'top' and angle >= SEAM:
            print(f'PROBLEM a seam runs up the sheet between the figures ({where:.0%} along the top edge): their lines '
                  f'meet there in a column of Vs, turning {angle:.0f} degrees. Lower --tracking until the figures touch, or set one glyph.')
        elif several and edge == 'bottom' and angle >= SEAM:
            print(f'check: a seam runs down from between the figures, the lines turning {angle:.0f} degrees: end the '
                  f"echo's box where the title band starts, so the band cuts it short")
        else:
            print(f'check: a seam reaches the {edge} edge {where:.0%} along it, the lines turning {angle:.0f} degrees')
    if across < 40:
        print(f'PROBLEM only {across} lines across: under about 40 they read as stripes round a blob, not an echo. Lower --period.')
    if across > 60:
        print(f'PROBLEM {across} lines across: over about 60 they turn to a grey moire when the sheet is 300 px wide. Raise --period.')


SEAM = 24      # degrees: the turn at which lines meeting read as a column of Vs at phone size


def seams(d, inset=6, span=10):
    """Where the lines kink as they leave the picture: (edge, the turn in degrees, how far along the edge), the
    sharpest turn on each edge. Lines follow the distance field's contours, so a kink is a jump in its gradient's
    direction: the line where points nearest one part of the glyphs give way to points nearest another."""
    gy, gx = np.gradient(d)
    th = np.arctan2(gy, gx)
    H, W = d.shape
    out = []
    for edge, line in (('top', th[inset, :]), ('bottom', th[H - 1 - inset, :]), ('left', th[:, inset]), ('right', th[:, W - 1 - inset])):
        jump = np.abs(np.angle(np.exp(1j * (line[span:] - line[:-span]))))
        i = int(np.argmax(jump))
        turn = float(np.degrees(jump[i]))
        if turn >= 6:
            out.append((edge, turn, (i + span / 2) / len(line)))
    return out

if __name__ == '__main__':
    main()
