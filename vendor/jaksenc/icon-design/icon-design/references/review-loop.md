# Review loop

Apply the Visual pass gate to every visual assessment. Keep the inspected files as they are for a read-only review. If the task authorizes corrections, use [correct and recheck](#correct-and-recheck).

## Codebase SVG audit

Before inspecting Renders, run [`icon_tool.py audit`](tooling.md#audit) on the SVG and component folders. Check for broken `viewBox` values, hardcoded colors, cross-file SVG ID collisions, opaque white cutouts, and effective stroke outliers. Check advisories against the host rules and report findings with their locations.

## Visual pass

1. List every requested Glyph and variant with its current Export, Use sizes, themes, and applicable criteria. If a target condition is unknown, record the assumption and limit the result to the conditions inspected.
2. Capture and inspect a complete Render of each Export at each requested Use size beside real text. Use the product text and typography when available. For asset-only work, use the intended labels. Use row or individual captures when a full capture would hide detail. For a multi-icon set or family extension, include a compact family row at Use size on each requested theme alongside the labeled views. For host neighbor and weight comparisons, follow the [optical comparison procedure](optical-review.md#perceived-weight-and-proportion). If a Glyph or row is missing, clipped, stale, or still loading, capture it again before judging it.
   Inspect a separate Render at 64 px to locate defects, then judge their effect at Use size.
   If a local renderer fails, switch immediately to another local SVG-to-image renderer.
3. Record the Export path or version, renderer, display size, theme or background, and zoom and pixel density (DPI or device pixel ratio) for each set of conditions. List the Glyphs, variants, sizes, or conditions you could not inspect.
4. Record a Visual pass only when every requested Glyph and variant meets its criteria in the inspected Renders and the requested coverage is complete. A saved SVG, XML check, resized screenshot, or family overview alone cannot establish a Visual pass. When an overview hides local detail, inspect the individual Glyph at Use size.
5. If no renderer is available or every available renderer fails, give the reason in `Gaps:` as `Visual pass: unverified (reason)`. Include a runnable command to open the specific HTML or SVG files or to build a [Gallery](tooling.md#gallery).

## Record the result

Identify the target and its state. Distinguish a wrong Concept or Metaphor, a wrong Binding, unwanted character, reference mismatch, drawing defect, and control behavior.

Order findings by user effect. Put misleading meaning, missing Glyphs, and illegibility before family inconsistency and local polish. Give the Glyph and variant, observed symptom, consequence, and a bounded correction. Label preferences as preferences. Report `No findings` when every requested item meets the applicable criteria.

Report technical validity, visual results, and user recognition evidence separately. Limit each result to the conditions inspected.

When ratings help a requested comparison, define the scale and scope first. Report defects per Glyph and variant. A family score cannot clear an individual defect. Follow [rule status](system-decisions.md#rule-status) when recording Acceptance.

## Correct and recheck

1. If the user reports a defect after a Visual pass, reopen the finding and update the earlier result.
2. Name the defect or requested change and the affected variants. Keep the original Editable source available and capture a before Render. Use [optical review](optical-review.md) to make a bounded change within the established family rules.
3. Apply the Visual pass gate to the updated Export. Compare the before and after at the same renderer, Use size, text, alignment, color, background, zoom, and density except for what you are testing. Recheck siblings that share the changed part.
4. Keep the edit when the comparison shows the requested result and the affected Glyphs still meet their criteria. If a regression appears, revise the edit or restore the original. If comparison is unavailable, report the edit as unverified and keep the original for comparison.

## Reply format

For a read-only audit, family contract, package or migration handoff, or any unverified or blocked Visual pass, write a `Reply:` heading followed by these five labeled lines. Use the conditions and gaps that apply to the task.

```text
Reply:
Artifacts: Relevant source, Export, Render, and handoff locations.
Scope: Glyphs and variants covered.
Conditions: Checks or Render conditions, including Use size, theme, zoom or density, and renderer.
Results: Findings, changes, verification results, and rule status when relevant.
Gaps: Unverified conditions, open decisions, or blockers. Use “None” when complete.
```

For an everyday in-app edit or drawing with a verified Visual pass, reply in brief prose. Name the changed files or Glyphs, the verified Use size and theme, and what you observed.
