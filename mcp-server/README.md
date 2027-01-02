# design-skills-mcp

MCP server for the [Design Skills Collection](https://github.com/joesteinkamp/design-skills): search, read and analyze curated design agent skills from any AI tool.

Setup and tool docs are in the [main README](https://github.com/joesteinkamp/design-skills#mcp-server).

## Development

```bash
npm install
npm test        # builds, then tests against this checkout
```

Data is read from GitHub (`main`) and cached for an hour. Set `DESIGN_SKILLS_DIR` to a local clone to read from disk instead. Optionally set `GITHUB_TOKEN` or `GH_TOKEN` for higher GitHub API rate limits when listing skill files remotely. Temporarily staged skills (`stage_skill`) are written under the OS temp directory and cleaned up automatically when the server exits (or on demand with `cleanup_staged_skills`).

## Publishing

```bash
npm version patch   # skip for the first release
npm publish
```
