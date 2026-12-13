#!/usr/bin/env python3
"""Deterministic crisp 1px-outlined opaque pixel-art VFX strip generator for sprite-stacking scenes.

Produces binary-alpha (0 or 255, zero blurry semi-transparent fringe) horizontal frame strips plus
`vfx_manifest.json` ready to depth-test inside a shared `zBuf` via `scripts/runtime.js` (`blitVfxFrame`).

Example:
  python3 scripts/vfx.py --out vfx/ --effects explosion,shockwave,fire,smoke,muzzle,dust,ripple --preview vfx_check.png
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def _hash2(ix: np.ndarray, iy: np.ndarray, seed: int) -> np.ndarray:
    s = np.uint32((int(seed) * 1442695041) & 0xFFFFFFFF)
    with np.errstate(over="ignore"):
        n = (
            ix.astype(np.uint32) * np.uint32(374761393)
            + iy.astype(np.uint32) * np.uint32(668265263)
            + s
        )
        n = (n ^ (n >> np.uint32(13))) * np.uint32(1274126177)
        n = n ^ (n >> np.uint32(16))
    return (n & np.uint32(0xFFFF)).astype(np.float64) / 65535.0


def _vnoise(x: np.ndarray, y: np.ndarray, seed: int) -> np.ndarray:
    ix = np.floor(x).astype(np.int64)
    iy = np.floor(y).astype(np.int64)
    fx = x - ix
    fy = y - iy
    ux = fx * fx * (3.0 - 2.0 * fx)
    uy = fy * fy * (3.0 - 2.0 * fy)
    a = _hash2(ix, iy, seed)
    b = _hash2(ix + 1, iy, seed)
    c = _hash2(ix, iy + 1, seed)
    d = _hash2(ix + 1, iy + 1, seed)
    return (a + (b - a) * ux) * (1.0 - uy) + (c + (d - c) * ux) * uy


def _fbm(x: np.ndarray, y: np.ndarray, seed: int) -> np.ndarray:
    return (
        0.58 * _vnoise(x, y, seed)
        + 0.28 * _vnoise(x * 2.03 + 7.1, y * 2.03 - 3.4, seed + 37)
        + 0.14 * _vnoise(x * 4.11 - 2.2, y * 4.11 + 5.8, seed + 89)
    )


def _add_pixel_outline(frame: np.ndarray, col: tuple[int, int, int]) -> np.ndarray:
    solid = frame[..., 3] > 127
    if not solid.any():
        return frame
    p = np.pad(solid, 1, mode="constant", constant_values=False)
    ring = (~solid) & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
    out = frame.copy()
    out[ring, :3] = col
    out[ring, 3] = 255
    return out


def build_explosion_strip(frames: int = 20, size: int = 80, seed: int = 1) -> tuple[Image.Image, dict]:
    """Sculpted white -> gold -> orange -> crimson -> dark-smoke pixel mushroom fireball."""
    fw = fh = int(size)
    ax, ay = fw // 2, int(round(fh * 0.80))
    strip = np.zeros((fh, fw * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float64)
    sc = fw / 80.0

    c_white = np.array([255, 252, 226], dtype=np.uint8)
    c_gold = np.array([255, 214, 58], dtype=np.uint8)
    c_org = np.array([244, 108, 22], dtype=np.uint8)
    c_red = np.array([172, 34, 20], dtype=np.uint8)
    c_smk_hi = np.array([76, 72, 86], dtype=np.uint8)
    c_smk_dk = np.array([34, 32, 42], dtype=np.uint8)

    lobes = [
        (0.0, -4.0, 20.0), (-12.0, 2.0, 14.5), (12.0, 1.5, 14.0),
        (-7.5, -13.0, 13.5), (8.0, -12.5, 13.0), (0.0, -20.0, 11.5),
    ]
    for f in range(frames):
        u = f / max(1.0, float(frames - 1))
        frame = np.zeros((fh, fw, 4), dtype=np.uint8)
        wx = xx + (_fbm(xx * 0.16 / sc + f * 0.22, yy * 0.16 / sc + f * 0.30, seed * 31 + 11) - 0.5) * 9.0 * sc
        wy = yy + (_fbm(xx * 0.16 / sc - f * 0.18, yy * 0.16 / sc + f * 0.36, seed * 31 + 59) - 0.5) * 9.0 * sc
        det = _fbm(xx * 0.26 / sc, yy * 0.26 / sc + f * 0.35, seed * 31 + 107)

        grow = math.sin(min(1.0, u * 1.45) * math.pi * 0.5)
        rad_k = (0.34 + 0.88 * grow) * sc
        cy0 = ay - (6.0 + u * 26.0) * sc
        dens = np.zeros((fh, fw), dtype=np.float64)
        for ox, oy, r0 in lobes:
            d = np.clip(1.14 - np.hypot(wx - (ax + ox * rad_k), wy - (cy0 + oy * rad_k)) / max(2.0, r0 * rad_k), 0.0, 1.2)
            dens = np.maximum(dens, d)
        thresh = 0.24 + max(0.0, (u - 0.52) / 0.48) * 0.64 + (det - 0.5) * 0.26
        occ = dens > thresh
        heat = np.clip((dens - thresh) * 1.45 * (1.0 - u * 0.86) + (0.28 - u) * 0.55, 0.0, 1.2)
        if occ.any():
            col = np.empty((fh, fw, 3), dtype=np.uint8)
            col[:] = c_smk_dk
            col[det > 0.48] = c_smk_hi
            col[heat > 0.22] = c_red
            col[heat > 0.42] = c_org
            col[heat > 0.65] = c_gold
            col[heat > 0.88] = c_white
            frame[occ, :3] = col[occ]
            frame[occ, 3] = 255
        frame = _add_pixel_outline(frame, (26, 18, 22))
        strip[:, f * fw : (f + 1) * fw, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": fw, "fh": fh, "anchor": [ax, ay]}


def build_shockwave_strip(
    frames: int = 10,
    w: int = 76,
    h: int = 40,
    col: tuple[int, int, int] = (238, 212, 162),
    seed: int = 1,
) -> tuple[Image.Image, dict]:
    """Expanding orthographic elliptical ground pressure/dust ring."""
    ax, ay = w // 2, h // 2
    strip = np.zeros((h, w * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    c_hi = np.clip(np.array(col, dtype=np.int32) + 20, 0, 255).astype(np.uint8)
    c_mid = np.array(col, dtype=np.uint8)
    c_out = np.clip((np.array(col, dtype=np.float32) * 0.45).astype(np.int32), 18, 255).astype(np.uint8)

    for f in range(frames):
        u = f / max(1.0, float(frames - 1))
        frame = np.zeros((h, w, 4), dtype=np.uint8)
        rx = (0.16 + 0.80 * (u ** 0.72)) * (w * 0.46)
        ry = (0.16 + 0.80 * (u ** 0.72)) * (h * 0.44)
        thick = max(1.1, (1.0 - u * 0.72) * 3.8)
        ang = np.arctan2((yy - ay) / max(1.0, ry), (xx - ax) / max(1.0, rx))
        wob = 1.0 + 0.08 * np.sin(ang * 7.0 + f * 0.6 + seed) + 0.05 * np.cos(ang * 11.0 - f)
        r_norm = np.hypot((xx - ax) / np.maximum(1.0, rx * wob), (yy - ay) / np.maximum(1.0, ry * wob))
        band = np.abs(r_norm - 1.0) * max(rx, ry)
        occ = band <= thick * 0.55
        if u > 0.68:
            # Break ring into crisp scattered dust segments near dissipation
            occ &= ((np.sin(ang * 13.0 + seed * 3.0) + 1.0) * 0.5) > (u - 0.68) * 2.4
        if occ.any():
            hi = occ & (band <= thick * 0.24)
            frame[occ, :3] = c_mid
            frame[hi, :3] = c_hi
            frame[occ, 3] = 255
        frame = _add_pixel_outline(frame, tuple(int(c) for c in c_out))
        strip[:, f * w : (f + 1) * w, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": w, "fh": h, "anchor": [ax, ay]}


def build_fire_strip(frames: int = 10, w: int = 28, h: int = 36, seed: int = 1) -> tuple[Image.Image, dict]:
    """Seamless looping crisp pixel-art flame tongues with rising sparks."""
    ax, ay = w // 2, h - 3
    strip = np.zeros((h, w * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    c_white = np.array([255, 252, 224], dtype=np.uint8)
    c_gold = np.array([255, 218, 60], dtype=np.uint8)
    c_org = np.array([244, 108, 20], dtype=np.uint8)
    c_crim = np.array([176, 34, 18], dtype=np.uint8)

    for f in range(frames):
        th = (f / float(frames)) * math.pi * 2.0 + seed * 0.7
        frame = np.zeros((h, w, 4), dtype=np.uint8)
        h_u = np.clip((ay - yy) / max(1.0, ay - 4.0), 0.0, 1.2)
        sway = np.sin(th + h_u * 4.2) * (1.5 + h_u * 3.2) + np.cos(th * 2.0 - h_u * 6.5) * (0.8 * h_u)
        d1 = np.abs(xx - (ax + sway)) / np.maximum(1.2, (w * 0.29) * (1.0 - h_u * 0.78))
        d2 = np.abs(xx - (ax - w * 0.16 + sway * 0.8 + np.sin(th + 2.1) * 1.3)) / np.maximum(1.0, (w * 0.19) * (1.0 - np.clip(h_u * 1.22, 0, 1) * 0.86))
        d3 = np.abs(xx - (ax + w * 0.16 + sway * 0.8 + np.cos(th + 1.0) * 1.3)) / np.maximum(1.0, (w * 0.18) * (1.0 - np.clip(h_u * 1.18, 0, 1) * 0.86))
        d_min = np.minimum(d1, np.minimum(d2, d3))
        n_wave = 0.5 + 0.5 * np.sin(yy * 0.52 + th * 2.0 + np.cos(xx * 0.45 - th))
        val = (1.15 - d_min) * np.clip(1.0 - h_u * 0.88, 0.0, 1.0) + (n_wave - 0.5) * 0.24
        val *= np.where(yy <= ay + 0.5, 1.0, 0.0) * np.where(yy >= ay - 3.0, np.clip((ay + 1.0 - yy) / 3.0, 0.0, 1.0), 1.0)

        occ = val >= 0.26
        if occ.any():
            col = np.empty((h, w, 3), dtype=np.uint8)
            col[:] = c_crim
            col[val > 0.42] = c_org
            col[val > 0.64] = c_gold
            col[(val > 0.86) & (yy > ay - 13)] = c_white
            frame[occ, :3] = col[occ]
            frame[occ, 3] = 255
        for si in range(2):
            su = ((f / float(frames)) + si * 0.5) % 1.0
            sx = int(round(ax + math.sin(th + si * 3.1) * (w * 0.19)))
            sy = int(round(h * 0.34 - su * (h * 0.28)))
            if 1 <= sx < w - 1 and 1 <= sy < h - 1:
                frame[sy, sx, :3] = c_gold if su < 0.5 else c_org
                frame[sy, sx, 3] = 255
        frame = _add_pixel_outline(frame, (58, 16, 14))
        strip[:, f * w : (f + 1) * w, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": w, "fh": h, "anchor": [ax, ay]}


def build_smoke_strip(
    frames: int = 14,
    w: int = 36,
    h: int = 44,
    *,
    palette: str = "oil",
    warm_base: bool = True,
    seed: int = 1,
) -> tuple[Image.Image, dict]:
    """Billowing rising pixel smoke puffs (`palette`: 'oil' dark smoke or 'light' tire/steam smoke)."""
    ax, ay = w // 2, int(round(h * 0.82))
    strip = np.zeros((h, w * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)

    if palette == "light":
        c_hi = np.array([236, 238, 244], dtype=np.uint8)
        c_mid = np.array([196, 202, 212], dtype=np.uint8)
        c_dk = np.array([148, 156, 168], dtype=np.uint8)
        c_warm = c_dk
        out_c = (74, 80, 92)
    else:
        c_hi = np.array([86, 82, 98], dtype=np.uint8)
        c_mid = np.array([52, 49, 62], dtype=np.uint8)
        c_dk = np.array([28, 26, 35], dtype=np.uint8)
        c_warm = np.array([154, 62, 26], dtype=np.uint8)
        out_c = (18, 17, 23)

    puffs = [(0.0, 0.0, 9.5), (-6.0, 2.0, 7.2), (6.0, 1.5, 7.0), (-3.0, -5.0, 6.8), (4.0, -4.5, 6.5)]
    for f in range(frames):
        u = f / max(1.0, float(frames - 1))
        frame = np.zeros((h, w, 4), dtype=np.uint8)
        wx = xx + (_fbm(xx * 0.22 + f * 0.25, yy * 0.22 + f * 0.45, seed * 19 + 509) - 0.5) * 6.5
        wy = yy + (_fbm(xx * 0.22 - f * 0.20, yy * 0.22 + f * 0.52, seed * 19 + 613) - 0.5) * 6.5
        det = _fbm(xx * 0.34, yy * 0.34 + f * 0.5, seed * 19 + 719)

        scale = 0.50 + 0.72 * math.sin(min(1.0, u * 1.25) * math.pi * 0.5)
        cy0 = ay - 3.0 - u * (h * 0.42)
        cx0 = ax - u * 4.0
        dens = np.zeros((h, w), dtype=np.float64)
        for ox, oy, r0 in puffs:
            d = np.clip(1.12 - np.hypot(wx - (cx0 + ox * scale), wy - (cy0 + oy * scale)) / max(2.0, r0 * scale), 0.0, 1.2)
            dens = np.maximum(dens, d)
        thresh = 0.28 + max(0.0, (u - 0.50) / 0.50) * 0.56 + (det - 0.5) * 0.28
        occ = dens > thresh
        if occ.any():
            dy = (yy - cy0) / max(4.0, 10.0 * scale) + (det - 0.5) * 0.55
            dx = (xx - cx0) / max(4.0, 10.0 * scale) + (det - 0.5) * 0.45
            col = np.empty((h, w, 3), dtype=np.uint8)
            col[:] = c_mid
            col[dy > 0.22] = c_dk
            col[(dx + dy) < -0.18] = c_hi
            if warm_base and u < 0.45:
                col[dy > 0.36] = c_warm
            frame[occ, :3] = col[occ]
            frame[occ, 3] = 255
        frame = _add_pixel_outline(frame, out_c)
        strip[:, f * w : (f + 1) * w, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": w, "fh": h, "anchor": [ax, ay]}


def build_muzzle_strip(frames: int = 6, size: int = 24, seed: int = 1) -> tuple[Image.Image, dict]:
    """Spiky crisp pixel muzzle star / exhaust backfire flash."""
    fw = fh = int(size)
    ax = ay = fw // 2
    strip = np.zeros((fh, fw * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float64)
    c_w = np.array([255, 255, 240], dtype=np.uint8)
    c_y = np.array([255, 224, 76], dtype=np.uint8)
    c_o = np.array([248, 118, 26], dtype=np.uint8)

    for f in range(frames):
        u = f / max(1.0, float(frames - 1))
        frame = np.zeros((fh, fw, 4), dtype=np.uint8)
        dx, dy = xx - ax, yy - ay
        r = np.hypot(dx, dy)
        ang = np.arctan2(dy, dx) + f * 0.48 + seed
        spikes = 5 if (f % 2 == 0) else 6
        star = 0.52 + 0.48 * np.power(np.abs(np.cos(ang * spikes * 0.5)), 2.2)
        rad = (fw * 0.42) * (1.0 - u * 0.62) * star
        occ = r <= rad
        if occ.any():
            col = np.empty((fh, fw, 3), dtype=np.uint8)
            col[:] = c_o
            col[r <= rad * 0.65] = c_y
            col[r <= rad * 0.34] = c_w
            frame[occ, :3] = col[occ]
            frame[occ, 3] = 255
        frame = _add_pixel_outline(frame, (86, 26, 16))
        strip[:, f * fw : (f + 1) * fw, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": fw, "fh": fh, "anchor": [ax, ay]}


def build_dust_strip(
    frames: int = 10,
    w: int = 28,
    h: int = 20,
    *,
    palette: str = "sand",
    seed: int = 1,
) -> tuple[Image.Image, dict]:
    """Crisp pixel ground-effect dust / tire-skid / snow puff strip (`palette`: 'sand'|'smoke'|'snow')."""
    ax, ay = w // 2, int(round(h * 0.75))
    strip = np.zeros((h, w * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)

    pals = {
        "sand": ((236, 214, 174), (206, 178, 134), (166, 138, 98), (94, 76, 54)),
        "smoke": ((238, 240, 246), (204, 210, 220), (162, 170, 182), (82, 88, 100)),
        "snow": ((252, 254, 255), (224, 236, 248), (186, 206, 228), (110, 132, 158)),
    }
    c_hi, c_mid, c_dk, out_c = pals.get(palette, pals["sand"])

    for f in range(frames):
        u = f / max(1.0, float(frames - 1))
        frame = np.zeros((h, w, 4), dtype=np.uint8)
        wx = xx + (_fbm(xx * 0.30 + f * 0.4, yy * 0.30, seed * 29 + 1423) - 0.5) * 3.8
        wy = yy + (_fbm(xx * 0.30, yy * 0.30 + f * 0.4, seed * 29 + 1511) - 0.5) * 3.4
        det = _fbm(xx * 0.40 + f * 0.35, yy * 0.40, seed * 29 + 1601)
        rad = 3.2 + math.sin(min(1.0, u * 1.35) * math.pi * 0.5) * 5.6
        cy = ay - 1.0 - u * 4.5
        d1 = np.clip(1.12 - np.hypot(wx - ax, wy - cy) / rad, 0.0, 1.2)
        d2 = np.clip(1.08 - np.hypot(wx - (ax - 3.0 - u * 2.5), wy - (cy + 1.2)) / (rad * 0.72), 0.0, 1.2)
        d3 = np.clip(1.08 - np.hypot(wx - (ax + 3.0 + u * 2.5), wy - (cy + 0.8)) / (rad * 0.70), 0.0, 1.2)
        dens = np.maximum(d1, np.maximum(d2, d3))
        thresh = 0.28 + max(0.0, (u - 0.40) / 0.60) * 0.62 + (det - 0.5) * 0.28
        occ = dens > thresh
        if occ.any():
            ny_w = (yy - cy) + (det - 0.5) * 3.2
            col = np.empty((h, w, 3), dtype=np.uint8)
            col[:] = c_mid
            col[ny_w < -1.0] = c_hi
            col[ny_w >= 2.0] = c_dk
            frame[occ, :3] = col[occ]
            frame[occ, 3] = 255
        frame = _add_pixel_outline(frame, out_c)
        strip[:, f * w : (f + 1) * w, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": w, "fh": h, "anchor": [ax, ay]}


def build_ripple_strip(
    frames: int = 10,
    w: int = 56,
    h: int = 32,
    col: tuple[int, int, int] = (224, 246, 252),
) -> tuple[Image.Image, dict]:
    """Concentric crisp pixel water/foam spray ring (rotor wash, splash, rain impact)."""
    ax, ay = w // 2, h // 2
    strip = np.zeros((h, w * frames, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    c_hi = np.array(col, dtype=np.uint8)
    c_lo = np.clip((np.array(col, dtype=np.float32) * 0.74).astype(np.int32), 0, 255).astype(np.uint8)

    for f in range(frames):
        u = f / max(1.0, float(frames - 1))
        frame = np.zeros((h, w, 4), dtype=np.uint8)
        rx = (0.14 + 0.80 * u) * (w * 0.46)
        ry = (0.14 + 0.80 * u) * (h * 0.44)
        ang = np.arctan2((yy - ay) / max(1.0, ry), (xx - ax) / max(1.0, rx))
        r_norm = np.hypot((xx - ax) / max(1.0, rx), (yy - ay) / max(1.0, ry))
        ring1 = np.abs(r_norm - 1.0) * max(rx, ry) <= 1.15
        ring2 = (u > 0.28) & (np.abs(r_norm - 0.62) * max(rx, ry) <= 0.95)
        if u > 0.55:
            gap = ((np.sin(ang * 9.0 + f) + 1.0) * 0.5) > (u - 0.55) * 1.9
            ring1 &= gap
        frame[ring2, :3] = c_lo
        frame[ring2, 3] = 255
        frame[ring1, :3] = c_hi
        frame[ring1, 3] = 255
        strip[:, f * w : (f + 1) * w, :] = frame

    return Image.fromarray(strip), {"frames": frames, "fw": w, "fh": h, "anchor": [ax, ay]}


BUILDERS = {
    "explosion": build_explosion_strip,
    "shockwave": build_shockwave_strip,
    "fire": build_fire_strip,
    "smoke": build_smoke_strip,
    "muzzle": build_muzzle_strip,
    "dust": build_dust_strip,
    "ripple": build_ripple_strip,
}


def export_vfx_pack(
    out_dir: Path,
    effects: list[str] | None = None,
    *,
    preview_path: Path | None = None,
) -> Path:
    """Export requested pixel-art VFX strips + `vfx_manifest.json` + optional contact sheet PNG."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    names = list(effects) if effects else list(BUILDERS.keys())
    manifest: dict[str, dict] = {}
    samples: list[tuple[str, Image.Image, dict]] = []

    for name in names:
        if name not in BUILDERS:
            raise ValueError(f"Unknown VFX '{name}'; available: {', '.join(BUILDERS)}")
        img, meta = BUILDERS[name]()
        fn = f"vfx_{name}_strip.png"
        img.save(out_dir / fn)
        manifest[name] = {**meta, "path": fn}
        samples.append((name, img, meta))

    man_path = out_dir / "vfx_manifest.json"
    man_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if preview_path is not None:
        _render_vfx_preview(samples, Path(preview_path))
    return man_path


