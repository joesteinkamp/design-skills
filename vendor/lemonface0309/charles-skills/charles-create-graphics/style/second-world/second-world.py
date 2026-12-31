#!/usr/bin/env python3
"""Second world: the sheet's picture, made in two steps from our own pictures. First a travel photograph; then the
page, made from it by an image editor: the photograph stops along its own content above bare cream paper, and a tiny
pen figure on the paper does one thing to it. The caption is live type on the sheet (template/poster.html), never in
the picture.

    python3 -I second-world.py photo <piece>/pic --prompt "<the scene, the camera, the light>" [--to 0.62]
        Writes the photograph's request into <piece>/pic/specs.json (GPT Image 2.6, about $0.25). --to is how far
        down the sheet the photograph may reach at most (0.48 to 0.72): it sets the picture's shape. Send it with
        this session's image model and save the picture as photo.png beside it.
    python3 -I second-world.py stage <piece>/pic/photo.png --to 0.62 [--focus 0.5]
        The page before the edit (stage.png beside it): the photograph across the top, cut straight at --to, and
        warm cream paper below. --focus is the point of the photograph (0 top, 1 bottom) kept when it must be
        cropped. A --to taller than the photograph's own enlarges it and crops its sides (it says so).
    python3 -I second-world.py world <piece>/pic/stage.png --edge "<where it stops>" --act "<the drawing>" [--curl]
        Writes the edit's request into specs.json beside the stage (GPT Image 2.6's editor, about $0.20, 2160 x 2880).
        Send it with this session's image model, given only the stage, and save the picture as world.png beside it.
        --name world2 asks again under a new name. --raw takes the photograph itself instead of the stage and lets
        the editor lay out the page: a fallback when a cut that should follow an outline keeps coming out straight
        (it may reframe the photograph).
    python3 -I second-world.py read <piece>/pic/world.png [--curl]
        Measures the page against the set and prints PROBLEM lines: where the photograph stops, whether its cut
        follows its content (never straight for more than 0.13 of the width) along dark things, the photograph's
        darks and colour, the paper and any shadow under the edge, the drawing's size, reach, line and ink, writing,
        and the bare paper beside the drawing for the caption. --curl is kept for the record only: the set's one
        curl is another maker's, and the look doesn't use it.
    python3 -I second-world.py erase <piece>/pic/world.png --box X0,Y0,X1,Y1 [--box ...]
        Paints a region (fractions of the page) back to bare paper, with the paper's own tooth: a word or a stray
        mark the editor drew. Keeps the original as world-before-erase.png.
    python3 -I second-world.py fix <piece>/pic/world.png [--paper '#F2EAD8'] [--tooth 3.0]
        The photograph's darks and colour to the set's (a generated one opens its shadows and runs hot), the paper to
        the set's cream and its fibre (the editor's is too clean; seeded by the page, so no two pieces share it), the
        pen to the set's warm black. Keeps the original as <page>-before-fix.png; a second run changes nothing more.

Everything is measured on the five pieces of the set that stop along their own content, and given as shares of the
sheet, so a sheet of any shape takes the same rules (--sheet W:H; the default is the test sheet's, the set's 3:4).
"""
import argparse, base64, io, json, math, os, pathlib, random, sys, zlib

import numpy as np
from PIL import Image, ImageFilter

PAPER = (241, 234, 217)          # #F1EAD9, oklch(0.935 0.020 85): the set's median paper
TEST_SHEET = "3:4"               # the set's shape, kept for the blind rounds; any W:H works (--sheet)
GEN = "openai/gpt-image-2.6/flare/text-to-image"
EDIT = "openai/gpt-image-2.6/flare/edit"


def ceil16(v):
    return int(math.ceil(v / 16.0) * 16)


def floor16(v):
    return int(v // 16 * 16)


def sizes(sheet):
    """The stage (long side 2048) and the page the editor returns (short side 2160, the kit's 2x render of a sheet
    whose short side is 1080; at most 3840 a side and 8.29 MP; sides in 16s) for a sheet shape "W:H". The test
    sheet, 3:4: stage 1536 x 2048, page 2160 x 2880."""
    w, h = (float(v) for v in sheet.split(":"))
    a = w / h
    sW, sH = (2048 * a, 2048) if a <= 1 else (2048, 2048 / a)
    pW, pH = (2160, 2160 / a) if a <= 1 else (2160 * a, 2160)
    k = min(1.0, math.sqrt(8.29e6 / (pW * pH)), 3840 / max(pW, pH))
    return (floor16(sW), floor16(sH)), (floor16(pW * k), floor16(pH * k))


def load_specs(folder):
    p = pathlib.Path(folder) / "specs.json"
    return p, (json.loads(p.read_text()) if p.exists() else {})


# ---- photo ----
PHOTO_TAIL = (" An ordinary phone snapshot a visitor took from where they stood, not a postcard or a stock photograph: "
              "natural colours as a phone records them, real light, shadows that go truly dark where the light doesn't "
              "reach, a clean smooth sky, everything sharp, no HDR, no film grain, no filter, no vignette, no sun star "
              "and no lens flare. No leaves or branches tucked into the corners to frame it. Nobody close to the "
              "camera. No text, no signs, no watermark, no border.")


def cmd_photo(a):
    folder = pathlib.Path(a.folder)
    folder.mkdir(parents=True, exist_ok=True)
    if not 0.48 <= a.to <= 0.72:
        sys.exit("--to is how far down the sheet the photograph may reach: 0.48 to 0.72 (the set: 0.43 to 0.72)")
    (SW, SH), _ = sizes(a.sheet)
    w, h = SW, ceil16(a.to * SH)
    path, specs = load_specs(folder)
    prompt = a.prompt.strip().rstrip(".") + "." + PHOTO_TAIL + f" Landscape, {w} x {h}."
    specs[a.name] = {"prompt": prompt, "width": w, "height": h, "endpoint": GEN, "quality": "high", "cost": 0.25}
    path.write_text(json.dumps(specs, indent=1, ensure_ascii=False))
    print(f'{path}: "{a.name}", {w} x {h} (about $0.25). Send it with this session\'s image model and save the '
          f'picture as {a.name}.png beside it')


# ---- stage ----
def paper_field(w, h, seed=7):
    """Warm cream paper with the set's faint tooth: a soft mottle 10 to 30 px across and a fine grain, about 1.3
    grey levels in all (the set's flat paper: sigma 0.7 to 3.2, most 1.1 to 1.4)."""
    rng = np.random.default_rng(seed)
    base = np.array(PAPER, np.float32)[None, None, :]
    lo = rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)
    lo = np.asarray(Image.fromarray(lo).resize((w, h), Image.BICUBIC), np.float32)
    fine = rng.normal(0, 1, (h, w)).astype(np.float32)
    field = base + (lo * 1.0 + fine * 0.7)[..., None]
    return Image.fromarray(np.clip(field, 0, 255).astype(np.uint8), "RGB")


