#!/usr/bin/env python3
"""Spectrum glow: measures a rendered piece the way the ten originals were measured. Prints a PROBLEM line for every
number outside the set's own range (every original passes), and a RULE line for every number outside what 8 or more
of the ten do. Fix every PROBLEM. Fix every RULE line too, unless spectrum-glow.md, step 7, names your layout as the
exception.

    python3 -I check.py <dir>/out/piece.png --layers <dir>/out/layers --render-log <dir>/work/render.txt

--layers: the folder `print.mjs render <dir> --layers` writes. piece-light.png (the light alone) and piece-type.png
          (the type alone) are measured there, so every element on the canvas carries data-layer="light" or "type".
--render-log: the render's output saved to a file; its "check: type" line gives the smallest and largest type.
--table img...: the whole-sheet numbers of several images, one row each (how the ranges below were set).
--no-match: measure the file as it is (the originals already have their file history).

Before measuring, a piece is given the blind set's file history: shrunk to a long side of 1130 px (the six 1:1.41
originals' median), saved once as JPEG at quality 80, then resized to 1080 wide.
The type's own checks (edge, halo, colour) read the raw render and its layers.
"""
import argparse
import io
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

LANCZOS = Image.LANCZOS
W0 = 1080
LUMA = np.array([0.299, 0.587, 0.114])
FAMILIES = [("magenta", 330, 10), ("red", 10, 45), ("orange", 45, 75), ("yellow", 75, 110), ("green", 110, 165),
            ("cyan", 165, 220), ("blue", 220, 275), ("violet", 275, 330)]

