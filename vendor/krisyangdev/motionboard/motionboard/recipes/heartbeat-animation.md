# Heartbeat Animation

Motionboard shot name: Pulse Line

A pink ECG trace sweeps across a dark monitor grid with a glowing head dot while a large BPM readout pulses on every spike. The rate climbs from 72 to 128 and recovers to 64, then the trace shrinks into a Halo app card on a phone beside a black ring, and the Halo lockup follows.

- Position in a launch film: Features
- Slug: heartbeat-animation
- Preview video: https://media.motionboard.app/pulse-line.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/heartbeat-animation/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `pulse-line`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- A glowing line sweeps across a dark monitor and the BPM number pulses on every spike
- The beats move closer together as the number counts up to 128
- The trace shrinks into a health app card on a phone next to a black ring

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. First R spike at 0.6s, then one every 25 frames (0.833s, 72 BPM) to 3.6s; rate climbs to 128 BPM over 3.6–5.2s and recovers to 64 BPM over 5.4–6.5s; Resting label 0.2–3.65s, Workout 3.6–6.15s, Recovered in 2 min from 6.1s (0.35s); readout and Workout pill fade 5.95–6.17s; phone rises from 6.15s (0.9s) and ring from 6.35s (0.9s); trace shrinks into the card 6.25–7.2s (0.95s); grid fades 6.3–7.0s; mini trace fades in 6.95–7.25s; scene fades 7.98–8.28s; lockup 8.3–8.72s and held to the end (2.28s) |
| Easing | Phone and ring rise and the lockup use `cubic-bezier(0.16,1,0.3,1)` (expo.out); the trace shrinking into the card uses power3.inOut; label and readout fades power2.out in and power2.in out; grid fade power1.inOut; heart-rate curve smoothstep; the sweep is constant speed (linear); pulse attack is a quarter sine over 0.07s and decay is quadratic to 0.4s; background drift sine.inOut |
| Camera | Locked frame, no camera move. The only scale change is the trace canvas shrinking to 0.27 horizontally and 0.25 vertically into the card, with the line width compensated so it stays about 3px on screen; the background glows drift slowly until 8.3s and then stop |
| Subject | ECG on a 1920x1080 canvas: sweep x 140–1780 (1640px) at 560px/s, baseline y=650, R spike 420px above it, S dip 88px below (0.21), Q 42px (0.10), P bump 50px (0.12) at 0.19s before R and a rounded T wave 109px (0.26) at 0.30s after, with P and T spacing scaled by the square root of the beat interval (minimum 0.72); R is a Gaussian with sigma 0.0105s. Line: 5px #ff4d6d core, 16px stroke at 35% alpha with a 26px blur, 36px halo at 8%, a 2.2px white-pink centre at 60%, tail faded over 1.2s as (1 − age/1.2)^1.5; head dot 11px with a 58px glow. Readout at the top right: heart icon 96px, number 180px weight 700 tabular, BPM 40px. Pill labels 44px in an 80px pill at the top left. Phone 600x980px with radius 84px and a 564x944px screen; card 500x500px with a 460x180px chart box, 64 BPM at 128px and two tiles (HRV 68 ms, Sleep 7h 42m). Ring 380px, matte black conic gradient with a specular arc and a pink LED. Lockup: 168px mark, Halo 176px, tagline 44px |
| Sync | R spike times are rounded to whole frames, so the head dot is on the spike peak on the frame the pulse starts; on that frame the readout scales 1.06, the heart 1.14, the card number 1.05, the card heart 1.2 and the ring LED and a faint glow behind the trace peak together; the number changes to the rate at that beat; the mini trace in the card draws the same signal, so its spikes land on the same frames as the pulses |
| Style | Background `#07090c` with a faint grid (40px lines at 3% white, 200px lines at 6% accent, masked by a radial gradient), one accent pink-red `#ff4d6d`; Inter throughout, numbers 700; static grain at 5% and a vignette; lockup mark is a pink gradient rounded square with a white ring |

## Why it works

One list of R spike times drives everything, so every pulse lines up with a spike on the same frame. The trace, the number, the heart, the ring light and the card all read from that list. The line is a monitor sweep: a head moves left to right at a constant 560px/s and the trace behind it fades over 1.2s, so when the heart rate climbs the beats move closer together on the screen without any extra animation. The head dot rides each spike and the 180px number pulses 1 → 1.06 → 1 at the same moment, so the viewer links the number to the line. The number updates on each beat, which makes the climb to 128 BPM countable. The three labels (Resting, Workout, Recovered in 2 min) tell the story in words that a viewer can read in 1.4s or more. The trace then shrinks into a Halo app card on a phone next to a matte black ring, which shows the product that produced it. There is one accent color, pink-red #ff4d6d, on a near-black screen with a faint monitor grid.

