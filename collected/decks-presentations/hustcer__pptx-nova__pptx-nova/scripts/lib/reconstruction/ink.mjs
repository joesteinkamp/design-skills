import { inflateSync } from 'node:zlib'
import { pngSize } from './io.mjs'

function paeth(left, above, corner) {
  const prediction = left + above - corner
  const dl = Math.abs(prediction - left)
  const da = Math.abs(prediction - above)
  const dc = Math.abs(prediction - corner)
  if (dl <= da && dl <= dc) return left
  return da <= dc ? above : corner
}

// Only xdoc's non-interlaced 8-bit RGB(A) output is eligible for local ink analysis.
export function readInkPixels(bytes) {
  const { width, height } = pngSize(bytes)
  const channels = { 2: 3, 6: 4 }[bytes[25]]
  if (
    !channels ||
    bytes[24] !== 8 ||
    bytes.subarray(26, 29).some(Boolean) ||
    width * height > 8_000_000
  )
    return null
  const chunks = []
  for (let i = 8; i + 12 <= bytes.length;) {
    const length = bytes.readUInt32BE(i)
    const next = i + 12 + length
    if (next > bytes.length) throw new Error('Truncated xdoc PNG chunk')
    const type = bytes.toString('ascii', i + 4, i + 8)
    if (type === 'IDAT') chunks.push(bytes.subarray(i + 8, next - 4))
    if (type === 'tRNS') return null
    if (type === 'IEND') break
    i = next
  }
  const stride = width * channels + 1
  const raw = inflateSync(Buffer.concat(chunks), { maxOutputLength: height * stride })
  if (raw.length !== height * stride) throw new Error('Unexpected xdoc PNG scanline size')
  for (let y = 0; y < height; y++) {
    const row = y * stride
    const filter = raw[row]
    if (!filter) continue
    if (filter > 4) throw new Error('Unknown xdoc PNG scanline filter')
    for (let i = 1; i < stride; i++) {
      const left = i > channels ? raw[row + i - channels] : 0
      const above = y ? raw[row + i - stride] : 0
      const corner = y && i > channels ? raw[row + i - stride - channels] : 0
      let reference
      switch (filter) {
        case 1:
          reference = left
          break
        case 2:
          reference = above
          break
        case 3:
          reference = (left + above) >> 1
          break
        default:
          reference = paeth(left, above, corner)
      }
      raw[row + i] += reference
    }
  }
  return {
    width,
    height,
    pixel(x, y) {
      const offset = y * stride + 1 + x * channels
      if (channels === 4 && raw[offset + 3] !== 255) return -1
      return raw.readUIntBE(offset, 3)
    },
  }
}

export function compareOpaqueRegions(source, candidate, total, regions) {
  if (
    !source ||
    !candidate ||
    source.width !== candidate.width ||
    source.height !== candidate.height
  )
    return null
  const { width, height } = source
  let changed = 0
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const left = source.pixel(x, y)
      const right = candidate.pixel(x, y)
      if (left < 0 || right < 0) return null
      if (left !== right) changed++
    }
  }
  if (changed !== total) return null
  return regions.map(([x, y, w, h]) => {
    let changedInside = 0
    for (let row = y; row < y + h; row++) {
      for (let col = x; col < x + w; col++) {
        if (source.pixel(col, row) !== candidate.pixel(col, row)) changedInside++
      }
    }
    return { selectedPixels: w * h, changedInside, changedOutside: total - changedInside }
  })
}

function contrast(a, b) {
  return Math.max(
    ...[0, 8, 16].map((shift) => Math.abs(((a >> shift) & 255) - ((b >> shift) & 255))),
  )
}

export function measureInk(image, [x, y, w, h]) {
  if (!image || x < 1 || y < 1 || x + w >= image.width || y + h >= image.height || w * h > 180_000)
    return null
  const { pixel } = image
  const background = pixel(x - 1, y - 1)
  if (background < 0) return null
  for (let i = x - 1; i <= x + w; i++) {
    if (pixel(i, y - 1) !== background || pixel(i, y + h) !== background) return null
  }
  for (let j = y; j < y + h; j++) {
    if (pixel(x - 1, j) !== background || pixel(x + w, j) !== background) return null
  }
  let l = x + w
  let t = y + h
  let r = x
  let b = y
  let count = 0
  const colors = new Map()
  for (let j = y; j < y + h; j++) {
    for (let i = x; i < x + w; i++) {
      const value = pixel(i, j)
      if (value < 0) return null
      if (value === background) continue
      l = Math.min(l, i)
      t = Math.min(t, j)
      r = Math.max(r, i + 1)
      b = Math.max(b, j + 1)
      count++
      colors.set(value, (colors.get(value) ?? 0) + 1)
    }
  }
  if (!count) return { background, bounds: null, count }
  const foreground = [...colors].reduce(
    (best, [rgb, n]) => {
      const distance = contrast(rgb, background)
      if (distance < 48) return best
      const score = n * distance ** 2
      return score > best.score ? { rgb, score, n } : best
    },
    { score: 0, n: 0 },
  )
  return {
    background,
    bounds: [l, t, r, b],
    count,
    foreground: foreground.rgb,
    dominant: foreground.n / count,
  }
}
