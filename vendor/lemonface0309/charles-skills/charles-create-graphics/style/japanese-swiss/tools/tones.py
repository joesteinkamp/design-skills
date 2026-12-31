"""Lightness of regions of a photograph as this style's print-photo sees it, to set the knees of `curve`.

    python3 -I tones.py <photo> [--filter red] [--box name=x,y,w,h ...]

--filter   none, yellow, orange, red, green or blue: the same colour filter as print-photo's filter attribute.
--box      a region in fractions of the photo, read off `print.mjs grid` (sky=0.3,0.02,0.4,0.1 snow=0.52,0.24,0.1,0.06).
Prints p5, p50 and p95 of the lightness (0..1, the cube root of the filtered luminance: the scale `curve` reads) for
each box, and for the whole photo. Needs Pillow and NumPy.
"""
import sys
import numpy as np
from PIL import Image

FILTERS = {'none': (0.2126, 0.7152, 0.0722), 'yellow': (0.36, 0.6, 0.04), 'orange': (0.6, 0.38, 0.02),
           'red': (0.82, 0.18, 0.0), 'green': (0.14, 0.82, 0.04), 'blue': (0.04, 0.26, 0.7)}


def lightness(path, name):
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path).convert('RGB')
    if max(im.size) > 3400:
        s = 3400 / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    w = FILTERS[name]
    if name == 'none':      # OKLab L, as print-photo uses without a filter
        l = np.cbrt(0.4122214708 * lin[..., 0] + 0.5363325363 * lin[..., 1] + 0.0514459929 * lin[..., 2])
        m = np.cbrt(0.2119034982 * lin[..., 0] + 0.6806995451 * lin[..., 1] + 0.1073969566 * lin[..., 2])
        s = np.cbrt(0.0883024619 * lin[..., 0] + 0.2817188376 * lin[..., 1] + 0.6299787005 * lin[..., 2])
        return 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s
    return np.cbrt(lin[..., 0] * w[0] + lin[..., 1] * w[1] + lin[..., 2] * w[2])


def main(argv):
    if not argv or argv[0].startswith('-'):
        print(__doc__); return 1
    path, name, boxes = argv[0], 'none', []
    i = 1
    while i < len(argv):
        if argv[i] == '--filter': name = argv[i + 1]; i += 2
        elif argv[i] == '--box':
            i += 1
            while i < len(argv) and not argv[i].startswith('--'):
                label, _, v = argv[i].partition('='); boxes.append((label, [float(x) for x in v.split(',')])); i += 1
        else: print(f'unknown option {argv[i]}'); return 1
    if name not in FILTERS: print(f'--filter is one of {", ".join(FILTERS)}'); return 1
    L = lightness(path, name); H, W = L.shape
    def line(label, z): print(f'{label:16s} p5 {np.percentile(z, 5):.3f}   p50 {np.percentile(z, 50):.3f}   p95 {np.percentile(z, 95):.3f}')
    line('whole photo', L)
    for label, (x, y, w, h) in boxes:
        z = L[int(y * H):int((y + h) * H), int(x * W):int((x + w) * W)]
        if z.size == 0: print(f'{label}: empty box'); continue
        line(label, z)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
