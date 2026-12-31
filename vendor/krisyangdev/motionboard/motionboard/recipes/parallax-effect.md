# Parallax Effect

Motionboard shot name: Parallax Layers

A dusk landscape made of seven layers drifts sideways: stars, a low sun, pale mountains, blue-green mountains, pine hills, mist and dark foreground trees slide past each other at different speeds. The title Trailhead hangs between the mountains and the trees, a phone with a map and a dotted route rises from behind the hills, and the camera stops before the Trailhead lockup.

- Position in a launch film: Opening
- Slug: parallax-effect
- Preview video: https://media.motionboard.app/parallax-layers.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/parallax-effect/
- Film length: 10.8s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `parallax-layers`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- The far mountains barely move while the trees in front sweep past
- The title hangs between the mountains and the trees in front of the scene
- A phone rises from behind the hills and floats in the middle of the landscape

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 10.8s. Camera move 0–6.4s (trucks right 640px at full depth, rises 40px, pushes in 1→1.06); title letters reveal from 0.02s (0.8s each, 0.04s apart); phone appears at 3.95s and rises 4.0–5.4s (1.4s); phone bob 4.8–6.4s; start marker 4.9s, route draws 5.0–6.3s (1.3s), summit marker 5.55s; camera, phone and route at rest from 6.4s; title leaves 6.6–7.2s (0.6s); left scrim 7.0–8.0s; lockup mark 7.3s (0.8s), wordmark letters from 7.35s (0.8s each, 0.04s apart), tagline 7.85s (0.6s); lockup settled by 8.5s and held to the end (2.3s) |
| Easing | Camera and every layer share one decelerating curve, `1 − (1 − t)^1.6` (a power ease-out), so all layers stop on the same frame; title letters, lockup mark, wordmark and tagline expo.out; phone rise back.out(1.1) with a slight overshoot; phone bob sine.inOut; route draw power1.inOut; marker pops back.out(2); title exit power2.in; scrim power2.out |
| Camera | A move on a locked frame: for 0–6.4s the camera trucks right 640px at full depth and rises 40px while a push-in scales the whole stage 1→1.06 around its centre. Each layer takes its share of that move: sky 0.02, sun 0.04, far mountains 0.12, mid mountains 0.3, phone 0.45, hills 0.6, fog 0.8, title 0.9, foreground 1.6 (13, 26, 77, 192, 288, 384, 512, 576 and 1,024px of travel, and 0.8 to 64px of rise). The move is 12% done at 0.5s, 64% at 3.0s and 99% at 6.0s, so the near and far layers sit in clearly different relative positions at those times. Each layer is cut wider than the frame by its travel plus 120px for the push-in. From 6.4s neither the camera nor any layer moves |
| Subject | Seven layers drawn as SVG in stage coordinates. Sky: gradient `#10153f` to `#ffd9a8` with 80 stars and 16 cloud streaks. Sun: disc of radius 92px at (1180, 520) with a 520px glow, sinking 26px over the move. Far mountains: periwinkle `#7381c2` to `#aaa0cd`, ridge base y 590, peaks up to 230px high, a darker shaded right face on each peak. Mid mountains: blue-green `#3f7088` to `#6a97a6`, base y 660, peaks up to 190px; both mountain layers dip near x 1180 so the sun stays visible. Hills: two bands at y 840 and 902 with seeded pines 28–50px and 52–96px tall. Fog: a 150px soft band at y 800 plus 18 mist ellipses. Foreground: nine near-black pines 380–860px tall, 9 rocks with a warm edge light, 34 bushes and 220 grass blades. Title Trailhead 150px, weight 800, white, centred at y 380 and drifting from x 1316 to 740; the tall tree at x 880 (240px wide) is the only one that overlaps its box, and only in the first second. Phone 400x700px, radius 62px, screen 376x676px: a white header card with Ridge Loop · 6.4 mi at 30px, chips 2h 10m and +1,240 ft and a Start hike button at 28px, and a topo map below with a lake and a dotted orange route loop |
| Sync | Camera, layers, phone bob and route all finish between 6.3s and 6.4s, so the landscape is still before the title leaves at 6.6s. The phone appears at 4.0s, when 79% of the camera move is done and the layers are already slowing, so it rises into a nearly settled scene and can be read. The start marker pops at 4.9s, the route draws from 5.0s, the summit marker pops at 5.55s when the route reaches the top of the loop, and the loop closes at 6.3s. The title is free of every tree from 1.0s to 6.6s (5.6s). The scrim starts at 7.0s to darken the left side, and the lockup mark starts at 7.3s, 0.1s after the title is gone |
| Style | Dusk palette: sky `#10153f` to `#ffd9a8`, mountains from periwinkle to blue-green, near-black foreground `#09141a`; one accent orange `#ff6a2b` for the route, the button, 6.4 mi and the lockup mark; Inter 800 for the title and wordmark (150px and 140px), 28–30px for phone UI, 44px tagline; white title with a soft dark shadow; a navy scrim on the left behind the lockup (76% at the edge); film grain at 28% in overlay mode re-rolled every 1/24s until 6.6s and then frozen, and a vignette reaching 42% at the corners |

## Why it works

