const CHILD_OP_LISTS = new Map([
  ['if', ['then', 'else']],
  ['foreach', ['do']],
  ['try', ['body', 'catch']],
  ['define-macro', ['body']],
])

function assetPathFields(op, includeBindingData) {
  switch (op.op) {
    case 'add-image':
    case 'set-image':
    case 'add-equation':
      return ['assetSource.path']
    case 'add-video':
      return ['assetSource.path', 'posterFrame.path']
    case 'add-ole-object':
      return ['assetSource.path', 'icon.path']
    case 'set-shape':
    case 'set-slide-background':
      return op.fill?.type === 'picture' ? ['fill.assetSource.path'] : []
    case 'add-text-box':
    case 'set-paragraph':
      return op.bullet?.type === 'image' ? ['bullet.assetSource.path'] : []
    case 'populate-slide': {
      const layout = op.layout
      const id = typeof layout === 'string' ? layout : (layout?.id ?? layout?.name ?? layout?.type)
      return id === 'picture-with-caption' ? ['content.image.assetSource.path'] : []
    }
    case 'add-slide':
      if (op.recipe?.kind === 'image-caption') return ['recipe.image.assetSource.path']
      if (op.recipe?.kind === 'two-column') {
        return ['recipe.left.image.assetSource.path', 'recipe.right.image.assetSource.path']
      }
      return []
    case 'bind-data':
      if (!includeBindingData) return []
      return typeof op.source === 'string' ? ['source'] : ['source.path']
    default:
      return []
  }
}

// Follow authored operation lists. Data and substitution arguments stay opaque.
export function collectPatchAssetReferences(patch, { includeBindingData = false } = {}) {
  const references = []
  function visit(ops, listPath) {
    if (!Array.isArray(ops)) return
    for (const [index, op] of ops.entries()) {
      if (typeof op?.op !== 'string') continue
      const opPath = `${listPath}.${index}`
      for (const field of assetPathFields(op, includeBindingData)) {
        const value = field.split('.').reduce((parent, key) => parent?.[key], op)
        if (typeof value === 'string') references.push({ path: `${opPath}.${field}`, value })
      }
      for (const field of CHILD_OP_LISTS.get(op.op) ?? []) {
        visit(op[field], `${opPath}.${field}`)
      }
    }
  }
  visit(patch?.ops, 'ops')
  return references
}
