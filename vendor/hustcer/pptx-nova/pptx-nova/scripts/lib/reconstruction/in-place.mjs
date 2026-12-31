import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, realpathSync, writeFileSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { isDeepStrictEqual } from 'node:util'
import { readPptxPackage, verifyZipArchive } from '../pptx/pptx-package.mjs'
import { cliPath } from '../runtime/skill-paths.mjs'
import { prepareEvidenceOutputs } from '../runtime/evidence-output.mjs'
import { prepareReconstruction } from './prepare.mjs'
import { bindInputs, buildReconstruction } from './build.mjs'
import { visualReviewScope } from './build-evidence.mjs'
import { reviewedVisualLimitations } from './finalize.mjs'
import { verifyOfficeEvidence } from './office-evidence.mjs'
import {
  directShapes,
  inPlaceRasterRect,
  resolveInPlaceTarget,
  shapeIdentity,
  slideTree,
} from './in-place-target.mjs'
import { verifyInPlacePreservation } from './in-place-preservation.mjs'
import { readReconstructionObjects, verifyCandidateCharts } from './readback.mjs'
import {
  assetEntry,
  checkedAsset,
  digest,
  jsonFile,
  limits,
  openXdoc,
  pngSize,
  readBounded,
  requireRecord,
  writeJson,
} from './io.mjs'
import { xmlText } from './plan.mjs'

const inPlaceInput = 'in-place-source.json'
const sourceLimit = limits.runInputBytes
const outputLimit = 2 * sourceLimit
const clipDpi = 144
const emuPerPoint = 12700
const contractArtifacts = [
  'dry-run.json',
  'apply.json',
  'pptx-diff.json',
  'vision-diff.json',
  'preview.json',
  'vision.json',
  'evidence-manifest.json',
  'edit-contract-gate.json',
]
const file = (path, bytes) => writeFileSync(path, bytes, { mode: 0o600, flag: 'wx' })
const points = (emu) => `${(emu / emuPerPoint).toFixed(6)}pt`
const pictureSource = (entry) => ({ path: entry.path, mimeType: 'image/png' })

function packageView(bytes) {
  verifyZipArchive(bytes, { requireCrc: true, maxUncompressedBytes: 256 * 1024 * 1024 })
  return readPptxPackage(bytes)
}

function runtimeReport(xdoc, args, schema, { allowIssues = false } = {}) {
  let value
  try {
    value = xdoc.json([...args, '--json'])
  } catch (error) {
    let diagnostic
    try {
      diagnostic = JSON.parse(error.stdout)?.error
    } catch {
      throw error
    }
    if (!diagnostic?.message) throw error
    throw new Error(`Native ${args[1]} failed: ${diagnostic.message}`, { cause: error })
  }
  if (
    value.schemaVersion !== schema ||
    value.status !== 'success' ||
    (!allowIssues && value.semanticIssues?.length)
  )
    throw new Error(`Native ${args[1]} did not return a passing ${schema} report`)
  return value
}

function nodeCli(action, args) {
  return JSON.parse(
    execFileSync(process.execPath, [cliPath(action), ...args, '--json'], {
      encoding: 'utf8',
      timeout: limits.timeoutMs,
      maxBuffer: limits.jsonBytes,
    }),
  )
}

function checkOpaque(xdoc, frame, dir) {
  const size = pngSize(readBounded(frame))
  const reference = join(dir, 'opaque-comparison.png')
  xdoc.json(['image', 'fit', frame, '--rect', `0,0,${size.width},${size.height}`, '-o', reference])
  const compare = xdoc.json(['image', 'compare', frame, '--with', reference])
  if (compare.difference?.changedInside !== 0 || compare.difference?.changedOutside !== 0)
    throw new Error('The selected picture has transparent pixels within the visible crop')
}

