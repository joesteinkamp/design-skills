export function inferTableDimensions(op) {
  if (Object.hasOwn(op, 'rows') || Object.hasOwn(op, 'columns') || !Array.isArray(op.data)) {
    return null
  }
  const firstRow = op.data[0]
  if (!Array.isArray(firstRow) || firstRow.length === 0) return null

  const rectangular = op.data.every(
    (row) =>
      Array.isArray(row) &&
      row.length === firstRow.length &&
      row.every((cell) => typeof cell === 'string'),
  )
  return rectangular ? { rows: op.data.length, columns: firstRow.length } : null
}
