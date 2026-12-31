// Zero-dependency deterministic sprite-stacking runtime:
//   1. Watertight multi-axis inverse-mapped 3D slice rasterizer + recursive parent-child rigs
//   2. Analytical 2-bone & 3-bone sector-clamped limb IK + world-locked terrain-aware gait
//   3. C2-smooth monotone Hermite splines + acceleration-coupled rotorcraft/vehicle motion
//   4. Coupled downwash/wind/shockwave per-slice flexible prop physics + kinematic/gait audits
//
// Works identically in Browser Canvas 2D, OffscreenCanvas, Node.js, Bun, and headless Skia workers.

export const MAT_MATTE = 0;
export const MAT_SATIN = 1;
export const MAT_CHROME = 2;
export const MAT_GLASS = 3;

export const BAYER4 = new Uint8Array([
   0,  8,  2, 10,
  12,  4, 14,  6,
   3, 11,  1,  9,
  15,  7, 13,  5,
]);

export const clamp = (x, lo = 0, hi = 1) => (x < lo ? lo : x > hi ? hi : x);
export const mix = (a, b, k) => a + (b - a) * k;
export const smoothstep = (x) => { const u = clamp(x); return u * u * (3 - 2 * u); };
export const smootherstep = (x) => { const u = clamp(x); return u * u * u * (u * (u * 6 - 15) + 10); };

export const packRgba = (r, g, b, a = 255) =>
  (((a & 255) << 24) | ((b & 255) << 16) | ((g & 255) << 8) | (r & 255)) >>> 0;

export function wrapAngle(a) {
  while (a > Math.PI) a -= Math.PI * 2;
  while (a < -Math.PI) a += Math.PI * 2;
  return a;
}

export function wrapAngleDiff(target, cur) {
  return cur + wrapAngle(target - cur);
}

export function dampedSpring(x, v, target, dt, freq, zeta) {
  const w = 2 * Math.PI * freq;
  const a = w * w * (target - x) - 2 * zeta * w * v;
  const vn = v + a * dt;
  return [x + vn * dt, vn];
}

// ── 1. 3x3 Rotation & Matrix Helpers ─────────────────────────────────────────────────────────────

export function rotAxis(axis, rad) {
  const c = Math.cos(rad), s = Math.sin(rad);
  if (axis === "x") return [1, 0, 0, 0, c, -s, 0, s, c];
  if (axis === "y") return [c, 0, s, 0, 1, 0, -s, 0, c];
  if (axis === "z") return [c, -s, 0, s, c, 0, 0, 0, 1];
  return [1, 0, 0, 0, 1, 0, 0, 0, 1];
}

export function rotXYZ(rx, ry, rz) {
  const cx = Math.cos(rx), sx = Math.sin(rx);
  const cy = Math.cos(ry), sy = Math.sin(ry);
  const cz = Math.cos(rz), sz = Math.sin(rz);
  return [
    cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx,
    sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx,
    -sy,     cy * sx,                cy * cx,
  ];
}

export function rotZXY(turn, pitch, roll) {
  const ct = Math.cos(turn), st = Math.sin(turn);
  const cp = Math.cos(pitch), sp = Math.sin(pitch);
  const cr = Math.cos(roll), sr = Math.sin(roll);
  return [
    ct * cr - st * sp * sr, -st * cp, ct * sr + st * sp * cr,
    st * cr + ct * sp * sr,  ct * cp, st * sr - ct * sp * cr,
    -cp * sr,                sp,      cp * cr,
  ];
}

export function mul3(a, b) {
  return [
    a[0] * b[0] + a[1] * b[3] + a[2] * b[6], a[0] * b[1] + a[1] * b[4] + a[2] * b[7], a[0] * b[2] + a[1] * b[5] + a[2] * b[8],
    a[3] * b[0] + a[4] * b[3] + a[5] * b[6], a[3] * b[1] + a[4] * b[4] + a[5] * b[7], a[3] * b[2] + a[4] * b[5] + a[5] * b[8],
    a[6] * b[0] + a[7] * b[3] + a[8] * b[6], a[6] * b[1] + a[7] * b[4] + a[8] * b[7], a[6] * b[2] + a[7] * b[5] + a[8] * b[8],
  ];
}

export function mulVec3(m, x, y, z) {
  return [
    m[0] * x + m[1] * y + m[2] * z,
    m[3] * x + m[4] * y + m[5] * z,
    m[6] * x + m[7] * y + m[8] * z,
  ];
}

// ── 2. Shared Depth-Buffered Pixel Stage & Watertight Inverse-Mapped Rasterizer ──────────────────

export function createStage(aw, ah) {
  const n = aw * ah;
  const buf32 = new Uint32Array(n);
  const zBuf = new Float32Array(n);
  const idBuf = new Uint16Array(n);
  const shBuf = new Uint8Array(n);
  const emiBuf = new Uint8Array(n);
  return {
    aw, ah, buf32, zBuf, idBuf, shBuf, emiBuf,
    clear(bgCol = packRgba(255, 255, 255)) {
      buf32.fill(bgCol);
      zBuf.fill(-1e9);
      idBuf.fill(0);
      shBuf.fill(0);
      emiBuf.fill(0);
    },
  };
}

/**
 * Decode RGBA pixel buffer(s) of a horizontal slice strip into a compact typed 3D voxel volume.
 * `slices`: `{ width, height, data }` (ImageData or equivalent Uint8ClampedArray/Uint8Array view).
 * Validates `slices.width === w * h` and `slices.height === l` so mismatched strips fail loudly.
 */