# name: (low, high, what, the fix). The ranges are the ten originals' own (measured with --table), widened by a hair.
# None means no limit that side.
PROBLEMS = {
    "L_mean": (0.20, 0.84, "mean lightness",
               "the set's sheets run from L 0.22 (the halo on black) to 0.82 (pale grey): a darker sheet has no light, a "
               "paler one no form"),
    "black": (None, 0.06, "share of the sheet under L 0.08 (near pure black)",
              "no pure black ground: a dark ground is L 0.15 to 0.22 (#111111 to #1F1A1B)"),
    "white": (None, 0.085, "share of the sheet that is pure white (L over 0.985, neutral)",
              "white only as a light's clipped core or as type: paper is L 0.93 to 0.94, never #FFFFFF"),
    "ground_dark": (0.10, 0.235, "lightness of a neutral dark ground",
                    "a dark ground is near-black, L 0.15 to 0.22, never lifted to charcoal"),
    "ground_pale": (0.74, 0.955, "lightness of a neutral pale ground",
                    "a pale ground is paper L 0.93 to 0.94 or a grey L 0.77, never pure white"),
    "ground_mid": (None, None, "a neutral ground between L 0.24 and 0.74",
                   "none of the ten has a grey or charcoal ground: dark L 0.15 to 0.22, pale 0.77 to 0.94, or a "
                   "coloured sky or violet (C 0.07 to 0.15)"),
    "vignette": (None, 0.03, "how much darker the corners' ground is than the sheet's ground",
                 "no vignette: none of the ten darkens its corners"),
    "grain_ground": (None, 3.0, "grain on the quiet ground, sigma in levels at 1080 after the file history",
                     "the ground is smooth: 0 to 0.5 on 7 of the ten, 2.5 at most (the halo on black's darks)"),
    "grain_light": (None, 2.0, "grain in the light, sigma in levels",
                    "the light is smooth: 0.06 to 0.9 on the ten. No noise over the glow"),
    "speck": (None, 1.0, "speck in the light's fades: their noise over the ground's",
              "the fade is one continuous blend: 0 to 0.6 on the ten. A spray of dots is airbrush, cut on 5 Dec (the "
              "two airbrushed posters the set dropped read 1.5 and 2.7)"),
    "spray": (None, 1.0, "a spray in the light's fades: % of their pixels 6 levels or more off the blend, over the ground's",
              "the fade is one continuous blend (0 to 0.3 on the ten): no dots, no hand-sprayed fade, no noise laid "
              "over the light. Airbrush was cut on 5 Dec (the two airbrushed posters the set dropped read 3.9 and 5.9)"),
    "bands": (None, 0.03, "share of lines crossing 4 or more flat colour bands in a row",
              "no stacked flat bands or stripes: the light is one continuous blend (0 on the ten; seven flat "
              "stripes read 0.33). Blend in floats and dither, as light.py does"),
    "C_peak": (0.055, 0.285, "peak chroma (99.5th percentile)",
               "the light's strongest colour is C 0.07 to 0.25; never a screen primary at full strength"),
    "green": (None, 0.070, "share of the sheet that is green (hue 110 to 165, C over 0.05)",
              "never a stock rainbow through green: under 4.5% on 8 of the ten, 6.5% at most"),
    "light_w": (0.38, None, "the light's width, as a share of the sheet's width",
                "the light is big: 0.40 of the width or more on all ten, and off an edge on seven"),
    "mass_x": (0.46, 0.55, "where the light's weight sits across the sheet (0.5 is the centre line)",
               "the light sits on the vertical centre line: its weight is at 0.48 to 0.52 on the ten"),
    "main": (0.40, None, "the biggest part of the light, as a share of all of it",
             "one light, not several small ones: the biggest part holds 46% or more of the light on all ten"),
    "steep": (0.15, None, "the light's longest steep edge (a change of dE 0.02 a px or more), as a share of the width",
              "a glow soft everywhere gives a copy away: every one of the ten cuts its light somewhere with a steep "
              "edge (1 to 13 px at 1080) 0.26 of the width long or more: a horizon, a rim, a base, a waist, the "
              "aligned ends of stepped copies"),
    # added after proof 1 (9 Dec), whose critic caught all three
    "hue_out": (1.3, 5.6, "how much more the light's hue turns along its fade (outward) than across it (round the form)",
                "the hues stack outward as the light thins, and change across the form too: 1.47 to 5.1 on the ten "
                "(04's corona turns 39 to 143 degrees a ray, 12's 205 to 301). One hue per ray, changing only round "
                "the rim like a colour wheel, gave proof 1 away (0.66): give a corona \"out\" stops. The same colour "
                "in every column gave proof 3 away (10.8, \"every column identical\"): give a horizon a \"peak\", a "
                "column \"across\", a corona \"streaks\""),
    "body": (None, 0.12, "share of the sheet in flat dark shapes the light seals in (one value, off every edge)",
             "a body is never one flat fill: 0 on nine of the ten, and 0.09 on 04, the black between its marbled "
             "swirls (proof 1's empty disc read 0.33, and templated). Let it hold light (clip a horizon, a beam or a "
             "column inside it, as 04's disc holds the spectrum and 02's triangle a sky and a flame). Round 1's empty "
             "disc read \"the disc is empty black\"; 12's void open to an edge is one original's and stays out"),
    "ground_noise": (0.14, None, "noise on the quiet ground, std in levels at 1080 after the file history",
                     "never cleaner than a print: the ten's grounds read 0.16 to 3.3 (median 0.35); proof 1's 0.09 "
                     "gave it away. Keep light.py's grain on"),
    # added after proof 2 (9 Dec), whose critic caught it
    "edge_fall": (None, 0.2, "where the light runs off the top or bottom edge, the share of it lost over the last 48 px",
                  "the frame cuts the light: -0.12 to 0.12 on the ten. Proof 2's column lost 0.51, a fade ending just "
                  "past the frame that read as \"a blurred box cut by the frame\": run it off at strength (a column's "
                  "top -0.25 or higher) or let it dissolve inside the sheet (top 0.05 to 0.1)"),
    # added after proof 3 (9 Dec), whose critic caught it
    "edge_even": (1.08, None, "how unevenly the light runs along its longest steep edge (its strength 0.02 W in, p90 "
                              "over p10 along the edge)",
                  "the light along its edge is never even: 1.10 to 31 on the ten (05's horizon peaks 2.6 times its "
                  "sides, 03's 1.1, 02's runs 1.35 times brighter at one end). Proof 3's horizon read 1.05, \"every "
                  "column identical ... no centre and no falloff\": give a horizon a \"peak\""),
    "field_flat": (None, 0.30, "share of the sheet a coloured ground's commonest colour covers (a violet or a sky)",
                   "a coloured field is a sky graded down the sheet: its commonest colour covers 0.17 (03) and 0.23 "
                   "(10), its L moving 0.20 to 0.27 top to foot. Proof 3's flat violet covered 0.68, \"an evenly lit "
                   "flat violet\": give light.json's ground stops"),
    "grain_even": (2.2, None, "how unevenly the noise lies over the sheet (32 px smooth patches, p90 over p10 of their "
                              "noise)",
                   "the ten's noise changes 2.5 to 16 times across a sheet (none at all on 09). Proofs 2 and 3 read "
                   "1.5, \"even digital noise\", \"one uniform grain\": keep light.py's grain \"vary\" on"),
    # added after round 1 (9 Dec), whose critics caught all three
    "ygc": (0.015, None, "yellow, green and cyan (hue 75 to 220) as a share of the coloured pixels (C over 0.05)",
            "the light runs the whole spectrum through its pale core, so yellow shows on all ten and yellow, green and "
            "cyan together are 2.0 to 60% of the coloured pixels (median 14). Round 1's three and the three proofs "
            "read 0 to 0.5%, and the critic named it (\"no continuous spectrum and no yellow or green\"): put yellow "
            "beside the core on the warm side, and a cyan or a lime on the cool side"),
    "pale_band": (None, 0.012, "with a horizon: the share of the height in rows where over 40% of the width is the pale "
                               "core (between 0.15 and 0.80 of the height)",
                  "a horizon's pale core is a lens at its source, never a white band across the sheet: 0 to 0.002 on "
                  "02, 03 and 05 (05's second glow runs off the foot). Round 1's horizon read 0.059 and proof 3's 0.065, "
                  "\"a fat white band runs nearly edge to edge\": give the core a narrow \"peak\" and keep the sides in "
                  "colour"),
}
RULES = {
    "green": (None, 0.045, "8 of the ten keep green under 4.5% of the sheet (5 have none); only the RGB beams and the "
                           "halo go through green. Cross from warm to cool the purple way (red, magenta, violet) or "
                           "through a pale core"),
    "C_bright": (None, 0.035, "the brightest 5% of the sheet is near-neutral (C under 0.035) on 8 of the ten: a white "
                              "or pale core, white type or the paper. Let the light go pale where it is hottest"),
    "neon": (None, 0.01, "8 of the ten have under 0.5% of the sheet at full saturation (HSV S over 0.92, V over 0.7): "
                         "no neon. Only the sunlit sky and the RGB beams reach it"),
    "black": (None, 0.01, "9 of the ten have under 1% of the sheet under L 0.08"),
    "white": (None, 0.01, "9 of the ten have under 1% of the sheet pure white; only the column's crisp white base"),
    "ground_C": (None, 0.03, "8 of the ten lay the light on a neutral ground (C under 0.03); the violet field and the "
                             "sky are the exceptions"),
    "grain_ground": (None, 1.3, "the ground carries no grain of the work's own on 9 of the ten (sigma under 1.3); only "
                                "the halo on black has noise in its darks"),
    "screen": (None, 500, "a printed screen or scan lines (the texture's strongest frequency over its median): 2 of the "
                          "ten carry one from their reproduction, never the work's. Don't add one: the blind set gives "
                          "ours the file history"),
    "main": (0.65, None, "8 of the ten hold 70% or more of the light in one part; only the letters of light split "
                         "it between two or three glyphs"),
    "type_edge_margin": (None, 0.066, "9 of the ten hang every block of type within 6.4% of an edge (0.6 to 6.4%); "
                                      "only one centres a block in the middle of the sheet"),
    "type_tone": (0.2, None, "on 9 of the ten the title is white or one hue of the light (12's grey mono is the "
                             "one exception): near-black or grey only for the smallest lines. On paper, set the "
                             "title in a hue this light carries (09's green, 04's blue)"),
    # added after proof 2 (9 Dec)
    "tint_out": (0.006, None, "the trace the light leaves past its longest steep edge (dE from the ground 24 px out, on "
                              "the ground side): 0.012 to 0.49 on 9 of the ten (08's crisp base 0.012, 05's horizon "
                              "0.045); none only on 09's paper letters. Proof 2's base read 0.003, \"a vector edge with "
                              "no bloom\": give the crisp part a trace (a column's haze, a horizon's short down stops)"),
    "type_in_light": (0.03, None, "share of the type that sits on the light (its fade, or a field of its colour): 7 of "
                                  "the ten set a line there, all of A's and C's (02, 03, 05, 08, 11; 04's title on its "
                                  "navy, 10's lines on the sky). All type on bare ground only on 01, 09 and 12, and on "
                                  "both proofs, which critics caught. B on black and D may keep it off"),
    "type_levels": (3, None, "sizes of type, counting sizes within 1.25x of each other as one: 3 to 6 on 9 of the ten "
                             "(a title, a middle size such as 08's date in figures at 4% W, and the facts); one size "
                             "only on 12. Proof 2's two (a title over facts all at one size) read as templated"),
    # added after proof 3 (9 Dec)
    "lit_below": (None, 0.5, "a horizon across the sheet whose light falls below its edge (1) rather than above (0)",
                  "the set's horizons light the sky above the edge (3 of 3: 02, 03, 05), with a dark band or a "
                  "picture below; proof 3's light sank below its edge into a flat field and read as \"a flat stripe\". "
                  "Give \"up\" the long fade"),
    # added after round 1 (9 Dec)
    "magenta_share": (None, 0.10, "magenta (hue 330 to 10) is a trace on 9 of the ten: 1.3 to 7.7% of the coloured "
                                  "pixels (only 08's pastel pink column more, 40%). Round 1's read 25 to 51% (a plum "
                                  "band, pink and magenta rims): warm runs to red, orange and yellow, cool to cyan, blue "
                                  "and violet, and magenta only where the two ends meet"),
    "type_spread": (None, 2, "rows of three or more small blocks of type (each under 6% W tall) strung 0.6 W or more "
                             "across with gaps of 5% W or more: none of the ten (02's three columns touch, their "
                             "gutters 1.5 to 3% W; 05's masthead is two blocks; AIR's and RGB's spaced letters are 6 to "
                             "11% W tall). Round 1's spaced titles and three-column footers read \"spread word by word "
                             "across the full width, over a three-part footer\": pack the facts into one block"),
}
TYPE = {
    "small_cap": (0.0058, 0.0145, "the smallest type's cap height, as a share of the width",
                  "the smallest type whispers: cap 0.6 to 1.4% of the width; the kit's 1.2% floor is not this look's"),
    "big_size": (None, 0.13, "the largest type's font size, as a share of the width",
                 "the largest line is cap 9% of the width at most (an em of 12%); letters that are the light are "
                 "drawn in the light picture, not set as type"),
    "edge": (0.9, 2.9, "the type's edge rise at 1080 after the file history, median px",
             "crisp and untouched: the originals' type rises in 1.0 to 2.6 px; no glow, blur or shadow"),
    "halo": (None, 0.012, "lightness the type adds round itself (a ring 2 to 9 px outside the letters)",
             "no glow, shadow or outline: the light never touches the type, and the type never lights the ground"),
    "on_core": (None, 0.15, "share of the type that sits on the light's core (its brightest 3%)",
                "type sits on the quiet ground, or crosses the light's outer fade unchanged; never its core"),
}


