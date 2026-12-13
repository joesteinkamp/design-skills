#!/usr/bin/env node
/*
SOURCE(1)                            print kit                            SOURCE(1)

NAME
    source.mjs - find public-domain pictures in open-access collections, download
    them at full size, and record where each came from and under which licence

SYNOPSIS
    node source.mjs providers
    node source.mjs search <provider> "<query>" [--limit 24] [--offset 0] [--min 2000] [--json]
    node source.mjs thumbs <provider> "<query>" --out <dir> [--limit 24] [--offset 0] [--min 2000]
                                                [--cols 6] [--tile 400]
    node source.mjs get    <provider> <id> --out <dir> [--max 6000] [--allow-cc-by] [--json]
    node source.mjs pages  ia <identifier> --out <dir> [--from n] [--to m] [--plates]
                                                [--cols 10] [--tile 240]
    node source.mjs sheet  <dir> [--out <file>] [--cols 6] [--tile 400]

COMMANDS
    providers   List the providers and whether each answered a ping.
    search      One line per hit:  id · title · maker · date · WxH · licence · object URL
                WxH is the largest image the provider says it has, or ? when it does not say.
                --min keeps hits whose long side is at least that many px (unknown sizes stay).
                --offset skips that many results; --json prints the hits as JSON.
    thumbs      Runs the same search, saves a small picture of each hit in <dir>/thumbs/ and
                writes <dir>/thumbs.jpg, a contact sheet with the id under each tile. Choose
                by eye from the sheet, then `get` the ids you want.
    get         Downloads the largest image the provider allows (long side capped at --max)
                to <dir>/<provider>-<id>.<ext> and adds or updates its record in
                <dir>/sources.json. Refuses anything that is not public domain or CC0.
                --allow-cc-by also takes CC BY (never SA, NC or ND) and writes the
                attribution into the record's `credit`.
    pages       A contact sheet of a scanned book's leaves (Internet Archive), each labelled
                with its leaf number, to find plates by eye. --plates keeps only leaves that
                look like colour plates. Fetch a leaf with `get ia <identifier>:<leaf>`.
    sheet       A contact sheet of every image in a folder, file name under each tile
                (default <dir>/contact.jpg).

PROVIDERS AND THEIR QUERIES
    met      The Metropolitan Museum of Art. Free text, plus the API's own filters written as
             name=value words: "Redouté artistOrCulture=true departmentId=9". The search
             cannot filter on public domain, so each hit's object record is read and only
             isPublicDomain works are kept; --offset counts raw results. id: object ID, or
             <objectID>:<n> for the n-th additional image.
    aic      Art Institute of Chicago. Free text; public-domain works only. Its image server
             only serves a fixed list of sizes, 3000 px on the short side at most.
    cma      Cleveland Museum of Art. Free text; CC0 works only. The full-size file is a
             TIFF, converted to JPEG here (needs python3 with Pillow; without it the 3400 px
             print JPEG is taken).
    commons  Wikimedia Commons. CirrusSearch text, including incategory:"Name" words;
             category:<Name> lists a category's files in natural order, and
             categories:<words> finds category names. id: the page id (or a File: title).
             Without contact details in the User-Agent Wikimedia allows 10 API calls a
             minute, so calls are spaced 6.5 s apart.
    nasa     NASA Image and Video Library. Free text. Public domain only when the record's
             center is a NASA center and nothing in it carries a copyright notice or
             credits a partner alone.
    loc      Library of Congress prints and photographs. Free text. Accepted only when the
             item's rights field says "No known restrictions on publication" or "public
             domain"; recorded as "No known restrictions (LOC)" or "Public domain".
    ia       Internet Archive, Biodiversity Heritage Library scans. `search` returns books;
             `pages` shows their leaves; `get ia <identifier>:<leaf>` downloads one leaf.
             Accepted when published before 1929 or marked public domain / NOT_IN_COPYRIGHT.
    rijks    Rijksmuseum. Words search titles; creator:, type:, technique:, material:,
             description:, date:, about: and number: narrow it ("creator:Ruysch type:painting").
             Public-domain and CC0 images only, 20 megapixels at most.

FILES
    <dir>/sources.json   An array of records: { file, provider, id, title, maker, date,
                         institution, objectUrl, imageUrl, licence, licenceUrl, credit, width,
                         height, sha256, retrieved, rights }. `licence` is "Public domain",
                         "CC0", "No known restrictions (LOC)" or the exact CC name. `rights`
                         is the source's own rights statement, as found. `processing` is
                         added when the file was converted or downscaled here.

ENVIRONMENT
    SOURCE_CACHE   A folder. When set, JSON answers are cached there and reused.

NOTES
    One file, Node 18 or newer, no npm packages. Every request carries a generic
    User-Agent and nothing else about the caller. At most three requests a second;
    429 and 503 answers are retried with a growing wait. Contact sheets, TIFF conversion
    and downscaling call `python3 -I` with Pillow.

    import { providers, search, get } from './source.mjs'
    const hits = await search('commons', 'category:Hortus Eystettensis', { limit: 12 })
    const record = await get('commons', hits[0].id, { out: 'raw' })
*/