export function decodeStripVolume(slices, meta, { normals = null, materials = null, emissive = null, yOffset = 0, isAtlas = false } = {}) {
  const { w, l, h } = meta;
  if (!isAtlas && yOffset === 0 && (slices.width !== w * h || slices.height !== l)) {
    throw new Error(`Strip mismatch for ${meta.name || "part"}: got ${slices.width}x${slices.height}, expected ${w * h}x${l}`);
  }
  if (slices.width < w * h || yOffset + l > slices.height) {
    throw new Error(`Atlas row out of bounds for ${meta.name || "part"}: need ${w * h}x(${yOffset}+${l}), atlas is ${slices.width}x${slices.height}`);
  }
  const sD = slices.data;
  const nD = normals ? normals.data : null;
  const mD = materials ? materials.data : null;
  const eD = emissive ? emissive.data : null;
  const sw = slices.width;
  const n = w * l * h;
  const strideZ = l * w;

  const occ = new Uint8Array(n);
  const rgb = new Uint8Array(n * 3);
  const norm = new Float32Array(n * 3);
  const mat = new Uint8Array(n);
  const emi = new Uint8Array(n);
  const sliceBounds = new Int16Array(h * 4);
  const sliceNonEmpty = new Uint8Array(h);

  for (let z = 0; z < h; z++) {
    let x0 = w, x1 = -1, y0 = l, y1 = -1;
    const xOff = z * w, zB = z * strideZ;
    for (let y = 0; y < l; y++) {
      const rImg = (yOffset + y) * sw + xOff, rVol = zB + y * w;
      for (let x = 0; x < w; x++) {
        const pi = (rImg + x) * 4;
        if (sD[pi + 3] > 127) {
          const vi = rVol + x, ri = vi * 3;
          occ[vi] = 1;
          rgb[ri] = sD[pi]; rgb[ri + 1] = sD[pi + 1]; rgb[ri + 2] = sD[pi + 2];
          if (nD) {
            norm[ri] = nD[pi] / 127.5 - 1;
            norm[ri + 1] = nD[pi + 1] / 127.5 - 1;
            norm[ri + 2] = nD[pi + 2] / 127.5 - 1;
          } else {
            norm[ri] = 0; norm[ri + 1] = 0; norm[ri + 2] = 1;
          }
          mat[vi] = mD ? Math.min(3, Math.round(mD[pi] / 85)) : 0;
          emi[vi] = (eD && eD[pi + 3] > 127) ? 1 : 0;
          if (x < x0) x0 = x;
          if (x > x1) x1 = x;
          if (y < y0) y0 = y;
          if (y > y1) y1 = y;
        }
      }
    }
    sliceBounds[z * 4] = x0;
    sliceBounds[z * 4 + 1] = x1;
    sliceBounds[z * 4 + 2] = y0;
    sliceBounds[z * 4 + 3] = y1;
    sliceNonEmpty[z] = x1 >= x0 ? 1 : 0;
  }

  // Exposed surface points (used for fast ground-shadow projection & grazing fallback)
  const sxL = [], syL = [], szL = [], viL = [];
  for (let z = 0; z < h; z++) {
    if (!sliceNonEmpty[z]) continue;
    const zB = z * strideZ;
    const x0 = sliceBounds[z * 4], x1 = sliceBounds[z * 4 + 1];
    const y0 = sliceBounds[z * 4 + 2], y1 = sliceBounds[z * 4 + 3];
    for (let y = y0; y <= y1; y++) {
      const rVol = zB + y * w;
      for (let x = x0; x <= x1; x++) {
        const vi = rVol + x;
        if (!occ[vi]) continue;
        if (
          x === 0 || x === w - 1 || y === 0 || y === l - 1 || z === 0 || z === h - 1 ||
          !occ[vi - 1] || !occ[vi + 1] || !occ[vi - w] || !occ[vi + w] ||
          !occ[vi - strideZ] || !occ[vi + strideZ]
        ) {
          sxL.push(x); syL.push(y); szL.push(z); viL.push(vi);
        }
      }
    }
  }

  return {
    name: meta.name || "part",
    w, l, h, strideZ,
    offset: meta.offset || [0, 0, 0],
    pivot: meta.pivot || [(w - 1) * 0.5, (l - 1) * 0.5, 0],
    occ, rgb, norm, mat, emi, sliceBounds, sliceNonEmpty,
    surf: {
      count: viL.length,
      x: new Float32Array(sxL),
      y: new Float32Array(syL),
      z: new Float32Array(szL),
      vi: new Int32Array(viL),
    },
  };
}

/**
 * Recursively resolve parent -> child world rotation matrices and offsets for a rig's parts.
 * `stateByName[name]` may override `{ angleDeg, rx, ry, rz, dx, dy, dz, visible }`.
 */
export function composeHierarchy(parts, stateByName = {}, center = [0, 0, 0], explode = 0) {
  const [rcx, rcy, rcz] = center;
  const byName = new Map(parts.map((p) => [p.name, p]));
  const resolved = new Map();
  const visiting = new Set();

  function solve(p) {
    if (resolved.has(p.name)) return resolved.get(p.name);
    if (visiting.has(p.name)) {
      return { R: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0], base: [0, 0, 0], visible: true };
    }
    visiting.add(p.name);
    const st = stateByName[p.name] || {};
    const visSelf = st.visible !== undefined ? !!st.visible : true;
    const deg = st.angleDeg !== undefined ? st.angleDeg : (p.initialAngle || 0);
    let Rloc = p.axis ? rotAxis(p.axis, (deg * Math.PI) / 180) : [1, 0, 0, 0, 1, 0, 0, 0, 1];
    if (st.rx || st.ry || st.rz) {
      Rloc = mul3(Rloc, rotXYZ(st.rx || 0, st.ry || 0, st.rz || 0));
    }

    const [px, py, pz] = p.pivot;
    const rp = mulVec3(Rloc, px, py, pz);
    const midX = p.offset[0] + p.w * 0.5;
    const midY = p.offset[1] + p.l * 0.5;
    const midZ = p.offset[2] + p.h * 0.5;
    const tloc = [
      px - rp[0] + (st.dx || 0) + (midX - rcx) * explode * 0.55,
      py - rp[1] + (st.dy || 0) + (midY - rcy) * explode * 0.55,
      pz - rp[2] + (st.dz || 0) + midZ * explode * 0.65,
    ];

    let R = Rloc, t = tloc, vis = visSelf;
    if (p.parent && byName.has(p.parent)) {
      const par = solve(byName.get(p.parent));
      vis = vis && par.visible;
      R = mul3(par.R, Rloc);
      const rt = mulVec3(par.R, tloc[0], tloc[1], tloc[2]);
      t = [rt[0] + par.t[0], rt[1] + par.t[1], rt[2] + par.t[2]];
    }
    const ro = mulVec3(R, p.offset[0], p.offset[1], p.offset[2]);
    const base = [ro[0] + t[0] - rcx, ro[1] + t[1] - rcy, ro[2] + t[2] - rcz];
    const res = { R, t, base, visible: vis };
    resolved.set(p.name, res);
    visiting.delete(p.name);
    return res;
  }

  for (const p of parts) solve(p);
  return resolved;
}

export function defaultShadeVoxel(r8, g8, b8, wnx, wny, wnz, matId, isEmi, light) {
  if (isEmi) {
    const boost = light.emissiveBoost ?? 1.12;
    return packRgba(
      Math.min(255, Math.round(r8 * boost + 16)),
      Math.min(255, Math.round(g8 * boost + 12)),
      Math.min(255, Math.round(b8 * boost + 8)),
    );
  }
  const ndl = clamp(wnx * light.lx + wny * light.ly + wnz * light.lz, -1, 1);
  const amb = light.ambient ?? 1.0;
  const cel = (ndl > 0.52 ? 1.14 : ndl > 0.12 ? 1.01 : ndl > -0.34 ? 0.87 : 0.73) * amb;
  const ndh = clamp(wnx * light.hx + wny * light.hy + wnz * light.hz, 0, 1);
  let spec = 0;
  if (matId === MAT_SATIN && ndh > 0.85) spec = 18;
  else if (matId === MAT_CHROME && ndh > 0.80) spec = ndh > 0.90 ? 50 : 22;
  else if (matId === MAT_GLASS && ndh > 0.88) spec = 48;
  return packRgba(
    clamp(Math.round(r8 * cel + spec), 0, 255),
    clamp(Math.round(g8 * cel + spec * 0.98), 0, 255),
    clamp(Math.round(b8 * cel + spec * 1.02), 0, 255),
  );
}

