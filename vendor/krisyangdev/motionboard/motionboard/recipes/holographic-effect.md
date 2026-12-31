# Holographic Effect

Motionboard shot name: Holo Foil Pass

A silver membership card rises into a spotlight on a dark frame and tilts slowly, and a pastel rainbow band, fine diffraction lines and a few star glints slide across its face while the prism emblem changes colour. The card flips to a calmer back that reads Member since 2026 and Tier: Founding, turns face-on at the upper left, and the Prism lockup settles on the right.

- Position in a launch film: Product reveal
- Slug: holographic-effect
- Preview video: https://media.motionboard.app/holo-foil.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/holographic-effect/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `holo-foil`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- The rainbow band slides across the card as it tilts
- A holographic foil card catching the light
- A membership card flips over to show its back

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Card rises 0–1.4s; slow tilts 1.4–5.6s (rotateY −25°→25° over 1.4–3.9s, then →−10° over 3.9–5.6s; rotateX 12°→−10° over 1.4–5.6s); flip to the back 5.6–6.6s; back holds and drifts 6.6–7.5s; card turns face-on and moves to the upper left 7.5–8.4s; lockup 8.1–8.75s; everything holds still from 8.75s to 11s |
| Easing | Rise expo.out; both tilt legs and rotateX sine.inOut; flip power2.inOut; back drift sine.inOut; turn and move power3.inOut; spotlight fade power2.out and its move power3.inOut; lockup rises expo.out, 0.55s each, starting 8.1s, 8.15s and 8.2s |
| Camera | Locked frame; CSS perspective 1600px with the origin at frame centre. The card starts 760px below, tipped 28° back, rises to rotateX 12°, floats ±5px (sin(1.5t)) during the tilts, rotates 200° to rotateY 190° in the flip, drifts to 172°, then turns to rotateY −6°, rotateX −3°, scale 0.62, centred at (600, 450). The spotlight fades from 35% to 100% over 0–1.4s and follows the card 300px left over 7.5–8.4s |
| Subject | Card 1000x630px, corner radius 36px, 6px thick (five 1px slices between a front face at +3px and a back face at −3px). Front: silver gradient base, embossed PRISM 72px weight 800 with 0.24em spacing, MEMBERSHIP PASS and FOUNDING MEMBER 28px, No. 0042 28px, a 320px faceted prism emblem of six facets in a double ring on the right, a 1.5px inner border 20px in. Foil layers: a 520px rainbow band rotated 24° in `color-dodge`, a 300px counter-band at 60% opacity rotated 30°, an ambient spectrum in `overlay` at 30%, 1px diagonal lines every 5px, coloured fine lines, a radial specular of 560x320px, a 90px streak and 18 star glints of 44px. Back: a 124px foil stripe at 60% opacity, Member since 2026 and Tier: Founding at 30px, prism.pass/0042 at 28px, a 140px muted emblem and 6 glints |
| Sync | One value s = clamp(0.035 × rotateY − 0.02 × rotateX, −1.4, 1.4) drives the foil. The main band centre is at x = 500 + 520s, the counter-band at 520 − 430s, hue-rotate is 100s° on the main band, and the emblem hue is 190 + 58 × facet + 300s. The band centre sits near x = 60px at 2.0s, 890px at 3.5s and 590px at 5.0s. A glint is lit by sin(phase + ry × ka + rx × kb)^5, and three of them are phased to be lit at the final angle, so the hold still shows sparkle. The lockup starts at 8.1s, after the card's right edge has moved left of x ≈ 991px |
| Style | Background `#0b0b10` with a top spotlight and a blurred light cone; the only colour is the pastel spectrum `#7df9ff` `#b388ff` `#ff9ed8` `#ffe08a` `#8dffd0` on a silver card; Inter throughout; lockup mark 130px, wordmark 140px weight 700, tagline 44px `#aab0c6`; static 5% grain from a 480x270 canvas and a vignette reaching 50% at the edges |

## Why it works

The foil is computed from one tilt value, so every layer answers the same angle on the same frame and the card reads as a real foil surface catching a fixed light. Two rainbow bands cross the card in opposite directions, a wide one and a thin one, so at any angle there is some spectrum on the face and the band is in a clearly different place at 2.0s, 3.5s and 5.0s. The faceted prism emblem changes hue with the tilt, which makes it the most colourful part of the card. Fine diagonal diffraction lines, a sliding white highlight and a few star glints that brighten only at certain angles add the sparkle of printed foil. The move has three readable steps: the card rises into the light, tilts slowly so the band sweeps across it, then flips to a calmer back with a single foil stripe. The card turns face-on and shrinks to the upper left while the lockup arrives on the right, so the foil and the brand mark never fight for the same space, and the last 2.25s are completely still. Sparkles stay out of the text lines, so every label remains readable while the foil moves. The colour comes from the foil itself: a pastel spectrum on a silver card in a dark room.

