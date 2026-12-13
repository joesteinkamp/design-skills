// Native caches supplement xdoc JSON, which can omit combo series and XY/bubble details.
import { readPptxPackage, verifyZipArchive } from './pptx-package.mjs'

const C = new Set([
  'http://schemas.openxmlformats.org/drawingml/2006/chart',
  'http://purl.oclc.org/ooxml/drawingml/chart',
])
const A = new Set([
  'http://schemas.openxmlformats.org/drawingml/2006/main',
  'http://purl.oclc.org/ooxml/drawingml/main',
])
const CX = 'http://schemas.microsoft.com/office/drawing/2014/chartex'
const R = new Set([
  'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
  'http://purl.oclc.org/ooxml/officeDocument/relationships',
])
const attr = (node, name) => node?.attrs.find((a) => a.local === name && !a.uri)?.value
const children = (node, name) =>
  (node?.children ?? []).filter((n) => n.local === name && (C.has(n.uri) || n.uri === CX))
const child = (node, name) => children(node, name)[0]
const all = (node) => (node ? [node, ...node.children.flatMap(all)] : [])
const text = (node) => (node ? node.text + node.children.map(text).join('') : '')
const val = (node, name) => attr(child(node, name), 'val')

function points(node) {
  const container = all(node).find((n) =>
    ['strCache', 'numCache', 'strLit', 'numLit', 'lvl'].includes(n.local),
  )
  if (!container) throw Error('Native chart cache is missing')
  const count = Number(attr(container, 'ptCount') ?? val(container, 'ptCount'))
  const rows = children(container, 'pt').sort(
    (a, b) => Number(attr(a, 'idx')) - Number(attr(b, 'idx')),
  )
  if (
    !Number.isInteger(count) ||
    rows.length !== count ||
    rows.some((n, i) => Number(attr(n, 'idx')) !== i)
  )
    throw Error('Native chart cache is sparse or inconsistent')
  return rows.map((n) => (child(n, 'v') ? text(child(n, 'v')) : text(n)))
}
const numbers = (node) =>
  points(node).map((value) => {
    if (!value.trim() || !Number.isFinite(Number(value)))
      throw Error('Invalid native numeric cache')
    return Number(value)
  })

function classicKind(group) {
  const types = {
    lineChart: 'line',
    line3DChart: 'line-3d',
    areaChart: 'area',
    area3DChart: 'area-3d',
    pieChart: 'pie',
    pie3DChart: 'pie-3d',
    doughnutChart: 'doughnut',
    scatterChart: 'scatter',
    bubbleChart: 'bubble',
    radarChart: 'radar',
    surfaceChart: 'surface',
    surface3DChart: 'surface-3d',
  }
  if (['barChart', 'bar3DChart'].includes(group.local))
    return (
      (val(group, 'barDir') === 'bar' ? 'bar' : 'column') +
      (group.local === 'bar3DChart' ? '-3d' : '')
    )
  return types[group.local]
}

