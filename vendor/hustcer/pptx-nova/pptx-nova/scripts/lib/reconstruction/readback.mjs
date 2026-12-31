import { readPptxPackage, verifyZipArchive } from '../pptx/pptx-package.mjs'
import {
  nativeCategoryWorkbookMatches,
  nativeChartMatches,
  readNativeChartsFromPackage,
} from '../pptx/native-chart-readback.mjs'
import { digest } from './io.mjs'

const p = 'http://schemas.openxmlformats.org/presentationml/2006/main'
const a = 'http://schemas.openxmlformats.org/drawingml/2006/main'
const r = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
const demoName = 'XDOC DEMO Watermark'

const children = (node, uri, local) =>
  node?.children.filter((child) => child.uri === uri && child.local === local) ?? []
const first = (node, uri, local) => children(node, uri, local)[0]
const attr = (node, local, uri = '') =>
  node?.attrs.find((entry) => entry.uri === uri && entry.local === local)?.value

function text(body) {
  return children(body, a, 'p')
    .map((paragraph) =>
      paragraph.children
        .filter((node) => node.uri === a)
        .map((node) =>
          node.local === 'br' ? '\n' : node.local === 'r' ? (first(node, a, 't')?.text ?? '') : '',
        )
        .join(''),
    )
    .join('\n')
}

function mediaDigest(deck, part, fill) {
  const rid = attr(first(fill, a, 'blip'), 'embed', r)
  if (!rid) throw new Error(`Missing embedded image relationship in ${part}`)
  return digest(deck.partBytes(deck.relatedPart(part, rid)))
}

function geometryMatches(bbox, op, tableGridEpsilon) {
  let expected
  if (op.op === 'add-connector') {
    const [x1, y1, x2, y2] = [op.begin.x, op.begin.y, op.end.x, op.end.y].map((value) =>
      Math.round(Number.parseFloat(value) * 12700),
    )
    expected = [Math.min(x1, x2), Math.min(y1, y2), Math.abs(x1 - x2), Math.abs(y1 - y2)]
  } else {
    expected = [op.x, op.y, op.w, op.h].map((value) => Math.round(Number.parseFloat(value) * 12700))
  }
  const actual = [bbox?.xEmu, bbox?.yEmu, bbox?.wEmu, bbox?.hEmu]
  return actual.every((value, index) => {
    // Explicit row and column sizes can use a finer grid than the source
    // rectangle. Allow half a source pixel only on table extents.
    const epsilon = index >= 2 ? 3 + tableGridEpsilon : 3
    return Number.isInteger(value) && Math.abs(value - expected[index]) <= epsilon
  })
}

function matchesNativeBackground(bgPr, expected) {
  if (expected.type === 'solid') {
    return (
      attr(first(first(bgPr, a, 'solidFill'), a, 'srgbClr'), 'val')?.toUpperCase() ===
      expected.color.toUpperCase()
    )
  }
  const gradient = first(bgPr, a, 'gradFill')
  const axis = first(gradient, a, 'lin')
  const stops = children(first(gradient, a, 'gsLst'), a, 'gs')
  const clockwise = Math.trunc(((360 - expected.angle) % 360) * 60000)
  return Boolean(
    axis &&
    Number(attr(axis, 'ang') ?? '0') === clockwise &&
    stops.length === expected.stops.length &&
    expected.stops.every(
      (stop, i) =>
        Number(attr(stops[i], 'pos')) === Math.round(stop.position * 100000) &&
        attr(first(stops[i], a, 'srgbClr'), 'val')?.toUpperCase() === stop.color.toUpperCase(),
    ),
  )
}

function verifyTextStyle(found, item, op, id) {
  if (item.wordWrap !== undefined && found.textFrame?.wordWrap !== item.wordWrap)
    throw new Error(`Native text wrap differs: ${id}`)
  for (const edge of ['Left', 'Top', 'Right', 'Bottom']) {
    const expected = Math.round(Number.parseFloat(op[`margin${edge}`]) * 12700)
    const actual = Number(found.textFrame?.[`effectiveMargin${edge}Emu`])
    if (!Number.isSafeInteger(actual) || Math.abs(actual - expected) > 1)
      throw new Error(`Native text insets differ: ${id}`)
  }
  const fonts = found.fontFacts?.filter((fact) => fact.scope === 'textRun') ?? []
  if (item.paragraphs) {
    for (const [paragraph, value] of item.paragraphs.entries()) {
      for (const [run, planned] of value.runs.entries()) {
        const expected = { ...item.font, ...planned.font }
        if (
          Object.keys(expected).length &&
          !matchesFont(
            fonts.find((fact) => fact.paragraph === paragraph && fact.run === run)?.font,
            expected,
          )
        )
          throw new Error(`Native run styling differs: ${id}`)
      }
    }
  } else if (
    item.font &&
    (!fonts.length || fonts.some(({ font }) => !matchesFont(font, item.font)))
  )
    throw new Error(`Native font styling differs: ${id}`)
}