def cmd_stage(a):
    src = Image.open(a.photo).convert("RGB")
    (W, H), _ = sizes(a.sheet)
    bottom = int(round(a.to * H))
    s = W / src.width
    if src.height * s < bottom:
        s = bottom / src.height
        print(f"note: the photograph is too short for --to {a.to:.2f}: it is enlarged {s * src.width / W:.2f}x and "
              f"{1 - W / (s * src.width):.0%} of its width is cropped from the sides (make it with photo --to {a.to:.2f})")
    im = src.resize((int(round(src.width * s)), int(round(src.height * s))), Image.LANCZOS)
    x0 = (im.width - W) // 2
    spare = im.height - bottom
    y0 = int(round(spare * a.focus))
    im = im.crop((x0, y0, x0 + W, y0 + bottom))
    page = paper_field(W, H)
    page.paste(im, (0, 0))
    out = pathlib.Path(a.out) if a.out else pathlib.Path(a.photo).with_name("stage.png")
    page.save(out)
    print(f"{out}: the photograph down to {a.to:.2f} of the sheet's height, paper below")


# ---- world ----
INTRO_STAGED = "Edit this page. It is a colour photograph across the top and flat blank warm cream paper below it."
INTRO_RAW = ("Make a {shape} page from this photograph. Lay it across the top of the page, full width, keeping its "
             "scene, framing, colours and light; the rest of the page below it is flat blank warm cream paper.")
# The person's solid black follows the set's own count (the hair on 2 of 5, a hat's band on 1, the shoes on 2, none on
# 1), so A names the part, if any. Untested: the round that proved this tool asked for solid hair and shoes on every
# figure, and its critics named the filled shoes.
EDIT_FRAME = """{intro}

1. The photograph's lower edge: {edge} Keep that thing and everything above it; everything of the photograph below its lower outline goes, leaving only the same flat cream paper. Cut it like a print trimmed with small sharp scissors around that outline: one crisp clean edge that goes in and out with every shape along it (each bush, rock, tuft, trunk, post or pier), never a straight line for more than a tenth of the page's width, with no fade, no torn fibres, no white border and no shadow under it{curl_note}. Above that edge keep the photograph exactly as it is: the same scene, framing, colours and light.

2. On the paper, draw this: {act} Draw it as a quick, sure sketch with one thin warm-black felt-tip pen, every line about 3 px wide at this size. A person is tiny, {fig} of the page's height from head to feet: an open circle for the head, a simple outline body with the clothes left the colour of the paper, solid black only on a small part named above, at most two (the hair, a hat's band or the shoes); otherwise outline only, the shoes too. Where a drawn line carries on something in the photograph, it starts exactly on the photograph's edge. No shading, no hatching, no grey or coloured fills, no shadow under anyone's feet, no ground drawn under anyone unless it is asked for.{reach}{curl}

3. Leave the rest of the paper empty: no words, letters, numbers or signature, no border, no other drawings, marks or doodles. The paper stays one even warm cream with only a faint paper tooth, the same from top to bottom."""

REACH = (" The drawing reaches from the photograph's edge down to about 78% of the page's height (the person, or the "
         "far end of what they hold, is there), so it bridges the paper between them; below it the paper stays bare.")
CURL = (" Where the person lifts it, the photograph's edge curls up off the paper like the corner of a page, showing "
        "a thin pale band of its back, and only there a soft grey shadow falls on the paper under the lift.")


def cmd_world(a):
    stage = pathlib.Path(a.stage)
    im = Image.open(stage).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=94)
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    sw_, sh_ = (float(v) for v in a.sheet.split(":"))
    r = min(sw_, sh_) / sh_                      # the person: 7.4 to 9.9% of the short side (the set: 7 to 11%)
    fig = f"{round(8 * r)} to {round(10.7 * r)}%"
    shape = f"{a.sheet} " + ("portrait" if sh_ > sw_ else "landscape" if sw_ > sh_ else "square")
    prompt = EDIT_FRAME.format(intro=INTRO_RAW.format(shape=shape) if a.raw else INTRO_STAGED, edge=a.edge.strip(),
                               act=a.act.strip(), fig=fig,
                               curl=CURL if a.curl else "", reach="" if a.curl else REACH,
                               curl_note=" except where it curls up" if a.curl else "")
    path, specs = load_specs(stage.parent)
    _, (OW, OH) = sizes(a.sheet)
    specs[a.name] = {"prompt": prompt, "endpoint": EDIT, "cost": 0.20,
                     "extra": {"image_urls": [uri], "image_size": {"width": OW, "height": OH},
                               "quality": "high", "output_format": "png"}}
    path.write_text(json.dumps(specs, indent=1, ensure_ascii=False))
    print(f'{path}: "{a.name}" edits {stage.name} into the page, {OW} x {OH} (about $0.20). Send it with this '
          f'session\'s image model, given only {stage.name}, and save the picture as {a.name}.png beside it')


