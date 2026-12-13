#!/usr/bin/env python3
"""Spectrum glow: draws the sheet's light (the ground and every glow, body and beam) as ONE picture that sits under
the live type. Every blend is mixed in OKLab in floats and dithered once at the end, so no fade bands.

    python3 -I light.py light.json --out pic/light.png [--preview work/light-780.png]

light.json. x is a share of the sheet's width, y a share of its height; every distance or width is a share of the
WIDTH; px are px on the 1080-wide canvas.

{
  "size": [1080, 1527],
  "ground": "#121114",                        or {"stops": [[0, "#2E3470"], [0.55, "#0B5AA6"], [1, "#35B5C8"]]} (down
                                               the sheet: a sky, or paper over a dark foot)
  "layers": [ ... ],                           painted in order over the ground
  "grain": {"ground": 0.8, "light": 0.55,      optional: the print's noise, sigma in levels at 1080, scaled by
            "vary": 0.5, "scale": 0.12},       each pixel's lightness as a print's is (fullest in the midtones, 0.7 of
                                               it in the darks and on paper, none on the light's pale core or a white
                                               base). These defaults read 0.25 on the quiet ground and 0.2 to 0.3
                                               in the light in check.py, after the blind set's file history (the ten:
                                               ground 0.16 to 3.3, light 0.06 to 0.9). Monochrome, a little clumped,
                                               never on type; 0 turns it off. Round 1's grain (0.9 and 1.5, the same
                                               at every lightness) read "coarse speckle", "sandpaper": keep the light
                                               at or under the ground's. vary: how unevenly its strength drifts across
                                               the sheet (log sigma, over patches about scale W wide); the ten's noise
                                               changes 2.5 to 16 times across a sheet, and one even grain read as
                                               applied (proof 3)
  "seed": 7                                    the grain's and dither's seed: change it on every piece
}

Every colour is a hex, or [hex, alpha]. A stop list is [[distance, colour], ...]: between two stops the colour mixes
in OKLab on a smooth curve; past the last stop it holds the last colour. End on alpha 0 and the light dissolves into
whatever lies under it.

Any layer may carry "clip": {"circle": [x, y, r]} or {"polygon": [[x, y], ...]}, with "edge" (px) and "outside":
true to paint outside it. The layer then shows only inside (or outside) that shape: a horizon, a beam or a column
clipped inside an eclipse's body is the light the body holds (a body is never one flat fill).

{"kind": "horizon", "y": 0.51, "edge": 1.5, "dome": 0.15, "peak": [0.5, 0.45, 0.5, 0.04],
 "up":   [[0, "#C1301F"], [0.02, "#D9542B"], [0.07, "#E6A383"], [0.13, "#D8C6D2"], [0.21, "#9EA9D4"],
          [0.30, "#3E4296"], [0.42, "#1D1B33", 0]],
 "down": [[0, "#141315"]]}
    A band of light across the whole width with one straight edge at height y. "up" runs from the edge upward,
    "down" from the edge downward; either may be left out (nothing drawn that side). The set's horizons light the
    sky ABOVE the edge (02, 03, 05): give "up" the long fade and "down" the dark band (or a short trace). edge: the
    cut's 10-90% rise in px (1.5 is a crisp horizon or line; 8 to 11 a planet's limb, steep but soft). dome: the
    band reaches this much farther at mid-width than at the side edges (0 straight; 0.1 to 0.25 a lit middle, as at
    dawn). peak: [x, w, sides, shift], the light's source along the edge: strongest at x, its strength falling over w
    (a share of the width) to sides (a share of the peak's: 05 0.4, 03 0.9) and its colour starting shift further
    along the stops there (cooler; 0.02 to 0.06). Without it every column is the same (proof 3, caught). The stops
    run the spectrum through a pale core, as 05's do 0.04 W up from its edge: a hot red line at the edge, salmon or
    orange, a pale yellow, the near-white core, a pale blue, blue, violet, then the ground. Keep the core a lens at
    the source (check.py pale_band): round 1's white ran nearly edge to edge, "a fat white band". The lower half is
    never left an empty band: a second, dimmer horizon low on the sheet (05's two sunrises), the dense block of
    facts (02) or a body holding light (02's triangle).

{"kind": "corona", "at": [0.52, 0.57], "r": 0.39, "edge": 3.0, "body": "#100F14"  (or "none"),
 "rim":   [[90, "#9A3420"], [150, "#86242A"], [210, "#9A4420"], [270, "#7A2030"], [330, "#963020"], [30, "#A04A1C"]],
 "out":   [[0.16, "#C8742A"], [0.32, "#E0C04A"], [0.44, "#D8D880"], [0.55, "#78BCC4"], [0.7, "#4C6CB4"],
           [0.88, "#3A2676"]],
 "reach": [[90, 0.22], [180, 0.17], [270, 0.12], [0, 0.17]], "ease": 0.6, "streaks": [40, 0.3]}
    (lights/eclipse.json: 12's order from the rim, red, orange, yellow, a pale lime, cyan, blue, violet; a horizon
    clipped inside the body is the light it holds)
    A round body (an eclipse) and the light round its rim. at: its centre; r: its radius. rim: the light's colour
    at the rim by direction (degrees anticlockwise from the right: 90 is up), mixed round the circle. out: the hues
    the light passes through as it fades outward, at shares of the reach (0 is the rim's own colour): the set's
    coronas stack 2 to 7 hue families along every ray (04 turns 39 to 143 degrees a ray, 12 205 to 301), so give
    two or three. reach: how far it fades out by direction. turn: degrees the hue turns from the rim to the end of
    the fade, a number or a table by direction like reach (+ the rainbow's way: red to orange, yellow, green;
    - the purple way: red to magenta, violet, blue). ease: the fade's curve (1 even, 2 quick then long). body: what
    fills the disc ("none" draws only the light, the ground showing through); the light runs on under the body, so
    the rim blends light into body with no ground between them. The body is never left empty: clip a horizon, a beam
    or a column inside it (a layer's "clip"), as 04's disc holds the spectrum and 02's triangle a sky and a flame;
    round 1's empty black disc read "the disc is empty black". open: a side where the rim is missing and the body's
    dark runs out (its direction and width in degrees); only 12 has it, so leave it out. inner: the light also fades
    inward over the body this far (a share of the width), a number or a table by direction like reach; where it is 0
    the limb stays steep, so give it 0 along half the rim or more (spectrum-glow.md, step 3, rule 2's steep edge: a
    fade all round leaves the light soft everywhere). edge: the rim's px. streaks: [n, depth], the reach changing
    from ray to ray: waves of every size round the rim up to about n, the long ones strongest, so a few broad plumes
    carry finer rays of uneven length and spacing; depth is their spread (log). 12's halo [45, 0.2], 04's few long
    plumes [8, 0.35]. Without it each ray is its neighbour's (proof 3's caught "every column identical" in a
    corona); round 1's six waves of one size read "evenly spaced spikes", "a spiky ring". The seed moves them.

{"kind": "column", "x": 0.5, "w": 0.5, "top": -0.3, "base": 0.8, "body": 0.02, "side": 0.12, "edge": 2.0,
 "stops": [[0, "#FFFFFF"], [0.06, "#F7F1DC"], [0.13, "#F4DC88"], [0.21, "#EFA968"], [0.29, "#DE6A4E"],
           [0.37, "#8E5AB8"], [0.48, "#6460C4"], [0.62, "#4A6AC6"], [0.8, "#3A3F92"], [1, ["#111013", 0]]],
 "haze": ["#F6EEDA", 0.1, 0.16], "across": 0.04}
    A column of light on a vertical line: centre x, width w, from top to base (shares of the height); the base is a
    semicircle. stops run up the column from the base (0) to the top (1). body: the share of the column, from the
    base, that keeps crisp sides; above it the sides fade over side. In 08 only the base's lower arc is crisp: its
    glow spills off the sides from just above the base (dE 0.066 at 0.02 W out, 0.028 at 0.05 W, 0.013 at 0.1 W),
    so body 0 to 0.04 and side 0.10 to 0.14. Round 1's column with sides cut hard (body 0.26) read "the lower sides
    are cut hard with no glow spilling onto the grey"; proof 2's "cuts hard into black". across (0.03 to 0.06):
    the colour at the column's sides sits this much further up the stops than on its centre line, so no row is one
    colour (proof 2's flat rows were caught). More turns the hue too fast along the fade: lights/column.json reads
    check.py hue_out 4.8 at 0.04, 5.4 at 0.06 and 6.3 (over the ten's range) at 0.1.
    The top ends one of two ways, never in between. Off the edge at strength: top -0.25 or higher, so the stops at
    the sheet's top edge are still whole and the frame cuts the colour. Or dissolved inside the sheet: top 0.05 to
    0.1, the last stops fading to alpha 0, so the ground shows again before the edge. A fade that ends just past the
    frame (top -0.02 to -0.1) darkens the last 50 px like a blurred box cut by the frame (proof 2; check.py
    edge_fall).
    haze: [colour, reach, strength], the trace the crisp part leaves on the ground past its edge, round the base:
    a faint tint, strength 0.07 to 0.2 at the edge, gone by reach (a share of the width, 0.05 to 0.1). Not a
    bloom: 08's crisp base tints its grey for about 40 px, and proof 2's base with none read as a vector edge
    (check.py tint_out). Use a pale tint of the light at the base. On a grey or paper ground the stops are pastel
    (08: pink, lemon, lime and white, no blue or violet; L 0.75 to 1).

{"kind": "beam", "from": [0.5, -0.02], "to": [0.5, 1.02], "w": 0.56, "side": 0.06, "core": 2.5, "blend": "screen",
 "stops": [[0, "#E8420F"], [0.45, "#F7A0A6"], [1, "#3A49D6"]]}
    A straight beam of light from one point to another, w wide, its colour running along it by stops (0 at from, 1
    at to). side: how far its sides fade; core: the steep part of each side in px (4 to 6 in the set). blend:
    "screen" adds light (on a dark ground), "over" lays it on. Cross two beams in an X over a column for crossing
    light; where they cross, screen adds them toward white.

{"kind": "copies", "text": "光", "font": "NotoSansJP[wght].ttf", "weight": 500, "size": 0.74, "at": [0.5, 0.2],
 "n": 16, "scale": [0.06, 1.0], "axis": "x", "edge": 9, "mode": "multiply", "opacity": [0.3, 0.6],
 "left":  ["#F2B84B", "#F08A6A", "#E77BB0", "#B58BE0", "#7FA8F0", "#6CCBEF"],
 "right": ["#F5D55A", "#B9DC72", "#6FD3B5", "#62C6E8", "#7FA0EE"]}
    Letters made of light: the glyph (or a short word) drawn n times, each copy squeezed about the glyph's vertical
    centre line (its spine) to a scale between scale[0] (the narrowest) and scale[1] (the widest), along axis ("x",
    "y" or "xy"). Each copy is one flat hue, taken in order from the narrowest to the widest: "left" colours the
    copies left of the spine, "right" those right of it. On paper use light tints (L 0.70 to 0.87): they multiply
    into vivid colours where they overlap. opacity: each copy's, from the narrowest to the widest, so the spine,
    where all of them overlap, darkens to about L 0.3 and not to black. Every copy is softened the same way in every
    direction to an edge of this many px (4.5 to 13 in the set). mode "multiply" on paper (the copies darken where
    they overlap, down to a dark spine); "screen" on a sky (they add toward white). font: a file in
    ~/.cache/charles-print/fonts (the kit fetches its faces there) or a path. size: the em as a share of the width;
    at: the glyph's centre. n: 13 to 16; check.py hue_out climbs with it (14 reads 4.8, 16 5.6, 22 7.1, over the
    ten's range) and 12 leaves steps (bands).

{"kind": "blur", "edge": 3}
    Softens everything painted so far (a hard step becomes a rise of edge px).

Seeds: the random parts are the grain (its noise, and where it is stronger), the dither (under half a level) and a
corona's streaks, so three seeds give three different noises and the same picture, but for where an eclipse's rays
fall.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = Path.home() / ".cache" / "charles-print" / "fonts"


# ---- colour ---------------------------------------------------------------------------------------------------
def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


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


def lin_to_lab(lin):
    return np.cbrt(np.maximum(lin, 0) @ M1) @ M2


def lab_to_lin(lab):
    return ((lab @ N1) ** 3) @ N2


def hexlab(h):
    h = h.lstrip("#")
    rgb = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
    return lin_to_lab(srgb_to_lin(rgb))


def colour(c):
    """A hex or [hex, alpha] -> (OKLab, alpha)."""
    if isinstance(c, (list, tuple)):
        return hexlab(c[0]), float(c[1])
    return hexlab(c), 1.0


def turn_hue(lab, deg):
    """Turns OKLab colours' hue by deg (array or scalar), keeping L and C."""
    a, b = lab[..., 1], lab[..., 2]
    r = np.radians(deg)
    c, s = np.cos(r), np.sin(r)
    out = lab.copy()
    out[..., 1], out[..., 2] = a * c - b * s, a * s + b * c
    return out


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def tangents(xs, ys):
    """Monotone cubic (Fritsch-Carlson) slopes at the stops, flat at the first and last stop, so the curve passes
    each inner stop without resting on it (a curve that rests at every stop draws soft bands: proof 3's maker) and
    never overshoots between two stops."""
    n = len(xs)
    m = np.zeros(n)
    if n < 3:
        return m
    dl = np.diff(ys) / np.maximum(np.diff(xs), 1e-9)
    for i in range(1, n - 1):
        if dl[i - 1] * dl[i] > 0:
            m[i] = (dl[i - 1] + dl[i]) / 2
    for i in range(n - 1):
        if dl[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / dl[i], m[i + 1] / dl[i]
        if a * a + b * b > 9:
            t = 3 / math.sqrt(a * a + b * b)
            m[i], m[i + 1] = t * a * dl[i], t * b * dl[i]
    return m


def ramp(d, stops):
    """Colour (OKLab) and alpha at distances d along a stop list [[d, colour], ...]: a monotone cubic through the
    stops in each channel, flat at both ends (the fade lands with no boundary), held past the last stop."""
    ds = np.array([s[0] for s in stops], float)
    cs = [colour(s[1]) for s in stops]
    vals = np.column_stack([np.array([c[0] for c in cs]), np.array([c[1] for c in cs])])   # L, a, b, alpha
    out = np.empty(d.shape + (4,))
    out[...] = vals[0]
    slopes = np.column_stack([tangents(ds, vals[:, k]) for k in range(4)])
    for i in range(len(ds) - 1):
        h = max(ds[i + 1] - ds[i], 1e-9)
        m = d >= ds[i]
        t = np.clip((d[m] - ds[i]) / h, 0, 1)[:, None]
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        out[m] = h00 * vals[i] + h10 * h * slopes[i] + h01 * vals[i + 1] + h11 * h * slopes[i + 1]
    return out[..., :3], np.clip(out[..., 3], 0, 1)


def by_angle(theta_deg, table):
    """Linear interpolation round the circle of [[angle, value], ...] (value a number or an OKLab colour)."""
    tab = sorted(table, key=lambda r: r[0] % 360)
    angs = np.array([r[0] % 360 for r in tab], float)
    vals = [np.atleast_1d(np.asarray(r[1], float)) for r in tab]
    th = theta_deg % 360
    out = np.zeros(th.shape + vals[0].shape)
    n = len(angs)
    for i in range(n):
        a0, a1 = angs[i], angs[(i + 1) % n] + (360 if i == n - 1 else 0)
        span = a1 - a0 if n > 1 else 360
        rel = (th - a0) % 360
        m = rel <= span + 1e-9 if n > 1 else np.ones_like(th, bool)
        t = smooth(rel / max(span, 1e-9))[..., None]
        v = vals[i] + (vals[(i + 1) % n] - vals[i]) * t
        out[m] = v[m]
    return out[..., 0] if out.shape[-1] == 1 else out


def over(base, lab, al):
    a = np.clip(al, 0, 1)[..., None]
    return base * (1 - a) + lab * a


def screen(base, lab, al):
    b, l = lab_to_lin(base), np.clip(lab_to_lin(lab), 0, None)
    a = np.clip(al, 0, 1)[..., None]
    return lin_to_lab(1 - (1 - np.clip(b, 0, 1)) * (1 - l * a))


def multiply(base, lab, al):
    b, l = lab_to_lin(base), np.clip(lab_to_lin(lab), 0, 1)
    a = np.clip(al, 0, 1)[..., None]
    return lin_to_lab(np.clip(b, 0, None) * (1 - a + l * a))


BLENDS = {"over": over, "screen": screen, "multiply": multiply}


# ---- shapes ---------------------------------------------------------------------------------------------------
def step_edge(sd, px):
    """0 outside, 1 inside a signed distance sd (px, negative inside), with a 10-90% rise of px."""
    w = max(px, 0.3) / 1.6
    return 1 / (1 + np.exp(np.clip(sd / (w / 2.2), -60, 60)))


def box1(a, r, axis):
    """Mean over 2r+1 px along one axis, edges repeated."""
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis)
    n = a.shape[axis]
    return (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis) - np.take(c, np.arange(n), axis=axis)) / (2 * r + 1)


