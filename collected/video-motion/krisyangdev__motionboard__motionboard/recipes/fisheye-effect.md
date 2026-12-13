# Fisheye Effect

Motionboard shot name: Fisheye Skate Pass

A white and red skate shoe sits on a street ledge under a painted GRINDLINE 01 sign. The fisheye snaps on, the shoe bulges toward the lens and the bricks, ledge and road lines bend as the camera follows it along the ledge. The lens whips back and flattens onto the shoe before the Grindline lockup.

- Position in a launch film: Product reveal
- Slug: fisheye-effect
- Preview video: https://media.motionboard.app/fisheye-skate.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/fisheye-effect/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `fisheye-skate`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- The whole street bends like skate footage shot on a fisheye lens
- The shoe bulges toward the camera while the ledge and the wall curve away
- The camera follows the shoe along the ledge, then the lens flattens and the corners open

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Normal lens 0–1.2s; fisheye snaps on 1.2–2.0s (k 0→0.72) with a white flash at 1.2s (0.55 opacity, 0.05s up, 0.25s down) and a push-in to the shoe; slide and tracking pass 2.0–5.4s (shoe speeds up over 0.5s, runs at about 355px/s, slows over 1.0s from 4.4s); caption Built to take the slam in at 2.3s (0.5s) and out at 5.3s (0.3s); whip and overshoot 5.4–6.2s; distortion relaxes 6.0–6.6s; flat hold 6.6–7.0s; scene fades 7.0–7.5s; mark at 7.55s, wordmark at 7.7s, tagline at 8.1s, settled at 8.65s and held to the end (2.35s) |
| Easing | Fisheye on: expo.out; relax: power2.inOut; push-in: power2.out; roll swings and zoom pull-back: sine.inOut; shoe slide: trapezoid speed profile (0.5s ramp-up, constant, 1.0s ramp-down); whip: a sine bump shaped with power2.inOut; caption in: expo.out, out: power2.in; lockup mark and wordmark: expo.out, tagline: power2.out; handheld bob: sums of sines (1.7 Hz and 4.3 Hz sideways, 2.1 Hz and 5.3 Hz vertical, 2.9 Hz and 6.1 Hz roll) |
| Camera | Flat at 1.0x drifting to 1.035x for 0–1.2s. 1.2–2.0s: push to 1.28x with the frame centre 100px lower and roll -4°. 2.0–5.4s: the camera follows the shoe with a ±70px lead; zoom eases to 1.12x by 3.2s and the centre settles 60px below the start; roll swings -4° → +5° by 3.7s → -6° by 5.4s; a handheld bob of about ±12px vertical and ±0.6° roll fades in over 1.6–2.2s and out over 5.6–6.4s. 5.4–6.2s: the camera swings 200px to the left of the shoe and returns to centre it, roll -6° → +3° → 0° by 6.6s, zoom 1.12x → 1.18x so the whole GRINDLINE 01 sign stays in frame. Motion blur uses up to 9 samples over 1/45s |
| Subject | A street elevation drawn once on a 4000x1700px canvas and moved by the camera: brick wall (96x38px bricks on a 101x43px pitch, a diagonal sun shadow), a painted cream plate #f3ead3 with GRINDLINE 01 at 140px, weight 800, ink #17140f with the 01 in #ff3b2f, a concrete ledge with a steel edge, sidewalk, curb, asphalt road with a white line, dashes and a manhole. The hero shoe is a 700x281px side view drawn with paths: white upper, two diagonal red #ff3b2f bands, gum sole, toe cap with stitching and eight laces, drawn opaque on top of the blurred background with its ledge shadow and sparks while it moves. Lens: 960x540 output sampled from the 1920x1080 scene, k up to 0.72 (about 0.82 in the whip), lens circle radius 1110px → 880px, rim shading up to 55%, red and blue sampled with k ±8%. Caption 48px, weight 700, white on a dark pill (rgba 16,14,12 at 74%) |
| Sync | The white flash, the first distorted frame and the push-in all start at 1.2s. The caption comes in at 2.3s, 0.3s after the push settles, and leaves at 5.3s as the shoe slows to a stop. Sparks run only while the shoe moves faster than 120px/s (2.0–5.4s). The +0.14 distortion boost and the 200px camera swing both run 5.4–6.2s; the relax starts at 6.0s and the corners are fully open at 6.6s; the scene fades at 7.0s after the flat hold, and the mark starts 0.05s after the fade ends |
| Style | Bright daylight street with one accent, red `#ff3b2f`; bricks `#b94e33`–`#d06f50`, concrete `#d3cec3`, asphalt `#464850` to `#34363b`; Inter weight 800 for the sign and the wordmark, 700 for the caption; lockup on `#efece4` with ink `#14120f` and a tagline in `#5b564c` at 44px; a 150px red mark with 36px corners and a white step-ledge line, wordmark 140px; static grain at 6% opacity |

## Why it works