export function prepareInPlace({ sourcePath, runDir, slide, shapeId, executable }) {
  const original = realpathSync(resolve(sourcePath))
  const bytes = readBounded(original, sourceLimit)
  const deck = packageView(bytes)
  const target = resolveInPlaceTarget(deck, slide, shapeId)
  const image = deck.partBytes(target.media.part)
  if (!image.length || image.length > limits.sourceBytes)
    throw new Error('The selected image exceeds the reconstruction input limit')
  const xdoc = openXdoc(executable ?? 'xdoc')
  const schema = xdoc.json(['schema', '--mode', 'full'])
  if (!schema.commands?.pptx?.patchSchema?.supportedOps?.includes('reorder-shape'))
    throw new Error(
      'Original-deck reconstruction requires an xdoc runtime that supports reorder-shape',
    )
  mkdirSync(resolve(runDir), { mode: 0o700 })
  const root = realpathSync(resolve(runDir))
  const snapshot = join(root, 'original.pptx')
  const embedded = join(root, 'embedded.img')
  const normalized = join(root, 'normalized.png')
  const exactFrame = join(root, 'picture.png')
  const request = join(root, 'reconstruction-request.json')
  const reconstructionRoot = join(root, 'reconstruction')
  file(snapshot, bytes)
  file(embedded, image)
  const normalization = xdoc.json(['image', 'normalize', embedded, '-o', normalized])
  if (
    normalization.outputSha256 !== assetEntry(root, normalized).sha256 ||
    ![null, 1].includes(normalization.exifOrientation ?? null)
  )
    throw new Error(
      'The embedded picture has unsupported orientation or inconsistent normalization',
    )
  const rect = inPlaceRasterRect(target.media.crop, pngSize(readBounded(normalized)))
  const crop = xdoc.json(['image', 'crop', normalized, '--rect', rect.join(','), '-o', exactFrame])
  const frame = assetEntry(root, exactFrame, { image: true })
  if (crop.outputSha256 !== frame.sha256 || crop.sources?.input !== normalization.outputSha256)
    throw new Error('The visible picture crop is not bound to its embedded image')
  checkOpaque(xdoc, exactFrame, root)
  const [, , w, h] = target.frame
  if (w * frame.height !== h * frame.width)
    throw new Error('The selected picture is stretched relative to its visible crop')
  const canvas = { widthPt: Math.max(72, w / emuPerPoint), heightPt: Math.max(72, h / emuPerPoint) }
  if (
    (w < 72 * emuPerPoint && h < 72 * emuPerPoint) ||
    canvas.widthPt > 2016 ||
    canvas.heightPt > 2016
  )
    throw new Error('The picture cannot be rehearsed at its original scale on a supported canvas')
  writeJson(request, {
    schemaVersion: 'reconstruction-request/v1',
    canvas,
    dpi: clipDpi,
    sources: [{ path: frame.path }],
  })
  prepareReconstruction({ spec: request, runDir: reconstructionRoot, executable })
  const source = {
    schemaVersion: 'reconstruction-in-place-source/v1',
    original,
    snapshot: assetEntry(root, snapshot, { limit: sourceLimit }),
    runtime: xdoc.identity,
    frame,
    normalized: assetEntry(root, normalized, { image: true }),
    normalizeEvidence: normalization,
    cropEvidence: crop,
    selected: {
      slide,
      shapeId,
      name: target.identity.name,
      frame: target.frame,
      slidePart: target.slide.part,
      mediaPart: target.media.part,
      crop: target.media.crop,
      rasterRect: rect,
      embeddedSha256: digest(image),
    },
  }
  writeJson(join(root, inPlaceInput), source)
  return {
    source: join(root, inPlaceInput),
    draft: join(reconstructionRoot, 'reconstruction-plan.draft.json'),
  }
}

