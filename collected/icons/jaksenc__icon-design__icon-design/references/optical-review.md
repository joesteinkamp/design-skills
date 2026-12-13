# Optical review

Locate the symptom before changing geometry. Compare the part with its counterpart in related Glyphs.

## Joins and curves

- At a line-to-circle join, inspect the opening for a line endpoint beyond the intended contour. Shorten the intruding segment.
- If an arrow-to-arc join forms a dark knot, inspect the overlap and turn. Remove a doubled segment or smooth the turn.
- In nested curves, trace each contour through every turn. Adjust local curvature or spacing where contours crowd.
- At a dark corner, look for overlapping strokes, an acute rim turn, or a tiny stubby overhang. Relieve the turn, add a short shoulder, or remove the stubby shelf before changing the weight of the whole Glyph.

For diagnostic enlargements of these failures, see the [join and curve study](../examples/joins-and-curves.html).

## Real openings

1. If a gap looks tight, measure between the closest painted edges after stroke expansion.
2. If the gap closes in the Render, shorten the intruding part, simplify the detail, or open the contour. Preserve the intended silhouette and mark.
3. Inspect the opening on two contrasting backgrounds. If paint hides either surface, make a [transparent cutout](vector-construction.md#svg-geometry-and-paint).

For a controlled gap comparison and a transparent filled counter, see the [refinement study](../examples/refinement-study.html).

## Perceived weight and proportion

| Symptom | Inspect | Fix |
| --- | --- | --- |
| Glyph looks too small | Visible area and proportions beside siblings | Adjust the bounds while preserving the subject's proportions |
| Glyph appears off-center | Distribution of ink and endpoints in the slot | Move the Glyph within the same slot beside text |
| Compound Glyph feels lopsided, heavy, or disconnected | Ink distribution, modifier size, and gaps | Rebalance the silhouette and modifier. |
| Filled variant looks heavy | Painted bounds beside the outline variant and meaningful interior marks | Adjust the bounds if needed. Keep simple silhouettes solid. Cut only meaningful marks and leave enough body to read as a solid shape. |
| Dot looks weak or too heavy | Isolated or attached dots with the same role | Change the dot size and compare equivalent marks |
| Interior detail looks cramped or out of voice | Spacing, stroke, and fill beside related Glyphs | Open the gap or match the host's stroke and fill |
| Diagonal looks ragged | Stroke alignment, density, and zoom | Compare the relevant display conditions before changing the angle |

Use the enlarged Render to find the cause. Judge the effect at Use size on the intended backgrounds.

For a family extension, use [`gallery --neighbors`](tooling.md#gallery) with loose SVGs to compare the candidate beside host-library or repo Glyphs. Inspect Light and Dark family rows at Use size with and without the Gallery's Squint (blur) setting. Look for uneven optical mass or Glyphs outside the optical safe area. For a recurring part, compare all affected Glyphs and record the reason for any local exception.