def fblur(a, edge):
    """Gaussian-like blur of a float array (three box passes each way) that turns a hard step into a rise of edge px
    (10-90%)."""
    sigma = edge / 2.56
    if sigma < 0.5:
        return a
    r = max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
    for _ in range(3):
        a = box1(box1(a, r, 0), r, 1)
    return a


# ---- kinds ----------------------------------------------------------------------------------------------------
def bell(u):
    """1 at u = 0, falling on a smooth curve to 0 at |u| = 1 and beyond."""
    return smooth(1 - np.abs(u))


def k_horizon(lab, L, W, H, X, Y):
    y0 = L["y"] * H
    dome = L.get("dome", 0.0)
    xs = (X / W - 0.5) * 2
    scale = 1 + dome * (1 - xs ** 2)
    edge = L.get("edge", 1.5)
    strength, off = 1.0, 0.0
    pk = L.get("peak")
    if pk:
        # along the edge the light is strongest at its source and weaker toward the sides, where its fade also starts
        # further along its stops (cooler), so no two columns are the same (proof 3: "every column identical")
        b = bell((X / W - pk[0]) / pk[1])
        strength = pk[2] + (1 - pk[2]) * b
        off = (pk[3] if len(pk) > 3 else 0.0) * (1 - b)
    reach = {s: (L[s][-1][0] if L.get(s) else 0.0) for s in ("up", "down")}
    fade_up = reach["up"] >= reach["down"]          # the shift goes on the long fade, never on the short trace
    d_up = (y0 - Y) / W / scale + (off if fade_up else 0.0)
    d_dn = (Y - y0) / W / scale + (0.0 if fade_up else off)
    up = ramp(np.maximum(d_up, 0), L["up"]) if L.get("up") else None
    dn = ramp(np.maximum(d_dn, 0), L["down"]) if L.get("down") else None
    k = step_edge(Y - y0, edge)            # 1 above the edge, 0 below
    if up and dn:
        col = up[0] * k[..., None] + dn[0] * (1 - k[..., None])
        al = up[1] * k + dn[1] * (1 - k)
    elif up:
        col, al = up[0], up[1] * k
    else:
        col, al = dn[0], dn[1] * (1 - k)
    return BLENDS[L.get("blend", "over")](lab, col, al * strength)


