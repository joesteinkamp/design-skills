import { mkdirSync, mkdtempSync, readdirSync, realpathSync, statSync, unlinkSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { captureVisualBinding } from '../review/canonical-visual-evidence.mjs'
import { ensureRenderContext, verifyRenderContext } from '../review/render-context.mjs'
import { compareOpaqueRegions, measureInk, readInkPixels } from './ink.mjs'
import {
  assetEntry,
  checkedAsset,
  digest,
  jsonFile,
  limits,
  openXdoc,
  pngSize,
  readBounded,
  writeJson,
} from './io.mjs'
import { validatePlan } from './plan.mjs'
import { verifyCandidate } from './readback.mjs'
import {
  readBoundBuild,
  verifyBuildAssets,
  verifyPdfPlate,
  verifyPdfPlateRetention,
  verifyRegisteredLayer,
  verifyVisionReport,
  visualReviewScope,
} from './build-evidence.mjs'

function readJsonBytes(path) {
  const bytes = readBounded(path, limits.jsonBytes)
  return { value: JSON.parse(bytes.toString('utf8')), sha256: digest(bytes) }
}

export function bindInputs(root, planPath, xdoc) {
  const prepared = readJsonBytes(join(root, 'source-pages.json'))
  const plan = readJsonBytes(planPath)
  const manifest = prepared.value
  const render = ensureRenderContext(root)
  if (
    manifest.schemaVersion !== 'reconstruction-source-pages/v1' ||
    JSON.stringify(xdoc.identity) !== JSON.stringify(manifest.runtime) ||
    JSON.stringify(manifest.capabilities) !==
      JSON.stringify(xdoc.json(['image', 'capabilities'])) ||
    manifest.render?.fieldDate !== render.fieldDate ||
    !Array.isArray(manifest.pages) ||
    !manifest.pages.length ||
    manifest.pages.length > limits.pages
  )
    throw new Error('Prepared manifest does not match the available xdoc or rendering context')
  for (const source of manifest.sources) checkedAsset(root, source.file)
  for (const page of manifest.pages) {
    const grid = pngSize(checkedAsset(root, page.frame).bytes)
    if (grid.width !== page.frame.width || grid.height !== page.frame.height)
      throw new Error('Prepared page grid changed')
  }
  const parsed = validatePlan(root, manifest, prepared.sha256, plan.value)
  return {
    manifest,
    render,
    plan: plan.value,
    ...parsed,
    inputs: {
      sourcePagesSha256: prepared.sha256,
      planSha256: plan.sha256,
      runtime: xdoc.identity,
      render,
      assets: parsed.assets,
    },
  }
}

function imageCommand(root, xdoc, action, input, output, extra = [], other = {}) {
  const { path } = checkedAsset(root, input)
  const facts = xdoc.json(['image', action, path, '--output', output, ...extra])
  if (
    facts.schemaVersion !== 'image-raster/v1' ||
    facts.action !== action ||
    facts.sources?.input !== input.sha256 ||
    Object.entries(other).some(([key, sha]) => facts.sources?.[key] !== sha)
  )
    throw new Error(`Unbound ${action} image operation`)
  if (action === 'register-layer' && facts.registration?.outcome === 'inconclusive')
    return { file: null, facts }
  const file = assetEntry(root, output, { image: true })
  if (
    facts.outputSha256 !== file.sha256 ||
    facts.width !== file.width ||
    facts.height !== file.height
  )
    throw new Error(`Unbound ${action} image output`)
  return { file, facts }
}

function buildPdfPlate(root, xdoc, page, folder, dpi, budget) {
  const plate = page.pdfPlate
  if (!plate) return null
  const source = page.source.frame
  const output = join(folder, 'pdf-plate.png')
  const args = [
    'pdf',
    'text-plate',
    checkedAsset(root, plate.pdf).path,
    '--pages',
    String(page.source.sourcePage),
    '--dpi',
    String(dpi),
    '--text-objects',
    plate.indexes.join(','),
    '--with',
    checkedAsset(root, source).path,
    '--mask',
    checkedAsset(root, plate.mask).path,
    '--output',
    output,
  ]
  if (plate.protect) args.push('--protect', checkedAsset(root, plate.protect).path)
  const report = xdoc.json(args)
  const file = assetEntry(root, output, { image: true })
  const regions = compareBoundRegions(
    root,
    xdoc,
    source,
    file,
    plate.regions,
    report.difference,
    budget,
  )
  const proof = { file, report, regions, basis: plate.basis }
  verifyPdfPlate(proof, page, dpi)
  return proof
}

function repairBackground(root, xdoc, page, folder, dpi, budget) {
  const pdfPlate = buildPdfPlate(root, xdoc, page, folder, dpi, budget)
  let frame = pdfPlate?.file ?? page.source.frame
  const repairs = []
  for (const [i, object] of page.objects.entries()) {
    const repair = object.repair
    if (!repair || repair.method === 'pdf-text') continue
    const extra = ['--rect', repair.rect.join(',')]
    const hashes = {}
    for (const [flag, role, entry] of [
      ['mask', 'mask', repair.mask],
      ['protect', 'protection', repair.protect],
      ['with', 'with', repair.crop],
    ]) {
      if (!entry) continue
      extra.push(`--${flag}`, checkedAsset(root, entry).path)
      hashes[role] = entry.sha256
    }
    if (repair.tolerance !== undefined) extra.push('--tolerance', String(repair.tolerance))
    const { file, facts } = imageCommand(
      root,
      xdoc,
      repair.method,
      frame,
      join(folder, `repair-${i}.png`),
      extra,
      hashes,
    )
    if (
      file.width !== frame.width ||
      file.height !== frame.height ||
      facts.difference?.changedOutside !== 0 ||
      !Number.isSafeInteger(facts.difference.selectedPixels) ||
      facts.difference.selectedPixels < 1 ||
      facts.difference.changedInside < 1
    )
      throw new Error(`Repair has no pixel proof: ${object.id}`)
    repairs.push({
      objectId: object.id,
      basis: repair.basis,
      ...(repair.provenance ? { provenance: repair.provenance } : {}),
      report: facts,
    })
    if (![page.source.frame.path, pdfPlate?.file.path].includes(frame.path))
      unlinkSync(checkedAsset(root, frame).path)
    frame = file
    buildBytes(dirname(folder))
  }
  const masks = new Map(
    page.objects.flatMap((object) =>
      object.repair?.protect ? [[object.repair.protect.sha256, object.repair.protect]] : [],
    ),
  )
  if (page.pdfPlate?.protect) masks.set(page.pdfPlate.protect.sha256, page.pdfPlate.protect)
  const protectionChecks = [...masks.values()].map((mask) => {
    const difference = compareImages(root, xdoc, page.source.frame, frame, { mask })
    if (difference.changedInside !== 0)
      throw new Error('The final background changes pixels in a protected region')
    return { mask, backgroundSha256: frame.sha256, difference }
  })
  if (pdfPlate) {
    pdfPlate.retention = compareImageReport(root, xdoc, pdfPlate.file, frame, {
      changedFrom: page.source.frame,
    })
    verifyPdfPlateRetention(pdfPlate, page.source.frame, frame)
  }
  return { frame, repairs, protectionChecks, pdfPlate }
}

function buildRegisteredLayer(root, xdoc, object, source, repaired, folder, index) {
  const { id, layer, rect } = object
  const crop = (frame, name) =>
    imageCommand(root, xdoc, 'crop', frame, join(folder, `layer-${index}-${name}.png`), [
      '--rect',
      rect.join(','),
    ])
  const { file: observed, facts: sourceCrop } = crop(source, 'observed')
  const { file: exposed, facts: backgroundCrop } = crop(repaired, 'exposed')
  const reveal = compareImageReport(root, xdoc, layer.reveal, exposed)
  if (
    reveal.difference.selectedPixels !== rect[2] * rect[3] ||
    reveal.difference.changedInside !== 0
  )
    throw new Error(`Registered layer exposes a background that differs from the reference: ${id}`)

  let decontamination
  let foreground = object.item.asset
  const plate = checkedAsset(root, exposed)
  if (layer.alpha) {
    decontamination = imageCommand(
      root,
      xdoc,
      'decontaminate',
      observed,
      join(folder, `layer-${index}-decontaminated.png`),
      ['--with', plate.path, '--alpha', checkedAsset(root, layer.alpha).path],
      { with: exposed.sha256, alpha: layer.alpha.sha256 },
    )
    if (decontamination.facts.decontamination?.inconsistentPixels !== 0)
      throw new Error(`Layer alpha and plate disagree with the observed pixels: ${id}`)
    foreground = decontamination.file
  }
  const args = ['--with', checkedAsset(root, foreground).path, '--background', plate.path]
  const hashes = { with: foreground.sha256, background: exposed.sha256 }
  let occlusion
  if (layer.occlusion) {
    const options = { mask: layer.occlusion }
    const selected = compareImages(root, xdoc, observed, observed, options).selectedPixels
    const confined = compareImages(root, xdoc, observed, observed, {
      ...options,
      rect: object.occlusionRect,
    }).selectedPixels
    if (selected < 1 || confined !== selected)
      throw new Error(`Layer occlusion mask escapes the declared upper object: ${id}`)
    args.push('--mask', checkedAsset(root, layer.occlusion).path)
    hashes.mask = layer.occlusion.sha256
    occlusion = { objectId: layer.occludedBy, mask: layer.occlusion, selectedPixels: selected }
  }
  if (layer.anchors) args.push('--anchors', JSON.stringify(layer.anchors))
  const { file, facts } = imageCommand(
    root,
    xdoc,
    'register-layer',
    observed,
    join(folder, `picture-${index}.png`),
    args,
    hashes,
  )
  if (!file) {
    writeJson(join(folder, `layer-${index}-inconclusive.json`), { objectId: id, report: facts })
    throw new Error(`Layer registration inconclusive for ${id}: ${facts.registration.reason}`)
  }
  const proof = {
    objectId: id,
    file,
    observed,
    exposed,
    sourceCrop,
    backgroundCrop,
    registration: facts,
    reveal: { reference: layer.reveal, basis: layer.revealBasis, report: reveal },
    basis: layer.basis,
    ...(occlusion ? { occlusion } : {}),
    ...(decontamination ? { decontamination } : {}),
  }
  verifyRegisteredLayer(proof, object, source, repaired)
  return proof
}

const pictureSource = (file) => ({ path: file.path, mimeType: 'image/png' })

export function auditCandidate(root, xdoc, candidate, dir, bound) {
  const args = [
    'pptx',
    'visual-audit',
    '--candidate',
    candidate,
    '--visual-mode',
    'create',
    '--output-dir',
    dir,
    '--dpi',
    String(bound.manifest.dpi),
    '--field-date',
    bound.render.fieldDate,
    '--json',
  ]
  try {
    xdoc.run(args)
  } catch (error) {
    if (error.status === 4) {
      let denial
      try {
        denial = JSON.parse(String(error.stdout))
      } catch {
        /* Other output remains a failure. */
      }
      if (
        denial?.schemaVersion === 'pptx-visual-evidence/v1' &&
        denial.status === 'error' &&
        denial.error?.stage === 'authorization' &&
        typeof denial.error.code === 'string'
      )
        return { status: 'authorization-unavailable', code: denial.error.code }
    }
    // A stopped audit can still emit a canonical report for the exact candidate.
    try {
      jsonFile(join(dir, 'manifest.json'))
    } catch {
      throw error
    }
  }
  const manifest = join(dir, 'manifest.json')
  const actual = jsonFile(manifest)
  verifyRenderContext(actual, bound.render)
  const binding = captureVisualBinding(manifest, candidate)
  if (binding.slideCount !== bound.pages.length)
    throw new Error('Render did not cover all prepared pages')
  return { status: actual.decision.action, manifest: assetEntry(root, manifest), binding }
}

function compareImageReport(
  root,
  xdoc,
  source,
  candidatePng,
  { rect, regions, mask, changedFrom } = {},
) {
  const input = checkedAsset(root, source)
  const other = checkedAsset(root, candidatePng)
  const args = ['image', 'compare', input.path, '--with', other.path]
  if (rect) args.push('--rect', rect.join(','))
  if (regions) args.push('--regions', JSON.stringify(regions))
  if (mask) args.push('--mask', checkedAsset(root, mask).path)
  if (changedFrom) args.push('--changed-from', checkedAsset(root, changedFrom).path)
  const facts = xdoc.json(args)
  if (
    facts.schemaVersion !== 'image-raster/v1' ||
    facts.action !== 'compare' ||
    facts.sources?.input !== source.sha256 ||
    facts.sources?.with !== candidatePng.sha256 ||
    facts.sources?.mask !== mask?.sha256 ||
    facts.sources?.changedFrom !== changedFrom?.sha256 ||
    !facts.difference
  )
    throw new Error('Visual comparison is not bound to the source and rendered page')
  return facts
}

function compareImages(root, xdoc, source, candidatePng, options) {
  return compareImageReport(root, xdoc, source, candidatePng, options).difference
}

export function compareBoundRegions(root, xdoc, source, candidate, rects, whole, budget, decoded) {
  if (!rects.length) return []
  const [left, right] =
    decoded ?? [source, candidate].map((frame) => readInkPixels(checkedAsset(root, frame).bytes))
  const local = compareOpaqueRegions(left, right, whole?.changedInside, rects)
  if (local) return local
  const option = xdoc.commandOptions('image', 'compare').find(({ name }) => name === 'regions')
  const { maxItems, maxRegionPixels } = option ?? {}
  if (
    !Number.isSafeInteger(maxItems) ||
    maxItems < 1 ||
    !Number.isSafeInteger(maxRegionPixels) ||
    maxRegionPixels < source.width * source.height
  ) {
    budget.reserveNativeRegions(source, rects.length)
    return rects.map((rect) => compareImages(root, xdoc, source, candidate, { rect }))
  }
  const batches = [[]]
  let area = 0
  for (const rect of rects) {
    const pixels = rect[2] * rect[3]
    if (batches.at(-1).length === maxItems || area + pixels > maxRegionPixels) {
      batches.push([])
      area = 0
    }
    area += pixels
    batches.at(-1).push(rect)
  }
  budget.reserveNativeRegions(source, batches.length)
  return batches.flatMap((regions) => {
    const report = compareImageReport(root, xdoc, source, candidate, { regions })
    const total = whole.changedInside
    if (
      report.difference.changedInside !== total ||
      report.difference.changedOutside !== 0 ||
      !Array.isArray(report.regions) ||
      report.regions.length !== regions.length
    )
      throw new Error('Native region comparison does not match the whole-grid evidence')
    return report.regions.map(({ rect, difference }, i) => {
      const [x, y, width, height] = regions[i]
      if (
        rect?.x !== x ||
        rect.y !== y ||
        rect.width !== width ||
        rect.height !== height ||
        difference?.selectedPixels !== width * height ||
        !Number.isSafeInteger(difference.changedInside) ||
        difference.changedInside < 0 ||
        difference.changedInside > difference.selectedPixels ||
        difference.changedOutside !== total - difference.changedInside ||
        difference.changedOutside < 0
      )
        throw new Error('Native comparison region does not match the requested rectangle')
      return difference
    })
  })
}

function compareTextInk(reference, render, rect) {
  if (!reference || !render) return { inkStatus: 'unavailable-pixel-grid' }
  const source = measureInk(reference, rect)
  if (!source) return { inkStatus: 'source-region-unmeasurable' }
  const candidate = measureInk(render, rect)
  if (!candidate) return { inkStatus: 'candidate-region-unmeasurable' }
  if (!source.bounds || !candidate.bounds) return { inkStatus: 'missing-ink' }
  if (source.background !== candidate.background) return { inkStatus: 'background-differs' }
  const [l, t, r, b] = source.bounds
  const [x, y, right, bottom] = candidate.bounds
  return {
    inkStatus: 'measured',
    ink: {
      sourceBounds: source.bounds,
      candidateBounds: candidate.bounds,
      offset: [x - l, y - t],
      sizeDelta: [right - x - (r - l), bottom - y - (b - t)],
    },
  }
}

function projectRect([x, y, w, h], placement, dpi, { width, height }) {
  const { xPt, yPt, scale } = placement
  const px = dpi / 72
  const l = Math.max(0, Math.floor((xPt + scale * x) * px))
  const t = Math.max(0, Math.floor((yPt + scale * y) * px))
  const r = Math.min(width, Math.ceil((xPt + scale * (x + w)) * px))
  const b = Math.min(height, Math.ceil((yPt + scale * (y + h)) * px))
  return [l, t, r - l, b - t]
}

function compareRendering(root, xdoc, prepared, rendered, references, canvas, budget) {
  if (!rendered.binding) return []
  const evidenceDir = resolve(root, rendered.manifest.path, '..')
  return prepared.pages.map((page, i) => {
    const artifact = rendered.binding.artifacts.find(
      (item) => item.slide === i + 1 && item.mimeType === 'image/png',
    )
    const candidate = {
      path: relative(root, join(evidenceDir, artifact.path)),
      sha256: artifact.sha256,
    }
    const source = references[i]
    const candidateBytes = checkedAsset(root, candidate).bytes
    const size = pngSize(candidateBytes)
    if (
      size.width !== canvas.width ||
      size.height !== canvas.height ||
      size.width !== source.width ||
      size.height !== source.height
    )
      return {
        pageId: page.source.pageId,
        candidate,
        source,
        status: 'inconclusive',
        reason: 'render-grid-differs',
      }
    const sourcePixels = page.objects.length
      ? readInkPixels(checkedAsset(root, source).bytes)
      : null
    const candidatePixels = sourcePixels ? readInkPixels(candidateBytes) : null
    const metrics = compareImages(root, xdoc, source, candidate)
    const rects = page.objects.map(({ rect }) =>
      projectRect(rect, page.source.placement, prepared.manifest.dpi, canvas),
    )
    const regions = compareBoundRegions(root, xdoc, source, candidate, rects, metrics, budget, [
      sourcePixels,
      candidatePixels,
    ])
    const differences = page.objects.map((object, index) => {
      const rect = rects[index]
      return {
        objectId: object.id,
        rect,
        metrics: regions[index],
        ...(object.item.kind === 'text' ? compareTextInk(sourcePixels, candidatePixels, rect) : {}),
      }
    })
    return {
      pageId: page.source.pageId,
      candidate,
      source,
      status: 'compared',
      metrics,
      differences,
    }
  })
}

function writeAlignmentDraft(root, directory, bound, comparisons) {
  const draft = structuredClone(bound.plan)
  let corrections = 0
  for (const [index, page] of draft.pages.entries()) {
    const comparison = comparisons[index]
    if (comparison?.status !== 'compared') continue
    const differences = new Map(comparison.differences.map((item) => [item.objectId, item.ink]))
    const pixels = (bound.pages[index].source.placement.scale * bound.manifest.dpi) / 72
    for (const item of page.objects) {
      const ink = differences.get(item.objectId)
      if (
        item.kind !== 'text' ||
        item.wordWrap !== false ||
        item.paragraphs ||
        !ink ||
        Math.max(...ink.sizeDelta.map(Math.abs)) > 2 ||
        Math.max(...ink.offset.map(Math.abs)) > 6
      )
        continue
      const [left, top, right, bottom] = item.insets ?? [0, 0, 0, 0]
      const [x, y] = ink.offset.map((offset) => Math.round(offset / pixels))
      const nextLeft = left - x
      const nextTop = top - y
      if (
        (!x && !y) ||
        nextLeft < 0 ||
        nextTop < 0 ||
        nextLeft + right >= item.box[2] ||
        nextTop + bottom >= item.box[3]
      )
        continue
      item.insets = [nextLeft, nextTop, right, bottom]
      corrections++
    }
  }
  if (!corrections) return null
  const output = join(directory, 'reconstruction-plan.alignment-draft.json')
  writeJson(output, draft)
  return { ...assetEntry(root, output, { limit: limits.jsonBytes }), corrections }
}

function pptxReport(xdoc, args, expected, fields = []) {
  const value = xdoc.json([...args, '--json'])
  if (
    value.schemaVersion !== expected ||
    value.status !== 'success' ||
    fields.some((field) => !Array.isArray(value[field]) || value[field].length)
  )
    throw new Error(`Native validation failed for ${args[1]}`)
  return value
}

function buildBytes(directory) {
  let bytes = 0
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    const path = join(directory, entry.name)
    if (entry.isDirectory()) bytes += buildBytes(path)
    else if (entry.isFile()) bytes += statSync(path).size
    else throw new Error('Unexpected entry in the private build directory')
    if (bytes > limits.outputBytes) throw new Error('Build output disk budget exceeded')
  }
  return bytes
}