import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream, existsSync, realpathSync } from 'node:fs';
import { mkdir, open, readFile, readdir, rename, unlink, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { pathToFileURL } from 'node:url';

const UA = 'print-kit/1.0 (open-access image search)';
const GAP_MS = 350; // three requests a second at most, all hosts together
// Slower hosts: the Art Institute allows 60 API calls a minute, and Wikimedia allows a client that sends no
// contact details 10 a minute. The Library of Congress blocks bursts.
const HOST_GAP_MS = {
  'api.artic.edu': 1100,
  'www.artic.edu': 600,
  'commons.wikimedia.org': 6500,
  'upload.wikimedia.org': 500,
  'thumb.wikimedia.org': 500,
  'www.loc.gov': 1600,
  'tile.loc.gov': 600,
};
const RETRY_STATUS = new Set([429, 500, 502, 503, 504]);
const PD_MARK = 'https://creativecommons.org/publicdomain/mark/1.0/';
const CC0_DEED = 'https://creativecommons.org/publicdomain/zero/1.0/';
const FREE_LICENCES = new Set(['Public domain', 'CC0', 'No known restrictions (LOC)']);
const IA_PUBLIC_DOMAIN_BEFORE = 1929;

class SourceError extends Error {}

// ---------------------------------------------------------------- small helpers

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const note = (text) => process.stderr.write(`${text}\n`);
const list = (value) => (value == null ? [] : Array.isArray(value) ? value : [value]);
const first = (value) => list(value)[0];
const hostOf = (url) => new URL(url).host;
const clip = (text, length) => (text.length > length ? `${text.slice(0, length - 1).trimEnd()}…` : text);
const safeName = (id) => String(id).replace(/[^A-Za-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '');
const withoutQuery = (url) => (url ? url.split('?')[0] : url);
const natural = new Intl.Collator('en', { numeric: true, sensitivity: 'base' });

function plain(html) {
  const entities = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' };
  return String(html ?? '')
    .replace(/<[^>]*>/g, ' ')
    .replace(/&#(\d+);/g, (_, code) => String.fromCodePoint(Number(code)))
    .replace(/&([a-z]+);/gi, (whole, name) => entities[name.toLowerCase()] ?? whole)
    .replace(/\s+/g, ' ')
    .trim();
}

function wholeNumber(value, name, fallback) {
  if (value === undefined) return fallback;
  const number = Number(value);
  if (!Number.isInteger(number) || number < 0) throw new SourceError(`--${name} takes a whole number, got "${value}"`);
  return number;
}

// ---------------------------------------------------------------- HTTP

let lastRequestAt = 0;
let turn = Promise.resolve();
const lastByHost = new Map();

/** Resolves when the next request to this host may start. Requests go out one at a time. */
function throttle(url) {
  const host = hostOf(url);
  const mine = turn.then(async () => {
    const now = Date.now();
    const hostReady = (lastByHost.get(host) ?? 0) + (HOST_GAP_MS[host] ?? 0);
    const wait = Math.max(lastRequestAt + GAP_MS, hostReady) - now;
    if (wait > 0) await sleep(wait);
    lastRequestAt = Date.now();
    lastByHost.set(host, lastRequestAt);
  });
  turn = mine;
  return mine;
}

function backoff(response, attempt) {
  const asked = Number(response?.headers.get('retry-after'));
  if (Number.isFinite(asked) && asked > 0) return Math.min(asked, 120) * 1000;
  return Math.min(2 ** attempt * 1500, 60000) + Math.random() * 500;
}

/** A GET with the generic User-Agent, the rate limit, and retries on 429/5xx and network errors. */
async function request(url, { headers = {}, timeout = 60000, tries = 5 } = {}) {
  for (let attempt = 1; ; attempt += 1) {
    await throttle(url);
    let response;
    let failure;
    try {
      response = await fetch(url, {
        headers: { 'User-Agent': UA, ...headers },
        redirect: 'follow',
        signal: AbortSignal.timeout(timeout),
      });
    } catch (error) {
      failure = error.cause?.code ?? error.name;
    }
    if (response && !RETRY_STATUS.has(response.status)) return response;
    if (attempt >= tries) {
      if (response) return response;
      throw new SourceError(`could not reach ${hostOf(url)} (${failure})`);
    }
    const wait = backoff(response, attempt);
    note(`  ${hostOf(url)}: ${response ? response.status : failure}, trying again in ${Math.ceil(wait / 1000)} s`);
    await response?.body?.cancel().catch(() => {});
    await sleep(wait);
  }
}

function cacheFile(url) {
  const dir = process.env.SOURCE_CACHE;
  return dir ? path.join(dir, `${createHash('sha1').update(url).digest('hex')}.json`) : null;
}

/** GET and parse JSON. Throws a SourceError that names the host on any other answer. */
async function fetchJson(url, { headers = {}, accept = 'application/json', missing } = {}) {
  const cached = cacheFile(url);
  if (cached && existsSync(cached)) return JSON.parse(await readFile(cached, 'utf8'));
  const response = await request(url, { headers: { Accept: accept, ...headers } });
  const text = await response.text();
  if (response.status === 404 && missing !== undefined) return missing;
  if (!response.ok) throw new SourceError(`${hostOf(url)} answered ${response.status}: ${clip(plain(text), 160)}`);
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    throw new SourceError(`${hostOf(url)} did not answer with JSON: ${clip(plain(text), 160)}`);
  }
  if (cached) {
    await mkdir(path.dirname(cached), { recursive: true });
    await writeFile(cached, text);
  }
  return json;
}

/** Streams a URL to a file. Returns the response's content type. */
async function downloadTo(url, file, headers = {}) {
  const response = await request(url, { headers, timeout: 20 * 60 * 1000 });
  if (!response.ok) {
    const text = await response.text().catch(() => '');
    throw new SourceError(`${hostOf(url)} answered ${response.status} for the image: ${clip(plain(text), 120)}`);
  }
  await pipeline(Readable.fromWeb(response.body), createWriteStream(file));
  return response.headers.get('content-type') ?? '';
}

async function sha256(file) {
  const hash = createHash('sha256');
  await pipeline(createReadStream(file), hash);
  return hash.digest('hex');
}

// ---------------------------------------------------------------- image headers

async function readAt(handle, position, length) {
  const buffer = Buffer.alloc(length);
  const { bytesRead } = await handle.read(buffer, 0, length, position);
  return buffer.subarray(0, bytesRead);
}

async function jpegSize(handle) {
  const frameMarkers = (marker) => marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker);
  let position = 2;
  for (let guard = 0; guard < 2000; guard += 1) {
    const head = await readAt(handle, position, 9);
    if (head.length < 9 || head[0] !== 0xff) break;
    if (head[1] === 0xff) position += 1;
    else if (frameMarkers(head[1])) return { width: head.readUInt16BE(7), height: head.readUInt16BE(5) };
    else if (head[1] === 0xda) break;
    else if ((head[1] >= 0xd0 && head[1] <= 0xd9) || head[1] === 0x01) position += 2;
    else position += 2 + head.readUInt16BE(2);
  }
  return { width: 0, height: 0 };
}

async function tiffSize(handle, head) {
  const little = head[0] === 0x49;
  const u16 = (buffer, at) => (little ? buffer.readUInt16LE(at) : buffer.readUInt16BE(at));
  const u32 = (buffer, at) => (little ? buffer.readUInt32LE(at) : buffer.readUInt32BE(at));
  const size = { width: 0, height: 0 };
  if (u16(head, 2) !== 42) return size; // BigTIFF: leave the size unknown
  const directory = u32(head, 4);
  const count = u16(await readAt(handle, directory, 2), 0);
  const entries = await readAt(handle, directory + 2, count * 12);
  for (let at = 0; at + 12 <= entries.length; at += 12) {
    const tag = u16(entries, at);
    const value = u16(entries, at + 2) === 3 ? u16(entries, at + 8) : u32(entries, at + 8);
    if (tag === 256) size.width = value;
    if (tag === 257) size.height = value;
  }
  return size;
}

function webpSize(head) {
  const kind = head.toString('latin1', 12, 16);
  if (kind === 'VP8X') return { width: 1 + head.readUIntLE(24, 3), height: 1 + head.readUIntLE(27, 3) };
  if (kind === 'VP8 ') return { width: head.readUInt16LE(26) & 0x3fff, height: head.readUInt16LE(28) & 0x3fff };
  if (kind === 'VP8L') {
    const bits = head.readUInt32LE(21);
    return { width: 1 + (bits & 0x3fff), height: 1 + ((bits >> 14) & 0x3fff) };
  }
  return { width: 0, height: 0 };
}

/** Format and pixel size of an image file, read from its header. format is null for anything else. */
async function imageInfo(file) {
  const handle = await open(file, 'r');
  try {
    const head = await readAt(handle, 0, 32);
    const tag = head.toString('latin1', 0, 4);
    if (head[0] === 0xff && head[1] === 0xd8) return { format: 'jpeg', ext: 'jpg', ...(await jpegSize(handle)) };
    if (tag === '\x89PNG') return { format: 'png', ext: 'png', width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
    if (tag === 'II*\0' || tag === 'MM\0*' || tag === 'II+\0' || tag === 'MM\0+') {
      return { format: 'tiff', ext: 'tif', ...(await tiffSize(handle, head)) };
    }
    if (tag.startsWith('GIF')) return { format: 'gif', ext: 'gif', width: head.readUInt16LE(6), height: head.readUInt16LE(8) };
    if (tag === 'RIFF' && head.toString('latin1', 8, 12) === 'WEBP') return { format: 'webp', ext: 'webp', ...webpSize(head) };
    if (head.toString('latin1', 4, 8) === 'jP  ') return { format: 'jp2', ext: 'jp2', width: 0, height: 0 };
    return { format: null, ext: null, width: 0, height: 0 };
  } finally {
    await handle.close();
  }
}

// ---------------------------------------------------------------- Pillow, through python3 -I

const PY_FIT = String.raw`
import sys
try:
    from PIL import Image
except Exception:
    sys.exit(3)
Image.MAX_IMAGE_PIXELS = 500_000_000
src, dst, cap = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src)
icc = im.info.get('icc_profile')
if im.mode in ('I', 'I;16', 'I;16L', 'I;16B'):
    im = im.convert('I').point(lambda v: v * (1 / 256)).convert('L')
elif im.mode in ('RGBA', 'LA', 'PA') or (im.mode == 'P' and 'transparency' in im.info):
    rgba = im.convert('RGBA')
    im = Image.new('RGB', rgba.size, (255, 255, 255))
    im.paste(rgba, mask=rgba.getchannel('A'))
elif im.mode not in ('RGB', 'L'):
    im = im.convert('RGB')
if max(im.size) > cap:
    im.thumbnail((cap, cap), Image.LANCZOS)
if dst.lower().endswith('.png'):
    im.save(dst, 'PNG', optimize=True)
else:
    extra = {'icc_profile': icc} if icc else {}
    im.save(dst, 'JPEG', quality=95, subsampling=0, optimize=True, **extra)
print(im.size[0], im.size[1])
`;

const PY_SHEET = String.raw`
import json, sys
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps
except Exception:
    sys.exit(3)
Image.MAX_IMAGE_PIXELS = 500_000_000
job = json.load(sys.stdin)
tile, cols, gap = job['tile'], job['cols'], 14
label_px = max(13, min(24, tile // 16))
try:
    font = ImageFont.load_default(size=label_px)
except TypeError:
    font = ImageFont.load_default()

def colour_share(im):
    """Share of a page covered by coloured ink: strong colour anywhere, or any hue that is not paper's."""
    small = im.copy()
    small.thumbnail((160, 160))
    w, h = small.size
    frame = Image.new('L', (w, h), 255)
    frame.paste(0, (w // 14, h // 14, w - w // 14, h - h // 14))
    bed = ImageChops.multiply(small.convert('L').point(lambda v: 255 if v < 60 else 0), frame)
    if bed.histogram()[255] > 0.4 * frame.histogram()[255]:
        return 0.0  # a raw scan with the scanner bed round it, not a page
    small = small.crop((w // 12, h // 12, w - w // 12, h - h // 12))
    hue, sat, val = small.convert('HSV').split()
    paper = sorted(sat.getdata())[len(sat.getdata()) // 2]
    strong = sat.point(lambda s: 255 if s > max(96, paper + 48) else 0)
    tinted = ImageChops.multiply(sat.point(lambda s: 255 if s > max(56, paper + 24) else 0),
                                 hue.point(lambda x: 0 if 10 <= x <= 48 else 255))
    lit = val.point(lambda v: 255 if v > 56 else 0)
    ink = ImageChops.multiply(ImageChops.lighter(strong, tinted), lit)
    return ink.histogram()[255] / float(ink.size[0] * ink.size[1])

kept = []
for entry in job['tiles']:
    try:
        im = ImageOps.exif_transpose(Image.open(entry['file']))
        if getattr(im, 'draft', None):
            im.draft('RGB', (tile * 2, tile * 2))
        im = im.convert('RGB')
    except Exception:
        im = None
    share = colour_share(im) if (im is not None and job.get('plates')) else None
    if job.get('plates') and (share is None or share < job['plates']):
        continue
    kept.append((entry, im, share))

if not kept:
    print(json.dumps({'width': 0, 'height': 0, 'kept': []}))
    sys.exit(0)
cols = max(1, min(cols, len(kept)))
rows = max(1, (len(kept) + cols - 1) // cols)
cell_h = tile + label_px + 14
sheet = Image.new('RGB', (cols * (tile + gap) + gap, rows * (cell_h + gap) + gap), (250, 248, 243))
draw = ImageDraw.Draw(sheet)

def fit_label(text):
    if draw.textlength(text, font=font) <= tile:
        return text
    keep = len(text)
    while keep > 4 and draw.textlength(text[:keep // 2] + '…' + text[-(keep - keep // 2):], font=font) > tile:
        keep -= 1
    return text[:keep // 2] + '…' + text[-(keep - keep // 2):]

for index, (entry, im, share) in enumerate(kept):
    x = gap + (index % cols) * (tile + gap)
    y = gap + (index // cols) * (cell_h + gap)
    if im is None:
        draw.rectangle([x, y, x + tile - 1, y + tile - 1], outline=(190, 60, 50))
        draw.text((x + 8, y + 8), 'unreadable', fill=(190, 60, 50), font=font)
    else:
        im.thumbnail((tile, tile), Image.LANCZOS)
        sheet.paste(im, (x + (tile - im.width) // 2, y + (tile - im.height) // 2))
    draw.text((x, y + tile + 5), fit_label(entry['label']), fill=(24, 22, 20), font=font)
sheet.save(job['out'], 'JPEG', quality=88)
print(json.dumps({'width': sheet.width, 'height': sheet.height, 'kept': [k[0]['label'] for k in kept]}))
`;

/** Runs an inline Pillow script with python3 -I. Returns stdout, or null when python3 or Pillow is missing. */
function pillow(script, args, input) {
  const run = spawnSync('python3', ['-I', '-c', script, ...args], { input, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (run.error?.code === 'ENOENT' || run.status === 3) return null;
  if (run.status !== 0) throw new SourceError(`Pillow could not process the image: ${clip((run.stderr || '').trim().split('\n').pop() ?? '', 200)}`);
  return run.stdout.trim();
}

let pillowChecked;
function hasPillow() {
  pillowChecked ??= pillow('import sys\ntry:\n    import PIL\nexcept Exception:\n    sys.exit(3)', []) !== null;
  return pillowChecked;
}

/** Writes a labelled contact sheet. tiles: [{ file, label }]. Returns { width, height, kept }. */
function contactSheet(tiles, out, { cols = 6, tile = 400, plates = 0 } = {}) {
  if (!tiles.length) throw new SourceError('nothing to put on a contact sheet');
  const result = pillow(PY_SHEET, [], JSON.stringify({ tiles, out, cols, tile, plates }));
  if (result === null) throw new SourceError('contact sheets need python3 with Pillow (python3 -m pip install Pillow)');
  return JSON.parse(result.split('\n').pop());
}

// ---------------------------------------------------------------- licences and records

function ccName(shortName) {
  const match = /^CC[ -]BY((?:-(?:SA|NC|ND))*)[ -](\d\.\d)(.*)$/i.exec(shortName.trim());
  return match ? `CC BY${match[1].toUpperCase()} ${match[2]}${match[3].trimEnd()}` : null;
}

/** Throws unless the item may be taken. With --allow-cc-by, CC BY passes and its attribution goes into credit. */
function checkLicence(item, allowCcBy) {
  const what = `${item.provider} ${item.id}`;
  if (!item.licence) throw new SourceError(`refused ${what}: ${item.refusal ?? 'the record has no rights field to read'}`);
  if (FREE_LICENCES.has(item.licence)) return;
  if (!/^CC BY \d/.test(item.licence)) {
    throw new SourceError(`refused ${what}: its licence is "${item.licence}", and only public domain, CC0 and CC BY can be taken`);
  }
  if (!allowCcBy) throw new SourceError(`refused ${what}: it is ${item.licence}, not public domain or CC0 (pass --allow-cc-by to take it with attribution)`);
  if (!item.maker || !item.licenceUrl) throw new SourceError(`refused ${what}: it is ${item.licence} but the record names no author or licence URL to credit`);
  item.credit = `${item.maker}, ${item.licence} (${item.licenceUrl}), via ${item.institution}`;
}

function toRecord(item, saved) {
  const record = {
    file: path.basename(saved.file),
    provider: item.provider,
    id: item.id,
    title: item.title ?? '',
    maker: item.maker ?? '',
    date: item.date ?? '',
    institution: item.institution ?? '',
    objectUrl: item.objectUrl ?? '',
    imageUrl: saved.imageUrl,
    licence: item.licence,
    licenceUrl: item.licenceUrl ?? '',
    credit: item.credit ?? '',
    width: saved.width,
    height: saved.height,
    sha256: saved.sha256,
    retrieved: new Date().toISOString(),
    rights: item.rights ?? '',
  };
  if (saved.processing) record.processing = saved.processing;
  return record;
}

async function saveRecord(dir, record) {
  const file = path.join(dir, 'sources.json');
  let records = [];
  if (existsSync(file)) {
    try {
      records = JSON.parse(await readFile(file, 'utf8'));
    } catch {
      throw new SourceError(`${file} is not valid JSON; fix or move it before adding to it`);
    }
    if (!Array.isArray(records)) throw new SourceError(`${file} is not an array of records`);
  }
  const same = (other) => other.file === record.file || (other.provider === record.provider && other.id === record.id);
  const at = records.findIndex(same);
  if (at === -1) records.push(record);
  else records[at] = record;
  await writeFile(`${file}.tmp`, `${JSON.stringify(records, null, 2)}\n`);
  await rename(`${file}.tmp`, file);
}

// ---------------------------------------------------------------- downloading one picture

/** Converts TIFF and JPEG 2000 to JPEG and caps the long side, when Pillow is there to do it. */
async function fitToCap(temp, info, base, max) {
  const longSide = Math.max(info.width, info.height);
  const foreign = info.format === 'tiff' || info.format === 'jp2';
  const keepAs = `${base}.${info.ext}`;
  if (!foreign && longSide <= max) {
    await rename(temp, keepAs);
    return { file: keepAs, width: info.width, height: info.height };
  }
  const target = `${base}.${info.format === 'png' ? 'png' : 'jpg'}`;
  const done = pillow(PY_FIT, [temp, `${target}.tmp`, String(max)]);
  if (done === null) {
    await rename(temp, keepAs);
    note(`  kept ${path.basename(keepAs)} as downloaded: python3 with Pillow is needed to convert or downscale it`);
    return { file: keepAs, width: info.width, height: info.height };
  }
  const [width, height] = done.split(/\s+/).map(Number);
  await rename(`${target}.tmp`, target);
  await unlink(temp);
  const steps = [];
  if (foreign) steps.push(`converted from ${info.format.toUpperCase()} to JPEG (quality 95)`);
  if (longSide > max) steps.push(`downscaled from ${longSide || 'more than ' + max} px to ${Math.max(width, height)} px on the long side`);
  return { file: target, width, height, processing: steps.join('; ') };
}

/** Tries the item's image URLs in order and saves the first that arrives as an image. */
async function fetchPicture(item, base, max) {
  const usable = hasPillow() ? item.sources : item.sources.filter((url) => !/\.(tiff?|jp2)$/i.test(withoutQuery(url)));
  let failure;
  for (const url of usable.length ? usable : item.sources) {
    const temp = `${base}.part`;
    try {
      const type = await downloadTo(url, temp, item.headers);
      const info = await imageInfo(temp);
      if (!info.format) throw new SourceError(`${hostOf(url)} sent ${type || 'something'} that is not an image`);
      const saved = await fitToCap(temp, info, base, max);
      return { ...saved, imageUrl: url, sha256: await sha256(saved.file) };
    } catch (error) {
      failure = error;
      await unlink(temp).catch(() => {});
    }
  }
  throw failure ?? new SourceError(`${item.provider} ${item.id} has no image to download`);
}

// ---------------------------------------------------------------- provider: The Met

const MET_API = 'https://collectionapi.metmuseum.org/public/collection';
const MET_FILTERS = new Set(['isHighlight', 'title', 'tags', 'departmentId', 'isOnView', 'artistOrCulture', 'medium', 'geoLocation', 'dateBegin', 'dateEnd']);

function metItem(object, imageIndex = 0) {
  const images = [object.primaryImage, ...list(object.additionalImages)].filter(Boolean);
  const item = {
    provider: 'met',
    id: imageIndex ? `${object.objectID}:${imageIndex}` : String(object.objectID),
    title: object.title || object.objectName || '',
    maker: object.artistDisplayName || object.culture || '',
    date: object.objectDate || [object.objectBeginDate, object.objectEndDate].filter(Boolean).join('–'),
    institution: 'The Metropolitan Museum of Art',
    objectUrl: object.objectURL || `https://www.metmuseum.org/art/collection/search/${object.objectID}`,
    thumbUrl: imageIndex ? images[imageIndex] : object.primaryImageSmall || object.primaryImage,
    credit: object.creditLine || '',
    images: images.length,
    sources: images[imageIndex] ? [images[imageIndex]] : [],
  };
  if (object.isPublicDomain !== true) item.refusal = 'the Met does not mark it public domain (isPublicDomain is not true)';
  else if (/©|copyright/i.test(object.rightsAndReproduction || '')) item.refusal = `its rights line reads "${object.rightsAndReproduction}"`;
  else if (!item.sources.length) item.refusal = 'the record has no open-access image';
  else Object.assign(item, { licence: 'Public domain', licenceUrl: 'https://www.metmuseum.org/policies/image-resources', rights: 'isPublicDomain: true (The Met Open Access)' });
  return item;
}

const met = {
  label: 'The Metropolitan Museum of Art',
  async ping() {
    const json = await fetchJson(`${MET_API}/v1/departments`);
    return `${json.departments.length} departments`;
  },
  // v1.1 pages with offset and limit (500 at most, offset + limit up to 10,000) and ignores isPublicDomain,
  // so every object record is read and the public-domain ones kept.
  async search(query, { limit, offset }) {
    const params = new URLSearchParams({ hasImages: 'true' });
    const words = [];
    for (const word of query.split(/\s+/)) {
      const [name, value] = word.split('=');
      if (value !== undefined && MET_FILTERS.has(name)) params.set(name, value);
      else words.push(word);
    }
    params.set('q', words.join(' '));
    const hits = [];
    const budget = Math.max(limit * 5, 100);
    let scanned = 0;
    let total = Infinity;
    while (hits.length < limit && scanned < budget && offset + scanned < Math.min(total, 10000)) {
      params.set('offset', String(offset + scanned));
      params.set('limit', String(Math.min(100, budget - scanned)));
      const page = await fetchJson(`${MET_API}/v1.1/search?${params}`);
      total = page.total ?? 0;
      const ids = page.objectIDs ?? [];
      if (!ids.length) break;
      for (const id of ids) {
        scanned += 1;
        const object = await fetchJson(`${MET_API}/v1/objects/${id}`, { missing: null });
        if (object) hits.push(metItem(object));
        if (hits.at(-1)?.refusal) hits.pop();
        if (hits.length >= limit) break;
      }
    }
    if (offset + scanned < Math.min(total, 10000)) note(`# met: read raw results ${offset}–${offset + scanned - 1} of ${total}; continue with --offset ${offset + scanned}`);
    return hits;
  },
  async get(id) {
    const [objectId, index = '0'] = String(id).split(':');
    const object = await fetchJson(`${MET_API}/v1/objects/${encodeURIComponent(objectId)}`, { missing: null });
    if (!object) throw new SourceError(`the Met has no object ${objectId}`);
    return metItem(object, Number(index));
  },
};

// ---------------------------------------------------------------- provider: Art Institute of Chicago

const AIC_API = 'https://api.artic.edu/api/v1/artworks';
const AIC_IIIF = 'https://www.artic.edu/iiif/2';
const AIC_HEADERS = { 'AIC-User-Agent': UA };
const AIC_FIELDS = 'id,title,artist_title,artist_display,date_display,image_id,is_public_domain,copyright_notice,credit_line,thumbnail';

/**
 * The image server refuses full/max and any size off its list (200, 400, 600, 843, 1200, 1686 and 3000 wide,
 * or 3000 high). "3000," fits the picture in a 3000 px box; ",3000" gives a landscape picture its full
 * 3000 px of height; "1686," beats both for very tall pictures. Sizes it would have to enlarge are refused.
 */
function aicSizes(width, height) {
  const options = [{ size: '3000,', area: width * height * Math.min(1, 3000 / Math.max(width, height)) ** 2 }];
  if (height >= 3000) options.push({ size: ',3000', area: (3000 * width / height) * 3000 });
  if (width >= 1686) options.push({ size: '1686,', area: 1686 * (1686 * height / width) });
  return options.sort((a, b) => b.area - a.area).map((option) => option.size);
}

function aicLargest(width, height) {
  if (!width || !height) return {};
  const scale = Math.max(Math.min(1, 3000 / Math.max(width, height)), height >= 3000 ? 3000 / height : 0, width >= 1686 ? 1686 / width : 0);
  return { width: Math.round(width * scale), height: Math.round(height * scale) };
}

function aicItem(work) {
  const original = work.thumbnail ?? {};
  const item = {
    provider: 'aic',
    id: String(work.id),
    title: work.title ?? '',
    maker: work.artist_title || plain(work.artist_display).split(' (')[0],
    date: work.date_display ?? '',
    ...aicLargest(original.width, original.height),
    institution: 'Art Institute of Chicago',
    objectUrl: `https://www.artic.edu/artworks/${work.id}`,
    thumbUrl: work.image_id ? `${AIC_IIIF}/${work.image_id}/full/400,/0/default.jpg` : null,
    credit: work.credit_line ?? '',
    headers: AIC_HEADERS,
    sources: work.image_id ? aicSizes(original.width || 3000, original.height || 3000).map((size) => `${AIC_IIIF}/${work.image_id}/full/${size}/0/default.jpg`) : [],
  };
  if (work.is_public_domain !== true) item.refusal = 'the Art Institute does not mark it public domain';
  else if (work.copyright_notice) item.refusal = `it carries a copyright notice: "${work.copyright_notice}"`;
  else if (!work.image_id) item.refusal = 'the record has no image';
  else Object.assign(item, { licence: 'Public domain', licenceUrl: 'https://www.artic.edu/image-licensing', rights: 'is_public_domain: true (Art Institute of Chicago open access, CC0)' });
  return item;
}

const aic = {
  label: 'Art Institute of Chicago',
  async ping() {
    const json = await fetchJson(`${AIC_API}?limit=1&fields=id`, { headers: AIC_HEADERS });
    return `${json.pagination.total} artworks`;
  },
  async search(query, { limit, offset }) {
    const params = new URLSearchParams({ q: query, limit: String(Math.min(limit, 100)), from: String(offset), fields: AIC_FIELDS });
    const filter = 'query[bool][filter][0][term][is_public_domain]=true&query[bool][filter][1][exists][field]=image_id';
    const json = await fetchJson(`${AIC_API}/search?${params}&${filter}`, { headers: AIC_HEADERS });
    return json.data.map(aicItem).filter((item) => !item.refusal);
  },
  async get(id) {
    const json = await fetchJson(`${AIC_API}/${encodeURIComponent(id)}?fields=${AIC_FIELDS}`, { headers: AIC_HEADERS, missing: null });
    if (!json?.data) throw new SourceError(`the Art Institute has no artwork ${id}`);
    return aicItem(json.data);
  },
};

// ---------------------------------------------------------------- provider: Cleveland Museum of Art

const CMA_API = 'https://openaccess-api.clevelandart.org/api/artworks/';

function cmaItem(work, max = Infinity) {
  const renditions = ['full', 'print', 'web']
    .map((name) => work.images?.[name])
    .filter((image) => image?.url)
    .map((image) => ({ url: image.url, width: Number(image.width) || 0, height: Number(image.height) || 0 }));
  const bigEnough = renditions.filter((image) => Math.max(image.width, image.height) >= max);
  const ordered = bigEnough.length ? [bigEnough.at(-1), ...renditions.filter((image) => image !== bigEnough.at(-1))] : renditions;
  const item = {
    provider: 'cma',
    id: String(work.id),
    title: work.title ?? '',
    maker: list(work.creators).map((creator) => plain(creator.description)).join('; '),
    date: work.creation_date ?? '',
    width: renditions[0]?.width,
    height: renditions[0]?.height,
    institution: 'The Cleveland Museum of Art',
    objectUrl: work.url ?? '',
    thumbUrl: work.images?.web?.url ?? null,
    credit: work.creditline ?? '',
    sources: ordered.map((image) => image.url),
  };
  if (work.share_license_status !== 'CC0') item.refusal = `its share licence is "${work.share_license_status ?? 'missing'}", not CC0`;
  else if (work.copyright) item.refusal = `it carries a copyright line: "${work.copyright}"`;
  else if (!renditions.length) item.refusal = 'the record has no image';
  else Object.assign(item, { licence: 'CC0', licenceUrl: CC0_DEED, rights: 'share_license_status: CC0' });
  return item;
}

const cma = {
  label: 'Cleveland Museum of Art Open Access',
  async ping() {
    const json = await fetchJson(`${CMA_API}?cc0=1&has_image=1&limit=1&fields=id`);
    return `${json.info.total} CC0 works with images`;
  },
  async search(query, { limit, offset }) {
    const params = new URLSearchParams({ q: query, cc0: '1', has_image: '1', limit: String(limit), skip: String(offset) });
    const json = await fetchJson(`${CMA_API}?${params}`);
    return json.data.map((work) => cmaItem(work)).filter((item) => !item.refusal);
  },
  async get(id, { max }) {
    const json = await fetchJson(`${CMA_API}${encodeURIComponent(id)}`, { missing: null });
    if (!json?.data) throw new SourceError(`the Cleveland Museum of Art has no artwork ${id}`);
    return cmaItem(json.data, max);
  },
};

// ---------------------------------------------------------------- provider: Wikimedia Commons

const COMMONS_API = 'https://commons.wikimedia.org/w/api.php';
const COMMONS_FIELDS = 'LicenseShortName|License|LicenseUrl|UsageTerms|Artist|Credit|DateTimeOriginal|Restrictions';
const COMMONS_BITMAPS = new Set(['image/jpeg', 'image/png', 'image/tiff', 'image/gif', 'image/webp']);

/**
 * One Commons query. `continue` is handed back, not followed: for imageinfo it walks into a file's older
 * versions, and lists and searches are paged by their callers.
 */
async function commonsQuery(params) {
  const query = new URLSearchParams({ action: 'query', format: 'json', formatversion: '2', ...params });
  const json = await fetchJson(`${COMMONS_API}?${query}`);
  if (json.error) throw new SourceError(`Wikimedia Commons: ${json.error.info}`);
  return { pages: list(json.query?.pages), members: list(json.query?.categorymembers), more: json.continue };
}

function commonsLicence(meta = {}) {
  const value = (key) => plain(meta[key]?.value);
  const shortName = value('LicenseShortName') || value('License');
  const url = value('LicenseUrl');
  const seen = `LicenseShortName: ${value('LicenseShortName') || '(none)'}; License: ${value('License') || '(none)'}${value('Restrictions') ? `; Restrictions: ${value('Restrictions')}` : ''}`;
  if (!shortName) return { refusal: 'the file page has no licence in its metadata', rights: seen };
  if (/^cc[ -]?0\b|^cc-zero/i.test(shortName)) return { licence: 'CC0', licenceUrl: url || CC0_DEED, rights: seen };
  if (/^(public domain|pd)$/i.test(shortName) || /^pd-/i.test(shortName)) return { licence: 'Public domain', licenceUrl: url || PD_MARK, rights: seen };
  return { licence: ccName(shortName) ?? shortName, licenceUrl: url, rights: seen };
}

function commonsItem(page, max = Infinity) {
  const info = page.imageinfo?.[0];
  if (!info) return null;
  const meta = (key) => plain(info.extmetadata?.[key]?.value);
  const tooBig = Math.max(info.width, info.height) > max || info.mime === 'image/tiff';
  const item = {
    provider: 'commons',
    id: String(page.pageid),
    title: page.title.replace(/^File:/, ''),
    maker: meta('Artist'),
    date: meta('DateTimeOriginal').replace(/\s*date QS:.*$/, ''),
    width: info.width,
    height: info.height,
    institution: 'Wikimedia Commons',
    objectUrl: info.descriptionurl,
    thumbUrl: withoutQuery(info.thumburl) ?? null,
    credit: meta('Credit'),
    // Commons rounds thumbnail widths up to its own steps, so a capped request may still need downscaling here.
    sources: [...new Set([tooBig ? withoutQuery(info.thumburl) : null, withoutQuery(info.url)].filter(Boolean))],
    ...commonsLicence(info.extmetadata),
  };
  if (!COMMONS_BITMAPS.has(info.mime)) Object.assign(item, { licence: null, refusal: `it is ${info.mime}, not a bitmap image` });
  return item;
}

/** imageinfo with a thumbnail that fits a box of `box` px (Commons then rounds it up to one of its own steps). */
function commonsImageParams(box) {
  return { prop: 'imageinfo', iiprop: 'url|size|extmetadata|mime', iiurlwidth: String(box), iiurlheight: String(box), iiextmetadatafilter: COMMONS_FIELDS, iiextmetadatalanguage: 'en' };
}

const commonsPageUrl = (title) => `https://commons.wikimedia.org/wiki/${encodeURI(title.replace(/ /g, '_'))}`;

/** Categories whose names match some words, with how many files each holds: the way in to a plate series. */
async function commonsCategories(words, limit, offset) {
  const { pages } = await commonsQuery({ generator: 'search', gsrsearch: words, gsrnamespace: '14', gsrlimit: String(Math.min(limit, 50)), gsroffset: String(offset), prop: 'categoryinfo' });
  return pages.sort((a, b) => a.index - b.index).map((page) => ({
    provider: 'commons',
    kind: 'category',
    id: `category:${page.title.replace(/^Category:/, '')}`,
    title: page.title,
    extent: `${page.categoryinfo?.files ?? 0} files, ${page.categoryinfo?.subcats ?? 0} subcategories`,
    objectUrl: commonsPageUrl(page.title),
    refusal: 'it is a category, not a file',
  }));
}

async function commonsEmptyCategory(name) {
  const { members } = await commonsQuery({ list: 'categorymembers', cmtitle: `Category:${name}`, cmtype: 'subcat', cmlimit: '30' });
  const inside = members.map((member) => member.title.replace(/^Category:/, ''));
  if (inside.length) return `"Category:${name}" holds no files itself; its subcategories are: ${inside.join(' | ')}`;
  return `Wikimedia Commons has no files in "Category:${name}" (find the exact name with: search commons "categories: <words>")`;
}

async function commonsCategory(rawName, limit, offset) {
  const name = rawName.replace(/^Category:/i, '').trim();
  const members = [];
  let more = {};
  while (more && members.length < 5000) {
    const batch = await commonsQuery({ list: 'categorymembers', cmtitle: `Category:${name}`, cmtype: 'file', cmlimit: '500', ...more });
    members.push(...batch.members);
    more = batch.more;
  }
  if (!members.length) throw new SourceError(await commonsEmptyCategory(name));
  const wanted = members.sort((a, b) => natural.compare(a.title, b.title)).slice(offset, offset + limit);
  if (offset + limit < members.length) note(`# commons: files ${offset + 1}–${offset + wanted.length} of ${members.length} in the category; continue with --offset ${offset + limit}`);
  const hits = [];
  for (let at = 0; at < wanted.length; at += 50) {
    const ids = wanted.slice(at, at + 50).map((member) => member.pageid);
    const { pages } = await commonsQuery({ pageids: ids.join('|'), ...commonsImageParams(400) });
    hits.push(...ids.map((id) => pages.find((page) => page.pageid === id)).filter(Boolean));
  }
  return hits;
}

async function commonsSearch(query, limit, offset) {
  const text = /\bfiletype:/.test(query) ? query : `${query} filetype:bitmap`;
  const hits = [];
  while (hits.length < limit) {
    const batch = Math.min(50, limit - hits.length);
    const { pages } = await commonsQuery({ generator: 'search', gsrsearch: text, gsrnamespace: '6', gsrlimit: String(batch), gsroffset: String(offset + hits.length), ...commonsImageParams(400) });
    if (!pages.length) break;
    hits.push(...pages.sort((a, b) => a.index - b.index));
    if (pages.length < batch) break;
  }
  return hits;
}

const commons = {
  label: 'Wikimedia Commons',
  async ping() {
    const json = await fetchJson(`${COMMONS_API}?action=query&meta=siteinfo&siprop=statistics&format=json&formatversion=2`);
    return `${json.query.statistics.images} files`;
  },
  async search(query, { limit, offset }) {
    const finder = /^categories:\s*(.+)$/i.exec(query);
    if (finder) return commonsCategories(finder[1], limit, offset);
    const category = /^category:\s*(.+)$/i.exec(query);
    const pages = category ? await commonsCategory(category[1], limit, offset) : await commonsSearch(query, limit, offset);
    return pages.map((page) => commonsItem(page)).filter(Boolean);
  },
  async get(id, { max }) {
    const which = /^\d+$/.test(String(id)) ? { pageids: String(id) } : { titles: /^File:/i.test(id) ? id : `File:${id}` };
    const { pages } = await commonsQuery({ ...which, ...commonsImageParams(max) });
    const item = pages[0] && commonsItem(pages[0], max);
    if (!item) throw new SourceError(`Wikimedia Commons has no file ${id}`);
    return item;
  },
};

// ---------------------------------------------------------------- provider: NASA

const NASA_API = 'https://images-api.nasa.gov';
const NASA_CENTERS = new Set(['AFRC', 'ARC', 'DFRC', 'GRC', 'GSFC', 'HQ', 'JPL', 'JSC', 'KSC', 'LARC', 'LRC', 'MSFC', 'SSC', 'WFF']);
const COPYRIGHT_NOTICE = /©|\(c\)\s*(19|20)\d\d|\bcopyright(ed)?\b|\ball rights reserved\b|\bused (with|by) permission\b/i;
const NASA_NAMES = /\bNASA\b|\bJPL\b|\bSTScI\b|Goddard|Johnson Space Center|Kennedy Space Center|Marshall Space/i;
const PARTNER_NAMES = /\b(ESA|ESO|JAXA|CSA|Roscosmos|ISRO|CNES|DLR|SpaceX|Blue Origin|Boeing|Lockheed Martin|Northrop Grumman|United Launch Alliance|ULA|Sierra Space|Sierra Nevada|Axiom Space|Rocket Lab|Virgin Galactic|Firefly Aerospace|Intuitive Machines|Astrobotic|Getty Images|Associated Press|AP Photo|Reuters|AFP)\b/;

/** NASA's own pictures are public domain; partners' pictures in the same library may not be. */
function nasaLicence(data) {
  const center = data.center ?? '';
  const texts = [data.description, data.description_508, data.secondary_creator, data.photographer, data.title].filter(Boolean);
  const noticed = texts.find((text) => COPYRIGHT_NOTICE.test(text));
  const credits = [data.secondary_creator, data.photographer, ...[...(data.description ?? '').matchAll(/credits?\s*:\s*\(?([^\n.;)]{2,120})/gi)].map((match) => match[1])].filter(Boolean);
  const partner = credits.find((credit) => PARTNER_NAMES.test(credit) && !NASA_NAMES.test(credit));
  if (!NASA_CENTERS.has(center.toUpperCase())) return { refusal: `its center is "${center || 'missing'}", not a NASA center` };
  if (noticed) return { refusal: `the record carries a copyright notice: "${clip(COPYRIGHT_NOTICE.exec(noticed)[0] + ' … ' + plain(noticed), 100)}"` };
  if (partner) return { refusal: `it is credited to a partner alone ("${clip(partner.trim(), 80)}"), whose pictures may be copyrighted` };
  return { licence: 'Public domain', licenceUrl: 'https://www.nasa.gov/nasa-brand-center/images-and-media/', rights: `center: ${center}; no copyright notice in the record (NASA media usage guidelines)` };
}

function nasaItem(entry) {
  const data = entry.data[0];
  const links = list(entry.links).filter((link) => link.render === 'image');
  const original = links.find((link) => link.rel === 'canonical');
  const credit = [`NASA/${data.center ?? '?'}`, data.photographer && `photographer: ${data.photographer}`, data.secondary_creator && `secondary creator: ${data.secondary_creator}`];
  return {
    provider: 'nasa',
    id: data.nasa_id,
    title: data.title ?? '',
    maker: data.photographer || data.secondary_creator || 'NASA',
    date: (data.date_created ?? '').slice(0, 10),
    width: original?.width,
    height: original?.height,
    institution: 'NASA Image and Video Library',
    objectUrl: `https://images.nasa.gov/details/${encodeURIComponent(data.nasa_id)}`,
    thumbUrl: links.find((link) => link.rel === 'preview')?.href ?? links[0]?.href ?? null,
    credit: credit.filter(Boolean).join('; '),
    sources: [],
    ...nasaLicence(data),
  };
}

const nasa = {
  label: 'NASA Image and Video Library',
  async ping() {
    const json = await fetchJson(`${NASA_API}/search?q=moon&media_type=image&page_size=1`);
    return `${json.collection.metadata.total_hits} images match "moon"`;
  },
  async search(query, { limit, offset }) {
    const size = Math.min(Math.max(limit, 1), 100);
    const page = Math.floor(offset / size) + 1;
    const params = new URLSearchParams({ q: query, media_type: 'image', page_size: String(size), page: String(page) });
    const json = await fetchJson(`${NASA_API}/search?${params}`);
    return json.collection.items.slice(offset % size).map(nasaItem);
  },
  async get(id) {
    const json = await fetchJson(`${NASA_API}/search?nasa_id=${encodeURIComponent(id)}`);
    const entry = json.collection.items.find((candidate) => candidate.data?.[0]?.nasa_id === id) ?? json.collection.items[0];
    if (!entry) throw new SourceError(`NASA has no image ${id}`);
    const item = nasaItem(entry);
    const manifest = await fetchJson(`${NASA_API}/asset/${encodeURIComponent(id)}`);
    const files = manifest.collection.items.map((file) => file.href.replace(/^http:/, 'https:'));
    const pick = (suffix) => files.find((href) => new RegExp(`~${suffix}\\.(jpe?g|png|tiff?)$`, 'i').test(href));
    item.sources = [...new Set([pick('orig'), pick('large'), pick('medium')].filter(Boolean))];
    return item;
  },
};

// ---------------------------------------------------------------- provider: Library of Congress

const LOC_SITE = 'https://www.loc.gov';
const LOC_IIIF = 'https://tile.loc.gov/image-services/iiif';

function locLicence(statement) {
  const rights = plain(statement);
  const known = { licenceUrl: 'https://guides.loc.gov/p-and-p-rights-and-restrictions/risk-assessment', rights };
  if (/no known restrictions on publication/i.test(rights)) return { licence: 'No known restrictions (LOC)', ...known };
  if (/public domain/i.test(rights) && !/\bnot\b[^.]*public domain/i.test(rights)) return { licence: 'Public domain', ...known };
  return { refusal: rights ? `its rights field reads "${clip(rights, 140)}"` : 'the item has no rights field', rights };
}

function locItem(result) {
  const detail = result.item ?? {};
  const id = String(result.id ?? detail.id ?? '').replace(/\/$/, '').split('/').pop();
  const images = list(result.image_url).map((url) => url.split('#')[0]);
  return {
    provider: 'loc',
    id,
    title: plain(result.title ?? detail.title),
    maker: list(detail.contributors ?? result.contributor_names ?? result.contributor).map(plain).join('; '),
    date: plain(detail.date ?? detail.created_published_date ?? result.date),
    institution: 'Library of Congress, Prints and Photographs Division',
    objectUrl: `${LOC_SITE}/item/${id}/`,
    thumbUrl: images.find((url) => /r\.jpg$/.test(url)) ?? images.at(-1) ?? null,
    credit: plain(detail.reproduction_number ?? result.reproduction_number ?? ''),
    sources: [],
    ...locLicence(detail.rights_advisory ?? detail.rights_information ?? result.rights_advisory ?? result.rights_information),
  };
}

/** The master TIFF, and the same scan as a JPEG from the IIIF server, which only scales by percentage. */
async function locSources(files, max) {
  const master = files.find((file) => file.mimetype === 'image/tiff' && /\/master\//.test(file.url));
  const jpegs = files.filter((file) => file.mimetype === 'image/jpeg').sort((a, b) => b.width * b.height - a.width * a.height);
  if (!master) return { sources: jpegs.map((file) => file.url), width: jpegs[0]?.width, height: jpegs[0]?.height };
  const name = new URL(master.url).pathname.replace(/^\/storage-services\//, '').replace(/\.tiff?$/i, '').split('/').join(':');
  const info = await fetchJson(`${LOC_IIIF}/${name}/info.json`, { missing: null });
  if (!info) return { sources: [master.url, ...jpegs.map((file) => file.url)] };
  const percent = Math.min(100, Math.floor((100 * max) / Math.max(info.width, info.height)));
  const scaled = `${LOC_IIIF}/${name}/full/pct:${percent}/0/default.jpg`;
  return { sources: [master.url, scaled, ...jpegs.map((file) => file.url)], width: info.width, height: info.height };
}

const loc = {
  label: 'Library of Congress, prints and photographs',
  async ping() {
    const json = await fetchJson(`${LOC_SITE}/photos/?q=botanical&fo=json&c=1&at=search`);
    return `${json.search.hits} items match "botanical"`;
  },
  async search(query, { limit, offset }) {
    const size = Math.min(Math.max(limit, 1), 150);
    const params = new URLSearchParams({ q: query, fo: 'json', c: String(size), sp: String(Math.floor(offset / size) + 1), fa: 'online-format:image' });
    const json = await fetchJson(`${LOC_SITE}/photos/?${params}`);
    return list(json.results).filter((result) => /\/item\//.test(result.id ?? '') && list(result.image_url).length).slice(offset % size).map(locItem);
  },
  async get(id, { max }) {
    const [itemId, index = '0'] = String(id).split(':');
    const json = await fetchJson(`${LOC_SITE}/item/${encodeURIComponent(itemId)}/?fo=json`, { missing: null });
    if (!json?.item) throw new SourceError(`the Library of Congress has no item ${itemId}`);
    const item = locItem({ ...json.item, id: itemId, image_url: json.item.image_url });
    const files = list(json.resources).flatMap((resource) => list(resource.files))[Number(index)];
    if (!files) throw new SourceError(`Library of Congress item ${itemId} has no digitised image${Number(index) ? ` number ${index}` : ''}`);
    return { ...item, id: String(id), ...(await locSources(list(files), max)) };
  },
};

// ---------------------------------------------------------------- provider: Internet Archive (BHL books)

const IA_SITE = 'https://archive.org';
const IA_IIIF = 'https://iiif.archive.org/image/iiif/3';
const IA_FIELDS = ['identifier', 'title', 'creator', 'date', 'year', 'volume', 'publisher', 'imagecount', 'possible-copyright-status', 'licenseurl', 'contributor'];

function iaLicence(meta) {
  const status = list(meta['possible-copyright-status']).join(' ').trim();
  const licenceUrl = first(meta.licenseurl) ?? '';
  const years = (list(meta.year).concat(list(meta.date)).join(' ').match(/\b1[4-9]\d\d\b|\b20\d\d\b/g) ?? []).map(Number);
  const year = years.length ? Math.max(...years) : null;
  const freeMark = /not[_ ]in[_ ]copyright|public domain/i.test(status) || /creativecommons\.org\/publicdomain\//.test(licenceUrl);
  const claim = /\bin[_ ]copyright\b/i.test(status.replace(/not[_ ]in[_ ]copyright/gi, '')) || (!freeMark && /creativecommons\.org\/licenses\//.test(licenceUrl));
  const rights = `possible-copyright-status: ${status || '(none)'}; published: ${year ?? '(no year)'}${licenceUrl ? `; licenseurl: ${licenceUrl}` : ''}`;
  if (claim) return { refusal: `the record claims rights: "${clip(status || licenceUrl, 120)}"`, rights };
  if (freeMark || (year && year < IA_PUBLIC_DOMAIN_BEFORE)) {
    return { licence: 'Public domain', licenceUrl: /publicdomain/.test(licenceUrl) ? licenceUrl : PD_MARK, rights };
  }
  return { refusal: year ? `published ${year}, not before ${IA_PUBLIC_DOMAIN_BEFORE}, and not marked public domain` : 'it has no publication year and no public-domain mark', rights };
}

function iaItem(meta, leaf) {
  const volume = first(meta.volume);
  const book = [plain(first(meta.title)), volume].filter(Boolean).join(', ');
  const lender = list(meta.contributor).join('; ');
  return {
    provider: 'ia',
    id: leaf === undefined ? meta.identifier : `${meta.identifier}:${leaf}`,
    title: leaf === undefined ? book : `${book}, leaf ${leaf}`,
    maker: list(meta.creator).join('; '),
    date: String(first(meta.year) ?? String(first(meta.date) ?? '').slice(0, 4)),
    extent: meta.imagecount ? `${meta.imagecount} leaves` : undefined,
    institution: [lender, 'Biodiversity Heritage Library / Internet Archive'].filter(Boolean).join(', via '),
    objectUrl: `${IA_SITE}/details/${meta.identifier}`,
    thumbUrl: `${IA_SITE}/services/img/${meta.identifier}`,
    credit: `possible-copyright-status: ${list(meta['possible-copyright-status']).join(' ') || '(none given)'}`,
    sources: [],
    ...iaLicence(meta),
  };
}

/**
 * The book's metadata and the IIIF address of each leaf: <id>/<name>_jp2.zip/<name>_jp2/<name>_NNNN.jp2
 * (some libraries pack the leaves in a .tar instead, and number them from 1).
 */
async function iaBook(identifier) {
  const json = await fetchJson(`${IA_SITE}/metadata/${encodeURIComponent(identifier)}`);
  if (!json.metadata) throw new SourceError(`the Internet Archive has no item ${identifier}`);
  const zip = list(json.files).find((file) => /_jp2\.(zip|tar)$/.test(file.name));
  if (!zip) throw new SourceError(`${identifier} has no page images (no _jp2.zip or _jp2.tar among its files)`);
  const name = zip.name.replace(/_jp2\.(zip|tar)$/, '');
  const leafUrl = (leaf) => `${IA_IIIF}/${[identifier, zip.name, `${name}_jp2`, `${name}_${String(leaf).padStart(4, '0')}.jp2`].map(encodeURIComponent).join('%2F')}`;
  return { meta: { ...json.metadata, identifier }, leaves: Number(json.metadata.imagecount) || 0, leafUrl };
}

const ia = {
  label: 'Internet Archive (Biodiversity Heritage Library books)',
  async ping() {
    const json = await fetchJson(`${IA_SITE}/advancedsearch.php?q=collection%3Abiodiversity&fl%5B%5D=identifier&rows=1&output=json`);
    return `${json.response.numFound} BHL items`;
  },
  async search(query, { limit, offset }) {
    const params = new URLSearchParams({ q: `(${query}) AND collection:biodiversity AND mediatype:texts`, rows: String(limit), start: String(offset), output: 'json' });
    for (const field of IA_FIELDS) params.append('fl[]', field);
    const json = await fetchJson(`${IA_SITE}/advancedsearch.php?${params}`);
    return json.response.docs.map((doc) => iaItem(doc));
  },
  async get(id, { max }) {
    const [, identifier, leaf] = /^(.+):(\d+)$/.exec(String(id)) ?? [];
    if (!identifier) throw new SourceError(`an Internet Archive id is <identifier>:<leaf>, such as ladiesflowerg00loud:38 (find leaves with \`pages ia <identifier>\`)`);
    const book = await iaBook(identifier);
    const item = iaItem(book.meta, Number(leaf));
    const info = await fetchJson(`${book.leafUrl(leaf)}/info.json`, { missing: null });
    if (!info) throw new SourceError(`${identifier} has no leaf ${leaf} (it has ${book.leaves})`);
    const size = Math.max(info.width, info.height) > max ? `!${max},${max}` : 'max';
    return { ...item, width: info.width, height: info.height, sources: [`${book.leafUrl(leaf)}/full/${size}/0/default.jpg`] };
  },
};

// ---------------------------------------------------------------- provider: Rijksmuseum

const RIJKS_SEARCH = 'https://data.rijksmuseum.nl/search/collection';
const RIJKS_ID = 'https://id.rijksmuseum.nl';
const RIJKS_ACCEPT = 'application/ld+json';
const RIJKS_FIELDS = { creator: 'creator', type: 'type', technique: 'technique', material: 'material', description: 'description', date: 'creationDate', about: 'aboutActor', number: 'objectNumber', title: 'title' };
const AAT = { english: '300388277', objectNumber: '300312355', makerStatement: '300435417' };

const inEnglish = (node) => list(node.language).some((language) => language.id?.endsWith(AAT.english));
const classed = (node, code) => list(node.classified_as).some((kind) => kind.id?.endsWith(code));
const englishFirst = (nodes) => nodes.find(inEnglish) ?? nodes[0];
const notation = (node) => (list(node.notation).find((entry) => entry['@language'] === 'en') ?? first(node.notation))?.['@value'];

function rijksRights(url) {
  if (/creativecommons\.org\/publicdomain\/mark\//.test(url ?? '')) return { licence: 'Public domain', licenceUrl: PD_MARK, rights: url };
  if (/creativecommons\.org\/publicdomain\/zero\//.test(url ?? '')) return { licence: 'CC0', licenceUrl: CC0_DEED, rights: url };
  return { refusal: url ? `its image rights are ${url}` : 'the record gives no rights statement for its image', rights: url ?? '' };
}

/** Image address and rights, from the object record or, failing that, from its visual item and digital object. */
async function rijksImage(object) {
  const carriers = list(object.subject_of).flatMap((subject) => list(subject.digitally_carried_by));
  const embedded = carriers.find((carrier) => list(carrier.access_point).some((point) => /iiif\.micr\.io/.test(point.id)));
  if (embedded) return { image: first(embedded.access_point).id, rights: first(embedded.referred_to_by)?.content };
  const visual = first(object.shows) && (await fetchJson(first(object.shows).id, { accept: RIJKS_ACCEPT, missing: null }));
  const digital = first(visual?.digitally_shown_by) && (await fetchJson(first(visual.digitally_shown_by).id, { accept: RIJKS_ACCEPT, missing: null }));
  return { image: first(digital?.access_point)?.id, rights: first(first(visual?.subject_to)?.classified_as)?.id };
}

async function rijksItem(object, max) {
  const id = object.id.split('/').pop();
  const names = list(object.identified_by);
  const making = object.produced_by ?? {};
  const parts = [making, ...list(making.part)];
  const stated = parts.map((part) => englishFirst(list(part.referred_to_by).filter((line) => classed(line, AAT.makerStatement)))?.content).filter(Boolean);
  const named = parts.flatMap((part) => list(part.carried_out_by)).map(notation).filter(Boolean);
  const page = list(object.subject_of).flatMap((subject) => list(subject.digitally_carried_by)).find((carrier) => carrier.format === 'text/html');
  const { image, rights } = await rijksImage(object);
  const service = image?.replace(/\/full\/.*$/, '');
  const item = {
    provider: 'rijks',
    id,
    title: englishFirst(names.filter((name) => name.type === 'Name'))?.content ?? '',
    maker: [...new Set(stated.length ? stated : named)].join('; '),
    date: englishFirst(list(making.timespan?.identified_by))?.content ?? '',
    institution: 'Rijksmuseum, Amsterdam',
    objectUrl: first(page?.access_point)?.id ?? `${RIJKS_ID}/${id}`,
    thumbUrl: service ? `${service}/full/400,/0/default.jpg` : null,
    credit: names.find((name) => name.type === 'Identifier' && classed(name, AAT.objectNumber))?.content ?? '',
    sources: [],
    ...rijksRights(rights),
  };
  if (!service) return { ...item, licence: null, refusal: 'the record has no image' };
  if (max === undefined) return item;
  const info = await fetchJson(`${service}/info.json`);
  const scale = Math.min(1, max / Math.max(info.width, info.height), Math.sqrt((info.maxArea ?? Infinity) / (info.width * info.height)));
  const size = scale < 1 ? `${Math.floor(info.width * scale)},` : 'max';
  return { ...item, width: info.width, height: info.height, sources: [`${service}/full/${size}/0/default.jpg`] };
}

const rijks = {
  label: 'Rijksmuseum',
  async ping() {
    const json = await fetchJson(`${RIJKS_SEARCH}?objectNumber=SK-C-5`, { accept: RIJKS_ACCEPT });
    return `${json.partOf.totalItems} object for SK-C-5`;
  },
  // There is no free-text search: words go to `title`, and field:value words to their own parameters.
  async search(query, { limit, offset }) {
    const params = new URLSearchParams({ imageAvailable: 'true' });
    const pattern = new RegExp(`\\b(${Object.keys(RIJKS_FIELDS).join('|')}):("[^"]+"|\\S+)`, 'gi');
    const words = query.replace(pattern, (_, field, value) => (params.append(RIJKS_FIELDS[field.toLowerCase()], value.replace(/^"|"$/g, '')), '')).trim();
    if (words) params.append('title', words);
    const ids = [];
    let url = `${RIJKS_SEARCH}?${params}`;
    while (url && ids.length < offset + limit) {
      const page = await fetchJson(url, { accept: RIJKS_ACCEPT });
      ids.push(...list(page.orderedItems).map((entry) => entry.id));
      url = page.next?.id;
    }
    const hits = [];
    for (const id of ids.slice(offset, offset + limit)) {
      const object = await fetchJson(id, { accept: RIJKS_ACCEPT, missing: null });
      const item = object && (await rijksItem(object));
      if (item && !item.refusal) hits.push(item);
    }
    return hits;
  },
  async get(id, { max }) {
    const object = await fetchJson(`${RIJKS_ID}/${encodeURIComponent(id)}`, { accept: RIJKS_ACCEPT, missing: null });
    if (object?.type !== 'HumanMadeObject') throw new SourceError(`the Rijksmuseum has no object ${id} (ids are the numbers \`search rijks\` prints)`);
    return rijksItem(object, max);
  },
};

// ---------------------------------------------------------------- the public interface

/** The providers by name. Each has `label`, `ping()`, `search(query, { limit, offset })` and `get(id, { max })`. */
export const providers = { met, aic, cma, commons, nasa, loc, ia, rijks };

function providerNamed(name) {
  const provider = Object.hasOwn(providers, name) ? providers[name] : null;
  if (!provider) throw new SourceError(`unknown provider "${name}" (there are: ${Object.keys(providers).join(', ')})`);
  return provider;
}

/** Hits for a query: [{ provider, id, title, maker, date, width, height, licence, licenceUrl, objectUrl, thumbUrl, ... }] */
export async function search(providerName, query, { limit = 24, offset = 0, min = 0 } = {}) {
  if (!query?.trim()) throw new SourceError('search needs a query');
  const hits = await providerNamed(providerName).search(query.trim(), { limit, offset });
  const bigEnough = (hit) => !hit.width || !hit.height || Math.max(hit.width, hit.height) >= min;
  return hits.slice(0, limit).filter(bigEnough);
}

/** Downloads one picture into `out` and records it in out/sources.json. Returns the record. */
export async function get(providerName, id, { out, max = 6000, allowCcBy = false } = {}) {
  if (!out) throw new SourceError('get needs --out <dir>');
  const item = await providerNamed(providerName).get(String(id), { max });
  checkLicence(item, allowCcBy);
  await mkdir(out, { recursive: true });
  const saved = await fetchPicture(item, path.join(out, `${providerName}-${safeName(item.id)}`), max);
  const record = toRecord(item, saved);
  await saveRecord(out, record);
  return record;
}

async function saveThumb(url, base, headers) {
  const have = ['jpg', 'png', 'gif', 'webp'].map((ext) => `${base}.${ext}`).find((file) => existsSync(file));
  if (have) return have;
  await downloadTo(url, `${base}.part`, headers);
  const info = await imageInfo(`${base}.part`);
  if (!info.format) {
    await unlink(`${base}.part`);
    throw new SourceError(`${hostOf(url)} did not send an image`);
  }
  await rename(`${base}.part`, `${base}.${info.ext}`);
  return `${base}.${info.ext}`;
}

/** Saves every thumbnail, three in flight at a time (the rate limit still spaces out their starts). */
async function saveThumbs(entries, dir, headers) {
  await mkdir(dir, { recursive: true });
  const tiles = new Array(entries.length);
  let next = 0;
  const worker = async () => {
    while (next < entries.length) {
      const at = next++;
      const entry = entries[at];
      try {
        tiles[at] = { file: await saveThumb(entry.url, path.join(dir, entry.name), headers), label: entry.label };
      } catch (error) {
        if (!entry.optional) note(`  no thumbnail for ${entry.label}: ${error.message}`);
      }
    }
  };
  await Promise.all([worker(), worker(), worker()]);
  return tiles.filter(Boolean);
}

/** Searches, saves a thumbnail of each hit under out/thumbs/ and writes the contact sheet out/thumbs.jpg. */
export async function thumbs(providerName, query, { out, cols = 6, tile = 400, ...options } = {}) {
  if (!out) throw new SourceError('thumbs needs --out <dir>');
  const hits = (await search(providerName, query, options)).filter((hit) => hit.thumbUrl);
  const entries = hits.map((hit) => ({ url: hit.thumbUrl, name: `${providerName}-${safeName(hit.id)}`, label: hit.id }));
  const tiles = await saveThumbs(entries, path.join(out, 'thumbs'), hits[0]?.headers);
  const sheet = path.join(out, 'thumbs.jpg');
  contactSheet(tiles, sheet, { cols, tile });
  return { hits, sheet };
}

/** A contact sheet of a scanned book's leaves, labelled with leaf numbers. `plates` keeps colour plates only. */
export async function pages(providerName, identifier, { out, from = 0, to, plates = false, cols = 10, tile = 240 } = {}) {
  if (providerName !== 'ia') throw new SourceError('pages works with the ia provider only');
  if (!out) throw new SourceError('pages needs --out <dir>');
  const book = await iaBook(identifier);
  const last = Math.min(to ?? book.leaves, book.leaves); // numbered from 0 or from 1, so try both ends
  if (from > last) throw new SourceError(`${identifier} has ${book.leaves} leaves`);
  const width = Math.min(Math.max(tile, 160), 480);
  const entries = [];
  for (let leaf = from; leaf <= last; leaf += 1) {
    const edge = leaf === 0 || leaf === book.leaves;
    entries.push({ url: `${book.leafUrl(leaf)}/full/${width},/0/default.jpg`, name: `ia-${safeName(identifier)}-${leaf}`, label: String(leaf), optional: edge });
  }
  const tiles = await saveThumbs(entries, path.join(out, 'thumbs'));
  const sheet = path.join(out, `pages-${safeName(identifier)}-${from}-${last}${plates ? '-plates' : ''}.jpg`);
  const { kept } = contactSheet(tiles, sheet, { cols, tile, plates: plates ? 0.012 : 0 });
  // No sheet is written when the filter keeps nothing: the copy may simply be uncoloured.
  return { sheet: kept.length ? sheet : null, leaves: kept.map(Number), book: iaItem(book.meta) };
}

/** A contact sheet of every image in a folder, file name under each tile. */
export async function sheet(dir, { out = path.join(dir, 'contact.jpg'), cols = 6, tile = 400 } = {}) {
  const names = (await readdir(dir)).filter((name) => /\.(jpe?g|png|tiff?|gif|webp)$/i.test(name) && path.join(dir, name) !== out);
  const tiles = names.sort(natural.compare).map((name) => ({ file: path.join(dir, name), label: name }));
  contactSheet(tiles, out, { cols, tile });
  return { sheet: out, count: tiles.length };
}

// ---------------------------------------------------------------- command line

const VALUE_FLAGS = new Set(['limit', 'offset', 'min', 'max', 'out', 'from', 'to', 'cols', 'tile']);
const SWITCHES = new Set(['json', 'allow-cc-by', 'plates', 'help']);

function parseArgs(argv) {
  const flags = {};
  const words = [];
  for (let at = 0; at < argv.length; at += 1) {
    const arg = argv[at];
    if (!arg.startsWith('--')) {
      words.push(arg);
      continue;
    }
    const [name, inline] = arg.slice(2).split(/=(.*)/s);
    if (SWITCHES.has(name)) flags[name] = true;
    else if (VALUE_FLAGS.has(name)) flags[name] = inline ?? argv[(at += 1)];
    else throw new SourceError(`unknown option --${name}`);
    if (flags[name] === undefined) throw new SourceError(`--${name} needs a value`);
  }
  return { flags, words };
}

function hitLine(hit) {
  if (hit.kind === 'category') return [hit.id, hit.extent, hit.objectUrl].join(' · ');
  const size = hit.extent ?? (hit.width && hit.height ? `${hit.width}x${hit.height}` : '?');
  const licence = hit.licence ?? `no (${hit.refusal ?? 'no rights field'})`;
  return [hit.id, clip(hit.title || '(untitled)', 80), clip(hit.maker || '?', 50), hit.date || '?', size, licence, hit.objectUrl].join(' · ');
}

function searchOptions(flags) {
  return { limit: wholeNumber(flags.limit, 'limit', 24), offset: wholeNumber(flags.offset, 'offset', 0), min: wholeNumber(flags.min, 'min', 0) };
}

function sheetOptions(flags, cols, tile) {
  return { cols: wholeNumber(flags.cols, 'cols', cols), tile: wholeNumber(flags.tile, 'tile', tile) };
}

const commands = {
  async providers() {
    for (const [name, provider] of Object.entries(providers)) {
      const started = Date.now();
      const answer = await provider.ping().then((detail) => `ok    ${detail}`, (error) => `FAIL  ${error.message}`);
      console.log(`${name.padEnd(8)} ${answer}  (${provider.label}, ${Date.now() - started} ms)`);
    }
  },
  async search([providerName, query], flags) {
    const hits = await search(providerName, query ?? '', searchOptions(flags));
    if (flags.json) console.log(JSON.stringify(hits, null, 2));
    else hits.forEach((hit) => console.log(hitLine(hit)));
    if (!hits.length) note('no hits');
  },
  async thumbs([providerName, query], flags) {
    const result = await thumbs(providerName, query ?? '', { out: flags.out, ...searchOptions(flags), ...sheetOptions(flags, 6, 400) });
    result.hits.forEach((hit) => console.log(hitLine(hit)));
    console.log(`sheet: ${result.sheet}`);
  },
  async get([providerName, id], flags) {
    if (!id) throw new SourceError('get needs a provider and an id');
    const record = await get(providerName, id, { out: flags.out, max: wholeNumber(flags.max, 'max', 6000), allowCcBy: Boolean(flags['allow-cc-by']) });
    if (flags.json) console.log(JSON.stringify(record, null, 2));
    else console.log(`${path.join(flags.out, record.file)} · ${record.width}x${record.height} · ${record.licence} · ${clip(record.title, 70)}`);
  },
  async pages([providerName, identifier], flags) {
    if (!identifier) throw new SourceError('pages needs: ia <identifier>');
    const range = { from: wholeNumber(flags.from, 'from', 0), to: wholeNumber(flags.to, 'to', undefined) };
    const result = await pages(providerName, identifier, { out: flags.out, ...range, plates: Boolean(flags.plates), ...sheetOptions(flags, 10, 240) });
    console.log(hitLine(result.book));
    if (!result.sheet) return console.log('no leaf looks like a colour plate (this copy may be uncoloured); run again without --plates to see every leaf');
    console.log(`${flags.plates ? 'colour plates' : 'leaves'}: ${result.leaves.join(' ')}`);
    console.log(`sheet: ${result.sheet}`);
  },
  async sheet([dir], flags) {
    if (!dir) throw new SourceError('sheet needs a folder');
    const result = await sheet(dir, { ...(flags.out ? { out: flags.out } : {}), ...sheetOptions(flags, 6, 400) });
    console.log(`sheet: ${result.sheet} (${result.count} images)`);
  },
};

async function usage() {
  const source = await readFile(new URL(import.meta.url), 'utf8');
  return source.slice(source.indexOf('/*') + 3, source.indexOf('*/')).trimEnd();
}

async function main(argv) {
  const { flags, words } = parseArgs(argv);
  const [command, ...rest] = words;
  if (!command || flags.help || command === 'help') return console.log(await usage());
  if (!Object.hasOwn(commands, command)) throw new SourceError(`unknown command "${command}" (there are: ${Object.keys(commands).join(', ')})`);
  await commands[command](rest, flags);
}

const runAsScript = process.argv[1] && pathToFileURL(realpathSync(process.argv[1])).href === import.meta.url;
if (runAsScript) {
  main(process.argv.slice(2)).catch((error) => {
    process.stderr.write(`error: ${error instanceof SourceError ? error.message : error.stack ?? error}\n`);
    process.exit(1);
  });
}
