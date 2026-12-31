#!/usr/bin/env python3
"""Grainy gradient: measures a rendered piece the way the set was measured, and prints a PROBLEM line for every number
outside the set's range. Run it on the render before saving, and fix every PROBLEM.

    python3 -I check.py out/piece.png [--render-log work/render.txt]

--render-log is the kit's render output saved to a file (render . > work/render.txt 2>&1): its type line gives the
largest type over the smallest.
--table img... prints the raw numbers for several images (how the ranges below were set).

The ranges are the five originals' own, measured with this script, widened a little where the set is only five:
"""
import argparse
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LUMA = np.array([0.299, 0.587, 0.114])

# name: (low, high, what it is, what to do when outside)
RANGES = {
    "L_p1": (0.10, 0.50, "lightness of the darkest 1% (OKLab L, at 1080 px, so small type counts)",
             "the darkest 1% is the ink, a dark band or the dark ground: keep it between L 0.10 and 0.50; never #000"),
    "L_p50": (0.42, 0.86, "median lightness",
              "the sheet is mostly mid to light colour; a dark piece still lifts to a pale horizon or glow"),
    "C_light": (0.0, 0.055, "median chroma of the lightest 15%",
                "the palest part is a near-neutral paper, haze or horizon (C under 0.05), never a pastel wash of the field"),
    "C_peak": (0.165, 0.265, "peak chroma (99.5th percentile)",
               "one hot core near chroma 0.18 to 0.25: a screen-bright red or magenta, never a dull or neon one"),
    "hue_peak": (None, None, "hue of the most saturated 0.5%",
                 "the hottest colour is red-orange (h 22 to 42) or magenta (h 340 to 360)"),
    "L_core": (0.45, 0.66, "lightness of the most saturated 0.5%",
               "the hot core is saturated, not bright: L 0.47 to 0.64, below the pale colours round it; no white-hot "
               "centre, bloom or flare"),
    "ground": (0.14, 0.25, "share of the sheet that is calm ground (one near-neutral pale or dark colour, dE 0.03)",
               "a calm ground of paper or dark sits beside the field: 15 to 23% of the sheet (rule 5), the type's home"),
    "field": (0.45, 0.78, "share of the sheet that is colour (C over 0.06)",
              "the field is the picture: 47 to 76% of the sheet (rule 1)"),
    "black": (0.0, 0.01, "share at L under 0.08", "no pure black: the darkest ink is a tinted near-black"),
    "white": (0.0, 0.12, "share at L over 0.97", "paper is never pure white over more than a strip"),
    "grain_field": (1.5, 5.0, "grain sigma on the field at 1080 px wide",
                    "one faint monochrome grain over the field: field.py's grain sigma 3 to 5; heavier reads as a "
                    "filter at a phone's size (a critic caught it). Grain is measured only on the one full-size original "
                    "(6.8 here) and faintly on one other; the web copies lose it, so this range is a judgment. None at "
                    "all reads as a clean vector gradient"),
    "grain_ground": (0.5, 5.0, "grain sigma on the calm ground at 1080 px wide",
                     "the same grain runs on over the paper or dark ground; the type alone is clean"),
    "x_var": (0.010, 1.0, "how much the field changes across the width (median row spread of L, blurred)",
              "the light bends: bow the bands (bow 0.04 to 0.08) and light their sides (sides 0.06 to 0.14), or use "
              "a glow or a wide sun; never level bands the same at every x"),
    "C_dark": (0.0, 0.04, "chroma of the darkest 0.3% (the ink; run the check on the render with its type)",
               "type is plain and neutral: near-black with C under 0.03, never navy or another tint of the field"),
    "strong_hues": (0, 2, "hues at C 0.14 or more covering 2% of the sheet each (30-degree bins)",
                    "one core and at most one other strong hue; the rest soft companions"),
    "core_runs": (0, 1, "separate bands of the core's hue down the sheet",
                  "the core appears once: one band, one glow or one sun, never repeated lower down"),
    "grain_r": (-0.1, 0.45, "grain clumping (lag-1 r)",
                "a fine speck: per-pixel (field.py's size 0, r near 0) as the full-size original at its own size, "
                "never a mottle of 2 px or more"),
    "grain_mono": (0.80, 1.01, "how alike the grain is in R, G and B", "the grain is monochrome, never coloured noise"),
    "horizon_step": (-0.15, 0.15, "lightness step across a hard horizon (the light just under the line minus just above)",
                     "the light carries on under a horizon: the band below changes hue at nearly the same lightness "
                     "(the set steps 0.10 down, red into a deeper red) and falls away only toward the trim; never a drop "
                     "to near-black or a flat, unlit band under the line (a critic caught it)"),
    "type_ratio": (6.8, 23.5, "largest type over the smallest (font size)",
                   "one big title or numeral against small facts: the largest is 7 to 23 times the smallest"),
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
    p = np.pad(a, [(k // 2, k // 2), (k // 2, k // 2)] + [(0, 0)] * (a.ndim - 2), mode="edge")
    c = np.pad(p.cumsum(0).cumsum(1), [(1, 0), (1, 0)] + [(0, 0)] * (a.ndim - 2))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def lag1(a, m):
    rs = []
    for u, v, mm in ((a[:, :-1], a[:, 1:], m[:, :-1] & m[:, 1:]), (a[:-1], a[1:], m[:-1] & m[1:])):
        u, v = u[mm], v[mm]
        u, v = u - u.mean(), v - v.mean()
        d = math.sqrt((u * u).sum() * (v * v).sum())
        rs.append((u * v).sum() / d if d else math.nan)
    return float(np.mean(rs))


def horizon(im):
    """A hard edge across the field (a step of dE 0.12 or more within 1% H, most of the change over 4% H) and the
    lightness step across it: the light 1 to 5% H under the line (75th percentile, so type is ignored) minus the light
    above. Returns the largest step and its height, or (None, None) with no hard edge."""
    W, H = im.size
    lab = oklab(np.asarray(im.resize((300, round(300 * H / W)), Image.LANCZOS), float))
    h = lab.shape[0]
    row = np.median(lab[:, 45:255], axis=1)
    k = max(2, round(0.005 * h))
    best = (None, None)
    ys = range(max(4 * k, round(0.03 * h)), min(h - 4 * k, round(0.97 * h)))
    fast = np.array([np.linalg.norm(row[y + k] - row[y - k]) for y in ys])
    wide = np.array([np.linalg.norm(row[y + 4 * k] - row[y - 4 * k]) for y in ys])
    hard = (fast >= 0.12) & (fast >= 0.7 * wide)
    picked = []
    for i in np.argsort(-fast):
        if not hard[i]:
            continue
        y = list(ys)[i]
        if all(abs(y - q) > 0.04 * h for q in picked):
            picked.append(y)
    for y in picked:
        a0, a1 = max(0, y - round(0.05 * h)), y - round(0.01 * h)
        b0, b1 = y + round(0.01 * h), min(h, y + round(0.05 * h))
        step = float(np.percentile(lab[b0:b1, :, 0], 75) - np.percentile(lab[a0:a1, :, 0], 75))
        if best[0] is None or abs(step) > abs(best[0]):
            best = (step, y / h)
    return best


def trim_ink(path):
    """Display type that reaches an edge of the sheet. The field is never flat (grain and dither) and the type is, so
    per edge: the lines across it where flat colour 10 px or more deep starts within 6 px of the edge (a cut stem or a
    letter set to the trim; small type's 2 px stems never count), 20 lines or more passing (a mincho title cut by the
    foot trim makes 26 to 35). Returns the largest count over the four edges."""
    y = np.asarray(Image.open(path).convert("RGB"), float) @ LUMA
    m1, m2 = box(y, 3), box(y * y, 3)
    flat = (m2 - m1 * m1) < 0.12
    counts, depths = [], []
    for f in (flat, flat[:, ::-1], flat.T, flat.T[:, ::-1]):   # left, right, top, foot
        hit = np.zeros(f.shape[0], bool)
        start = np.full(f.shape[0], -1)
        for s0 in range(6, -1, -1):
            ok = f[:, s0:s0 + 10].all(axis=1)
            start[ok] = s0
            hit |= ok
        d = []
        for r in np.where(hit)[0]:
            row = f[r, start[r]:start[r] + 200]
            d.append(int(np.argmin(row)) if not row.all() else len(row))
        counts.append(int(hit.sum()))
        depths.append(float(np.median(d)) if d else 0.0)
    return counts, depths


def even_cut(counts, depths):
    """A display word cut the same at both side trims (a centred, mechanical bleed): both sides 20 lines or more,
    within 25% of each other in lines and in depth."""
    (nl, nr), (dl, dr) = counts[:2], depths[:2]
    return min(nl, nr) >= 20 and min(nl, nr) / max(nl, nr) >= 0.75 and min(dl, dr) / max(dl, dr, 1e-9) >= 0.75


def measure(path):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    # colour: at 540 px wide, smoothed so grain doesn't move the percentiles
    s = im.resize((540, round(540 * H / W)), Image.LANCZOS)
    lab = oklab(box(np.asarray(s, float), 3))
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    out = {"size": f"{W}x{H}"}
    out["L_p50"] = float(np.percentile(L, 50))
    out["C_light"] = float(np.median(C[L >= np.percentile(L, 85)]))
    out["C_peak"] = float(np.percentile(C, 99.5))
    top = C >= np.percentile(C, 99.5)
    hh = np.radians(hue[top])
    out["hue_peak"] = float(np.degrees(np.arctan2(np.sin(hh).mean(), np.cos(hh).mean())) % 360)
    out["L_core"] = float(np.median(L[top]))
    chrom = C >= 0.08
    if chrom.sum() > 50:
        hs = np.sort(hue[chrom])
        n = len(hs)
        k = int(0.9 * n)
        ext = np.r_[hs, hs + 360]
        out["hue_spread"] = float(min(ext[i + k - 1] - ext[i] for i in range(0, n, max(1, n // 720))))
    else:
        out["hue_spread"] = 0.0
    # the calm ground: the commonest near-neutral pale or dark colour, and every pixel within dE 0.03 of it
    lab5 = oklab(box(np.asarray(s, float), 5))
    L5, C5 = lab5[..., 0], np.hypot(lab5[..., 1], lab5[..., 2])
    cand = (C5 < 0.05) & ((L5 > 0.74) | (L5 < 0.26))
    if cand.sum() > 100:
        bins = np.round(L5[cand] / 0.01).astype(int)
        peak = np.bincount(bins).argmax()
        g0 = np.median(lab5[cand][bins == peak], axis=0)
        out["ground"] = float((np.linalg.norm(lab5 - g0, axis=-1) < 0.03).mean())
        out["ground_L"] = float(g0[0])
    else:
        out["ground"], out["ground_L"] = 0.0, None
    out["field"] = float((C >= 0.06).mean())
    # the light bends: heavily blurred, the spread of L along each row of colour
    labb = oklab(box(np.asarray(s, float), 31))
    Lb, Cb = labb[..., 0], np.hypot(labb[..., 1], labb[..., 2])
    crow = Cb.mean(axis=1) >= 0.06
    out["x_var"] = float(np.median(Lb[crow].std(axis=1))) if crow.any() else 0.0
    strong = C >= 0.14
    # 30-degree bins centred on the core's own hue, so the core's range (h 28 to 34) is never split in two
    shift = out["hue_peak"] - 15
    bins = (((hue[strong] - shift) % 360) // 30).astype(int)
    out["strong_hues"] = int((np.bincount(bins, minlength=12) / C.size >= 0.02).sum())
    dcore = np.abs((hue - out["hue_peak"] + 180) % 360 - 180)
    corerow = ((dcore <= 15) & (C >= 0.15)).mean(axis=1) >= 0.3
    runs = np.diff(np.r_[0, corerow.astype(int), 0])
    merged = []
    for st, en in zip(np.where(runs == 1)[0], np.where(runs == -1)[0]):
        if merged and st - merged[-1][1] < 0.08 * len(corerow):
            merged[-1][1] = en
        else:
            merged.append([st, en])
    out["core_runs"] = len(merged)
    out["horizon_step"], out["horizon_y"] = horizon(im)
    out["black"] = float((L < 0.08).mean())
    out["white"] = float((L > 0.97).mean())
    # grain: at 1080 px wide (the render's width), on still 32 px blocks, apart for the field and the calm ground
    g = im.resize((1080, round(1080 * H / W)), Image.LANCZOS) if W != 1080 else im
    a = np.asarray(g, float)
    # the ink: the darkest 0.3% at 1080 px, where small type keeps its full darkness (at 540 px it blurs into the field
    # and a dark glow reads as the ink)
    labf = oklab(a)
    Lf = labf[..., 0]
    out["C_dark"] = float(np.median(np.hypot(labf[..., 1], labf[..., 2])[Lf <= np.percentile(Lf, 0.3)]))
    out["L_p1"] = float(np.percentile(Lf, 1))
    y = a @ LUMA
    s9 = box(y, 9)
    res = y - box(y, 3)
    B = 32
    nby, nbx = y.shape[0] // B, y.shape[1] // B
    blocks = s9[:nby * B, :nbx * B].reshape(nby, B, nbx, B)
    still = blocks.std(axis=(1, 3)) < 2.0
    labg = oklab(a[:nby * B, :nbx * B].reshape(nby, B, nbx, B, 3).mean(axis=(1, 3)))
    Lb, Cb = labg[..., 0], np.hypot(labg[..., 1], labg[..., 2])
    calm_b = still & (Cb < 0.05) & ((Lb > 0.74) | (Lb < 0.26))
    field_b = still & (Cb >= 0.06)
    dark_b = still & (Cb < 0.05) & (Lb < 0.26)
    for name, mask_b in (("grain_field", field_b), ("grain_ground", calm_b), ("grain_dark", dark_b)):
        if mask_b.sum() >= 4:
            m = np.zeros(y.shape, bool)
            m[:nby * B, :nbx * B] = np.kron(mask_b, np.ones((B, B), bool))
            out[name] = float(res[m].std())
        else:
            out[name] = None
    allm = np.zeros(y.shape, bool)
    allm[:nby * B, :nbx * B] = np.kron(still, np.ones((B, B), bool))
    if allm.sum() > 1000:
        out["grain_r"] = lag1(y - s9, allm)
        rr = [a[..., i] - box(a[..., i], 3) for i in range(3)]
        cs = [np.corrcoef(rr[i][allm], rr[j][allm])[0, 1] for i, j in ((0, 1), (1, 2), (0, 2))]
        out["grain_mono"] = float(np.nanmean(cs))
    else:
        out["grain_r"] = out["grain_mono"] = None
    return out


def hue_ok(h):
    return 22 <= h <= 42 or h >= 340


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--render-log")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    if a.table:
        keys = ["L_p1", "L_p50", "C_light", "C_peak", "hue_peak", "L_core", "hue_spread", "ground", "ground_L", "field",
                "x_var", "C_dark", "strong_hues", "core_runs", "horizon_step", "horizon_y", "black", "white",
                "grain_field", "grain_ground", "grain_r", "grain_mono"]
        print("image".ljust(40) + " ".join(k[:11].rjust(11) for k in keys))
        for p in a.images:
            m = measure(p)
            print(Path(p).name[:39].ljust(40) + " ".join(("–" if m[k] is None else f"{m[k]:.3f}").rjust(11) for k in keys))
        return
    path = a.images[0]
    m = measure(path)
    if a.render_log:
        t = Path(a.render_log).read_text(errors="replace")
        r = re.search(r"largest is ([\d.]+)x the smallest", t)
        m["type_ratio"] = float(r.group(1)) if r else None
    problems = []
    print(f"check {Path(path).name} ({m['size']})")
    for k, (lo, hi, what, fix) in RANGES.items():
        v = m.get(k)
        if k == "type_ratio" and not a.render_log:
            continue
        if v is None:
            if k == "horizon_step":
                print(f"  {what}: no hard edge (a step of dE 0.12 within 1% H), so nothing to flag: a horizon here "
                      "steps softly")
                continue
            print(f"  {what}: not measurable here")
            if k == "grain_field":
                problems.append(f"PROBLEM no still patch of field to measure the grain on: is the grain there?")
            continue
        if k == "hue_peak":
            ok = hue_ok(v)
            print(f"  {what}: h {v:.0f}" + ("" if ok else "   <- outside the set"))
            if not ok:
                problems.append(f"PROBLEM {what} is h {v:.0f}: {fix}")
            continue
        ok = lo <= v <= hi
        print(f"  {what}: {v:.3f}  (set {lo:g} to {hi:g})" + ("" if ok else "   <- outside the set"))
        if not ok:
            problems.append(f"PROBLEM {what} is {v:.3f}, the set's range is {lo:g} to {hi:g}: {fix}")
    if (m.get("grain_dark") or 0) > 1.5:
        print(f"  grain on the dark ground: {m['grain_dark']:.3f}   <- outside the set")
        problems.append(f"PROBLEM grain on the dark ground is {m['grain_dark']:.3f}, over 1.5: the designer's black "
                        "is nearly clean; field.py thins its grain on near-black, so don't paint the dark ground "
                        "lighter than L 0.2, and don't add grain of your own")
    v = m["L_p50"]
    if 0.62 < v < 0.73:
        print(f"  value: median L {v:.3f} is between dark and bright   <- outside the set")
        problems.append(f"PROBLEM median lightness {v:.3f} is between dark and bright: the set is dark (0.48 to 0.62) "
                        "or bright (0.73 to 0.86), never between. Darken the field, or give the pale ground and the "
                        "light more of the sheet")
    if a.render_log:
        counts, depths = trim_ink(path)
        n = max(counts)
        print(f"  display type reaching a trim: {n} lines of thick ink start within 6 px of an edge (set: the display "
              f"element runs to or off a trim in 4 of 5)" + ("" if n >= 20 else "   <- outside the set"))
        if n < 20:
            problems.append("PROBLEM no display type reaches a trim: run the display element off one or both trims, or "
                            "set it trim to trim with its ink within 5 px of both side edges (measure it with the kit's "
                            "look). Never a title whole between margins: a critic caught it in two rounds")
        if even_cut(counts, depths):
            print(f"  the display is cut the same at both side trims ({counts[0]} and {counts[1]} lines, {depths[0]:.0f} "
                  f"and {depths[1]:.0f} px deep)   <- outside the set")
            problems.append("PROBLEM the display element is cut the same at both side trims, centred: a critic read it "
                            "as a mechanical bleed. Cut it unevenly, one end deeper than the other, or run it off one "
                            "trim only")
    if m.get("horizon_y") is not None:
        print(f"  (the hard horizon measured above sits at {m['horizon_y']:.3f} H)")
    print(f"  hue spread of the colour (90% of C over 0.08, information only): {m['hue_spread']:.0f} degrees")
    for p in problems:
        print(p)
    print(f"{len(problems)} problem{'s' * (len(problems) != 1)}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
