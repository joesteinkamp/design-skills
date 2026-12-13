# Notification Animation

Motionboard shot name: Notification Stack

A phone fills the frame on a lock screen. Three notification cards from a budget app arrive one by one, the older ones fold into a stack behind the newest, the stack opens into a list and a tap opens the app. The phone then slides left and the Tally lockup appears beside it.

- Position in a launch film: Features
- Slug: notification-animation
- Preview video: https://media.motionboard.app/notif-stack.mp4
- Recipe page (preview film and original side by side): https://motionboard.app/recipes/notification-animation/
- Film length: 11s, 1920x1080

## How to use this recipe

You are a coding agent. The user wants this shot for their own product. Follow these steps.

1. **Know the product.** If the product is clear from the user's repo or conversation, ask nothing and start. Otherwise ask once for: product name, logo file, brand colors.
2. **Pick the output.** If the user's message says a video or their website, do that. Otherwise ask once which one they want.
   - **Video (HyperFrames).** Create a folder named `notif-stack`. Download every file under "Source files" below with the curl commands, keeping relative paths. Adapt `index.html` (see "What to adapt"). Run `npx --yes hyperframes@0.8.209 check` on the untouched copy first and note its result. Preview with `npx --yes hyperframes@0.8.209 preview`, render an MP4 with `npx --yes hyperframes@0.8.209 render` (into `renders/`, named with a timestamp). The same commands are in `package.json` as `dev`, `check`, `render`; pass flags after `--`, as in `npm run render -- --quality draft`. Rendering needs network access for web fonts and GSAP.
   - **Website motion.** Port the GSAP timeline in `index.html` into the user's site, using their stack (React, Vue, Svelte, plain HTML). Build the same DOM structure, keep the timeline's durations, delays and easings exactly, and start it when the element scrolls into view (IntersectionObserver or ScrollTrigger). Respect `prefers-reduced-motion: reduce`: show the final frame as a static state and skip the movement.
3. **What to adapt.**
   - **Brand layer** (product name, logo, colors, fonts, copy): replace directly with the user's.
   - **UI layer** (the product screens, cards, windows, controls shown in the shot): rebuild the user's real UI as clean DOM, from their codebase (components, design tokens) or from a screenshot used as reference only. Never paste a screenshot into the shot.
   - **Motion** (timing, easing, camera moves, layering, stagger, order of events): keep exactly as in the source. This is what the recipe is.
   - The timeline targets UI elements by id and class, and camera moves land on fixed coordinates. Keep the ids the timeline uses, keep row counts and text lengths close to the source, and when the layout moves, update the target coordinates without changing the times.
4. **Fonts.** HyperFrames fetches Google Fonts such as Inter on its own. Some sources use macOS local fonts (PingFang, Songti via `local()`). Use the user's brand font when it can be bundled; for a system font such as SF Pro, use Inter. Check that text still fits its boxes.
5. **Verify.** Compare the render with the preview film on the recipe page at the beat times in the Timing row. The beats, timing and camera should match; only brand and UI content differ.

## Matches requests like

- Notifications drop in one by one and fold into a stack behind the newest
- The stack opens into a list, then a tap opens the app
- The phone slides left to make room for the product name

## Spec

