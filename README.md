# Design Skills Collection

<!-- summary:start -->
**1,383 curated design agent skills**, sorted into 30 categories:

- **1,096 vendored skills** from 497 public GitHub repos, in `vendor/`. Each is pinned to a commit and keeps its source repo's license.
- **287 link-only entries** that made the cut but aren't vendored, mostly because they have no license or one that isn't permissive.
- **28,007 more discovered skills** in `index-all.json` (links only, matched by keyword, mostly unreviewed).
<!-- summary:end -->

| Path | What it is |
|---|---|
| `catalog.json` | Vendored skills: name, description, category, quality, score, source URL, commit, license, stars, installs, mentions |
| `external.json` | Curated link-only entries, same fields, plus `reason` for why each isn't vendored |
| `index-all.json` | Everything else that passed the design keyword filter (raw discovery index) |
| `categories/*.md` | Browsable tables per category |
| `index.html` | Searchable browser for the catalog (open locally) |
| `vendor/<owner>/<repo>/<skill>/` | The skill folders themselves, each with a `SOURCE.md` and `LICENSE.upstream` |
| `data/sources/` | Marketplace, list and social research that feeds the ranking |
| `mcp-server/` | MCP server for querying the catalog from AI tools ([setup](#mcp-server)) |
| `scripts/` | The pipeline that built all of this ([how to rebuild](scripts/README.md)) |

## MCP Server

An [MCP](https://modelcontextprotocol.io/) server lets AI tools search, read and analyze the catalog directly. Ask things like:

- "Find the best skills for auditing color contrast, and compare the top three."
- "Which repos have the most high-quality accessibility skills?"
- "Read the top pitch deck skill and use its approach for my outline."
- "Suggest skills I can use live for auditing color contrast, and wait for me to confirm before staging one."
- "Where is the catalog thin? Break it down by category and quality."

### Setup

**Claude Code:**

```bash
claude mcp add design-skills --scope user -- npx --yes design-skills-mcp@latest
```

**OpenAI Codex CLI:**

```bash
codex mcp add design-skills -- npx --yes design-skills-mcp@latest
```

**Claude Desktop, Cursor, Windsurf, or any other MCP client**, in its MCP config file:

```json
{
  "mcpServers": {
    "design-skills": {
      "command": "npx",
      "args": ["--yes", "design-skills-mcp@latest"]
    }
  }
}
```

**From a clone**, without npm's published package:

```bash
cd mcp-server && npm install && npm run build
claude mcp add design-skills --scope user -- node "$PWD/dist/index.js"
```

### Tools

| Tool | Description |
|---|---|
| `list_categories` | Categories with skill counts. Start here. |
| `search_skills` | Search by text, category, source, license, quality, stars or installs, with sorting and paging. |
| `get_skill` | One skill's metadata, `SKILL.md` and file list. |
| `read_skill_file` | A reference, template or script that a skill ships. |
| `analyze_skills` | Counts, quality, stars and installs grouped by category, repo, license, quality, platform, listing site or vendoring reason, for the whole catalog or any filtered slice. |
| `suggest_skills` | Recommend pinned, permissively licensed vendored skills for a live task, with script/binary/reference inventory so the user can confirm before loading or staging. |
| `stage_skill` | Copy a confirmed vendored skill (including scripts and binary assets) into an auto-cleaned temporary directory. Requires `user_confirmed=true`. |
| `cleanup_staged_skills` | Delete one or all temporarily staged skill directories created during the session. |

Search and analysis cover the curated skills by default. Pass `include_long_tail=true` to add everything in `index-all.json`. `suggest_skills` recommends pinned, permissively licensed vendored skills with their file and script inventory for explicit user confirmation. `stage_skill` requires `user_confirmed=true` and writes only to an auto-cleaned temporary directory. The server never executes scripts or permanently installs skills.

## Categories

<!-- categories:start -->
| Category | Vendored | Link-only |
|---|---|---|
| [Video & motion](categories/video-motion.md) | 172 | 51 |
| [UI quality & frontend craft](categories/ui-quality.md) | 120 | 33 |
| [Decks & presentations](categories/decks-presentations.md) | 85 | 26 |
| [Diagrams & whiteboards](categories/diagrams.md) | 60 | 21 |
| [Accessibility](categories/accessibility.md) | 57 | 11 |
| [Design system adherence & tokens](categories/design-system.md) | 51 | 16 |
| [Web & landing pages](categories/web-design.md) | 53 | 14 |
| [UX audit, critique & review](categories/ux-audit-critique.md) | 56 | 9 |
| [Branding & logos](categories/branding-logo.md) | 53 | 6 |
| [3D & WebGL](categories/3d.md) | 54 | 4 |
| [Prototyping & wireframes](categories/prototyping.md) | 37 | 10 |
| [Image generation](categories/image-generation.md) | 36 | 6 |
| [Product & UX design](categories/product-design.md) | 27 | 9 |
| [Game art & sprites](categories/game-art.md) | 30 | 6 |
| [Handoff & design-to-code](categories/handoff-spec.md) | 20 | 10 |
| [Data visualization & dashboards](categories/data-visualization.md) | 22 | 8 |
| [Mobile design](categories/mobile-design.md) | 21 | 7 |
| [Social graphics & ad creatives](categories/social-graphics.md) | 20 | 3 |
| [Design tools (Figma, Canva, Penpot…)](categories/design-tools.md) | 15 | 7 |
| [Icons](categories/icons.md) | 16 | 5 |
| [Illustration](categories/illustration.md) | 13 | 6 |
| [UX research](categories/ux-research.md) | 17 | 2 |
| [Documents, PDFs & print](categories/document-design.md) | 12 | 3 |
| [Other design](categories/other-design.md) | 8 | 6 |
| [Typography](categories/typography.md) | 11 | 1 |
| [Color](categories/color.md) | 11 | 0 |
| [UX writing & content design](categories/ux-writing.md) | 8 | 3 |
| [Creative coding & generative art](categories/creative-coding.md) | 7 | 3 |
| [Photo & image editing](categories/photo-editing.md) | 2 | 1 |
| [Design ops & leadership](categories/design-ops.md) | 2 | 0 |
| **Total** | **1,096** | **287** |
<!-- categories:end -->

## How "best" was decided

1. **Discovery.** GitHub code and repo search, skill marketplaces (skills.sh, claude-plugins.dev, claudemarketplaces.com), awesome lists, blogs, X and LinkedIn. Collected 2026-12-12.
2. **Filter and dedupe.** A keyword filter keeps design-related skills. Originals beat re-hosts.
3. **Score.** Marketplace installs, repo stars, the number of independent sites listing the skill, and the substance of its `SKILL.md`, minus an aggregator penalty.
4. **Model review.** A model read each top-ranked skill, confirmed it is design work, and assigned its category and quality score.
5. **Balance.** At most 30 skills per source repo.
6. **License gate.** Only permissively licensed skills are vendored. The rest stay link-only.

The exact formula and license rules are in [`scripts/README.md`](scripts/README.md).

## Caveats

- **Third-party, untrusted content.** Read a skill, including any scripts it ships, before installing it. Bundled scripts have not been reviewed or executed.
- **Categories come from a model.** In an audit of a random 100 curated entries, 3 were clearly wrong and 15 were borderline.
- **X and LinkedIn coverage is thin**, because both mostly blocked collection.
- Stars, installs and mentions are popularity signals, not proof of quality.

## Licenses

Each vendored skill stays under its upstream license, included as `LICENSE.upstream` in its folder. By license:

<!-- licenses:start -->
MIT (939), Apache-2.0 (146), CC-BY-4.0 (4), CC0-1.0 (3), ISC (1), Unlicense (1), BSD-3-Clause (1), MIT-0 (1).
<!-- licenses:end -->
