import { measureInk } from './ink.mjs'

const min = (values) => Math.min(...values)
const max = (values) => Math.max(...values)
const centerY = ({
  repair: {
    rect: [, y, , h],
  },
}) => y + h / 2
const numeric = /^\s*(?:[-–−~≈$€£¥(]|\d)/u
const inkLeft = ({
  repair: {
    rect: [x],
  },
}) => x
const inkRight = ({
  repair: {
    rect: [x, , w],
  },
}) => x + w
const near = (a, b, slop) => Math.abs(a - b) <= slop

function matchingRow(first, next, slop) {
  return (
    next.length === first.length &&
    first.every(
      (cell, i) =>
        near(inkLeft(cell), inkLeft(next[i]), slop) ||
        near(inkRight(cell), inkRight(next[i]), slop),
    )
  )
}

function makeTable(image, rows, alignments, scale) {
  const cells = rows.flat()
  const left = min(cells.map(({ box: [x] }) => x))
  const top = min(cells.map(({ box: [, y] }) => y))
  const right = max(cells.map(({ box: [x, , w] }) => x + w))
  const bottom = max(cells.map(({ box: [, y, , h] }) => y + h))
  const box = [left, top, right - left, bottom - top]
  const ink = measureInk(image, box)
  if (!ink?.bounds) return null
  const measuredCells = cells.map((cell) => measureInk(image, cell.repair.rect))
  if (
    measuredCells.some((cell) => cell?.background !== ink.background) ||
    measuredCells.reduce((count, cell) => count + cell.count, 0) !== ink.count
  )
    return null

  const columnEdges = rows[0].map((_, i) => min(rows.map((row) => row[i].box[0])))
  const rowEdges = rows.map((row) => min(row.map(({ box: [, y] }) => y)))
  if (
    rows.some((row, j) =>
      row.some(
        (
          {
            repair: {
              rect: [x, y, w, h],
            },
          },
          i,
        ) => x + w > (columnEdges[i + 1] ?? right) || y + h > (rowEdges[j + 1] ?? bottom),
      ),
    )
  )
    return null
  columnEdges.push(right)
  rowEdges.push(bottom)
  const pts = (pixels) => `${(pixels * scale).toFixed(6)}pt`
  const border = { noLine: true }
  const fill = { type: 'solid', color: ink.background.toString(16).padStart(6, '0').toUpperCase() }
  const styles = rows.flatMap((row, j) =>
    row.map(({ box: [x, y], font, insets }, i) => ({
      row: j,
      column: i,
      style: {
        font,
        fill,
        alignment: alignments[i],
        verticalAnchor: 'top',
        marginLeft: alignments[i] === 'left' ? pts(x - columnEdges[i] + insets[0]) : '0pt',
        marginTop: pts(y - rowEdges[j] + insets[1]),
        marginRight:
          alignments[i] === 'right'
            ? pts(columnEdges[i + 1] - measuredCells[j * row.length + i].bounds[2])
            : '0pt',
        marginBottom: '0pt',
        borders: { left: border, right: border, top: border, bottom: border },
      },
    })),
  )
  return {
    replaces: new Set(cells.map(({ objectId }) => objectId)),
    object: {
      objectId: 'suggested-flat-table',
      kind: 'table',
      box,
      basis:
        'Aligned filled cells with only measured text ink on a uniform background; local review required',
      sourceIds: cells.flatMap(({ sourceIds }) => sourceIds),
      critical: true,
      data: rows.map((row) => row.map(({ text }) => text)),
      tableStyle: {
        columns: columnEdges
          .slice(0, -1)
          .map((x, i) => ({ column: i, width: pts(columnEdges[i + 1] - x) })),
        rows: rowEdges.slice(0, -1).map((y, j) => ({ row: j, height: pts(rowEdges[j + 1] - y) })),
        cells: styles,
      },
      repair: {
        method: 'repair',
        rect: box,
        tolerance: 0,
        basis: 'Exact uniform one-pixel perimeter',
      },
    },
  }
}

// Only promote consecutive regular rows with a populated numeric column.
export function proposeFlatTable(image, objects, scale) {
  if (objects.length < 6) return null
  const slop = Math.max(3, Math.min(10, min(objects.map(({ box: [, , , h] }) => h)) * 0.35))
  const rows = []
  for (const object of objects.toSorted((a, b) => centerY(a) - centerY(b))) {
    const row = rows.at(-1)
    if (row && centerY(object) - centerY(row[0]) <= slop) row.push(object)
    else rows.push([object])
  }
  for (const row of rows) row.sort((a, b) => a.box[0] - b.box[0])
  for (let i = 0; i < rows.length - 2; i++) {
    const first = rows[i]
    if (first.length < 2 || first.length > 5) continue
    const gap = centerY(rows[i + 1][0]) - centerY(first[0])
    if (gap > image.height * 0.18) continue
    let n = i + 1
    while (
      n < rows.length &&
      n - i < 8 &&
      matchingRow(first, rows[n], slop) &&
      Math.abs(centerY(rows[n][0]) - centerY(rows[n - 1][0]) - gap) <= slop
    )
      n++
    const group = rows.slice(i, n)
    if (
      group.length < 3 ||
      !first.some((_, col) => group.slice(1).every((row) => numeric.test(row[col].text)))
    )
      continue
    const alignments = first.map((cell, i) => {
      if (group.every((row) => near(inkLeft(cell), inkLeft(row[i]), slop))) return 'left'
      if (group.every((row) => near(inkRight(cell), inkRight(row[i]), slop))) return 'right'
      return null
    })
    const table = alignments.every(Boolean) && makeTable(image, group, alignments, scale)
    if (table) return table
  }
  return null
}
