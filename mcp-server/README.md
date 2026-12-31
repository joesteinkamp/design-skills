# design-skills-mcp

MCP server for the [Design Skills Collection](https://github.com/joesteinkamp/design-skills): search, read and analyze curated design agent skills from any AI tool.

Setup and tool docs are in the [main README](https://github.com/joesteinkamp/design-skills#mcp-server).

## Development

```bash
npm install
npm test        # builds, then tests against this checkout
```

Data is read from GitHub (`main`) and cached for an hour. Set `DESIGN_SKILLS_DIR` to a local clone to read from disk instead.

## Publishing

```bash
npm version patch   # skip for the first release
npm publish
```
