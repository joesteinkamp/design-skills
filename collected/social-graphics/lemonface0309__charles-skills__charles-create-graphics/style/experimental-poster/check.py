#!/usr/bin/env python3
"""Experimental poster: measures a rendered piece the way the set was measured, as a blind critic sees it, and prints
a PROBLEM line for every number outside the set's range. Run it before saving and fix every PROBLEM.

    node <kit>/print.mjs render <dir> --layers --scale 1.3333 > <dir>/work/render.txt 2>&1
    python3 -I check.py <dir>/out/piece.png

It reads what lies beside the piece: the layers in <dir>/out/layers/, the page <dir>/piece.html and the render log
<dir>/work/render.txt (or pass --type, --flat, --picture, --html, --render-log), and flags any it cannot find.

The piece is first stored the way the blind set stores it beside the originals, which are stills from a reel: shrunk
to 1145 px tall, passed once through H.264 at CRF 28 in 4:2:0, saved once as JPEG at quality 80, then measured at
1080 px wide (ffmpeg on the PATH; --no-video skips the H.264 pass). --type is the kit's layer render of the type alone
(every type element carries data-layer="type"). --flat is the flat layer,
for where the hue shows. --picture is the picture layer: what lies on the picture, the type's ink beside a picture
printed in one hue, and a seam where the picture's whites meet the ground. --render-log is the render's
output (its "type:" line gives the sizes and families). --html is the piece, read for spacing, gradients and parts.

    python3 -I check.py --original <refs>/*.png [--table]

measures originals as they are (no file history added): how the ranges below were set. Every original passes.
"""
import argparse
import datetime
import io
import math
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

import numpy as np
from PIL import Image

LUMA = np.array([0.299, 0.587, 0.114])
W1080 = 1080

# Each range is the 49 originals' own, measured with this script at 1080 px wide (--original --table), or the tags'
# measurements where a number needs the type alone. name: (limit, what it is, what to do).
LIMITS = {
    "flat_dark": (0.24, "share of the sheet that is flat ground darker than L 0.20 (black or nearly)",
                  "the dark ground is charcoal, #252424 to #2F3638 (L 0.26 to 0.33), never #000 or #111: no original "
                  "has more than 22% of its sheet flat and darker than L 0.20 (01's black foot band, 32's black hair)"),
    "flat_grain": (0.22, "share of the calm flat areas that carry a fine random grain (noise 0.9 or more at 1080)",
                   "flats are clean: no grain over the ground, a band, a panel, a flat shape or the type (45 of 49; "
                   "the reel's copies keep grain only inside the photograph). Take <print-grain> and any noise layer off "
                   "the sheet; put texture inside the picture with treat.py"),
    "letter_grain": (1.6, "noise inside the cores of the big letters (8 px or more inside a stroke at 1080)",
                     "letters are flat fills: noise 0.1 to 0.5 inside the set's big letters, against a picture that "
                     "carries the grain (8 of the 9 looked at)"),
    "trim": (5.0, "distance from the nearest type to its nearest trim, % of the width",
             "type sits at the trim: within 3% W of a trim on 43 of 49, within 5% on 46. Never a safe 6 to 8% margin "
             "all round"),
    "leading": (0.62, "the widest gap between two stacked lines of one block, as a share of the upper line's ink height",
                "stacked lines are leaded 0.72 to 1.0 of the size (12 of 12 tagged): capitals lines sit 9 to 16% of the "
                "cap height apart, or touch. Set line-height 0.75 to 1.0, never 1.2 or more"),
    "small_cap": (2.5, "cap height of the smallest type, % of the width",
                  "the smallest type is a whisper: cap 0.6 to 1.4% W on 11 of the 12 tagged (most 0.9 to 1.2%), the "
                  "credits 1.1 to 2.0%. If it still reads easily on the phone copy, it is too big"),
    "big_cap": (1.0, "cap height of the largest type, % of the width (lower limit)",
                "the largest type is never under 1.0% W (the set: 1.0 to 95%, middle half 1.8 to 5.5%)"),
    "families": (1, "type families", "one grotesk for every word (42 of 49): Archivo, any width or weight"),
    "sizes": (5, "type sizes", "2 to 5 sizes (12 of 12 tagged): merge the near-duplicates"),
    "second_hue": (0.06, "share of the sheet in a second colour family (C 0.07 or more, over 70 degrees of hue from "
                   "the main one)", "neutrals and one hue family (42 of 49); where a second family shows (a red mark on "
                   "a blue sheet), it covers at most 5% of the sheet on every original: one accent, said once"),
    "tracking": (0.03, "the widest letter-spacing in the HTML, em",
                 "never spaced capitals or spaced small labels: small type at 0, display lines tighter than 0 "
                 "(display_track)"),
    "flats": (3, "flat parts (elements with data-layer=\"flat\")",
              "none to three flat parts (44 of 49), never one added to have one: a band, a star, a silhouette, a "
              "panel, a barcode or a copyright mark each count as one"),
    "edge_low": (1.05, "edge rise of the type at 1080, px (lower limit)",
                 "the type is no crisper than the set's (display 1.1 to 5.9 px, median 1.8, after the reel's codec): a "
                 "render that skipped the file history reads pristine"),
    "row_pitch": (1.45, "the credits row's line pitch, label baseline to value baseline, over the cap height",
                  "the set's label-over-value cells are set solid: the value sits 1.1 to 1.4 of the cap height below "
                  "the label (11: 1.10, 19: 1.33, 29: 1.36), its capitals almost touching the label's baseline. Keep "
                  ".ep-row's line-height 0.9 and .ep-cell's gap 0 (a critic on an earlier piece: \"open leading\")"),
    "display_track": (-0.02, "the loosest letter-spacing on a line at cap 2 to 6% W, em",
                      "the set's display lines run from 0 (35's capitals) to -0.08 em (28's lower case, 34's capitals) "
                      "against Archivo, measured by the gaps between their letters: never Archivo's default (a "
                      "critic on an earlier piece: \"default tracking and open spacing\"). Keep .ep-head "
                      "(-0.04 em), or .ep-tight (-0.08) at cap 4% W or more"),
    "display_tight": (-0.05, "the tightest letter-spacing on a line at cap 1.5 to 4% W, em (lower limit)",
                      "under cap 4% W a gap under 1 px between letters closes in the copy's H.264 pass: round 1's three "
                      "lines at -0.08 em (cap 2.0 to 2.8% W) fused (both critics: \"tracked so tight the letters fuse\", "
                      "\"tight tracking fuses 'tomorrow'\"), where 27's \"absence\" at 2.6% W keeps its letters apart. "
                      "Use .ep-head (-0.04 em); .ep-tight only at cap 4% W or more"),
}


