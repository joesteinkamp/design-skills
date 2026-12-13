# STATE — design skills collection (resume from here)

- Worktree: ../design-skills-claude, branch ai/claude (history squashed onto ai/design-skills-catalog for the PR).
- Harvest: tools/harvest.py search (code search -> scratch/repos.txt), tools/scan2.py (GraphQL meta + trees),
  tools/harvest.py fetch (raw SKILL.md -> scratch/skillmd). Build: tools/build.py, tools/run_judges.sh (judge2: Haiku then Sonnet), tools/finalize.py --vendor, tools/stats.py.
- Web/marketplace research outputs preserved in catalog/sources/.
- Decision (advisor, 2026-12-12): rank by installs/stars/mentions, LLM-confirm head, best tier >=1000 vendored
  (permissive only, frontmatter license checked), rest -> catalog/longtail.jsonl link-only. Cap ~30 per repo in best tier.
- Done: stats.py prints best-tier >=1000 LLM-confirmed + refuter sample of 100 with <=10 bad.

## Final state (2026-12-12, ~23:59 CT)
- Best tier: 1,383 design skills (catalog/skills.jsonl), confirmed + categorized by a body-aware Sonnet pass (judge3),
  near-duplicates removed, originals credited over re-hosts (age-checked), max 30 per source. 1,096 vendored in full under
  collected/<category>/ (permissive licenses only); 287 link-only.
- Long tail: 28,007 link-only entries (catalog/longtail.jsonl), keyword-classified, not individually verified.
- Refuter round 3 (fresh 100-row sample): 3 clearly bad, 15 borderline -> passes the <=10 bar.
- Gaps: round-2 repo scan stopped at ~1,300/4,974 (resume: MIN_STARS=3 python3 tools/scan2.py, then prune_cands, gfetch,
  build, tools/run_judges.sh, finalize --vendor, stats). X/LinkedIn mostly blocked (4 records).
- Headless `claude -p` must run outside the repo (JUDGE_CWD) or project hooks hang it.
- collected/ is ~1.4 GB; check GitHub size limits before pushing.

## Pre-PR licence pass (2026-12-13)
- Review found copyleft treated as permissive, compound frontmatter licences passing, nested component licences
  unchecked, LICENSE.upstream skipped when a component licence existed, 2 folders holding a mirror's copy, and 13
  long-tail rows with template-literal URLs. All fixed in tools/finalize.py; tools/stats.py now re-checks licence,
  attribution, URL scheme and orphans and exits 1 on failure.
- Copyleft (12), restrictive bundled licence (1: huashu-design stickers, PolyForm Shield) and proprietary-derived
  re-hosts (2: appautomaton/document-skills, siril9/presentation-skill reuse Anthropic pptx thumbnail.py) are link-only.
- Second review pass: frontmatter check is now an allowlist (fm_ok), the nested scan covers any licence-named file
  (caught axe-core.LICENSE = MPL, Noto/Arimo font copyright file naming GPL) and no longer flags the Unlicense.
  Known conservative false positive: kaomei/stickman-video-director (a guidance doc named *-license.md mentions
  non-commercial terms) stays link-only.