function boundSource(dir, executable) {
  const root = realpathSync(resolve(dir))
  const xdoc = openXdoc(executable ?? 'xdoc')
  const record = jsonFile(join(root, inPlaceInput))
  if (
    record.schemaVersion !== 'reconstruction-in-place-source/v1' ||
    !isDeepStrictEqual(record.runtime, xdoc.identity) ||
    digest(readBounded(record.original, sourceLimit)) !== record.snapshot.sha256
  )
    throw new Error('Original PPTX or reconstruction runtime changed; prepare a fresh run')
  const source = checkedAsset(root, record.snapshot, sourceLimit)
  const deck = packageView(source.bytes)
  const { slide, shapeId, name, frame, slidePart, mediaPart, crop, embeddedSha256 } =
    record.selected
  const target = resolveInPlaceTarget(deck, slide, shapeId)
  if (
    name !== target.identity.name ||
    slidePart !== target.slide.part ||
    mediaPart !== target.media.part ||
    embeddedSha256 !== digest(deck.partBytes(mediaPart)) ||
    !isDeepStrictEqual(crop, target.media.crop) ||
    !isDeepStrictEqual(frame, target.frame)
  )
    throw new Error('Selected picture evidence no longer matches the original PPTX')
  const visible = checkedAsset(root, record.frame)
  const normalized = checkedAsset(root, record.normalized)
  const pixels = pngSize(normalized.bytes)
  const cropProof = record.cropEvidence
  const cropRect = inPlaceRasterRect(crop, pixels)
  if (
    record.normalizeEvidence?.sources?.input !== embeddedSha256 ||
    record.normalizeEvidence?.outputSha256 !== record.normalized.sha256 ||
    cropProof?.sources?.input !== record.normalized.sha256 ||
    cropProof.outputSha256 !== record.frame.sha256 ||
    !isDeepStrictEqual(cropRect, record.selected.rasterRect) ||
    !isDeepStrictEqual(cropRect, [
      cropProof.rect?.x,
      cropProof.rect?.y,
      cropProof.rect?.width,
      cropProof.rect?.height,
    ])
  )
    throw new Error('Normalized image and visible crop are not bound to the embedded source')
  const reconstructionRoot = join(root, 'reconstruction')
  const manifest = jsonFile(join(reconstructionRoot, 'source-pages.json'))
  const placement = manifest.pages?.[0]?.placement
  if (
    manifest.pages.length !== 1 ||
    manifest.sources[0]?.file.sha256 !== digest(visible.bytes) ||
    manifest.pages[0].frame.width !== record.frame.width ||
    manifest.pages[0].frame.height !== record.frame.height ||
    Math.round(placement?.widthPt * emuPerPoint) !== frame[2] ||
    Math.round(placement?.heightPt * emuPerPoint) !== frame[3]
  )
    throw new Error('Prepared reconstruction is not bound to the selected picture')
  return { root, xdoc, record, source, deck, target, reconstructionRoot, manifest }
}

function translatedOperations(donor, [x, y], slide, assetPrefix) {
  const offset = (value, emu) => {
    if (typeof value !== 'string' || !/^-?\d+(?:\.\d+)?pt$/.test(value))
      throw new Error('Unexpected reconstruction geometry unit')
    return points(Math.round(Number(value.slice(0, -2)) * emuPerPoint) + emu)
  }
  const position = (op) => {
    if (op.x !== undefined) op.x = offset(op.x, x)
    if (op.y !== undefined) op.y = offset(op.y, y)
    return op
  }
  return donor.map((original) => {
    if (original.slide !== 0) throw new Error('Expected single-frame reconstruction operations')
    const op = position({ ...original, slide })
    if (op.assetSource)
      op.assetSource = { ...op.assetSource, path: join(assetPrefix, op.assetSource.path) }
    if (op.op === 'add-connector') {
      op.begin = position({ ...op.begin })
      op.end = position({ ...op.end })
    }
    return op
  })
}

const addKinds = new Set([
  'add-text-box',
  'add-image',
  'add-shape',
  'add-table',
  'add-chart',
  'add-connector',
])
const updateKinds = new Set(['set-text-frame', 'set-table', 'set-shape'])
const categories = [
  'shape',
  'structure',
  'geometry',
  'style',
  'text',
  'data',
  'image',
  'media',
  'table',
  'tableData',
  'chart',
  'chartData',
]

function relocatedBackdrop(bound, donor, directory) {
  const repaired = donor.report.stages[0].repairedFrame
  if (!repaired) return null
  const base = checkedAsset(bound.reconstructionRoot, repaired)
  if (repaired.sha256 === bound.record.frame.sha256)
    throw new Error('The verified raster reconstruction has no changed background')
  if (bound.record.selected.crop.every((offset) => offset === 0))
    return assetEntry(bound.root, base.path)
  const result = join(directory, 'backdrop.png')
  const original = checkedAsset(bound.root, bound.record.normalized)
  const [x, y, width, height] = bound.record.selected.rasterRect
  const compose = bound.xdoc.json([
    'image',
    'compose',
    original.path,
    '--with',
    base.path,
    '--rect',
    [x, y, width, height].join(','),
    '-o',
    result,
  ])
  const asset = assetEntry(bound.root, result)
  if (
    compose.action !== 'compose' ||
    compose.sources?.input !== bound.record.normalized.sha256 ||
    compose.sources?.with !== repaired.sha256 ||
    compose.outputSha256 !== asset.sha256 ||
    compose.difference?.changedOutside !== 0
  )
    throw new Error('Cropped reconstruction changed the hidden portion of the picture')
  return asset
}

