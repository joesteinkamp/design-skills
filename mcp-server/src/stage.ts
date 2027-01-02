import { createHash } from "node:crypto";
import { existsSync, rmSync } from "node:fs";
import { mkdir, mkdtemp, realpath, rm, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { listFiles, readRepoFile, safeJoin, type ByteBudget, type SkillFile } from "./data.js";
import type { Skill } from "./types.js";

export const MAX_STAGE_FILES = 2000;
export const MAX_STAGE_BYTES = 100 * 1024 * 1024; // 100 MB
const DOWNLOAD_CONCURRENCY = 10;

const BOOKKEEPING = new Set(["SOURCE.md", "LICENSE.upstream"]);
const SCRIPT_EXTS = new Set([
  ".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".mts", ".cts",
  ".rb", ".pl", ".ps1", ".bat", ".cmd", ".php", ".lua",
]);
const BINARY_EXTS = new Set([
  ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".tif", ".tiff",
  ".pdf", ".ttf", ".otf", ".woff", ".woff2", ".eot",
  ".zip", ".tar", ".gz", ".tgz", ".7z",
  ".mp4", ".mov", ".webm", ".avi", ".mp3", ".wav", ".ogg",
  ".pptx", ".docx", ".xlsx", ".wasm", ".exe", ".dll", ".so", ".dylib", ".bin",
  ".blend", ".psd", ".ai", ".fig", ".sketch", ".icns",
]);
const DOC_EXTS = new Set([".md", ".mdx", ".txt", ".rst"]);
const NON_SCRIPT_NAMES = new Set([
  "LICENSE", "NOTICE", "VERSION", "README", "CHANGELOG", "AUTHORS", "COPYING",
]);

export interface FileClassification {
  total_files: number;
  total_bytes: number;
  scripts: string[];
  binaries: string[];
  references: string[];
  other: string[];
}

/** Partition a skill's file listing into scripts, binaries, references, and other payload files. */
export function classifyFiles(files: SkillFile[]): FileClassification {
  const scripts: string[] = [];
  const binaries: string[] = [];
  const references: string[] = [];
  const other: string[] = [];
  let totalBytes = 0;

  for (const f of files) {
    totalBytes += f.bytes ?? 0;
    const rel = f.path.replaceAll("\\", "/");
    if (BOOKKEEPING.has(rel)) continue;

    const segments = rel.split("/");
    const base = segments[segments.length - 1];
    const ext = path.posix.extname(base).toLowerCase();
    const inScriptDir = segments
      .slice(0, -1)
      .some((s) => s.toLowerCase() === "scripts" || s.toLowerCase() === "bin");
    const isSkillMd = rel.toLowerCase() === "skill.md";

    if (
      SCRIPT_EXTS.has(ext) ||
      (!ext && inScriptDir && !base.startsWith(".") && !NON_SCRIPT_NAMES.has(base.toUpperCase()))
    ) {
      scripts.push(rel);
    } else if (BINARY_EXTS.has(ext)) {
      binaries.push(rel);
    } else if (DOC_EXTS.has(ext) && !isSkillMd && !base.toUpperCase().startsWith("LICENSE")) {
      references.push(rel);
    } else if (!isSkillMd) {
      other.push(rel);
    }
  }

  return {
    total_files: files.length,
    total_bytes: totalBytes,
    scripts,
    binaries,
    references,
    other,
  };
}

// Single process-level exit hook shared across all Stager instances to prevent listener leaks.
const activeRoots = new Set<string>();
let exitHookInstalled = false;

function cleanupRootSync(root: string): void {
  try {
    rmSync(root, { recursive: true, force: true });
  } catch {
    // Best-effort cleanup on exit.
  }
  activeRoots.delete(root);
}

function installExitHook(): void {
  if (exitHookInstalled) return;
  exitHookInstalled = true;
  process.once("exit", () => {
    for (const root of [...activeRoots]) cleanupRootSync(root);
  });
}

function folderNameFor(skill: Skill): string {
  const slug =
    skill.name
      .toLowerCase()
      .replace(/[^a-z0-9._-]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 48) || "skill";
  const hash = createHash("sha256").update(skill.id).digest("hex").slice(0, 8);
  return `${slug}-${hash}`;
}

export interface StagedSkill {
  id: string;
  name: string;
  license: string | null;
  commit: string | null;
  source_url: string;
  staged_dir: string;
  skill_md_path: string | null;
  files_count: number;
  files: string[];
  total_bytes: number;
  scripts: string[];
  binary_count: number;
  references: string[];
}

export class Stager {
  private sessionRoot: string | null = null;
  private sessionRootPromise: Promise<string> | null = null;
  private staged = new Map<string, StagedSkill>();
  private pending = new Map<string, Promise<StagedSkill>>();

  private ensureSessionRoot(): Promise<string> {
    if (this.sessionRoot && existsSync(this.sessionRoot)) {
      return Promise.resolve(this.sessionRoot);
    }
    if (this.sessionRootPromise) return this.sessionRootPromise;
    const creating = (async () => {
      const rawRoot = await mkdtemp(path.join(os.tmpdir(), "design-skills-"));
      const root = await realpath(rawRoot);
      installExitHook();
      activeRoots.add(root);
      this.sessionRoot = root;
      return root;
    })().finally(() => {
      if (this.sessionRootPromise === creating) this.sessionRootPromise = null;
    });
    this.sessionRootPromise = creating;
    return creating;
  }

  private async removeRootIfEmpty(): Promise<void> {
    if (this.staged.size === 0 && this.pending.size === 0 && this.sessionRoot) {
      const root = this.sessionRoot;
      this.sessionRoot = null;
      this.sessionRootPromise = null;
      await rm(root, { recursive: true, force: true }).catch(() => {});
      activeRoots.delete(root);
    }
  }

  async stage(skill: Skill): Promise<{ entry: StagedSkill; already_staged: boolean }> {
    if (!skill.vendored || !skill.vendored_path) {
      throw new Error(`Skill "${skill.id}" is not vendored and cannot be staged locally.`);
    }

    const key = skill.id.toLowerCase();
    const existing = this.staged.get(key);
    if (existing) {
      if (existsSync(existing.staged_dir)) return { entry: existing, already_staged: true };
      this.staged.delete(key);
    }

    const inFlight = this.pending.get(key);
    if (inFlight) {
      const entry = await inFlight;
      return { entry, already_staged: true };
    }

    const work = this.performStage(skill, key).finally(async () => {
      this.pending.delete(key);
      await this.removeRootIfEmpty();
    });
    this.pending.set(key, work);
    const entry = await work;
    return { entry, already_staged: false };
  }

  private async performStage(skill: Skill, key: string): Promise<StagedSkill> {
    const vendoredPath = skill.vendored_path!;
    const files = await listFiles(skill);
    if (files.length > MAX_STAGE_FILES) {
      throw new Error(
        `Skill "${skill.id}" has ${files.length} files, exceeding the staging limit of ${MAX_STAGE_FILES}.`
      );
    }
    const knownBytes = files.reduce((sum, f) => sum + (f.bytes ?? 0), 0);
    if (knownBytes > MAX_STAGE_BYTES) {
      throw new Error(
        `Skill "${skill.id}" is ${knownBytes} bytes, exceeding the staging limit of ${MAX_STAGE_BYTES} bytes.`
      );
    }

    const root = await this.ensureSessionRoot();
    const skillDir = path.resolve(root, folderNameFor(skill));
    if (!skillDir.startsWith(root + path.sep)) {
      throw new Error(`Invalid staging path for skill "${skill.id}".`);
    }

    const items = files.map((f) => {
      const repoFile = safeJoin(vendoredPath, f.path);
      const destRel = safeJoin("", f.path);
      const destPath = path.resolve(skillDir, destRel);
      if (!destPath.startsWith(skillDir + path.sep)) {
        throw new Error(`Invalid destination path: ${f.path}`);
      }
      return { repoFile, destPath };
    });

    try {
      const dirs = new Set<string>([skillDir]);
      for (const item of items) dirs.add(path.dirname(item.destPath));
      await Promise.all([...dirs].map((dir) => mkdir(dir, { recursive: true })));

      let nextIndex = 0;
      let writtenBytes = 0;
      let aborted: unknown = null;
      const budget: ByteBudget = { used: 0, limit: MAX_STAGE_BYTES };

      const worker = async () => {
        while (aborted === null) {
          const i = nextIndex++;
          if (i >= items.length) return;
          const item = items[i];
          try {
            const buf = await readRepoFile(item.repoFile, budget);
            writtenBytes += buf.length;
            await writeFile(item.destPath, buf);
          } catch (err) {
            aborted = err;
            return;
          }
        }
      };

      const poolSize = Math.min(DOWNLOAD_CONCURRENCY, Math.max(1, items.length));
      await Promise.all(Array.from({ length: poolSize }, () => worker()));
      if (aborted !== null) throw aborted;

      const classified = classifyFiles(files);
      const skillMd = files.find((f) => f.path.toLowerCase() === "skill.md");
      const entry: StagedSkill = {
        id: skill.id,
        name: skill.name,
        license: skill.license ?? null,
        commit: skill.commit_sha ?? null,
        source_url: skill.source_url,
        staged_dir: skillDir,
        skill_md_path: skillMd ? path.join(skillDir, skillMd.path) : null,
        files_count: files.length,
        files: files.map((f) => f.path),
        total_bytes: writtenBytes,
        scripts: classified.scripts,
        binary_count: classified.binaries.length,
        references: classified.references,
      };
      this.staged.set(key, entry);
      return entry;
    } catch (err) {
      await rm(skillDir, { recursive: true, force: true }).catch(() => {});
      throw err;
    }
  }

  list(): StagedSkill[] {
    return [...this.staged.values()];
  }

  async cleanup(
    ref?: string
  ): Promise<{ removed: string[]; remaining: string[]; message?: string } | { error: string }> {
    if (!ref?.trim()) {
      const removed = [...this.staged.values()].map((s) => s.id);
      const root = this.sessionRoot;
      this.staged.clear();
      this.sessionRoot = null;
      this.sessionRootPromise = null;
      if (root) {
        await rm(root, { recursive: true, force: true });
        activeRoots.delete(root);
      }
      return { removed, remaining: [] };
    }

    const needle = ref.trim().toLowerCase();
    let target = this.staged.get(needle);
    if (!target) {
      const matches = [...this.staged.values()].filter((s) => s.name.toLowerCase() === needle);
      if (matches.length > 1) {
        const list = matches.map((s) => `- ${s.id}`).join("\n");
        return {
          error: `${matches.length} staged skills are named "${ref}". Call again with one of these ids:\n${list}`,
        };
      }
      target = matches[0];
    }

    if (!target) {
      return {
        removed: [],
        remaining: this.list().map((s) => s.id),
        message: `No staged skill matched "${ref}".`,
      };
    }

    await rm(target.staged_dir, { recursive: true, force: true });
    this.staged.delete(target.id.toLowerCase());
    await this.removeRootIfEmpty();
    return { removed: [target.id], remaining: this.list().map((s) => s.id) };
  }

  cleanupSync(): void {
    const root = this.sessionRoot;
    this.staged.clear();
    this.sessionRoot = null;
    this.sessionRootPromise = null;
    if (root) cleanupRootSync(root);
  }
}