export function makeLight(keyDir = [-0.52, -0.40, 0.75], squash = 0.68, { ambient = 1.0, emissiveBoost = 1.12 } = {}) {
  const elev = Math.asin(clamp(squash, 0.2, 1.0));
  const sinE = Math.sin(elev), cosE = Math.cos(elev);
  const kl = Math.hypot(keyDir[0], keyDir[1], keyDir[2]) || 1;
  const lx = keyDir[0] / kl, ly = keyDir[1] / kl, lz = keyDir[2] / kl;
  const hx0 = lx, hy0 = ly + cosE, hz0 = lz + sinE;
  const hl = Math.hypot(hx0, hy0, hz0) || 1;
  return { lx, ly, lz, hx: hx0 / hl, hy: hy0 / hl, hz: hz0 / hl, sinE, cosE, ambient, emissiveBoost };
}

/**
 * Watertight multi-axis inverse-mapped rasterizer into `stage`'s shared depth buffer.
 * Supports arbitrary 3D rotation `M`, tight per-slice bounds culling, vertical `sliceSpread`,
 * and quadratic per-slice wind/downwash bending (`swayX`, `swayY`).
 */
export function drawVolumeInverse(stage, vol, inst, ctx) {
  const { aw, ah, buf32, zBuf, idBuf, emiBuf } = stage;
  const { w, l, h, strideZ, occ, rgb, norm, mat, emi, sliceBounds, sliceNonEmpty } = vol;
  const {
    M, bx, by, bz, partId = 1,
    sliceSpread = 1.0, spreadZ0 = 0.0,
    swayX = 0.0, swayY = 0.0, swayPow = 1.85,
  } = inst;
  const { originX, originY, squash = 0.68, lift = 1.0, light, shadeFn = defaultShadeVoxel } = ctx;
  const { sinE, cosE } = light;

  const isSpread = sliceSpread > 1.05;
  const hasSway = Math.abs(swayX) > 0.02 || Math.abs(swayY) > 0.02;
  const invH = 1.0 / Math.max(1, h - 1);

  const detXY = M[0] * (M[4] * squash - M[7] * lift) - M[1] * (M[3] * squash - M[6] * lift);
  const detXZ = M[0] * (M[5] * squash - M[8] * lift) - M[2] * (M[3] * squash - M[6] * lift);
  const detYZ = M[1] * (M[5] * squash - M[8] * lift) - M[2] * (M[4] * squash - M[7] * lift);

  const useXY = isSpread || hasSway || (Math.abs(detXY) >= Math.abs(detXZ) && Math.abs(detXY) >= Math.abs(detYZ) && Math.abs(detXY) >= 0.16);
  const useXZ = !useXY && Math.abs(detXZ) >= Math.abs(detYZ) && Math.abs(detXZ) >= 0.16;
  const useYZ = !useXY && !useXZ && Math.abs(detYZ) >= 0.16;

  if (useXY && Math.abs(detXY) >= 0.08) {
    const A11 = M[0], A12 = M[1], A21 = M[3] * squash - M[6] * lift, A22 = M[4] * squash - M[7] * lift;
    const invDet = 1.0 / detXY;
    const zStep = (!isSpread && (Math.abs(M[2]) > 0.30 || Math.abs(M[5] * squash - M[8] * lift) > 0.94)) ? 0.5 : 1.0;

    for (let zf = 0; zf < h - 0.01; zf += zStep) {
      const z = Math.min(h - 1, Math.floor(zf));
      if (!sliceNonEmpty[z]) continue;
      const zB = z * strideZ;
      const depthBias = (zf - z) > 0.25 ? -0.25 : 0.0;
      const bOff = z * 4;
      const vx0 = sliceBounds[bOff], vx1 = sliceBounds[bOff + 1];
      const vy0 = sliceBounds[bOff + 2], vy1 = sliceBounds[bOff + 3];

      let swDx = 0, swDy = 0;
      if (hasSway) {
        const kSw = Math.pow(zf * invH, swayPow);
        swDx = swayX * kSw;
        swDy = swayY * kSw;
      }

      const wx0 = bx + M[2] * zf + swDx;
      const wy0 = by + M[5] * zf + swDy;
      let wz0 = bz + M[8] * zf;
      if (isSpread) wz0 = spreadZ0 + (wz0 - spreadZ0) * sliceSpread;

      const sx0 = originX + wx0, sy0 = originY + wy0 * squash - wz0 * lift;
      const c0x = sx0 + A11 * vx0 + A12 * vy0, c0y = sy0 + A21 * vx0 + A22 * vy0;
      const c1x = sx0 + A11 * vx1 + A12 * vy0, c1y = sy0 + A21 * vx1 + A22 * vy0;
      const c2x = sx0 + A11 * vx0 + A12 * vy1, c2y = sy0 + A21 * vx0 + A22 * vy1;
      const c3x = sx0 + A11 * vx1 + A12 * vy1, c3y = sy0 + A21 * vx1 + A22 * vy1;
      const minX = Math.max(1, Math.floor(Math.min(c0x, c1x, c2x, c3x)));
      const maxX = Math.min(aw - 2, Math.ceil(Math.max(c0x, c1x, c2x, c3x)));
      const minY = Math.max(1, Math.floor(Math.min(c0y, c1y, c2y, c3y)));
      const maxY = Math.min(ah - 2, Math.ceil(Math.max(c0y, c1y, c2y, c3y)));
      if (minX > maxX || minY > maxY) continue;

      const fullId = (partId << 7) | (isSpread ? (z & 127) : 0);
      for (let py = minY; py <= maxY; py++) {
        const dy = py - sy0, row = py * aw;
        for (let px = minX; px <= maxX; px++) {
          const dx = px - sx0;
          const vx = Math.round((A22 * dx - A12 * dy) * invDet);
          if (vx < vx0 || vx > vx1) continue;
          const vy = Math.round((-A21 * dx + A11 * dy) * invDet);
          if (vy < vy0 || vy > vy1) continue;
          const vi = zB + vy * w + vx;
          if (!occ[vi]) continue;
          const wy = wy0 + M[3] * vx + M[4] * vy;
          const wz = wz0 + M[6] * vx + M[7] * vy;
          const depth = wy * cosE + wz * sinE + depthBias;
          const idx = row + px;
          if (depth > zBuf[idx]) {
            zBuf[idx] = depth;
            const ri = vi * 3;
            const wnx = M[0] * norm[ri] + M[1] * norm[ri + 1] + M[2] * norm[ri + 2];
            const wny = M[3] * norm[ri] + M[4] * norm[ri + 1] + M[5] * norm[ri + 2];
            const wnz = M[6] * norm[ri] + M[7] * norm[ri + 1] + M[8] * norm[ri + 2];
            buf32[idx] = shadeFn(rgb[ri], rgb[ri + 1], rgb[ri + 2], wnx, wny, wnz, mat[vi], emi[vi], light);
            idBuf[idx] = fullId;
            emiBuf[idx] = emi[vi];
          }
        }
      }
    }
    return;
  }

  if (useXZ) {
    const A11 = M[0], A12 = M[2], A21 = M[3] * squash - M[6] * lift, A22 = M[5] * squash - M[8] * lift;
    const invDet = 1.0 / detXZ;
    for (let yf = 0; yf < l - 0.01; yf += 0.5) {
      const y = Math.min(l - 1, Math.floor(yf));
      const wx0 = bx + M[1] * yf, wy0 = by + M[4] * yf, wz0 = bz + M[7] * yf;
      const sx0 = originX + wx0, sy0 = originY + wy0 * squash - wz0 * lift;
      const c1x = sx0 + A11 * (w - 1), c1y = sy0 + A21 * (w - 1);
      const c2x = sx0 + A12 * (h - 1), c2y = sy0 + A22 * (h - 1);
      const c3x = c1x + A12 * (h - 1), c3y = c1y + A22 * (h - 1);
      const minX = Math.max(1, Math.floor(Math.min(sx0, c1x, c2x, c3x)) - 1);
      const maxX = Math.min(aw - 2, Math.ceil(Math.max(sx0, c1x, c2x, c3x)) + 1);
      const minY = Math.max(1, Math.floor(Math.min(sy0, c1y, c2y, c3y)) - 1);
      const maxY = Math.min(ah - 2, Math.ceil(Math.max(sy0, c1y, c2y, c3y)) + 1);
      if (minX > maxX || minY > maxY) continue;
      for (let py = minY; py <= maxY; py++) {
        const dy = py - sy0, row = py * aw;
        for (let px = minX; px <= maxX; px++) {
          const dx = px - sx0;
          const vx = Math.round((A22 * dx - A12 * dy) * invDet);
          if (vx < 0 || vx >= w) continue;
          const vz = Math.round((-A21 * dx + A11 * dy) * invDet);
          if (vz < 0 || vz >= h) continue;
          const vi = vz * strideZ + y * w + vx;
          if (!occ[vi]) continue;
          const wy = wy0 + M[3] * vx + M[5] * vz, wz = wz0 + M[6] * vx + M[8] * vz;
          const depth = wy * cosE + wz * sinE, idx = row + px;
          if (depth > zBuf[idx]) {
            zBuf[idx] = depth;
            const ri = vi * 3;
            const wnx = M[0] * norm[ri] + M[1] * norm[ri + 1] + M[2] * norm[ri + 2];
            const wny = M[3] * norm[ri] + M[4] * norm[ri + 1] + M[5] * norm[ri + 2];
            const wnz = M[6] * norm[ri] + M[7] * norm[ri + 1] + M[8] * norm[ri + 2];
            buf32[idx] = shadeFn(rgb[ri], rgb[ri + 1], rgb[ri + 2], wnx, wny, wnz, mat[vi], emi[vi], light);
            idBuf[idx] = partId << 7;
            emiBuf[idx] = emi[vi];
          }
        }
      }
    }
    return;
  }

  if (useYZ) {
    const A11 = M[1], A12 = M[2], A21 = M[4] * squash - M[7] * lift, A22 = M[5] * squash - M[8] * lift;
    const invDet = 1.0 / detYZ;
    for (let xf = 0; xf < w - 0.01; xf += 0.5) {
      const x = Math.min(w - 1, Math.floor(xf));
      const wx0 = bx + M[0] * xf, wy0 = by + M[3] * xf, wz0 = bz + M[6] * xf;
      const sx0 = originX + wx0, sy0 = originY + wy0 * squash - wz0 * lift;
      const c1x = sx0 + A11 * (l - 1), c1y = sy0 + A21 * (l - 1);
      const c2x = sx0 + A12 * (h - 1), c2y = sy0 + A22 * (h - 1);
      const c3x = c1x + A12 * (h - 1), c3y = c1y + A22 * (h - 1);
      const minX = Math.max(1, Math.floor(Math.min(sx0, c1x, c2x, c3x)) - 1);
      const maxX = Math.min(aw - 2, Math.ceil(Math.max(sx0, c1x, c2x, c3x)) + 1);
      const minY = Math.max(1, Math.floor(Math.min(sy0, c1y, c2y, c3y)) - 1);
      const maxY = Math.min(ah - 2, Math.ceil(Math.max(sy0, c1y, c2y, c3y)) + 1);
      if (minX > maxX || minY > maxY) continue;
      for (let py = minY; py <= maxY; py++) {
        const dy = py - sy0, row = py * aw;
        for (let px = minX; px <= maxX; px++) {
          const dx = px - sx0;
          const vy = Math.round((A22 * dx - A12 * dy) * invDet);
          if (vy < 0 || vy >= l) continue;
          const vz = Math.round((-A21 * dx + A11 * dy) * invDet);
          if (vz < 0 || vz >= h) continue;
          const vi = vz * strideZ + vy * w + x;
          if (!occ[vi]) continue;
          const wy = wy0 + M[4] * vy + M[5] * vz, wz = wz0 + M[7] * vy + M[8] * vz;
          const depth = wy * cosE + wz * sinE, idx = row + px;
          if (depth > zBuf[idx]) {
            zBuf[idx] = depth;
            const ri = vi * 3;
            const wnx = M[0] * norm[ri] + M[1] * norm[ri + 1] + M[2] * norm[ri + 2];
            const wny = M[3] * norm[ri] + M[4] * norm[ri + 1] + M[5] * norm[ri + 2];
            const wnz = M[6] * norm[ri] + M[7] * norm[ri + 1] + M[8] * norm[ri + 2];
            buf32[idx] = shadeFn(rgb[ri], rgb[ri + 1], rgb[ri + 2], wnx, wny, wnz, mat[vi], emi[vi], light);
            idBuf[idx] = partId << 7;
            emiBuf[idx] = emi[vi];
          }
        }
      }
    }
  }
}

