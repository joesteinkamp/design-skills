# Matrix Rain Effect

Motionboard shot name: Glyph Rain

Green glyph columns of three sizes fall on black. They slow, and bright cells in the middle lock in to spell CIPHERLINE. The rain falls away, the word becomes a Secrets panel whose values decrypt character by character, and the Cipherline lockup follows.

- Position in a launch film: Opening
- Slug: matrix-rain-effect
- Preview video: https://media.motionboard.app/code-rain.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/matrix-rain-effect/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `code-rain`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- Green code falls down the screen and the glyphs in the middle stop to spell a word
- The rain falls away and the word turns into a panel of secrets
- Masked values flicker through random symbols and settle into real text

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Rain fills the frame 0–3.0s (35% of the columns are already falling at frame 0, the rest start within 1.2s); columns slow 3.0–4.1s; the word's cells lock 3.0–4.1s, each flickering for the 0.4s before its lock, and the full word is held 4.1–5.3s; no new columns from 5.0s; the rain is wiped off the bottom 5.05–6.4s; the word's cells fall 5.3–5.85s; the panel fades in 5.45–5.95s; rows decrypt 5.75–6.65s; the panel is legible 6.65–8.08s and fades out 8.08–8.3s; mark 8.32–8.62s; wordmark letters settle 8.4–8.67s; tagline 8.48–8.72s; the lockup holds still 8.75–11.0s (2.25s) |
| Easing | The rain is linear in a warped clock; speed changes use smoothstep (slow-down 3.0–4.1s, speed-up 5.0–5.9s); the wipe edge accelerates as y = −250 + 1700 × q² over 5.05–6.4s and the word's cells fall under gravity of 1800px/s²; panel fades and scale use smoothstep; the mark pop and the row checks use power3.out |
| Camera | Locked frame with no camera move. The motion comes from the rain speed: 1× until 3.0s, 0.32× from 4.1 to 5.0s, 2.4× from 5.9s. Bloom is two downscaled copies of the canvas added back with lighter blending (480x270 at 40% and 240x135 at 32%), plus a vignette that reaches 55% at the edges |
| Subject | Three rain layers on fixed grids: far 16px cells (72% of columns, 150–250px/s, trails of 12–30 glyphs, brightness 0.42), mid 24px (76%, 330–520px/s, trails 10–26, brightness 0.78), near 36px (60%, 560–820px/s, trails 10–22, brightness 1.0); trail alpha falls as (1 − d/(n+1))^1.6; 38 katakana-like glyphs drawn as strokes, the digits 0–9 and eight capitals, 30% mirrored; head glyphs change every 3 frames and trail glyphs every 8–25 frames. The word CIPHERLINE is a 5x7 letter grid of 22px cells, 154px tall and 1298px wide, with a soft dark ellipse (up to 78%) and a black backing behind each cell. The panel is 1160x640px with a 22px radius, a Secrets title at 44px and four rows STRIPE_KEY, DB_PASSWORD, OPENAI_TOKEN and DEPLOY_KEY in 30px monospace on a 104px pitch. The mark is a 140px hexagon with a keyhole cut-out |
| Sync | Each word cell flashes near-white for 0.13s at its lock time; the word's cells fall at 5.3–5.85s while the panel fades in from 5.45s; rows start 0.12s apart, each character settles at 0.16 + 0.02 × its index seconds after its row starts and flashes white for 0.1s, and a check appears 0.05s after the last character of a row; the panel is fully gone at 8.3s, 0.02s before the mark appears |
| Style | Black `#010503` with a faint green haze, one accent phosphor green `#38ff7a`, head glyphs `#eafff1`, locked word cells `#78ffa6`, decrypted values `#c8ffdc`, tagline `#9bc7ab`; Inter for the title, chip and wordmark (Cipher white, line green), a monospace stack for the rows; no grain |

## Why it works

The whole film is drawn on one canvas from timeline time, so any frame can be rendered by itself. The rain has three depth layers: far glyphs are small, dim and slow, near glyphs are 36px, bright and fast, so depth reads at once. Each column has a near-white head with a glow and a trail that fades to dark green, and glyphs change on seeded frames, so the rain keeps shimmering. The word forms from cells of the rain itself that light up and stop changing while the rain keeps falling around them, so the viewer sees the rain turn into the brand name. Then no new columns start, the rain falls off the bottom, and the word's cells fall with it as a dark product panel fades in; its secret values decrypt character by character, which shows what the product does in the same frame. The panel clears before the wordmark appears, and the lockup then holds completely still for 2.25s with no rain. There is one accent color, phosphor green #38ff7a.