# ---- loading and the critic's file history ----------------------------------------------------------------------

def load(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
        bg = Image.new("RGBA", im.size, "white")
        im = Image.alpha_composite(bg, im.convert("RGBA"))
    return im.convert("RGB")


def video_pass(im, crf=28):
    im = im.crop((0, 0, im.width // 2 * 2, im.height // 2 * 2))
    with tempfile.TemporaryDirectory() as tmp:
        src, mid, out = Path(tmp, "in.png"), Path(tmp, "frame.mp4"), Path(tmp, "out.png")
        im.save(src)
        for args in (["-i", str(src), "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", "-frames:v", "1",
                      str(mid)], ["-i", str(mid), "-frames:v", "1", str(out)]):
            subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, stdin=subprocess.DEVNULL)
        return Image.open(out).convert("RGB")


def as_critic(path, original, video=True):
    """The piece as the critic sees it, at 1080 px wide, as floats."""
    im = load(path)
    if not original:
        if im.height > 1145:
            s = 1145 / im.height
            im = im.resize((round(im.width * s), 1145), Image.LANCZOS)
        if video and shutil.which("ffmpeg"):
            im = video_pass(im)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=80)
        buf.seek(0)
        im = Image.open(buf).convert("RGB")
    im = im.resize((W1080, round(im.height * W1080 / im.width)), Image.LANCZOS)
    return np.asarray(im, float)


# ---- colour ----------------------------------------------------------------------------------------------------

def oklab(rgb):
    c = np.asarray(rgb, float) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(lin @ np.array([[0.4122214708, 0.2119034982, 0.0883024619],
                                  [0.5363325363, 0.6806995451, 0.2817188376],
                                  [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371],
                           [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def hues(lab):
    """The main hue (the peak of the chromatic pixels' hues, C 0.07 or more) and the share of the sheet whose hue is
    more than 70 degrees from it: a second colour family. Skin (red into orange), cyan into blue and teal into green
    stay one family, as the eye reads them."""
    C = np.hypot(lab[..., 1], lab[..., 2])
    h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    on = C >= 0.07
    share = float(on.mean())
    if share < 0.005:
        return share, None, 0.0, None
    hist = np.bincount((h[on] // 5).astype(int) % 72, minlength=72).astype(float)
    sm = sum(np.roll(hist, k) for k in (-2, -1, 0, 1, 2))
    main = (int(np.argmax(sm)) * 5 + 2.5) % 360
    d = np.abs((h - main + 180) % 360 - 180)
    far = on & (d > 70)
    second = float(far.mean())
    h2 = None
    if far.any():
        hist2 = np.bincount((h[far] // 5).astype(int) % 72, minlength=72).astype(float)
        h2 = (int(np.argmax(sum(np.roll(hist2, k) for k in (-2, -1, 0, 1, 2)))) * 5 + 2.5) % 360
    return share, main, second, h2


def hue_places(lab, flat=None, S=6):
    """Where the main hue family shows: separate places (6 px cells, 30% in the family, grown one cell so a word's
    letters are one place), each at least 0.03% of the sheet, with the share of each that lies on a flat part. The
    set's hue returns: in 2 or more places on 32 of the 37 sheets with a hue; the other 5 carry it as the whole ground
    or tint (11, 16, 31) or once inside the picture (03), never once on one flat part."""
    share, main, _, _ = hues(lab)
    if main is None or share < 0.01:
        return []
    C = np.hypot(lab[..., 1], lab[..., 2])
    h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    fam = (C >= 0.07) & (np.abs((h - main + 180) % 360 - 180) <= 35)
    H, W = fam.shape
    ny, nx = H // S, W // S
    cells = fam[:ny * S, :nx * S].reshape(ny, S, nx, S).mean(axis=(1, 3)) >= 0.3
    onflat = (flat[:ny * S, :nx * S].reshape(ny, S, nx, S).mean(axis=(1, 3)) >= 0.5) if flat is not None else None
    grown = cells.copy()
    grown[1:] |= cells[:-1]
    grown[:-1] |= cells[1:]
    grown[:, 1:] |= cells[:, :-1]
    grown[:, :-1] |= cells[:, 1:]
    lab_, n = label(grown)
    out = []
    for i in range(1, n + 1):
        mine = (lab_ == i) & cells
        k = int(mine.sum())
        if k / (ny * nx) >= 0.0003:
            out.append((k / (ny * nx), float(onflat[mine].mean()) if onflat is not None else None))
    return sorted(out, reverse=True)


# ---- the parts against the picture ------------------------------------------------------------------------------

def layer_rgba(path, shape):
    """A layer render at the critic's size: its colours (0-255) and its alpha (0-1)."""
    im = Image.open(path).convert("RGBA").resize((shape[1], shape[0]), Image.LANCZOS)
    a = np.asarray(im, float)
    return a[..., :3], a[..., 3] / 255


def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        n = out.copy()
        n[1:] |= out[:-1]
        n[:-1] |= out[1:]
        n[:, 1:] |= out[:, :-1]
        n[:, :-1] |= out[:, 1:]
        out = n
    return out


def relations(pic, typ, flat_rgb, flat_a, W):
    """What lies on the picture, and the large flat parts that touch neither the picture nor a trim. pic and typ are
    masks; the flat layer is split into parts by colour, so a disc on a panel is a part of its own. The set lays the
    type or a flat part on its picture (over it, cut into it or framing part of it) on 46 of 49 sheets, and every
    large flat part touches the picture or a trim (a band, 35's discs, 37 and 45's ©)."""
    H = pic.shape[0]
    core = erode(pic, 3)                       # slivers along the picture's edge don't count as lying on it
    r = {"type_on_pic": int((typ & core).sum()), "flat_on_pic": 0, "floating": []}
    fm = flat_a > 0.5
    if fm.any():
        r["flat_on_pic"] = int((fm & core).sum())
        q = (flat_rgb[::2, ::2] // 24).astype(np.int32)
        code = q[..., 0] * 10000 + q[..., 1] * 100 + q[..., 2]
        fm2, pic2 = fm[::2, ::2], dilate(pic[::2, ::2], 2)
        trim = 0.015 * W / 2
        for c in np.unique(code[fm2]):
            lab_, n = label(fm2 & (code == c))
            for i in range(1, n + 1):
                part = lab_ == i
                area = part.sum() * 4 / (H * W)
                if area < 0.015:
                    continue
                ys, xs = np.nonzero(part)
                h2, w2 = part.shape
                near = min(xs.min(), w2 - 1 - xs.max(), ys.min(), h2 - 1 - ys.max()) <= trim
                if not near and not (part & pic2).any():
                    r["floating"].append(area)
    return r


def ink_of(rgb, mask):
    """The type's inks: the share of its solid pixels that are a neutral dark (L under 0.55, C under 0.03), and the
    L and chroma of their median colour."""
    if mask.sum() < 50:
        return None
    lab = oklab(rgb[mask])
    C = np.hypot(lab[:, 1], lab[:, 2])
    med = oklab(np.median(rgb[mask], axis=0))
    return float(((lab[:, 0] < 0.55) & (C < 0.03)).mean()), float(med[0]), float(np.hypot(med[1], med[2]))


def one_hue_picture(rgb, mask):
    """Is the picture printed in one hue (a map, tint, duotone or a hue print)? 30% or more of it at C 0.04 or more,
    and 85% of that within 35 degrees of its main hue. A natural colour photograph or a black and white one is not."""
    if mask.sum() < 1000:
        return False, 0.0
    lab = oklab(rgb[mask])
    C = np.hypot(lab[:, 1], lab[:, 2])
    on = C >= 0.04
    if on.mean() < 0.30:
        return False, float(on.mean())
    h = np.degrees(np.arctan2(lab[on, 2], lab[on, 1])) % 360
    hist = np.bincount((h // 5).astype(int) % 72, minlength=72).astype(float)
    main = (int(np.argmax(sum(np.roll(hist, k) for k in (-2, -1, 0, 1, 2)))) * 5 + 2.5) % 360
    near = np.abs((h - main + 180) % 360 - 180) <= 35
    return bool(near.mean() >= 0.85), float(on.mean())


def seam(a, pic, W):
    """Where the picture's edge meets the sheet inside the trims: the share of that edge where both sides are light
    (L 0.88 or more) and differ by dE 0.02 or more: two whites side by side. A critic on an earlier piece: "a
    pure-white strip of blown-out sky leaves a hard seam under the pale-blue panel"; the set melts a picture's whites
    into its paper."""
    H = pic.shape[0]
    m = 6
    inner = pic & ~erode(pic, 3)
    outer = dilate(pic, 3) & ~pic
    keep = np.zeros_like(pic)
    keep[m:H - m, m:W - m] = True
    outer &= keep
    if outer.sum() < 0.1 * W:
        return 0.0, 0
    lab = oklab(a)
    def local(mask):
        k = 9
        s = np.stack([box(lab[..., i] * mask, k) for i in range(3)], -1)
        n = box(mask.astype(float), k)[..., None]
        return s / np.maximum(n, 1e-6), n[..., 0]
    li, ni = local(inner)
    lo, no = local(dilate(pic, 6) & ~dilate(pic, 2) & keep)
    ok = outer & (ni > 0.05) & (no > 0.05)
    if ok.sum() < 0.1 * W:
        return 0.0, 0
    dE = np.linalg.norm(li[ok] - lo[ok], axis=1)
    both = (li[ok][:, 0] >= 0.88) & (lo[ok][:, 0] >= 0.88)
    bad = both & (dE >= 0.02)
    return float(bad.mean()), int(ok.sum())


# ---- texture ---------------------------------------------------------------------------------------------------

def box(a, k):
    p = np.pad(a, k // 2, mode="edge")
    c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def calm_tiles(g, T=24):
    """Tiles of T px whose shape is calm once fine texture is blurred away (a ground, a band, a panel, a flat shape,
    a soft sky): returns their fine noise (residual after a 3 px blur) and the spread of the blurred tone."""
    s9 = box(g, 9)
    r3 = g - box(g, 3)
    H, W = g.shape
    ny, nx = H // T, W // T
    S = s9[:ny * T, :nx * T].reshape(ny, T, nx, T)
    R = r3[:ny * T, :nx * T].reshape(ny, T, nx, T)
    spread = S.std(axis=(1, 3))
    noise = R.std(axis=(1, 3))
    return spread, noise


def flat_grain(g):
    """Share of the calm tiles that carry a fine, random grain. A regular screen (the set's halftones and meshes)
    is told apart by its spectrum: a tile whose fine texture has one strong peak is a screen, not grain."""
    spread, noise = calm_tiles(g)
    calm = spread < 1.6
    if calm.sum() < 20:
        return 0.0, 0.0, int(calm.sum())
    gritty = calm & (noise >= 0.9)
    T = 24
    r3 = g - box(g, 3)
    grain = 0
    ys, xs = np.nonzero(gritty)
    for y, x in zip(ys, xs):
        t = r3[y * T:(y + 1) * T, x * T:(x + 1) * T]
        F = np.abs(np.fft.fft2(t - t.mean()))
        F[0, 0] = 0
        peak = F.max() / (np.median(F[F > 0]) + 1e-9)
        if peak < 6.5:            # random: no single frequency stands out
            grain += 1
    return grain / calm.sum(), float(np.median(noise[calm])), int(calm.sum())


def flat_dark(g, lab, B=12):
    H, W = g.shape
    h, w = H // B * B, W // B * B
    sd = g[:h, :w].reshape(h // B, B, w // B, B).std(axis=(1, 3))
    L = lab[:h, :w, 0].reshape(h // B, B, w // B, B).mean(axis=(1, 3))
    flat = sd < 1.2
    return float((flat & (L < 0.20)).mean()), float(flat.mean())


# ---- type ------------------------------------------------------------------------------------------------------

def type_mask(path, shape):
    im = Image.open(path)
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    a = im.getchannel("A").resize((shape[1], shape[0]), Image.LANCZOS)
    return np.asarray(a, float) > 127


def label(mask):
    """Connected components (4-way) of a boolean mask: returns a label image and the count."""
    H, W = mask.shape
    lab = np.zeros((H, W), np.int32)
    n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        stack = [(y0, x0)]
        lab[y0, x0] = n
        while stack:
            y, x = stack.pop()
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    stack.append((yy, xx))
    return lab, n


def lines_of(mask):
    """Runs of type on one line: letters merged across their spacing (1.2% of the width), never vertically."""
    H, W = mask.shape
    k = max(3, round(0.012 * W))
    m = mask.astype(np.int32)
    c = np.pad(m.cumsum(1), ((0, 0), (1, 0)))
    half = k // 2
    xs = np.arange(W)
    lo, hi = np.clip(xs - half, 0, W), np.clip(xs + half + 1, 0, W)
    wide = (c[:, hi] - c[:, lo]) > 0
    small = wide[::2, ::2]
    lab, n = label(small)
    out = []
    for i in range(1, n + 1):
        ys, xs2 = np.nonzero(lab == i)
        y0, y1, x0, x1 = ys.min() * 2, ys.max() * 2 + 2, xs2.min() * 2, xs2.max() * 2 + 2
        sub = mask[y0:y1, x0:x1]
        if sub.sum() < 12:
            continue
        rows = np.nonzero(sub.any(axis=1))[0]
        cols = np.nonzero(sub.any(axis=0))[0]
        out.append((x0 + cols[0], y0 + rows[0], x0 + cols[-1] + 1, y0 + rows[-1] + 1))
    return out


def staircase(lines, W, H):
    """The longest run of display lines (ink 1.5% W or taller), one per row, that step down at one even pitch (within
    1.2% H) and each sit further across the same way (2% W or more): 3 or more is a staircase. Words on one row, a
    stacked block on one margin and steps of different drops are not."""
    rows = []
    for b in sorted([b for b in lines if b[3] - b[1] >= 0.015 * W], key=lambda b: b[1]):
        if rows and b[1] - rows[-1][1] < 0.5 * (b[3] - b[1]):
            continue
        rows.append(b)
    best = 0
    for i in range(len(rows)):
        for j in range(i + 2, len(rows)):
            run = rows[i:j + 1]
            pitch = [run[k + 1][1] - run[k][1] for k in range(len(run) - 1)]
            dx = [run[k + 1][0] - run[k][0] for k in range(len(run) - 1)]
            if max(pitch) - min(pitch) <= 0.012 * H and (all(d >= 0.02 * W for d in dx) or all(d <= -0.02 * W for d in dx)):
                best = max(best, len(run))
    return best


def leading(lines, W):
    """Pairs of stacked lines in one block: the gap over the upper line's ink height."""
    worst, pairs = 0.0, 0
    for a in lines:
        ha = a[3] - a[1]
        if ha < 0.015 * W:
            continue
        best = None
        for b in lines:
            if b is a or b[1] < a[3] - 1:
                continue
            hb = b[3] - b[1]
            ov = min(a[2], b[2]) - max(a[0], b[0])
            if ov < 0.3 * min(a[2] - a[0], b[2] - b[0]) or not (0.7 <= hb / ha <= 1.43):
                continue
            gap = b[1] - a[3]
            if 0 <= gap < 1.2 * ha and (best is None or gap < best):
                best = gap
        if best is not None:
            pairs += 1
            worst = max(worst, best / ha)
    return worst, pairs


def edge_rises(g, min_step=40.0, reach=6):
    rises = []
    for arr in (g, g.T):
        d = np.abs(np.diff(arr, axis=1))
        for r in range(arr.shape[0]):
            j = int(np.argmax(d[r]))
            if j - reach + 1 < 0 or j + reach + 1 > arr.shape[1]:
                continue
            p = arr[r, j - reach + 1:j + reach + 1]
            if p[-1] < p[0]:
                p = p[::-1]
            lo, hi = p[:2].mean(), p[-2:].mean()
            if hi - lo < min_step:
                continue
            t10, t90 = lo + 0.1 * (hi - lo), lo + 0.9 * (hi - lo)
            k = reach - 1
            while k > 0 and p[k] > t10:
                k -= 1
            x10 = k + ((t10 - p[k]) / (p[k + 1] - p[k]) if p[k + 1] != p[k] else 0)
            k = reach
            while k < len(p) - 1 and p[k] < t90:
                k += 1
            x90 = k - 1 + ((t90 - p[k - 1]) / (p[k] - p[k - 1]) if p[k] != p[k - 1] else 1)
            rises.append(x90 - x10)
    return np.array(rises)


def erode(m, r):
    out = m.copy()
    for _ in range(r):
        n = out.copy()
        n[1:] &= out[:-1]
        n[:-1] &= out[1:]
        n[:, 1:] &= out[:, :-1]
        n[:, :-1] &= out[:, 1:]
        out = n
    return out


# ---- the render log and the HTML ------------------------------------------------------------------------------

def read_log(path):
    t = Path(path).read_text(errors="replace")
    m = re.search(r"type: (\d+) sizes from ([\d.]+)px to ([\d.]+)px .*?cap height is ([\d.]+)px = ([\d.]+)%\), "
                  r"(\d+) families \(([^)]*)\)", t)
    if not m:
        return None
    n, small, big, cap_px, cap_pct, nf, fams = m.groups()
    small, big, cap_pct = float(small), float(big), float(cap_pct)
    return {"sizes": int(n), "small_px": small, "big_px": big, "small_cap": cap_pct,
            "big_cap": cap_pct * big / small, "families": int(nf), "names": fams}


def read_html(path):
    t = Path(path).read_text(errors="replace")
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    css = Path(path).parent / "experimental-poster.css"
    tc = re.sub(r"/\*.*?\*/", "", css.read_text(errors="replace"), flags=re.S) if css.exists() else ""
    track = 0.0
    for v, unit in re.findall(r"letter-spacing\s*:\s*(-?[\d.]+)(em|px)", t + tc):
        track = max(track, float(v) if unit == "em" else float(v) / 12.0)
    for v in re.findall(r'data-track="(-?[\d.]+)"', t):
        track = max(track, float(v))
    grads = len(re.findall(r"(linear|radial|conic)-gradient\(", t))
    grain = len(re.findall(r"<print-grain", t))
    parts = Parts()
    parts.feed(t)
    # the type elements' own size, spacing and words, through a small cascade: the style folder's CSS, then the
    # piece's <style> blocks, then each element's inline style (simple .class and tag.class selectors only)
    rules = []
    own = re.sub(r"/\*.*?\*/", "", "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", t, flags=re.S)), flags=re.S)
    for order, (sel, body) in enumerate(re.findall(r"([^{}]+)\{([^{}]*)\}", tc + "\n" + own)):
        for s in sel.split(","):
            s = s.strip()
            if re.fullmatch(r"(?:[a-z][\w-]*)?(?:\.[\w-]+)+", s):
                tag = re.match(r"[a-z][\w-]*", s)
                rules.append((len(re.findall(r"\.", s)), order, tag.group(0) if tag else None,
                              set(re.findall(r"\.([\w-]+)", s)), body))
    rules.sort(key=lambda r: (r[0], r[1]))
    pitch = None
    if re.search(r'class="[^"]*\bep-row\b', t):
        lh, gap = 1.0, 0.0
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", tc + "\n" + own):
            sels = [s.strip() for s in sel.split(",")]
            if any(re.fullmatch(r"\.ep-row(\.bare)?|\.ep-cell", s) for s in sels):
                m = re.search(r"line-height\s*:\s*([\d.]+)\s*(?:;|$)", body)
                if m:
                    lh = float(m.group(1))
            if ".ep-cell" in sels:
                m = re.search(r"(?<![-\w])gap\s*:\s*([\d.]+)(em)?", body)
                if m:
                    gap = float(m.group(1)) if m.group(2) else 0.0
        pitch = (lh + gap) / 0.686
    cw = float(re.search(r'<print-canvas[^>]*\bw="(\d+)"', t).group(1)) if re.search(r'<print-canvas[^>]*\bw="(\d+)"', t) else 810.0
    m = re.search(r'<print-canvas[^>]*\bdata-layout="([A-Ha-h])"', t)
    layout = m.group(1).upper() if m else None
    day = datetime.date.today()
    today_pats = [rf"(?<!\d)0?{day.day}[./-]0?{day.month}(?!\d)", rf"(?<!\d)0?{day.month}[./-]0?{day.day}(?!\d)",
                  rf"(?<!\d){day.timetuple().tm_yday}(?!\d)"]
    loosest, tightest, years, lower, today, lower_stop = None, None, [], [], [], []
    for tag, classes, style, text in parts.type_els:
        size, ls = None, 0.0
        decls = [b for (_, _, rt, rc, b) in rules if rc <= classes and (rt is None or rt == tag)] + [style]
        for body in decls:
            m = re.search(r"font-size\s*:\s*([\d.]+)px", body)
            if m:
                size = float(m.group(1))
            m = re.search(r"letter-spacing\s*:\s*(normal|-?[\d.]+(?:em|px)?)", body)
            if m:
                v = m.group(1)
                ls = 0.0 if v == "normal" else (float(v[:-2]) / (size or 16.0) if v.endswith("px") else
                                                float(v[:-2]) if v.endswith("em") else float(v))
        if size and 0.02 <= size * 0.686 / cw <= 0.06 and text.strip():
            loosest = ls if loosest is None else max(loosest, ls)
        if size and 0.015 <= size * 0.686 / cw < 0.04 and text.strip():
            tightest = ls if tightest is None else min(tightest, ls)
        upper = any(re.search(r"text-transform\s*:\s*uppercase", b) for b in decls)
        words = " ".join(text.split())
        if (not classes & {"ep-row", "ep-cell"} and not upper and re.search(r"[a-z]", words)
                and not re.search(r"[A-Z]", words) and words.endswith(".")):
            lower_stop.append(words[:28])
        if size and size * 0.686 / cw >= 0.02 and re.search(r"[a-z]", text) and not upper:
            lower.append(" ".join(text.split())[:24])
        for pat in today_pats:
            today += re.findall(pat, text)
        years += re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)|(?<!\d)\d{1,2}[./]\d{1,2}[./]\d{2,4}(?!\d)", text)
    # the template's own words left on the sheet: its bracketed cells and its sample lines
    held = [" ".join(t.split()) for (_, _, _, t) in parts.type_els
            if re.search(r"\[[^\]]*\]", t) or t.strip().lower() in TEMPLATE_WORDS]
    return {"track": track, "gradients": grads, "flats": parts.flats, "grain": grain,
            "untagged": parts.untagged, "display_track": loosest, "years": years, "row_pitch": pitch,
            "template_words": held, "layout": layout, "lower": lower, "today": today,
            "display_tight": tightest, "lower_stop": lower_stop,
            "title_cell": bool(re.search(r"<b>\s*Title\s*</b>", t))}


TEMPLATE_WORDS = {"a line of feeling", "a line said quietly", "one line up the side", "threeshortlines"}


class Parts(HTMLParser):
    """The canvas's parts: each element whose own data-layer (or an ancestor's) says picture, flat or type. Counts
    the flat parts (top-level data-layer="flat" elements) and lists elements that sit in no layer."""
    VOID = {"br", "img", "hr", "meta", "link", "input", "source", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack, self.flats, self.untagged = [], 0, []
        self.type_els, self.cur, self.cur_depth = [], None, 0    # (tag, classes, inline style, words) per type element

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        inside = any(s[0] == "print-canvas" for s in self.stack)
        layered = any(s[1] for s in self.stack)
        mine = a.get("data-layer")
        if inside and tag != "br":
            if mine == "flat" and not layered:
                self.flats += 1
            if not mine and not layered:
                self.untagged.append(tag)
            if mine == "type" and self.cur is None and tag not in self.VOID:
                self.cur = [tag, set((a.get("class") or "").split()), a.get("style") or "", ""]
                self.cur_depth = len(self.stack)
        if tag == "br" and self.cur is not None:
            self.cur[3] += " "
        if tag not in self.VOID:
            self.stack.append((tag, bool(mine) or layered))

    def handle_data(self, data):
        if self.cur is not None:
            self.cur[3] += data

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if self.cur is not None and len(self.stack) <= self.cur_depth:
            self.type_els.append(tuple(self.cur))
            self.cur = None


# ---- measuring -------------------------------------------------------------------------------------------------

def measure(path, original=False, video=True, tpath=None, fpath=None, ppath=None):
    a = as_critic(path, original, video)
    g = a @ LUMA
    lab = oklab(a)
    L = lab[..., 0]
    C = np.hypot(lab[..., 1], lab[..., 2])
    H, W = g.shape
    r = {"file": Path(path).name}
    r["L_p1"], r["L_med"], r["L_p99"] = (float(np.percentile(L, q)) for q in (1, 50, 99))
    r["C_mean"] = float(C.mean())
    r["white"] = float((L > 0.97).mean())
    r["black"] = float((L < 0.08).mean())
    r["flat_dark"], r["flat"] = flat_dark(g, lab)
    r["flat_grain"], r["calm_noise"], r["calm_tiles"] = flat_grain(g)
    share, main, second, h2 = hues(lab)
    r["chromatic"], r["second_hue"] = share, second
    r["hues"] = (f"{100 * share:.0f}% of the sheet at C 0.07 or more, its main hue {main:.0f}" if main is not None
                 else "none") + (f", a second family at hue {h2:.0f} on {100 * second:.1f}%" if second >= 0.002 else "")
    if fpath:
        r["hue_places"] = hue_places(lab, type_mask(fpath, (H, W)))
    if tpath:
        m = type_mask(tpath, (H, W))
        r["type_share"] = float(m.mean())
        if r["type_share"] > 0.4:
            r["type_polluted"] = True     # something that is not type stays visible in the type layer
        elif m.any():
            ys, xs = np.nonzero(m)
            r["trim"] = 100 * min(xs.min(), W - 1 - xs.max(), ys.min(), H - 1 - ys.max()) / W
            lines = lines_of(m)
            r["lines"] = len(lines)
            r["leading"], r["stacks"] = leading(lines, W)
            r["staircase"] = staircase(lines, W, H)
            # only the cores of big letters: within 8 px of an edge the file's own JPEG and H.264 ringing reads as
            # noise even inside a clean letter (measured on clean renders: 4 to 8 at 3 to 5 px in)
            inner = erode(m, 8)
            if inner.sum() >= 300:
                res = g - box(g, 3)
                r["letter_grain"] = float(res[inner].std())
            rises = []
            for (x0, y0, x1, y1) in sorted(lines, key=lambda b: -(b[3] - b[1]))[:6]:
                pad = 4
                crop = g[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
                if crop.shape[0] >= 16 and crop.shape[1] >= 16:
                    e = edge_rises(crop)
                    if len(e) >= 10:
                        rises.append(float(np.median(e)))
            if rises:
                r["edge"] = float(np.median(rises))
    r["px"] = H * W
    if ppath:
        prgb, pa = layer_rgba(ppath, (H, W))
        pic = pa > 0.5
        if pic.any():
            typ = type_mask(tpath, (H, W)) if tpath else np.zeros((H, W), bool)
            frgb, fa = layer_rgba(fpath, (H, W)) if fpath else (np.zeros((H, W, 3)), np.zeros((H, W)))
            r["rel"] = relations(pic, typ, frgb, fa, W)
            r["seam"], r["seam_px"] = seam(a, pic, W)
            r["one_hue_pic"], r["pic_chroma_share"] = one_hue_picture(prgb, pa > 0.9)
            if tpath and not r.get("type_polluted"):
                trgb, ta = layer_rgba(tpath, (H, W))
                r["type_ink"] = ink_of(trgb, ta > 0.9)
    return r


def problems(r, log=None, html=None):
    out = []
    def flag(key, value, over=True):
        lim, what, fix = LIMITS[key]
        bad = value > lim if over else value < lim
        if bad:
            out.append(f"PROBLEM {what}: {value:.2f} ({'over' if over else 'under'} {lim}). {fix}.")
    if r.get("type_polluted"):
        out.append(f"PROBLEM the type layer covers {100 * r['type_share']:.0f}% of the sheet: something that is not type "
                   "(an element without data-layer, or <print-grain>) shows in it, so the trim, leading, letter and edge "
                   "checks were skipped. Give every element its layer and run the check again.")
    flag("flat_dark", r["flat_dark"])
    flag("flat_grain", r["flat_grain"])
    flag("second_hue", r["second_hue"])
    if "letter_grain" in r:
        flag("letter_grain", r["letter_grain"])     # big letters only (see measure)
    if "trim" in r:
        flag("trim", r["trim"])
    if r.get("stacks"):
        flag("leading", r["leading"])
    if r.get("staircase", 0) >= 3:
        out.append(f"PROBLEM the line steps down an even staircase ({r['staircase']} lines at one pitch, each further across "
                   "the same way): the set's scattered words keep rows across the width (09, 34, 37, 45) or drop by "
                   "uneven steps to columns that come back (27's drops run 4 to 11% H; 41 steps in and out). Give the "
                   "steps different drops, or set rows (a critic on an earlier piece: \"four phrases, all the same size ... step down "
                   "an even diagonal\").")
    if "edge" in r:
        flag("edge_low", r["edge"], over=False)
    pl = r.get("hue_places")
    if pl and len(pl) == 1 and pl[0][0] < 0.5 and (pl[0][1] or 0) >= 0.8:
        out.append(f"PROBLEM the hue shows in one place only, a flat part ({100 * pl[0][0]:.1f}% of the sheet): the set's "
                   "hue returns in two or more places on 32 of the 37 sheets with a hue (a flat part and a word, a "
                   "mark, a band or the picture's tint), and never once on one flat part. Say it again somewhere: a "
                   "word of the line, a small mark, the credits, a band or a tint in the picture (a critic on an earlier piece: "
                   "\"a flat sticker ... red appears nowhere else\").")
    rel = r.get("rel")
    if rel is not None:
        if rel["type_on_pic"] < 150 and rel["flat_on_pic"] < 0.002 * r["px"]:
            out.append("PROBLEM nothing lies on the picture: no word and no flat part is laid over it, cut into it or "
                       "frames part of it. The set lays the type or a flat part on its picture on 46 of 49 sheets (only "
                       "11, 18 and 23 keep every part in a field of its own); in half and half something crosses the split "
                       "on all 5. Run a word or the line over the picture, or put the flat part on it, into it or across "
                       "the split (a critic on an earlier piece: \"the sheet is cut into bands ... nothing crosses anything\").")
        if rel["floating"]:
            out.append(f"PROBLEM {len(rel['floating'])} large flat part(s) ({', '.join(f'{100 * s:.1f}%' for s in rel['floating'])} "
                       "of the sheet) float whole on the ground, touching neither the picture nor a trim. Every large flat "
                       "part in the set lies on the picture, frames it, runs on from it or runs off a trim (a band, 35's "
                       "discs, 37 and 45's ©). Move it onto the picture or off an edge (a critic on an earlier piece: \"the disc floats "
                       "whole with even margins\").")
    if r.get("seam", 0) >= 0.25:
        out.append(f"PROBLEM two whites meet along {100 * r['seam']:.0f}% of the picture's edge: its clipped lights and a "
                   "pale ground of another white sit side by side. The set melts a picture's whites into its paper (04's "
                   "sky, every print on paper); only 33's photo box shows a seam. Make the map's lightest stop the ground's "
                   "colour, or the ground the picture's white (a critic on an earlier piece: \"a pure-white strip of blown-out sky ... "
                   "leaves a hard seam under the pale-blue panel\").")
    ti = r.get("type_ink")
    if r.get("one_hue_pic") and ti and ti[0] >= 0.3:
        out.append(f"PROBLEM the type is a neutral near-black ({100 * ti[0]:.0f}% of its ink, L {ti[1]:.2f}) beside a picture "
                   "printed in one hue: on the 14 sheets whose picture is printed in one hue, every word is paper white or "
                   "that hue's own ink (37's black is its map's dark stop), never a neutral near-black (14 of 14). Set the "
                   "type in the map's darkest stop, the hue or white (a critic on an earlier piece: \"It is the only black type in the "
                   "set; the designer sets type in paper white or the ink\").")
    if log:
        flag("small_cap", log["small_cap"])
        flag("big_cap", log["big_cap"], over=False)
        flag("families", log["families"])
        flag("sizes", log["sizes"])
    if html:
        flag("tracking", html["track"])
        flag("flats", html["flats"])
        if html.get("display_track") is not None:
            flag("display_track", html["display_track"])
        if html.get("display_tight") is not None:
            flag("display_tight", html["display_tight"], over=False)
        if html.get("lower_stop"):
            out.append(f"PROBLEM a lower-case line that ends with a full stop ({' / '.join(html['lower_stop'][:3])}): of the "
                       "set's 35 legible lines, 20 are capitals and 8 sentence case; lower case is the rarest (7) and ends "
                       "with a full stop on 2 (07, 28). Ours did it on 5 of the first 6 pieces, and the "
                       "critic listed it first (\"a lowercase display sentence with a full stop\"). Set a sentence in "
                       "sentence case or capitals; keep lower case for a fragment with no full stop.")
        if html.get("title_cell"):
            out.append("PROBLEM a credits cell labelled \"Title\": every early piece of ours opened its row with it, "
                       "so a round's rows match (round 1's critics: \"a 'Label / value' grid pinned to a corner\", \"the "
                       "same row ... recur in g, h, j and k\"). Choose the row's form and words afresh "
                       "(experimental-poster.md, step 7).")
        if html.get("row_pitch") is not None:
            flag("row_pitch", html["row_pitch"])
        if html.get("template_words"):
            out.append(f"PROBLEM the template's own words are on the sheet ({' / '.join(html['template_words'])}): write "
                       "this piece's own, chosen afresh (experimental-poster.md, steps 1 and 7; a critic matched two pieces by "
                       "their credits rows: \"Its font and setting match b's\").")
        if not html.get("layout"):
            out.append("PROBLEM no layout on the canvas: give <print-canvas> data-layout=\"A\" to \"H\", the letter of "
                       "layout in experimental-poster.md, step 4, so the checks that follow the layout run.")
        elif html["layout"] in "BEFG" and html.get("lower"):
            out.append(f"PROBLEM a display line in lower or sentence case ({' / '.join(html['lower'][:4])}) in layout "
                       f"{html['layout']}: the set sets the giant word, the scattered line, the stacked block and the half "
                       "and half's line in capitals (20 of their 24 lines: B 8 of 10, E 5 of 6, F 4 of 5, G 3 of 3). Write "
                       "it in capitals or add class ep-caps (a critic on three earlier pieces, all lower case: \"set in "
                       "caps when there's a display line at all\").")
        if html.get("today"):
            out.append(f"PROBLEM today's date or day of the year in the type ({', '.join(sorted(set(html['today'])))}): every "
                       "piece made today prints the same, so a round's pieces match each other (a critic matched three "
                       "earlier pieces by their rows: \"uses b's colophon pattern (Title / Made 09.12 / ©)\", \"repeats g's "
                       "'Day 343'\"). Write the row's words as experimental-poster.md, step 7, gives them.")
        if html.get("years"):
            out.append(f"PROBLEM a year or a dated year in the type ({', '.join(html['years'])}): the set's credits all "
                       "say 2025, so any other year gives a piece away beside them (a critic on an earlier piece: \"dated "
                       "2026 when every other dated piece says 2025\"), and 2025 would be false. Leave the year out: the "
                       "row's words as experimental-poster.md, step 7, gives them.")
        if html["grain"]:
            out.append("PROBLEM <print-grain> on the sheet: it lays one grain over the ground, the flat parts and the "
                       "type. The set's flats and letters are clean (45 of 49); texture lives only inside the picture "
                       "(treat.py). Take it out.")
        if html["gradients"]:
            out.append(f"PROBLEM {html['gradients']} CSS gradient(s) in the piece: flat parts are one flat colour (39 of "
                       "39 that carry one); a ramp belongs only inside the picture, as a gradient map (treat.py map).")
        if html["untagged"]:
            out.append(f"PROBLEM {len(html['untagged'])} element(s) on the canvas without data-layer "
                       f"({', '.join(sorted(set(html['untagged'])))}): give each picture, flat or type, so the type "
                       "layer holds only type and the checks above measure the right pixels.")
    return out


def report(r, log=None):
    lines = [f"check: as the critic sees it (1080 px wide): darkest 1% L {r['L_p1']:.2f}, median L {r['L_med']:.2f}, "
             f"lightest 1% L {r['L_p99']:.2f}, mean chroma {r['C_mean']:.3f}, white {100 * r['white']:.0f}%, "
             f"black {100 * r['black']:.1f}%. The set's middle half by ground: pale (18) median L 0.88 to 0.96, darkest "
             f"1% 0.12 to 0.32, chroma 0.015 to 0.034; dark (14) median 0.29 to 0.49, darkest 1% 0.13 to 0.24, chroma "
             f"0.014 to 0.054; the hue (10) median 0.46 to 0.67, chroma 0.091 to 0.144",
             f"check: flat ground {100 * r['flat']:.0f}% of the sheet (the set 30 to 57%), {100 * r['flat_dark']:.1f}% flat "
             f"and darker than L 0.20; calm tiles {r['calm_tiles']}, their fine noise {r['calm_noise']:.2f}, "
             f"{100 * r['flat_grain']:.0f}% of them grainy",
             f"check: hues (C 0.07 or more): {r['hues'] or 'none'}"]
    if "trim" in r and not r.get("type_polluted"):
        stack = (f"widest stacked gap {r['leading']:.2f} of the line over {r['stacks']} stacked pairs" if r["stacks"]
                 else "no stacked lines")
        inside = (f"inside the letters noise {r['letter_grain']:.2f}" if "letter_grain" in r
                  else "no letter thick enough to read inside (under 16 px strokes)")
        edge = f"edge rise {r['edge']:.2f} px" if "edge" in r else "no edge measured"
        lines.append(f"check: type {100 * r['type_share']:.1f}% of the sheet in {r['lines']} line runs; nearest trim "
                     f"{r['trim']:.1f}% W; {stack}; {inside}; {edge}")
    rel = r.get("rel")
    if rel is not None:
        ti = r.get("type_ink")
        lines.append(f"check: on the picture: type {rel['type_on_pic']} px, flat {100 * rel['flat_on_pic'] / r['px']:.1f}% of "
                     f"the sheet; {len(rel['floating'])} large flat part(s) touching neither picture nor trim; two whites "
                     f"along {100 * r.get('seam', 0):.0f}% of the picture's inner edge; picture printed in one hue: "
                     f"{'yes' if r.get('one_hue_pic') else 'no'} ({100 * r.get('pic_chroma_share', 0):.0f}% at C 0.04 or more)"
                     + (f"; type ink {100 * ti[0]:.0f}% neutral dark, median L {ti[1]:.2f} C {ti[2]:.3f}" if ti else ""))
    if log:
        lines.append(f"check: {log['sizes']} type sizes, the largest cap {log['big_cap']:.1f}% W, the smallest cap "
                     f"{log['small_cap']:.2f}% W, families: {log['names']}")
    return lines


def beside(path):
    """What a piece at <dir>/out/<name>.png has beside it: its layers in <dir>/out/layers/, its page <dir>/<name>.html
    and its render log <dir>/work/render.txt. Each is read from there when its flag is not given."""
    out, stem = Path(path).resolve().parent, Path(path).stem
    near = {k: out / "layers" / f"{stem}-{k}.png" for k in ("type", "flat", "picture")}
    near["html"] = out.parent / f"{stem}.html"
    near["render_log"] = out.parent / "work" / "render.txt"
    return {k: str(v) for k, v in near.items() if v.exists()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--type", help="the type layer (out/layers/piece-type.png)")
    ap.add_argument("--flat", help="the flat layer (out/layers/piece-flat.png): where the hue shows")
    ap.add_argument("--picture", help="the picture layer (out/layers/piece-picture.png): what lies on it, the type's "
                    "ink beside it, and seams at its edge")
    ap.add_argument("--render-log")
    ap.add_argument("--html")
    ap.add_argument("--original", action="store_true", help="an original: measured as it is")
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    if not a.original and not shutil.which("ffmpeg") and not a.no_video:
        print("check: ffmpeg is not on the PATH, so the H.264 pass is skipped; edges read crisper than a critic sees")
    bad = 0
    for p in a.images:
        given = {} if a.original else {k: getattr(a, k) for k in ("type", "flat", "picture", "html", "render_log")}
        near = {} if a.original else beside(p)
        use = {k: v or near.get(k) for k, v in given.items()}
        r = measure(p, a.original, not a.no_video, use.get("type"), use.get("flat"), use.get("picture"))
        log = read_log(use["render_log"]) if use.get("render_log") else None
        html = read_html(use["html"]) if use.get("html") else None
        probs = problems(r, log, html)
        lost = [k.replace("_", " ") for k, v in use.items() if not v]
        if lost:
            probs.insert(0, f"PROBLEM no {', '.join(lost)} found for this piece, so its checks were skipped: render with "
                         "--layers and the log as experimental-poster.md, step 9, says (out/layers/, <dir>/piece.html, "
                         "<dir>/work/render.txt), or pass them (--type, --flat, --picture, --html, --render-log).")
        if a.table:
            print(f"{r['file'][:28]:28s} fd {r['flat_dark']:.3f} fg {r['flat_grain']:.3f} cn {r['calm_noise']:.2f} "
                  f"ch {r['chromatic']:.2f} h2 {r['second_hue']:.3f} Lp1 {r['L_p1']:.2f} Lmed {r['L_med']:.2f} "
                  f"Cm {r['C_mean']:.3f} flat {r['flat']:.2f} | {r['hues']}" + (f"  << {len(probs)}" if probs else ""))
            bad += bool(probs)
            continue
        if len(a.images) > 1:
            print(f"== {p}")
        for line in report(r, log):
            print(line)
        for line in probs:
            print(line)
        if not probs:
            print("check: no PROBLEM")
        bad += bool(probs)
    if a.table:
        print(f"{bad} of {len(a.images)} with a PROBLEM")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
