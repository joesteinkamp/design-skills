"""Measure a motion blur sports poster with the numbers the four originals were tagged with, and print a PROBLEM line
for every number outside the set's range.

    python3 -I check.py <piece.png>             a rendered piece (out/piece.png): the grade, the grain, the blur,
                                                the type and the layout
    python3 -I check.py <graded.png> --photo    the finished photograph alone, before any type: the grade, the grain
                                                and the blur
    python3 -I check.py <piece.png> --column left|right   a COLUMN piece: also the photograph behind its column
    add --sheet WxH (its <print-canvas> w x h in CSS px) for a sheet other than the template's canvas, and
    --json <file> to save every number.

Every piece is first resized to 1781 px wide, the originals' width, so grain and edges are measured at their scale.
On a piece, the white type (lightness 0.92 and up, near neutral) and a ring round it are left out of the photograph's numbers.
Fix every PROBLEM before you save. A WARN is a number at the edge of the set's range: look at what it names.
Needs Python 3 with Pillow and NumPy, nothing else.
"""
import argparse, json, math, sys
import numpy as np
from PIL import Image

W = 1781   # the originals' width
ASPECT = (0.858, 0.882)   # the test sheet: 1781 x 2048, 0.870

# The set's ranges, measured on the four originals (sports-micrographics-pictures.md, "The grade's numbers"), each a
# little wider than the set's own span.
R = {
    "L_p1": (0.10, 0.225),         # set 0.108-0.204 (0.108 is the form on a 50% scrim): lifted blacks, never crushed
    "L_p50": (0.20, 0.45),         # set 0.232-0.418
    "L_top": (0.50, 0.955),        # the photograph's lightest 0.1%, set 0.566-0.947: only a glint's core clips
    "near_black": 0.006,           # share under L 0.10, set 0.000-0.004
    "deep_C": 0.026,               # chroma of the darkest 2%, set 0.003-0.021: the deepest shadow near neutral
    "C_p95": (0.035, 0.150),       # set 0.051-0.144: one colour world, low chroma
    "C_top": 0.175,                # the most saturated 0.1%, set 0.071-0.162: nothing neon
    "C_gt15": 0.03,                # share above C 0.15, set 0.000-0.004
    "hue_sd": 68,                  # circular SD of hue over chromatic pixels, set 6-63: one world (or one warm-cool split)
    "white_C": 0.05,               # near-whites (L 0.72 and up, C under 0.07): their mean lean, set 0.007-0.045
}


def oklab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, a, b


def boxsum(mask, r):
    """Sum of mask over a (2r+1) square round each pixel, by an integral image."""
    m = np.pad(mask.astype(np.int32), r + 1)
    ii = m.cumsum(0).cumsum(1)
    h, w = mask.shape
    k = 2 * r + 1
    return ii[k:k + h, k:k + w] - ii[0:h, k:k + w] - ii[k:k + h, 0:w] + ii[0:h, 0:w]


def boxmean(x, r):
    p = np.pad(x.astype(np.float64), r + 1, mode="edge")
    ii = p.cumsum(0).cumsum(1)
    h, w = x.shape
    k = 2 * r + 1
    s = ii[k:k + h, k:k + w] - ii[0:h, k:k + w] - ii[k:k + h, 0:w] + ii[0:h, 0:w]
    return s / (k * k)


def hue_stats(a, b, wgt):
    if wgt.sum() <= 0:
        return None, None
    h = np.arctan2(b, a)
    S, Cc = (wgt * np.sin(h)).sum() / wgt.sum(), (wgt * np.cos(h)).sum() / wgt.sum()
    Rl = max(1e-9, math.hypot(S, Cc))
    mean = math.degrees(math.atan2(S, Cc)) % 360
    sd = math.degrees(math.sqrt(max(0.0, -2 * math.log(min(1.0, Rl)))))
    return round(mean), round(sd)


