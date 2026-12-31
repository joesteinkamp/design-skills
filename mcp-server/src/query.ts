import { CATEGORIES, type Category, type Skill } from "./types.js";

export interface Filters {
  category?: Category[];
  repo?: string;
  license?: string;
  vendored?: boolean;
  min_quality?: number;
  min_stars?: number;
  min_installs?: number;
}

export function applyFilters(skills: Skill[], f: Filters): Skill[] {
  const repo = f.repo?.toLowerCase();
  const license = f.license?.toLowerCase();
  return skills.filter(
    (s) =>
      (!f.category?.length || f.category.includes(s.primary_category)) &&
      (!repo || s.repo?.toLowerCase() === repo || s.repo?.toLowerCase().split("/")[0] === repo) &&
      (!license || (s.license ?? "none").toLowerCase() === license) &&
      (f.vendored === undefined || s.vendored === f.vendored) &&
      (f.min_quality === undefined || (s.quality ?? 0) >= f.min_quality) &&
      (f.min_stars === undefined || (s.stars ?? 0) >= f.min_stars) &&
      (f.min_installs === undefined || (s.installs ?? 0) >= f.min_installs)
  );
}

const STOP = new Set("a an and are as at be by for from how i in into is it me my of on or that the this to use using want what when with skill skills".split(" "));
const stem = (w: string) => (w.length > 3 && w.endsWith("s") && !w.endsWith("ss") ? w.slice(0, -1) : w);
const words = (s: string) => s.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];

/**
 * Free-text search. Skills matching more of the query's words always rank higher; within that, rare words and
 * name matches count most, and the catalog's popularity score breaks near-ties.
 */
export function search(skills: Skill[], query: string): { skill: Skill; relevance: number; matched: number }[] {
  const all = [...new Set(words(query).map(stem))];
  const meaningful = all.filter((t) => !STOP.has(t));
  const terms = meaningful.length ? meaningful : all;
  if (!terms.length) return [];
  const df = terms.map(() => 0);
  const hits = skills.map((skill) => {
    const name = words(skill.name);
    const category = words(CATEGORIES[skill.primary_category] ?? "");
    const rest = words(`${skill.description ?? ""} ${skill.repo ?? ""}`);
    // Prefix matching from 3 letters up, so "animat" finds "animation" but "ui" doesn't find "uikit".
    const has = (field: string[], t: string) => field.some((w) => w === t || stem(w) === t || (t.length >= 3 && w.startsWith(t)));
    const weights = terms.map((t, i) => {
      const w = (has(name, t) ? 3 : 0) + (has(category, t) ? 1.5 : 0) + (has(rest, t) ? 1 : 0);
      if (w) df[i]++;
      return w;
    });
    return { skill, weights };
  });
  const idf = df.map((n) => Math.log(1 + skills.length / (n + 1)));
  return hits
    .filter((h) => h.weights.some(Boolean))
    .map(({ skill, weights }) => {
      const matched = weights.filter(Boolean).length / terms.length;
      const text = weights.reduce((sum, w, i) => sum + w * idf[i], 0) / terms.length;
      return { skill, matched, relevance: Math.round(text * (1 + skill.score / 30) * 100) / 100 };
    })
    .sort((a, b) => b.matched - a.matched || b.relevance - a.relevance);
}

export const SORTS = ["relevance", "score", "stars", "installs", "quality"] as const;

export function sortBy(skills: Skill[], key: Exclude<(typeof SORTS)[number], "relevance">): Skill[] {
  return [...skills].sort((a, b) => (b[key] ?? 0) - (a[key] ?? 0) || b.score - a.score);
}

export const GROUPS = ["category", "repo", "license", "quality", "platform", "listed_on", "reason"] as const;

function groupKeys(s: Skill, by: (typeof GROUPS)[number]): string[] {
  switch (by) {
    case "category": return [s.primary_category];
    case "repo": return [s.repo ?? s.site ?? "unknown"];
    case "license": return [s.license ?? "none"];
    case "quality": return [s.quality ? String(s.quality) : "unrated"];
    case "platform": return [s.platform ?? "unknown"];
    case "listed_on": return s.mentions?.length ? s.mentions : ["not listed"];
    case "reason": return [s.vendored ? "vendored" : s.reason ?? "link-only"];
  }
}

const median = (values: number[]) => {
  if (!values.length) return null;
  const v = [...values].sort((a, b) => a - b);
  const m = v.length >> 1;
  return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2;
};
const present = (skills: Skill[], k: "stars" | "installs" | "quality") => skills.map((s) => s[k]).filter((n): n is number => typeof n === "number" && n > 0);

export function stats(skills: Skill[]) {
  const quality = present(skills, "quality");
  return {
    skills: skills.length,
    vendored: skills.filter((s) => s.vendored).length,
    source_repos: new Set(skills.map((s) => s.repo).filter(Boolean)).size,
    avg_quality: quality.length ? Math.round((quality.reduce((a, b) => a + b, 0) / quality.length) * 100) / 100 : null,
    median_stars: median(present(skills, "stars")),
    median_installs: median(present(skills, "installs")),
    total_installs: present(skills, "installs").reduce((a, b) => a + b, 0),
  };
}

export function analyze(skills: Skill[], by: (typeof GROUPS)[number], topPerGroup: number) {
  const groups = new Map<string, Skill[]>();
  for (const s of skills) {
    for (const k of groupKeys(s, by)) {
      const rows = groups.get(k);
      if (rows) rows.push(s);
      else groups.set(k, [s]);
    }
  }
  return [...groups]
    .map(([group, rows]) => ({
      group,
      ...(by === "category" ? { label: CATEGORIES[group as Category] } : {}),
      share_pct: Math.round((rows.length / skills.length) * 1000) / 10,
      ...stats(rows),
      ...(topPerGroup ? { top: sortBy(rows, "score").slice(0, topPerGroup).map((s) => ({ name: s.name, id: s.id })) } : {}),
    }))
    .sort((a, b) => b.skills - a.skills || a.group.localeCompare(b.group));
}
