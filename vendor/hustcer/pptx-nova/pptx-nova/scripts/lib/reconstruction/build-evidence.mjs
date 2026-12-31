import { realpathSync } from 'node:fs'
import { dirname, join, relative, resolve } from 'node:path'
import { captureVisualBinding } from '../review/canonical-visual-evidence.mjs'
import { semanticValidationEvidence } from '../review/semantic-evidence.mjs'
import { checkedAsset, digest, limits, readBounded } from './io.mjs'
import { verifyCandidateBackgrounds, verifyCandidateCharts } from './readback.mjs'

export function visualReviewScope(root, visual) {
  if (visual.status !== 'require-human-confirmation') return []
  const { bytes } = checkedAsset(root, visual.manifest, limits.jsonBytes)
  const manifest = JSON.parse(bytes.toString('utf8'))
  const findings = manifest.findings.map(
    ({ id, checkId, kind, subjectId, severity, message, slide, region }) => ({
      id,
      checkId,
      kind,
      subjectId,
      severity,
      message,
      slide,
      region,
    }),
  )
  const explainedChecks = new Set(findings.map(({ checkId }) => checkId))
  const unresolved = manifest.checks.filter(
    ({ id, required, outcome }) =>
      required &&
      outcome !== 'pass' &&
      !explainedChecks.has(id) &&
      (id !== 'policy' || findings.length === 0),
  )
  const scope = [
    ...findings,
    ...unresolved.map(({ id, outcome }) => ({ id: `check:${id}`, outcome })),
  ]
  if (!scope.length || new Set(scope.map(({ id }) => id)).size !== scope.length)
    throw new Error('Candidate visual review cannot identify the pending findings')
  return scope
}

export function readBoundBuild(root, buildPath) {
  const canonical = realpathSync(resolve(buildPath))
  const bytes = readBounded(canonical, limits.jsonBytes)
  const entry = { path: relative(root, canonical), sha256: digest(bytes) }
  checkedAsset(root, entry, limits.jsonBytes)
  const value = JSON.parse(bytes.toString('utf8'))
  if (
    value.schemaVersion !== 'reconstruction-build/v1' ||
    !['proceed', 'require-human-confirmation', 'authorization-unavailable'].includes(
      value.visual?.status,
    )
  )
    throw new Error('Build is not eligible for final review')
  return { value, entry, path: canonical }
}

export function verifyVisionReport(vision, slideCount, visualStatus) {
  if (
    vision?.schemaVersion !== 'pptx-vision/v1' ||
    vision.status !== 'success' ||
    semanticValidationEvidence(vision).passed !== true ||
    vision.slideCount !== slideCount
  )
    throw new Error('The full-deck semantic check did not pass')
  const severities = ['high', 'medium', 'low']
  const totals = severities.map((severity) => vision.summary?.bySeverity?.[severity])
  if (
    !Array.isArray(vision.issues) ||
    vision.summary?.issueCount !== vision.issues.length ||
    severities.some(
      (severity, index) =>
        totals[index] !== vision.issues.filter((issue) => issue?.severity === severity).length,
    ) ||
    totals.reduce((total, count) => total + count, 0) !== vision.issues.length
  )
    throw new Error('The full-deck vision report is missing valid severity totals')
  if ((totals[0] || totals[1]) && !['require-human-confirmation', 'stop'].includes(visualStatus))
    throw new Error('High or medium layout findings require a rendered audit with explicit review')
}

export function verifyPdfPlate(stored, page, dpi) {
  const plate = page.pdfPlate
  if (!plate && !stored) return
  if (!plate || !stored) throw new Error('Build has incomplete PDF text plate evidence')
  const { file, report, regions } = stored
  const source = page.source.frame
  if (
    stored.basis !== plate.basis ||
    report?.schemaVersion !== 'pdf-text-plate/v1' ||
    report.backend !== 'pdfium' ||
    report.page !== page.source.sourcePage ||
    report.dpi !== dpi ||
    JSON.stringify(report.textObjects) !== JSON.stringify(plate.indexes) ||
    report.outputSha256 !== file?.sha256 ||
    report.width !== source.width ||
    report.height !== source.height ||
    file?.width !== source.width ||
    file?.height !== source.height ||
    report.sources?.pdf !== plate.pdf.sha256 ||
    report.sources?.reference !== source.sha256 ||
    report.sources?.mask !== plate.mask.sha256 ||
    report.sources?.protection !== plate.protect?.sha256 ||
    report.difference?.changedOutside !== 0 ||
    !Number.isSafeInteger(report.difference.changedInside) ||
    report.difference.changedInside < 1
  )
    throw new Error('PDF text plate is not bound to the exact plan, source and masks')
  const total = report.difference.changedInside
  if (
    !Array.isArray(regions) ||
    regions.length !== plate.regions.length ||
    regions.some(
      ({ selectedPixels, changedInside, changedOutside }, i) =>
        selectedPixels !== plate.regions[i][2] * plate.regions[i][3] ||
        !Number.isSafeInteger(changedInside) ||
        changedInside < 0 ||
        changedInside > selectedPixels ||
        changedOutside !== total - changedInside,
    ) ||
    regions.reduce((sum, region) => sum + region.changedInside, 0) !== total
  )
    throw new Error('PDF text plate changes pixels outside the approved text regions')
}