def type_edge(path):
    """How soft the white type's edges are where they meet the dark: the median 10-90% width in px at 1080 wide.
    The set's: 1.7-2.7 (it was printed into the photograph); a fresh render's: about 1.6."""
    im = Image.open(path).convert("RGB")
    im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    L = oklab(np.asarray(im).astype(np.float64))[0]
    lo = L.copy()
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            lo = np.minimum(lo, np.roll(np.roll(L, dy, 0), dx, 1))
    typ = (L >= 0.93) & (lo <= 0.55)
    widths = []
    for A, T in ((L, typ), (L.T, typ.T)):
        ys, xs = np.nonzero(T[:, :-12] & ~T[:, 1:-11])
        for y, x in zip(ys[::3], xs[::3]):
            seg = A[y, x:x + 12]
            top, bot = seg[0], seg.min()
            if top - bot < 0.4:
                continue
            def cross(level):
                j = int(np.argmax(seg < level))
                return (j - 1) + (seg[j - 1] - level) / max(seg[j - 1] - seg[j], 1e-9) if j > 0 else 0.0
            w = cross(bot + 0.1 * (top - bot)) - cross(bot + 0.9 * (top - bot))
            if w > 0:
                widths.append(w)
    return round(float(np.median(widths)), 2) if len(widths) > 100 else None