## Prompt

> Build an 11-second, 1920x1080, 30 fps product film called Matrix Rain for a fictional product, Cipherline (a secrets manager for developers). Draw everything on one 1920x1080 canvas from timeline time: one paused GSAP timeline whose onUpdate calls render(t), with no requestAnimationFrame, Math.random or Date. Background #010503 with a faint green haze at the centre, phosphor green #38ff7a, head glyphs #eafff1 with a glow. Pre-render glyph sprites: 38 katakana-like glyphs drawn as stroke polylines, digits 0–9 and a few capitals, 30% mirrored horizontally. Rain has three depth layers on fixed grids: far 16px cells (72% of columns, 150–250 px/s, trails of 12–30 glyphs, brightness 0.42), mid 24px (76%, 330–520 px/s, trails 10–26, brightness 0.78) and near 36px (60%, 560–820 px/s, trails 10–22, brightness 1.0). Each column has a bright head glyph and a trail whose alpha falls as (1 − d/(n+1))^1.6. Make every column a function of a warped global clock tau(t) so any frame can be drawn: head row = floor(speed × (tau − delay) / cell), a random gap of up to 450px before a column restarts, 35% of columns already falling at frame 0 and the rest starting after 0–1.2s. Pick glyph ids from an integer hash of layer, column, row and frame block: head glyphs change every 3 frames, trail glyphs every 8–25 frames. Rain speed factor: 1 until 3.0s, smoothstep down to 0.32 by 4.1s, 0.32 until 5.0s, smoothstep up to 2.4 by 5.9s. From 3.0 to 4.1s assemble the word CIPHERLINE in the centre from a 5x7 letter grid with 22px cells (154px tall, 1298px wide): each cell flickers random glyphs for 0.4s, locks at 3.0 + 1.1 × (0.6 × x position + 0.4 × random) seconds, flashes near-white for 0.13s, then stays #78ffa6 with a glow and a fixed glyph. Put a black backing behind each lit cell and a soft dark ellipse (up to 78%) behind the word so it reads over the rain. From 5.0s no column starts a new cycle, and from 5.05 to 6.4s a soft edge sweeps down the frame (y = −250 + 1700 × q²) and erases the rain above it. At 5.3–5.85s the word's cells fall (gravity 1800 px/s², fade over 0.5s) while a dark 1160x640px panel with a green border fades in over 5.45–5.95s: header Secrets (44px, weight 700), a production chip and four rows STRIPE_KEY, DB_PASSWORD, OPENAI_TOKEN and DEPLOY_KEY in 30px monospace on a 104px pitch. Each value starts as masked dots and decrypts character by character from 5.75s (rows 0.12s apart; a character shows random symbols until 0.16 + 0.02 × index seconds after its row starts, flashes white for 0.1s, then settles at #c8ffdc) and a green check pops in at the end of each row; all rows are legible from 6.65 to 8.08s. Fade the panel out over 8.08–8.3s. Lockup: a 140px green hexagon mark with a keyhole cut-out pops in over 8.32–8.62s, the word Cipherline (Inter 700, 140px; Cipher white, line #38ff7a) decrypts letter by letter from 8.33s and is settled by 8.67s, and the tagline Secrets, kept. (44px, #9bc7ab) fades in over 8.48–8.72s. Hold completely still from 8.75 to 11.0s with no rain. Add bloom with two downscaled copies of the canvas (480x270 at 40% and 240x135 at 32%) drawn with lighter blending, and a vignette.

## Often confused with

- [Dot Matrix Animation](./dot-matrix-animation.md): Dot-Matrix Glyph quantizes one graphic into a grid of points; Matrix Rain drops columns of glyphs and locks selected cells into a word.
- [Glitch Effect](./glitch-effect.md): Glitch Effect tears and shifts a finished frame in hard steps; here the rain is generated from glyphs and the cells that stop changing assemble a word.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/code-rain/hyperframes.json (318 B)
- https://motionboard.app/source/code-rain/index.html (24.1 KB)
- https://motionboard.app/source/code-rain/package.json (298 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "code-rain/hyperframes.json" "https://motionboard.app/source/code-rain/hyperframes.json"
curl -fsSL --create-dirs -o "code-rain/index.html" "https://motionboard.app/source/code-rain/index.html"
curl -fsSL --create-dirs -o "code-rain/package.json" "https://motionboard.app/source/code-rain/package.json"
```

Read `code-rain/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