# ---- colour ----
def oklab(rgb):
    """rgb: uint8 array (..., 3) -> OKLab float array (..., 3)."""
    c = rgb.astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    l = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def lch(lab):
    return float(lab[0]), float(math.hypot(lab[1], lab[2])), float(math.degrees(math.atan2(lab[2], lab[1])) % 360)


def hexof(rgb):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)


# ---- masks (Pillow only) ----
def to_img(mask):
    # a copy: Pillow 13 shares the array's buffer, and a flood fill on the shared image changes nothing
    return Image.fromarray((mask.astype(np.uint8) * 255), "L").copy()


def to_mask(im):
    return np.asarray(im) > 127


def erode(mask, size):
    return to_mask(to_img(mask).filter(ImageFilter.MinFilter(size)))


def dilate(mask, size):
    return to_mask(to_img(mask).filter(ImageFilter.MaxFilter(size)))


def from_top(mask):
    """The part of mask joined to the page's top row."""
    from PIL import ImageDraw
    im = to_img(mask)
    w = im.width
    px = im.load()
    # seeds across the top third, a few rows down (the opening's filters blank the border rows): a pale sky can be as
    # light as the paper, so the photograph is found by whatever it holds below the sky
    for y in range(6, int(0.35 * im.height), 8):
        for x in range(0, w, 3):
            if px[x, y] == 255:
                ImageDraw.floodfill(im, (x, y), 128)
    return np.asarray(im) == 128


def components(mask, min_area=4):
    """8-connected parts of a sparse mask: list of (area, x0, y0, x1, y1)."""
    ys, xs = np.nonzero(mask)
    seen = np.zeros(mask.shape, bool)
    h, w = mask.shape
    out = []
    for y, x in zip(ys.tolist(), xs.tolist()):
        if seen[y, x]:
            continue
        stack = [(y, x)]
        seen[y, x] = True
        area, x0, y0, x1, y1 = 0, x, y, x, y
        while stack:
            cy, cx = stack.pop()
            area += 1
            x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
            for dy in (-1, 0, 1):
                ny = cy + dy
                if ny < 0 or ny >= h:
                    continue
                for dx in (-1, 0, 1):
                    nx = cx + dx
                    if 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if area >= min_area:
            out.append((area, x0, y0, x1, y1))
    return out


def biggest_rect(free):
    """The largest all-True rectangle in a 2D bool grid: (area, x0, y0, x1, y1), inclusive cells."""
    h, w = free.shape
    heights = [0] * w
    best = (0, 0, 0, 0, 0)
    for y in range(h):
        row = free[y]
        for x in range(w):
            heights[x] = heights[x] + 1 if row[x] else 0
        stack = []
        for x in range(w + 1):
            cur = heights[x] if x < w else 0
            start = x
            while stack and stack[-1][1] >= cur:
                sx, sh = stack.pop()
                area = sh * (x - sx)
                if area > best[0]:
                    best = (area, sx, y - sh + 1, x - 1, y)
                start = sx
            stack.append((start, cur))
    return best


