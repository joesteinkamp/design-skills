# Collection tools

Pipeline that built `catalog/` and `collected/`. Requires an authenticated `gh` CLI and (for judging) the `claude` CLI.
All intermediate data goes to `scratch/` (gitignored). Downloaded skill content is treated as untrusted: it is
parsed as text, never executed.

| Step | Command | What it does |
|---|---|---|
| 1 | `python3 tools/harvest.py search` | Sharded GitHub code search (`filename:SKILL.md` × ~150 design keywords) + repo/topic search → `scratch/repos.txt` |
| 2 | `python3 tools/scan2.py` | Adds `scratch/extra_repos_*.txt` (marketplace/list/social repos), batched GraphQL metadata, one tree call per repo → every SKILL.md path |
| 3 | `python3 tools/prune_cands.py` | Chooses what to fetch: everything in repos with ≤30 skills; design-named folders in bigger ones; skips mega re-host registries |
| 4 | `python3 tools/gfetch.py` | Fetches SKILL.md texts via batched GraphQL blob reads |
| 5 | `python3 tools/build.py` | Keyword prefilter (`classify.py`), dedupe (originals beat re-hosts), joins marketplace installs/mentions from `catalog/sources/`, scores → `scratch/pool.jsonl` |
| 6 | `tools/run_judges.sh` | Two body-aware passes with `tools/judge2.py` (`claude -p --tools ""`): Claude Haiku as a cheap prefilter, then Claude Sonnet on what Haiku didn't reject. The Sonnet verdicts (`scratch/judge3_cache.jsonl`) decide the best tier; per-repo cap 30; cached and resumable. (`tools/judge.py` is the older description-only Haiku pass; its verdicts only exclude rows.) |
| 7 | `python3 tools/finalize.py --vendor` | Writes `catalog/skills.jsonl` (best tier) and `catalog/longtail.jsonl`; vendors permissively licensed best-tier skills into `collected/<category>/`; refuses to prune `collected/` if fewer than 500 rows would stay vendored |
| 8 | `python3 tools/stats.py` | Counts, integrity checks, renders `catalog/README.md` and `catalog/index.html` |

**Score** = 2·log10(installs+1) + log10(stars+1) + 1.5·(number of independent listing sites) + 0.5·log10(SKILL.md length) + small duplicate-count bonus − aggregator penalty.

**Vendoring rule** (this repo is public): copy a skill only when
- the upstream repo's licence is permissive (MIT, MIT-0, Apache-2.0, BSD-2/3-Clause, ISC, 0BSD, Zlib, BSL-1.0, Unlicense, WTFPL, CC0, CC-BY 3.0/4.0, BlueOak). Copyleft (GPL, LGPL, AGPL, MPL, EPL, EUPL, CC-BY-SA) stays link-only;
- the skill's own frontmatter `license:` is made only of permissive identifiers, joiners and "see LICENSE" pointers — an allowlist, so "Proprietary", "Complete terms in LICENSE.txt", "AGPL-3.0; assets: BUSL-1.1", "MIT; no commercial use" or "MIT. Apple content is © Apple" stay link-only;
- no licence-named file anywhere inside the skill folder (LICENSE, NOTICE, COPYING, `axe-core.LICENSE`, `THIRD_PARTY_LICENSES.txt`…) names restrictive or copyleft terms (PolyForm, BUSL, Commons Clause, Elastic, SSPL, non-commercial, no-derivatives, GPL family, MPL, proprietary);
- the repo is not on the short `DERIVED_FROM_PROPRIETARY` list (re-hosts found reusing proprietary code under a new licence).

The whole skill folder is copied, binaries included (files over 50 MB are skipped and named in `SOURCE.md`). Each vendored folder gets `SOURCE.md` (upstream URL, pinned commit, licence) and the repository's licence as `LICENSE.upstream`. `tools/stats.py` re-checks all of this and exits 1 if any vendored folder fails.
