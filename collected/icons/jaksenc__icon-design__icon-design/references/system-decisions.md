# System decisions

## Family contract

Record only fields the current work needs. Inspect the product labels, states, and Registry before adding Bindings.

**Reverse-engineer an undocumented set.** Sample 6–10 representative SVGs from the repo or host library. Run `icon_tool.py audit` with the sample paths and `--use-size <px>`. Record the **observed** `viewBox`, live-area ratio, effective stroke width, terminals, joins, corner radii, slant, and paint rules before adding Glyphs. [Audit command](tooling.md#audit), [rule status](#rule-status)

| Field | Record |
| --- | --- |
| Meaning | Concepts, their Bindings and Metaphors, and distinctions between confusable Concepts |
| Character | Intended qualities and the visible features that express them |
| Use size | Supported display sizes, text styles, placement, themes, and density conditions |
| Masters | Separately drawn sizes or styles, and when each applies |
| Weight and paint | Stroke and fill treatment beside the product text |
| Bounds | Canvas and optical-shape bounds (square, circle, horizontal, vertical, or diagonal exception) sized for equal perceived mass while preserving natural subject proportions |
| Construction | Keylines, terminals, joins, recurring parts, and spacing |
| Detail | Features to keep or simplify at the smallest Use size |
| Variants | Supported styles or modifiers and what each communicates |
| Direction | Rules for diagonal slant, cancellation slashes, and directional, locale-specific, or branded Glyphs |
| Delivery | Export formats and consumer constraints |

Record exceptions with their purpose and the affected Glyphs. Use a shared diagonal slant for objects such as pencils and directional arrows. Angle cancellation slashes in the opposite direction so they cross those objects cleanly. Base mirroring on the Concept and platform convention. Directional navigation may mirror while lettering and branded marks may need their original orientation.

## Calibration specimen

1. Choose contrasts that can change a rule. Use round, rectangular, asymmetric, or dense Glyphs where they expose different demands. Include a product-specific Concept if it motivates the family.
2. Compare rule candidates with one variable changed at a time. Use the intended text, placement, and surface polarity, including dark backgrounds where light strokes read heavier from irradiation; test fractional stroke weights when integer steps read too thin or heavy. Capture comparisons in a Review sheet when they help explain the decision.
3. When choosing a switch between Masters, compare both at the same Use size near the proposed boundary. Check silhouette, spacing, and weight on both sides of the switch. Add a Master when the improvement merits maintaining another drawing.
4. Apply the [Visual pass](review-loop.md#visual-pass) to the specimen Exports and limit the result to those Glyphs and variants. For optical differences, use [optical review](optical-review.md).
5. For a family rules request, hand off the contract and specimen with the evidence for each rule.

## Rule status

- Mark a rule **observed** when you can point to the existing artwork, product use, or decision record that shows it. Record exceptions when the evidence varies.
- Mark a rule **proposed** when you recommend it. Record the compared options, the observed result, and the affected Glyphs.
- Record **Acceptance** only when a human or product owner signs off on the rule. Cite who adopted it and where. Keep recommendations and specimen results as evidence for the proposal.
