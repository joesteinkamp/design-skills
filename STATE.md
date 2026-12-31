# STATE — design skills collection (resume from here)

- Harvest: scripts/harvest.py search (code search -> scratch/repos.txt), scripts/scan2.py (GraphQL meta + trees),
  scripts/harvest.py fetch (raw SKILL.md -> scratch/skillmd). Build: scripts/build.py, scripts/run_judges.sh (judge2: Haiku then Sonnet), scripts/finalize.py --vendor, scripts/stats.py.
- Web/marketplace research outputs preserved in data/sources/.
- Decision (advisor, 2026-12-12): rank by installs/stars/mentions, LLM-confirm head, best tier >=1000 vendored
  (permissive only, frontmatter license checked), rest -> index-all.json link-only. Cap ~30 per repo in best tier.
- Done: stats.py prints best-tier >=1000 LLM-confirmed + refuter sample of 100 with <=10 bad.

## Final state (2026-12-12, ~23:59 CT)
- Best tier: 1,383 design skills (catalog.json + external.json), confirmed + categorized by a body-aware Sonnet pass (judge3),
  near-duplicates removed, originals credited over re-hosts (age-checked), max 30 per source. 1,096 vendored in full under
  vendor/<owner>/<repo>/<skill>/ (permissive licenses only); 287 link-only.
- Long tail: 28,007 link-only entries (index-all.json), keyword-classified, not individually verified.
- Refuter round 3 (fresh 100-row sample): 3 clearly bad, 15 borderline -> passes the <=10 bar.
- Gaps: round-2 repo scan stopped at ~1,300/4,974 (resume: MIN_STARS=3 python3 scripts/scan2.py, then prune_cands, gfetch,
  build, scripts/run_judges.sh, finalize --vendor, stats). X/LinkedIn mostly blocked (4 records).
- Headless `claude -p` must run outside the repo (JUDGE_CWD) or project hooks hang it.
- vendor/ is ~690 MB on disk; check GitHub size limits before pushing.

## Pre-PR licence pass (2026-12-13)
- Review found copyleft treated as permissive, compound frontmatter licences passing, nested component licences
  unchecked, LICENSE.upstream skipped when a component licence existed, 2 folders holding a mirror's copy, and 13
  long-tail rows with template-literal URLs. All fixed in scripts/finalize.py; scripts/stats.py now re-checks licence,
  attribution, URL scheme and orphans and exits 1 on failure.
- Copyleft (12), restrictive bundled licence (1: huashu-design stickers, PolyForm Shield) and proprietary-derived
  re-hosts (2: appautomaton/document-skills, siril9/presentation-skill reuse Anthropic pptx thumbnail.py) are link-only.
- Second review pass: frontmatter check is now an allowlist (fm_ok), the nested scan covers any licence-named file
  (caught axe-core.LICENSE = MPL, Noto/Arimo font copyright file naming GPL) and no longer flags the Unlicense.
  Known conservative false positive: kaomei/stickman-video-director (a guidance doc named *-license.md mentions
  non-commercial terms) stays link-only.

## Catalog-only cleanup (2026-12-31)
- Repo now holds only the collection, laid out like dev-skills. The first-party skills, `skills.yaml`, `pipelines/`, `evals/`
  and `cli/` were removed; they are in git history at 5a675d28.
- `collected/<category>/<owner>__<repo>__<skill>` -> `vendor/<owner>/<repo>/<skill>` (contents unchanged), `tools/` -> `scripts/`,
  `catalog/sources/` -> `data/sources/`, `catalog/*.jsonl` -> `catalog.json`, `external.json`, `index-all.json`.

## MCP server (2026-12-31)
- `mcp-server/` (npm name `design-skills-mcp`) reads `catalog.json`, `external.json`, `index-all.json` and `vendor/` from `main` on
  GitHub, so moving those files or renaming their fields breaks published clients. New categories go in `mcp-server/src/types.ts` too.
