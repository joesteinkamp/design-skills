#!/usr/bin/env python3
"""Reusable voxel sculpt, material-channel, and articulated multi-part sprite-stack exporter.

Builds high-detail pixel-art objects (hardware with rounded shells/bezels, vehicles with
opening doors/hoods/interiors, consoles with hinged lids, organic foliage) as real horizontal
slice strips (`slices.png`, `normals.png`, optional `emissive.png` & `materials.png`) plus a
declarative `rig.json` hinge manifest.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from views_to_slices import compute_normals, thin_runs

OUT_INK = (22, 24, 30)

# Discrete material tags packed into optional `{name}_materials.png`:
#   R = id * 85 (0, 85, 170, 255), G = roughness [0..255], B = metallic [0..255], A = 255
MAT_MATTE = 0   # matte plastic, rubber, wood, stone, foliage (diffuse only)
MAT_SATIN = 1   # brushed aluminum, painted chassis, anodized metal (soft specular)
MAT_CHROME = 2  # polished stainless bezel, rims, lens rings (sharp metallic glint)
MAT_GLASS = 3   # CRT/LCD glass, windshields, lenses (sharp dielectric glint)

_MAT_LUT = np.array(
    [
        [0, 235, 0],     # MAT_MATTE
        [85, 120, 170],  # MAT_SATIN
        [170, 24, 255],  # MAT_CHROME
        [255, 16, 40],   # MAT_GLASS
    ],
    dtype=np.uint8,
)


def _hash3(x: np.ndarray, y: np.ndarray, z: np.ndarray, seed: int) -> np.ndarray:
    """Deterministic [0, 1) uint32 spatial hash for organic pixel-art variation."""
    s_term = np.uint32((int(seed) * 1442695041) & 0xFFFFFFFF)
    with np.errstate(over="ignore"):
        n = (
            x.astype(np.uint32) * np.uint32(374761393)
            + y.astype(np.uint32) * np.uint32(668265263)
            + z.astype(np.uint32) * np.uint32(2147483647)
            + s_term
        )
        n = (n ^ (n >> np.uint32(13))) * np.uint32(1274126177)
        n = n ^ (n >> np.uint32(16))
    return (n & np.uint32(0xFFFF)).astype(np.float32) / 65535.0


def _sdf_rrect(x: np.ndarray, y: np.ndarray, x0: float, x1: float, y0: float, y1: float, r: float) -> np.ndarray:
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    r_clamped = max(0.0, min(float(r), 0.5 * (x1 - x0), 0.5 * (y1 - y0)))
    hx = 0.5 * (x1 - x0) - r_clamped
    hy = 0.5 * (y1 - y0) - r_clamped
    qx = np.abs(x - cx) - hx
    qy = np.abs(y - cy) - hy
    return np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(np.maximum(qx, qy), 0.0) - r_clamped


class VoxelVolume:
    """Typed 3D pixel-art canvas [H, L, W] (z up, y front = +y, x right) with emissive & material channels."""

    def __init__(self, W: int, L: int, H: int):
        self.W, self.L, self.H = int(W), int(L), int(H)
        self.occ = np.zeros((self.H, self.L, self.W), dtype=bool)
        self.rgb = np.zeros((self.H, self.L, self.W, 3), dtype=np.uint8)
        self.emi = np.zeros((self.H, self.L, self.W), dtype=bool)
        self.mat = np.zeros((self.H, self.L, self.W), dtype=np.uint8)

    def set(self, x: float, y: float, z: float, col, emissive: bool = False, material: int = MAT_MATTE):
        xi, yi, zi = int(round(x)), int(round(y)), int(round(z))
        if 0 <= xi < self.W and 0 <= yi < self.L and 0 <= zi < self.H:
            self.occ[zi, yi, xi] = True
            self.rgb[zi, yi, xi] = col
            self.emi[zi, yi, xi] = bool(emissive)
            self.mat[zi, yi, xi] = int(material) & 3

    def clear(self, x: float, y: float, z: float):
        xi, yi, zi = int(round(x)), int(round(y)), int(round(z))
        if 0 <= xi < self.W and 0 <= yi < self.L and 0 <= zi < self.H:
            self.occ[zi, yi, xi] = False
            self.emi[zi, yi, xi] = False
            self.mat[zi, yi, xi] = MAT_MATTE

    def box(
        self,
        x0,
        x1,
        y0,
        y1,
        z0,
        z1,
        col=(0, 0, 0),
        fill: bool = True,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        xa = max(0, int(math.floor(min(x0, x1))))
        xb = min(self.W - 1, int(math.ceil(max(x0, x1))))
        ya = max(0, int(math.floor(min(y0, y1))))
        yb = min(self.L - 1, int(math.ceil(max(y0, y1))))
        za = max(0, int(math.floor(min(z0, z1))))
        zb = min(self.H - 1, int(math.ceil(max(z0, z1))))
        if xa > xb or ya > yb or za > zb:
            return
        if fill:
            self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1] = True
            self.rgb[za : zb + 1, ya : yb + 1, xa : xb + 1] = col
            self.emi[za : zb + 1, ya : yb + 1, xa : xb + 1] = bool(emissive)
            self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1] = int(material) & 3
        else:
            self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1] = False
            self.emi[za : zb + 1, ya : yb + 1, xa : xb + 1] = False
            self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1] = MAT_MATTE

    def cyl_x(
        self,
        cy,
        cz,
        r,
        x0,
        x1,
        col=(0, 0, 0),
        fill: bool = True,
        r_in: float = 0.0,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        xa = max(0, int(math.floor(min(x0, x1))))
        xb = min(self.W - 1, int(math.ceil(max(x0, x1))))
        ya = max(0, int(math.floor(cy - r)))
        yb = min(self.L - 1, int(math.ceil(cy + r)))
        za = max(0, int(math.floor(cz - r)))
        zb = min(self.H - 1, int(math.ceil(cz + r)))
        if xa > xb or ya > yb or za > zb:
            return
        zz, yy = np.mgrid[za : zb + 1, ya : yb + 1]
        d2 = (yy - cy) ** 2 + (zz - cz) ** 2
        m = (d2 <= r * r) & (d2 >= r_in * r_in)
        for x in range(xa, xb + 1):
            if fill:
                self.occ[za : zb + 1, ya : yb + 1, x][m] = True
                self.rgb[za : zb + 1, ya : yb + 1, x][m] = col
                self.emi[za : zb + 1, ya : yb + 1, x][m] = bool(emissive)
                self.mat[za : zb + 1, ya : yb + 1, x][m] = int(material) & 3
            else:
                self.occ[za : zb + 1, ya : yb + 1, x][m] = False
                self.emi[za : zb + 1, ya : yb + 1, x][m] = False
                self.mat[za : zb + 1, ya : yb + 1, x][m] = MAT_MATTE

    def cyl_y(
        self,
        cx,
        cz,
        r,
        y0,
        y1,
        col=(0, 0, 0),
        fill: bool = True,
        r_in: float = 0.0,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        ya = max(0, int(math.floor(min(y0, y1))))
        yb = min(self.L - 1, int(math.ceil(max(y0, y1))))
        xa = max(0, int(math.floor(cx - r)))
        xb = min(self.W - 1, int(math.ceil(cx + r)))
        za = max(0, int(math.floor(cz - r)))
        zb = min(self.H - 1, int(math.ceil(cz + r)))
        if xa > xb or ya > yb or za > zb:
            return
        zz, xx = np.mgrid[za : zb + 1, xa : xb + 1]
        d2 = (xx - cx) ** 2 + (zz - cz) ** 2
        m = (d2 <= r * r) & (d2 >= r_in * r_in)
        for y in range(ya, yb + 1):
            if fill:
                self.occ[za : zb + 1, y, xa : xb + 1][m] = True
                self.rgb[za : zb + 1, y, xa : xb + 1][m] = col
                self.emi[za : zb + 1, y, xa : xb + 1][m] = bool(emissive)
                self.mat[za : zb + 1, y, xa : xb + 1][m] = int(material) & 3
            else:
                self.occ[za : zb + 1, y, xa : xb + 1][m] = False
                self.emi[za : zb + 1, y, xa : xb + 1][m] = False
                self.mat[za : zb + 1, y, xa : xb + 1][m] = MAT_MATTE

    def cyl_z(
        self,
        cx,
        cy,
        r,
        z0,
        z1,
        col=(0, 0, 0),
        fill: bool = True,
        r_in: float = 0.0,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        za = max(0, int(math.floor(min(z0, z1))))
        zb = min(self.H - 1, int(math.ceil(max(z0, z1))))
        xa = max(0, int(math.floor(cx - r)))
        xb = min(self.W - 1, int(math.ceil(cx + r)))
        ya = max(0, int(math.floor(cy - r)))
        yb = min(self.L - 1, int(math.ceil(cy + r)))
        if xa > xb or ya > yb or za > zb:
            return
        yy, xx = np.mgrid[ya : yb + 1, xa : xb + 1]
        d2 = (xx - cx) ** 2 + (yy - cy) ** 2
        m = (d2 <= r * r) & (d2 >= r_in * r_in)
        for z in range(za, zb + 1):
            if fill:
                self.occ[z, ya : yb + 1, xa : xb + 1][m] = True
                self.rgb[z, ya : yb + 1, xa : xb + 1][m] = col
                self.emi[z, ya : yb + 1, xa : xb + 1][m] = bool(emissive)
                self.mat[z, ya : yb + 1, xa : xb + 1][m] = int(material) & 3
            else:
                self.occ[z, ya : yb + 1, xa : xb + 1][m] = False
                self.emi[z, ya : yb + 1, xa : xb + 1][m] = False
                self.mat[z, ya : yb + 1, xa : xb + 1][m] = MAT_MATTE

    def tube(
        self,
        p0,
        p1,
        r: float,
        col=(0, 0, 0),
        fill: bool = True,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        """Vectorized rounded 3D capsule segment from `p0` to `p1` with radius `r`."""
        self.tapered_limb(p0, p1, r, r, col, fill=fill, emissive=emissive, material=material)

    def ellipsoid(
        self,
        cx: float,
        cy: float,
        cz: float,
        rx: float,
        ry: float,
        rz: float,
        col=(0, 0, 0),
        *,
        fill: bool = True,
        wall: float = 0.0,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        """Sculpt a smooth 3D ellipsoid (or hollow shell when `wall > 0`, or carve with `fill=False`)."""
        rx, ry, rz = max(0.5, float(rx)), max(0.5, float(ry)), max(0.5, float(rz))
        xa = max(0, int(math.floor(cx - rx)))
        xb = min(self.W - 1, int(math.ceil(cx + rx)))
        ya = max(0, int(math.floor(cy - ry)))
        yb = min(self.L - 1, int(math.ceil(cy + ry)))
        za = max(0, int(math.floor(cz - rz)))
        zb = min(self.H - 1, int(math.ceil(cz + rz)))
        if xa > xb or ya > yb or za > zb:
            return
        zz, yy, xx = np.mgrid[za : zb + 1, ya : yb + 1, xa : xb + 1].astype(np.float32)
        d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + ((zz - cz) / rz) ** 2
        m = d2 <= 1.0
        if wall > 0.0:
            irx = max(0.25, rx - wall)
            iry = max(0.25, ry - wall)
            irz = max(0.25, rz - wall)
            m &= (((xx - cx) / irx) ** 2 + ((yy - cy) / iry) ** 2 + ((zz - cz) / irz) ** 2) > 1.0
        sl_occ = self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_rgb = self.rgb[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_emi = self.emi[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_mat = self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1]
        if fill:
            sl_occ[m] = True
            sl_rgb[m] = col
            sl_emi[m] = bool(emissive)
            sl_mat[m] = int(material) & 3
        else:
            sl_occ[m] = False
            sl_emi[m] = False
            sl_mat[m] = MAT_MATTE

    def tapered_limb(
        self,
        p0,
        p1,
        r0: float,
        r1: float,
        col=(0, 0, 0),
        *,
        bands: int = 0,
        band_col=None,
        joint_r: float = 0.0,
        fill: bool = True,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        """Vectorized tapered 3D capsule segment (legs, barrels, booms, branches) with optional bands."""
        a = np.asarray(p0, dtype=np.float32)
        b = np.asarray(p1, dtype=np.float32)
        r0f, r1f = max(0.4, float(r0)), max(0.4, float(r1))
        rmax = max(r0f, r1f, float(joint_r)) + 0.5
        lo = np.minimum(a, b) - rmax
        hi = np.maximum(a, b) + rmax
        xa, xb = max(0, int(math.floor(lo[0]))), min(self.W - 1, int(math.ceil(hi[0])))
        ya, yb = max(0, int(math.floor(lo[1]))), min(self.L - 1, int(math.ceil(hi[1])))
        za, zb = max(0, int(math.floor(lo[2]))), min(self.H - 1, int(math.ceil(hi[2])))
        if xa > xb or ya > yb or za > zb:
            return
        zz, yy, xx = np.mgrid[za : zb + 1, ya : yb + 1, xa : xb + 1].astype(np.float32)
        ab = b - a
        ab_len2 = float(np.dot(ab, ab))
        if ab_len2 < 1e-6:
            t = np.zeros_like(xx)
        else:
            t = np.clip(((xx - a[0]) * ab[0] + (yy - a[1]) * ab[1] + (zz - a[2]) * ab[2]) / ab_len2, 0.0, 1.0)
        px = a[0] + t * ab[0]
        py = a[1] + t * ab[1]
        pz = a[2] + t * ab[2]
        d2 = (xx - px) ** 2 + (yy - py) ** 2 + (zz - pz) ** 2
        rad = r0f + (r1f - r0f) * t
        m = d2 <= (rad + 0.15) ** 2
        if joint_r > 0.0:
            jr2 = (float(joint_r) + 0.15) ** 2
            m |= ((xx - a[0]) ** 2 + (yy - a[1]) ** 2 + (zz - a[2]) ** 2) <= jr2
            m |= ((xx - b[0]) ** 2 + (yy - b[1]) ** 2 + (zz - b[2]) ** 2) <= jr2
        sl_occ = self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_rgb = self.rgb[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_emi = self.emi[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_mat = self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1]
        if not fill:
            sl_occ[m] = False
            sl_emi[m] = False
            sl_mat[m] = MAT_MATTE
            return
        sl_occ[m] = True
        sl_rgb[m] = col
        if bands > 0 and band_col is not None:
            bm = m & ((np.floor(t * float(bands * 2)).astype(np.int32) & 1) == 1)
            sl_rgb[bm] = band_col
        sl_emi[m] = bool(emissive)
        sl_mat[m] = int(material) & 3

    def loft(
        self,
        profile_fn,
        s0: int,
        s1: int,
        *,
        axis: str = "y",
        center: float | None = None,
        col=(140, 146, 156),
        wall: float = 0.0,
        fill: bool = True,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        """Sweep a cross-section callback along `axis` ('y' or 'x') to sculpt streamlined hulls/trunks.

        `profile_fn(u)` for `u in [0, 1]` returns `(half_w, z_bot, z_top)` or
        `(half_w, z_bot, z_top, chine_bot, chine_top)` where `chine_*` softly bevels bottom/top edges.
        """
        if axis not in ("x", "y"):
            raise ValueError(f"axis must be 'x' or 'y', got {axis!r}")
        lo = max(0, int(min(s0, s1)))
        hi = min((self.L if axis == "y" else self.W) - 1, int(max(s0, s1)))
        if lo > hi:
            return
        lat_max = self.W if axis == "y" else self.L
        c_lat = (lat_max - 1) * 0.5 if center is None else float(center)
        span = max(1.0, float(hi - lo))
        lat_idx = np.arange(lat_max, dtype=np.float32)

        for s in range(lo, hi + 1):
            u = (s - lo) / span
            res = profile_fn(u)
            if res is None:
                continue
            if len(res) == 3:
                hw, z_bot, z_top = float(res[0]), float(res[1]), float(res[2])
                ch_bot, ch_top = 0.22, 0.22
            else:
                hw, z_bot, z_top, ch_bot, ch_top = (float(res[i]) for i in range(5))
            if hw <= 0.1 or z_top < z_bot:
                continue
            za = max(0, int(math.floor(z_bot)))
            zb = min(self.H - 1, int(math.ceil(z_top)))
            if za > zb:
                continue
            z_span = max(1.0, z_top - z_bot)
            for z in range(za, zb + 1):
                zn = (z - z_bot) / z_span
                ch = 1.0
                if ch_bot > 0.0 and zn < 0.22:
                    ch = (1.0 - ch_bot) + ch_bot * (zn / 0.22)
                elif ch_top > 0.0 and zn > 0.76:
                    ch = 1.0 - ch_top * ((zn - 0.76) / 0.24)
                rx = max(0.5, hw * ch)
                dist = np.abs(lat_idx - c_lat)
                m = dist <= rx + 0.15
                if wall > 0.0 and (z - za) >= wall and (zb - z) >= wall:
                    m &= dist > max(0.0, rx - wall)
                if not m.any():
                    continue
                if axis == "y":
                    if fill:
                        self.occ[z, s, m] = True
                        self.rgb[z, s, m] = col
                        self.emi[z, s, m] = bool(emissive)
                        self.mat[z, s, m] = int(material) & 3
                    else:
                        self.occ[z, s, m] = False
                        self.emi[z, s, m] = False
                        self.mat[z, s, m] = MAT_MATTE
                else:
                    if fill:
                        self.occ[z, m, s] = True
                        self.rgb[z, m, s] = col
                        self.emi[z, m, s] = bool(emissive)
                        self.mat[z, m, s] = int(material) & 3
                    else:
                        self.occ[z, m, s] = False
                        self.emi[z, m, s] = False
                        self.mat[z, m, s] = MAT_MATTE

    def mirror_x(self, cx: float | None = None, *, src: str = "left"):
        """Mirror one half of the volume cleanly across X = cx for guaranteed bilateral symmetry."""
        mid = (self.W - 1) * 0.5 if cx is None else float(cx)
        for x in range(self.W):
            if (src == "left" and x <= mid) or (src == "right" and x >= mid):
                mx = int(round(2.0 * mid - x))
                if 0 <= mx < self.W and mx != x:
                    self.occ[:, :, mx] = self.occ[:, :, x]
                    self.rgb[:, :, mx] = self.rgb[:, :, x]
                    self.emi[:, :, mx] = self.emi[:, :, x]
                    self.mat[:, :, mx] = self.mat[:, :, x]
        return self

    def compute_cavity_ao(self, strength: float = 0.18):
        """Gently darken concave 3D pockets & crevices (cabins, wheel arches, joint sockets)."""
        if strength <= 0.0 or not self.occ.any():
            return self
        p = np.pad(self.occ.astype(np.uint8), 1, mode="constant", constant_values=0)
        # Count occupied neighbors in 3x3x3 neighborhood excluding self (0..26)
        n26 = np.zeros_like(self.occ, dtype=np.uint8)
        for dz in (0, 1, 2):
            for dy in (0, 1, 2):
                for dx in (0, 1, 2):
                    if dz == 1 and dy == 1 and dx == 1:
                        continue
                    n26 += p[dz : dz + self.H, dy : dy + self.L, dx : dx + self.W]
        # Exposed outer surface voxels have <= 17 neighbors; recessed cavities have 18..25
        cavity = np.clip((n26.astype(np.float32) - 16.0) / 8.0, 0.0, 1.0)
        target = self.occ & ~self.emi & (cavity > 0.0)
        if target.any():
            factor = 1.0 - float(strength) * cavity[target]
            rgb = self.rgb.astype(np.float32)
            rgb[target] = np.clip(rgb[target] * factor[:, None], 0.0, 255.0)
            self.rgb = rgb.astype(np.uint8)
        return self

    def rrect_prism(
        self,
        x0,
        x1,
        y0,
        y1,
        z0,
        z1,
        r: float,
        col=(0, 0, 0),
        *,
        fill: bool = True,
        wall: float = 0.0,
        taper_bottom: float = 0.0,
        taper_top: float = 0.0,
        bevel_z: float = 0.0,
        emissive: bool = False,
        material: int = MAT_MATTE,
    ):
        """Sculpt a rounded-rectangle prism (or hollow bezel when `wall > 0`) with optional curved
        pebble tapers (`taper_bottom`, `taper_top`) and top/bottom edge bevels (`bevel_z`).
        """
        xa = max(0, int(math.floor(min(x0, x1))))
        xb = min(self.W - 1, int(math.ceil(max(x0, x1))))
        ya = max(0, int(math.floor(min(y0, y1))))
        yb = min(self.L - 1, int(math.ceil(max(y0, y1))))
        za = max(0, int(math.floor(min(z0, z1))))
        zb = min(self.H - 1, int(math.ceil(max(z0, z1))))
        if xa > xb or ya > yb or za > zb:
            return
        yy, xx = np.mgrid[ya : yb + 1, xa : xb + 1].astype(np.float32)
        span_z = max(1.0, float(zb - za))
        for z in range(za, zb + 1):
            inset = 0.0
            if taper_bottom > 0.0:
                u = max(0.0, 1.0 - (z - za) / max(1.0, min(span_z, taper_bottom * 1.6)))
                inset += taper_bottom * (1.0 - math.sqrt(max(0.0, 1.0 - (u * 0.96) ** 2)))
            if taper_top > 0.0:
                u = max(0.0, 1.0 - (zb - z) / max(1.0, min(span_z, taper_top * 1.6)))
                inset += taper_top * (1.0 - math.sqrt(max(0.0, 1.0 - (u * 0.96) ** 2)))
            if bevel_z > 0.0:
                d_edge = min(z - za, zb - z)
                if d_edge < bevel_z:
                    inset += (bevel_z - d_edge) * 0.65
            rx0, rx1 = min(x0, x1) + inset, max(x0, x1) - inset
            ry0, ry1 = min(y0, y1) + inset, max(y0, y1) - inset
            if rx0 >= rx1 or ry0 >= ry1:
                continue
            rz = max(0.0, r - inset * 0.8)
            d = _sdf_rrect(xx, yy, rx0, rx1, ry0, ry1, rz)
            m = d <= 0.0
            if wall > 0.0:
                d_in = _sdf_rrect(xx, yy, rx0 + wall, rx1 - wall, ry0 + wall, ry1 - wall, max(0.0, rz - wall * 0.85))
                m &= d_in > 0.0
            if fill:
                self.occ[z, ya : yb + 1, xa : xb + 1][m] = True
                self.rgb[z, ya : yb + 1, xa : xb + 1][m] = col
                self.emi[z, ya : yb + 1, xa : xb + 1][m] = bool(emissive)
                self.mat[z, ya : yb + 1, xa : xb + 1][m] = int(material) & 3
            else:
                self.occ[z, ya : yb + 1, xa : xb + 1][m] = False
                self.emi[z, ya : yb + 1, xa : xb + 1][m] = False
                self.mat[z, ya : yb + 1, xa : xb + 1][m] = MAT_MATTE

    def foliage_tuft(
        self,
        cx: float,
        cy: float,
        cz: float,
        rx: float,
        ry: float,
        rz: float,
        col_main,
        col_hi=None,
        col_sh=None,
        *,
        seed: int = 1,
        jitter: float = 0.36,
        material: int = MAT_MATTE,
    ):
        """Sculpt an organic notched pixel-art leaf, moss, or canopy cluster (never a rigid sphere)."""
        xa = max(0, int(math.floor(cx - rx)))
        xb = min(self.W - 1, int(math.ceil(cx + rx)))
        ya = max(0, int(math.floor(cy - ry)))
        yb = min(self.L - 1, int(math.ceil(cy + ry)))
        za = max(0, int(math.floor(cz - rz)))
        zb = min(self.H - 1, int(math.ceil(cz + rz)))
        if xa > xb or ya > yb or za > zb:
            return
        if col_hi is None:
            col_hi = tuple(min(255, int(c * 1.24 + 12)) for c in col_main)
        if col_sh is None:
            col_sh = tuple(max(0, int(c * 0.68 - 6)) for c in col_main)
        zz, yy, xx = np.mgrid[za : zb + 1, ya : yb + 1, xa : xb + 1]
        dx = (xx - cx) / max(1.0, float(rx))
        dy = (yy - cy) / max(1.0, float(ry))
        dz = (zz - cz) / max(1.0, float(rz))
        j = (_hash3(xx, yy, zz, seed) - 0.5) * jitter
        m = (dx * dx + dy * dy + dz * dz + j) <= 0.92
        hi = m & (zz >= zb - 1) & (yy <= cy)
        sh = m & ~hi & ((yy > cy + ry * 0.3) | (zz < cz))
        mid = m & ~hi & ~sh

        sl_occ = self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_rgb = self.rgb[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_emi = self.emi[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_mat = self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1]
        sl_occ[m] = True
        sl_rgb[mid] = col_main
        sl_rgb[hi] = col_hi
        sl_rgb[sh] = col_sh
        sl_emi[m] = False
        sl_mat[m] = int(material) & 3

    def engrave(
        self,
        x0,
        x1,
        y0,
        y1,
        z0,
        z1,
        col,
        *,
        axis: str = "x",
        step: int = 3,
        width: int = 1,
        material: int | None = None,
    ):
        """Paint repeating vents, speaker grilles, or etched lines onto occupied voxels in a region."""
        xa = max(0, int(math.floor(min(x0, x1))))
        xb = min(self.W - 1, int(math.ceil(max(x0, x1))))
        ya = max(0, int(math.floor(min(y0, y1))))
        yb = min(self.L - 1, int(math.ceil(max(y0, y1))))
        za = max(0, int(math.floor(min(z0, z1))))
        zb = min(self.H - 1, int(math.ceil(max(z0, z1))))
        if xa > xb or ya > yb or za > zb:
            return
        step = max(1, int(step))
        width = max(1, int(width))
        zz, yy, xx = np.mgrid[za : zb + 1, ya : yb + 1, xa : xb + 1]
        if axis == "x":
            stripe = ((xx - xa) % step) < width
        elif axis == "y":
            stripe = ((yy - ya) % step) < width
        else:
            stripe = ((zz - za) % step) < width
        sl_occ = self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1]
        m = sl_occ & stripe
        self.rgb[za : zb + 1, ya : yb + 1, xa : xb + 1][m] = col
        if material is not None:
            self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1][m] = int(material) & 3

    def apply_patina(
        self,
        col,
        *,
        x0=None,
        x1=None,
        y0=None,
        y1=None,
        z0=None,
        z1=None,
        scale: float = 0.14,
        threshold: float = 0.64,
        seed: int = 1,
        material: int | None = None,
    ):
        """Apply smooth organic weathering/patina patches onto occupied voxels (zero boxy noise)."""
        xa = 0 if x0 is None else max(0, int(math.floor(x0)))
        xb = self.W - 1 if x1 is None else min(self.W - 1, int(math.ceil(x1)))
        ya = 0 if y0 is None else max(0, int(math.floor(y0)))
        yb = self.L - 1 if y1 is None else min(self.L - 1, int(math.ceil(y1)))
        za = 0 if z0 is None else max(0, int(math.floor(z0)))
        zb = self.H - 1 if z1 is None else min(self.H - 1, int(math.ceil(z1)))
        if xa > xb or ya > yb or za > zb:
            return
        zz, yy, xx = np.mgrid[za : zb + 1, ya : yb + 1, xa : xb + 1].astype(np.float32)
        ph = float(seed) * 1.37
        field = (
            np.sin(xx * scale + yy * scale * 0.55 + ph) * 0.38
            + np.sin(xx * scale * 0.45 - yy * scale * 0.82 + zz * scale * 0.6 + ph * 1.7) * 0.34
            + np.cos(xx * scale * 1.65 + yy * scale * 1.35 - zz * scale * 0.9 - ph) * 0.28
        ) * 0.5 + 0.5
        sl_occ = self.occ[za : zb + 1, ya : yb + 1, xa : xb + 1]
        m = sl_occ & (field >= threshold)
        self.rgb[za : zb + 1, ya : yb + 1, xa : xb + 1][m] = col
        if material is not None:
            self.mat[za : zb + 1, ya : yb + 1, xa : xb + 1][m] = int(material) & 3

    def bevel_edges(self, passes: int = 1):
        """Trim sharp exposed outer box corners into crisp pixel chamfers without eroding thin parts."""
        for _ in range(max(1, int(passes))):
            occ = self.occ
            p = np.pad(occ, 1, mode="constant", constant_values=False)
            nx = p[1:-1, 1:-1, :-2].astype(np.uint8) + p[1:-1, 1:-1, 2:].astype(np.uint8)
            ny = p[1:-1, :-2, 1:-1].astype(np.uint8) + p[1:-1, 2:, 1:-1].astype(np.uint8)
            nz = p[:-2, 1:-1, 1:-1].astype(np.uint8) + p[2:, 1:-1, 1:-1].astype(np.uint8)
            # Only trim true 3-axis outer corners (one neighbor on each of x, y, z -> total 3)
            # so flat faces, edges, and thin 2px posts stay completely intact.
            corner = occ & (nx == 1) & (ny == 1) & (nz == 1)
            self.occ[corner] = False
            self.emi[corner] = False
            self.mat[corner] = MAT_MATTE

    def shade_surface(self, warm_top: float = 1.14, cool_shadow: float = 0.76, z_ao_min: float = 0.85):
        """Apply crisp 3-tone hue-shifted directional shading while respecting emissive & chrome/glass."""
        occ = self.occ & ~self.emi
        H, L, W = self.H, self.L, self.W
        top_open = np.zeros_like(self.occ)
        top_open[-1] = True
        top_open[:-1] = ~self.occ[1:]
        left_open = np.zeros_like(self.occ)
        left_open[:, :, 0] = True
        left_open[:, :, 1:] = ~self.occ[:, :, :-1]
        right_open = np.zeros_like(self.occ)
        right_open[:, :, -1] = True
        right_open[:, :, :-1] = ~self.occ[:, :, 1:]
        bot_open = np.zeros_like(self.occ)
        bot_open[0] = True
        bot_open[1:] = ~self.occ[:-1]

        rgb = self.rgb.astype(np.float32)
        gloss = (self.mat == MAT_CHROME) | (self.mat == MAT_GLASS)
        m_top = occ & top_open
        top_boost = np.where(gloss[m_top], warm_top + 0.08, warm_top)
        rgb[m_top, 0] = np.clip(rgb[m_top, 0] * top_boost + 9, 0, 255)
        rgb[m_top, 1] = np.clip(rgb[m_top, 1] * (top_boost - 0.02) + 7, 0, 255)
        rgb[m_top, 2] = np.clip(rgb[m_top, 2] * (top_boost - 0.07) + 3, 0, 255)

        m_sh = occ & ~top_open & (right_open | bot_open) & ~left_open
        rgb[m_sh, 0] = np.clip(rgb[m_sh, 0] * cool_shadow - 4, 0, 255)
        rgb[m_sh, 1] = np.clip(rgb[m_sh, 1] * (cool_shadow + 0.03) - 3, 0, 255)
        rgb[m_sh, 2] = np.clip(rgb[m_sh, 2] * (cool_shadow + 0.11) + 2, 0, 255)

        m_left = occ & ~top_open & left_open & ~right_open
        rgb[m_left, 0] = np.clip(rgb[m_left, 0] * 1.05 + 3, 0, 255)
        rgb[m_left, 1] = np.clip(rgb[m_left, 1] * 1.04 + 2, 0, 255)

        z_ao = np.linspace(z_ao_min, 1.02, H, dtype=np.float32)[:, None, None]
        rgb[occ] = np.clip(rgb[occ] * z_ao.repeat(L, axis=1).repeat(W, axis=2)[occ, None], 0, 255)
        self.rgb = rgb.astype(np.uint8)

    def to_rgba_volume(self) -> np.ndarray:
        vol = np.zeros((self.H, self.L, self.W, 4), dtype=np.uint8)
        vol[self.occ, :3] = self.rgb[self.occ]
        vol[self.occ, 3] = 255
        return vol

    def to_emissive_volume(self) -> np.ndarray:
        vol = np.zeros((self.H, self.L, self.W, 4), dtype=np.uint8)
        m = self.occ & self.emi
        vol[m, :3] = self.rgb[m]
        vol[m, 3] = 255
        return vol

    def to_material_volume(self) -> np.ndarray:
        vol = np.zeros((self.H, self.L, self.W, 4), dtype=np.uint8)
        vol[self.occ, :3] = _MAT_LUT[self.mat[self.occ]]
        vol[self.occ, 3] = 255
        return vol


def carve_wheel_wells(
    vol: VoxelVolume,
    axle_positions: tuple[float, ...] | list[float],
    side_edges: tuple[int, int],
    *,
    axis: str = "x",
    radius: float = 5.0,
    depth: int = 4,
    z_center: float = 2.5,
    liner_col: tuple[int, int, int] = (18, 20, 26),
) -> VoxelVolume:
    """Hollow semi-circular wheel arches on both sides of a vehicle body and paint dark inner liners.

    Carving arches out of the body lets independently rotated/spinning 3D wheel stacks sit cleanly
    inside the fenders at every steering angle without clipping baked tires.

    `axis="x"` means the vehicle's length runs along X and left/right sides lie at `side_edges` on Y.
    `axis="y"` means length runs along Y and left/right sides lie at `side_edges` on X.
    """
    if axis not in ("x", "y"):
        raise ValueError(f"axis must be 'x' or 'y', got {axis!r}")
    lo_edge, hi_edge = int(side_edges[0]), int(side_edges[1])
    depth = max(1, int(depth))
    r2 = float(radius) ** 2
    liner_r2 = (float(radius) + 1.25) ** 2

    z_idx, y_idx, x_idx = np.ogrid[: vol.H, : vol.L, : vol.W]
    long_coord = x_idx if axis == "x" else y_idx
    lat_coord = y_idx if axis == "x" else x_idx

    in_outer = ((lat_coord >= lo_edge) & (lat_coord < lo_edge + depth)) | (
        (lat_coord <= hi_edge) & (lat_coord > hi_edge - depth)
    )
    in_liner_wall = (
        (lat_coord >= lo_edge) & (lat_coord <= lo_edge + depth)
    ) | ((lat_coord <= hi_edge) & (lat_coord >= hi_edge - depth))

    dz = z_idx.astype(np.float32) - float(z_center)
    for axle in axle_positions:
        dl = long_coord.astype(np.float32) - float(axle)
        d2 = dl * dl + dz * dz
        carve_mask = (d2 <= r2) & in_outer
        vol.occ[carve_mask] = False
        vol.emi[carve_mask] = False
        vol.mat[carve_mask] = MAT_MATTE

        liner_mask = vol.occ & (~carve_mask) & (d2 <= liner_r2) & in_liner_wall
        vol.rgb[liner_mask] = liner_col
        vol.emi[liner_mask] = False
        vol.mat[liner_mask] = MAT_MATTE
    return vol


def build_spinning_wheel(
    phase_idx: int,
    *,
    style: str = "police",
    radius: float = 4.0,
    width: int = 4,
    phases: int = 4,
    axis: str = "x",
) -> VoxelVolume:
    """Build a compact 3D voxel tire + rim volume at rotation phase `phase_idx` (`0..phases-1`).

    Export phases `0..phases-1` and select `floor(wheelSpin / (2*pi) * phases) % phases` per frame
    while stamping front wheels at `yaw + steer` and rear wheels at `yaw` inside the shared z-buffer.
    """
    if axis not in ("x", "y"):
        raise ValueError(f"axis must be 'x' or 'y', got {axis!r}")
    phases = max(2, int(phases))
    r = max(2.5, float(radius))
    w = max(2, int(width))
    diam = int(math.ceil(r * 2.0)) + 2
    if diam % 2 == 0:
        diam += 1  # odd footprint for symmetric rotation centre
    c = (diam - 1) * 0.5
    h = int(math.ceil(r * 2.0)) + 1
    zc = r

    vol = VoxelVolume(diam, w, h) if axis == "x" else VoxelVolume(w, diam, h)

    palettes = {
        "police": ((24, 26, 32), (42, 46, 54), (198, 206, 218), (118, 128, 142), MAT_CHROME),
        "alloy": ((22, 24, 30), (38, 42, 50), (218, 224, 234), (138, 148, 162), MAT_CHROME),
        "sport": ((20, 22, 28), (36, 38, 46), (224, 196, 118), (144, 118, 66), MAT_CHROME),
        "steel": ((26, 28, 34), (44, 46, 52), (146, 152, 160), (88, 94, 104), MAT_SATIN),
    }
    rubber, tread_hi, rim_hi, rim_mid, rim_mat = palettes.get(style, palettes["police"])
    angle_off = (int(phase_idx) % phases) * (2.0 * math.pi / phases)

    for z in range(h):
        dz = z - zc
        for u in range(diam):
            du = u - c
            dist = math.hypot(du, dz)
            if dist > r + 0.15:
                continue
            theta = math.atan2(dz, du) + angle_off
            tread_groove = math.cos(theta * 4.0) > 0.35
            spoke = math.cos(theta * 3.0) > 0.25 if style in ("alloy", "sport") else math.cos(theta * 2.0) > 0.35
            for v in range(w):
                outer_face = v == 0 or v == w - 1
                if dist > r - 1.15:
                    col = tread_hi if (tread_groove and not outer_face) else rubber
                    mat = MAT_MATTE
                elif dist > r * 0.52:
                    col = (34, 38, 46) if outer_face else rubber
                    mat = MAT_MATTE
                elif outer_face:
                    if dist < r * 0.22:
                        col = rim_mid if style == "police" else rim_hi
                    else:
                        col = rim_hi if spoke else rim_mid
                    mat = rim_mat
                else:
                    col = (32, 34, 42)
                    mat = MAT_MATTE
                if axis == "x":
                    vol.set(u, v, z, col, material=mat)
                else:
                    vol.set(v, u, z, col, material=mat)
    return vol


def export_part(
    vol: VoxelVolume,
    out_dir: Path,
    name: str,
    *,
    pivot: tuple[float, float, float] | None = None,
    origin: tuple[float, float, float] = (0.0, 0.0, 0.0),
    axis: str | None = None,
    parent: str | None = None,
    limits: tuple[float, float] | list[float] | None = None,
    initial_angle: float | None = None,
    attach: tuple[float, float, float] | None = None,
    export_normals: bool = True,
    export_emissive: bool = True,
    export_materials: bool = True,
) -> dict:
    """Trim a part to its tight occupied box and save slices.png (+ normals, emissive, materials)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zs, ys, xs = np.nonzero(vol.occ)
    if len(zs) == 0:
        raise ValueError(f"Part '{name}' is empty")
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    z0, z1 = int(zs.min()), int(zs.max()) + 1

    rgba = vol.to_rgba_volume()[z0:z1, y0:y1, x0:x1]
    strip = np.concatenate(list(rgba), axis=1)
    slices_path = out_dir / f"{name}_slices.png"
    Image.fromarray(strip).save(slices_path)

    meta: dict = {
        "name": name,
        "w": int(x1 - x0),
        "l": int(y1 - y0),
        "h": int(z1 - z0),
        "offset": [float(origin[0] + x0), float(origin[1] + y0), float(origin[2] + z0)],
        "pivot": [
            float(p)
            for p in (
                pivot
                if pivot is not None
                else (origin[0] + (x0 + x1) * 0.5, origin[1] + (y0 + y1) * 0.5, origin[2] + z0)
            )
        ],
        "axis": axis,
        "slices": slices_path.name,
        "voxels": int(vol.occ.sum()),
    }
    if parent is not None:
        meta["parent"] = str(parent)
    if limits is not None:
        meta["limits"] = [float(limits[0]), float(limits[1])]
    if initial_angle is not None:
        meta["initialAngle"] = float(initial_angle)
    if attach is not None:
        meta["attach"] = [float(c) for c in attach]
    if export_normals:
        nstrip = np.concatenate(list(compute_normals(rgba)), axis=1)
        np_path = out_dir / f"{name}_normals.png"
        Image.fromarray(nstrip).save(np_path)
        meta["normals"] = np_path.name
    if export_emissive and (vol.occ & vol.emi).any():
        emi = vol.to_emissive_volume()[z0:z1, y0:y1, x0:x1]
        estrip = np.concatenate(list(emi), axis=1)
        ep_path = out_dir / f"{name}_emissive.png"
        Image.fromarray(estrip).save(ep_path)
        meta["emissive"] = ep_path.name
    if export_materials and (vol.occ & (vol.mat != MAT_MATTE)).any():
        mat = vol.to_material_volume()[z0:z1, y0:y1, x0:x1]
        mstrip = np.concatenate(list(mat), axis=1)
        mp_path = out_dir / f"{name}_materials.png"
        Image.fromarray(mstrip).save(mp_path)
        meta["materials"] = mp_path.name
    return meta