## Prompt

> Build an 11-second, 1920x1080, 30 fps dark product film called Holographic Effect for a fictional product, Prism (a membership pass). Background #0b0b10 with a soft spotlight from above (a radial glow and a blurred light cone), a static 5% grain from a 480x270 canvas and a vignette; font Inter. The hero is a 1000x630px card with 36px corners in CSS 3D: parent perspective 1600px, transform-style preserve-3d, 6px thick (five 1px slices between a front face at +3px and a back face at -3px, backface-visibility hidden). Put all state in one render(t) function driven by a linear proxy tween with onUpdate; no CSS animations, no random calls (seed any randomness). Motion: the card rises from 760px below over 0-1.4s (expo.out, rotateX 28deg to 12deg); rotateY -25 to 25 over 1.4-3.9s and 25 to -10 over 3.9-5.6s while rotateX goes 12 to -10 over 1.4-5.6s (sine.inOut); a +-5px float; a flip to rotateY 190 over 5.6-6.6s (power2.inOut), a drift to 172 over 6.6-7.5s, then a turn to rotateY -6, rotateX -3, scale 0.62 centred at (600, 450) over 7.5-8.4s (power3.inOut). Foil: compute s = clamp(0.035*ry - 0.02*rx, -1.4, 1.4) from the face's wrapped angles every frame and use it for everything. Front face layers in order (isolation: isolate, overflow hidden): a silver gradient base (background-position x = 50 + 40s %); an ambient spectrum of #7df9ff, #b388ff, #ff9ed8, #ffe08a, #8dffd0 at 300% width in overlay, 30% opacity, position 50 + 50s %; the text; a 520px-wide rainbow band rotated 24deg in mix-blend-mode color-dodge, centred at x = 500 + 520s, with hue-rotate(100s deg), using dark pastel stops so the dodge lands on pastels, plus a 300px counter-band at 60% opacity centred at 520 - 430s; 1px diagonal lines every 5px at 118deg and coloured fine lines at 62deg, both overlay, shifting with s; a 320px faceted emblem of six triangles in a double ring whose fills are hsl(190 + 58i + 300s, 88%, 66%) with a glow; a white radial specular at (50 + 1.9ry)% (44 - 2.2rx)% and a 90px streak; 18 seeded star glints whose opacity is sin(phase + ry*ka + rx*kb)^5, placed only outside the text lines; a dark shade of 0.45*(1 - cos ry * cos rx). Front text: PRISM 72px weight 800 with 0.24em spacing, embossed; MEMBERSHIP PASS and FOUNDING MEMBER 28px; No. 0042 28px. Back: a calmer 124px foil stripe at 60% opacity, Member since 2026 and Tier: Founding at 30px, prism.pass/0042 at 28px. Lockup 8.1-8.75s on the right of the card: a 130px faceted Prism mark, the word Prism at 140px weight 700 and the tagline Membership that shines. at 44px, each rising 20px with expo.out in 0.55s, then everything holds completely still to 11s. The spotlight fades 35% to 100% over 0-1.4s and moves 300px left over 7.5-8.4s.

## Often confused with

- [Card Flip Animation](./card-flip-animation.md): Card Flip to Code turns a UI card 180° to show code on its back; Holographic Effect keeps the card tilting slowly and the interest is the foil that changes with the angle, with the flip used once at the end.
- [Product Turntable](./product-turntable.md): Product Turntable turns a solid object through 360° under changing light on white; here a thin dark-room card tilts only ±25° and a foil finish computed from the tilt does the work.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/holo-foil/hyperframes.json (318 B)
- https://motionboard.app/source/holo-foil/index.html (24.5 KB)
- https://motionboard.app/source/holo-foil/package.json (298 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "holo-foil/hyperframes.json" "https://motionboard.app/source/holo-foil/hyperframes.json"
curl -fsSL --create-dirs -o "holo-foil/index.html" "https://motionboard.app/source/holo-foil/index.html"
curl -fsSL --create-dirs -o "holo-foil/package.json" "https://motionboard.app/source/holo-foil/package.json"
```

Read `holo-foil/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
