import { measureInk, readInkPixels } from './ink.mjs'
import { checkedAsset, limits } from './io.mjs'
import { xmlText } from './plan.mjs'
import { proposeFlatTable } from './table-proposal.mjs'

const maxTextProposals = 24
const fontNames = {
  ArialMT: 'Arial',
  Arial: 'Arial',
  Calibri: 'Calibri',
  Helvetica: 'Helvetica',
  HelveticaNeue: 'Helvetica Neue',
  TrebuchetMS: 'Trebuchet MS',
}
const pts = (value) => `${value.toFixed(3)}pt`
const rgb = (value) => value.toString(16).padStart(6, '0').toUpperCase()
const normalizedText = (value) => value.normalize('NFC').replace(/\s+/gu, ' ').trim()
const end = ([x, y, w, h]) => [x, y, x + w, y + h]

function overlaps([l, t, r, b], [x, y, right, bottom]) {
  return l < right && t < bottom && x < r && y < b
}

function contains([l, t, r, b], [x, y, right, bottom], slop = 0) {
  return x >= l - slop && y >= t - slop && right <= r + slop && bottom <= b + slop
}

function independentPdfLines(pdf) {
  const groups = new Map()
  for (const glyph of pdf?.observations ?? []) {
    const key = glyph.independentTextObject
    if (!Number.isSafeInteger(key)) continue
    const group = groups.get(key) ?? []
    group.push(glyph)
    groups.set(key, group)
  }
  const lines = new Map()
  for (const group of groups.values()) {
    if (
      group.some(
        ({ rawText, hyphenHint, unicodeMapError, angleRadians }) =>
          rawText === null || hyphenHint || unicodeMapError || Math.abs(angleRadians) > 0.02,
      )
    )
      continue
    const text = normalizedText(group.map(({ rawText }) => rawText).join(''))
    const glyphs = group.filter(({ pixelBounds, rawText }) => pixelBounds && rawText.trim())
    if (!text || !glyphs.length) continue
    const matches = lines.get(text) ?? []
    matches.push(glyphs)
    lines.set(text, matches)
  }
  return lines
}

function pdfStyle(glyphs, page) {
  const first = glyphs[0].style
  const fontName = first?.fontName?.replace(/^[A-Z]{6}\+/u, '').replace(/[-,].*$/u, '')
  const size =
    ((first?.fontSizePt * page.frame.height) / page.physicalCanvas.heightPt) * page.placement.scale
  if (
    !Object.hasOwn(fontNames, fontName) ||
    !Number.isFinite(size) ||
    size < 5 ||
    size > 144 ||
    first.renderMode !== 0 ||
    glyphs.some(
      ({ style }) =>
        style?.fontName !== first.fontName ||
        style?.fontSizePt !== first.fontSizePt ||
        style?.renderMode !== 0,
    )
  )
    return null
  return {
    name: fontNames[fontName],
    bold: first.fontWeight >= 600,
    italic: /italic|oblique/iu.test(first.fontName),
    size: pts(size),
  }
}

function proposedText(observation, page, image, pdf, financialArea, occupied) {
  const [l, t, r, b] = observation.pixelBounds
  const source = observation.candidates?.[0]
  if (
    !source?.text ||
    !Number.isFinite(source.confidence) ||
    source.confidence < 0.7 ||
    source.text.trim().length < 2 ||
    /[\t\r\n]/u.test(source.text) ||
    source.text.length > 160 ||
    r - l < 9 ||
    b - t < 5 ||
    Math.abs(observation.pixelQuad[1] - observation.pixelQuad[3]) > Math.max(2, (r - l) * 0.035)
  )
    return null
  try {
    xmlText(source.text, 'observed text')
  } catch {
    return null
  }
  const pad = Math.max(2, Math.ceil((b - t) * 0.14))
  const x = Math.floor(l) - pad
  const y = Math.floor(t) - pad
  const w = Math.ceil(r) + pad - x
  const h = Math.ceil(b) + pad - y
  const box = [x, y, w, h]
  const ink = measureInk(image, box)
  if (
    !ink?.bounds ||
    ink.dominant < 0.1 ||
    ink.count > w * h * 0.6 ||
    !contains([l, t, r, b], ink.bounds, pad) ||
    ink.bounds[2] - ink.bounds[0] < (r - l) * 0.65
  )
    return null
  const [inkLeft, inkTop, inkRight, inkBottom] = ink.bounds
  const repairLeft = Math.max(x, inkLeft - 1)
  const repairTop = Math.max(y, inkTop - 1)
  const repair = [
    repairLeft,
    repairTop,
    Math.min(x + w, inkRight + 1) - repairLeft,
    Math.min(y + h, inkBottom + 1) - repairTop,
  ]
  if (
    occupied.some((other) => overlaps(end(repair), other)) ||
    measureInk(image, repair)?.count !== ink.count
  )
    return null
  const associated = pdf
    .get(normalizedText(source.text))
    ?.filter((glyphs) => glyphs.every(({ pixelBounds }) => contains(end(box), pixelBounds)))
  const glyphs = associated?.length === 1 ? associated[0] : []
  const style = glyphs.length ? pdfStyle(glyphs, page) : null
  if (!style && x + w + Math.ceil(w * 0.12) > image.width) return null
  // A guessed typeface can spill a value or its label into the next cell.
  if (!style && financialArea && overlaps(financialArea, observation.pixelBounds)) return null
  const actualHeight = ink.bounds[3] - ink.bounds[1]
  const size = Math.min(144, Math.max(5, actualHeight * page.placement.scale * 1.33))
  const font = { ...(style ?? { name: 'Arial', size: pts(size) }), color: rgb(ink.foreground) }
  const insets = [
    ink.bounds[0] - x,
    Math.max(0, Math.round(ink.bounds[1] - y - actualHeight * 0.22)),
    0,
    0,
  ]
  const frameHeight = Math.max(
    h,
    Math.ceil(insets[1] + (parseFloat(font.size) / page.placement.scale) * 1.36) + 2,
  )
  if (y + frameHeight > image.height) return null
  return {
    objectId: `suggested-${observation.id}`,
    kind: 'text',
    box: [x, y, w, frameHeight],
    basis: style
      ? 'Matching OCR and independent PDF glyphs with uniform PDF typeface; local review required'
      : 'Whole-frame OCR and an isolated, uniform opaque background; local review required',
    sourceIds: [observation.id, ...glyphs.map(({ id }) => id)],
    critical: /[\d$€£¥%≈~]/u.test(source.text),
    text: source.text,
    font,
    wordWrap: false,
    insets,
    repair: {
      method: 'repair',
      rect: repair,
      tolerance: 0,
      basis: 'Exact uniform one-pixel perimeter',
    },
  }
}

