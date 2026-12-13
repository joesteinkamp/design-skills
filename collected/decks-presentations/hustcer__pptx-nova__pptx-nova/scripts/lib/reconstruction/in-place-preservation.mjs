import { posix } from 'node:path'
import { isDeepStrictEqual } from 'node:util'
import {
  attr,
  directShapes,
  resolveInPlaceTarget,
  shapeIdentity,
  slideTree,
} from './in-place-target.mjs'
import { digest } from './io.mjs'

const REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
const CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
const MC = 'http://schemas.openxmlformats.org/markup-compatibility/2006'
const relationshipsPart = (owner) =>
  posix.join(posix.dirname(owner), '_rels', `${posix.basename(owner)}.rels`)
const requireSame = (before, after, label) => {
  if (!isDeepStrictEqual(before, after)) throw new Error(`In-place preservation failed: ${label}`)
}

function project(node, omitted = new Set()) {
  return {
    uri: node.uri,
    local: node.local,
    attrs: node.attrs
      .map(({ uri, local, value }) => [
        uri,
        local,
        value,
        uri === MC || (node.uri === MC && local === 'Requires')
          ? value.split(/\s+/).map((name) => node.ns.get(name.split(':')[0]) ?? '')
          : undefined,
      ])
      .sort((a, b) => a[0].localeCompare(b[0]) || a[1].localeCompare(b[1])),
    text: node.local === 't' || node.text.trim() ? node.text : '',
    children: node.children
      .filter((entry) => !omitted.has(entry))
      .map((entry) => project(entry, omitted)),
  }
}

function partRows(packageView, path, namespace) {
  if (!packageView.partNames().includes(path)) return new Map()
  const rows = new Map()
  for (const row of packageView.partTree(path).children) {
    if (row.uri !== namespace) throw new Error(`Unexpected extension in ${path}`)
    const key =
      namespace === REL ? attr(row, 'Id') : (attr(row, 'PartName') ?? attr(row, 'Extension'))
    if (!key || rows.has(key)) throw new Error(`Invalid or duplicate package row in ${path}`)
    rows.set(key, row)
  }
  return rows
}

function relationshipIds(node, out = new Set()) {
  for (const entry of node.attrs) {
    if (entry.uri.endsWith('/relationships')) out.add(entry.value)
  }
  for (const next of node.children) relationshipIds(next, out)
  return out
}

function collectNewGraph(candidate, owner, anchor, baseNames, granted) {
  const target = candidate.relatedPart(owner, anchor)
  if (baseNames.has(target) || granted.has(target)) return
  granted.add(target)
  const rels = relationshipsPart(target)
  const rows = partRows(candidate, rels, REL)
  if (rows.size) granted.add(rels)
  for (const id of rows.keys()) collectNewGraph(candidate, target, id, baseNames, granted)
}

function verifyParts(source, candidate, target, replacements, backdrop, other) {
  const originalNames = new Set(source.partNames())
  const nextNames = new Set(candidate.partNames())
  const part = target.slide.part
  const rels = relationshipsPart(part)
  const preserved = relationshipIds(other)
  const replacementLinks = new Set()
  for (const node of [...replacements, ...(backdrop ? [backdrop] : [])])
    relationshipIds(node, replacementLinks)
  const beforeRel = partRows(source, rels, REL)
  const afterRel = partRows(candidate, rels, REL)
  for (const [id, row] of beforeRel) {
    // Replacing the only reference to the original image can remove that edge.
    if (id === target.media.rid && !preserved.has(id) && !afterRel.has(id)) continue
    requireSame(
      project(row),
      afterRel.has(id) && project(afterRel.get(id)),
      `retained relationship ${id}`,
    )
  }
  const granted = new Set()
  for (const id of replacementLinks) collectNewGraph(candidate, part, id, originalNames, granted)
  for (const [id, row] of afterRel) {
    if (beforeRel.has(id)) continue
    const kind = attr(row, 'Type')?.split('/').at(-1)
    if (!replacementLinks.has(id) || !['image', 'chart'].includes(kind))
      throw new Error(`Unexpected new slide relationship: ${id}`)
  }
  const beforeTypes = partRows(source, '[Content_Types].xml', CT)
  const afterTypes = partRows(candidate, '[Content_Types].xml', CT)
  for (const [key, row] of beforeTypes)
    requireSame(
      project(row),
      afterTypes.has(key) && project(afterTypes.get(key)),
      `content type ${key}`,
    )
  for (const key of afterTypes.keys()) {
    if (beforeTypes.has(key)) continue
    if (![...granted].some((added) => key === `/${added}` || key === posix.extname(added).slice(1)))
      throw new Error(`Unexpected new content type: ${key}`)
  }
  for (const name of originalNames) {
    if (!nextNames.has(name)) throw new Error(`Original package part disappeared: ${name}`)
    if (
      ![part, rels, '[Content_Types].xml'].includes(name) &&
      !source.partBytes(name).equals(candidate.partBytes(name))
    )
      throw new Error(`Original package part changed: ${name}`)
  }
  const added = [...nextNames].filter((name) => !originalNames.has(name))
  if (added.some((name) => name !== rels && !granted.has(name)))
    throw new Error('Candidate contains a new package part outside the replacement objects')
  return added
}

export function verifyInPlacePreservation(source, candidate, selection, names, baseSha256) {
  const target = resolveInPlaceTarget(source, selection.slide, selection.shapeId)
  const candidateRoot = candidate.partTree(target.slide.part)
  requireSame(source.slides(), candidate.slides(), 'slide identity or order changed')
  const candidateShapes = directShapes(slideTree(candidateRoot))
  const targetIndex = target.shapes.indexOf(target.node)
  const replacements = candidateShapes.slice(
    targetIndex + Number(Boolean(baseSha256)),
    targetIndex + Number(Boolean(baseSha256)) + names.length,
  )
  requireSame(
    names,
    replacements.map((node) => shapeIdentity(node).name),
    'replacement slot or layer order changed',
  )
  const removed = new Set(replacements)
  let backdrop
  if (baseSha256) {
    const actual = resolveInPlaceTarget(candidate, selection.slide, selection.shapeId)
    backdrop = actual.node
    requireSame(
      candidateShapes[targetIndex],
      backdrop,
      'backdrop has moved from the original picture slot',
    )
    requireSame(target.frame, actual.frame, 'backdrop frame changed')
    requireSame(target.media.crop, actual.media.crop, 'original backdrop crop changed')
    requireSame(
      baseSha256,
      digest(candidate.partBytes(actual.media.part)),
      'backdrop image bytes differ',
    )
    requireSame(
      project(target.node, new Set([target.media.blip])),
      project(backdrop, new Set([actual.media.blip])),
      'non-image properties of the backdrop changed',
    )
    removed.add(backdrop)
  }
  if (!baseSha256 && candidateShapes.some((node) => shapeIdentity(node).id === selection.shapeId))
    throw new Error('The obsolete picture was retained under a native replacement')
  const preserved = project(candidateRoot, removed)
  requireSame(
    project(target.root, new Set([target.node])),
    preserved,
    'unselected slide content changed',
  )
  const added = verifyParts(
    source,
    candidate,
    target,
    replacements,
    backdrop,
    preservedSourceTree(target.root, target.node),
  )
  return { slidePart: target.slide.part, frame: target.frame, addedParts: added }
}

function preservedSourceTree(node, omit) {
  return {
    ...node,
    children: node.children
      .filter((child) => child !== omit)
      .map((child) => preservedSourceTree(child, omit)),
  }
}