export function createBuildWorkBudget(pages, canvas, dpi) {
  const canvasPixels = canvas.width * canvas.height
  let work = 0
  for (const page of pages) {
    const pixels = page.source.frame.width * page.source.frame.height
    work +=
      4 * canvasPixels +
      pixels +
      page.objects.reduce((sum, { rect }) => {
        const [, , w, h] = projectRect(rect, page.source.placement, dpi, canvas)
        return sum + 2 * w * h
      }, 0)
    const protectedMasks = new Set()
    if (page.pdfPlate) {
      if (pixels > 16_000_000) throw new Error('PDF text plate exceeds the raster working set')
      work +=
        pixels * (10 + Number(Boolean(page.pdfPlate.protect))) +
        page.pdfPlate.regions.reduce((sum, [, , w, h]) => sum + 2 * w * h, 0)
      if (page.pdfPlate.protect) protectedMasks.add(page.pdfPlate.protect.sha256)
    }
    for (const object of page.objects) {
      const repair = object.repair
      if (!repair || repair.method === 'pdf-text') continue
      const inputs =
        pixels * (1 + Number(Boolean(repair.mask)) + Number(Boolean(repair.protect))) +
        (repair.crop ? repair.rect[2] * repair.rect[3] : 0)
      if (inputs > limits.framePixels)
        throw new Error(`Repair exceeds the raster working set: ${object.id}`)
      if (repair.protect) protectedMasks.add(repair.protect.sha256)
      work += inputs + pixels
      if (object.layer) {
        const area = repair.rect[2] * repair.rect[3]
        work += 2 * pixels + area * (14 + (object.layer.anchors ? 0 : 81))
      }
    }
    if (protectedMasks.size && pixels * 3 > limits.framePixels)
      throw new Error('Protected-page verification exceeds the raster working set')
    work += 3 * pixels * protectedMasks.size
  }
  if (work > limits.workingPixels) throw new Error('Plan exceeds the cumulative build pixel budget')
  return {
    get pixelWork() {
      return work
    },
    reserveNativeRegions({ width, height }, count) {
      // Keep the preflight allowance and reserve the additional full-raster work.
      const next = work + 2 * width * height * count
      if (next > limits.workingPixels)
        throw new Error('Native regional comparison exceeds the cumulative build pixel budget')
      work = next
    },
  }
}