def oklab(rgb):
    c = np.asarray(rgb, float) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(lin @ np.array([[0.4122214708, 0.2119034982, 0.0883024619],
                                  [0.5363325363, 0.6806995451, 0.2817188376],
                                  [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371],
                           [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def box(a, k):
    """Mean over a k x k window (k odd), edges repeated."""
    p = k // 2
    pad = ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2)
    c = np.pad(np.pad(a.astype(float), pad, mode="edge").cumsum(0).cumsum(1), ((1, 0), (1, 0)) + ((0, 0),) * (a.ndim - 2))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def load(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (0, 0, 0, 255))
        im = Image.alpha_composite(bg, im)
    return im.convert("RGB")


def file_history(im, side=1130, quality=80):
    if max(im.size) > side:
        s = side / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def at_width(im, w=W0):
    return im if im.width == w else im.resize((w, max(1, round(im.height * w / im.width))), LANCZOS)


def runs_label(mask):
    """Connected parts of a boolean mask (8-connected), from runs. Returns [(x0, y0, x1, y1, n)]."""
    parent = []

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    prev, runs = [], []
    for y in range(mask.shape[0]):
        row = mask[y]
        if not row.any():
            prev = []
            continue
        d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1
        cur = []
        j = 0
        for s, e in zip(starts, ends):
            i = len(parent)
            parent.append(i)
            runs.append((y, s, e))
            while j < len(prev) and prev[j][2] < s - 1:
                j += 1
            k = j
            while k < len(prev) and prev[k][1] <= e + 1:
                a, b = find(prev[k][0]), find(i)
                if a != b:
                    parent[b] = a
                k += 1
            cur.append((i, s, e))
        prev = cur
    comps = {}
    for i, (y, s, e) in enumerate(runs):
        r = find(i)
        c = comps.get(r)
        if c is None:
            comps[r] = [s, y, e, y, e - s + 1]
        else:
            c[0], c[1], c[2], c[3] = min(c[0], s), min(c[1], y), max(c[2], e), max(c[3], y)
            c[4] += e - s + 1
    return [tuple(v) for v in comps.values()]


def edge_rises(g, min_step=30.0, reach=6):
    """The 10-90% rise in px of the strongest step in each row and column of g (grey 0-255)."""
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


def robust(v):
    """Noise sigma from the median absolute deviation (ignores the odd speck of dust)."""
    v = np.asarray(v, float)
    return float(1.4826 * np.median(np.abs(v - np.median(v)))) if v.size else None


def ground_of(labb, Lb):
    """The quiet ground: the commonest colour among smooth pixels of the 9 px blurred image.
    Returns (colour, mask of pixels within dE 0.05 of it)."""
    sd = np.sqrt(np.maximum(box(Lb * Lb, 25) - box(Lb, 25) ** 2, 0))
    smooth = sd < 0.012
    if smooth.sum() < 1000:
        smooth = np.ones_like(Lb, bool)
    q = np.round(labb[smooth] / np.array([0.03, 0.02, 0.02])).astype(int)
    key, _ = Counter(map(tuple, q)).most_common(1)[0]
    sel = np.all(q == np.array(key), axis=1)
    g = np.median(labb[smooth][sel], axis=0)
    return g, np.linalg.norm(labb - g, axis=-1) < 0.05


def peak_ratio(res, mask, B=64):
    """How periodic the fine texture is: the strongest frequency against the median, on 64 px blocks inside mask.
    A printed screen or scan lines read in the thousands; grain, spray and smooth blends under 250."""
    H, W = res.shape
    rs = []
    for y in range(0, H - B, B):
        for x in range(0, W - B, B):
            if mask[y:y + B, x:x + B].mean() < 0.8:
                continue
            blk = res[y:y + B, x:x + B]
            f = np.abs(np.fft.fftshift(np.fft.fft2(blk - blk.mean()))) ** 2
            c = B // 2
            f[c - 2:c + 3, c - 2:c + 3] = 0
            med = np.median(f[f > 0]) if (f > 0).any() else 0
            rs.append(f.max() / med if med else 0)
    return float(np.median(rs)) if rs else 0.0


def runs_1d(mask):
    """(start, end) of each run of True in a 1-D mask, end exclusive."""
    d = np.diff(np.concatenate(([0], mask.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def bands(lab, tread=18, gap=20, rise=0.02):
    """Stacked flat colour bands: the share of lines (every 4th row and column) that cross 4 or more flat treads in a
    row (each 18 px or longer and changing under dE 0.012 along it), each a different colour (dE 0.02 or more from
    every other tread in the run) and joined by risers of 20 px or less (a JPEG's halved colour smears a hard
    colour step over 16 to 20 px). A continuous fade has no
    treads, and a flat shape on a flat ground returns to the ground's colour, so neither counts."""
    lb = box(lab, 3)
    hits = n = 0
    for arr in (lb[::4], lb[:, ::4].transpose(1, 0, 2)):
        d = np.linalg.norm(np.diff(arr, axis=1), axis=-1)
        for r in range(arr.shape[0]):
            n += 1
            ts = []
            for s0, e0 in runs_1d(d[r] < 0.0025):
                if e0 - s0 + 1 >= tread and np.linalg.norm(arr[r, e0] - arr[r, s0]) < 0.012:
                    ts.append((s0, e0, arr[r, s0:e0 + 1].mean(0)))
            best = run = 1
            for i in range(1, len(ts)):
                ok = ts[i][0] - ts[i - 1][1] <= gap and all(
                    np.linalg.norm(ts[i][2] - c[2]) >= rise for c in ts[i - run:i])
                run = run + 1 if ok else 1
                best = max(best, run)
            hits += best >= 4
    return hits / n if n else 0.0


def hue_out(lab, labb, gc, s_frac=0.04, n=20000):
    """How the light's hue changes along its fade against across it. At coloured pixels of the fade, step s along
    the direction the light thins (down the gradient of its colour distance from the ground) and across it; the
    median hue change outward over the median across. The ten: 1.47 to 5.1. A corona that keeps one hue a ray and
    turns it only round the rim reads under 1 (proof 1: 0.66)."""
    D = np.linalg.norm(box(lab, 25) - gc, axis=-1)
    gy, gx = np.gradient(D)
    mag = np.hypot(gx, gy)
    H, W = D.shape
    C = np.hypot(labb[..., 1], labb[..., 2])
    hue = np.arctan2(labb[..., 2], labb[..., 1])
    ys, xs = np.nonzero((C > 0.05) & (mag > 2e-4) & (D > 0.04))
    if len(ys) < 2000:
        return None
    if len(ys) > n:
        pick = np.random.default_rng(0).choice(len(ys), n, replace=False)
        ys, xs = ys[pick], xs[pick]
    s = s_frac * W
    ux, uy = -gx[ys, xs] / mag[ys, xs], -gy[ys, xs] / mag[ys, xs]

    def change(dx, dy):
        x2 = np.clip(np.round(xs + s * dx).astype(int), 0, W - 1)
        y2 = np.clip(np.round(ys + s * dy).astype(int), 0, H - 1)
        ok = C[y2, x2] > 0.05
        d = np.abs((hue[y2, x2] - hue[ys, xs] + np.pi) % (2 * np.pi) - np.pi)[ok]
        return float(np.degrees(np.median(d))) if d.size > 500 else None

    out_, across = change(ux, uy), change(-uy, ux)
    if out_ is None or across is None:
        return None
    return out_ / max(across, 0.5)


def sealed_body(lab):
    """Share of the sheet in flat dark shapes sealed off from every edge: one value (L varies under 0.004 over 9 px),
    near-neutral, darker than L 0.45, each 2% of the sheet or more. None of the ten has one."""
    L = lab[..., 0]
    Lb = box(L, 9)
    sd = np.sqrt(np.maximum(box(L * L, 9) - Lb ** 2, 0))
    Cb = np.hypot(box(lab[..., 1], 9), box(lab[..., 2], 9))
    small = ((sd < 0.004) & (Cb < 0.04) & (Lb < 0.45))[::3, ::3]
    h, w = small.shape
    tot = 0
    for x0, y0, x1, y1, n in runs_label(small):
        if x0 > 0 and y0 > 0 and x1 < w - 1 and y1 < h - 1 and n >= 0.02 * h * w:
            tot += n
    return tot / (h * w)


def sheet(im):
    """Whole-sheet numbers of one image at 1080 wide."""
    im = at_width(im)
    a = np.asarray(im)
    lab = oklab(a)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(A, B)
    h = np.degrees(np.arctan2(B, A)) % 360
    H, W = L.shape
    g = a.astype(float) @ LUMA
    labb = box(lab, 9)
    Lb, Cb = labb[..., 0], np.hypot(labb[..., 1], labb[..., 2])
    out = {"w": W, "h": H, "L_mean": float(L.mean()), "L_p1": float(np.percentile(L, 1)),
           "L_p50": float(np.median(L)), "L_p99": float(np.percentile(L, 99)),
           "black": float((L < 0.08).mean()), "white": float(((L > 0.985) & (C < 0.02)).mean())}
    gc, gmask = ground_of(labb, Lb)
    out["ground_L"], out["ground_C"], out["ground_share"] = float(gc[0]), float(np.hypot(gc[1], gc[2])), float(gmask.mean())
    # vignette: the ground in each corner against the sheet's ground (a corner the light covers doesn't count)
    s = round(0.06 * W)
    near_g = np.linalg.norm(labb - gc, axis=-1) < 0.15
    corners = []
    for ys, xs in ((slice(0, s), slice(0, s)), (slice(0, s), slice(W - s, W)), (slice(H - s, H), slice(0, s)),
                   (slice(H - s, H), slice(W - s, W))):
        m = near_g[ys, xs]
        if m.mean() >= 0.3:
            corners.append(float(np.median(Lb[ys, xs][m])))
    out["vignette"] = float(gc[0] - max(corners)) if len(corners) >= 3 else 0.0
    # fine texture: grain on the flat ground and in the light, coloured speck where the light thins out. A printed
    # screen or scan lines (periodic) is the reproduction's: it is reported as screen, and the grain under it is
    # not judged
    res = g - box(g, 3)
    gs = box(g, 5)
    gsy, gsx = np.gradient(gs)
    near_edge = box((np.hypot(gsx, gsy) > 4.0).astype(float), 15) > 0.02   # type and hard edges, not a spray
    gy, gx = np.gradient(Lb)
    slope = np.hypot(gx, gy)
    flat = (Cb < 0.02) & (slope < 0.002) & ~near_edge & ((Lb < 0.3) | (Lb > 0.7))
    fade = (Cb > 0.02) & (Cb < 0.15) & (slope < 0.004) & ~near_edge
    lit = (Cb > 0.05) & (slope < 0.004) & ~near_edge
    textured = fade | lit
    act = robust(res[textured]) if textured.sum() > 2000 else 0.0
    out["screen"] = max(peak_ratio(res, fade), peak_ratio(res, lit)) if act >= 0.8 else 0.0
    printed = out["screen"] >= 500
    out["grain_ground"] = robust(res[flat]) if flat.sum() > 2000 and not printed else None
    out["grain_light"] = robust(res[lit]) if lit.sum() > 2000 and not printed else None
    out["ground_noise"] = float(res[flat].std()) if flat.sum() > 2000 else None
    out["speck"] = out["spray"] = 0.0
    if fade.sum() > 2000 and not printed:
        out["speck"] = max(0.0, robust(res[fade]) - (out["grain_ground"] or 0.0))
        # a spray: the share of the fade's pixels that sit 6 levels or more off the blend, over the ground's share
        off = float((np.abs(res[fade]) >= 6).mean())
        off_g = float((np.abs(res[flat]) >= 6).mean()) if flat.sum() > 2000 else 0.0
        out["spray"] = 100 * max(0.0, off - off_g)
    out["bands"] = bands(lab)
    out["steep"] = steep_length(lab)
    # chroma
    out["C_peak"] = float(np.percentile(C, 99.5))
    rgb = a / 255.0
    mx, mn = rgb.max(-1), rgb.min(-1)
    out["neon"] = float(((mx > 0.7) & ((mx - mn) / np.maximum(mx, 1e-6) > 0.92)).mean())
    lit_any = C > 0.05
    for name, lo, hi in FAMILIES:
        sel = lit_any & (((h >= lo) & (h < hi)) if lo < hi else ((h >= lo) | (h < hi)))
        out[name] = float(sel.mean())
    # the spectrum's middle (round 1): yellow, green and cyan as a share of the coloured pixels, and magenta's share
    n_lit = max(float(lit_any.mean()), 1e-9)
    out["ygc"] = (out["yellow"] + out["green"] + out["cyan"]) / n_lit if lit_any.mean() > 0.01 else None
    out["magenta_share"] = out["magenta"] / n_lit if lit_any.mean() > 0.01 else None
    top = L >= np.percentile(L, 95)
    out["C_bright"] = float(np.median(C[top]))
    # the light: what isn't ground, opened by 9 px so type strokes drop out
    d = np.linalg.norm(labb - gc, axis=-1)
    non = d > 0.08
    opened = box(box(non.astype(float), 9) > 0.999, 9) > 0
    cov = opened.mean(axis=0)
    cols = np.flatnonzero(cov >= 0.06)
    out["light_w"] = float((cols[-1] - cols[0] + 1) / W) if len(cols) else 0.0
    wgt = d * opened
    if wgt.sum():
        yy, xx = np.mgrid[:H, :W]
        out["mass_x"] = float((wgt * xx).sum() / wgt.sum() / W)
        out["mass_y"] = float((wgt * yy).sum() / wgt.sum() / H)
    else:
        out["mass_x"] = out["mass_y"] = 0.5
    out["light_share"] = float(opened.mean())
    # how many lights: the parts of the light covering 0.5% of the sheet or more, and the biggest one's share
    parts = sorted((n for *_, n in runs_label(opened[::3, ::3])), reverse=True)
    big = [n for n in parts if n * 9 >= 0.005 * H * W]
    out["lights"] = len(big)
    out["main"] = parts[0] / sum(parts) if parts else 0.0
    out["hue_out"] = hue_out(lab, labb, gc)
    out["body"] = sealed_body(lab)
    out["edge_fall"] = edge_fall(lab, gc)
    out["tint_out"] = tint_out(lab, gc)
    out["edge_even"] = edge_even(lab, gc)
    out["field_flat"] = out["ground_share"] if out["ground_C"] >= 0.03 else None
    out["grain_even"] = grain_even(res, slope, near_edge)
    out["lit_below"] = lit_below(lab, gc)
    out["pale_band"] = pale_band(L, C, labb, gc) if out["lit_below"] is not None else None
    return out


def pale_band(L, C, labb, gc):
    """With a horizon across the sheet: the share of the height, between 0.15 and 0.80 of it (a glow running off the
    foot, as 05's lower one, doesn't count), in rows where over 40% of the width is the light's pale core (L over 0.85,
    C under 0.07, off the ground)."""
    H = L.shape[0]
    pale = (L > 0.85) & (C < 0.07) & (np.linalg.norm(labb - gc, axis=-1) > 0.1)
    rows = pale.mean(1)[int(0.15 * H):int(0.80 * H)]
    return float((rows > 0.4).sum() / H)


def edge_even(lab, gc, off=0.02):
    """Along the light's longest steep edge, its strength (dE from the ground, smoothed) off W into the light, sampled
    along the edge: p90 over p10. 1.0 is a light the same at every point of its edge."""
    d = box(np.linalg.norm(box(lab, 5) - gc, axis=-1), 15)
    gy, gx = np.gradient(lab, axis=(0, 1))
    m = np.sqrt((gx ** 2).sum(-1) + (gy ** 2).sum(-1)) >= 0.02
    m[:6] = m[-6:] = False
    m[:, :6] = m[:, -6:] = False
    comps = runs_label(m)
    if not comps:
        return None
    x0, y0, x1, y1, n = max(comps, key=lambda c: max(c[2] - c[0], c[3] - c[1]))
    ys, xs = np.nonzero(m[y0:y1 + 1, x0:x1 + 1])
    ys, xs = ys + y0, xs + x0
    dy, dx = np.gradient(d)
    H, W = d.shape
    k = off * W
    vals = []
    for i in np.linspace(0, len(ys) - 1, min(len(ys), 3000)).astype(int):
        y, x = ys[i], xs[i]
        nrm = math.hypot(dy[y, x], dx[y, x])
        if nrm < 1e-7:
            continue
        yy, xx = int(round(y + dy[y, x] / nrm * k)), int(round(x + dx[y, x] / nrm * k))
        if 0 <= yy < H and 0 <= xx < W:
            vals.append(d[yy, xx])
    if len(vals) < 50:
        return None
    return float(np.percentile(vals, 90) / max(np.percentile(vals, 10), 1e-3))


def grain_even(res, slope, near_edge, B=32):
    """The noise (robust sigma of the 3x3 high-pass, in levels) in every smooth 32 px patch: p90 over p10, or None
    when the sheet carries no noise (09)."""
    smooth_ = (slope < 0.004) & ~near_edge
    H, W = res.shape
    sig = [robust(res[y:y + B, x:x + B].ravel()) for y in range(0, H - B, B) for x in range(0, W - B, B)
           if smooth_[y:y + B, x:x + B].mean() >= 0.95]
    if len(sig) < 20:
        return None
    p10, p90 = np.percentile(sig, [10, 90])
    return None if p90 < 0.1 else float(p90 / max(p10, 0.05))


def lit_below(lab, gc):
    """1 when the sheet's strongest horizon (rows where the colour steps by dE 0.04 across 85% of the width, edge to
    edge) has its light below the edge rather than above, 0 when above, None with no such horizon."""
    lb = box(lab, 7)
    d = np.linalg.norm(lb - gc, axis=-1)
    H, W = d.shape
    x0, x1 = int(0.1 * W), int(0.9 * W)
    step = np.linalg.norm(lb[6:, :] - lb[:-6, :], axis=-1)
    rows = np.flatnonzero((step[:, int(0.03 * W):int(0.97 * W)] > 0.04).mean(1) > 0.85) + 3
    k = int(0.03 * W)
    best = None
    for r in rows:
        if r - k < 0 or r + k >= H:
            continue
        up, dn = float(np.median(d[r - k, x0:x1])), float(np.median(d[r + k, x0:x1]))
        if abs(up - dn) > 0.15 and (best is None or abs(up - dn) > best[0]):
            best = (abs(up - dn), 1.0 if dn > up else 0.0)
    return None if best is None else best[1]


def steep_length(lab):
    """The longest steep edge (OKLab change of 0.02 a px or more), as a share of the width: its bbox's long side."""
    gy, gx = np.gradient(lab, axis=(0, 1))
    mag = np.sqrt((gx ** 2).sum(-1) + (gy ** 2).sum(-1))
    m = mag >= 0.02
    m[:3, :] = m[-3:, :] = False
    m[:, :3] = m[:, -3:] = False
    comps = runs_label(m)
    if not comps:
        return 0.0
    W = lab.shape[1]
    return max(max(x1 - x0 + 1, y1 - y0 + 1) for x0, y0, x1, y1, n in comps) / W


def edge_fall(lab, gc):
    """Where a smooth light reaches the top or bottom edge, the share of it lost over the last 48 px (median over the
    edge's lit positions that run smooth from 48 px in to the edge, so type and hard edges drop out), the worse edge;
    None when no light reaches either edge."""
    d = np.linalg.norm(box(lab, 5) - gc, axis=-1)
    worst = None
    for prof in (d, d[::-1]):
        seg = prof[2:50]
        inner, edge = prof[44:52].mean(0), prof[2:6].mean(0)
        m = (inner >= 0.06) & (np.abs(np.diff(seg, axis=0)).max(0) < 0.012)
        if m.mean() >= 0.05:
            f = float(np.median((inner[m] - edge[m]) / inner[m]))
            worst = f if worst is None else max(worst, f)
    return worst


def tint_out(lab, gc, step=24):
    """The light's trace past its longest steep edge: dE from the ground, step px out on the edge's ground side (the
    side where the light falls), median over the edge."""
    d = np.linalg.norm(box(lab, 5) - gc, axis=-1)
    gy, gx = np.gradient(lab, axis=(0, 1))
    m = np.sqrt((gx ** 2).sum(-1) + (gy ** 2).sum(-1)) >= 0.02
    m[:6] = m[-6:] = False
    m[:, :6] = m[:, -6:] = False
    comps = runs_label(m)
    if not comps:
        return None
    x0, y0, x1, y1, n = max(comps, key=lambda c: max(c[2] - c[0], c[3] - c[1]))
    ys, xs = np.nonzero(m[y0:y1 + 1, x0:x1 + 1])
    ys, xs = ys + y0, xs + x0
    sel = np.linspace(0, len(ys) - 1, min(len(ys), 1500)).astype(int)
    dy, dx = np.gradient(d)
    H, W = d.shape
    vals = []
    for k in sel:
        y, x = ys[k], xs[k]
        nrm = math.hypot(dy[y, x], dx[y, x])
        if nrm < 1e-6:
            continue
        yy, xx = int(round(y - dy[y, x] / nrm * step)), int(round(x - dx[y, x] / nrm * step))
        if 0 <= yy < H and 0 <= xx < W:
            vals.append(d[yy, xx])
    return float(np.median(vals)) if vals else None


def type_levels(html):
    """Sizes of type in a piece's HTML (font-size in px, comments left out), sizes within 1.25x of each other counted
    as one."""
    text = re.sub(r"<!--.*?-->|/\*.*?\*/", "", Path(html).read_text(), flags=re.S)
    sizes = sorted({float(v) for v in re.findall(r"font-size\s*:\s*([\d.]+)px", text)})
    levels, first = 0, None
    for v in sizes:
        if first is None or v >= 1.25 * first:
            levels, first = levels + 1, v
    return levels, sizes


def flag(name, v, table, out, kind="PROBLEM"):
    lo, hi = table[name][0], table[name][1]
    if v is None:
        return
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        rng = f"{'' if lo is None else lo} to {'' if hi is None else hi}".strip()
        what = table[name][2]
        fix = table[name][3] if len(table[name]) > 3 else ""
        out.append(f"{kind} {name} {v:.3f} (want {rng}): {what}" + (f". {fix}" if fix else ""))


def type_checks(raw, layers, log, ground, html=None):
    out, notes = [], []
    if html and Path(html).exists():
        lv, sizes = type_levels(html)
        notes.append(f"type: {lv} size levels in {Path(html).name} ({', '.join(f'{v:g}' for v in sizes)} px)")
        flag("type_levels", lv, RULES, out, "RULE")
    tpath = next(iter(sorted(Path(layers).glob("*-type.png"))), None) if layers else None
    lpath = next(iter(sorted(Path(layers).glob("*-light.png"))), None) if layers else None
    if log and Path(log).exists():
        t = Path(log).read_text()
        # the kit's line: "check: type: N sizes from Apx to Bpx (...; the smallest is X% of the canvas width as a font
        # size, and its cap height is Cpx = P%), ..."
        mm = re.search(r"check: type: \d+ sizes? from ([\d.]+)px to ([\d.]+)px.*?the smallest is ([\d.]+)% of the "
                       r"canvas width.*?cap height is [\d.]+px = ([\d.]+)%", t)
        if mm:
            canvas_w = float(mm.group(1)) / (float(mm.group(3)) / 100)
            small_cap = float(mm.group(4)) / 100
            big = float(mm.group(2)) / canvas_w
            notes.append(f"type: smallest cap {100 * small_cap:.2f}% W, largest size {100 * big:.1f}% W")
            for k, v in (("small_cap", small_cap), ("big_size", big)):
                flag(k, v, TYPE, out)
    if tpath is None:
        notes.append("no type layer: give every text element data-layer=\"type\" and render with --layers")
        return out, notes
    T = np.asarray(Image.open(tpath).convert("RGBA").resize(raw.size, LANCZOS))
    alpha = T[..., 3] > 128
    if not alpha.any():
        notes.append("the type layer is empty")
        return out, notes
    W, H = raw.size
    # blocks of type and their distance to the nearest edge
    near = box(alpha.astype(float), 41) > 0
    small = near[::3, ::3]
    far = []
    for x0, y0, x1, y1, n in runs_label(small):
        x0, y0, x1, y1 = 3 * x0 + 20, 3 * y0 + 20, 3 * x1 - 20, 3 * y1 - 20
        dist = min(x0, y0, W - 1 - x1, H - 1 - y1) / W
        far.append(dist)
    if far:
        worst = max(far)
        notes.append(f"type: {len(far)} blocks, the farthest from any edge sits {100 * worst:.1f}% W in")
        flag("type_edge_margin", worst, RULES, out, "RULE")
    # spread (round 1): rows of three or more small blocks strung across the sheet with wide gaps between them
    blocks = [(3 * x0, 3 * y0, 3 * x1, 3 * y1) for x0, y0, x1, y1, n in runs_label(small)]
    small_blocks = [b for b in blocks if (b[3] - b[1] - 40) < 0.06 * W]
    worst_row = 0
    for b in small_blocks:
        row = sorted((c for c in small_blocks if min(b[3], c[3]) - max(b[1], c[1]) > 0), key=lambda c: c[0])
        if len(row) < 3:
            continue
        gaps = [(row[i + 1][0] - row[i][2] + 40) / W for i in range(len(row) - 1)]
        span = (row[-1][2] - row[0][0] - 40) / W
        if span >= 0.6 and min(gaps) >= 0.05:
            worst_row = max(worst_row, len(row))
    notes.append(f"type: {worst_row or 'no'} small blocks strung across a row with wide gaps")
    flag("type_spread", worst_row, RULES, out, "RULE")
    # white or a hue of the light somewhere in the type (the title), not near-black and grey throughout
    solid = T[..., 3] > 200
    if solid.sum() > 50:
        tl2 = oklab(T[..., :3][solid])
        tone = float(((tl2[:, 0] >= 0.85) | (np.hypot(tl2[:, 1], tl2[:, 2]) >= 0.04)).mean())
        notes.append(f"type in white or a hue: {100 * tone:.0f}% of its pixels")
        flag("type_tone", tone, RULES, out, "RULE")
    # edge rise after the file history
    m = at_width(file_history(raw))
    gm = np.asarray(m, float) @ LUMA
    am = np.asarray(Image.fromarray(alpha.astype(np.uint8) * 255).resize(m.size, LANCZOS)) > 128
    ys, xs = np.nonzero(am)
    rises = []
    for x0, y0, x1, y1, n in runs_label(box(am.astype(float), 15)[::2, ::2] > 0):
        bx = (max(0, 2 * x0 - 4), max(0, 2 * y0 - 4), min(m.width, 2 * x1 + 6), min(m.height, 2 * y1 + 6))
        if bx[2] - bx[0] < 16 or bx[3] - bx[1] < 16:
            continue
        r = edge_rises(gm[bx[1]:bx[3], bx[0]:bx[2]])
        if len(r):
            rises.append(r)
    if rises:
        r = np.concatenate(rises)
        notes.append(f"type edge rise {np.median(r):.2f} px at 1080 after the file history ({len(r)} steps)")
        flag("edge", float(np.median(r)), TYPE, out)
    # halo and core, against the light layer
    if lpath is not None:
        Lr = np.asarray(Image.open(lpath).convert("RGBA").resize(raw.size, LANCZOS)).astype(float)
        a = Lr[..., 3:4] / 255.0
        bg = np.array(ground, float).reshape(1, 1, 3)
        notype = Lr[..., :3] * a + bg * (1 - a)
        labn = oklab(np.clip(notype, 0, 255))
        labr = oklab(np.asarray(raw))
        dil2 = box(alpha.astype(float), 5) > 0
        dil9 = box(alpha.astype(float), 19) > 0
        ring = dil9 & ~dil2
        if ring.sum() > 50:
            halo = float(np.abs(labr[..., 0] - labn[..., 0])[ring].mean())
            flag("halo", halo, TYPE, out)
            notes.append(f"type halo {halo:.4f} L in a ring 2 to 9 px out")
        gl = oklab(bg.reshape(1, 1, 3))[0, 0]
        inten = np.linalg.norm(labn - gl, axis=-1)
        inl = float((alpha & (inten >= 0.04)).sum() / alpha.sum())
        notes.append(f"type on the light (its fade or field): {100 * inl:.1f}% of its pixels")
        flag("type_in_light", inl, RULES, out, "RULE")
        core = inten >= np.percentile(inten, 97) * 0.97
        if inten.max() > 0.1:
            share = float((alpha & core).sum() / alpha.sum())
            flag("on_core", share, TYPE, out)
            notes.append(f"type on the light's core: {100 * share:.1f}% of its pixels")
        # the type's colour: neutral, or a hue the light carries
        inner = (box(alpha.astype(float), 3) > 0.999)
        if inner.sum() > 100:
            tl = oklab(T[..., :3][inner])
            med = np.median(tl, axis=0)
            tc = math.hypot(med[1], med[2])
            if tc > 0.04:
                th = math.degrees(math.atan2(med[2], med[1])) % 360
                Cn = np.hypot(labn[..., 1], labn[..., 2])
                hn = np.degrees(np.arctan2(labn[..., 2], labn[..., 1])) % 360
                dh = np.abs((hn - th + 180) % 360 - 180)
                share = float(((Cn > 0.05) & (dh < 25)).mean())
                if share < 0.005:
                    out.append(f"PROBLEM type colour oklch({med[0]:.2f} {tc:.3f} {th:.0f}) is a hue the light doesn't "
                               f"carry ({100 * share:.2f}% of the sheet within 25 degrees): type is white, grey, or one "
                               f"hue taken from the light")
                notes.append(f"type colour oklch({med[0]:.2f} {tc:.3f} {th:.0f})")
    return out, notes


def light_steep(layers, ground, size):
    """The light layer's longest steep edge (the type left out), or None without a light layer."""
    lpath = next(iter(sorted(Path(layers).glob("*-light.png"))), None) if layers else None
    if lpath is None:
        return None
    Lr = np.asarray(Image.open(lpath).convert("RGBA").resize(size, LANCZOS)).astype(float)
    a = Lr[..., 3:4] / 255.0
    bg = np.array(ground, float).reshape(1, 1, 3)
    lab = oklab(np.clip(Lr[..., :3] * a + bg * (1 - a), 0, 255))
    return steep_length(lab)


def light_spray(layers, ground, size, match):
    """The spray measure on the light layer alone (composited on the ground), with no edge mask: a dense spray
    reads as edges to any mask, and there is no type in this layer to keep out."""
    lpath = next(iter(sorted(Path(layers).glob("*-light.png"))), None) if layers else None
    if lpath is None:
        return None
    Lr = np.asarray(Image.open(lpath).convert("RGBA").resize(size, LANCZOS)).astype(float)
    a = Lr[..., 3:4] / 255.0
    bg = np.array(ground, float).reshape(1, 1, 3)
    im = Image.fromarray(np.uint8(np.clip(np.round(Lr[..., :3] * a + bg * (1 - a)), 0, 255)))
    im = at_width(file_history(im) if match else im)
    arr = np.asarray(im)
    lab = oklab(arr)
    g = arr.astype(float) @ LUMA
    labb = box(lab, 9)
    Lb, Cb = labb[..., 0], np.hypot(labb[..., 1], labb[..., 2])
    gy, gx = np.gradient(Lb)
    slope = np.hypot(gx, gy)
    res = g - box(g, 3)
    fade = (Cb > 0.02) & (Cb < 0.15) & (slope < 0.004)
    flat = (Cb < 0.02) & (slope < 0.002)
    if fade.sum() < 2000:
        return 0.0
    off = float((np.abs(res[fade]) >= 6).mean())
    off_g = float((np.abs(res[flat]) >= 6).mean()) if flat.sum() > 2000 else 0.0
    return 100 * max(0.0, off - off_g)


def sheet_flags(s, out):
    """The whole-sheet PROBLEM and RULE lines of one sheet() row."""
    for k in ("L_mean", "black", "white", "vignette", "grain_ground", "grain_light", "speck", "spray", "bands", "C_peak",
              "green", "light_w", "mass_x", "main", "steep", "hue_out", "body", "ground_noise", "edge_fall",
              "edge_even", "field_flat", "grain_even", "ygc", "pale_band"):
        flag(k, s.get(k), PROBLEMS, out)
    if s["ground_C"] < 0.03:
        if s["ground_L"] < 0.45:
            flag("ground_dark", s["ground_L"], PROBLEMS, out)
        else:
            flag("ground_pale", s["ground_L"], PROBLEMS, out)
    for k in ("green", "C_bright", "neon", "black", "white", "ground_C", "grain_ground", "screen", "main", "tint_out",
              "lit_below", "magenta_share"):
        flag(k, s.get(k), RULES, out, "RULE")


def report(path, layers=None, log=None, match=True):
    raw = load(path)
    im = file_history(raw) if match else raw
    s = sheet(im)
    # the ground colour of the raw render, for compositing the layers
    gc_raw = np.asarray(raw)[2:12, 2:12].reshape(-1, 3).mean(0)
    if layers:
        gp = next(iter(sorted(Path(layers).glob("*-ground.png"))), None)
        if gp is not None:
            ga = np.asarray(Image.open(gp).convert("RGBA"))
            opaque = ga[..., 3] > 250
            if opaque.any():
                gc_raw = ga[..., :3][opaque].reshape(-1, 3).mean(0)
    st = light_steep(layers, gc_raw, raw.size)
    notes = []
    if layers:
        lpath = next(iter(sorted(Path(layers).glob("*-light.png"))), None)
        if lpath is not None:
            Lr = np.asarray(Image.open(lpath).convert("RGBA").resize(raw.size, LANCZOS)).astype(float)
            a = Lr[..., 3:4] / 255.0
            comp = Image.fromarray(np.uint8(np.clip(np.round(Lr[..., :3] * a + np.array(gc_raw, float) * (1 - a)), 0, 255)))
            lab_l = oklab(np.asarray(at_width(file_history(comp) if match else comp)))
            gl = oklab(np.array(gc_raw, float).reshape(1, 1, 3))[0, 0]
            t = tint_out(lab_l, gl)
            if t is not None:
                notes.append(f"the light layer's trace past its steep edge: {t:.3f} at 24 px (the whole sheet's: "
                             f"{s['tint_out'] if s['tint_out'] is None else round(s['tint_out'], 3)})")
                s["tint_out"] = t
            ee = edge_even(lab_l, gl)
            if ee is not None:
                notes.append(f"the light layer along its longest steep edge: p90 over p10 {ee:.2f} (the whole sheet's: "
                             f"{s['edge_even'] if s['edge_even'] is None else round(s['edge_even'], 2)})")
                s["edge_even"] = ee
    sp = light_spray(layers, gc_raw, raw.size, match)
    if sp is not None:
        notes.append(f"the light layer alone: spray {sp:.2f} in its fades (no type to mask out, so no edge mask)")
        s["spray"] = max(s["spray"], sp)
    if st is not None:
        notes.append(f"the light layer's longest steep edge: {st:.2f} of the width (the whole sheet's: {s['steep']:.2f})")
        s["steep"] = st
    else:
        notes.append("no light layer: give the light's <img> data-layer=\"light\" and render with --layers")
    out = []
    sheet_flags(s, out)
    html = Path(path).resolve().parent.parent / (Path(path).stem + ".html")
    o3, n3 = type_checks(raw, layers, log, gc_raw, html)
    out += o3
    notes += n3
    print(f"{Path(path).name}: {raw.width} x {raw.height}" + (", measured after the blind set's file history" if match else ""))
    print(f"  grade: L mean {s['L_mean']:.2f}, darkest 1% {s['L_p1']:.2f}, median {s['L_p50']:.2f}, lightest 1% "
          f"{s['L_p99']:.2f}; ground L {s['ground_L']:.2f} C {s['ground_C']:.3f} on {100 * s['ground_share']:.0f}% of "
          f"the sheet; black {100 * s['black']:.2f}%, white {100 * s['white']:.2f}%")
    print(f"  light: {s['light_w']:.2f} of the width, weight at x {s['mass_x']:.2f} y {s['mass_y']:.2f}, {s['lights']} "
          f"part(s), the biggest {100 * s['main']:.0f}% of it; peak chroma {s['C_peak']:.3f}, neon {100 * s['neon']:.2f}%, "
          f"brightest 5% C {s['C_bright']:.3f}")
    fams = ", ".join(f"{n} {100 * s[n]:.1f}" for n, _, _ in FAMILIES if s[n] >= 0.005)
    print(f"  hues over C 0.05 (% of the sheet): {fams or 'none'}")
    yg = "none" if s["ygc"] is None else f"{100 * s['ygc']:.1f}%"
    mg = "none" if s["magenta_share"] is None else f"{100 * s['magenta_share']:.1f}%"
    pb = "" if s["pale_band"] is None else f"; the horizon's pale core fills {s['pale_band']:.3f} of the height edge to edge"
    print(f"  of the coloured pixels: yellow, green and cyan {yg}, magenta {mg}{pb}")
    gg = "none" if s["grain_ground"] is None else f"{s['grain_ground']:.2f}"
    gl = "none" if s["grain_light"] is None else f"{s['grain_light']:.2f}"
    print(f"  surface: grain on the ground {gg}, in the light {gl}; speck in the fades {s['speck']:.2f}, spray {s['spray']:.2f}; flat bands "
          f"{s['bands']:.3f}; screen {s['screen']:.0f}; vignette {s['vignette']:.3f}")
    gn = "none" if s["ground_noise"] is None else f"{s['ground_noise']:.2f}"
    ho = "none" if s["hue_out"] is None else f"{s['hue_out']:.2f}"
    print(f"  noise on the quiet ground {gn} (std); hue turns along the fade {ho}x as much as across it; sealed flat "
          f"body {100 * s['body']:.1f}% of the sheet")
    ef = "none" if s["edge_fall"] is None else f"{s['edge_fall']:.2f}"
    to = "none" if s["tint_out"] is None else f"{s['tint_out']:.3f}"
    print(f"  the light loses {ef} over the last 48 px at the top or bottom edge; its trace past the steep edge {to}")
    ge = "none" if s["grain_even"] is None else f"{s['grain_even']:.2f}"
    lb_ = {None: "no horizon across the sheet", 0.0: "a horizon lit above its edge",
           1.0: "a horizon lit below its edge"}[s["lit_below"]]
    print(f"  the noise changes {ge}x across the sheet's smooth patches; {lb_}")
    for n in notes:
        print("  " + n)
    for line in out:
        print(line)
    if not any(l.startswith("PROBLEM") for l in out):
        print("no PROBLEM" + ("" if not any(l.startswith("RULE") for l in out) else " (read the RULE lines)"))
    return out


def table(paths, match):
    cols = ["L_mean", "L_p1", "L_p50", "ground_L", "ground_C", "black", "white", "vignette", "grain_ground",
            "grain_light", "screen", "speck", "spray", "bands", "steep", "C_peak", "neon", "C_bright", "green", "light_w",
            "mass_x", "mass_y", "lights", "main", "ground_noise", "hue_out", "body", "edge_fall", "tint_out",
            "edge_even", "ground_share", "grain_even", "lit_below", "ygc", "magenta_share", "pale_band"]
    print("image".ljust(26) + " ".join(c[:7].rjust(7) for c in cols) + "  problems / rules")
    rows = []
    for p in paths:
        im = load(p)
        s = sheet(file_history(im) if match else im)
        rows.append(s)
        out = []
        sheet_flags(s, out)
        pr = [l.split()[1] for l in out if l.startswith("PROBLEM")]
        ru = [l.split()[1] for l in out if l.startswith("RULE")]
        cells = []
        for c in cols:
            v = s[c]
            cells.append("     - " if v is None else (f"{v:7.0f}" if c == "screen" else f"{v:7.3f}"))
        print(Path(p).name[:25].ljust(26) + " ".join(cells) + f"  P: {' '.join(pr) or '-'}  R: {' '.join(ru) or '-'}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", nargs="?")
    ap.add_argument("--layers")
    ap.add_argument("--render-log")
    ap.add_argument("--table", nargs="+")
    ap.add_argument("--no-match", action="store_true")
    a = ap.parse_args()
    if a.table:
        table(a.table, not a.no_match)
        return
    if not a.image:
        ap.error("give a rendered piece, or --table img...")
    out = report(a.image, a.layers, a.render_log, not a.no_match)
    sys.exit(1 if any(l.startswith("PROBLEM") for l in out) else 0)


if __name__ == "__main__":
    main()
