"""The brush strokes of a lifted plate without its mist: the layer laid back over a sun printed on an ink painting.

    python3 -I strokes.py <plate.png> <out.png> [--cut 0.72]

Everything lighter than --cut (0..1) becomes paper and the rest is stretched to fill the range, so the dark strokes
keep their drawing and the pale washes drop out. Place the output exactly over the plate (same box, same fit),
multiplied and clipped to the sun's disc (clip-path: circle(r at x y)), after the sun in the page. Needs Pillow and
NumPy.
"""
import sys
import numpy as np
from PIL import Image


def main(argv):
    if len(argv) < 2 or argv[0].startswith('-'):
        print(__doc__); return 1
    cut = float(argv[argv.index('--cut') + 1]) if '--cut' in argv else 0.72
    a = np.asarray(Image.open(argv[0]).convert('RGB')).astype(np.float32) / 255
    k = np.clip(a / cut, 0, 1) ** 1.15
    Image.fromarray((k * 255).astype(np.uint8)).save(argv[1])
    print(f'{argv[1]}: strokes darker than {cut} kept')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