# ---- read ----
def measure(path, curl=False, quiet=False):
    full = Image.open(path).convert("RGB")
    # measured with the sheet's short side at 1080 px, whatever its shape: every px below is a 1080th of it
    k = 1080 / min(full.size)
    sheet = full.resize((round(full.width * k), round(full.height * k)), Image.LANCZOS)
    rgb = np.asarray(sheet)
    lab = oklab(rgb)
    H, W = lab.shape[:2]
    L = lab[..., 0]
    C = np.hypot(lab[..., 1], lab[..., 2])
    res, problems = {}, []

    # the paper: the bottom band's light pixels
    band = lab[int(0.88 * H):int(0.97 * H), int(0.04 * W):int(0.96 * W)].reshape(-1, 3)
    band = band[band[:, 0] > 0.75]
    paper = np.median(band, 0)
    pL, pC, ph = lch(paper)
    prgb = np.median(rgb[int(0.88 * H):int(0.97 * H), int(0.04 * W):int(0.96 * W)].reshape(-1, 3), 0)
    res["paper"] = {"hex": hexof(prgb), "L": round(pL, 3), "C": round(pC, 3), "h": round(ph)}
    if not (0.905 <= pL <= 0.955 and 0.013 <= pC <= 0.029 and 70 <= ph <= 92):
        problems.append(f"the paper is oklch({pL:.3f} {pC:.3f} {ph:.0f}): the set's is warm cream, L 0.908 to 0.952, "
                        "chroma 0.015 to 0.027, hue 73 to 89 (never white, grey, pink or yellow). Bring it there: "
                        f"fix {path} --paper '#F2EAD8'")

    # the photograph: everything unlike the paper that hangs from the top edge, thin pen lines opened away
    dE = np.sqrt(((lab - paper[None, None, :]) ** 2).sum(-1))
    photo = from_top(dilate(erode(dE > 0.05, 7), 7))
    cols = np.where(photo.any(0), H - 1 - np.argmax(photo[::-1], 0), 0)
    edge = cols.astype(np.float32)
    xs = [x for x in range(int(0.02 * W), int(0.98 * W)) if edge[x] > 0]   # columns the photograph reaches
    ev = edge[xs] / H
    at = {f"{f:.1f}": round(float(np.median(edge[max(0, int(f * W) - 5):int(f * W) + 6])) / H, 3)
          for f in (0.1, 0.3, 0.5, 0.7, 0.9)}
    p10, p90 = np.percentile(ev, 10), np.percentile(ev, 90)
    rough = float(np.median(np.abs(np.diff(edge[xs]))))
    kind = "straight" if p90 - p10 < 0.015 else "contour"
    res["edge"] = {"at": at, "mean": round(float(ev.mean()), 3), "min": round(float(ev.min()), 3),
                   "max": round(float(ev.max()), 3), "p10_p90": [round(float(p10), 3), round(float(p90), 3)],
                   "reads_as": kind, "step_px": round(rough, 1)}
    if not 0.48 <= ev.mean() <= 0.68:
        problems.append(f"the photograph stops at {ev.mean():.2f} of the height on average: the set's stop at 0.51 "
                        "to 0.66 on average (0.43 to 0.72 at their highest and lowest points). Stage it again with "
                        "another --to")
    if ev.max() > 0.74:
        problems.append(f"the photograph reaches {ev.max():.2f} of the height: the set's lowest point is 0.71, so "
                        "the paper keeps at least the bottom quarter bare")
    res["edge"]["bleeds"] = {"left": bool(photo[:int(0.4 * H), :3].mean() > 0.5),
                             "right": bool(photo[:int(0.4 * H), -3:].mean() > 0.5)}

    # the cut follows its content everywhere. The set's never stays within 2 px (short side 1080) for more than 0.13
    # of the width (0.04 to 0.13), and even its level cuts spread 0.024 to 0.05 of the height (p10 to p90). A request
    # for a "straight" or "level" cut, or one across open water, comes back ruler-straight (round 1: runs 0.33 to 0.83,
    # the tell both critics named first)
    e_ = edge[xs]
    run, i0 = 0, 0
    for j in range(len(e_)):
        while e_[i0:j + 1].max() - e_[i0:j + 1].min() > 2:
            i0 += 1
        run = max(run, j - i0 + 1)
    res["edge"]["straight_run"] = round(run / W, 3)
    res["edge"]["spread"] = round(float(p90 - p10), 3)
    if run / W > 0.15 or p90 - p10 < 0.02:
        problems.append(f"the cut runs ruler-straight: within 2 px for {run / W:.2f} of the width, spread "
                        f"{p90 - p10:.3f} of the height. The set's never stays straight for more than 0.13 of the width "
                        "and spreads at least 0.024: it goes in and out with every bush, rock, trunk or pier. Ask again "
                        "with the cut along the lower outline of a row of such things, never 'straight', 'level' or "
                        "'across the water'")
    # what the cut runs along is dark: the set's main hand cuts along shaded bushes, trees' feet, a bridge's underside
    # or rocks, L 0.36 to 0.74 below the paper just above the cut, so the edge reads as a silhouette on the cream
    along = [pL - float(L[int(edge[x]) - 9:int(edge[x]) - 2, x].mean())
             for x in range(int(0.03 * W), int(0.97 * W)) if edge[x] >= 12]
    cutdark = float(np.median(along)) if along else 0.0
    res["edge"]["dark_below_paper"] = round(cutdark, 3)
    if cutdark < 0.30:
        problems.append(f"the cut runs along pale things (L {cutdark:.2f} below the paper, at its median just above "
                        "the cut): the set's main hand cuts along dark ones, 0.36 to 0.74 below it (shaded bushes, "
                        "trees' feet, a bridge's underside, rocks). Cut along something darker")
    # the photograph's surface: the set's main hand's darkest 2% at L 0.09 to 0.15 and its most colourful 5% at chroma
    # 0.08 to 0.12. A generated photograph opens its shadows and runs hot (round 1: L 0.26 to 0.32, chroma to 0.164),
    # which critics read as HDR and as a postcard. fix grades it
    region = photo & (np.arange(H)[:, None] < (edge[None, :] - 3))
    if region.sum() > 1000:
        p2_, c95_ = float(np.percentile(L[region], 2)), float(np.percentile(C[region], 95))
        res["photo"] = {"L_p2": round(p2_, 3), "C_p95": round(c95_, 3)}
        if p2_ > 0.17:
            problems.append(f"the photograph's shadows are open (its darkest 2% at L {p2_:.2f}; the set's 0.09 to "
                            f"0.15): an HDR look. fix {path} grades it")
        if c95_ > 0.125:
            problems.append(f"the photograph runs hot (chroma {c95_:.3f} in its most colourful 5%; the set's 0.08 to "
                            f"0.12): a postcard look. fix {path} grades it")

    # just under the edge: no shadow, rim or fade (the set: paper within 0.005 of the far paper from 2 px down),
    # except under a curl, where a soft shadow lies (-0.06 at the edge, -0.03 at 6 px, gone by 15 to 25 px)
    near, mid, far = [], [], []
    ink = L < 0.62
    for x in range(int(0.04 * W), int(0.96 * W), 3):
        e = int(edge[x])
        if e <= 0 or e + 80 >= H or abs(edge[min(W - 1, x + 4)] - edge[max(0, x - 4)]) > 3:
            continue
        if ink[e + 1:e + 80, x].any():
            continue
        near.append(L[e + 2:e + 5, x].mean()); mid.append(L[e + 6:e + 11, x].mean())
        far.append(L[e + 40:e + 75, x].mean())
    if near:
        dn, dm = float(np.median(np.array(near) - np.array(far))), float(np.median(np.array(mid) - np.array(far)))
        res["under_edge"] = {"dL_2_4px": round(dn, 3), "dL_6_10px": round(dm, 3), "columns": len(near)}
        if dn < -0.02 and not curl:
            problems.append(f"a shadow under the photograph's edge (L {dn:+.3f} at 2 to 4 px): the set's flat edges "
                            "cast none. Ask again: 'no shadow under the edge'")
        if dn > 0.015:
            problems.append(f"a light rim along the photograph's edge (L {dn:+.3f}): the set's edges are a clean cut")

    # the drawing on the paper: dark pen ink below the edge
    below = np.arange(H)[:, None] > (edge[None, :] + 4)      # crumbs of the cut itself lie within 4 px
    pen = ink & below
    n = int(pen.sum())
    res["ink"] = {"share_of_paper": round(n / max(1, below.sum()), 4)}
    if n < 40:
        problems.append("no drawing on the paper: the editor left it bare. Ask again with the act said more plainly")
    else:
        parts = sorted(components(pen, 6), reverse=True)
        big = [p for p in parts if p[0] >= 40] or parts[:1]
        bb = [min(p[1] for p in big) / W, min(p[2] for p in big) / H, max(p[3] for p in big) / W,
              max(p[4] for p in big) / H]
        res["ink"]["box"] = [round(float(v), 3) for v in bb]
        res["ink"]["height"] = round(bb[3] - bb[1], 3)
        dark = lab[pen]
        dark = dark[dark[:, 0] <= np.percentile(dark[:, 0], 50)]
        iL, iC, ih = lch(np.median(dark, 0))
        res["ink"]["colour"] = {"L": round(iL, 3), "C": round(iC, 3), "h": round(ih)}
        if iC > 0.05:
            problems.append(f"the drawing is coloured (chroma {iC:.3f}): the set's pen is one warm black, chroma "
                            "under 0.03")
        if iL > 0.36:
            problems.append(f"the pen is pale (L {iL:.2f} at its darkest half): the set's is L 0.17 to 0.30")
        if iL < 0.13:
            problems.append(f"the pen is black (L {iL:.2f} at its darkest half): the set's warm black is L 0.17 to "
                            f"0.30, never #000. Lift it: fix {path}")
        if iC < 0.011:
            problems.append(f"the pen is a neutral black (chroma {iC:.3f}): the set's is warm, chroma 0.014 to 0.024 "
                            f"at hue 70 to 87. Warm it: fix {path}")
        res["ink"]["parts"] = [[a_, round(x0 / W, 3), round(y0 / H, 3), round(x1 / W, 3), round(y1 / H, 3)]
                               for a_, x0, y0, x1, y1 in parts[:8]]
        # letters: small parts in a row
        # (marks hanging just under the edge, reed tips or a post's foot, are the photograph's, never writing)
        small = [p for p in parts if 0.004 * H <= p[4] - p[2] <= 0.022 * H and p[3] - p[1] <= 0.035 * W
                 and p[2] >= edge[min(W - 1, (p[1] + p[3]) // 2)] + 0.02 * H]
        small.sort(key=lambda p: (round((p[2] + p[4]) / 2 / (0.008 * H)), p[1]))
        rows, row = [], []
        for p in small:
            if row and (abs((p[2] + p[4]) / 2 - (row[-1][2] + row[-1][4]) / 2) > 0.008 * H
                        or p[1] - row[-1][3] > 0.03 * W):
                rows.append(row); row = []
            row.append(p)
        if row:
            rows.append(row)
        for r in rows:
            if len(r) >= 5:
                bx = [min(p[1] for p in r) / W, min(p[2] for p in r) / H, max(p[3] for p in r) / W,
                      max(p[4] for p in r) / H]
                problems.append("writing on the paper (%d small marks in a row at x %.2f-%.2f, y %.2f-%.2f): the "
                                "caption is live type, never in the picture. Look at a crop; if it is writing, "
                                "erase it: erase %s --box %.3f,%.3f,%.3f,%.3f"
                                % (len(r), bx[0], bx[2], bx[1], bx[3], path, bx[0] - 0.01, bx[1] - 0.01,
                                   bx[2] + 0.01, bx[3] + 0.01))
        res["ink"]["lowest"] = round(bb[3], 3)
        if res["ink"]["height"] > 0.36:
            problems.append(f"the drawing runs {res['ink']['height']:.2f} of the height: the set's span 0.08 (a figure "
                            "lifting a curl) to 0.34 with their props, the figures 0.05 to 0.08 (0.12 to raised hands)")
        if bb[3] < 0.71:
            problems.append(f"the drawing ends {bb[3]:.2f} of the way down, crowding the edge: the set's reach 0.73 to "
                            "0.86, the person standing on the paper below the edge and joined to it by the prop's long "
                            "line (strings, a ladder, a fishing line, a paint stroke), or under a curl whose edge is "
                            "itself low. Ask again with the person further down the paper and the prop's line longer")
        elif bb[3] > 0.88:
            problems.append(f"the drawing reaches {bb[3]:.2f} of the way down: the set's end by 0.86, the bottom "
                            "seventh of the paper bare")
        # line weight at full size: 2 x area / perimeter, in sheet px; solid black's share
        fl = oklab(np.asarray(full))[..., 0]
        sc = full.width / W
        fbelow = np.arange(full.height)[:, None] > ((edge[np.minimum(np.arange(full.width) / sc, W - 1).astype(int)]
                                                     + 4) * sc)[None, :]
        fpen = (fl < 0.62) & fbelow
        area = fpen.sum()
        inner = erode(fpen, 3)
        perim = area - inner.sum()
        width = 2.0 * area / max(1, perim) / sc
        solid = erode(fpen, 9).sum() / max(1, area)
        res["ink"]["line_px"] = round(float(width), 2)
        res["ink"]["solid_share"] = round(float(solid), 3)
        if width > 3.4:
            problems.append(f"the pen line is heavy (about {width / 10.8:.2f}% of the sheet's short side): the set's "
                            "is 0.14 to 0.24%, with small solid blacks only")
        if solid > 0.30:
            problems.append(f"{solid:.0%} of the ink is solid black: the set's drawings are outline, solid only in "
                            "one or two small parts (the hair, a hat's band or the shoes)")
        # grey fills and colour on the paper, away from the pen
        nearpen = dilate(pen, 5)
        grey = below & ~nearpen & (L > 0.62) & (L < pL - 0.06)
        colour = below & ~nearpen & (C > pC + 0.04)
        gs, cs = grey.sum() / max(1, below.sum()), colour.sum() / max(1, below.sum())
        res["paper_marks"] = {"grey_share": round(float(gs), 4), "colour_share": round(float(cs), 4)}
        if gs > 0.004 and not curl:
            problems.append(f"grey on the paper ({gs:.1%} of it, away from the pen): shading, a grey fill or a "
                            "shadow. The set's paper is bare but for the pen line")
        if cs > 0.002:
            problems.append(f"colour on the paper ({cs:.1%} of it): the set's drawings are one warm black, and "
                            "nothing of the photograph lies below its edge")

        # bare paper for the caption, beside the drawing
        cell = 6
        free = below & ~dilate(pen, 45) & ~dilate(photo, 61)
        free[int(0.86 * H):] = False
        free[:, :int(0.05 * W)] = False
        free[:, int(0.95 * W):] = False
        g = free[:H - H % cell, :W - W % cell].reshape(H // cell, cell, W // cell, cell).all(axis=(1, 3))
        x0p, x1p = int(bb[0] * W) // cell, int(bb[2] * W) // cell
        y1p = int(bb[3] * H) // cell
        zones = {}
        for name, sl in (("left", (slice(None), slice(0, x0p))), ("right", (slice(None), slice(x1p + 1, None))),
                         ("below", (slice(y1p + 1, None), slice(None)))):
            sub = np.zeros_like(g)
            sub[sl] = g[sl]
            a_, cx0, cy0, cx1, cy1 = biggest_rect(sub)
            if a_ and (cx1 - cx0 + 1) * cell >= 0.16 * W and (cy1 - cy0 + 1) * cell >= 0.04 * H:
                zones[name] = [round(cx0 * cell / W, 3), round(cy0 * cell / H, 3), round((cx1 + 1) * cell / W, 3),
                               round((cy1 + 1) * cell / H, 3)]
        # a long thin line across the paper leaves no room outside the drawing's box, yet bare paper beside it
        a_, cx0, cy0, cx1, cy1 = biggest_rect(g)
        if a_ and (cx1 - cx0 + 1) * cell >= 0.16 * W and (cy1 - cy0 + 1) * cell >= 0.04 * H:
            zones["beside"] = [round(cx0 * cell / W, 3), round(cy0 * cell / H, 3), round((cx1 + 1) * cell / W, 3),
                               round((cy1 + 1) * cell / H, 3)]
        res["caption_zones"] = zones
        if res["ink"]["share_of_paper"] < 0.003:
            problems.append(f"the drawing inks {res['ink']['share_of_paper']:.2%} of the paper: too slight to read on "
                            "a phone (round 1's slightest, 0.25 to 0.27%, were called 'shrinking to nothing'). Ask again "
                            "with the person a little larger and the prop's line longer")
        if not zones:
            problems.append("no bare paper beside the drawing wide enough for the caption (0.16 of the width): "
                            "the drawing fills the paper. Ask again with it smaller or nearer one side")

    res["problems"] = problems
    out = pathlib.Path(path).with_name(pathlib.Path(path).stem + "-read.json")
    out.write_text(json.dumps({k: v for k, v in res.items() if not k.startswith("_")}, indent=1))
    res["_edge"] = edge.tolist()
    res["_sheet"] = (W, H)
    if not quiet:
        e = res["edge"]
        print(f"{path}")
        print(f"  paper   {res['paper']['hex']}  oklch({pL:.3f} {pC:.3f} {ph:.0f})")
        print(f"  edge    reads as {e['reads_as']}; stops at " + ", ".join(f"{v:.3f}" for v in e["at"].values())
              + f" (x 0.1 to 0.9); mean {e['mean']:.3f}, highest {e['min']:.3f}, lowest {e['max']:.3f}")
        print(f"  cut     straight for at most {e['straight_run']:.2f} of the width (the set: 0.04 to 0.13), spread "
              f"{e['spread']:.3f} (0.024 to 0.12), along things L {e['dark_below_paper']:.2f} below the paper (0.36 "
              "to 0.74)")
        if "photo" in res:
            print(f"  photo   darkest 2% at L {res['photo']['L_p2']:.2f} (the set: 0.09 to 0.15), most colourful 5% "
                  f"at chroma {res['photo']['C_p95']:.3f} (0.08 to 0.12)")
        if "under_edge" in res:
            u = res["under_edge"]
            print(f"  under   the paper just under the edge: L {u['dL_2_4px']:+.3f} touching it, {u['dL_6_10px']:+.3f}"
                  f" a hair below (0.2 to 0.4% and 0.6 to 0.9% of the short side down), against the paper further down")
        if "box" in res.get("ink", {}):
            i = res["ink"]
            print(f"  drawing x {i['box'][0]:.2f}-{i['box'][2]:.2f}, y {i['box'][1]:.2f}-{i['box'][3]:.2f} "
                  f"({i['height']:.2f} of the height, its props included); line about {i['line_px'] / 10.8:.2f}% of "
                  f"the short side; solid "
                  f"{i['solid_share']:.0%}; pen oklch({i['colour']['L']:.2f} {i['colour']['C']:.3f} "
                  f"{i['colour']['h']})")
            seen = []
            for k_, z in res.get("caption_zones", {}).items():
                if z in seen:
                    continue
                seen.append(z)
                where = "below the drawing" if k_ == "below" else f"{k_} of the drawing"
                print(f"  caption bare paper {where}: left {z[0]:.0%} to {z[2]:.0%}, top {z[1]:.0%} to {z[3]:.0%} "
                      "(shares of the sheet's width and height, as the template's left and top)")
        for p in problems:
            print("PROBLEM " + p)
        print(f"  wrote {out}")
    return res


def cmd_read(a):
    for p in a.pages:
        measure(p, curl=a.curl)


# ---- erase ----
def cmd_erase(a):
    path = pathlib.Path(a.page)
    im = Image.open(path).convert("RGB")
    keep = path.with_name(path.stem + "-before-erase.png")
    if not keep.exists():
        im.save(keep)
    arr = np.asarray(im).copy()
    H, W = arr.shape[:2]
    L = oklab(arr)[..., 0]
    for box in a.box:
        x0, y0, x1, y1 = [float(v) for v in box.split(",")]
        X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
        # the feather lies outside the box asked for, so every pixel inside it is erased (it used to keep 3 px)
        pad = max(3, min(X1 - X0, Y1 - Y0) // 10)
        X0, Y0, X1, Y1 = max(0, X0 - 2 * pad), max(0, Y0 - 2 * pad), min(W, X1 + 2 * pad), min(H, Y1 + 2 * pad)
        bw, bh = X1 - X0, Y1 - Y0
        src = None
        for dy in (bh + 24, -(bh + 24), 2 * bh + 48, -(2 * bh + 48)):
            for dx in (0, bw + 24, -(bw + 24)):
                sx, sy = X0 + dx, Y0 + dy
                if 0 <= sx and sx + bw <= W and 0 <= sy and sy + bh <= H:
                    if (L[sy:sy + bh, sx:sx + bw] > 0.82).all():
                        src = arr[sy:sy + bh, sx:sx + bw].copy()
                        break
            if src is not None:
                break
        if src is None:
            sys.exit(f"no clean paper of {bw} x {bh} px next to the box {box}: erase smaller boxes")
        m = Image.new("L", (bw, bh), 0)
        m.paste(255, (pad, pad, bw - pad, bh - pad))
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(pad / 2)), np.float32)[..., None] / 255.0
        region = arr[Y0:Y1, X0:X1].astype(np.float32)
        arr[Y0:Y1, X0:X1] = np.clip(region * (1 - m) + src.astype(np.float32) * m, 0, 255).astype(np.uint8)
        print(f"erased {box} with the paper from {dx:+d},{dy:+d} px")
    Image.fromarray(arr).save(a.out or path)
    print(f"wrote {a.out or path} (the page before: {keep.name})")

# ---- fix ----
def rgb_of(lab):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                    -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1)
    rgb = np.clip(rgb, 0, 1)
    rgb = np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)
    return np.clip(np.round(rgb * 255), 0, 255).astype(np.uint8)


def blur1d(a, sigma, axis):
    r = max(1, int(3 * sigma + 0.5))
    x = np.arange(-r, r + 1)
    k = np.exp(-x ** 2 / (2 * sigma * sigma))
    k /= k.sum()
    pad = [(0, 0), (0, 0)]
    pad[axis] = (r, r)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), axis, np.pad(a, pad, mode="reflect"))


