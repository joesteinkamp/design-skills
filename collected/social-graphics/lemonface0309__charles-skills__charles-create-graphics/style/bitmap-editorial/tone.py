"""How full a sheet is, and whether it has its dark: the share of it that carries tone (picture, tint, headline),
overall and in each third of its height, and the share darker than OKLab L 0.25, measured the way it reads at feed
size.

python3 -I tone.py <dir>/out/piece.png

A pixel carries tone when it is 28 levels darker than the paper (the sheet's 97th percentile) or coloured (its
channels spread more than 18 levels, so a pale tint fill counts), at 540 px wide. Measured on his five light sheets:
39 to 88% toned, every third 35% or more; and 4 of the 5 hold a dark anchor, 1.0 to 8.3% of the sheet darker than
L 0.25 (the fifth, a teal-on-teal sheet, bottoms out at L 0.30). Our first sheets were 18 to 50% toned with a third
down to 9%, called "the lower half dead"; one had nothing darker than L 0.48 and was called "no black to anchor".
"""
import sys
import numpy as np
from PIL import Image


def oklab_l(a):
    a = a / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * lin[..., 0] + 0.5363325363 * lin[..., 1] + 0.0514459929 * lin[..., 2]
    m = 0.2119034982 * lin[..., 0] + 0.6806995451 * lin[..., 1] + 0.1073969566 * lin[..., 2]
    s = 0.0883024619 * lin[..., 0] + 0.2817188376 * lin[..., 1] + 0.6299787005 * lin[..., 2]
    return 0.2104542553 * np.cbrt(l) + 0.7936177850 * np.cbrt(m) - 0.0040720969 * np.cbrt(s)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    im = Image.open(sys.argv[1]).convert("RGB")
    w = 540; h = round(im.height * w / im.width)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), dtype=np.float32)
    lum = a.mean(2); paper = np.percentile(lum, 97)
    toned = (lum < paper - 28) | ((a.max(2) - a.min(2)) > 18)
    thirds = [toned[i * h // 3:(i + 1) * h // 3].mean() for i in range(3)]
    dark = (oklab_l(a) < 0.25).mean()
    print(f"toned {toned.mean() * 100:.0f}% of the sheet (39 to 88%); thirds, top to bottom: "
          + " ".join(f"{t * 100:.0f}%" for t in thirds) + " (each 35% or more); "
          + f"darker than L 0.25: {dark * 100:.1f}% (1% or more)")
    if toned.mean() < 0.39:
        print("PROBLEM the sheet is under 39% toned: a bigger picture, a second layer or the graded tint shape")
    if toned.mean() > 0.88:
        print("PROBLEM the sheet is over 88% toned: the small type has no ground left")
    for name, t in zip(("top", "middle", "bottom"), thirds):
        if t < 0.35:
            print(f"PROBLEM the {name} third is {t * 100:.0f}% toned: bring the picture, a second layer, the headline "
                  "or the tint into it")
    if dark < 0.01:
        print("PROBLEM nothing anchors the sheet: under 1% of it is darker than L 0.25. Print the headline in black, "
              "or let the picture's darks or a black second picture reach it")


if __name__ == "__main__":
    main()
