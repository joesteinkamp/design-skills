# Arrow Animation

Motionboard shot name: Hand-Drawn Callouts

A light docs window sits on pale grey. An orange marker draws an oval around Ask Margin and an arrow from a handwritten note, an S-curve arrow to the comment badge, a double underline under the title and an arrow to Share, then the window shrinks and the Margin lockup appears below it.

- Position in a launch film: Features
- Slug: arrow-animation
- Preview video: https://media.motionboard.app/arrow-callout.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/arrow-animation/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `arrow-callout`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- An orange marker circles a button, then draws an arrow to it from a handwritten note
- Each arrow lands and the button underneath pops and lights up
- A quick double underline, one more arrow, and the whole annotated window shrinks away

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Window in 0.05–0.85s; oval 0.7–1.3s; note ask anything 1.35–2.3s; arrow shaft 2.32–2.6s; arrowhead 2.6–2.72s (0.12s); Ask Margin pops at 2.72s; note 12 replies 2.85–3.5s; S-curve arrow 3.52–4.15s; arrowhead 4.15–4.27s; badge pops at 4.27s; double underline 4.45–4.7s and 4.72–4.92s; note one click 5.0–5.6s; arrow 5.62–5.85s; arrowhead 5.85–5.97s; Share pops at 5.97s; hold 5.97–6.4s; window and ink scale to 0.62 over 6.4–7.4s; mark at 7.35s, wordmark at 7.4s, tagline at 7.9s, settled by 8.4s and held to the end (2.6s) |
| Easing | Window in expo.out; oval, arrow shafts and underlines power2.inOut; handwriting power1.inOut per stroke at one constant pen speed; arrowheads power1.out; pop power2.out in 0.12s then power2.inOut back in 0.3s; highlight power2.out over 0.25s; scale-down power3.inOut; mark and wordmark expo.out, mark lines power2.out and power2.inOut, tagline power3.out |
| Camera | Locked camera, no push or drift. The only move is the whole stage (window and ink together) scaling from 1 to 0.62 and rising 155px about the frame centre (960px, 540px) over 6.4–7.4s, which leaves room under the window for the lockup |
| Subject | White window 1440x840px, corner radius 22px, at (240, 150) with a 300px sidebar (six docs, Q3 launch plan active), a 72px top bar and three 52px-high buttons: Ask Margin 230px wide, comment badge 12 100px, Share 112px; document title 56px, UI text 28px, a four-item checklist with two struck-through items. Ink: oval 9px, centre (1281, 186), 136x42px, swept from -165° to 230° with radius 0.95→1.06 so the end overshoots the start; arrows 8px; arrowheads two strokes of 36px at ±29° (40px at ±22° on the Share arrow); underlines 9px and 8px; notes 7.5px from a hand-made stroke font with 66px ascenders and a 40px x-height, 394px wide for ask anything, 294px for 12 replies and 264px for one click; the first note sits above the window |
| Sync | Each arrowhead is the last stroke of its callout and the pop and highlight start on the frame it ends (2.72s, 4.27s, 5.97s); each note is written before its arrow so the shaft starts at the finished note; each callout starts 0.13–0.18s after the previous one ends |
| Style | Paper `#eceef1`, white window, one marker colour `#ff5a1f`, UI indigo `#4f52e0`, body text `#3b3d46`, checked items `#7b8190`; Inter throughout (title 56px 700, UI 28px); roughness from feTurbulence 0.045 with a displacement scale of 5; grain at 8% and a light vignette; lockup mark 128px, wordmark Margin 130px 700, tagline 44px `#5d5d66` |

## Why it works

Each callout is drawn in the order a person would draw it: the shape or note first, then the arrow, then the arrowhead, so the viewer already knows where to look when the arrow arrives. Strokes run on a dash offset at one pen speed with a slow start and a quick finish, which reads as a hand drawing. The arrowhead is two short strokes drawn after the shaft in 0.12s, and the pointed-at element reacts on that frame with a 1.04 pop and an orange highlight, so every arrow has a visible effect. Handwritten words are drawn stroke by stroke and never faded in, so they look written. One marker colour, #ff5a1f, on a pale interface keeps three callouts from competing with the UI, and each callout stays on screen, so the last frame before the move-out is a complete annotated screen. The window scales down before the lockup, which puts the lockup on empty paper below it with no annotation behind it.