function makePatch(bound, donor, base) {
  const slide = bound.record.selected.slide - 1
  const target = { id: bound.record.selected.shapeId }
  const [x, y, w, h] = bound.target.frame
  const patch = donor.report.reports.find((entry) => entry.path.endsWith('/patch.json'))
  const wire = JSON.parse(checkedAsset(bound.reconstructionRoot, patch, limits.jsonBytes).bytes)
  const [size, addSlide, background, ...body] = wire.ops
  if (
    size?.op !== 'set-slide-size' ||
    addSlide?.op !== 'add-slide' ||
    background?.op !== 'set-slide-background' ||
    body.some((op) => !addKinds.has(op.op) && !updateKinds.has(op.op))
  )
    throw new Error('Unexpected operation in the verified reconstruction patch')
  if (!body.some((op) => op.op !== 'add-image' && addKinds.has(op.op)))
    throw new Error('Original-deck reconstruction requires at least one native non-picture object')
  const names = body.filter((op) => addKinds.has(op.op)).map((op) => op.name)
  const owned = []
  const ops = []
  const record = (name, op) => {
    owned.push({ name, index: ops.length })
    ops.push(op)
  }
  const raster = background.fill.type === 'picture'
  if (raster) {
    if (!base) throw new Error('The verified raster reconstruction has no cleaned backdrop')
    record(null, { op: 'set-image', slide, shape: target, assetSource: pictureSource(base) })
  } else {
    const name = 'reconstruction:in-place-background'
    if (names.includes(name))
      throw new Error('The reconstruction uses the reserved background name')
    names.unshift(name)
    record(name, {
      op: 'add-shape',
      slide,
      name,
      kind: 'rectangle',
      x: points(x),
      y: points(y),
      w: points(w),
      h: points(h),
      fill: background.fill,
    })
    record(name, { op: 'set-shape', slide, shape: { name }, line: { noLine: true } })
  }
  const { xPt, yPt } = bound.manifest.pages[0].placement
  const translatedOrigin = [x - Math.round(xPt * emuPerPoint), y - Math.round(yPt * emuPerPoint)]
  for (const op of translatedOperations(
    body,
    translatedOrigin,
    slide,
    relative(bound.root, bound.reconstructionRoot),
  ))
    record(op.name ?? op.shape?.name, op)
  let anchor = target
  for (const name of names) {
    record(name, {
      op: 'reorder-shape',
      slide,
      shape: { name },
      anchor: raster ? anchor : target,
      placement: raster ? 'after' : 'before',
    })
    anchor = { name }
  }
  if (!raster) record(null, { op: 'remove-shape', slide, shape: target })
  return { ops, owned, names, baseSha256: base?.sha256 ?? null }
}

function editDraft(bound, patch) {
  const slide = bound.record.selected.slide - 1
  const targets = [null, ...patch.names].map((name, index) => ({
    id: `picture-reconstruction-${index}`,
    slide,
    selector: { shape: name ? { name } : { id: bound.record.selected.shapeId } },
    ...(name ? { produced: true } : {}),
    opIndexes: patch.owned.filter((item) => item.name === name).map((item) => item.index),
    expected: { changeCategories: categories },
  }))
  return {
    schemaVersion: 'pptx-nova-edit-contract/v1',
    request: `Reconstruct picture ${bound.record.selected.shapeId} in its original layer slot`,
    scope: 'structural',
    operationKind: 'picture-reconstruction',
    source: { inspectPath: 'source-inspect.json' },
    targets,
    coverage: { required: true, expectedTargetCount: targets.length },
    allowedChanges: categories,
    preserve: ['slide-count', 'non-target-shapes', 'non-target-relationships', 'timing'],
    expectedStructure: {
      slideCountDelta: 0,
      changedSlides: [slide],
      objectTypes: ['picture', 'textBox', 'autoShape', 'shape', 'table', 'chart', 'connector'],
    },
    requiredEvidence: ['dry-run', 'semantic-diff', 'png-preview', 'vision-diff', 'vision-check'],
  }
}