function classicChart(root, withWorkbook) {
  const chart = child(root, 'chart')
  const plot = child(chart, 'plotArea')
  const groups = (plot?.children ?? []).filter((n) => C.has(n.uri) && classicKind(n))
  if (!groups.length) throw Error('Unrecognized native chart family')
  const firstAxes = children(groups[0], 'axId')
    .map((n) => attr(n, 'val'))
    .join(',')
  const series = groups
    .flatMap((group) =>
      children(group, 'ser').map((ser) => {
        const xy = child(ser, 'xVal')
        const row = {
          index: Number(val(ser, 'idx')),
          kind: classicKind(group),
          secondaryAxis:
            children(group, 'axId')
              .map((n) => attr(n, 'val'))
              .join(',') !== firstAxes,
          name: all(child(ser, 'tx')).some((n) => n.local === 'pt')
            ? points(child(ser, 'tx'))[0]
            : text(child(child(ser, 'tx'), 'v')),
        }
        if (withWorkbook) {
          row.order = val(ser, 'order')
          row.formulas = ['tx', 'cat', 'val'].map((column) => {
            const reference = child(ser, column)?.children.find(
              (n) => C.has(n.uri) && ['strRef', 'numRef'].includes(n.local),
            )
            return text(child(reference, 'f'))
          })
        }
        if (xy) {
          const xs = numbers(xy),
            ys = numbers(child(ser, 'yVal'))
          const sizes = child(ser, 'bubbleSize') ? numbers(child(ser, 'bubbleSize')) : null
          if (xs.length !== ys.length || (sizes && sizes.length !== xs.length))
            throw Error('Native XY cache lengths differ')
          row.points = xs.map((x, i) => ({ x, y: ys[i], ...(sizes ? { size: sizes[i] } : {}) }))
        } else {
          row.categories = points(child(ser, 'cat'))
          row.values = numbers(child(ser, 'val'))
        }
        return row
      }),
    )
    .sort((a, b) => a.index - b.index)
  if (series.some((s, i) => s.index !== i)) throw Error('Native series indices changed')
  const result = { kind: groups.length > 1 ? 'combo' : classicKind(groups[0]), series }
  if (withWorkbook) {
    result.title = all(child(chart, 'title'))
      .filter((n) => A.has(n.uri) && n.local === 't')
      .map(text)
      .join('')
    result.legend = val(child(chart, 'legend'), 'legendPos')
  }
  return result
}

function extendedChart(root) {
  const data = children(child(root, 'chartData'), 'data').map((n) => ({
    id: attr(n, 'id'),
    dimensions: n.children
      .filter((d) => d.uri === CX && ['strDim', 'numDim'].includes(d.local))
      .map((d) => ({
        type: attr(d, 'type'),
        numeric: d.local === 'numDim',
        levels: children(d, 'lvl').map((level) =>
          d.local === 'numDim' ? numbers(level) : points(level),
        ),
      })),
  }))
  const series = all(child(root, 'chart'))
    .filter((n) => n.uri === CX && n.local === 'series')
    .map((n) => ({
      name: text(child(n, 'tx')),
      layout: attr(n, 'layoutId'),
      dataId: val(n, 'dataId'),
      subtotals: all(child(n, 'layoutPr'))
        .filter((n) => n.local === 'idx')
        .map((n) => Number(attr(n, 'val'))),
    }))
  return { kind: series[0]?.layout, data, series }
}

const X = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
const XLSX_MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
const xChildren = (node, name) =>
  (node?.children ?? []).filter((n) => n.uri === X && n.local === name)
function readChartWorkbook(bytes) {
  if (bytes.length > 4 * 1024 * 1024)
    throw Error('Native chart workbook exceeds the evidence budget')
  verifyZipArchive(bytes, { maxUncompressedBytes: 8 * 1024 * 1024, requireCrc: true })
  const book = readPptxPackage(bytes)
  const workbookPart = book.relatedPart('', undefined, {
    kind: 'officeDocument',
    mime: XLSX_MIME + 'sheet.main+xml',
  })
  if (!workbookPart) throw Error('Missing chart workbook package entry point')
  const main = book.partTree(workbookPart)
  if (main.uri !== X || main.local !== 'workbook') throw Error('Invalid chart workbook root')
  const sheets = xChildren(xChildren(main, 'sheets')[0], 'sheet')
  const id = sheets[0]?.attrs.find((a) => a.local === 'id' && R.has(a.uri))?.value
  const name = attr(sheets[0], 'name')
  if (sheets.length !== 1 || !id || !name) throw Error('Expected one chart workbook worksheet')
  const sheet = book.partTree(
    book.relatedPart(workbookPart, id, { kind: 'worksheet', mime: XLSX_MIME + 'worksheet+xml' }),
  )
  if (sheet.uri !== X || sheet.local !== 'worksheet') throw Error('Invalid chart worksheet root')
  const stringPart = book.relatedPart(workbookPart, undefined, {
    kind: 'sharedStrings',
    mime: XLSX_MIME + 'sharedStrings+xml',
  })
  const sharedStrings = stringPart && book.partTree(stringPart)
  if (sharedStrings && (sharedStrings.uri !== X || sharedStrings.local !== 'sst'))
    throw Error('Invalid chart worksheet shared strings')
  const strings = xChildren(sharedStrings, 'si').map(text)
  const data = xChildren(sheet, 'sheetData')
  if (data.length !== 1) throw Error('Missing chart worksheet data')
  const cells = new Map()
  for (const row of xChildren(data[0], 'row')) {
    for (const cell of xChildren(row, 'c')) {
      const ref = attr(cell, 'r')
      if (
        !ref ||
        /^[A-Z]+([1-9]\d*)$/.exec(ref)?.[1] !== attr(row, 'r') ||
        cells.has(ref) ||
        xChildren(cell, 'f').length
      )
        throw Error('Invalid chart workbook cell')
      const type = attr(cell, 't')
      const value = xChildren(cell, 'v')[0]?.text
      const inline = xChildren(cell, 'is')[0]
      if (type === 's' && /^(0|[1-9]\d*)$/.test(value) && strings[Number(value)] !== undefined)
        cells.set(ref, strings[Number(value)])
      else if (type === 'inlineStr' && inline) cells.set(ref, text(inline))
      else if ((!type || type === 'n') && value?.trim() && Number.isFinite(Number(value)))
        cells.set(ref, Number(value))
      else throw Error('Unreadable chart workbook cell')
    }
  }
  return { name, cells }
}

