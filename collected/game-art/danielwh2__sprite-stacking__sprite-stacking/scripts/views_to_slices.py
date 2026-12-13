#!/usr/bin/env python3
"""Turn four orthographic pixel-art views (top, side, front, back) into a sprite-stacking slice sheet.

Works on transparent PNGs and on opaque flat-background sheets (generated or hand-drawn),
in either a 2x2 grid or a 1x4 horizontal row.

Examples:
  python views_to_slices.py sheet.png slices.png --shade 0.25 --preview check.png
  python views_to_slices.py sheet.png slices.png --slices 36 --shade 0.2 --preview check.png --html viewer.html
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def remove_background(rgba: np.ndarray, tol: int = 28) -> np.ndarray:
    """Return RGBA array with transparent background.

    Keeps existing alpha when the sheet is already transparent; otherwise flood-fills
    from the outer border against the median corner color so interior highlights stay intact.
    """
    h, w = rgba.shape[:2]
    if (rgba[..., 3] < 128).mean() > 0.05:
        out = rgba.copy()
        out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
        return out

    rgb = rgba[..., :3].astype(np.int16)
    corners = np.array([rgb[0, 0], rgb[0, w - 1], rgb[h - 1, 0], rgb[h - 1, w - 1]])
    bg = np.median(corners, axis=0)
    close = np.abs(rgb - bg).max(axis=-1) <= tol

    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if close[0, x] and not bg_mask[0, x]:
            bg_mask[0, x] = True
            q.append((0, x))
        if close[h - 1, x] and not bg_mask[h - 1, x]:
            bg_mask[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(1, h - 1):
        if close[y, 0] and not bg_mask[y, 0]:
            bg_mask[y, 0] = True
            q.append((y, 0))
        if close[y, w - 1] and not bg_mask[y, w - 1]:
            bg_mask[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        y, x = q.popleft()
        if y > 0 and close[y - 1, x] and not bg_mask[y - 1, x]:
            bg_mask[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and close[y + 1, x] and not bg_mask[y + 1, x]:
            bg_mask[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and close[y, x - 1] and not bg_mask[y, x - 1]:
            bg_mask[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and close[y, x + 1] and not bg_mask[y, x + 1]:
            bg_mask[y, x + 1] = True
            q.append((y, x + 1))

    out = rgba.copy()
    out[bg_mask, 3] = 0
    out[~bg_mask, 3] = 255
    return out


def find_views(sheet: np.ndarray, order: str = "auto") -> list[np.ndarray]:
    """Locate the four views [top, side, front, back], dropping tiny specks and text labels."""
    solid = sheet[..., 3] >= 128
    h, w = solid.shape
    # Coarse-grid connected components on large sheets (20-40x faster, identical native boxes).
    ds = max(1, min(h, w) // 240)
    if ds > 1:
        ch = (h + ds - 1) // ds
        cw = (w + ds - 1) // ds
        pad_s = np.zeros((ch * ds, cw * ds), dtype=bool)
        pad_s[:h, :w] = solid
        work = pad_s.reshape(ch, ds, cw, ds).any(axis=(1, 3))
    else:
        work = solid
    wh, ww = work.shape
    dilate_steps = max(1, min(4, round(min(wh, ww) / 220))) if ds > 1 else max(2, min(6, round(min(h, w) / 260)))
    grown = work.copy()
    for _ in range(dilate_steps):
        g = grown.copy()
        g[1:] |= grown[:-1]
        g[:-1] |= grown[1:]
        g[:, 1:] |= grown[:, :-1]
        g[:, :-1] |= grown[:, 1:]
        grown = g

    seen = np.zeros_like(grown)
    min_px = max(8, 40 // (ds * ds))
    boxes: list[tuple[int, int, int, int, int]] = []
    for y0, x0 in zip(*np.nonzero(grown)):
        if seen[y0, x0]:
            continue
        stack = [(int(y0), int(x0))]
        seen[y0, x0] = True
        min_x = max_x = int(x0)
        min_y = max_y = int(y0)
        count = 0
        while stack:
            y, x = stack.pop()
            count += 1
            if x < min_x:
                min_x = x
            if x > max_x:
                max_x = x
            if y < min_y:
                min_y = y
            if y > max_y:
                max_y = y
            if y + 1 < wh and grown[y + 1, x] and not seen[y + 1, x]:
                seen[y + 1, x] = True
                stack.append((y + 1, x))
            if y > 0 and grown[y - 1, x] and not seen[y - 1, x]:
                seen[y - 1, x] = True
                stack.append((y - 1, x))
            if x + 1 < ww and grown[y, x + 1] and not seen[y, x + 1]:
                seen[y, x + 1] = True
                stack.append((y, x + 1))
            if x > 0 and grown[y, x - 1] and not seen[y, x - 1]:
                seen[y, x - 1] = True
                stack.append((y, x - 1))
        if count > min_px:
            fx0 = max(0, min_x * ds)
            fy0 = max(0, min_y * ds)
            fx1 = min(w, (max_x + 1) * ds)
            fy1 = min(h, (max_y + 1) * ds)
            boxes.append((fx0, fy0, fx1, fy1, count * ds * ds))

    if not boxes:
        raise ValueError("No foreground drawings found. Check --bg-tol or image alpha.")

    big = max((b[2] - b[0]) * (b[3] - b[1]) for b in boxes)
    boxes = [b for b in boxes if (b[2] - b[0]) * (b[3] - b[1]) >= 0.14 * big]
    # Reading order: cluster into rows by vertical midpoint, then left to right
    row_band = max(1.0, h / 2.2)
    boxes.sort(key=lambda b: (round((b[1] + b[3]) / 2 / row_band), b[0]))

    if len(boxes) != 4:
        summary = [(b[0], b[1], b[2] - b[0], b[3] - b[1]) for b in boxes]
        raise ValueError(
            f"Found {len(boxes)} drawings {summary}, expected 4 (top, side, front, back). "
            "Check spacing between views or adjust --bg-tol."
        )

    views: list[np.ndarray] = []
    for x0, y0, x1, y1, _ in boxes:
        v = sheet[y0:y1, x0:x1].copy()
        ys, xs = np.nonzero(v[..., 3] >= 128)
        v = v[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
        v[..., 3] = np.where(v[..., 3] >= 128, 255, 0)
        views.append(v)

    if order == "reading":
        return views

    # Pick the (top, side) pair whose sizes agree: top length = side length, top width = front
    # width, side height = front height. Aspect alone misreads tall props (trees, towers).
    def err(t: int, s: int) -> float:
        tv, sv = views[t], views[s]
        rest = [views[i] for i in range(4) if i not in (t, s)]
        e = abs(math.log(tv.shape[0] / sv.shape[1]))
        e += sum(abs(math.log(tv.shape[1] / f.shape[1])) + abs(math.log(sv.shape[0] / f.shape[0])) for f in rest) / 2
        return e

    pairs = [(t, s) for t in range(4) for s in range(4) if t != s]
    best = min(err(t, s) for t, s in pairs)
    # ponytail: 0.1 log-tolerance ~ 10% size slack; reading order wins any near-tie
    t, s = next(p for p in pairs if err(*p) <= best + 0.1)
    rest = [views[i] for i in range(4) if i not in (t, s)]
    return [views[t], views[s], rest[0], rest[1]]


def strip_outline(v: np.ndarray, dark: int = 70, contrast_jump: int = 20) -> np.ndarray:
    """Replace 1px dark outer ink contour pixels with their interior neighbor's color,
    without eroding genuine dark silhouette features (tires, barrels, obsidian limbs).
    """
    if dark <= 0:
        return v
    m = v[..., 3] > 0
    pad = np.pad(m, 1)
    # 8-neighbour: an outline pixel in a concave corner (stem under a cap) touches empty space only diagonally
    edge = m & ~(
        pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
        & pad[:-2, :-2] & pad[:-2, 2:] & pad[2:, :-2] & pad[2:, 2:]
    )
    luma = v[..., :3].astype(np.float32).mean(axis=-1)
    line = edge & (luma < dark)
    out = v.copy()
    h, w = m.shape
    for y, x in zip(*np.nonzero(line)):
        px_luma = float(luma[y, x])
        best_col = None
        best_diff = -1.0
        has_dark_interior = False
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not line[yy, xx]:
                diff = float(luma[yy, xx]) - px_luma
                if diff < contrast_jump:
                    has_dark_interior = True
                if diff > best_diff:
                    best_diff = diff
                    best_col = v[yy, xx]
        # Only replace if an interior neighbor is genuinely brighter (a drawn ink outline),
        # never when the pixel borders its own solid dark material (e.g. rubber tire or black hull).
        if best_col is not None and not has_dark_interior and best_diff >= contrast_jump:
            out[y, x] = best_col
    return out


def check_view_alignment(views: list[np.ndarray], tol: float = 0.14) -> list[str]:
    """Flag proportion disagreements between [top, side, front, back] before carving stretches them."""
    top, side, front, back = views
    warns: list[str] = []
    checks = (
        ("TOP length vs SIDE length", top.shape[0], side.shape[1]),
        ("TOP width vs FRONT width", top.shape[1], front.shape[1]),
        ("TOP width vs BACK width", top.shape[1], back.shape[1]),
        ("SIDE height vs FRONT height", side.shape[0], front.shape[0]),
        ("SIDE height vs BACK height", side.shape[0], back.shape[0]),
    )
    for label, a, b in checks:
        hi = max(a, b, 1)
        diff = abs(a - b) / hi
        if diff > tol:
            warns.append(f"{label} disagree by {diff * 100:.0f}% ({a} vs {b} px)")
    return warns


def one_palette(views: list[np.ndarray], n: int) -> list[np.ndarray]:
    """Quantize all four views onto one shared palette of n colors without dithering."""
    if n <= 0:
        return views
    px = np.concatenate([v[v[..., 3] > 0][:, :3] for v in views])
    px = np.unique(px // 6 * 6 + 3, axis=0).astype(np.uint8)
    pal_img = Image.fromarray(px.reshape(1, -1, 3)).quantize(
        min(n, len(px)), method=Image.MEDIANCUT, dither=Image.NONE
    )
    k = min(n, len(px))
    pal = np.array(pal_img.getpalette()[: k * 3]).reshape(-1, 3)
    out: list[np.ndarray] = []
    for v in views:
        q = v.copy()
        rgb = v[..., :3].astype(np.int32)
        dist = ((rgb[..., None, :] - pal[None, None, :, :]) ** 2).sum(-1)
        q[..., :3] = pal[dist.argmin(-1)]
        out.append(q)
    return out


def fit(v: np.ndarray, w: int, h: int) -> np.ndarray:
    return np.array(Image.fromarray(v).resize((max(1, w), max(1, h)), Image.NEAREST))


def edge_colour(view: np.ndarray, row: int, i: int):
    xs = np.nonzero(view[row, :, 3])[0]
    return None if len(xs) == 0 else view[row, min(max(i, int(xs[0])), int(xs[-1])), :3]


def match_top(top: np.ndarray, side: np.ndarray) -> str:
    """Return 'down' or 'up' so dark cabin/window pixels sit over the tallest span of the side view."""
    tall = (side[..., 3] > 0).sum(0)
    tall = np.interp(np.linspace(0, len(tall) - 1, top.shape[0]), np.arange(len(tall)), tall)
    tall_mask = tall >= 0.8 * tall.max()
    dark = ((top[..., :3].astype(int).sum(-1) < 240) & (top[..., 3] > 0)).mean(1)
    return "down" if (dark * tall_mask).sum() >= (dark[::-1] * tall_mask).sum() else "up"


def _edge_row(view: np.ndarray, row: int, length: int) -> np.ndarray | None:
    xs = np.nonzero(view[row, :, 3])[0]
    if len(xs) == 0:
        return None
    idx = np.clip(np.arange(length), int(xs[0]), int(xs[-1]))
    return view[row, idx, :3]


def bevel_occ(occ: np.ndarray, passes: int = 1) -> np.ndarray:
    """Chamfer harsh 3-axis outer box corners while preserving flat faces and thin 1-2px features."""
    out = occ.copy()
    for _ in range(max(0, int(passes))):
        p = np.pad(out, 1, mode="constant", constant_values=False)
        xm, xp = p[1:-1, 1:-1, :-2], p[1:-1, 1:-1, 2:]
        ym, yp = p[1:-1, :-2, 1:-1], p[1:-1, 2:, 1:-1]
        zm, zp = p[:-2, 1:-1, 1:-1], p[2:, 1:-1, 1:-1]
        miss_x = ~xm | ~xp
        miss_y = ~ym | ~yp
        miss_z = ~zm | ~zp
        n6 = xm.astype(np.uint8) + xp + ym + yp + zm + zp
        # Solid 3-axis box corner has 3 occupied 6-neighbors; thin posts (1) and fins (2) stay intact.
        out &= ~(out & miss_x & miss_y & miss_z & (n6 >= 3))
    return out


def carve(
    top: np.ndarray,
    side: np.ndarray,
    front: np.ndarray,
    back: np.ndarray,
    shade: float = 0.0,
    round_: bool = False,
    bevel: int = 0,
) -> np.ndarray:
    """Visual-hull carve into slices [z, y, x, rgba], z=0 on the ground."""
    L, W = top.shape[:2]
    H = side.shape[0]
    top_mask = top[..., 3] > 0
    occ = np.zeros((H, L, W), dtype=bool)
    yy_grid = xx_grid = None
    for z in range(H):
        r = H - 1 - z
        along = side[r, :, 3] > 0
        across = (front[r, :, 3] > 0) | (back[r, :, 3] > 0)
        occ[z] = top_mask & along[:, None] & across[None, :]
        if round_ and along.any() and across.any():
            # Lathe: clip the row to the ellipse its side and front spans describe. The hull alone
            # gives (widest top disk) & (square), so a tower narrower than its base carves square.
            ys, xs = np.nonzero(along)[0], np.nonzero(across)[0]
            if not (along[ys[0] : ys[-1] + 1].all() and across[xs[0] : xs[-1] + 1].all()):
                continue  # a gap in the row means separate posts, ropes or legs: keep them square
            if yy_grid is None:
                yy_grid, xx_grid = np.mgrid[0:L, 0:W]
            ry, rx = (ys[-1] - ys[0]) / 2 + 0.5, (xs[-1] - xs[0]) / 2 + 0.5
            occ[z] &= ((yy_grid - (ys[0] + ys[-1]) / 2) / ry) ** 2 + ((xx_grid - (xs[0] + xs[-1]) / 2) / rx) ** 2 < 1

    if bevel > 0:
        occ = bevel_occ(occ, passes=bevel)

    vol = np.zeros((H, L, W, 4), dtype=np.uint8)
    covered = np.zeros((L, W), dtype=bool)
    ix = np.arange(W)[None, :].repeat(L, 0)
    iy = np.arange(L)[:, None].repeat(W, 1)
    top_rgb = top[..., :3]

    for z in range(H - 1, -1, -1):
        r = H - 1 - z
        above = covered.copy()
        o = occ[z]
        covered |= o
        if not o.any():
            continue
        d = np.stack(
            [
                ix - np.maximum.accumulate(np.where(~o, ix, -1), axis=1),
                np.minimum.accumulate(np.where(~o, ix, W)[:, ::-1], axis=1)[:, ::-1] - ix,
                iy - np.maximum.accumulate(np.where(~o, iy, -1), axis=0),
                np.minimum.accumulate(np.where(~o, iy, L)[::-1], axis=0)[::-1] - iy,
            ]
        )
        face, depth = d.argmin(0), d.min(0)
        # Higher slices within 2px, corners included: views disagree by 1-2px at colour boundaries.
        pad_a = np.pad(above, 2)
        near_above = np.zeros_like(above)
        for dy in range(5):
            for dx in range(5):
                near_above |= pad_a[dy : dy + L, dx : dx + W]

        # Vectorized per-voxel colouring (matches scalar carve logic exactly)
        is_steep_step = (~above) & (depth <= 2) & near_above
        use_top = (~above) & (~is_steep_step)
        if z + 1 < H:
            use_above = above & (depth > 2) & (vol[z + 1, :, :, 3] > 0)
        else:
            use_above = np.zeros((L, W), dtype=bool)

        side_row = _edge_row(side, r, L)
        back_row = _edge_row(back, r, W)
        front_row = _edge_row(front, r, W)

        edge_rgb = top_rgb.copy()
        if side_row is not None:
            m = face < 2
            edge_rgb[m] = np.broadcast_to(side_row[:, None, :], (L, W, 3))[m]
        if back_row is not None:
            m = face == 2
            edge_rgb[m] = np.broadcast_to(back_row[None, :, :], (L, W, 3))[m]
        if front_row is not None:
            m = face > 2
            edge_rgb[m] = np.broadcast_to(front_row[None, :, :], (L, W, 3))[m]

        slice_rgb = np.where(use_top[..., None], top_rgb, edge_rgb)
        if z + 1 < H:
            slice_rgb = np.where(use_above[..., None], vol[z + 1, :, :, :3], slice_rgb)

        if shade:
            shade_mask = (above | is_steep_step) & (depth <= 2) & o
            if shade_mask.any():
                factor = 1.0 - shade * (1.0 - z / max(H - 1, 1)) - shade * 0.4
                shaded = np.clip(slice_rgb[shade_mask].astype(float) * factor, 0, 255).astype(np.uint8)
                slice_rgb = slice_rgb.copy()
                slice_rgb[shade_mask] = shaded

        vol[z, o, :3] = slice_rgb[o]
        vol[z, o, 3] = 255
    return vol


def views_to_slices(
    sheet: np.ndarray,
    *,
    slices: int | None = None,
    top_nose: str = "auto",
    side_nose: str = "left",
    order: str = "auto",
    colours: int = 24,
    shade: float = 0.2,
    dark_thresh: int = 70,
    bg_tol: int = 28,
    round_: bool = False,
    bevel: int = 0,
    warnings_out: list[str] | None = None,
) -> tuple[np.ndarray, list[np.ndarray]]:
    clean = remove_background(sheet, tol=bg_tol)
    raw_views = find_views(clean, order=order)
    if warnings_out is not None:
        warnings_out.extend(check_view_alignment(raw_views))
    top, side, front, back = raw_views

    if side_nose == "left":
        side_aligned = side[:, ::-1]
    else:
        side_aligned = side

    # Determine target pixel grid (L, W, H)
    raw_h = side.shape[0]
    if slices is None:
        # Auto-downscale high-res AI sheets while leaving native pixel art untouched
        target_h = 36 if raw_h > 64 else raw_h
    elif slices == 0:
        target_h = raw_h
    else:
        target_h = slices

    if target_h != raw_h:
        L = max(4, round(target_h * side.shape[1] / side.shape[0]))
        W = max(4, round(L * top.shape[1] / top.shape[0]))
        H = target_h
        top = fit(top, W, L)
        side_aligned = fit(side_aligned, L, H)
        front = fit(front, W, H)
        back = fit(back, W, H)
    else:
        L, W = top.shape[:2]
        H = max(2, round(side.shape[0] * L / side.shape[1]))
        side_aligned = fit(side_aligned, L, H)
        front = fit(front, W, H)
        back = fit(back, W, H)

    # Back view is seen from behind (+y -> -y), mirror x to match top view's x axis
    back_aligned = back[:, ::-1]

    cleaned = [strip_outline(v, dark=dark_thresh) for v in (top, side_aligned, front, back_aligned)]
    top, side_aligned, front, back_aligned = one_palette(cleaned, colours)

    if top_nose == "auto":
        top_nose = match_top(top, side_aligned)
    if top_nose == "up":
        top = top[::-1]

    vol = carve(top, side_aligned, front, back_aligned, shade=shade, round_=round_, bevel=bevel)
    display_views = [
        top,
        side_aligned[:, ::-1] if side_nose == "left" else side_aligned,
        front,
        back_aligned[:, ::-1],
    ]
    return vol, display_views


def render_stack_image(
    vol: np.ndarray,
    angle_deg: float,
    squash: float = 0.75,
    spacing: float = 1.0,
    shadow: bool = True,
    outline: bool = True,
) -> Image.Image:
    """Render one crisp 1x art-pixel frame of the stacked volume for visual verification."""
    n, h, w = vol.shape[:3]
    diag = int(math.ceil(math.hypot(w, h))) + 8
    lift_max = int(math.ceil((n - 1) * spacing))
    cw = diag + 12
    ch = int(math.ceil(diag * squash)) + lift_max + 16
    cx = cw // 2
    base_y = ch - int(math.ceil(diag * squash / 2)) - 6

    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    canvas = np.zeros((ch, cw, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:ch, 0:cw]
    dx = xx - cx

    if shadow:
        # Union footprint of all slices projected flat on the ground, offset down-right
        footprint = (vol[..., 3] > 0).any(axis=0)
        foot_img = np.zeros((h, w, 4), dtype=np.uint8)
        foot_img[footprint] = (0, 0, 0, 255)
        dy_s = (yy - (base_y + 3)) / squash
        dx_s = (xx - (cx + 2))
        sx = np.rint(dx_s * ca + dy_s * sa + (w - 1) * 0.5).astype(np.int32)
        sy = np.rint(-dx_s * sa + dy_s * ca + (h - 1) * 0.5).astype(np.int32)
        valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
        vy, vx = np.nonzero(valid)
        hit = foot_img[sy[vy, vx], sx[vy, vx], 3] > 0
        canvas[vy[hit], vx[hit]] = (186, 198, 212, 255)

    body = np.zeros((ch, cw, 4), dtype=np.uint8)
    for z in range(n):
        occ_z = vol[z, ..., 3] > 0
        if not occ_z.any():
            continue
        ys_z, xs_z = np.nonzero(occ_z)
        x_lo, x_hi = int(xs_z.min()) - (w - 1) * 0.5, int(xs_z.max()) - (w - 1) * 0.5
        y_lo, y_hi = int(ys_z.min()) - (h - 1) * 0.5, int(ys_z.max()) - (h - 1) * 0.5
        lift_y = round(z * spacing)
        corners_x = [cx + ca * cx0 - sa * cy0 for cx0 in (x_lo, x_hi) for cy0 in (y_lo, y_hi)]
        corners_y = [base_y - lift_y + (sa * cx0 + ca * cy0) * squash for cx0 in (x_lo, x_hi) for cy0 in (y_lo, y_hi)]
        bx0 = max(0, int(math.floor(min(corners_x))) - 1)
        bx1 = min(cw, int(math.ceil(max(corners_x))) + 2)
        by0 = max(0, int(math.floor(min(corners_y))) - 1)
        by1 = min(ch, int(math.ceil(max(corners_y))) + 2)
        if bx0 >= bx1 or by0 >= by1:
            continue
        sub_dx = dx[by0:by1, bx0:bx1]
        sub_dy = (yy[by0:by1, bx0:bx1] - (base_y - lift_y)) / squash
        sx = np.rint(sub_dx * ca + sub_dy * sa + (w - 1) * 0.5).astype(np.int32)
        sy = np.rint(-sub_dx * sa + sub_dy * ca + (h - 1) * 0.5).astype(np.int32)
        valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
        vy, vx = np.nonzero(valid)
        px = vol[z, sy[vy, vx], sx[vy, vx]]
        opaque = px[:, 3] > 0
        body[by0 + vy[opaque], bx0 + vx[opaque]] = px[opaque]

    if outline:
        alpha = body[..., 3] > 0
        pad = np.pad(alpha, 1)
        ring = ~alpha & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        canvas[ring] = (24, 28, 36, 255)

    solid = body[..., 3] > 0
    canvas[solid] = body[solid]
    return Image.fromarray(canvas)


def thin_runs(vol: np.ndarray, min_run: int = 3) -> list[tuple[int, int]]:
    """Slice ranges holding a part with no 2x2 block (a 1px post, rope, antenna or rail) for at
    least min_run slices in a row. Renderers sample each rotated slice per screen pixel, so such a
    part drops between pixels at some angles and blinks in and out as the stack turns."""
    thin = []
    for s in vol[..., 3] > 0:
        b = s[:-1, :-1] & s[1:, :-1] & s[:-1, 1:] & s[1:, 1:]
        block = np.zeros_like(s)
        for dy in (0, 1):
            for dx in (0, 1):
                block[dy : dy + b.shape[0], dx : dx + b.shape[1]] |= b
        seen, found = np.zeros_like(s), False
        for y0, x0 in zip(*np.nonzero(s)):
            if seen[y0, x0] or found:
                continue
            stack, seen[y0, x0], solid = [(y0, x0)], True, False
            while stack:
                y, x = stack.pop()
                solid |= bool(block[y, x])
                for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= yy < s.shape[0] and 0 <= xx < s.shape[1] and s[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
            found = not solid
        thin.append(found)
    runs, start = [], None
    for z, t in enumerate(thin + [False]):
        if t and start is None:
            start = z
        elif not t and start is not None:
            if z - start >= min_run:
                runs.append((start, z - 1))
            start = None
    return runs


def build_preview(vol: np.ndarray, views: list[np.ndarray], out_path: Path) -> None:
    """Save a crisp visual check sheet: 4 views + 1:1 light/dark delivery tiles + exploded + 8-angle 360° sweep."""
    sweep_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    sweep = [(f"{a} deg", render_stack_image(vol, a, squash=0.75, spacing=1.0)) for a in sweep_angles]
    exploded_im = render_stack_image(vol, 35, squash=0.75, spacing=2.4)
    native_light = render_stack_image(vol, 35, squash=0.75, spacing=1.0, shadow=True)
    native_dark = render_stack_image(vol, 35, squash=0.75, spacing=1.0, shadow=False)

    scale = max(2, min(5, round(160 / max(sweep[0][1].width, 1))))
    pad = 16
    cell_w = max(im.width * scale for _, im in sweep) + pad
    cell_h = max(im.height * scale for _, im in sweep) + pad + 20

    # Top row: 4 extracted views + 1:1 delivery-size swatches (light & dark) + exploded stack
    exp_scale = max(1, min(scale, round(max(cell_h - 24, 120) / max(exploded_im.height, 1))))
    exp_up = exploded_im.resize((exploded_im.width * exp_scale, exploded_im.height * exp_scale), Image.NEAREST)
    swatch_w = max(native_light.width + 20, 76)
    swatch_h = max(native_light.height + 16, 60)
    delivery_w = swatch_w * 2 + pad
    delivery_h = swatch_h + 24

    views_w = sum(v.shape[1] * scale + pad * 2 for v in views)
    top_row_w = views_w + pad + delivery_w + pad * 2 + exp_up.width + pad
    top_row_h = max(
        max(v.shape[0] for v in views) * scale + 34,
        delivery_h + 18,
        exp_up.height + 34,
    )

    grid_w = cell_w * 4 + pad
    total_w = max(grid_w + pad, top_row_w + pad)
    total_h = pad + top_row_h + pad + cell_h * 2 + pad

    bg = Image.new("RGBA", (total_w, total_h), (242, 245, 249, 255))
    draw = ImageDraw.Draw(bg)
    label_col = (70, 80, 95, 255)

    # Row 1: extracted views
    x = pad
    for label, v in zip(("TOP", "SIDE", "FRONT", "BACK"), views):
        im = Image.fromarray(v).resize((v.shape[1] * scale, v.shape[0] * scale), Image.NEAREST)
        bg.paste(im, (x, pad + 18), im)
        draw.text((x, pad), f"{label} ({v.shape[1]}x{v.shape[0]})", fill=label_col)
        x += im.width + pad * 2

    # Row 1b: 1:1 delivery-size readability tiles (light & dark)
    draw.line([(x - pad, pad), (x - pad, pad + top_row_h - 8)], fill=(212, 218, 228, 255), width=1)
    draw.text((x, pad), f"1:1 DELIVERY ({native_light.width}x{native_light.height})", fill=label_col)
    sy0 = pad + 20
    # Light swatch
    draw.rectangle([x, sy0, x + swatch_w - 1, sy0 + swatch_h - 1], fill=(248, 247, 243, 255), outline=(212, 218, 228, 255))
    bg.paste(native_light, (x + (swatch_w - native_light.width) // 2, sy0 + (swatch_h - native_light.height) // 2), native_light)
    # Dark swatch
    dx0 = x + swatch_w + pad
    draw.rectangle([dx0, sy0, dx0 + swatch_w - 1, sy0 + swatch_h - 1], fill=(14, 15, 22, 255), outline=(44, 48, 62, 255))
    bg.paste(native_dark, (dx0 + (swatch_w - native_dark.width) // 2, sy0 + (swatch_h - native_dark.height) // 2), native_dark)
    x = dx0 + swatch_w + pad * 2

    # Row 1c: exploded stack
    draw.text((x, pad), f"EXPLODED ({vol.shape[0]} slices)", fill=label_col)
    bg.paste(exp_up, (x, pad + 18), exp_up)

    # Rows 2 & 3: full 8-angle 360° seam sweep
    sweep_y0 = pad + top_row_h + pad
    draw.line([(pad, sweep_y0 - pad // 2), (total_w - pad, sweep_y0 - pad // 2)], fill=(212, 218, 228, 255), width=1)
    for i, (label, im) in enumerate(sweep):
        row = i // 4
        col = i % 4
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        x0 = pad + col * cell_w
        y0 = sweep_y0 + row * cell_h
        cx = x0 + (cell_w - up.width) // 2
        cy = y0 + 18 + (cell_h - 20 - up.height) // 2
        bg.paste(up, (cx, cy), up)
        draw.text((x0 + 4, y0), label, fill=label_col)

    bg.convert("RGB").save(out_path)


def compute_normals(vol: np.ndarray) -> np.ndarray:
    """Estimate crisp outward 3D unit normals per occupied voxel, packed as RGBA uint8.

    Blends immediate 6-neighbor gradients with a 3x3x3 Sobel kernel so curved hulls stay
    smooth while crisp edges stay sharp, and falls back to exposed-face orientation on
    thin 1-voxel-thick plates/fins where opposite empty sides would otherwise cancel out.
    """
    occ = (vol[..., 3] > 0).astype(np.float32)
    p = np.pad(occ, 1, mode="constant", constant_values=0.0)

    def smooth_x(a: np.ndarray) -> np.ndarray:
        return a[:, :, :-2] + 2.0 * a[:, :, 1:-1] + a[:, :, 2:]

    def smooth_y(a: np.ndarray) -> np.ndarray:
        return a[:, :-2, :] + 2.0 * a[:, 1:-1, :] + a[:, 2:, :]

    def smooth_z(a: np.ndarray) -> np.ndarray:
        return a[:-2, :, :] + 2.0 * a[1:-1, :, :] + a[2:, :, :]

    # Smooth 3x3x3 Sobel gradient (range [-16, +16]) + crisp immediate 6-neighbor gradient
    snz = smooth_x(smooth_y(p[:-2, :, :] - p[2:, :, :]))
    sny = smooth_x(smooth_z(p[:, :-2, :] - p[:, 2:, :]))
    snx = smooth_y(smooth_z(p[:, :, :-2] - p[:, :, 2:]))

    gnz = p[:-2, 1:-1, 1:-1] - p[2:, 1:-1, 1:-1]
    gny = p[1:-1, :-2, 1:-1] - p[1:-1, 2:, 1:-1]
    gnx = p[1:-1, 1:-1, :-2] - p[1:-1, 1:-1, 2:]

    nx = snx * 0.125 + gnx * 0.75
    ny = sny * 0.125 + gny * 0.75
    nz = snz * 0.125 + gnz * 0.75

    mag = np.sqrt(nx * nx + ny * ny + nz * nz)
    zero = mag < 1e-4
    # On symmetric 1-voxel-thick vertical fins/blades where opposite empty faces cancel out,
    # detect which axis is open on both sides so thin parts keep a directional rim normal.
    if zero.any():
        open_x = (p[1:-1, 1:-1, :-2] == 0) & (p[1:-1, 1:-1, 2:] == 0)
        open_y = (p[1:-1, :-2, 1:-1] == 0) & (p[1:-1, 2:, 1:-1] == 0)
        open_z = (p[:-2, 1:-1, 1:-1] == 0) & (p[2:, 1:-1, 1:-1] == 0)
        nx = np.where(zero & open_x & ~open_z, 0.7071, nx)
        ny = np.where(zero & open_y & ~open_x & ~open_z, 0.7071, ny)
        nz = np.where(zero, np.where((open_x | open_y) & ~open_z, 0.7071, 1.0), nz)
        mag = np.sqrt(nx * nx + ny * ny + nz * nz)
        mag = np.where(mag < 1e-5, 1.0, mag)
    nx /= mag
    ny /= mag
    nz /= mag

    out = np.zeros_like(vol)
    solid = vol[..., 3] > 0
    out[solid, 0] = np.clip(np.round((nx[solid] * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    out[solid, 1] = np.clip(np.round((ny[solid] * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    out[solid, 2] = np.clip(np.round((nz[solid] * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    out[solid, 3] = 255
    return out


def detect_emissive(vol: np.ndarray) -> np.ndarray:
    """Detect small bright/vivid surface accents (headlights, windows, neon) as an RGBA emissive volume."""
    solid = vol[..., 3] > 0
    out = np.zeros_like(vol)
    if not solid.any():
        return out

    p = np.pad(solid, 1, mode="constant", constant_values=False)
    surface = solid & ~(
        p[:-2, 1:-1, 1:-1]
        & p[2:, 1:-1, 1:-1]
        & p[1:-1, :-2, 1:-1]
        & p[1:-1, 2:, 1:-1]
        & p[1:-1, 1:-1, :-2]
        & p[1:-1, 1:-1, 2:]
    )
    surf_count = int(surface.sum())
    if surf_count == 0:
        return out

    rgb = vol[..., :3].astype(np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)
    sat = (max_c - min_c) / np.maximum(max_c, 1.0)

    cand = surface & (
        ((luma >= 180.0) & ((sat >= 0.30) | (luma >= 232.0)))
        | ((max_c >= 215.0) & (sat >= 0.62) & (luma >= 110.0))
    )
    if not cand.any():
        return out

    # Exclude dominant body colors (> 14% of surface) so a bright red car or white wall doesn't glow.
    surf_rgb = vol[surface, :3]
    surf_keys = (
        (surf_rgb[:, 0].astype(np.uint32) << 16)
        | (surf_rgb[:, 1].astype(np.uint32) << 8)
        | surf_rgb[:, 2].astype(np.uint32)
    )
    uniq, counts = np.unique(surf_keys, return_counts=True)
    dominant = set(int(k) for k, c in zip(uniq, counts) if c / surf_count > 0.14)

    cz, cy, cx = np.nonzero(cand)
    cand_rgb = vol[cz, cy, cx, :3]
    cand_keys = (
        (cand_rgb[:, 0].astype(np.uint32) << 16)
        | (cand_rgb[:, 1].astype(np.uint32) << 8)
        | cand_rgb[:, 2].astype(np.uint32)
    )
    keep = np.array([int(k) not in dominant for k in cand_keys], dtype=bool)
    if keep.any():
        out[cz[keep], cy[keep], cx[keep]] = vol[cz[keep], cy[keep], cx[keep]]
    return out


def to_data_uri(arr: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html_viewer(vol: np.ndarray, views: list[np.ndarray], out_path: Path, title: str) -> None:
    template_path = Path(__file__).with_name("viewer.html")
    html = template_path.read_text(encoding="utf-8")
    strip = np.concatenate(list(vol), axis=1)
    payload = {
        "title": title,
        "slices": int(vol.shape[0]),
        "sliceWidth": int(vol.shape[2]),
        "sliceHeight": int(vol.shape[1]),
        "sheet": to_data_uri(strip),
        "top": to_data_uri(views[0]),
        "side": to_data_uri(views[1]),
        "front": to_data_uri(views[2]),
        "back": to_data_uri(views[3]),
    }
    marker = "/*__EMBEDDED_STACK__*/null"
    if marker not in html:
        raise RuntimeError(f"Template marker not found in {template_path}")
    out_path.write_text(html.replace(marker, json.dumps(payload), 1), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description="Carve 4 orthographic pixel-art views into a sprite-stacking slice strip.")
    p.add_argument("sheet", type=Path, help="Input 4-view PNG (transparent or solid background)")
    p.add_argument("out", type=Path, help="Output horizontal slice strip PNG (ground slice on left)")
    p.add_argument("--slices", type=int, default=None, help="Target slice count / height (default: auto, 0 = native)")
    p.add_argument("--top-nose", choices=["auto", "up", "down"], default="auto")
    p.add_argument("--side-nose", choices=["left", "right"], default="left")
    p.add_argument("--order", choices=["auto", "reading"], default="auto", help="auto = match views by proportion; reading = top,side,front,back")
    p.add_argument("--colours", type=int, default=24, help="Shared palette size (0 = keep original colors)")
    p.add_argument("--shade", type=float, default=0.2, help="Darken side faces near ground (0 = flat, 0.2-0.25 = subtle depth)")
    p.add_argument("--round", action="store_true", help="Lathe each slice to an ellipse: towers, balloons, pots, bottles")
    p.add_argument("--bevel", type=int, default=0, help="Chamfer harsh 3-axis outer box corners (0 = off, 1-2 = smooth bevel)")
    p.add_argument("--dark-thresh", type=int, default=70, help="Luminance cutoff for stripping 1px dark view outlines (0 = disable)")
    p.add_argument("--bg-tol", type=int, default=28, help="Color tolerance for flood-fill background removal on opaque sheets")
    p.add_argument("--preview", type=Path, default=None, help="Save a visual verification contact sheet PNG")
    p.add_argument("--html", type=Path, default=None, help="Save a self-contained interactive HTML turntable/scan viewer")
    p.add_argument("--normals", type=Path, default=None, help="Save a matching 3D normal-map slice strip PNG")
    p.add_argument("--emissive", type=Path, default=None, help="Save an auto-detected emissive mask slice strip PNG")
    a = p.parse_args()

    sheet = np.array(Image.open(a.sheet).convert("RGBA"))
    align_warns: list[str] = []
    vol, views = views_to_slices(
        sheet,
        slices=a.slices,
        top_nose=a.top_nose,
        side_nose=a.side_nose,
        order=a.order,
        colours=a.colours,
        shade=a.shade,
        dark_thresh=a.dark_thresh,
        bg_tol=a.bg_tol,
        round_=a.round,
        bevel=a.bevel,
        warnings_out=align_warns,
    )

    a.out.parent.mkdir(parents=True, exist_ok=True)
    strip = np.concatenate(list(vol), axis=1)
    Image.fromarray(strip).save(a.out)
    print(f"{vol.shape[0]} slices of {vol.shape[2]} x {vol.shape[1]} px -> {a.out}")
    for msg in align_warns:
        print(f"warning: {msg} — proportions may stretch; align views pixel-for-pixel.")
    for z0, z1 in thin_runs(vol):
        print(f"warning: slices {z0}-{z1} hold a 1px-thin part; it will blink as the stack turns. "
              "Draw posts, ropes and antennas at least 2px wide in the views.")

    if a.normals:
        a.normals.parent.mkdir(parents=True, exist_ok=True)
        norm_strip = np.concatenate(list(compute_normals(vol)), axis=1)
        Image.fromarray(norm_strip).save(a.normals)
        print(f"normals -> {a.normals}")

    if a.emissive:
        a.emissive.parent.mkdir(parents=True, exist_ok=True)
        emis_strip = np.concatenate(list(detect_emissive(vol)), axis=1)
        Image.fromarray(emis_strip).save(a.emissive)
        print(f"emissive -> {a.emissive}")

    if a.preview:
        a.preview.parent.mkdir(parents=True, exist_ok=True)
        build_preview(vol, views, a.preview)
        print(f"preview -> {a.preview}")

    if a.html:
        a.html.parent.mkdir(parents=True, exist_ok=True)
        build_html_viewer(vol, views, a.html, title=a.out.stem)
        print(f"viewer -> {a.html}")


if __name__ == "__main__":
    main()