export function drawProjectedShadow(stage, instances, {
  originX, originY, squash = 0.68,
  shiftX = 0.40, shiftY = 0.22,
  nearCol = packRgba(204, 210, 218),
  farCol = packRgba(228, 232, 238),
  dither = false,
} = {}) {
  const { aw, ah, buf32, shBuf } = stage;
  shBuf.fill(0);
  for (let ii = 0; ii < instances.length; ii++) {
    const inst = instances[ii];
    const { vol, M, bx, by, bz, sliceSpread = 1.0, spreadZ0 = 0.0, swayX = 0.0, swayY = 0.0, swayPow = 1.85 } = inst;
    const surf = vol.surf;
    const stride = surf.count > 2200 ? 2 : 1;
    const hasSway = Math.abs(swayX) > 0.02 || Math.abs(swayY) > 0.02;
    const invH = 1.0 / Math.max(1, vol.h - 1);
    for (let k = 0; k < surf.count; k += stride) {
      const lx = surf.x[k], ly = surf.y[k], lz = surf.z[k];
      let wx = bx + M[0] * lx + M[1] * ly + M[2] * lz;
      let wy = by + M[3] * lx + M[4] * ly + M[5] * lz;
      let wz = bz + M[6] * lx + M[7] * ly + M[8] * lz;
      if (hasSway) {
        const kSw = Math.pow(lz * invH, swayPow);
        wx += swayX * kSw; wy += swayY * kSw;
      }
      if (sliceSpread > 1.01) wz = spreadZ0 + (wz - spreadZ0) * sliceSpread;
      wz = Math.max(0, wz);
      const sxp = Math.round(originX + wx + wz * shiftX);
      const syp = Math.round(originY + (wy + wz * shiftY) * squash);
      if (sxp >= 0 && sxp < aw && syp >= 0 && syp < ah) {
        const val = wz < 9 ? 2 : 1;
        const idx = syp * aw + sxp;
        if (val > shBuf[idx]) shBuf[idx] = val;
      }
    }
  }
  for (let py = 0; py < ah; py++) {
    const row = py * aw, bRow = (py & 3) << 2;
    for (let px = 0; px < aw; px++) {
      const v = shBuf[row + px];
      if (!v) continue;
      if (dither && BAYER4[bRow | (px & 3)] >= (v === 2 ? 12 : 8)) continue;
      buf32[row + px] = v === 2 ? nearCol : farCol;
    }
  }
}