def fibre(rng, h, w, along, across, axis):
    """Thin streaks: noise blurred `along` px one way and `across` px the other (axis 1: streaks run across)."""
    f = blur1d(blur1d(rng.normal(0, 1, (h, w)).astype(np.float32), along, axis), across, 1 - axis)
    return f / f.std()


def grade(arr, edge_rows, t2=0.10, cmax=0.115):
    """The photograph above its edge to the set's surface (the main hand's four, measured through the blind): its
    darkest 2% down to L t2 at full size (read, at the blind's size, then sees 0.12 to 0.15) when they sit above 0.15,
    by a smooth curve that leaves the midtones where they are, and
    its most colourful 5% down to chroma cmax when they run above 0.12. A second run finds both in range."""
    lab = oklab(arr)
    H = arr.shape[0]
    photo = np.arange(H)[:, None] < (edge_rows[None, :] - 3)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(A, B)
    p2, p50 = float(np.percentile(L[photo], 2)), float(np.percentile(L[photo], 50))
    c95 = float(np.percentile(C[photo], 95))
    out, done = lab.copy(), []
    if p2 > 0.15 and p50 > p2 + 0.05:
        d = p2 - t2
        out[..., 0] = np.where(L <= p2, L * (t2 / p2),
                               np.where(L < p50, L - d * (1 + np.cos(np.pi * (L - p2) / (p50 - p2))) / 2, L))
        done.append(f"shadows L {p2:.2f} -> {t2:.2f}")
    if c95 > 0.12:
        out[..., 1], out[..., 2] = A * (cmax / c95), B * (cmax / c95)
        done.append(f"chroma {c95:.3f} -> {cmax:.3f}")
    if not done:
        return arr, f"photograph in range (L {p2:.2f}, chroma {c95:.3f})"
    new = arr.copy()
    new[photo] = rgb_of(out[photo])
    return new, "photograph graded: " + ", ".join(done)