function solidRules(image, exclude) {
  const out = []
  const minWidth = Math.max(40, Math.ceil(image.width * 0.065))
  for (let y = 1; y < image.height - 2 && out.length < 6; y++) {
    for (let x = 1; x < image.width - minWidth && out.length < 6;) {
      const fill = image.pixel(x, y)
      let right = x + 1
      while (right < image.width && image.pixel(right, y) === fill) right++
      const w = right - x
      if (
        fill >= 0 &&
        w >= minWidth &&
        right < image.width &&
        image.pixel(x, y - 1) !== fill &&
        image.pixel(x - 1, y) !== fill
      ) {
        let bottom = y + 1
        while (bottom < Math.min(image.height, y + 25) && image.pixel(x, bottom) === fill) bottom++
        const h = bottom - y
        const box = [x, y, w, h]
        if (
          h >= 2 &&
          h <= 24 &&
          w >= 8 * h &&
          !exclude.some((bounds) => overlaps(end(box), bounds))
        ) {
          const ink = measureInk(image, box)
          if (ink?.foreground === fill && ink.dominant === 1 && ink.count === w * h) {
            out.push({
              objectId: `suggested-rule-${out.length + 1}`,
              kind: 'shape',
              preset: 'rect',
              box,
              fill: { type: 'solid', color: rgb(fill) },
              line: { noLine: true },
              basis:
                'Opaque solid rectangular rule and distinct uniform perimeter; local review required',
              repair: {
                method: 'repair',
                rect: box,
                tolerance: 0,
                basis: 'Exact uniform one-pixel perimeter',
              },
            })
          }
        }
      }
      x = right
    }
  }
  return out
}

export function proposePage(root, page) {
  const evidence = JSON.parse(
    checkedAsset(root, page.text, limits.jsonBytes).bytes.toString('utf8'),
  )
  const whole = evidence.ocr.regions.find(
    ({ rect, status }) => rect === null && status === 'success',
  )
  const image = readInkPixels(checkedAsset(root, page.frame).bytes)
  if (!whole || whole.observations.length > 300 || !image) return []
  const pdf = independentPdfLines(evidence.pdf)
  const financial = evidence.ocr.regions.find(({ purpose }) => purpose === 'financial-rescan')
  const financialArea = financial ? end(financial.rect) : null
  const disputed = new Set(evidence.ocr.financialDisagreements?.map(({ sourceId }) => sourceId))
  const bounds = whole.observations.map(({ pixelBounds }) => pixelBounds)
  const objects = []
  const occupied = []
  for (const [i, observation] of whole.observations.entries()) {
    if (disputed.has(observation.id)) continue
    const other = bounds.filter((_, index) => index !== i)
    const suggestion = proposedText(observation, page, image, pdf, financialArea, [
      ...other,
      ...occupied,
    ])
    if (!suggestion) continue
    objects.push(suggestion)
    occupied.push(end(suggestion.repair.rect))
    if (objects.length >= maxTextProposals) break
  }
  const table = proposeFlatTable(image, objects, page.placement.scale)
  const text = table ? objects.filter(({ objectId }) => !table.replaces.has(objectId)) : objects
  const native = table ? [...text, table.object] : text
  const rules = solidRules(image, [...bounds, ...native.map(({ box }) => end(box))])
  return [...native, ...rules]
    .sort((a, b) => a.box[1] - b.box[1] || a.box[0] - b.box[0])
    .map((item) => ({ ...item, objectId: `${page.pageId}-${item.objectId}` }))
}