export function applyOutlines(stage, {
  outlineCol = packRgba(22, 26, 32),
  creaseCol = packRgba(34, 40, 48),
  sliceRimCol = packRgba(52, 60, 74),
  creaseDepth = 3.5,
  isSpread = false,
} = {}) {
  const { aw, ah, buf32, zBuf, idBuf } = stage;
  for (let y = 1; y < ah - 1; y++) {
    const row = y * aw;
    for (let x = 1; x < aw - 1; x++) {
      const i = row + x, id = idBuf[i];
      if (id === 0) {
        if (idBuf[i - 1] || idBuf[i + 1] || idBuf[i - aw] || idBuf[i + aw]) buf32[i] = outlineCol;
      } else {
        const pid = id >> 7;
        const nr = idBuf[i + 1], nb = idBuf[i + aw];
        if (
          (nr && (nr >> 7) !== pid && zBuf[i] - zBuf[i + 1] > creaseDepth) ||
          (nb && (nb >> 7) !== pid && zBuf[i] - zBuf[i + aw] > creaseDepth)
        ) {
          buf32[i] = creaseCol;
        } else if (isSpread && nb && (nb >> 7) === pid && nb !== id && zBuf[i] > zBuf[i + aw]) {
          buf32[i] = sliceRimCol;
        }
      }
    }
  }
}

// ── 3. Analytical Sector-Clamped 2-Bone & 3-Bone Limb IK + World-Locked Gait ─────────────────────

/**
 * Exact 2-bone analytical limb IK (coxa yaw + femur/tibia pitch) with sector clamping so adjacent
 * legs can never cross or tangle. Positive `femurPitch` lifts the knee upward (classic arachnid arch).
 */
export function solveLimbIK2(hip, foot, L1, L2, {
  nomYaw = null,
  maxYawDelta = 0.58,
  coxaLen = 0.0,
  kneeUp = true,
} = {}) {
  const dx = foot[0] - hip[0], dy = foot[1] - hip[1], dz = foot[2] - hip[2];
  let yaw = Math.atan2(dy, dx);
  let clamped = false;
  if (nomYaw != null) {
    const delta = wrapAngle(yaw - nomYaw);
    if (Math.abs(delta) > maxYawDelta) {
      yaw = nomYaw + clamp(delta, -maxYawDelta, maxYawDelta);
      clamped = true;
    }
  }
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const rawHoriz = Math.hypot(dx, dy);
  const horiz = Math.max(0.5, rawHoriz - coxaLen);
  const rawDist = Math.hypot(horiz, dz);
  const maxReach = L1 + L2 - 0.4;
  const minReach = Math.max(1.0, Math.abs(L1 - L2) + 0.4);
  const dist = clamp(rawDist, minReach, maxReach);
  const phi = Math.atan2(dz, horiz);
  const cosA = clamp((L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist), -1, 1);
  const femurPitch = kneeUp ? phi + Math.acos(cosA) : phi - Math.acos(cosA);

  const femX = hip[0] + cy * coxaLen, femY = hip[1] + sy * coxaLen, femZ = hip[2];
  const knee = [
    femX + cy * L1 * Math.cos(femurPitch),
    femY + sy * L1 * Math.cos(femurPitch),
    femZ + L1 * Math.sin(femurPitch),
  ];
  const kHoriz = Math.max(0.5, Math.hypot(foot[0] - knee[0], foot[1] - knee[1]));
  const tibiaPitch = Math.atan2(foot[2] - knee[2], kHoriz);
  return {
    yaw, femurPitch, tibiaPitch,
    femurOrigin: [femX, femY, femZ],
    knee,
    reachRatio: rawDist / (L1 + L2),
    clamped,
  };
}

/**
 * Exact 3-segment biological arachnid/insect IK (femur, patella-tibia, steep tarsus tip).
 */
export function solveLimbIK3(hip, foot, L1, L2, L3, {
  nomYaw = null,
  maxYawDelta = 0.24,
  tarsusPitchNear = -1.14,
  tarsusPitchFar = -0.68,
} = {}) {
  const dx = foot[0] - hip[0], dy = foot[1] - hip[1], dz = foot[2] - hip[2];
  let yaw = Math.atan2(dy, dx);
  let clamped = false;
  if (nomYaw != null) {
    const delta = wrapAngle(yaw - nomYaw);
    if (Math.abs(delta) > maxYawDelta) {
      yaw = nomYaw + clamp(delta, -maxYawDelta, maxYawDelta);
      clamped = true;
    }
  }
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const horiz = Math.max(1.0, Math.hypot(dx, dy));
  const rawDist = Math.hypot(horiz, dz);
  const reachRatio = rawDist / (L1 + L2 + L3);
  const tarsusPitch = mix(tarsusPitchNear, tarsusPitchFar, clamp((reachRatio - 0.65) / 0.30, 0, 1));
  const ar = Math.max(1.0, horiz - L3 * Math.cos(tarsusPitch));
  const az = dz - L3 * Math.sin(tarsusPitch);

  const dist = clamp(Math.hypot(ar, az), Math.max(1.0, Math.abs(L1 - L2) + 0.4), L1 + L2 - 0.5);
  const phi = Math.atan2(az, ar);
  const cosA = clamp((L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist), -1, 1);
  const femurPitch = phi + Math.acos(cosA);

  const knee = [
    hip[0] + cy * L1 * Math.cos(femurPitch),
    hip[1] + sy * L1 * Math.cos(femurPitch),
    hip[2] + L1 * Math.sin(femurPitch),
  ];
  const ankle = [hip[0] + cy * ar, hip[1] + sy * ar, hip[2] + az];
  const tibiaPitch = Math.atan2(ankle[2] - knee[2], Math.max(0.5, Math.hypot(ankle[0] - knee[0], ankle[1] - knee[1])));
  return { yaw, femurPitch, tibiaPitch, tarsusPitch, knee, ankle, reachRatio, clamped };
}

