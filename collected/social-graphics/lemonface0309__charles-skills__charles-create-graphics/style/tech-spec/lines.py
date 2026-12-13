"""Tech spec's picture tool: turns a line drawing into a mask that CSS colours (.lines in tech-spec.css).

python3 -I lines.py <drawing.png> --out <dir>/pic/<name>.png [--dark-lines | --light-lines] [--black 0.35]
                    [--white 0.92] [--trim] [--pad 0.03] [--max 2400]

The input is a drawing of lines on a plain ground: dark lines on white (a generated technical drawing, the default)
or light lines on black (--light-lines). The output is a white PNG whose alpha is the line: paper becomes clear, a
full line becomes solid, and a faint line stays faint. Colour it with the .lines class (`color` sets the ink), so ONE
file serves as the white drawing on an accent panel and as the giant pale ghost behind everything.

--black / --white  the input's levels, as fractions: tones darker than --black become full line, tones lighter than
                   --white become clear (swapped for --light-lines). Raise --white if the ground shows as a grey veil.
--trim             crop to the drawing, plus --pad of its size on every side.
Needs Pillow and NumPy. Prints the output's size and how much of it is line.
"""
import argparse, pathlib, sys
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dark-lines", action="store_true", default=True)
    g.add_argument("--light-lines", action="store_true")
    ap.add_argument("--black", type=float, default=0.35)
    ap.add_argument("--white", type=float, default=0.92)
    ap.add_argument("--trim", action="store_true")
    ap.add_argument("--pad", type=float, default=0.03)
    ap.add_argument("--max", type=int, default=2400)
    a = ap.parse_args()

    im = Image.open(a.src).convert("L")
    if max(im.size) > a.max:
        s = a.max / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    v = np.asarray(im, dtype=np.float32) / 255.0
    if a.light_lines:
        v = 1.0 - v
    lo, hi = a.black, a.white
    if hi <= lo:
        sys.exit("--white must be above --black")
    alpha = np.clip((hi - v) / (hi - lo), 0.0, 1.0)
    if a.trim:
        ys, xs = np.where(alpha > 0.25)
        if len(xs):
            h, w = alpha.shape
            p = int(a.pad * max(xs.max() - xs.min(), ys.max() - ys.min()))
            x0, x1 = max(0, xs.min() - p), min(w, xs.max() + p + 1)
            y0, y1 = max(0, ys.min() - p), min(h, ys.max() + p + 1)
            alpha = alpha[y0:y1, x0:x1]
    out = np.zeros(alpha.shape + (4,), dtype=np.uint8)
    out[..., :3] = 255
    out[..., 3] = np.round(alpha * 255).astype(np.uint8)
    dst = pathlib.Path(a.out)
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out, "RGBA").save(dst)
    print(f"{dst}: {out.shape[1]} x {out.shape[0]} px, line covers {100 * (alpha > 0.5).mean():.1f}% of it")


if __name__ == "__main__":
    main()
