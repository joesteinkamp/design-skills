import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { after, before, test } from "node:test";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { createServer } from "../dist/server.js";
import { safeJoin } from "../dist/data.js";
import { CATEGORIES } from "../dist/types.js";

const root = fileURLToPath(new URL("../../", import.meta.url));
process.env.DESIGN_SKILLS_DIR = root; // test against this checkout, not GitHub
const rows = (f) => JSON.parse(readFileSync(root + f, "utf8"));
const catalog = rows("catalog.json");
const external = rows("external.json");

const client = new Client({ name: "test", version: "0" });
const raw = (name, args = {}) => client.callTool({ name, arguments: args });
const call = async (name, args) => {
  const res = await raw(name, args);
  assert.ok(!res.isError, res.content[0].text);
  return JSON.parse(res.content[0].text);
};

before(async () => {
  const [a, b] = InMemoryTransport.createLinkedPair();
  await Promise.all([createServer().connect(a), client.connect(b)]);
});
after(() => client.close());

test("category labels match scripts/stats.py", () => {
  const block = readFileSync(root + "scripts/stats.py", "utf8").match(/LABEL = \{([\s\S]*?)\n\}/)[1];
  const py = Object.fromEntries([...block.matchAll(/"([^"]+)": "([^"]+)"/g)].map((m) => [m[1], m[2]]));
  assert.deepEqual({ ...CATEGORIES }, py);
});

test("list_categories counts every curated skill", async () => {
  const r = await call("list_categories");
  assert.equal(r.total_skills, catalog.length + external.length);
  assert.equal(r.categories.reduce((n, c) => n + c.skills, 0), r.total_skills);
});

test("search ranks relevant skills first and pages", async () => {
  const r = await call("search_skills", { query: "wcag accessibility audit", limit: 5 });
  assert.equal(r.count, 5);
  assert.ok(r.skills.filter((s) => s.category === "accessibility").length >= 4);
  const next = await call("search_skills", { query: "wcag accessibility audit", limit: 5, offset: 5 });
  assert.ok(!next.skills.some((s) => r.skills.some((p) => p.id === s.id)));
});

test("filters and sort compose", async () => {
  const r = await call("search_skills", { category: ["icons", "color"], license: "mit", min_quality: 3, vendored: true, sort: "stars", limit: 100 });
  const want = catalog.filter((s) => ["icons", "color"].includes(s.primary_category) && s.license === "MIT" && s.quality >= 3);
  assert.equal(r.total, want.length);
  assert.ok(r.skills.every((s, i, a) => i === 0 || a[i - 1].stars >= s.stars));
});

test("the long tail is opt-in", async () => {
  const curated = await call("search_skills", { query: "figma" });
  const all = await call("search_skills", { query: "figma", include_long_tail: true });
  assert.ok(all.total > curated.total * 3);
  assert.ok(curated.skills.every((s) => s.curated));
});

test("get_skill returns SKILL.md, files and paging", async () => {
  const s = catalog[0];
  const r = await call("get_skill", { skill: s.id, max_chars: 500 });
  const text = readFileSync(`${root}${s.vendored_path}/SKILL.md`, "utf8");
  assert.equal(r.skill_md.content, text.slice(0, 500));
  assert.equal(r.skill_md.next_offset, 500);
  assert.ok(r.files.some((f) => f.path === "SKILL.md"));
});

test("ambiguous and unknown names explain what to do", async () => {
  const counts = new Map();
  for (const s of [...catalog, ...external]) counts.set(s.name, (counts.get(s.name) ?? 0) + 1);
  const dup = [...counts].find(([, n]) => n > 1)[0];
  const many = await raw("get_skill", { skill: dup });
  assert.ok(many.isError && /Call again with one of these ids/.test(many.content[0].text));
  const none = await raw("get_skill", { skill: "no-such-skill-xyz" });
  assert.ok(none.isError && /search_skills/.test(none.content[0].text));
});

test("read_skill_file stays inside the skill folder", async () => {
  const id = catalog[0].id;
  assert.match((await call("read_skill_file", { skill: id, file: "SOURCE.md" })).content, /Upstream/);
  for (const file of ["../../../../README.md", "/etc/passwd", "a/../../x", "..\\x"]) {
    const r = await raw("read_skill_file", { skill: id, file });
    assert.ok(r.isError && /Invalid file path/.test(r.content[0].text), file);
  }
  assert.throws(() => safeJoin("", "../x"));
  assert.equal(safeJoin("", "SKILL.md"), "SKILL.md");
});

test("analyze_skills totals add up", async () => {
  const r = await call("analyze_skills", { group_by: "license", limit: 100 });
  assert.equal(r.groups.reduce((n, g) => n + g.skills, 0), catalog.length + external.length);
  const mit = r.groups.find((g) => g.group === "MIT");
  assert.equal(mit.vendored, catalog.filter((s) => s.license === "MIT").length);
  assert.equal(mit.top.length, 3);
});