def load_pic(src, w, h, zoom=1.0):
    im = Image.open(src).convert("RGB")
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    x0, y0 = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x0, y0, x0 + w, y0 + h))
    return lin_to_lab(srgb_to_lin(np.asarray(im, float) / 255))


def stack_out(rim, t, stops):
    """The corona's colour at t (0 at the rim, 1 at the end of the fade): from the rim's own colour (by direction)
    through the "out" stops [[t, colour], ...], mixed in OKLab on a smooth curve."""
    ts = [0.0] + [float(s[0]) for s in stops]
    cols = [rim] + [colour(s[1])[0] for s in stops]
    out = np.array(rim, float, copy=True)
    for i in range(len(ts) - 1):
        m = t >= ts[i]
        u = smooth((t - ts[i]) / max(ts[i + 1] - ts[i], 1e-9))[..., None]
        seg = cols[i] + (cols[i + 1] - cols[i]) * u
        out[m] = seg[m]
    return out


def k_corona(lab, L, W, H, X, Y):
    cx, cy, r = L["at"][0] * W, L["at"][1] * H, L["r"] * W
    dx, dy = X - cx, cy - Y
    dist = np.hypot(dx, dy)
    theta = np.degrees(np.arctan2(dy, dx)) % 360
    sd = dist - r                                   # px, negative inside
    rim = by_angle(theta, [[a, hexlab(c) if isinstance(c, str) else colour(c)[0]] for a, c in L["rim"]])
    reach = by_angle(theta, L.get("reach", [[0, 0.12]])) * W
    st = L.get("streaks")
    if st:
        # rays or plumes: the fade's reach changes from ray to ray round the rim (12's halo is rays, 04's plumes),
        # so at one distance out each ray is at another point of its fade; the seed moves them. A corona smooth
        # round the form reads hue_out 10 to 21, the ten 1.5 to 5.1 (proof 3's check)
        # Irregular, as the set's are: waves of every size round the rim up to about n, the long ones strongest (1/f),
        # so broad plumes carry finer rays of uneven length and spacing; the reach is scaled by exp() of their sum, so
        # no ray ends in a clamped point. Round 1's six waves near one frequency read "evenly spaced spikes" and "a
        # spiky ring"
        rng = np.random.default_rng(int(L.get("_seed", 7)) + 101)
        n, depth = float(st[0]), float(st[1])
        ks = np.arange(1, int(max(1.5 * n, 4)) + 1)
        amp = ks ** -1.2 * rng.uniform(0.3, 1.0, len(ks))
        ph = rng.uniform(0, 2 * np.pi, len(ks))
        ang = np.radians(np.arange(3601) / 10.0)                 # a table round the circle, every 0.1 degree
        s1 = (amp[:, None] * np.sin(ks[:, None] * ang[None, :] + ph[:, None])).sum(0)
        s1 = (s1 - s1.mean()) / max(float(s1.std()), 1e-9)
        s = np.interp(theta, np.arange(3601) / 10.0, s1)
        reach = reach * np.exp(depth * s - depth * depth / 2)
    t = np.clip(sd / np.maximum(reach, 1), 0, 1)
    col = stack_out(rim, t, L["out"]) if L.get("out") else rim
    turn = L.get("turn", 0)
    col = turn_hue(col, (by_angle(theta, turn) if isinstance(turn, list) else turn) * t)
    ease = L.get("ease", 1.2)
    al = (1 - t) ** ease * (1 - smooth((t - 0.75) / 0.25))   # the last quarter lands flat, so the fade leaves no edge
    gap = 1.0
    o = L.get("open")
    if o:
        da = np.abs((theta - o["angle"] + 180) % 360 - 180)
        gap = smooth((da - o["width"] / 2) / 25 + 0.5)      # 0 inside the open side, 1 elsewhere
        al = al * gap
    edge = L.get("edge", 2.0)
    inside = step_edge(sd, edge)
    inner = L.get("inner")
    a_in = 0.0
    if inner:
        # the light fading into the body from its rim; it stays whole across the rim's own edge, so the rim has no
        # darker seam where the body's edge and this fade meet
        iw = by_angle(theta, inner) if isinstance(inner, list) else np.full_like(sd, float(inner))
        ti = np.clip(-sd / np.maximum(iw * W, 1), 0, 1)
        a_in = (1 - ti) ** ease * gap * step_edge(sd - 2 * edge, edge)
    body = L.get("body", "#141216")
    if body == "none":
        lab = over(lab, col, al * (1 - inside) + a_in * inside)
    else:
        # the light runs on under the body (al is 1 inside the rim), so the rim blends light into body and no ground
        # shows between them
        lab = over(lab, col, al)
        cover = inside
        if o and L.get("body_open", True):
            # the body's dark runs out through the open side, unbroken across the rim
            spill = (1 - gap) * smooth(1 - np.maximum(sd, 0) / (r * 0.9))
            cover = np.maximum(cover, spill)
        if isinstance(body, dict):
            fill = load_pic(body["image"], W, H, body.get("zoom", 1.0))
        else:
            fill = np.broadcast_to(hexlab(body), lab.shape)
        if inner:
            fill = over(fill, rim, a_in)
        lab = over(lab, fill, cover)
    return lab