/**
 * Deterministic world-space foot-locked multi-legged gait scheduler (`tetrapod` 8-leg, `quadruped`
 * 4-leg, `biped` 2-leg, or custom `groups`). Guarantees zero foot-sliding during stance and emits
 * millisecond-locked `stepEvents` for frame-accurate foley.
 */
export function createGaitController(legs, {
  groups = null,
  stepDur = 0.13,
  stepHeight = 8.0,
  strideThresh = 5.4,
  stagger = 0.019,
  lead = 0.08,
  flare = 2.4,
  groundZ = () => 0,
} = {}) {
  const n = legs.length;
  const gaitGroups = groups || (
    n === 8 ? [[4, 1, 6, 3], [0, 5, 2, 7]]
      : n === 4 ? [[0, 3], [1, 2]]
        : [[0], [1]]
  );
  const fx = new Float64Array(n), fy = new Float64Array(n), fz = new Float64Array(n);
  const active = new Uint8Array(n);
  const startT = new Float64Array(n);
  const fromX = new Float64Array(n), fromY = new Float64Array(n), fromZ = new Float64Array(n);
  const toX = new Float64Array(n), toY = new Float64Array(n), toZ = new Float64Array(n);
  const flareX = new Float64Array(n), flareY = new Float64Array(n);
  const queuedT = new Float64Array(n).fill(-1e9);
  const stepEvents = [];
  let lastGroup = gaitGroups.length - 1;

  function idealFoot(li, bx, by, turn, stanceScale = 1.0) {
    const c = Math.cos(turn), s = Math.sin(turn);
    const lx = legs[li].stanceLocal[0] * stanceScale;
    const ly = legs[li].stanceLocal[1] * stanceScale;
    return [bx + c * lx - s * ly, by + s * lx + c * ly];
  }

  function reset(bx, by, turn, stanceScale = 1.0) {
    active.fill(0);
    queuedT.fill(-1e9);
    stepEvents.length = 0;
    for (let li = 0; li < n; li++) {
      const [ix, iy] = idealFoot(li, bx, by, turn, stanceScale);
      fx[li] = ix; fy[li] = iy; fz[li] = groundZ(ix, iy);
    }
  }

  function launch(li, tNow, tx, ty, bx, by, useFlare = true) {
    active[li] = 1;
    startT[li] = tNow;
    fromX[li] = fx[li]; fromY[li] = fy[li]; fromZ[li] = fz[li];
    toX[li] = tx; toY[li] = ty; toZ[li] = groundZ(tx, ty);
    if (useFlare && flare > 0) {
      const rx = tx - bx, ry = ty - by, rl = Math.hypot(rx, ry) || 1;
      flareX[li] = (rx / rl) * flare;
      flareY[li] = (ry / rl) * flare;
    } else {
      flareX[li] = 0; flareY[li] = 0;
    }
    stepEvents.push({ tLand: +(tNow + stepDur).toFixed(4), leg: li, x: +tx.toFixed(2), y: +ty.toFixed(2), z: +toZ[li].toFixed(2) });
  }

  function step(t, { bx, by, turn, vx = 0, vy = 0, angV = 0, walkMode = 1, stanceScale = 1.0 }) {
    for (let li = 0; li < n; li++) {
      if (queuedT[li] > -1e8 && t >= queuedT[li]) {
        queuedT[li] = -1e9;
        if (!active[li]) {
          const [lx, ly] = idealFoot(li, bx + vx * lead, by + vy * lead, turn + angV * lead, stanceScale);
          launch(li, t, lx, ly, bx, by, true);
        }
      }
    }

    const anyBusy = gaitGroups.some((g) => g.some((li) => active[li] || queuedT[li] > -1e8));
    if (walkMode === 1 && !anyBusy) {
      const nextG = (lastGroup + 1) % gaitGroups.length;
      const errOf = (grp) => {
        let m = 0;
        for (const li of grp) {
          const [ix, iy] = idealFoot(li, bx, by, turn, stanceScale);
          const d = Math.hypot(fx[li] - ix, fy[li] - iy);
          if (d > m) m = d;
        }
        return m;
      };
      const pick = errOf(gaitGroups[nextG]) > strideThresh
        ? nextG
        : (errOf(gaitGroups[lastGroup]) > strideThresh * 1.55 ? lastGroup : -1);
      if (pick >= 0) {
        lastGroup = pick;
        const grp = gaitGroups[pick];
        for (let k = 0; k < grp.length; k++) {
          const li = grp[k];
          if (k === 0) {
            const [lx, ly] = idealFoot(li, bx + vx * lead, by + vy * lead, turn + angV * lead, stanceScale);
            launch(li, t, lx, ly, bx, by, true);
          } else {
            queuedT[li] = t + k * stagger;
          }
        }
      }
    } else if (walkMode === 2 && !anyBusy) {
      let bestLi = -1, bestErr = strideThresh * 0.65;
      for (let li = 0; li < n; li++) {
        const [ix, iy] = idealFoot(li, bx, by, turn, stanceScale);
        const d = Math.hypot(fx[li] - ix, fy[li] - iy);
        if (d > bestErr) { bestErr = d; bestLi = li; }
      }
      if (bestLi >= 0) {
        const [ix, iy] = idealFoot(bestLi, bx, by, turn, stanceScale);
        launch(bestLi, t, ix, iy, bx, by, false);
      }
    }

    for (let li = 0; li < n; li++) {
      if (active[li]) {
        const u = clamp((t - startT[li]) / stepDur, 0, 1);
        const su = smoothstep(u);
        const arc = Math.sin(u * Math.PI);
        fx[li] = mix(fromX[li], toX[li], su) + flareX[li] * arc;
        fy[li] = mix(fromY[li], toY[li], su) + flareY[li] * arc;
        const zLin = mix(fromZ[li], toZ[li], su);
        const zClear = Math.max(fromZ[li], toZ[li]) - zLin;
        fz[li] = zLin + (zClear + stepHeight) * Math.pow(arc, 0.78);
        if (u >= 1) {
          active[li] = 0;
          fx[li] = toX[li]; fy[li] = toY[li]; fz[li] = toZ[li];
        }
      }
    }
    return { fx, fy, fz, active };
  }

  return { reset, step, idealFoot, fx, fy, fz, active, stepEvents };
}

/**
 * Audit a recorded multi-legged simulation for leg over-extension, adjacent leg crossing/tangling,
 * and stance foot-sliding.
 */
export function auditGait(frames) {
  let maxReach = 0;
  let minClearanceDeg = 180;
  let maxStanceSlide = 0;
  let prev = null;

  for (const fr of frames) {
    const yaws = [];
    for (let li = 0; li < fr.legs.length; li++) {
      const lg = fr.legs[li];
      if (lg.reachRatio > maxReach) maxReach = lg.reachRatio;
      yaws.push(lg.yaw);
      if (prev && !lg.active && !prev.legs[li].active) {
        const slide = Math.hypot(lg.foot[0] - prev.legs[li].foot[0], lg.foot[1] - prev.legs[li].foot[1]);
        if (slide > maxStanceSlide) maxStanceSlide = slide;
      }
    }
    for (let i = 0; i < yaws.length; i++) {
      for (let j = i + 1; j < yaws.length; j++) {
        const sep = Math.abs(wrapAngle(yaws[i] - yaws[j])) * (180 / Math.PI);
        if (sep < minClearanceDeg) minClearanceDeg = sep;
      }
    }
    prev = fr;
  }
  return { maxReach, minClearanceDeg, maxStanceSlide };
}

