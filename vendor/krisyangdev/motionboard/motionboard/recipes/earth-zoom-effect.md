# Earth Zoom Effect

Motionboard shot name: Orbit Zoom

The Earth turns in orbit, then the camera zooms toward one coastline. A region map, a city map, a neighbourhood and a single roof open one inside another around a glowing dot, a pin drops on the roof and a card says Arriving in 9 min before the Porchlight lockup.

- Position in a launch film: Opening
- Slug: earth-zoom-effect
- Preview video: https://media.motionboard.app/orbit-zoom.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/earth-zoom-effect/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `orbit-zoom`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- The camera falls from orbit through the clouds down to one house
- Zooming into a map until you can see the street and the roof
- The whole planet to a single address in one move

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. The globe turns 0–2.2s and slows to rest; zoom 0.8–6.4s (4320 times in total); the target glides to the screen centre by about 2.5s; cloud wisps pass the camera 1.7–3.4s (about 2.2s at the middle); the region map takes over 1.8–2.8s, the city map 3.2–3.8s, the neighbourhood 4.0–4.8s and the roof 4.7–6.4s; the guide dot fades 6.2–6.5s; the pin falls 6.3–6.65s and settles by 7.2s; pulse rings at 6.65s and 7.15s; the card slides up 6.5–7.0s; card and pin clear 8.0–8.25s; the map dims 8.0–8.5s; the lockup arrives 8.25–8.75s and holds to the end |
| Easing | Camera u uses power2.inOut computed in code (2x² for the first half, 1−2(1−x)² for the second) and scale = e^(u·ln 4320); the target glide and the level fades use smoothstep; the globe spin eases to rest with (1−x)²; the pin falls with power2.in, squashes and bounces with power2.out and power2.in; the card slide and the lockup mark and wordmark use expo.out; the tagline uses power2.out; the rings use power2.out; card exit uses power2.in; the dim uses power2.inOut |
| Camera | One zoom into one fixed target point, with no pan after about 2.5s. Level n has screen scale s_n = e^(ln Z − ln P_n), where P is the product of the earlier ratios (1, 9, 108, 1080, 4320). A level is drawn once s_n reaches 0.2, fades in as s_n goes 0.2 to 0.34 and becomes the base once s_n reaches 1. Square levels feather 7% of the frame width at the edges. The region level uses a round mask of radius 700 × s, clear inside 30% of the radius and opening to the full frame as s goes 0.55 to 0.95. The starfield scales with e^(0.45·ln Z) |
| Subject | Globe 860px across (rendered at 760px and scaled up), from 1024x512 seeded value-noise textures for elevation, dryness and cloud, lit from the upper left with an atmosphere rim and a soft terminator; region map with a coast, green land, a river, a pale urban area, six city dots and labels at 32px and 38px; city map with an 84x60px block grid, 8px streets, pale yellow avenues every 7th and 4th street, the park Mill Park, the river and sea in #86c0e2 and labels at 28px; neighbourhood with 760x520px blocks of 10 lots, roofs, trees, four cars and an orange scooter dot moving at 320px/s; the roof level is the same world 4 times larger, with the target house at 116x80px, roof #e2754d, solar panels, a chimney and a porch-lamp glow; the pin is 120x150px; the card is 680x150px with a 92px courier avatar and Arriving in 9 min at 36px; the lockup is a 150px mark, Porchlight at 140px and a 44px tagline |
| Sync | The target dot sits at the same point on every level, so each new level opens around it; the region map starts in the globe's colours at 1.8s and reaches the map palette by 3.0s; the scooter crosses the street above the target during the neighbourhood level; the guide dot fades 6.2–6.5s while the pin falls onto the same point; the card rises as the pin lands at 6.65s and the first ring starts on the landing; the canvas is frozen from 8.0s so nothing moves behind the lockup hold |
| Style | Space background `#02030a`, one accent orange `#ff6a1a`; map palette with sea `#86c0e2`, blocks `#cfe2b8`, streets `#fbfaf6`, avenues `#fde8a6`; Inter throughout, wordmark weight 700; the dim before the lockup is `#0a1124` at 90%; a vignette reaching 26% at the edges |

## Why it works

One camera value drives everything. The zoom is an exponential, scale = e^(u·ln 4320), with u eased by power2.inOut, so the speed feels constant in log space while the ease gives a slow start, a fast middle and a gentle landing. Five levels are nested, each drawn at the exact position and size it has inside the level above, with the same target point at the centre of every one. The ratios between levels are 9, 12, 10 and 4, so a new level is always a small patch around the target before it becomes a full frame. The hand-offs are invisible because each level is built from the geometry of the one above: the city map draws the same coast and river as the region map, scaled 12 times, and the roof level is the neighbourhood level redrawn 4 times larger. A level fades in only while it is small, from 0.2 to 0.34 of the frame, and the parent keeps showing the same place underneath. The globe-to-region hand-off uses a round mask with a wide feather, and the region map starts in the globe's own colours and shifts to the lighter map palette between 2.0 and 3.0s, so the viewer never sees two coastlines. A glowing dot at the target on every level lets the eye follow one point. Cloud wisps fly past the camera at about 2.2s, which sells the first drop through the atmosphere. The pin and the courier card come only after the camera has stopped, so the end of the move is a place the product can point at. There is one accent color, orange #ff6a1a.

