import { readFile, readdir, realpath, stat } from "node:fs/promises";
import path from "node:path";
import type { Skill } from "./types.js";

export interface SkillFile {
  path: string;
  bytes?: number;
}

export interface ByteBudget {
  used: number;
  limit: number;
}

const REPO = "joesteinkamp/design-skills";
const BRANCH = "main";
const CACHE_TTL_MS = 60 * 60 * 1000; // 1 hour
const TIMEOUT_MS = 60_000;

// Set DESIGN_SKILLS_DIR to a local clone to read from disk instead of GitHub.
const localDir = () => process.env.DESIGN_SKILLS_DIR || null;

const encodePath = (p: string) => p.split("/").map(encodeURIComponent).join("/");
const rawUrl = (repo: string, ref: string, file: string) =>
  `https://raw.githubusercontent.com/${repo}/${encodePath(ref)}/${encodePath(file)}`;

async function get(url: string): Promise<Response> {
  const headers: Record<string, string> = { "User-Agent": "design-skills-mcp" };
  if (url.startsWith("https://api.github.com/")) {
    headers.Accept = "application/vnd.github+json";
    const token = process.env.GITHUB_TOKEN || process.env.GH_TOKEN;
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(url, {
    headers,
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText} from ${url}`);
  return res;
}

/** Join a caller-supplied relative path onto a folder, refusing anything that escapes it. */
export function safeJoin(base: string, rel: string): string {
  const joined = path.posix.normalize(path.posix.join(base, rel));
  if (rel.includes("\\") || rel.includes("\0") || path.posix.isAbsolute(rel) || (base && !joined.startsWith(`${base}/`)) || joined.startsWith("..")) {
    throw new Error(`Invalid file path: ${rel}`);
  }
  return joined;
}

/** Read a file of this repository, from the local clone or from GitHub, optionally enforcing a shared byte budget. */
export async function readRepoFile(file: string, budget?: ByteBudget): Promise<Buffer> {
  const dir = localDir();
  if (!dir) {
    const res = await get(rawUrl(REPO, BRANCH, file));
    if (!budget) return Buffer.from(await res.arrayBuffer());
    const clHeader = res.headers.get("content-length");
    if (clHeader !== null) {
      const cl = Number(clHeader);
      if (Number.isFinite(cl) && cl >= 0 && budget.used + cl > budget.limit) {
        await res.body?.cancel().catch(() => {});
        throw new Error(`Exceeded byte limit of ${budget.limit} bytes while downloading ${file}`);
      }
    }
    if (!res.body) return Buffer.alloc(0);
    const reader = res.body.getReader();
    const chunks: Uint8Array[] = [];
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      budget.used += value.byteLength;
      if (budget.used > budget.limit) {
        await reader.cancel().catch(() => {});
        throw new Error(`Exceeded byte limit of ${budget.limit} bytes while downloading ${file}`);
      }
      chunks.push(value);
    }
    return Buffer.concat(chunks);
  }
  const root = await realpath(dir);
  const target = await realpath(path.join(root, file)); // resolves symlinks before the containment check
  if (!target.startsWith(root + path.sep)) throw new Error(`Invalid file path: ${file}`);
  if (budget) {
    const size = (await stat(target)).size;
    if (budget.used + size > budget.limit) {
      throw new Error(`Exceeded byte limit of ${budget.limit} bytes while reading ${file}`);
    }
    budget.used += size;
    const buf = await readFile(target);
    if (buf.length > size) {
      budget.used += buf.length - size;
      if (budget.used > budget.limit) {
        throw new Error(`Exceeded byte limit of ${budget.limit} bytes while reading ${file}`);
      }
    } else if (buf.length < size) {
      budget.used -= size - buf.length;
    }
    return buf;
  }
  return readFile(target);
}

const cache = new Map<string, { at: number; rows: Promise<Skill[]> }>();

function loadRows(file: string): Promise<Skill[]> {
  const hit = cache.get(file);
  if (hit && Date.now() - hit.at < CACHE_TTL_MS) return hit.rows;
  // If a refresh fails, keep serving the previous copy; without one, let the next call retry.
  const rows = readRepoFile(file).then((b) => JSON.parse(b.toString("utf8")) as Skill[]).catch((err) => {
    if (hit) return hit.rows;
    cache.delete(file);
    throw err;
  });
  cache.set(file, { at: Date.now(), rows });
  return rows;
}

export async function loadSkills(includeLongTail = false): Promise<Skill[]> {
  const files = ["catalog.json", "external.json", ...(includeLongTail ? ["index-all.json"] : [])];
  return (await Promise.all(files.map(loadRows))).flat();
}

const filesCache = new Map<string, { at: number; files: Promise<SkillFile[]> }>();

async function fetchSkillFiles(folder: string, dir: string | null): Promise<SkillFile[]> {
  if (dir) {
    const repoRoot = await realpath(dir);
    const root = await realpath(path.join(repoRoot, folder)); // resolves symlinks before the containment check
    if (!root.startsWith(repoRoot + path.sep)) throw new Error(`Invalid skill path: ${folder}`);
    const entries = await readdir(root, { recursive: true, withFileTypes: true });
    const files = await Promise.all(
      entries
        .filter((e) => e.isFile())
        .map(async (e) => {
          const full = path.join(e.parentPath ?? e.path, e.name);
          const s = await stat(full);
          return {
            path: path.relative(root, full).split(path.sep).join("/"),
            bytes: s.size,
          };
        })
    );
    return files.sort((a, b) => a.path.localeCompare(b.path));
  }
  const res = await get(`https://api.github.com/repos/${REPO}/git/trees/${encodeURIComponent(`${BRANCH}:${folder}`)}?recursive=1`);
  const tree = (await res.json()) as { tree: { path: string; type: string; size?: number }[] };
  return tree.tree.filter((t) => t.type === "blob").map((t) => ({ path: t.path, bytes: t.size }));
}

/** List the files in a vendored skill's folder. */
export function listFiles(skill: Skill): Promise<SkillFile[]> {
  const folder = skill.vendored_path!;
  const dir = localDir();
  const key = `${dir ?? "github"}:${folder}`;
  const hit = filesCache.get(key);
  if (hit && Date.now() - hit.at < CACHE_TTL_MS) return hit.files;
  // If a refresh fails, keep serving the previous copy; without one, let the next call retry.
  const files = fetchSkillFiles(folder, dir).catch((err) => {
    if (hit) return hit.files;
    filesCache.delete(key);
    throw err;
  });
  filesCache.set(key, { at: Date.now(), files });
  return files;
}

/** Read a file from a skill: this repo's copy when vendored, otherwise the upstream GitHub repo. */
export async function readSkillFile(skill: Skill, rel: string): Promise<{ text: string; url: string }> {
  let bytes: Buffer;
  let url: string;
  if (skill.vendored && skill.vendored_path) {
    const file = safeJoin(skill.vendored_path, rel);
    url = `https://github.com/${REPO}/blob/${BRANCH}/${encodePath(file)}`;
    bytes = await readRepoFile(file);
  } else if (skill.platform === "github" && skill.repo) {
    url = rawUrl(skill.repo, skill.commit_sha || "HEAD", safeJoin(skill.path || "", rel));
    bytes = Buffer.from(await (await get(url)).arrayBuffer());
  } else {
    throw new Error(`This skill isn't hosted on GitHub. Open it at ${skill.source_url}`);
  }
  if (bytes.subarray(0, 8000).includes(0)) throw new Error(`${rel} is a binary file. Open it at ${url}`);
  return { text: bytes.toString("utf8"), url };
}
