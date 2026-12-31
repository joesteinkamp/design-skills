# Export

Export is manual. Produce PNG, SVG or PDF only when the user asks. The render-and-look preview (SKILL.md §9) is not an export: write it to a temporary folder.

## Tool

```bash
python3 <skill-dir>/scripts/export.py <file.drawio> <out.png|out.svg|out.pdf|out.jpg> [--scale 2] [--page 1] [--transparent]
```

It calls the draw.io desktop CLI (`drawio -x -f <fmt>`). The format comes from the extension. Pages are numbered from 1.

| Format | Notes |
|---|---|
| PNG | `--scale 2` for docs and slides, `--scale 1` for the preview. `--transparent` drops the page fill, but the locked paper rect still paints. Delete that cell for a truly transparent PNG. |
| SVG | Vector text. Fonts are referenced by name, not embedded, so a viewer without the font substitutes. Labels must be `html=0` (the library does this), or they export as foreignObject or images. |
| PDF | `--crop` to the page. Vector paths and selectable text. |

## Availability

- `export.py` looks for draw.io in this order: the `DRAWIO` environment variable, `drawio` or `draw.io` on PATH, then the standard install folders on Windows and macOS. Without it, deliver the `.drawio` file and say that no export was made.
- On Linux servers, the CLI needs a display or `xvfb-run`. The script passes `--no-sandbox`.
- Fonts must be installed (`check_profile.py` checks them). Export silently substitutes missing families. Name the substitution in the report.

## Sizing

The page size is the canvas (`Diagram(slug, W, H)`). Pixel size is canvas × scale. For an exact frame (a slide or OG card), pick the canvas from the size presets in [output-spec.md](output-spec.md) and export at the matching scale.

## Theming exported SVG for a site

A docs site that themes diagrams through CSS variables can post-process the exported SVG: map each profile hex to a variable, and strip `font-family` so the site font applies. To keep mono text in its family, put a class on its group.