function slidePreview(bound, input, directory, fieldDate) {
  const { xdoc, root, record } = bound
  const selected = record.selected.slide
  const report = runtimeReport(
    xdoc,
    [
      'pptx',
      'preview',
      input,
      '--slides',
      String(selected),
      '--dpi',
      String(clipDpi),
      '--field-date',
      fieldDate,
      '--require-unwatermarked',
      '--output-dir',
      directory,
    ],
    'pptx-preview/v1',
  )
  const page = report.pages?.[0]
  if (
    report.renderContext?.fieldDate !== fieldDate ||
    report.pages?.length !== 1 ||
    page?.slide !== selected ||
    report.input?.path !== input ||
    typeof page.path !== 'string' ||
    dirname(page.path) !== directory
  )
    throw new Error('Preview does not identify the target slide and frozen rendering context')
  const image = assetEntry(root, page.path, { image: true })
  checkedAsset(root, image)
  if (
    page.file?.hash?.value !== image.sha256 ||
    page.file.width !== image.width ||
    page.file.height !== image.height
  )
    throw new Error('Preview image differs from native render evidence')
  return { report, image }
}

export function inPlacePixelRect(frame, slideSize, { width, height }) {
  const [x, y, w, h] = frame
  const left = Math.floor((x * width) / slideSize[0])
  const top = Math.floor((y * height) / slideSize[1])
  const right = Math.ceil(((x + w) * width) / slideSize[0])
  const bottom = Math.ceil(((y + h) * height) / slideSize[1])
  return [left, top, right - left, bottom - top]
}

function compareScope(bound, before, after) {
  const { root, target, xdoc } = bound
  if (before.width !== after.width || before.height !== after.height)
    throw new Error('Source and candidate slide renders have different pixel grids')
  const rect = inPlacePixelRect(target.frame, target.slideSize, before)
  const observed = xdoc.json([
    'image',
    'compare',
    checkedAsset(root, before).path,
    '--with',
    checkedAsset(root, after).path,
    '--rect',
    rect.join(','),
  ])
  if (
    observed.schemaVersion !== 'image-raster/v1' ||
    observed.action !== 'compare' ||
    observed.sources?.input !== before.sha256 ||
    observed.sources?.with !== after.sha256 ||
    observed.difference?.selectedPixels !== rect[2] * rect[3] ||
    observed.difference.changedOutside !== 0
  )
    throw new Error('Candidate changes pixels outside the selected picture')
  return { rect, difference: observed.difference }
}

function gateContract(out, candidate, name = 'edit-contract-gate.json') {
  const report = nodeCli('edit/contract-gate.mjs', [
    '--contract',
    join(out, 'edit-contract.json'),
    '--candidate',
    candidate,
    '--output',
    join(out, name),
  ])
  if (!report.agentGate?.passed)
    throw new Error(
      `Edit Contract did not pass: ${report.blockers.map(({ code }) => code).join(', ')} (${join(out, name)})`,
    )
  return report
}

function readBackRelocated(bound, donor, planPath, patch, deck, inspect) {
  const { reconstructionRoot, xdoc, target, record } = bound
  const page = bindInputs(reconstructionRoot, resolve(planPath), xdoc).pages[0]
  const mapped = patch.ops.filter((op) => addKinds.has(op.op))
  const pictures = donor.report.stages[0].pictures[Symbol.iterator]()
  const objects = page.objects.map((object) => {
    const expectedOp = mapped.find((op) => op.name === object.name)
    if (!expectedOp) throw new Error(`Missing relocated object: ${object.id}`)
    return {
      ...object,
      expectedOp,
      opIndices: patch.owned.filter(({ name }) => name === object.name).map(({ index }) => index),
      ...(object.item.kind === 'image' ? { imageAsset: pictures.next().value } : {}),
    }
  })
  const slideIndex = record.selected.slide - 1
  const shapes = inspect.slides[slideIndex]
  if (shapes.partName !== target.slide.part)
    throw new Error('Candidate inspection returned a different slide')
  const names = new Set(objects.map(({ name }) => name))
  const nodes = directShapes(slideTree(deck.partTree(target.slide.part))).filter((node) =>
    names.has(shapeIdentity(node).name),
  )
  const results = readReconstructionObjects(
    deck,
    target.slide.part,
    shapes.shapes.filter(({ name }) => names.has(name)),
    nodes,
    { ...page, objects },
  )
  verifyCandidateCharts(undefined, [{ slideIndex, objects }], deck, { scopeToTargets: true })
  return results
}