export function verifyPdfPlateRetention(stored, original, finalFrame) {
  const report = stored.retention
  if (
    !finalFrame ||
    report?.schemaVersion !== 'image-raster/v1' ||
    report.action !== 'compare' ||
    report.sources?.input !== stored.file.sha256 ||
    report.sources?.with !== finalFrame.sha256 ||
    report.sources?.changedFrom !== original.sha256 ||
    report.difference?.selectedPixels !== stored.report.difference.changedInside ||
    report.difference.changedInside !== 0
  )
    throw new Error('A later repair changes pixels cleared by the approved PDF text plate')
}

function verifyBackgroundFit(stage, page, width, height) {
  const fit = stage.backgroundFit
  if (!fit && !page.pdfPlate && !page.objects.some(({ layer }) => layer)) return
  const source = stage.repairedFrame ?? page.source.frame
  if (
    fit?.schemaVersion !== 'image-raster/v1' ||
    fit.action !== 'fit' ||
    fit.sources?.input !== source.sha256 ||
    fit.inputWidth !== source.width ||
    fit.inputHeight !== source.height ||
    fit.rect?.x !== 0 ||
    fit.rect.y !== 0 ||
    fit.rect.width !== width ||
    fit.rect.height !== height ||
    !stage.background ||
    fit.outputSha256 !== stage.background.sha256 ||
    fit.width !== width ||
    fit.height !== height ||
    stage.background.width !== width ||
    stage.background.height !== height
  )
    throw new Error(`Build background fit is unbound: ${stage.pageId}`)
}

function boundCrop(report, input, output, [x, y, width, height]) {
  return (
    report?.schemaVersion === 'image-raster/v1' &&
    report.action === 'crop' &&
    report.sources?.input === input?.sha256 &&
    report.outputSha256 === output.sha256 &&
    report.width === width &&
    report.height === height &&
    output.width === width &&
    output.height === height &&
    report.rect?.x === x &&
    report.rect.y === y &&
    report.rect.width === width &&
    report.rect.height === height
  )
}

export function verifyRegisteredLayer(stored, object, source, repaired) {
  const { id, layer, rect } = object
  const report = stored?.registration
  const fit = report?.registration
  const transform = fit?.transform
  const pixels = fit?.evidence
  const areaScale = transform?.a * transform?.a + transform?.b * transform?.b
  const reveal = stored?.reveal?.report
  const decontamination = stored?.decontamination
  const foreground = object.item.asset ?? decontamination?.file
  const area = rect[2] * rect[3]
  if (
    stored?.objectId !== id ||
    stored.basis !== layer.basis ||
    report?.schemaVersion !== 'image-raster/v1' ||
    report.action !== 'register-layer' ||
    fit?.outcome !== 'registered' ||
    fit.reason !== null ||
    fit.anchorCount !== (layer.anchors?.length ?? 0) ||
    !transform ||
    ![transform.a, transform.b, transform.tx, transform.ty, transform.maxAnchorError].every(
      Number.isFinite,
    ) ||
    transform.maxAnchorError < 0 ||
    transform.maxAnchorError > 0.75 ||
    transform.a <= 0 ||
    areaScale < 0.7225 ||
    areaScale > 1.3225 ||
    !pixels ||
    ![
      pixels.visiblePixels,
      pixels.occludedPixels,
      pixels.softEdgePixels,
      pixels.colorMismatchPixels,
      pixels.edgeMismatchPixels,
      pixels.unexplainedPixels,
      pixels.maxChannelResidual,
    ].every((count) => Number.isSafeInteger(count) && count >= 0) ||
    pixels.visiblePixels < 8 ||
    pixels.visiblePixels + pixels.occludedPixels > area ||
    pixels.occludedPixels > 3 * pixels.visiblePixels ||
    pixels.softEdgePixels > pixels.visiblePixels ||
    pixels.colorMismatchPixels * 50 > pixels.visiblePixels ||
    pixels.edgeMismatchPixels * 20 > pixels.softEdgePixels ||
    pixels.unexplainedPixels !== 0 ||
    pixels.maxChannelResidual > 24 ||
    !Number.isFinite(pixels.alphaWeightedMeanResidual) ||
    pixels.alphaWeightedMeanResidual < 0 ||
    pixels.alphaWeightedMeanResidual > 2 ||
    !stored.file ||
    !stored.observed ||
    !stored.exposed ||
    !foreground ||
    !boundCrop(stored.sourceCrop, source, stored.observed, rect) ||
    !repaired ||
    !boundCrop(stored.backgroundCrop, repaired, stored.exposed, rect) ||
    report.outputSha256 !== stored.file.sha256 ||
    report.width !== rect[2] ||
    report.height !== rect[3] ||
    stored.file.width !== rect[2] ||
    stored.file.height !== rect[3] ||
    report.sources?.input !== stored.observed.sha256 ||
    report.sources?.with !== foreground.sha256 ||
    report.sources?.background !== stored.exposed.sha256 ||
    report.sources?.mask !== layer.occlusion?.sha256 ||
    stored.reveal?.reference?.sha256 !== layer.reveal.sha256 ||
    stored.reveal.basis !== layer.revealBasis ||
    reveal?.schemaVersion !== 'image-raster/v1' ||
    reveal.action !== 'compare' ||
    reveal.sources?.input !== layer.reveal.sha256 ||
    reveal.sources?.with !== stored.exposed.sha256 ||
    reveal.difference?.changedInside !== 0 ||
    reveal.difference.changedOutside !== 0 ||
    reveal.difference.selectedPixels !== area ||
    Boolean(stored.occlusion) !== Boolean(layer.occlusion) ||
    Boolean(decontamination) !== Boolean(layer.alpha)
  )
    throw new Error(`Build has unbound registered layer evidence: ${id}`)
  if (
    stored.occlusion &&
    (stored.occlusion.objectId !== layer.occludedBy ||
      stored.occlusion.mask?.sha256 !== layer.occlusion.sha256 ||
      !(fit.evidence.occludedPixels > 0) ||
      !(fit.evidence.occludedPixels <= stored.occlusion.selectedPixels))
  )
    throw new Error(`Build has unbound occlusion evidence: ${id}`)
  if (decontamination) {
    const alpha = decontamination.facts
    if (
      alpha?.schemaVersion !== 'image-raster/v1' ||
      alpha.action !== 'decontaminate' ||
      alpha.outputSha256 !== foreground.sha256 ||
      alpha.sources?.input !== stored.observed.sha256 ||
      alpha.sources?.with !== stored.exposed.sha256 ||
      alpha.sources?.alpha !== layer.alpha.sha256 ||
      alpha.decontamination?.inconsistentPixels !== 0
    )
      throw new Error(`Build has unbound decontamination evidence: ${id}`)
  }
}

