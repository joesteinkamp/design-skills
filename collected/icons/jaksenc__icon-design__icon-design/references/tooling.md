# Local SVG tools

Use Python 3.10 or later. These command forms assume you are in the icon-design skill directory.

```sh
python3 scripts/icon_tool.py check <manifest.json>
python3 scripts/icon_tool.py gallery <inputs...> --out <output.html> [--neighbors <paths...>] [--baseline <paths...>] [--size <px>] [--sizes <csv>] [--font-family <css>]
python3 scripts/icon_tool.py audit <inputs...> [--use-size <px>] [--neighbors <paths...>] [--baseline <paths...>] [--strict]
```

## Check a Manifest

- Use a JSON object with integer `version` set to 1 and a nonempty `icons` array. The optional `concepts` object records Bindings to canonical IDs.
- Give each icon a lowercase ID that starts with a letter and uses letters, digits, or hyphens. Optional `aliases`, `tags`, and `parts` are arrays of nonempty strings.
- Give each icon a nonempty `variants` array. Each variant needs a positive integer Master `size`, a nonempty `style`, and an SVG `file`. Use paths relative to the Manifest for portability. Use optional `use_sizes` to record known Use sizes as positive integers.
- Keep the Manifest in a dedicated directory. File paths and symlinks must resolve inside it. Register every SVG under it, including uppercase extensions. See the [example Manifest](../examples/basic/icons.json).
- The checker reports duplicate JSON keys, case-insensitive ID or alias collisions, duplicate size and style combinations within a Glyph, unresolved Bindings, missing or unregistered SVGs, and unsupported SVG files. It prints JSON with `ok`, `variants`, and `errors`. Exit code 0 indicates success. A reported check failure returns 1.

### SVGs supported by check and gallery

Use self-contained paths, basic shapes, and groups with supported presentation attributes. The checker parses XML and requires an SVG namespace, four finite `viewBox` values with positive dimensions, at least one drawing element, and nonempty path data. It rejects scripts, embedded resources, links, styles, IDs, definitions, masks, clips, and filters.

For richer SVGs, use the consumer's pipeline. The checker does not parse path grammar, validate all numeric attributes, calculate painted bounds, or establish visibility, font compatibility, or accessibility.

## Gallery

Pass one Manifest, or pass loose `.svg` files and directories. Use a new `--out` path. The command refuses to overwrite an existing file.

For loose SVGs, pass host-library or repo paths to `--neighbors` or its alias `--baseline`. The Gallery renders those Glyphs first, with a subtle divider before the candidates in each Light and Dark family row.

Open the generated HTML in a browser. Search by ID, alias, Concept, tag, or part. Filter by style and select a shared display size to compare Masters. The Light and Dark panels each start with a horizontal family row, followed by the same variants beside editable sample text. Use **Squint (blur)** to compare perceived optical mass at the selected display size. Open details for diagnostic sizes and a 96 px enlargement.

Set the initial display size with `--size`. The default diagnostic sizes are 12, 16, 20, 24, and 32 CSS px. Override them with `--sizes` using integers from 1 through 256. The selected size sets the SVG height and text size. SVG width follows the `viewBox` ratio. The text uses regular weight and a local font stack set by `--font-family`. Use the product when the text needs a different size or weight.

To verify the rendered Exports, apply the [Visual pass gate](review-loop.md#visual-pass).

## Audit

Pass standalone `.svg` files, component files, or directories. The audit inspects bounded inline `<svg>` blocks in `.tsx`, `.jsx`, `.html`, `.htm`, `.vue`, and `.svelte`. It skips dynamic JSX and template expressions. Use the product to inspect SVGs that depend on runtime values.

Use `--use-size` to compare effective stroke at a shared display size. Pass `--neighbors` or `--baseline` to use existing host assets as reference metrics. The report shows the `viewBox` and effective stroke for each inspected SVG. The full audit applies to targets. For neighbors, only read failures, SVG parse errors, invalid SVG roots, and missing or invalid `viewBox` values cause exit 1. For the stroke calculation, see [host coordinates and stroke](vector-construction.md#host-coordinates-and-stroke).

| Result | Findings |
| --- | --- |
| Error, exit 1 | Read failure, broken XML, DTD or entity declarations, invalid SVG root, missing or invalid `viewBox`, empty drawing, `<script>`, `<foreignObject>`, or external `http:`, `https:`, or `data:` references in links or CSS `url()` values |
| Advisory, exit 0 unless `--strict` | `hardcoded-color`, `opaque-white-cutout`, `duplicate-svg-id`, `svg-id`, or `stroke-weight-outlier` (more than 15% at `--use-size`) |

Treat advisories as leads to check against the host rules. An audit can show asset risks before a [Visual pass](review-loop.md#visual-pass).