export function readNativeCharts(path, { verifyWorkbook = () => false } = {}) {
  return readNativeChartsFromPackage(readPptxPackage(path), { verifyWorkbook })
}

export function readNativeChartsFromPackage(pkg, { verifyWorkbook, include = () => true }) {
  return pkg.slides().flatMap((slide) =>
    all(pkg.partTree(slide.part))
      .filter((n) => n.local === 'graphicFrame')
      .map((frame) => {
        const refs = all(frame).filter((n) => (C.has(n.uri) || n.uri === CX) && n.local === 'chart')
        if (!refs.length) return null
        if (refs.length !== 1) throw Error('Ambiguous native chart reference')
        const ref = refs[0],
          id = ref.attrs.find((a) => a.local === 'id' && R.has(a.uri))?.value
        const name = attr(
          all(frame).find((n) => n.local === 'cNvPr'),
          'name',
        )
        if (!include(slide.slide - 1, name)) return null
        const withWorkbook = verifyWorkbook(slide.slide - 1, name)
        if (!id || (withWorkbook && !C.has(ref.uri))) throw Error('Invalid chart relationship')
        const part = pkg.relatedPart(
          slide.part,
          id,
          withWorkbook
            ? {
                kind: 'chart',
                mime: 'application/vnd.openxmlformats-officedocument.drawingml.chart+xml',
              }
            : undefined,
        )
        const root = pkg.partTree(part)
        if (withWorkbook && (!C.has(root.uri) || root.local !== 'chartSpace'))
          throw Error('Invalid native chart root')
        const result = {
          slide: slide.slide - 1,
          name,
          ...(root.uri === CX ? extendedChart(root) : classicChart(root, withWorkbook)),
        }
        if (withWorkbook) {
          const external = child(root, 'externalData')
          const rel = external?.attrs.find((a) => a.local === 'id' && R.has(a.uri))?.value
          if (!rel) throw Error('Native chart workbook relationship is missing')
          const workbookPart = pkg.relatedPart(part, rel, {
            kind: 'package',
            mime: XLSX_MIME + 'sheet',
          })
          result.workbook = readChartWorkbook(pkg.partBytes(workbookPart))
        }
        return result
      })
      .filter(Boolean),
  )
}