def export_decal(
    image: np.ndarray | Image.Image | Path | str,
    out_dir: Path,
    name: str,
    *,
    origin: tuple[float, float, float],
    u_axis: tuple[float, float, float] = (1.0, 0.0, 0.0),
    v_axis: tuple[float, float, float] = (0.0, 1.0, 0.0),
    emissive: bool = False,
    thickness: int = 0,
    edge_color: tuple[int, int, int] = (140, 140, 148),
    part: str | None = None,
) -> dict:
    """Save a crisp 2D pixel-art decal/screen PNG and return its 3D plane placement for `rig.json`.

    The decal renders via exact inverse-affine projection into the shared 3D depth buffer so fine
    text, screens, watch dials, and logos stay pixel-sharp at every 3D tilt angle with zero holes.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if isinstance(image, (str, Path)):
        im = Image.open(image).convert("RGBA")
    elif isinstance(image, Image.Image):
        im = image.convert("RGBA")
    else:
        arr = np.asarray(image, dtype=np.uint8)
        if arr.ndim == 3 and arr.shape[2] == 3:
            alpha = np.full((*arr.shape[:2], 1), 255, dtype=np.uint8)
            arr = np.concatenate([arr, alpha], axis=2)
        im = Image.fromarray(arr).convert("RGBA")

    decal_path = out_dir / f"{name}_decal.png"
    im.save(decal_path)
    return {
        "name": name,
        "w": int(im.width),
        "h": int(im.height),
        "origin": [float(c) for c in origin],
        "uAxis": [float(c) for c in u_axis],
        "vAxis": [float(c) for c in v_axis],
        "emissive": bool(emissive),
        "thickness": int(max(0, thickness)),
        "edgeColor": [int(c) for c in edge_color],
        "part": part,
        "image": decal_path.name,
    }


def write_rig_manifest(
    out_dir: Path,
    parts_meta: list[dict],
    bounds: tuple[int, int, int],
    decals: list[dict] | None = None,
) -> Path:
    manifest: dict = {
        "version": 1,
        "bounds": {"w": int(bounds[0]), "l": int(bounds[1]), "h": int(bounds[2])},
        "center": [(bounds[0] - 1) * 0.5, (bounds[1] - 1) * 0.5, 0.0],
        "parts": parts_meta,
    }
    if decals:
        manifest["decals"] = decals
    out = Path(out_dir) / "rig.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out


def _file_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def _rot_axis(axis: str | None, rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    if axis == "x":
        return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]], dtype=np.float64)
    if axis == "y":
        return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=np.float64)
    if axis == "z":
        return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    return np.eye(3, dtype=np.float64)


def _decode_strip_vol(path: Path, w: int, l: int, h: int) -> np.ndarray:
    arr = np.array(Image.open(path).convert("RGBA"), dtype=np.uint8)
    if arr.shape != (l, w * h, 4):
        raise ValueError(f"{path.name}: expected {w * h}x{l}, got {arr.shape[1]}x{arr.shape[0]}")
    return arr.reshape(l, h, w, 4).transpose(1, 0, 2, 3).copy()


def _topo_order_parts(parts: list[dict]) -> tuple[list[dict], list[str]]:
    """Return parts in parent-before-child order, plus names involved in any parent cycle."""
    by_name = {p["name"]: p for p in parts}
    state: dict[str, int] = {}
    ordered: list[dict] = []
    cycles: list[str] = []

    def visit(name: str):
        st = state.get(name, 0)
        if st == 2:
            return
        if st == 1:
            cycles.append(name)
            return
        state[name] = 1
        p = by_name[name]
        par = p.get("parent")
        if par and par in by_name:
            visit(par)
        state[name] = 2
        ordered.append(p)

    for p in parts:
        visit(p["name"])
    return ordered, cycles


def validate_rig(rig_path: Path, *, max_pivot_gap: float = 2.5) -> list[dict]:
    """Audit an exported `rig.json` + its slice strips for structural and animation defects.

    Returns a list of `{"level": "error"|"warn", "part": str, "code": str, "message": str}`.
    """
    rig_path = Path(rig_path)
    rig_dir = rig_path.parent
    rig = json.loads(rig_path.read_text(encoding="utf-8"))
    parts: list[dict] = rig.get("parts", [])
    issues: list[dict] = []
    by_name = {p["name"]: p for p in parts}

    if not parts:
        return [{"level": "error", "part": "<rig>", "code": "empty_rig", "message": "rig.json contains no parts"}]

    _, cycles = _topo_order_parts(parts)
    for cname in cycles:
        issues.append({
            "level": "error",
            "part": cname,
            "code": "parent_cycle",
            "message": f"part '{cname}' is in a cyclic parent chain",
        })

    loaded_occ: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    min_world_z = float("inf")

    for p in parts:
        name = p["name"]
        w, l, h = int(p["w"]), int(p["l"]), int(p["h"])
        par = p.get("parent")
        if par and par not in by_name:
            issues.append({
                "level": "error",
                "part": name,
                "code": "missing_parent",
                "message": f"parent '{par}' does not exist in rig.json",
            })

        sp = rig_dir / p["slices"]
        if not sp.exists():
            issues.append({
                "level": "error",
                "part": name,
                "code": "missing_file",
                "message": f"missing slice strip {p['slices']}",
            })
            continue
        try:
            vol = _decode_strip_vol(sp, w, l, h)
        except ValueError as exc:
            issues.append({"level": "error", "part": name, "code": "strip_dim", "message": str(exc)})
            continue

        for ch in ("normals", "emissive", "materials"):
            fn = p.get(ch)
            if not fn:
                continue
            cp = rig_dir / fn
            if not cp.exists():
                issues.append({
                    "level": "error",
                    "part": name,
                    "code": "missing_file",
                    "message": f"missing {ch} strip {fn}",
                })
            else:
                with Image.open(cp) as cim:
                    if cim.size != (w * h, l):
                        issues.append({
                            "level": "error",
                            "part": name,
                            "code": "strip_dim",
                            "message": f"{fn} size {cim.size} != expected {(w * h, l)}",
                        })

        occ = vol[..., 3] > 127
        if not occ.any():
            issues.append({"level": "error", "part": name, "code": "empty_part", "message": "part has zero opaque voxels"})
            continue

        zs, ys, xs = np.nonzero(occ)
        off = np.asarray(p["offset"], dtype=np.float64)
        world_pts = np.stack([xs + off[0], ys + off[1], zs + off[2]], axis=1)
        loaded_occ[name] = (occ, world_pts)
        min_world_z = min(min_world_z, float(world_pts[:, 2].min()))

        # 1px thin-part blink check (rotating or thin parts drop pixels when spinning)
        runs = thin_runs(vol)
        if runs:
            issues.append({
                "level": "warn",
                "part": name,
                "code": "thin_part",
                "message": f"1px-thin runs at slices {runs}; draw moving/thin parts >= 2px wide to prevent blinking",
            })

        # Floating pivot check for hinged parts (must sit near own voxels and parent voxels)
        if p.get("axis") or par:
            piv = np.asarray(p["pivot"], dtype=np.float64)
            d_self = float(np.sqrt(((world_pts - piv) ** 2).sum(axis=1)).min())
            if d_self > max_pivot_gap:
                issues.append({
                    "level": "warn",
                    "part": name,
                    "code": "floating_pivot",
                    "message": f"pivot {p['pivot']} sits {d_self:.1f} voxels from '{name}' voxels (> {max_pivot_gap})",
                })

    for p in parts:
        name = p["name"]
        par = p.get("parent")
        if par and name in loaded_occ and par in loaded_occ:
            piv = np.asarray(p["pivot"], dtype=np.float64)
            d_par = float(np.sqrt(((loaded_occ[par][1] - piv) ** 2).sum(axis=1)).min())
            if d_par > max_pivot_gap:
                issues.append({
                    "level": "warn",
                    "part": name,
                    "code": "floating_pivot",
                    "message": f"pivot {p['pivot']} sits {d_par:.1f} voxels from parent '{par}' (> {max_pivot_gap})",
                })

    if min_world_z != float("inf") and (min_world_z > 1.5 or min_world_z < -0.5):
        issues.append({
            "level": "warn",
            "part": "<rig>",
            "code": "ground_z",
            "message": f"lowest rig voxel sits at world Z={min_world_z:.1f} (expected ~0.0 for ground contact)",
        })

    # Rest-pose voxel overlap audit between independent sibling parts
    part_sets: dict[str, set[tuple[int, int, int]]] = {}
    for name, (_, pts) in loaded_occ.items():
        part_sets[name] = {
            (int(round(pt[0])), int(round(pt[1])), int(round(pt[2]))) for pt in pts
        }
    names = list(part_sets.keys())
    for i in range(len(names)):
        na = names[i]
        pa = by_name[na]
        for j in range(i + 1, len(names)):
            nb = names[j]
            pb = by_name[nb]
            if pa.get("parent") == nb or pb.get("parent") == na:
                continue
            ov = len(part_sets[na] & part_sets[nb])
            thresh = max(32, int(0.35 * min(len(part_sets[na]), len(part_sets[nb]))))
            if ov > thresh:
                issues.append({
                    "level": "warn",
                    "part": f"{na}/{nb}",
                    "code": "rest_overlap",
                    "message": f"{ov} overlapping voxels between '{na}' and '{nb}' at rest",
                })

    return issues


def _compose_rig_transforms(
    parts: list[dict],
    center: np.ndarray,
    *,
    angles_deg: dict[str, float] | None = None,
    explode: float = 0.0,
) -> list[dict]:
    """Recursively compose parent -> child 3x3 rotations and world offsets in rig space."""
    ordered, _ = _topo_order_parts(parts)
    by_res: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    out: list[dict] = []

    for idx, p in enumerate(ordered):
        name = p["name"]
        off = np.asarray(p["offset"], dtype=np.float64)
        piv = np.asarray(p["pivot"], dtype=np.float64)
        mid = off + np.array([p["w"] * 0.5, p["l"] * 0.5, p["h"] * 0.5], dtype=np.float64)
        deg = 0.0
        if angles_deg and name in angles_deg:
            deg = float(angles_deg[name])
        elif p.get("initialAngle") is not None:
            deg = float(p["initialAngle"])
        R_loc = _rot_axis(p.get("axis"), math.radians(deg))

        exp_v = np.array(
            [
                (mid[0] - center[0]) * explode * 0.55,
                (mid[1] - center[1]) * explode * 0.55,
                mid[2] * explode * 0.65,
            ],
            dtype=np.float64,
        )

        # Point transform in local space: x' = R_loc @ (x - piv) + piv + exp_v
        t_loc = piv - R_loc @ piv + exp_v

        par = p.get("parent")
        if par and par in by_res:
            R_par, t_par = by_res[par]
            R_w = R_par @ R_loc
            t_w = R_par @ t_loc + t_par
        else:
            R_w = R_loc
            t_w = t_loc

        by_res[name] = (R_w, t_w)
        # Voxel (lx, ly, lz) -> rig coords (lx + off[0], ...) -> world coords: R_w @ (off + l) + t_w - center
        base_w = R_w @ off + t_w - center
        piv_w = R_w @ piv + t_w - center
        out.append({
            "part": p,
            "partId": idx + 1,
            "R": R_w,
            "base": base_w,
            "pivotW": piv_w,
        })
    return out


def _render_rig_frame(
    loaded: dict,
    yaw_deg: float,
    pitch_deg: float = 38.0,
    *,
    angles_deg: dict[str, float] | None = None,
    explode: float = 0.0,
    slice_spread: float = 1.0,
    bg: tuple[int, int, int] = (246, 244, 238),
    shadow: bool = True,
    pivots: bool = False,
    dark: bool = False,
) -> Image.Image:
    """Watertight multi-axis inverse-mapped renderer for `render_rig_preview()`."""
    bounds = loaded["bounds"]
    center = loaded["center"]
    diag = int(math.ceil(math.hypot(bounds["w"], bounds["l"]))) + int(math.ceil(bounds["h"] * max(1.0, slice_spread)))
    pad = int(math.ceil(diag * (0.28 + 0.35 * explode))) + 18
    aw = max(48, int(math.ceil(math.hypot(bounds["w"], bounds["l"]) * (1.15 + 0.55 * explode))) + 24)
    ah = max(48, int(math.ceil(diag * 0.85)) + pad)
    cx = aw * 0.5
    cy = ah * 0.58 + bounds["h"] * 0.14

    yaw = math.radians(yaw_deg)
    pitch = math.radians(max(12.0, min(88.0, pitch_deg)))
    squash = math.sin(pitch)
    lift = math.cos(pitch)
    sin_e, cos_e = squash, lift
    R_cam = _rot_axis("z", yaw)

    buf = np.empty((ah, aw, 3), dtype=np.uint8)
    buf[:, :] = bg
    zbuf = np.full((ah, aw), -1e9, dtype=np.float32)
    idbuf = np.zeros((ah, aw), dtype=np.int32)

    lx_v, ly_v, lz_v = -0.52, -0.40, 0.75
    llen = math.hypot(lx_v, ly_v, lz_v)
    lx_v, ly_v, lz_v = lx_v / llen, ly_v / llen, lz_v / llen
    hx_v, hy_v, hz_v = lx_v, ly_v + cos_e, lz_v + sin_e
    hlen = math.hypot(hx_v, hy_v, hz_v) or 1.0
    hx_v, hy_v, hz_v = hx_v / hlen, hy_v / hlen, hz_v / hlen

    xforms = _compose_rig_transforms(loaded["parts"], center, angles_deg=angles_deg, explode=explode)
    spread_z0 = bounds["h"] * 0.35

    # 1. Projected ground shadow (clean zero-double-darkening mask)
    if shadow and not dark:
        sh_mask = np.zeros((ah, aw), dtype=np.uint8)
        for xf in xforms:
            p = xf["part"]
            pv = loaded["vols"][p["name"]]
            pts = pv["surf_pts"]
            if len(pts) == 0:
                continue
            M = R_cam @ xf["R"]
            b0 = R_cam @ xf["base"]
            wx = pts[:, 0] * M[0, 0] + pts[:, 1] * M[0, 1] + pts[:, 2] * M[0, 2] + b0[0]
            wy = pts[:, 0] * M[1, 0] + pts[:, 1] * M[1, 1] + pts[:, 2] * M[1, 2] + b0[1]
            wz = np.maximum(0.0, pts[:, 0] * M[2, 0] + pts[:, 1] * M[2, 1] + pts[:, 2] * M[2, 2] + b0[2])
            if slice_spread > 1.01:
                wz = np.maximum(0.0, spread_z0 + (wz - spread_z0) * slice_spread)
            sxp = np.rint(cx + wx + wz * 0.40 + 1.5).astype(np.int32)
            syp = np.rint(cy + (wy + wz * 0.22 + 1.5) * squash).astype(np.int32)
            ok = (sxp >= 0) & (sxp < aw) & (syp >= 0) & (syp < ah)
            near = wz[ok] < 9.0
            sh_mask[syp[ok], sxp[ok]] = np.maximum(sh_mask[syp[ok], sxp[ok]], np.where(near, 2, 1))
        buf[sh_mask == 1] = (228, 225, 218)
        buf[sh_mask == 2] = (206, 202, 194)

    # 2. Watertight multi-axis inverse-mapped rasterizer into shared zbuf/idbuf
    for xf in xforms:
        p = xf["part"]
        pv = loaded["vols"][p["name"]]
        w, l, h = int(p["w"]), int(p["l"]), int(p["h"])
        occ = pv["occ"]
        rgb = pv["rgb"]
        norm = pv["norm"]
        mat = pv["mat"]
        emi = pv["emi"]
        M = R_cam @ xf["R"]
        b0 = R_cam @ xf["base"]
        pid = xf["partId"]

        det_xy = M[0, 0] * (M[1, 1] * squash - M[2, 1] * lift) - M[0, 1] * (M[1, 0] * squash - M[2, 0] * lift)
        det_xz = M[0, 0] * (M[1, 2] * squash - M[2, 2] * lift) - M[0, 2] * (M[1, 0] * squash - M[2, 0] * lift)
        det_yz = M[0, 1] * (M[1, 2] * squash - M[2, 2] * lift) - M[0, 2] * (M[1, 1] * squash - M[2, 1] * lift)

        use_xy = slice_spread > 1.05 or (abs(det_xy) >= abs(det_xz) and abs(det_xy) >= abs(det_yz) and abs(det_xy) >= 0.14)
        use_xz = (not use_xy) and abs(det_xz) >= abs(det_yz) and abs(det_xz) >= 0.14
        use_yz = (not use_xy) and (not use_xz) and abs(det_yz) >= 0.14

        def shade_pixels(sel_rgb, sel_n, sel_mat, sel_emi):
            wnx = sel_n[:, 0] * M[0, 0] + sel_n[:, 1] * M[0, 1] + sel_n[:, 2] * M[0, 2]
            wny = sel_n[:, 0] * M[1, 0] + sel_n[:, 1] * M[1, 1] + sel_n[:, 2] * M[1, 2]
            wnz = sel_n[:, 0] * M[2, 0] + sel_n[:, 1] * M[2, 1] + sel_n[:, 2] * M[2, 2]
            ndl = np.clip(wnx * lx_v + wny * ly_v + wnz * lz_v, -1.0, 1.0)
            amb = 0.72 if dark else 1.0
            cel = np.where(ndl > 0.52, 1.14, np.where(ndl > 0.12, 1.02, np.where(ndl > -0.34, 0.87, 0.73))) * amb
            ndh = np.clip(wnx * hx_v + wny * hy_v + wnz * hz_v, 0.0, 1.0)
            spec = np.where(
                sel_mat == MAT_CHROME,
                np.where(ndh > 0.88, 52.0, np.where(ndh > 0.78, 22.0, 0.0)),
                np.where(
                    sel_mat == MAT_GLASS,
                    np.where(ndh > 0.88, 48.0, 0.0),
                    np.where((sel_mat == MAT_SATIN) & (ndh > 0.84), 16.0, 0.0),
                ),
            )
            lit = sel_rgb.astype(np.float32) * cel[:, None] + spec[:, None]
            if sel_emi.any():
                em_boost = sel_rgb.astype(np.float32) * (1.22 if dark else 1.10) + 16.0
                lit = np.where(sel_emi[:, None], em_boost, lit)
            return np.clip(np.rint(lit), 0, 255).astype(np.uint8)

        if use_xy and abs(det_xy) >= 0.10:
            A11, A12 = M[0, 0], M[0, 1]
            A21, A22 = M[1, 0] * squash - M[2, 0] * lift, M[1, 1] * squash - M[2, 1] * lift
            inv_det = 1.0 / det_xy
            z_step = 0.5 if (slice_spread < 1.05 and (abs(M[0, 2]) > 0.30 or abs(M[1, 2] * squash - M[2, 2] * lift) > 0.94)) else 1.0
            zf = 0.0
            while zf < h - 0.01:
                z = min(h - 1, int(math.floor(zf)))
                if occ[z].any():
                    wx0 = b0[0] + M[0, 2] * zf
                    wy0 = b0[1] + M[1, 2] * zf
                    wz0 = b0[2] + M[2, 2] * zf
                    if slice_spread > 1.01:
                        wz0 = spread_z0 + (wz0 - spread_z0) * slice_spread
                    sx0, sy0 = cx + wx0, cy + wy0 * squash - wz0 * lift
                    cxs = (sx0, sx0 + A11 * (w - 1), sx0 + A12 * (l - 1), sx0 + A11 * (w - 1) + A12 * (l - 1))
                    cys = (sy0, sy0 + A21 * (w - 1), sy0 + A22 * (l - 1), sy0 + A21 * (w - 1) + A22 * (l - 1))
                    x0 = max(1, int(math.floor(min(cxs))))
                    x1 = min(aw - 2, int(math.ceil(max(cxs))))
                    y0 = max(1, int(math.floor(min(cys))))
                    y1 = min(ah - 2, int(math.ceil(max(cys))))
                    if x0 <= x1 and y0 <= y1:
                        py_g, px_g = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
                        dx_g, dy_g = px_g - sx0, py_g - sy0
                        vx = np.rint((A22 * dx_g - A12 * dy_g) * inv_det).astype(np.int32)
                        vy = np.rint((-A21 * dx_g + A11 * dy_g) * inv_det).astype(np.int32)
                        inb = (vx >= 0) & (vx < w) & (vy >= 0) & (vy < l)
                        iy, ix = np.nonzero(inb)
                        if len(iy):
                            vx_i, vy_i = vx[iy, ix], vy[iy, ix]
                            hit = occ[z, vy_i, vx_i]
                            if hit.any():
                                iy, ix, vx_i, vy_i = iy[hit], ix[hit], vx_i[hit], vy_i[hit]
                                py_h, px_h = y0 + iy, x0 + ix
                                wy_h = wy0 + M[1, 0] * vx_i + M[1, 1] * vy_i
                                wz_h = wz0 + M[2, 0] * vx_i + M[2, 1] * vy_i
                                depth = (wy_h * cos_e + wz_h * sin_e - (0.25 if (zf - z) > 0.25 else 0.0)).astype(np.float32)
                                front = depth > zbuf[py_h, px_h]
                                if front.any():
                                    py_f, px_f = py_h[front], px_h[front]
                                    vx_f, vy_f = vx_i[front], vy_i[front]
                                    zbuf[py_f, px_f] = depth[front]
                                    buf[py_f, px_f] = shade_pixels(rgb[z, vy_f, vx_f], norm[z, vy_f, vx_f], mat[z, vy_f, vx_f], emi[z, vy_f, vx_f])
                                    idbuf[py_f, px_f] = (pid << 7) | (z if slice_spread > 1.12 else 0)
                zf += z_step
        elif use_xz:
            A11, A12 = M[0, 0], M[0, 2]
            A21, A22 = M[1, 0] * squash - M[2, 0] * lift, M[1, 2] * squash - M[2, 2] * lift
            inv_det = 1.0 / det_xz
            yf = 0.0
            while yf < l - 0.01:
                y = min(l - 1, int(math.floor(yf)))
                if occ[:, y, :].any():
                    wx0, wy0, wz0 = b0[0] + M[0, 1] * yf, b0[1] + M[1, 1] * yf, b0[2] + M[2, 1] * yf
                    sx0, sy0 = cx + wx0, cy + wy0 * squash - wz0 * lift
                    cxs = (sx0, sx0 + A11 * (w - 1), sx0 + A12 * (h - 1), sx0 + A11 * (w - 1) + A12 * (h - 1))
                    cys = (sy0, sy0 + A21 * (w - 1), sy0 + A22 * (h - 1), sy0 + A21 * (w - 1) + A22 * (h - 1))
                    x0, x1 = max(1, int(math.floor(min(cxs)))), min(aw - 2, int(math.ceil(max(cxs))))
                    y0, y1 = max(1, int(math.floor(min(cys)))), min(ah - 2, int(math.ceil(max(cys))))
                    if x0 <= x1 and y0 <= y1:
                        py_g, px_g = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
                        dx_g, dy_g = px_g - sx0, py_g - sy0
                        vx = np.rint((A22 * dx_g - A12 * dy_g) * inv_det).astype(np.int32)
                        vz = np.rint((-A21 * dx_g + A11 * dy_g) * inv_det).astype(np.int32)
                        inb = (vx >= 0) & (vx < w) & (vz >= 0) & (vz < h)
                        iy, ix = np.nonzero(inb)
                        if len(iy):
                            vx_i, vz_i = vx[iy, ix], vz[iy, ix]
                            hit = occ[vz_i, y, vx_i]
                            if hit.any():
                                iy, ix, vx_i, vz_i = iy[hit], ix[hit], vx_i[hit], vz_i[hit]
                                py_h, px_h = y0 + iy, x0 + ix
                                wy_h = wy0 + M[1, 0] * vx_i + M[1, 2] * vz_i
                                wz_h = wz0 + M[2, 0] * vx_i + M[2, 2] * vz_i
                                depth = (wy_h * cos_e + wz_h * sin_e).astype(np.float32)
                                front = depth > zbuf[py_h, px_h]
                                if front.any():
                                    py_f, px_f = py_h[front], px_h[front]
                                    vx_f, vz_f = vx_i[front], vz_i[front]
                                    zbuf[py_f, px_f] = depth[front]
                                    buf[py_f, px_f] = shade_pixels(rgb[vz_f, y, vx_f], norm[vz_f, y, vx_f], mat[vz_f, y, vx_f], emi[vz_f, y, vx_f])
                                    idbuf[py_f, px_f] = pid << 7
                yf += 0.5
        elif use_yz:
            A11, A12 = M[0, 1], M[0, 2]
            A21, A22 = M[1, 1] * squash - M[2, 1] * lift, M[1, 2] * squash - M[2, 2] * lift
            inv_det = 1.0 / det_yz
            xf_i = 0.0
            while xf_i < w - 0.01:
                x = min(w - 1, int(math.floor(xf_i)))
                if occ[:, :, x].any():
                    wx0, wy0, wz0 = b0[0] + M[0, 0] * xf_i, b0[1] + M[1, 0] * xf_i, b0[2] + M[2, 0] * xf_i
                    sx0, sy0 = cx + wx0, cy + wy0 * squash - wz0 * lift
                    cxs = (sx0, sx0 + A11 * (l - 1), sx0 + A12 * (h - 1), sx0 + A11 * (l - 1) + A12 * (h - 1))
                    cys = (sy0, sy0 + A21 * (l - 1), sy0 + A22 * (h - 1), sy0 + A21 * (l - 1) + A22 * (h - 1))
                    x0, x1 = max(1, int(math.floor(min(cxs)))), min(aw - 2, int(math.ceil(max(cxs))))
                    y0, y1 = max(1, int(math.floor(min(cys)))), min(ah - 2, int(math.ceil(max(cys))))
                    if x0 <= x1 and y0 <= y1:
                        py_g, px_g = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
                        dx_g, dy_g = px_g - sx0, py_g - sy0
                        vy = np.rint((A22 * dx_g - A12 * dy_g) * inv_det).astype(np.int32)
                        vz = np.rint((-A21 * dx_g + A11 * dy_g) * inv_det).astype(np.int32)
                        inb = (vy >= 0) & (vy < l) & (vz >= 0) & (vz < h)
                        iy, ix = np.nonzero(inb)
                        if len(iy):
                            vy_i, vz_i = vy[iy, ix], vz[iy, ix]
                            hit = occ[vz_i, vy_i, x]
                            if hit.any():
                                iy, ix, vy_i, vz_i = iy[hit], ix[hit], vy_i[hit], vz_i[hit]
                                py_h, px_h = y0 + iy, x0 + ix
                                wy_h = wy0 + M[1, 1] * vy_i + M[1, 2] * vz_i
                                wz_h = wz0 + M[2, 1] * vy_i + M[2, 2] * vz_i
                                depth = (wy_h * cos_e + wz_h * sin_e).astype(np.float32)
                                front = depth > zbuf[py_h, px_h]
                                if front.any():
                                    py_f, px_f = py_h[front], px_h[front]
                                    vy_f, vz_f = vy_i[front], vz_i[front]
                                    zbuf[py_f, px_f] = depth[front]
                                    buf[py_f, px_f] = shade_pixels(rgb[vz_f, vy_f, x], norm[vz_f, vy_f, x], mat[vz_f, vy_f, x], emi[vz_f, vy_f, x])
                                    idbuf[py_f, px_f] = pid << 7
                xf_i += 0.5

    # 3. Single crisp 1px outer ink outline + part-seam crease + per-slice spread rim
    solid = idbuf > 0
    pad_s = np.pad(solid, 1)
    ring = ~solid & (pad_s[:-2, 1:-1] | pad_s[2:, 1:-1] | pad_s[1:-1, :-2] | pad_s[1:-1, 2:])
    buf[ring] = (14, 15, 22) if dark else OUT_INK

    pids = idbuf >> 7
    crease_r = (pids[:, :-1] > 0) & (pids[:, 1:] > 0) & (pids[:, :-1] != pids[:, 1:]) & ((zbuf[:, :-1] - zbuf[:, 1:]) > 3.5)
    crease_b = (pids[:-1, :] > 0) & (pids[1:, :] > 0) & (pids[:-1, :] != pids[1:, :]) & ((zbuf[:-1, :] - zbuf[1:, :]) > 3.5)
    buf[:, :-1][crease_r] = (20, 22, 30)
    buf[:-1, :][crease_b] = (20, 22, 30)
    if slice_spread > 1.12:
        rim = (pids[:-1, :] > 0) & (pids[:-1, :] == pids[1:, :]) & (idbuf[:-1, :] != idbuf[1:, :]) & (zbuf[:-1, :] > zbuf[1:, :])
        buf[:-1, :][rim] = (54, 62, 74)

    # Optional pivot crosshairs for visual hinge verification
    if pivots:
        for xf in xforms:
            p = xf["part"]
            if not p.get("axis") and not p.get("parent"):
                continue
            pw = R_cam @ xf["pivotW"]
            px_i = int(round(cx + pw[0]))
            py_i = int(round(cy + pw[1] * squash - pw[2] * lift))
            for d in (-2, -1, 0, 1, 2):
                if 0 <= py_i < ah and 0 <= px_i + d < aw:
                    buf[py_i, px_i + d] = (232, 48, 128)
                if 0 <= py_i + d < ah and 0 <= px_i < aw:
                    buf[py_i + d, px_i] = (232, 48, 128)

    # Crop tightly around occupied pixels + shadow with small margin
    ys, xs = np.nonzero(solid | ring)
    if len(ys):
        m = 6
        y0, y1 = max(0, int(ys.min()) - m), min(ah, int(ys.max()) + m + 1)
        x0, x1 = max(0, int(xs.min()) - m), min(aw, int(xs.max()) + m + 1)
        buf = buf[y0:y1, x0:x1]
    return Image.fromarray(buf)


def render_rig_preview(
    rig_path: Path,
    out_path: Path,
    *,
    squash: float = 0.68,
    scale: int | None = None,
) -> Path:
    """Render a multi-angle + posed + slice-spread + 1:1 light/dark check sheet for an articulated rig."""
    rig_path = Path(rig_path)
    out_path = Path(out_path)
    rig_dir = rig_path.parent
    rig = json.loads(rig_path.read_text(encoding="utf-8"))
    parts = rig.get("parts", [])
    vols: dict[str, dict] = {}
    for p in parts:
        w, l, h = int(p["w"]), int(p["l"]), int(p["h"])
        v = _decode_strip_vol(rig_dir / p["slices"], w, l, h)
        occ = v[..., 3] > 127
        rgb = v[..., :3]
        if p.get("normals") and (rig_dir / p["normals"]).exists():
            nv = _decode_strip_vol(rig_dir / p["normals"], w, l, h)[..., :3].astype(np.float32) / 127.5 - 1.0
        else:
            nv = compute_normals(v)[..., :3].astype(np.float32) / 127.5 - 1.0
        if p.get("materials") and (rig_dir / p["materials"]).exists():
            mv = np.clip(np.rint(_decode_strip_vol(rig_dir / p["materials"], w, l, h)[..., 0] / 85.0), 0, 3).astype(np.uint8)
        else:
            mv = np.zeros((h, l, w), dtype=np.uint8)
        if p.get("emissive") and (rig_dir / p["emissive"]).exists():
            ev = _decode_strip_vol(rig_dir / p["emissive"], w, l, h)[..., 3] > 127
        else:
            ev = np.zeros((h, l, w), dtype=bool)
        zs, ys, xs = np.nonzero(occ)
        surf_pts = np.stack([xs[::2], ys[::2], zs[::2]], axis=1).astype(np.float64) if len(xs) else np.zeros((0, 3))
        vols[p["name"]] = {"occ": occ, "rgb": rgb, "norm": nv, "mat": mv, "emi": ev, "surf_pts": surf_pts}

    loaded = {
        "bounds": rig["bounds"],
        "center": np.asarray(rig["center"], dtype=np.float64),
        "parts": parts,
        "vols": vols,
    }

    # Build a meaningful posed state from each hinged part's limits or initialAngle
    posed_angles: dict[str, float] = {}
    for p in parts:
        if not p.get("axis"):
            continue
        lim = p.get("limits")
        if lim and len(lim) == 2:
            posed_angles[p["name"]] = float(lim[1] if abs(lim[1]) >= abs(lim[0]) else lim[0]) * 0.75
        elif p.get("initialAngle"):
            posed_angles[p["name"]] = float(p["initialAngle"])
        else:
            posed_angles[p["name"]] = 40.0 if p["axis"] != "z" else 45.0

    pitch_deg = math.degrees(math.asin(max(0.25, min(0.96, squash))))
    panels = [
        ("3/4 VIEW (+32 deg)", _render_rig_frame(loaded, 32, pitch_deg)),
        ("SIDE PROFILE", _render_rig_frame(loaded, 90, 24)),
        ("TOP SILHOUETTE", _render_rig_frame(loaded, 0, 82, shadow=False)),
        ("3/4 VIEW (212 deg)", _render_rig_frame(loaded, 212, pitch_deg)),
        ("POSED + PIVOTS", _render_rig_frame(loaded, 32, pitch_deg, angles_deg=posed_angles, pivots=True)),
        ("SLICE SPREAD (2.1x)", _render_rig_frame(loaded, 32, pitch_deg, slice_spread=2.1)),
        ("EXPLODED", _render_rig_frame(loaded, 32, pitch_deg, explode=0.55)),
    ]
    native_light = _render_rig_frame(loaded, 32, pitch_deg, bg=(248, 247, 243))
    native_dark = _render_rig_frame(loaded, 32, pitch_deg, bg=(14, 15, 22), shadow=False, dark=True)

    ref_w = max(im.width for _, im in panels[:4])
    sc = int(scale) if scale is not None else max(2, min(5, round(180 / max(ref_w, 1))))
    pad = 16
    cell_w = max(max(im.width * sc for _, im in panels), native_light.width * 2 + 24) + pad
    cell_h = max(im.height * sc for _, im in panels) + pad + 22
    total_w = cell_w * 4 + pad
    total_h = cell_h * 2 + pad

    sheet = Image.new("RGB", (total_w, total_h), (242, 244, 248))
    draw = ImageDraw.Draw(sheet)
    lbl_col = (68, 76, 90)

    for idx, (label, im) in enumerate(panels):
        row, col = idx // 4, idx % 4
        x0, y0 = pad + col * cell_w, pad + row * cell_h
        up = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        draw.rectangle([x0, y0 + 18, x0 + cell_w - pad, y0 + cell_h - pad], fill=(246, 244, 238), outline=(218, 222, 230))
        cx0 = x0 + (cell_w - pad - up.width) // 2
        cy0 = y0 + 18 + (cell_h - pad - 18 - up.height) // 2
        sheet.paste(up, (cx0, cy0))
        draw.text((x0 + 2, y0), label, fill=lbl_col)

    # Cell 8: 1:1 Delivery Readability (Light & Dark)
    x0, y0 = pad + 3 * cell_w, pad + cell_h
    draw.text((x0 + 2, y0), f"1:1 DELIVERY ({native_light.width}x{native_light.height})", fill=lbl_col)
    box_w = (cell_w - pad - 8) // 2
    box_h = cell_h - pad - 18
    draw.rectangle([x0, y0 + 18, x0 + box_w, y0 + 18 + box_h], fill=(248, 247, 243), outline=(214, 218, 226))
    sheet.paste(native_light, (x0 + (box_w - native_light.width) // 2, y0 + 18 + (box_h - native_light.height) // 2))
    dx0 = x0 + box_w + 8
    draw.rectangle([dx0, y0 + 18, dx0 + box_w, y0 + 18 + box_h], fill=(14, 15, 22), outline=(44, 48, 62))
    sheet.paste(native_dark, (dx0 + (box_w - native_dark.width) // 2, y0 + 18 + (box_h - native_dark.height) // 2))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


def pack_rig_atlas(rig_path: Path, out_dir: Path | None = None) -> dict:
    """Pack all per-part slice/normal/material/emissive strips vertically into 1-4 shared atlas PNGs.

    Updates `rig.json["atlas"]` with vertical row offsets so browsers, games, and `rig_viewer.html`
    can load an entire multi-part rig in 1-4 image decodes instead of 4 * N separate PNG files.
    """
    rig_path = Path(rig_path)
    rig_dir = rig_path.parent
    dst_dir = Path(out_dir) if out_dir is not None else rig_dir
    dst_dir.mkdir(parents=True, exist_ok=True)
    rig = json.loads(rig_path.read_text(encoding="utf-8"))
    parts = rig.get("parts", [])
    if not parts:
        raise ValueError(f"{rig_path} contains no parts")

    max_w = max(int(p["w"]) * int(p["h"]) for p in parts)
    total_h = sum(int(p["l"]) for p in parts)
    has_norm = any(p.get("normals") and (rig_dir / p["normals"]).exists() for p in parts)
    has_emi = any(p.get("emissive") and (rig_dir / p["emissive"]).exists() for p in parts)
    has_mat = any(p.get("materials") and (rig_dir / p["materials"]).exists() for p in parts)

    a_slices = np.zeros((total_h, max_w, 4), dtype=np.uint8)
    a_norm = np.zeros((total_h, max_w, 4), dtype=np.uint8) if has_norm else None
    a_emi = np.zeros((total_h, max_w, 4), dtype=np.uint8) if has_emi else None
    a_mat = np.zeros((total_h, max_w, 4), dtype=np.uint8) if has_mat else None

    part_rows: dict[str, dict] = {}
    y = 0
    for p in parts:
        w, l, h = int(p["w"]), int(p["l"]), int(p["h"])
        sw = w * h
        s_arr = np.array(Image.open(rig_dir / p["slices"]).convert("RGBA"), dtype=np.uint8)
        if s_arr.shape != (l, sw, 4):
            raise ValueError(f"{p['slices']}: expected {sw}x{l}, got {s_arr.shape[1]}x{s_arr.shape[0]}")
        a_slices[y : y + l, :sw] = s_arr
        if a_norm is not None:
            if p.get("normals") and (rig_dir / p["normals"]).exists():
                a_norm[y : y + l, :sw] = np.array(Image.open(rig_dir / p["normals"]).convert("RGBA"), dtype=np.uint8)
            else:
                solid = s_arr[..., 3] > 127
                a_norm[y : y + l, :sw][solid] = (128, 128, 255, 255)
        if a_emi is not None and p.get("emissive") and (rig_dir / p["emissive"]).exists():
            a_emi[y : y + l, :sw] = np.array(Image.open(rig_dir / p["emissive"]).convert("RGBA"), dtype=np.uint8)
        if a_mat is not None and p.get("materials") and (rig_dir / p["materials"]).exists():
            a_mat[y : y + l, :sw] = np.array(Image.open(rig_dir / p["materials"]).convert("RGBA"), dtype=np.uint8)
        part_rows[p["name"]] = {"y": y, "w": w, "l": l, "h": h}
        y += l

    atlas_meta: dict = {
        "width": int(max_w),
        "height": int(total_h),
        "slices": "atlas_slices.png",
        "parts": part_rows,
    }
    Image.fromarray(a_slices).save(dst_dir / "atlas_slices.png")
    if a_norm is not None:
        Image.fromarray(a_norm).save(dst_dir / "atlas_normals.png")
        atlas_meta["normals"] = "atlas_normals.png"
    if a_emi is not None:
        Image.fromarray(a_emi).save(dst_dir / "atlas_emissive.png")
        atlas_meta["emissive"] = "atlas_emissive.png"
    if a_mat is not None:
        Image.fromarray(a_mat).save(dst_dir / "atlas_materials.png")
        atlas_meta["materials"] = "atlas_materials.png"

    rig["atlas"] = atlas_meta
    rig_path.write_text(json.dumps(rig, indent=2) + "\n", encoding="utf-8")
    return atlas_meta


def build_rig_viewer(rig_path: Path, out_path: Path, title: str | None = None) -> Path:
    """Embed a multi-part `rig.json` (plus optional packed atlas & crisp 3D decals) into a standalone HTML viewer."""
    rig_path = Path(rig_path)
    out_path = Path(out_path)
    rig_dir = rig_path.parent
    rig = json.loads(rig_path.read_text(encoding="utf-8"))
    template_path = Path(__file__).with_name("rig_viewer.html")
    html = template_path.read_text(encoding="utf-8")

    atlas = rig.get("atlas")
    use_atlas = bool(atlas and (rig_dir / atlas["slices"]).exists())
    embedded_atlas = None
    if use_atlas:
        embedded_atlas = {
            "width": int(atlas["width"]),
            "height": int(atlas["height"]),
            "parts": atlas["parts"],
            "slicesUri": _file_data_uri(rig_dir / atlas["slices"]),
        }
        if atlas.get("normals") and (rig_dir / atlas["normals"]).exists():
            embedded_atlas["normalsUri"] = _file_data_uri(rig_dir / atlas["normals"])
        if atlas.get("emissive") and (rig_dir / atlas["emissive"]).exists():
            embedded_atlas["emissiveUri"] = _file_data_uri(rig_dir / atlas["emissive"])
        if atlas.get("materials") and (rig_dir / atlas["materials"]).exists():
            embedded_atlas["materialsUri"] = _file_data_uri(rig_dir / atlas["materials"])

    embedded_parts = []
    for p in rig["parts"]:
        ep = {
            "name": p["name"],
            "w": int(p["w"]),
            "l": int(p["l"]),
            "h": int(p["h"]),
            "offset": p["offset"],
            "pivot": p["pivot"],
            "axis": p.get("axis"),
            "voxels": int(p.get("voxels", 0)),
        }
        if p.get("parent"):
            ep["parent"] = p["parent"]
        if p.get("limits"):
            ep["limits"] = p["limits"]
        if p.get("initialAngle") is not None:
            ep["initialAngle"] = float(p["initialAngle"])
        if p.get("attach"):
            ep["attach"] = p["attach"]
        if not use_atlas:
            ep["slicesUri"] = _file_data_uri(rig_dir / p["slices"])
            if p.get("normals") and (rig_dir / p["normals"]).exists():
                ep["normalsUri"] = _file_data_uri(rig_dir / p["normals"])
            if p.get("emissive") and (rig_dir / p["emissive"]).exists():
                ep["emissiveUri"] = _file_data_uri(rig_dir / p["emissive"])
            if p.get("materials") and (rig_dir / p["materials"]).exists():
                ep["materialsUri"] = _file_data_uri(rig_dir / p["materials"])
        embedded_parts.append(ep)

    embedded_decals = []
    for d in rig.get("decals", []):
        img_p = rig_dir / d["image"]
        if not img_p.exists():
            continue
        embedded_decals.append({
            **{k: v for k, v in d.items() if k != "image"},
            "imageUri": _file_data_uri(img_p),
        })

    payload = {
        "title": title or rig_dir.parent.name or rig_dir.name,
        "bounds": rig["bounds"],
        "center": rig["center"],
        "parts": embedded_parts,
        "decals": embedded_decals,
    }
    if embedded_atlas is not None:
        payload["atlas"] = embedded_atlas
    marker = "/*__EMBEDDED_RIG__*/null"
    if marker not in html:
        raise RuntimeError(f"Template marker not found in {template_path}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html.replace(marker, json.dumps(payload), 1), encoding="utf-8")
    return out_path


def main() -> None:
    p = argparse.ArgumentParser(description="Validate, pack atlas, preview, or build a 3D HTML viewer from rig.json.")
    p.add_argument("rig", type=Path, help="Path to rig.json exported by write_rig_manifest()")
    p.add_argument("--atlas", action="store_true", help="Pack all part strips into 1-4 shared atlas_*.png sheets")
    p.add_argument("--html", type=Path, default=None, help="Output self-contained interactive 3D HTML viewer")
    p.add_argument("--preview", type=Path, default=None, help="Output multi-angle + posed + slice-spread check sheet PNG")
    p.add_argument("--check", action="store_true", help="Run structural, pivot, thin-part, and overlap validation")
    p.add_argument("--title", type=str, default=None, help="Optional viewer header title")
    a = p.parse_args()
    if not (a.html or a.preview or a.check or a.atlas):
        p.error("specify at least one of --check, --atlas, --preview PATH, or --html PATH")
    if a.check:
        issues = validate_rig(a.rig)
        if not issues:
            print(f"rig check ok: {a.rig}")
        else:
            for it in issues:
                print(f"{it['level']}: [{it['part']}] ({it['code']}) {it['message']}")
            if any(it["level"] == "error" for it in issues):
                raise SystemExit(1)
    if a.atlas:
        am = pack_rig_atlas(a.rig)
        print(f"rig atlas ({am['width']}x{am['height']}, {len(am['parts'])} parts) -> {a.rig.parent / am['slices']}")
    if a.preview:
        out_p = render_rig_preview(a.rig, a.preview)
        print(f"rig preview -> {out_p}")
    if a.html:
        out = build_rig_viewer(a.rig, a.html, title=a.title)
        print(f"3D rig viewer -> {out}")


if __name__ == "__main__":
    main()