Each layer takes its own share of one camera move, so depth reads from how fast things slide past each other. The sky moves 2% of the camera travel, the far mountains 12%, the mid mountains 30%, the hills 60%, the fog 80% and the foreground trees 160%. The near trees leave the frame first while the far peaks barely shift, which is the cue the eye uses when travelling past real scenery. The title sits between layers at 90% of the travel, in front of the mountains and behind the foreground trees, so it belongs to the scene. A near tree may sweep across its left end in the first second; after that no trunk or crown touches the letters, because a title that a tree keeps cutting in half stops reading as a title. The phone rises from behind the hills at 4.0s and moves at 45% of the travel, between the mid mountains and the hills, so the product enters the same depth system as the scenery. Camera and layers share one decelerating curve and stop on the same frame at 6.4s, which lets the lockup hold on a still landscape. One accent color, orange #ff6a2b, appears in the route, the button and the mark against a blue-violet dusk.

## Prompt

> Build a 10.8-second, 1920x1080, 30 fps film called Parallax Layers for a fictional product, Trailhead (a hiking app): an illustrated dusk landscape in 7 SVG layers, each drawn in stage coordinates and wider than the frame by its travel plus 120px. From back to front: sky (gradient #10153f to #ffd9a8, 80 stars, 16 pink cloud streaks), a low sun (disc radius 92px at (1180, 520) with a 520px glow), far mountains (periwinkle #7381c2 to #aaa0cd, a darker shaded right face on every peak), mid mountains (blue-green #3f7088 to #6a97a6, base y 660), hills with pines (two bands at y 840 and 902), a fog band (soft band at y 800 plus 18 mist ellipses) and foreground trees and rocks in near-black #09141a (nine pines 380–860px tall, rocks, bushes, grass blades). Leave a low gap in both mountain layers near x 1180 so the sun stays visible. One camera move drives everything. For 0–6.4s each layer moves left by 640px and down by 40px, multiplied by its depth factor: sky 0.02, sun 0.04, far mountains 0.12, mid mountains 0.3, phone 0.45, hills 0.6, fog 0.8, title 0.9, foreground 1.6. The whole stage scales 1→1.06 around its centre. Every layer uses the same ease, 1 − (1 − t)^1.6, so all of them stop on the same frame at 6.4s. Stack order: sky, sun, far, mid, phone, hills, fog, title, foreground. The title Trailhead (150px, weight 800, white, soft dark shadow) sits between the fog and the foreground, centred at y 380 and drifting from x 1316 to 740; its letters rise from 60px below with a 12px blur, 0.8s each, 0.04s apart, expo.out, from 0.02s. Place the foreground trees so that after 1.0s no trunk or crown overlaps the title box; one tall tree at x 880 may sweep its left end in the first second. At 4.0s a phone (400x700px, radius 62px, screen 376x676px) rises 900px into place behind the hills over 1.4s with back.out(1.1) and a 5° tilt that settles to 0, then bobs 14px up and back 4.8–6.4s (sine.inOut). Its screen is the Trailhead map: a white card at the top reading Ridge Loop · 6.4 mi (30px, 6.4 mi in orange #ff6a2b), chips 2h 10m and +1,240 ft and a Start hike button (28px), and below it a light topo map with contour lines, a lake and a dotted orange route loop that draws 5.0–6.3s (power1.inOut), with a start marker at 4.9s and a summit flag at 5.55s. From 6.4s nothing moves. At 6.6–7.2s the title slides 150px left and fades (power2.in). A navy scrim fades in on the left 7.0–8.0s. The lockup sits on the left: at 7.3s an orange mark 150px (rounded square, white mountain, dotted trail) scales 0.82→1 (0.8s, expo.out); at 7.35s the wordmark Trailhead (140px, weight 800) enters letter by letter, 0.04s apart, 0.8s each, from 40px left with a 10px blur; at 7.85s the tagline Find your next trail. (44px) rises 14px (0.6s). It is settled by 8.5s and holds still to 10.8s. Add film grain at 28% in overlay mode, re-rolled every 1/24s until 6.6s and then frozen, and a vignette reaching 42% at the corners. Use one paused GSAP timeline and no CSS animations.

## Often confused with

- [Ken Burns Effect](./ken-burns-effect.md): Ken Burns Effect pans and zooms across one flat photo at a time; here the scene is cut into seven layers that move at different speeds, so the layers slide past each other.
- [Dolly Zoom Effect](./dolly-zoom-effect.md): Dolly Zoom changes the perspective by moving the camera and the lens in opposite directions; here the camera trucks sideways and the depth comes from layers that move at different speeds.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/parallax-layers/hyperframes.json (318 B)
- https://motionboard.app/source/parallax-layers/index.html (27.4 KB)
- https://motionboard.app/source/parallax-layers/package.json (304 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "parallax-layers/hyperframes.json" "https://motionboard.app/source/parallax-layers/hyperframes.json"
curl -fsSL --create-dirs -o "parallax-layers/index.html" "https://motionboard.app/source/parallax-layers/index.html"
curl -fsSL --create-dirs -o "parallax-layers/package.json" "https://motionboard.app/source/parallax-layers/package.json"
```

Read `parallax-layers/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