// ── 4. C2-Smooth Monotone Splines, Coupled Flight Dynamics & Flexible Props ──────────────────────

/**
 * Fritsch-Carlson monotone cubic Hermite spline evaluator over `keys = [{ t, ...channels }]`.
 * Zero ringing/overshoot between keyframes; returns `{ val, vel }` per requested channel.
 */
export function createMonotoneSpline(keys, channels) {
  const n = keys.length;
  if (n < 2) throw new Error("createMonotoneSpline needs at least 2 keyframes");
  const ts = keys.map((k) => k.t);
  const tangents = {};

  for (const ch of channels) {
    const ys = keys.map((k) => k[ch]);
    const d = new Float64Array(n - 1);
    const m = new Float64Array(n);
    for (let i = 0; i < n - 1; i++) {
      const h = Math.max(1e-6, ts[i + 1] - ts[i]);
      d[i] = (ys[i + 1] - ys[i]) / h;
    }
    m[0] = d[0];
    m[n - 1] = d[n - 2];
    for (let i = 1; i < n - 1; i++) {
      m[i] = (d[i - 1] * d[i] <= 0) ? 0 : 0.5 * (d[i - 1] + d[i]);
    }
    // Fritsch-Carlson monotonicity limiter (prevents overshoot)
    for (let i = 0; i < n - 1; i++) {
      if (Math.abs(d[i]) < 1e-9) {
        m[i] = 0; m[i + 1] = 0;
      } else {
        const a = m[i] / d[i], b = m[i + 1] / d[i];
        const s2 = a * a + b * b;
        if (s2 > 9) {
          const tau = 3 / Math.sqrt(s2);
          m[i] = tau * a * d[i];
          m[i + 1] = tau * b * d[i];
        }
      }
    }
    tangents[ch] = { ys, m };
  }

  return function evalAt(t) {
    const val = {}, vel = {};
    if (t <= ts[0]) {
      for (const ch of channels) { val[ch] = tangents[ch].ys[0]; vel[ch] = 0; }
      return { val, vel };
    }
    if (t >= ts[n - 1]) {
      for (const ch of channels) { val[ch] = tangents[ch].ys[n - 1]; vel[ch] = 0; }
      return { val, vel };
    }
    let i = 0;
    while (i < n - 2 && t > ts[i + 1]) i++;
    const h = Math.max(1e-6, ts[i + 1] - ts[i]);
    const u = (t - ts[i]) / h;
    const u2 = u * u, u3 = u2 * u;
    const h00 = 2 * u3 - 3 * u2 + 1;
    const h10 = u3 - 2 * u2 + u;
    const h01 = -2 * u3 + 3 * u2;
    const h11 = u3 - u2;
    const d00 = 6 * u2 - 6 * u;
    const d10 = 3 * u2 - 4 * u + 1;
    const d01 = -6 * u2 + 6 * u;
    const d11 = 3 * u2 - 2 * u;

    for (const ch of channels) {
      const { ys, m } = tangents[ch];
      val[ch] = h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1];
      vel[ch] = (d00 * ys[i] + d01 * ys[i + 1]) / h + d10 * m[i] + d11 * m[i + 1];
    }
    return { val, vel };
  };
}

/**
 * Step a heavy inertial helicopter / aircraft body with acceleration-coupled cyclic pitch and
 * coordinated bank roll (forward acceleration -> nose dip, braking -> nose-up flare, turn -> bank).
 * Assumes native nose faces `-Y` (`fwd = [sin(turn), -cos(turn)]`, `right = [cos(turn), sin(turn)]`).
 */
export function stepRotorcraftCoupled(state, target, dt, {
  posFreq = 1.4, posZeta = 0.94,
  altFreq = 1.8, altZeta = 0.90,
  yawFreq = 1.25, yawZeta = 0.92,
  maxTurnRate = 1.55,
  attFreq = 2.0, attZeta = 0.85,
  pitchAccelGain = 0.0024,
  pitchDragGain = 0.0014,
  rollAccelGain = 0.0038,
  maxPitch = 0.28,
  maxRoll = 0.38,
} = {}) {
  const prevVx = state.vx, prevVy = state.vy;
  [state.x, state.vx] = dampedSpring(state.x, state.vx, target.x, dt, posFreq, posZeta);
  [state.y, state.vy] = dampedSpring(state.y, state.vy, target.y, dt, posFreq, posZeta);
  [state.alt, state.vz] = dampedSpring(state.alt, state.vz, target.alt, dt, altFreq, altZeta);
  if (state.alt < 0) { state.alt = 0; state.vz = 0; }

  const wantTurn = wrapAngleDiff(target.turn, state.turn);
  const wY = 2 * Math.PI * yawFreq;
  const aY = wY * wY * (wantTurn - state.turn) - 2 * yawZeta * wY * state.turnV;
  state.turnV = clamp(state.turnV + aY * dt, -maxTurnRate, maxTurnRate);
  state.turn += state.turnV * dt;

  const ax = (state.vx - prevVx) / dt;
  const ay = (state.vy - prevVy) / dt;
  const fwdX = Math.sin(state.turn), fwdY = -Math.cos(state.turn);
  const rgtX = Math.cos(state.turn), rgtY = Math.sin(state.turn);

  const aFwd = ax * fwdX + ay * fwdY;
  const vFwd = state.vx * fwdX + state.vy * fwdY;
  const aLat = ax * rgtX + ay * rgtY;

  const airK = clamp(state.alt / 4.0, 0, 1);
  const tPitch = airK * clamp(aFwd * pitchAccelGain + vFwd * pitchDragGain + (target.pitchBias || 0), -maxPitch, maxPitch);
  const tRoll = airK * clamp(-aLat * rollAccelGain + (target.rollBias || 0), -maxRoll, maxRoll);

  [state.pitch, state.pitchV] = dampedSpring(state.pitch, state.pitchV, tPitch, dt, attFreq, attZeta);
  [state.roll, state.rollV] = dampedSpring(state.roll, state.rollV, tRoll, dt, attFreq, attZeta);
  return state;
}

/**
 * Step 2nd-order damped 2D bend springs for flexible environment props (trees, scrub, ferns, poles)
 * driven by radial rotor downwash, ambient breeze, and expanding blast-wave impulses.
 */
