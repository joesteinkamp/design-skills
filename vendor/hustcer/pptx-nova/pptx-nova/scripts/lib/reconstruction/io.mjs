import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import {
  accessSync,
  constants,
  closeSync,
  fstatSync,
  openSync,
  readSync,
  realpathSync,
  writeFileSync,
} from 'node:fs'
import { delimiter, isAbsolute, relative, resolve, sep } from 'node:path'

export const limits = Object.freeze({
  sourceBytes: 16 * 1024 * 1024,
  runInputBytes: 32 * 1024 * 1024,
  pages: 16,
  pixels: 34_000_000,
  framePixels: 64_000_000,
  workingPixels: 4_000_000_000,
  outputBytes: 128 * 1024 * 1024,
  imageEdge: 8192,
  jsonBytes: 16 * 1024 * 1024,
  timeoutMs: 60_000,
})

export function digest(bytes) {
  return createHash('sha256').update(bytes).digest('hex')
}

export function readBounded(path, limit = limits.sourceBytes) {
  const fd = openSync(path, constants.O_RDONLY | constants.O_NONBLOCK)
  try {
    const before = fstatSync(fd, { bigint: true })
    if (!before.isFile() || before.size < 1n || before.size > BigInt(limit))
      throw new Error(`Expected a regular file of at most ${limit} bytes: ${path}`)
    const bytes = Buffer.alloc(Number(before.size))
    let offset = 0
    while (offset < bytes.length) {
      const count = readSync(fd, bytes, offset, bytes.length - offset, offset)
      if (count === 0) throw new Error(`Input shrank while reading: ${path}`)
      offset += count
    }
    const after = fstatSync(fd, { bigint: true })
    if (
      before.size !== after.size ||
      before.mtimeNs !== after.mtimeNs ||
      before.ctimeNs !== after.ctimeNs
    )
      throw new Error(`Input changed while reading: ${path}`)
    return bytes
  } finally {
    closeSync(fd)
  }
}

export function jsonFile(path) {
  return JSON.parse(readBounded(path, limits.jsonBytes).toString('utf8'))
}

export function writeJson(path, value) {
  writeFileSync(path, `${JSON.stringify(value, null, 2)}\n`, { flag: 'wx', mode: 0o600 })
}

export function requireRecord(value, allowed, subject) {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new Error(`Invalid ${subject}`)
  for (const key of Object.keys(value))
    if (!allowed.includes(key)) throw new Error(`Unknown ${subject} field: ${key}`)
  return value
}

export function resolveExecutable(name) {
  const candidates = name.includes(sep)
    ? [resolve(name)]
    : (process.env.PATH ?? '')
        .split(delimiter)
        .filter(Boolean)
        .map((dir) => resolve(dir, name))
  for (const candidate of candidates) {
    try {
      const path = realpathSync(candidate)
      accessSync(path, constants.X_OK)
      return path
    } catch {
      /* Try the next PATH entry. */
    }
  }
  throw new Error('xdoc executable is unavailable')
}

export function openXdoc(name) {
  const path = resolveExecutable(name)
  const identity = { sha256: digest(readBounded(path, 128 * 1024 * 1024)) }
  const run = (args, extra = {}) =>
    execFileSync(path, args, {
      encoding: 'utf8',
      timeout: limits.timeoutMs,
      maxBuffer: 64 * 1024 * 1024,
      stdio: ['ignore', 'pipe', 'pipe'],
      ...extra,
    })
  identity.version = run(['--version']).trim()
  const commandOptions = new Map()
  return {
    identity,
    run,
    json: (args) => JSON.parse(run(args)),
    commandOptions(command, action) {
      const id = `${command}.${action}`
      if (!commandOptions.has(id)) {
        const schema = JSON.parse(run(['schema', '--command', id, '--minimal']))
        commandOptions.set(id, schema.commands?.[command]?.subcommands?.[action]?.options ?? [])
      }
      return commandOptions.get(id)
    },
  }
}

export function checkedAsset(root, entry, limit = limits.sourceBytes) {
  if (!entry || typeof entry.path !== 'string' || isAbsolute(entry.path))
    throw new Error('Expected a run-relative asset path')
  const path = resolve(root, entry.path)
  const inside = relative(root, path)
  if (
    !inside ||
    isAbsolute(inside) ||
    inside === '..' ||
    inside.startsWith(`..${sep}`) ||
    realpathSync(path) !== path
  )
    throw new Error(`Asset is not an ordinary run-owned path: ${entry.path}`)
  const bytes = readBounded(path, limit)
  if (digest(bytes) !== entry.sha256) throw new Error(`Asset hash changed: ${entry.path}`)
  return { path, bytes }
}

export function pngSize(bytes) {
  if (
    bytes.length < 33 ||
    !bytes.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])) ||
    bytes.toString('ascii', 12, 16) !== 'IHDR'
  )
    throw new Error('Expected an xdoc normalized PNG')
  const width = bytes.readUInt32BE(16)
  const height = bytes.readUInt32BE(20)
  if (
    width < 1 ||
    height < 1 ||
    width > limits.imageEdge ||
    height > limits.imageEdge ||
    width * height > limits.framePixels
  )
    throw new Error('PNG exceeds the normalized frame budget')
  return { width, height }
}

export function assetEntry(root, path, { image = false, limit = limits.sourceBytes } = {}) {
  const bytes = readBounded(path, limit)
  return { path: relative(root, path), sha256: digest(bytes), ...(image ? pngSize(bytes) : {}) }
}

export function checkRect(rect, page, subject) {
  if (
    !Array.isArray(rect) ||
    rect.length !== 4 ||
    !rect.every((value) => Number.isSafeInteger(value) && value >= 0) ||
    rect[2] < 1 ||
    rect[3] < 1 ||
    rect[0] + rect[2] > page.width ||
    rect[1] + rect[3] > page.height
  )
    throw new Error(`Invalid ${subject} rectangle`)
  return rect
}