function matchesFont(font, expected) {
  if (!font) return false
  const { name, color, size, bold, italic } = expected
  const sizePt =
    typeof size === 'string' && /^\d+(?:\.\d+)?pt$/.test(size) ? Number.parseFloat(size) : null
  return (
    (name === undefined || font.name === name) &&
    (typeof color !== 'string' ||
      !/^[0-9a-f]{6}$/i.test(color) ||
      font.color?.toUpperCase() === color.toUpperCase()) &&
    (sizePt === null || Math.abs(sizePt - (font.sizePt ?? -1)) <= 0.01) &&
    (typeof bold !== 'boolean' || Boolean(font.bold) === bold) &&
    (typeof italic !== 'boolean' || Boolean(font.italic) === italic)
  )
}

function matchesTextBody(body, item) {
  if (!item.paragraphs) return text(body) === item.text
  const runs = children(body, a, 'p').map((paragraph) =>
    children(paragraph, a, 'r').map((run) => first(run, a, 't')?.text ?? ''),
  )
  return (
    JSON.stringify(runs) ===
    JSON.stringify(item.paragraphs.map((paragraph) => paragraph.runs.map((run) => run.text)))
  )
}

function pageBackground(deck, part) {
  return first(first(first(deck.partTree(part), p, 'cSld'), p, 'bg'), p, 'bgPr')
}

export function verifyCandidateBackgrounds(candidate, stages) {
  const deck = readPptxPackage(candidate)
  const slides = deck.slides()
  if (slides.length !== stages.length) throw new Error('Candidate background page count changed')
  for (const [i, { part }] of slides.entries()) {
    const { background, backgroundFit } = stages[i]
    if (
      backgroundFit &&
      mediaDigest(deck, part, first(pageBackground(deck, part), a, 'blipFill')) !==
        background?.sha256
    )
      throw new Error(`Candidate background media changed on page ${i + 1}`)
  }
}

export function verifyCandidateCharts(candidate, pages, deck, { scopeToTargets = false } = {}) {
  const expected = pages.flatMap(({ objects }, slide) =>
    objects
      .filter(({ item }) => item.kind === 'chart')
      .map(({ name, item }) => ({
        slide: pages[slide].slideIndex ?? slide,
        name,
        chart: item.chart,
      })),
  )
  if (!expected.length) return
  const isTarget = (slide, name) =>
    expected.some((item) => item.slide === slide && item.name === name)
  const charts = readNativeChartsFromPackage(deck ?? readPptxPackage(candidate), {
    verifyWorkbook: isTarget,
    ...(scopeToTargets ? { include: isTarget } : {}),
  })
  if (charts.length !== expected.length)
    throw new Error('Candidate chart count differs from the reconstruction plan')
  const legendPositions = { top: 't', bottom: 'b', left: 'l', right: 'r' }
  for (const { slide, name, chart } of expected) {
    const actual = charts.find((entry) => entry.slide === slide && entry.name === name)
    if (
      !nativeChartMatches(chart, actual) ||
      !nativeCategoryWorkbookMatches(chart.data, actual) ||
      (chart.title !== undefined && chart.title !== actual.title) ||
      (chart.legend !== undefined && legendPositions[chart.legend] !== actual.legend)
    )
      throw new Error(`Native chart content or workbook differs: ${name}`)
  }
}

