import { checkRect } from './io.mjs'
import { financialDisagreements, financialRescanRegions } from './ocr-regions.mjs'

function ocrRegions(pdf, frame) {
  if (!pdf?.some((fragment) => fragment.disposition === 'needs-visible-check')) return [null]
  const candidates = pdf.filter(
    (fragment) =>
      fragment.disposition === 'ocr' &&
      !fragment.hyphenHint &&
      !/^\s+$/u.test(fragment.rawText ?? ''),
  )
  // Visible PDF glyphs can coexist with a scan or outlined text. Retain a
  // full-frame OCR observation even when the native glyphs look healthy.
  if (!candidates.length) return [null]
  if (candidates.some((fragment) => fragment.pixelBounds === null)) return [null]
  const bands = []
  const boxes = candidates
    .map((fragment) => fragment.pixelBounds)
    .sort((a, b) => a[1] - b[1] || a[0] - b[0])
  for (const [l, t, r, b] of boxes) {
    let pending = [l, t, r, b]
    for (let i = bands.length - 1; i >= 0; i--) {
      const box = bands[i]
      if (
        pending[0] <= box[2] + 24 &&
        pending[2] >= box[0] - 24 &&
        pending[1] <= box[3] + 4 &&
        pending[3] >= box[1] - 4
      ) {
        pending = [
          Math.min(pending[0], box[0]),
          Math.min(pending[1], box[1]),
          Math.max(pending[2], box[2]),
          Math.max(pending[3], box[3]),
        ]
        bands.splice(i, 1)
      }
    }
    bands.push(pending)
    if (bands.length >= 8) return [null]
  }
  const local = bands.map(([l, t, r, b]) => {
    const x = Math.max(0, Math.floor(l) - 4)
    const y = Math.max(0, Math.floor(t) - 4)
    return [
      x,
      y,
      Math.min(frame.width, Math.ceil(r) + 4) - x,
      Math.min(frame.height, Math.ceil(b) + 4) - y,
    ]
  })
  return [...local, null]
}

function bindObservation(report, frame, rect, index) {
  if (
    report.schemaVersion !== 'image-ocr/v1' ||
    report.inputSha256 !== frame.sha256 ||
    JSON.stringify(
      report.rect ? [report.rect.x, report.rect.y, report.rect.width, report.rect.height] : null,
    ) !== JSON.stringify(rect)
  )
    throw new Error('OCR did not bind the selected image and ROI')
  const [x, y, w, h] = rect ?? [0, 0, frame.width, frame.height]
  const observations =
    report.observations?.map((item) => {
      const bounds = item.bounds
      if (
        !Array.isArray(bounds) ||
        bounds.length !== 4 ||
        !bounds.every(Number.isFinite) ||
        !Array.isArray(item.quad) ||
        item.quad.length !== 8 ||
        !item.quad.every(Number.isFinite) ||
        bounds[2] <= 0 ||
        bounds[3] <= 0 ||
        !Number.isSafeInteger(item.index)
      )
        throw new Error('Invalid OCR observation geometry')
      return {
        ...item,
        id: `ocr-${index}-${item.index}`,
        pixelQuad: item.quad.map((value, i) => (i % 2 === 0 ? x + value * w : y + value * h)),
        pixelBounds: [
          x + bounds[0] * w,
          y + bounds[1] * h,
          x + (bounds[0] + bounds[2]) * w,
          y + (bounds[1] + bounds[3]) * h,
        ],
      }
    }) ?? []
  return {
    rect,
    status: report.status,
    backend: report.backend,
    osVersion: report.osVersion,
    revision: report.revision,
    granularity: report.granularity,
    recognitionLanguages: report.recognitionLanguages,
    observations,
  }
}

export function supportsOcrBatch(xdoc) {
  const schema = xdoc.json(['schema', '--command', 'image'])
  return (
    schema.commands?.image?.subcommands?.['ocr-batch']?.ioContract?.stdout?.schemaVersion ===
    'image-ocr-batch/v1'
  )
}

function readOcrRegions(xdoc, path, frame, regions, languages, maxBatchPixels, offset = 0) {
  const language = ['--languages', languages.join(',')]
  for (const rect of regions) {
    if (rect !== null) checkRect(rect, frame, 'OCR')
  }
  const single = (rect) =>
    xdoc.json(['image', 'ocr', path, ...language, ...(rect ? ['--rect', rect.join(',')] : [])])
  const groups = []
  let pixels = 0
  for (const rect of regions) {
    const area = rect ? rect[2] * rect[3] : frame.width * frame.height
    if (!groups.length || pixels + area > maxBatchPixels) {
      groups.push([])
      pixels = 0
    }
    groups.at(-1).push(rect)
    pixels += area
  }
  const reports = groups.flatMap((group) => {
    if (group.length === 1) return [single(group[0])]
    const report = xdoc.json([
      'image',
      'ocr-batch',
      path,
      ...language,
      '--regions',
      JSON.stringify(group),
    ])
    if (
      report.schemaVersion !== 'image-ocr-batch/v1' ||
      report.inputSha256 !== frame.sha256 ||
      !Array.isArray(report.regions) ||
      report.regions.length !== group.length
    )
      throw new Error('OCR batch did not bind the selected image and ordered regions')
    return report.regions
  })
  return reports.map((report, index) =>
    bindObservation(report, frame, regions[index], offset + index),
  )
}

export function readOcr(xdoc, path, frame, pdf, requested, languages, capabilities, batch) {
  const regions = requested ?? ocrRegions(pdf, frame)
  if (!Array.isArray(regions) || regions.length > 8)
    throw new Error('OCR regions exceed page budget')
  if (!regions.length) return { status: 'not-required', regions: [] }
  if (capabilities.ocr?.status !== 'success') return { status: 'ocr-unavailable', regions: [] }
  const maxBatchPixels =
    batch && Number.isSafeInteger(capabilities.maxInputPixels) ? 2 * capabilities.maxInputPixels : 0
  const results = readOcrRegions(xdoc, path, frame, regions, languages, maxBatchPixels)
  const whole = results.find(({ rect, status }) => rect === null && status === 'success')
  let disagreements
  if (
    (requested === undefined || requested === null) &&
    maxBatchPixels &&
    whole &&
    results.length < 8
  ) {
    const known = new Set(regions.map((rect) => JSON.stringify(rect)))
    const rescans = financialRescanRegions(whole.observations, frame)
      .filter((rect) => !known.has(JSON.stringify(rect)))
      .slice(0, 8 - results.length)
    // Local scans are supplemental. Existing observation IDs and raw candidates stay stable.
    const additions = readOcrRegions(
      xdoc,
      path,
      frame,
      rescans,
      languages,
      maxBatchPixels,
      results.length,
    )
    disagreements = financialDisagreements(whole, additions)
    results.push(...additions.map((region) => ({ ...region, purpose: 'financial-rescan' })))
  }
  const available = results.filter((result) => result.status === 'success').length
  return {
    status: available === results.length ? 'observed' : available ? 'partial' : 'ocr-unavailable',
    regions: results,
    ...(disagreements?.length ? { financialDisagreements: disagreements } : {}),
  }
}
