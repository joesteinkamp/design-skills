#!/usr/bin/env node
import { parseArgs } from 'node:util'
import { finalizeReconstruction } from '../../lib/reconstruction/finalize.mjs'

try {
  const { values } = parseArgs({
    options: {
      plan: { type: 'string' },
      build: { type: 'string' },
      review: { type: 'string' },
      output: { type: 'string' },
      'run-dir': { type: 'string' },
      'xdoc-bin': { type: 'string' },
    },
  })
  if (!values.plan || !values.build || !values.review || !values.output || !values['run-dir'])
    throw new Error(
      'Usage: finalize.mjs --run-dir <directory> --plan <plan.json> --build <build.json> --review <review.json> --output <new.pptx> [--xdoc-bin <path>]',
    )
  const result = finalizeReconstruction({
    runDir: values['run-dir'],
    planPath: values.plan,
    buildPath: values.build,
    reviewPath: values.review,
    outputPath: values.output,
    executable: values['xdoc-bin'],
  })
  process.stdout.write(`${JSON.stringify(result)}\n`)
} catch (error) {
  process.stderr.write(`${error.message}\n`)
  process.exitCode = 1
}
