# Vector construction

## Editable source

Set the main contour and proportions before adding detail. Use consistent curves and corners across the Glyph. Connect stroke endpoints cleanly and keep the silhouette continuous where parts meet.
Keep shapes, masks, and clips editable when they help maintain the Glyph. Flatten the Export only when the consumer requires it.

## Host coordinates and stroke

For uniform scaling to the displayed SVG height, compute the effective rendered stroke as `stroke_width × use_size / viewBox_height`. Use the stroke width the wrapper applies and match the host's live-area padding. If the host uses transforms or a non-scaling stroke, measure in the Render.

- **Lucide.** A 24 × 24 `viewBox` with a 2-unit stroke renders at 1.33 px at 16 px Use size. A 1.5-unit stroke on a 16 × 16 grid renders heavier. Draw on the host grid or match 1.33 px and scale the live-area padding to the smaller grid. [Lucide design language](https://lucide.dev/contribute/icons/design-principles)
- **Radix and Heroicons.** For Radix, compare filled paths on a 15 × 15 grid, including the roughly 1 px stems at 15 px. For Heroicons, compare with the installed variant, such as 16 or 20 solid, or 24 outline. [Radix Icons](https://www.radix-ui.com/icons), [Heroicons](https://github.com/tailwindlabs/heroicons)
- **Phosphor duotone.** Match the host's secondary fill opacity.
- **Material Symbols.** Match the host font's optical size (`opsz`), weight (`wght`), and fill (`FILL`) at the intended Use size. [Material Symbols guide](https://developers.google.com/fonts/docs/material_symbols)
- **SF Symbols.** Match the displayed weight, baseline, and optical margins with a related symbol template. [SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols#Custom-symbols)

## Greenfield default

When no host icon system or stroke spec is given, default to a crisp, understated geometric baseline: `1.25` stroke on a `16 × 16` Master and `1.5` stroke on a `24 × 24` Master, clean `0°`/`45°`/`90°` structure with restrained corner rounding, open interior spacing (relieve tight intersections rather than crowding strokes), and equalized optical mass across siblings (scale solid discs and squares slightly inside the bounds and re-center rotated Glyphs).

## SVG geometry and paint

1. Set an explicit `viewBox` and use the host's caps, joins, and fill. Keep the painted bounds inside the family's optical safe area and canvas after stroke expansion and transforms.
2. Make interior cutouts transparent with path geometry or a mask that preserves transparency in the Export. On filled slashed Glyphs, prefer a single-sided cutout channel or a mask over hand-sliced double gaps.
3. If details merge or gaps close at a smaller Use size, draw a separate Master with more room between parts. If you need to decide which details to keep, follow the [landmark rule](design-principles.md).
4. Keep standalone Exports free of scripts, remote resources, embedded bitmaps, and host attributes such as `aria-hidden`.
5. If the Render shows a drawing defect, use [optical review](optical-review.md).

## Token paint, layers, and inline IDs

1. Use `currentColor` or the host's semantic CSS tokens. An SVG loaded through `<img>` cannot inherit the host text color. Use inline SVG, a sprite, or a painted variant as the consumer requires.
2. For duotone or hierarchical Glyphs, use `fill-opacity`, the host's secondary token, or the platform's layer settings.
3. For inline clips, masks, or gradients, scope each `id` and its references to the instance. Inspect repeated instances in the host for collisions.
