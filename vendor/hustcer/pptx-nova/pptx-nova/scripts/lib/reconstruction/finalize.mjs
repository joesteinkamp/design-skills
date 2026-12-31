import {
  existsSync,
  linkSync,
  mkdtempSync,
  realpathSync,
  rmdirSync,
  unlinkSync,
  writeFileSync,
} from 'node:fs'
import { basename, dirname, join, resolve } from 'node:path'
import { captureVisualBinding } from '../review/canonical-visual-evidence.mjs'
import { auditCandidate, bindInputs } from './build.mjs'
import { readBoundBuild, verifyBuildAssets, visualReviewScope } from './build-evidence.mjs'
import { verifyOfficeEvidence } from './office-evidence.mjs'
import {
  checkedAsset,
  digest,
  limits,
  openXdoc,
  readBounded,
  requireRecord,
  writeJson,
} from './io.mjs'
import { xmlText } from './plan.mjs'

const same = (left, right) => JSON.stringify(left) === JSON.stringify(right)
const reportBytes = limits.jsonBytes

export function reviewedVisualLimitations(scope, resolutions = []) {
  const unresolved = new Set(scope.map(({ id }) => id))
  if (!Array.isArray(resolutions) || resolutions.length !== unresolved.size)
    throw new Error('Every pending finding needs a matching candidate review')
  const limitations = []
  for (const resolution of resolutions) {
    requireRecord(resolution, ['id', 'status', 'basis'], 'candidate visual finding review')
    if (
      !unresolved.delete(resolution.id) ||
      !['verified', 'accepted-limitation'].includes(resolution.status)
    )
      throw new Error(`Candidate visual finding remains unresolved: ${resolution.id}`)
    xmlText(resolution.basis, 'candidate visual finding evidence')
    if (resolution.status === 'accepted-limitation') limitations.push(`visual:${resolution.id}`)
  }
  return limitations
}

function acceptReview(review, build, buildSha256, visualScope) {
  requireRecord(
    review,
    [
      'schemaVersion',
      'buildSha256',
      'candidateSha256',
      'visualManifestSha256',
      'pages',
      'acceptedLimitations',
      'candidateChecksResolution',
      'officeEvidence',
    ],
    'reconstruction review',
  )
  if (
    review.schemaVersion !== 'reconstruction-review/v1' ||
    review.buildSha256 !== buildSha256 ||
    review.candidateSha256 !== build.candidate.sha256 ||
    review.visualManifestSha256 !== (build.visual.manifest?.sha256 ?? null) ||
    !Array.isArray(review.pages) ||
    review.pages.length !== build.pages.length
  )
    throw new Error('Review does not match the exact build, deck, and visual evidence')
  const limitations = reviewedVisualLimitations(visualScope, review.candidateChecksResolution)
  if (build.watermarkPages?.length) limitations.push('write:demo-watermark')
  if (build.visual.status === 'authorization-unavailable')
    limitations.push('visual:authorization-unavailable')
  for (const [i, page] of build.pages.entries()) {
    const item = requireRecord(
      review.pages[i],
      ['pageId', 'reviewedPngSha256', 'status', 'notes', 'objects'],
      'reviewed page',
    )
    const comparison = build.comparisons[i]
    if (
      item.pageId !== page.pageId ||
      item.reviewedPngSha256 !== (comparison?.candidate.sha256 ?? null) ||
      !Array.isArray(item.objects) ||
      item.objects.length !== page.objects.length ||
      !['pass', 'limited'].includes(item.status)
    )
      throw new Error(`Page review incomplete: ${page.pageId}`)
    xmlText(item.notes, 'page review notes')
    limitations.push(...page.limitations.map((reason) => `${page.pageId}:${reason}`))
    if (comparison?.status !== 'compared' || item.status === 'limited') {
      if (item.status !== 'limited')
        throw new Error(`Page without pixel evidence must be reviewed as limited: ${page.pageId}`)
      limitations.push(`${page.pageId}:limited-review`)
    }
    for (const [j, object] of page.objects.entries()) {
      const result = requireRecord(
        item.objects[j],
        ['objectId', 'status', 'notes'],
        'reviewed object',
      )
      if (result.objectId !== object.objectId || result.status !== 'pass')
        throw new Error(
          `Native ${object.critical ? 'critical ' : ''}object requires a verified review: ${object.objectId}`,
        )
      xmlText(result.notes, 'object review notes')
    }
  }
  const expected = [...new Set(limitations)].sort()
  const accepted = review.acceptedLimitations
  if (!Array.isArray(accepted) || !same([...accepted].sort(), expected))
    throw new Error(`Review must explicitly accept each limitation: ${expected.join('; ')}`)
  return { status: expected.length ? 'partial' : 'complete', limitations: expected }
}

