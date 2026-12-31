#!/usr/bin/env node
import { parseArgs } from 'node:util'
import { buildReconstruction } from '../../lib/reconstruction/build.mjs'

try {
  const { values } = parseArgs({
    options: {
      plan: { type: 'string' },
      'run-dir': { type: 'string' },
      'xdoc-bin': { type: 'string' },
      resume: { type: 'string' },
    },
  })
  if (!values.plan || !values['run-dir'])
    throw new Error(
      'Usage: build.mjs --plan <reviewed-plan.json> --run-dir <directory> [--resume <build.json>] [--xdoc-bin <path>]',
    )
  const result = buildReconstruction({
    planPath: values.plan,
    runDir: values['run-dir'],
    executable: values['xdoc-bin'],
    resume: values.resume,
  })
  const status = result.report.visual.status
  process.stdout.write(`${JSON.stringify({ status, report: result.reportPath })}\n`)
  if (status === 'stop') process.exitCode = 1
} catch (error) {
  process.stderr.write(`${error.message}\n`)
  process.exitCode = 1
}
