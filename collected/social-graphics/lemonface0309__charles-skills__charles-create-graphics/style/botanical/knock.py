"""Let a botanical plate stand IN FRONT of a poster's headline.

  python3 -I knock.py <piece dir> plate [--src pic/plate.png] [--paper F1E8D6]
      A lifted plate is multiplied into the paper, so type under a leaf shows through it. This writes pic/knock.png:
      the plate's filled outline in the paper's colour. Put it between the headline and the plate, with the plate's
      own data-focus, data-zoom and data-at; it hides the letters exactly where the art covers them.

  python3 -I knock.py <piece dir> lines [--src pic/lines.png] [--gap 3] [--limit <canvas px>]
      Lines stamped in foil over a foil headline are one die: where a petal crosses a letter, the letter is not
      stamped. This reads the picture's placement from piece.html and writes knock.css, a clip-path for the
      headline's layer (class "behind") that runs along the TOP of the picture's outline, --gap px clear of it.
      It serves a headline that sits above the picture. Run it again whenever the picture moves.
      (A CSS mask-image on the layer does not work: the renderer's mask pass ignores it. A clip-path is kept.)
"""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def filled(binary, r):
    """Close gaps up to 2r px, fill what the shapes enclose, and return to the true outline."""
    w, h = binary.size
    closed = binary.filter(ImageFilter.MaxFilter(2 * r + 1))
    pad = Image.new('L', (w + 2, h + 2), 0); pad.paste(closed, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)                       # everything reached from a corner is outside
    form = pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)
    return form.filter(ImageFilter.MinFilter(2 * r + 1))


def plate(piece):
    src = arg('--src', 'pic/plate.png'); paper = arg('--paper', 'F1E8D6')
    rgb = tuple(int(paper[i:i + 2], 16) for i in (0, 2, 4))
    im = Image.open(os.path.join(piece, src)).convert('RGB'); W, H = im.size
    dark = np.asarray(im).min(axis=2) < 230                     # anything the plate prints
    b = Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    form = filled(b, 3).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))   # 2 px inside the art
    out = Image.new('RGBA', (W, H), rgb + (255,)); out.putalpha(form)
    out.save(os.path.join(piece, 'pic', 'knock.png'))
    print('wrote pic/knock.png (%d x %d): give it the plate\'s data-focus, data-zoom and data-at' % (W, H))


def lines(piece):
    src = arg('--src', 'pic/lines.png'); gap = float(arg('--gap', '3'))
    html = open(os.path.join(piece, 'piece.html'), encoding='utf-8').read()
    cw, ch = [int(v) for v in re.search(r'<print-canvas w="(\d+)" h="(\d+)"', html).groups()]
    tag = re.search(r'<img src="%s"[^>]*>' % re.escape(src), html).group(0)
    fx, fy = [float(v) for v in re.search(r'data-focus="([\d. ]+)"', tag).group(1).split()]
    zoom = float(re.search(r'data-zoom="([\d.]+)"', tag).group(1))
    ax, ay = [float(v) / 100 for v in re.search(r'data-at="([\d.]+)% ([\d.]+)%"', tag).groups()]
    limit = float(arg('--limit', str(ch * 0.5)))
    im = Image.open(os.path.join(piece, src)).convert('RGBA'); W, H = im.size
    a = np.asarray(im).astype(np.float32) / 255
    ink = a[..., 3] * (1 - (a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114))
    S = 2                                                       # worked at the render's 2x
    iw = cw * zoom * S; ih = iw * H / W                         # the picture box is the whole canvas
    x0 = ax * cw * S - fx * iw; y0 = ay * ch * S - fy * ih
    small = Image.fromarray((ink * 255).astype(np.uint8)).resize((round(iw), round(ih)), Image.LANCZOS).point(lambda v: 255 if v > 40 else 0)
    g = max(1, round(gap * S))
    form = filled(small, 7 * S).filter(ImageFilter.MaxFilter(2 * g + 1))
    sheet = Image.new('L', (cw * S, ch * S), 0); sheet.paste(form, (round(x0), round(y0)))
    m = np.asarray(sheet) > 127
    top = np.where(m.any(axis=0), m.argmax(axis=0), ch * S) / S
    pts = ['0px 0px', '%dpx 0px' % cw]
    for x in range(cw, -1, -3):
        col = top[min(cw * S - 1, x * S):min(cw * S, x * S + 3 * S)]
        pts.append('%dpx %.1fpx' % (x, min(limit, float(col.min()) if col.size else limit)))
    css = '/* written by knock.py: the headline\'s layer, cut along the top of the picture (run again after moving it) */\n.behind { clip-path: polygon(' + ', '.join(pts) + '); }\n'
    open(os.path.join(piece, 'knock.css'), 'w', encoding='utf-8').write(css)
    print('wrote knock.css (%d points); the picture sits at %.0f, %.0f canvas px, %.0f x %.0f' % (len(pts), x0 / S, y0 / S, iw / S, ih / S))


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[2] not in ('plate', 'lines'):
        sys.exit(__doc__)
    (plate if sys.argv[2] == 'plate' else lines)(os.path.abspath(sys.argv[1]))
