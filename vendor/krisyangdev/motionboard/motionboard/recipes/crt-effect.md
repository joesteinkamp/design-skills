# CRT Effect

Motionboard shot name: CRT Power Cycle

A black screen lights as a bright line that opens into an amber terminal. A deploy command types, a progress bar fills and two check lines appear under scanlines and a soft glow. The picture then collapses to a line and a dot, and the Termloop lockup lights up on the dark glass.

- Position in a launch film: Ending
- Slug: crt-effect
- Preview video: https://media.motionboard.app/crt-power.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/crt-effect/
- Film length: 11s, 1920x1080
- Original reference: Claude Fable 5.1 (YouTube, 0:34) https://www.youtube.com/watch?v=ROF2Nv_KjOM&t=34s

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `crt-power`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- The screen switches on as a bright line that opens into a picture
- An old amber monitor with visible scanlines and a glow around the text
- The picture shrinks to a line, then a dot, and the brand lights up on the dark glass

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Beam line 0.3s (0.18s); picture opens 0.5–1.0s with a 5% overshoot and a flash; title letters 1.0–1.63s (0.09s apart); status line 1.75–2.35s; command types 1.9–2.85s; build line 2.95s; progress bar fills 3.0–3.85s; result lines 3.95s and 4.15s; prompt 4.4s; refresh band rolls 1.4–5.3s; power-off squash 5.6–5.85s (0.25s); line to dot 5.85–6.15s (0.3s); dot fades 6.2–6.75s and the afterglow to 7.06s; lockup mark 7.1s (0.6s), wordmark letters from 7.3s (0.07s apart), tagline 7.95s (0.5s); settled at 8.45s and held to the end (2.55s) |
| Easing | Line snap-on and picture opening expo.out, settle sine.inOut; white-out and flash power2.out; power-off squash power2.in and line shrink power3.in; afterglow and lockup fades power2.out; typing is stepped from timeline time with a seeded 26–54ms gap per character, the progress bar fills with a cubic ease-in-out in 26 character steps, the cursor blinks every 0.4s; the refresh band is linear |
| Camera | Locked, straight-on, no camera move. The picture sits inside a 1600x900px glass centred in the frame, in a 1800x1020px bezel; the curved-glass feel comes from the rounded mask, a 130px inner shadow and a radial edge darkening, with no lens warp on the content |
| Subject | Glass radius 110px by 90px, bezel radius 130px. Title TERMLOOP from 5x7 cells, 15px squares on a 17px pitch, 119px tall and 800px wide, left edge of the text block at 360px in the glass; status line 32px mono at 68% opacity; command and output lines 40px mono on a 60px line height; progress bar 26 characters of █ and ░ with a percentage; two ✓ lines; block cursor 22x38px. The beam is 1600x8px with a glow; the dot is 14px with a 240px radial afterglow. Lockup: a 150px amber rounded square mark with a dark > and _, the wordmark Termloop at 140px and the tagline at 44px mono, centred in the glass |
| Sync | The line is on screen 0.2s before the picture opens and the flash peaks 0.05s after it starts; the first result line lands 0.1s after the bar reaches 100%; the squash ends on the frame the line takes over and the line becomes the dot on the frame it reaches 14px; the bezel's amber spill rises with the picture, falls with the power-off and returns for the lockup; flicker and the refresh band stop before the lockup, so nothing moves from 8.45s |
| Style | Black, one accent amber `#ffb000` with the title highlight `#ffd05a`; scanline 2px at 34% black on a 4px period; 3px R/G/B multiply mask; bloom copies at 6px blur (50%) and 26px blur (60%); red `#ff3a14` copy 1px left at 62% and blue `#4a78ff` copy 1px right at 50%; flicker ±1.5% from 0.95s to 5.6s; wordmark Inter 700 with a soft amber glow, terminal text in the system monospace |

## Why it works

A CRT is recognised from a few signals that all come from the glass, so every one of them is a separate layer on top of a clean picture: a dark line every 4px, fine red, green and blue stripes, a soft glow around bright text, a 1px red and blue offset, edge darkening inside a rounded glass and a faint flicker. None of them uses snow, noise bars or tracking errors, which keeps the picture sharp enough to read at 40px and keeps the look apart from tape and static. The power-on and power-off give the shot its story: a line opens into a picture, and later the picture collapses to a line, then a dot, then dark. The terminal content fits the screen, because a deploy command with a filling progress bar and two check lines is a short sequence with a clear result, and the result lines land with more than 1.4s left before the power-off. The lockup comes back on the same dark glass, so the tube that went out is the tube that shows the brand, and it holds still after the phosphor has warmed up. There is one color, amber #ffb000.

