#!/usr/bin/env node
import { parseArgs } from 'node:util'
import { prepareReconstruction } from '../../lib/reconstruction/prepare.mjs'

try {
  const { values } = parseArgs({
    options: {
      spec: { type: 'string' },
      'run-dir': { type: 'string' },
      'xdoc-bin': { type: 'string' },
      resume: { type: 'boolean' },
    },
  })
  if (!values.spec || !values['run-dir'])
    throw new Error(
      'Usage: prepare.mjs --spec <request.json> --run-dir <directory> [--xdoc-bin <path>] [--resume]',
    )
  const result = prepareReconstruction({
    spec: values.spec,
    runDir: values['run-dir'],
    executable: values['xdoc-bin'],
    resume: values.resume,
  })
  process.stdout.write(
    `${JSON.stringify({ status: 'prepared', pageCount: result.pages.length })}\n`,
  )
} catch (error) {
  process.stderr.write(`${error.message}\n`)
  process.exitCode = 1
}