def _render_vfx_preview(samples: list[tuple[str, Image.Image, dict]], out_path: Path) -> None:
    scale = 2
    pad = 14
    cols = 4
    rows = len(samples)
    cell_w = max(m["fw"] for _, _, m in samples) * scale + pad
    cell_h = max(m["fh"] for _, _, m in samples) * scale + pad + 18
    sheet = Image.new("RGB", (pad + cols * cell_w + pad, pad + rows * cell_h + pad), (32, 36, 44))
    draw = ImageDraw.Draw(sheet)

    for r_i, (name, img, meta) in enumerate(samples):
        n_f, fw, fh = meta["frames"], meta["fw"], meta["fh"]
        picks = [int(round(k * (n_f - 1) / (cols - 1))) for k in range(cols)]
        y0 = pad + r_i * cell_h
        for c_i, fi in enumerate(picks):
            x0 = pad + c_i * cell_w
            crop = img.crop((fi * fw, 0, (fi + 1) * fw, fh)).resize((fw * scale, fh * scale), Image.NEAREST)
            draw.rectangle([x0, y0 + 16, x0 + cell_w - pad, y0 + cell_h - pad], fill=(42, 46, 56), outline=(66, 72, 86))
            cx0 = x0 + (cell_w - pad - crop.width) // 2
            cy0 = y0 + 16 + (cell_h - pad - 16 - crop.height) // 2
            sheet.paste(crop, (cx0, cy0), crop)
            draw.text((x0 + 2, y0), f"{name} f{fi}", fill=(214, 220, 232))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    p = argparse.ArgumentParser(description="Generate crisp 1px-outlined opaque pixel-art VFX sprite strips.")
    p.add_argument("--out", type=Path, required=True, help="Output directory for vfx_*_strip.png and vfx_manifest.json")
    p.add_argument("--effects", type=str, default=",".join(BUILDERS.keys()), help="Comma-separated VFX names")
    p.add_argument("--preview", type=Path, default=None, help="Optional contact sheet PNG for visual inspection")
    a = p.parse_args()
    names = [s.strip() for s in a.effects.split(",") if s.strip()]
    man = export_vfx_pack(a.out, names, preview_path=a.preview)
    print(f"vfx pack ({len(names)} strips) -> {man}")


if __name__ == "__main__":
    main()