def measure(path, photo_only=False, column=None):
    im = Image.open(path).convert("RGB")
    w0, h0 = im.size
    aspect = w0 / h0
    im = im.resize((W, round(W / aspect)), Image.LANCZOS)
    rgb = np.asarray(im).astype(np.float64)
    L, A, B = oklab(rgb)
    C = np.hypot(A, B)
    H, Wd = L.shape
    out = {"file": str(path), "size": [w0, h0], "aspect": round(aspect, 3)}

    if photo_only:
        typ = np.zeros_like(L, bool)
        ring = typ
    else:
        typ = (L >= 0.92) & (C < 0.035)          # white type, also once film.py finish has softened it
        ring = boxsum(typ, 5) > 0                 # the type and 5 px round it
    ph = ~ring
    Lp, Ap, Bp, Cp = L[ph], A[ph], B[ph], C[ph]
    out["photo_share"] = round(float(ph.mean()), 3)
    if not photo_only:   # a FORM sheet: the border much lighter than the inside reads as a 50% scrim
        bw = int(0.05 * Wd)
        border = np.concatenate([L[:, :bw].ravel(), L[:, -bw:].ravel()])
        inner = L[int(0.2 * H):int(0.8 * H), int(0.2 * Wd):int(0.8 * Wd)][~ring[int(0.2 * H):int(0.8 * H), int(0.2 * Wd):int(0.8 * Wd)]]
        out["scrim_guess"] = bool(np.median(inner) < 0.62 * np.median(border))

    # the grade
    q = lambda x, p: float(np.percentile(x, p))
    g = {}
    g["L_p1"], g["L_p5"], g["L_p50"], g["L_p95"], g["L_top"] = (round(q(Lp, p), 3) for p in (1, 5, 50, 95, 99.9))
    g["near_black"] = round(float((Lp < 0.10).mean()), 4)
    d = Lp <= q(Lp, 2)
    g["deep_C"] = round(float(np.hypot(Ap[d].mean(), Bp[d].mean())), 3)
    g["deep_C_pixel"] = round(float(Cp[d].mean()), 3)
    g["C_mean"], g["C_p95"], g["C_top"] = round(float(Cp.mean()), 3), round(q(Cp, 95), 3), round(q(Cp, 99.9), 3)
    g["C_gt10"], g["C_gt15"] = round(float((Cp > 0.10).mean()), 3), round(float((Cp > 0.15).mean()), 4)
    chroma = Cp > 0.02
    g["hue_mean"], g["hue_sd"] = hue_stats(Ap[chroma], Bp[chroma], Cp[chroma])
    li = Lp >= q(Lp, 85)
    g["lights15_C"] = round(float(Cp[li].mean()), 3)
    g["lights15_hue"] = hue_stats(Ap[li], Bp[li], Cp[li])[0]
    t3 = Lp >= q(Lp, 97)
    g["top3_L"], g["top3_C"] = round(float(Lp[t3].mean()), 3), round(float(np.hypot(Ap[t3].mean(), Bp[t3].mean())), 3)
    g["top3_hue"] = round(math.degrees(math.atan2(Bp[t3].mean(), Ap[t3].mean())) % 360)
    wh = (Lp >= 0.72) & (Cp < 0.07)
    g["whites_share"] = round(float(wh.mean()), 4)
    if wh.sum() > 200:
        g["whites_C"] = round(float(np.hypot(Ap[wh].mean(), Bp[wh].mean())), 3)
        g["whites_hue"] = round(math.degrees(math.atan2(Bp[wh].mean(), Ap[wh].mean())) % 360)
    gl = (Lp >= 0.55) & (Cp > 0.035)
    hh = np.degrees(np.arctan2(Bp, Ap)) % 360
    g["green_lights"] = round(float((gl & (hh > 110) & (hh < 160)).mean()), 4)
    out["grade"] = g

    # the grain: high-pass residual of 8-bit luma on calm patches, by tone
    Y = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    res = (Y - boxmean(Y, 1)) / 0.943
    calm = (np.abs(boxmean(Y, 4) - boxmean(Y, 1)) < 2.5) & ph
    gr = {}
    for name, lo, hi in (("darks", 0.0, 0.22), ("mids", 0.30, 0.65), ("lights", 0.70, 0.95)):
        m = calm & (L >= lo) & (L < hi)
        gr[name] = round(float(res[m].std()), 2) if m.sum() > 2000 else None
    out["grain"] = gr

    # the blur: edges after a 7 px box at 1781 wide, where grain averages out and a sharp edge still stands
    Lb = boxmean(L, 3)
    gx = np.abs(Lb[1:-1, 2:] - Lb[1:-1, :-2]) / 2
    gy = np.abs(Lb[2:, 1:-1] - Lb[:-2, 1:-1]) / 2
    far = ~(boxsum(typ, 8) > 0)[1:-1, 1:-1] if not photo_only else np.ones_like(gx, bool)
    gm = np.hypot(gx, gy)[far]
    out["blur"] = {"sharp_share": round(float((gm > 0.05).mean()), 4), "edge_p999": round(float(np.percentile(gm, 99.9)), 4)}

    if not photo_only:
        t = {}
        t["white_share"] = round(float(typ.mean()), 4)
        cols, rows = typ.sum(0), typ.sum(1)
        def first(v):
            idx = np.nonzero(v >= 3)[0]
            return int(idx[0]) if len(idx) else None
        mg = {"left": first(cols), "right": first(cols[::-1]), "top": first(rows), "bottom": first(rows[::-1])}
        t["margins_W"] = {k: (round(v / Wd, 3) if v is not None else None) for k, v in mg.items()}
        # vertical runs of white: the letters' stems give their cap heights
        runs = []
        tt = typ.T.astype(np.int8)
        dif = np.diff(np.pad(tt, ((0, 0), (1, 1))), axis=1)
        for x in range(Wd):
            st, en = np.nonzero(dif[x] == 1)[0], np.nonzero(dif[x] == -1)[0]
            runs.extend((en - st).tolist())
        runs = np.array([r for r in runs if r >= 10])
        if len(runs):
            hist = np.bincount(runs, minlength=60)
            sm_hist = np.convolve(hist, np.ones(3) / 3, "same")
            t["cap_common_W"] = round(float(np.argmax(sm_hist[10:40]) + 10) / Wd, 4)
            t["tallest_W"] = round(float(np.percentile(runs, 99.95)) / Wd, 3)
        core = boxsum(typ, 1) == 9
        if core.sum() > 50:
            t["type_core_L"], t["type_core_sd"] = round(float(L[core].mean()), 3), round(float(L[core].std()), 3)
        big = boxsum(typ, 2) == 25                # inside strokes 5 px and wider: a numeral, a series code
        if big.sum() > 20000:                     # (the set's numerals: L 0.996-1.0, speckle 0.000-0.002)
            t["big_core_L"] = round(float(L[big].mean()), 4)
            t["big_core_speckle"] = round(float((L - boxmean(L, 1))[big].std()), 4)
        cover = boxsum(typ, int(0.012 * Wd)) > 0
        t["bare_share"] = round(float(1 - cover.mean()), 3)
        t["edge_px"] = type_edge(path)
        out["type"] = t
    if column and not photo_only:             # the photograph right behind a COLUMN's lines of type
        x0, x1 = (0.08, 0.31) if column == "left" else (0.69, 0.92)
        sl = (slice(int(0.04 * H), int(0.96 * H)), slice(int(x0 * Wd), int(x1 * Wd)))
        tl = (L >= 0.80) & (C < 0.06)             # the type, soft edges too
        rg = (boxsum(tl, 3) > 0)[sl]
        rows = rg.any(1)
        gt = L[sl][rows][~rg[rows]]
        if gt.size > 5000:
            out["column"] = {"side": column, "median": round(float(np.median(gt)), 3),
                             "p90": round(float(np.percentile(gt, 90)), 3), "light_share": round(float((gt > 0.6).mean()), 3)}
    return out