| Item | Value |
| --- | --- |
| Timing | Film 11s. Cards arrive at 0.8s, 2.3s and 3.7s (0.75s each); as each new card lands the older ones move to the next stack level over 0.6s; the stack expands into a list 5.0–5.9s; tap dot at 6.05s and card press at 6.15s; the card opens into the app 6.25–6.95s; app content staggers in from 6.45s and the balance counts up over 6.55–7.35s; the phone moves left and shrinks 7.35–8.45s; icon 7.65–8.45s, wordmark 7.8–8.65s, tagline 8.0–8.7s; the lockup holds still 8.7–11.0s (2.3s) |
| Easing | Card arrival: slide and scale `back.out(1.7)` over 0.75s, opacity power1.out over 0.22s, blur power2.out over 0.4s; stack compression power3.out over 0.6s; list expansion expo.out over 0.8s; app opening power3.out over 0.7s; content stagger expo.out over 0.6s; balance count power2.out; phone move and camera release power3.inOut over 1.1s; icon back.out(1.5); wordmark and tagline expo.out; camera push sine.out |
| Camera | Straight-on and level. The phone (676x1336px) sits at 1.08x, centred, with its top at y=30 and its bottom cropped by the frame. A slow push from 1.0x to 1.025x around (960, 420) runs 0–7.35s. At 7.35s the push releases to 1.0x while the phone moves to x=382, y=45 at 0.74x (500x989px, fully in frame) over 1.1s. After 8.45s nothing moves |
| Subject | Phone body 676x1336px, 104px corner radius, black bezel with a thin lighter edge; screen 640x1300px inset 18px, 86px radius, a 190x54px black island and signal, wifi and battery icons at the top right. Lock screen: blue-violet wallpaper, padlock, Monday, December 7 at 36px, 9:41 at 160px weight 300, two 84px round buttons and a home bar. Cards 600x150px, 34px radius, left 20px and top 400px on the screen, transform origin at the bottom centre; a 60px Tally icon (green rounded square, four white tally strokes and one diagonal strike), Tally at 28px, now at 28px, body at 30px. Stack levels: scale 1, 0.94, 0.88; y 0, 14px, 28px; overlay opacity 0, 22%, 42%. List: card tops 164px apart. Tap dot 76px, ripple 60px growing to 5.2x. App: Balance 30px, $1,284.50 at 72px, a chip at 28px, a Last 7 days chart with seven bars, three Recent rows and a four-tab bar. Lockup: 150px icon, Tally at 140px, tagline at 44px, left edge at x=1044 |
| Sync | Opacity, blur, slide and scale of each card start on the same frame; the older cards start moving to the next stack level on the frame the new card starts to arrive (2.3s and 3.7s); the tap dot lands at 6.05s, the card presses 0.1s later with the ripple starting on that frame, and the two lower cards fade 6.2–6.45s while the opening starts at 6.25s; the balance starts counting 0.3s after the opening starts and stops at 7.35s, the frame the phone starts to move; the icon pops in 0.3s into the phone's move |
| Style | Backdrop `#090a10` with a violet glow behind the phone and 5% static grain; wallpaper gradient `#4658ee` to `#6a4fe2` to `#3b3fb9` with cyan, magenta and violet tints and 7% static grain against banding; cards `rgba(244,246,255,0.66)` with a 26px backdrop blur; one accent green `#1fd18a` (icon gradient `#43e6a6` to `#0c9f69`); Inter throughout, wordmark weight 700, tagline weight 500 in `#a7aec6`; a vignette reaching 30% at the edges |

## Why it works

Every notification arrives with the same three moves (slide down 60px, scale 0.92 to 1, blur 8px to 0), so the viewer learns the pattern on the first card and reads the next two without effort. Older cards stay and compress behind the newest one at scale 0.94 and 0.88 with a 14px offset and a darker overlay, which shows the count and the order at once and keeps the newest card as the only fully lit element. The cards are 600px wide with 30px body text on a phone drawn at 1.08x with its bottom cropped by the frame, so each message is large enough to read in a contact sheet. Arrivals are about 1.4s apart (0.8s, 2.3s, 3.7s), long enough to read a one-line message. At 5.0s the stack expands into a list so all three messages can be read again, and a tap on the top card opens the app, so the notifications lead into the product's own screen. The balance counts up to $1,284.50 at 72px, the largest number in the film. One accent, green #1fd18a, comes from the app icon. The phone then shrinks and moves left and the lockup takes the space it leaves.

## Prompt

