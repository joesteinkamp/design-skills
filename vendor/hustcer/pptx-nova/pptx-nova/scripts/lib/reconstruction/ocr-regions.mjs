const financialMark = /[$€£¥￥%]|[~≈−(]\s*[\d$]|\bS\(\d/u
const ambiguousMark = /^\s*[-–−]|\bS\(\d|^\s*[$€£¥￥]/u

function median(values) {
  return values.toSorted((a, b) => a - b)[Math.floor(values.length / 2)]
}

function boundedRect([l, t, r, b], frame) {
  const x = Math.max(0, Math.floor(l))
  const y = Math.max(0, Math.floor(t))
  return [x, y, Math.min(frame.width, Math.ceil(r)) - x, Math.min(frame.height, Math.ceil(b)) - y]
}

function alignedColumns(items, line, anchor) {
  const groups = []
  for (const item of items.toSorted((a, b) => a[anchor] - b[anchor])) {
    const group = groups.at(-1)
    if (group && item[anchor] - group[0][anchor] <= line) group.push(item)
    else groups.push([item])
  }
  return groups
    .filter((group) => group.length >= 3)
    .filter((group, _, columns) =>
      columns.some(
        (peer) =>
          peer !== group &&
          group.filter((item) => peer.some((other) => Math.abs(item.y - other.y) < line * 0.6))
            .length >= 3,
      ),
    )
}

// Seek repeated, aligned financial values. A number in a paragraph is insufficient.
// The full page is retained as a separate observation.
export function financialRescanRegions(observations, frame) {
  const items = observations.flatMap(({ candidates, pixelBounds }) => {
    const text = candidates?.[0]?.text
    if (!text || !/\d/u.test(text) || !financialMark.test(text) || text.length > 40) return []
    const [l, t, r, b] = pixelBounds
    if (l < 0 || t < 0 || r > frame.width || b > frame.height || r - l > frame.width / 5) return []
    return [{ l, t, r, b, x: (l + r) / 2, y: (t + b) / 2, text }]
  })
  if (items.length < 6 || items.length > 150) return []
  const line = median(items.map(({ t, b }) => b - t))
  if (line < 4 || line > frame.height / 15) return []
  for (const anchor of ['x', 'r', 'l']) {
    const crops = financialCrops(alignedColumns(items, line, anchor), line, frame)
    if (crops.length) return crops
  }
  return []
}

function financialCrops(columns, line, frame) {
  if (columns.length < 2 || columns.length > 5) return []
  const cells = columns.flat()
  const l = Math.min(...cells.map((item) => item.l))
  const t = Math.min(...cells.map((item) => item.t))
  const r = Math.max(...cells.map((item) => item.r))
  const b = Math.max(...cells.map((item) => item.b))
  const gap =
    (median(columns.at(-1).map(({ x }) => x)) - median(columns[0].map(({ x }) => x))) /
    (columns.length - 1)
  if (gap < line * 2 || gap > frame.width / 4) return []
  const top = t - line * 3
  const bottom = b + line * 0.37
  const table = boundedRect([l - gap * 1.15, top, r + line * 0.15, bottom], frame)
  if (table[2] * table[3] > frame.width * frame.height * 0.65) return []
  const edges = columns.map((column) => [
    Math.min(...column.map((item) => item.l)),
    Math.max(...column.map((item) => item.r)),
  ])
  if (edges.some(([left], index) => index > 0 && edges[index - 1][1] + 2 >= left)) return []
  const rects = edges.map(([left, right], index) =>
    boundedRect(
      [
        Math.max(left - line * 0.4, Math.ceil(((edges[index - 1]?.[1] ?? left - line) + left) / 2)),
        top,
        Math.min(
          right + line * 0.4,
          Math.floor((right + (edges[index + 1]?.[0] ?? right + line)) / 2),
        ),
        bottom,
      ],
      frame,
    ),
  )
  const risky = cells
    .filter(({ text }) => ambiguousMark.test(text))
    .toSorted(
      (a, b) =>
        Number(/\bS\(\d/u.test(b.text)) - Number(/\bS\(\d/u.test(a.text)) || a.y - b.y || a.x - b.x,
    )
  return [
    table,
    ...rects,
    ...risky
      .slice(0, 6 - rects.length)
      .map(({ l, t, r, b }) =>
        boundedRect([l - line * 0.45, t - line * 0.32, r + line * 0.45, b + line * 0.32], frame),
      ),
  ]
}

function overlap([l, t, r, b], [x, y, right, bottom]) {
  const intersection =
    Math.max(0, Math.min(r, right) - Math.max(l, x)) *
    Math.max(0, Math.min(b, bottom) - Math.max(t, y))
  return intersection / ((r - l) * (b - t) + (right - x) * (bottom - y) - intersection)
}

export function financialDisagreements(whole, rescans) {
  if (!rescans.length) return []
  const literal = (text) => text.normalize('NFC').replace(/\s+/gu, '')
  const amount = (text) => /\d/u.test(text) && financialMark.test(text)
  const out = []
  for (const { id, candidates, pixelBounds } of whole.observations) {
    const text = candidates?.[0]?.text
    if (!text || text.length > 40) continue
    const alternatives = rescans.flatMap(({ observations }) => {
      const matches = observations.filter((item) => overlap(pixelBounds, item.pixelBounds) >= 0.55)
      if (matches.length !== 1) return []
      const candidate = matches[0]
      const observed = candidate.candidates?.[0]?.text
      return observed &&
        observed.length <= 40 &&
        (amount(text) || amount(observed)) &&
        literal(observed) !== literal(text)
        ? [candidate.id]
        : []
    })
    if (alternatives.length) out.push({ sourceId: id, alternatives })
  }
  return out
}