def capsule_sd(X, Y, x, y_top, y_base, r):
    """Signed distance to a vertical capsule whose lower end is a semicircle round (x, y_base - r)."""
    cy = np.clip(Y, y_top, y_base - r)
    return np.hypot(X - x, Y - cy) - r


def k_column(lab, L, W, H, X, Y):
    x, w = L["x"] * W, L["w"] * W
    top, base = L["top"] * H, L["base"] * H
    r = w / 2
    length = base - top
    u = np.clip((base - Y) / length, 0, 1)          # 0 at the base, 1 at the top
    # across: the colour also changes across the column, hottest on its centre line and further up its stops toward
    # the sides, so no row is one colour (proof 2: "each row of colour is flat across the width")
    acr = L.get("across", 0.0)
    col, al = ramp(np.clip(u + acr * np.clip((X - x) / r, -1.6, 1.6) ** 2, 0, 1), L["stops"])
    body = L.get("body", 0.22)
    edge = L.get("edge", 2.0)
    side = L.get("side", 0.10) * W
    sd = capsule_sd(X, Y, x, top - 10 * H, base, r)  # open at the top
    crisp = 1 / (1 + np.exp(np.clip(sd / (edge / 4.39), -60, 60)))
    soft = 1 / (1 + np.exp(np.clip(sd / (side / 4.39), -60, 60)))
    k = smooth((u - body) / 0.12)                     # 0 in the body, 1 above it
    shape = crisp * (1 - k) + soft * k
    haze = L.get("haze")
    if haze:
        # the trace past the crisp part's edge, round its sides and its base (k is 0 there): a faint tint that falls
        # off over reach, never a bloom
        hc, hreach = hexlab(haze[0]), haze[1] * W
        hs = haze[2] if len(haze) > 2 else 0.07
        hz = np.exp(-np.maximum(sd, 0) / (hreach / 2.3)) * (1 - k)
        lab = over(lab, np.broadcast_to(hc, lab.shape), hs * hz * (1 - crisp))
    return over(lab, col, al * shape)