function freshVisualMatches(before, after) {
  if (before.status !== after.status) return false
  if (before.status === 'authorization-unavailable') return true
  const checks = (visual) =>
    visual.binding.artifacts
      .filter((artifact) => artifact.mimeType === 'image/png')
      .map((artifact) => [artifact.slide, artifact.sha256])
      .sort(([a], [b]) => a - b)
  return same(checks(before), checks(after))
}

function publishNewFile(output, bytes, verify) {
  const folder = mkdtempSync(join(dirname(output), '.xdoc-reconstruction-'))
  const stage = join(folder, 'deck.pptx')
  try {
    writeFileSync(stage, bytes, { mode: 0o600, flag: 'wx' })
    verify()
    linkSync(stage, output)
  } finally {
    if (existsSync(stage)) unlinkSync(stage)
    rmdirSync(folder)
  }
}

export function finalizeReconstruction({
  runDir,
  planPath,
  buildPath,
  reviewPath,
  outputPath,
  executable,
}) {
  const root = realpathSync(resolve(runDir))
  const target = resolve(outputPath)
  const output = join(realpathSync(dirname(target)), basename(target))
  if (!output.toLowerCase().endsWith('.pptx') || existsSync(output))
    throw new Error('Output must be a fresh PPTX path')
  const xdocName = executable ?? 'xdoc'
  const xdoc = openXdoc(xdocName)
  const bound = bindInputs(root, resolve(planPath), xdoc)
  const build = readBoundBuild(root, buildPath)
  if (!same(bound.inputs, build.value.inputs)) throw new Error('Build dependencies changed')
  const reviewBytes = readBounded(resolve(reviewPath), reportBytes)
  const reviewSha256 = digest(reviewBytes)
  const review = JSON.parse(reviewBytes.toString('utf8'))
  const visualScope = visualReviewScope(root, build.value.visual)
  const delivery = acceptReview(review, build.value, build.entry.sha256, visualScope)
  const office = verifyOfficeEvidence(root, review.officeEvidence, build.value)
  const candidate = verifyBuildAssets(root, build.value, bound)
  const dir = mkdtempSync(join(root, 'finalize-'))
  const audit = auditCandidate(root, xdoc, candidate.path, join(dir, 'visual'), bound)
  if (
    !freshVisualMatches(build.value.visual, audit) ||
    !same(visualScope, visualReviewScope(root, audit))
  )
    throw new Error(
      'Current rendering authorization or pixels changed; build and review a new candidate',
    )
  const evidencePath = join(dir, 'delivery-evidence.json')
  writeJson(evidencePath, {
    schemaVersion: 'reconstruction-delivery-evidence/v1',
    ...delivery,
    build: build.entry,
    reviewSha256,
    review,
    office,
    candidate: build.value.candidate,
    finalAudit: audit,
  })
  publishNewFile(output, candidate.bytes, () => {
    checkedAsset(root, build.entry, reportBytes)
    verifyBuildAssets(root, build.value, bound)
    verifyOfficeEvidence(root, review.officeEvidence, build.value)
    if (
      !same(bindInputs(root, resolve(planPath), openXdoc(xdocName)).inputs, bound.inputs) ||
      digest(readBounded(resolve(reviewPath), reportBytes)) !== reviewSha256
    )
      throw new Error('A delivery dependency changed before publication')
    if (audit.manifest) {
      const { path } = checkedAsset(root, audit.manifest)
      if (!same(captureVisualBinding(path, candidate.path), audit.binding))
        throw new Error('Final renderer evidence changed before publication')
    }
  })
  return { ...delivery, output, evidence: evidencePath, sha256: build.value.candidate.sha256 }
}