## Prompt

> Build an 11-second, 1920x1080, 30 fps film called Orbit Zoom for a fictional product, Porchlight (a local delivery app). It is one continuous zoom from the Earth in orbit down to a single house, built as nested levels on one canvas that is redrawn from timeline time in an onUpdate callback. Never crossfade between unrelated pictures. Use GSAP 3.14.2 with one paused timeline, a seeded PRNG and no Math.random, CSS animations or WebGL. Background #02030a, accent orange #ff6a1a, font Inter.
>
> Camera: u = power2.inOut over 0.8–6.4s (2x² for x < 0.5, otherwise 1−2(1−x)²), ln Z = u × ln 4320. Five levels with ratios 9, 12, 10 and 4 between them, so level n has screen scale s_n = e^(ln Z − ln P_n) with P = 1, 9, 108, 1080, 4320. Every level is a 1920x1080 frame with the target at its centre, drawn at scale s_n around one anchor; the anchor starts on the globe's target point and moves to the screen centre by ln Z = 1.6 with smoothstep. Draw the highest level with s_n ≥ 1 as the base and each level above it as a child with alpha smoothstep(0.2, 0.34, s_n), feathered 7% of the frame width at its edges. The globe-to-region child uses a round mask of radius 700 × s, clear inside 30% of the radius, opening to the full frame as s goes 0.55 to 0.95.
>
> Levels. (1) A globe 860px across, rendered every frame at 760px by inverse sphere mapping from 1024x512 seeded 3D value-noise textures (elevation, dryness, clouds): deep blue sea, green and ochre land, a separate cloud layer drifting 0.05 rad/s, a blue atmosphere rim and a soft terminator lit from the upper left, on 320 stars. It turns 0.5 rad and eases to rest at 2.2s. Force a coast through the target point, land to the north. (2) A region map: sea with shallow bands along the coast, green land, a river from the upper right to a mouth beside the target, a pale urban area under the target, six city dots and labels at 32px. Its sea and land start in the globe's colours and shift to the lighter map palette (sea #86c0e2) between 2.0 and 3.0s. (3) A city map in map-app style: 84x60px blocks with 8px streets, avenues in #fde8a6 every 7th vertical and 4th horizontal street, house footprints, the park Mill Park, the same coast and river as level 2 scaled 12 times, labels at 28px. (4) The neighbourhood from above: the same grid scaled 10 times, 760x520px blocks of 10 lots, coloured roofs, trees, four cars and an orange scooter dot moving along the street at 320px/s. (5) The same world drawn 4 times larger, with shingle lines, a chimney, flowerbeds, lawn stripes and the target house (116x80px, roof #e2754d, solar panels). Derive levels 3 to 5 from one shared set of coordinates.
>
> Extras. Six soft white cloud wisps fly outward past the camera between 1.7 and 3.4s. Draw a glowing guide dot (4.5px core, 8px orange ring, 28px glow) at the anchor on every level and fade it out 6.2–6.5s.
>
> After the zoom. A pin (120x150px teardrop, orange gradient, white house glyph) falls onto the roof 6.3–6.65s with power2.in, squashes, bounces 34px then 9px and settles by 7.2s; two rings grow from scale 0.3 to 3.4 at 6.65s and 7.15s; a white card (680x150px, radius 32px) slides up 6.5–7.0s with expo.out, holding a courier avatar and Arriving in 9 min at 36px. At 8.0s freeze the canvas, clear the card and pin in 0.25s and dim the map to 90% #0a1124 over 0.5s. Lockup 8.25–8.75s: an orange 150px mark, Porchlight at 140px weight 700 and the tagline From anywhere to your door. at 44px, holding still to 11s.

## Often confused with

- [Infinite Zoom Effect](./infinite-zoom.md): Infinite Zoom dives through four nested UI screens and lands back on the first so it loops; Orbit Zoom is one dive from orbit through a region map, a city and a block down to one house, and it ends on a pin and a lockup.
- [Map Pin Drop Animation](./map-pin-animation.md): Map Pin Drop starts on a map, drops a pin and zooms out to draw a route; Orbit Zoom zooms in from space to a single address and drops the pin at the end of the dive.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/orbit-zoom/hyperframes.json (318 B)
- https://motionboard.app/source/orbit-zoom/index.html (45.2 KB)
- https://motionboard.app/source/orbit-zoom/package.json (299 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "orbit-zoom/hyperframes.json" "https://motionboard.app/source/orbit-zoom/hyperframes.json"
curl -fsSL --create-dirs -o "orbit-zoom/index.html" "https://motionboard.app/source/orbit-zoom/index.html"
curl -fsSL --create-dirs -o "orbit-zoom/package.json" "https://motionboard.app/source/orbit-zoom/package.json"
```

Read `orbit-zoom/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
