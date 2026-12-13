# Design Skills Collection — Plan

Goal (2026-12-12, Joe): collect 1,000+ of the best design-related AI agent skills from GitHub,
marketplaces, X, LinkedIn, blogs. Vendor public-GitHub skills into this repo; link-only for the rest.
Categorize by what they do.

## Decisions
- **Unit** = one skill (one SKILL.md, or one equivalent prompt/rule file for non-Claude formats). Count skills, not repos.
- **License gate**: this repo is PUBLIC. Vendor (copy files) only when the source repo has a license that
  permits redistribution (MIT, Apache-2.0, BSD-*, ISC, MPL-2.0, Unlicense, CC0, CC-BY*, 0BSD, Zlib, GPL/LGPL/AGPL with
  license file retained). Unlicensed repos → catalog link only (`vendored: false`, `reason: no-license`).
- **Layout**: `collected/<category>/<owner>__<repo>__<skill>/` (vendored skill folder + `SOURCE.md` with attribution, SHA, license).
  `catalog/skills.jsonl` = every skill (vendored or not). `catalog/README.md` generated index.
  The existing 30 first-party skills and `skills.yaml` are untouched.
- **Safety**: downloads treated as untrusted; never executed; fetched via GitHub API at pinned SHA.
- **Dedupe**: by normalized SKILL.md content hash; keep highest-starred source; others recorded as `duplicates`.
- **Relevance**: must be design-related (classified from name + description + path). Non-design dropped.

## Category enum (primary_category)
ui-quality, design-system, decks-presentations, video-motion, illustration, icons, typography, color,
branding-logo, image-generation, data-visualization, accessibility, ux-research, ux-writing,
design-tools (figma/sketch/penpot/canva), prototyping, handoff-spec, ux-audit-critique, 3d,
creative-coding, web-design (landing/sites), mobile-design, email-design, document-design (pdf/docx/print),
diagrams, social-graphics, design-review-qa, design-ops, product-design, game-art, photo-editing, other-design

## Record schema (catalog/skills.jsonl)
id, name, description, source_url, repo, path, commit_sha, stars, license, vendored, vendored_path,
primary_category, tags[], found_via, platform (github|marketplace|x|linkedin|web), content_hash, duplicates[]

## Done-condition
`python3 tools/stats.py` reports ≥1,000 unique design skills after dedupe + relevance filter, per-category
counts, vendored vs link-only, zero rows missing category or source_url.
**Falsifier**: padding with non-design / duplicate entries to hit 1,000 doesn't count.

## Revisions (same day, after first harvest)
- Recall far exceeded 1,000 (≈30k keyword-matched skills), so the deliverable became **tiered**:
  - **Best tier** (`catalog/skills.jsonl`): ranked by marketplace installs + repo stars + number of independent listing sites
    + SKILL.md substance; head confirmed design + categorized by Claude Haiku; max 30 per source repo. Permissive-licensed
    GitHub rows are vendored into `collected/<category>/`.
  - **Long tail** (`catalog/longtail.jsonl`): everything else that passed the keyword filter; link-only, unverified.
- Joe (2026-12-12): **no size cap** on vendored skills — copy each skill folder in full (binaries included), except files over
  GitHub's 50 MB push warning size.
- X/LinkedIn: WebFetch blocked (LinkedIn HTTP 999, X HTTP 402); browser scraping was denied by the permission classifier.
  Only 4 records came from those platforms; blog roundups/marketplaces carry the same skills.
- Falsifier run: refuter samples 100 best-tier rows; >10 not-design or miscategorized = not done.
