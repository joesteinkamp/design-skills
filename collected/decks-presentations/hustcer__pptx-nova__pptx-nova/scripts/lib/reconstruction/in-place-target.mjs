const P = new Set([
  'http://schemas.openxmlformats.org/presentationml/2006/main',
  'http://purl.oclc.org/ooxml/presentationml/main',
])
const A = new Set([
  'http://schemas.openxmlformats.org/drawingml/2006/main',
  'http://purl.oclc.org/ooxml/drawingml/main',
])
const R = new Set([
  'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
  'http://purl.oclc.org/ooxml/officeDocument/relationships',
])
const shapeKinds = new Set(['sp', 'pic', 'graphicFrame', 'cxnSp', 'grpSp'])
const nonVisualGroups = new Set(['nvSpPr', 'nvPicPr', 'nvGraphicFramePr', 'nvCxnSpPr', 'nvGrpSpPr'])
const localDpi = 'http://schemas.microsoft.com/office/drawing/2010/main'

export const attr = (node, name, ns) =>
  node?.attrs.find((entry) => entry.local === name && (ns ? ns.has(entry.uri) : !entry.uri))?.value

function children(node, ns, name) {
  return node?.children.filter((entry) => ns.has(entry.uri) && entry.local === name) ?? []
}

function child(node, ns, name, optional = false) {
  const matches = children(node, ns, name)
  if ((!optional && matches.length !== 1) || matches.length > 1)
    throw new Error(`Expected one ${name} in the selected picture or slide`)
  return matches[0]
}

function integer(node, key, fallback) {
  const value = attr(node, key) ?? fallback
  if (!/^(0|[1-9]\d*)$/.test(value) || !Number.isSafeInteger(Number(value)))
    throw new Error(`Unsupported picture coordinate or crop: ${key}`)
  return Number(value)
}

export function slideTree(root) {
  return child(child(root, P, 'cSld'), P, 'spTree')
}

export function directShapes(tree) {
  return tree.children.filter((node) => P.has(node.uri) && shapeKinds.has(node.local))
}

export function shapeIdentity(shape) {
  const nonVisual = shape.children.find(
    (node) => P.has(node.uri) && nonVisualGroups.has(node.local),
  )
  const props = child(nonVisual, P, 'cNvPr')
  const id = integer(props, 'id')
  if (id < 1 || id > 0xffffffff) throw new Error('Invalid direct shape id')
  return { id, name: attr(props, 'name') }
}

function checkOutsideReferences(node, target, id) {
  if (node === target) return
  if (
    node.attrs.some(
      (entry) =>
        (['spid', 'shapeId'].includes(entry.local) ||
          (['stCxn', 'endCxn'].includes(node.local) && entry.local === 'id')) &&
        Number(entry.value) === id,
    )
  )
    throw new Error('The picture is referenced by animation, a connector, or another shape binding')
  for (const next of node.children) checkOutsideReferences(next, target, id)
}

function checkPictureStyle(node) {
  const nonVisual = child(node, P, 'nvPicPr')
  const props = child(nonVisual, P, 'cNvPr')
  const nvPr = child(nonVisual, P, 'nvPr')
  if (
    !['0', 'false'].includes(attr(props, 'hidden') ?? '0') ||
    props.children.some((entry) => entry.local !== 'extLst') ||
    nvPr.children.some((entry) => entry.local !== 'extLst') ||
    node.children.some(
      (entry) => !P.has(entry.uri) || !['nvPicPr', 'blipFill', 'spPr'].includes(entry.local),
    )
  )
    throw new Error(
      'The selected picture uses hidden, placeholder, linked-action or styled content',
    )
  const style = child(node, P, 'spPr')
  const geometry = child(style, A, 'prstGeom')
  if (
    attr(geometry, 'prst') !== 'rect' ||
    style.children.some(
      (entry) =>
        !A.has(entry.uri) ||
        !['xfrm', 'prstGeom', 'effectLst'].includes(entry.local) ||
        (entry.local === 'effectLst' && entry.children.length),
    )
  )
    throw new Error('The selected picture is masked or has visual effects')
  const xfrm = child(style, A, 'xfrm')
  if (
    (attr(xfrm, 'rot') ?? '0') !== '0' ||
    ['flipH', 'flipV'].some((name) => !['0', 'false'].includes(attr(xfrm, name) ?? '0'))
  )
    throw new Error('The selected picture must be upright and unreflected')
  const off = child(xfrm, A, 'off')
  const ext = child(xfrm, A, 'ext')
  return [integer(off, 'x'), integer(off, 'y'), integer(ext, 'cx'), integer(ext, 'cy')]
}

