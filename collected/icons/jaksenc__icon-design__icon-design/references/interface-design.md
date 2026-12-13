# Integrate icons in a screen or control

## Find the source of an offset

1. Inspect Renders of the control at 1× and 2× pixel density before editing. Check the computed icon slot,
   including flex alignment, line height, and padding, beside the text baseline or control center.
2. Inspect the Glyph's painted bounds and optical balance within its `viewBox` separately.
   Play triangles, arrows, pencils, and offset badges can look off-center in a centered slot.
3. When the slot is shifted, fix the layout CSS and keep the balanced drawing.
   When the slot is centered and the ink looks offset, correct the Glyph in its own coordinates.
   Use [optical review](optical-review.md#perceived-weight-and-proportion) for that correction.

## Check the host and its surfaces

1. Verify the host wrapper props and paint contract, including `currentColor` or semantic CSS variables.
   For grid and stroke comparisons, use [host coordinates and stroke](vector-construction.md#host-coordinates-and-stroke).
2. Inspect legibility at Use size beside the product's text and neighbor icons. Include dark mode,
   muted tokens, and tinted semantic badges or surfaces where the control uses them.
   Record the conditions in the [Visual pass](review-loop.md#visual-pass).

## Check interaction and access

1. Check that the Binding matches the action or state across affected screens. Activate the control
   and inspect active and inactive Glyphs, including outline and filled pairs. Exercise transitions
   for stateful or animated icons and the product's reduced-motion behavior where it applies.
2. Check the hit area independently of the visible Glyph. Change the hit area when the target is too small.
3. Set `aria-hidden="true"` on decorative SVGs and redundant SVGs inside labeled controls. Give an icon-only
   control an accessible name. Verify keyboard focus and activation. Make hover-only actions
   operable by keyboard and touch.