export function buildInPlace({ runDir, planPath, executable }) {
  const bound = boundSource(runDir, executable)
  const { xdoc, source, deck, record } = bound
  const donor = buildReconstruction({ runDir: bound.reconstructionRoot, planPath, executable })
  if (donor.report.visual.status === 'stop')
    throw new Error('The scoped reconstruction candidate failed native visual audit')
  const out = mkdtempSync(join(bound.root, 'in-place-build-'))
  const base = relocatedBackdrop(bound, donor, out)
  const patch = makePatch(bound, donor, base)
  const nodeNames = new Set()
  const addNames = (node) => {
    if (node.local === 'cNvPr')
      for (const attribute of node.attrs)
        if (!attribute.uri && attribute.local === 'name') nodeNames.add(attribute.value)
    for (const child of node.children) addNames(child)
  }
  addNames(bound.target.root)
  if (patch.names.some((name) => nodeNames.has(name)))
    throw new Error('A verified reconstruction name already exists on the edited slide')
  const path = (name) => join(out, name)
  const candidate = path('candidate.pptx')
  const contract = path('edit-contract.json')
  const patchPath = path('patch.json')
  writeJson(
    path('source-inspect.json'),
    runtimeReport(xdoc, ['pptx', 'inspect', source.path], 'pptx-inspect/v1'),
  )
  writeJson(path('edit-contract-draft.json'), editDraft(bound, patch))
  nodeCli('edit/contract.mjs', [
    '--draft',
    path('edit-contract-draft.json'),
    '--source',
    source.path,
    '--output',
    contract,
  ])
  writeJson(patchPath, { schemaVersion: 'pptx-patch/v1', ops: patch.ops })
  const apply = [
    'pptx',
    'apply',
    '--input',
    source.path,
    '--patch',
    patchPath,
    '--asset-root',
    bound.root,
    '--no-sidecar',
  ]
  writeJson(path('dry-run.json'), runtimeReport(xdoc, [...apply, '--dry-run'], 'pptx-dry-run/v1'))
  writeJson(
    path('apply.json'),
    runtimeReport(xdoc, [...apply, '--output', candidate], 'pptx-apply/v1'),
  )
  const candidateBytes = readBounded(candidate, outputLimit)
  const nextDeck = packageView(candidateBytes)
  const preservation = verifyInPlacePreservation(
    deck,
    nextDeck,
    record.selected,
    patch.names,
    patch.baseSha256,
  )
  const inspected = runtimeReport(xdoc, ['pptx', 'inspect', candidate], 'pptx-inspect/v1')
  const readback = readBackRelocated(bound, donor, planPath, patch, nextDeck, inspected)
  writeJson(
    path('pptx-diff.json'),
    runtimeReport(
      xdoc,
      ['pptx', 'diff', source.path, candidate, '--detail', 'full'],
      'pptx-diff/v1',
    ),
  )
  writeJson(
    path('vision-diff.json'),
    runtimeReport(
      xdoc,
      [
        'pptx',
        'vision-diff',
        '--source',
        source.path,
        '--candidate',
        candidate,
        '--slides',
        String(record.selected.slide),
      ],
      'pptx-vision-diff/v1',
    ),
  )
  writeJson(
    path('vision.json'),
    runtimeReport(
      xdoc,
      ['pptx', 'vision-check', candidate, '--slides', String(record.selected.slide)],
      'pptx-vision/v1',
      { allowIssues: true },
    ),
  )
  const fieldDate = bound.manifest.render.fieldDate
  const before = slidePreview(bound, source.path, path('source-preview'), fieldDate)
  const after = slidePreview(bound, candidate, path('candidate-preview'), fieldDate)
  const comparison = compareScope(bound, before.image, after.image)
  writeJson(path('preview.json'), after.report)
  nodeCli('edit/evidence-manifest.mjs', [
    '--candidate',
    candidate,
    '--output',
    path('evidence-manifest.json'),
    ...[
      ['semantic-diff', 'pptx-diff.json'],
      ['vision-diff', 'vision-diff.json'],
      ['png-preview', 'preview.json'],
      ['vision-check', 'vision.json'],
    ].flatMap(([kind, name]) => ['--evidence', `${kind}=${path(name)}`]),
  ])
  gateContract(out, candidate)
  boundSource(runDir, executable)
  const report = {
    schemaVersion: 'reconstruction-in-place-build/v1',
    source: assetEntry(bound.root, join(bound.root, inPlaceInput)),
    candidate: { path: relative(bound.root, candidate), sha256: digest(candidateBytes) },
    donor: assetEntry(bound.root, donor.reportPath),
    contract: assetEntry(bound.root, contract),
    patch: assetEntry(bound.root, patchPath),
    artifacts: contractArtifacts.map((name) =>
      assetEntry(bound.root, path(name), { limit: limits.jsonBytes }),
    ),
    backdrop: base,
    fieldDate,
    preservation,
    readback,
    before: before.image,
    after: after.image,
    comparison,
  }
  const reportPath = path('in-place-build.json')
  writeJson(reportPath, report)
  const reviewPath = path('in-place-review.draft.json')
  writeJson(reviewPath, {
    schemaVersion: 'reconstruction-in-place-review/v1',
    buildSha256: assetEntry(bound.root, reportPath).sha256,
    candidateImageSha256: report.after.sha256,
    status: 'pending',
    basis: '',
    acceptedLimitations: donor.report.pages[0].limitations,
    candidateChecksResolution: visualReviewScope(bound.reconstructionRoot, donor.report.visual).map(
      ({ id }) => ({ id, status: 'pending', basis: '' }),
    ),
    officeEvidence: [],
  })
  return { report: reportPath, candidate, review: reviewPath }
}