## Prompt

> Build an 11-second, 1920x1080, 30 fps light product film called Hand-Drawn Callouts for a fictional product, Margin (a team docs app). Background #eceef1 with a faint white lift, 8% static grain and a light vignette, font Inter, one marker colour #ff5a1f. The shot is a white app window, 1440x840px, 22px corners, soft shadow, at (240, 150): a 300px sidebar (the Margin mark and six docs: Q3 launch plan active, Roadmap, Brand kit, Hiring plan, Team notes, Pricing), a 72px top bar with the breadcrumb Docs / Q3 launch plan and three 52px-high buttons on the right: Ask Margin with a sparkle icon (230px wide), a comment badge 12 (100px) and Share (112px, indigo #4f52e0, white text). The document has the title Q3 launch plan at 56px bold, two short paragraphs and a Launch checklist of four items, the first two struck through in grey #7b8190. All UI text is 28px or larger.
>
> Ink layer: one SVG over the window with a turbulence displacement filter (feTurbulence baseFrequency 0.045, 2 octaves, feDisplacementMap scale 5) so every line wobbles. Each stroke is its own path with pathLength=1, stroke-dasharray 1 2, stroke-dashoffset 1, round caps and joins, and opacity 0 in the markup. A tl.set makes a path visible at its start time and a .to tween takes the dashoffset to 0. A list of strokes plays in order at one pen speed: each stroke lasts its length divided by the speed plus 8ms, with 6ms between strokes. Draw the handwriting from a stroke font you write yourself (cubic paths, ascenders 66px, x-height 40px, 7.5px stroke) with seeded jitter per letter and a small upward tilt per word. Never fade in a font for the notes. Use mulberry32 at build time only.
>
> Timeline. From 0.05s the window fades in and rises 24px from scale 0.97 over 0.8s (expo.out). Callout 1: 0.7–1.3s a 9px loose oval around Ask Margin (centre (1281, 186), 136x42px, swept clockwise from -165° to 230° so the end overshoots the start, power2.inOut); 1.35–2.3s the note ask anything above the window; 2.32–2.6s a curved 8px arrow into the oval; 2.6–2.72s two 36px arrowhead strokes at ±29°. When the head lands at 2.72s the button scales to 1.04 over 0.12s and back over 0.3s while an orange tint with a 3px ring fades in over 0.25s. Callout 2: 2.85–3.5s the note 12 replies in the right margin, 3.52–4.15s one long S-curve arrow to the comment badge, head 4.15–4.27s, pop at 4.27s. Callout 3: 4.45–4.7s and 4.72–4.92s a double underline under the title, 5.0–5.6s the note one click, 5.62–5.85s a short straight arrow with a sharp head (40px wings at ±22°, 5.85–5.97s), pop on Share at 5.97s. Annotations stay on screen. Hold to 6.4s, then over 6.4–7.4s scale the whole stage (window and ink) to 0.62 and move it up 155px about the frame centre (power3.inOut). Lockup below the window: a 128px mark (dark rounded square, orange line, white M drawn in) at 7.35s, Margin at 130px weight 700 rising letter by letter from 7.4s (0.6s expo.out) and the tagline Docs your team actually reads. at 44px from 7.9s. Everything settles by 8.4s and holds still to 11s.

## Often confused with

- [Underline Animation](./underline-animation.md): Hand-Drawn Underline marks one word with an orange stroke and a marker band; Hand-Drawn Callouts point at several parts of a UI with an oval, arrows and written notes, and each target reacts when an arrowhead lands.
- [Zoom-to-Cursor Effect](./zoom-to-cursor.md): Zoom-to-Cursor moves the camera to one element and holds for a click; here the camera stays still and drawn arrows send the eye to three elements one after another.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/arrow-callout/hyperframes.json (318 B)
- https://motionboard.app/source/arrow-callout/index.html (25.7 KB)
- https://motionboard.app/source/arrow-callout/package.json (302 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "arrow-callout/hyperframes.json" "https://motionboard.app/source/arrow-callout/hyperframes.json"
curl -fsSL --create-dirs -o "arrow-callout/index.html" "https://motionboard.app/source/arrow-callout/index.html"
curl -fsSL --create-dirs -o "arrow-callout/package.json" "https://motionboard.app/source/arrow-callout/package.json"
```

Read `arrow-callout/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
