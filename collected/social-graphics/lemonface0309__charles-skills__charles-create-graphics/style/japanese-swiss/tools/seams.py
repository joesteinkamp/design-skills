"""Paint out the panel joins of a folding screen (byobu) before `print.mjs plate`, when a crop has to cross one.

    python3 -I seams.py <screen.jpg> <out.png> <x> [<x> ...]

<x>  where a join runs, as a fraction of the width read off `print.mjs grid` (a six-panel screen: 0.167, 0.333, 0.5,
     0.667, 0.833); each is searched within 0.012 of it. Each join is filled with the paper's own grain from the strip
     to its left, laid over a tone that ramps from one panel's to the next, so no line and no step is left. Better
     still, crop one whole panel: its edges are the painter's. Needs Pillow and NumPy.
"""
import sys
import numpy as np
from PIL import Image
if len(sys.argv) < 4: print(__doc__); sys.exit(1)
src, dst = sys.argv[1], sys.argv[2]
Image.MAX_IMAGE_PIXELS = None
guesses = [float(v) for v in sys.argv[3:]]
im = Image.open(src).convert('RGB'); W, H = im.size
a = np.asarray(im).astype(np.float32)
g = a.mean(axis=2)
y0, y1 = int(0.06 * H), int(0.94 * H)
col = g[y0:y1].mean(axis=0)
for fx in guesses:
    c0, c1 = int((fx - 0.012) * W), int((fx + 0.012) * W)
    seg = col[c0:c1]
    # darkness relative to a smoothed baseline: a seam is a narrow dip
    base = np.convolve(np.pad(seg, 8, mode='edge'), np.ones(17) / 17, mode='valid')
    dip = base - seg
    c = c0 + int(np.argmax(dip))
    # width: contiguous columns with dip over a third of the peak
    pk = dip.max(); l = r = c - c0
    while l > 0 and dip[l - 1] > pk / 3: l -= 1
    while r < len(dip) - 1 and dip[r + 1] > pk / 3: r += 1
    L, R = c0 + l - 6, c0 + r + 6
    print(f'seam near {fx}: columns {L + 1}..{R - 1} (dip {pk:.1f})')
    # fill the gap with the paper's own grain (the high frequencies of the strip to its left), laid over a tone that
    # ramps from the left edge's to the right edge's, so no line and no step is left behind
    w = R - L - 1
    def low(c):                                     # tone down the length of one or more columns, smoothed
        k = np.exp(-0.5 * (np.arange(-18, 19) / 6.0) ** 2); k /= k.sum()
        return np.stack([np.convolve(np.pad(c[:, i], 18, mode='edge'), k, mode='valid') for i in range(3)], axis=1)
    lo_l = low(a[:, L - 2:L + 1, :].mean(axis=1)); lo_r = low(a[:, R:R + 3, :].mean(axis=1))
    src = a[:, L - w - 6:L - 6, :].copy()
    for j in range(w):
        t = (j + 1) / (w + 1)
        a[:, L + 1 + j, :] = (src[:, j, :] - low(src[:, j, :])) + lo_l * (1 - t) + lo_r * t
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)