export function readReconstructionObjects(deck, part, inspectedShapes, nodes, page) {
  return page.objects.map((object, i) => {
    const node = nodes[i]
    const found = inspectedShapes[i]
    const prop = node.children.find((child) => child.uri === p && child.local.startsWith('nv'))
    const common = first(prop, p, 'cNvPr')
    if (
      attr(common, 'name') !== object.name ||
      found.name !== object.name ||
      Number(attr(common, 'id')) !== found.id ||
      !geometryMatches(
        found.bbox,
        object.expectedOp,
        object.item.kind === 'table' ? Math.round(page.source.placement.scale * 6350) : 0,
      )
    )
      throw new Error(`Wrong native identifier, layer order or geometry: ${object.id}`)
    switch (object.item.kind) {
      case 'text':
        if (
          node.local !== 'sp' ||
          attr(first(prop, p, 'cNvSpPr'), 'txBox') !== '1' ||
          !matchesTextBody(first(node, p, 'txBody'), object.item)
        )
          throw new Error(`Native text differs: ${object.id}`)
        verifyTextStyle(found, object.item, object.expectedOp, object.id)
        break
      case 'table': {
        const table = first(first(first(node, a, 'graphic'), a, 'graphicData'), a, 'tbl')
        const grid = children(table, a, 'tr').map((row) =>
          children(row, a, 'tc').map((cell) => text(first(cell, a, 'txBody'))),
        )
        if (
          node.local !== 'graphicFrame' ||
          JSON.stringify(grid) !== JSON.stringify(object.item.data)
        )
          throw new Error(`Native table cell data differs: ${object.id}`)
        break
      }
      case 'chart':
        if (node.local !== 'graphicFrame' || found.shapeType !== 'chart')
          throw new Error(`Expected an editable native chart: ${object.id}`)
        break
      case 'shape':
        if (node.local !== 'sp' || !first(first(node, p, 'spPr'), a, 'prstGeom'))
          throw new Error(`Expected a native geometry shape: ${object.id}`)
        break
      case 'image':
        if (
          node.local !== 'pic' ||
          mediaDigest(deck, part, first(node, p, 'blipFill')) !== object.imageAsset?.sha256
        )
          throw new Error(`Native picture bytes differ: ${object.id}`)
        break
      case 'connector': {
        const { begin, end } = object.expectedOp
        const props = first(node, p, 'spPr')
        const transform = first(props, a, 'xfrm')
        const flipped = (axis) => ['1', 'true'].includes(attr(transform, axis))
        if (
          node.local !== 'cxnSp' ||
          attr(first(props, a, 'prstGeom'), 'prst') !== 'line' ||
          flipped('flipH') !== Number.parseFloat(begin.x) > Number.parseFloat(end.x) ||
          flipped('flipV') !== Number.parseFloat(begin.y) > Number.parseFloat(end.y)
        )
          throw new Error(`Stored connector direction differs: ${object.id}`)
        break
      }
    }
    return {
      objectId: object.id,
      shapeId: found.id,
      shapeType: found.shapeType,
      bbox: found.bbox,
      opIndices: object.opIndices,
      observationIds: object.observationIds,
    }
  })
}

export function verifyCandidate(candidate, inspect, pages) {
  verifyZipArchive(candidate)
  const deck = readPptxPackage(candidate)
  const slides = deck.slides()
  if (
    inspect.schemaVersion !== 'pptx-inspect/v1' ||
    inspect.status !== 'success' ||
    slides.length !== pages.length ||
    inspect.slides.length !== pages.length
  )
    throw new Error('Candidate page coverage does not match the reconstruction plan')
  verifyCandidateCharts(candidate, pages, deck)
  return pages.map((page, index) => {
    const { part, hidden } = slides[index]
    const info = inspect.slides[index]
    if (hidden || info.partName !== part)
      throw new Error('Candidate contains a hidden or unbound page')
    const content = first(deck.partTree(part), p, 'cSld')
    const bgPr = first(first(content, p, 'bg'), p, 'bgPr')
    const backgroundFill = first(bgPr, a, 'blipFill')
    if (
      page.backgroundAsset &&
      (!info.backgroundPicture ||
        mediaDigest(deck, part, backgroundFill) !== page.backgroundAsset.sha256)
    )
      throw new Error(`Stored background media does not match page ${index + 1}`)
    if (
      !page.backgroundAsset &&
      (backgroundFill || !matchesNativeBackground(bgPr, page.background))
    )
      throw new Error(`Stored native background does not match page ${index + 1}`)
    const tree = first(content, p, 'spTree')
    const nodes =
      tree?.children.filter(
        (node) =>
          node.uri === p && ['sp', 'pic', 'graphicFrame', 'cxnSp', 'grpSp'].includes(node.local),
      ) ?? []
    const hasDemoShape =
      nodes.length === page.objects.length + 1 &&
      info.shapes.at(-1)?.name === demoName &&
      info.shapes.at(-1)?.shapeType === 'textBox' &&
      attr(first(first(nodes.at(-1), p, 'nvSpPr'), p, 'cNvPr'), 'name') === demoName &&
      text(first(nodes.at(-1), p, 'txBody')) === 'structurify.io'
    if (
      nodes.length !== info.shapes.length ||
      nodes.length !== page.objects.length + Number(hasDemoShape)
    )
      throw new Error(`Candidate object count changed on page ${index + 1}`)
    const objects = readReconstructionObjects(deck, part, info.shapes, nodes, page)
    return {
      pageId: page.source.pageId,
      slide: index + 1,
      part,
      background: info.backgroundPicture ?? null,
      demoWatermark: hasDemoShape,
      objects,
    }
  })
}