> Build an 11-second, 1920x1080, 30 fps product film called Notification Stack for a fictional product, Tally (a shared-budget app). Background #090a10 with a violet radial glow behind the phone and 5% static grain from a seeded PRNG; one accent colour, green #1fd18a; font Inter. Draw a phone in CSS: a 676x1336px body with a black bezel, 104px corner radius, and a 640x1300px screen inset 18px with an 86px radius, a 190x54px black island and status icons at the top right. Place it centred at 1.08x with its top at y=30, so the frame crops its bottom. The lock screen has a blue-violet wallpaper (gradient #4658ee, #6a4fe2, #3b3fb9 with radial tints and 7% static grain), the date Monday, December 7 at 36px and the time 9:41 at 160px weight 300. Notification cards are 600x150px with a 34px radius, at left 20px and top 400px on the screen, all in the same slot with transform-origin at the bottom centre. Each card is frosted (rgba(244,246,255,0.66), backdrop-filter blur 26px saturate 1.6) with a 60px Tally icon (green rounded square, four white tally strokes, one diagonal strike), the title Tally at 28px weight 600, now at 28px grey on the right and a 30px weight 500 body. The messages are Sam paid you $24.00 for Dinner, Rent split: 3 of 3 paid with an SVG green check, and You're $120 under budget this week. Hide cards in CSS (opacity 0) and set y -60, scale 0.92, blur 8px before the timeline. Cards arrive at 0.8s, 2.3s and 3.7s: opacity to 1 over 0.22s, blur to 0 over 0.4s, and y to 0 with scale to 1 over 0.75s with back.out(1.7). When a new card arrives the older cards move to the next stack level over 0.6s with power3.out: level 1: scale 0.94, y 14px, dark overlay 22%; level 2: scale 0.88, y 28px, overlay 42%. At 5.0s the stack expands into a list over 0.8s with expo.out: the middle card goes to y 164px at scale 1, the back card follows 0.08s later to y 328px. At 6.05s a 76px translucent tap dot appears on the top card (scale 1.3 to 0.82); at 6.15s the card presses to 0.965 and back while a 60px white ripple circle grows to 5.2x inside it and fades; the two lower cards fade out 6.2–6.45s. At 6.25s a light app layer (#f3f5fa) opens from the card: animate clip-path from inset(400px 20px 750px 20px round 34px) to inset(0 round 86px) over 0.7s with power3.out while its opacity reaches 1 in 0.12s, and the status icons turn from white to dark. The app shows Balance at 30px, $1,284.50 at 72px weight 700 (counting up from $1,160.50 over 0.8s from 6.55s, power2.out), a chip $120 under budget this week at 28px, a Last 7 days bar chart with seven bars (the last one green), a Recent list (Dinner +$24.00, Rent split $2,400.00, Groceries -$86.40) and a four-tab bar; its items stagger in from 26px below with expo.out from 6.45s. Run a slow camera push 1.0x to 1.025x over 0–7.35s with sine.out around (960, 420). At 7.35s the push releases and the phone moves to x 382, y 45 at 0.74x over 1.1s with power3.inOut. The lockup sits to the right, left edge x 1044 and top 425: the 150px Tally icon pops in at 7.65s (scale 0.6 to 1, back.out(1.5), 0.8s), the word Tally at 140px weight 700 slides in from 36px right with a 10px blur-out at 7.8s (expo.out, 0.85s) and the tagline Money, split fairly. at 44px in #a7aec6 rises at 8.0s over 0.7s. Everything settles by 8.7s and holds still to 11s. Add a faint green glow behind the lockup and a 30% vignette.

## Often confused with

- [Phone Mockup Animation](./phone-mockup-animation.md): Phone Mockup Animation pulls back from a keyboard to a phone and plays a typed request with a streamed reply; here the phone stays large on a lock screen and the content is incoming notifications that stack, expand and open the app.
- [Dock Arrival](./dock-arrival.md): Dock Arrival shows a new app arriving in a desktop Dock and opening a window with a cursor click; here messages arrive on a phone lock screen and a tap on the top card opens the app.

## Source files

Runnable HyperFrames project, 3 files.

- https://motionboard.app/source/notif-stack/hyperframes.json (318 B)
- https://motionboard.app/source/notif-stack/index.html (25.8 KB)
- https://motionboard.app/source/notif-stack/package.json (300 B)

Download all of them:

```sh
curl -fsSL --create-dirs -o "notif-stack/hyperframes.json" "https://motionboard.app/source/notif-stack/hyperframes.json"
curl -fsSL --create-dirs -o "notif-stack/index.html" "https://motionboard.app/source/notif-stack/index.html"
curl -fsSL --create-dirs -o "notif-stack/package.json" "https://motionboard.app/source/notif-stack/package.json"
```

Read `notif-stack/index.html` in full after downloading it, before adapting it: it holds the whole composition and its GSAP timeline.