def cmd_fix(a):
    """The photograph graded to the set's darks and colour (grade), the paper to one of the set's creams with its
    fibre, and the pen to the set's warm black. The paper shift fades out by 0.06 of colour difference from the paper,
    and the pen is warmed only below the photograph's edge."""
    path = pathlib.Path(a.page)
    res = measure(str(path), quiet=True)
    im = Image.open(path).convert("RGB")
    keep = path.with_name(path.stem + "-before-fix.png")
    if not keep.exists():
        im.save(keep)
    arr = np.asarray(im)
    H, W = arr.shape[:2]
    cols = np.array(res["_edge"], np.float32)          # the photograph's lowest row per column, sheet px
    sw, sh = res["_sheet"]
    arr, graded = grade(arr, cols[np.minimum((np.arange(W) * sw) // W, sw - 1).astype(int)] * (H / sh))
    lab = oklab(arr)
    band = lab[int(0.88 * H):int(0.97 * H), int(0.04 * W):int(0.96 * W)].reshape(-1, 3)
    paper = np.median(band[band[:, 0] > 0.75], 0)
    hx = a.paper.lstrip("#")
    target = oklab(np.array([[[int(hx[i:i + 2], 16) for i in (0, 2, 4)]]], np.uint8))[0, 0]
    dE = np.sqrt(((lab - paper) ** 2).sum(-1))
    w = np.clip(1 - dE / 0.06, 0, 1)
    out = lab + w[..., None] * (target - paper)[None, None, :]
    # the pen: dark marks below the edge take the set's warm black's hue and chroma, keeping their lightness
    ys = np.arange(H)[:, None] / H
    below = ys > (cols[np.minimum((np.arange(W) * sw) // W, sw - 1)][None, :] + 4) / sh
    pL = float(target[0])
    t = np.clip((pL - 0.06 - out[..., 0]) / (pL - 0.06 - 0.25), 0, 1) * below
    ink = np.array([0.21, 0.018 * math.cos(math.radians(79)), 0.018 * math.sin(math.radians(79))])
    out[..., 1] = out[..., 1] * (1 - t) + ink[1] * t
    out[..., 2] = out[..., 2] * (1 - t) + ink[2] * t
    # and no darker than the set's: its line's core is L 0.17 to 0.30, never a pure black
    out[..., 0] = np.where(out[..., 0] < ink[0], out[..., 0] + t * (ink[0] - out[..., 0]), out[..., 0])
    changed = (w > 0) | (t > 0)
    new = arr.copy()
    new[changed] = rgb_of(out[changed])
    # the paper's tooth. The editor's paper is cleaner than the set's (probe noise 0.4 once the blind has shrunk it and
    # saved it as JPEG; the set's 0.8 to 2.8). Fibres, never blotches: round 1's mottle read as "soft cloudy blotches
    # instead of fibre", and seeded by the file's name it put the same blotches in the same places on two pages named
    # world3.png. Now seeded by the page's own pixels, thin streaks at two lengths running across (3 of the set's 5) or
    # down (2), a fine grain and only a faint large drift, matched through the blind to the set (grey levels: blotch
    # 0.34 to 0.87, fibre 0.68 to 1.63, grain 0.91 to 2.95; streaks 1.23 to 1.52 across or 0.70 to 0.77 down). On the
    # paper and on everything drawn in its colour, never on the photograph or the pen; not added twice.
    before, added = tooth_of(new), False
    if a.tooth > 0 and before < 0.9:
        seed = zlib.crc32(np.asarray(Image.fromarray(new).resize((64, 64))).tobytes())
        rng = np.random.default_rng(seed)
        axis = 1 if seed % 5 < 3 else 0
        k = a.tooth / 3.0
        grain = blur1d(blur1d(rng.normal(0, 1, (H, W)).astype(np.float32), 0.8, 0), 0.8, 1)
        drift = np.asarray(Image.fromarray(rng.normal(0, 1, (H // 64 + 2, W // 64 + 2)).astype(np.float32))
                           .resize((W, H), Image.BICUBIC), np.float32)
        lum = k * (1.4 * fibre(rng, H, W, 2.5, 0.7, axis) + 0.8 * fibre(rng, H, W, 6.0, 0.9, axis)
                   + 2.0 * grain / grain.std() + 0.6 * drift)
        tint = rng.normal(0, 1, (H, W, 3)).astype(np.float32) * 0.6 * k
        wp = (w * below)[..., None]
        new = np.clip(new.astype(np.float32) + wp * (lum[..., None] + tint), 0, 255).round().astype(np.uint8)
        added = True
    Image.fromarray(new).save(a.out or path)
    print(f"wrote {a.out or path}: paper {hexof(np.median(arr[int(0.88 * H):int(0.97 * H), int(0.04 * W):int(0.96 * W)].reshape(-1, 3), 0))}"
          f" -> {a.paper}, pen warmed below the edge, paper tooth "
          + (f"{before:.2f} -> {tooth_of(new):.2f}" if added else f"{before:.2f}, kept")
          + f" (probe noise at the blind's size and JPEG; the set's 0.8 to 2.8), {graded}. The page before: {keep.name}")


def tooth_of(arr):
    """The paper's grain as the blind will see it: shrunk to the set's size, saved once as JPEG q80, then probe's noise
    (std of the 3x3 high-pass of luma) over the bottom band."""
    k = 1086 / min(arr.shape[:2])                       # the set's short side
    im = Image.fromarray(arr).resize((round(arr.shape[1] * k), round(arr.shape[0] * k)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    g = np.asarray(Image.open(buf).convert("RGB"), np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    h, w_ = g.shape
    b = g[int(0.88 * h):int(0.97 * h), int(0.06 * w_):int(0.94 * w_)]
    pad = np.pad(b, 1, mode="edge")
    m = sum(pad[i:i + b.shape[0], j:j + b.shape[1]] for i in range(3) for j in range(3)) / 9
    return float((b - m)[1:-1, 1:-1].std())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("photo"); p.add_argument("folder"); p.add_argument("--prompt", required=True)
    p.add_argument("--to", type=float, default=0.62); p.add_argument("--name", default="photo")
    s = sub.add_parser("stage"); s.add_argument("photo"); s.add_argument("--to", type=float, default=0.62)
    s.add_argument("--focus", type=float, default=0.5); s.add_argument("--out")
    w = sub.add_parser("world"); w.add_argument("stage"); w.add_argument("--edge", required=True)
    w.add_argument("--act", required=True); w.add_argument("--curl", action="store_true")
    w.add_argument("--raw", action="store_true", help="the input is the photograph itself, not the staged page")
    w.add_argument("--name", default="world")
    for q in (p, s, w):
        q.add_argument("--sheet", default=TEST_SHEET, help="the sheet's shape W:H (the test sheet: 3:4, the set's)")
    r = sub.add_parser("read"); r.add_argument("pages", nargs="+"); r.add_argument("--curl", action="store_true")
    f = sub.add_parser("fix"); f.add_argument("page"); f.add_argument("--paper", default="#F2EAD8")
    f.add_argument("--tooth", type=float, default=3.0, help="the paper's grain, grey levels (0: none)")
    f.add_argument("--out")
    e = sub.add_parser("erase"); e.add_argument("page"); e.add_argument("--box", action="append", required=True)
    e.add_argument("--out")
    a = ap.parse_args()
    {"photo": cmd_photo, "stage": cmd_stage, "world": cmd_world, "read": cmd_read, "erase": cmd_erase,
     "fix": cmd_fix}[a.cmd](a)


if __name__ == "__main__":
    main()
