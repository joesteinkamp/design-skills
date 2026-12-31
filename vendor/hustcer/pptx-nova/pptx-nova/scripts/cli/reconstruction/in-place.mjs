#!/usr/bin/env node
import {
  prepareInPlace,
  buildInPlace,
  finalizeInPlace,
} from '../../lib/reconstruction/in-place.mjs'

const verbs = {
  prepare: {
    run: prepareInPlace,
    required: { '--source': 'sourcePath', '--slide': 'slide', '--shape-id': 'shapeId' },
  },
  build: { run: buildInPlace, required: { '--plan': 'planPath' } },
  finalize: {
    run: finalizeInPlace,
    required: {
      '--plan': 'planPath',
      '--build': 'buildPath',
      '--review': 'reviewPath',
      '--output': 'output',
    },
  },
}
const usage = `Usage:
  node in-place.mjs prepare --source <deck.pptx> --slide <1-based> --shape-id <id> --run-dir <new-dir>
  node in-place.mjs build --plan <reviewed-plan.json> --run-dir <dir>
  node in-place.mjs finalize --plan <reviewed-plan.json> --build <report> --review <review> --output <new.pptx> --run-dir <dir>
  Each action accepts --xdoc-bin <path>; reports are JSON on stdout.
`

try {
  const [action, ...argv] = process.argv.slice(2)
  if (action === '--help' || !action) {
    process.stdout.write(usage)
    process.exit(0)
  }
  const command = Object.hasOwn(verbs, action) && verbs[action]
  if (!command) throw new Error(usage)
  const required = { ...command.required, '--run-dir': 'runDir' }
  const allowed = { ...required, '--xdoc-bin': 'executable' }
  const options = {}
  for (let index = 0; index < argv.length; index += 2) {
    const flag = argv[index]
    const value = argv[index + 1]
    if (!Object.hasOwn(allowed, flag) || !value || value.startsWith('--') || options[allowed[flag]])
      throw new Error(`Invalid or repeated argument: ${flag}\n${usage}`)
    options[allowed[flag]] = value
  }
  for (const [flag, key] of Object.entries(required)) {
    if (!options[key]) throw new Error(`Missing ${flag}\n${usage}`)
  }
  for (const key of ['slide', 'shapeId']) {
    if (!(key in options)) continue
    if (!/^[1-9]\d*$/.test(options[key]) || Number(options[key]) > 0xffffffff)
      throw new Error(`Invalid ${key}`)
    options[key] = Number(options[key])
  }
  process.stdout.write(JSON.stringify(command.run(options)) + '\n')
} catch (error) {
  process.stderr.write(`[error] ${error.message}\n`)
  process.exitCode = 1
}