## Prompt

> Build an 11-second, 1920x1080, 30 fps dark product film called Pulse Line for a fictional product, Halo (a health ring). Background #07090c with a faint monitor grid (40px lines at 3% white, 200px lines at 6% accent, masked by a radial gradient), one accent color pink-red #ff4d6d, font Inter. Compute everything that changes from timeline time in one render(t), called from the onUpdate of a proxy tween on a paused GSAP timeline; use no CSS animations and no Math.random.
>
> Heart rate: bpm(t) is 72 until 3.6s, climbs to 128 with a smoothstep over 3.6–5.2s, then falls to 64 with a smoothstep over 5.4–6.5s. Build a list of R spike times: the first at 0.6s, each next one 60/bpm seconds later, rounded to whole frames.
>
> ECG signal: for each beat add Gaussians in time around its R spike: R +1.0 (sigma 0.0105s), Q -0.10 at -0.042s (sigma 0.0085), S -0.21 at +0.04s (sigma 0.013), P +0.12 at -0.19k s (sigma 0.03k), T +0.26 at +0.30k s (sigma 0.055k), where k is the square root of the beat interval divided by 0.833, clamped to 0.72–1. Draw the trace on a 1920x1080 canvas. The sample at time s sits at x = 140 + (560·s mod 1640) and y = 650 - signal × 420, so a head moves left to right at 560px/s and wraps. Redraw only the last 1.2s, sampled every 4ms, in bands whose alpha is (1 - age/1.2)^1.5, with four strokes per band: 36px at 8%, 16px at 35% with shadowBlur 26, a 5px core and a 2.2px white-pink centre at 60%. A head dot (11px, 58px radial glow) sits on the newest sample, so it rides every spike.
>
> Readout at the top right: a heart icon 96px, the number 180px weight 700 with tabular figures, and BPM at 40px. On every R spike, on the same frame, scale them 1 → 1.06 over 0.07s (sine) and back to 1 by 0.4s (quadratic), the heart to 1.14; set the number to the rounded bpm at the latest spike so it counts up in step with the beats. At the top left a pill label (44px text, 80px pill) crossfades with a 10px slide: Resting (0.2–3.4s), Workout (3.6–5.95s), Recovered in 2 min (from 6.1s).
>
> Phone scene: fade the readout and the Workout pill at 5.95–6.17s. At 6.15s a phone (600x980, radius 84, screen 564x944, dark) rises 150px with expo.out over 0.9s; at 6.35s a matte black ring (380px, conic gradient through a ring mask, a specular arc, a pink LED that pulses on each spike) rises beside it. The screen shows Today, a 500x500 card with Heart rate, a 460x180 chart box, 64 BPM at 128px, Today 58 – 128 and two tiles, HRV 68 ms and Sleep 7h 42m. From 6.25 to 7.2s scale the main canvas to 0.27 x 0.25 (power3.inOut) so the trace lands in the chart box, widening the line to stay about 3px on screen; from 6.95s fade to a second canvas drawn at the chart's size that shows a scrolling 2.8s window of the same signal, about 3 beats with a 3px line. Fade the scene at 7.98–8.28s. Lockup at 8.3s: a 168px pink gradient rounded-square mark with a white ring, Halo at 176px, tagline Know every beat. at 44px, settled by 8.72s and still to 11s. Add static grain at 5% and a vignette.

## Often confused with

- [Sound Wave Animation](./sound-wave-animation.md): Sound Wave Animation draws bars from a speech level inside a microphone pill; here one line draws an ECG shape beat by beat, a head dot rides each spike and a readout pulses on the same frame.
- [Line Graph Animation](./line-graph-animation.md): Line Graph Animation draws a data line on axes once; here the line is a repeating beat that sweeps and fades like a monitor and the beat rate changes during the shot.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/pulse-line/hyperframes.json (318 B)
- https://motionboard.app/source/pulse-line/index.html (23.4 KB)
- https://motionboard.app/source/pulse-line/package.json (299 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "pulse-line/hyperframes.json" "https://motionboard.app/source/pulse-line/hyperframes.json"
curl -fsSL --create-dirs -o "pulse-line/index.html" "https://motionboard.app/source/pulse-line/index.html"
curl -fsSL --create-dirs -o "pulse-line/package.json" "https://motionboard.app/source/pulse-line/package.json"
```

Read `pulse-line/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