export function finalizeInPlace({ runDir, planPath, buildPath, reviewPath, output, executable }) {
  if (!output.toLowerCase().endsWith('.pptx')) throw new Error('Output must be a fresh PPTX path')
  const bound = boundSource(runDir, executable)
  const root = bound.root
  const stored = checkedAsset(root, assetEntry(root, resolve(buildPath)), limits.jsonBytes)
  const report = JSON.parse(stored.bytes)
  const reviewBytes = readBounded(resolve(reviewPath), limits.jsonBytes)
  const review = requireRecord(
    JSON.parse(reviewBytes),
    [
      'schemaVersion',
      'buildSha256',
      'candidateImageSha256',
      'status',
      'basis',
      'acceptedLimitations',
      'candidateChecksResolution',
      'officeEvidence',
    ],
    'reviewed in-place recovery',
  )
  if (
    report.schemaVersion !== 'reconstruction-in-place-build/v1' ||
    review.schemaVersion !== 'reconstruction-in-place-review/v1' ||
    review.buildSha256 !== digest(stored.bytes) ||
    review.candidateImageSha256 !== report.after?.sha256 ||
    review.status !== 'accepted' ||
    report.fieldDate !== bound.manifest.render.fieldDate ||
    !isDeepStrictEqual(report.source, assetEntry(root, join(root, inPlaceInput)))
  )
    throw new Error('Review does not accept this exact in-place candidate and scope')
  xmlText(review.basis, 'in-place visual and editing review')
  const donor = buildReconstruction({
    runDir: bound.reconstructionRoot,
    planPath,
    executable,
    resume: checkedAsset(root, report.donor, limits.jsonBytes).path,
  })
  const visualLimitations = reviewedVisualLimitations(
    visualReviewScope(bound.reconstructionRoot, donor.report.visual),
    review.candidateChecksResolution,
  )
  const expectedLimits = [...new Set([...donor.report.pages[0].limitations, ...visualLimitations])]
  if (
    !Array.isArray(review.acceptedLimitations) ||
    !isDeepStrictEqual([...review.acceptedLimitations].sort(), expectedLimits.sort())
  )
    throw new Error('The in-place review must accept the exact reconstruction limitations')
  const office = verifyOfficeEvidence(
    root,
    review.officeEvidence,
    { pages: donor.report.pages, candidate: report.candidate },
    { inPlaceSlide: bound.record.selected.slide, inPlaceSlideCount: bound.deck.slides().length },
  )
  if (report.backdrop) checkedAsset(root, report.backdrop)
  const replay = mkdtempSync(join(root, 'in-place-finalize-'))
  const replayBackdrop = relocatedBackdrop(bound, donor, replay)
  if (replayBackdrop?.sha256 !== report.backdrop?.sha256)
    throw new Error('The cleaned backdrop cannot be reproduced at its original crop')
  const patch = makePatch(bound, donor, report.backdrop)
  const storedPatch = JSON.parse(checkedAsset(root, report.patch, limits.jsonBytes).bytes)
  if (!isDeepStrictEqual(storedPatch, { schemaVersion: 'pptx-patch/v1', ops: patch.ops }))
    throw new Error('The original-deck patch is not bound to the verified reconstruction')
  const out = dirname(stored.path)
  if (
    !Array.isArray(report.artifacts) ||
    report.artifacts.length !== contractArtifacts.length ||
    report.artifacts.some(
      (entry, index) =>
        checkedAsset(root, entry, limits.jsonBytes).path !== join(out, contractArtifacts[index]),
    )
  )
    throw new Error('The retained Edit Contract evidence has changed')
  const candidate = checkedAsset(root, report.candidate, outputLimit)
  const contract = checkedAsset(root, report.contract, limits.jsonBytes)
  if (
    contract.path !== join(out, 'edit-contract.json') ||
    candidate.path !== join(out, 'candidate.pptx')
  )
    throw new Error(
      'The original delivery evidence must be bound to the run-owned contract and candidate',
    )
  const nextDeck = packageView(candidate.bytes)
  const revalidated = verifyInPlacePreservation(
    bound.deck,
    nextDeck,
    bound.record.selected,
    patch.names,
    patch.baseSha256,
  )
  if (!isDeepStrictEqual(revalidated, report.preservation))
    throw new Error('Candidate source-preservation evidence changed')
  const inspected = runtimeReport(
    bound.xdoc,
    ['pptx', 'inspect', candidate.path],
    'pptx-inspect/v1',
  )
  if (
    !isDeepStrictEqual(
      readBackRelocated(bound, donor, planPath, patch, nextDeck, inspected),
      report.readback,
    )
  )
    throw new Error('Candidate relocated objects changed since review')
  const gateName = `edit-contract-final-${process.pid}-${Date.now()}.json`
  gateContract(out, candidate.path, gateName)
  const before = slidePreview(bound, bound.source.path, join(replay, 'source'), report.fieldDate)
  const after = slidePreview(bound, candidate.path, join(replay, 'candidate'), report.fieldDate)
  if (
    before.image.sha256 !== report.before.sha256 ||
    after.image.sha256 !== report.after.sha256 ||
    !isDeepStrictEqual(compareScope(bound, before.image, after.image), report.comparison)
  )
    throw new Error('Render evidence changed since the original in-place review')
  if (
    digest(readBounded(bound.record.original, sourceLimit)) !== bound.record.snapshot.sha256 ||
    digest(readBounded(candidate.path, outputLimit)) !== report.candidate.sha256
  )
    throw new Error('Source or candidate changed before publication')
  const publish = prepareEvidenceOutputs(bound.record.original, { output })
  const evidence = join(replay, 'delivery-evidence.json')
  const status = expectedLimits.length ? 'partial' : 'complete'
  writeJson(evidence, {
    schemaVersion: 'reconstruction-in-place-delivery/v1',
    status,
    sourceSha256: bound.record.snapshot.sha256,
    candidate: report.candidate,
    buildSha256: digest(stored.bytes),
    review,
    reviewSha256: digest(reviewBytes),
    office,
    editGate: assetEntry(root, join(out, gateName)),
    preservation: revalidated,
    comparison: report.comparison,
  })
  const published = publish.publish('output', candidate.bytes)
  return {
    status,
    published: true,
    output: published,
    sha256: report.candidate.sha256,
    evidence,
  }
}
