"""Trace a photograph's skyline for print-photo's sky cut, and check it on an overlay.

    python3 -I skyline.py <photo> [--filter red] [--span 0.2,0.85] [--sky 0.3,0.02,0.4,0.1] [--tol 0.03]
                          [--hand "x,y x,y ..."] [--out land.txt]

How: the sky's lightness is read in --sky (a box of clear sky, fractions); then each column from the top down until
the lightness leaves the sky's by more than --tol for 4 rows running (the reference follows the sky's slow change
down the column, so a sky that pales toward the horizon is followed). Gullies and bright patches that match the sky
make notches, so the trace takes the upper envelope over 7 columns and smooths it.
--span   the columns to trace, as fractions (outside the span the flood fill in style.js decides)
--hand   points you read off `print.mjs grid` where the trace fails (pale snow on haze, a cloud bank). They replace
         the trace between their first and last x.
Writes the points to --out (paste them into land="..."), and <photo>-skyline.jpg: the line in magenta on the photo.
Open it and walk the whole line before you use it. Needs Pillow and NumPy.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.dont_write_bytecode = True
from tones import lightness  # noqa: E402


def main(argv):
    if not argv or argv[0].startswith('-'):
        print(__doc__); return 1
    path = argv[0]
    o = {'--filter': 'red', '--span': '0.2,0.85', '--sky': '0.3,0.02,0.4,0.1', '--tol': '0.03', '--hand': '', '--out': 'land.txt'}
    i = 1
    while i < len(argv):
        if argv[i] not in o: print(f'unknown option {argv[i]}'); return 1
        o[argv[i]] = argv[i + 1]; i += 2
    L = lightness(path, o['--filter']); H, W = L.shape
    Ls = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0))).astype(np.float32) / 255
    sx, sy, sw, sh = [float(v) for v in o['--sky'].split(',')]
    sky = float(np.median(Ls[int(sy * H):int((sy + sh) * H), int(sx * W):int((sx + sw) * W)]))
    tol = float(o['--tol'])
    x0, x1 = [float(v) for v in o['--span'].split(',')]
    xs, ys = [], []
    for fx in np.arange(x0, x1 + 1e-9, 0.004):
        c = min(W - 3, max(2, int(fx * W)))
        col = Ls[:, c - 2:c + 3].mean(axis=1)
        own = float(np.median(col[int(sy * H):int((sy + sh) * H)]))   # this column's own sky (a sky darker at one
        ref = own if abs(own - sky) < 3 * tol else sky                # side, a glow) unless the box holds land here
        run, y = 0, None
        for r in range(int((sy + sh) * H), H):
            if abs(col[r] - ref) > tol:
                run += 1
            else:
                run = 0
                ref = ref * 0.97 + col[r] * 0.03        # follow a sky that pales or darkens toward the horizon
            if run >= 4: y = r - 3; break
        if y is not None: xs.append(float(fx)); ys.append(y / H)
    ys = np.array(ys)
    env = np.array([ys[max(0, k - 3):k + 4].min() for k in range(len(ys))])
    sm = np.convolve(np.pad(env, 1, mode='edge'), [0.25, 0.5, 0.25], mode='valid')
    pts = list(zip(xs, sm))
    if o['--hand'].strip():
        hand = sorted(tuple(float(v) for v in p.split(',')) for p in o['--hand'].split())
        pts = [p for p in pts if p[0] < hand[0][0] or p[0] > hand[-1][0]] + hand
        pts.sort()
    open(o['--out'], 'w').write(' '.join(f'{x:.4f},{y:.4f}' for x, y in pts))
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path).convert('RGB'); im.thumbnail((2400, 2400))
    d = ImageDraw.Draw(im)
    d.line([(x * im.width, y * im.height) for x, y in pts], fill=(255, 0, 255), width=max(2, im.width // 900))
    im.save(path.rsplit('.', 1)[0] + '-skyline.jpg', quality=88)
    print(f'sky lightness {sky:.3f}; {len(pts)} points to {o["--out"]}; check {path.rsplit(".", 1)[0]}-skyline.jpg')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