export function buildReconstruction({ runDir, planPath, executable, resume }) {
  const root = realpathSync(resolve(runDir))
  const plan = resolve(planPath)
  const xdoc = openXdoc(executable ?? 'xdoc')
  const bound = bindInputs(root, plan, xdoc)
  if (resume) {
    const previous = readBoundBuild(root, resume)
    if (JSON.stringify(previous.value.inputs) !== JSON.stringify(bound.inputs))
      throw new Error('Build dependencies changed')
    verifyBuildAssets(root, previous.value, bound)
    return { reportPath: previous.path, report: previous.value }
  }
  const width = Math.ceil((bound.manifest.canvas.widthPt * bound.manifest.dpi) / 72)
  const height = Math.ceil((bound.manifest.canvas.heightPt * bound.manifest.dpi) / 72)
  if (
    width * height * bound.pages.length > limits.pixels ||
    width * height * 2 > limits.framePixels ||
    width > limits.imageEdge ||
    height > limits.imageEdge
  )
    throw new Error('Canvas raster budget exceeded')
  const canvas = { width, height }
  const budget = createBuildWorkBudget(bound.pages, canvas, bound.manifest.dpi)
  const dir = mkdtempSync(join(root, 'build-'))
  const ops = [
    {
      op: 'set-slide-size',
      slideSize: {
        w: `${bound.manifest.canvas.widthPt}pt`,
        h: `${bound.manifest.canvas.heightPt}pt`,
      },
    },
  ]
  const stages = []
  const references = []
  for (const [slide, page] of bound.pages.entries()) {
    const folder = join(dir, `page-${slide + 1}`)
    mkdirSync(folder, { mode: 0o700 })
    ops.push({ op: 'add-slide' })
    const fit = ['--rect', `0,0,${width},${height}`]
    const referenceFit = imageCommand(
      root,
      xdoc,
      'fit',
      page.source.frame,
      join(folder, 'reference.png'),
      fit,
    )
    references.push(referenceFit.file)
    let repairs = []
    let protectionChecks = []
    let repairedFrame = null
    let pdfPlate = null
    let backgroundFit = null
    const registeredLayers = []
    if (page.surface === 'source-raster') {
      const base = repairBackground(root, xdoc, page, folder, bound.manifest.dpi, budget)
      repairs = base.repairs
      protectionChecks = base.protectionChecks
      pdfPlate = base.pdfPlate
      if (repairs.length || pdfPlate) repairedFrame = base.frame
      const fittedBackground =
        base.frame.sha256 === page.source.frame.sha256
          ? referenceFit
          : imageCommand(root, xdoc, 'fit', base.frame, join(folder, 'background.png'), fit)
      page.backgroundAsset = fittedBackground.file
      backgroundFit = fittedBackground.facts
      ops.push({
        op: 'set-slide-background',
        slide,
        fill: { type: 'picture', assetSource: pictureSource(page.backgroundAsset) },
      })
    } else {
      ops.push({
        op: 'set-slide-background',
        slide,
        fill: page.background,
      })
    }
    for (const [i, object] of page.objects.entries()) {
      if (object.item.kind === 'image') {
        const supplied = object.item.asset
        if (object.layer) {
          const registered = buildRegisteredLayer(
            root,
            xdoc,
            object,
            page.source.frame,
            repairedFrame,
            folder,
            i,
          )
          registeredLayers.push(registered)
          object.imageAsset = registered.file
        } else {
          object.imageAsset = imageCommand(
            root,
            xdoc,
            supplied ? 'normalize' : 'crop',
            supplied ?? page.source.frame,
            join(folder, `picture-${i}.png`),
            supplied ? [] : ['--rect', object.rect.join(',')],
          ).file
        }
        if (
          object.imageAsset.width !== object.rect[2] ||
          object.imageAsset.height !== object.rect[3]
        )
          throw new Error(`Decoded picture grid differs: ${object.id}`)
      }
      const steps = object.ops(object.imageAsset && pictureSource(object.imageAsset))
      object.expectedOp = steps[0]
      object.opIndices = steps.map((_, index) => ops.length + index)
      ops.push(...steps)
      buildBytes(dir)
    }
    stages.push({
      pageId: page.source.pageId,
      background: page.backgroundAsset ?? null,
      ...(backgroundFit ? { backgroundFit } : {}),
      repairs,
      repairedFrame,
      protectionChecks,
      ...(pdfPlate ? { pdfPlate } : {}),
      ...(registeredLayers.length ? { registeredLayers } : {}),
      pictures: page.objects.flatMap((object) => (object.imageAsset ? [object.imageAsset] : [])),
    })
  }
  const patch = join(dir, 'patch.json')
  writeJson(patch, { schemaVersion: 'pptx-patch/v1', ops })
  const candidate = join(dir, 'candidate.pptx')
  const applyArgs = ['pptx', 'apply', '--patch', patch, '--asset-root', root, '--no-sidecar']
  writeJson(
    join(dir, 'dry-run.json'),
    pptxReport(xdoc, [...applyArgs, '--dry-run'], 'pptx-dry-run/v1', ['semanticIssues']),
  )
  writeJson(
    join(dir, 'apply.json'),
    pptxReport(xdoc, [...applyArgs, '--output', candidate], 'pptx-apply/v1', ['semanticIssues']),
  )
  const inspection = pptxReport(xdoc, ['pptx', 'inspect', candidate], 'pptx-inspect/v1')
  writeJson(join(dir, 'inspect.json'), inspection)
  const readback = verifyCandidate(candidate, inspection, bound.pages)
  const watermarkPages = readback.filter((page) => page.demoWatermark).map((page) => page.pageId)
  if (watermarkPages.length !== 0 && watermarkPages.length !== readback.length)
    throw new Error('The native write returned inconsistent demo watermark coverage')
  const vision = pptxReport(xdoc, ['pptx', 'vision-check', candidate], 'pptx-vision/v1', [
    'semanticIssues',
  ])
  writeJson(join(dir, 'vision.json'), vision)
  const visual = auditCandidate(root, xdoc, candidate, join(dir, 'visual'), bound)
  verifyVisionReport(vision, bound.pages.length, visual.status)
  const comparisons = compareRendering(root, xdoc, bound, visual, references, canvas, budget)
  const alignmentDraft = writeAlignmentDraft(root, dir, bound, comparisons)
  const outputBytes = buildBytes(dir)
  const report = {
    schemaVersion: 'reconstruction-build/v1',
    inputs: bound.inputs,
    resourceUse: { pixelWork: budget.pixelWork, outputBytes },
    candidate: {
      path: relative(root, candidate),
      sha256: digest(readBounded(candidate, limits.runInputBytes * 2)),
    },
    reports: ['patch.json', 'dry-run.json', 'apply.json', 'inspect.json', 'vision.json'].map(
      (name) => assetEntry(root, join(dir, name)),
    ),
    readback,
    stages,
    visual,
    comparisons,
    ...(alignmentDraft ? { alignmentDraft } : {}),
    watermarkPages,
    pages: bound.pages.map((page) => ({
      pageId: page.source.pageId,
      limitations: page.limitations,
      office: page.office,
      objects: page.objects.map((object) => ({
        objectId: object.id,
        kind: object.item.kind,
        rect: object.rect,
        critical: object.item.critical === true,
        basis: object.basis,
        observationIds: object.observationIds,
        sourceEdits: object.sourceEdits,
      })),
    })),
  }
  const reportPath = join(dir, 'build.json')
  writeJson(reportPath, report)
  if (visual.status !== 'stop')
    writeJson(join(dir, 'reconstruction-review.draft.json'), {
      schemaVersion: 'reconstruction-review/v1',
      buildSha256: readJsonBytes(reportPath).sha256,
      candidateSha256: report.candidate.sha256,
      visualManifestSha256: visual.manifest?.sha256 ?? null,
      pages: report.pages.map((page, i) => ({
        pageId: page.pageId,
        reviewedPngSha256: comparisons[i]?.candidate.sha256 ?? null,
        status: 'pending',
        notes: '',
        objects: page.objects.map((object) => ({
          objectId: object.objectId,
          status: 'pending',
          notes: '',
        })),
      })),
      acceptedLimitations: [],
      officeEvidence: [],
      candidateChecksResolution: visualReviewScope(root, visual).map(({ id }) => ({
        id,
        status: 'pending',
        basis: '',
      })),
    })
  buildBytes(dir)
  return { reportPath, report }
}