function pictureMedia(deck, slide, node) {
  const fill = child(node, P, 'blipFill')
  const stretch = child(fill, A, 'stretch')
  const stretchRect = child(stretch, A, 'fillRect', true)
  const blip = child(fill, A, 'blip')
  if (
    attr(blip, 'link', R) !== undefined ||
    fill.children.some(
      (entry) => !A.has(entry.uri) || !['blip', 'srcRect', 'stretch'].includes(entry.local),
    ) ||
    stretch.children.some((entry) => entry !== stretchRect) ||
    stretchRect?.attrs.some((entry) => entry.value !== '0') ||
    blip.children.some(
      (entry) =>
        !A.has(entry.uri) ||
        entry.local !== 'extLst' ||
        entry.children.some(
          (ext) =>
            !A.has(ext.uri) ||
            ext.local !== 'ext' ||
            ext.children.some((value) => value.uri !== localDpi || value.local !== 'useLocalDpi'),
        ),
    )
  )
    throw new Error(
      'The selected picture uses external media, tiled fill, or an unsupported image effect',
    )
  const srcRect = child(fill, A, 'srcRect', true)
  const crop = ['l', 't', 'r', 'b'].map((side) => integer(srcRect, side, '0'))
  if (crop[0] + crop[2] >= 100000 || crop[1] + crop[3] >= 100000)
    throw new Error('The selected picture has an empty visible crop')
  const rid = attr(blip, 'embed', R)
  if (!rid) throw new Error('The selected picture has no embedded image')
  const part = deck.relatedPart(slide.part, rid, { kind: 'image' })
  return { part, rid, crop, blip, srcRect }
}

export function resolveInPlaceTarget(deck, slideNumber, id) {
  const slide = deck.slides()[slideNumber - 1]
  if (!slide || slide.hidden) throw new Error('Select an existing visible slide')
  const root = deck.partTree(slide.part)
  const tree = slideTree(root)
  const shapes = directShapes(tree)
  const matches = shapes.filter((shape) => shapeIdentity(shape).id === id)
  if (matches.length !== 1 || matches[0].local !== 'pic')
    throw new Error('Select one direct slide picture by its shape ID')
  const node = matches[0]
  checkOutsideReferences(root, node, id)
  const frame = checkPictureStyle(node)
  const size = child(deck.partTree('ppt/presentation.xml'), P, 'sldSz')
  const slideSize = [integer(size, 'cx'), integer(size, 'cy')]
  if (
    !frame[2] ||
    !frame[3] ||
    frame[0] + frame[2] > slideSize[0] ||
    frame[1] + frame[3] > slideSize[1]
  )
    throw new Error('The selected picture must fit wholly inside the slide')
  return {
    root,
    tree,
    node,
    shapes,
    frame,
    slide,
    slideSize,
    identity: shapeIdentity(node),
    media: pictureMedia(deck, slide, node),
  }
}

export function inPlaceRasterRect(crop, { width, height }) {
  const scaled = crop.map((offset, i) => offset * (i % 2 ? height : width))
  if (scaled.some((offset) => offset % 100000))
    throw new Error('The selected picture crop falls between original image pixels')
  const [left, top, right, bottom] = scaled.map((offset) => offset / 100000)
  return [left, top, width - left - right, height - top - bottom]
}