def k_beam(lab, L, W, H, X, Y):
    x0, y0 = L["from"][0] * W, L["from"][1] * H
    x1, y1 = L["to"][0] * W, L["to"][1] * H
    vx, vy = x1 - x0, y1 - y0
    ln = math.hypot(vx, vy)
    ux, uy = vx / ln, vy / ln
    along = ((X - x0) * ux + (Y - y0) * uy) / ln
    across = np.abs((X - x0) * -uy + (Y - y0) * ux)
    half = L["w"] * W / 2
    side = L.get("side", 0.06) * W
    core = L.get("core", 5.0)
    sd = across - half
    steep = step_edge(sd, core)
    tail = np.clip(1 - np.maximum(sd, 0) / side, 0, 1) ** 2.2
    shape = np.maximum(steep, 0.45 * tail * (sd > 0))
    col, al = ramp(np.clip(along, 0, 1), L["stops"])
    inside = (along > -0.02) & (along < 1.02)
    return BLENDS[L.get("blend", "screen")](lab, col, al * shape * inside)


def find_font(name):
    p = Path(name)
    if p.exists():
        return p
    q = FONTS / name
    if q.exists():
        return q
    raise SystemExit(f"font {name} not found; run `node <kit>/print.mjs fonts <face>` to fetch the kit's faces into {FONTS}")