export function stepFlexibleProps(props, {
  t = 0,
  dt = 1 / 240,
  downwash = null,   // { x, y, alt, strength, radius = 95, geHeight = 24 }
  wind = [0.6, 0.2],
  blasts = [],       // [{ t, x, y, power, speed = 320 }]
} = {}) {
  for (let i = 0; i < props.length; i++) {
    const p = props[i];
    if (!p.flex) continue;
    let fx = wind[0] * (0.7 + 0.3 * Math.sin(t * 1.4 + i * 1.7));
    let fy = wind[1] * (0.7 + 0.3 * Math.cos(t * 1.1 + i * 2.3));

    if (downwash && downwash.strength > 0.01) {
      const dx = p.x - downwash.x, dy = p.y - downwash.y;
      const dist = Math.hypot(dx, dy);
      const R = downwash.radius || 95;
      const Hge = downwash.geHeight || 24;
      const ge = 1.0 / (1.0 + (Math.max(0, downwash.alt) / Hge) ** 2);
      const mag = downwash.strength * ge * Math.exp(-((dist / R) ** 2)) * (dist > 2 ? 1 : dist / 2);
      const flutter = 1.0 + 0.16 * Math.sin(t * 28.0 + i * 1.9);
      const invD = 1.0 / Math.max(1.0, dist);
      fx += dx * invD * mag * flutter * p.flex;
      fy += dy * invD * mag * flutter * p.flex;
    }

    for (let bi = 0; bi < blasts.length; bi++) {
      const b = blasts[bi];
      const age = t - b.t;
      if (age < 0 || age > 1.2) continue;
      const dx = p.x - b.x, dy = p.y - b.y;
      const dist = Math.hypot(dx, dy);
      const waveR = age * (b.speed || 320);
      const ring = Math.exp(-(((dist - waveR) / 26) ** 2)) * Math.exp(-age * 2.8);
      if (ring > 0.01) {
        const invD = 1.0 / Math.max(4.0, dist);
        fx += dx * invD * ring * b.power * 18.0 * p.flex;
        fy += dy * invD * ring * b.power * 18.0 * p.flex;
      }
    }

    [p.bx, p.vbx] = dampedSpring(p.bx || 0, p.vbx || 0, fx, dt, p.freq || 1.65, p.zeta || 0.56);
    [p.by, p.vby] = dampedSpring(p.by || 0, p.vby || 0, fy, dt, p.freq || 1.65, p.zeta || 0.56);
  }
}

/**
 * Audit a recorded rigid-body trajectory for sudden speed, acceleration, or angular-rate spikes.
 */
/**
 * Decode one part directly out of a packed rig atlas (`pack_rig_atlas()` in articulate.py).
 */
export function decodeAtlasPart(atlasImages, rigMeta, partMeta) {
  const row = rigMeta.atlas?.parts?.[partMeta.name];
  if (!row) throw new Error(`Part '${partMeta.name}' not found in rig.atlas.parts`);
  return decodeStripVolume(atlasImages.slices, partMeta, {
    normals: atlasImages.normals || null,
    materials: atlasImages.materials || null,
    emissive: atlasImages.emissive || null,
    yOffset: row.y,
    isAtlas: true,
  });
}

/**
 * Decode a crisp 1px-outlined opaque VFX strip exported by `scripts/vfx.py`.
 */
export function decodeVfxStrip(imgData, spec) {
  const { frames, fw, fh, anchor = [Math.floor(fw / 2), Math.floor(fh / 2)] } = spec;
  if (imgData.width !== frames * fw || imgData.height !== fh) {
    throw new Error(`VFX strip size mismatch: got ${imgData.width}x${imgData.height}, expected ${frames * fw}x${fh}`);
  }
  const data = imgData.data;
  const sw = imgData.width;
  const list = [];
  for (let f = 0; f < frames; f++) {
    const px32 = new Uint32Array(fw * fh);
    const occ = new Uint8Array(fw * fh);
    const xOff = f * fw;
    for (let y = 0; y < fh; y++) {
      const sRow = y * sw + xOff, dRow = y * fw;
      for (let x = 0; x < fw; x++) {
        const pi = (sRow + x) * 4;
        if (data[pi + 3] > 127) {
          occ[dRow + x] = 1;
          px32[dRow + x] = packRgba(data[pi], data[pi + 1], data[pi + 2]);
        }
      }
    }
    list.push({ px32, occ });
  }
  return { frames, fw, fh, ax: anchor[0], ay: anchor[1], list };
}

/**
 * Blit one opaque pixel-art VFX frame into `stage`, depth-tested against the shared `zBuf`.
 */
export function blitVfxFrame(stage, sheet, frameIdx, cx, cy, depth, { scale = 1.0, flipX = false, ignoreZ = false } = {}) {
  const { aw, ah, buf32, zBuf } = stage;
  const fi = clamp(Math.floor(frameIdx), 0, sheet.frames - 1);
  const fr = sheet.list[fi];
  const { fw, fh, ax, ay } = sheet;
  const outW = Math.max(1, Math.round(fw * scale));
  const outH = Math.max(1, Math.round(fh * scale));
  const x0 = Math.round(cx - ax * scale);
  const y0 = Math.round(cy - ay * scale);
  const invS = 1.0 / scale;

  for (let dy = 0; dy < outH; dy++) {
    const py = y0 + dy;
    if (py < 0 || py >= ah) continue;
    const sy = Math.min(fh - 1, Math.floor(dy * invS));
    const sRow = sy * fw, dRow = py * aw;
    for (let dx = 0; dx < outW; dx++) {
      const px = x0 + dx;
      if (px < 0 || px >= aw) continue;
      let sx = Math.min(fw - 1, Math.floor(dx * invS));
      if (flipX) sx = fw - 1 - sx;
      const si = sRow + sx;
      if (!fr.occ[si]) continue;
      const di = dRow + px;
      if (!ignoreZ && depth <= zBuf[di]) continue;
      if (!ignoreZ) zBuf[di] = depth;
      buf32[di] = fr.px32[si];
    }
  }
}

export function auditKinematics(samples, dt) {
  let maxSpeed = 0, maxAccel = 0, maxTurnRateDeg = 0, maxPitchRateDeg = 0, maxRollRateDeg = 0;
  let prevVx = 0, prevVy = 0;
  const r2d = 180 / Math.PI;
  for (let i = 1; i < samples.length; i++) {
    const a = samples[i - 1], b = samples[i];
    const vx = (b.x - a.x) / dt, vy = (b.y - a.y) / dt;
    const spd = Math.hypot(vx, vy);
    if (spd > maxSpeed) maxSpeed = spd;
    if (i > 1) {
      const acc = Math.hypot(vx - prevVx, vy - prevVy) / dt;
      if (acc > maxAccel) maxAccel = acc;
    }
    const tr = Math.abs(wrapAngle(b.turn - a.turn)) / dt * r2d;
    const pr = Math.abs((b.pitch || 0) - (a.pitch || 0)) / dt * r2d;
    const rr = Math.abs((b.roll || 0) - (a.roll || 0)) / dt * r2d;
    if (tr > maxTurnRateDeg) maxTurnRateDeg = tr;
    if (pr > maxPitchRateDeg) maxPitchRateDeg = pr;
    if (rr > maxRollRateDeg) maxRollRateDeg = rr;
    prevVx = vx; prevVy = vy;
  }
  return { maxSpeed, maxAccel, maxTurnRateDeg, maxPitchRateDeg, maxRollRateDeg };
}