The distortion is a real remap of the whole frame, so every straight line in the scene bends the way a wide lens bends it. Each output pixel samples the scene at a larger radius, r' = r × (1 + k·r²) / (1 + k), which magnifies the centre 1.72× at full strength and squeezes the edges. The shoe sits in the middle and bulges toward the viewer while the ledge, the brick courses and the road lines curve away at the edges. A circular lens mask closes the corners to black as the distortion rises, and the rim darkens with a slight red and blue split, so the eye reads optics. The shoe is the subject and the camera tracks it: it slides along the ledge for 3.4s and stays in the middle third of the frame, so the wall, the sign and the stickers stream past behind it while the bend keeps changing. The snap-on is expo.out with a 3-frame white flash, which gives the cut-in energy of skate footage. The relax at the end opens the corners on a flat frame, so the product shows undistorted before the lockup. The caption sits in screen space outside the lens, so it stays flat and readable. One accent colour, red #ff3b2f, appears on the shoe, on the 01 of the sign and on the lockup mark.

## Prompt

> Build an 11-second, 1920x1080, 30 fps daylight street film called Fisheye Skate for a fictional product, Grindline (a skate shoe). Accent colour red #ff3b2f, font Inter. Draw the street once on a 4000x1700 canvas (world x -300..3700, y -250..1450): a brick wall (96x38px bricks on a 101x43px pitch, mortar #d9cfbf, varied reds, a diagonal sun shadow), a concrete coping, a painted cream plate #f3ead3 about 1180x215px at x 910–2090 with GRINDLINE 01 at 140px weight 800 (ink #17140f, the 01 in #ff3b2f), stickers, a downpipe, a concrete ledge with a steel edge at y 716, a sidewalk, a curb, an asphalt road with a white line and dashes, and a lamp post at the far left. Draw the hero shoe once on its own 700x281px sprite with Path2D, side view, toe to the right: white upper, two diagonal red bands, gum sole, toe cap, eight laces, a red heel tab. Put all picture work in one render(t) driven by a linear proxy tween with an onUpdate on the paused GSAP timeline; no CSS animation. Each frame, draw the world with the camera transform (translate, rotate by roll, scale by zoom) onto a 1920x1080 canvas using up to 9 motion-blur samples over 1/45s of the background only, then draw the shoe once on top, opaque, with its ledge shadow and, while it moves faster than 120px/s, 10 short seeded spark strokes at the steel edge. Camera: 0–1.2s flat, drifting to 1.035x; 1.2–2.0s push to 1.28x with power2.out, centre 100px lower, roll -4°; 2.0–5.4s follow the shoe, which slides 940px with a trapezoid speed (0.5s ramp-up, about 355px/s, 1.0s ramp-down), zoom to 1.12x by 3.2s, roll -4° → +5° by 3.7s → -6° by 5.4s (sine.inOut), plus a handheld bob of summed sines (about ±12px, ±0.6°); 5.4–6.2s swing the camera 200px to the left of the shoe and back, roll to +3° then 0° by 6.6s, zoom to 1.18x, centred on the shoe so the whole sign is in frame. Lens: k = 0.72 × expo.out over 1.2–2.0s, a +0.14 bump over 5.4–6.1s, relaxing to 0 over 6.0–6.6s with power2.inOut. When k is above 0, for each pixel of a 960x540 output take dx, dy from the centre divided by half the width, r² = dx² + dy², f = (1 + k·r²) / (1 + k), sample the scene bilinearly at the centre plus (dx, dy) × f and write black outside the scene. Sample red with k × 0.92 and blue with k × 1.08. Mask with a circle of radius 1110 − 230 × k/0.72 px with a 5px soft edge and darken the rim by up to 55% × k/0.72. Show the result scaled to 1920x1080 and hide it when k is 0 so the flat frames stay sharp. At 1.2s add a white flash (opacity 0.55 in 0.05s, out in 0.25s). Caption Built to take the slam at 48px weight 700 white on a pill rgba(16,14,12,0.74): in at 2.3s (0.5s, expo.out, from 26px below), out at 5.3s (0.3s, power2.in). Fade the scene out 7.0–7.5s onto #efece4, then the lockup: a 150px red mark with 36px corners and a white step-ledge line (scale 0.55 and -14° to 1 and 0° at 7.55s, 0.75s expo.out), Grindline at 140px weight 800 rising through a mask at 7.7s, and Built for the drop. at 44px in #5b564c at 8.1s; settled by 8.65s and held still to 11s. Finish with 6% static grain.

## Often confused with

- [Crash Zoom](./crash-zoom.md): Crash Zoom punches in with a fast scale change and trailing blur copies, and straight lines stay straight; Fisheye Effect remaps the whole frame with barrel distortion, so lines bend, the centre bulges and the corners go black.
- [Dolly Zoom Effect](./dolly-zoom-effect.md): Dolly Zoom moves the camera and the lens in opposite directions so the subject holds its size while the perspective flattens; here the lens bends every line of the frame and the camera follows a sliding product.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/fisheye-skate/hyperframes.json (318 B)
- https://motionboard.app/source/fisheye-skate/index.html (30.6 KB)
- https://motionboard.app/source/fisheye-skate/package.json (302 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "fisheye-skate/hyperframes.json" "https://motionboard.app/source/fisheye-skate/hyperframes.json"
curl -fsSL --create-dirs -o "fisheye-skate/index.html" "https://motionboard.app/source/fisheye-skate/index.html"
curl -fsSL --create-dirs -o "fisheye-skate/package.json" "https://motionboard.app/source/fisheye-skate/package.json"
```

Read `fisheye-skate/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