def glyph_crop(text, font, weight, size_px):
    """The glyph (or short word) as a float mask cropped to its ink, and the ink's size."""
    f = ImageFont.truetype(str(find_font(font)), int(size_px))
    try:
        axes = f.get_variation_axes()
        if axes:
            f.set_variation_by_axes([weight] + [ax.get("default", 0) for ax in axes[1:]])
    except Exception:
        pass
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    bb = probe.textbbox((0, 0), text, font=f)
    im = Image.new("L", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), 0)
    ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), text, font=f, fill=255)
    return im


def k_copies(lab, L, W, H, X, Y):
    g = glyph_crop(L["text"], L.get("font", "NotoSansJP[wght].ttf"), L.get("weight", 500), L["size"] * W)
    cx, cy = L["at"][0] * W, L["at"][1] * H
    n = int(L.get("n", 14))
    s0, s1 = L.get("scale", [0.25, 1.0])
    axis = L.get("axis", "x")
    edge = L.get("edge", 9)
    mode = L.get("mode", "multiply")
    op = L.get("opacity", [0.12, 0.5])
    left = [hexlab(c) for c in L["left"]]
    right = [hexlab(c) for c in L.get("right", L["left"])]

    def pick(hues, i):
        if len(hues) == 1:
            return hues[0]
        t = i / max(n - 1, 1) * (len(hues) - 1)
        j = min(int(t), len(hues) - 2)
        return hues[j] + (hues[j + 1] - hues[j]) * (t - j)

    for i in range(n - 1, -1, -1):                     # widest copy first, the narrowest (the spine) last
        sc = s0 + (s1 - s0) * i / max(n - 1, 1)
        sx = sc if axis in ("x", "xy") else 1.0
        sy = sc if axis in ("y", "xy") else 1.0
        w, h = max(1, round(g.width * sx)), max(1, round(g.height * sy))
        m = np.asarray(g.resize((w, h), Image.BILINEAR), float) / 255
        full = np.zeros((H, W))
        x0, y0 = round(cx - w / 2), round(cy - h / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if xa < xb and ya < yb:
            full[ya:yb, xa:xb] = m[ya - y0:yb - y0, xa - x0:xb - x0]
        o = op[0] + (op[1] - op[0]) * i / max(n - 1, 1) if isinstance(op, (list, tuple)) else op
        a = o * fblur(full, edge)
        k = smooth((X - cx) / 3 + 0.5)                  # 0 left of the spine, 1 right of it
        col = pick(left, i)[None, None, :] * (1 - k[..., None]) + pick(right, i)[None, None, :] * k[..., None]
        lab = BLENDS[mode](lab, col, a)
    return lab


def k_image(lab, L, W, H, X, Y):
    x0, y0, x1, y1 = L.get("box", [0, 0, 1, 1])
    bw, bh = round((x1 - x0) * W), round((y1 - y0) * H)
    pic = load_pic(L["src"], bw, bh, L.get("zoom", 1.0))
    al = np.zeros((H, W))
    full = np.zeros_like(lab)
    ox, oy = round(x0 * W), round(y0 * H)
    full[oy:oy + bh, ox:ox + bw] = pic[:H - oy, :W - ox]
    al[oy:oy + bh, ox:ox + bw] = L.get("opacity", 1.0)
    return over(lab, full, al)


def k_blur(lab, L, W, H, X, Y):
    return np.stack([fblur(lab[..., c], L["edge"]) for c in range(3)], -1)


KINDS = {"horizon": k_horizon, "corona": k_corona, "column": k_column, "beam": k_beam, "copies": k_copies,
         "image": k_image, "blur": k_blur}


def ground(spec, W, H, Y):
    g = spec.get("ground", "#121114")
    if isinstance(g, str):
        return np.broadcast_to(hexlab(g), (H, W, 3)).copy()
    if "stops" in g:
        col, _ = ramp(Y / H, g["stops"])
        return col
    if "image" in g:
        return load_pic(g["image"], W, H, g.get("zoom", 1.0))
    raise SystemExit("ground: a hex, {\"stops\": ...} or {\"image\": ...}")


def clip_mask(c, W, H, X, Y):
    """1 inside a layer's clip shape (0 outside), with an edge of c["edge"] px; "outside": true flips it."""
    edge = c.get("edge", 2.0)
    if "circle" in c:
        x, y, r = c["circle"]
        m = step_edge(np.hypot(X - x * W, Y - y * H) - r * W, edge)
    elif "polygon" in c:
        im = Image.new("L", (W * 2, H * 2), 0)
        ImageDraw.Draw(im).polygon([(px * W * 2, py * H * 2) for px, py in c["polygon"]], fill=255)
        m = fblur(np.asarray(im.resize((W, H), Image.BOX), float) / 255, edge)
    else:
        raise SystemExit('clip: {"circle": [x, y, r]} or {"polygon": [[x, y], ...]}')
    return 1 - m if c.get("outside") else m


GRAIN = {"ground": 0.8, "light": 0.55, "vary": 0.5, "scale": 0.12}


def grain_by_tone(Lp, w):
    """How strong the grain is at each pixel's lightness, as a print's is: fullest in the midtones, a little weaker in
    the darks and on paper, and fading out over the light's pale core and a white base (w: how much of the pixel is
    light, not ground). Round 1's even grain read "blind to luminance" and "coarse speckle ... even the base the
    designer leaves pure white"."""
    tone = 0.7 + 0.3 * bell((Lp - 0.55) / 0.45)
    return tone * (1 - w * smooth((Lp - 0.86) / 0.1))


def render(spec):
    W, H = spec.get("size", [1080, 1527])
    Y, X = np.mgrid[:H, :W].astype(float) + 0.5
    lab = ground(spec, W, H, Y)
    g0 = lab.copy()
    for L in spec.get("layers", []):
        if L["kind"] not in KINDS:
            raise SystemExit(f"unknown kind {L['kind']}: one of {', '.join(KINDS)}")
        new = KINDS[L["kind"]](lab, dict(L, _seed=spec.get("seed", 7)), W, H, X, Y)
        if L.get("clip"):
            m = clip_mask(L["clip"], W, H, X, Y)[..., None]
            new = lab * (1 - m) + new * m
        lab = new
    rgb = lin_to_srgb(lab_to_lin(lab)) * 255
    rng = np.random.default_rng(spec.get("seed", 7))
    gr = spec.get("grain", GRAIN)
    if gr:
        # the print's noise: monochrome, clumped over about 1.5 px, its sigma set per surface (the quiet ground, the
        # light) and by lightness, so no one even noise lies over everything; the type is live HTML above it and
        # stays clean
        w = smooth(np.linalg.norm(lab - g0, axis=-1) / 0.06)
        sig = float(gr.get("ground", GRAIN["ground"])) * (1 - w) + float(gr.get("light", GRAIN["light"])) * w
        sig = sig * grain_by_tone(np.clip(lab[..., 0], 0, 1), w)
        n = fblur(rng.standard_normal((H, W)), 2.0)
        n = n / max(float(n.std()), 1e-9)
        vary = float(gr.get("vary", GRAIN["vary"]))
        if vary > 0:
            # uneven, as a print's is: the noise's strength drifts slowly across the sheet (its mean kept), stronger
            # in some places than others, the places moved by the seed. One even grain read as "applied" (proof 3)
            sc = float(gr.get("scale", GRAIN["scale"])) * W
            p = int(3 * sc)                      # drawn past the sheet and cropped, so no edge runs stronger
            z = fblur(rng.standard_normal((H + 2 * p, W + 2 * p)), sc)[p:p + H, p:p + W]
            z = (z - z.mean()) / max(float(z.std()), 1e-9)
            sig = sig * np.exp(vary * z - vary * vary / 2)
        rgb = rgb + (n * sig)[..., None]
    rgb = rgb + (rng.random(rgb.shape) - rng.random(rgb.shape)) * 0.5     # triangular dither under half a level
    return Image.fromarray(np.uint8(np.clip(np.round(rgb), 0, 255)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    base = Path(a.spec).resolve().parent
    for L in spec.get("layers", []):
        for key in ("src",):
            if key in L and not Path(L[key]).is_absolute():
                L[key] = str(base / L[key])
        if isinstance(L.get("body"), dict) and not Path(L["body"]["image"]).is_absolute():
            L["body"]["image"] = str(base / L["body"]["image"])
    g = spec.get("ground")
    if isinstance(g, dict) and "image" in g and not Path(g["image"]).is_absolute():
        g["image"] = str(base / g["image"])
    im = render(spec)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.out)
    if a.preview:
        p = im.resize((780, round(im.height * 780 / im.width)), Image.LANCZOS)
        Path(a.preview).parent.mkdir(parents=True, exist_ok=True)
        p.save(a.preview)
    print(f"{a.out}: {im.width} x {im.height}")


if __name__ == "__main__":
    main()
