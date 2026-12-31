# Delivery and maintenance

## Host pipelines and source of truth

Trace the asset the consumer loads back to the authoritative Editable source. Look for the Figma artwork that supplies the export, a source `.svg`, a sprite source, or an Asset Catalog. Edit the source and regenerate `.tsx` or font outputs through the host pipeline so the next sync retains the change.

Match the consumer's wrapper props, such as `size`, `strokeWidth`, and `className`. Preserve its semantic token contract, sprite IDs, or platform template conventions, such as SF Symbols. For paint and inline references, use [vector construction](vector-construction.md#token-paint-layers-and-inline-ids).

## Package the Exports

1. Use the consumer's supported formats, stable identifiers, imports, and variant conventions. If the target requires a font, keep codepoints independent of file order.
2. Record how to regenerate the Exports and keep generated files distinct from their Editable source.
3. For a set, maintain a Registry of stable IDs, asset paths, supported variants, Bindings, and aliases. List only the combinations that exist. Give each alias a reason and verify that each Binding resolves to a canonical ID.
4. For a single Glyph, provide the Export and a usage note when those meet the request. Add a Manifest or Gallery when the consumer or review scope needs it. Preserve source attribution and licenses for reused artwork.

## Validate the consumer

1. Compare requested Glyphs and variants with the emitted package. Resolve IDs, imports, and paths against the output the consumer loads. If integrating a change, trace the affected call sites to the shared asset and check for stale copies.
2. For SVG, use [vector construction](vector-construction.md#svg-geometry-and-paint) to check the generated files in the target renderer.
3. For fonts, use the target compiler and inspect the emitted formats, family and style names, codepoint map, bounds, baseline, and advance widths. Compare the delivered Glyphs in a text run at Use size.
4. Run the consumer build when available. For visual evidence, apply the [Visual pass gate](review-loop.md#visual-pass) to the emitted package. Record consumer checks and visual results separately.

## Preserve compatibility in a migration

1. Take a read-only inventory of the old IDs, filenames, import paths, variants, and codepoints used by consumers.
2. Map each old entry to a replacement or an explicit retirement. Keep aliases or retirement entries where consumers depend on them. Check aliases for cycles and ambiguity.
3. Verify that each replacement preserves its Concept. Compare old and new Exports beside the same labels. Never reassign an existing ID or codepoint to a different Concept.
4. For a plan-only request, return the map and open checks. For a migration, compare the emitted map with the old contract. Search for unresolved imports and build the affected consumer when available. Record deliberate removals and compatibility gaps before replacing the old package.

## Hand off

Give the Export and Editable source locations, supported variants, regeneration instructions, and the migration map when applicable. Include the Renders and check results you collected, with unresolved conditions. For rule status or Acceptance, use [system decisions](system-decisions.md#rule-status).