export function verifyBuildAssets(root, build, { pages, manifest }) {
  const candidate = checkedAsset(root, build.candidate, limits.runInputBytes * 2)
  const visionPath = join(dirname(build.candidate.path), 'vision.json')
  const vision = build.reports.filter((entry) => entry.path === visionPath)
  if (vision.length !== 1) throw new Error('Build is missing its exact full-deck vision report')
  for (const entry of build.reports) {
    const { bytes } = checkedAsset(root, entry, limits.jsonBytes)
    if (entry === vision[0])
      verifyVisionReport(
        JSON.parse(bytes.toString('utf8')),
        build.pages.length,
        build.visual.status,
      )
  }
  if (build.stages.length !== pages.length) throw new Error('Build has incomplete page stages')
  const width = Math.ceil((manifest.canvas.widthPt * manifest.dpi) / 72)
  const height = Math.ceil((manifest.canvas.heightPt * manifest.dpi) / 72)
  for (const [i, stage] of build.stages.entries()) {
    const page = pages[i]
    if (stage.pageId !== page.source.pageId) throw new Error('Build page stage order changed')
    verifyBackgroundFit(stage, page, width, height)
    verifyPdfPlate(stage.pdfPlate, page, manifest.dpi)
    if (page.pdfPlate)
      verifyPdfPlateRetention(stage.pdfPlate, page.source.frame, stage.repairedFrame)
    const planned = page.objects.filter((object) => object.layer)
    const registered = stage.registeredLayers ?? []
    if (!Array.isArray(registered) || planned.length !== registered.length)
      throw new Error('Build has incomplete registered layer evidence')
    planned.forEach((object, index) =>
      verifyRegisteredLayer(registered[index], object, page.source.frame, stage.repairedFrame),
    )
    for (const entry of [
      stage.background,
      stage.repairedFrame,
      stage.pdfPlate?.file,
      ...registered.flatMap((layer) => [
        layer.file,
        layer.observed,
        layer.exposed,
        layer.reveal.reference,
        layer.occlusion?.mask,
        layer.decontamination?.file,
      ]),
      ...stage.pictures,
    ]) {
      if (entry) checkedAsset(root, entry)
    }
  }
  if (build.stages.some(({ backgroundFit }) => backgroundFit))
    verifyCandidateBackgrounds(candidate.bytes, build.stages)
  verifyCandidateCharts(candidate.bytes, pages)
  for (const comparison of build.comparisons) {
    checkedAsset(root, comparison.source)
    checkedAsset(root, comparison.candidate)
  }
  if (build.alignmentDraft) checkedAsset(root, build.alignmentDraft, limits.jsonBytes)
  if (build.visual.status !== 'authorization-unavailable') {
    const { path, bytes } = checkedAsset(root, build.visual.manifest, limits.jsonBytes)
    const manifest = JSON.parse(bytes.toString('utf8'))
    const binding = captureVisualBinding(path, candidate.path)
    if (
      manifest.decision.action !== build.visual.status ||
      binding.slideCount !== build.pages.length ||
      JSON.stringify(binding) !== JSON.stringify(build.visual.binding)
    )
      throw new Error('Canonical renderer evidence changed')
  }
  return candidate
}
