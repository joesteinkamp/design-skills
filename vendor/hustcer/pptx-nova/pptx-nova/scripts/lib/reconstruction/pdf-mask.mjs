import { existsSync, mkdtempSync, realpathSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { deflateSync } from 'node:zlib'
import { resolveFilesystemPath } from '../runtime/filesystem-paths.mjs'
import {
  assetEntry,
  checkedAsset,
  checkRect,
  digest,
  limits,
  pngSize,
  readBounded,
  writeJson,
} from './io.mjs'
import { validatePlan } from './plan.mjs'

// Node 20 does not provide zlib.crc32.
function pngChunk(tag, data) {
  const payload = Buffer.concat([Buffer.from(tag, 'ascii'), data])
  let crc = 0xffffffff
  for (const byte of payload) {
    crc ^= byte
    for (let bit = 0; bit < 8; bit++) crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0)
  }
  const length = Buffer.alloc(4)
  length.writeUInt32BE(data.length)
  const checksum = Buffer.alloc(4)
  checksum.writeUInt32BE((crc ^ 0xffffffff) >>> 0)
  return Buffer.concat([length, payload, checksum])
}

function rectangleMask(frame, rectangles) {
  const { width, height } = frame
  const stride = width * 3 + 1
  const rows = Buffer.alloc(stride * height)
  for (const [x, y, w, h] of rectangles) {
    for (let row = y; row < y + h; row++) {
      const start = row * stride + 1 + x * 3
      rows.fill(255, start, start + w * 3)
    }
  }
  const header = Buffer.alloc(13)
  header.writeUInt32BE(width)
  header.writeUInt32BE(height, 4)
  header[8] = 8
  header[9] = 2
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    pngChunk('IHDR', header),
    pngChunk('IDAT', deflateSync(rows)),
    pngChunk('IEND', Buffer.alloc(0)),
  ])
}

export function materializePdfMasks({ runDir, planPath, output }) {
  const root = realpathSync.native(resolveFilesystemPath(runDir))
  const outputPath = resolveFilesystemPath(output)
  if (existsSync(outputPath)) throw new Error('Mask generation needs a fresh output plan path')
  const prepared = readBounded(join(root, 'source-pages.json'), limits.jsonBytes)
  const manifest = JSON.parse(prepared)
  const plan = JSON.parse(readBounded(resolveFilesystemPath(planPath), limits.jsonBytes))
  const sourceSha = digest(prepared)
  if (
    manifest.schemaVersion !== 'reconstruction-source-pages/v1' ||
    plan.schemaVersion !== 'reconstruction-plan/v1' ||
    plan.sourcePagesSha256 !== sourceSha ||
    !Array.isArray(manifest.pages) ||
    manifest.pages.length > limits.pages ||
    !Array.isArray(plan.pages) ||
    plan.pages.length !== manifest.pages.length ||
    plan.pages.some((page, i) => page?.pageId !== manifest.pages[i].pageId)
  ) {
    throw new Error('Mask input must match the prepared source manifest and ordered pages')
  }
  let folder
  let count = 0
  for (const [i, page] of plan.pages.entries()) {
    if (page.pdfPlate?.mask) continue
    const source = manifest.pages[i]
    const repairs = page.objects?.filter((object) => object.repair?.method === 'pdf-text') ?? []
    if (!repairs.length) continue
    if (page.surface !== 'source-raster' || !source.sourcePage || repairs.length > 500)
      throw new Error('Mask generation requires a bounded PDF page with a raster surface')
    const frame = pngSize(checkedAsset(root, source.frame).bytes)
    if (frame.width !== source.frame.width || frame.height !== source.frame.height)
      throw new Error('Prepared PDF frame dimensions changed')
    const rectangles = repairs.map((object) =>
      checkRect(object.repair.rect, frame, object.objectId),
    )
    folder ??= mkdtempSync(join(root, 'pdf-masks-'))
    const file = join(folder, `page-${i + 1}.png`)
    writeFileSync(file, rectangleMask(frame, rectangles), { mode: 0o600, flag: 'wx' })
    const { path, sha256 } = assetEntry(root, file)
    page.pdfPlate = {
      basis: 'Union of the selected PDF text repair rectangles on the prepared raster grid.',
      ...page.pdfPlate,
      mask: { path, sha256 },
    }
    count++
  }
  validatePlan(root, manifest, sourceSha, plan)
  writeJson(outputPath, plan)
  return { status: 'prepared', maskCount: count }
}