export function nativeCategoryWorkbookMatches(data, actual) {
  const { workbook, series } = actual
  const { name: sheet, cells } = workbook ?? {}
  if (
    !cells ||
    series.length !== data.series.length ||
    series.some((entry, index) => entry.order !== String(index)) ||
    cells.size !== data.categories.length * (data.series.length + 1) + data.series.length
  )
    return false
  const lastRow = data.categories.length + 1
  const sheetPrefixes = [`${sheet}!`, `'${sheet.replaceAll("'", "''")}'!`]
  return (
    data.categories.every((category, i) => cells.get(`A${i + 2}`) === category) &&
    data.series.every(({ name, values }, i) => {
      const col = String.fromCharCode(66 + i)
      const ranges = [`$${col}$1`, `$A$2:$A$${lastRow}`, `$${col}$2:$${col}$${lastRow}`]
      return (
        cells.get(`${col}1`) === name &&
        values.every((value, j) => cells.get(`${col}${j + 2}`) === value) &&
        ranges.every((range, j) =>
          sheetPrefixes.some((prefix) => series[i]?.formulas?.[j] === prefix + range),
        )
      )
    })
  )
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
export function nativeChartMatches(op, actual) {
  if (!actual) return false
  if (!op.dataEx) {
    if (actual.kind !== op.kind || actual.series.length !== op.data?.series?.length) return false
    return op.data.series.every((series, i) => {
      const read = actual.series[i]
      return (
        read.name === series.name &&
        (op.kind !== 'combo' ||
          (read.kind === series.kind && read.secondaryAxis === (series.secondaryAxis === true))) &&
        (series.points
          ? same(read.points, series.points)
          : same(read.categories, op.data.categories) && same(read.values, series.values))
      )
    })
  }
  // ChartEx cache dimensions preserve source rows; type-specific semantics are compared below.
  const q = op.dataEx
  const layouts = { 'box-whisker': 'boxWhisker', histogram: 'clusteredColumn' }
  if (actual.kind !== (layouts[op.kind] ?? op.kind)) return false
  const count = q.series?.length ?? 1
  if (
    actual.series.length !== count ||
    actual.data.length !== count ||
    actual.series.some((s) => s.layout !== actual.kind)
  )
    return false
  const firstData = actual.data.find((d) => d.id === actual.series[0].dataId)
  const dims = firstData?.dimensions ?? []
  const cats = dims.find((d) => !d.numeric)?.levels?.[0]
  const values = dims.find((d) => d.numeric)?.levels?.[0]
  if (q.points || q.stages) {
    const rows = q.points ?? q.stages
    if (
      !same(
        cats,
        rows.map((r) => r.label),
      ) ||
      !same(
        values,
        rows.map((r) => r.value),
      )
    )
      return false
    if (q.points)
      return same(
        actual.series[0]?.subtotals,
        q.points.flatMap((p, i) => (['total', 'subtotal'].includes(p.kind) ? [i] : [])),
      )
    return true
  }
  if (q.values) return same(values, q.values)
  if (q.nodes) {
    const byId = new Map(q.nodes.map((n) => [n.id, n]))
    if (byId.size !== q.nodes.length) return false
    const leaves = q.nodes.filter((n) => !q.nodes.some((other) => other.parent === n.id))
    const paths = leaves.map((leaf) => {
      const path = [],
        seen = new Set()
      for (let node = leaf; node; node = byId.get(node.parent)) {
        if (seen.has(node.id) || (node.parent && !byId.has(node.parent))) return null
        seen.add(node.id)
        path.push(node.label)
      }
      return path
    })
    if (paths.some((p) => !p)) return false
    const depth = Math.max(...paths.map((p) => p.length))
    const levels = Array.from({ length: depth }, (_, i) => paths.map((p) => p[i] ?? ''))
    return (
      same(dims.find((d) => !d.numeric)?.levels, levels) &&
      same(
        values,
        leaves.map((n) => n.value),
      )
    )
  }
  if (q.series)
    return q.series.every((series, i) => {
      const read = actual.series[i],
        data = actual.data.find((d) => d.id === read.dataId)
      const dimensions = data?.dimensions ?? []
      const categories = series.categories ?? series.values.map((_, i) => String(i + 1))
      return (
        read.name === series.name &&
        same(dimensions.find((d) => !d.numeric)?.levels[0], categories) &&
        same(dimensions.find((d) => d.numeric)?.levels[0], series.values)
      )
    })
  return false
}
