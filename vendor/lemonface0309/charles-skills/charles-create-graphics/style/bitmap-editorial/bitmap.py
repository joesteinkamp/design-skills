"""Bitmap a photograph: cut it to ONE ink on paper, the way Photoshop's Bitmap mode does, at a size the eye reads.

python3 -I bitmap.py <photo> --out <file.png> --size 2160x2700 --method tone|threshold|ordered|dots|squares|lines|diffuse
                     [--ink "#121211"] [--paper none|"#hex"] [--cell 7] [--angle 45] [--level 0.5] [--ground dark]
                     [--contrast 1.3] [--bright 0] [--black 0.04] [--white 0.92] [--pos 0.5,0.5] [--zoom 1]
                     [--fit cover|contain] [--grain 0.5] [--tone 0] [--holes 0] [--speck 0] [--scan 0] [--seed 7]

method     tone       the photograph as one tinted ink with its grain and clumps, no lattice: how 4 of his 5 pictures
                      print. Add --holes for a light dot screen knocked out of its darks, --scan for scanlines
           threshold  ink where the tone is darker than --level, paper elsewhere: no greys, no pattern
           diffuse    error-diffusion dither: a fine scatter whose density makes the tone. Not in this look: two
                      critics read it as a computer's maze ("worm dither", "even, computer-made")
           ordered    a Bayer checker (dither on a lattice)
           dots       round halftone dots on a lattice at --angle; only their size changes
           squares    square halftone dots on a lattice at --angle (0 = upright rows)
           lines      a line screen at --angle: lines thicken in the darks
--cell     the pattern's pitch in OUTPUT px: the screen pitch for dots, squares and lines, the size of one dither pixel
           for diffuse and ordered (2 to 4 at 2x keeps it readable on a phone). threshold ignores it.
--size     the output in px: render at the piece's 2x size (a 1000 x 1200 box on a 1080 sheet is 2000x2400).
--paper    none (default) leaves the paper transparent, so the sheet, a tint block or a grid shows through.
--white    tones lighter than this become paper: a subject shot on a plain light ground comes out cut out.
--grain    0..1 (default 0.5) the photocopy grain every picture in this look carries: the tone is shaken by fine
           noise before the method, so a threshold's edges are eaten and its blacks hold paper specks, and a screen's
           dots come out uneven. 0 gives the clean machine screen (never in a finished piece); 0.4 to 0.8 is the range.
--ground dark   the photograph's ground is black (the Moon, a thing shot at night): the ground is cut out to bare paper
           and the subject prints as usual, its lights paper and its shadows ink. Never print a negative: its light
           would turn to ink.
--tone     0..1 (default 0): the photograph's own tone in the same ink UNDER the pattern, at this strength, so the
           picture prints in 3 to 5 steps from the ink to the paper with the screen over them, the way 4 of his 5
           pictures print (a tinted photo with dots, pixels or scanlines on it). 0.4 to 0.6 with --ink set to the
           tint's picture ink; 0 only for a black cut-out object on white.
--holes    a cell in output px (0 = none): a 45-degree lattice of paper dots knocked out of the picture's darks only,
           the light dot screen over a grainy tone (14 to 22 at 2x)
--speck    0..1 dust: a few paper specks inside the ink and ink specks on the paper.
--scan     a scanline period in output px (0 = none): every line drops a band of ink, like a CRT.
Prints the ink's share of the box, so a picture that came out mostly ink or mostly paper is caught before the page.
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter, ImageOps


def hexrgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("photo"); a.add_argument("--out", required=True); a.add_argument("--size", required=True)
    a.add_argument("--method", default="tone",
                   choices=["tone", "threshold", "diffuse", "ordered", "dots", "squares", "lines"])
    a.add_argument("--holes", type=float, default=0.0)
    a.add_argument("--ink", default="#121211"); a.add_argument("--paper", default="none")
    a.add_argument("--cell", type=float, default=7); a.add_argument("--angle", type=float, default=45)
    a.add_argument("--level", type=float, default=0.5); a.add_argument("--contrast", type=float, default=1.3)
    a.add_argument("--bright", type=float, default=0.0); a.add_argument("--black", type=float, default=0.04)
    a.add_argument("--white", type=float, default=0.92); a.add_argument("--pos", default="0.5,0.5")
    a.add_argument("--zoom", type=float, default=1.0); a.add_argument("--fit", default="cover", choices=["cover", "contain"])
    a.add_argument("--speck", type=float, default=0.0); a.add_argument("--scan", type=float, default=0.0)
    a.add_argument("--grain", type=float, default=0.5); a.add_argument("--tone", type=float, default=0.0)
    a.add_argument("--ground", default="light", choices=["light", "dark"])
    a.add_argument("--seed", type=int, default=7)
    o = a.parse_args()
    W, H = (int(v) for v in o.size.lower().split("x"))
    im = ImageOps.exif_transpose(Image.open(o.photo)).convert("L")
    cut = None
    if o.ground == "dark":                                                  # the black ground goes, the subject stays
        g = np.asarray(ImageOps.autocontrast(im, cutoff=1), dtype=np.float32) / 255.0
        cut = np.asarray(Image.fromarray((g > 0.10).astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32) / 255.0
    px, py = (float(v) for v in o.pos.split(","))
    s = (max if o.fit == "cover" else min)(W / im.width, H / im.height) * o.zoom
    sw, sh = max(1, round(im.width * s)), max(1, round(im.height * s))
    big = im.resize((sw, sh), Image.LANCZOS)
    canvas = Image.new("L", (W, H), 255)
    canvas.paste(big, (round((W - sw) * px), round((H - sh) * py)))
    cutmask = None
    if cut is not None:                                                   # the cut-out mask, placed like the photo
        cm = Image.fromarray((cut * 255).astype(np.uint8)).resize((sw, sh), Image.LANCZOS)
        cc = Image.new("L", (W, H), 0); cc.paste(cm, (round((W - sw) * px), round((H - sh) * py)))
        cutmask = np.asarray(cc, dtype=np.float32) / 255.0
    t = np.asarray(canvas, dtype=np.float32) / 255.0
    t = np.clip((t - o.black) / max(1e-3, o.white - o.black), 0, 1)      # levels: lights past --white go to paper
    t = np.clip(0.5 + (t - 0.5) * o.contrast + o.bright, 0, 1)
    rng = np.random.default_rng(o.seed)
    cell = max(1.0, o.cell)
    fine = None
    if o.grain > 0:                                                       # photocopy grain: shake the tone
        def field(sigma):
            f = Image.fromarray(((rng.standard_normal((H, W)) * 40) + 128).clip(0, 255).astype(np.uint8))
            f = np.asarray(f.filter(ImageFilter.GaussianBlur(sigma)), dtype=np.float32) - 128
            return f / max(1e-3, f.std())
        fine = field(0.7)
        keep = np.clip((1.0 - t) * 4.0, 0, 1)                              # bare paper stays bare
        t = np.clip(t + o.grain * keep * (0.22 * fine + 0.10 * field(6.0)), 0, 1)
    if o.method == "tone":                                                # grainy tone, blotchy, no lattice
        if fine is not None:
            t = np.clip(t + o.grain * np.clip((1.0 - t) * 4.0, 0, 1) * 0.12 * field(2.5), 0, 1)
        ink = np.clip(1.0 - t, 0, 1)
    elif o.method == "threshold":
        ink = (t < o.level).astype(np.float32)
    elif o.method in ("diffuse", "ordered"):
        k = max(1, int(round(cell)))
        small = Image.fromarray((t * 255).astype(np.uint8)).resize((max(1, W // k), max(1, H // k)), Image.LANCZOS)
        if o.method == "diffuse":
            bw = np.asarray(small.convert("1", dither=Image.FLOYDSTEINBERG), dtype=np.float32)
            dots = 1.0 - bw
        else:
            b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16 + 1 / 32
            v = np.asarray(small, dtype=np.float32) / 255.0
            hh, ww = v.shape
            dots = (v < np.tile(b, (hh // 4 + 1, ww // 4 + 1))[:hh, :ww]).astype(np.float32)
        ink = np.asarray(Image.fromarray((dots * 255).astype(np.uint8)).resize((W, H), Image.NEAREST), dtype=np.float32) / 255
    else:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ang = np.deg2rad(o.angle); ca, sa = np.cos(ang), np.sin(ang)
        u = (xx * ca + yy * sa) / cell; w = (-xx * sa + yy * ca) / cell
        fu = u - np.round(u); fw = w - np.round(w)
        dark = 1.0 - t
        if o.method == "dots":
            dist = np.sqrt(fu * fu + fw * fw) * 1.4142; rad = np.sqrt(dark) * 1.02
        elif o.method == "squares":
            dist = np.maximum(np.abs(fu), np.abs(fw)) * 2.0; rad = np.sqrt(dark)
        else:
            dist = np.abs(fw) * 2.0; rad = dark
        ink = np.clip((rad - dist) * cell * 0.9 + 0.5, 0, 1)
        ink = ink * np.clip(rad * cell * 1.8, 0, 1)                       # no half-pixel speck where the tone is bare paper
    if fine is not None:                                                  # paper specks inside the ink, 1 to 2 px
        holes = field(0.9) > (2.6 - 1.2 * o.grain)
        ink = ink * np.where(holes, 0.0, 1.0)
    if o.speck > 0:
        n = rng.random((H, W))
        ink = np.where(n < 0.004 * o.speck, 1 - ink, ink)                 # specks both ways
    if o.scan > 0:
        rows = (np.arange(H) % max(2, int(round(o.scan)))) < max(1, int(round(o.scan * 0.4)))
        ink = ink * np.where(rows[:, None], 0.15, 1.0)
    if o.tone > 0:                                                        # the photo's tone under the pattern
        tt = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32) / 255.0
        ink = np.maximum(ink, np.clip(1.0 - tt, 0, 1) * o.tone)
    if o.holes > 0:                                                       # paper dots knocked out of the darks
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = (xx + yy) * 0.70710678 / o.holes; w2 = (yy - xx) * 0.70710678 / o.holes
        dist = np.sqrt((u - np.round(u)) ** 2 + (w2 - np.round(w2)) ** 2) * 1.4142
        rad = np.sqrt(np.clip((ink - 0.4) / 0.6, 0, 1)) * 0.55
        ink = ink * (1.0 - np.clip((rad - dist) * o.holes * 0.9 + 0.5, 0, 1) * (rad > 0.02))
    if cutmask is not None:
        ink = ink * cutmask
    r, g, b = hexrgb(o.ink)
    out = np.zeros((H, W, 4), dtype=np.uint8)
    if o.paper == "none":
        out[..., 0], out[..., 1], out[..., 2] = r, g, b
        out[..., 3] = np.round(ink * 255).astype(np.uint8)
    else:
        pr, pg, pb = hexrgb(o.paper)
        for i, (ic, pc) in enumerate(((r, pr), (g, pg), (b, pb))):
            out[..., i] = np.round(pc + (ic - pc) * ink).astype(np.uint8)
        out[..., 3] = 255
    Image.fromarray(out, "RGBA").save(o.out)
    print(f"{o.out}: {W}x{H} {o.method}, ink covers {ink.mean() * 100:.0f}% of the box")


if __name__ == "__main__":
    main()
