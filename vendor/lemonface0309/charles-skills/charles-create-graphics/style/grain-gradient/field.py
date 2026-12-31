#!/usr/bin/env python3
"""Grainy gradient: draws the sheet's ground (the colour field, the paper, and one monochrome grain over both) as one
PNG that sits under the live type.

    python3 -I field.py field.json --out pic/field.png [--preview work/field-780.png]

field.json. Every position is a share of the sheet: x of its width, y of its height.

{
  "size": [1080, 1527],          the render's pixels: the template's canvas, rendered at --scale 1
  "paper": "#ECE5E1",            the calm ground under everything
  "layers": [ ... ],             painted in order over the paper
  "grain": {"sigma": 4, "size": 0, "fade": [[0.89, 1], [0.97, 0.15]]},
  "seed": 7
}

Layers:

  {"kind": "bands", "stops": [[0.00, "#B81E24"], [0.06, "#F23C14"], [0.20, "#4FCCEB"], ...],
   "from": 0, "to": 0.76, "fade": 0.05, "bow": 0.045, "centre": 0.52, "edge": "soft"}
      Horizontal bands. Each stop is [y where the colour sits at the sheet's side edges, colour]. Between two stops the
      colour blends in OKLab on an eased curve, so each stop holds a moment and then gives way: a band. Two stops of
      one colour make a band that holds longer. bow: how far the topmost edge sags at the sheet's centre (share of the
      height); every edge bows toward the straight line at `centre` (default 0.5, a share of the height), those above
      it sagging and those below it lifting, as through a wide lens; an edge exactly at `centre` stays level, so a
      hard horizon there stays straight. Put `centre` low (0.8 to 1) and the bands above it sag in the middle (a
      bowl, its sides higher); put it at or above the bands and those below it lift in the middle (a dome). The lift
      grows as bow x (y / centre - 1), so a centre under 0.3 throws low bands far up: keep it at 0.3 or more.
      0 keeps them straight. from / to: where the
      field starts and ends at the side edges; it fades into what lies under it over `fade`, outside that line (the
      field is whole at `from` and gone at `from` - `fade`), or is cut there with "edge": "hard" (a horizon).
      "edge": ["soft", "hard"] fades in at `from` and is cut at `to` (or the other way round), so one layer can fall
      softly out of the paper and end on a horizon. A field from 0 or to 1 runs on past the trim, soft or hard: the
      bow shows more of its first or last colour at the centre, never paper.
      sides: how much lighter (OKLab L) the bands are at the left and right edges than at the centre, rising
      smoothly from the centre line: 0.06 to 0.20 makes the arc whose sides catch more light. On a pale paper the lift
      stops at the paper's own lightness, so a band that melts into the paper never shows a paler rim at the sides;
      on a dark paper it stops at L 0.90.
      Every colour is kept inside sRGB by lowering its chroma, so a lightened core stays its own hue.

  {"kind": "glow", "at": [0.87, 0.85], "r": [0.9, 0.9],
   "stops": [[0, "#1A0F0A"], [0.35, "#DC2008"], [0.7, "#E87724"], [1, "#E87724", 0]]}
      Concentric blends round a point, which may sit off the sheet. r: the radii across and down, both as shares of the
      WIDTH, so equal radii make a circle. Each stop: [distance from the centre, 0 to 1 of r, colour, opacity (1 when
      left out)]. End on opacity 0 and the glow melts into what lies under it. "clip": [y0, y1] keeps it between two
      heights (a sun that sits on a horizon: "clip": [0, 0.77]).

  Both kinds take "mix": "lch" (the default: the hue turns the short way round, so red into azure passes through
  violet and cyan into amber through a murky sage, its chroma dipping in the middle) or "lab" (straight, through grey);
  "seam": 0.1 darkens the middle of each blend between a red or magenta and a blue by that much lightness (a plum
  seam), and no other blend. "ease": bands default to "smooth" (each stop holds a moment: a band), glows to "soft"
  (half as much hold, so a glow never shows rings round a ball); "linear" blends evenly.

  {"kind": "blur", "sigma": 0.006}
      Blurs everything painted so far (sigma as a share of the height): softens a horizon or a hard clip by a hair.

grain: one monochrome grain over field and paper alike, added after the layers. sigma is its strength in 8-bit levels
at this file's size: 3 to 5 is the faint grain the look wants (check.py reads about 3); 9 is heavy (it reads about 7, as
the one full-size original) and reads as a filter at a phone's size, so never go above 5; size is its
speck blur in px: 0 (the default) is per-pixel, as the full-size original's, which a phone copy smooths away instead
of enlarging into a mottle; fade is [y, strength] pairs down the sheet (1 = full), for a grain that thins out over a
margin. The grain thins on near-black by itself (a quarter as strong at L 0.15), so a dark ground stays nearly
clean. The type goes on top of this file, clean.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

M1 = np.array([[0.4122214708, 0.2119034982, 0.0883024619],
               [0.5363325363, 0.6806995451, 0.2817188376],
               [0.0514459929, 0.1073969566, 0.6299787005]])
M2 = np.array([[0.2104542553, 1.9779984951, 0.0259040371],
               [0.7936177850, -2.4285922050, 0.7827717662],
               [-0.0040720468, 0.4505937099, -0.8086757660]])
N1 = np.array([[1, 1, 1], [0.3963377774, -0.1055613458, -0.0894841775], [0.2158037573, -0.0638541728, -1.2914855480]])
N2 = np.array([[4.0767416621, -1.2684380046, -0.0041960863],
               [-3.3077115913, 2.6097574011, -0.7034186147],
               [0.2309699292, -0.3413193965, 1.7076147010]])


def lab_of(hexs):
    h = hexs.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"colour {hexs!r}: give six-digit hex, like #F23C14")
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(lin @ M1) @ M2


def rgb_of(lab):
    lin = np.clip(((lab @ N1) ** 3) @ N2, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055) * 255


def fit_gamut(lab):
    """Bring colours outside sRGB back in by lowering their chroma, keeping their lightness and hue, so a lightened
    red stays red at the edges instead of clipping toward orange or pink."""
    lab = lab.copy()
    lab[..., 0] = np.clip(lab[..., 0], 0, 1)
    inside = lambda v: (((v @ N1) ** 3) @ N2 >= -1e-4).all(axis=-1) & (((v @ N1) ** 3) @ N2 <= 1 + 1e-4).all(axis=-1)
    bad = ~inside(lab)
    if not bad.any():
        return lab
    sub = lab[bad]
    lo, hi = np.zeros(len(sub)), np.ones(len(sub))
    for _ in range(12):
        mid = (lo + hi) / 2
        t = sub.copy()
        t[:, 1:] *= mid[:, None]
        ok = inside(t)
        lo, hi = np.where(ok, mid, lo), np.where(ok, hi, mid)
    sub[:, 1:] *= lo[:, None]
    lab[bad] = sub
    return lab


def ease(u, how):
    u = np.clip(u, 0, 1)
    s = u * u * (3 - 2 * u)
    return u if how == "linear" else s if how == "smooth" else (u + s) / 2


def mix(l0, l1, u, how, seam):
    """Blend two OKLab colours. "lch" turns the hue the short way round, so red into blue passes through violet and
    cyan into amber through a murky sage, with the chroma dipping in the middle as far as the hues are apart; "lab"
    goes straight, through grey. seam darkens the middle of a blend between hues more than 90 degrees apart."""
    if how == "lab":
        out = l0 * (1 - u) + l1 * u
        dh = 0.0
    else:
        c0, c1 = math.hypot(l0[1], l0[2]), math.hypot(l1[1], l1[2])
        h0, h1 = math.atan2(l0[2], l0[1]), math.atan2(l1[2], l1[1])
        if c0 < 0.02:
            h0 = h1
        if c1 < 0.02:
            h1 = h0
        dh = (h1 - h0 + math.pi) % (2 * math.pi) - math.pi
        h = h0 + u * dh
        c = (c0 * (1 - u) + c1 * u) * (1 - 0.5 * abs(dh) / math.pi * 4 * u * (1 - u))
        L = l0[0] * (1 - u) + l1[0] * u
        out = np.concatenate([L, c * np.cos(h), c * np.sin(h)], axis=-1)
    if seam:
        d0 = math.degrees(math.atan2(l0[2], l0[1])) % 360
        d1 = math.degrees(math.atan2(l1[2], l1[1])) % 360
        red = lambda d: d <= 45 or d >= 330
        blue = lambda d: 190 <= d <= 290
        if (red(d0) and blue(d1)) or (blue(d0) and red(d1)):
            out = out.copy()
            out[..., :1] -= seam * 4 * u * (1 - u)
    return out


def ramp(t, stops, how, space="lch", seam=0.0):
    """Colour (OKLab) and opacity along t through the stops."""
    stops = sorted(stops, key=lambda s: s[0])
    pos = [float(s[0]) for s in stops]
    labs = [lab_of(s[1]) for s in stops]
    alp = [float(s[2]) if len(s) > 2 else 1.0 for s in stops]
    out = np.empty(t.shape + (3,))
    a = np.empty(t.shape)
    out[:] = labs[0]
    a[:] = alp[0]
    for i in range(len(stops) - 1):
        p0, p1 = pos[i], pos[i + 1]
        m = t >= p0
        u = ease((t[m] - p0) / max(p1 - p0, 1e-9), how)[:, None]
        out[m] = mix(labs[i], labs[i + 1], u, space, seam)
        a[m] = alp[i] * (1 - u[:, 0]) + alp[i + 1] * u[:, 0]
    return out, a


def blur(img, s):
    """Gaussian blur of an H x W x C float image by three box passes (s in px)."""
    if s < 0.5:
        return img
    w = max(1, int(round(math.sqrt(12 * s * s / 3 + 1))))
    w += 1 - w % 2
    out = img
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0)] * out.ndim
            pad[axis] = (w // 2 + 1, w // 2)
            c = np.pad(out, pad, mode="edge").cumsum(axis)
            out = (np.take(c, range(w, c.shape[axis]), axis) - np.take(c, range(0, c.shape[axis] - w), axis)) / w
    return out


def paint(spec, W, H):
    y, x = np.mgrid[0:H, 0:W].astype(float)
    x = (x + 0.5) / W
    y = (y + 0.5) / H
    lab = np.empty((H, W, 3))
    paper = lab_of(spec.get("paper", "#EDE7E2"))
    lab[:] = paper
    for L in spec.get("layers", []):
        kind = L.get("kind")
        if kind == "bands":
            bow, ctr = float(L.get("bow", 0)), float(L.get("centre", 0.5))
            k = bow / ctr if ctr > 0 else 0.0
            b = 1 - (2 * x - 1) ** 2
            t = (y - k * ctr * b) / (1 - k * b)
            col, a = ramp(t, L["stops"], L.get("ease", "smooth"), L.get("mix", "lch"), float(L.get("seam", 0)))
            lifted = col[..., 0] + float(L.get("sides", 0)) * (2 * x - 1) ** 2
            # the lift stops at the paper's own lightness on a pale paper (the paper stays the lightest thing), and at
            # L 0.90 on a dark one, so a pale stop never turns near-white at the side edges
            cap = paper[0] if paper[0] > 0.6 else 0.90
            lifted = np.minimum(lifted, np.maximum(col[..., 0], cap))
            col[..., 0] = lifted
            f0, f1, fd = float(L.get("from", 0)), float(L.get("to", 1)), max(float(L.get("fade", 0.04)), 1e-6)
            edge = L.get("edge", "soft")
            e0, e1 = (edge, edge) if isinstance(edge, str) else (str(edge[0]), str(edge[1]))
            # a field that starts at the top or ends at the foot runs on past the trim, never fading or cut to paper there
            if f0 > 0:
                a = a * ((t >= f0) if e0 == "hard" else ease((t - (f0 - fd)) / fd, "smooth"))
            if f1 < 1:
                a = a * ((t <= f1) if e1 == "hard" else ease(((f1 + fd) - t) / fd, "smooth"))
        elif kind == "glow":
            cx, cy = (float(v) for v in L["at"])
            rx, ry = (float(v) for v in L.get("r", [0.5, 0.5]))
            d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) * H / W / ry) ** 2)
            col, a = ramp(d, L["stops"], L.get("ease", "soft"), L.get("mix", "lch"), float(L.get("seam", 0)))
            if "clip" in L:
                c0, c1 = (float(v) for v in L["clip"])
                a = a * ((y >= c0) & (y <= c1))
        elif kind == "blur":
            lab = blur(lab, float(L.get("sigma", 0.005)) * H)
            continue
        else:
            raise ValueError(f"layer kind {kind!r}: use bands, glow or blur")
        lab = lab * (1 - a[..., None]) + col * a[..., None]
    return lab


def main():
    ap = argparse.ArgumentParser(description="draw a grainy gradient field")
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    W, H = (int(v) for v in spec.get("size", [1080, 1527]))
    # painted at full size, so a hard horizon stays one clean edge
    lab = fit_gamut(paint(spec, W, H))
    rgb = rgb_of(lab.reshape(-1, 3)).reshape(H, W, 3)
    rng = np.random.default_rng(int(spec.get("seed", 1)))
    g = spec.get("grain", {"sigma": 4, "size": 0})
    sigma = float(g.get("sigma", 4))
    if sigma > 0:
        n = rng.standard_normal((H, W))
        size = float(g.get("size", 0))
        if size > 0:
            r = max(1, int(math.ceil(3 * size)))
            ker = np.exp(-0.5 * (np.arange(-r, r + 1) / size) ** 2)
            ker /= ker.sum()
            n = np.apply_along_axis(lambda v: np.convolve(v, ker, "same"), 1, n)
            n = np.apply_along_axis(lambda v: np.convolve(v, ker, "same"), 0, n)
        n /= n.std()
        prof = np.ones(H)
        fade = g.get("fade")
        if fade:
            ys = (np.arange(H) + 0.5) / H
            pts = sorted((float(p[0]), float(p[1])) for p in fade)
            prof = np.interp(ys, [p[0] for p in pts], [p[1] for p in pts])
        dark = np.clip((lab[..., 0] - 0.10) / 0.30, 0.25, 1.0)  # thin on near-black: the dark stays nearly clean
        rgb = rgb + (n * sigma * prof[:, None] * dark)[..., None]
    # a triangular dither of one level, so a long blend never shows steps
    rgb = rgb + rng.random((H, W, 1)) - rng.random((H, W, 1))
    im = Image.fromarray(np.clip(np.round(rgb), 0, 255).astype(np.uint8), "RGB")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.out)
    print(f"field: {a.out} ({W} x {H}), grain sigma {sigma:g}")
    if a.preview:
        Path(a.preview).parent.mkdir(parents=True, exist_ok=True)
        im.resize((780, round(780 * H / W)), Image.LANCZOS).save(a.preview)
        print(f"preview: {a.preview}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        sys.exit(f"field.py: {e}")
