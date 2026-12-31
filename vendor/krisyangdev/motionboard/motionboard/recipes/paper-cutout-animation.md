# Paper Cutout Animation

Motionboard shot name: Torn Paper Sort

Four paper documents slide in and land in a messy pile. A jagged tear runs down the pile and the halves pull apart, showing a cream screen with three folders: Receipts 48, Invoices 12 and Tax 2026. Green paper checks stamp on, a label reads All sorted, and the letters of Tidy drop in one by one above the tagline Paperwork, sorted.

- Position in a launch film: Transitions
- Slug: paper-cutout-animation
- Preview video: https://media.motionboard.app/paper-cut.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/paper-cutout-animation/
- Film length: 11s, 1920x1080
- Original reference: Claude Fable 5.1 (YouTube, 0:53) https://www.youtube.com/watch?v=ROF2Nv_KjOM&t=53s

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `paper-cut`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- A pile of paper documents is ripped down the middle and the two halves pull apart
- Behind the torn paper a neat row of folders appears and green checks stamp onto them
- Cut-paper letters drop in one by one in a stop-motion rhythm

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Documents slide in at 0.05s (letter), 0.5s (invoice), 0.95s (receipt) and 1.4s (statement), each 0.55s plus a 0.38s landing bounce; the pile rests until 2.6s; the tear head runs top to bottom over 2.6–3.55s (0.95s); the halves pull apart over 3.5–4.8s (1.3s); green checks stamp at 4.6s, 4.95s and 5.3s (7 steps each, 0.47s); the All sorted label flips in over 5.6–6.07s and leaves at 7.35s; the panel clears over 7.3–7.8s; the mark drops at 7.62s and the letters T, i, d, y at 7.76s, 7.90s, 8.04s and 8.18s (0.45s each); the tagline fades in over 8.2–8.7s; hold 8.7–11s (2.3s) |
| Easing | Slide-ins power3.out; tear head power2.inOut; the V gap opens with power3.out over 0.7s (shear up to 0.115); the halves pull apart with power2.in (distance 1250px × t²) and rotate 9° × t^1.5 about (970, 990); panel and label exits power3.in; letters fall with power2.in, then a sine hop; the tagline fade is a smoothstep; every movement is sampled at 15 steps per second |
| Camera | Locked frame, no camera move. Time is quantised to `tq = floor(t × 15) / 15` and every moving piece gets a seeded jitter of 1px and 0.4° per step; the jitter stops when each letter settles, so the hold at 8.7–11s is completely still |
| Subject | Letter 520x620px (#e8e0c8) at (800, 500) tilted -7°, invoice 580x660px (#ece9e0) at (1060, 470) at 5°, receipt 460x540px (#f4f1ea, zigzag bottom) at (700, 660) at -4°, bank statement 640x480px (#dfddd5) at (1150, 700) at 3°, all text 28px or larger: INVOICE #2291 at 40px, Receipt — Corner Market with $38.20 at 64px, Checking ••4471 with $4,812.30 at 48px; torn line at x 970 with waves of 26px and 12px and teeth of 3–12px, white fibre band 6–16px wide; cream panel 1240x800px (#efe2c4) at (340, 140) with a 38px header, three 360x320px kraft folders labelled Receipts 48, Invoices 12 and Tax 2026 at 38px, each with a 52px green dot; green paper checks 110px; dark label All sorted 420x100px with 44px text; wordmark letters Tidy at 190px weight 800 (#efe6d2) and a 150px green mark; tagline 46px |
| Sync | The tear head and the opening of the gap run on the same curve, so the cream layer appears exactly where the paper has parted; the halves are clear of the frame at 4.8s, 0.2s after the first check stamps; checks land 0.35s apart and the label starts flipping 0.3s after the last one; the label is readable from about 5.9s to 7.35s (1.45s); the panel and the label leave in the same 0.5s window; the mark starts to drop at 7.62s from above the frame while the panel leaves below; the last letter settles at 8.63s, before the tagline finishes at 8.7s |
| Style | Desk `#141312` built from three low-contrast fibre textures blurred by 1.6px; paper pieces carry a multiply fibre texture at 60% opacity and a faint sheen; shadow is `drop-shadow(0 1.3×lift px 1.8×lift+1 px rgba(0,0,0,0.6))` with lift 2 at rest and up to 6 in the air; one accent green `#2fbf4f`; kraft folders `#d9ae6f`; Inter 700–800 for headings; letters get a displacement-map deckle edge and a light rim; vignette reaching 50% at the edges and a soft dark shade behind the lockup |

## Why it works

Everything is flat paper, and three cues make it read as cutout animation: ragged cut edges, a shadow that grows with lift, and motion that jumps in steps. All movement is sampled at 15 steps per second with a seeded jitter of 1px and 0.4 degrees per step, so the pieces shuffle like hand-moved cutouts at half the 30 fps frame rate. The four documents (a letter, an invoice, a receipt and a bank statement) land in a messy pile, each with a small bounce, and then the tear carries the film. A jagged line runs down the whole pile. Each half is a copy of the pile clipped at the tear and sheared about the tear head, so a V gap opens above the head and widens as the head travels down; then the halves rotate away and leave. Both cut edges show a band of white paper fibre, and the cream layer underneath shows only through the gap, with a soft shadow along each torn edge, so the viewer sees paper ripped open onto the next layer. The sorted Tidy screen is calm by comparison: three kraft folders, each with a green paper dot, green checks stamped on one by one with a squash, and a label that flips in. The paper clears off and the four letters of the wordmark drop in one at a time, each with its own shadow, then hold completely still. There is one accent colour, green #2fbf4f, and the desk is a soft blurred felt, so the only texture that draws the eye is the paper.

## Prompt

> Build an 11-second, 1920x1080, 30 fps product film called Paper Cutout Animation for a fictional product, Tidy (an app that sorts household paperwork). The desk is near-black #141312 with three low-contrast fibre textures (feTurbulence tiles as data URLs) blurred by 1.6px; one accent colour, green #2fbf4f; font Inter. All flat cut paper: each piece is a div with a clip-path polygon whose edge points are offset by up to 2.2px every 26px (seeded), a multiply fibre texture at 60% opacity, and a drop-shadow of 0 (1.3 × lift)px, blur (1.8 × lift + 1)px, rgba(0,0,0,0.6), lift 2 at rest and up to 6 while moving. Put all state in one render(t) function driven by one linear proxy tween from 0 to 11s, no CSS animations. Quantise time: si = floor(t × 15 + 1e-6), tq = si / 15, and add a seeded jitter of 1px and 0.4 degrees per step to every moving piece. Beat 1, 0–2.6s: four documents slide in from the edges (0.55s each, power3.out, with an extra spin of 14–22 degrees) and land in a pile with a 0.38s bounce (lift 2 + 4 × (1 − q) × |cos(1.5πq)|) and a 9px overshoot. Letter 520x620 at (800, 500), -7 degrees, from the left at 0.05s; invoice 580x660 at (1060, 470), 5 degrees, from the top at 0.5s; receipt 460x540 with a zigzag bottom at (700, 660), -4 degrees, from the bottom at 0.95s; bank statement 640x480 at (1150, 700), 3 degrees, with a six-bar chart, from the right at 1.4s. Text 28px or larger: INVOICE #2291 (40px), Receipt — Corner Market and $38.20 (64px), Checking ••4471 and $4,812.30 (48px). Beat 2, 2.6–4.8s, the tear: draw the pile five times (one copy for the area below the tear head, a body and a brightened fibre copy for each half). A jagged line at x = 970 (waves of 26px and 12px plus 3–12px teeth) splits it. The head runs y 130 to 990 over 2.6–3.55s with power2.inOut. Above the head each half is clipped at the line (the fibre copy, filter: brightness(4.5) saturate(0), at the line and the body 6–16px inside it, which leaves a white fibre band) and sheared about the head by up to 0.115 so a V gap opens (power3.out over 0.7s). From 3.5s the halves pull apart over 1.3s: distance 1250px × t², rotation 9 degrees × t^1.5 about (970, 990). Underneath, a cream Tidy panel (1240x800 at (340, 140), #efe2c4) is clipped to the polygon between the two transformed cut lines, with two 26px black strokes blurred by 7px at 55% opacity along the edges as shadow. Panel: header This week · 62 documents (38px), three 360x320 kraft folders (#d9ae6f) labelled Receipts 48, Invoices 12 and Tax 2026 (38px), each with a 52px green paper dot. Beat 3, 4.6–7.3s: green paper checks (110px) stamp on each folder at 4.6s, 4.95s and 5.3s in seven stepped squash frames (scale 1.9, 1.5, 1.0, then 1.22 by 0.74, 0.95 by 1.1, 1.04, 1.0); a dark label All sorted (420x100, 44px) flips in at 5.6s with seven scaleY steps and stays readable until 7.35s. 7.3–7.8s the panel slides down 1300px with a 6 degree rotation (power3.in) and the label flies right. Lockup: a 150px green paper mark with a cream check drops in at 7.62s, then the letters T, i, d, y (190px, weight 800, cream #efe6d2 with a light rim and a deckle edge) at 7.76s, 7.90s, 8.04s and 8.18s. Each drops 760px over 0.45s (first 55% with power2.in, then a 34px hop and a 9px settle) and rests tilted -1.5, 1.2, -0.8 and 1.6 degrees. The tagline Paperwork, sorted. (46px, #f3ebd8, plain sans) fades in over 8.2–8.7s over a soft dark radial shade. Stop jitter once each piece settles; 8.7–11s is still. Add a vignette.

## Often confused with

- [Photo Collage Animation](./photo-collage-animation.md): Photo Collage Animation bursts a tight cluster of photo cards out to the frame edges under a headline; here the paper stays in layers, a jagged tear splits the pile and a second paper layer shows through the gap, and every movement is stepped at 15 per second.
- [Pile-up and Clear](./pile-up-and-clear.md): Pile-up and Clear adds items one by one until the screen is full and then clears them in one step to a result; here the pile is ripped open to reveal the result, and every piece is flat cut paper with a lift shadow.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/paper-cut/hyperframes.json (318 B)
- https://motionboard.app/source/paper-cut/index.html (32.2 KB)
- https://motionboard.app/source/paper-cut/package.json (298 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "paper-cut/hyperframes.json" "https://motionboard.app/source/paper-cut/hyperframes.json"
curl -fsSL --create-dirs -o "paper-cut/index.html" "https://motionboard.app/source/paper-cut/index.html"
curl -fsSL --create-dirs -o "paper-cut/package.json" "https://motionboard.app/source/paper-cut/package.json"
```

Read `paper-cut/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