def problems(o, photo_only=False, sheet=None):
    P, Wn = [], []
    g, gr, bl = o["grade"], o["grain"], o["blur"]
    if sheet:                                     # another sheet: its own shape, within the same 1.4%
        sw, sh = (float(v) for v in sheet.lower().split("x"))
        lo_a, hi_a = sw / sh * 0.986, sw / sh * 1.014
        if not photo_only and not (lo_a <= o["aspect"] <= hi_a):
            P.append(f"the sheet is {o['aspect']} wide to its height; --sheet {sheet} is {sw / sh:.3f}")
    elif not photo_only and not (ASPECT[0] <= o["aspect"] <= ASPECT[1]):
        P.append(f"the sheet is {o['aspect']} wide to its height; the test sheet is 0.870 (1080 x 1242 CSS px). On "
                 "another sheet, give its <print-canvas> w x h as --sheet")
    lo, hi = R["L_p1"]
    if g["L_p1"] < lo:
        P.append(f"blacks crushed: darkest 1% at L {g['L_p1']}, the set's at 0.108-0.204. Lift the floor (film.py grade --floor)")
    if g["L_p1"] > hi:
        P.append(f"blacks washed out: darkest 1% at L {g['L_p1']}, the set's at 0.108-0.204. Lower the floor")
    if g["near_black"] > R["near_black"]:
        P.append(f"{g['near_black']:.1%} of the photograph is near-black (L under 0.10); the set has at most 0.4%")
    lo, hi = R["L_p50"]
    if not lo <= g["L_p50"] <= hi:
        P.append(f"median lightness {g['L_p50']}, the set's 0.232-0.418: the picture is too {'dark' if g['L_p50'] < lo else 'light'}")
    lo, hi = R["L_top"]
    if g["L_top"] > hi:
        P.append(f"the photograph's highlights clip: lightest 0.1% at L {g['L_top']}; the set's lightest real tone sits at 0.57-0.93. Lower --top")
    if g["L_top"] < lo:
        Wn.append(f"no light in the photograph: lightest 0.1% at L {g['L_top']} (the set's darkest piece reaches 0.57)")
    if g["deep_C"] > R["deep_C"]:
        P.append(f"the deepest shadows carry colour (C {g['deep_C']} at hue {g['hue_mean']}); the set's darkest 2% sit at C 0.003-0.021 (PROBLEM over 0.026). Neutralise them (film.py grade --shadow, lower)")
    lo, hi = R["C_p95"]
    if g["C_p95"] > hi:
        P.append(f"too saturated: C p95 {g['C_p95']}, the set's 0.051-0.144. Lower --sat or --cap")
    if g["C_p95"] < lo:
        Wn.append(f"almost no colour: C p95 {g['C_p95']} (the set's least coloured piece is 0.051): one colour world must still show")
    if g["C_top"] > R["C_top"] or g["C_gt15"] > R["C_gt15"]:
        P.append(f"neon: the most saturated 0.1% at C {g['C_top']}, {g['C_gt15']:.1%} above C 0.15; the set tops out at 0.162 (PROBLEM over 0.175) with at most 0.4% above 0.15")
    if g["hue_sd"] is not None and g["hue_sd"] > R["hue_sd"]:
        P.append(f"more than one colour world: hue spread {g['hue_sd']} degrees, the set's 6-63. A warm-against-cool split needs one side about four times the other (the set's: 40% warm to 9% teal); grade the smaller side quieter")
    if g.get("whites_C") is not None and g["whites_share"] > 0.002:
        wc, wh = g["whites_C"], g["whites_hue"]
        hm = g.get("hue_mean")
        world_lit = hm is not None and min(abs(wh - hm), 360 - abs(wh - hm)) <= 30
        if wc > R["white_C"] and not world_lit:
            P.append(f"the whites are dyed: near-white pixels lean C {wc} at hue {wh}, off the world's hue {hm}. White kit stays neutral (C under 0.02) or cream (hue 80-100, C under 0.04)")
        elif wc > R["white_C"]:
            Wn.append(f"the lightest tones lean C {wc} at the world's own hue {wh}: right for a ground, foam or a monotone lit in the world's colour; white kit stays neutral or cream. Look at the kit")
        elif wc > 0.02 and not (75 <= wh <= 105):
            Wn.append(f"the lightest tones lean hue {wh} at C {wc}: fine for a ground lit in the world's colour (the sage original's mint ground), never on white kit, which stays neutral (C under 0.02) or warm cream (hue 80-100). Look at the kit")
    if g["green_lights"] > 0.01:
        Wn.append(f"{g['green_lights']:.1%} of the photograph is light and green (hue 110-160): only a ground lit in a green world may be; skin and white kit never")
    m = gr.get("mids")
    if m is not None and m < 1.3:
        Wn.append(f"grain thinner than the set's: sigma {m} in the mid-tones, the set's 1.7-4.2: grade with --grain 6-8")
    if m is not None and m > 8.0:
        P.append(f"grain too heavy: sigma {m} in the mid-tones, the set's 1.7-4.2 (7.0 at most on one highlight)")
    if m is not None and gr.get("darks") is not None and m > 1.6 and gr["darks"] > 0.3 * m:
        P.append(f"grain in the shadows: sigma {gr['darks']} in the darks against {m} in the mids; the set's darks carry 0.14-0.25 of the mids' grain (0.43-0.80). film.py grade thins it there; a source frame's own noise needs a cleaner frame. Under FORM's scrim the photograph's mids become the sheet's darks: a darker ground, or a lower --grain")
    if m is not None and gr.get("lights") is not None and gr["lights"] > 2.2 and gr["lights"] > 0.75 * m:
        Wn.append(f"grain in the lights: sigma {gr['lights']} against {m} in the mids; the set's lights carry 1.5-2.0")
    if bl.get("edge_p999") is not None and bl["edge_p999"] < 0.027:
        Wn.append(f"the photograph may be a haze: edge p99.9 {bl['edge_p999']}, the set's 0.029-0.073. The set's smear streaks: long ribbons along the travel, never an even softness (look at it)")
    if bl["sharp_share"] > 0.009:
        P.append(f"the photograph is too sharp: crisp edges on {bl['sharp_share']:.2%} of it, the set's 0.00-0.65% (our old sharp athletes 1.1-1.4%). The slow shutter smears the athlete too: only a head, a cap or a collar stays firm (film.py smear)")
    elif bl["sharp_share"] > 0.007:
        Wn.append(f"crisp edges on {bl['sharp_share']:.2%} of the photograph (the set's at most 0.65%): only a head, a cap or a collar stays firm")
    c = o.get("column")
    if c and (c["light_share"] > 0.05 or c["p90"] > 0.52):
        P.append(f"the column sits on light: behind its lines {c['light_share']:.0%} of the photograph is lighter than L 0.6 (p90 {c['p90']}, median {c['median']}); the set's column sits on the sheet's darkest band (median 0.34, p90 0.455, 1.5% lighter than 0.6). Frame the photograph so the bright streaks fall behind the athlete (film.py fit --focus), or mirror the layout")
    elif c and c["median"] > 0.42:
        Wn.append(f"the column's ground reads median L {c['median']}; the set's 0.34. Look at its smallest lines")
    t = o.get("type")
    if t:
        for side, v in t["margins_W"].items():
            if v is None:
                P.append(f"no white mark reaches the {side} side: in the set, marks sit on all four margins")
            elif v < 0.028:
                P.append(f"type {v:.1%} of the width from the {side} edge; the set's margins are 3.3-5.7% (7-10% for a form on a scrim)")
            elif v > 0.13:
                P.append(f"the {side} side is empty to {v:.1%} of the width; in the set, a mark sits on every margin (3.3-10%)")
        if t.get("type_core_L") is not None and t["type_core_L"] < 0.965:
            P.append(f"the type isn't white: its cores read L {t['type_core_L']}; the set's type is #FFFFFF")
        if t.get("big_core_L") is not None and (t["big_core_L"] < 0.99 or t["big_core_speckle"] > 0.006):
            P.append(f"the big type is speckled or off-white inside: core L {t['big_core_L']}, speckle {t['big_core_speckle']}; the set's numerals and codes are flat #FFFFFF inside (L 0.996-1.0, speckle under 0.002). Finish with this film.py, which keeps the cores as set")
        if t.get("type_core_sd") is not None and t["type_core_sd"] > 0.03:
            P.append(f"the type carries texture (core SD {t['type_core_sd']}): the set's small type carries only a fine grain (SD 0.010-0.023) and its big type none, never a tooth or a distress")
        if t.get("edge_px") is not None and t["edge_px"] < 1.7:
            P.append(f"the type is rendered crisper than the set's: edges {t['edge_px']} px at 1080 wide, the set's 1.7-2.7, printed into the photograph. Run film.py finish on out/piece.png")
        elif t.get("edge_px") is not None and t["edge_px"] > 3.0:
            P.append(f"the type is mushy: edges {t['edge_px']} px at 1080 wide, the set's 1.7-2.7. Finish with a larger --soften (0.6-0.7)")
        if t.get("cap_common_W") is not None and not 0.006 <= t["cap_common_W"] <= 0.016:
            Wn.append(f"the commonest letter reads {t['cap_common_W']:.2%} of the width (read on the finished sheet, about 0.85 of the set cap); the set's read 0.7-1.1%")
        if t.get("tallest_W", 0) > 0.30:
            P.append(f"the tallest letter is {t['tallest_W']:.0%} of the width; the set's biggest numeral has a cap of 26%")
        if t["white_share"] > 0.09:
            P.append(f"white covers {t['white_share']:.1%} of the sheet; the set's type covers at most 5.4%")
        if t["white_share"] > 0.003 and not 0.74 <= t["bare_share"] <= 0.91:
            Wn.append(f"{t['bare_share']:.0%} of the sheet is bare photograph; the originals leave 77-88% (a form on a scrim counts its border)")
    return P, Wn


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--photo", action="store_true", help="the photograph alone, before any type")
    ap.add_argument("--column", choices=["left", "right"], help="a COLUMN piece: the side its column of type sits on")
    ap.add_argument("--sheet", help="the <print-canvas>'s w x h in CSS px, as 1214x2048 (default: the template's canvas)")
    ap.add_argument("--json")
    a = ap.parse_args()
    o = measure(a.image, a.photo, a.column)
    g, gr, bl = o["grade"], o["grain"], o["blur"]
    print(f"{o['file']}: {o['size'][0]} x {o['size'][1]} ({o['aspect']}), measured at {W} wide")
    if o.get("scrim_guess"):
        print("note: the middle reads much darker than the border, as under a scrim: the grade below mixes both; run --photo on pic/graded.png too")
    print(f"grade: darkest 1% L {g['L_p1']} (set 0.108-0.204) | median L {g['L_p50']} (0.232-0.418) | lightest 0.1% L {g['L_top']} (0.57-0.95) | near-black {g['near_black']:.2%} (0-0.4%)")
    print(f"       deepest 2% C {g['deep_C']} (set 0.003-0.021) | C p95 {g['C_p95']} (0.051-0.144) | C top {g['C_top']} (0.071-0.162) | hue {g['hue_mean']} +-{g['hue_sd']} (one hue 6-20; a warm-cool split up to 63)")
    print(f"       lightest 15% C {g['lights15_C']} at hue {g['lights15_hue']} | lightest 3% L {g['top3_L']} C {g['top3_C']} at hue {g['top3_hue']} | whites {g['whites_share']:.1%}" + (f" lean C {g.get('whites_C')} at hue {g.get('whites_hue')}" if 'whites_C' in g else ""))
    print(f"grain: sigma darks {gr['darks']} | mids {gr['mids']} | lights {gr['lights']} (set: mids 1.7-4.2 by world, darks 0.14-0.25 of the mids, lights 1.5-2.0)")
    print(f"blur: crisp edges on {bl['sharp_share']:.2%} of the photograph (set 0.00-0.65%), edge p99.9 {bl['edge_p999']} (set 0.029-0.073)")
    if "type" in o:
        t = o["type"]
        m = t["margins_W"]
        print(f"type: white {t['white_share']:.2%} of the sheet (set 0.4-5.4%) | margins L {m['left']} R {m['right']} T {m['top']} B {m['bottom']} of W (set 0.033-0.10)")
        print(f"      commonest letter {t.get('cap_common_W', 0):.2%} W (set 0.7-1.1%) | tallest {t.get('tallest_W', 0):.1%} W (2-26%; numeral cap 26%) | core L {t.get('type_core_L')} SD {t.get('type_core_sd')} | bare photograph {t['bare_share']:.0%}")
        if "big_core_L" in t:
            print(f"      big type inside: L {t['big_core_L']} speckle {t['big_core_speckle']} (set L 0.996-1.0, speckle 0.000-0.002: flat white)")
        print(f"      type edges {t.get('edge_px')} px at 1080 wide (set 1.7-2.7; a fresh render about 1.6: film.py finish)")
    if "column" in o:
        c = o["column"]
        print(f"column ({c['side']}): ground behind its lines median L {c['median']} | p90 {c['p90']} | lighter than 0.6 {c['light_share']:.1%} (set 0.34, 0.455, 1.5%)")
    P, Wn = problems(o, a.photo, a.sheet)
    for w in Wn:
        print("WARN " + w)
    for p in P:
        print("PROBLEM " + p)
    print(f"{len(P)} problem{'s' * (len(P) != 1)}")
    if a.json:
        o["problems"], o["warnings"] = P, Wn
        open(a.json, "w").write(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