## Prompt

> Build an 11-second, 1920x1080, 30 fps product film called CRT Power Cycle for a fictional product, Termloop (a terminal app). The frame is black with one amber phosphor color, #ffb000. Draw a dark bezel 1800x1020px (radius 130px, near-black brown gradient) with a glass 1600x900px centred in the frame (radius 110px by 90px, overflow hidden) and a soft amber spill on the bezel that follows the picture's brightness. Put each CRT effect on top of the picture as its own layer: scanlines (a repeating 4px pattern with 2px of black at 34%), an aperture-grille mask (3px-period stripes of light red, green and blue with mix-blend-mode multiply), bloom (two blurred copies of the picture, 6px at 50% and 26px at 60%, mix-blend-mode screen, placed under the scanlines), convergence (a red #ff3a14 copy 1px to the left at 62% and a blue #4a78ff copy 1px to the right at 50%, mix-blend-mode screen), edge darkening (a radial gradient that is clear to 42% and 68% black at the rim, plus a 130px inset shadow), a very soft diagonal sheen at the top left (peak 5%), a brightness flicker of ±1.5% from two summed sines between 0.95s and 5.6s, and one 300px refresh band (10% amber) that rolls down the glass from 1.4s to 5.3s. Use no snow, no noise bars and no tracking errors. Drive everything from one render(t) function on a single paused GSAP timeline; typed text, the progress bar and the cursor are computed from timeline time. Power-on: black until 0.3s; an 8px bright line grows from the centre to full width (0.3s, 0.18s, expo.out); at 0.5s the picture opens from a line at 0.8% height to 105% (0.34s, expo.out) and settles to 100% (0.16s, sine.inOut) while a white layer fades out over 0.55s and a glass flash peaks at 50% at 0.55s. Terminal, monospace 40px with a 60px line height, text block left edge at x=360 in the glass: the title TERMLOOP built from 5x7 cells (15px squares on a 17px pitch, 119px tall) appears one letter every 0.09s from 1.0s; at 1.75s the line v2.4.1 · tty1 · 48 sessions restored (32px, 68% opacity) types at 60 characters per second; at 1.9s the command $ termloop deploy --prod types over about 0.95s with a block cursor; building 14 services... appears at 2.95s; a 26-character bar made of █ and ░ with a percentage fills from 3.0s to 3.85s with a cubic ease-in-out; ✓ 14 services live in 8.2s appears at 3.95s and ✓ rollback point r-2291 saved at 4.15s; a new $ prompt with a block cursor blinking every 0.4s appears at 4.4s. Draw the checkmark as an SVG path so it does not depend on a font. Power-off: at 5.6s the picture squashes to a white line 0.8% high in 0.25s (power2.in); an 8px bright line takes over at 5.85s and shrinks to a 14px dot in 0.3s (power3.in); the dot fades over 0.55s from 6.2s while a 240px radial afterglow fades over 0.85s from 6.21s; the bezel spill drops to zero from 5.65s over 0.6s. Lockup on the same dark glass, with the scanlines and mask still on and everything else static: from 7.1s the mark (a 150px amber rounded square with a dark > and _) fades in over 0.6s, the wordmark Termloop (Inter 700, 140px, amber with a soft glow) lights up letter by letter from 7.3s every 0.07s, and the tagline Your shell, remembered. (44px monospace) fades in at 7.95s. Everything is settled by 8.45s and holds still to the end at 11s.

## Often confused with

- [VHS Effect](./vhs-effect.md): VHS Effect adds tape errors: noise bands, colour bleed, tracking shifts and a rolling picture. Here the picture stays clean, and the CRT look comes from scanlines, a phosphor mask, bloom, edge darkening and a power on and off.
- [TV Static Effect](./tv-static-effect.md): TV Static Effect changes the channel into full-screen snow and rolls the picture. This film has no snow and no roll: the screen stays stable, shows a terminal and ends with the tube collapsing to a dot.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/crt-power/hyperframes.json (318 B)
- https://motionboard.app/source/crt-power/index.html (17.4 KB)
- https://motionboard.app/source/crt-power/package.json (298 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "crt-power/hyperframes.json" "https://motionboard.app/source/crt-power/hyperframes.json"
curl -fsSL --create-dirs -o "crt-power/index.html" "https://motionboard.app/source/crt-power/index.html"
curl -fsSL --create-dirs -o "crt-power/package.json" "https://motionboard.app/source/crt-power/package.json"
```

Read `crt-power/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
