#!/usr/bin/env node
import { parseArgs } from 'node:util'
import { materializePdfMasks } from '../../lib/reconstruction/pdf-mask.mjs'

try {
  const { values } = parseArgs({
    options: {
      'run-dir': { type: 'string' },
      plan: { type: 'string' },
      output: { type: 'string' },
    },
  })
  if (!values['run-dir'] || !values.plan || !values.output)
    throw new Error(
      'Usage: pdf-mask.mjs --run-dir <directory> --plan <draft.json> --output <new.json>',
    )
  const report = materializePdfMasks({
    runDir: values['run-dir'],
    planPath: values.plan,
    output: values.output,
  })
  process.stdout.write(`${JSON.stringify(report)}\n`)
} catch (error) {
  process.stderr.write(`${error.message}\n`)
  process.exitCode = 1
}
