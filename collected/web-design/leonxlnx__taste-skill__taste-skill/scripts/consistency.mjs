#!/usr/bin/env node
// consistency.mjs: the faults a reviewer marks by eye, found in a real browser.
//
// Usage (serve the page, or pass the file; use your own Chrome profile folder):
//   node consistency.mjs <url or file> [--widths 1440,1024,820,768,390] --profile <dir>
//     [--category "kettle"] [--audience "small offices"] [--place "Porto,Ribeira"]
//     [--products "Kettle One,Kettle Two"] [--primary "Order a kettle"] [--known-brand] [--page tech|gaming|software|product|place|service]
//     [--tech-subject] [--address-allow "Weserstraße 58|+354 555 0142"] [--rhythm-widths 1440,768,390] [--tiles-tol 24]
//     [--out dir] [--root dir] [--port 5200] [--json] [--quick] [--stops] [--no-sweep] [--no-slow] [--no-reduced] [--no-hidden] [--no-gl-fallback]
//     [--no-visuals] [--no-address] [--no-rhythm] [--no-rhythm-expand] [--no-motion-hooks] [--no-tiles]
// --profile: the Chrome profile, a folder of its own in the OS temp folder or the project's .taste-skill folder, never
// outside the project; a relative one that leads out of the current folder (../prof) is replaced, with a warning, by
// .taste-skill/chrome-consistency.
// The copy flags take comma lists. Without --category the terms come from a <title> written as the starter has it,
// "Name: what it is for whom" ("Larkmoor: electric kettles for small offices"); with neither, the headline check warns.
// --page (or --type) is the page's kind (SKILL.md section 1); without it the kind is read from what the page declares: the
// starter and the layouts write <html data-type>, <meta name="page-type"> (the same value), <meta name="site-kind"> and, on a
// place, <meta name="page-kind" content="place"> (read in that order); a <meta name="taste-kind" content="tech|gaming|software|
// product|place|service"> is only a last alias, read after those and before the title (then the category or the title);
// with none of them effects-fit WARNs. Tech and gaming are judged as software, with the house allowance. On a product
// or a place, a section of prices, rooms or goods needs its pictures like any other, and plan cards warn.
//
// It opens the page in its own headless Chrome (stopped by its own PID), serves a local file on a free port from
// 5200-5299 (or --port and the 9 after it), walks every screen at each width, and prints every finding as FAIL or
// WARN with the element, what is wrong, a crop (red: the element; dashed blue: what it is measured against) and a
// one-line fix, then a table of every check as PASS, WARN or FAIL. FAIL: the builder must fix it (or report why it is false). WARN: look at it.
// Exit 1 when anything FAILs, 0 when clean, 2 when the page could not be checked. Node 22+, no dependencies.
//
// The checks (each element is judged once, on the first screen that shows it whole):
//   layout     off-grid, stagger (rows of a list at different lefts), top-stagger (boxes in a row at different tops),
//              right-edge, centre-axis (centred off its box; centred on the screen when the content column is not),
//              tilt (and text on an SVG curve), row-gap, section-gaps, hole (an empty space inside a section or card),
//              heading-align (one or two section headings centred among left-aligned ones, WARN)
//   containment  spill, off-viewport, fold-card (a card cut by the first screen's bottom), hover-spill (cards hovered
//              one by one), overlap-text (a box over a line of text)
//   text       cut-text, fold-cut (a heading sliced by the fold), marquee (a running line cut mid-word), orphan,
//              contrast, busy-ground (text over a busy part of a picture), heading-scale (h1 > h2 > h3, one size each,
//              and no heading whose letters are smaller than the text under it)
//   nav        nav (the bar against the content; a gap over 24px or pieces past the edges FAIL), nav-covers (a fixed
//              tab, pill or narrow bar over text), nav-family (one type and one form on every screen), nav-labels
//   buttons    button-styles (look, height and label size; a pair at one height), button-shape, same-action,
//              label-centre, button-picture, fake-button, stranded-action, cta (hero, priced cards, closing section),
//              link-styles (text links in 3+ looks, WARN)
//   motion     scroll-linked, scroll-reveal (.enter and [data-hl] are not exempt below the first screen), pinned,
//              loop-pause (anything still moving 5 s after it is seen needs a pause button), webgl (more than 4 live
//              WebGL contexts at once, FAIL: mount effects on view, destroy them off screen)
//   visuals    no-visual, card-visual (3+ text-only cards), hidden-visual (a picture only on hover), card-family (cards
//              of one class in two title faces, 4+ siblings in two fills used twice each, striped rows two ways), ui-fit (a
//              fragment's parts past its box or slot), ui-centre (a compact fragment off its panel's middle),
//              dark-ground (on a dark card, the ground behind UI under 3:1), photo-upscale, photo-set, photo-credit
//   copy       copy-headline (the h1 names the category, and the buyer or the place), copy-fact (a number, price,
//              date, place, platform or game genre on the first screen), copy-headings (every heading names a thing), copy-buttons (a verb
//              and an object; never "Learn more"), copy-actions (2 in the hero, 10 labels, one wording)
//   wiring     links ("#", missing anchors and pages), forms (submitted once with test values on a local page, every
//              request held inside the browser: a form that sends nothing FAILs), assets
//   added in a second pass (faults seen on the first test pages):
//   leftovers  placeholder (a bracketed stand-in, "to be added", Beispielstraße), sample-label (more than two lines that
//              tag figures as samples), caption (a line about the page: how a picture was made, what will follow, what
//              the client has not sent; a licence credit under a picture WARNs: credits go in one footer line)
//   system     effect-repeat (one effect id in more than two sections), card-layout (a kit layout in more than two
//              sections; four cards drawn one way FAIL, a card group in under three placements or on one ground WARNs),
//              nesting (a UI card on a patterned or plain panel in a card, a text box in two boxes), pricing-tiers (plan
//              cards or a ticked price table for what is no subscription, WARN), col-edge (the second column of the
//              page's splits starting at three places or more, WARN), proximity (a caption touching its picture, rows of
//              a grid as close as a picture to its caption, WARN), text-only (a price, quote, question or closing
//              section with no picture, icon or mock at all, WARN)
//   ink        text-contrast (text on a plain ground: body text 7:1, captions, labels and muted lines 4.5:1, large
//              type 4.5 and 3; text inside a drawn mock WARNs), body-size (running text under 16px, WARN)
//   also       copy-actions FAILs more than two hero actions; same-action WARNs a first screen whose nav and hero show
//              two or more actions twice; heading-scale WARNs h3s within 1.3x of the h2s; scroll-reveal also tells a
//              finite animation an IntersectionObserver starts as its box comes on screen. A kit fragment (.ui.ui-*)
//              counts as a drawn mock like [data-ui] (ui-fit, ui-centre, dark-ground judge it).
//   added in a third pass (faults seen on the second test pages; check every width, 1440, 1024, 820, 768 and 390):
//   render     empty-visual (a picture, canvas, effect ground or photo frame showing one colour all over: its ground, a
//              broken or faded picture, a refused effect; judged on the screen showing 60% of it or more), shader-lint
//              (every shader the page compiles or ships, read for GLSL ES reserved words used as names: flat, smooth,
//              centroid, sample, patch, input, output, filter and the rest; a compile or link error FAILs too),
//              gl-fallback (the page again with every shader made to fail: each WebGL piece must show its still
//              fallback, never its bare ground), effects-fit (WebGL on a place, service or plain product page, FAIL; a
//              product with a technical subject, --tech-subject or a tech site-kind, is judged as tech; see v4 below)
//   screens    hero-fill (the next section shows on the first screen; a tablet is 820x1180 and 768x1024), flush (content on an edge
//              where the ground changes: the closing call on the footer, a section's last line on the next band)
//   leftovers  credit-wall (photo credits in more than one footer line), sample-label also FAILs a note that names and
//              figures are examples, caption FAILs a line explaining a picture ("this photo shows", "made in code",
//              "photographs follow"), placeholder FAILs a printed .example address
//   also       nav WARNs a tablet bar left with the wordmark and a menu button (its main action shut in the menu);
//              links WARNs a link to a closed answer or a hidden panel; nav-labels WARNs a dropdown whose 3+ entries share
//              one target; button-styles WARNs phone buttons in two width rules (full width and their own); proximity
//              WARNs a stacked split whose visual sits under 24px from the text above; unit-break, tab-wrap WARN.
//              Measured at rest: the motion layer's link underline (a background line) and tab indicator (a pass-through
//              layer) are no buttons and no fills; a part of a [data-m-loop] or [data-ui-loop] picture that starts on view
//              is a loop, not a reveal; a lit panel (a soft gradient or photograph, no border or tiled pattern) is the
//              card's picture, not a third box; an announcement pill is no button; a box an endless animation moves is
//              not judged for its edges; text in drawn mocks below 4.5:1 is one WARN per width.
//   added in a fourth pass (faults tallied page by page against the earlier test pages):
//   mocks      fade-cut (a row of a mock drawn far fainter than its colour: a mask or a gradient over the mock's edge
//              half-erases it; confirmed on a second picture 1.2 s later, WARN), overlap-text also WARNs a box of a mock
//              laid over the mock's own words (a note card over the manuscript), ui-centre also WARNs one card of a group
//              whose UI sits at another place in its panel than the others', empty-visual also FAILs an effect ground
//              behind its UI card that reads one flat colour while other grounds of the same effect draw
//   pictures   photo-weight (on the phone, a photograph 3x or more wider than drawn, no srcset: its frame shows empty
//              until it arrives, WARN), photo-repeat (one picture shown twice, at every width, WARN: compared by content, so a srcset's width variants and a renamed copy count as one), busy-ground also WARNs detail
//              (|dL*| between neighbouring pixels) or a shadow or bright patch (the 5-95% spread) under words on a photo
//   chrome     nav-current (a bar that stays on screen with 3+ section links, none ever marked for the section you are
//              in, WARN), nav's lopsided check reads a text link by its letters (padding is not seen), fold-cut WARNs the
//              hero's own button cut by the fold, button-contrast (a filled button with no outline under 1.3:1 against the
//              ring of ground round it, WARN), progress-bar (a drag, progress or meter bar: the house rules have none, WARN)
//   copy       copy-length (a headline or section heading of 22+ words or 4+ lines at a desktop width, WARN)
//   spacing    section-gaps also WARNs a band whose padding inside differs from the space outside its edge
//   also       hero-fill is read at every sweep width too (768x1024 is the tablet width); a width the browser cannot
//              walk is tried again, then printed as NOT CHECKED (exit 2), never as a column of PASS; shader-lint knows
//              the GLSL ES 3.00 image and multisample types and, without #version 300 es, switch, default, sampler3D
//   added in v4 (what readers still counted that a script can decide, and two of the house rules)
//   pictures   photo-print (a halftone, dither or engraving canvas drawn over a photograph: FAIL on a product, place or
//              service page, a product with no technical subject or in the hero, else WARN), effects-fit FAILs WebGL on a place or service page (the type read
//              from the title counts) and an effect ground or a print on a product page (a render of the product is fine)
//   layout     split-align (the splits set their text against their visual two ways, top and middle; a picture centred
//              on a text column 120px+ taller, its edges lining up with nothing: WARN), grounds (more than three flat
//              grounds across the page: base, surface, inverse; a lit ground or a photograph is no ground: WARN)
//   screens    fold-action (the hero's main button below the first screen FAILs, a second one WARNs), one-screen (house rule,
//              at a desktop width a section shorter than the screen shows its neighbour's heading or picture, WARN)
//   copy       fact-agree (one day given two opening hours: two ranges FAIL, a range against "from 8 every morning" WARNs; it reads opening
//              hours ONLY, never a product's figures: a unit alone (kg, km/h) is stated for several things on a product page, so two values
//              of it are no disagreement, and no rule may cite fact-agree for a product figure),
//              action-count (the main action on five buttons or more, WARN)
//   chrome     hover (house rule: a filled button, an outlined one, a text link and a nav link hovered once at the first
//              width; a kind whose look does not change within 350 ms WARNs), button-styles WARNs a menu button in a fill
//              no button uses, nav FAILs a tablet bar of wordmark and menu button when the main action would fit (240px+
//              free; read at the top of the page)
//   severity   text-only FAILs a quote or the closing call, and every text-only section when there are two or more (a lone
//              FAQ or price list stays a WARN; a closing call drawn as one great button is its own picture);
//              heading-scale FAILs a figure set over the section headings (1.08x the h2 or more), not only over the h1
//   added in v5 (what the adversarial check found passing)
//   render     empty-visual also shoots each screen again with every picture's, canvas's and effect canvas's own content
//              hidden: the same pixels both times is a visual that shows only its ground, a gradient as much as one
//              colour (confirmed 1.2 s later); a picture loaded but left under 0.1 opacity once the page is scrolled
//              through, still so 1.1 s after it is brought to the middle of the screen (a reveal that never fires); and on
//              a phone over a slow mobile line (1.6 Mbit/s, 400 ms, no cache) a photograph frame still empty 1 s after it came on
//              screen (FAIL over 400 KB, over twice a retina phone's width, or never there; else WARN; --no-slow skips it). gl-fallback also FAILs a host whose look with the
//              shader rejected equals its stylesheet ground with the canvas taken away (no fallback, only a gradient)
//   motion     loop-pause reads every screen by its pixels too (a ticker or a rotating word a script drives) and judges a
//              hero written as <header>; a pause control needs aria-pressed, a label that names pausing or a short label
//              that starts with pause, play or stop. reduced-motion (new): the page again under prefers-reduced-motion:
//              reduce at the first width; anything that animates in on scroll or still moves 1.5 s after it came on screen
//              FAILs (a film with controls WARNs; --no-reduced skips it)
//   screens    hero-fill skips the site's bar before the hero (a sticky <div class="nav">, any block under 200px with a nav
//              or two links); flush measures a section's last item to a rule (a 1px border) between it and the next band
//   leftovers  credit-wall at 1000px and wider FAILs more than one line or block, however many credits the line holds
//              (narrower: a second block, over 220 characters or five lines); placeholder FAILs a printed example.com
//              address and a phone number of zeros, one repeated digit, 555-01xx or 1234567; caption FAILs a line that
//              says where a picture comes from ("not ours", "a similar bar", "stock photo", "for illustration")
//   shaders    shader-lint reads shaders written as arrays of short strings joined with '\n', flags attribute and varying
//              under #version 300 es, the webgl_ and _webgl_ prefixes, gl_ names that are no built-in, and any name with __
//   added in v5 (the house rules and the judges' faults; blocks of their own, --no-<id> skips one)
//   kind       the page's kind from --type, else the page's own marks (<html data-type>, <meta name="page-type">, <meta
//              name="page-kind" content="place">, <meta name="site-kind">), else <meta name="taste-kind"> (a last alias),
//              else the title; on a tech, gaming or software page one big scene ([data-big-scene]) and two scroll moments ([data-scroll-moment], [data-moment])
//              that scroll-linked or pinned would tell are WARNs (house rule: allowed, the reduced-motion pass judges
//              their still)
//   visuals    visual-caption (a caption, description or caption-like line under, over or on a visual of 120x80px or
//              more: a figcaption, a caption class or phrase FAIL; a muted line of 2 rows and 15px or less 32px under
//              it, or a small line over its lower half, WARN)
//   render     visual-empty (every visual of 120x80px or more shot on its own at every width: under 6 colours, 99.8%
//              one colour (a canvas or mount 98%) FAIL, else WARN; a broken picture or background and a diagram mount
//              that never drew FAIL), effect-kind (effects on a place, service or plain product page FAIL; on a tech
//              page more than 4 live contexts, one scene or two moments, or no reduced-motion or phone branch WARN)
//   contact    street-number, postcode, coordinates, company-number, phone-number (a house number, a postcode beside
//              its town, map coordinates, a register, VAT or tax number, a real-format phone or a tel: link in the
//              text, links or JSON-LD, FAIL; --address-allow passes what the brief gives)
//   rhythm     at 1440x900, 768x1024 and 390x844 in its own tab (one screen is exactly 900, 1024 and 844 px, the height shoot.mjs cuts its tiles at: k x 900,
//              the fixed header over the section's top): hero-screen (SR-1: the hero alone on the first screen),
//              section-height (SR-2: one screen or two, 2px either way, also with every answer and tab open),
//              section-air (SR-3), one-section (SR-4: no second section peeking in), one-heading (SR-5: one heading
//              per screen), container-edges (SR-6: equal left and right margins), row-lines (SR-7: card rows on the
//              container lines), split-pair (SR-8: splits top-aligned, text left, one right line), each FAIL
//   motion     motion-layer, count-text, loop-cycle (the motion layer's marks: data-motion without motion.css, a count
//              of no number, a year or a price, a card loop outside 2.5-4 s), hidden-content (text in view that stays
//              hidden until a script reveals it: under reduced motion at the first width, and again with an
//              IntersectionObserver that never calls back, waited 4 s and walked, and with scripts switched off; a closed menu, popup, disclosure,
//              aria-hidden part or an alternate stacked under a shown one is passed; inside a drawn mock WARN, else
//              FAIL; --no-hidden skips the second load)
//   chrome     hover-move (a hovered card or link card that tilts FAIL; one that lifts more than 6px or grows past 1.03,
//              or whose photo zooms past 1.05, WARN: the 2px lift and 1.02-1.03 zoom; first width, with hover-spill)
//   later      (the v5 judges' faults)
//              hover-move also FAILs a linked card or a linked photograph that shows no change at all on hover (its look, its move, its
//              pictures' scale and its parts the same hovered as at rest: the card the motion layer does not reach, or a page that never
//              linked motion.css); a card or photo only the pointer moves is read, a loop or a fragment running by itself is left out
//              credit-wall also FAILs a footer holding more than 2 links that credit photographs (a photographer's page, a source file
//              or a licence), even inside a closed <details>: the footer holds ONE line linking credits.html (photos.mjs credits --write)
//              product-shown FAILs a physical product page whose hero shows no photograph and no render of the product (an img, a picture,
//              a video, a canvas, a [data-object] or [data-print], or a background picture; a UI fragment or a drawn svg is not one).
//              A later pass adds to product-shown the size: the hero product's drawn bounds (the subject inside its still, canvas or
//              photograph, found from its pixels, object-fit and padding applied; the picture's own ground left out) under 60% of the
//              content width of the hero's container FAILs, 60-80% WARNs (at 1000px and wider, in the way the judges read it at 1440).
//              photo-repeat is a FAIL on a product page (one view twice), and there also reads the same VIEW in another colour: two
//              [data-product] frames with one data-product-view (and spec, scene), or two pictures with one file stem less its width and
//              colour suffix, are one picture whatever the colour: WARN, FAIL when they sit in neighbouring sections or share a colour
//              copy-length WARNs a tech, gaming or software page over about 80 words a screen outside the UI mocks (a section over 90, or
//              80 across the page; the words in [data-ui], diagrams, svg and aria-hidden parts are left out; first width, 1000px and wider)
//              same-object WARNs a product, tech, gaming or software page whose object is WHOLE in more than three sections (n >= 4): the
//              section's main visual (the largest picture, render or object in it) shows the object whole. One object is a [data-product]
//              spec in any whole view or colour (and the stills exported from it), a [data-object] or [data-print] id, or a still's file
//              stem less its width, half-size, colour, ground and view suffixes. A use scene (data-product-scene: its setting fills the
//              frame), a detail:<part> close-up, the exploded view and stills named -detail-, -loaded-, -work-, -desk-, -exploded- or by
//              another scene word the page uses are other kinds of picture and are not counted; it names the sections
//   one id     a visual empty-visual tells is not told again by visual-empty, a line caption tells not again by
//              visual-caption, the WebGL effects-fit tells not again by effect-kind
//   added in v5i (what the second adversarial check found)
//   fixed      section-air's divider test passes a box with side borders, a corner radius, a ground or a shadow (a card,
//              a frame, a form box) and a line inside a picture, mock, frame or card; webgl FAILs above 4 live contexts
//              (the cap every skill file states); effects-fit and photo-print judge a product with a technical subject
//              as tech; shader-lint takes a name the source #defines (three.js's "#define attribute in"); the address
//              checks read closed answers, hidden panels and the page head (title, meta description, og:, twitter:),
//              and a bare number in a mock or a stat or spec row, a round figure (4000 Bookings) or a year-led serial
//              (2026-041) is a postcode only beside an address; a mailto: on .example is no stand-in; --no-hidden is
//              shown as not checked; a page with no kind WARNs (effects-fit)
//   added      section-height T-snap (scroll-snap-type anywhere FAILs, ST-02); a scene's section keeps its 1H/2H FAIL
//              with the hold fix, and section-air leaves its held stage out of the gap and the fill; loop-cycle reads
//              [data-ui-loop] fragments and [data-diagram] pulses (CSS, Web Animations and SVG <animate>); effect-kind
//              FAILs a second [data-big-scene] and a data-fx ground beside the big scene (MO-16, MO-23)
//   added later (the tiles block: section-tile)
//   screens    section-tile (a section tile showing two sections: at 1440x900 a section not one or two screens tall,
//              24px either way, whose tile or the screen a whole screen on from its top shows another section's
//              heading, text or picture, FAIL; only its ground, 24px or more, WARN; at 390x844 only a section
//              shorter than the screen; not told again when hero-screen, section-height or one-section tells it)
//   added later (a font the page asks for that never loads)
//   type       font-load (the first family of each stack the type tokens, the h1, the h2s and the body text ask for: a web
//              font no loaded face answers once the fonts are ready, a missing or misspelt font link or a family nothing
//              loads, WARN, named with where it is used; generic families and system faces pass; first width)
//   added in 2.5.1 (the finish gate: fewer false FAILs on the kit's own pages, and what the 44-site test showed)
//   screens    empty-area (its own block, --no-area: per section at every width, the hero included, the rows with no
//              content above and under it and the empty width beside content that covers under half the container
//              for 25% of a screen or more, over 35% of the section's area inside its container WARN, over 50% FAIL; a
//              picture, a visual or a mounted moment holding the space fills it; a ground or frame is no content)
//   motion     every kind deals a hero entrance ([data-enter], motion.md) and one or two moments ([data-moment]): what
//              follows the scroll, holds or enters inside a moment's section is a WARN on every kind (cards, rows or tiles
//              entering one by one stay a FAIL), the entrance is no reveal, effect-kind passes a moment dealt to the
//              page's kind (assets/moments/index.json "pages") and FAILs one off it; hidden-content also walks the page
//              with scripts switched off
//   layout     the centred hero's words stand on the page axis and a box hero's (film, photo) on its box's padding;
//              a [data-product] frame is the box split-pair and T6 measure; a hero's text column may end on a column
//              end before the split line (span-5); a line's top is its block's top when the block trims its leading;
//              stagger leaves drawn mocks (a chat, a diff) alone; heading-scale leaves a dealt moment's display type alone
//   copy       copy-fact also takes the platforms, a game's genre or a place after in, at, near or from
//   basics     (its own block, --no-basics: the professional basics the 44-site test found missing)
//              access: a11y-name, img-alt, field-label, heading-order, tabindex, focus-ring, menu-toggle FAIL,
//              skip-link WARN; keyboard (a Tab walk at the first width through the first screen and the main action):
//              focus-visible (no change, under 3:1 or nothing to see FAIL, a ring that fades in WARN), focus-hidden (under
//              the fixed header or bar); head: lang, page-meta, share-meta; claims: action-repeat (one action 3+ times on
//              a screen FAIL, nav and hero on a desktop WARN), map-link (no street, or a whole town), open-now (from
//              assumed hours), assumed (every data-assumed fact listed for the report), run-on (a heading's grey sentence
//              with no stop before it); forms: form-fields, form-send (a thank-you with nothing to send to FAIL, a mailto
//              stand-in on .example WARN)
//   added in 2.5.1 (the phone: what the 44-site test showed at 390, measured at every width of 600px and less)
//   phone      collide (FAIL: two lines of words laid over each other, the words of one section on a picture, button or
//              card of another (a section too short for what it holds runs into the next), a button with a picture or card
//              laid over it, and, at rest (the top of the page and its end), a fixed bar over words, a button or a picture
//              nothing scrolls out from under it; a line's box is its line-height, the part its clipping boxes leave;
//              drawn mocks, marquees and parts that move with the scroll are left out), tap-size (a link, button, field,
//              summary or tab outside a line of running text, a short sentence included, under 44px tall: under 32 tall
//              or 24 wide with another target less than 8px away FAIL, else WARN; a transparent ::before or ::after laid
//              past the box counts, a checkbox takes its label's box; one finding per look, with the count), and a narrow
//              pass (--narrow 320, the default whenever a width is a phone; --no-narrow skips it): the page at 320x640
//              walked to its foot, collide and tap-size on every screen, the first screen's fold (fold-card, a WARN at
//              320), and every block that runs past the screen's edge (a body clip hides the sideways scroll, never the
//              cut) told as off-viewport with its crop
// Then the first screen at 1280, 1152, 1024, 896 and 768 for cut text, spills, overflow and nav faults (--no-sweep
// skips it). Chrome runs headless on the CPU (--disable-gpu --use-angle=swiftshader), one Chrome at a time, and never
// lets a page hold more than 4 live WebGL contexts: past 4 it frees the oldest one far off screen, or refuses the new
// one (that effect is then measured as its fallback); the webgl check says so. Hover, loop and form passes run at the
// first width only. A fault inside a scroll-linked animation is a
// WARN (the animation is the FAIL). --quick skips the scroll stepping and the reveal walk (an IntersectionObserver reveal,
// a held section and a CSS scroll timeline are still told), the hover, loop, form, reduced-motion and hidden-content
// passes, and names them. --stops
// saves every screen. A part caught mid-move on a sweep screen (measured again 0.9 s later) is not told. report.json,
// rendered.html (the page as the browser built it at the first width, which gate.mjs lints for copy) and
// the crops go to --out, else to .taste-skill/consistency beside the page file (.taste-skill/consistency-<name> for a page
// not named index.html, so two pages in one folder keep their own), or to a temp folder for a URL: never into the current
// directory.
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, writeFileSync, statSync, createReadStream, readdirSync, unlinkSync, readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join, resolve, dirname, basename, extname, relative, sep, isAbsolute } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateSync } from 'node:zlib';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf('--' + n); if (i < 0) return d; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const has = (n) => { const i = argv.indexOf('--' + n); if (i < 0) return false; argv.splice(i, 1); return true; };

// ---------------------------------------------------------------- visual: kept as one block
const visualMod = (() => {
// visual.mjs: captions under visuals, visuals that show nothing, and effects that do not fit the kind of page. Its rules:
// a shader string needs a real GLSL sign before it counts as shader code, a data: texture or
// a #filter reference inside a background is no picture to load, a product's own object render is its picture, a data-fx
// ground is no scene, a diagram mount that never drew is empty, and a smooth gradient with nothing on it is nearly empty.
// Its shader lint is left to shader-lint, which reads the same files and every compiled shader. The page is the one
// consistency.mjs has loaded and walked: no Chrome of its own.
//
// Usage:
//   checker    node run.mjs visual.mjs <url or file> [--widths 1440,1024,768x1024,390] [--type place] [--tech-subject]
//              [--no-visuals]
//
//   visuals    visual-caption (a caption, description or caption-like line under, over or on an image, render or visual
//              of 120x80px or more, house rule: a figcaption, a caption class or a caption phrase FAIL, a muted line of
//              2 rows or less and 15px or less 32px under it, or one laid over its lower half, WARN)
//   render     visual-empty (a canvas, effect or diagram mount, svg, picture or background frame of 120x80px or more
//              showing under 6 colours at this width: blank (99.8% one colour, a canvas or mount 98%) FAIL, else WARN;
//              6 colours or more with no detail, a smooth gradient only, WARN; a broken picture or background, or a
//              diagram mount that never drew, FAIL)
//   effects    effect-kind (by the page's kind: --type, data-type, page-type, page-kind=place, site-kind, taste-kind
//              (alias), title; any effect on a place, a service or a product without a technical subject FAILs; tech,
//              gaming and software: a second big scene or a data-fx ground beside it FAILs (MO-16, MO-23); WARN above
//              4 live WebGL contexts, 8 created, one big scene, two scroll moments, or no reduced-motion or phone branch)
// Captions: a figcaption in a figure that holds a visual (told once, at the first width); under a visual (top within 32px
// of its bottom, overlapping 40% of the narrower width): a line whose class names it a caption, a line of 2 rows and 180
// characters or less with a caption phrase ("made in code", "photo of", "fig. 2", "(sample)"), or a muted line of 15px
// or less with no heading 40px under it; over a visual: a caption-like line (FAIL at 15px or less, else WARN); on a
// visual: a small absolute line of 3 words or more in its lower half, unless it sits on a card of its own (a map's
// address card). Headings, links, buttons, nav, header, footer, quotes, prices and licence credits are exempt (caption
// and credit-wall tell credits). Eight findings a width at most, FAILs first, the rest named in the eighth.
// Empty: every visual of 120x80px or more (the outermost of nested ones, the first 40; those past 40 are named in a probe
// note) is brought on screen, the fixed and sticky bars that are not part of it hidden, and its own pixels shot as PNG at
// half scale: each channel cut to 5 bits, a colour counts when it holds 0.1% of the pixels, and its detail is the share of
// pixels whose right or lower neighbour differs by 10 or more in a channel (under 0.2% with 6 colours or more is a smooth
// gradient). A flagged visual is looked at again 1.3 s later. A visual in a scroll scene or a held sticky stage, one
// mid-animation, or one whose WebGL context the checker refused (past its cap of 4) is a WARN, not a FAIL. A picture,
// drawing or background that showed 12 colours or more with detail at the first width is not shot again at later widths.
// Eight findings a width at most, FAILs first.
// Effects: the kind is --type, else the page's own marks (pages declare site-kind and page-type):
// <meta name="page-type">, <html data-type> or <meta name="page-kind" content="place"> naming place, product or service,
// each read on its own; else <meta name="site-kind"> naming tech, software or gaming; else a page type naming one of
// those; else <meta name="taste-kind"> (an alias); else the type read from the title. A product is technical with
// --tech-subject or a site-kind of tech, software or gaming (ST-61, MO-02: hardware is page-type product, site-kind
// tech). No-effect kinds FAIL: WebGL asked for (outside a product's own render: a [data-product] frame's contexts, even when its canvas is gone after a still, are never counted), data-fx, data-scene or data-print
// mounts and photo print objects, data-moment, particle code or 300+ canvas 2D shapes a second, scroll libraries and
// timelines, or a section, card or frame that drifts more than 4px off the scroll (parallax); an effect library WARNs.
// Effect kinds (house rule: one big scene and one or two scroll moments are fine) WARN past 4 live contexts, 8 created
// (a refused ask is no context), one big scene (a data-scene or data-print mount, or a large WebGL canvas that is no
// data-fx ground), two scroll moments, effects with no reduced-motion or phone branch, particle code. The files, the
// particle rate and the drift walk are read at the first width; the WebGL and mount counts at every width, the largest
// kept, so a fault that only comes at a later width is told there.
// Big scenes are [data-big-scene] ([data-scene] is the objects kit's photo scene); a scroll moment is [data-scroll-moment] or
// [data-moment]. MO-16 and MO-23: a second [data-big-scene] FAILs, and so does a data-fx ground beside the big scene
// (outside the scroll moments); more big scenes or large WebGL canvases without those marks stay a WARN.
// Not ported (consistency.mjs has them): the shader lint (shader-lint), webgl-fallback (its gl-fallback pass), and the
// cards and sections that animate in on scroll (its scroll-reveal: on the walked tab they have already been revealed).

const id = 'visuals';
const phase = 'width';
const checks = [
  { id: 'visual-caption', sev: 'FAIL', what: 'a caption, description or caption-like line under, over or on an image, render or visual of 120x80px or more' },
  { id: 'visual-empty', sev: 'FAIL', what: 'a visual of 120x80px or more showing under 6 colours or only a smooth gradient at this width (blank FAILs), or a broken picture' },
  { id: 'effect-kind', sev: 'FAIL', what: 'an effect on a place, service or plain product page; past 4 live WebGL contexts, one scene or two scroll moments on a tech page' },
  { id: 'hero-enter', sev: 'WARN', what: 'a hero that does not enter on load: no data-enter on it, or no head line setting html.m-enter (data-enter="off" on a hero holding a big scene is its entrance)' },
  { id: 'moment-none', sev: 'WARN', what: 'a page with no dealt moment (every kind carries one, two on a long page); the gate holds it as a FAIL' },
];
const fixes = {
  'visual-caption': 'take the line away: no caption or description under, over or on any image, render or visual; a licence credit goes in one footer line',
  'visual-empty': 'make the visual draw at this width: a picture that loads, an effect that renders, or its still fallback; never an empty ground or frame',
  'hero-enter': 'put data-enter on the hero <section> and keep the head line from starter.html that sets html.m-enter (motion.md: the entrance)',
  'moment-none': 'deal one (moments.mjs pick --page <kind>) and mount it in its own section (moments.md)',
  'effect-kind': 'take the effect off: a place, shop or service page leads with its photographs, flat colour and type, no effect and no pattern or glow ground (effects fit tech, gaming and software pages, and a product with a technical subject)',
};
const summary = [
  '  visuals    visual-caption (a caption, description or caption-like line under, over or on an image, render or visual',
  '             of 120x80px or more, house rule: a figcaption, a caption class or a caption phrase FAIL, a muted line of',
  '             2 rows or less and 15px or less 32px under it, or one laid over its lower half, WARN)',
  '  render     visual-empty (a canvas, effect or diagram mount, svg, picture or background frame of 120x80px or more',
  '             showing under 6 colours at this width: blank (99.8% one colour, a canvas or mount 98%) FAIL, else WARN;',
  '             6 colours or more with no detail, a smooth gradient only, WARN; a broken picture or background, or a',
  '             diagram mount that never drew, FAIL)',
  '  effects    effect-kind (by the page\'s kind: --type, data-type, page-type, page-kind=place, site-kind, taste-kind (alias), title;',
  '             any effect on a place, a service or a product without a technical subject FAILs; tech, gaming and',
  '             software: a second big scene ([data-big-scene]) or a data-fx ground beside it FAILs (MO-16, MO-23); WARN',
  '             above 4 live WebGL contexts, 8 created, one big scene, two scroll moments, or no reduced-motion or phone branch;',
  '             every kind: moment-none, a page with no dealt moment, WARNs)',
  '  motion     hero-enter (every kind: a hero without data-enter, or a page without the head line that sets html.m-enter, WARN;',
  '             gate.mjs holds hero-enter and moment-none as FAILs)',
].join('\n');
const flags = [{ name: 'tech-subject', kind: 'bool', default: false, help: 'a product page with a technical subject (hardware, a device): effects are judged as on a tech page' }];
const quick = true;

// the kinds as the effect tables name them, and the words a brief may use for them
const KIND_ALIAS = { game: 'gaming', games: 'gaming', ai: 'software', saas: 'software', app: 'software', other: null };
const NO_EFFECT = new Set(['place', 'product', 'service']);
const EFFECT_OK = new Set(['tech', 'gaming', 'software']);
const KIND_RULE = 'effects fit tech, gaming and software pages and a product with a technical subject, never a place, shop or service page (house rule)';
// the dealt moments and the kinds each is dealt to (assets/moments/index.json, "pages"): since 2.5.1 every kind deals one,
// a place, product or service page its photo- and type-led ones; a moment off its kind, retired, or the halftone look of
// picture-develops (not dealt) is an effect there
const MOMENT_PAGES = (() => {
  const o = {};
  try { for (const m of JSON.parse(readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'moments', 'index.json'), 'utf8')).moments || []) o[m.id] = { pages: m.retired ? [] : m.pages || [] }; } catch {}
  return o;
})();
const momentFits = (m, kind) => { const x = MOMENT_PAGES[m.id]; return !!x && x.pages.includes(kind) && !(m.id === 'picture-develops' && /print/i.test(m.look || '')); };
// 6 colours or more with detail under 0.2%: a smooth gradient with nothing on it (lines, text, halftone and
// photographs score about 0.5% and up)
const SMOOTH_MAX = 0.002;
// a picture, drawing or background this rich at the first width is not shot again at later widths
const RICH = 12;

// what the first width read once a page (the kind, the files' effect signs, the particle rate, the drift walk) and the
// largest counts seen at any width so far; what has been told, so a later width tells only what is new. Both are reset
// at the first width of a run.
let pageFx = null;
let rich = { url: '', sels: new Set() };

// ---------------------------------------------------------------- GLSL lint (proof only: shader-lint tells these)
// GLSL ES 1.00/3.00 reserved words a shader must not use as names (the task list first, then the spec's remaining
// "future reserved" words); flat, smooth and layout are real qualifiers in ES 3.00, so only their uses as names count
const RESERVED = ['flat', 'smooth', 'layout', 'input', 'output', 'sample', 'filter', 'sizeof', 'cast', 'namespace', 'using', 'common', 'partition', 'active', 'superp', 'union', 'interface', 'long', 'short', 'half', 'fixed', 'unsigned', 'external', 'noinline', 'inline', 'packed', 'template', 'this', 'goto', 'class', 'typedef', 'public', 'static', 'extern', 'asm',
  'double', 'enum', 'volatile', 'resource', 'hvec2', 'hvec3', 'hvec4', 'fvec2', 'fvec3', 'fvec4', 'sampler1D', 'sampler1DShadow', 'sampler2DRect', 'sampler2DRectShadow'];
const RESERVED_SET = new Set(RESERVED);
const QUALIFIER_WORDS = new Set(['flat', 'smooth', 'layout']);
const TYPE_BEFORE = /\b(?:float|int|uint|bool|vec[234]|ivec[234]|uvec[234]|bvec[234]|mat[234](?:x[234])?|sampler\w+|void|struct|const|in|out|inout|highp|mediump|lowp)\s+$/;
const blank = (s) => s.replace(/[^\n]/g, ' ');
const stripGlslComments = (src) => src.replace(/\/\*[\s\S]*?\*\//g, blank).replace(/\/\/[^\n]*/g, (m) => ' '.repeat(m.length));

// every reserved word one shader uses as a name: [{ word, line, use, snippet, sev }], line 1-based inside src
function lintGlsl(src) {
  const text = stripGlslComments(src), out = [];
  const lines = text.split('\n'), orig = src.split('\n'), lineStart = [];
  { let p = 0; for (const l of lines) { lineStart.push(p); p += l.length + 1; } }
  // a preprocessor line: only the macro name of a #define is a name (its body is read with the rest below)
  for (let li = 0; li < lines.length; li++) {
    const m = lines[li].match(/^\s*#\s*define\s+(\w+)/);
    if (m && RESERVED_SET.has(m[1])) out.push({ word: m[1], line: li + 1, use: '#define', snippet: orig[li].trim().slice(0, 100), sev: 'FAIL' });
  }
  const body = lines.map((l) => (/^\s*#/.test(l) ? ' '.repeat(l.length) : l)).join('\n');
  const lineAt = (idx) => { let lo = 0, hi = lineStart.length - 1; while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (lineStart[mid] <= idx) lo = mid; else hi = mid - 1; } return lo; };
  const re = /[A-Za-z_]\w*/g;
  let m;
  while ((m = re.exec(body))) {
    const w = m[0], idx = m.index, end = idx + w.length;
    if (!RESERVED_SET.has(w)) continue;
    const before = body.slice(Math.max(0, idx - 60), idx), after = body.slice(end, end + 60);
    const prevCh = (before.match(/(\S)\s*$/) || [])[1] || '';
    let legal = false;
    if (QUALIFIER_WORDS.has(w) && prevCh !== '.') legal = w === 'layout' ? /^\s*\(/.test(after) : /^\s*(?:in|out|centroid|flat|smooth|varying|invariant)\b/.test(after);
    if (legal) continue;
    const use = prevCh === '.' ? 'field or swizzle access' : TYPE_BEFORE.test(before) ? 'declaration' : /^\s*\(/.test(after) ? 'call or function name' : /^\s*[=;,)[]/.test(after) ? 'variable' : 'use';
    const li = lineAt(idx);
    out.push({ word: w, line: li + 1, use, snippet: (orig[li] || '').trim().slice(0, 100), sev: 'FAIL' });
  }
  // a gl_ prefix or a double underscore in a name the shader declares (gl_ FAILs, __ WARNs)
  const decl = /\b(?:float|int|uint|bool|vec[234]|ivec[234]|uvec[234]|bvec[234]|mat[234](?:x[234])?|sampler\w+|struct)\s+((?:gl_|\w*__)\w*)/g;
  while ((m = decl.exec(body))) {
    if (/ZZINTERPZZ/.test(m[1])) continue;
    const li = lineAt(m.index);
    out.push({ word: m[1], line: li + 1, use: 'declaration', snippet: (orig[li] || '').trim().slice(0, 100), sev: m[1].startsWith('gl_') ? 'FAIL' : 'WARN', prefix: m[1].startsWith('gl_') ? 'gl_' : '__' });
  }
  return out;
}

// a string is shader source when it has a structural sign (a gl_ output, #version, a precision statement, main, or a
// declaration ending in ";"), or vector types with two ; a { and float or void: a word list of GLSL keywords is none
// (a test page gave 5 false FAILs from the reserved-word tables in kit.js and photo.js)
const GLSL_STRONG = /gl_(?:FragColor|FragCoord|Position|FragData|PointSize)\b|#version\s+\d|precision\s+(?:highp|mediump|lowp)\s+\w+\s*;|\bvoid\s+main\s*\(/;
const GLSL_DECL = /\b(?:uniform|varying|attribute|in|out)\s+(?:(?:highp|mediump|lowp)\s+)?(?:float|int|uint|bool|vec[234]|ivec[234]|uvec[234]|bvec[234]|mat[234](?:x[234])?|sampler(?:2D|3D|Cube)\w*)\s+\w+\s*(?:\[[^\]]*\])?\s*;/;
const GLSL_TYPES = /\b(?:vec[234]|mat[234]|ivec[234]|uvec[234])\b/;
const looksGlsl = (t) => t.length > 30 && (GLSL_STRONG.test(t) || GLSL_DECL.test(t) || (GLSL_TYPES.test(t) && (t.match(/;/g) || []).length >= 2 && /[{]/.test(t) && /\b(?:float|void)\b/.test(t)));
// a whole shader has main(); anything else is a fragment (a chunk, a patch string, a dormant test hook)
const isWholeShader = (t) => /\bvoid\s+main\s*\(/.test(t);

// ---- a small JS scanner: string and template literals (interpolations replaced), try ranges, comment-free text
function skipString(src, i) { const q = src[i]; let j = i + 1; while (j < src.length && src[j] !== q && src[j] !== '\n') { if (src[j] === '\\') j++; j++; } return j + 1; }
function readTemplate(src, i) {
  let out = '', j = i + 1;
  while (j < src.length) {
    const c = src[j];
    if (c === '\\') { const d = src[j + 1]; out += d === 'n' ? '\n' : d === 't' ? '\t' : d === 'r' ? '' : d; j += 2; continue; }
    if (c === '`') return { text: out, end: j + 1 };
    if (c === '$' && src[j + 1] === '{') { j = skipExpr(src, j + 2); out += 'ZZINTERPZZ'; continue; }
    out += c; j++;
  }
  return { text: out, end: j };
}
function skipExpr(src, i) {
  let depth = 1, j = i;
  while (j < src.length && depth) {
    const c = src[j];
    if (c === '{') depth++;
    else if (c === '}') depth--;
    else if (c === '"' || c === "'") { j = skipString(src, j); continue; }
    else if (c === '`') { j = readTemplate(src, j).end; continue; }
    j++;
  }
  return j;
}
const REGEX_PREV = new Set(['', '(', ',', '=', ':', '[', '!', '&', '|', '?', '{', '}', ';', '+', '-', '*', '%', '<', '>', '~', '^']);
function scanJs(src) {
  const strings = [], comments = [];
  let i = 0, prevSig = '', lastWord = '';
  const n = src.length;
  while (i < n) {
    const c = src[i], d = src[i + 1];
    if (c === '/' && d === '/') { let e = src.indexOf('\n', i); if (e < 0) e = n; comments.push([i, e]); i = e; continue; }
    if (c === '/' && d === '*') { let e = src.indexOf('*/', i + 2); e = e < 0 ? n : e + 2; comments.push([i, e]); i = e; continue; }
    if (c === '"' || c === "'") {
      const e = skipString(src, i);
      strings.push({ pos: i, kind: 'str', text: src.slice(i + 1, e - 1).replace(/\\(n|t|r|\\|'|"|`)/g, (_m, k) => (k === 'n' ? '\n' : k === 't' ? '\t' : k === 'r' ? '' : k)) });
      i = e; prevSig = '"'; lastWord = ''; continue;
    }
    if (c === '`') { const t = readTemplate(src, i); strings.push({ pos: i, kind: 'tpl', text: t.text }); i = t.end; prevSig = '`'; lastWord = ''; continue; }
    if (c === '/' && (REGEX_PREV.has(prevSig) || /^(?:return|typeof|case|in|of|delete|void)$/.test(lastWord))) {
      let j = i + 1, cls = false, ok = false;
      while (j < n && src[j] !== '\n') { const ch = src[j]; if (ch === '\\') { j += 2; continue; } if (ch === '[') cls = true; else if (ch === ']') cls = false; else if (ch === '/' && !cls) { ok = true; break; } j++; }
      if (ok) { j++; while (j < n && /[a-z]/i.test(src[j])) j++; i = j; prevSig = '"'; lastWord = ''; continue; }
    }
    if (/[A-Za-z_$]/.test(c)) { let j = i + 1; while (j < n && /[\w$]/.test(src[j])) j++; lastWord = src.slice(i, j); prevSig = 'a'; i = j; continue; }
    if (/\d/.test(c)) { let j = i + 1; while (j < n && /[\w.]/.test(src[j])) j++; prevSig = '0'; lastWord = ''; i = j; continue; }
    if (!/\s/.test(c)) { prevSig = c; lastWord = ''; }
    i++;
  }
  // the comments blanked slice by slice (same length, same lines), never character by character: a bundle is megabytes
  let noComments = src;
  if (comments.length) { const parts = []; let p = 0; for (const [s, e] of comments) { parts.push(src.slice(p, s), blank(src.slice(s, e))); p = e; } parts.push(src.slice(p)); noComments = parts.join(''); }
  return { strings, noComments };
}
const lineStarts = (src) => { const a = [0]; for (let i = 0; i < src.length; i++) if (src[i] === '\n') a.push(i + 1); return a; };
const lineOfPos = (ls, pos) => { let lo = 0, hi = ls.length - 1; while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (ls[mid] <= pos) lo = mid; else hi = mid - 1; } return lo + 1; };

// the shader sources inside one file: [{ line, text }] (a script already scanned is not scanned again)
function extractShaders(text, fileKind, scanned) {
  if (fileKind === 'glsl') return [{ line: 1, text }];
  const found = [];
  const consider = (src, off, sc) => { const ls = lineStarts(src); for (const s of (sc || scanJs(src)).strings) if (looksGlsl(s.text)) found.push({ line: lineOfPos(ls, s.pos) + off, text: s.text }); };
  if (fileKind !== 'html') { consider(text, 0, scanned); return found; }
  for (const m of text.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
    if (/\bsrc\s*=/.test(m[1])) continue;
    const off = text.slice(0, m.index + m[0].indexOf('>') + 1).split('\n').length - 1;
    if (/x-shader|glsl/i.test(m[1])) found.push({ line: off + 1, text: m[2] }); else consider(m[2], off);
  }
  return found;
}
// each file's shaders found once (the effect signs and any later reader share them)
const shadersOf = (f) => f.shaders || (f.shaders = f.kind === 'css' ? [] : extractShaders(f.text, f.kind, f.scan));

// ---------------------------------------------------------------- what the page loads, read over http (no browser)
// the page as served, every script, module, style and shader file of its import graph, the same-origin pages it embeds
// (<iframe src>) with their scripts, and every script the browser fetched (dynamic imports included); other origins and
// bare package names are listed as external, not read. A file over 3 MB is skipped and named, six are read at a time,
// and the read stops after 20 s (what is left is named).
const kindOf = (u) => { const e = (String(u).split(/[?#]/)[0].match(/\.[a-z0-9]+$/i) || [''])[0].toLowerCase(); return /^\.(js|mjs|cjs)$/.test(e) ? 'js' : /^\.html?$/.test(e) ? 'html' : e === '.css' ? 'css' : /^\.(glsl|frag|vert|fs|vs)$/.test(e) ? 'glsl' : null; };
// matched against script URLs and bare import names only, on whole path or package segments ("ogl" is not "googleapis")
const EXTERNAL_LIBS = /(?:^|[/@._-])(?:three|ogl|pixi|pixijs|regl|babylon|babylonjs|p5|tsparticles|particles|gsap|scrolltrigger|lenis|locomotive-scroll|scrollama|lottie|lottie-web|vanta|curtainsjs|unicorn|spline|splinetool|rive)(?:[/@._-]|$)/i;
const MAX_BYTES = 3e6, READ_AT_ONCE = 6, READ_BUDGET = 20000;
async function staticScan(pageUrl, fetched) {
  const out = { files: [], missing: [], external: [], skipped: [] };
  const origin = new URL(pageUrl).origin, seen = new Set(), queue = [], soft = new Set(), kinds = new Map(), t0 = Date.now();
  const get = async (u) => {
    const left = READ_BUDGET - (Date.now() - t0);
    if (left < 500) throw new Error('OUT OF TIME');
    const r = await fetch(u, { signal: AbortSignal.timeout(Math.min(10000, left)) });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const size = Number(r.headers.get('content-length') || 0);
    if (size > MAX_BYTES) { if (r.body) r.body.cancel().catch(() => {}); throw new Error('TOO BIG ' + size); }
    const t = await r.text();
    if (t.length > MAX_BYTES) throw new Error('TOO BIG ' + t.length);
    return t;
  };
  const add = (spec, from, isSoft, asKind) => {
    spec = String(spec).split('#')[0];
    if (!spec || /^(?:data|blob|mailto|tel|javascript|about):/i.test(spec)) return;
    let u;
    try { u = new URL(spec, from); } catch { return; }
    if (u.origin !== origin) { if (!out.external.includes(u.href)) out.external.push(u.href); return; }
    const k0 = asKind || kindOf(u.pathname);
    if (!k0) return;
    const k = u.href.split('#')[0];
    if (!seen.has(k)) { seen.add(k); queue.push(k); kinds.set(k, k0); if (isSoft) soft.add(k); }
  };
  const followJs = (sc, from) => {
    const code = sc.noComments;
    for (const re of [/\bimport\s*(?:[\w*${}\s,]+?\s*from\s*)?['"]([^'"]+)['"]/g, /\bexport\s*(?:\*|\{[^}]*\})\s*from\s*['"]([^'"]+)['"]/g, /\bimport\(\s*['"]([^'"]+)['"]\s*\)/g]) {
      for (const m of code.matchAll(re)) { if (!/^(?:\.|\/|https?:)/.test(m[1])) { if (!out.external.includes(m[1])) out.external.push(m[1]); continue; } add(m[1], from); }
    }
    for (const m of code.matchAll(/\bnew\s+URL\(\s*(['"`])([^'"`]+)\1\s*,/g)) if (!m[2].includes('${') && /\.(js|mjs|glsl|frag|vert|css|html?)$/i.test(m[2])) add(m[2], from, true);
  };
  const followHtml = (html, from) => {
    for (const m of html.matchAll(/<script\b[^>]*\bsrc\s*=\s*["']([^"']+)["']/gi)) add(m[1], from);
    for (const m of html.matchAll(/<link\b[^>]*\bhref\s*=\s*["']([^"']+)["'][^>]*>/gi)) if (/rel\s*=\s*["'](?:stylesheet|modulepreload|preload)/i.test(m[0]) && !/as\s*=\s*["'](?:font|image)/i.test(m[0])) add(m[1], from);
    // a same-origin page the page embeds is read like the page (its shaders and effect code are on screen too)
    for (const m of html.matchAll(/<iframe\b[^>]*\bsrc\s*=\s*["']([^"']+)["']/gi)) add(m[1], from, false, 'html');
    for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) if (!/\bsrc\s*=/.test(m[1])) followJs(scanJs(m[2]), from);
    for (const m of html.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/gi)) for (const im of m[1].matchAll(/@import\s+(?:url\()?["']?([^"')\s;]+)/g)) add(im[1], from);
  };
  // HTML comments are blanked (same length, same lines): a commented-out script is not on the page
  const html = (await get(pageUrl)).replace(/<!--[\s\S]*?-->/g, blank);
  out.files.push({ ref: pageUrl, kind: 'html', text: html, isPage: true });
  seen.add(pageUrl.split('#')[0]);
  followHtml(html, pageUrl);
  for (const u of fetched || []) add(u, pageUrl, true);
  while (queue.length && out.files.length < 400 && Date.now() - t0 < READ_BUDGET) {
    await Promise.all(queue.splice(0, Math.min(READ_AT_ONCE, 400 - out.files.length)).map(async (ref) => {
      const kind = kinds.get(ref) || 'js';
      let text;
      try { text = await get(ref); } catch (e) {
        const msg = String(e.message || e);
        if (/^TOO BIG/.test(msg)) out.skipped.push({ ref, why: `over 3 MB (${Math.round(Number(msg.slice(8)) / 1e5) / 10} MB)` });
        else if (/^OUT OF TIME|aborted|timeout/i.test(msg) && Date.now() - t0 >= READ_BUDGET - 600) out.skipped.push({ ref, why: 'the 20 s read ran out' });
        // a 404 on a file only the browser's request list or a new URL() guess named (a test page: ui.js builds
        // <name>/fragment.html at run time) is no probe error; a 404 on a real import is
        else if (!(soft.has(ref) && /HTTP 404/.test(msg))) out.missing.push({ ref, error: msg });
        return;
      }
      const f = { ref, kind, text: kind === 'html' ? text.replace(/<!--[\s\S]*?-->/g, blank) : text, isPage: false };
      out.files.push(f);
      if (kind === 'js') { f.scan = scanJs(text); followJs(f.scan, ref); }
      else if (kind === 'css') for (const im of text.matchAll(/@import\s+(?:url\()?["']?([^"')\s;]+)/g)) add(im[1], ref);
      else if (kind === 'html') followHtml(f.text, ref);
    }));
  }
  for (const ref of queue) out.skipped.push({ ref, why: out.files.length >= 400 ? '400 files read already' : 'the 20 s read ran out' });
  return out;
}

const KIT_MOMENT_FILE = /\/assets\/moments\/(?:[a-z0-9-]+\/moment\.(?:js|css)|lib\.js|moments\.js)$/;
const urlPath = (u) => { try { return new URL(u).pathname; } catch { return String(u || ''); } };
// the effect signs in what the page loads (effectSignals)
function effectSignals(scan) {
  const all = scan.files.map((f) => f.text).join('\n');
  const page = (scan.files.find((f) => f.isPage) || { text: '' }).text;
  const css = scan.files.filter((f) => f.kind === 'css').map((f) => f.text).join('\n') + '\n' + page;
  const attr = (a) => (page.match(new RegExp('<[^>]+\\sdata-' + a + '(?=[\\s=>/])', 'g')) || []).length;
  return {
    dataFx: attr('fx'), dataScene: attr('scene') + attr('big-scene'), dataBigScene: attr('big-scene'), dataPrint: attr('print'), dataMoment: attr('moment'),
    photoObjects: [...new Set([...all.matchAll(/objects\/(photo-halftone|photo-dither|photo-engraving|dot-object|dither-sequence|exploded-layers|split-reveal)\b/g)].map((m) => m[1]))],
    shaderStrings: scan.files.reduce((n, f) => n + shadersOf(f).length, 0),
    // (a dealt moment's own files follow the scroll inside its section: effect-kind judges the moment. Only the kit's own
    // files count as one: assets/moments/<id>/moment.js or .css, lib.js and moments.js; a builder's js/moments/app.js is the page's)
    scrollStrong: [...new Set([...(scan.files.filter((f) => f.isPage || !KIT_MOMENT_FILE.test(urlPath(f.ref))).map((f) => f.text).join('\n')).matchAll(/ScrollTrigger|ScrollSmoother|\bLenis\b|locomotive-scroll|scroll-timeline|animation-timeline\s*:\s*(?:scroll|view)|view-timeline|scrollama/g)].map((m) => m[0]))],
    particleLibs: [...new Set([...all.matchAll(/tsparticles|particlesJS|new\s+Particle\s*\(|class\s+Particle\b|particleCount|THREE\.Points|numParticles|particles\.push\(/g)].map((m) => m[0]))],
    externalLibs: scan.external.filter((e) => !/\.css(?:[?#]|$)|fonts\.(?:googleapis|gstatic)\.com/i.test(e) && EXTERNAL_LIBS.test(e)),
    reducedMotion: /prefers-reduced-motion/.test(all + '\n' + css),
    phoneHint: /\(\s*max-width|pointer\s*:\s*coarse|innerWidth|matchMedia|isMobile|isTouch/.test(all),
  };
}

// ---------------------------------------------------------------- PNG colours (no dependencies)
function decodePng(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not a png');
  let p = 8, w = 0, h = 0, bd = 8, ct = 6, il = 0;
  const idat = [];
  while (p < buf.length) {
    const len = buf.readUInt32BE(p), type = buf.toString('ascii', p + 4, p + 8), data = buf.subarray(p + 8, p + 8 + len);
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); bd = data[8]; ct = data[9]; il = data[12]; } else if (type === 'IDAT') idat.push(data); else if (type === 'IEND') break;
    p += 12 + len;
  }
  const ch = { 0: 1, 2: 3, 4: 2, 6: 4 }[ct];
  if (bd !== 8 || il !== 0 || !ch) throw new Error(`unsupported png (depth ${bd}, type ${ct}, interlace ${il})`);
  const raw = inflateSync(Buffer.concat(idat)), stride = w * ch, out = Buffer.alloc(h * stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], o = y * stride, line = y * (stride + 1) + 1;
    for (let x = 0; x < stride; x++) {
      const a = x >= ch ? out[o + x - ch] : 0, b = y ? out[o - stride + x] : 0, c = x >= ch && y ? out[o - stride + x - ch] : 0;
      let v = raw[line + x];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const pp = a + b - c, pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      out[o + x] = v & 255;
    }
  }
  return { w, h, ch, data: out };
}
// distinct colours: each channel cut to 5 bits; a colour counts when it holds 0.1% of the pixels (edges and noise
// ignored). Detail: the share of pixels whose right or lower neighbour differs by 10 or more in a channel; a
// smooth gradient scores 0
function colourStats(png) {
  const counts = new Map(), total = png.w * png.h, gray = png.ch < 3;
  for (let i = 0; i < png.data.length; i += png.ch) {
    const r = png.data[i], g = gray ? r : png.data[i + 1], b = gray ? r : png.data[i + 2];
    const k = ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3);
    counts.set(k, (counts.get(k) || 0) + 1);
  }
  let max = 0, sig = 0;
  for (const c of counts.values()) { if (c > max) max = c; if (c / total >= 0.001) sig++; }
  let edge = 0;
  const cc = Math.min(png.ch, 3), stride = png.w * png.ch;
  for (let y = 0; y < png.h - 1; y++) {
    for (let x = 0; x < png.w - 1; x++) {
      const i = y * stride + x * png.ch;
      for (let k = 0; k < cc; k++) { const v = png.data[i + k]; if (Math.abs(v - png.data[i + png.ch + k]) >= 10 || Math.abs(v - png.data[i + stride + k]) >= 10) { edge++; break; } }
    }
  }
  return { distinct: sig, dominant: Math.round((max / total) * 1000) / 1000, detail: Math.round((edge / Math.max(1, total)) * 10000) / 10000 };
}
// under 6 colours is flagged: FAIL when it is blank (99.8% one colour) or a shader frame (canvas, mount) is 98% one
// colour; else WARN (a thin line drawing or a logo has few colours but real content: its lines are 1-3% of the pixels).
// 6 colours or more with no detail is a smooth gradient with nothing on it: WARN
const flatVerdict = (st, kind) => (st.distinct >= 6 ? (st.detail < SMOOTH_MAX ? 'WARN' : 'PASS') : st.dominant >= 0.998 || ((kind === 'canvas' || kind === 'mount') && st.dominant >= 0.98) ? 'FAIL' : 'WARN');
const lookAgain = (st) => st.distinct < 6 || st.detail < SMOOTH_MAX;

// ---------------------------------------------------------------- in the page (serialised: nothing from this module's scope)
// the visuals (120x80px or more, the outermost of nested ones, 40 at most), the caption lines round them, the broken
// pictures and the CSS background urls; the visuals and the fixed bars are kept on window.__vxCands and __vxFixed
function visualProbe(o) {
  const W = document.documentElement.clientWidth || innerWidth, H = innerHeight, sy = scrollY;
  const cs = (e) => getComputedStyle(e);
  const vis = (e) => { try { return e.checkVisibility({ checkVisibilityCSS: true }); } catch (x) { return e.getClientRects().length > 0; } };
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const txt = (el) => (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ');
  const doc = (r) => { const l = Math.max(0, r.left), rr = Math.min(W, r.right); return rr - l >= 1 && r.height >= 1 ? { left: Math.round(l), top: Math.round(r.top + sy), width: Math.round(rr - l), height: Math.round(r.height) } : null; };
  const file = (u) => (/^data:/i.test(String(u || '')) ? '' : String(u || '').split(/[?#]/)[0].split('/').pop().slice(0, 44));
  // the picture urls of a background: quoted or bare, escapes kept whole; a data: or blob: texture and a #filter
  // reference inside one (url(%23n) in an svg data url) are no picture to load (false FAILs seen on two test pages)
  const picUrls = (bi) => { const out = []; for (const m of String(bi || '').matchAll(/url\(\s*(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'|([^)"'\s]*))\s*\)/g)) { const u = m[1] ?? m[2] ?? m[3] ?? ''; if (u && !/^(?:data|blob):|^#|^%23/i.test(u)) out.push(u); } return out; };
  // the WebGL guard's own lists: the canvases holding a context, and those it refused past its cap
  const G = window.__ccgl, glEls = new Set();
  try { for (const x of (G && G.list) || []) { const c = x.c && x.c.deref && x.c.deref(); if (c) glEls.add(c); } } catch (e) { /* no guard */ }
  const inside = (el, set) => { try { return set.has(el) || [...el.querySelectorAll('canvas')].some((c) => set.has(c)); } catch (e) { return false; } };
  // a visual that moves as it is measured: in a scroll scene, in a held sticky stage, or under a running finite animation
  const held = (el) => {
    if (el.closest('[data-big-scene], [data-scroll-moment], [data-moment][data-moment-mounted]')) return 'it sits in a scroll scene';
    for (let e = el.parentElement; e && e !== document.body; e = e.parentElement) if (cs(e).position === 'sticky') { const r = e.getBoundingClientRect(); if (r.width >= W * 0.6 && r.height >= H * 0.6) return 'it sits in a held sticky stage'; }
    return '';
  };
  // the targets of the running finite animations, read once
  const running = new Set();
  try { for (const a of document.getAnimations()) { const t = a.effect && a.effect.target; if (t && a.playState === 'running' && Number.isFinite(a.effect.getComputedTiming().iterations)) running.add(t); } } catch (e) { /* no animations */ }
  const moving = (el) => { for (let e = el; e; e = e.parentElement) if (running.has(e)) return true; return false; };
  const out = { W, H, maxScroll: Math.max(0, document.scrollingElement.scrollHeight - H), captions: [], cands: [], broken: [], bgUrls: [], notes: [], overN: 0, over: [] };
  const SKIPTAG = /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|HEAD|META|LINK)$/;
  // ---- the visuals (also what a caption is measured against)
  let cands = [];
  for (const el of document.body.querySelectorAll('*')) {
    const tag = el.tagName.toLowerCase();
    if (SKIPTAG.test(el.tagName)) continue;
    if (el instanceof SVGElement && tag !== 'svg') continue;
    if (tag !== 'svg' && el.closest('svg')) continue;
    if (tag === 'svg' && el.parentElement && el.parentElement.closest('svg')) continue;
    const media = /^(img|canvas|video|svg)$/.test(tag), mount = el.matches('[data-fx],[data-print],[data-product],[data-scene],[data-webgl],[data-diagram]');
    // a background picture is a url that is no data: texture (a grain or noise tile under a card is its ground)
    const bg = !media && !mount && picUrls(cs(el).backgroundImage).length > 0 && !/^(body|html|main|section|header|footer|article|nav|aside)$/.test(tag);
    if (!(media || mount || bg) || !vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 120 || r.height < 80) continue;
    cands.push({ el, kind: mount ? 'mount' : bg ? 'bg' : tag, r });
  }
  cands = cands.filter((c) => !cands.some((x) => x !== c && x.el.contains(c.el)));
  // past the first 40 (in page order) nothing is shot: they are named, so the report says so
  if (cands.length > 40) { out.overN = cands.length - 40; out.over = cands.slice(40, 44).map((c) => sel(c.el)); cands = cands.slice(0, 40); }
  const what = (c) => {
    const e = c.el;
    if (c.kind === 'mount') { if (e.hasAttribute('data-diagram')) return `diagram${e.getAttribute('data-diagram') ? ` (${e.getAttribute('data-diagram')})` : ''}`; const fx = e.getAttribute('data-fx') || e.getAttribute('data-print') || e.getAttribute('data-scene') || e.getAttribute('data-webgl'); return `effect${fx ? ` (${fx})` : ''}`; }
    if (c.kind === 'img') return `picture ${file(e.currentSrc || e.getAttribute('src'))}`.trim();
    if (c.kind === 'bg') return `background picture ${file(picUrls(cs(e).backgroundImage)[0])}`.trim();
    return { canvas: 'canvas', svg: 'drawing (svg)', video: 'video' }[c.kind] || c.kind;
  };
  // ---- text blocks: the nearest block-level box of each run of words
  const blocks = [], seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (!/\S/.test(n.data)) continue;
    let el = n.parentElement;
    if (!el || el.closest('script,style,noscript,template,svg,[hidden]')) continue;
    while (el && /^inline/.test(cs(el).display) && el.parentElement) el = el.parentElement;
    if (!el || seen.has(el)) continue;
    seen.add(el);
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 6) continue;
    const s = cs(el), fs = parseFloat(s.fontSize) || 16;
    let lh = parseFloat(s.lineHeight); if (!isFinite(lh)) lh = fs * 1.25;
    blocks.push({ el, r, fs, rows: Math.max(1, Math.round(r.height / lh)), text: txt(el), tag: el.tagName.toLowerCase(), cls: typeof el.className === 'string' ? el.className : '' });
  }
  const CREDIT = /©|\b(?:unsplash|pexels|pixabay|shutterstock|getty|wikimedia|cc by|cc0|licen[cs]e[sd]?|credits?|courtesy of|photo(?:graph)? (?:by|credit)|image (?:by|credit)|photos? from|images? from)\b/i;
  const PRICE = /(?:[€$£]\s?\d|\d\s?(?:€|\$|£|eur|usd|chf)\b)/i;
  // "example" and "sample" count only as a label ("(sample)", "Sample coffees"), never inside an address such as hello@x.example
  const PHRASE = /\b(?:made (?:in|with) code|placeholder|illustration|rendering|render of|pictured|photo of|picture of|image of|view of|shown (?:above|here|below)|fig\.?\s*\d|figure\s*\d|caption)\b|\((?:sample|example)s?\)|^\s*(?:sample|example)s?\b/i;
  const CAPCLS = /(?:^|[\s_-])(?:caption|figcaption|img-?cap|photo-?cap|legend)(?:$|[\s_-])/i;
  const exempt = (b) => /^h[1-6]$/.test(b.tag) || b.el.closest('a,button,nav,summary,label,header,footer,blockquote,q,[role=heading],[role=button],[role=tab]') || PRICE.test(b.text) || CREDIT.test(b.text);
  const xo = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left));
  const add = (kind, sev, b, c, note, gap) => out.captions.push({ kind, sev, text: b.text.slice(0, 90), sel: sel(b.el), visual: sel(c.el), what: what(c), note, fs: Math.round(b.fs), rows: b.rows, gap: gap == null ? null : Math.max(0, Math.round(gap)), doc: doc(b.r), vdoc: doc(c.r) });
  // a figcaption counts whenever its figure holds a visual (a markup fault: told at the first width only)
  if (o.first) for (const fc of document.querySelectorAll('figcaption')) {
    if (!vis(fc)) continue;
    const fig = fc.closest('figure'), c = fig && cands.find((x) => fig.contains(x.el) && !fc.contains(x.el));
    if (c) add('figcaption', 'FAIL', { el: fc, r: fc.getBoundingClientRect(), text: txt(fc), fs: parseFloat(cs(fc).fontSize) || 16, rows: 1 }, c, 'a figcaption in the figure of the visual');
    else out.notes.push('figcaption without a 120x80 visual, not counted: ' + sel(fc));
  }
  for (const c of cands) {
    const rv = c.r;
    const below = blocks.filter((b) => !c.el.contains(b.el) && b.r.top >= rv.bottom - 4 && b.r.top - rv.bottom <= 32 && xo(b.r, rv) >= Math.min(b.r.width, rv.width) * 0.4).sort((a, b) => a.r.top - b.r.top)[0];
    const above = blocks.filter((b) => !c.el.contains(b.el) && b.r.bottom <= rv.top + 4 && rv.top - b.r.bottom <= 32 && xo(b.r, rv) >= Math.min(b.r.width, rv.width) * 0.4).sort((a, b) => b.r.bottom - a.r.bottom)[0];
    if (below && !exempt(below) && below.tag !== 'figcaption') {
      const short = below.rows <= 2 && below.text.length <= 180, gap = below.r.top - rv.bottom;
      if (CAPCLS.test(below.cls)) add('caption-class', 'FAIL', below, c, 'its class names it a caption', gap);
      else if (short && PHRASE.test(below.text)) add('caption-phrase', 'FAIL', below, c, 'a caption phrase', gap);
      else if (short && below.fs <= 15 && !blocks.some((n) => n !== below && /^h[1-6]$/.test(n.tag) && n.r.top >= below.r.bottom - 2 && n.r.top - below.r.bottom <= 40 && xo(n.r, below.r) >= Math.min(n.r.width, below.r.width) * 0.4)) add('caption-line', 'WARN', below, c, 'a muted line', gap);
    }
    if (above && !exempt(above) && above.tag !== 'figcaption' && above.rows <= 2 && above.text.length <= 180 && (CAPCLS.test(above.cls) || PHRASE.test(above.text))) add('caption-above', above.fs <= 15 ? 'FAIL' : 'WARN', above, c, 'a caption-like line', rv.top - above.r.bottom);
    for (const b of blocks) {
      if (c.el.contains(b.el) || exempt(b) || b.fs > 15 || b.rows > 2 || b.text.length < 14 || b.text.split(/\s+/).length < 3) continue;
      if (b.r.left < rv.left - 2 || b.r.right > rv.right + 2 || b.r.top < rv.top + rv.height * 0.5 || b.r.bottom > rv.bottom + 2) continue;
      let abs = false, card = false;
      for (let e = b.el; e && e !== document.body; e = e.parentElement) if (cs(e).position === 'absolute') { abs = true; break; }
      // a line on a card of its own laid over the visual (a map's address card, a UI window) is that card's text
      for (let e = b.el; e && e !== document.body && !e.contains(c.el); e = e.parentElement) { const m = String(cs(e).backgroundColor).match(/rgba?\(([^)]+)\)/); const p = m ? m[1].split(/[\s,/]+/).filter(Boolean) : []; if (p.length && (p.length < 4 || parseFloat(p[3]) > 0.5)) { card = true; break; } }
      if (abs && !card) add('overlay-caption', 'WARN', b, c, 'a small line laid over the lower half of the visual');
    }
  }
  // ---- the visuals for the colour count, and the fixed and sticky bars hidden while each is shot
  window.__vxCands = cands.map((c) => c.el);
  window.__vxFixed = [...document.body.querySelectorAll('*')].filter((e) => { const p = cs(e).position; return (p === 'fixed' || p === 'sticky') && vis(e); });
  cands.forEach((c, i) => out.cands.push({ i, kind: c.kind, sel: sel(c.el), what: what(c), w: Math.round(c.r.width), h: Math.round(c.r.height), doc: doc(c.r), gl: inside(c.el, glEls), refused: !!(G && G.refusedEls && inside(c.el, G.refusedEls)), held: held(c.el), moving: moving(c.el), unmounted: [...(c.el.matches('[data-diagram],[data-scene]') ? [c.el] : []), ...c.el.querySelectorAll('[data-diagram],[data-scene]')].slice(0, 6).filter((m) => !m.querySelector('canvas,svg,img,video,picture,iframe')).map((m) => ({ sel: sel(m), attr: m.hasAttribute('data-diagram') ? 'data-diagram' : 'data-scene' })) }));
  // ---- broken pictures (every img, even a small one) and the CSS background urls
  for (const img of document.images) {
    if (!vis(img)) continue;
    const src = img.currentSrc || img.getAttribute('src') || '';
    const r = img.getBoundingClientRect(), d = r.width >= 2 && r.height >= 2 ? doc(r) : img.parentElement ? doc(img.parentElement.getBoundingClientRect()) : null;
    const why = !src ? 'no source' : img.complete && img.naturalWidth === 0 ? 'broken' : !img.complete ? 'loading' : '';
    if (why) out.broken.push({ sel: sel(img), src: src.slice(0, 120), file: file(src), why, doc: d });
  }
  const urls = new Map();
  for (const el of document.body.querySelectorAll('*')) {
    if (SKIPTAG.test(el.tagName) || el instanceof SVGElement) continue;
    const bi = cs(el).backgroundImage;
    if (!bi || bi === 'none' || !/url\(/.test(bi)) continue;
    for (const u of picUrls(bi)) if (!urls.has(u)) urls.set(u, { sel: sel(el), doc: doc(el.getBoundingClientRect()) });
  }
  out.bgUrls = [...urls].slice(0, 40).map(([u, x]) => ({ src: u, ...x }));
  return out;
}
// each CSS background url loaded once more: those that fail (6 s each at most)
function bgProbe(list) {
  const bad = [];
  return Promise.all(list.map((x) => new Promise((res) => { const i = new Image(); const t = setTimeout(res, 6000); i.onload = () => { clearTimeout(t); res(); }; i.onerror = () => { clearTimeout(t); bad.push(x); res(); }; i.src = x.src; }))).then(() => bad);
}
// on this screen: the fixed and sticky bars that are not part of its visuals hidden, and each visual's page-coordinate clip
function clipsProbe(o) {
  const C = window.__vxCands || [], W = document.documentElement.clientWidth || innerWidth, H = innerHeight;
  if (!document.getElementById('__vxstyle')) { const s = document.createElement('style'); s.id = '__vxstyle'; s.textContent = '[data-vx-hide]{visibility:hidden !important}html,body{scroll-behavior:auto !important}'; document.head.appendChild(s); }
  const els = o.idx.map((i) => C[i]).filter(Boolean);
  for (const f of window.__vxFixed || []) f.toggleAttribute('data-vx-hide', !els.some((el) => f.contains(el) || el.contains(f)));
  return o.idx.map((i) => {
    const el = C[i];
    if (!el || !el.isConnected) return null;
    const r = el.getBoundingClientRect(), x0 = Math.max(0, r.left), y0 = Math.max(0, r.top), x1 = Math.min(W, r.right), y1 = Math.min(H, r.bottom);
    return { i, x: x0 + scrollX, y: y0 + scrollY, w: Math.round(x1 - x0), h: Math.round(y1 - y0), full: Math.round(((x1 - x0) * (y1 - y0)) / Math.max(1, r.width * r.height) * 100), rect: { left: Math.round(x0), top: Math.round(y0), width: Math.round(x1 - x0), height: Math.round(y1 - y0) } };
  });
}
// the page as it was: bars shown again, the style and the kept elements gone
function cleanupProbe() {
  for (const e of document.querySelectorAll('[data-vx-hide]')) e.removeAttribute('data-vx-hide');
  const s = document.getElementById('__vxstyle'); if (s) s.remove();
  delete window.__vxCands; delete window.__vxFixed;
  return 1;
}
// the page's kind marks, the effect parts on the page, the WebGL guard's counts and the scripts the browser fetched
function kindProbe() {
  const meta = (n) => { const m = document.querySelector(`meta[name="${n}"]`); return m ? String(m.getAttribute('content') || '').trim().toLowerCase() : ''; };
  const q = (s) => document.querySelectorAll(s).length;
  const G = window.__ccgl, W = document.documentElement.clientWidth || innerWidth, H = innerHeight;
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const first = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return r.width >= 1 && r.height >= 1 ? { sel: sel(e), doc: { left: Math.round(Math.max(0, r.left)), top: Math.round(r.top + scrollY), width: Math.round(Math.min(W, r.right) - Math.max(0, r.left)), height: Math.round(r.height) } } : { sel: sel(e), doc: null }; };
  // the canvases holding a live context now (the guard's list, lost and dropped ones left out)
  const live = [];
  try { for (const x of (G && G.list) || []) { const c = x.c && x.c.deref && x.c.deref(), g = x.g && x.g.deref && x.g.deref(); if (!c || !g || !c.isConnected) continue; try { if (g.isContextLost()) continue; } catch (e) { continue; } live.push(c); } } catch (e) { /* guard changed */ }
  // the canvases a product's own render asked a context for (some are off the page by now, freed after a still)
  const prodEls = new Set(); try { for (const x of (G && G.list) || []) { if (!x.prod) continue; const c = x.c && x.c.deref && x.c.deref(); if (c) prodEls.add(c); } } catch (e) { /* guard changed */ }
  const origin = location.origin;
  const fetched = [...new Set([...performance.getEntriesByType('resource').map((e) => e.name), ...[...document.scripts].map((s) => s.src).filter(Boolean)])].filter((u) => { try { return new URL(u).origin === origin; } catch (e) { return false; } });
  return {
    taste: meta('taste-kind'), siteKind: meta('site-kind'), pageKind: meta('page-kind'), pageType: meta('page-type'), dataType: String(document.documentElement.getAttribute('data-type') || '').trim().toLowerCase(),
    dataFx: q('[data-fx]'), dataScene: q('[data-scene], [data-big-scene]'), dataPrint: q('[data-print]'), dataMoment: q('[data-scroll-moment], [data-moment]'),
    bigScene: q('[data-big-scene]'), fxBeside: [...document.querySelectorAll('[data-fx]')].filter((e) => !e.closest('[data-big-scene], [data-scroll-moment], [data-moment][data-moment-mounted]')).length,
    mount: first('[data-fx], [data-scene], [data-big-scene], [data-print]'), moment: first('[data-scroll-moment], [data-moment]'),
    // the hero's entrance (motion.md): data-enter on the hero section and the head line that sets html.m-enter; a hero
    // that holds a big scene with its own load motion writes data-enter="off" (motion.md), and the scene is its entrance
    enter: { hero: first('main > section.hero, section.hero, .hero'), data: !!document.querySelector('.hero[data-enter]:not([data-enter="off"])'), head: document.documentElement.classList.contains('m-enter'), scene: !!document.querySelector('.hero[data-enter="off"][data-big-scene], .hero[data-enter="off"] [data-big-scene]') },
    moments: [...document.querySelectorAll('[data-moment]')].map((e) => { let look = ''; try { look = String((JSON.parse(e.getAttribute('data-moment-opts') || '{}') || {}).look || ''); } catch (x) { /* bad json */ } const id = String(e.getAttribute('data-moment') || '').trim(); return { id, look, sel: sel(e), nested: !!(e.parentElement && e.parentElement.closest('[data-moment]')), mounted: e.hasAttribute('data-moment-mounted'), failed: String(e.getAttribute('data-moment-failed') || '').slice(0, 120), loaded: performance.getEntriesByType('resource').some((r) => { try { return new URL(r.name).pathname.endsWith(`/moments/${id}/moment.js`); } catch (x) { return false; } }) }; }),
    printObjects: [...[...document.querySelectorAll('[data-print]')].map((e) => { let fx = 'render'; try { fx = String((JSON.parse(e.getAttribute('data-print-params') || '{}') || {}).effect || 'render').toLowerCase(); } catch (x) { /* bad json */ } return { id: String(e.getAttribute('data-print') || '').trim(), effect: fx }; }), ...[...document.querySelectorAll('[data-product]')].map(() => ({ id: 'print-product', effect: 'render' }))],
    // created: the contexts the page got (an ask the guard refused is no context, and a canvas asked again after a
    // refusal is counted once more by the guard); big: a large live canvas that is no data-fx ground and no part of a
    // scene (bigGlNonFx)
    gl: G ? { asked: (G.asked || 0) - (G.prodAsked || 0), created: Math.max(0, ((G.asked || 0) - (G.prodAsked || 0)) - ((G.refused || 0) - (G.prodRefused || 0))), prodAsked: G.prodAsked || 0, peak: G.peak, at: (G.peakAt || []).slice(0, 8), refused: G.refused,
      big: live.filter((c) => { const r = c.getBoundingClientRect(); return r.width >= 0.5 * W && r.height >= 0.4 * H && !prodEls.has(c) && !c.closest('[data-fx], [data-fx-mounted], [data-scene], [data-big-scene], [data-product]'); }).length,
      outsidePrint: (() => { try { return ((G && G.list) || []).map((x) => x.c && x.c.deref && x.c.deref()).filter((c) => c && !prodEls.has(c) && !c.closest('[data-print], [data-product]')).length; } catch (e) { return G.asked; } })() } : null,
    canvas: (() => { try { const c = live[0] || ((G && G.list) || []).map((x) => x.c && x.c.deref && x.c.deref()).find((e) => e && e.isConnected); if (c) { c.setAttribute('data-vx-gl', ''); const f = first('[data-vx-gl]'); c.removeAttribute('data-vx-gl'); return f; } } catch (e) { /* guard changed */ } return first('canvas'); })(),
    fetched: fetched.slice(0, 300),
  };
}
// canvas 2D shapes drawn a second at the top of the page (arc and fillRect counted for 0.6 s, then put back)
async function particleProbe() {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  scrollTo({ top: 0, left: 0, behavior: 'instant' }); await wait(400);
  const P = window.CanvasRenderingContext2D && CanvasRenderingContext2D.prototype;
  if (!P) return 0;
  let n = 0;
  const orig = { arc: P.arc, fillRect: P.fillRect };
  for (const m of ['arc', 'fillRect']) P[m] = function () { n++; return orig[m].apply(this, arguments); };
  try { await wait(600); } finally { P.arc = orig.arc; P.fillRect = orig.fillRect; }
  return Math.round(n / 0.6);
}
// parallax (the scroll-linked probe): sections, cards and frames whose box drifts more than 4px off the scroll when the
// page moves 100px, a screen's 0.7 at a time; a fixed or sticky part, and one under a running finite animation, is passed
async function driftProbe(o) {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const H = innerHeight, W = document.documentElement.clientWidth || innerWidth;
  const cs = (e) => getComputedStyle(e);
  const vis = (e) => { try { return e.checkVisibility({ checkVisibilityCSS: true }); } catch (x) { return e.getClientRects().length > 0; } };
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const alphaOf = (c) => { const m = String(c).match(/rgba?\(([^)]+)\)/); if (!m) return c === 'transparent' ? 0 : 1; const p = m[1].split(/[\s,/]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) : 1; };
  const boxed = (e) => { const s = cs(e); if (alphaOf(s.backgroundColor) > 0.03 || (s.backgroundImage && s.backgroundImage !== 'none') || (s.boxShadow && s.boxShadow !== 'none')) return true; return ['Top', 'Right', 'Bottom', 'Left'].some((k) => parseFloat(s['border' + k + 'Width']) > 0 && s['border' + k + 'Style'] !== 'none' && alphaOf(s['border' + k + 'Color']) > 0.05); };
  const fixedLike = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) { const p = cs(x).position; if (p === 'fixed' || p === 'sticky') return true; } return false; };
  // the targets of the running finite animations, read once a step (not once an element)
  const running = () => { const s = new Set(); try { for (const a of document.getAnimations()) { const t = a.effect && a.effect.target; if (t && a.playState === 'running' && Number.isFinite(a.effect.getComputedTiming().iterations)) s.add(t); } } catch (e) { /* no animations */ } return s; };
  const under = (el, s) => { for (let e = el; e; e = e.parentElement) if (s.has(e)) return true; return false; };
  const st = document.createElement('style'); st.textContent = 'html,body{scroll-behavior:auto !important}'; document.head.appendChild(st);
  try {
    const main = document.querySelector('main') || document.body;
    const secs = [...main.children].filter((e) => !/^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT)$/.test(e.tagName) && vis(e) && e.getBoundingClientRect().height >= 160);
    const secSet = new Set(secs), cardRe = /card|tile|tier|plan|feature|room|item|panel|box/i;
    let cards = [];
    for (const e of main.querySelectorAll('*')) {
      if (e instanceof SVGElement || secSet.has(e) || /^(SCRIPT|STYLE|SPAN|P|H[1-6]|IMG|CANVAS|BUTTON|INPUT|PICTURE|VIDEO)$/.test(e.tagName)) continue;
      const r = e.getBoundingClientRect();
      if (r.width < 140 || r.height < 80 || r.width > W * 0.92 || r.height > H * 1.2 || !boxed(e) || !vis(e)) continue;
      const cls = typeof e.className === 'string' ? e.className : '';
      const sibs = e.parentElement ? [...e.parentElement.children].filter((k) => k !== e && k.tagName === e.tagName && k.className === e.className) : [];
      if (cardRe.test(cls) || sibs.length >= 1) cards.push(e);
    }
    cards = cards.filter((c) => !cards.some((x) => x !== c && x.contains(c))).slice(0, 80);
    const frames = [...main.querySelectorAll('img,canvas,svg,video')].filter((e) => { const r = e.getBoundingClientRect(); return r.width >= 120 && r.height >= 80 && vis(e) && !(e.parentElement && e.parentElement.closest('svg')); }).slice(0, 40);
    // a dealt moment's section ([data-moment], or a section holding one) follows the scroll by design: the moment itself is
    // judged by its id against the page's kind
    const momentSecs = secs.filter((s) => s.matches('[data-moment][data-moment-mounted]') || s.querySelector('[data-moment][data-moment-mounted]'));
    const inMoment = (e) => !!e.closest('[data-moment][data-moment-mounted]') || momentSecs.some((s) => s.contains(e));
    const linked = [...secs, ...cards, ...frames].filter((e) => !fixedLike(e) && !inMoment(e));
    const dev = new Map(), docs = new Map();
    const maxY = Math.max(0, document.scrollingElement.scrollHeight - H), step = Math.round(H * 0.7);
    for (let y = 0; ; y += step) {
      const yy = Math.min(y, maxY);
      scrollTo({ top: yy, left: 0, behavior: 'instant' }); await wait(o.settle || 400);
      if (yy + 100 <= maxY) {
        const y0 = scrollY, a = new Map(linked.map((e) => [e, e.getBoundingClientRect()]));
        scrollTo({ top: yy + 100, left: 0, behavior: 'instant' }); await wait(170);
        const dy = scrollY - y0, now = running();
        if (dy >= 50) for (const e of linked) {
          const r = e.getBoundingClientRect(), r0 = a.get(e);
          if (!(r0.top < H && r0.bottom > 0) || under(e, now)) continue;
          const d = Math.abs(r.top - r0.top + dy);
          if (d > 4) { dev.set(e, Math.max(dev.get(e) || 0, Math.round(d))); if (!docs.has(e)) docs.set(e, { left: Math.round(Math.max(0, r.left)), top: Math.round(r.top + scrollY), width: Math.round(Math.min(W, r.right) - Math.max(0, r.left)), height: Math.round(r.height) }); }
        }
      }
      if (yy >= maxY) break;
    }
    return [...dev].map(([e, d]) => ({ kind: secSet.has(e) ? 'section' : 'frame-or-card', sel: sel(e), devPx: d, doc: docs.get(e) })).sort((a, b) => (a.kind === 'section' ? 0 : 1) - (b.kind === 'section' ? 0 : 1)).slice(0, 30);
  } finally { st.remove(); }
}
const call = (fn, arg) => `(${fn.toString()})(${JSON.stringify(arg ?? null)})`;

// ---------------------------------------------------------------- Node side
const q = (s, n = 40) => `"${String(s || '').slice(0, n)}${String(s || '').length > n ? '...' : ''}"`;
const pct = (v) => `${Math.round(v * 1000) / 10}%`;
// a page-coordinate box on the walked screen that shows most of it, with a second box (what it is measured against) on
// the same screen, dashed; a part with no box on the page (off screen, no size) is told without a crop
function put(ctx, f, d, ref) {
  if (!d) return Object.assign(f, { stop: null, rects: [] });
  const p = ctx.place(d);
  if (p.stop == null || !ref) return Object.assign(f, p);
  const y = ctx.stopY[p.stop], top = Math.max(0, ref.top - y), bottom = Math.min(ctx.vh, ref.top + ref.height - y);
  return Object.assign(f, { stop: p.stop, rects: bottom - top >= 2 ? [...p.rects, { left: ref.left, top, width: ref.width, height: bottom - top, ref: true }] : p.rects });
}
// a fault on many parts of one check: FAILs first, eight told, the others named in the eighth
function capped(list, name) {
  const sorted = [...list.filter((f) => f.sev === 'FAIL'), ...list.filter((f) => f.sev !== 'FAIL')], told = sorted.slice(0, 8);
  if (sorted.length > 8) told[7].msg += ` (and ${sorted.length - 8} more like it: ${sorted.slice(8, 12).map(name).join(', ')}${sorted.length > 12 ? ', ...' : ''})`;
  return told;
}

// visual-caption: the caption lines round each visual
function captionFindings(ctx, P) {
  const words = {
    figcaption: (c) => `a figcaption under the ${c.what}`,
    'caption-class': (c) => `a line marked as a caption sits ${c.gap}px under the ${c.what} (its class names it one)`,
    'caption-phrase': (c) => `a line about the picture sits ${c.gap}px under the ${c.what} (a caption phrase)`,
    'caption-line': (c) => `a muted ${c.fs}px line of ${c.rows} row${c.rows > 1 ? 's' : ''} sits ${c.gap}px under the ${c.what}: it reads as a caption`,
    'caption-above': (c) => `a caption-like line of ${c.fs}px sits ${c.gap}px over the ${c.what}`,
    'overlay-caption': (c) => `a small ${c.fs}px line is laid over the lower half of the ${c.what}`,
  };
  const L = P.captions.map((c) => put(ctx, { check: 'visual-caption', sev: c.sev, id: 0, sel: c.sel, text: c.text.slice(0, 48), msg: `${words[c.kind](c)}: ${q(c.text)}; no caption or description under any image, render or visual (house rule)` }, c.doc, c.vdoc));
  return capped(L, (f) => q(f.text, 20));
}

// visual-empty: each visual shot on a screen that shows it, its colours and detail counted
async function emptyFindings(ctx, P, broken) {
  const tab = ctx.tab, vh = P.H, maxY = P.maxScroll;
  const brokenSel = new Set(broken.map((b) => b.sel));
  // at a later width a picture, drawing or background that was rich at the first width is not shot again
  const again = (c) => ctx.first || rich.url !== ctx.url || !rich.sels.has(c.kind + '|' + c.sel);
  const todo = P.cands.filter((c) => c.doc && !brokenSel.has(c.sel));
  const want = todo.filter(again).map((c) => ({ c, y: Math.round(Math.max(0, Math.min(maxY, c.doc.height <= vh * 0.9 ? c.doc.top - (vh - c.doc.height) / 2 : c.doc.top - 8))) })).sort((a, b) => a.y - b.y);
  // one screen for the visuals that fit on it whole (a visual taller than the screen gets its own)
  const screens = [];
  for (const w of want) {
    const s = screens[screens.length - 1], d = w.c.doc;
    if (s && d.height <= vh * 0.9 && d.top >= s.y && d.top + d.height <= s.y + vh) s.list.push(w.c); else screens.push({ y: w.y, list: [w.c] });
  }
  const go = (y) => tab.eval(`window.__cc && window.__cc.scrollTo ? window.__cc.scrollTo(${y}) : (scrollTo({ top: ${y}, left: 0, behavior: 'instant' }), Math.round(scrollY))`);
  const shoot = async (cl) => { const { data } = await tab.send('Page.captureScreenshot', { format: 'png', clip: { x: cl.x, y: cl.y, width: cl.w, height: cl.h, scale: 0.5 } }, 45000); return colourStats(decodePng(Buffer.from(data, 'base64'))); };
  const F = [];
  let sampled = 0;
  for (const s of screens) {
    await go(s.y);
    const clips = (await ctx.safe('visual-empty', () => tab.eval(call(clipsProbe, { idx: s.list.map((c) => c.i) })))) || [];
    await ctx.sleep(700);
    const res = [];
    for (const [k, c] of s.list.entries()) {
      const cl = clips[k];
      if (!cl || cl.w < 20 || cl.h < 20) continue;
      const st = await ctx.safe('visual-empty', () => shoot(cl));
      if (st) { res.push({ c, cl, st }); sampled++; }
    }
    // slow software WebGL, fade-ins and a picture still decoding get a second look, 1.3 s later
    if (res.some((r) => lookAgain(r.st))) {
      await ctx.sleep(1300);
      for (const r of res) if (lookAgain(r.st)) { const st = await ctx.safe('visual-empty', () => shoot(r.cl)); if (st) r.st = st; }
    }
    if (ctx.first) for (const r of res) if (/^(img|svg|bg)$/.test(r.c.kind) && r.st.distinct >= RICH && r.st.detail >= SMOOTH_MAX) rich.sels.add(r.c.kind + '|' + r.c.sel);
    for (const r of res) if (r.c.unmounted && r.c.unmounted.length && flatVerdict(r.st, r.c.kind) === 'PASS') r.unmounted = true;
    const bad = res.filter((r) => r.unmounted || flatVerdict(r.st, r.c.kind) !== 'PASS');
    if (!bad.length) continue;
    const shot = await ctx.safe('visual-empty', () => tab.shot());
    const stop = shot ? ctx.addShot(shot) : null;
    for (const { c, cl, st, unmounted } of bad) {
      if (unmounted) {
        const u = c.unmounted, dia = u.some((x) => x.attr === 'data-diagram');
        const f = { check: 'visual-empty', sev: dia ? 'FAIL' : 'WARN', id: 0, sel: u[0].sel, text: c.what.slice(0, 48), msg: `${u.map((x) => `${x.attr} ${x.sel.split(' > ').pop()}`).join(', ')} holds no canvas, svg or picture at ${ctx.width}px: its ${dia ? 'diagram' : 'scene'} never drew (its script or stylesheet did not load, or it threw), so the card shows only its ground` };
        if (stop != null) Object.assign(f, { stop, rects: [cl.rect] }); else put(ctx, f, c.doc);
        F.push(f); continue;
      }
      const verdict = flatVerdict(st, c.kind);
      const why = c.refused ? 'the checker refused its WebGL context past its cap of 4, so this is its fallback' : c.held || (c.moving ? 'it is mid-animation' : '');
      const sev = verdict === 'FAIL' && why ? 'WARN' : verdict;
      const part = cl.full < 100 ? ` (${cl.full}% of it on screen)` : '';
      const seen = `${st.distinct} colour${st.distinct === 1 ? '' : 's'} in its ${c.w}x${c.h}px, ${pct(st.dominant)} one colour${part}`;
      const msg = st.distinct >= 6 ? `the ${c.what} is only a smooth gradient at ${ctx.width}px: ${st.distinct} colours but almost no detail (${pct(st.detail)} of its pixels differ from the next one)${part}, a ground with nothing on it where the visual should be${why ? `; ${why}` : ''}`
        : verdict === 'FAIL' ? `the ${c.what} shows nothing at ${ctx.width}px: ${seen}, an empty ground or frame where the visual should be${why ? `; ${why}` : ''}`
          : `the ${c.what} is nearly empty at ${ctx.width}px: ${seen} (a thin line drawing or a logo can be this plain: look at it)${why ? `; ${why}` : ''}`;
      const f = { check: 'visual-empty', sev, id: 0, sel: c.sel, text: c.what.slice(0, 48), msg };
      if (stop != null) Object.assign(f, { stop, rects: [cl.rect] }); else put(ctx, f, c.doc);
      F.push(f);
    }
  }
  ctx.log(`${P.cands.length} visuals, ${todo.length - want.length} rich at the first width not shot again, ${screens.length} screens, ${sampled} shot, ${F.length} flagged`);
  const B = broken.map((b) => put(ctx, { check: 'visual-empty', sev: 'FAIL', id: 0, sel: b.sel, text: b.file || '', msg: b.bg ? `the background picture ${b.file || b.src} failed to load: the frame shows only its ground` : b.why === 'no source' ? 'the picture has no source: its frame shows empty' : b.why === 'loading' ? `the picture ${b.file} has still not loaded after the page was walked: its frame shows empty` : `the picture ${b.file || b.src} is broken (it loaded nothing): its frame shows empty` }, b.doc));
  return capped([...B, ...F], (f) => f.text || f.sel);
}

// the page's kind (pages declare it with site-kind and page-type; taste-kind is an alias only):
// --type; else <meta name="page-type">, <html data-type> or <meta name="page-kind" content="place"> naming place,
// product or service (each read on its own, so a wrong value in one does not hide the next); else <meta
// name="site-kind"> naming tech, software or gaming; else a page type naming one of those (page-type software with
// site-kind other); else <meta name="taste-kind">; else the type read from the title. A product is technical with
// --tech-subject or a site-kind of tech, software or gaming (ST-61, MO-02)
function kindFrom(ctx, K) {
  const low = (v) => String(v || '').trim().toLowerCase();
  const norm = (v) => { v = low(v); if (!v) return ''; if (v in KIND_ALIAS) return KIND_ALIAS[v] || ''; return NO_EFFECT.has(v) || EFFECT_OK.has(v) ? v : null; };
  const bad = (v, from) => ctx.errors.push(`effect-kind: the kind "${v}" (${from}) is none of place, product, service, tech, gaming, software`);
  const flag = ctx.typeFlag !== undefined ? ctx.typeFlag : ctx.type, titled = ctx.typeFlag !== undefined ? ctx.type : '';
  const site = low(K.siteKind), siteK = norm(site), siteFx = EFFECT_OK.has(siteK) ? siteK : '';
  const techFlag = !!(ctx.flags && ctx.flags['tech-subject']);
  const out = (kind, from) => ({ kind, from, tech: kind === 'product' && (techFlag || !!siteFx) });
  const f = norm(flag);
  if (f === null) bad(flag, '--type'); else if (f) return out(f, '--type');
  if (siteK === null) bad(site, '<meta name="site-kind">');
  // every mark is read (and a wrong one told) before one is chosen
  const marks = [[K.pageType, '<meta name="page-type">'], [K.dataType, '<html data-type>'], [K.pageKind === 'place' ? 'place' : '', '<meta name="page-kind">']].map(([v, from]) => ({ v, from, k: norm(v) }));
  for (const m of marks) if (m.k === null) bad(m.v, m.from);
  const typed = marks.find((m) => NO_EFFECT.has(m.k)), named = marks.find((m) => EFFECT_OK.has(m.k));
  if (typed) return out(typed.k, site ? `${typed.from} with <meta name="site-kind" content="${site}">` : typed.from);
  if (siteFx) return out(siteFx, `<meta name="site-kind">${named ? ` (${named.from} says ${named.k})` : ''}`);
  if (named) return out(named.k, named.from);
  const t = norm(K.taste);
  if (t === null) bad(K.taste, '<meta name="taste-kind">'); else if (t) return out(t, '<meta name="taste-kind">, an alias');
  const ti = norm(titled);
  if (ti) return out(ti, 'read from the title');
  return { kind: '', from: '', tech: false };
}

// effect-kind, once a page: the kind, the effect signs in the files, the particle rate and the drift walk (first width)
async function pageEffects(ctx, scan, K) {
  const { kind, from, tech } = kindFrom(ctx, K);
  const S = { url: ctx.url, kind, from, tech, told: new Set(), max: { guard: false, created: 0, asked: 0, peak: 0, at: [], big: 0, outsidePrint: 0, dataFx: 0, dataScene: 0, dataPrint: 0, dataMoment: 0, bigScene: 0, fxBeside: 0, printObjects: [] } };
  if (!kind) { ctx.log('no kind given or marked: effects are not judged'); return S; }
  S.sig = effectSignals(scan);
  S.rate = (await ctx.safe('effect-kind particle rate', () => ctx.tab.eval(call(particleProbe), 15000))) || 0;
  S.linked = ctx.quick ? [] : (await ctx.safe('effect-kind drift walk', () => ctx.tab.eval(call(driftProbe, { settle: 400 }), 180000))) || [];
  return S;
}

// effect-kind, at every width: this width's WebGL and mount counts kept with the largest seen so far, judged by the
// rules; what was told at an earlier width is not told again
function effectFindings(ctx, K) {
  const S = pageFx, M = S.max, G = K.gl;
  if (G) { M.guard = true; for (const k of ['created', 'asked', 'big', 'outsidePrint']) M[k] = Math.max(M[k], G[k] || 0); if ((G.peak || 0) > M.peak) { M.peak = G.peak; M.at = G.at || []; } }
  for (const k of ['dataFx', 'dataScene', 'dataPrint', 'dataMoment', 'bigScene', 'fxBeside']) M[k] = Math.max(M[k] || 0, K[k] || 0);
  if ((K.printObjects || []).length > M.printObjects.length) M.printObjects = K.printObjects;
  const { kind, from, tech, sig, rate, linked } = S;
  const noEffect = NO_EFFECT.has(kind) && !(kind === 'product' && tech);
  const linkedSections = linked.filter((x) => x.kind === 'section');
  // a product's own object render (print-<kind>, effect render) is its picture (PH-04 says a
  // non-technical product never uses one)
  // the [data-product] frames (id print-product) are pictures of the product, as many as the page has views of it: never
  // counted as prints or effect parts; the page's data-print objects are the ones counted
  const productFrames = M.printObjects.filter((p) => p.id === 'print-product'), printObjs = M.printObjects.filter((p) => p.id !== 'print-product');
  const own = kind === 'product' && !tech ? printObjs.filter((p) => /^print-[\w-]+$/.test(p.id) && p.effect === 'render').slice(0, 2) : [];
  const objRender = own.length > 0 || (kind === 'product' && !tech && productFrames.length > 0);
  const fxMounts = Math.max(sig.dataFx, M.dataFx), sceneTags = Math.max(sig.dataScene, M.dataScene), printTags = Math.max(sig.dataPrint, M.dataPrint);
  const prints = objRender ? Math.max(printObjs.length - own.length, sig.photoObjects.length) : Math.max(printTags, sig.photoObjects.length);
  // a big scene: a data-scene or data-print mount, or a large WebGL canvas that is no data-fx ground (the larger
  // count); on a no-effect page the prints are told on their own
  const scenes = Math.max(sceneTags + printTags, M.guard ? M.big : 0), scenesNo = Math.max(sceneTags, M.guard ? M.big : 0);
  const momentsTag = Math.max(sig.dataMoment, M.dataMoment), scrollMoments = momentsTag + linkedSections.length;
  const particles = sig.particleLibs.length > 0 || rate >= 300;
  const gl = objRender ? (M.guard ? M.outsidePrint : 0) : M.guard ? M.created : sig.shaderStrings ? 1 : 0;
  const any = gl > 0 || fxMounts || scenesNo || scrollMoments || sig.scrollStrong.length;
  const page = `a ${kind} page (${from})`, later = ctx.first ? '' : ` (first seen at ${ctx.width}px)`;
  const F = [];
  const add = (key, sev, msg, fix, at) => {
    if (S.told.has(key)) return;
    S.told.add(key);
    const f = { check: 'effect-kind', sev, id: 0, sel: at ? at.sel : '(the page)', text: '', msg: msg + later };
    if (fix) f.fix = fix;
    put(ctx, f, at && at.doc);
    F.push(f);
  };
  ctx.log(`kind ${kind} (${from})${tech ? ', technical subject' : ''}: webgl ${gl} (peak ${M.peak}), mounts ${fxMounts}, scenes ${noEffect ? scenesNo : scenes}, prints ${prints}, moments ${scrollMoments}, particles ${rate}/s, drifting ${linked.length}`);
  // on every kind: a [data-moment] counts as a moment only when moments.js mounted it (data-moment-mounted, its own
  // moment.js fetched); one that never runs is a mark, not a moment (the sections it would excuse are judged as plain
  // sections), and a page holds two moments at most (moments.md)
  {
    const all = K.moments || [], top = all.filter((m) => !m.nested);
    const dead = all.filter((m) => m.nested || m.failed || !m.mounted || !m.loaded);
    if (dead.length) add('moment-dead', 'FAIL', `${dead.length} [data-moment] mark${dead.length > 1 ? 's' : ''} that never run${dead.length > 1 ? '' : 's'}: ${dead.slice(0, 3).map((m) => `${m.id || '(no id)'} on ${m.sel} (${m.nested ? 'inside another moment' : m.failed ? `failed: ${m.failed}` : !m.loaded ? `assets/moments/${m.id}/moment.js was never loaded` : 'moments.js never mounted it'})`).join('; ')}; a moment is judged as one only when it runs`, 'load assets/moments/moments.js (system.js does it for a page with [data-moment]) and keep the dealt id, or take the data-moment mark off the section', { sel: dead[0].sel, doc: null });
    if (top.length > 2) add('moment-count', 'FAIL', `${top.length} moments on one page (${top.map((m) => m.id).slice(0, 5).join(', ')}): two at most on every kind (moments.md)`, 'keep the one or two moments the deal gave and let the other sections scroll plainly', { sel: top[2].sel, doc: null });
    // a retired moment, or one dealt to none of the effect kinds, is off on a tech, gaming or software page as well
    if (!noEffect) {
      const fitsTech = (m) => momentFits(m, kind) || (kind === 'product' && ['tech', 'software'].some((x) => momentFits(m, x)));
      const off = all.filter((m) => !fitsTech(m));
      if (off.length) add('moment', 'FAIL', `${off.length} moment${off.length > 1 ? 's' : ''} not dealt to a ${kind} page (${[...new Set(off.map((m) => m.id + (m.look ? ` look ${m.look}` : '')))].slice(0, 4).join(', ')}): retired, unknown, or dealt to other kinds only (assets/moments/index.json)`, `deal the moment again for this kind (moments.mjs pick --page ${kind})`, { sel: off[0].sel, doc: null });
    }
  }
  // on every kind (2.5.1, motion.md): the hero enters once on load ([data-enter] and the head line that sets html.m-enter),
  // and the page carries one dealt moment, two on a long page; a missing one is a WARN, never a FAIL
  if (ctx.first && K.enter && K.enter.hero && !K.enter.scene && !(K.enter.data && K.enter.head) && !S.told.has('hero-enter')) {
    S.told.add('hero-enter');
    const f = { check: 'hero-enter', sev: 'WARN', id: 0, sel: K.enter.hero.sel, text: '', msg: `the hero does not enter on load: ${[!K.enter.data && 'no data-enter on the hero', !K.enter.head && 'no head line setting html.m-enter'].filter(Boolean).join(' and ')} (motion.md, The hero's entrance)`, fix: 'put data-enter on the hero <section> and keep the head line from starter.html that sets html.m-enter' };
    put(ctx, f, K.enter.hero.doc);
    F.push(f);
  }
  // its own id (not effect-kind, which reads as "take an effect off"); a WARN here, a FAIL at the gate
  if (ctx.first && !(K.moments || []).length && !momentsTag && !S.told.has('moment-none')) {
    S.told.add('moment-none');
    const f = { check: 'moment-none', sev: 'WARN', id: 0, sel: '(the page)', text: '', msg: `${page} deals no moment: every kind carries one, two on a long page (moments.md)`, fix: `deal one (moments.mjs pick --page ${kind}${noEffect ? ' --photo' : ''}) and mount it in its own section` };
    put(ctx, f);
    F.push(f);
  }
  if (noEffect) {
    const why = `${kind === 'product' ? ' (a product with a technical subject: pass --tech-subject or mark <meta name="site-kind" content="tech">)' : ''}: ${KIND_RULE}`;
    if (objRender) ctx.log(`the product's own render (${[...own.map((p) => p.id), ...(productFrames.length ? [`${productFrames.length} [data-product] frame${productFrames.length > 1 ? 's' : ''}`] : [])].join(', ')}) is its picture`);
    if (gl > 0) add('gl', 'FAIL', `${page} ${M.guard ? `asks for ${gl} WebGL context${gl > 1 ? 's' : ''}${objRender ? ' outside its object render' : ''}${M.at.length ? ` (${[...new Set(M.at)].slice(0, 4).join(', ')})` : ''}` : 'loads shader code'}${sig.shaderStrings ? ` and ships ${sig.shaderStrings} shader source${sig.shaderStrings > 1 ? 's' : ''}` : ''}${why}`, null, K.canvas);
    if (fxMounts || scenesNo || prints) add('parts', 'FAIL', `${page} has effect parts: ${[fxMounts && `${fxMounts} data-fx`, scenesNo && `${scenesNo} scene${scenesNo > 1 ? 's' : ''}`, prints && (sig.photoObjects.length ? `the photo print object${sig.photoObjects.length > 1 ? 's' : ''} ${sig.photoObjects.join(', ')}` : `${prints} data-print`)].filter(Boolean).join(', ')}${why}`, null, K.mount);
    // a dealt moment of this kind (photo-chapters, pinned-chapters, picture-develops in its film look, word-highlight on a
    // place, product or service) is the page's one or two moments; one off its kind, and a data-scroll-moment, are effects
    const offKind = (K.moments || []).filter((m) => !momentFits(m, kind)), scrollTags = Math.max(0, momentsTag - (K.moments || []).length);
    if (offKind.length || scrollTags) add('moment', 'FAIL', `${page} has ${[offKind.length && `${offKind.length} moment${offKind.length > 1 ? 's' : ''} dealt to other kinds only (${[...new Set(offKind.map((m) => m.id + (m.look ? ` look ${m.look}` : '')))].slice(0, 4).join(', ')})`, scrollTags && `${scrollTags} data-scroll-moment`].filter(Boolean).join(' and ')}${why}`, `deal the moment again for this kind (moments.mjs pick --page ${kind} --photo): photographs and type, no shader, liquid or pointer effect`, offKind.length ? { sel: offKind[0].sel, doc: null } : K.moment);
    if (particles) add('particles', 'FAIL', `${page} draws particles: ${[sig.particleLibs.length && `particle code (${sig.particleLibs.slice(0, 3).join(', ')})`, rate >= 300 && `${rate} canvas 2D shapes a second`].filter(Boolean).join(', ')}${why}`, null, K.canvas);
    if (sig.scrollStrong.length || linked.length) add('scroll', 'FAIL', `${page} moves with the scroll: ${sig.scrollStrong.length ? `scroll libraries or timelines (${sig.scrollStrong.join(', ')})` : ''}${sig.scrollStrong.length && linked.length ? '; ' : ''}${linked.length ? `parts that drift off the scroll (parallax): ${linked.slice(0, 3).map((x) => `${x.sel} ${x.devPx}px`).join('; ')}${linked.length > 3 ? ` and ${linked.length - 3} more` : ''}` : ''}${why}`, 'take the scroll-driven motion off: on a place, shop or service page the page scrolls plainly and the parts sit still', linked[0]);
    if (sig.externalLibs.length) add('libs', 'WARN', `${page} loads effect libraries: ${sig.externalLibs.slice(0, 4).map((u) => u.replace(/^https?:\/\//, '').slice(0, 60)).join(', ')}; check each is wanted`, 'drop the effect library unless the page needs it for something that is not an effect');
  } else {
    const k = `a ${kind} page${kind === 'product' ? ' with a technical subject' : ''}`;
    if (M.guard && M.peak > 4) add('peak', 'WARN', `the page asks for ${M.peak} WebGL contexts live at once (${[...new Set(M.at)].slice(0, 5).join(', ')}): at most 4 on ${k} (house rule)`, 'mount each effect when it comes on screen and destroy it off screen: at most 4 live WebGL contexts');
    // the threshold is 16
    if (M.guard && M.created > 8) add('created', 'WARN', `the page creates ${M.created} WebGL contexts in all (released ones count too): the browser's limit is about 16`, 'reuse one context per effect instead of making a new one each time it mounts');
    // MO-16, MO-23: the big scene is the page's one effect: a second [data-big-scene], or a data-fx ground beside it (outside
    // the one or two scroll moments), FAILs; more big scenes or large WebGL canvases without those marks stay a WARN
    const bigTags = Math.max(sig.dataBigScene || 0, M.bigScene || 0);
    if (bigTags > 1) add('scenes', 'FAIL', `${bigTags} big scenes ([data-big-scene]) on ${k}: one at most (house rule; MO-23)`, 'keep one big scene and turn the others into still pictures or the UI', K.mount);
    else if (bigTags === 1 && (M.fxBeside || 0) > 0) add('scenes', 'FAIL', `a big scene and ${M.fxBeside} effect ground${M.fxBeside > 1 ? 's' : ''} (data-fx) beside it on ${k}: the big scene is the page's one effect (MO-16, MO-23); only the one or two scroll moments may hold their own`, 'drop the data-fx ground (a plain or photographed ground in its place), or drop the big scene and keep the ground', K.mount);
    else if (scenes > 1) add('scenes', 'WARN', `${scenes} big scenes on ${k} (data-big-scene or photo data-scene ${sceneTags}, data-print ${printTags}, large WebGL canvases that are no data-fx ground ${M.guard ? M.big : 0}): one is allowed (house rule)`, 'keep one big scene and turn the others into still pictures or the UI', K.mount);
    if (scrollMoments > 2) add('moments', 'WARN', `${scrollMoments} scroll-driven section moments on ${k} (data-scroll-moment or data-moment ${momentsTag}, sections moving with the scroll ${linkedSections.length}): one or two are allowed (house rule)`, 'keep one or two section moments and let the other sections scroll plainly', linkedSections[0] || K.moment);
    if (any && !sig.reducedMotion) add('reduced', 'WARN', 'the page has effects but no prefers-reduced-motion branch in its scripts or styles: reduced motion must show the finished still', 'under prefers-reduced-motion: reduce, show each effect\'s finished still and stop its motion');
    if (any && !sig.phoneHint) add('phone', 'WARN', 'the page has effects but no phone, touch or max-width branch in its scripts: a phone needs the still or a light version', 'give phones (max-width or pointer: coarse) the still or a lighter version of each effect');
    if (particles) add('particles', 'WARN', `particle code or heavy canvas 2D drawing on ${k}${rate >= 300 ? ` (${rate} shapes a second)` : ''}: check it is a deliberate scene`, 'keep particles to the one big scene, or take them off', K.canvas);
  }
  return F;
}

async function run(ctx) {
  const tab = ctx.tab;
  if (ctx.first) { pageFx = null; rich = { url: ctx.url, sels: new Set() }; }
  const y0 = await ctx.safe('visual probe', () => tab.eval('Math.round(scrollY)'));
  if (y0 == null) return [];
  const F = [];
  try {
    const P = await ctx.safe('visual probe', () => tab.eval(call(visualProbe, { first: ctx.first }), 60000));
    if (P) {
      if (P.overN) ctx.errors.push(`visual-empty: ${P.overN} visual${P.overN > 1 ? 's' : ''} past the first 40 not shot at ${ctx.width}px: ${P.over.join(', ')}${P.overN > P.over.length ? ', ...' : ''}`);
      F.push(...captionFindings(ctx, P));
      const bad = (await ctx.safe('visual-empty', () => tab.eval(call(bgProbe, P.bgUrls.map((x) => ({ src: x.src, sel: x.sel, doc: x.doc }))), 60000))) || [];
      const broken = [...P.broken, ...bad.map((x) => ({ sel: x.sel, src: x.src.slice(0, 120), file: x.src.split(/[?#]/)[0].split('/').pop().slice(0, 44), why: 'failed', bg: true, doc: x.doc }))];
      F.push(...((await ctx.safe('visual-empty', () => emptyFindings(ctx, P, broken))) || []));
    }
    // the effects: the files, the particle rate and the drift walk once a page, the WebGL and mount counts at every width
    const K = await ctx.safe('effect-kind', () => tab.eval(call(kindProbe), 30000));
    if (K && ctx.first) {
      const scan = await ctx.safe('effect-kind', () => staticScan(ctx.url, K.fetched));
      if (scan) {
        for (const m of scan.missing.filter((x) => /\.(m?js|glsl|frag|vert)(?:[?#]|$)/i.test(x.ref)).slice(0, 3)) ctx.errors.push(`effect-kind: could not read ${m.ref} (${m.error})`);
        if (scan.skipped.length) ctx.errors.push(`effect-kind: ${scan.skipped.length} file${scan.skipped.length > 1 ? 's' : ''} not read: ${scan.skipped.slice(0, 3).map((x) => `${x.ref.split(/[?#]/)[0].split('/').pop()} (${x.why})`).join(', ')}${scan.skipped.length > 3 ? ', ...' : ''}`);
        pageFx = await ctx.safe('effect-kind', () => pageEffects(ctx, scan, K));
      }
    }
    if (K && pageFx && pageFx.url === ctx.url && pageFx.kind) F.push(...((await ctx.safe('effect-kind', () => effectFindings(ctx, K))) || []));
  } finally {
    // the page as the walk left it: bars shown, the kept elements dropped, scrolled back
    await tab.eval(call(cleanupProbe)).catch(() => {});
    await tab.eval(`window.__cc && window.__cc.scrollTo ? window.__cc.scrollTo(${y0}) : (scrollTo({ top: ${y0}, left: 0, behavior: 'instant' }), 1)`).catch(() => {});
  }
  return F;
}

// proof without a browser that the lint fires (shader-lint tells these in consistency.mjs; this module keeps the
// cases): a shader that uses flat as a struct field (it failed on a real GPU), with the legal qualifier uses that must
// stay silent; returns true when every case behaved
function selfTest(log = () => {}) {
  const cases = [
    { name: 'flat as a struct field', file: 'js', src: 'const FRAG = `precision mediump float;\nstruct Hit { float flat; vec3 n; };\nvoid main() { Hit h; h.flat = 1.0; gl_FragColor = vec4(vec3(h.flat), 1.0); }`', expect: ['flat'] },
    { name: 'smooth as a local variable', file: 'glsl', src: 'void main() { float smooth = 0.5; gl_FragColor = vec4(smooth); }', expect: ['smooth'] },
    { name: 'sample and filter as functions', file: 'js', src: "const s = 'precision highp float; float sample(vec2 p) { return p.x; } float filter(float x) { return x; } void main() { gl_FragColor = vec4(sample(vec2(1.0)) + filter(1.0)); }'", expect: ['sample', 'filter'] },
    { name: 'flat qualifier is legal', file: 'glsl', src: '#version 300 es\nprecision highp float;\nflat in vec3 vN;\nsmooth in vec2 vUv;\nlayout(location = 0) out vec4 outColor;\nvoid main() { outColor = vec4(vN, vUv.x); }', expect: [] },
    { name: 'u_flat and flatten are other names', file: 'js', src: 'const f = `uniform float u_flat; float flatten(float x) { return x * u_flat; } void main() { gl_FragColor = vec4(flatten(1.0)); }`', expect: [] },
    { name: 'a reserved word only in a comment', file: 'glsl', src: '// the input flat colour\nvoid main() { gl_FragColor = vec4(1.0); }', expect: [] },
  ];
  let ok = true;
  for (const c of cases) {
    const shaders = extractShaders(c.src, c.file), hits = shaders.flatMap((s) => lintGlsl(s.text)).map((h) => h.word);
    const pass = shaders.length > 0 && c.expect.every((w) => hits.includes(w)) && hits.every((w) => c.expect.includes(w));
    if (!pass) ok = false;
    log(`${pass ? 'ok  ' : 'FAIL'} ${c.name}: found ${hits.length ? [...new Set(hits)].join(', ') : 'nothing'}, expected ${c.expect.length ? c.expect.join(', ') : 'nothing'}`);
  }
  // a reserved-word list is not a shader; a fragment without main() is found as a fragment
  const list = extractShaders("const KW = words(`attribute const uniform varying layout centroid flat smooth in out inout volatile resource sampler2DRect`);", 'js');
  const frag = extractShaders("frag = frag.replace('out vec4 o;', 'out vec4 o;\\nstruct Broken { float flat; };');", 'js');
  const v2 = [['a reserved-word list is not scanned as a shader', list.length === 0], ['a fragment is found and has no main()', frag.length === 1 && !isWholeShader(frag[0].text) && lintGlsl(frag[0].text).some((h) => h.word === 'flat')]];
  for (const [name, pass] of v2) { if (!pass) ok = false; log(`${pass ? 'ok  ' : 'FAIL'} ${name}`); }
  return ok;
}
  return { id, phase, checks, fixes, summary, flags, quick, run };
})();

// ---------------------------------------------------------------- address: kept as one block
const addressMod = (() => {
// address.mjs: a real address, phone number or company number printed on the page (the publish review holds).
//   contact    street-number (a street with its house number in the page's text, links or JSON-LD, FAIL),
//              postcode (a postcode beside its town, or a UK, US, NL or PT code, FAIL), coordinates (map coordinates
//              as decimals or degrees, or in a map link, FAIL), company-number (a register, VAT, tax or bank number,
//              FAIL), phone-number (a number in a real dialable format, or a tel: link, FAIL)
//
// Why: the publish review held a test page for "Weserstraße 58, 12045 Berlin" (a real Berlin door, given as the bar's) and
// another for "+354 555 0142" (a real-format Icelandic number). The skill's rule (SKILL.md 9, copy.md
// "Address"): a street and a district only, no house number, postcode or coordinates; no register or VAT number; no
// phone in a real format; contacts on .example. What the brief gives is printed as given: pass it with --address-allow.
//
// What it reads, once per width (a contact told at one width is not told again, unless it was hidden there and shows
// at a later one, like a phone-only contact bar):
//   - every text on the page, shown or hidden (a closed <details>, a tab panel, a slide not showing: a visitor opens
//     it), joined per block the way it reads: a <br> or a new block breaks the line, and a row of short flex or grid
//     items reads as one line (<span>Weserstraße</span><span>58</span>); SVG <text> counts (a drawn map's labels are
//     printed too), and so do open shadow roots and same-origin frames. Only what shows gets a crop; a fixed or sticky
//     bar is cropped on the first screen
//   - the alt, aria-label, title and placeholder of every element, and the text a copy button gives (data-copy)
//   - every link and frame: tel:, sms:, callto: and wa.me numbers, geo: and map links with coordinates in them
//     (Google's embeds !2d..!3d.. too), every query value of a map, search or mailto: link (subject and body both,
//     "?query=Weserstraße+58"), and Google's !1s, !2s and /maps/place/ names. A link finding quotes what was found
//     in it and names the link's host
//   - JSON-LD and microdata: postalCode, a streetAddress with a number, latitude and longitude, telephone and
//     faxNumber, vatID, taxID, leiCode and duns
// The rules, each FAIL (the builder removes it, or names the brief that gives it):
//   street-number  a street name with its number after it (Weserstraße 58, Hauptstr. 12a, Karl-Marx-Straße 3,
//                  Aðalstræti 48, Storgata 5, Karl Johans gate 22, Keizersgracht 123, Mannerheimintie 1, Rua Augusta
//                  25, Via Roma 10) or before it (12 rue de Rivoli, 221B Baker Street, 1600 Pennsylvania Avenue)
//   postcode       DE, FR and FI 5 digits, AT, CH, DK, NO and BE 4 digits beside a town, when the block names a street
//                  (with or without its number) or sits in an <address> or a part named address, or when the line
//                  holds only the code and the town (or a country) inside a part named contact, visit or location;
//                  IS 3 digits beside an Icelandic town on its own line; SE 3+2 digits, PT 1234-567 and NL 1015 CJ with
//                  a town; a UK postcode (SW1A 1AA), a US state with its ZIP (CA 94103), a country prefix (D-10115)
//   coordinates    a decimal pair with 4 or more places (52.4875, 13.4310), degrees with minutes or 2 places and N/S
//                  E/W (52°29′15″N 13°25′51″E), lat/lng labels, geo: links and map links with a pair in them
//   company-number HRB/HRA, Amtsgericht, USt-IdNr, UID, VAT, TVA, MwSt, IVA, BTW, MVA, CVR, KvK, Org.nr, Kennitala,
//                  SIREN/SIRET, RCS, NIF, ABN, EIN, Company No, Companies House, Steuernummer and IBAN with their
//                  number, and an EU VAT id written alone (DE123456789, ATU12345678, GB123456789)
//   phone-number   a tel: link; in text an international number (+354 555 0142, 0049 30 ...), a national number with
//                  its trunk 0 and 9 or more digits (030 2345178, 020 3946 0018), a US number ((415) 555-2671), or any
//                  7 or more digits after a label (Tel, Phone, Call, Teléfono, Sími, Puh, T: or T.) or inside a tel:
//                  link or an itemprop telephone (a lone capital without its colon is no label: sizes S 34 36 M 38 40)
// What passes (no false FAIL): a street or a district alone (Weserstraße, Berlin-Neukölln), .example contacts,
// prices (€1,200, 21,500 kr), years and © lines, versions (v2.4.1), spec numbers (6 kg, 1,200 mm, 3.4 GHz), counts
// (12,000 users, 650 people, a stat line "2500 Integrations"), times and opening hours (08:00-18:00, 07.30–19.00),
// dates (02.11.2026, 05/2026), ISO and EN numbers, order and SKU numbers, numbers in a device mock. A number the
// placeholder check already FAILs as a stand-in (zeros, one repeated digit, 1234567) and the numbers kept for fiction
// (Ofcom's 020 7946 0xxx and 07700 900xxx, Australia's 0491 570 xxx, the US 555-01xx in its US shape: 555-0142, a US
// area code or +1) pass: nobody answers them. 555 0142 without a dash, after +354 or after Sími is a real Icelandic
// line and FAILs (the placeholder check's 555-01xx test should read +354 the same way).
// Motion does not change the verdict (the words are the fault wherever they move to), so nothing is downgraded.
// Flags: --address-allow "Weserstraße 58|+354 555 0142" (the contacts the brief gives, | between them: printed as given)
// --no-address skips the module.

const id = 'address';
const phase = 'width';
const checks = [
  { id: 'street-number', sev: 'FAIL', what: 'a street with its house number' },
  { id: 'postcode', sev: 'FAIL', what: 'a postcode in a common format, beside its town' },
  { id: 'coordinates', sev: 'FAIL', what: 'map coordinates in text, a link or JSON-LD' },
  { id: 'company-number', sev: 'FAIL', what: 'a company register, VAT, tax or bank number' },
  { id: 'phone-number', sev: 'FAIL', what: 'a phone number in a real dialable format, or a tel: link' },
];
const fixes = {
  'street-number': 'print the street and the district only ("Weserstraße, Berlin-Neukölln"): no house number, unless the brief gives the address',
  'postcode': 'drop the postcode: the street and the district say where it is (copy.md, Address)',
  'coordinates': 'drop the coordinates: Get directions opens an OpenStreetMap search for the street and the district',
  'company-number': 'drop the register, VAT or tax number: the legal row holds the brand, the year, Privacy, Terms and the credits line',
  'phone-number': 'drop the number and its tel: link (a "Request a call" form may stand in), unless the brief gives the number',
};
const flags = [{ name: 'address-allow', kind: 'value', default: '', help: 'the contacts the brief gives, | between them (printed as given, not told)' }];
const summary = [
  '  contact    street-number (a street with its house number in the page\'s text, links or JSON-LD, FAIL),',
  '             postcode (a postcode beside its town, or a UK, US, NL or PT code, FAIL), coordinates (map coordinates',
  '             as decimals or degrees, or in a map link, FAIL), company-number (a register, VAT, tax or bank number,',
  '             FAIL), phone-number (a number in a real dialable format, or a tel: link, FAIL); --address-allow "a|b"',
  '             passes what the brief gives',
].join('\n');

// what was told at which width of this run (cleared at the first width): a contact is told once per page, and at a
// later width only when it was hidden where it was told (a phone-only contact bar). key -> { width, shown }; a width
// that runs again (the host retries a width that walked no screens) first forgets what it told itself
let told = new Map();

// ---------------------------------------------------------------- the matcher: plain JavaScript, sent into the page
// scan(t, o) returns [{ check, at, len, what, key, why }] for one string. o.addr: inside an <address> or a part named
// address, postal or zip; o.near: inside a part named contact, visit or location; o.tel: inside a tel: link or an
// itemprop telephone; o.field: a JSON-LD or microdata key (the value is judged by its key); o.href: the string is a link.
function scan(t, o = {}) {
  const out = [], taken = [];
  const digits = (s) => String(s).replace(/\D/g, '');
  const norm = (s) => String(s).toLowerCase().normalize('NFC').replace(/[\s.,'’\-–\/()+:]/g, '');
  const free = (a, b) => !taken.some(([x, y]) => a < y && b > x);
  const add = (check, at, what, key, why) => {
    const lead = what.length - what.trimStart().length; what = what.trim(); at += lead;
    if (!what || !free(at, at + what.length)) return false;
    taken.push([at, at + what.length]); out.push({ check, at, len: what.length, what, key: check + ':' + key, why }); return true;
  };
  // a number nobody answers: the placeholder check's stand-ins, and the ranges kept for drama and fiction
  const stand = (d) => /0{5,}/.test(d) || /(\d)\1{5,}/.test(d) || /1234567|7654321/.test(d);
  // (raw: the number as written, so +354 555 0142 is read as Icelandic, never as a US area code 354. The US 555-01xx
  // counts only in its US shape: 555-0142 or 555.0142, with a US area code, or after +1, and never after a Nordic
  // label: 555 0142 is a real Icelandic line, and Sími 555 0142 is one)
  const fiction = (d, raw, nordic) => {
    const s = String(raw || ''), intl = /^\s*(?:\+|00)/.test(s), c = intl ? d.replace(/^00/, '') : d;
    if (intl && !/^(1|44|61)/.test(c)) return false;
    const n = intl ? (c[0] === '1' ? c.slice(1) : '0' + c.slice(2)) : d;
    const us = !nordic && (intl ? c[0] === '1' && /^[2-9]\d{2}55501\d\d$/.test(n) : /^[2-9]\d{2}55501\d\d$/.test(n) || (/^55501\d\d$/.test(n) && /555[.\-]01\d\d/.test(s)));
    return us // the US 555-0100 to 0199
      || /^0(?:2079460|1[1-6]\d4960|1[1-6]14960|1214960|1314960|1414960|1514960|1614960|2896496|2920180|1632960|7700900|8081570|9098790|3069990)\d+$/.test(n) // Ofcom's drama numbers
      || /^04915(?:70|71|72)\d{3}$/.test(n) || /^0[2378](?:5550|7010)\d{4}$/.test(n); // Australia's fiction numbers
  };
  const dialable = (d, raw, nordic) => d.length >= 7 && d.length <= 15 && !stand(d) && !fiction(d, raw, nordic);
  const ll = (a, b) => { const x = parseFloat(String(a).replace('−', '-')), y = parseFloat(String(b).replace('−', '-')); return Math.abs(x) <= 90 && Math.abs(y) <= 180 && !(Math.abs(x) < 1 && Math.abs(y) < 1); };
  const UNIT = /^\s?(?:%|‰|°|[€$£¥]|kr\.?(?![\p{L}])|km|mi|min|kg|cm|mm|ml|cl|m²|m|h|g|t|l|s|x|px|ms|fps|Hz|kHz|MHz|GHz|mAh|kWh|Wh|kW|W|V|GB|MB|TB|Uhr|pm|am|PS|hp)(?![\p{L}])/u;
  const CUR = /(?:[€$£¥₹]|\bkr\.?|\bEUR|\bUSD|\bGBP|\bCHF|\bISK|\bNOK|\bSEK|\bDKK)\s?$/;
  const yearish = (n) => /^(19|20)\d\d$/.test(n);

  // ---- a JSON-LD or microdata value, judged by its key
  if (o.field) {
    const k = String(o.field).toLowerCase(), v = String(t).trim();
    if (!v) return out;
    if (k === 'postalcode') add('postcode', 0, v, norm(v), 'a postalCode');
    else if (k === 'streetaddress') { if (/\d/.test(v)) add('street-number', 0, v, norm(v), 'a streetAddress with a house number'); }
    else if (k === 'latitude' || k === 'longitude') { if (/\d+[.,]\d{2,}/.test(v)) add('coordinates', 0, v, norm(v).slice(0, 6), 'map coordinates (' + o.field + ')'); } // (keyed by the value: an allowed "Georgstraße 5" holds "geo")
    else if (k === 'telephone' || k === 'faxnumber') { const d = digits(v); if (dialable(d, v)) add('phone-number', 0, v, d, 'a ' + o.field + ' in a real dialable format'); }
    else if (/^(vatid|taxid|leicode|duns|iso6523code|globallocationnumber)$/.test(k)) { if (digits(v).length >= 5) add('company-number', 0, v, digits(v), 'a ' + o.field); }
    else if (/^(hasmap|url|sameas|map)$/.test(k)) return scan(v, { href: true });
    else return scan(v, {});
    return out;
  }

  // ---- a link: the number of a tel: link, the pairs of a map link, the words of a mailto: or a search query. What is
  // quoted is what was found in it (the pair, the number, the street), and the link's host is named after it
  if (o.href) {
    const h = String(t).trim();
    const inLink = ', in a link (' + ((h.match(/^https?:\/\/([^\/?#]+)/i) || [])[1] || h.replace(/[?#].*$/, '').slice(0, 40)) + ')';
    let m;
    if ((m = h.match(/^(?:tel|sms|callto|facetime(?:-audio)?):\s*(.+)$/i)) || (m = h.match(/^https?:\/\/(?:wa\.me|api\.whatsapp\.com\/send\/?\?phone=)\/?(\+?\d[\d%-]{6,})/i))) {
      const wa = /^https?:/i.test(h);
      let raw = m[1]; try { raw = decodeURIComponent(raw); } catch {}
      raw = wa ? '+' + digits(raw) : raw.replace(/^[^\d+]*/, '').replace(/[?;].*$/, '');
      const d = digits(raw);
      if (dialable(d, raw)) add('phone-number', 0, h, d, wa ? 'a WhatsApp link calls a number in a real dialable format' : 'a ' + h.match(/^[a-z-]+/i)[0].toLowerCase() + ': link calls a number in a real dialable format');
      return out;
    }
    if ((m = h.match(/^geo:\s*([-+]?\d{1,2}(?:\.\d+)?),\s*([-+]?\d{1,3}(?:\.\d+)?)/i))) { if (ll(m[1], m[2])) add('coordinates', 0, m[0], norm(m[1].slice(0, 6) + m[2].slice(0, 6)), 'a geo: link holds map coordinates'); return out; }
    let dec = h; try { dec = decodeURIComponent(h.replace(/\+/g, ' ')); } catch {}
    const pair = (lat, lng, at, what) => { if (ll(lat, lng)) add('coordinates', at, what, norm(lat.slice(0, 6) + lng.slice(0, 6)), 'a link holds map coordinates' + inLink); };
    // Google's embeds and place links write the pair backwards (!2d<lng>!3d<lat>); the others lat first (@52.48,13.42,
    // ?mlat=..&mlon=.., !3d..!4d.., a route of two pairs: each is told)
    for (const x of dec.matchAll(/!2d([-+]?\d{1,3}\.\d{4,})!3d([-+]?\d{1,2}\.\d{4,})/g)) pair(x[2], x[1], x.index, x[0]);
    for (const x of dec.matchAll(/([-+]?\d{1,2}\.\d{4,})\s*(?:,|~|\/|!4d|&m?lo?n=|&lng=)\s*([-+]?\d{1,3}\.\d{4,})/g)) pair(x[1], x[2], x.index, x[0]);
    // the words: every query value a map, a search or a mail can hold (subject and body both), Google's !1s and !2s
    // place names and a /maps/place/ path
    const parts = [...dec.matchAll(/[?&#;](?:q|query|daddr|saddr|destination|origin|address|ll|text|subject|body|cc|bcc)=([^&#]*)/gi), ...dec.matchAll(/![12]s([^!]+)/g), ...dec.matchAll(/\/maps\/(?:place|search|dir)\/([^@?#]+)/gi)];
    for (const x of parts) {
      const base = x.index + x[0].length - x[1].length;
      for (const y of scan(x[1].replace(/\//g, '\n'), {})) add(y.check, base + y.at, y.what, y.key.slice(y.check.length + 1), y.why + inLink);
    }
    return out;
  }

  // ---- printed text
  // a company register, VAT, tax or bank number with its label, and an EU VAT id written alone
  const REG = /(?<![\p{L}\d])(HRB|HRA|Amtsgericht\s+\p{Lu}[\p{L}-]+,?\s*(?:HRB|HRA)?|Handelsregister(?:nummer)?|Registernummer|Registergericht\s+\p{Lu}[\p{L}-]+,?\s*(?:HRB|HRA)?|USt\.?\s?-?\s?Id(?:\.?\s?-?\s?Nr)?\.?|Umsatzsteuer-?(?:Identifikationsnummer|ID)|UID(?:-Nr\.?)?|VAT(?:\s?(?:ID|Id|No\.?|no\.?|number|Number|Reg(?:istration)?\.?(?:\s?No\.?)?))?|TVA(?:\s?intracommunautaire)?|N°\s?TVA|MwSt\.?-?Nr\.?|IVA|P\.?\s?IVA|Partita\s+IVA|BTW(?:-?nummer)?|Momsnr\.?|MVA|Steuer-?Nr\.?|Steuernummer|St\.?-?Nr\.?|Tax\s?(?:ID|Id|No\.?|number|Number)|TIN|EIN|ABN|ACN|NIF|NIPC|CIF|SIRET|SIREN|RCS(?:\s+\p{Lu}\p{L}+)?|KvK(?:-?nummer)?|CVR(?:-?nr\.?)?|Org\.?\s?-?nr\.?|Organisasjonsnummer|Organisationsnummer|Y-tunnus|Kennitala|Company\s+(?:No\.?|Number|number|Reg(?:istration)?\.?\s?(?:No\.?|Number|number))|Registered\s+(?:in\s+\p{Lu}\p{L}+(?:\s+and\s+\p{Lu}\p{L}+)?\s+)?(?:under\s+)?(?:No\.?|Number|number|no\.?)|Companies\s+House(?:\s+No\.?)?|Firmenbuch(?:nummer)?|FN|ZVR(?:-Zahl)?|UEN|CRN|IBAN)\s*[:#.]?\s*(?:No\.?|Nr\.?|n°)?\s*([A-Z]{0,4}[\s-]?\d[\d\s.\/-]{2,}\d(?:\s?[A-Z]{1,3}(?![\p{L}]))?)/gdu;
  for (const m of t.matchAll(REG)) { const n = digits(m[2]); if (n.length >= (/^HR[AB]|^Amtsgericht|^Registergericht/.test(m[1]) ? 3 : 6) && !/^(19|20)\d\d$/.test(n)) add('company-number', m.index, m[0], n, /IBAN/.test(m[1]) ? 'a bank account (IBAN)' : /VAT|TVA|MwSt|IVA|BTW|Moms|MVA|USt|Umsatz|UID/i.test(m[1]) ? 'a VAT number' : /Steuer|St\.?-?Nr|Tax|TIN|EIN|NIF|NIPC|CIF/i.test(m[1]) ? 'a tax number' : 'a company register number'); }
  const VAT = /(?<![\p{L}\d])(?:ATU\d{8}|BE0\d{9}|DE\d{9}|DK\d{8}|FI\d{8}|FR[0-9A-HJ-NP-Z]{2}\d{9}|GB\d{9}(?:\d{3})?|IE\d{7}[A-W][A-IW]?|IT\d{11}|NL\d{9}B\d{2}|PT\d{9}|SE\d{10}01|ES[A-Z\d]\d{7}[A-Z\d]|LU\d{8}|PL\d{10}|CHE-?\d{3}\.\d{3}\.\d{3}(?:\s?(?:MWST|TVA|IVA))?|NO\d{9}MVA)(?![\p{L}\d])/gu;
  for (const m of t.matchAll(VAT)) add('company-number', m.index, m[0], digits(m[0]), 'a VAT number');

  // map coordinates: a decimal pair, degrees with minutes or two places, a lat/lng label
  for (const m of t.matchAll(/(?<![\d.,\w€$£])([-+−]?\d{1,2}\.\d{4,})°?\s*[NS]?\s*,\s*([-+−]?\d{1,3}\.\d{4,})°?\s*[EWO]?(?!\d|\.\d)/g)) if (ll(m[1], m[2])) add('coordinates', m.index, m[0], norm(m[1].slice(0, 6) + m[2].slice(0, 6)), 'map coordinates');
  for (const m of t.matchAll(/(?<![\d.])(\d{1,2}(?:[.,](\d+))?)\s*°\s*(?:(\d{1,2}(?:[.,]\d+)?)\s*['′’]\s*(?:\d{1,2}(?:[.,]\d+)?\s*(?:["″”]|'')\s*)?)?([NS])[\s,;\/]*(\d{1,3}(?:[.,](\d+))?)\s*°\s*(?:(\d{1,2}(?:[.,]\d+)?)\s*['′’]\s*(?:\d{1,2}(?:[.,]\d+)?\s*(?:["″”]|'')\s*)?)?([EWO])(?![\p{L}])/gu)) {
    if ((m[3] && m[7]) || ((m[2] || '').length >= 2 && (m[6] || '').length >= 2)) add('coordinates', m.index, m[0], norm(m[0]), 'map coordinates');
  }
  for (const m of t.matchAll(/\b(?:lat(?:itude)?|lng|lon(?:gitude)?)\s*[:=]?\s*[-+]?\d{1,3}\.\d{3,}/gi)) add('coordinates', m.index, m[0], norm(m[0]), 'map coordinates');

  // phone numbers: international, a US number, a national one with its trunk 0, any after a label
  const before = (at, n = 24) => t.slice(Math.max(0, at - n), at);
  // a label before the number: a word (any case), or a capital letter with its colon or stop (T: P. M: F:), never a
  // lone letter (the sizes S 34 36 M 38 40 are no phone)
  const labelled = (at) => o.tel || /(?:^|[^\p{L}])(?:tel|tlf|tlfn|phone|telephone|call(?:\s+us)?(?:\s+on|\s+at)?|ring(?:\s+us)?(?:\s+on)?|fon|telefon|telefoon|téléphone|tél|tel[eé]fono|telefone|sími|simi|puh|puhelin|mob|mobile|mobil|cell|handy|whatsapp|fax|hotline)\.?\s*[:.]?\s*$/iu.test(before(at)) || /(?:^|[\s(|·•])[TPMF]\s?[:.]\s*$/.test(before(at));
  // a Nordic label: 5xx xxxx after it is a real Icelandic line, not the US 555-01xx
  const nordic = (at) => /(?:^|[^\p{L}])(?:sími|simi|símanúmer|puh|puhelin|tlf|tlfn)\.?\s*[:.]?\s*$/iu.test(before(at));
  const notNumber = (m) => CUR.test(before(m.index, 6)) || UNIT.test(t.slice(m.index + m[0].length)) || (!labelled(m.index) && /(?:ISBN|ISSN|EAN|GTIN|SKU|Art\.?|Nr\.?|No\.?|Order|Invoice|Ref\.?|ID|Kunden|Rechnung|#)\s*[:.]?\s*$/i.test(before(m.index, 14)))
    || /^\d{1,2}[.\-\/]\d{1,2}[.\-\/]\d{2,4}$/.test(m[0].trim()) || /^\d{1,2}[.:]\d{2}(?:\s?[-–]\s?\d{1,2}[.:]\d{2})?$/.test(m[0].trim());
  const phone = (m, d, why) => { if (!notNumber(m) && dialable(d, m[0], nordic(m.index))) add('phone-number', m.index, m[0], d, why); };
  for (const m of t.matchAll(/(?<![\w+\d])(?:\+|00)\s?\(?[1-9]\d{0,2}\)?(?:[\s.\-\/]?\(?\d{1,5}\)?){2,6}(?!\d)/g)) { const d = digits(m[0]).replace(/^00/, ''); if (d.length >= 8 && (m[0].trim()[0] === '+' || d.length >= 10) && !/^\+\d{1,3}(?:[\s.]\d{3})+$/.test(m[0].trim())) phone(m, d, 'a phone number in international format'); } // (+12 000 000 downloads is a count)
  for (const m of t.matchAll(/(?<![\w\d])(?:\+?1[\s.\-])?(?:\([2-9]\d{2}\)\s?|[2-9]\d{2}[.\-])[2-9]\d{2}[.\-]\d{4}(?![\d\w])/g)) phone(m, digits(m[0]), 'a US phone number');
  for (const m of t.matchAll(/(?<![\w\d.,+\/-])(?:\(0\d{1,4}\)\s?|0\d{1,4}(?:\s?\/\s?|[\s.\-]))\d{2,8}(?:[\s.\-]\d{2,8}){0,3}(?![\d\w]|[.,]\d)/g)) { const d = digits(m[0]); if (d.length >= 9 && d.length <= 12) phone(m, d, 'a phone number with its area code'); }
  for (const m of t.matchAll(/(?<![\w\d.,+\/-])\(?\d{2,4}\)?(?:[\s.\-]?\d{2,4}){1,4}(?![\d\w]|[.,]\d)/g)) { const d = digits(m[0]); if (d.length >= 7 && d.length <= 13 && labelled(m.index)) phone(m, d, 'a phone number after its label'); }

  // a street with its house number: the number after the name (Germanic, Nordic, Dutch, Romance) or before it
  // (English, French); never a year, a unit or a range of minutes after it
  const NUM = String.raw`(?:Nr\.?\s*|No\.?\s*|nr\.?\s*|n\.?\s?º\s?|nº\s?|n°\s?)?(\d{1,4}(?:[a-zA-Z](?![\p{L}]))?(?:\s?[-–\/]\s?\d{1,4}[a-zA-Z]?)?)`; // (the house letter sits on the number, 58a: "5 m" stays a unit)
  const GUARD = String.raw`(?![\d]|[.,:]\d|\s?(?:%|‰|°|[€$£]|kr\.?|km|mi|min|kg|cm|mm|ml|m|h|g|t|l|s|x|Uhr|pm|am|Jahre|years|Minuten|minutes)(?![\p{L}]))`;
  const FOLLOW = String.raw`(?=\s*$|\s*[,.;:)\]\n]|\s+(?:\d|\p{Lu}))`;
  const SUF = 'straße|strasse|str\\.|gasse|allee|weg|damm|ufer|platz|steig|chaussee|pfad|zeile|gürtel|kai|stieg|graben|straat|laan|gracht|kade|plein|singel|dijk|steeg|gatan|gata|gaten|gade|vej|vegen|veien|vei|vägen|väg|gränd|torget|torg|plads|plass|backen|stigen|katu|kuja|tie|stræti|stígur|vegur|braut';
  const SHORT = { weg: 4, kai: 4, tie: 5, vei: 4, vej: 4, torg: 4, laan: 4, kade: 4, dijk: 4, väg: 4, gata: 4, gade: 4, katu: 4, kuja: 4 };
  const NOTSTREET = /^(park|sitz|stell|arbeits|spiel|liege|start|zelt|camping|steh|abstell|rast|steck|bau|bahn|flug|heim|rück|aus|um|wander|rund|lehr|rad|fuß|fuss|schul|lebens|hin|weiter|sieger)$/i;
  const STOPLEAD = /^(auf|der|die|das|den|dem|ein|eine|einen|unser|unsere|mein|meine|dein|ihr|ihre|kein|erster|zweiter|letzter|the|a|an|our|your|on|in|im|am|at|to|zum|zur|vom|von|bis|ab)$/i;
  const streetNo = (m, name, no, why) => { if (yearish(digits(no)) && digits(no) === no.trim()) return; add('street-number', m.index, m[0], norm(name) + norm(no), why); };
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}\d])((?:\p{Lu}[\p{Ll}\p{M}ß]*-)*)(\p{Lu}[\p{Ll}\p{M}ß]*?)(${SUF})\s+${NUM}${GUARD}`, 'gu'))) {
    if (m[2].length < (SHORT[m[3]] || 3) || NOTSTREET.test(m[2])) continue;
    streetNo(m, m[1] + m[2] + m[3], m[4], 'a street with its house number');
  }
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}\d])((?:\p{Lu}[\p{L}\p{M}]*[-\s]){1,3})(Straße|Strasse|Str\.|Allee|Weg|Platz|Gasse|Damm|Ufer|Chaussee|Steig|Straat|Laan|Gracht|Kade|Plein|Singel)\s+${NUM}${GUARD}`, 'gu'))) {
    if (m[1].trim().split(/[-\s]+/).some((w) => STOPLEAD.test(w))) continue;
    streetNo(m, m[1] + m[2], m[3], 'a street with its house number');
  }
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}\d])((?:\p{Lu}[\p{L}\p{M}]*\s){1,3})(gate|gata|gaten|gatan|vei|veien|vej|gade|plass|plads|allé|vegur|stræti|vägen|väg)\s+${NUM}${GUARD}`, 'gu'))) streetNo(m, m[1] + m[2], m[3], 'a street with its house number');
  // a Romance street's number ends the line or stands before a postcode ("Via Stripe 3D Secure" is no Via Roma 10)
  const ENDS = String.raw`(?=\s*$|\s*[,.;:)\]\n]|\s+\d{4,5}(?!\d))`;
  const PART = String.raw`(?:(?:d[aeo]s?|del|de|dei|della|delle|degli|di|do|la|las|los|el|l['’]|y|e)\s+)?`;
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}])(Rua|Avenida|Av\.|Travessa|Largo|Praça|Calçada|Estrada|Alameda|Calle|Carrer|Avinguda|Paseo|Passeig|Plaza|Plaça|Ronda|Via|Viale|Piazza|Piazzale|Corso|Vicolo|Strada|Rue|Boulevard|Avenue)\s+(${PART}\p{Lu}[\p{L}\p{M}'’.-]*(?:\s+${PART}\p{Lu}[\p{L}\p{M}'’.-]*){0,3}),?\s+${NUM}${GUARD}${ENDS}`, 'gu'))) streetNo(m, m[1] + m[2], m[3], 'a street with its house number');
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}\d#.,\/-])(\d{1,4}(?:\s?(?:bis|ter|[a-dA-D]))?),?\s+(?:(?:rue|avenue|av\.|boulevard|bd|place|quai|allée|impasse|chemin|cours|passage|route|square)\s+(?:(?:de\s+la|de\s+l['’]|du|des|de|d['’]|la|le|les)\s*)?|(?:Rue|Avenue|Av\.|Boulevard|Bd|Place|Quai|Allée|Impasse|Chemin|Cours|Passage|Route|Square)\s+(?:de\s+la|de\s+l['’]|du|des|de|d['’])\s*|(?:Rue|Quai|Allée|Impasse)\s+)\p{Lu}[\p{L}\p{M}'’-]*`, 'gu'))) {
    if (UNIT.test(t.slice(m.index + m[1].length)) || CUR.test(before(m.index, 6))) continue;
    streetNo(m, m[0].slice(m[1].length), m[1], 'a street with its house number');
  }
  const MID = /^(day|days|hour|hours|minute|minutes|min|week|weeks|month|months|year|years|step|steps|second|seconds|wheel|star|stars|time|times|point|points|people|seat|seats|room|rooms|guest|guests|team|teams|user|users|bed|beds|floor|floors|course|courses|mile|miles|pack|piece|pieces|part|parts|phase|stage|level|lap|ways|simple|easy|quick|fast|more|new|best|top|key|great|good|small|big|one|two|three|of|and|or|the)$/i;
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}\d#.,\/-])(\d{1,5}[A-Za-z]?(?:[-–]\d{1,5})?),?\s+((?:\p{Lu}[\p{L}\p{M}'’.-]*\s+){1,3})(Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|Lane|Ln\.?|Drive|Dr\.?|Boulevard|Blvd\.?|Place|Pl\.?|Square|Sq\.?|Terrace|Crescent|Close|Court|Ct\.?|Way|Parade|Mews|Row|Gardens|Grove|Wharf|Quay|Highway|Hwy\.?|Parkway|Pkwy\.?|Circle|Trail|Plaza|Embankment|Hill)(?![\p{L}])${FOLLOW}`, 'gu'))) {
    if (m[2].trim().split(/\s+/).some((w) => MID.test(w.replace(/[.'’-]/g, ''))) || CUR.test(before(m.index, 6))) continue;
    streetNo(m, m[2] + m[3], m[1], 'a street with its house number');
  }
  const hasStreet = out.some((x) => x.check === 'street-number');
  // a street named without its number in the same block ("Weserstraße" on the line above "12045 Berlin")
  const bareStreet = new RegExp(String.raw`(?<![\p{L}\d])(?:\p{Lu}[\p{Ll}\p{M}ß-]{2,}(?:${SUF})|\p{Lu}[\p{L}\p{M}]+[-\s](?:Straße|Strasse|Str\.|Allee|Weg|Platz|Gasse|Damm|Ufer|Chaussee|gate|gata|vei|vej|gade|Straat|Laan|Gracht|Kade|Plein|Street|Road|Lane|Avenue|Drive|Square|Terrace|Crescent)|(?:Rua|Avenida|Calle|Carrer|Via|Viale|Piazza|Corso|Rue|Boulevard|Avenue)\s+(?:(?:d[aeo]s?|de|del|della|la|du)\s+)?\p{Lu}[\p{L}\p{M}]+)(?![\p{L}])`, 'u').test(t);

  // postcodes: the formats with letters or a dash stand on their own; a plain number beside a town counts when the
  // block holds a street (with or without its number) or the part is named for an address, or when the line holds
  // only the code and the town inside a part named contact, visit or location (a stat line "2500 Integrations" or
  // "Join 4000 Founders" is none of these)
  const TOWN = String.raw`(\p{Lu}[\p{Ll}\p{M}'’]+(?:(?:[-\s](?:am|an|im|in|der|den|die|bei|ob|sur|sous|lès|les|de|la|le|aan|op|upon|on)){0,2}[-\s]\p{Lu}[\p{Ll}\p{M}'’]+){0,2}(?:\s(?:[A-ZÆØÅ])(?![\p{L}]))?|\p{Lu}{4,}(?:[-\s]\p{Lu}{2,}){0,2})`;
  const STOPWORD = new Set(('users customers clients people persons guests rooms beds seats tables members teams companies brands partners reviews ratings stars points steps downloads installs developers engineers students visitors readers subscribers followers fans orders items products pieces units models series edition editions collection version release update pro plus max mini ultra lite air watts watt lumens lux volts amps calories kcal words pages lines commits repos repositories servers nodes requests events transactions invoices records rows files hours days weeks months years minutes seconds miles meters metres kilometres kilometers feet euro euros dollars dollar pounds kronor kroner krónur francs uhr mal times shots photos images frames fps rpm gb mb tb hz mhz ghz mah iso open opens closed nights night liters litres bags cups beans kunden gäste zimmer plätze mitglieder nutzer besucher stück sterne punkte jahre tage stunden minuten kilometer meter nächte liter gäster rum gjester rom personer år dagar dager dage gestir herbergi ár nætur monday tuesday wednesday thursday friday saturday sunday mon tue tues wed thu thur thurs fri sat sun montag dienstag mittwoch donnerstag freitag samstag sonntag mo di mi do fr sa so january february march april may june july august september october november december jan feb mar apr jun jul aug sep sept oct nov dec januar februar märz mai juni juli oktober dezember km mm cm kg ft sq m2 cad bc ad bce ce utc gmt cet cest edt est pst integrations integration restaurants cafes cafés bars roasters founders makers creators employees staff mitarbeiter mitarbeitende countries cities stores shops outlets locations venues apps tools plugins templates businesses farms farmers growers producers suppliers bakers baristas cups bottles bags kilos tonnes tons lbs coffees beers wines dishes recipes meals bookings reservations tickets stays hosts homes houses flats apartments projects länder städte filialen standorte läden betriebe tassen flaschen kaffees lots batches origins').split(' '));
  const townOk = (w) => w && !w.split(/[-\s]+/).some((x) => STOPWORD.has(x.toLowerCase()));
  // the line that holds the match (split at a line break and at , ; | · • – — and brackets) holds nothing else but an
  // address label or a country ("12045 Berlin Germany"; "Our 3200 Roasters" holds more)
  const alone = (at, len) => {
    let a = at, b = at + len;
    while (a > 0 && !/[\n,;|·•–—()]/.test(t[a - 1])) a--;
    while (b < t.length && !/[\n,;|·•–—()]/.test(t[b])) b++;
    const rest = (t.slice(a, at) + ' ' + t.slice(at + len, b)).trim();
    return !rest || /^(?:address|adresse|anschrift|adres|osoite|heimilisfang|indirizzo|morada|dirección)\s*:?$/i.test(rest)
      || /^(?:Germany|Deutschland|Austria|Österreich|Switzerland|Schweiz|Suisse|Svizzera|Iceland|Ísland|Norway|Norge|Sweden|Sverige|Denmark|Danmark|Finland|Suomi|Netherlands|Nederland|Belgium|België|Belgique|France|Italy|Italia|Spain|España|Portugal|Luxembourg|DE|AT|CH|IS|NO|SE|DK|FI|NL|BE|FR|IT|ES|PT|LU)$/u.test(rest);
  };
  const PRE = /(?:#|No\.?|Nr\.?|Art\.?|ISO|EN|DIN|IP|IEC|Model|Typ|Type|Serie|Series|Room|Zimmer|Suite|Gate|Bus|Route|Linie|Line|Flight|Pier|Studio|Platform|Gleis|since|seit|est\.?|founded|gegründet|©|\(c\)|Copyright)\s*$/i;
  const LB = String.raw`(?<![\p{L}\d.,:\/+\-–—#])`; // (after a dash it ends a range: ca. 1386–1347 BCE)
  const post = (m, at, code, town, why) => add('postcode', at, m[0].slice(at - m.index), digits(code) + (town ? norm(town.split(/[-\s]/)[0]) : code.replace(/\d|\s/g, '').toLowerCase()), why);
  // a country prefix (D-10115 Berlin, CH-8001): a single letter needs its town
  for (const m of t.matchAll(new RegExp(String.raw`(?<![\p{L}\d-])(CH|DK|SE|FI|FIN|NL|IS|NO|PT|ES|IT|D|A|F|B|L|I|S|N|P|E)-\s?(\d{4,5}|\d{3}\s\d{2})(?![\d])(?:[ \t\u00a0]+${TOWN})?`, 'gu'))) if (m[1].length > 1 || (m[3] && townOk(m[3]))) post(m, m.index, m[2], m[3], 'a postcode with its country prefix');
  // UK and US: their own shapes
  for (const m of t.matchAll(/(?<![A-Za-z\d])(?:[A-PR-UWYZ][A-HK-Y]?\d[A-Z\d]?|GIR) \d[ABD-HJLNP-UW-Z]{2}(?![A-Za-z\d])/g)) add('postcode', m.index, m[0], norm(m[0]), 'a UK postcode');
  for (const m of t.matchAll(/(?<![A-Za-z])(?:AL|AK|AZ|AR|CA|CO|CT|DE|DC|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY)\s+\d{5}(?:-\d{4})?(?!\d)/g)) add('postcode', m.index, m[0], norm(m[0]), 'a US state and ZIP code');
  // in a mock (an invoice, a dashboard) or a stat and spec row (2400 Lumen, 4000 Bookings, 2026-041 Draft) a bare number
  // needs an address beside it, and a round figure (4000, 12000) is a count before it is a postcode
  const ctx = o.addr || hasStreet || bareStreet, soft = !!(o.mock || o.stat), round = (code) => /00$/.test(code);
  // PT 1100-148 Lisboa, SE 111 22 Stockholm, NL 1015 CJ Amsterdam
  for (const m of t.matchAll(new RegExp(String.raw`${LB}(\d{4}-\d{3})(?!\d)(?:[ \t\u00a0]+${TOWN})?`, 'gu'))) {
    if (yearish(m[1].slice(0, 4)) && !(o.addr || hasStreet)) continue; // 2026-041: a year and a serial, an invoice or a ticket
    if (PRE.test(before(m.index, 12)) || /(?:invoice|rechnung|order|ticket|ref|nr|no|id|#)\.?\s*[:#]?\s*$/i.test(before(m.index, 14))) continue;
    if (ctx || (!soft && m[2] && townOk(m[2]) && (o.near || alone(m.index, m[0].length)))) post(m, m.index, m[1], m[2], 'a Portuguese postcode');
  }
  for (const m of t.matchAll(new RegExp(String.raw`${LB}([1-9]\d{2}\s\d{2})(?!\d)[ \t\u00a0]+${TOWN}`, 'gu'))) if (townOk(m[2]) && (!soft || ctx) && !PRE.test(before(m.index, 12))) post(m, m.index, m[1], m[2], 'a Swedish postcode with its town');
  for (const m of t.matchAll(new RegExp(String.raw`${LB}([1-9]\d{3}\s?(?!SA|SD|SS|MB|GB|TB|KB|HD|UK|US|EU|AD|BC|AM|PM|KM|CM|MM|KG|HP|PS|KW|MW|GW|XL|ML|OK|CE|NM|FT|DB)[A-Z]{2})(?![\p{L}\d])(?:[ \t\u00a0]+${TOWN})?`, 'gu'))) if (((m[2] && townOk(m[2]) && !soft) || ctx) && !yearish(m[1].slice(0, 4)) && !PRE.test(before(m.index, 12))) post(m, m.index, m[1], m[2], 'a Dutch postcode');
  // 5 digits (DE, FR, FI, IT, ES), 4 digits (AT, CH, DK, NO, BE, LU), 3 digits (IS) beside a town
  for (const [len, why] of [[5, 'a postcode with its town'], [4, 'a postcode with its town'], [3, 'an Icelandic postcode with its town']]) {
    for (const m of t.matchAll(new RegExp(String.raw`${LB}(\d{${len}})[ \t\u00a0]+${TOWN}`, 'gu'))) {
      const code = m[1], town = m[2];
      if (!townOk(town) || PRE.test(before(m.index, 12)) || CUR.test(before(m.index, 6)) || /^\s?[+%]/.test(t.slice(m.index + code.length))) continue;
      const solo = alone(m.index, m[0].length);
      if (len === 4 && yearish(code) && !(o.addr || hasStreet)) continue;
      if (len === 3 && !(o.addr || hasStreet || (solo && !soft && /[ðþæøåöáéíóúýÐÞÆØÅÖÁÉÍÓÚÝ]|(?:fjörður|vík|bær|ós|höfn|staðir|nes|eyri|ey|dalur|holt|hólmur|fell)$/.test(town)))) continue;
      if (len !== 3 && !(ctx || (solo && o.near && !soft))) continue;
      post(m, m.index, code, town, why);
    }
  }
  return out;
}

// ---------------------------------------------------------------- the in-page probe: every string the page holds
// returns one entry per match, in page order: { check, key, what, why, sel, where, doc }. Hidden words are read too (a
// closed <details>, a tab panel or a slide not showing: a visitor opens it); only what shows gets a box (doc) to crop.
// Web components' open shadow roots and same-origin frames are read like the page
function probe(scan) {
  // the parent, across a shadow root's edge to its host
  const up = (e) => e.parentElement || (e.parentNode && e.parentNode.host) || null;
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && !/^(BODY|HTML)$/.test(e.tagName) && parts.length < 4; e = up(e)) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const css = new Map(), seenEl = new Map(), pin = new Map(), rows = new Map();
  const cs = (e) => { if (!css.has(e)) css.set(e, (e.ownerDocument.defaultView || window).getComputedStyle(e)); return css.get(e); };
  const shown = (e) => { if (!seenEl.has(e)) seenEl.set(e, e.checkVisibility ? e.checkVisibility({ visibilityProperty: true }) : e.getClientRects().length > 0); return seenEl.get(e); };
  // a fixed or sticky bar (a top bar with the phone, a hide-on-scroll header) is boxed where the first screen shows it,
  // not where the walk left the page
  const pinned = (e) => { if (!e || e.nodeType !== 1 || e === document.documentElement) return false; if (!pin.has(e)) { const p = cs(e).position; pin.set(e, p === 'fixed' || p === 'sticky' || pinned(up(e))); } return pin.get(e); };
  const D = (r, e) => (r && r.width >= 1 && r.height >= 1 ? { left: Math.round(r.left), top: Math.round(r.top + (e && pinned(e) ? 0 : scrollY)), width: Math.round(r.width), height: Math.round(r.height) } : null);
  // a row of short items side by side (a flex row or a one-line grid of words: <span>Weserstraße</span><span>58</span>)
  // reads as one line, its items joined by an en space; a column, or items holding blocks or pictures, stay apart.
  // (a code and a town in two items are not read as a postcode: that is how a stat row sets "2500" beside "Regulars")
  const leaf = (c) => c.textContent.length <= 120 && !c.querySelector('img, svg, canvas, video, picture, iframe') && [...c.querySelectorAll('*')].every((d) => { const x = cs(d).display; return x.startsWith('inline') || x === 'contents' || x === 'none'; });
  const row = (p) => {
    if (!p || p.nodeType !== 1) return false;
    if (!rows.has(p)) {
      const kids = [...p.children];
      let ok = /^(inline-)?(flex|grid)$/.test(cs(p).display) && kids.length >= 2 && kids.length <= 12 && kids.every(leaf);
      if (ok) { const rs = kids.map((k) => k.getBoundingClientRect()).filter((r) => r.height > 0); ok = !rs.length || Math.max(...rs.map((r) => r.top)) < Math.min(...rs.map((r) => r.bottom)); }
      rows.set(p, ok);
    }
    return rows.get(p);
  };
  const inline = (e) => { const p = e.parentElement; if (p && row(p)) return true; const d = cs(e).display; if (!d.startsWith('inline') && d !== 'contents') return false; return !(p && /flex|grid/.test(cs(p).display)); };
  const ADDR = /address|adress|adresse|postal|postcode|zip|plz|anschrift/i, NEAR = /contact|kontakt|visit|location|standort|impressum|imprint|find-?us|getting-?here/i;
  const named = (e, re, n) => { for (let x = e, i = 0; x && x.tagName !== 'BODY' && i < n; x = x.parentElement, i++) if (re.test(((typeof x.className === 'string' ? x.className : x.getAttribute('class')) || '') + ' ' + (x.id || '') + ' ' + (x.getAttribute('itemprop') || ''))) return true; return false; };
  // (a phone context is a tel: link or an itemprop telephone only: a class named phone is as often a device mock)
  // a stat, spec or figure row holds counts (4000 Bookings, 2400 Lumen), never an address on its own
  const STAT = /(?:^|[\s_-])(?:stats?|statistics?|specs?|specifications?|metrics?|kpis?|figures?|numbers?|counters?|counts?|facts?|tally|data-?row)(?:[\s_-]|$)/i;
  const ctxOf = (e) => ({ addr: !!e.closest('address, [itemtype*="PostalAddress" i]') || named(e, ADDR, 4), near: named(e, NEAR, 6), tel: !!e.closest('a[href^="tel:" i], [itemprop~="telephone" i]'), mock: !!e.closest('svg, [data-ui], .ui, [data-ui-loop], [data-m-loop], [data-diagram], [data-big-scene], [data-scene], [class*="mock" i]'), stat: named(e, STAT, 4) });
  const where = (e) => (e.closest('svg') ? 'on a drawn picture' : e.closest('[data-ui], .ui') ? 'in a product mock' : '');
  const out = [];
  const push = (hits, el, extra, boxOf) => { for (const h of hits) { if (out.length >= 300) return; out.push({ check: h.check, key: h.key, what: h.what.replace(/\s+/g, ' ').slice(0, 80), why: h.why, sel: el ? sel(el) : extra.sel, where: [el ? where(el) : '', extra.where || ''].filter(Boolean).join(', '), doc: boxOf ? boxOf(h) : null }); } };

  // the page's words, block by block: inline text joins up, a <br> or another block between two runs breaks the line
  const blocks = new Map(), roots = [[document, null]]; let last = null;
  const ownerOf = (p) => { if (p.closest('svg')) return [p.closest('text') || p, null]; let e = p, item = null; while (e.parentElement && e.tagName !== 'BODY' && inline(e)) { if (row(e.parentElement)) item = e; e = e.parentElement; } return [e, item]; };
  const SKIP = /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TEXTAREA|SELECT|IFRAME|OBJECT|title|desc)$/;
  const walkText = (root, frame) => {
    const tw = (root.ownerDocument || root).createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.nodeType === 1 ? (SKIP.test(n.tagName) ? 2 : 1) : (n.nodeValue.trim() ? 1 : 3)) });
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      if (n.nodeType === 1) {
        if (n.shadowRoot) { roots.push([n.shadowRoot, frame]); walkText(n.shadowRoot, frame); }
        if (n.tagName === 'BR' && n.parentElement) { const [o] = ownerOf(n.parentElement); const b = blocks.get(o); if (b) { b.text += '\n'; b.pieces.push({ node: null, start: b.text.length - 1 }); } }
        continue;
      }
      const p = n.parentElement; if (!p) continue;
      const [o, item] = ownerOf(p);
      let b = blocks.get(o); if (!b) blocks.set(o, (b = { text: '', pieces: [], frame, item: null }));
      if (last && last !== o && b.text && !b.text.endsWith('\n')) { b.text += '\n'; b.pieces.push({ node: null, start: b.text.length - 1 }); }
      else if (item && b.item && item !== b.item && b.text && !/\s$/.test(b.text)) { b.text += ' '; b.pieces.push({ node: null, start: b.text.length - 1 }); }
      b.item = item;
      b.pieces.push({ node: n, start: b.text.length, shown: shown(p) }); b.text += n.nodeValue.replace(/\s/g, ' '); last = o;
    }
  };
  walkText(document.body, null);
  // same-origin frames (a cross-origin one gives null and is read by its src only)
  for (const [r] of roots.slice()) for (const f of r.querySelectorAll('iframe')) { let d = null; try { d = f.contentDocument; } catch {} if (d && d.body) { roots.push([d, f]); last = null; walkText(d.body, f); } }
  for (const [o, b] of blocks) {
    if (!/\d/.test(b.text)) continue;
    const hits = scan(b.text, ctxOf(o));
    push(hits, b.frame || o, b.frame ? { where: 'in its frame' } : {}, (h) => {
      if (b.frame) return shown(b.frame) ? D(b.frame.getBoundingClientRect(), b.frame) : null;
      // the box of the matched words themselves (a Range over the text nodes they sit in), else the block's; none
      // when the words are hidden
      const at = (i) => { let p = null; for (const x of b.pieces) { if (x.start > i) break; if (x.node) p = x; } return p; };
      const a = at(h.at), z = at(h.at + h.len - 1);
      if (!a || !a.shown || !shown(o)) return null;
      if (z) { try { const rg = document.createRange(); rg.setStart(a.node, Math.min(a.node.length, Math.max(0, h.at - a.start))); rg.setEnd(z.node, Math.min(z.node.length, h.at + h.len - z.start)); const r = D(rg.getBoundingClientRect(), o); if (r) return r; } catch {} }
      return D(o.getBoundingClientRect(), o);
    });
  }
  const boxOf = (e, frame) => () => (frame ? (shown(frame) ? D(frame.getBoundingClientRect(), frame) : null) : shown(e) ? D(e.getBoundingClientRect(), e) : null);
  for (const [r, frame] of roots) {
    // what the page says in attributes, shown or not: alt, aria-label, title, placeholder, and the text a copy
    // button puts on the clipboard
    for (const e of r.querySelectorAll('[alt], [aria-label], [title], [placeholder], [data-copy], [data-clipboard-text]')) {
      if (/^(HTML|HEAD|TITLE|LINK|META|SCRIPT|STYLE)$/.test(e.tagName)) continue;
      for (const at of ['alt', 'aria-label', 'title', 'placeholder', 'data-copy', 'data-clipboard-text']) { const v = e.getAttribute(at); if (v && /\d/.test(v)) push(scan(v, ctxOf(e)), frame || e, { where: /^data-/.test(at) ? 'in the text its copy button gives' : `in its ${at}` }, boxOf(e, frame)); }
    }
    // links and frames, shown or not (a hidden tel: link is still on the page)
    for (const e of r.querySelectorAll('a[href], area[href], iframe[src]')) {
      const h = e.getAttribute('href') || e.getAttribute('src') || '';
      if (!/^(tel|sms|callto|facetime|geo|mailto):|wa\.me|whatsapp|[?&#](q|query|daddr|saddr|destination|address|ll|text|subject|body|mlat|map)=|@-?\d{1,2}\.\d|!3d|!2d|maps|openstreetmap|osm\.org/i.test(h)) continue;
      push(scan(h, { href: true }), frame || e, { where: e.tagName === 'IFRAME' ? 'in its frame' : frame ? 'in its frame' : '' }, boxOf(e, frame));
    }
    // structured data: JSON-LD blocks and microdata with a content attribute, judged by their keys
    const walk = (v, k, hits) => { if (Array.isArray(v)) v.forEach((x) => walk(x, k, hits)); else if (v && typeof v === 'object') for (const [kk, vv] of Object.entries(v)) { if (!kk.startsWith('@')) walk(vv, kk, hits); } else if ((typeof v === 'string' || typeof v === 'number') && k) hits.push(...scan(String(v), { field: k })); };
    for (const s of r.querySelectorAll('script[type="application/ld+json" i]')) { let j; try { j = JSON.parse(s.textContent); } catch { continue; } const hits = []; walk(j, '', hits); push(hits, frame, { sel: 'script[type="application/ld+json"]', where: 'in the JSON-LD' }); }
    for (const e of r.querySelectorAll('[itemprop][content]')) { const k = e.getAttribute('itemprop'); push(scan(e.getAttribute('content'), { field: k }), frame || e, { where: 'in its microdata' }, boxOf(e, frame)); }
  }
  // the page's head: its title and the descriptions a search result or a shared link prints (meta description, og:,
  // twitter:); read with no context, so a street with its number makes the postcode beside it count
  { const hd = [];
    if (document.title && /\d/.test(document.title)) hd.push(['<title>', document.title]);
    for (const m of document.querySelectorAll('meta[content]')) { const k = (m.getAttribute('name') || m.getAttribute('property') || m.getAttribute('itemprop') || '').toLowerCase(); if (/^(description|og:|twitter:|dc\.|geo\.|place:|business:|contact)/.test(k) && /\d/.test(m.getAttribute('content'))) hd.push([`<meta ${k}>`, m.getAttribute('content')]); }
    for (const [k, v] of hd.slice(0, 40)) push(scan(v, /^<meta (geo|place|business:contact)/.test(k) ? { addr: true } : {}), null, { sel: 'head', where: k }); }
  return out;
}

// ---------------------------------------------------------------- the check
async function run(ctx) {
  if (ctx.first) told = new Map();
  for (const [k, v] of told) if (v.width === ctx.width) told.delete(k); // (this width runs again: what it told is told again)
  const list = (await ctx.safe('address', () => ctx.tab.eval(`(${probe.toString()})(${scan.toString()})`, 60000))) || [];
  // what the brief gives passes: --address-allow "Weserstraße 58|+354 555 0142" (matched without spaces or marks)
  const flat = (s) => String(s).toLowerCase().normalize('NFC').replace(/[\s.,'’\-–\/()+:]/g, '');
  const allow = String(ctx.flags['address-allow'] || '').split('|').map(flat).filter((x) => x.length >= 3);
  const given = (x) => allow.some((a) => { const w = flat(x.what), k = flat(x.key.split(':').slice(1).join(':')); const d = x.what.replace(/\D/g, ''); return (w && a.includes(w)) || (k.length >= 3 && a.includes(k)) || (x.check === 'phone-number' && d.length >= 7 && a.replace(/\D/g, '').endsWith(d.slice(-7))); });
  // one finding per contact (the same address printed in the footer and on the map is told once, the others named),
  // and one per element (a second number in the same block is named in the first one's finding). A contact told at
  // another width is told here only when it was hidden there and shows here (then with its crop)
  const groups = new Map();
  for (const x of list) {
    if (given(x)) continue;
    if (!groups.has(x.key)) groups.set(x.key, []);
    groups.get(x.key).push(x);
  }
  const byEl = new Map();
  for (const [key, g0] of groups) {
    const g = [...g0.filter((y) => y.doc), ...g0.filter((y) => !y.doc)]; // (the first place it shows leads)
    const t = told.get(key);
    if (t && (t.shown || !g[0].doc)) continue;
    const k = g[0].check + '|' + g[0].sel;
    if (!byEl.has(k)) byEl.set(k, { key, first: g, before: t, also: [] }); else byEl.get(k).also.push({ key, x: g[0] });
  }
  const clamp = (r) => { const left = Math.max(0, Math.min(ctx.vw - 4, r.left)), right = Math.max(left + 4, Math.min(ctx.vw, r.left + r.width)); return { left, top: Math.max(0, r.top), width: right - left, height: Math.max(2, Math.min(ctx.vh - Math.max(0, r.top), r.height)) }; };
  const SAID = {
    'street-number': 'a real door, which the brief does not give',
    'postcode': 'with the street it points at one building, which the brief does not give',
    'coordinates': 'they point at one building on a map',
    'company-number': 'it names a real company, or says one is registered that is not',
    'phone-number': 'a visitor can dial it and reach a stranger',
  };
  const F = [], per = {};
  for (const { key, first: g, before, also } of byEl.values()) {
    const x = g[0];
    if ((per[x.check] = (per[x.check] || 0) + 1) > 8) continue; // (past 8 a check is not told here, so not marked told)
    const others = [...new Set(g.slice(1).map((y) => (y.sel === x.sel ? y.where || 'again here' : y.sel + (y.where ? ' ' + y.where : ''))))];
    const named = also.slice(0, 3);
    const f = { check: x.check, sev: 'FAIL', id: 0, sel: x.sel, text: x.what.slice(0, 40) };
    // the crop: the first place the page shows it (a hidden link, a closed part or the JSON-LD has none)
    if (x.doc) { const p = ctx.place(x.doc); if (p.stop != null && p.rects.length) Object.assign(f, { stop: p.stop, rects: p.rects.map(clamp) }); }
    const hidden = !x.doc && !/JSON-LD|microdata|<title>|<meta /.test(x.where) ? ' (not shown at this width: a closed part, a tab, a slide or a hidden link)' : '';
    f.msg = `${x.why}${x.where ? ' ' + x.where : ''}: "${x.what.slice(0, 40)}"; ${SAID[x.check]}${hidden}`
      + (before ? ` (told at ${before.width} where it did not show)` : '')
      + (named.length ? ` (and in the same element: ${named.map((y) => `"${y.x.what.slice(0, 32)}"`).join(', ')})` : '')
      + (others.length ? ` (and ${others.length} more like it: ${others.slice(0, 3).join(', ')}${others.length > 3 ? ', ...' : ''})` : '');
    // what became a finding is told: its contact, and the ones its message names
    for (const k of [key, ...named.map((y) => y.key)]) told.set(k, { width: ctx.width, shown: f.stop != null });
    F.push(f);
  }
  ctx.log(`${list.length} matches, ${F.length} findings`);
  return F;
}
  return { id, phase, checks, fixes, summary, flags, run };
})();

// ---------------------------------------------------------------- rhythm: kept as one block
const rhythmMod = (() => {
// rhythm.mjs: one section per screen and the same left and right edges all the way down (house rule), as the
// section-rhythm rules SR-1 to SR-8 read them (references/layout-v4.md and SKILL.md, house rules CK-15 to CK-33): every rule,
// threshold and exemption of the original rhythm check is kept, with the departures listed at the end of this comment.
//   screens    hero-screen (SR-1: the hero ends at the fold, 1px either way, its content between the nav and 24px above
//              the fold, nothing of the next section on the first screen, FAIL), section-height (SR-2: every other
//              section one screen or two, 2px, 3-8px WARN; tops on the screen grid; content above the bottom padding,
//              again with every answer and tab open; a place page 3 to 6 screens, FAIL), section-air (SR-3: 128-480px
//              between the content of two sections, 112-420 on a phone, 64-600 and 56-560 WARN; fill 55%, 40% WARN; no
//              divider rules, FAIL), one-section (SR-4: at every stride and section top another section peeks 8px at
//              most, 24px WARN, no whole heading of it; only sections in <main>, no bands, FAIL), one-heading (SR-5:
//              one h2 per section, none in the hero; two sections' headings whole on one screen at 3% of positions,
//              5% on a phone, FAIL); at 1440x900, 768x1024 and 390x844 (--rhythm-widths), --no-rhythm-expand
//   layout     container-edges (SR-6: one container, equal margins 64-120px, 16-24px on a phone, the page's own --gut up to 120px on a tablet under 1024px; the page shell;
//              nothing past its lines; text on its left line or one split line; no sideways scroll; wide pictures edge
//              to edge; a page with no viewport meta tag, FAIL), row-lines (SR-7: card rows on the container lines at
//              one height; no sideways scroller or cut carousel; no cut row item, FAIL), split-pair (SR-8: splits
//              top-aligned, text left, one right column line k 5, 6 or 7, 6 on a place page, edge to edge, FAIL)
//
// Phase 'pass': at each width it runs at (--rhythm-widths, default 1440,768,390: the rules are written for 1440x900 and
// 390x844; up to 640px the phone rule set, 700px and up the desktop one; 641-699px is not checked, since the host emulates
// a touch phone there and the desktop rules would judge it) it opens its own tab with the scrollbars hidden and
// scroll-behavior and scroll snapping off, waits for fonts, goes down the page once a screen at a time (lazy parts load),
// waits up to 3 s for pictures, returns to the top, lets running finite animations end (3 s at most: an addition,
// rhythm-check.mjs does not wait), waits for the fonts once more (the read is of the settled font), then measures from
// boxes and computed styles only: no pointer, wheel or focus events.
// Row and card status is decided at the widest desktop width and kept by DOM node on the phone. That needs the desktop
// width before the phone in the same run (1440 before 390, as the default runs them); a phone read with no desktop read
// before it decides the status at its own width and says so as a probe error.
// Then, when the page has something to open, the expansion pass: SR-2 read again at the top as the baseline, every details
// opened and every [aria-expanded=false] and [role=tab] in main clicked once (element.click(), links and submits held),
// SR-2's fit and grid read again, and every height a click changed against that baseline told (CK-06). Each finding is
// cropped from a screen the module shoots itself (red: the element; dashed blue: the line or box it is measured against).
// What is told: a test's offenders worst first (furthest outside the band), three a test with the others named; a check's
// 8 places a width go round its failing tests (FAIL tests first, one each, then a second each), and a test left out is
// named with its count. A part that moves as it is measured (a running finite animation, a [data-scene], a sticky held
// stage) is told as a WARN only where the test reads a position (SR-1 T2 and T4, SR-4's screens, SR-5 T2, SR-6 T2, T3, T4
// and T6, SR-7's rows and right line, SR-8); a section's height, its grid top, the page shell, sideways scroll and a
// place page's length stay FAIL. A finding carries rule (its SR test, as 'SR-2 T-fit'); its msg ends in the SR number.
// Not measured: a width that cannot be read (the page did not load, the read failed or ran out of time, a rule broke)
// gives one WARN a check it could not read, on body: 'not measured at <w>px: <why>', and calls ctx.notChecked(ids, why)
// when the host gives one (the hook the pass block adds: each id pushed onto report.notChecked with its why). A page
// with no viewport meta tag lays out 980px wide on a 390px phone: a FAIL on container-edges, the rest not measured. When
// when() matches no width of the run (--widths 1280,768), the host adds the not-checked entries itself.
// Under --quick: the first width of --rhythm-widths only, no animation wait, no expansion pass, one crop a check.
// CC_TIMING=1 logs the time of each phase (load, measure, crops, expansion).
//
// Flags: --rhythm-widths 1440,768,390 (the widths it runs at: 1440-like, 768-like or 390-like; 768 is a tablet held upright, 768x1024), --no-rhythm-expand (no expansion pass;
// --quick skips it too), --no-rhythm (skip the module).
// Departures from rhythm-check.mjs, deliberate (from the first runs): near-full-bleed boxes are skipped
// under 12px on a phone (40px on a desktop, as the original); the rows and columns of a drawn mock ([data-ui], .ui,
// [data-ui-loop], [data-m-loop], [data-diagram]) are no card rows or splits, and its words keep their own lines; two
// columns repeated in three or more sibling rows of one class are a table's rows, not splits; a text block on a card laid
// over a picture (a boxed, absolute ancestor) and a list item whose words follow its icon are not held to the left lines.
// Not checked (as in rhythm-check.mjs): SR-9 and SR-10's units; the --lang flags of CK-04; clip-path, mask and
// transforms in clip-aware boxes, and box-shadow in the SR-4 peek; an li ::marker (only an svg or img icon first);
// the SR-4 intro paragraph is the section's first p outside a row item or split column; stacked phone columns are no
// split, and the CK-30 600px closing-button exemption; SR-1's three-line h1, notice line and place positions; a flex
// or grid box half the container wide with 2+ items each 15% of it is read as a row (an approximation).

const id = 'rhythm';
const phase = 'pass';
const checks = [
  { id: 'hero-screen', sev: 'FAIL', what: 'SR-1: the hero ends at the fold (1px either way), its content between the nav and 24px above the fold, nothing below it on the first screen' },
  { id: 'section-height', sev: 'FAIL', what: 'SR-2: every other section one screen or two (2px; 3-8px WARN), tops on the screen grid, content above the bottom padding, also with every answer and tab open' },
  { id: 'section-air', sev: 'FAIL', what: 'SR-3: 128-480px between the content of two sections (112-420 on a phone; WARN 64-600, 56-560), content filling 55% (40% WARN), no divider rules' },
  { id: 'one-section', sev: 'FAIL', what: 'SR-4: a screen shows one section: another peeks 8px at most (24px WARN) and shows no whole heading; only sections in <main>, no bands' },
  { id: 'one-heading', sev: 'FAIL', what: "SR-5: one h2 per section, none in the hero; two sections' headings whole on one screen at 3% of scroll positions at most (5% on a phone)" },
  { id: 'container-edges', sev: 'FAIL', what: 'SR-6: one container, equal margins (64-120px, 16-24px on a phone), the page shell, nothing past its lines, one or two left lines, no sideways scroll, wide pictures edge to edge; a viewport meta tag' },
  { id: 'row-lines', sev: 'FAIL', what: 'SR-7: card rows on the container lines at one height, no sideways scroller or cut carousel, no cut row item, nothing past the right line' },
  { id: 'split-pair', sev: 'FAIL', what: 'SR-8: splits top-aligned, text left, every right column on one line (k 5, 6 or 7; 6 on a place page), edge to edge' },
];
const fixes = {
  'hero-screen': 'make the hero exactly one screen (height: 100svh) with its content between the nav and 24px above the fold',
  'section-height': 'set every section after the hero to one screen or two (height: calc(var(--h,1) * 100vh)) and fit its content above --padb',
  'section-air': 'keep 128-480px of air between sections (--padt, --padb), fill each section to 55% or merge it into the one above, and drop divider rules',
  'one-section': 'make each section exactly one or two screens so a screen shows one section; every block of <main> a <section>, no bands inside one',
  'one-heading': 'give each section one h2, first in its .wrap, and the hero only its h1, so headings sit a screen apart',
  'container-edges': 'put everything on one .wrap: the same margin left and right (64-120px, 16-24px on a phone), text on its left line or the one split line',
  'row-lines': "start a row's first item on the container's left line and end its last on the right line, all one height, nothing scrolling sideways",
  'split-pair': 'top-align every split, text left and visual right, the right column on one shared line, edge to edge on the container',
};
const summary = [
  '  screens    hero-screen (SR-1: the hero ends at the fold, 1px either way, its content between the nav and 24px above',
  '             the fold, nothing of the next section on the first screen, FAIL), section-height (SR-2: every other',
  '             section one screen or two, 2px, 3-8px WARN; tops on the screen grid; content above the bottom padding,',
  '             again with every answer and tab open; a place page 3 to 6 screens, FAIL), section-air (SR-3: 128-480px',
  '             between the content of two sections, 112-420 on a phone, 64-600 and 56-560 WARN; fill 55%, 40% WARN; no',
  '             divider rules, FAIL), one-section (SR-4: at every stride and section top another section peeks 8px at',
  '             most, 24px WARN, no whole heading of it; only sections in <main>, no bands, FAIL), one-heading (SR-5:',
  '             one h2 per section, none in the hero; two sections\' headings whole on one screen at 3% of positions,',
  '             5% on a phone, FAIL); at 1440x900, 768x1024 and 390x844 (--rhythm-widths), --no-rhythm-expand',
  '  layout     container-edges (SR-6: one container, equal margins 64-120px, 16-24px on a phone, the own --gut up to 120px under 1024px; the page shell;',
  '             nothing past its lines; text on its left line or one split line; no sideways scroll; wide pictures edge',
  '             to edge; a page with no viewport meta tag, FAIL), row-lines (SR-7: card rows on the container lines at',
  '             one height; no sideways scroller or cut carousel; no cut row item, FAIL), split-pair (SR-8: splits',
  '             top-aligned, text left, one right column line k 5, 6 or 7, 6 on a place page, edge to edge, FAIL)',
].join('\n');
const flags = [
  { name: 'rhythm-widths', kind: 'value', default: '1440,768,390', help: 'the widths the section-rhythm rules run at (written for 1440x900 and 390x844; 768x1024 is the tablet width, run by default)' },
  { name: 'no-rhythm-expand', kind: 'bool', default: false, help: 'skip the expansion pass (every answer and tab opened, SR-2 read again)' },
];
const quick = true;

// the rules are written for 1440x900 and 390x844; another width runs only when --rhythm-widths names it, and under
// --quick only the first width it names
const widthsOf = (ctx) => String((ctx.flags && ctx.flags['rhythm-widths']) || '1440,768,390').split(',').map((v) => parseInt(v, 10)).filter((v) => v > 0);
function when(ctx) {
  const ws = widthsOf(ctx);
  return (ctx.quick ? ws.slice(0, 1) : ws).includes(ctx.width);
}

// ---------------------------------------------------------------- the in-page probe (serialised: nothing from module scope)
// one read of the page at rest, at scroll 0: sections, the container, rows and splits, then every SR test, each
// offender with its element (sel), its words, its box in page coordinates (doc) and the boxes it is measured against
function measure(opt) {
  const de = document.documentElement, body = document.body;
  const W = de.clientWidth, H = window.innerHeight, SX = window.scrollX, SY = window.scrollY;
  const phone = W <= 640;
  const notes = [];
  // the harness (CK-04): no verdict when the page is not W wide (a page with no viewport meta tag lays out 980px wide
  // on a phone and is shrunk to fit: the module tells that on its own)
  const noViewport = !document.querySelector('meta[name="viewport"]');
  if (W !== opt.width) return { abort: 'the page lays out ' + W + 'px wide, not ' + opt.width + 'px' + (noViewport ? ' (it has no viewport meta tag)' : '') + (de.scrollWidth > W ? ' (and scrolls sideways: ' + de.scrollWidth + 'px)' : ''), noViewport, W };
  // one screen is exactly 900px at 1440x900 and 844px at 390x844 (the unit of SR-1 to SR-8, and the height of every
  // judge tile shoot.mjs cuts at k x H): a tab that reports another height is no measure of one screen
  if (opt.height && H !== opt.height) return { abort: 'window.innerHeight is ' + H + ', one screen is exactly ' + opt.height + 'px at ' + opt.width + 'x' + opt.height + ' (900 at 1440x900, 844 at 390x844)' };
  if (Math.abs(SY) > 0.5) notes.push('scrollY was ' + SY + ' at measure time; boxes are converted to page coordinates');
  const SKIPTAG = /^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT|LINK|META|BASE|TITLE)$/;
  const TU = (el) => el.tagName.toUpperCase();
  const csMap = new Map();
  const cs = (el) => { let s = csMap.get(el); if (!s) { s = getComputedStyle(el); csMap.set(el, s); } return s; };
  const R = (r) => ({ l: r.left + SX, t: r.top + SY, r: r.right + SX, b: r.bottom + SY });
  const rectMap = new Map();
  const rectOf = (el) => { let r = rectMap.get(el); if (!r) { r = R(el.getBoundingClientRect()); rectMap.set(el, r); } return r; };
  const INF = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 };
  const inter = (a, b) => ({ l: Math.max(a.l, b.l), t: Math.max(a.t, b.t), r: Math.min(a.r, b.r), b: Math.min(a.b, b.b) });
  const wd = (a) => Math.max(0, a.r - a.l), ht = (a) => Math.max(0, a.b - a.t);
  const rnd = (n) => (n == null ? n : !isFinite(n) ? null : Math.round(n * 10) / 10);
  const px = (n) => (n == null || !isFinite(n) ? '?' : String(Math.round(n)));
  // a share as a percent with one decimal, rounded down: 0.546 reads 54.6%, never a 55% that passes
  const pct = (f) => String(Math.floor(f * 1000) / 10);
  const alpha = (c) => {
    if (!c || c === 'transparent') return 0;
    let m = c.match(/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*([\d.]+)\s*\)$/);
    if (m) return parseFloat(m[1]);
    m = c.match(/\/\s*([\d.]+)(%?)\s*\)$/);
    if (m) return parseFloat(m[1]) / (m[2] ? 100 : 1);
    return 1;
  };
  const visMemo = new Map();
  const visible = (el) => {
    if (visMemo.has(el)) return visMemo.get(el);
    let v = true;
    try { v = el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true, opacityProperty: true, visibilityProperty: true }); } catch { v = true; }
    if (v) { const s = cs(el); if (s.display === 'none' || s.visibility === 'hidden' || s.visibility === 'collapse') v = false; }
    visMemo.set(el, v); return v;
  };
  const srMemo = new Map();
  const srOnly = (el) => {
    if (!el || el === body || el === de) return false;
    if (srMemo.has(el)) return srMemo.get(el);
    const s = cs(el), r = el.getBoundingClientRect();
    let v = /inset\(\s*50%/.test(s.clipPath || '') || /^rect\(0(px)?,?\s*0(px)?,?\s*0(px)?,?\s*0(px)?\)$/.test(s.clip || '') || (s.position === 'absolute' && r.width <= 2 && r.height <= 2);
    if (!v) v = srOnly(el.parentElement);
    srMemo.set(el, v); return v;
  };
  const boxedMemo = new Map();
  const boxed = (el) => {
    if (boxedMemo.has(el)) return boxedMemo.get(el);
    const s = cs(el);
    let v = alpha(s.backgroundColor) > 0.01 || (s.backgroundImage && s.backgroundImage !== 'none') || (s.boxShadow && s.boxShadow !== 'none');
    if (!v) for (const side of ['Top', 'Right', 'Bottom', 'Left']) {
      const st = s['border' + side + 'Style'];
      if (parseFloat(s['border' + side + 'Width']) > 0 && st !== 'none' && st !== 'hidden' && alpha(s['border' + side + 'Color']) > 0.01) { v = true; break; }
    }
    boxedMemo.set(el, !!v); return !!v;
  };
  const hasDirectText = (el) => { for (const n of el.childNodes) if (n.nodeType === 3 && /\S/.test(n.data)) return true; return false; };
  const sameKind = (a, b) => a.tagName === b.tagName && [...a.classList].sort().join(' ') === [...b.classList].sort().join(' ');
  const pathOf = (el) => { const p = []; while (el && el !== body) { const par = el.parentElement; if (!par) break; p.push([...par.children].indexOf(el)); el = par; } return p.reverse().join('/'); };
  const byPath = (p) => { let el = body; if (p === '') return null; for (const k of p.split('/')) { el = el && el.children[+k]; if (!el) return null; } return el; };
  const cssVar = (n, d) => { const v = parseFloat(getComputedStyle(de).getPropertyValue(n)); return isFinite(v) ? v : d; };
  // the element as the checker names it (lib's sel(): up to 4 parts, tag#id ends it, nth-of-type among like siblings)
  const selOf = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ') || (el && el.tagName ? el.tagName.toLowerCase() : 'body');
  };
  const words = (el) => { if (!el || el.nodeType !== 1) return ''; const t = (el.textContent || '').trim().replace(/\s+/g, ' '); return (t || el.getAttribute('alt') || el.getAttribute('aria-label') || '').slice(0, 40); };
  const q = (el) => { const t = words(el); return t ? `"${t.slice(0, 32)}"` : `the <${el.tagName.toLowerCase()}>`; };
  // boxes for the crop: page coordinates, x as on the screen
  const box = (r) => ({ left: Math.round(r.l - SX), top: Math.round(r.t), width: Math.max(2, Math.round(r.r - r.l)), height: Math.max(2, Math.round(r.b - r.t)) });
  const lineX = (x, t, b) => box({ l: x - 1, r: x + 1, t, b });
  const lineY = (y) => box({ l: SX, r: SX + W, t: y - 1, b: y + 1 });
  const cbox = (c, t, b) => box({ l: c.l, r: c.r, t, b });
  // clip-aware rects: overflow (per axis) and contain:paint along the containing-block chain; fixed boxes escape
  const ownClip = (el) => {
    const s = cs(el);
    if (s.display === 'inline' || s.display === 'contents') return null;
    const cx = s.overflowX !== 'visible', cy = s.overflowY !== 'visible', cp = /paint|strict|content/.test(s.contain || '');
    if (!cx && !cy && !cp) return null;
    const r = el.getBoundingClientRect();
    const l = r.left + SX + el.clientLeft, t = r.top + SY + el.clientTop;
    return { l: cx || cp ? l : -1e9, r: cx || cp ? l + el.clientWidth : 1e9, t: cy || cp ? t : -1e9, b: cy || cp ? t + el.clientHeight : 1e9 };
  };
  const cbOf = (el) => {
    const pos = cs(el).position;
    if (pos === 'fixed') return null;
    let p = el.parentElement;
    if (pos === 'absolute') while (p && p !== body && cs(p).position === 'static' && cs(p).transform === 'none') p = p.parentElement;
    return p;
  };
  const clipMemo = new Map();
  const clipFor = (el) => {
    if (clipMemo.has(el)) return clipMemo.get(el);
    let res = INF;
    const p = cbOf(el);
    if (p && p !== body && p !== de) { res = clipFor(p); const oc = ownClip(p); if (oc) res = inter(res, oc); }
    clipMemo.set(el, res); return res;
  };
  const merge = (iv) => { const a = iv.filter((x) => x[1] > x[0]).sort((x, y) => x[0] - y[0]); const out = []; for (const x of a) { const l = out[out.length - 1]; if (l && x[0] <= l[1]) l[1] = Math.max(l[1], x[1]); else out.push([x[0], x[1]]); } return out; };
  const lenIn = (m, a, b) => { let s = 0; for (const [p, q2] of m) { const lo = Math.max(p, a), hi = Math.min(q2, b); if (hi > lo) s += hi - lo; } return s; };
  const clusterBy = (items, key, tol) => {
    const a = [...items].sort((p, q2) => key(p) - key(q2)); const out = [];
    for (const x of a) { const c = out[out.length - 1]; if (c && key(x) - c.max <= tol) { c.items.push(x); c.max = key(x); } else out.push({ min: key(x), max: key(x), items: [x] }); }
    for (const c of out) { const v = c.items.map(key).sort((p, q2) => p - q2); c.center = v[Math.floor(v.length / 2)]; c.n = v.length; }
    return out;
  };
  const modeOf = (vals, tol, pick) => {
    if (!vals.length) return null;
    const cl = clusterBy(vals, (v) => v, tol);
    cl.sort((a, b) => b.n - a.n || (pick === 'max' ? b.center - a.center : a.center - b.center));
    return cl[0].center;
  };
  const RANK = { PASS: 0, WARN: 1, FAIL: 2, ERROR: 3 };
  const worst = (vs) => vs.reduce((a, v) => (RANK[v] > RANK[a] ? v : a), 'PASS');
  // offenders told once per element and wording (numbers aside), at most 25 a test
  const test = (tid, verdict, offenders) => {
    const seen = new Set(), o = (offenders || []).filter((x) => { const k = x.sel + '|' + x.msg.replace(/\d+(\.\d+)?/g, '#'); if (seen.has(k)) return false; seen.add(k); return true; });
    return { id: tid, verdict, offenders: o.slice(0, 25), more: Math.max(0, o.length - 25) };
  };

  const allEls = [...body.querySelectorAll('*')].filter((e) => !SKIPTAG.test(TU(e)));

  // ---- header, action bar, navH, barH
  let header = document.querySelector('header.nav');
  if (!header || !visible(header)) {
    header = null;
    for (const e of document.querySelectorAll('header, [role=banner]')) {
      if (!visible(e) || e.closest('main, footer, article')) continue;
      const r = e.getBoundingClientRect();
      if (r.width >= 0.5 * W && r.top < H / 3 && r.height > 0 && r.height < H / 2) { header = e; break; }
    }
  }
  const fixedEls = allEls.filter((e) => { const p = cs(e).position; return (p === 'fixed' || p === 'sticky') && visible(e); });
  let navH = 0;
  for (const e of fixedEls) {
    if (e.closest('main') && e !== header && !(header && header.contains(e))) continue;
    const r = e.getBoundingClientRect();
    if (r.top <= 1 && r.bottom > 0 && r.height >= 20 && r.height < H / 3 && r.width >= 0.8 * W) navH = Math.max(navH, r.bottom);
  }
  let actionbar = document.querySelector('nav.actionbar');
  if (actionbar && (!visible(actionbar) || cs(actionbar).position !== 'fixed')) actionbar = null;
  if (!actionbar) for (const e of fixedEls) {
    if (cs(e).position !== 'fixed') continue;
    const r = e.getBoundingClientRect();
    if (r.bottom >= H - 1 && r.top > H / 2 && r.width >= 0.8 * W && r.height >= 20 && r.height <= H / 4) { actionbar = e; break; }
  }
  const barH = actionbar ? Math.max(0, H - actionbar.getBoundingClientRect().top) : 0;
  // the visible region V of a screen: under the nav, above the action bar
  const V = [navH, H - barH];

  // ---- sections: the children of <main> (or of the body, one wrapper unwrapped), then the footers
  const main = document.querySelector('main');
  const okChild = (e) => !SKIPTAG.test(TU(e)) && visible(e) && e.getBoundingClientRect().height > 0;
  const notChrome = (e) => e !== header && e !== actionbar && !(header && e.contains(header) && e.children.length < 2) && cs(e).position !== 'fixed' && !srOnly(e);
  let list;
  if (main) list = [...main.children].filter((e) => okChild(e) && notChrome(e));
  else { notes.push('no <main>: top-level body children are used as sections'); list = [...body.children].filter((e) => okChild(e) && notChrome(e)); }
  // no <main>: one wrapper (div#root and the like) is unwrapped, up to 4 levels; a lone <section> or footer never is
  for (let k = 0; k < 4 && !main && list.length === 1 && !/^(SECTION|ARTICLE|FOOTER|HEADER|NAV)$/.test(TU(list[0])); k++) {
    const kids = [...list[0].children].filter((e) => okChild(e) && notChrome(e) && e.getBoundingClientRect().height > 40);
    if (kids.length >= 2) { notes.push('a single wrapper <' + list[0].tagName.toLowerCase() + '> was unwrapped to find sections'); list = kids; } else break;
  }
  for (const f of document.querySelectorAll('footer')) {
    if (!visible(f) || f.parentElement.closest('footer') || (header && header.contains(f))) continue;
    if (list.some((s) => s === f || s.contains(f) || f.contains(s))) continue;
    if (main && f.contains(main)) continue;
    if (f.getBoundingClientRect().height > 0) list.push(f);
  }
  list = list.filter((e, _, a) => !a.some((o) => o !== e && o.contains(e)));
  list.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
  const wrapOf = (root) => { const w = root.querySelector(':scope > .wrap') || root.querySelector('.wrap'); return w && visible(w) ? w : null; };
  const closingEl = list.find((e) => e.matches('footer.closing')) || (list.length && TU(list[list.length - 1]) === 'FOOTER' ? list[list.length - 1] : null);
  const S = list.map((el, i) => { const r = rectOf(el); return { el, i, top: r.t, bottom: r.b, h: r.b - r.t, l: r.l, r: r.r, isHero: i === 0, isClosing: el === closingEl, wrap: wrapOf(el) }; });
  const secR = (s) => ({ l: s.l, t: s.top, r: s.r, b: s.bottom });
  const secMemo = new Map();
  const secIdx = (el) => {
    if (!el || el === body || el === de) return -1;
    if (secMemo.has(el)) return secMemo.get(el);
    const k = list.indexOf(el);
    const v = k !== -1 ? k : secIdx(el.parentElement);
    secMemo.set(el, v); return v;
  };
  // a part that moves as it is measured is told as a WARN: a running finite animation on it or round it, a scroll
  // scene, or a sticky stage held on screen (an endless loop is no reason: it never comes to rest)
  const moveMemo = new Map();
  // a big scene ([data-big-scene]; [data-scene] is the objects kit's photo scene, no big scene) or a dealt scroll moment ([data-scroll-moment], [data-moment])
  const SCENEQ = '[data-big-scene], [data-scroll-moment], [data-moment][data-moment-mounted]';
  const sceneSec = (s) => s.el.matches(SCENEQ) || !!s.el.querySelector(SCENEQ);
  const movingOf = (el) => {
    if (!el || el.nodeType !== 1 || el === body || el === de) return null;
    if (moveMemo.has(el)) return moveMemo.get(el);
    let v = el.closest(SCENEQ) ? 'scene' : null;
    if (!v && list.indexOf(el) !== -1 && el.querySelector(SCENEQ)) v = 'scene'; // a section holding a big scene or a scroll moment
    for (let e = el; !v && e && e !== body && e !== de; e = e.parentElement) {
      if (e === header || e === actionbar) break;
      if (cs(e).position === 'sticky' && secIdx(e) >= 0) v = 'held';
      else { try { if (e.getAnimations().some((a) => a.playState === 'running' && a.effect && a.effect.getComputedTiming().iterations !== Infinity)) v = 'moving'; } catch {} }
    }
    moveMemo.set(el, v); return v;
  };
  // one offender: the element, its words, its box (or r), what is wrong; x adds sev, ref boxes, at (a scroll top)
  const off = (el, r, msg, x) => Object.assign({ sel: el ? selOf(el) : 'body', text: el ? words(el) : '', doc: r ? box(r) : el ? box(rectOf(el)) : null, moving: el ? movingOf(el) : null, msg }, x || {});
  const sh = document.scrollingElement.scrollHeight, maxY = Math.max(0, sh - H);
  const pageKind = (document.querySelector('meta[name="page-kind"]') || {}).content || '';
  const harness = {
    W, H, navH: rnd(navH), barH: rnd(barH), scrollHeight: sh, screens: rnd(sh / H), pageKind: pageKind || null,
    sections: S.map((s) => ({ n: s.i + 1, sel: selOf(s.el), text: words(s.el), top: rnd(s.top), h: rnd(s.h), doc: box(secR(s)), wrap: !!s.wrap })),
    notes, container: null,
  };
  harness.expandables = (main || body).querySelectorAll('details:not([open]), [aria-expanded="false"], [role="tab"]').length;
  const RULES = ['SR-1', 'SR-2', 'SR-3', 'SR-4', 'SR-5', 'SR-6', 'SR-7', 'SR-8'];
  if (!S.length) return { harness, status: { rowItems: {}, splitCols: {} }, tests: RULES.filter((r) => !opt.only || opt.only.includes(r)).map((rule) => ({ rule, id: 'T0', verdict: 'FAIL', more: 0, offenders: [{ sel: 'body', text: '', doc: null, moving: null, msg: 'no sections found: nothing in <main>, or at the top of the page, to measure' }] })) };

  // ---- one pass: rendered boxes, content boxes, decorated boxes
  // a layer is an img, picture (with its img), video or canvas that is a DIRECT child of a section (beside .wrap), with
  // class layer or position:absolute spanning 0 to W; the same picture inside .wrap is content, so SR-6 T2 tests it
  const layerMemo = new Map(), secSet = new Set(list);
  // a <picture> (the hero photos.mjs fetch prints: a phone <source> and one <img>) is one image: when the picture
  // stays in the flow and its img is the positioned one, the img's box and position stand for the picture
  const picImg = (p) => { if (TU(p) !== 'PICTURE' || /absolute|fixed/.test(cs(p).position)) return null; const i = p.querySelector(':scope > img'); return i && /absolute|fixed/.test(cs(i).position) ? i : null; };
  const layerOf = (el) => {
    if (layerMemo.has(el)) return layerMemo.get(el);
    let v = false, m = el;
    if (TU(m) === 'IMG' && m.parentElement && TU(m.parentElement) === 'PICTURE') m = m.parentElement;
    if (/^(IMG|PICTURE|VIDEO|CANVAS)$/.test(TU(m)) && m.parentElement && secSet.has(m.parentElement)) {
      const pm = picImg(m) || m;
      if (m.classList.contains('layer') || el.classList.contains('layer')) v = true;
      else { const s = cs(pm); if (s.position === 'absolute') { const r = rectOf(pm); v = r.l <= SX + 1 && r.r >= SX + W - 1; } }
    }
    layerMemo.set(el, v); return v;
  };
  // a photograph in the hero that runs from one edge of the screen to the other (heroes.json product: "a photograph: the full
  // screen width, down to the fold"): symmetric bleed, read like a layer, never as content past the container's lines
  const bleedPic = (el, r) => secIdx(el) === 0 && /^(IMG|PICTURE|VIDEO|CANVAS)$/.test(TU(el)) && r.l <= SX + 1 && r.r >= SX + W - 1;
  // SR-6 T1: what is wrong with a layer child of section s (also decides SR-3's fill 1.0)
  const layerProblems = (k0, s) => {
    const k = picImg(k0) || k0, r = rectOf(k), probs = [];
    if (!/^(IMG|PICTURE|VIDEO|CANVAS)$/.test(TU(k0))) probs.push('not img, picture, video or canvas');
    if (cs(k).position !== 'absolute') probs.push('position ' + cs(k).position + ', not absolute');
    if (Math.abs(r.l - SX) > 1 || Math.abs(r.r - SX - W) > 1) probs.push('does not span the screen from 0 to ' + W + 'px');
    if (r.t < s.top - 1 || r.b > s.bottom + 1) probs.push('runs outside the section box');
    if (cs(k).zIndex !== '0') probs.push('z-index ' + cs(k).zIndex + ', not 0');
    const ah = k.getAttribute('aria-hidden') === 'true';
    if (s.isHero) {
      const img = TU(k) === 'IMG' ? k : (k.querySelector && k.querySelector('img'));
      if (!ah && !(img && img.hasAttribute('alt'))) probs.push('a hero layer with neither alt nor aria-hidden="true"');
    } else {
      if (ht(r) < 0.9 * s.h) probs.push('covers ' + Math.round((ht(r) / s.h) * 100) + '% of the section height, needs 90%');
      if (!ah) probs.push('not aria-hidden="true"');
    }
    return probs;
  };
  const fixMemo = new Map();
  const inFixed = (el, stop) => {
    if (!el || el === stop || el === body) return false;
    if (fixMemo.has(el)) return fixMemo.get(el);
    const v = cs(el).position === 'fixed' || inFixed(el.parentElement, stop);
    fixMemo.set(el, v); return v;
  };
  const zoneOf = (el) => {
    const z = secIdx(el); if (z >= 0) return z;
    if (header && header.contains(el)) return 'H';
    if (actionbar && actionbar.contains(el)) return 'B';
    return null;
  };
  const rendered = [], boxes = [], decorated = [];
  const rg = document.createRange();
  for (const el of allEls) {
    const tag = TU(el);
    if (el instanceof SVGElement && tag !== 'SVG') continue;
    const z = zoneOf(el); if (z === null) continue;
    if (typeof z === 'number' && (el === S[z].el || inFixed(el, S[z].el))) continue;
    if (!visible(el) || srOnly(el)) continue;
    const s = cs(el);
    const raw = rectOf(el), clip = clipFor(el), r = inter(raw, clip);
    const big = wd(r) >= 2 && ht(r) >= 2;
    const layer = typeof z === 'number' && layerOf(el);
    if (big) rendered.push({ el, z, r, raw, layer });
    let own = null;
    for (const n of el.childNodes) {
      if (n.nodeType !== 3 || !/\S/.test(n.data)) continue;
      if (!own) { const oc = ownClip(el); own = oc ? inter(clip, oc) : clip; }
      rg.selectNodeContents(n);
      for (const cr of rg.getClientRects()) {
        if (cr.width < 1 || cr.height < 1) continue;
        const lr = inter(R(cr), own);
        if (wd(lr) >= 2 && ht(lr) >= 2) boxes.push({ el, z, kind: 'text', r: lr });
      }
    }
    if (!big || layer) continue;
    const ariaHidden = !!el.closest('[aria-hidden="true"]');
    // a product render ([data-product]) is one picture: its frame is the box (its still is aria-hidden, its canvas is
    // freed), so split-pair, T6 and the rest measure the frame, never the parts inside it
    const prod = el.closest('[data-product]');
    if (prod === el) { if (wd(raw) >= 48 && ht(raw) >= 48) boxes.push({ el, z, kind: 'media', r }); }
    else if (prod && /^(IMG|VIDEO|SVG|CANVAS|PICTURE)$/.test(tag)) { /* a part of the frame above */ }
    else if (/^(IMG|VIDEO|SVG|CANVAS)$/.test(tag)) { if (!ariaHidden && wd(raw) >= 48 && ht(raw) >= 48) boxes.push({ el, z, kind: 'media', r }); }
    else if (/url\(|image-set\(/.test(s.backgroundImage || '') && wd(raw) >= 48 && ht(raw) >= 48 && el !== header && el !== actionbar) boxes.push({ el, z, kind: 'bg', r });
    if (/^(A|BUTTON|INPUT|SELECT|TEXTAREA)$/.test(tag)) boxes.push({ el, z, kind: 'control', r });
    if (boxed(el)) decorated.push({ el, z, r });
  }
  const boxesBySec = S.map(() => []), decoBySec = S.map(() => []);
  for (const b of boxes) if (typeof b.z === 'number') boxesBySec[b.z].push(b);
  for (const d of decorated) if (typeof d.z === 'number') decoBySec[d.z].push(d);
  const contentAnc = new Set(), textUnion = new Map();
  for (const b of boxes) {
    for (let e = b.el; e && e !== body && !contentAnc.has(e); e = e.parentElement) contentAnc.add(e);
    if (b.kind === 'text') { const u = textUnion.get(b.el); textUnion.set(b.el, u ? { l: Math.min(u.l, b.r.l), t: Math.min(u.t, b.r.t), r: Math.max(u.r, b.r.r), b: Math.max(u.b, b.r.b) } : { ...b.r }); }
  }

  // ---- container: .wrap where it exists, else the outermost block edges
  const BLOCKISH = /^(block|flex|grid|list-item|table|flow-root)$/;
  const inferEdges = (pred) => {
    const ls = [], rs = [];
    for (const it of rendered) {
      if (!pred(it) || it.layer || !contentAnc.has(it.el) || !BLOCKISH.test(cs(it.el).display)) continue;
      // full-bleed and near-full-bleed boxes are skipped (both margins under 40px: inset bands and rounded frames at 16px;
      // on a phone under 12px, since its own container sits 16-24px in and every text block spans it)
      const bleed = phone ? 12 : 40;
      if (wd(it.r) < 48 || (it.r.l - SX < bleed && SX + W - it.r.r < bleed)) continue;
      if (it.r.l < SX + W / 2) ls.push(it.r.l);
      if (it.r.r > SX + W / 2) rs.push(it.r.r);
    }
    if (!ls.length || !rs.length) return null;
    // the outermost block content edges, not the most common ones: a section of indented items (an FAQ list, a centred
    // closing block inside a full-width frame) otherwise gets their edge as its container, and its own h2 and frame then
    // read as outside it (seen on a test page); a box that really overhangs is still caught by SR-6 T2
    return { l: Math.min(...ls), r: Math.max(...rs) };
  };
  const ctns = S.map((s, i) => {
    if (s.wrap) { const r = rectOf(s.wrap); return { l: r.l, r: r.r, src: 'wrap' }; }
    const e = inferEdges((it) => it.z === i);
    return e ? { l: e.l, r: e.r, src: 'inferred' } : null;
  });
  const headerWrap = header ? wrapOf(header) : null;
  const hBoxes = boxes.filter((b) => b.z === 'H' && !(b.r.l <= SX + 1 && b.r.r >= SX + W - 1));
  const headerEdges = hBoxes.length ? { l: Math.min(...hBoxes.map((b) => b.r.l)), r: Math.max(...hBoxes.map((b) => b.r.r)) } : null;
  const headerCtn = headerWrap ? { ...rectOf(headerWrap), src: 'wrap' } : (headerEdges ? { ...headerEdges, src: 'inferred (first and last box)' } : null);
  const abWrap = actionbar ? wrapOf(actionbar) : null;
  const anyWrap = S.some((s) => s.wrap) || !!headerWrap;
  const pool = ctns.filter(Boolean).concat(headerWrap ? [headerCtn] : []);
  const pageCtn = pool.length
    ? { l: modeOf(pool.map((c) => c.l), 2, 'min'), r: modeOf(pool.map((c) => c.r), 2, 'max'), src: anyWrap ? 'most common .wrap edges' : 'inferred: most common block content edges (no .wrap)' }
    : { l: SX, r: SX + W, src: 'viewport (nothing to infer)' };
  // an inferred container that matches the page on one side and stops short on the other only means the content stops
  // early (a hero with its text on the left over a photo layer), not a narrower container: that side snaps to the page's
  for (const c of ctns) if (c && c.src === 'inferred') {
    if (Math.abs(c.l - pageCtn.l) <= 4 && c.r < pageCtn.r - 8) c.r = pageCtn.r;
    if (Math.abs(c.r - pageCtn.r) <= 4 && c.l > pageCtn.l + 8) c.l = pageCtn.l;
  }
  const C = (z) => (z === 'H' ? (headerWrap ? headerCtn : pageCtn) : z === 'B' ? (abWrap ? rectOf(abWrap) : pageCtn) : (ctns[z] || pageCtn));
  harness.container = { left: rnd(pageCtn.l), right: rnd(pageCtn.r), leftMargin: rnd(pageCtn.l - SX), rightMargin: rnd(SX + W - pageCtn.r), src: pageCtn.src };

  // ---- grids, SR-7 rows and SR-8 splits
  const innerBox = (el) => { const r = rectOf(el), s = cs(el); return { l: r.l + parseFloat(s.borderLeftWidth) + parseFloat(s.paddingLeft), r: r.r - parseFloat(s.borderRightWidth) - parseFloat(s.paddingRight), t: r.t, b: r.b }; };
  const inFlowKids = (el) => [...el.children].filter((c) => !SKIPTAG.test(TU(c)) && visible(c) && !srOnly(c) && !/absolute|fixed/.test(cs(c).position) && wd(rectOf(c)) >= 2 && ht(rectOf(c)) >= 2);
  const trackCount = (v) => (!v || v === 'none' ? 1 : v.replace(/\[[^\]]*\]/g, ' ').trim().split(/\s+/).filter(Boolean).length);
  const isCtl = (k) => /^(INPUT|SELECT|TEXTAREA|LABEL|BUTTON)$/.test(TU(k)) || k.matches('[role=button], .btn, .button') || (TU(k) === 'A' && ht(rectOf(k)) <= 64);
  const gridLikes = [];
  for (const it of rendered) {
    const g = it.el;
    if (typeof it.z !== 'number' || it.layer || g.closest('header, nav.actionbar')) continue;
    const s = cs(g), isFlex = /flex/.test(s.display), isGrid = /grid/.test(s.display), hasCls = g.classList.contains('grid');
    if (!isFlex && !isGrid && !hasCls) continue;
    const kids = inFlowKids(g); if (kids.length < 2) continue;
    const Cz = C(it.z), cw = Cz.r - Cz.l, gw = wd(it.raw);
    let ok = hasCls;
    if (!ok && isGrid) ok = trackCount(s.gridTemplateColumns) >= 2 && gw >= 0.5 * cw;
    if (!ok && isFlex) ok = !/column/.test(s.flexDirection) && gw >= 0.5 * cw && ht(it.raw) >= 48 && kids.every((k) => wd(rectOf(k)) >= 0.15 * cw);
    if (ok) gridLikes.push({ el: g, z: it.z, kids, cls: hasCls });
  }
  const rows = [], splits = [], rowStat = new Map(), splitStat = new Map();
  const MEDIA = 'img, picture, video, canvas';
  const picItem = (e) => (/^(IMG|PICTURE|VIDEO|CANVAS)$/.test(TU(e)) || !!e.querySelector(MEDIA)) && !(e.textContent || '').trim();
  const textItem = (e) => !e.querySelector(MEDIA) && !!(e.textContent || '').trim() && !boxed(e);
  const nestAnc = (el, z) => { for (let e = el.parentElement; e && e !== S[z].el && e !== body; e = e.parentElement) if (rowStat.has(e) || splitStat.has(e)) return e; return null; };
  for (const G of gridLikes) {
    // the rows and columns inside a drawn mock (a file list, a window's rows) are the mock's own layout, not the page's
    // card rows or splits: its frame is judged, not them (seen on a test page)
    if (G.el.closest('[data-ui], .ui, [data-ui-loop], [data-m-loop], [data-diagram]')) continue;
    const items = G.kids.filter((k) => !isCtl(k)).map((k) => ({ el: k, r: rectOf(k) }));
    const nest = nestAnc(G.el, G.z);
    const Cz = C(G.z), cw = Cz.r - Cz.l;
    if (G.kids.length === 2 && items.length === 2) {
      // two columns repeated in three or more sibling rows of one class are a table's rows (a comparison, a spec list),
      // not splits (seen on a test page at 390)
      const twins = G.el.parentElement ? [...G.el.parentElement.children].filter((x) => x !== G.el && x.tagName === G.el.tagName && x.className && x.className === G.el.className).length : 0;
      if (twins >= 2) continue;
      const [a, b] = items[0].r.l <= items[1].r.l ? items : [items[1], items[0]];
      const side = a.r.r <= b.r.l + 2 && Math.min(a.r.b, b.r.b) - Math.max(a.r.t, b.r.t) > 0;
      const rowLike = sameKind(a.el, b.el) || (boxed(a.el) && boxed(b.el));
      // a lead beside its buttons (the editorial hero's foot) is an action row, not a split: a column whose words are all
      // inside links or buttons, with no picture, is the pair's controls
      const ctlCol = (e) => { if (e.querySelector(MEDIA)) return false; const t = [...e.querySelectorAll('*')].filter(hasDirectText); return t.length > 0 && t.every((x) => x.closest('a, button, [role=button], .btn')); };
      if (side && !rowLike && (ctlCol(a.el) || ctlCol(b.el))) continue;
      if (side && !rowLike) {
        if (G.cls || (wd(a.r) >= 0.25 * cw && wd(b.r) >= 0.25 * cw && ht(rectOf(G.el)) >= 120)) {
          splits.push({ G, z: G.z, left: a, right: b, nested: !!nest });
          splitStat.set(a.el, { card: boxed(a.el) }); splitStat.set(b.el, { card: boxed(b.el) });
        }
        continue;
      }
    }
    const groups = [];
    for (const itm of [...items].sort((p, q2) => p.r.t - q2.r.t || p.r.l - q2.r.l)) { const g = groups.find((gg) => Math.abs(gg[0].r.t - itm.r.t) <= 2); if (g) g.push(itm); else groups.push([itm]); }
    for (const g of groups) {
      g.sort((p, q2) => p.r.l - q2.r.l);
      const isRow = g.length >= 3 || (g.length === 2 && (sameKind(g[0].el, g[1].el) || (boxed(g[0].el) && boxed(g[1].el))));
      if (!isRow) continue;
      // a photograph beside text groups (the offer's pair or tall-small: two menu groups on span-3, the photograph on
      // span-6) is a composition, not a row of cards: the groups keep one height among themselves, the photographs
      // theirs, and the row still runs line to line; a 4:3 photograph is never stretched to the groups' height
      const kinds = g.map((x) => (picItem(x.el) ? 'p' : textItem(x.el) ? 't' : '?')).join('');
      const mixed = /^(t+p+|p+t+)$/.test(kinds);
      rows.push({ G, z: G.z, items: g, nested: !!nest, ref: nest ? innerBox(nest) : Cz, footer: !!G.el.closest('footer'), kinds: mixed ? kinds : null });
      g.forEach((itm, k) => rowStat.set(itm.el, { card: boxed(itm.el), first: k === 0 }));
    }
  }
  const status = { rowItems: {}, splitCols: {} };
  for (const [e, v] of rowStat) status.rowItems[pathOf(e)] = v;
  for (const [e, v] of splitStat) status.splitCols[pathOf(e)] = v;
  // row and card status is decided at the desktop width and kept by DOM node on the phone
  let tRow = rowStat, tSplit = splitStat;
  if (opt.desktop) {
    tRow = new Map(); tSplit = new Map();
    for (const [p, v] of Object.entries(opt.desktop.rowItems || {})) { const e = byPath(p); if (e) tRow.set(e, v); }
    for (const [p, v] of Object.entries(opt.desktop.splitCols || {})) { const e = byPath(p); if (e) tSplit.set(e, v); }
  }
  const stopAt = (z) => (typeof z === 'number' ? S[z].el : body);
  const rowExempt = (el, z) => { for (let e = el; e && e !== stopAt(z) && e !== body; e = e.parentElement) { const v = tRow.get(e); if (v && (v.card || !v.first)) return v.card ? 'card' : 'row item, not first'; } return null; };
  const anyRowItem = (el, z) => { for (let e = el; e && e !== stopAt(z) && e !== body; e = e.parentElement) if (tRow.has(e)) return true; return false; };
  const splitCard = (el, z) => { for (let e = el; e && e !== stopAt(z) && e !== body; e = e.parentElement) { const v = tSplit.get(e); if (v && v.card) return true; } return false; };
  const inRowOrSplit = (el, z) => { for (let e = el; e && e !== stopAt(z) && e !== body; e = e.parentElement) if (rowStat.has(e) || splitStat.has(e) || tRow.has(e) || tSplit.has(e)) return true; return false; };
  const inFooterLinks = (el, z) => { const f = el.closest('footer'); if (!f) return false; if (el.closest('footer nav, footer ul, footer ol, footer dl')) return true; for (let e = el; e && e !== f; e = e.parentElement) if (tRow.has(e) || rowStat.has(e)) return true; return false; };
  const scopeOf = (el, z) => { for (let e = el.parentElement; e && e !== S[z].el && e !== body; e = e.parentElement) if (splitStat.has(e)) return e; return S[z].el; };
  const kLines = (c) => { const w = c.r - c.l; return [5, 6, 7].map((k) => ({ k, x: c.l + (k * (w + 24)) / 12 })); };

  // ---- section headings: h1 and h2, and text of 40px or more (28px on a phone) outside rows, cards and footer links
  const headTh = phone ? 28 : 40;
  const heads = [];
  for (const it of rendered) {
    if (typeof it.z !== 'number') continue;
    const el = it.el, tag = TU(el);
    if (tag === 'H1' || tag === 'H2') { heads.push({ z: it.z, el, r: it.r, tag: tag.toLowerCase() }); continue; }
    if (/^H[3-6]$/.test(tag) || el.closest('h1,h2,h3,h4,h5,h6,nav.actionbar') || (header && header.contains(el))) continue;
    if (!hasDirectText(el) || parseFloat(cs(el).fontSize) < headTh) continue;
    if (anyRowItem(el, it.z) || rowExempt(el, it.z) || splitCard(el, it.z) || inFooterLinks(el, it.z)) continue;
    const tr = textUnion.get(el); if (!tr) continue;
    heads.push({ z: it.z, el, r: tr, tag: 'text ' + Math.round(parseFloat(cs(el).fontSize)) + 'px' });
  }

  const tests = [];
  const run = (rid, fn) => {
    if (opt.only && !opt.only.includes(rid)) return;
    try { for (const t of fn()) tests.push(Object.assign({ rule: rid }, t)); } catch (e) { tests.push({ rule: rid, id: 'error', verdict: 'ERROR', msg: 'checker error: ' + (e && e.message), offenders: [], more: 0 }); }
  };
  const outside = (i) => rendered.filter((it) => it.z === i && (it.r.t < S[i].top - 1 || it.r.b > S[i].bottom + 1));
  const padbTok = cssVar('--padb', phone ? 48 : 72);
  const isG2 = (s) => (s.el.classList.contains('g2') || (phone && s.el.classList.contains('g2m'))) && s.h > 1.5 * H;
  const firstLeft = (el) => {
    if (TU(el) === 'LI') { const ic = el.querySelector(':scope > svg, :scope > img, :scope > span > svg, :scope > i'); if (ic && visible(ic) && wd(rectOf(ic)) >= 2) return rectOf(ic).l; }
    const r2 = document.createRange(); r2.selectNodeContents(el);
    const rs = [...r2.getClientRects()].filter((r) => r.width >= 1 && r.height >= 1);
    return rs.length ? rs[0].left + SX : rectOf(el).l;
  };
  const andBar = barH ? ` and the ${px(barH)}px action bar` : '';

  // ---- SR-1 the hero is exactly one screen and nothing below it shows
  run('SR-1', () => {
    const hero = S[0], T = [], heroR = secR(hero);
    const b = hero.bottom - SY;
    // T1: the hero's bottom at scroll 0 within H +/- 1 (the crop sits between the fold and the hero's bottom)
    T.push(test('T1', Math.abs(b - H) <= 1 ? 'PASS' : 'FAIL', Math.abs(b - H) <= 1 ? [] : [off(hero.el, heroR, `the hero ends at ${px(b)}px on a ${H}px screen, ${px(Math.abs(b - H))}px ${b > H ? 'below' : 'above'} the fold: it ends at the fold, 1px either way`, { d: Math.abs(b - H), ref: [lineY(SY + H)], at: b > H ? Math.round(SY + b / 2) : 0 })]));
    // T2: nothing of the second section (its own box or any part of it) on the first screen, 1px allowed
    let peek = 0; const off2 = [];
    if (S[1]) {
      let top = S[1].top;
      for (const it of rendered) if (it.z === 1) top = Math.min(top, it.r.t);
      peek = Math.max(0, H - (top - SY));
      if (peek > 1) off2.push(off(S[1].el, { l: S[1].l, r: S[1].r, t: top, b: Math.max(top + 2, Math.min(S[1].bottom, SY + H)) }, `${px(peek)}px of the next section shows on the first screen (from ${px(top - SY)}px on a ${H}px screen): nothing below the hero shows at load`, { d: peek, ref: [box(heroR)], at: 0 }));
    }
    T.push(test('T2', peek <= 1 ? 'PASS' : 'FAIL', off2));
    // T3: the hero holds its content: no inner scroll, no clip-aware part beyond its box
    // (a hero set to overflow: clip neither scrolls nor spills: what overhangs it is its ground's own drawing, cut at its
    // foot (the dome of .bg-horizon); a real part outside it is still read by outside() here)
    const sc = cs(hero.el).overflowY === 'clip' ? hero.el.clientHeight : hero.el.scrollHeight, ch = hero.el.clientHeight, out = outside(0), off3 = [];
    if (sc > ch + 1) off3.push(off(hero.el, heroR, `the hero's content is ${sc - ch}px taller than the hero (scrollHeight ${sc}, clientHeight ${ch}): it spills out or scrolls inside it`, { at: 0 }));
    for (const it of out) off3.push(off(it.el, it.r, `${q(it.el)} lies outside the hero's box (${px(it.r.t - SY)}-${px(it.r.b - SY)}px, the hero ${px(hero.top - SY)}-${px(b)}px)`, { ref: [box(heroR)] }));
    T.push(test('T3', sc <= ch + 1 && !out.length ? 'PASS' : 'FAIL', off3));
    // T4: hero content boxes (layers aside, CSS background photos count) between navH and H - 24 - barH; a docked
    // strip at most 96px on a desktop
    const hb = boxesBySec[0], limit = H - 24 - barH, off4 = [];
    for (const x of hb) {
      if (bleedPic(x.el, x.r)) continue; // the product stage's photograph runs edge to edge down to the fold (heroes.json)
      if (x.r.b - SY > limit + 0.5) off4.push(off(x.el, x.r, `${q(x.el)} ends at ${px(x.r.b - SY)}px, below the hero's content line at ${px(limit)}px (the ${H}px screen less 24px${andBar})`, { d: x.r.b - SY - limit, ref: [lineY(SY + limit)] }));
      else if (x.r.t - SY < navH - 0.5) off4.push(off(x.el, x.r, `${q(x.el)} starts at ${px(x.r.t - SY)}px, under the ${px(navH)}px nav`, { d: navH - (x.r.t - SY), ref: [lineY(SY + navH)], at: 0 }));
    }
    const strips = [];
    if (hero.wrap) {
      const kids = [...hero.wrap.children].filter((k) => visible(k) && !/absolute|fixed/.test(cs(k).position) && ht(rectOf(k)) >= 2);
      if (kids.some((k) => k.classList.contains('hero-text'))) for (const k of kids) if (!k.classList.contains('hero-text')) strips.push(k);
    }
    for (const k of phone ? [] : strips.filter((k) => ht(rectOf(k)) > 96)) off4.push(off(k, null, `a strip docked in the hero is ${px(ht(rectOf(k)))}px tall: at most 96px on a desktop`, { d: ht(rectOf(k)) - 96, at: 0 }));
    T.push(test('T4', off4.length ? 'FAIL' : 'PASS', off4));
    // T5: every layer inside the hero's box
    const off5 = rendered.filter((it) => it.z === 0 && it.layer && (it.raw.t < hero.top - 1 || it.raw.b > hero.bottom + 1 || it.raw.l < hero.l - 1 || it.raw.r > hero.r + 1))
      .map((it) => off(it.el, it.raw, `the hero's background layer runs outside the hero's box (${px(it.raw.l - SX)}-${px(it.raw.r - SX)} x ${px(it.raw.t - SY)}-${px(it.raw.b - SY)}px)`, { ref: [box(heroR)] }));
    T.push(test('T5', off5.length ? 'FAIL' : 'PASS', off5));
    return T;
  });

  // ---- SR-2 every other section is exactly 1H or 2H, on the H grid, its content fits
  run('SR-2', () => {
    const T = [], hOff = [], gOff = [], fOff = [];
    let hv = 'PASS', gv = 'PASS';
    // T-height: within 2px of H or 2H PASS, 3-8px WARN, else FAIL (the hero aside, the closing counted)
    for (const s of S) {
      if (s.isHero) continue;
      // photo-chapters is (hold + 1) screens live: three for three chapters, four for four or five (moments.md)
      const ks = s.el.matches('[data-moment="photo-chapters"][data-moment-mounted]') || s.el.querySelector('[data-moment="photo-chapters"][data-moment-mounted]') ? [1, 2, 3, 4] : [1, 2];
      const k0 = ks.reduce((a, k) => (Math.abs(s.h - k * H) < Math.abs(s.h - a * H) ? k : a), ks[0]);
      const d = Math.abs(s.h - k0 * H);
      const v = d <= 2 ? 'PASS' : d <= 8 ? 'WARN' : 'FAIL';
      const target = k0 * H, end = s.top + target;
      // a scene's section is held to 1H or 2H too (ST-02, MO-10): its height is the fault, so it stays a FAIL with the
      // scene's own fix, never softened as a moving part
      const sc = sceneSec(s);
      if (v !== 'PASS') hOff.push(off(s.el, { l: SX, r: SX + W, t: Math.min(s.bottom, end), b: Math.max(s.bottom, end) }, `the ${sc ? 'scene\'s ' : ''}section is ${px(s.h)}px tall (${rnd(s.h / H)} screens), ${px(d)}px ${s.h > target ? 'over' : 'short of'} ${['one screen', 'two screens', 'three screens', 'four screens'][k0 - 1]} (${target}px): every section after the hero is one screen or two, 2px either way${sc ? '; a pinned scene is (hold + 1) screens tall, so write data-big-scene-opts=\'{"hold": 1}\' (two screens) and keep --h on the section' : ''}`, { sev: v, d, ref: [lineY(end)], at: Math.round((s.bottom + end) / 2 - H / 2), ...(sc ? { moving: null } : {}) }));
      hv = worst([hv, v]);
    }
    T.push(test('T-height', hv, hOff));
    // T-grid: each section's page top within 2px of k*H PASS, 3-8px WARN, else FAIL
    for (const s of S) {
      const g = Math.round(s.top / H) * H, dt = s.top - g;
      const v = Math.abs(dt) <= 2 ? 'PASS' : Math.abs(dt) <= 8 ? 'WARN' : 'FAIL';
      if (v !== 'PASS') gOff.push(off(s.el, { l: SX, r: SX + W, t: Math.min(s.top, g), b: Math.max(s.top, g) }, `the section starts at ${px(s.top)}px, ${px(Math.abs(dt))}px ${dt > 0 ? 'below' : 'above'} the screen grid (${Math.round(s.top / H)} x ${H}px): sections start on whole screens`, { sev: v, d: Math.abs(dt), ref: [lineY(g)], at: Math.round(s.top - H / 2) }));
      gv = worst([gv, v]);
    }
    T.push(test('T-grid', gv, gOff));
    // T-fit: no inner scroll, the lowest content box at or above bottom - padb - barH, nothing outside the box; a .g2
    // section's first screen group ends by H - padb - barH
    for (const s of S) {
      if (s.isHero) continue;
      const sc = cs(s.el).overflowY === 'clip' ? s.el.clientHeight : s.el.scrollHeight, ch = s.el.clientHeight; // (overflow: clip as in SR-1 T3)
      const bx = boxesBySec[s.i];
      const low = bx.length ? Math.max(...bx.map((x) => x.r.b)) : null;
      const limit = s.bottom - padbTok - barH;
      const probs = [];
      if (sc > ch + 1) probs.push(`its content is ${sc - ch}px taller than the section (scrollHeight ${sc}, clientHeight ${ch})`);
      const lowOver = low != null && low > limit + 0.5;
      if (lowOver) probs.push(`its lowest content ends ${px(low - s.top)}px below its top, past ${px(limit - s.top)}px (the section less ${px(padbTok)}px of bottom padding${andBar})`);
      // (a dealt moment's parts at their start state, letters waiting to fly into the line, are the moment's own)
      const out = outside(s.i).filter((it) => !it.el.closest('[data-moment][data-moment-mounted]'));
      if (out.length) probs.push(`${out.length} part${out.length > 1 ? 's lie' : ' lies'} outside the section's box`);
      if (isG2(s)) {
        const g1 = bx.filter((x) => x.r.t < s.top + H);
        const g1b = g1.length ? Math.max(...g1.map((x) => x.r.b)) : null;
        if (g1b != null && g1b > s.top + H - padbTok - barH + 0.5) probs.push(`its first screen group ends ${px(g1b - s.top)}px below its top, past ${px(H - padbTok - barH)}px`);
      }
      if (!probs.length) continue;
      const c = C(s.i);
      fOff.push(off(s.el, lowOver ? { l: c.l, r: c.r, t: limit, b: low } : secR(s), `the section's content does not fit it: ${probs.join('; ')}`, lowOver ? { d: low - limit, ref: [lineY(limit)], at: Math.round(Math.max(low, limit) - H + 80) } : {}));
      for (const it of out.slice(0, 3)) fOff.push(off(it.el, it.r, `${q(it.el)} lies outside section ${s.i + 1} (${px(it.r.t - s.top)} to ${px(it.r.b - s.top)}px from its top; the section is ${px(s.h)}px tall)`, { ref: [box(secR(s))] }));
    }
    T.push(test('T-fit', fOff.length ? 'FAIL' : 'PASS', fOff));
    // T-total, place pages (merged CK-18): 3.0-6.05 screens PASS, 6.05-7 WARN, under 3 WARN unless
    // data-page-mode="short" (CK-56), over 7 FAIL
    if (pageKind === 'place') {
      const ratio = sh / H, short = !!document.querySelector('[data-page-mode="short"]');
      const tv = ratio > 7 ? 'FAIL' : ratio > 6.05 ? 'WARN' : (ratio < 3 && !short) ? 'WARN' : 'PASS';
      T.push(test('T-total', tv, tv === 'PASS' ? [] : [off(main || body, null, `the page is ${rnd(ratio)} screens long (${sh}px on a ${H}px screen): a place page runs 3 to 6 screens (over 7 FAIL)`, { sev: tv, doc: null, text: '' })]));
    }
    // T-snap (ST-02, SR-9 T1): the one-section look comes from heights and padding only, never from scroll-snap
    { const sn = [de, body, ...allEls].filter((e) => { const v = cs(e).scrollSnapType; return v && v !== 'none'; });
      T.push(test('T-snap', sn.length ? 'FAIL' : 'PASS', sn.slice(0, 3).map((e) => off(e === de || e === body ? null : e, null, `scroll-snap-type: ${cs(e).scrollSnapType} on ${e === de ? 'the html element' : e === body ? 'the body' : q(e)}: sections are one or two screens by their height and padding, the scroll is the browser's own`, { moving: null, doc: null })))); }
    return T;
  });

  // ---- SR-3 air between sections, sections not mostly empty, no dividers
  run('SR-3', () => {
    const T = [];
    const block = (s) => { let bx = boxesBySec[s.i]; if (s.wrap) bx = bx.filter((x) => s.wrap.contains(x.el)); if (!bx.length) return null; return { t: Math.min(...bx.map((x) => x.r.t)), b: Math.max(...bx.map((x) => x.r.b)), bx }; };
    const band = phone ? { p: [112, 420], w: [56, 560] } : { p: [128, 480], w: [64, 600] };
    const gOff = [];
    let gv = 'PASS';
    // T-gap: the next section's content top less this one's content bottom, the hero and the closing aside
    for (let i = 0; i + 1 < S.length; i++) {
      const a = S[i], b = S[i + 1];
      // a scene's stage is held on screen while its section scrolls by: its content's page position is not where it shows
      if (a.isHero || a.isClosing || b.isHero || b.isClosing || sceneSec(a) || sceneSec(b)) continue;
      const A = block(a), B = block(b); if (!A || !B) continue;
      const g = B.t - A.b;
      const v = g >= band.p[0] && g <= band.p[1] ? 'PASS' : g > 0 && g >= band.w[0] && g <= band.w[1] ? 'WARN' : 'FAIL';
      if (v !== 'PASS') gOff.push({ sel: `${selOf(a.el)} / ${selOf(b.el)}`, text: '', moving: movingOf(b.el), sev: v, d: g < band.p[0] ? band.p[0] - g : g - band.p[1], name: `${px(g)}px after "${words(a.el).slice(0, 20)}"`, doc: box({ l: SX, r: SX + W, t: Math.min(A.b, B.t), b: Math.max(A.b, B.t) }),
        msg: g <= 0 ? `the content of these two sections overlaps by ${px(-g)}px: ${band.p[0]}-${band.p[1]}px of air between them` : `${px(g)}px of air between the content of these two sections: ${band.p[0]}-${band.p[1]}px (${band.w[0]}-${band.w[1]}px WARN)` });
      gv = worst([gv, v]);
    }
    T.push(test('T-gap', gv, gOff));
    // T-fill: content height over section height, PASS 0.55, WARN 0.40-0.55; a .g2 section per group over H, PASS
    // 0.40, WARN 0.25-0.40; a section whose layer passes SR-6 T1 fills 1.0
    const fOff = [];
    let fv = 'PASS';
    for (const s of S) {
      if (s.isHero || s.isClosing || sceneSec(s)) continue; // (a big scene or a scroll moment fills its held screen itself)
      const lay = [...s.el.children].some((k) => !SKIPTAG.test(TU(k)) && visible(k) && !srOnly(k) && layerOf(TU(k) === 'PICTURE' && k.querySelector('img') ? k.querySelector('img') : k) && !layerProblems(k, s).length);
      const A = block(s), c = C(s.i);
      if (isG2(s) && A) {
        for (const [gi, pick] of [[1, (x) => x.r.t < s.top + H], [2, (x) => x.r.t >= s.top + H]]) {
          const g = A.bx.filter(pick); const gt = g.length ? Math.min(...g.map((x) => x.r.t)) : null, gb = g.length ? Math.max(...g.map((x) => x.r.b)) : null;
          const f = g.length ? (gb - gt) / H : 0;
          const v = lay ? 'PASS' : f >= 0.4 ? 'PASS' : f >= 0.25 ? 'WARN' : 'FAIL';
          if (v !== 'PASS') fOff.push(off(s.el, { l: s.l, r: s.r, t: s.top + (gi - 1) * H, b: s.top + gi * H }, `screen group ${gi} of this two-screen section fills ${pct(f)}% of a screen: 40% or more (25% WARN)`, { sev: v, d: (0.4 - f) * 100, ref: g.length ? [cbox(c, gt, gb)] : [] }));
          fv = worst([fv, v]);
        }
        continue;
      }
      // a frame with its own fill round content (a tinted panel holding a card or a mock) shows to its edges, as
      // empty-area reads it: it stretches the content's extent; a frame with nothing inside, a border alone, or one over
      // 60% of the section's area (a stretched ground) does not
      const E = A ? { t: A.t, b: A.b } : null;
      if (E) for (const d of decoBySec[s.i]) {
        if (d.el === s.el || d.el === s.wrap || (s.wrap && !s.wrap.contains(d.el))) continue;
        const ds = cs(d.el);
        if (!(alpha(ds.backgroundColor) > 0.03 || (ds.backgroundImage && ds.backgroundImage !== 'none') || (ds.boxShadow && ds.boxShadow !== 'none'))) continue;
        if ((d.r.b - d.r.t) * (d.r.r - d.r.l) > 0.6 * s.h * (s.r - s.l) || !A.bx.some((x) => d.el.contains(x.el))) continue;
        E.t = Math.min(E.t, d.r.t); E.b = Math.max(E.b, d.r.b);
      }
      const f = lay ? 1 : E ? (E.b - E.t) / s.h : 0;
      const v = f >= 0.55 ? 'PASS' : f >= 0.4 ? 'WARN' : 'FAIL';
      if (v !== 'PASS') fOff.push(off(s.el, secR(s), E ? `the content fills ${pct(f)}% of the section's height (${px(E.b - E.t)} of ${px(s.h)}px): 55% or more (40% WARN)` : `the section shows no content: its content fills 0% of its ${px(s.h)}px (55% or more)`, { sev: v, d: (0.55 - f) * 100, ref: E ? [cbox(c, E.t, E.b)] : [] }));
      fv = worst([fv, v]);
    }
    T.push(test('T-fill', fv, fOff));
    // T-dividers, over every element (a 1px rule is under 2x2 and never reaches the rendered list): no <hr>, and no
    // border-top or border-bottom of 1px or more on an element 90% of the container wide with content boxes above and
    // below it in its section; repeated same-tag-and-class siblings are exempt, and so is the one rule above
    // footer.closing's legal row (the lowest such rule inside the closing)
    const dOff = [], closeCand = [];
    for (const el of allEls) {
      if (el instanceof SVGElement) continue;
      const z = secIdx(el);
      if (z < 0 || el === S[z].el || inFixed(el, S[z].el) || !visible(el) || srOnly(el)) continue;
      const r = inter(rectOf(el), clipFor(el));
      if (wd(r) < 1 || ht(r) < 0.5) continue;
      if (TU(el) === 'HR') { dOff.push(off(el, r, 'a rule (<hr>) between the section\'s content: sections and their parts are told apart by air and ground, not lines')); continue; }
      if (el === S[z].wrap) continue;
      const st = cs(el);
      const line = (side) => parseFloat(st['border' + side + 'Width']) >= 1 && !/none|hidden/.test(st['border' + side + 'Style']) && alpha(st['border' + side + 'Color']) > 0.01;
      const bt = line('Top'), bb = line('Bottom');
      if (!bt && !bb) continue;
      // a divider is a bare line: a box with a side border (left or right, however thin), a rounded corner, a ground of its
      // own, a shadow, or that is a card, frame, panel, figure or form box itself, is a box, never a rule (the kit's .card and
      // .frame carry a 1px border all round, and a bordered card stacked full width on a phone is still a card)
      if (line('Left') || line('Right') || ['TopLeft', 'TopRight', 'BottomLeft', 'BottomRight'].some((c) => parseFloat(st['border' + c + 'Radius']) > 0) || alpha(st.backgroundColor) > 0.01 || (st.backgroundImage && st.backgroundImage !== 'none') || st.boxShadow !== 'none') continue;
      // a line drawn inside (or on) a picture, a UI mock, a frame or a card (a toolbar's edge, a table row in a mock) is part
      // of that drawing, not a rule between the section's parts
      if (el.closest('.frame, .card, .panel, figure, fieldset, [data-ui], .ui, [data-ui-loop], [data-m-loop], [data-visual], [data-diagram], [data-big-scene]')) continue;
      // the hairline over the hero's docked foot or facts (heroes.json: editorial, statement, photo, word) is the hero's own
      if (S[z].isHero) continue;
      const cw = C(z).r - C(z).l;
      if (wd(r) < 0.9 * cw) continue;
      const bx = boxesBySec[z];
      const divides = (y, ownAbove) => bx.some((x) => (ownAbove || !el.contains(x.el)) && x.r.b <= y + 1) && bx.some((x) => (!ownAbove || !el.contains(x.el)) && x.r.t >= y - 1);
      const dt = bt && divides(r.t, false), db = bb && divides(r.b, true);
      if (!dt && !db) continue;
      if (el.parentElement && [...el.parentElement.children].some((c) => c !== el && sameKind(c, el))) continue;
      const o = off(el, { l: r.l, r: r.r, t: dt ? r.t - 1 : r.b - 1, b: dt ? r.t + 1 : r.b + 1 }, `a ${dt ? 'top' : 'bottom'} border across ${Math.round((wd(r) / cw) * 100)}% of the container, between the section's content: sections and their parts are told apart by air and ground, not lines`);
      if (S[z].isClosing) closeCand.push({ o, t: r.t }); else dOff.push(o);
    }
    closeCand.sort((a, b) => a.t - b.t);
    for (const c of closeCand.slice(0, -1)) dOff.push(c.o);
    T.push(test('T-dividers', dOff.length ? 'FAIL' : 'PASS', dOff));
    return T;
  });

  // ---- SR-4 the views test: a screen shows one section
  run('SR-4', () => {
    const T = [];
    const peekIv = S.map((s) => [[s.top, s.bottom]]), contIv = S.map(() => []);
    for (const b of boxes) if (typeof b.z === 'number') { peekIv[b.z].push([b.r.t, b.r.b]); contIv[b.z].push([b.r.t, b.r.b]); }
    for (const d of decorated) if (typeof d.z === 'number') peekIv[d.z].push([d.r.t, d.r.b]);
    for (const it of rendered) if (typeof it.z === 'number' && it.layer) peekIv[it.z].push([it.r.t, it.r.b]);
    const peekM = peekIv.map(merge), contM = contIv.map(merge);
    // the part of section i's peek intervals inside [a, b], as a full-width band
    const bandIn = (i, a, b) => { const iv = peekM[i].filter(([p, q2]) => q2 > a && p < b); if (!iv.length) return null; return { l: SX, r: SX + W, t: Math.max(a, Math.min(...iv.map((x) => x[0]))), b: Math.min(b, Math.max(...iv.map((x) => x[1]))) }; };
    const views = new Map();
    const addView = (y, kind) => { y = Math.round(Math.min(maxY, Math.max(0, y))); const v = views.get(y); if (v) v.kinds.push(kind); else views.set(y, { y, kinds: [kind] }); };
    for (let k = 0; k <= Math.max(0, Math.floor((sh - H) / H)); k++) addView(k * H, 'stride ' + k);
    S.forEach((s, i) => { addView(s.top, 'the top of section ' + (i + 1)); if (s.h > H + 8) addView(s.bottom - H + barH, 'the bottom of section ' + (i + 1)); });
    const vOff = [];
    let nWarn = 0, nFail = 0, nViews = 0;
    for (const v of [...views.values()].sort((a, b) => a.y - b.y)) {
      nViews++;
      const a = v.y + V[0], b = v.y + V[1];
      const peeks = peekM.map((m) => lenIn(m, a, b));
      let owner = 0; peeks.forEach((p, i) => { if (p > peeks[owner]) owner = i; });
      let maxOther = 0, maxSec = -1;
      peeks.forEach((p, i) => { if (i !== owner && p > maxOther) { maxOther = p; maxSec = i; } });
      const headIn = heads.filter((h) => h.z !== owner && h.r.t >= a - 0.5 && h.r.b <= b + 0.5);
      const contShow = contM.map((m, i) => ({ i, px: lenIn(m, a, b) })).filter((x) => x.px > 24);
      // other sections peek 8px at most PASS, 9-24 WARN, over 24 FAIL; another section's heading whole inside V, or
      // the content of two sections over 24px each, FAIL
      let verdict = maxOther <= 8 ? 'PASS' : maxOther <= 24 ? 'WARN' : 'FAIL';
      const why = [];
      if (maxOther > 8) why.push(`${px(maxOther)}px of section ${maxSec + 1}`);
      if (headIn.length) { verdict = 'FAIL'; why.push(`the heading of section ${headIn[0].z + 1} whole`); }
      if (contShow.length >= 2) { verdict = 'FAIL'; why.push(`the content of ${contShow.length} sections, over 24px each`); }
      if (verdict === 'WARN') nWarn++;
      if (verdict === 'FAIL') nFail++;
      if (verdict === 'PASS') continue;
      const who = headIn.length ? headIn[0].z : maxSec >= 0 ? maxSec : contShow.find((x) => x.i !== owner)?.i ?? owner;
      const red = headIn.length ? headIn[0].r : (bandIn(who, a, b) || { l: SX, r: SX + W, t: a, b });
      const mine = bandIn(owner, a, b);
      vOff.push(off(headIn.length ? headIn[0].el : S[who].el, red, `the screen at scroll ${v.y}px (${v.kinds[0]}) shows ${why.join(' and ')} beside section ${owner + 1}: a screen shows one section (another may peek 8px, 24px WARN)`, { sev: verdict, d: maxOther, at: v.y, ref: mine ? [box(mine)] : [], name: `scroll ${v.y}px` }));
    }
    // a page of 8 sections or fewer counts its WARN screens: two or more FAIL; a longer page FAILs over 10% of them
    let pv = 'PASS';
    if (nFail) pv = 'FAIL';
    else if (nWarn) pv = S.length <= 8 ? (nWarn >= 2 ? 'FAIL' : 'WARN') : (nWarn / nViews <= 0.1 ? 'WARN' : 'FAIL');
    if (pv === 'FAIL') for (const o of vOff) if (o.sev === 'WARN') { o.sev = 'FAIL'; o.msg += ` (${nWarn} of ${nViews} screens show a peek: ${S.length <= 8 ? 'two or more on a page of 8 sections or fewer' : 'over 10% of them'} FAIL)`; }
    T.push(test('T-views', pv, vOff));
    // T-dom: no non-section in <main>; no band (80% of the section wide or more, 48px tall, a ground of its own,
    // holding the h2 or intro, or at a desktop width only text and controls); pre, .frame and [data-visual] never are
    const dOff = [];
    if (main) for (const c of main.children) if (okChild(c) && TU(c) !== 'SECTION') dOff.push(off(c, null, `a <${c.tagName.toLowerCase()}> sits directly in <main>: every part of <main> is a <section>`));
    const effBg = (el) => { for (let e = el; e; e = e.parentElement) { const c = cs(e).backgroundColor; if (alpha(c) > 0.01) return c; } return 'rgb(255, 255, 255)'; };
    for (const s of S) {
      const secBg = effBg(s.el), sw = s.r - s.l;
      const h2 = [...s.el.querySelectorAll('h2')].find((e) => visible(e));
      const intro = [...s.el.querySelectorAll('p')].find((p) => visible(p) && !anyRowItem(p, s.i) && !inRowOrSplit(p, s.i));
      for (const it of rendered) {
        if (it.z !== s.i || it.layer) continue;
        const el = it.el;
        if (TU(el) === 'PRE' || el.closest('.frame, [data-visual]')) continue;
        if (wd(it.raw) < 0.8 * sw || ht(it.raw) < 48) continue;
        // a frame filled by its photograph or film (the film hero's cinema frame, its words in a box on it) is a picture
        if ([...el.querySelectorAll('img, video, picture, canvas')].some((m) => { const mr = rectOf(m); return wd(mr) * ht(mr) >= 0.6 * wd(it.raw) * ht(it.raw); })) continue;
        const st = cs(el), bgc = st.backgroundColor;
        const ground = (alpha(bgc) > 0.01 && bgc !== secBg) || /gradient/.test(st.backgroundImage || '');
        if (!ground) continue;
        let why = null;
        if ((h2 && el.contains(h2)) || (intro && el.contains(intro))) why = 'holds the heading or the intro';
        else if (!phone && !inRowOrSplit(el, s.i) && !el.querySelector('img, video, svg, canvas, picture') && !boxesBySec[s.i].some((b) => b.kind === 'bg' && el.contains(b.el)) && textUnion.size && [...el.querySelectorAll('*')].concat([el]).some((e) => textUnion.has(e))) why = 'holds only text';
        if (why) dOff.push(off(el, it.raw, `a band: a box ${Math.round((wd(it.raw) / sw) * 100)}% of the section wide on a ground of its own that ${why}: the section's own ground is the band`, { ref: [box(secR(s))] }));
      }
    }
    T.push(test('T-dom', dOff.length ? 'FAIL' : 'PASS', dOff));
    return T;
  });

  // ---- SR-5 one heading per screen
  run('SR-5', () => {
    const T = [], off1 = [];
    // T1: at most one h2 a section, none in the hero
    for (const s of S) {
      const h2s = [...s.el.querySelectorAll('h2')].filter((e) => visible(e) && !srOnly(e));
      if ((s.isHero && h2s.length) || h2s.length > 1) off1.push(off(s.isHero ? h2s[0] : h2s[1], null, s.isHero ? `the hero holds an h2 (${h2s.length}): its heading is the h1, and an h2 opens the next section` : `the section holds ${h2s.length} h2 headings: one per section, first in its .wrap`, { ref: s.isHero ? [] : [box(rectOf(h2s[0]))] }));
    }
    T.push(test('T1', off1.length ? 'FAIL' : 'PASS', off1));
    // T2: the share of 50px scroll positions with section headings of two sections whole inside V; the hero's h1 aside
    const counted = heads.filter((h) => !(h.z === 0 && h.tag === 'h1'));
    let n = 0, hits = 0, first = null;
    const at = [];
    for (let y = 0; y <= maxY + 0.01; y += 50) {
      n++;
      const a = y + V[0], b = y + V[1];
      const inV = counted.filter((h) => h.r.t >= a - 0.5 && h.r.b <= b + 0.5);
      const secs = [...new Set(inV.map((h) => h.z))];
      if (secs.length >= 2) { hits++; if (at.length < 4) at.push(y); if (!first) { const h1 = inV[0], h2 = inV.find((h) => h.z !== h1.z); first = { y, h1, h2 }; } }
    }
    const share = n ? hits / n : 0, lim = phone ? 0.05 : 0.03;
    T.push(test('T2', share <= lim + 1e-9 ? 'PASS' : 'FAIL', share <= lim + 1e-9 || !first ? [] : [off(first.h2.el, first.h2.r, `headings of two sections show whole on one screen at ${hits} of ${n} scroll positions (${rnd(share * 100)}%; at scroll ${at.join(', ')}px), here with ${q(first.h1.el)}: at most ${lim * 100}% on a ${phone ? 'phone' : 'desktop'}`, { ref: [box(first.h1.r)], at: first.y })]));
    return T;
  });

  // ---- SR-6 one container, equal margins, one or two left lines, nothing outside the container lines
  run('SR-6', () => {
    const T = [];
    // a tablet (above the phone rules, under 1024px) keeps the system's own gutter, read from the page (--gut: 48px from 640 to
    // 1023 in system.css), not a constant: the margin is that gutter up to 120px; a page that declares none keeps 64-120px
    const gutTok = (() => { try { const g = parseFloat(getComputedStyle(de).getPropertyValue('--gut')); return g >= 32 && g < 64 ? g : 0; } catch (e) { return 0; } })();
    const lim = phone ? [16, 24] : W < 1024 && gutTok ? [gutTok, 120] : [64, 120];
    const ref = pageCtn;
    // T1-margins: the container's left equal on every section and the header (2px), right = W - left (2px), the
    // left margin 64-120px (16-24px on a phone)
    const mOff = [];
    const checkEdge = (what, c, el, t, b) => {
      if (!c) return;
      const lm = c.l - SX, rm = SX + W - c.r, probs = [];
      if (Math.abs(c.l - ref.l) > 2) probs.push(`the page's container starts at ${px(ref.l - SX)}px`);
      if (Math.abs(lm - rm) > 2) probs.push(`${px(lm)} and ${px(rm)}px are not one margin`);
      if (lm < lim[0] - 0.5 || lm > lim[1] + 0.5) probs.push(`the margin is ${lim[0]}-${lim[1]}px at ${W}px`);
      if (probs.length) mOff.push(off(el, { l: c.l, r: c.r, t, b: Math.min(b, t + 0.6 * H) }, `${what} runs ${px(lm)}px from the left and ${px(rm)}px from the right${c.src === 'wrap' ? '' : ' (read from its outermost blocks: no .wrap)'}: ${probs.join('; ')} (one container, equal margins, 2px either way)`, { d: Math.max(Math.abs(c.l - ref.l), Math.abs(lm - rm), lim[0] - lm, lm - lim[1]), ref: [cbox(ref, t, Math.min(b, t + 0.6 * H))] }));
    };
    if (header) {
      const hr = rectOf(header);
      checkEdge("the nav's content", headerCtn, header, hr.t, hr.b);
      if (headerEdges && headerWrap) {
        const hw = rectOf(headerWrap);
        if (Math.abs(headerEdges.l - hw.l) > 2 || Math.abs(headerEdges.r - hw.r) > 2) mOff.push(off(header, { l: headerEdges.l, r: headerEdges.r, t: hr.t, b: hr.b }, `the nav's first box starts at ${px(headerEdges.l - SX)}px and its last ends at ${px(headerEdges.r - SX)}px, not on its .wrap at ${px(hw.l - SX)}-${px(hw.r - SX)}px`, { ref: [cbox(hw, hr.t, hr.b)], at: 0 }));
      }
    }
    S.forEach((s, i) => checkEdge(`the content of section ${i + 1}`, ctns[i], s.el, s.top, s.bottom));
    T.push(test('T1-margins', mOff.length ? 'FAIL' : 'PASS', mOff));
    // T1-structure: the page shell, one in-flow .wrap a section, every other child a valid layer, the hero's and the
    // closing's .wrap children
    const sOff = [];
    for (const c of body.children) {
      if (SKIPTAG.test(TU(c)) || !visible(c)) continue;
      const r = c.getBoundingClientRect(); if (r.width * r.height === 0) continue;
      if (!c.matches('header.nav, main, footer.closing, nav.actionbar')) sOff.push(off(c, null, `a <${c.tagName.toLowerCase()}> at the top of the page, outside header.nav, main, footer.closing and nav.actionbar`));
    }
    for (const s of S) {
      const kids = [...s.el.children].filter((k) => !SKIPTAG.test(TU(k)) && visible(k) && !srOnly(k));
      const inflow = kids.filter((k) => !/absolute|fixed/.test(cs(k).position) && !picImg(k));
      const wraps = inflow.filter((k) => k.classList.contains('wrap'));
      if (wraps.length !== 1 || inflow.length !== 1) sOff.push(off(s.el, { l: s.l, r: s.r, t: s.top, b: Math.min(s.bottom, s.top + 0.6 * H) }, `the section needs exactly one in-flow child .wrap (it has ${inflow.length} in-flow child${inflow.length === 1 ? '' : 'ren'}, ${wraps.length} .wrap)`));
      let heroLayers = 0;
      for (const k of kids) {
        if (inflow.includes(k)) continue;
        if (s.isHero) heroLayers++;
        const probs = layerProblems(k, s);
        if (probs.length) sOff.push(off(k, null, `a child of section ${s.i + 1} beside its .wrap is no valid background layer: ${probs.join('; ')}`, { ref: [box(secR(s))] }));
      }
      if (heroLayers > 1) sOff.push(off(s.el, null, `the hero holds ${heroLayers} background layers: one at most`, { at: 0 }));
      if (s.wrap && kids.length > wraps.length) { const z = parseInt(cs(s.wrap).zIndex, 10); if (!(z >= 1)) sOff.push(off(s.wrap, null, `the .wrap has z-index ${cs(s.wrap).zIndex} beside a layer: 1 or more`)); }
      if (s.isHero && s.wrap) {
        const wk = [...s.wrap.children].filter((k) => !SKIPTAG.test(TU(k)) && visible(k));
        const ht2 = wk.filter((k) => k.classList.contains('hero-text'));
        if (ht2.length !== 1 || wk.length - ht2.length > 1) sOff.push(off(s.wrap, null, `the hero's .wrap holds ${wk.length} children, ${ht2.length} of them .hero-text: one .hero-text and at most one strip`, { at: 0 }));
      }
      if (s.el.matches('footer.closing') && s.wrap) {
        const wk = [...s.wrap.children].filter((k) => !SKIPTAG.test(TU(k)) && visible(k));
        if (wk.length !== 2) sOff.push(off(s.wrap, null, `footer.closing > .wrap holds ${wk.length} children: exactly two (the call, then the legal row)`));
      }
    }
    T.push(test('T1-structure', sOff.length ? 'FAIL' : 'PASS', sOff));
    // T2-containment: content boxes and boxed elements within the container, 2px (clip-aware); layers, sections, the
    // header and the action bar boxes exempt
    const cOff = [];
    const t2 = (el, z, r, kind) => {
      if (typeof z === 'number' && layerOf(el)) return;
      if (el === header || el === actionbar || bleedPic(el, r)) return;
      const c = C(z);
      const zone = typeof z === 'number' ? `section ${z + 1}` : z === 'H' ? 'the nav' : 'the action bar';
      if (r.l < c.l - 2 || r.r > c.r + 2) cOff.push(off(el, r, `${kind === 'boxed' ? 'a box' : q(el)} runs ${px(r.l - SX)}-${px(r.r - SX)}px, outside the container lines of ${zone} at ${px(c.l - SX)}-${px(c.r - SX)}px: full width is for background layers and grounds only`, { d: Math.max(c.l - r.l, r.r - c.r), ref: [cbox(c, r.t, r.b)] }));
    };
    for (const b of boxes) t2(b.el, b.z, b.r, b.kind);
    for (const d of decorated) t2(d.el, d.z, d.r, 'boxed');
    T.push(test('T2-containment', cOff.length ? 'FAIL' : 'PASS', cOff));
    // T3 left lines and T4 alignment: the leftmost block text on its visual row (inside each split column), exempting
    // controls, table cells, button-like links, row items past the first, cards, footer links and small boxes
    const TEXTTAG = /^(P|H1|H2|H3|H4|H5|H6|LI|BLOCKQUOTE|FIGCAPTION|DT|DD|LABEL)$/;
    const tested = [], aOff = [], lOff = [];
    // the hero's own text frame (layout-v4.md section 4, heroes.json): the centred hero sets its words on the page axis,
    // and a box hero (film, photo) sets them in a solid box of its own, padded; that text is measured against the axis or
    // the box's padding, never the container's left line
    const c0 = C(0);
    const centredOn = (el, r) => /center/.test(cs(el).textAlign) && Math.abs((r.l + r.r) / 2 - (c0.l + c0.r) / 2) <= 2;
    const heroH1 = rendered.find((it) => it.z === 0 && TU(it.el) === 'H1');
    const heroCentred = !!heroH1 && centredOn(heroH1.el, heroH1.r);
    // (the box is the one that holds the h1: the words' box, never a drawn window or a card in the hero's picture)
    // only a box over a picture is a box hero (film, photo: a photograph, poster or video under the box, or the section's
    // own background image); a box on a plain ground is measured like any other text
    const picUnder = (b) => {
      const r = rectOf(b);
      if (/url\(/.test(cs(S[0].el).backgroundImage)) return rectOf(S[0].el);
      for (const m of S[0].el.querySelectorAll('img, picture, video, canvas')) { if (b.contains(m)) continue; const p = rectOf(m); if (p.l <= r.l + 2 && p.r >= r.r - 2 && p.t <= r.t + 2 && p.b >= r.b - 2) return p; }
      return null;
    };
    const heroBoxMemo = new Map();
    const heroBox = (el) => {
      if (secIdx(el) !== 0 || !heroH1 || el.closest('[data-ui], .ui, [data-ui-loop], [data-m-loop], [data-diagram], [role="img"], [aria-hidden="true"]')) return null;
      for (let e = el.parentElement; e && e !== S[0].el && e !== S[0].wrap && e !== body; e = e.parentElement) if (boxed(e) && !layerOf(e) && innerBox(e).l > c0.l + 2) {
        if (!e.contains(heroH1.el)) return null;
        if (!heroBoxMemo.has(e)) heroBoxMemo.set(e, picUnder(e));
        return heroBoxMemo.get(e) ? e : null;
      }
      return null;
    };
    // the box itself stands on the grid: its left edge on the container's left or a split line, its right edge on the
    // container's right, or centred on the page axis, 2px either way; or set into the picture it stands on by 48px at
    // most when that picture runs on the container's lines or bleeds (the film's words box inside its poster frame)
    { const hb = heroH1 && heroBox(heroH1.el);
      if (hb) {
        const br = rectOf(hb), kx = kLines(c0).map((k) => k.x), pic = heroBoxMemo.get(hb);
        const inL = !!pic && (Math.abs(pic.l - c0.l) <= 2 || pic.l <= SX + 1) && br.l - Math.max(pic.l, c0.l) >= -2 && br.l - Math.max(pic.l, c0.l) <= 48;
        const inR = !!pic && (Math.abs(pic.r - c0.r) <= 2 || pic.r >= SX + W - 1) && Math.min(pic.r, c0.r) - br.r >= -2 && Math.min(pic.r, c0.r) - br.r <= 48;
        const onGrid = inL || inR || Math.abs(br.l - c0.l) <= 2 || Math.abs(br.r - c0.r) <= 2 || kx.some((x) => Math.abs(br.l - x) <= 2) || Math.abs((br.l + br.r) / 2 - (c0.l + c0.r) / 2) <= 2;
        if (!onGrid) lOff.push(off(hb, br, `the hero's box starts ${px(Math.abs(br.l - c0.l))}px ${br.l > c0.l ? 'right' : 'left'} of the container's left, on no column line: the box starts on the container's left or a split line (x ${kx.map((x) => px(x - SX)).join(', ')}), ends on its right, or is centred`, { d: Math.abs(br.l - c0.l), ref: [lineX(c0.l, br.t, br.b)] }));
      }
    }
    for (const it of rendered) {
      if (typeof it.z !== 'number') continue;
      const el = it.el, tag = TU(el), z = it.z, c = C(z), cw = c.r - c.l;
      if (!(TEXTTAG.test(tag) || (cs(el).display === 'block' && hasDirectText(el)))) continue;
      if (!contentAnc.has(el)) continue;
      let ex = null;
      if (z === 0 && heroCentred && centredOn(el, it.r)) ex = 'the centred hero';
      if (!ex && z === 0 && !el.closest('button, a, select, textarea, input')) {
        const hb = heroBox(el);
        if (hb) {
          ex = "the hero's box";
          const dx = firstLeft(el) - innerBox(hb).l;
          if (Math.abs(dx) > 2 && !/center|right|end/.test(cs(el).textAlign)) lOff.push(off(el, it.r, `${q(el)} starts ${px(Math.abs(dx))}px ${dx > 0 ? 'right' : 'left'} of the hero box's padding: the words in a box start on its inner left line, 2px either way`, { d: Math.abs(dx), ref: [lineX(innerBox(hb).l, it.r.t, it.r.b)] }));
        }
      }
      if (el.closest('button, select, textarea, input, td, th, caption')) ex = 'control or table cell';
      // "buttons, inline-block or flex links": a block link counts only when it is button-like (class or role, or its own fill or border)
      if (!ex) { const a = el.closest('a'); if (a && S[z].el.contains(a) && (/inline-block|flex|grid/.test(cs(a).display) || a.matches('.btn, .button, [role=button]') || boxed(a))) ex = 'button or inline-block / flex link'; }
      if (!ex) ex = rowExempt(el, z);
      if (!ex && splitCard(el, z)) ex = 'card (split column)';
      if (!ex && inFooterLinks(el, z)) ex = 'footer links';
      if (!ex) for (let e = el; e && e !== S[z].el; e = e.parentElement) { if (e !== el && boxed(e) && wd(rectOf(e)) <= 0.5 * cw) { ex = 'small boxed element'; break; } }
      // a drawn mock's words and a card laid over a picture (a map's address card) set their own lines; a list item
      // whose words follow its icon starts at the icon (seen on a test page)
      if (!ex && el.closest('[data-ui], .ui, [data-ui-loop], [data-m-loop], [data-diagram]')) ex = 'drawn mock';
      if (!ex) for (let e = el.parentElement; e && e !== S[z].el; e = e.parentElement) { if (boxed(e) && cs(e).position === 'absolute') { ex = 'card over a picture'; break; } }
      if (!ex && tag === 'LI' && el.querySelector(':scope > svg, :scope > img, :scope > i, :scope > [class*="icon"], :scope > [class*="check"]')) ex = 'list item with an icon';
      // (the kit's .checks list draws its tick as the item's ::before, a grid column of its own)
      if (!ex && tag === 'LI') { const p = getComputedStyle(el, '::before'); if (p.content !== 'none' && p.content !== 'normal' && parseFloat(p.width) > 0) ex = 'list item with an icon'; }
      if (ex) continue;
      const er = it.r;
      const scope = scopeOf(el, z);
      const leftmost = !boxesBySec[z].some((b) => b.el !== el && !el.contains(b.el) && !b.el.contains(el) && (scope === S[z].el || scope.contains(b.el)) &&
        Math.min(b.r.b, er.b) - Math.max(b.r.t, er.t) >= 4 && b.r.r <= er.l + 2 && b.r.l < er.l - 2);
      if (!leftmost) continue;
      // T4 is about the tested containers (leftmost on their row), not every text box
      const ta = cs(el).textAlign;
      if (wd(er) > 0.5 * cw && /center|right|end/.test(ta)) aOff.push(off(el, er, `${q(el)} is set ${ta === 'center' ? 'centred' : 'to the right'} across ${px(wd(er))}px, over half the ${px(cw)}px container: text that wide is set left`, { d: wd(er) - 0.5 * cw, ref: [cbox(c, er.t, er.b)] }));
      const fl = firstLeft(el);
      tested.push({ el, z, x: fl, dx: fl - c.l, r: er });
    }
    const kl = kLines(ref).map((k) => ({ k: k.k, dx: k.x - ref.l }));
    const lineRows = clusterBy(tested, (t) => t.dx, 4).map((c) => {
      const k = kl.find((q2) => Math.abs(c.center - q2.dx) <= 2);
      return { x: ref.l + c.center, dx: c.center, n: c.n, line: Math.abs(c.center) <= 2 ? 'wrap.left' : k ? 'split line k=' + k.k : 'extra', items: c.items };
    });
    const kRows = lineRows.filter((r) => r.line.startsWith('split'));
    const allowed = kl.map((k) => px(ref.l + k.dx - SX)).join(', ');
    const lineOff =(r, msg, d) => { const t0 = r.items[0]; const more = r.items.slice(1, 4).map((t) => q(t.el)).join(', '); return off(t0.el, t0.r, msg + (more ? ` (also ${more})` : ''), { d, ref: [lineX(ref.l, t0.r.t, t0.r.b)], name: `x ${px(r.x - SX)}` }); };
    for (const r of lineRows) if (r.line === 'extra') lOff.push(lineOff(r, `${r.n} text block${r.n > 1 ? 's start' : ' starts'} on a left line at x ${px(r.x - SX)}, ${px(r.dx)}px from the container's left: text starts on the container's left, or on one split line (x ${allowed})`, Math.abs(r.dx)));
    if (kRows.length > 1) for (const r of kRows.slice(1)) lOff.push(lineOff(r, `${r.n} text block${r.n > 1 ? 's start' : ' starts'} on a second split line at x ${px(r.x - SX)}, the first at x ${px(kRows[0].x - SX)}: one split line on the page`, Math.abs(r.x - kRows[0].x)));
    for (const it of rendered) {
      if (typeof it.z !== 'number' || !/^H[12]$/.test(TU(it.el))) continue;
      // the centred hero's h1 stands on the page axis; a box hero's on its box's padding (told above)
      if (it.z === 0 && ((heroCentred && centredOn(it.el, it.r)) || heroBox(it.el))) continue;
      const dx = firstLeft(it.el) - C(it.z).l;
      if (Math.abs(dx) > 2) lOff.push(off(it.el, it.r, `the ${TU(it.el).toLowerCase()} starts ${px(Math.abs(dx))}px ${dx > 0 ? 'right' : 'left'} of the container's left: every h1 and h2 starts on it, 2px either way`, { d: Math.abs(dx), ref: [lineX(C(it.z).l, it.r.t, it.r.b)] }));
    }
    T.push(test('T3-left-lines', lOff.length ? 'FAIL' : 'PASS', lOff));
    T.push(test('T4-alignment', aOff.length ? 'FAIL' : 'PASS', aOff));
    // T5-overflow: no sideways page scroll
    const sw = de.scrollWidth, cwd = de.clientWidth, bsw = document.scrollingElement.scrollWidth;
    const ov = Math.max(sw, bsw) - cwd;
    const ovOff = ov <= 0 ? [] : rendered.filter((it) => !it.layer && it.raw.r > SX + cwd + 0.5).sort((a, b) => b.raw.r - a.raw.r).slice(0, 6)
      .map((it) => off(it.el, it.raw, `the page scrolls sideways (${Math.max(sw, bsw)}px wide on a ${cwd}px screen): ${q(it.el)} ends at ${px(it.raw.r - SX)}px`, { d: it.raw.r - SX - cwd }));
    if (ov > 0 && !ovOff.length) ovOff.push(off(body, null, `the page scrolls sideways: ${Math.max(sw, bsw)}px wide on a ${cwd}px screen`, { doc: null, text: '' }));
    T.push(test('T5-overflow', ov <= 0 ? 'PASS' : 'FAIL', ovOff));
    // T6-right-edges: an img, video, canvas, svg or boxed block over half the container wide (the outermost, not in a
    // row or split) runs from the container's left line to its right line, 2px either way
    const eOff = [], t6seen = [];
    for (const it of rendered) {
      if (typeof it.z !== 'number' || it.layer || bleedPic(it.el, it.r)) continue;
      const el = it.el, z = it.z, c = C(z), cw = c.r - c.l;
      if (el === S[z].wrap) continue;
      // a product render is measured by its frame, as the boxes are (its still and canvas are parts of it)
      const prod = el.closest('[data-product]');
      if (prod && prod !== el) continue;
      if (!(/^(IMG|VIDEO|CANVAS|SVG)$/.test(TU(el)) || boxed(el) || prod === el)) continue;
      if (wd(it.r) <= 0.5 * cw || inRowOrSplit(el, z)) continue;
      if (t6seen.some((p) => p.contains(el))) continue;
      t6seen.push(el);
      if (Math.abs(it.r.l - c.l) > 2 || Math.abs(it.r.r - c.r) > 2) eOff.push(off(el, it.r, `${/^(IMG|VIDEO|CANVAS|SVG)$/.test(TU(el)) ? `a <${el.tagName.toLowerCase()}>` : 'a box'} over half the container wide runs ${px(it.r.l - SX)}-${px(it.r.r - SX)}px, not on the container's lines at ${px(c.l - SX)}-${px(c.r - SX)}px`, { d: Math.max(Math.abs(it.r.l - c.l), Math.abs(it.r.r - c.r)), ref: [cbox(c, it.r.t, it.r.b)] }));
    }
    T.push(test('T6-right-edges', eOff.length ? 'FAIL' : 'PASS', eOff));
    return T;
  });

  // ---- SR-7 card rows on the container lines
  run('SR-7', () => {
    const T = [], rOff = [];
    // T-rows: first.left and last.right within 2px of the container lines (a nested row: its column), heights within
    // 2px (footer link columns: edges only)
    for (const row of rows) {
      const f = row.items[0], l = row.items[row.items.length - 1];
      const line = row.nested ? "its column's" : "the container's";
      const probs = [];
      if (Math.abs(f.r.l - row.ref.l) > 2) probs.push(`its first item starts at ${px(f.r.l - SX)}px, ${line} left line at ${px(row.ref.l - SX)}px`);
      if (Math.abs(l.r.r - row.ref.r) > 2) probs.push(`its last item ends at ${px(l.r.r - SX)}px, ${line} right line at ${px(row.ref.r - SX)}px`);
      const hs = row.items.map((x) => ht(x.r));
      if (row.kinds) {
        for (const [k, what] of [['t', 'text groups'], ['p', 'photographs']]) {
          const kh = hs.filter((h, i) => row.kinds[i] === k);
          if (kh.length > 1 && Math.max(...kh) - Math.min(...kh) > 2) probs.push(`its ${what} beside each other are ${kh.map(px).join('/')}px tall, not one height`);
        }
      } else if (!row.footer && Math.max(...hs) - Math.min(...hs) > 2) probs.push(`its items are ${hs.map(px).join('/')}px tall, not one height`);
      if (!probs.length) continue;
      const t = Math.min(...row.items.map((x) => x.r.t)), b = Math.max(...row.items.map((x) => x.r.b));
      rOff.push(off(row.G.el, { l: f.r.l, r: l.r.r, t, b }, `a row of ${row.items.length} items: ${probs.join('; ')} (2px either way)`, { d: Math.max(Math.abs(f.r.l - row.ref.l), Math.abs(l.r.r - row.ref.r), row.footer || row.kinds ? 0 : Math.max(...hs) - Math.min(...hs)), ref: [cbox(row.ref, t, b)] }));
    }
    T.push(test('T-rows', rOff.length ? 'FAIL' : 'PASS', rOff));
    // T-overflow: no overflow-x auto or scroll scroller (pre and code in .wrap exempt); a clipped carousel matches the
    // container and shows whole cards only
    const oOff = [];
    for (const el of allEls) {
      if (!visible(el)) continue;
      const s = cs(el), extra = el.scrollWidth - el.clientWidth;
      if (extra <= 2) continue;
      if (/auto|scroll/.test(s.overflowX)) {
        if (/^(PRE|CODE)$/.test(TU(el)) && el.closest('.wrap')) continue;
        oOff.push(off(el, null, `a sideways scroller: ${extra}px of it hidden behind overflow-x: ${s.overflowX}`, { d: extra }));
      } else if (/hidden|clip/.test(s.overflowX) && s.display !== 'inline') {
        let items = inFlowKids(el);
        if (items.length === 1) items = inFlowKids(items[0]);
        if (items.length < 2) continue;
        const bx = inter(rectOf(el), ownClip(el) || INF);
        if (!items.some((k) => rectOf(k).r > bx.r + 1 || rectOf(k).l < bx.l - 1)) continue;
        const z = secIdx(el), c = C(z >= 0 ? z : 'H');
        const probs = [];
        if (Math.abs(bx.l - c.l) > 2 || Math.abs(bx.r - c.r) > 2) probs.push(`its window runs ${px(bx.l - SX)}-${px(bx.r - SX)}px, not on the container at ${px(c.l - SX)}-${px(c.r - SX)}px`);
        const partly = items.filter((k) => { const r = rectOf(k), v = inter(r, bx); return wd(v) > 0 && wd(r) - wd(v) > 2; });
        if (partly.length) probs.push(`${partly.length} item${partly.length > 1 ? 's' : ''} cut at rest`);
        if (probs.length) oOff.push(off(el, bx, `a clipped carousel: ${probs.join('; ')}`, { ref: [cbox(c, bx.t, bx.b)] }));
      }
    }
    T.push(test('T-overflow', oOff.length ? 'FAIL' : 'PASS', oOff));
    // T-clipped-cards: no row item partly clipped by an ancestor
    const pOff = [];
    for (const el of [...new Set(rows.flatMap((r) => r.items.map((x) => x.el)))]) {
      const raw = rectOf(el), v = inter(raw, clipFor(el));
      if (wd(v) > 0 && ht(v) > 0 && (wd(raw) - wd(v) > 2 || ht(raw) - ht(v) > 2)) pOff.push(off(el, raw, `a row item is cut by a frame round it: ${px(wd(v))} x ${px(ht(v))}px of its ${px(wd(raw))} x ${px(ht(raw))}px shows`, { d: Math.max(wd(raw) - wd(v), ht(raw) - ht(v)), ref: [box(v)] }));
    }
    T.push(test('T-clipped-cards', pOff.length ? 'FAIL' : 'PASS', pOff));
    // T-right: no content box's right past wrap.right + 2px (layers exempt)
    const xOff = [];
    for (const b of boxes) { if (typeof b.z !== 'number' || bleedPic(b.el, b.r)) continue; const c = C(b.z); if (b.r.r > c.r + 2) xOff.push(off(b.el, b.r, `${q(b.el)} ends at ${px(b.r.r - SX)}px, past the container's right line at ${px(c.r - SX)}px`, { d: b.r.r - c.r, ref: [lineX(c.r, b.r.t, b.r.b)] })); }
    T.push(test('T-right', xOff.length ? 'FAIL' : 'PASS', xOff));
    return T;
  });

  // ---- SR-8 splits: one pair, text left, top-aligned (nested splits aside)
  run('SR-8', () => {
    const T = [];
    const top = splits.filter((s) => !s.nested);
    const place = pageKind === 'place';
    const mOff = [], oOff = [], pOff = [], eOff = [];
    // a line of text starts at its block's top when the block trims its leading (text-box: trim-start cap: the h1's
    // capitals on the picture's top line, heroes.json) or sets it under 1: the glyph box above that is no content
    const blockOf = (el) => { let e = el; while (e && e !== body && /^inline/.test(cs(e).display)) e = e.parentElement; return e; };
    const topOf = (b) => { if (b.kind !== 'text') return b.r.t; const bt = rectOf(blockOf(b.el)).t; return bt > b.r.t && bt < b.r.b ? bt : b.r.t; };
    // a column that holds no measured box (a picture column of aria-hidden stills) is measured by its own box
    const ownBox = (col) => { const r = rectOf(col); return wd(r) >= 48 && ht(r) >= 48 ? r : null; };
    const firstBox = (col) => {
      const cand = [];
      for (const b of boxes) if (col.contains(b.el)) cand.push({ el: b.el, r: { ...b.r, t: topOf(b) }, kind: b.kind });
      for (const d of decorated) if (d.el === col || col.contains(d.el)) cand.push({ el: d.el, r: d.r, kind: 'boxed' });
      if (!cand.length) { const r = ownBox(col); return r ? { t: r.t, at: [{ el: col, r, kind: 'column' }] } : null; }
      const t = Math.min(...cand.map((c) => c.r.t));
      return { t, at: cand.filter((c) => c.r.t <= t + 2) };
    };
    const span = (col) => { const bx = boxes.filter((b) => col.contains(b.el)); if (!bx.length) { const r = ownBox(col); return r ? { t: r.t, b: r.b } : null; } return { t: Math.min(...bx.map(topOf)), b: Math.max(...bx.map((b) => b.r.b)) }; };
    let pairX = null;
    for (const sp of top) {
      const c = C(sp.z), cw = c.r - c.l;
      const L = sp.left.el, Rt = sp.right.el, lr = sp.left.r, rr = sp.right.r;
      const fL = firstBox(L), fR = firstBox(Rt);
      const tops = fL && fR ? Math.abs(fL.t - fR.t) : null;
      const sL = span(L), sR = span(Rt);
      const cen = sL && sR ? Math.abs((sL.t + sL.b) / 2 - (sR.t + sR.b) / 2) : null;
      const isTop = tops != null && tops <= 8, isCen = cen != null && cen <= 8;
      const mode = isTop && isCen ? 'both' : isTop ? 'top' : isCen ? 'centre' : 'none';
      const lFirst = boxes.filter((b) => L.contains(b.el));
      const lt = lFirst.length ? Math.min(...lFirst.map((b) => b.r.t)) : null;
      const orient = lt != null && lFirst.some((b) => b.kind === 'text' && b.r.t <= lt + 2) ? 'text-left' : 'text-right';
      const ks = (place ? [6] : [5, 6, 7]).map((k) => ({ k, x: c.l + (k * (cw + 24)) / 12 }));
      const kHit = ks.find((k) => Math.abs(rr.l - k.x) <= 2);
      const gr = rectOf(sp.G.el), cols = [box(lr), box(rr)];
      // T-mode: the tops of the two columns' first boxes agree within 8px (merged CK-33: a centred split FAILs)
      if (!(mode === 'top' || mode === 'both')) mOff.push(off(sp.G.el, gr, `the two columns of the split start ${px(tops)}px apart at the top${mode === 'centre' ? ' (centred on each other)' : ''}: a split's columns are top-aligned, 8px either way`, { d: tops ?? 0, ref: cols }));
      // T-orientation: text left on every split
      if (orient !== 'text-left') oOff.push(off(sp.G.el, gr, "the split's left column starts with a picture or a box, not text: text left, the visual right, on every split", { ref: cols }));
      // T-pair: one pair: the right column's x the same on every split (2px), on wrap.left + k*(w+24)/12 (k 5, 6 or 7;
      // a place page 6), the left column ending at x - 24
      const probs = [];
      if (pairX == null) pairX = rr.l;
      else if (Math.abs(rr.l - pairX) > 2) probs.push(`its right column starts at x ${px(rr.l - SX)}, the first split's at ${px(pairX - SX)}`);
      if (!kHit) probs.push(`its right column starts at x ${px(rr.l - SX)}, on none of the split lines ${ks.map((k) => `${px(k.x - SX)} (k=${k.k})`).join(', ')}`);
      // the left column ends 24px before the right one, or one column earlier on that column's end: the kit's splits set
      // their words on span-5 beside a visual on span-6 start-7 (heroes.json split and collage, the layout demos' sections)
      else if (Math.abs(lr.r - (kHit.x - 24)) > 2 && Math.abs(lr.r - (kHit.x - 24 - (cw + 24) / 12)) > 2) probs.push(`its left column ends at ${px(lr.r - SX)}px, not 24px before the right one (${px(kHit.x - 24 - SX)}px) or a column before it (${px(kHit.x - 24 - (cw + 24) / 12 - SX)}px)`);
      if (probs.length) pOff.push(off(sp.G.el, gr, `the split's columns are off the page's one pair of lines: ${probs.join('; ')}`, { d: Math.min(...ks.map((k) => Math.abs(rr.l - k.x))), ref: [lineX(kHit ? kHit.x : (pairX ?? rr.l), gr.t, gr.b)] }));
      // T-edges: the left item on wrap.left, the right item on wrap.right, 2px either way
      const ep = [];
      if (Math.abs(lr.l - c.l) > 2) ep.push(`its left column starts at ${px(lr.l - SX)}px, the container's left at ${px(c.l - SX)}px`);
      if (Math.abs(rr.r - c.r) > 2) ep.push(`its right column ends at ${px(rr.r - SX)}px, the container's right at ${px(c.r - SX)}px`);
      if (ep.length) eOff.push(off(sp.G.el, gr, `the split does not run edge to edge on the container: ${ep.join('; ')}`, { d: Math.max(Math.abs(lr.l - c.l), Math.abs(rr.r - c.r)), ref: [cbox(c, gr.t, gr.b)] }));
    }
    T.push(test('T-mode', mOff.length ? 'FAIL' : 'PASS', mOff));
    T.push(test('T-orientation', oOff.length ? 'FAIL' : 'PASS', oOff));
    T.push(test('T-pair', pOff.length ? 'FAIL' : 'PASS', pOff));
    T.push(test('T-edges', eOff.length ? 'FAIL' : 'PASS', eOff));
    return T;
  });

  harness.rows = rows.length;
  harness.splits = splits.length;
  harness.headings = heads.length;
  return { harness, tests, status };
}

// ---------------------------------------------------------------- the expansion pass, in the page (serialised)
// every details opened and every [aria-expanded=false] and [role=tab] in main clicked once with element.click() (no
// pointer, wheel or focus events; a link that leaves the page and a submit are held), and every moment a child of main
// or the page's height changed recorded with the control that did it
async function expandAll() {
  const root = document.querySelector('main') || document.body;
  const selOf = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ') || (el && el.tagName ? el.tagName.toLowerCase() : 'main');
  };
  const kids = () => [...root.children].filter((e) => !/^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT|LINK|META)$/i.test(e.tagName));
  const heights = () => kids().map((e) => Math.round(e.getBoundingClientRect().height * 10) / 10);
  const box = (e) => { const r = e.getBoundingClientRect(); return { left: Math.round(r.left), top: Math.round(r.top + scrollY), width: Math.max(2, Math.round(r.width)), height: Math.max(2, Math.round(r.height)) }; };
  let prev = { h: heights(), sh: document.scrollingElement.scrollHeight };
  const changes = [];
  let count = 0;
  const check = (c) => {
    const now = { h: heights(), sh: document.scrollingElement.scrollHeight };
    if (now.h.length !== prev.h.length || now.h.some((x, i) => Math.abs(x - prev.h[i]) > 1) || Math.abs(now.sh - prev.sh) > 1) {
      count++;
      const els = kids();
      const parts = now.h.length !== prev.h.length ? [] : now.h.map((x, i) => (Math.abs(x - prev.h[i]) > 1 ? { sel: selOf(els[i]), from: prev.h[i], to: x } : null)).filter(Boolean);
      if (changes.length < 25) changes.push({ sel: c ? selOf(c) : (parts[0] ? parts[0].sel : selOf(root)), text: c ? (c.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30) : '', settled: !c, doc: c && c.getBoundingClientRect().height > 0 ? box(c) : null, parts, sh: [prev.sh, now.sh] });
    }
    prev = now;
  };
  document.addEventListener('click', (e) => { const a = e.target && e.target.closest && e.target.closest('a[href]'); if (a && !/^#/.test(a.getAttribute('href'))) e.preventDefault(); }, true);
  document.addEventListener('submit', (e) => e.preventDefault(), true);
  let opened = 0, clicked = 0;
  for (const d of [...root.querySelectorAll('details')]) if (!d.open) { d.open = true; opened++; check(d.querySelector('summary') || d); }
  for (const c of [...root.querySelectorAll('[aria-expanded="false"], [role="tab"]')]) {
    if (c.disabled || c.getAttribute('aria-disabled') === 'true') continue;
    c.click(); clicked++;
    await new Promise((r) => setTimeout(r, 120));
    check(c);
  }
  await new Promise((r) => setTimeout(r, 400));
  check(null);
  window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
  await new Promise((r) => setTimeout(r, 300));
  return { opened, clicked, changes, changeCount: count };
}

// ---------------------------------------------------------------- findings: rules to checks, fixes, grouping, crops
const CHECK_OF = { 'SR-1': 'hero-screen', 'SR-2': 'section-height', 'SR-3': 'section-air', 'SR-4': 'one-section', 'SR-5': 'one-heading', 'SR-6': 'container-edges', 'SR-7': 'row-lines', 'SR-8': 'split-pair' };
// one line of fix per SR test (the check's own fix stands for a test without one)
const TEST_FIX = {
  'SR-1 T1': 'make the hero exactly one screen (height: 100svh, its content fitted inside), never taller or shorter',
  'SR-1 T2': 'end the hero at the fold so nothing of the next section shows at load (hero height: 100svh)',
  'SR-1 T3': "fit the hero's content inside the hero's box: shorten the text or the picture, never let it spill",
  'SR-1 T4': "keep the hero's content between the nav and 24px above the fold (and the action bar): shorten the picture or the text; a docked strip 96px at most",
  'SR-1 T5': "keep the hero's background layer inside the hero (position: absolute; inset: 0 in the section)",
  'SR-2 T-height': 'set the section to one screen or two (height: calc(var(--h,1) * 100vh), --h 1 or 2) and cut or split its content to fit',
  'SR-2 T-grid': 'make every section above it exactly one or two screens tall, so this one starts on a whole screen',
  'SR-2 T-fit': "fit the content above the section's bottom padding (--padb), or make it two screens (.g2) in two groups",
  'SR-2 T-total': 'keep a place page at 3 to 6 screens: merge a short block into the section above, or cut a section',
  'SR-2 T-fit-expanded': 'show answers and panels open and size the section for its open content, or make it two screens (.g2)',
  'SR-2 T-grid-expanded': 'size each section for its content with every answer and tab open, so the tops below stay on whole screens',
  'SR-2 T-snap': 'take scroll-snap-type off (html, body and every scroller): sections are one or two screens by height and padding, never snapped',
  'SR-2 T-height-change': "show every answer and panel open from the start (no accordion, no tabs that resize), so nothing changes a section's height after load",
  'SR-3 T-gap': "keep 128-480px of air between the content of neighbouring sections (112-420px on a phone): the sections' padding (--padt, --padb)",
  'SR-3 T-fill': 'fill the section to 55%: more content, a picture or a background layer, or merge it into the section above as its last block',
  'SR-3 T-dividers': 'take the rule out: sections and their parts are parted by their ground and the air between them',
  'SR-4 T-views': 'make each section exactly one screen or two, so a screen shows one section and no neighbour peeks',
  'SR-4 T-dom': 'put every block of <main> in a <section>, and give a band its own section instead of a ground inside one',
  'SR-5 T1': 'give each section one h2, first in its .wrap, and the hero only its h1',
  'SR-5 T2': 'make the sections one screen tall so their headings sit a screen apart and two never share one',
  'SR-6 T1-margins': 'use one container on every section and the nav (.wrap): one margin left and right, 64-120px on a desktop, 16-24px on a phone',
  'SR-6 T1-structure': 'build the page as header.nav, a main of sections (each one in-flow .wrap plus background layers) and footer.closing',
  'SR-6 T2-containment': 'keep it inside the container lines (.wrap): full width is for background layers and grounds only',
  'SR-6 T3-left-lines': "start the text on the container's left, or on the one split line every split shares",
  'SR-6 T4-alignment': 'set the text left (text-align: start)',
  'SR-6 T5-overflow': 'take the sideways scroll away: nothing wider than the screen (overflow-x: clip on the part that spills)',
  'SR-6 T6-right-edges': "run the picture or box from the container's left line to its right line, or put it in a row or a split",
  'SR-7 T-rows': "start the row's first item on the container's left line and end its last on the right line, every item one height",
  'SR-7 T-overflow': 'show every item inside the container, or stack them: no sideways scroller, no half-cut carousel',
  'SR-7 T-clipped-cards': 'show the row item whole: no frame cutting it',
  'SR-7 T-right': "end it at the container's right line",
  'SR-8 T-mode': 'top-align both columns of the split (align-items: start)',
  'SR-8 T-orientation': 'put the text in the left column and the visual in the right, on every split',
  'SR-8 T-pair': "start every split's right column on one shared line (wrap.left + k x (width + 24) / 12, k 5, 6 or 7; 6 on a place page) and end the left one 24px before it",
  'SR-8 T-edges': "run the split from the container's left line to its right line",
};
// a short name for each SR test, for the note that names a test left without a place among a check's 8
const TEST_NAME = {
  'SR-1 T1': 'the hero off the fold', 'SR-1 T2': 'the next section on the first screen', 'SR-1 T3': "content outside the hero's box",
  'SR-1 T4': "hero content past its content line", 'SR-1 T5': "the hero's layer outside the hero",
  'SR-2 T-height': 'sections not one screen or two', 'SR-2 T-grid': 'section tops off the screen grid', 'SR-2 T-fit': 'content past the bottom padding',
  'SR-2 T-total': "the place page's length", 'SR-2 T-snap': 'scroll snapping', 'SR-2 T-fit-expanded': 'open answers and tabs past the bottom padding',
  'SR-2 T-grid-expanded': 'tops off the grid with every answer open', 'SR-2 T-height-change': 'heights that change on a click',
  'SR-3 T-gap': 'air between sections', 'SR-3 T-fill': 'sections mostly empty', 'SR-3 T-dividers': 'divider rules',
  'SR-4 T-views': 'screens showing two sections', 'SR-4 T-dom': 'blocks of <main> that are no section, and bands',
  'SR-5 T1': 'extra h2 headings', 'SR-5 T2': 'two headings on one screen',
  'SR-6 T1-margins': 'unequal or wrong margins', 'SR-6 T1-structure': 'the page shell', 'SR-6 T2-containment': 'parts past the container lines',
  'SR-6 T3-left-lines': 'text off the left lines', 'SR-6 T4-alignment': 'wide text centred', 'SR-6 T5-overflow': 'sideways scroll',
  'SR-6 T6-right-edges': 'wide pictures and boxes off the container lines',
  'SR-7 T-rows': 'rows off the container lines', 'SR-7 T-overflow': 'sideways scrollers and cut carousels', 'SR-7 T-clipped-cards': 'cut row items',
  'SR-7 T-right': 'content past the right line',
  'SR-8 T-mode': 'splits not top-aligned', 'SR-8 T-orientation': 'splits with the visual on the left', 'SR-8 T-pair': "splits off the page's one pair of lines",
  'SR-8 T-edges': 'splits not edge to edge',
};
// the tests that read where a part sits on the screen: a part moving as it is read is told there as a WARN. A section's
// height, its grid top, the page shell, sideways scroll and a place page's length are facts of the layout and stay FAIL
// (as rhythm-check.mjs tells them)
const MOVABLE = new Set(['SR-1 T2', 'SR-1 T4', 'SR-4 T-views', 'SR-5 T2', 'SR-6 T2-containment', 'SR-6 T3-left-lines', 'SR-6 T4-alignment', 'SR-6 T6-right-edges', 'SR-7 T-rows', 'SR-7 T-right', 'SR-8 T-mode', 'SR-8 T-orientation', 'SR-8 T-pair', 'SR-8 T-edges']);
const MOVES = {
  moving: ' (it was moving as it was read: told as a WARN, look at it at rest)',
  held: ' (it sits in a part held on screen as the page scrolls: told as a WARN)',
  scene: ' (it is in a scroll scene: told as a WARN)',
};
const SEV = (a, b) => (a.sev === b.sev ? 0 : a.sev === 'FAIL' ? -1 : 1);
// worst first: FAIL before WARN, then the furthest outside its band (an offender with no distance keeps its page place)
const worstFirst = (a, b) => SEV(a, b) || (b.d || 0) - (a.d || 0);
const nameOf = (f) => f.name || (f.text ? `"${f.text.slice(0, 24)}"` : f.sel);

// the probe's tests become findings. A test tells its offenders worst first, three at most, the others named in the
// third; a check's 8 places a width go round its tests (one from every FAIL test, then every WARN test, then a second
// round, then a third), so no failing test goes untold, and a test left without a place is named with its count
function findingsOf(tests, width) {
  const per = new Map();
  for (const t of tests) {
    if (t.verdict === 'PASS' || t.verdict === 'ERROR') continue;
    const check = CHECK_OF[t.rule]; if (!check) continue;
    const key = `${t.rule} ${t.id}`, movable = MOVABLE.has(key);
    const offs = t.offenders && t.offenders.length ? t.offenders : [{ sel: 'body', text: '', doc: null, msg: `${TEST_NAME[key] || key} at ${width}px` }];
    const rows = offs.map((o) => {
      let sev = o.sev || t.verdict, msg = o.msg;
      if (sev === 'FAIL' && o.moving && movable) { sev = 'WARN'; msg += MOVES[o.moving] || ''; }
      return { check, sev, id: 0, sel: o.sel, text: o.text || '', msg, fix: TEST_FIX[key] || fixes[check], rule: key, doc: o.doc || null, ref: o.ref || [], at: o.at, name: o.name, d: o.d };
    });
    // the air between sections: every gap out of the band in one message, top to bottom (the numbers are short, and
    // the one nearest the band would otherwise be the one left out)
    const gaps = t.id === 'T-gap' && rows.length > 1 ? rows.map(nameOf) : null;
    rows.sort(worstFirst);
    if (gaps) rows[0].msg += ` (every gap out of the band at ${width}px, top to bottom: ${gaps.join(', ')})`;
    if (!per.has(check)) per.set(check, []);
    per.get(check).push({ key, rows, more: t.more || 0, sev: rows[0].sev, gaps: !!gaps });
  }
  const out = [];
  for (const list of per.values()) {
    list.sort(SEV);
    const kept = new Map(list.map((e) => [e, []]));
    let n = 0;
    for (let round = 0; round < 3 && n < 8; round++) for (const e of list) { if (n >= 8) break; if (e.rows[round]) { kept.get(e).push(e.rows[round]); n++; } }
    const left = [];
    let leftN = 0;
    for (const e of list) {
      const k = kept.get(e), rest = e.rows.length - k.length + e.more;
      if (!k.length) { left.push(`${TEST_NAME[e.key] || e.key} ${rest}`); leftN += rest; continue; }
      if (rest && !e.gaps) { const names = e.rows.slice(k.length, k.length + 3).map(nameOf); k[k.length - 1].more = ` (and ${rest} more like it${names.length ? ': ' + names.join(', ') : ''})`; }
    }
    const flat = list.flatMap((e) => kept.get(e));
    if (left.length) flat[flat.length - 1].more = (flat[flat.length - 1].more || '') + ` (and ${leftN} more of this check at ${width}px: ${left.join(', ')})`;
    for (const f of flat) { f.msg = `${f.msg}${f.more || ''} (${f.rule.split(' ')[0]})`; delete f.more; out.push(f); }
  }
  return out;
}

// a width the module could not read: one WARN a check on body, since the check would otherwise read PASS, and the
// host's not-checked list when it gives the hook (ctx.notChecked(ids, why))
const NOT_MEASURED_FIX = 'make the page load and lay out at this width (the probe error says what stopped it), then run the check again';
function notMeasured(ctx, why, ids = checks.map((c) => c.id)) {
  const msg = `not measured at ${ctx.width}px: ${why}`;
  if (typeof ctx.notChecked === 'function') { try { ctx.notChecked(ids, msg); } catch (e) { ctx.errors.push(`rhythm notChecked: ${e.message}`); } }
  return ids.map((check) => ({ check, sev: 'WARN', id: 0, sel: 'body', text: '', msg, fix: NOT_MEASURED_FIX }));
}

// scroll the probe's tab (Lenis-aware through window.__cc when it is there) and give back where it landed
const scrollExpr = (y) => `Promise.resolve(window.__cc && window.__cc.scrollTo ? window.__cc.scrollTo(${Math.round(y)}) : window.scrollTo({ top: ${Math.round(y)}, left: 0, behavior: 'instant' })).then(() => Math.round(window.scrollY))`;
// a page box on a screen shot at scroll sy, clamped to the screen; a box off the screen is no box (null)
function vrect(b, sy, vw, vh, ref) {
  const l = Math.max(0, Math.min(vw - 2, b.left)), r = Math.max(l + 2, Math.min(vw, b.left + b.width));
  let t = b.top - sy, bt = t + b.height;
  if (bt < 0 || t > vh) return null;
  t = Math.max(0, t); bt = Math.min(vh, bt);
  if (bt - t < 2) { t = Math.min(t, vh - 2); bt = t + 2; }
  return Object.assign({ left: Math.round(l), top: Math.round(t), width: Math.round(r - l), height: Math.round(bt - t) }, ref ? { ref: true } : {});
}
// each finding with a box gets a crop from a screen this module shoots: the screen its 'at' names, else one centred on
// the element and what it is measured against (a tall element: its top under the nav); one shot serves every finding
// it shows whole; at most 16 shots and 40 crops a width, and under --quick one crop a check
async function cropAll(ctx, tab, rows, harness, cnt) {
  const vw = ctx.width, vh = ctx.height, navH = harness.navH || 0, maxY = Math.max(0, (harness.scrollHeight || vh) - vh);
  const shots = [], done = new Set();
  for (const f of [...rows].sort(SEV)) {
    if (!f.doc || cnt.n >= 40 || (ctx.quick && done.has(f.check))) continue;
    const all = [f.doc, ...f.ref];
    const top = Math.min(...all.map((b) => b.top)), bottom = Math.max(...all.map((b) => b.top + b.height)), tall = bottom - top;
    let y = f.at != null ? f.at : tall <= vh - navH - 32 ? top - navH - (vh - navH - tall) / 2 : f.doc.top - navH - 24;
    y = Math.round(Math.max(0, Math.min(maxY, y)));
    let s = shots.find((x) => Math.abs(x.y - y) <= 2 || (f.at == null && f.doc.top >= x.sy + navH && f.doc.top + f.doc.height <= x.sy + vh));
    if (!s) {
      if (shots.length >= 16) continue;
      await ctx.safe('rhythm scroll', () => tab.eval(scrollExpr(y)));
      await ctx.sleep(300);
      // where the page came to rest, read just before the shot (a snapping page or a late scroll library moves after
      // the call returns)
      const sy = await ctx.safe('rhythm scroll', () => tab.eval('Math.round(window.scrollY)'));
      const b64 = await ctx.safe('rhythm shot', () => tab.shot());
      if (!b64) continue;
      s = { y, sy: Number.isFinite(sy) ? sy : y, b64 };
      shots.push(s);
    }
    const red = vrect(f.doc, s.sy, vw, vh, false);
    if (!red) continue;
    f.rects = [red, ...f.ref.map((b) => vrect(b, s.sy, vw, vh, true)).filter(Boolean)];
    await ctx.safe('rhythm crop', () => ctx.crop(s.b64, f, `${ctx.width}-rhythm-${String(++cnt.n).padStart(2, '0')}-${f.check}.jpg`));
    done.add(f.check);
  }
}
// the module's own fields come off before the host sees a finding (rule stays: the SR test, for the host's filters)
const strip = ({ doc, ref, at, name, d, more, ...f }) => f;

// the page loaded as rhythm-check.mjs loads it: scroll-behavior:auto (and no snapping), one pass down a screen at a time
// so lazy parts arrive, up to 3 s for pictures, back to the top; then running finite animations given 3 s to end (an
// addition: the original does not wait; skipped under --quick) and the fonts awaited once more, so the read is of the
// settled font (a web font swapped in late moves every line under it)
async function prepare(tab, ctx) {
  await tab.eval("(() => { const s = document.createElement('style'); s.textContent = 'html,body{scroll-behavior:auto !important;scroll-snap-type:none !important}'; (document.head || document.documentElement).appendChild(s); return 1; })()");
  let y = 0;
  for (let i = 0; i < 80; i++) {
    const sh = await tab.eval('document.scrollingElement.scrollHeight');
    if (y >= sh) break;
    await tab.eval(scrollExpr(y));
    await ctx.sleep(250);
    y += ctx.height;
  }
  await tab.eval(scrollExpr(await tab.eval('document.scrollingElement.scrollHeight')));
  await ctx.sleep(300);
  await tab.eval("(() => { const pending = [...document.images].filter((i) => !i.complete); return Promise.race([Promise.all(pending.map((i) => new Promise((r) => { i.addEventListener('load', r, { once: true }); i.addEventListener('error', r, { once: true }); }))), new Promise((r) => setTimeout(r, 3000))]).then(() => pending.length); })()", 15000);
  await tab.eval(scrollExpr(0));
  await ctx.sleep(700);
  if (!ctx.quick) await tab.eval("new Promise((res) => { const t0 = performance.now(); const tick = () => { const n = document.getAnimations().filter((a) => a.playState === 'running' && a.effect && a.effect.getComputedTiming().iterations !== Infinity).length; if (!n || performance.now() - t0 > 3000) res(n); else setTimeout(tick, 150); }; tick(); })", 10000).catch(() => 0);
  const fonts = await tab.eval("document.fonts ? Promise.race([document.fonts.ready.then(() => document.fonts.status), new Promise((r) => setTimeout(() => r(document.fonts.status), 5000))]) : 'loaded'", 15000).catch(() => 'unknown');
  if (fonts !== 'loaded') ctx.errors.push(`rhythm: the web fonts were still ${fonts} at ${ctx.width}px after 5 s: lines may move once they arrive`);
}

const readExpr = (ctx, desktop, only) => `(${measure.toString()})(${JSON.stringify({ width: ctx.width, height: ctx.height, desktop, only })})`;

// the expansion pass on the same tab, after the first read was cropped: SR-2 read again at the top as the baseline (so
// a height the crops' scrolling changed, a reveal, a counter or a lazy block, is not taken for one a click changed),
// then everything opened, SR-2's fit and grid read again, and every height a click changed (CK-06: FAIL any section
// height change)
async function expansion(ctx, tab) {
  await tab.eval(scrollExpr(0));
  await ctx.sleep(300);
  const base = await tab.eval(readExpr(ctx, null, ['SR-2']), 90000);
  if (!base || base.abort) throw new Error(`the read before opening failed${base && base.abort ? ': ' + base.abort : ''}`);
  const info = await tab.eval(`(${expandAll.toString()})()`, 60000);
  const r2 = await tab.eval(readExpr(ctx, null, ['SR-2']), 90000);
  if (!r2 || r2.abort) throw new Error(`the read after opening failed${r2 && r2.abort ? ': ' + r2.abort : ''}`);
  const tests = [];
  for (const tid of ['T-fit', 'T-grid']) {
    const t = r2.tests.find((x) => x.rule === 'SR-2' && x.id === tid);
    if (!t || t.verdict === 'ERROR') { ctx.errors.push(`rhythm SR-2 ${tid}: not read after the answers and tabs were opened${t ? ` (${t.msg})` : ''}`); continue; }
    tests.push({ ...t, id: tid + '-expanded', offenders: t.offenders.map((o) => ({ ...o, msg: `with every answer and tab open, ${o.msg}` })) });
  }
  const a = base.harness.sections, b = r2.harness.sections, diffs = [];
  const still = ": nothing in a section may change its height after load";
  if (a.length !== b.length) diffs.push({ sel: 'main', text: '', doc: null, msg: `opening every answer and tab changes the number of sections from ${a.length} to ${b.length}${still}` });
  else a.forEach((s, i) => { if (Math.abs(s.h - b[i].h) > 1 || Math.abs(s.top - b[i].top) > 1) diffs.push({ sel: b[i].sel, text: b[i].text, doc: b[i].doc, d: Math.abs(s.h - b[i].h), msg: `with every answer and tab open the section is ${Math.round(b[i].h)}px tall, not ${Math.round(s.h)}px${Math.abs(s.top - b[i].top) > 1 ? `, and starts at ${Math.round(b[i].top)}px, not ${Math.round(s.top)}px` : ''}${still}` }); });
  for (const c of info.changes) {
    const what = c.parts.length ? c.parts.slice(0, 3).map((p) => `${p.sel} from ${Math.round(p.from)} to ${Math.round(p.to)}px`).join(', ') : `the page's height from ${c.sh[0]} to ${c.sh[1]}px`;
    diffs.push({ sel: c.sel, text: c.text, doc: c.doc, name: c.text ? `"${c.text.slice(0, 24)}"` : c.sel, msg: c.settled ? `after every answer and tab was opened the page kept changing: ${what}${still}` : `opening ${c.text ? `"${c.text}"` : 'it'} changes ${what}${still}` });
  }
  tests.push({ rule: 'SR-2', id: 'T-height-change', verdict: diffs.length ? 'FAIL' : 'PASS', offenders: diffs, more: Math.max(0, info.changeCount - info.changes.length) });
  ctx.log(`expansion: ${info.opened} details opened, ${info.clicked} controls clicked, ${info.changeCount} height changes`);
  return { rows: findingsOf(tests, ctx.width), harness: r2.harness };
}

// row and card status read at the widest desktop width, kept by DOM node on the phone (per page, for this process: the
// desktop width has to run before the phone in the same run)
const DESK = new Map();

async function run(ctx) {
  // between the two rule sets: the host emulates a touch phone below 700px, and the phone rules stop at 640px
  if (ctx.width > 640 && ctx.width < 700) {
    const why = `not checked at ${ctx.width}px: the phone rules run to 640px and the desktop rules from 700px (--rhythm-widths takes 1440-like or 390-like widths)`;
    ctx.errors.push(`rhythm: ${why}`);
    if (typeof ctx.notChecked === 'function') { try { ctx.notChecked(checks.map((c) => c.id), why); } catch {} }
    return [];
  }
  const phone = ctx.width <= 640;
  const F = [], cnt = { n: 0 };
  let lap = Date.now();
  const time = (what) => { const now = Date.now(); ctx.log(`${what} ${((now - lap) / 1000).toFixed(1)} s`); lap = now; };
  const cut = (e) => String((e && e.message) || e).replace(/^page: (Error: )?/, '').slice(0, 140);
  const tab = await ctx.safe('rhythm tab', () => ctx.openTab());
  if (!tab) return notMeasured(ctx, 'no tab could be opened (see the probe error)');
  try {
    try {
      await tab.send('Emulation.setScrollbarsHidden', { hidden: true }).catch(() => {});
      await tab.send('Page.bringToFront').catch(() => {});
      await tab.goto(ctx.url);
      await tab.eval('document.fonts ? Promise.race([document.fonts.ready.then(() => 1), new Promise((r) => setTimeout(r, 5000))]) : 1', 15000).catch(() => {});
      await ctx.waitReady(tab);
      await ctx.sleep(1500);
      await ctx.safe('rhythm lib', () => ctx.loadLib(tab));
      // one screen is exactly ctx.height (900 at 1440x900, 844 at 390x844, as shoot.mjs cuts its tiles): put the tab back on it
      // when the browser reports another height (a phone's emulated toolbar), before anything is measured
      if ((await ctx.safe('rhythm height', () => tab.eval('window.innerHeight'))) !== ctx.height) {
        await ctx.safe('rhythm height', () => tab.send('Emulation.setDeviceMetricsOverride', { width: ctx.width, height: ctx.height, deviceScaleFactor: 1, mobile: ctx.mobile !== undefined ? ctx.mobile : ctx.width < 700 }));
        await ctx.sleep(400);
      }
      await prepare(tab, ctx);
    } catch (e) {
      ctx.errors.push(`rhythm load: ${cut(e)}`);
      return notMeasured(ctx, `the page did not load (${cut(e)})`);
    }
    time('load');
    // (a tablet keeps them too: the wider layout decides what a row, a split and a card are)
    const desk = phone || ctx.width < 1024 ? ((DESK.get(ctx.url) || {}).width > ctx.width ? DESK.get(ctx.url).status : null) : null;
    if (phone && !desk) ctx.errors.push(`rhythm: row and card status read at ${ctx.width}px: no desktop read earlier in this run (run 1440 before ${ctx.width} in one run to judge rows and cards as at the desktop)`);
    let res;
    try { res = await tab.eval(readExpr(ctx, desk, null), 90000); } catch (e) {
      ctx.errors.push(`rhythm: ${cut(e)}`);
      return notMeasured(ctx, `the read failed (${cut(e)})`);
    }
    time('measure');
    if (res && res.abort) {
      ctx.errors.push(`rhythm: ${res.abort}`);
      // a page with no viewport meta tag is drawn 980px wide and shrunk on a phone: that is the fault, the rest unread
      if (res.noViewport) return [{ check: 'container-edges', sev: 'FAIL', id: 0, sel: 'head', text: '', rule: 'SR-6 viewport', msg: `the page has no viewport meta tag: on a ${ctx.width}px screen it lays out ${res.W}px wide and is drawn shrunk to ${Math.round((ctx.width / res.W) * 100)}%, every margin, line and letter with it (SR-6)`, fix: 'add <meta name="viewport" content="width=device-width, initial-scale=1"> to the head' }, ...notMeasured(ctx, res.abort, checks.map((c) => c.id).filter((c) => c !== 'container-edges'))];
      return notMeasured(ctx, res.abort);
    }
    if (!res || !res.harness || !Array.isArray(res.tests)) return notMeasured(ctx, 'the read gave nothing back');
    if (!phone && !(DESK.get(ctx.url)?.width > ctx.width)) DESK.set(ctx.url, { width: ctx.width, status: res.status });
    const broken = [];
    for (const t of res.tests) if (t.verdict === 'ERROR') { ctx.errors.push(`rhythm ${t.rule}: ${t.msg}`); broken.push(CHECK_OF[t.rule]); }
    const h = res.harness;
    ctx.log(`${h.W}x${h.H}: nav ${h.navH}px, bar ${h.barH}px, ${h.sections.length} sections, ${h.screens} screens, container ${h.container ? `${h.container.left}-${h.container.right} (${h.container.src})` : 'none'}, ${h.rows || 0} rows, ${h.splits || 0} splits${h.notes.length ? '; ' + h.notes.join('; ') : ''}`);
    const rows = findingsOf(res.tests, ctx.width);
    await cropAll(ctx, tab, rows, h, cnt);
    time('crops');
    F.push(...rows);
    // a rule that broke as it was read is not measured at this width
    if (broken.length) F.push(...notMeasured(ctx, 'its rule broke as it was read (see the probe error)', [...new Set(broken.filter(Boolean))]));
    // the expansion pass: only when the page has something to open, never under --quick or --no-rhythm-expand
    if (!ctx.quick && !ctx.flags['no-rhythm-expand'] && h.expandables && h.sections.length && res.tests.some((t) => t.rule === 'SR-2' && t.verdict !== 'ERROR')) {
      let ex = null;
      try { ex = await expansion(ctx, tab); } catch (e) {
        ctx.errors.push(`rhythm expansion: ${cut(e)}`);
        F.push(...notMeasured(ctx, `with every answer and tab open (${cut(e)})`, ['section-height']));
      }
      if (ex) { await cropAll(ctx, tab, ex.rows, ex.harness, cnt); F.push(...ex.rows); }
      time('expansion');
    }
  } finally {
    await tab.close();
  }
  return F.map(strip);
}
  return { id, phase, checks, fixes, summary, flags, quick, when, run };
})();

// ---------------------------------------------------------------- motion-hooks: the motion layer's own marks (MO)
const motionMod = (() => {
// a page that marks <html data-motion> without motion.css (or loads motion.css without the mark) answers nothing on
// hover; a count that is no number, or counts up a year or a price; a card loop outside the 2.5-4 s cycle ("a bit faster and repeating"). Read once, at the first width wider than a phone (a phone holds loops still).
const id = 'motion-hooks';
const phase = 'width';
const checks = [
  { id: 'motion-layer', sev: 'FAIL', what: '<html data-motion> without motion.css (FAIL), or motion.css without data-motion (WARN)' },
  { id: 'count-text', sev: 'FAIL', what: 'a [data-m-count] holding no number, or a year or a price' },
  { id: 'loop-cycle', sev: 'FAIL', what: 'a card loop ([data-m-loop], a fragment loop [data-ui-loop], the pulses of a [data-diagram]) cycling over 4 s (FAIL) or under 2.5 s (WARN)' },
];
const fixes = {
  'motion-layer': 'link assets/motion/motion.css after cards.css and keep data-motion on <html> (both, or neither)',
  'count-text': 'put data-m-count only on a plain figure (a count, a share, a time): never on a year, a price or words',
  'loop-cycle': 'set the loop\'s cycle to 2.5-4 s (--m-cycle) with every keyframe on it, repeating',
};
const summary = [
  '  motion     motion-layer (<html data-motion> without motion.css FAIL, motion.css without it WARN), count-text (a',
  '             [data-m-count] holding no number, a year or a price, FAIL), loop-cycle (a [data-m-loop], [data-ui-loop] or',
  '             [data-diagram] pulse cycle over 4 s FAIL, under 2.5 s WARN: the card loops run 2.5-4 s and repeat)',
].join('\n');
const flags = [];
const quick = true;
const when = (ctx) => ctx.width >= 700;
// in the page: the mark, the stylesheet, every count and every loop with its longest repeating animation
function probe() {
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += ':nth-of-type(' + (same.indexOf(e) + 1) + ')'; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const doc = (el) => { const r = el.getBoundingClientRect(); return { left: Math.round(Math.max(0, r.left)), top: Math.round(r.top + scrollY), width: Math.round(Math.max(2, r.width)), height: Math.round(Math.max(2, r.height)) }; };
  const marked = document.documentElement.hasAttribute('data-motion');
  let css = false;
  for (const sh of document.styleSheets) {
    if (/\/motion\.css(?:[?#]|$)/.test(sh.href || '')) { css = true; break; }
    try { for (const r of sh.cssRules) if (/\[data-motion\]/.test(r.selectorText || r.conditionText || (r.cssText || '').slice(0, 200))) { css = true; break; } } catch (e) { /* another origin */ }
    if (css) break;
  }
  const counts = [...document.querySelectorAll('[data-m-count]')].map((e) => ({ sel: sel(e), text: (e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40), doc: doc(e) }));
  // the motion layer's loops, a kit fragment's loop and a card diagram's pulses (house rule: they are the card's loop and keep its
  // cadence); a host inside another host is read with it. SVG <animate> pulses count by their dur; a pulse a script draws
  // on a canvas is not read
  const LOOPQ = '[data-m-loop], [data-ui-loop], [data-diagram]';
  const hostsL = [...document.querySelectorAll(LOOPQ)].filter((e) => !(e.parentElement && e.parentElement.closest(LOOPQ)));
  const dur = (v) => { const m = String(v || '').trim().match(/^([\d.]+)(ms|s|min)?$/); return m ? parseFloat(m[1]) * (m[2] === 'ms' ? 1 : m[2] === 'min' ? 60000 : 1000) : 0; };
  const loops = hostsL.map((e) => {
    let ms = 0;
    try { for (const a of e.getAnimations({ subtree: true })) { const t = a.effect && a.effect.getTiming ? a.effect.getTiming() : null; if (t && t.iterations === Infinity && typeof t.duration === 'number') ms = Math.max(ms, t.duration); } } catch (x) { /* old browser */ }
    for (const a of e.querySelectorAll('animate, animateMotion, animateTransform')) if (/indefinite/.test(a.getAttribute('repeatCount') || '') || /indefinite/.test(a.getAttribute('repeatDur') || '')) ms = Math.max(ms, dur(a.getAttribute('dur')));
    const v = getComputedStyle(e).getPropertyValue('--m-cycle').trim(), m = v.match(/^([\d.]+)(ms|s)$/);
    const varMs = m ? parseFloat(m[1]) * (m[2] === 's' ? 1000 : 1) : 0;
    const still = /^(1|true)$/.test(getComputedStyle(e).getPropertyValue('--m-still').trim());
    return { sel: sel(e), ms: Math.round(ms || varMs), varMs: Math.round(varMs), still, doc: doc(e), what: e.hasAttribute('data-m-loop') ? 'card loop' : e.hasAttribute('data-ui-loop') ? 'fragment loop' : 'diagram pulse' };
  });
  return { marked, css, counts, loops };
}
async function run(ctx) {
  const P = await ctx.safe('motion-hooks', () => ctx.tab.eval('(' + probe.toString() + ')()', 30000));
  if (!P) return [];
  const F = [];
  const put = (f, d) => Object.assign(f, d ? ctx.place(d) : { stop: null, rects: [] });
  if (P.marked && !P.css) F.push(put({ check: 'motion-layer', sev: 'FAIL', id: 0, sel: 'html[data-motion]', text: '', msg: 'the page marks <html data-motion> but motion.css is not loaded: buttons, links, cards and photos answer nothing on hover' }));
  if (!P.marked && P.css) F.push(put({ check: 'motion-layer', sev: 'WARN', id: 0, sel: 'html', text: '', msg: 'motion.css is loaded but <html> carries no data-motion: the hover layer stays off' }));
  // a year (1900-2099 alone) or a price counting up reads as a slot machine; words cannot count
  const YEAR = /^\D*(?:19|20)\d\d\D*$/, PRICE = /[€$£¥₹]|\b(?:eur|usd|gbp|chf|sek|nok|dkk|isk|kr)\b|\/\s*(?:mo|month|year|yr|night|week)\b|\bper (?:month|year|night|week)\b/i;
  for (const c of P.counts) {
    const why = !/\d/.test(c.text) ? 'holds no number' : PRICE.test(c.text) ? 'is a price' : YEAR.test(c.text) ? 'is a year' : '';
    if (why) F.push(put({ check: 'count-text', sev: 'FAIL', id: 0, sel: c.sel, text: c.text, msg: 'a count ("' + c.text.slice(0, 30) + '") ' + why + ': only a plain figure counts up' }, c.doc));
  }
  for (const l of P.loops) {
    if (!l.ms || l.still) continue;
    if (l.ms > 4050) F.push(put({ check: 'loop-cycle', sev: 'FAIL', id: 0, sel: l.sel, text: '', msg: 'a ' + (l.what || 'card loop') + ' of ' + (l.ms / 1000).toFixed(1) + ' s: the card loops cycle in 2.5-4 s and repeat' }, l.doc));
    else if (l.ms < 2450) F.push(put({ check: 'loop-cycle', sev: 'WARN', id: 0, sel: l.sel, text: '', msg: 'a ' + (l.what || 'card loop') + ' of ' + (l.ms / 1000).toFixed(1) + ' s: under the 2.5-4 s cycle, it reads as blinking' }, l.doc));
  }
  return F;
}
  return { id, phase, checks, fixes, summary, flags, quick, when, run };
})();

// ---------------------------------------------------------------- tiles: kept as one block
const tilesMod = (() => {
// tiles.mjs: a section tile that shows two sections (the judges' "two sections in one tile").
//   screens    section-tile (a section tile showing two sections: at 1440x900 a section not one or two screens tall,
//              24px either way, whose tile or the screen a whole screen on from its top shows another section's
//              heading, text or picture, FAIL; only its ground, 24px or more, WARN; at 390x844 only a section
//              shorter than the screen)
//
// The tiles themselves are shot by shoot.mjs (its own copy of section-tiles.mjs's shooter, with the CK-16 tops): one
// screen from each top-level section's top, the fixed header over its top padding as a visitor sees it, and one with its
// bottom on the screen's bottom for a section taller than one screen. The judges read those tiles and the k x 900 screens
// of the page (the judge rule: "each judge tile at scrollY = k x 900 (844 phone) shows one section"; CK-16: every
// section after the hero, footer.closing too, one screen or two). This file holds only the check on them.
//
// Rules (H is the screen: 900 at 1440x900, 844 at 390x844):
//   - the sections are the children of main (or of main's one wrapper when it holds two or more sections), a body >
//     section, a footer.closing and the footer, as section-tiles.mjs reads them; a plain site footer is no section: it is
//     never judged and never counts as the other section (a closing section and the footer under it may share a screen)
//   - one screen is H and two screens 2H, each within --tiles-tol px (24); the first section is counted from the page's
//     top, so the header rows above it belong to it
//   - a section shorter than one screen is judged on its tile, the screen from its top (the first section on the first
//     screen); at the page's end that screen is held at the bottom, so it shows the section above instead
//   - at 1440x900 a section between the screens (1.31, 2.4) is judged on the screen a whole screen on from its top where
//     its end comes into view, as the k x 900 screens read a page on the grid; shoot.mjs's bottom tile never shows it
//   - the verdict is what that screen shows of the other sections, under the header: one's heading, text or picture
//     (h1-h3, p, img, picture, video, canvas, svg, [data-ui], .frame) 8px or more on screen is two sections, FAIL; only
//     its ground, 24px or more, WARN (a sliver of the next band's padding: six false FAILs on five test pages had 36-85px)
//   - at 390x844 only a section shorter than the screen is judged; heights on the grid are left to rhythm there
//   - passed over: a section holding a held stage (a sticky panel 60% of the screen each way, a GSAP pin) or a
//     [data-scene], and a section whose top or height moves 8px or more in 0.9s (a reveal growing it, a scene)
// The crop is that screen: red is what shows of the section, dashed blue what shows of the other one and its heading or
// picture. At most 8 findings a width, the rest named in the eighth. Told once: rhythm's section-height, hero-screen and
// one-section tell most of these from the heights, so dupOf(f, list) is true when the report already holds one of those
// on the same section (or one-section's on the section the tile shows), for consistency's sameFault to drop this one.
//
// Flags: --tiles-tol <px> (24, how far a section may sit off one or two screens), --no-tiles.

const id = 'tiles';
const phase = 'width';
const checks = [{ id: 'section-tile', sev: 'FAIL', what: "a section not one or two screens tall at 1440x900 (shorter than the screen at 390x844) whose tile, or the screen a whole screen on from its top, shows another section's heading, text or picture (only its ground: WARN)" }];
const fixes = { 'section-tile': 'set every section after the hero to one screen or two (height: calc(var(--h,1) * 100vh)) and fit its content above --padb' };
const summary = [
  '  screens    section-tile (a section tile showing two sections: at 1440x900 a section not one or two screens tall,',
  '             24px either way, whose tile or the screen a whole screen on from its top shows another section\'s',
  '             heading, text or picture, FAIL; only its ground, 24px or more, WARN; at 390x844 only a section',
  '             shorter than the screen)',
].join('\n');
const flags = [{ name: 'tiles-tol', kind: 'value', default: '24', help: 'px a section may sit off one or two screens' }];

// ---------------------------------------------------------------- in the page (serialised: nothing from this module's scope)
// the page's top-level sections, as section-tiles.mjs reads them, and the fixed or sticky header over them; a main whose
// one child holds two or more sections gives that child's children; the elements are kept on window.__tilesSecs for
// viewOf() and removed by the caller
function sectionsProbe(o) {
  const H = innerHeight, vw = document.documentElement.clientWidth || innerWidth;
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  let navH = 0;
  for (const el of document.querySelectorAll('body > header, header.nav, body > nav, [role=banner]')) {
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    if ((cs.position === 'fixed' || cs.position === 'sticky') && r.top <= 1 && r.height < H / 3) navH = Math.max(navH, Math.round(r.bottom));
  }
  const main = document.querySelector('main');
  const real = (e) => !/^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT|LINK|META)$/.test(e.tagName);
  let top = main ? [...main.children].filter(real) : [];
  // main > div.page > section...: the wrapper is no section, its sections are
  for (let n = 0; n < 3 && top.length === 1 && top[0].querySelectorAll(':scope > section').length >= 2; n++) top = [...top[0].children].filter(real);
  const cands = [...top, ...document.querySelectorAll('body > section, footer.closing, body > footer, main ~ footer')];
  const seen = new Set();
  const secs = cands.filter((e) => {
    if (seen.has(e) || !real(e)) return false;
    seen.add(e);
    const r = e.getBoundingClientRect();
    return r.height > 40 && getComputedStyle(e).display !== 'none';
  }).filter((e, _, a) => !a.some((x) => x !== e && x.contains(e)));
  secs.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
  window.__tilesSecs = secs;
  // a held stage: a sticky panel 60% of the screen each way, a GSAP pin, or a scroll scene (its height is its runway)
  // a held stage: the photo scene ([data-scene]), a big scene ([data-big-scene]) or a dealt scroll moment ([data-scroll-moment], [data-moment]), as rhythm's SCENEQ reads them
  const held = (e) => e.matches('[data-scene], [data-big-scene], [data-scroll-moment], [data-moment][data-moment-mounted], .pin-spacer') || !!e.closest('[data-scene], [data-big-scene], [data-scroll-moment], [data-moment][data-moment-mounted]') || !!e.querySelector('.pin-spacer, [data-scene], [data-big-scene], [data-scroll-moment], [data-moment][data-moment-mounted]') ||
    [...e.querySelectorAll('*')].some((x) => { if (getComputedStyle(x).position !== 'sticky') return false; const q = x.getBoundingClientRect(); return q.width >= vw * 0.6 && q.height >= H * 0.6; });
  const label = (e) => (e ? e.innerText || e.textContent || '' : '').replace(/\s+/g, ' ').trim().slice(0, 40);
  const sections = secs.map((e) => {
    const r = e.getBoundingClientRect();
    const row = { tag: e.tagName.toLowerCase(), id: e.id || '', cls: typeof e.className === 'string' ? e.className.slice(0, 60) : '', top: Math.round(r.top + scrollY), h: Math.round(r.height) };
    if (o && o.full) {
      const foot = e.tagName === 'FOOTER' || e.getAttribute('role') === 'contentinfo';
      // a plain site footer (links and the small print) is no section; footer.closing is one (CK-16)
      Object.assign(row, { sel: sel(e), text: label(e.querySelector('h1, h2, h3') || e), foot, plain: foot && !e.matches('.closing'), held: held(e) });
    }
    return row;
  });
  return { H, vw, navH, scrollY: Math.round(scrollY), scrollHeight: document.scrollingElement.scrollHeight, sections };
}
// what this screen shows, under the header as it stands at this scroll (a header that hides going down is gone): the
// judged section, and of every other section (the plain footer left out) its part on screen and its first heading,
// text or picture 8px or more on screen (viewport boxes)
function viewOf(o) {
  const secs = window.__tilesSecs || [], H = innerHeight, vw = document.documentElement.clientWidth || innerWidth;
  let navH = 0;
  for (const el of document.querySelectorAll('body > header, header.nav, body > nav, [role=banner]')) {
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    if ((cs.position === 'fixed' || cs.position === 'sticky') && r.top <= 1 && r.height < H / 3) navH = Math.max(navH, Math.round(r.bottom));
  }
  const box = (r) => {
    const top = Math.max(navH, r.top), bottom = Math.min(H, r.bottom), left = Math.max(0, r.left), right = Math.min(vw, r.right);
    return bottom - top >= 2 && right - left >= 2 ? { left: Math.round(left), top: Math.round(top), width: Math.round(right - left), height: Math.round(bottom - top) } : null;
  };
  const shown = (e) => {
    for (let p = e; p && p !== document.body; p = p.parentElement) { const cs = getComputedStyle(p); if (cs.visibility === 'hidden' || Number(cs.opacity) < 0.05) return false; }
    return true;
  };
  const words = (e) => (e.innerText || e.getAttribute('alt') || e.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 40);
  const others = [];
  secs.forEach((e, j) => {
    if (j === o.i || (o.skip || []).includes(j)) return;
    const r = e.getBoundingClientRect(), b = box(r);
    if (!b) return;
    let el = null;
    for (const c of e.querySelectorAll('h1, h2, h3, p, img, picture, video, canvas, svg, [data-ui], .frame')) {
      const q = c.getBoundingClientRect();
      if (q.width < 2 || q.height < 2 || q.right <= 0 || q.left >= vw) continue;
      const t = Math.max(q.top, navH, r.top), btm = Math.min(q.bottom, H, r.bottom);
      if (btm - t < 8 || !shown(c)) continue;
      const kind = /^H[1-3]$/.test(c.tagName) ? 'heading' : c.tagName === 'P' ? 'text' : 'picture';
      // a heading names the section best, then text, then a picture
      const rank = { heading: 0, text: 1, picture: 2 }[kind];
      if (!el || rank < el.rank) el = { rank, kind, text: kind === 'picture' ? '' : words(c), box: box(q) };
      if (rank === 0) break;
    }
    others.push({ j, above: r.top < (secs[o.i] ? secs[o.i].getBoundingClientRect().top : 0), px: b.height, box: b, el });
  });
  return { y: Math.round(scrollY), navH, a: secs[o.i] ? box(secs[o.i].getBoundingClientRect()) : null, others };
}
// a jump, not a glide: a smooth-scroll library is told to jump too, or it eases the page back
function jumpTo(y) {
  const L = window.lenis || window.__lenis;
  try { if (L && L.scrollTo) L.scrollTo(y, { immediate: true, force: true }); } catch (e) { /* not ours */ }
  scrollTo({ top: y, left: 0, behavior: 'instant' });
  return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(Math.round(scrollY)))));
}
// the screen settled: fonts ready, no picture on the page loading, and the boxes on screen and the stylesheets the same
// over three reads 300ms apart (at most o.max), then o.tail more for canvases and shaders (section-tiles.mjs's settle)
function settleProbe(o) {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  return (async () => {
    try { if (document.fonts && document.fonts.ready) await Promise.race([document.fonts.ready, wait(3000)]); } catch (e) { /* no fonts api */ }
    const t0 = performance.now();
    let last = '', same = 0;
    while (performance.now() - t0 < o.max) {
      let n = 0, a = 0;
      for (const e of document.querySelectorAll('body *')) {
        const r = e.getBoundingClientRect();
        if (r.width && r.height && r.bottom > 0 && r.top < innerHeight) { n++; a += Math.round((r.width * r.height) / 100); }
      }
      const sig = `${n}:${a}:${document.styleSheets.length}:${[...document.images].filter((i) => !i.complete).length}`;
      if (sig === last) { if (++same >= 3) break; } else { same = 0; last = sig; }
      await wait(300);
    }
    await wait(o.tail);
    return 1;
  })();
}
// every screen lands where it is asked to: no smooth scrolling and no snapping while the screens are read (as shoot.mjs)
function noSnap(on) {
  const old = document.getElementById('__tiles-scroll');
  if (!on) { if (old) old.remove(); return 0; }
  if (!old) { const s = document.createElement('style'); s.id = '__tiles-scroll'; s.textContent = 'html, body, html * { scroll-behavior: auto !important; scroll-snap-type: none !important; }'; document.head.appendChild(s); }
  return 1;
}
const call = (fn, arg) => `(${fn.toString()})(${JSON.stringify(arg ?? null)})`;

// ---------------------------------------------------------------- section-tile: which sections a screen is read for
// len is the section's height, or for the first section the rows from the page's top to its end. A section shorter than
// the screen is read on its tile (k 0); at a desktop width one between the screens is read k whole screens on from its
// top, on the screen where its end comes into view (k 1 for 1.31 screens, 2 for 2.4)
function candidates(S, H, tol, phone) {
  const out = [];
  for (const [i, s] of S.entries()) {
    if (s.plain || s.held || s.moved) continue;
    const first = i === 0 && s.top < H / 3, len = first ? s.top + s.h : s.h;
    if (len < H - tol) { out.push({ i, len, first, k: 0 }); continue; }
    // a hero taller than the screen is hero-screen's; on a phone the strides are one-section's
    if (first || phone) continue;
    if (Math.abs(s.h - H) <= tol || Math.abs(s.h - 2 * H) <= tol) continue;
    const k = Math.max(1, Math.floor((s.h - 1) / H));
    // 8px of it on that screen or less: that screen is the next section's own tile, and the height is section-height's
    if (s.h - k * H > 8) out.push({ i, len, first, k });
  }
  return out;
}

// told once: rhythm's section-height, hero-screen or one-section on the same section (or one-section's on the section the
// tile shows) already tells this; consistency's sameFault, where the widths and the passes are joined, drops it then
function dupOf(f, L) {
  if (!f || f.check !== 'section-tile') return false;
  return L.some((g) => g !== f && (g.check === 'section-height' || g.check === 'hero-screen' || g.check === 'one-section') &&
    (g.sel === f.sel || (g.check === 'one-section' && f.shows && g.sel === f.shows)) && (g.sev === 'FAIL' || f.sev === 'WARN'));
}

// the screens the tiles are judged at: shoot.mjs's desktop (1440) and its phone (under 600, 844 tall)
function when(ctx) { return (ctx.width === 1440 && ctx.height === 900) || (ctx.width < 600 && ctx.height === 844); }

async function run(ctx) {
  const tolIn = Number(ctx.flags && ctx.flags['tiles-tol']), tol = Number.isFinite(tolIn) && tolIn >= 0 ? tolIn : 24;
  const tab = ctx.tab, phone = ctx.width < 600, at = `${ctx.width}x${ctx.height}`;
  const go = (y) => tab.eval(`window.__cc && window.__cc.scrollTo ? window.__cc.scrollTo(${Math.round(y)}) : ${call(jumpTo, Math.round(y))}`);
  const y0 = await ctx.safe('section-tile', () => tab.eval('Math.round(scrollY)'));
  if (y0 == null) return [];
  const F = [], extra = [];
  try {
    await tab.eval(call(noSnap, true)).catch(() => {});
    // read at the page's top (a header that hides as the page scrolls is there) once it has settled, twice 0.9s apart:
    // a section whose top or height moves (a reveal growing it, a scene) is not judged on a number it will not keep
    await go(0);
    await tab.eval(call(settleProbe, { max: 3000, tail: 300 }), 20000).catch(() => {});
    const A = await ctx.safe('section-tile', () => tab.eval(call(sectionsProbe, { full: true }), 60000));
    await ctx.sleep(900);
    const B = await ctx.safe('section-tile', () => tab.eval(call(sectionsProbe, { full: true }), 60000));
    if (!A || !B) return [];
    if (!B.sections.length) { ctx.errors.push('section-tile: no top-level sections (no main > *, no body > section)'); return []; }
    if (A.sections.length !== B.sections.length) { ctx.errors.push(`section-tile: the page's sections changed while they were read (${A.sections.length}, then ${B.sections.length})`); return []; }
    const { H, scrollHeight } = B, maxY = Math.max(0, scrollHeight - H);
    // the two reads paired by the section's sel (by place when a sel repeats or is missing)
    const bySel = new Map(), dup = new Set();
    for (const s of A.sections) { if (bySel.has(s.sel)) dup.add(s.sel); bySel.set(s.sel, s); }
    const S = B.sections.map((s, i) => {
      const a = !dup.has(s.sel) && bySel.get(s.sel) || A.sections[i];
      return { ...s, moved: Math.abs(s.top - a.top) >= 8 || Math.abs(s.h - a.h) >= 8 };
    });
    const skip = S.flatMap((s, j) => (s.plain ? [j] : []));
    const C = candidates(S, H, tol, phone);
    for (const [i, s] of S.entries()) ctx.log(`#${i + 1} ${s.sel} top ${s.top} h ${s.h}${s.held ? ' held' : ''}${s.moved ? ' moved' : ''}${s.plain ? ' footer' : ''}${C.some((c) => c.i === i) ? ' read' : ''}`);
    ctx.log(`${S.length} sections, header ${B.navH}px, ${C.length} off one or two screens`);
    for (const c of C.slice(0, 16)) {
      const s = S[c.i];
      try {
        const target = c.first ? 0 : s.top + c.k * H, y = Math.round(Math.min(maxY, Math.max(0, target))), end = target > maxY + 1;
        await go(y);
        await tab.eval(call(settleProbe, { max: 1500, tail: 300 }), 20000).catch(() => {});
        const v = await tab.eval(call(viewOf, { i: c.i, skip }), 30000);
        // the other section nearest it (then the most of it) with a heading, text or picture on screen; else the most of
        // another's ground
        const near = (a, b) => Math.abs(a.j - c.i) - Math.abs(b.j - c.i) || b.px - a.px;
        const withEl = v.others.filter((o) => o.el).sort(near), bare = [...v.others].sort((a, b) => b.px - a.px);
        const o = withEl[0] || bare[0];
        if (!o || (!o.el && o.px < tol)) { ctx.log(`${s.sel}: screen at ${v.y} shows ${o ? `${o.px}px of ground` : 'nothing else'}, passed`); continue; }
        const sev = o.el ? 'FAIL' : 'WARN';
        if (F.length >= 8) { extra.push(s); continue; }
        const shot = await ctx.safe('section-tile', () => tab.shot());
        const lenTxt = c.first
          ? (s.top > 0 ? `the header and the first section fill ${c.len}px (${(c.len / H).toFixed(2)} screens at ${at}; the section is ${s.h}px)` : `the first section is ${s.h}px tall (${(s.h / H).toFixed(2)} screens at ${at})`)
          : `the section is ${s.h}px tall (${(s.h / H).toFixed(2)} screens at ${at})`;
        const whereTxt = c.first ? 'the first screen'
          : c.k === 0 ? (end ? `its tile, held at the page's end (scroll ${v.y}px)` : 'its tile (the screen from its top)')
          : `the screen ${c.k === 1 ? 'one screen' : c.k + ' screens'} on from its top (scroll ${v.y}px${end ? ", held at the page's end" : ''})`;
        const nx = S[o.j], who = o.above ? 'the section above' : o.j === c.i + 1 ? 'the next section' : 'a section further down';
        const name = nx.text ? ` ("${nx.text.slice(0, 30)}")` : '';
        const otherTxt = o.el
          ? (o.el.kind === 'heading' && o.el.text ? `${o.px}px of ${who}, its heading "${o.el.text.slice(0, 30)}" on screen` : `${o.px}px of ${who}${name}, its ${o.el.kind}${o.el.text ? ` "${o.el.text.slice(0, 30)}"` : ''} on screen`)
          : `only ${o.px}px of ${who}'s ground${name}, none of its content`;
        const off = Math.abs(v.y - y) > 2 ? ` (the page stopped at ${v.y}px, not ${y}px)` : '';
        const f = {
          check: 'section-tile', sev, id: 0, sel: s.sel, text: s.text, shows: nx.sel,
          msg: `${lenTxt}, ${c.k === 0 ? 'shorter than the screen' : 'not one screen or two'}: ${whereTxt} shows ${v.a ? `${v.a.height}px of it` : 'none of it'} and ${otherTxt}${off}`,
        };
        if (c.first) f.fix = 'make the hero exactly one screen (height: 100svh) with its content between the nav and 24px above the fold';
        if (shot && v.a) Object.assign(f, { stop: ctx.addShot(shot), rects: [v.a, { ...o.box, ref: true }, ...(o.el && o.el.box ? [{ ...o.el.box, ref: true }] : [])] });
        else Object.assign(f, ctx.place({ left: 0, top: s.top, width: B.vw, height: s.h }));
        F.push(f);
      } catch (e) { ctx.errors.push(`section-tile: ${s.sel}: ${e.message}`); }
    }
    if (C.length > 16) ctx.errors.push(`section-tile: ${C.length - 16} more sections off one or two screens were not read (16 at most a width)`);
    if (extra.length && F.length) F[F.length - 1].msg += ` (and ${extra.length} more like it: ${extra.slice(0, 4).map((x) => `"${(x.text || x.sel).slice(0, 20)}"`).join(', ')})`;
  } finally {
    // the page as the walk left it
    await tab.eval('delete window.__tilesSecs').catch(() => {});
    await tab.eval(call(noSnap, false)).catch(() => {});
    await go(y0).catch(() => {});
  }
  return F;
}
  return { id, phase, checks, fixes, summary, flags, when, run, dupOf };
})();

// ---------------------------------------------------------------- area: kept as one block
const areaMod = (() => {
// empty-area: a section whose content leaves a large part of its screen empty (on most test sites the last third of a
// section showed only its ground), or holds its words on one side with nothing beside them.
//   screens    empty-area (per section at every width, the hero included: the rows of the section with no content at all,
//              above its first content as well as under its last, and the rows where content covers under half the
//              container across a block of 25% of a screen or taller, counted by the width no content covers; together
//              over 35% of the section's area inside its container lines WARN, over 50% FAIL)
//
// Content is what a visitor reads or sees: lines of text (each block by the extent of its own lines), pictures (img,
// picture, video, canvas, svg, a background photograph), controls, drawn mocks, effect and diagram mounts, a mounted
// moment's host, and a card (a box with its own fill or shadow, or framed on three sides or more, holding text or a
// picture); every box is grown 20px each way, so the air between lines and cards is no hole. A ground or frame as large
// as most of the section (a tinted inset panel, a column stretched to the foot with a rule beside it) is no content:
// what it holds is measured. A column of a row of columns (grid or flex items side by side) covers its width down the
// height of its own content, and a row ruled above or below (a question, a line of a list) its width. A row whose
// content covers half the container or more is full (a column beside a taller picture, a heading beside its questions). The section's padding counts as air up to 12% of a screen each side.
// A picture as large as the section, a background photograph, or a mounted moment's host fills it. The container is
// the section's .wrap, else its padding box. A plain site footer is never judged (a footer.closing is), nor a
// statement hero with no picture in it (type on its ground by design). Read at rest on
// the walked tab, once a width; the crop shows the largest empty block (red) inside the section (dashed blue).
const id = 'area';
const phase = 'width';
const checks = [{ id: 'empty-area', sev: 'FAIL', what: "a section whose empty rows (above and under its content) and empty half beside one-sided content are over 35% of its area (WARN), over 50% (FAIL)" }];
const fixes = { 'empty-area': 'fill the section: a picture or a second column beside the words, or more of its own content; the section stays one or two screens tall (T-height)' };
const summary = [
  '  screens    empty-area (per section at every width, the hero included: the empty rows above and under its content and',
  '             the empty half beside one-sided content, over 35% of the section\'s area WARN, over 50% FAIL; a picture, a',
  '             visual or a mounted moment holding the space fills it)',
].join('\n');
const flags = [];
const WARN_AT = 0.35, FAIL_AT = 0.5;

// the in-page read (serialised: nothing from module scope)
function areaProbe() {
  const H = innerHeight, W = document.documentElement.clientWidth || innerWidth, SY = scrollY;
  const cs = (e) => getComputedStyle(e);
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const alphaOf = (c) => { const m = String(c).match(/rgba?\(([^)]+)\)/); if (!m) return c === 'transparent' ? 0 : 1; const p = m[1].split(/[\s,/]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) : 1; };
  const sides = (s) => ['Top', 'Right', 'Bottom', 'Left'].filter((k) => parseFloat(s['border' + k + 'Width']) > 0 && s['border' + k + 'Style'] !== 'none' && alphaOf(s['border' + k + 'Color']) > 0.05).length;
  // a card: its own fill or shadow, or framed on three sides or more (a rule on one side is no card)
  const card = (s) => alphaOf(s.backgroundColor) > 0.03 || (s.boxShadow && s.boxShadow !== 'none') || sides(s) >= 3;
  const photoBg = (s) => /url\(|image-set\(/.test(s.backgroundImage || '');
  const shownCss = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) { const s = cs(x); if (s.display === 'none' || s.visibility === 'hidden') return false; } return true; };
  const D = (r) => ({ l: r.left, t: r.top + SY, r: r.right, b: r.bottom + SY });
  const VIS = 'img, picture, video, canvas, svg, iframe, [data-moment][data-moment-mounted], [data-fx], [data-fx-mounted], [data-ui], [data-diagram], [data-product], [data-object], [data-print], [role="img"]';
  // what fills a section when it is as large as the section (an svg drawing or a mock does not: it is measured)
  const FILLS = 'img, picture, video, canvas, iframe, [data-moment][data-moment-mounted], [data-fx], [data-fx-mounted], [data-product], [data-print], [data-object]';
  const holds = (el) => !!el.querySelector(VIS) || [...el.querySelectorAll('*')].concat(el).some((x) => [...x.childNodes].some((n) => n.nodeType === 3 && /\S/.test(n.data)));
  // the sections: main's children (one wrapper unwrapped), a footer.closing; a plain footer is never one
  const main = document.querySelector('main');
  const real = (e) => !/^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT|LINK|META)$/.test(e.tagName);
  let top = main ? [...main.children].filter(real) : [...document.body.children].filter((e) => real(e) && /^(SECTION|ARTICLE)$/.test(e.tagName));
  for (let n = 0; n < 3 && top.length === 1 && top[0].querySelectorAll(':scope > section').length >= 2; n++) top = [...top[0].children].filter(real);
  for (const f of document.querySelectorAll('footer.closing')) if (!top.some((t) => t === f || t.contains(f) || f.contains(t))) top.push(f);
  const out = [], G = 20, C = 16;
  for (const sec of top) {
    const s0 = cs(sec), sr = sec.getBoundingClientRect();
    if (s0.display === 'none' || s0.position === 'fixed' || sr.height < 160 || sr.width < 200) continue;
    if (sec.tagName === 'FOOTER' && !sec.matches('.closing')) continue;
    // the statement hero (deal.mjs --hero statement) is type on its ground by design: with no picture in it, its h1,
    // sub-line and button leave most of the screen ground at every width (sections.md section 4), so it is not judged
    if (sec === top[0] && sec.matches('.hero--statement, [class*="hero--statement"]') && !sec.querySelector('img, picture, video, canvas, iframe')) continue;
    const S = D(sr), area = (S.r - S.l) * (S.b - S.t);
    // filled as a whole: a mounted moment's host or a background photograph
    if (sec.matches('[data-moment][data-moment-mounted]') || photoBg(s0)) continue;
    const wrap = sec.querySelector(':scope > .wrap') || sec.querySelector('.wrap');
    const wr = wrap && shownCss(wrap) ? wrap.getBoundingClientRect() : null;
    const cl = wr ? wr.left : sr.left + (parseFloat(s0.paddingLeft) || 0), cr = wr ? wr.right : sr.right - (parseFloat(s0.paddingRight) || 0), cw = cr - cl;
    if (cw < 120) continue;
    // the rows measured: the section less its padding, at most 12% of a screen each side
    const T0 = S.t + Math.min(parseFloat(s0.paddingTop) || 0, 0.12 * H), T1 = S.b - Math.min(parseFloat(s0.paddingBottom) || 0, 0.12 * H);
    if (T1 - T0 < 80) continue;
    const boxes = [], colItems = [], sideBy = new Map(); let full = false;
    const add = (r, el) => {
      const b = { l: Math.max(S.l, r.l), t: Math.max(S.t, r.t), r: Math.min(S.r, r.r), b: Math.min(S.b, r.b), el };
      if (b.r - b.l < 2 || b.b - b.t < 2) return;
      boxes.push(b);
    };
    const rg = document.createRange();
    for (const el of sec.querySelectorAll('*')) {
      if (full) break;
      if (!real(el) || (el instanceof SVGElement && el.tagName.toLowerCase() !== 'svg')) continue;
      if (el.parentElement && el.parentElement.closest('svg')) continue;
      const s = cs(el); if (s.display === 'none' || s.visibility === 'hidden' || s.position === 'fixed') continue;
      const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
      const big = r.width * r.height >= 0.6 * area;
      if (el.matches(FILLS) || photoBg(s)) {
        if (r.width * r.height >= 0.9 * area) { full = true; break; }
        add(D(r), el); if (el.matches(VIS)) continue;
      } else if (el.matches(VIS)) {
        // a drawing as large as most of the section (a pattern, a wave) is ground; a mock or an icon is content
        if (!(big && (el.matches('svg') || el.getAttribute('aria-hidden') === 'true') && !el.matches('[data-ui], [data-diagram], [role="img"]'))) add(D(r), el);
        continue;
      } else if (el.matches('a, button, input, select, textarea, label')) add(D(r), el);
      // (a row ruled above or below, a question or a line of a list, covers its width; a rule down one side of a tall
      // column is no card)
      else if ((card(s) || (sides(s) >= 1 && r.height <= 0.25 * H && (parseFloat(s.borderTopWidth) > 0 || parseFloat(s.borderBottomWidth) > 0))) && r.width >= 24 && r.height >= 24 && !big && holds(el)) add(D(r), el);
      // the words: each block by the extent of its own lines
      let tl = Infinity, tt = Infinity, tr = -Infinity, tb = -Infinity;
      for (const n of el.childNodes) {
        if (n.nodeType !== 3 || !/\S/.test(n.data)) continue;
        rg.selectNodeContents(n);
        for (const q of rg.getClientRects()) if (q.width >= 2 && q.height >= 2) { tl = Math.min(tl, q.left); tt = Math.min(tt, q.top); tr = Math.max(tr, q.right); tb = Math.max(tb, q.bottom); }
      }
      if (tr > tl) add(D({ left: tl, top: tt, right: tr, bottom: tb }), el);
      // a column of a row of columns (grid or flex items side by side): its width is taken, down the height of its content
      const pa = el.parentElement;
      if (pa && pa !== sec && r.width < 0.9 * cw) {
        if (!sideBy.has(pa)) {
          const pd = cs(pa).display, kids = /grid|flex/.test(pd) ? [...pa.children].filter((k) => real(k) && k.getClientRects().length).map((k) => k.getBoundingClientRect()) : [];
          sideBy.set(pa, kids.some((a, i) => kids.some((b, j) => j > i && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) >= 0.5 * Math.min(a.height, b.height) && (a.right <= b.left + 1 || b.right <= a.left + 1))));
        }
        if (sideBy.get(pa)) colItems.push({ el, r: D(r) });
      }
    }
    if (full) continue;
    for (const it of colItems) {
      const inner = boxes.filter((b) => b.el !== it.el && it.el.contains(b.el));
      if (inner.length) add({ l: it.r.l, r: it.r.r, t: Math.min(...inner.map((b) => b.t)), b: Math.max(...inner.map((b) => b.b)) }, it.el);
    }
    const head = sec.querySelector('h1, h2, h3'), secBox = { left: Math.round(S.l), top: Math.round(S.t), width: Math.round(S.r - S.l), height: Math.round(S.b - S.t) };
    if (!boxes.length) { out.push({ sel: sel(sec), text: '', docs: [secBox], sec: secBox, cw: Math.round(cw), above: 0, below: Math.round(S.b - S.t), side: 0, share: 1, last: null, h: Math.round(S.b - S.t) }); continue; }
    // the grid: C px cells over the container and the measured rows, each covered by a content box grown G px
    const cols = Math.max(1, Math.ceil(cw / C)), rows = Math.max(1, Math.ceil((T1 - T0) / C)), cov = new Uint8Array(cols * rows);
    for (const b of boxes) {
      const x0 = Math.max(0, Math.floor((b.l - G - cl) / C)), x1 = Math.min(cols, Math.ceil((b.r + G - cl) / C)), y0 = Math.max(0, Math.floor((b.t - G - T0) / C)), y1 = Math.min(rows, Math.ceil((b.b + G - T0) / C));
      for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) cov[y * cols + x] = 1;
    }
    const covered = []; for (let y = 0; y < rows; y++) { let n = 0; for (let x = 0; x < cols; x++) n += cov[y * cols + x]; covered.push(n / cols); }
    // counted: a row with no content at all, and every row of a run of rows under half covered 25% of a screen tall
    const counts = new Uint8Array(rows);
    for (let y = 0; y < rows;) {
      if (covered[y] >= 0.5) { y++; continue; }
      let j = y; while (j < rows && covered[j] < 0.5) j++;
      const tall = (j - y) * C >= 0.25 * H;
      for (let k = y; k < j; k++) if (tall || covered[k] === 0) counts[k] = 1;
      y = j;
    }
    let empty = 0, above = 0, below = 0;
    for (let y = 0; y < rows; y++) if (counts[y]) empty += (1 - covered[y]) * cols;
    for (let y = 0; y < rows && covered[y] === 0; y++) above++;
    for (let y = rows - 1; y >= 0 && covered[y] === 0; y--) below++;
    if (above === rows) below = 0;
    let between = 0; for (let y = above; y < rows - below; y++) if (covered[y] === 0) between++;
    const share = empty / (cols * rows), side = Math.max(0, empty - (above + below + between) * cols);
    // the crop: the largest block of counted empty cells (the histogram method)
    let best = null; const hgt = new Array(cols).fill(0);
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) hgt[x] = counts[y] && !cov[y * cols + x] ? hgt[x] + 1 : 0;
      const st = [];
      for (let x = 0; x <= cols; x++) {
        const h = x < cols ? hgt[x] : 0;
        while (st.length && hgt[st[st.length - 1]] >= h) { const t = st.pop(), ht = hgt[t], l = st.length ? st[st.length - 1] + 1 : 0, w = x - l; if (ht && (!best || w * ht > best.w * best.h)) best = { x: l, y: y - ht + 1, w, h: ht }; }
        st.push(x);
      }
    }
    const lastB = boxes.reduce((a, b) => (b.b > a.b ? b : a));
    out.push({
      sel: sel(sec), text: ((head || sec).innerText || '').replace(/\s+/g, ' ').trim().slice(0, 40), share: Math.round(share * 1000) / 1000,
      above: Math.round(above * C), below: Math.round(below * C), between: Math.round(between * C), side: Math.round(side * C * C), h: Math.round(T1 - T0), cw: Math.round(cw), last: sel(lastB.el),
      docs: best ? [{ left: Math.round(cl + best.x * C), top: Math.round(T0 + best.y * C), width: Math.round(Math.min(cw - best.x * C, best.w * C)), height: Math.round(Math.min(T1 - T0 - best.y * C, best.h * C)) }] : [secBox],
      sec: secBox,
    });
  }
  return { H, W, list: out };
}
const call = (fn, arg) => `(${fn.toString()})(${JSON.stringify(arg ?? null)})`;

async function run(ctx) {
  const tab = ctx.tab;
  const A = await ctx.safe('empty-area', () => tab.eval(call(areaProbe), 60000));
  if (!A) return [];
  const F = [];
  for (const x of A.list) {
    const sev = x.share > FAIL_AT ? 'FAIL' : x.share > WARN_AT ? 'WARN' : null;
    ctx.log(`${x.sel}: ${Math.round(x.share * 100)}% empty (above ${x.above}px, below ${x.below}px, beside ${x.side}px² of ${x.cw}x${x.h})`);
    if (!sev) continue;
    const pct = Math.round(x.share * 100), parts = [x.above && `${x.above}px above its first content`, x.between && `${x.between}px of empty rows between its content`, x.below && `${x.below}px under its last (${x.last ? x.last.split(' > ').pop() : 'content'})`, x.side && `${Math.round((x.side / (x.cw * x.h)) * 100)}% beside content that covers under half the container`].filter(Boolean);
    const f = {
      check: 'empty-area', sev, id: 0, sel: x.sel, text: x.text,
      msg: x.last ? `${pct}% of the section is empty: ${parts.join(', ')}, in its ${x.h}px of rows (WARN over ${WARN_AT * 100}%, FAIL over ${FAIL_AT * 100}%)` : `the section shows no content at all: ${x.h}px of ground`,
    };
    const p = ctx.place(x.docs[0]);
    if (p.stop != null) {
      const y = ctx.stopY[p.stop], on = (d, ref) => { const t = Math.max(0, d.top - y), b = Math.min(ctx.vh, d.top + d.height - y); if (b - t >= 2) p.rects.push({ left: d.left, top: t, width: d.width, height: b - t, ...(ref ? { ref: true } : {}) }); };
      on(x.sec, true);
    }
    F.push(Object.assign(f, p));
  }
  return F;
}
  return { id, phase, checks, fixes, summary, flags, run };
})();

const basicsMod = (() => {
// the professional basics every finished site has, whatever its look (2.5.1: what the 44-site test found missing):
// it can be used by keyboard and screen reader, its forms say what went wrong, its head names it
// when it is shared, and its words claim nothing the brief did not give.
//   access     a11y-name (a link, button, tab or toggle with no accessible name), img-alt (a content picture with no alt,
//              a role="img" with no label), field-label (a field without a label you can see: a placeholder or an
//              aria-label alone is none), heading-order (a heading level skipped: FAIL in main, WARN in the header and
//              footer), tabindex (a tabindex above 0), focus-ring (a stylesheet rule that removes the outline on focus and
//              puts nothing in its place), menu-toggle (the phone menu button without aria-expanded, or one that never
//              changes it), each FAIL; skip-link (no skip link as the first Tab stop, WARN)
//   keyboard   at the first width the page is walked with the Tab key from its top through the first screen and past the
//              main action: focus-visible (a focused control that shows no change, or one under 3:1 against its ground,
//              or that cannot be seen at all, FAIL; a ring that fades in, WARN), focus-hidden (a focused control under
//              the fixed header or bar: wholly FAIL, partly WARN)
//   head       lang (no <html lang>, or not a language tag, FAIL; the words in another language than it names, WARN),
//              page-meta (no <title>, or a title and description with the same words, FAIL; no description, WARN),
//              share-meta (og:title, og:description, og:image, twitter:card, an icon or theme-color missing, WARN)
//   claims     action-repeat (one action on three controls or more on one screen FAIL; twice on a desktop's first
//              screen, the nav's and the hero's, WARN), map-link (a directions link or map search with no street in it, or
//              a search for a town alone, FAIL), open-now (an open-now line beside hours marked data-assumed FAIL; beside
//              hours nothing marks as given or assumed, WARN), assumed (every [data-assumed] fact, listed for the report,
//              WARN), run-on (a heading whose grey second sentence follows the first with no stop: "Rooms and prices
//              Breakfast included", FAIL)
//   forms      form-fields (paste blocked FAIL; an email, name, phone or count field without its type, autocomplete or
//              inputmode, a submit button disabled before anything is typed, or no status line, WARN), form-send (a thank-you
//              line ready to show with nothing to send it to FAIL; a mailto: on .example, the stand-in the report lists,
//              WARN)
// Read on the walked tab: the page-wide reads and the Tab walk at the first width, action-repeat at every width,
// menu-toggle at the first width under 1024 that shows the menu button. Drawn mocks (a UI fragment, a role="img" picture,
// an aria-hidden part) are pictures and are left out, but a pause button on one is a control.
const id = 'basics';
const phase = 'width';
const checks = [
  { id: 'a11y-name', sev: 'FAIL', what: 'a link, button, tab, switch or other control with no accessible name' },
  { id: 'img-alt', sev: 'FAIL', what: 'a content picture with no alt (a decorative one takes alt=""), or a role="img" with no label' },
  { id: 'field-label', sev: 'FAIL', what: 'a form field without a label you can see (a placeholder or an aria-label alone)' },
  { id: 'heading-order', sev: 'FAIL', what: 'a heading level skipped (h2 to h4): FAIL in main, WARN in the header or footer' },
  { id: 'tabindex', sev: 'FAIL', what: 'a tabindex above 0, which takes the element out of the reading order' },
  { id: 'focus-ring', sev: 'FAIL', what: 'a stylesheet rule that removes the outline on focus and puts no change in its place' },
  { id: 'focus-visible', sev: 'FAIL', what: 'a control reached with Tab that shows no change, under 3:1 against its ground, or cannot be seen (a ring that fades in WARNs)' },
  { id: 'focus-hidden', sev: 'FAIL', what: 'a control reached with Tab hidden under the fixed header or bar (wholly FAIL, partly WARN)' },
  { id: 'skip-link', sev: 'WARN', what: 'no skip link to the content as the first Tab stop' },
  { id: 'menu-toggle', sev: 'FAIL', what: 'the phone menu button without aria-expanded, or one that never changes it when the menu opens' },
  { id: 'lang', sev: 'FAIL', what: '<html lang> missing or no language tag (FAIL); the page written in another language than it names (WARN)' },
  { id: 'page-meta', sev: 'FAIL', what: 'no <title>, or a title and description with the same words (FAIL); no meta description (WARN)' },
  { id: 'share-meta', sev: 'WARN', what: 'og:title, og:description, og:image, twitter:card, an icon or theme-color missing' },
  { id: 'action-repeat', sev: 'FAIL', what: 'one action on three controls or more on one screen (FAIL); on two on a desktop first screen (WARN)' },
  { id: 'map-link', sev: 'FAIL', what: 'a directions link or map search with no street in it, or a search for a whole town' },
  { id: 'open-now', sev: 'FAIL', what: 'an open-now line read from hours marked data-assumed (FAIL), or from hours nothing marks as given (WARN)' },
  { id: 'assumed', sev: 'WARN', what: 'the prices, hours, dates and places marked data-assumed: listed for the report' },
  { id: 'run-on', sev: 'FAIL', what: 'a heading whose second sentence (its grey run-on) follows the first with no full stop' },
  { id: 'form-fields', sev: 'FAIL', what: 'paste blocked in a field (FAIL); a field without its type, autocomplete or inputmode, a submit disabled at rest, no status line (WARN)' },
  { id: 'form-send', sev: 'FAIL', what: 'a thank-you line ready with nothing to send the form to (FAIL); a mailto: stand-in on .example (WARN)' },
];
const fixes = {
  'a11y-name': 'give the control words: its text, or an aria-label in the page\'s language for an icon-only button',
  'img-alt': 'write alt saying what the photograph shows (alt="" for a decorative one); a drawn picture with role="img" takes an aria-label',
  'field-label': 'put a <label for> with the field\'s name above it (references/system.md, Forms); a placeholder is no label',
  'heading-order': 'step down one level at a time (h1, h2, h3): change the tag, not the look; a footer\'s column heads are h3',
  'tabindex': 'remove the positive tabindex: the order of the markup is the order of the Tab key',
  'focus-ring': 'keep the kit\'s :focus-visible ring, or put a change of the same strength (a 2px line in --action) in the rule that removes it',
  'focus-visible': 'keep the kit\'s ring (system.css :focus-visible, 2px in --action, there at once); a control that hides itself shows on focus',
  'focus-hidden': 'a focused control must stay in view: nothing fixed may cover it (the header is opaque and --nav tall; leave room under it)',
  'skip-link': 'add the starter\'s skip link as the header\'s first child: <a class="skip-link" href="#top">Skip to content</a>',
  'menu-toggle': 'use the starter\'s button: <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">; system.js flips it',
  'lang': 'set <html lang> to the language the page is written in, from the brief ("de" for a German page)',
  'page-meta': 'write a <title> "Name: what it is for whom or where" and a one-sentence description in other words (starter.html)',
  'share-meta': 'copy the head block of starter.html: og tags, twitter:card, the icon and theme-color (references/system.md, Head)',
  'action-repeat': 'show the action once a screen besides the nav\'s button: the hero\'s, the close\'s or the phone bar\'s, never all at once',
  'map-link': 'with a street from the brief, "Get directions" to its search; a district only: "See the area"; a town only: no map link',
  'open-now': 'take the hours from the brief; assumed hours carry data-assumed and no open-now line (copy.md)',
  'assumed': 'list each assumed fact in the report for the client to confirm, or take it from the brief',
  'run-on': 'end the heading\'s first sentence with a full stop before its grey second one ("Rooms and prices. Breakfast included.")',
  'form-fields': 'give each field its type, autocomplete and inputmode, never block paste or disable the button before a submit, and add the status line (references/system.md, Forms)',
  'form-send': 'send the form to the client\'s address (data-endpoint) and show the confirmation only after it answers; list a mailto stand-in in the report',
};
const summary = [
  '  access     a11y-name, img-alt, field-label, heading-order (FAIL in main, WARN in header and footer), tabindex, focus-ring,',
  '             menu-toggle (aria-expanded on the phone menu button, changed on a click), each FAIL; skip-link (WARN)',
  '  keyboard   focus-visible (a control reached with Tab that shows no change, under 3:1, or nothing you can see, FAIL; a',
  '             ring that fades in WARN), focus-hidden (under the fixed header or bar: wholly FAIL, partly WARN); first width',
  '  head       lang (missing or no tag FAIL, the text in another language WARN), page-meta (no title, or title = description',
  '             FAIL; no description WARN), share-meta (og:*, twitter:card, icon, theme-color, WARN)',
  '  claims     action-repeat (one action 3+ times on a screen FAIL, nav + hero on a desktop WARN), map-link (no street, or a',
  '             whole town, FAIL), open-now (from data-assumed hours FAIL), assumed (each data-assumed fact listed, WARN),',
  '             run-on (a heading\'s grey sentence with no stop before it, FAIL)',
  '  forms      form-fields (paste blocked FAIL; type, autocomplete, inputmode, a pre-disabled button, no status line WARN),',
  '             form-send (a thank-you with nothing to send to FAIL; a mailto: on .example, the stand-in, WARN)',
].join('\n');
const flags = [];
const quick = true;
// the menu button is read once a run, at the first width that shows it
let toggleDone = false;

// ---------------------------------------------------------------- in the page: shared helpers, sent with every probe
const LIB = String.raw`
  const DRAWN = '[data-ui], .ui[class*=ui-], [role="img"], [aria-hidden="true"], [inert], [data-diagram], .d-win, .d-chat, .ly-piece, .dw, .app-frame, .device, [data-ly-steps]';
  const PAUSE = '.loop-pause, .ui-pause, [data-pause]';
  const drawn = (el) => !!(el && el.closest && el.closest(DRAWN)) && !(el.matches && el.matches(PAUSE));
  const sel = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) { const same = [...p.children].filter((x) => x.tagName === e.tagName); if (same.length > 1) s += ':nth-of-type(' + (same.indexOf(e) + 1) + ')'; }
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const doc = (el) => { const r = el.getBoundingClientRect(); return { left: Math.round(Math.max(0, r.left)), top: Math.round(r.top + scrollY), width: Math.round(Math.max(2, r.width)), height: Math.round(Math.max(2, r.height)) }; };
  const view = (el) => { const r = el.getBoundingClientRect(); return { left: Math.round(r.left), top: Math.round(r.top), width: Math.round(r.width), height: Math.round(r.height) }; };
  const shown = (el) => { if (!el.getClientRects().length) return false; const cs = getComputedStyle(el); return cs.visibility !== 'hidden'; };
  const squash = (t) => String(t || '').replace(/\s+/g, ' ').trim();
  // the accessible name, as a screen reader builds it for the common cases
  const nameOf = (el) => {
    const by = el.getAttribute('aria-labelledby');
    if (by) { const t = squash(by.split(/\s+/).map((i) => (document.getElementById(i) || {}).textContent || '').join(' ')); if (t) return t; }
    const al = squash(el.getAttribute('aria-label')); if (al) return al;
    if (el.matches('input[type=submit], input[type=button], input[type=reset]')) return squash(el.value) || (el.type === 'submit' ? 'Submit' : el.type === 'reset' ? 'Reset' : '');
    if (el.matches('input[type=image]')) return squash(el.alt);
    let t = '';
    // a control in a closed panel (visibility hidden until it opens) is named by its words all the same
    const shut = getComputedStyle(el).visibility === 'hidden';
    const walk = (n) => {
      for (const c of n.childNodes) {
        if (c.nodeType === 3) { t += c.textContent; continue; }
        if (c.nodeType !== 1 || c.getAttribute('aria-hidden') === 'true') continue;
        const cs = getComputedStyle(c); if (cs.display === 'none' || (!shut && cs.visibility === 'hidden')) continue;
        if (c.tagName === 'IMG') { t += ' ' + (c.getAttribute('alt') || ''); continue; }
        if (c.tagName.toLowerCase() === 'svg') { const tt = c.querySelector('title'); t += ' ' + (c.getAttribute('aria-label') || (tt && tt.textContent) || ''); continue; }
        const cl = c.getAttribute('aria-label'); if (cl) { t += ' ' + cl; continue; }
        walk(c); t += ' ';
      }
    };
    walk(el);
    return squash(t) || squash(el.getAttribute('title'));
  };
  // a colour as [r, g, b, a] (0-255, a 0-1), whatever the browser writes (rgb, oklab, color-mix results)
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
  const rgba = (c) => {
    if (!c || c === 'transparent') return [0, 0, 0, 0];
    cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255];
  };
  const over = (top, under) => { const a = top[3]; return [top[0] * a + under[0] * (1 - a), top[1] * a + under[1] * (1 - a), top[2] * a + under[2] * (1 - a), 1]; };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // the plain ground behind an element (null under a photograph or a gradient: not judged)
  const groundOf = (el) => {
    const layers = [];
    for (let e = el.parentElement; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return null;
      const c = rgba(cs.backgroundColor); if (c[3] > 0) { layers.push(c); if (c[3] >= 0.99) break; }
    }
    let g = [255, 255, 255, 1]; for (const c of layers.reverse()) g = over(c, g); return g;
  };
`;

// the page-wide reads, once at the first width
function pageProbe() {
  /* LIB */
  const out = { names: [], alts: [], labels: [], heads: [], tabidx: [], rings: [], lang: null, meta: {}, maps: [], openNow: [], assumed: [], runOn: [], forms: [] };
  // a11y-name
  const CTL = 'a[href], button, [role=button], [role=link], [role=tab], [role=switch], [role=checkbox], [role=radio], [role=menuitem], [role=option], summary, [tabindex]:not([tabindex^="-"])';
  for (const el of document.querySelectorAll(CTL)) {
    if (el.matches('input, select, textarea, main, section, body') || drawn(el) || !el.getClientRects().length) continue;
    if (nameOf(el)) continue;
    out.names.push({ sel: sel(el), what: el.tagName.toLowerCase() + (el.getAttribute('role') ? '[role=' + el.getAttribute('role') + ']' : '') + (el.getAttribute('href') ? ' to ' + el.getAttribute('href').slice(0, 40) : ''), doc: doc(el) });
  }
  // img-alt
  for (const el of document.querySelectorAll('img, [role="img"]')) {
    const ph = el.closest('[aria-hidden="true"], [inert]'); if (ph) continue;
    const up = el.parentElement && el.parentElement.closest('[role="img"]'); if (up) continue;
    if (el.tagName === 'IMG') {
      if (el.closest('[data-ui], .ui[class*=ui-]')) continue;
      const r = el.getBoundingClientRect(); if (r.width && r.width < 4 && r.height < 4) continue;
      if (!el.hasAttribute('alt')) out.alts.push({ sev: 'FAIL', sel: sel(el), src: /^data:/.test(el.getAttribute('src') || '') ? 'a data: picture' : (el.currentSrc || el.getAttribute('src') || '').split('/').pop().slice(0, 50), why: 'has no alt', doc: doc(el) });
      else if (/\.(jpe?g|png|webp|avif|gif|svg)$/i.test(el.alt.trim()) || /^(image|photo|picture|img|bild|foto)\s*\d*$/i.test(el.alt.trim())) out.alts.push({ sev: 'WARN', sel: sel(el), src: (el.getAttribute('src') || '').split('/').pop().slice(0, 50), why: 'has alt "' + el.alt.trim().slice(0, 40) + '", a file name or a bare word, not what it shows', doc: doc(el) });
    } else if (!squash(el.getAttribute('aria-label')) && !squash(el.getAttribute('aria-labelledby') && nameOf(el)) && !el.querySelector(':scope > title') && el.getClientRects().length) {
      out.alts.push({ sev: 'FAIL', sel: sel(el), src: '', why: 'is a role="img" picture with no aria-label', doc: doc(el) });
    }
  }
  // field-label
  for (const el of document.querySelectorAll('input, select, textarea')) {
    if (/^(hidden|submit|button|reset|image)$/.test(el.type) || drawn(el) || !el.getClientRects().length) continue;
    const vis = (l) => { const r = l.getBoundingClientRect(); const cs = getComputedStyle(l); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.clipPath !== 'inset(50%)' && !/rect\(0(px)?,? 0(px)?,? 0(px)?,? 0(px)?\)/.test(cs.clip) && squash(l.textContent); };
    const labs = [...(el.labels || [])];
    const by = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean).map((i) => document.getElementById(i)).filter(Boolean);
    if (labs.some(vis) || by.some(vis)) continue;
    const why = labs.length ? 'its <label> is hidden' : el.getAttribute('placeholder') ? 'only a placeholder ("' + squash(el.getAttribute('placeholder')).slice(0, 30) + '") names it' : el.getAttribute('aria-label') ? 'only an aria-label names it' : 'nothing names it';
    out.labels.push({ sel: sel(el), what: el.tagName.toLowerCase() + (el.type ? '[type=' + el.type + ']' : ''), why, doc: doc(el) });
  }
  // heading-order
  let prev = 0;
  for (const el of document.querySelectorAll('h1, h2, h3, h4, h5, h6, [role=heading][aria-level]')) {
    if (drawn(el) || !el.getClientRects().length) continue;
    const lv = el.matches('[role=heading]') ? +el.getAttribute('aria-level') : +el.tagName[1];
    if (prev && lv > prev + 1) out.heads.push({ sev: el.closest('header, footer, [role=contentinfo], [role=banner]') && !el.closest('main') ? 'WARN' : 'FAIL', sel: sel(el), text: squash(el.textContent).slice(0, 50), from: prev, to: lv, doc: doc(el) });
    prev = lv;
  }
  // tabindex
  for (const el of document.querySelectorAll('[tabindex]')) { const n = parseInt(el.getAttribute('tabindex'), 10); if (n > 0 && !drawn(el)) out.tabidx.push({ sel: sel(el), n, doc: doc(el) }); }
  // focus-ring: a rule on :focus or :focus-visible that removes the outline and sets nothing else that shows
  const seenR = new Set();
  const scan = (rules, href) => {
    for (const r of rules) {
      if (r.cssRules && !r.selectorText) { try { scan(r.cssRules, href); } catch (e) { /* none */ } continue; }
      if (!r.selectorText || !/:focus/.test(r.selectorText) || !r.style) continue;
      const s = r.style, ow = s.getPropertyValue('outline-width'), os = s.getPropertyValue('outline-style'), o = s.getPropertyValue('outline');
      const off = /^(none|0|0px)$/.test(String(o).trim()) || os === 'none' || /^0(px)?$/.test(ow);
      if (!off) continue;
      const rep = ['box-shadow', 'border-color', 'border-top-color', 'border-bottom-color', 'border-left-color', 'border-width', 'border-bottom-width', 'background', 'background-color', 'text-decoration', 'text-decoration-line', 'color', 'transform'].some((p) => s.getPropertyValue(p));
      if (rep || seenR.has(r.selectorText)) continue;
      seenR.add(r.selectorText);
      out.rings.push({ sel: r.selectorText.slice(0, 90), file: (href || 'the page').split('/').pop() });
    }
  };
  for (const sh of document.styleSheets) { try { scan(sh.cssRules, sh.href); } catch (e) { /* another origin */ } }
  // lang, and the language the words are in (stop words over the main text)
  const lang = document.documentElement.getAttribute('lang');
  const textOf = (root) => { let t = ''; const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); for (let n = w.nextNode(); n && t.length < 20000; n = w.nextNode()) { const p = n.parentElement; if (!p || drawn(p) || p.closest('script, style, noscript, template, code, pre')) continue; t += ' ' + n.textContent; } return t; };
  const words = textOf(document.querySelector('main') || document.body).toLowerCase().match(/\p{L}+/gu) || [];
  const STOP = {
    en: 'the and of to in for with is our your we you on at from are this that it by or',
    de: 'der die das und mit für ist wir sie nicht auf zu im ein eine den dem von bei oder ihr uns auch',
    fr: 'le la les et des du pour avec est nous vous une un dans sur au aux pas ce qui',
    es: 'el la los las y de del para con es una un en por que su al nuestro',
    it: 'il lo gli le e di del per con è una un nel che della dei sono',
    nl: 'de het een en van voor met is wij op bij niet ons ook zijn naar',
    sv: 'och att det som en ett för med är vi på av till inte har',
    da: 'og at det som en et for med er vi på af til ikke har',
    pt: 'o os as e de do da para com é uma um em por que no na',
  };
  const score = {}; for (const [k, v] of Object.entries(STOP)) { const set = new Set(v.split(' ')); score[k] = words.filter((w) => set.has(w)).length; }
  out.lang = { lang, words: words.length, score };
  // page-meta and share-meta
  const m = (q) => { const e = document.querySelector(q); return e ? squash(e.getAttribute('content') || e.getAttribute('href') || '') : null; };
  out.meta = { title: squash(document.title), desc: m('meta[name="description"]'), ogTitle: m('meta[property="og:title"]'), ogDesc: m('meta[property="og:description"]'), ogImage: m('meta[property="og:image"]'), card: m('meta[name="twitter:card"]'), icon: m('link[rel~="icon"]'), theme: m('meta[name="theme-color"]') };
  // map-link: a map search or directions link and what its query holds
  const MAPS = /(openstreetmap\.org|google\.[a-z.]+\/maps|maps\.google\.|goo\.gl\/maps|maps\.apple\.com|bing\.com\/maps|here\.com|waze\.com)/i;
  for (const a of document.querySelectorAll('a[href]')) {
    const href = a.getAttribute('href'); if (!MAPS.test(href) || drawn(a)) continue;
    let q = '';
    try { const u = new URL(href, location.href); q = u.searchParams.get('query') || u.searchParams.get('q') || u.searchParams.get('daddr') || u.searchParams.get('destination') || u.searchParams.get('address') || ''; if (!q) { const mm = u.pathname.match(/\/maps\/(?:search|place|dir)\/([^/@]+)/); if (mm) q = decodeURIComponent(mm[1]); } } catch (e) { /* bad url */ }
    out.maps.push({ sel: sel(a), href: href.slice(0, 120), q: squash(q.replace(/\+/g, ' ')), label: nameOf(a), doc: doc(a), shown: shown(a) });
  }
  // open-now and assumed facts
  const hours = [...document.querySelectorAll('dl.hours')];
  const hoursAssumed = hours.some((d) => d.matches('[data-assumed]') || d.querySelector('[data-assumed]'));
  for (const el of document.querySelectorAll('[data-open-now]')) { const t = squash(el.textContent); if (t && shown(el)) out.openNow.push({ sel: sel(el), text: t.slice(0, 60), assumed: hoursAssumed, doc: doc(el) }); }
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('[data-open-now]') || drawn(el) || el.closest('script, style, template')) continue;
    if ([...el.childNodes].some((n) => n.nodeType === 3 && /\b(open now|now open|jetzt geöffnet|jetzt offen|ouvert maintenant|abierto ahora|aperto ora|nu open|öppet nu|åben nu)\b/i.test(n.textContent)) && shown(el)) out.openNow.push({ sel: sel(el), text: squash(el.textContent).slice(0, 60), assumed: hoursAssumed, written: true, doc: doc(el) });
  }
  out.anyAssumed = !!document.querySelector('[data-assumed]');
  out.hours = hours.length;
  for (const el of document.querySelectorAll('[data-assumed]')) { if (el.parentElement && el.parentElement.closest('[data-assumed]')) continue; out.assumed.push({ sel: sel(el), text: squash(el.innerText || el.textContent || el.getAttribute('content') || '').slice(0, 60), doc: el.getClientRects().length ? doc(el) : null }); }
  // run-on: a heading whose later part (a span in another colour or .muted) starts a new sentence with no stop before it
  for (const h of document.querySelectorAll('h1, h2, h3')) {
    if (drawn(h) || !shown(h)) continue;
    const hc = getComputedStyle(h).color;
    for (const c of h.children) {
      if (!/^(SPAN|EM|SMALL|I|B|STRONG)$/.test(c.tagName) || c.closest('.ly-word, .ly-pic, .ly-mark')) continue;
      const other = c.classList.contains('muted') || getComputedStyle(c).color !== hc;
      if (!other) continue;
      let before = ''; for (let n = c.previousSibling; n; n = n.previousSibling) { if (n.nodeType === 1 && n.tagName === 'BR') { before = '.'; break; } before = (n.textContent || '') + before; if (squash(before)) break; }
      const b = squash(before), t = squash(c.textContent);
      if (!b || !t || /[.!?:;,…–—)»"”’]$/.test(b) || !/^[\p{Lu}\d]/u.test(t)) continue;
      out.runOn.push({ sel: sel(h), text: squash(h.textContent).slice(0, 70), at: b.slice(-24) + ' | ' + t.slice(0, 24), doc: doc(h) });
      break;
    }
  }
  // forms
  for (const f of document.querySelectorAll('form')) {
    if (drawn(f) || !shown(f)) continue;
    const info = { sel: sel(f), doc: doc(f), action: (f.getAttribute('action') || '').trim(), endpoint: (f.dataset.endpoint || '').trim(), status: !!f.querySelector('[role=status], [aria-live], output, [data-form-status]'), fields: [], disabled: false, paste: [], thanks: '' };
    const sub = f.querySelector('button:not([type=button]):not([type=reset]), input[type=submit]');
    info.disabled = !!(sub && (sub.disabled || sub.getAttribute('aria-disabled') === 'true'));
    for (const el of f.querySelectorAll('input, select, textarea')) {
      if (/^(hidden|submit|button|reset|image|checkbox|radio|file)$/.test(el.type) || !el.getClientRects().length) continue;
      const lab = squash([...(el.labels || [])].map((l) => l.textContent).join(' ') + ' ' + (el.name || '') + ' ' + (el.id || '') + ' ' + (el.getAttribute('aria-label') || '')).toLowerCase();
      const ev = new ClipboardEvent('paste', { bubbles: true, cancelable: true, clipboardData: new DataTransfer() });
      const blocked = el.hasAttribute('onpaste') || !el.dispatchEvent(ev);
      if (blocked) info.paste.push(sel(el));
      const kind = /e-?mail/.test(lab) ? 'email' : /\b(phone|tel|telefon|telephone|mobile|handy)\b/.test(lab) ? 'tel' : /\b(guests?|people|persons?|gäste|personen|quantity|qty|anzahl|number of|count)\b/.test(lab) ? 'count' : /\b(name|vorname|nachname|full name)\b/.test(lab) && !/\b(company|firma|business|event)\b/.test(lab) ? 'name' : '';
      if (!kind) continue;
      const ac = (el.getAttribute('autocomplete') || '').toLowerCase(), im = (el.getAttribute('inputmode') || '').toLowerCase();
      const miss = kind === 'email' ? [el.type !== 'email' && im !== 'email' ? 'type="email"' : '', !/email/.test(ac) ? 'autocomplete="email"' : ''] : kind === 'tel' ? [el.type !== 'tel' ? 'type="tel"' : '', !/tel/.test(ac) ? 'autocomplete="tel"' : ''] : kind === 'count' ? [el.type !== 'number' && !/numeric|decimal/.test(im) && el.tagName !== 'SELECT' ? 'inputmode="numeric"' : ''] : [!/name/.test(ac) && ac !== 'off' ? 'autocomplete="name"' : ''];
      const m2 = miss.filter(Boolean); if (m2.length) info.fields.push({ sel: sel(el), kind, miss: m2 });
    }
    // a thank-you line ready in the form or right after it (shown or hidden), with nowhere to send to
    const THANKS = /\b(thank you|thanks|we('| ha)ve (got|received)|(request|message|booking|order|enquiry|inquiry) (is )?(sent|received|on its way)|danke|vielen dank|gesendet|merci|gracias|grazie|tack|tak for)\b/i;
    const near = [f, f.nextElementSibling].filter(Boolean);
    for (const n of near) { const t = squash(n.textContent); const mm = t.match(THANKS); if (mm) { info.thanks = mm[0]; break; } }
    if (!info.thanks && THANKS.test(f.dataset.sent || '') && !info.endpoint) info.thanksAttr = true;
    out.forms.push(info);
  }
  return out;
}

// every control the Tab key can reach, read at rest (nothing focused), so a focus can be told from the rest look
function restProbe() {
  /* LIB */
  if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();
  const look = (el) => {
    const cs = getComputedStyle(el), b = getComputedStyle(el, '::before'), a = getComputedStyle(el, '::after');
    const pseudo = (p) => [p.content, p.opacity, p.transform, p.backgroundColor, p.borderBottomColor, p.width, p.boxShadow].join('|');
    return { outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor, shadow: cs.boxShadow, border: [cs.borderTopColor, cs.borderBottomColor, cs.borderTopWidth, cs.borderBottomWidth].join(' '), bg: cs.backgroundColor, color: cs.color, deco: cs.textDecorationLine + ' ' + cs.textDecorationColor, pseudo: pseudo(b) + '#' + pseudo(a), opacity: cs.opacity };
  };
  window.__bx = { look, rest: new Map() };
  const Q = 'a[href], button, input, select, textarea, summary, [tabindex], [contenteditable="true"]';
  for (const el of document.querySelectorAll(Q)) { if (!el.disabled) window.__bx.rest.set(el, look(el)); }
  // a start point before the first element: Tab then lands on the page's first stop
  const s = document.createElement('span'); s.tabIndex = -1; s.setAttribute('data-bx-start', ''); s.style.cssText = 'position:absolute;left:0;top:0;width:1px;height:1px;outline:none';
  document.body.prepend(s); scrollTo(0, 0); s.focus({ preventScroll: true });
  const hero = document.querySelector('main section, main > *, .hero');
  const main = (hero && (hero.querySelector('.btn--primary') || hero.querySelector('a.btn, button.btn'))) || document.querySelector('main .btn--primary');
  window.__bx.main = main || null;
  return { vh: innerHeight, main: main ? sel(main) : null };
}

// the control the last Tab reached: how it shows its focus, and whether anything fixed covers it
function focusProbe(late) {
  /* LIB */
  const bx = window.__bx; const el = document.activeElement;
  const st = document.querySelector('[data-bx-start]'); if (st && el !== st) st.remove();
  if (!el || el === document.body || el === document.documentElement || el.matches('[data-bx-start]')) return { none: true };
  const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
  const info = { sel: sel(el), tag: el.tagName.toLowerCase(), text: nameOf(el).slice(0, 50), view: view(el), doc: doc(el), main: el === bx.main, inHeader: !!el.closest('header, .nav'), skip: el.matches('a[href^="#"]') && /skip|zum inhalt|springen|contenu|contenido|contenuto|inhoud|innehåll|indhold/i.test(nameOf(el)), href: el.getAttribute('href') || '' };
  // nothing to see: no box, see-through, clipped to a pixel
  const area = r.width * r.height;
  let opa = 1; for (let e = el; e && e !== document.documentElement; e = e.parentElement) opa *= parseFloat(getComputedStyle(e).opacity) || 0;
  info.invisible = area < 16 || opa < 0.1 || cs.visibility === 'hidden' || /inset\(50%\)/.test(cs.clipPath) || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth;
  // the change from rest, and its contrast against the ground
  const rest = bx.rest.get(el); const now = bx.look(el);
  // the ground round the box, where a ring draws: a photograph, canvas or video there (a pause disc on a moving picture)
  // has no one colour, so the ring is not measured against it
  const onPicture = [[r.left - 3, r.top + r.height / 2], [r.right + 3, r.top + r.height / 2], [r.left + r.width / 2, r.top - 3], [r.left + r.width / 2, r.bottom + 3]].some(([x, y]) => {
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return false;
    // the first layer that paints there: a see-through wrapper over a canvas is passed through
    for (const h of document.elementsFromPoint(x, y)) {
      if (el.contains(h) || h.contains(el)) continue;
      if (/^(IMG|CANVAS|VIDEO|PICTURE)$/.test(h.tagName) || getComputedStyle(h).backgroundImage !== 'none') return true;
      if (rgba(getComputedStyle(h).backgroundColor)[3] > 0.5) return false;
    }
    return false;
  });
  // a picture larger than the control lying under its box (a canvas the pointer passes through is never hit above)
  const underPic = [...document.querySelectorAll('img, canvas, video')].some((p) => {
    if (el.contains(p) || !p.getClientRects().length) return false;
    const q = p.getBoundingClientRect();
    return q.width * q.height > r.width * r.height && q.left < r.left - 2 && q.right > r.right + 2 && q.top < r.top - 2 && q.bottom > r.bottom + 2;
  });
  const g = onPicture || underPic ? null : groundOf(el) || null; info.ground = !!g;
  let best = 0, changed = false, unmeasured = false;
  const vs = (c) => { const k = rgba(c); if (k[3] === 0) return 0; return g ? ratio(over(k, g), g) : 99; };
  if (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 1) { changed = true; best = Math.max(best, vs(cs.outlineColor)); }
  if (!rest || now.shadow !== rest.shadow) { if (cs.boxShadow && cs.boxShadow !== 'none') { changed = true; for (const m of cs.boxShadow.matchAll(/(rgba?\([^)]*\)|oklab\([^)]*\)|oklch\([^)]*\)|color\([^)]*\)|#[0-9a-f]{3,8})/gi)) best = Math.max(best, vs(m[1])); } }
  if (rest && now.border !== rest.border && parseFloat(cs.borderBottomWidth) >= 1) { changed = true; best = Math.max(best, vs(cs.borderBottomColor), vs(cs.borderTopColor)); }
  if (rest && now.bg !== rest.bg) { changed = true; const a = rgba(rest.bg), b = rgba(now.bg); const base = g || [255, 255, 255, 1]; best = Math.max(best, ratio(over(a, base), over(b, base))); }
  if (rest && now.deco !== rest.deco && /underline/.test(now.deco)) { changed = true; best = Math.max(best, vs(cs.textDecorationColor === 'currentcolor' ? cs.color : cs.textDecorationColor)); }
  if (rest && (now.pseudo !== rest.pseudo || now.color !== rest.color)) { changed = true; unmeasured = true; }
  info.changed = changed; info.best = Math.round(best * 100) / 100; info.unmeasured = unmeasured;
  // covered: the sample points of its box that land on a fixed or sticky part it is not inside
  const fixedOf = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) { const p = getComputedStyle(x).position; if (p === 'fixed' || p === 'sticky') return x; } return null; };
  const pts = [[0.5, 0.5], [0.12, 0.2], [0.88, 0.2], [0.12, 0.8], [0.88, 0.8]].map(([a, b]) => [r.left + r.width * a, r.top + r.height * b]).filter(([x, y]) => x >= 0 && y >= 0 && x < innerWidth && y < innerHeight);
  let covered = 0, coverBy = '';
  for (const [x, y] of pts) { const hit = document.elementFromPoint(x, y); if (!hit || el.contains(hit) || hit.contains(el)) continue; const fx = fixedOf(hit); if (fx && !fx.contains(el)) { covered++; coverBy = sel(fx); } }
  info.covered = pts.length ? covered / pts.length : 0; info.coverBy = coverBy; info.inView = pts.length > 0;
  return info;
}

// the phone menu button: its state attribute before and after a click
function toggleProbe(step) {
  /* LIB */
  const cands = [...document.querySelectorAll('header button, .nav button, [aria-controls][aria-expanded], .nav__toggle')].filter((b) => shown(b) && !drawn(b) && b.getBoundingClientRect().width > 8);
  const t = cands.find((b) => b.matches('.nav__toggle, [class*=toggle], [class*=burger], [class*=menu-btn], [class*=hamburger]') || /\b(menu|menü|navigation|nav)\b/i.test(nameOf(b)));
  if (!t) return null;
  if (step === 'click') { t.click(); return { clicked: true }; }
  return { sel: sel(t), text: nameOf(t), has: t.hasAttribute('aria-expanded'), value: t.getAttribute('aria-expanded'), doc: doc(t), view: view(t) };
}

// the controls on the first screen, grouped by what they say
function screenProbe() {
  /* LIB */
  const vh = innerHeight, vw = innerWidth, list = [];
  for (const el of document.querySelectorAll('a[href], button, [role=button]')) {
    if (drawn(el) || !shown(el)) continue;
    const r = el.getBoundingClientRect(); if (r.width < 24 || r.height < 16 || r.bottom <= 0 || r.top >= vh || r.right <= 0 || r.left >= vw) continue;
    let opa = 1; for (let e = el; e && e !== document.documentElement; e = e.parentElement) opa *= parseFloat(getComputedStyle(e).opacity) || 0;
    if (opa < 0.2 || el.matches('.skip-link')) continue;
    const label = nameOf(el).toLowerCase().replace(/[→↗›»>←‹«<]/g, '').replace(/\s+/g, ' ').trim();
    if (label.length < 3) continue;
    const where = el.closest('header, .nav') ? 'nav' : el.closest('.actionbar, [class*=actionbar], [class*=sticky]') || (() => { for (let x = el; x && x !== document.body; x = x.parentElement) { const p = getComputedStyle(x).position; if (p === 'fixed' || p === 'sticky') return true; } return false; })() ? 'bar' : el.closest('.hero, main > section:first-of-type, main > :first-child') ? 'hero' : 'page';
    list.push({ label, sel: sel(el), where, view: view(el), btn: el.matches('.btn, button, [role=button]') });
  }
  return { list };
}

const call = (fn, arg) => '(' + fn.toString().replace('/* LIB */', () => LIB) + ')(' + JSON.stringify(arg ?? null) + ')';

async function run(ctx) {
  const { tab } = ctx, F = [];
  if (ctx.first) toggleDone = false;
  const put = (f, d) => Object.assign(f, d ? ctx.place(d) : { stop: null, rects: [] });
  const mobile = ctx.width < 700;

  // ---------------------------------------------------------------- action-repeat, at every width (the first screen)
  await tab.eval('scrollTo(0, 0)').catch(() => {}); await ctx.sleep(250);
  const S = await ctx.safe('action-repeat', () => tab.eval(call(screenProbe), 20000));
  if (S) {
    const groups = new Map(); for (const x of S.list) { if (!groups.has(x.label)) groups.set(x.label, []); groups.get(x.label).push(x); }
    let shot = null;
    for (const [label, xs] of groups) {
      if (xs.length < 2 || !xs.some((x) => x.btn)) continue;
      const where = xs.map((x) => x.where);
      const sev = xs.length >= 3 ? 'FAIL' : (!mobile && ctx.width >= 1000 && where.includes('nav') && where.includes('hero')) ? 'WARN' : null;
      if (!sev) continue;
      if (shot == null) shot = ctx.addShot(await tab.shot());
      F.push({ check: 'action-repeat', sev, id: 0, sel: xs[0].sel, text: label, stop: shot, rects: xs.map((x) => x.view), msg: `"${label}" shows ${xs.length} times on the first screen at ${ctx.width}px (${where.join(', ')}): ${sev === 'FAIL' ? 'three copies of one action on a screen read as clutter' : 'the nav\'s button and the hero\'s; nothing else on the screen may repeat it'}` });
    }
  }

  // ---------------------------------------------------------------- menu-toggle, at the first width that shows the menu button
  if (!toggleDone && ctx.width < 1024) {
    const t0 = await ctx.safe('menu-toggle', () => tab.eval(call(toggleProbe, 'read')));
    if (t0) {
      toggleDone = true;
      if (!t0.has) F.push(put({ check: 'menu-toggle', sev: 'FAIL', id: 0, sel: t0.sel, text: t0.text, msg: `the menu button ("${t0.text || 'no name'}") has no aria-expanded: a screen reader cannot tell the menu is open or shut` }, t0.doc));
      else {
        await ctx.safe('menu-toggle', () => tab.eval(call(toggleProbe, 'click'))); await ctx.sleep(450);
        const t1 = await ctx.safe('menu-toggle', () => tab.eval(call(toggleProbe, 'read')));
        if (t1 && t1.value === t0.value) F.push(put({ check: 'menu-toggle', sev: 'FAIL', id: 0, sel: t0.sel, text: t0.text, msg: `the menu button keeps aria-expanded="${t0.value}" after a click: its state never changes (system.js flips it on .nav__toggle)` }, t0.doc));
        if (t1 && t1.value !== t0.value) { await ctx.safe('menu-toggle', () => tab.eval(call(toggleProbe, 'click'))); await ctx.sleep(350); }
        await tab.eval('document.activeElement && document.activeElement.blur(); scrollTo(0, 0)').catch(() => {});
      }
    }
  }

  if (!ctx.first) return F;

  // ---------------------------------------------------------------- the page-wide reads
  const P = await ctx.safe('basics', () => tab.eval(call(pageProbe), 60000));
  if (P) {
    for (const x of P.names.slice(0, 6)) F.push(put({ check: 'a11y-name', sev: 'FAIL', id: 0, sel: x.sel, text: '', msg: `a ${x.what} with no accessible name: a screen reader says only "link" or "button"${P.names.length > 6 ? ` (${P.names.length} like it)` : ''}` }, x.doc));
    for (const x of P.alts.slice(0, 6)) F.push(put({ check: 'img-alt', sev: x.sev, id: 0, sel: x.sel, text: x.src, msg: `a picture${x.src ? ' (' + x.src + ')' : ''} ${x.why}` }, x.doc));
    for (const x of P.labels.slice(0, 6)) F.push(put({ check: 'field-label', sev: 'FAIL', id: 0, sel: x.sel, text: '', msg: `a ${x.what} without a label you can see: ${x.why}` }, x.doc));
    for (const x of P.heads.slice(0, 4)) F.push(put({ check: 'heading-order', sev: x.sev, id: 0, sel: x.sel, text: x.text, msg: `"${x.text}" is an h${x.to} after an h${x.from}: a level is skipped${x.sev === 'WARN' ? ' (in the header or footer)' : ''}` }, x.doc));
    for (const x of P.tabidx.slice(0, 4)) F.push(put({ check: 'tabindex', sev: 'FAIL', id: 0, sel: x.sel, text: '', msg: `tabindex="${x.n}" puts this first in the Tab order, ahead of the page's reading order` }, x.doc));
    for (const x of P.rings.slice(0, 4)) F.push(put({ check: 'focus-ring', sev: 'FAIL', id: 0, sel: x.sel, text: '', msg: `"${x.sel}" in ${x.file} removes the focus outline and sets nothing in its place` }));
    // lang
    const L = P.lang, tag = L.lang;
    if (!tag || !/^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$/i.test(tag.trim())) F.push(put({ check: 'lang', sev: 'FAIL', id: 0, sel: 'html', text: tag || '', msg: tag ? `<html lang="${tag}"> is no language tag ("en", "de", "fr-CH")` : '<html> has no lang: a screen reader guesses the language and hyphenation is off' }));
    else if (L.words >= 80) {
      const ranked = Object.entries(L.score).sort((a, b) => b[1] - a[1]), [top, n1] = ranked[0], n2 = ranked[1][1];
      const want = tag.trim().slice(0, 2).toLowerCase(), near = { da: ['no', 'nb', 'nn', 'sv'], sv: ['no', 'nb', 'nn', 'da'], no: ['da', 'sv', 'nb', 'nn'], nb: ['da', 'sv', 'no'], nn: ['da', 'sv', 'no'] };
      if (top !== want && !(near[top] || []).includes(want) && n1 >= Math.max(8, L.words * 0.06) && n1 >= 2 * n2) F.push(put({ check: 'lang', sev: 'WARN', id: 0, sel: 'html', text: tag, msg: `<html lang="${tag}">, but the words read as ${top} (${n1} common ${top} words against ${L.score[want] ?? 0} ${want} ones in ${L.words})` }));
    }
    // page-meta, share-meta
    const M = P.meta, norm = (s) => String(s || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
    if (!M.title) F.push(put({ check: 'page-meta', sev: 'FAIL', id: 0, sel: 'head > title', text: '', msg: 'the page has no <title>: the tab, the bookmark and the search result show its address' }));
    if (!M.desc) F.push(put({ check: 'page-meta', sev: 'WARN', id: 0, sel: 'head', text: M.title || '', msg: 'no <meta name="description">: a search result and a shared link show a scrap of the page instead' }));
    else if (M.title && norm(M.title) === norm(M.desc)) F.push(put({ check: 'page-meta', sev: 'FAIL', id: 0, sel: 'head', text: M.title, msg: `the title and the description say the same words ("${M.title.slice(0, 60)}"): the description is one sentence of its own` }));
    const missing = [['og:title', M.ogTitle], ['og:description', M.ogDesc], ['og:image', M.ogImage], ['twitter:card', M.card], ['an icon', M.icon], ['theme-color', M.theme]].filter(([, v]) => !v).map(([k]) => k);
    if (missing.length) F.push(put({ check: 'share-meta', sev: 'WARN', id: 0, sel: 'head', text: '', msg: `the head lacks ${missing.join(', ')}: a shared link shows no picture or title of its own` }));
    // map-link
    const STREET_END = /(stra(ss|ß)e|str\.?|gasse|weg|allee|platz|ufer|damm|ring|chaussee|steig|markt|gatan|gata|gate|vägen|vej|vegur|stræti|straat|gracht|kade|laan|plein|katu|tie|utca|ulica|street|road|lane|avenue|boulevard|terrace|quay|wharf|row|square|close|drive|crescent)$/i;
    const STREET_WORD = /^(st|rd|ave|blvd|way|place|pl|walk|hill|rue|via|viale|piazza|calle|carrer|rua|avenida|plaza|camino|corso|largo|travessa|chemin|quai|place)\.?$/i;
    const COUNTRY = /^(germany|deutschland|uk|england|scotland|wales|france|spain|españa|italy|italia|portugal|netherlands|nederland|sweden|sverige|norway|norge|denmark|danmark|iceland|ísland|austria|österreich|switzerland|schweiz|suisse|ireland|usa|us|belgium|belgië|finland|suomi|poland|polska|czechia|hungary|greece)$/i;
    const DIRECTIONS = /\b(directions?|route|get here|how to get|find us|anfahrt|wegbeschreibung|route planen|so finden sie uns|vägbeskrivning|vejvisning|itinéraire|cómo llegar|indicazioni|routebeschrijving)\b/i;
    const toldMap = new Set();
    for (const m of P.maps) {
      const toks = m.q.split(/[\s,]+/).filter((t) => t && !COUNTRY.test(t) && !/^\d+$/.test(t));
      const street = toks.some((t) => STREET_END.test(t) || STREET_WORD.test(t));
      if (street) continue;
      const why = !toks.length ? 'searches for nothing' : toks.length === 1 ? `searches the whole of "${m.q}"` : DIRECTIONS.test(m.label) ? `promises directions but its search ("${m.q}") holds no street` : '';
      if (!why) continue;
      // one finding per search: the other links with the same search are counted in it, not told again
      if (toldMap.has(m.q)) continue; toldMap.add(m.q);
      const more = P.maps.filter((x) => x.q === m.q).length - 1;
      F.push(put({ check: 'map-link', sev: 'FAIL', id: 0, sel: m.sel, text: m.label, msg: `"${m.label || 'a map link'}" ${why}: a map of a district or a town shows nobody the door${more ? ` (and ${more} more link${more > 1 ? 's' : ''} with the same search)` : ''}` }, m.shown ? m.doc : null));
      if (toldMap.size >= 3) break;
    }
    // open-now, assumed
    for (const o of P.openNow.slice(0, 2)) {
      if (o.assumed) F.push(put({ check: 'open-now', sev: 'FAIL', id: 0, sel: o.sel, text: o.text, msg: `"${o.text}" is read from hours marked data-assumed: a visitor may walk to a shut door` }, o.doc));
      else if (!P.anyAssumed && P.hours) F.push(put({ check: 'open-now', sev: 'WARN', id: 0, sel: o.sel, text: o.text, msg: `"${o.text}" is read from the hours on the page: they must be the brief's; hours you assumed carry data-assumed and drop this line` }, o.doc));
    }
    if (P.assumed.length) F.push(put({ check: 'assumed', sev: 'WARN', id: 0, sel: P.assumed[0].sel, text: P.assumed[0].text, msg: `${P.assumed.length} fact${P.assumed.length > 1 ? 's' : ''} marked as assumed, for the report: ${P.assumed.slice(0, 10).map((a) => '"' + a.text + '"').join(', ')}${P.assumed.length > 10 ? ' and more' : ''}` }, P.assumed[0].doc));
    // run-on
    for (const x of P.runOn.slice(0, 4)) F.push(put({ check: 'run-on', sev: 'FAIL', id: 0, sel: x.sel, text: x.text, msg: `"${x.at}": the heading runs its first sentence into the grey second one with no stop` }, x.doc));
    // forms
    for (const f of P.forms.slice(0, 4)) {
      if (f.paste.length) F.push(put({ check: 'form-fields', sev: 'FAIL', id: 0, sel: f.paste[0], text: '', msg: `paste is blocked in ${f.paste.length} field${f.paste.length > 1 ? 's' : ''}: people paste addresses and codes` }, f.doc));
      for (const x of f.fields.slice(0, 3)) F.push(put({ check: 'form-fields', sev: 'WARN', id: 0, sel: x.sel, text: '', msg: `the ${x.kind} field lacks ${x.miss.join(' and ')}: the phone shows the wrong keyboard and nothing fills it in` }, f.doc));
      if (f.disabled) F.push(put({ check: 'form-fields', sev: 'WARN', id: 0, sel: f.sel, text: '', msg: 'the submit button is disabled before anything is typed: it says nothing about what is missing' }, f.doc));
      if (!f.status) F.push(put({ check: 'form-fields', sev: 'WARN', id: 0, sel: f.sel, text: '', msg: 'the form has no status line (role="status"): sending, sent and errors are never read out' }, f.doc));
      const sends = /^https?:\/\//.test(f.endpoint) || f.endpoint.startsWith('/') || (/^(https?:)?\/\//.test(f.action) || (f.action && !/^(#|mailto:|javascript:)/i.test(f.action)));
      const mail = /^mailto:/i.test(f.action);
      if ((f.thanks || f.thanksAttr) && !sends && !mail) F.push(put({ check: 'form-send', sev: 'FAIL', id: 0, sel: f.sel, text: f.thanks || '', msg: `the form holds a confirmation ("${f.thanks || 'data-sent'}") but nothing to send it to: a visitor is told it went when it did not` }, f.doc));
      else if (mail && /\.example\b/i.test(f.action) && !sends) F.push(put({ check: 'form-send', sev: 'WARN', id: 0, sel: f.sel, text: f.action.slice(0, 50), msg: `the form opens a mail to ${f.action.replace(/^mailto:/i, '').split('?')[0]}: a stand-in until the client gives its form address; list it in the report` }, f.doc));
    }
  }

  // ---------------------------------------------------------------- the Tab walk: the first screen and the main action
  const R = await ctx.safe('focus-visible', () => tab.eval(call(restProbe), 20000));
  if (R) {
    const key = async () => { await tab.send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 }); await tab.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 }); };
    const seen = new Set(); let firstStop = null, mainAt = -1, n = 0, bad = 0, hid = 0;
    for (let i = 0; i < 40; i++) {
      await ctx.safe('focus-visible', key); await ctx.sleep(60);
      let f = await ctx.safe('focus-visible', () => tab.eval(call(focusProbe, false)));
      if (!f || f.none) { if (i > 2) break; continue; }
      if (seen.has(f.sel)) break; seen.add(f.sel); n++;
      if (!firstStop) firstStop = f;
      if (f.main) mainAt = i;
      // a focus that shows nothing (or too little) at once: read again 350 ms on (a ring that fades in)
      let late = null;
      if (!f.invisible && (!f.changed || (!f.unmeasured && f.best < 3))) { await ctx.sleep(350); late = await ctx.safe('focus-visible', () => tab.eval(call(focusProbe, true))); }
      const okLate = late && late.changed && (late.unmeasured || late.best >= 3);
      const sev = f.invisible ? 'FAIL' : (f.changed && (f.unmeasured || f.best >= 3)) ? null : okLate ? 'WARN' : 'FAIL';
      if (sev && bad < 4) {
        bad++;
        const shot = ctx.addShot(await tab.shot());
        const what = f.invisible ? 'the focus lands on something you cannot see' : okLate ? 'its focus ring fades in instead of showing at once' : !f.changed ? 'it shows no change when focused' : `its focus change is faint: ${f.best}:1 against the ground, 3:1 needed`;
        F.push({ check: 'focus-visible', sev, id: 0, sel: f.sel, text: f.text, stop: shot, rects: [f.view], msg: `Tab stop ${n}, ${f.tag} "${f.text || f.href}": ${what}` });
      }
      if (!f.inHeader && f.inView && f.covered > 0 && hid < 3) {
        hid++;
        const shot = ctx.addShot(await tab.shot());
        F.push({ check: 'focus-hidden', sev: f.covered >= 0.99 ? 'FAIL' : 'WARN', id: 0, sel: f.sel, text: f.text, stop: shot, rects: [f.view], msg: `Tab stop ${n}, "${f.text || f.href}" is ${f.covered >= 0.99 ? 'wholly' : 'partly'} under ${f.coverBy}: a keyboard user cannot see where they are` });
      }
      if (mainAt >= 0 && i >= mainAt + 2 && f.doc.top > R.vh) break;
    }
    if (n && !(firstStop && firstStop.skip)) F.push(put({ check: 'skip-link', sev: 'WARN', id: 0, sel: firstStop ? firstStop.sel : 'header', text: firstStop ? firstStop.text : '', msg: `the first Tab stop is ${firstStop ? `"${firstStop.text || firstStop.sel}"` : 'nothing'}, not a skip link: a keyboard user tabs through the whole nav on every visit` }));
    await tab.eval('document.querySelector("[data-bx-start]")?.remove(); document.activeElement && document.activeElement.blur(); delete window.__bx; scrollTo(0, 0)').catch(() => {});
    await ctx.sleep(200);
  }
  return F;
}
  return { id, phase, checks, fixes, summary, flags, quick, run };
})();

// the checks kept as blocks of their own: each runs on the walked tab at every width it names (phase 'width') or opens
// its own tab (phase 'pass'); --no-<id> skips one
const MODULES = [visualMod, addressMod, rhythmMod, motionMod, tilesMod, areaMod, basicsMod];

const OUT = opt('out', null);
// --root: a built site's folder, served instead of the page's own so its root-relative links (/style.css) resolve
const ROOT = opt('root', null);
if (ROOT !== null && (ROOT === undefined || !String(ROOT) || String(ROOT).startsWith('--'))) { console.error('--root needs a folder'); process.exit(2); }
// widths as 1440,390 or with a height, 1440x800
const WIDTHS = opt('widths', '1440,1024,820,768,390').split(',').map((v) => { const [w, h] = v.split('x').map(Number); return { w, h: h || null }; }).filter((v) => v.w >= 280);
const PROBE = opt('probe', null); // debugging: an expression evaluated in the page after the first scroll pass
// the Chrome profile: --profile, else $TASTE_SKILL_TMP/chrome/consistency, else a folder under the system temp dir
// a profile stays in the OS temp folder or the project: a relative --profile that leads out of this folder (or the folder
// itself) goes to .taste-skill/chrome-<name>
const inProject = (p, name) => {
  const abs = resolve(p), rel = relative(process.cwd(), abs);
  const out = !isAbsolute(p) && (rel === '..' || rel.startsWith('..' + sep) || isAbsolute(rel));
  if (rel !== '' && !out) return abs;
  const to = join(process.cwd(), '.taste-skill', 'chrome-' + name);
  console.error(`${name}: --profile ${p} ${out ? 'leads outside the project folder' : 'is the project folder itself'}; using ${to} (a profile goes in the OS temp folder or the project's .taste-skill folder)`);
  return to;
};
const PROFILE = inProject(opt('profile', process.env.TASTE_SKILL_TMP ? join(process.env.TASTE_SKILL_TMP, 'chrome', 'consistency') : join(tmpdir(), 'taste-skill-consistency-chrome')), 'consistency');
const PORT = Number(opt('port', '5200'));
const asJson = has('json');
const quick = has('quick');
const keepStops = has('stops');
const noSweep = has('no-sweep');
// the narrow pass: the page at 320 wide for collide, tap-size, the fold and what runs past the screen's edge (--narrow <w>;
// --no-narrow skips it); on by default whenever a width of the run is a phone
const NARROW = has('no-narrow') ? 0 : Number(opt('narrow', WIDTHS.some((w) => w.w < 700) ? '320' : '0')) || 0;
const noGlFail = has('no-gl-fallback');
const noSlow = has('no-slow'), noReduced = has('no-reduced');
const noHidden = has('no-hidden');
// each block's own flags, and --no-<id> to skip it (read here, before the page argument)
const MOD_FLAGS = new Map(MODULES.map((M) => [M.id, Object.fromEntries([['skip', has('no-' + M.id)], ...(M.flags || []).map((f) => [f.name, f.kind === 'bool' ? has(f.name) : opt(f.name, f.default ?? '')])])]));
const modOff = (M) => MOD_FLAGS.get(M.id).skip || (quick && M.quick === false);
// the copy checks' terms (from a study of fifteen sites): what is sold, for whom, where, the product names, the main action
const CATEGORY = opt('category', ''), AUDIENCE = opt('audience', ''), PLACE = opt('place', ''), PRODUCTS = opt('products', ''), PRIMARY = opt('primary', '');
const KNOWN = has('known-brand');
// the page's type (SKILL.md step 1): software, product, place or service; without --type, read from --category or the title
// (--page is its documented name, CK-03; --type is kept)
const PAGE_FLAG = opt('page', ''), TYPE_ONLY = opt('type', ''), TYPE_FLAG = PAGE_FLAG || TYPE_ONLY;
const target = argv[0];
if (!target) {
  console.error('usage: node consistency.mjs <url or file> [--widths 1440,1024,820,768,390] [--profile dir in the OS temp folder or .taste-skill] [--category ..] [--audience ..] [--place ..] [--products ..] [--primary ..] [--known-brand] [--page tech|gaming|software|product|place|service] [--tech-subject] [--address-allow "a|b"] [--rhythm-widths 1440,768,390] [--tiles-tol 24] [--out dir] [--root dir] [--port 5200] [--json] [--quick] [--stops] [--no-sweep] [--no-slow] [--no-reduced] [--no-hidden] [--no-gl-fallback] [--no-visuals] [--no-address] [--no-rhythm] [--no-rhythm-expand] [--no-motion-hooks] [--no-tiles]');
  process.exit(2);
}
// a tablet is held upright: 820 (an iPad Air) is 1180 tall, 834 is 1194, 768 is 1024 (the judge's tablet: a full walk, not only the sweep's first screen)
const HEIGHTS = { 1440: 900, 320: 640, 1366: 768, 1280: 800, 1152: 864, 1024: 768, 896: 800, 834: 1194, 820: 1180, 810: 1080, 800: 1280, 768: 1024, 430: 932, 414: 896, 390: 844, 375: 812, 360: 780 };
const SWEEP = [1280, 1152, 1024, 896, 768];
// busy-ground on a picture: the mean |dL*| between neighbouring pixels under the words (detail), and the spread of its
// luminance from the 5th to the 95th percentile (a shadow bar or a bright patch behind part of a line)
const BUSY_EDGE = Number(process.env.CC_BUSY_EDGE || 1.4), BUSY_RNG = Number(process.env.CC_BUSY_RNG || 0.25);

// ---------------------------------------------------------------- a local file is served over http (port 5200-5299)
const MIME = { '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.ico': 'image/x-icon', '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf', '.mp4': 'video/mp4', '.webm': 'video/webm', '.txt': 'text/plain; charset=utf-8', '.glsl': 'text/plain; charset=utf-8', '.frag': 'text/plain; charset=utf-8', '.vert': 'text/plain; charset=utf-8' };
function listenFree(srv, from, to) {
  return new Promise((res, rej) => {
    let p = from;
    const next = () => {
      if (p > to) return rej(new Error(`no free port in ${from}-${to}`));
      const onErr = () => { srv.off('listening', onOk); p++; next(); };
      const onOk = () => { srv.off('error', onErr); res(p); };
      srv.once('error', onErr); srv.once('listening', onOk);
      srv.listen(p, '127.0.0.1');
    };
    next();
  });
}
let url = target, server = null, outDir, serveRoot = null;
// the crops and report.json go to --out, else beside the page (a file) or to a temp folder (a URL): never into the
// current directory
const slug = (u) => String(u).replace(/^https?:\/\//i, '').replace(/[^\w.-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80) || 'page';
if (/^https?:\/\//i.test(target)) outDir = resolve(OUT || join(tmpdir(), 'taste-skill-consistency', slug(target)));
else {
  let file = resolve(/^file:/i.test(target) ? fileURLToPath(target) : target); // (file:///home/x keeps its slash)
  if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
  if (!existsSync(file)) { console.error('No such file: ' + file); process.exit(2); }
  // serve from high enough that the page's ../ references resolve
  const ups = Math.max(0, ...[...readFileSync(file, 'utf8').matchAll(/(?:(?:src|href)\s*=\s*|\bfrom\s*|\bimport\s*\(?\s*|url\(\s*)["']?((?:\.\.\/)+)/g)].map((m) => m[1].length / 3));
  let root = dirname(file); for (let i = 0; i < ups; i++) root = dirname(root);
  if (ROOT) { root = resolve(ROOT); const rel = relative(root, file); if (rel.split(sep)[0] === '..' || isAbsolute(rel)) { console.error(`The page is not inside --root ${root}: ${file}`); process.exit(2); } }
  serveRoot = root;
  server = createServer((req, res) => {
    try {
      let f = resolve(join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname)));
      if (f !== root && !f.startsWith(root + sep)) { res.writeHead(403); return res.end(); }
      if (statSync(f).isDirectory()) f = join(f, 'index.html');
      res.writeHead(200, { 'content-type': MIME[extname(f).toLowerCase()] || 'application/octet-stream', 'content-length': statSync(f).size, 'cache-control': 'no-store' });
      createReadStream(f).pipe(res);
    } catch { res.writeHead(404); res.end('not found'); }
  });
  // the default range is 5200-5299; a --port outside it gets that port and the next 9
  const port = await listenFree(server, PORT, PORT >= 5200 && PORT <= 5299 ? 5299 : PORT + 9);
  url = `http://127.0.0.1:${port}/${relative(root, file).split(sep).map(encodeURIComponent).join('/')}`;
  // index.html keeps .taste-skill/consistency; about.html gets .taste-skill/consistency-about, so it never wipes index's crops
  outDir = resolve(OUT || join(dirname(file), '.taste-skill', basename(file) === 'index.html' ? 'consistency' : 'consistency-' + slug(basename(file, extname(file)))));
}
mkdirSync(outDir, { recursive: true });
for (const f of readdirSync(outDir)) if (/^(sweep-)?\d{3,4}-.+\.jpg$/.test(f)) unlinkSync(join(outDir, f));

// ---------------------------------------------------------------- our own Chrome: own profile, stopped by its own PID
function findChrome() {
  const env = process.env.CHROME_PATH;
  if (env && existsSync(env)) return env;
  const local = process.env.LOCALAPPDATA || '', pf = process.env.PROGRAMFILES || 'C:\\Program Files', pf86 = process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)';
  const home = process.env.HOME || process.env.USERPROFILE || '';
  const list = [
    join(pf, 'Google/Chrome/Application/chrome.exe'), join(pf86, 'Google/Chrome/Application/chrome.exe'), join(local, 'Google/Chrome/Application/chrome.exe'),
    join(pf86, 'Microsoft/Edge/Application/msedge.exe'), join(pf, 'Microsoft/Edge/Application/msedge.exe'),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
    join(home, 'Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
    '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium',
  ];
  return list.find((c) => c && existsSync(c)) || null;
}
async function launch() {
  if (typeof WebSocket === 'undefined') throw new Error('Node 22+ is required (no built-in WebSocket in ' + process.version + ')');
  const exe = findChrome();
  if (!exe) throw new Error('No Chrome, Edge or Chromium found; set CHROME_PATH.');
  const dir = join(PROFILE, `run-${process.pid}-${Date.now().toString(36)}`);
  mkdirSync(dir, { recursive: true });
  const proc = spawn(exe, [
    '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--no-default-browser-check',
    '--mute-audio', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    '--disable-backgrounding-occluded-windows', '--disable-features=Translate,MediaRouter', '--force-color-profile=srgb',
    '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disk-cache-size=16777216',
    '--window-size=1440,900', 'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'] });
  const pid = proc.pid;
  let stopped = false;
  const stop = () => {
    if (stopped) return; stopped = true;
    if (pid && proc.exitCode === null) {
      if (process.platform === 'win32') spawnSync('taskkill', ['/pid', String(pid), '/T', '/F'], { stdio: 'ignore' });
      else { try { process.kill(pid, 'SIGKILL'); } catch {} }
    }
    try { rmSync(dir, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch {}
  };
  // the normal end: let Chrome exit after Browser.close (killed by its PID if it does not), then remove its profile
  // folder, trying for up to 10s while its helper processes let go of their files
  const close = async () => {
    if (stopped) return;
    if (pid && proc.exitCode === null) await Promise.race([new Promise((r) => proc.once('exit', r)), sleep(5000)]);
    if (pid && proc.exitCode === null) {
      if (process.platform === 'win32') spawnSync('taskkill', ['/pid', String(pid), '/T', '/F'], { stdio: 'ignore' });
      else { try { process.kill(pid, 'SIGKILL'); } catch {} }
    }
    stopped = true;
    for (let i = 0; i < 40 && existsSync(dir); i++) { try { rmSync(dir, { recursive: true, force: true }); } catch {} if (existsSync(dir)) await sleep(250); }
  };
  process.once('exit', stop);
  for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.once(s, () => { stop(); process.exit(130); });
  const ws = await new Promise((res, rej) => {
    let buf = '';
    // a busy machine (several builders, WebGL on the CPU) can take long to start Chrome: wait 60s
    const t = setTimeout(() => rej(new Error('Chrome did not start within 60s')), 60000);
    proc.stderr.on('data', (d) => { buf += d; const m = buf.match(/DevTools listening on (ws:\/\/\S+)/); if (m) { clearTimeout(t); res(m[1]); } });
    proc.once('exit', (c) => { clearTimeout(t); rej(new Error('Chrome exited early (' + c + ')')); });
  }).catch((e) => { stop(); throw e; });
  return { ws, pid, stop, close };
}

class CDP {
  static async connect(wsUrl) {
    const c = new CDP(); c.n = 1; c.pending = new Map(); c.listeners = new Map();
    c.ws = new WebSocket(wsUrl);
    await new Promise((res, rej) => { c.ws.onopen = res; c.ws.onerror = () => rej(new Error('CDP socket failed')); });
    c.ws.onclose = () => { c.closed = true; for (const p of c.pending.values()) { clearTimeout(p.t); p.rej(new Error('CDP socket closed')); } c.pending.clear(); };
    c.ws.onmessage = (ev) => {
      const msg = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
      if (msg.id && c.pending.has(msg.id)) {
        const p = c.pending.get(msg.id); c.pending.delete(msg.id); clearTimeout(p.t);
        if (msg.error) p.rej(new Error(msg.error.message)); else p.res(msg.result);
      } else if (msg.method) {
        const fns = c.listeners.get((msg.sessionId || '') + '|' + msg.method);
        if (fns) for (const fn of [...fns]) fn(msg.params);
      }
    };
    return c;
  }
  send(method, params = {}, sessionId, ms = 30000) {
    if (this.closed) return Promise.reject(new Error('CDP socket closed'));
    const id = this.n++;
    return new Promise((res, rej) => {
      const t = setTimeout(() => { this.pending.delete(id); rej(new Error('CDP timeout: ' + method)); }, ms);
      this.pending.set(id, { res, rej, t });
      this.ws.send(JSON.stringify(sessionId ? { id, method, params, sessionId } : { id, method, params }));
    });
  }
  on(sid, method, fn) { const k = (sid || '') + '|' + method; if (!this.listeners.has(k)) this.listeners.set(k, new Set()); this.listeners.get(k).add(fn); return () => this.listeners.get(k).delete(fn); }
}
// ---------------------------------------------------------------- the WebGL guard (in every page before its scripts)
// Counts the page's live WebGL contexts (not lost; on the page, or never put on it) and keeps them at GL_CAP: a new
// one past the cap first frees the oldest whose canvas is far off screen (WEBGL_lose_context, as the browser's own limit
// would), else it is refused (getContext returns null and the effect shows its fallback). The page's own peak, what it
// asked for, is what the webgl check reports.
const GL_CAP = 4;
const GL_GUARD = `(() => {
  if (window.__ccgl) return;
  const CAP = ${GL_CAP};
  const S = window.__ccgl = { cap: CAP, list: [], peak: 0, peakAt: [], asked: 0, refused: 0, evicted: 0, prodAsked: 0, prodRefused: 0 };
  // a context asked for by a product's own render (a [data-product] frame, its canvas often off the page by the time the
  // checker looks: freed after a still) is the picture of the product, never an effect: known by its host at the time of
  // the ask, or by the render kit's own files in the call stack
  const isProd = (c) => {
    try { if (c && c.closest && c.closest('[data-product]')) return true; } catch (e) {}
    try { return /\\/objects\\/product-render\\//.test(String(new Error().stack || '')); } catch (e) { return false; }
  };
  // a render kit may ask for a context before it puts the canvas in its frame: a canvas off the page at the ask is judged
  // again once the asking code has run, and counts as the product's own when it then sits in a [data-product] frame
  const late = (c, rec, refused) => {
    try { if (!c || c.isConnected || !c.closest) return; } catch (e) { return; }
    queueMicrotask(() => { try { if (c.closest('[data-product]')) { if (rec) rec.prod = true; S.prodAsked++; if (refused) S.prodRefused++; } } catch (e) {} });
  };
  const isGL =(t) => /^(webgl2?|experimental-webgl)$/i.test(String(t));
  const name = (c) => {
    try {
      const h = c.closest && (c.closest('[data-fx]') || c.closest('[data-fx-mounted]'));
      if (h) return '[data-fx="' + (h.getAttribute('data-fx') || '') + '"]';
      const p = c.parentElement || c;
      return (p.tagName || 'canvas').toLowerCase() + (p.id ? '#' + p.id : (typeof p.className === 'string' && p.className.trim() ? '.' + p.className.trim().split(/\\s+/)[0] : ''));
    } catch (e) { return 'canvas'; }
  };
  const live = () => {
    const out = [];
    for (const x of S.list) {
      const c = x.c.deref(), g = x.g.deref();
      if (!c || !g) continue;
      try { if (g.isContextLost()) continue; } catch (e) { continue; }
      if (c.isConnected) x.ever = true; else if (x.ever) continue; // taken off the page: the page has let it go
      out.push(Object.assign(x, { el: c }));
    }
    S.list = S.list.filter((x) => x.c.deref() && x.g.deref());
    return out;
  };
  const far = (x) => {
    const c = x.el; if (!c.isConnected || !c.getBoundingClientRect) return false;
    const r = c.getBoundingClientRect(), vh = innerHeight;
    return (r.width < 1 && r.height < 1) || r.bottom < -0.6 * vh || r.top > 1.6 * vh;
  };
  S.now = () => live().map((x) => { const c = x.el, r = c.getBoundingClientRect ? c.getBoundingClientRect() : { left: 0, top: 0, width: 0, height: 0 }; return { name: name(c), px: (c.width || 0) * (c.height || 0), rect: { left: Math.round(r.left), top: Math.round(r.top), width: Math.round(r.width), height: Math.round(r.height) }, on: !!c.isConnected }; });
  const wrap = (proto) => {
    if (!proto || !proto.getContext) return;
    const orig = proto.getContext;
    proto.getContext = function (type) {
      if (!isGL(type) || S.list.some((x) => x.c.deref() === this)) return orig.apply(this, arguments);
      const L = live(); S.asked++;
      const prod = isProd(this); if (prod) S.prodAsked++;
      if (L.length + 1 > S.peak) { S.peak = L.length + 1; S.peakAt = [...L.map((x) => name(x.el)), name(this)]; }
      if (L.length >= CAP) {
        const v = L.filter(far).sort((a, b) => a.born - b.born)[0];
        if (!v) { S.refused++; if (prod) S.prodRefused++; else late(this, null, true); try { S.refusedEls.add(this); } catch (e) {} return null; }
        try { const e = v.g.deref().getExtension('WEBGL_lose_context'); if (e) e.loseContext(); } catch (e) {}
        S.evicted++;
      }
      const g = orig.apply(this, arguments);
      const rec = g ? { c: new WeakRef(this), g: new WeakRef(g), born: performance.now(), ever: !!this.isConnected, prod } : null;
      if (rec) S.list.push(rec);
      if (!prod) late(this, rec, !g);
      return g;
    };
  };
  wrap(window.HTMLCanvasElement && HTMLCanvasElement.prototype);
  wrap(window.OffscreenCanvas && OffscreenCanvas.prototype);
  // every shader source the page compiles (for the reserved-word lint) and every compile or link that fails; with
  // window.__ccglFail set (the gl-fallback pass) every shader is replaced by one that cannot compile, as a GPU that
  // rejects it would leave it, to see what the page shows then
  S.shaders = []; S.fails = []; S.refusedEls = new WeakSet();
  const hook = (P) => {
    if (!P || P.__cchook) return; P.__cchook = true;
    const ss = P.shaderSource, cs = P.compileShader, lp = P.linkProgram;
    P.shaderSource = function (sh, src) {
      try { const s = String(src); if (S.shaders.length < 80 && !S.shaders.some((x) => x.src === s)) S.shaders.push({ src: s.slice(0, 60000), host: name(this.canvas || {}) }); } catch (e) {}
      if (window.__ccglFail) return ss.call(this, sh, 'checker: a shader this GPU rejects;');
      return ss.apply(this, arguments);
    };
    P.compileShader = function (sh) {
      const r = cs.apply(this, arguments);
      try { if (S.fails.length < 30 && !this.getShaderParameter(sh, this.COMPILE_STATUS)) S.fails.push({ kind: 'compile', log: String(this.getShaderInfoLog(sh) || '').slice(0, 240), host: name(this.canvas || {}) }); } catch (e) {}
      return r;
    };
    P.linkProgram = function (p) {
      const r = lp.apply(this, arguments);
      try { if (S.fails.length < 30 && !this.getProgramParameter(p, this.LINK_STATUS)) S.fails.push({ kind: 'link', log: String(this.getProgramInfoLog(p) || '').slice(0, 240), host: name(this.canvas || {}) }); } catch (e) {}
      return r;
    };
  };
  hook(window.WebGLRenderingContext && WebGLRenderingContext.prototype);
  hook(window.WebGL2RenderingContext && WebGL2RenderingContext.prototype);
})();`;

// what starts to animate the moment an IntersectionObserver sees it come on screen (a halo that breathes twice, a picture
// whose lines draw in, a card that fades up): finite CSS animations and transitions begun in or under the observed box
// right after its callback. Read by the scroll-reveal check (scroll motion the style snapshots cannot see)
const IO_HOOK = `(() => {
  if (window.__ccio || !window.IntersectionObserver) return;
  const S = window.__ccio = { list: [] };
  const O = window.IntersectionObserver;
  const W = function (cb, opts) {
    const wrapped = function (entries) {
      const r = cb.apply(this, arguments);
      try {
        const hits = entries.filter((e) => e.isIntersecting).map((e) => e.target);
        if (hits.length && scrollY > 0) setTimeout(() => {
          try {
            for (const a of document.getAnimations()) {
              const t = a.effect && a.effect.target; if (!(t instanceof Element)) continue;
              const host = hits.find((h) => h === t || h.contains(t)); if (!host) continue;
              const tm = a.effect.getComputedTiming(); if (tm.iterations === Infinity || !(tm.duration > 0)) continue;
              if ((a.currentTime || 0) > 500) continue;
              S.list.push({ host, target: t, name: a.animationName || a.transitionProperty || 'an animation', dur: tm.duration, it: tm.iterations, y: scrollY });
            }
          } catch (e) {}
        }, 90);
      } catch (e) {}
      return r;
    };
    return new O(wrapped, opts);
  };
  W.prototype = O.prototype;
  window.IntersectionObserver = W;
})();`;

class Tab {
  static async open(cdp, { width, height, mobile = false, net = false }) {
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank', newWindow: true });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    const t = new Tab(); t.cdp = cdp; t.targetId = targetId; t.sid = sessionId; t.vw = width; t.vh = height;
    cdp.on(sessionId, 'Page.javascriptDialogOpening', () => t.send('Page.handleJavaScriptDialog', { accept: false }).catch(() => {}));
    await t.send('Page.enable'); await t.send('Runtime.enable');
    await t.send('Page.addScriptToEvaluateOnNewDocument', { source: GL_GUARD }).catch(() => {});
    await t.send('Page.addScriptToEvaluateOnNewDocument', { source: IO_HOOK }).catch(() => {});
    // what the page asked for and did not get (a stylesheet, script, image, video or font)
    t.failed = [];
    if (net) {
      const reqs = new Map();
      cdp.on(sessionId, 'Network.requestWillBeSent', (p) => reqs.set(p.requestId, { url: p.request.url, type: p.type }));
      cdp.on(sessionId, 'Network.responseReceived', (p) => { if (p.response.status >= 400) t.failed.push({ url: p.response.url, type: p.type || reqs.get(p.requestId)?.type, why: String(p.response.status) }); });
      cdp.on(sessionId, 'Network.loadingFailed', (p) => {
        if (p.canceled || /ERR_ABORTED|ERR_BLOCKED_BY_CLIENT/.test(p.errorText || '')) return;
        const q = reqs.get(p.requestId); if (q) t.failed.push({ url: q.url, type: p.type || q.type, why: (p.errorText || 'failed').replace(/^net::/, '') });
      });
      await t.send('Network.enable').catch(() => {});
    }
    await t.send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
    await t.send('Emulation.setTouchEmulationEnabled', { enabled: mobile });
    await t.send('Emulation.setFocusEmulationEnabled', { enabled: true }).catch(() => {});
    return t;
  }
  send(m, p = {}, ms) { return this.cdp.send(m, p, this.sid, ms); }
  async goto(u, ms = 30000) {
    let off; const loaded = new Promise((r) => { off = this.cdp.on(this.sid, 'Page.loadEventFired', () => r()); });
    const nav = await this.send('Page.navigate', { url: u }, ms).catch((e) => ({ errorText: e.message }));
    if (nav.errorText && !/ERR_ABORTED/.test(nav.errorText)) { off(); throw new Error('navigate: ' + nav.errorText); }
    await Promise.race([loaded, sleep(ms)]); off();
  }
  async eval(expr, ms = 60000) {
    const r = await this.send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }, ms);
    if (r.exceptionDetails) throw new Error('page: ' + String(r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 500));
    return r.result?.value;
  }
  async shot(q = 85) { const { data } = await this.send('Page.captureScreenshot', { format: 'jpeg', quality: q }, 45000); return data; }
  async close() { try { await this.cdp.send('Target.closeTarget', { targetId: this.targetId }, undefined, 5000); } catch {} }
}

// ---------------------------------------------------------------- the in-page probe (serialised into the page)
function lib() {
  if (window.__cc) return true;
  const MEDIA = new Set(['IMG', 'VIDEO', 'CANVAS', 'IFRAME', 'OBJECT', 'EMBED']);
  const SKIP = new Set(['SCRIPT', 'STYLE', 'LINK', 'META', 'NOSCRIPT', 'TEMPLATE', 'BR', 'WBR', 'SOURCE', 'TRACK', 'HEAD', 'TITLE', 'PARAM', 'AREA', 'MAP', 'DATALIST', 'OPTION', 'OPTGROUP']);
  const INTER = 'a[href], button, [role="button"], input[type="submit"], input[type="button"], input[type="reset"], summary';
  const LOOK_TAGS = new Set(['SPAN', 'DIV', 'P', 'B', 'STRONG', 'EM', 'SMALL', 'LABEL', 'I', 'MARK']);
  let nextId = 1; const ids = new WeakMap(); const els = new Map();
  const idOf = (el) => { let i = ids.get(el); if (!i) { i = nextId++; ids.set(el, i); els.set(i, el); } return i; };
  const seen = { tilt: new WeakSet(), spill: new WeakSet(), cut: new WeakSet(), grid: new WeakSet(), stagger: new WeakSet(), contrast: new WeakSet(), rows: new WeakSet() };
  const moving = new WeakSet(); // elements found changing with the scroll (and everything inside them)
  let edgeless = new WeakSet(); // boxes already reported for text outside their visible part
  let spilled = []; // boxes reported as running off their panel (text left floating past them is told with them)
  const linkedDone = new WeakSet();
  const loopers = new Set(); // ids still changing 3s after the scroll stopped: they move by themselves
  let held = [], heldInfo = []; // sections held on screen while the page scrolls (sticky stages, pin-spacers)
  let pre = null; const V = new Map(), K = new Map(); // the page before any scroll; what animated in when scrolled to
  const snaps = {};
  let csC, eoC, sfC, qkC, fxC, tlC, secEls = null;
  const fresh = () => { csC = new Map(); eoC = new Map(); sfC = new Map(); qkC = new Map(); fxC = new Map(); tlC = new Map(); };
  fresh();
  const CS = (el) => { let c = csC.get(el); if (!c) { c = getComputedStyle(el); csC.set(el, c); } return c; };
  const isSvgPart = (el) => el instanceof SVGElement && el.tagName.toLowerCase() !== 'svg';
  const R = (r) => ({ left: Math.round(r.left), top: Math.round(r.top), width: Math.round(r.width), height: Math.round(r.height) });
  // the part of a box on the screen
  const onScreen = (r, vw, vh) => { const l = Math.max(0, r.left), t = Math.max(0, r.top); return { left: l, top: t, width: Math.max(0, Math.min(vw, r.right ?? r.left + r.width) - l), height: Math.max(0, Math.min(vh, r.bottom ?? r.top + r.height) - t) }; };
  const vwNow = () => document.documentElement.clientWidth || innerWidth;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));

  // colours, read through a 1px canvas so any CSS colour syntax works
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const colC = new Map();
  function rgba(s) {
    if (!s || s === 'transparent' || s === 'none') return { r: 0, g: 0, b: 0, a: 0 };
    let c = colC.get(s); if (c) return c;
    const m = s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+)(%?))?\s*\)$/);
    if (m) c = { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? 1 : (m[5] ? +m[4] / 100 : +m[4]) };
    else { cx.clearRect(0, 0, 1, 1); cx.fillStyle = 'rgba(0,0,0,0)'; cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; c = { r: d[0], g: d[1], b: d[2], a: d[3] / 255 }; }
    colC.set(s, c); return c;
  }
  const cdist = (a, b) => Math.max(Math.abs(a.r - b.r), Math.abs(a.g - b.g), Math.abs(a.b - b.b));
  const hex = (c) => '#' + [c.r, c.g, c.b].map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');

  function sel(el) {
    if (!el || el.nodeType !== 1) return '';
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.body && e !== document.documentElement && parts.length < 4; e = e.parentElement) {
      const tag = e.tagName.toLowerCase();
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift(tag + '#' + e.id); break; }
      const cls = [...e.classList].filter((c) => /^[A-Za-z_][\w-]*$/.test(c) && !/^(is|js|has)-/.test(c)).slice(0, 2);
      let s = tag + cls.map((c) => '.' + c).join('');
      const p = e.parentElement;
      if (p) {
        const same = [...p.children].filter((x) => x.tagName === e.tagName);
        if (same.length > 1 && (!cls.length || same.filter((x) => cls.every((c) => x.classList.contains(c))).length > 1)) s += `:nth-of-type(${same.indexOf(e) + 1})`;
      }
      parts.unshift(s);
    }
    return parts.join(' > ');
  }
  const label = (el) => {
    if (!el) return '';
    if (el.tagName === 'IMG') return 'img: ' + (el.getAttribute('alt') || (el.currentSrc || '').split('/').pop() || '').slice(0, 44);
    return String(el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 48);
  };

  function effOpacity(el) {
    if (!el || el === document.documentElement) return 1;
    let v = eoC.get(el); if (v !== undefined) return v;
    v = parseFloat(CS(el).opacity); if (isNaN(v)) v = 1;
    v *= effOpacity(el.parentElement);
    eoC.set(el, v); return v;
  }
  function shown(el, r) {
    const c = CS(el);
    if (c.visibility === 'hidden' || c.visibility === 'collapse') return false;
    if (effOpacity(el) < 0.05) return false;
    r = r || el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    // inside a closed <details>, or a content-visibility: hidden box, it keeps a box but is not drawn
    if (el.checkVisibility && !el.checkVisibility()) return false;
    if (srOnly(el)) return false;
    return true;
  }
  // text for screen readers only (a 1px box clipped to nothing: .sr-only, .visually-hidden) is never drawn
  const srC = new WeakMap();
  function srOnly(el) {
    if (!el || el === document.body || el === document.documentElement) return false;
    let v = srC.get(el); if (v !== undefined) return v;
    const c = CS(el);
    v = /absolute|fixed/.test(c.position) && (/^rect\(0(px)?,?\s*0(px)?,?\s*0(px)?,?\s*0(px)?\)$/.test(c.clip) || /inset\(50%\)/.test(c.clipPath) || ((parseFloat(c.width) || 0) <= 1 && (parseFloat(c.height) || 0) <= 1 && c.overflow === 'hidden'));
    if (!v) v = srOnly(el.parentElement);
    srC.set(el, v); return v;
  }
  // fixed, or a sticky bar (a nav) under a third of the screen, and everything inside it: it slides over the page as
  // it scrolls, so it sits on no panel and makes no part of a section. A taller sticky box is a held stage: it is the
  // section's content (its parts are judged against each other, see stageOf)
  function inFixed(el) {
    if (!el || el === document.body || el === document.documentElement) return false;
    let v = fxC.get(el); if (v !== undefined) return v;
    const p = CS(el).position;
    v = p === 'fixed' || (p === 'sticky' && el.getBoundingClientRect().height < innerHeight * 0.35) || inFixed(el.parentElement);
    fxC.set(el, v); return v;
  }
  // the sticky stage an element is held in (null when none): it moves against everything outside it
  function stageOf(el) {
    for (let a = el; a && a !== document.body && a !== document.documentElement; a = a.parentElement) if (CS(a).position === 'sticky') return a;
    return null;
  }
  // a bar that stays on screen (a nav, a cookie line, a progress bar): fixed or sticky and under a third of the screen
  const isBar = (c, r) => (c.position === 'fixed' || c.position === 'sticky') && r.height < innerHeight * 0.35;
  // the held section an element is in (a sticky stage, or a pinned box in a pin-spacer)
  const holdOf = (el) => { for (const h of held) if (h === el || h.contains(el)) return h; return null; };
  // a block laid out from the centre (a centred heading's button row): its parts are not on the left grid
  function inCentred(el, vw) {
    for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
      const c = CS(a);
      const centres = /center/.test(c.textAlign) || (/flex/.test(c.display) && /center/.test(c.justifyContent) && !/column/.test(c.flexDirection)) || (/grid/.test(c.display) && /center/.test(c.justifyItems));
      if (!centres) continue;
      const r = a.getBoundingClientRect();
      if (Math.abs((r.left + r.right) / 2 - vw / 2) <= 3) return true;
    }
    return false;
  }
  // pushed to the right end of a flex row (a price beside its name, the links at the right of a footer line): where it
  // starts follows its own width, not a grid
  function pinnedRight(el) {
    for (let a = el; a && a.parentElement && a !== document.body; a = a.parentElement) {
      const p = a.parentElement, pc = CS(p);
      if (!/flex/.test(pc.display) || /column/.test(pc.flexDirection)) continue;
      const r = a.getBoundingClientRect(), pr = p.getBoundingClientRect();
      const cl = pr.left + (parseFloat(pc.paddingLeft) || 0) + (parseFloat(pc.borderLeftWidth) || 0);
      const cr = pr.right - (parseFloat(pc.paddingRight) || 0) - (parseFloat(pc.borderRightWidth) || 0);
      if (Math.abs(r.right - cr) > 2 || r.left <= cl + 2 || r.width > 0.4 * (cr - cl) || (parseFloat(CS(a).flexGrow) || 0) > 0) continue;
      for (const s of p.children) {
        if (s === a || !(a.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_PRECEDING)) continue;
        const q = s.getBoundingClientRect();
        if (q.width > 0 && q.right <= r.left + 1 && Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top) > 0) return true;
      }
    }
    return false;
  }
  function inScroller(el) {
    for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
      const c = CS(a);
      if (/auto|scroll/.test(c.overflowX) && a.scrollWidth > a.clientWidth + 2) return true;
    }
    return false;
  }
  function ownText(el) { for (const n of el.childNodes) if (n.nodeType === 3 && /\S/.test(n.nodeValue)) return true; return false; }
  function nodeRects(n, out) {
    const t = n.nodeValue; const a = t.search(/\S/); if (a < 0) return out;
    let b = t.length; while (b > a && /\s/.test(t[b - 1])) b--;
    const rg = document.createRange(); rg.setStart(n, a); rg.setEnd(n, b);
    for (const r of rg.getClientRects()) if (r.width >= 1 && r.height >= 1) out.push({ left: r.left, top: r.top, right: r.right, bottom: r.bottom, width: r.width, height: r.height });
    return out;
  }
  function lines(el) { const out = []; for (const n of el.childNodes) if (n.nodeType === 3) nodeRects(n, out); return out; }
  function deepLines(el) {
    const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const p = n.parentElement; if (p && shown(p)) nodeRects(n, out); }
    return out;
  }

  // what the element looks like: a box (fill, border, shadow, picture, effect) or media
  function backdrop(el) {
    for (let a = el.parentElement; a; a = a.parentElement) {
      const c = CS(a);
      if (c.backgroundImage && c.backgroundImage !== 'none') return null;
      const bg = rgba(c.backgroundColor);
      if (bg.a >= 0.5) return bg;
    }
    return { r: 255, g: 255, b: 255, a: 1 };
  }
  function bordered(c) {
    let n = 0;
    for (const s of ['Top', 'Right', 'Bottom', 'Left']) if (parseFloat(c['border' + s + 'Width']) >= 1 && !/none|hidden/.test(c['border' + s + 'Style']) && rgba(c['border' + s + 'Color']).a >= 0.25) n++;
    return n >= 3;
  }
  // an outline too faint to count as a box's look (a hairline in 8% ink) still draws the box's edge
  function faintBox(c) {
    let n = 0;
    for (const s of ['Top', 'Right', 'Bottom', 'Left']) if (parseFloat(c['border' + s + 'Width']) >= 1 && !/none|hidden/.test(c['border' + s + 'Style']) && rgba(c['border' + s + 'Color']).a >= 0.05) n++;
    return n >= 3;
  }
  // a background drawn as a line (an underline that draws on hover: gradients sized 0% or a few px tall): no fill, no
  // ground. lineShows: a layer of it is visible at rest
  function lineImage(c) {
    const bi = c.backgroundImage; if (!bi || bi === 'none' || /url\(/.test(bi)) return false;
    const sizes = String(c.backgroundSize || '').split(',').map((s) => s.trim().split(/\s+/));
    return sizes.length > 0 && sizes.every((s) => s.length >= 2 && (/^0(%|px)?$/.test(s[0]) || /^0(%|px)?$/.test(s[1]) || (/px$/.test(s[1]) && parseFloat(s[1]) <= 3) || (/px$/.test(s[0]) && parseFloat(s[0]) <= 3)));
  }
  const lineShows = (c) => String(c.backgroundSize || '').split(',').some((s) => { const p = s.trim().split(/\s+/); return p.length >= 2 && !/^0(%|px)?$/.test(p[0]) && !/^0(%|px)?$/.test(p[1]); });
  function shadowed(c) {
    const s = c.boxShadow; if (!s || s === 'none') return false;
    return s.split(/,(?![^(]*\))/).some((p) => {
      const m = p.match(/(rgba?|oklch|oklab|lab|lch|hsla?|color)\([^)]*\)|#[0-9a-f]{3,8}/i); const a = m ? rgba(m[0]).a : 1;
      const nums = (p.replace(/\([^)]*\)/g, '').match(/-?[\d.]+px/g) || []).map(parseFloat);
      return a > 0.04 && nums.some((v) => Math.abs(v) >= 1);
    });
  }
  function quickKind(el) {
    if (qkC.has(el)) return qkC.get(el);
    let k = null; const tag = el.tagName;
    if (MEDIA.has(tag)) k = 'media';
    else if (tag.toLowerCase() === 'svg') { const r = el.getBoundingClientRect(); k = r.width >= 40 && r.height >= 40 ? 'media' : null; }
    else {
      const c = CS(el);
      if (c.backgroundImage && c.backgroundImage !== 'none' && !lineImage(c)) k = /url\(/.test(c.backgroundImage) ? 'picture' : 'effect';
      else {
        const bg = rgba(c.backgroundColor);
        if (bg.a >= 0.3) { const bd = backdrop(el); if (!bd || cdist(bg, bd) >= 10) k = 'fill'; }
        if (!k && bordered(c)) k = 'border';
        if (!k && shadowed(c)) k = 'shadow';
      }
    }
    qkC.set(el, k); return k;
  }
  // a box whose fill matches its DOM parent can still sit on something else (a panel placed behind it)
  const pageBg = () => { const b = rgba(CS(document.body).backgroundColor), h = rgba(CS(document.documentElement).backgroundColor); return b.a >= 0.5 ? b : h.a >= 0.5 ? h : { r: 255, g: 255, b: 255, a: 1 }; };
  // can the fill of el be told from what lies behind it at (x, y)? null when el is not hit there
  function visibleAt(el, bg, x, y) {
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return null;
    const list = document.elementsFromPoint(x, y); const i = list.indexOf(el); if (i < 0) return null;
    for (const e of list.slice(i + 1)) {
      const c = CS(e);
      if (MEDIA.has(e.tagName) || (c.backgroundImage && c.backgroundImage !== 'none')) return true;
      const b = rgba(c.backgroundColor);
      if (b.a >= 0.5 && cdist(b, bg) >= 10) return true; // a layer of the same colour draws no edge: look further down
    }
    return cdist(pageBg(), bg) >= 10;
  }
  function paintDiffers(el, bg) {
    const r = el.getBoundingClientRect();
    const pts = [[(r.left + r.right) / 2, (r.top + r.bottom) / 2], [r.left + 6, r.top + 6], [r.right - 6, r.top + 6], [r.left + 6, r.bottom - 6], [r.right - 6, r.bottom - 6]];
    return pts.some(([x, y]) => visibleAt(el, bg, x, y) === true);
  }
  function surface(el) {
    if (sfC.has(el)) return sfC.get(el);
    let k = quickKind(el);
    if (!k && !MEDIA.has(el.tagName)) {
      const c = CS(el); const bg = rgba(c.backgroundColor);
      if (bg.a >= 0.3 && paintDiffers(el, bg)) k = 'fill';
      if (!k) {
        const r = el.getBoundingClientRect();
        for (const ps of ['::before', '::after']) {
          const p = getComputedStyle(el, ps);
          if (p.content === 'none' || p.content === 'normal' || p.position !== 'absolute') continue;
          const pb = rgba(p.backgroundColor); const bd = backdrop(el);
          const vis = (p.backgroundImage && p.backgroundImage !== 'none') || (pb.a >= 0.3 && (!bd || cdist(pb, bd) >= 10));
          if (vis && parseFloat(p.width) * parseFloat(p.height) >= 0.6 * r.width * r.height) { k = p.backgroundImage !== 'none' ? 'effect' : 'fill'; break; }
        }
      }
    }
    sfC.set(el, k); return k;
  }

  // the ancestors that clip the element (an absolutely placed box skips to its containing block)
  function clips(el) {
    const out = []; let cur = el, a = el.parentElement;
    // the element's own box clips its words too (overflow: hidden on a heading too narrow for them), unless it says so
    // with an ellipsis or a line clamp (told as a WARN of their own)
    { const c = CS(el);
      if ((c.overflowX === 'hidden' || c.overflowX === 'clip' || c.overflowY === 'hidden' || c.overflowY === 'clip') && c.textOverflow !== 'ellipsis' && !(c.webkitLineClamp && c.webkitLineClamp !== 'none') && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 2)) {
        const r = el.getBoundingClientRect();
        out.push({ a: el, left: r.left + (parseFloat(c.borderLeftWidth) || 0), right: r.right - (parseFloat(c.borderRightWidth) || 0), top: r.top + (parseFloat(c.borderTopWidth) || 0), bottom: r.bottom - (parseFloat(c.borderBottomWidth) || 0), x: c.overflowX !== 'visible', y: c.overflowY !== 'visible', sx: false, sy: false });
      } }
    while (a && a !== document.body && a !== document.documentElement) {
      const pc = CS(cur).position;
      if (pc === 'fixed') break;
      if (pc === 'absolute') { const op = cur.offsetParent; if (op && op !== a && op.contains(a)) a = op; }
      if (!a || a === document.body || a === document.documentElement) break;
      const c = CS(a);
      if (c.overflowX !== 'visible' || c.overflowY !== 'visible') {
        const r = a.getBoundingClientRect();
        out.push({
          a, left: r.left + (parseFloat(c.borderLeftWidth) || 0), right: r.right - (parseFloat(c.borderRightWidth) || 0),
          top: r.top + (parseFloat(c.borderTopWidth) || 0), bottom: r.bottom - (parseFloat(c.borderBottomWidth) || 0),
          x: c.overflowX !== 'visible', y: c.overflowY !== 'visible',
          sx: /auto|scroll/.test(c.overflowX) && a.scrollWidth > a.clientWidth + 2, sy: /auto|scroll/.test(c.overflowY) && a.scrollHeight > a.clientHeight + 2,
        });
      }
      cur = a; a = a.parentElement;
    }
    return out;
  }
  function clipRect(el, r) {
    let l = r.left, t = r.top, rr = r.right ?? r.left + r.width, b = r.bottom ?? r.top + r.height;
    for (const k of clips(el)) { if (k.x) { l = Math.max(l, k.left); rr = Math.min(rr, k.right); } if (k.y) { t = Math.max(t, k.top); b = Math.min(b, k.bottom); } }
    return { left: l, top: t, right: rr, bottom: b, width: Math.max(0, rr - l), height: Math.max(0, b - t) };
  }

  function tiltOf(c) {
    let ang = 0, skew = 0, d3 = false;
    const t = c.transform;
    if (t && t !== 'none') {
      try {
        const m = new DOMMatrixReadOnly(t);
        if (!m.is2D && (Math.abs(m.m13) > 0.02 || Math.abs(m.m23) > 0.02 || Math.abs(m.m31) > 0.02 || Math.abs(m.m32) > 0.02)) d3 = true;
        let a = m.m11, b = m.m12;
        if (m.m11 * m.m22 - m.m12 * m.m21 < 0) { a = -a; b = -b; } // a mirror is not a tilt
        ang = Math.atan2(b, a) * 180 / Math.PI;
        const n1 = Math.hypot(m.m11, m.m12), n2 = Math.hypot(m.m21, m.m22);
        if (n1 > 1e-6 && n2 > 1e-6) skew = Math.asin(Math.max(-1, Math.min(1, (m.m11 * m.m21 + m.m12 * m.m22) / (n1 * n2)))) * 180 / Math.PI;
      } catch {}
    }
    if (c.rotate && c.rotate !== 'none') {
      const mm = c.rotate.match(/(-?[\d.]+)(deg|rad|turn|grad)/);
      if (mm) {
        let v = parseFloat(mm[1]); v = mm[2] === 'rad' ? v * 180 / Math.PI : mm[2] === 'turn' ? v * 360 : mm[2] === 'grad' ? v * 0.9 : v;
        if (/^\s*[xy]\b/.test(c.rotate) || /^\s*-?[\d.]+\s+-?[\d.]+\s+-?[\d.]+\s+/.test(c.rotate)) d3 = Math.abs(v) > 0.5; else ang += v;
      }
    }
    ang = ((ang % 360) + 540) % 360 - 180;
    return { ang, skew, d3 };
  }
  const tiltC = (el) => { let t = tlC.get(el); if (!t) { t = tiltOf(CS(el)); tlC.set(el, t); } return t; };
  const tilted = (t) => Math.abs(t.ang) > 0.5 || Math.abs(t.skew) > 0.5 || t.d3;

  // a button, by how it looks: a short label on a fill or an outline
  function buttonLook(el, real) {
    const r = el.getBoundingClientRect();
    // a real link or button may run the width of the page (a full-width closing call); a drawn box only to 460px
    if (r.height < 26 || r.height > 90 || r.width < 36 || (r.width > 460 && !(real && el.matches && el.matches(INTER) && r.width <= vwNow() + 1))) return null;
    const txt = String(el.innerText || el.value || '').trim().replace(/\s+/g, ' ');
    if (!txt || txt.length > 42 || txt.split(' ').length > 7) return null;
    // an announcement pill over the headline ("Stackline 3.0 is here · Read the post", x.ai's launch pill) is a line of
    // news, not one of the page's buttons
    if (txt.split(' ').length >= 4 && el.matches && el.matches('.pill, [class*="announce"], [class*="badge"], [class*="eyebrow"], [class*="news"]')) return null;
    const c = CS(el);
    const layers = [c];
    // a pseudo-element is a layer of the button's look only when it covers most of it (an underline drawn by ::after,
    // a 2px bar under the current link, is no fill)
    for (const ps of ['::before', '::after']) {
      const p = getComputedStyle(el, ps); if (p.content === 'none' || p.content === 'normal' || !(p.position === 'absolute' || p.display === 'block')) continue;
      const pw = parseFloat(p.width), ph = parseFloat(p.height);
      if (isFinite(pw) && isFinite(ph) && pw * ph < 0.6 * r.width * r.height) continue;
      if (/scale\(0|matrix\(0,/.test(p.transform || '')) continue;
      layers.push(p);
    }
    for (const ch of el.children) { const q = ch.getBoundingClientRect(); if (q.width * q.height >= 0.85 * r.width * r.height) layers.push(CS(ch)); }
    let fill = null, stroke = null, radius = 0, slant = '';
    for (const lc of layers) {
      const bg = rgba(lc.backgroundColor);
      if (!fill && bg.a >= 0.3) fill = bg;
      if (!fill && lc.backgroundImage && /gradient/.test(lc.backgroundImage) && !lineImage(lc)) fill = { gradient: true };
      if (!stroke && bordered(lc)) stroke = rgba(lc.borderTopColor).a >= 0.25 ? rgba(lc.borderTopColor) : rgba(lc.borderBottomColor);
      const rad = lc.borderTopLeftRadius || '0';
      radius = Math.max(radius, /%/.test(rad) && parseFloat(rad) > 0 ? 999 : parseFloat(rad) || 0);
      const tt = tiltOf(lc);
      if (!slant && Math.abs(tt.skew) > 0.5) slant = `skewed ${Math.round(tt.skew)}°`;
      else if (!slant && (Math.abs(tt.ang) > 0.5 || tt.d3)) slant = `rotated ${Math.round(tt.ang)}°`;
      if (!slant && lc.clipPath && lc.clipPath !== 'none') slant = 'cut by clip-path';
    }
    // a label beside a filled disc (an arrow in a circle) is a button too: the disc is its look and its height
    let disc = null;
    if (!fill && !stroke && real) {
      for (const d of el.querySelectorAll(':scope > *, :scope > * > *')) {
        if (ownText(d) || d.querySelector('img, picture, video')) continue;
        const q = d.getBoundingClientRect(), dc = CS(d), bg = rgba(dc.backgroundColor);
        if (bg.a < 0.3 || q.height < 24 || q.height < 0.55 * r.height || Math.abs(q.width - q.height) > 0.25 * q.height) continue;
        const rad = dc.borderTopLeftRadius || '0';
        if (!(/%/.test(rad) ? parseFloat(rad) >= 40 : parseFloat(rad) >= 0.4 * q.height)) continue;
        disc = q; fill = bg; break;
      }
    }
    if (!fill && !stroke) return null;
    if (fill && !fill.gradient && !stroke && !disc) { const bd = backdrop(el); if (bd && cdist(fill, bd) < 10 && !paintDiffers(el, fill)) return null; }
    // an outlined button filled in the colour of what it sits on reads as an outline: the same button on a card of
    // another colour reads as a filled one (in testing: one secondary button white in the hero, grey in the room cards)
    if (fill && !fill.gradient && stroke && !disc) { const bd = backdrop(el); if (bd && cdist(fill, bd) < 6 && !paintDiffers(el, fill)) fill = null; }
    const h = disc ? disc.height : r.height;
    const shape = disc ? 'label and disc' : slant ? 'slanted' : radius <= 2 ? 'square' : radius >= h / 2 - 2 ? 'pill' : radius <= 12 ? 'soft' : 'round';
    // the label's size is the size of its words (a 63px label in a 21px button is a 63px label)
    let fs = ownText(el) ? parseFloat(c.fontSize) || 16 : 0;
    for (const d of el.querySelectorAll('*')) if (ownText(d) && shown(d)) fs = Math.max(fs, parseFloat(CS(d).fontSize) || 0);
    // the ground it sits on (a button on a brand band is the page's button inverted: same-action reads the pair as one action)
    let bdHex = null; if (fill && !fill.gradient) { try { const b0 = backdrop(el); if (b0 && b0.a >= 0.5) bdHex = hex(b0); } catch {} }
    return { shape, slant, fill: fill ? (fill.gradient ? 'gradient' : hex(fill)) : null, stroke: stroke ? hex(stroke) : null, bd: bdHex, text: txt.slice(0, 40), h: Math.round(h), fs: fs || parseFloat(c.fontSize) || 16, real: !!real };
  }

  function sectionsList() {
    if (secEls) return secEls;
    const main = document.querySelector('main');
    const top = main ? [...main.children] : [...document.body.children];
    if (main) for (const c of document.body.children) if (c !== main && !c.contains(main) && /^(FOOTER|SECTION)$/.test(c.tagName)) top.push(c);
    const isSec = (n) => /^(SECTION|FOOTER|ARTICLE|ASIDE|HEADER)$/.test(n.tagName);
    const flat = (nodes, d) => nodes.flatMap((n) => {
      if (!(n instanceof HTMLElement) || SKIP.has(n.tagName) || n.tagName === 'DIALOG') return [];
      const c = CS(n); if (c.display === 'none' || c.position === 'fixed') return [];
      if (d < 4 && !isSec(n) && !ownText(n) && ([...n.children].some(isSec) || n.classList.contains('pin-spacer'))) return flat([...n.children], d + 1);
      if (n.getBoundingClientRect().height < 40) return [];
      return [n];
    });
    // the site's bar is no section: a <nav>, and any block under 200px at the top of the list (before the first h1) that
    // is sticky or fixed, or holds a nav or two links or more (a sticky <div class="nav">, an announcement strip)
    const isBar = (n) => {
      if (n.tagName === 'FOOTER') return false;
      const r = n.getBoundingClientRect(); if (r.height >= 200 || n.querySelector('h1, h2')) return false;
      const c = CS(n);
      return c.position === 'sticky' || c.position === 'fixed' || !!n.querySelector('nav, [role="navigation"]') || n.querySelectorAll('a[href], button').length >= 2 || n.tagName === 'HEADER';
    };
    let all = flat(top, 0).filter((n) => n.tagName !== 'NAV');
    while (all.length > 1 && isBar(all[0])) all.shift();
    secEls = all;
    secEls.sort((a, b) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1));
    return secEls;
  }
  const secIndex = (el) => sectionsList().findIndex((s) => s.contains(el));

  // the top and bottom of what a section shows (text, pictures, boxes), as seen now
  function extent(sec, vw) {
    let top = Infinity, bottom = -Infinity;
    for (const e of sec.querySelectorAll('*')) {
      if (SKIP.has(e.tagName) || isSvgPart(e)) continue;
      const r = e.getBoundingClientRect();
      if (r.width < 2 || r.height < 2 || !shown(e, r)) continue;
      if (inFixed(e)) continue;
      let box = null;
      if (MEDIA.has(e.tagName) || (e.tagName.toLowerCase() === 'svg' && r.width >= 16)) box = r;
      // a filled or bordered box (a button, a chip) reaches its own edge, not its label's line: a button with words in
      // it ends where its fill ends (the closing call flush on the footer)
      else if ((quickKind(e) || faintBox(CS(e))) && r.width < vw * 0.98 && (!ownText(e) || (e.matches(INTER) && r.height <= 120))) box = r;
      else if (ownText(e)) { const ls = lines(e); if (ls.length) box = { left: Math.min(...ls.map((l) => l.left)), right: Math.max(...ls.map((l) => l.right)), top: Math.min(...ls.map((l) => l.top)), bottom: Math.max(...ls.map((l) => l.bottom)) }; }
      if (!box) continue;
      const v = clipRect(e, box);
      if (v.width < 1 || v.height < 1) continue;
      top = Math.min(top, v.top); bottom = Math.max(bottom, v.bottom);
    }
    return isFinite(top) ? { top, bottom } : null;
  }
  function groundAt(x, y) {
    const list = document.elementsFromPoint(x, Math.max(0, Math.min(innerHeight - 1, y)));
    for (const e of list) {
      if (inFixed(e)) continue;
      const c = CS(e);
      if (MEDIA.has(e.tagName)) return 'picture';
      if (c.backgroundImage && c.backgroundImage !== 'none') return 'effect';
      const b = rgba(c.backgroundColor); if (b.a >= 0.9) return hex(b);
    }
    const bb = rgba(CS(document.body).backgroundColor), hb = rgba(CS(document.documentElement).backgroundColor);
    return hex(bb.a >= 0.9 ? bb : hb.a >= 0.9 ? hb : { r: 255, g: 255, b: 255 });
  }
  let pevC = null; // the page's pass-through layers, read once per measure
  function passLayer(x, y, el) {
    if (!pevC || pevC.t !== csC) {
      const list = [];
      for (const c of document.body.querySelectorAll('*')) {
        if (SKIP.has(c.tagName) || isSvgPart(c)) continue;
        const cc = CS(c); if (cc.pointerEvents !== 'none' || !/absolute|fixed/.test(cc.position)) continue;
        const b = rgba(cc.backgroundColor), img = cc.backgroundImage && cc.backgroundImage !== 'none' && !lineImage(cc);
        if (b.a >= 0.9 || img) list.push(c);
      }
      pevC = { t: csC, list };
    }
    for (const c of pevC.list) {
      if (c === el || c.contains(el) || el.contains(c)) continue;
      const cc = CS(c); if (effOpacity(c) < 0.5 || cc.visibility === 'hidden' || cc.display === 'none') continue;
      const q = c.getBoundingClientRect(); if (x < q.left || x > q.right || y < q.top || y > q.bottom || q.width * q.height > innerWidth * innerHeight * 0.5) continue;
      // in the same component (within four levels), and drawn under the words: earlier in the page, or on a lower layer
      let near = false; for (let a = el.parentElement, up = 0; a && up < 4 && !near; a = a.parentElement, up++) near = a.contains(c);
      if (!near) continue;
      const zc = parseInt(cc.zIndex, 10) || 0;
      let ze = 0; for (let a = el; a && !a.contains(c); a = a.parentElement) { const z = parseInt(CS(a).zIndex, 10); if (z > ze) ze = z; }
      if (!(c.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) && zc >= ze) continue;
      if (cc.backgroundImage && cc.backgroundImage !== 'none' && !lineImage(cc)) return { kind: /url\(/.test(cc.backgroundImage) ? 'picture' : 'effect', e: c };
      const b = rgba(cc.backgroundColor); if (b.a >= 0.9) return { kind: 'solid', e: c, col: b };
    }
    return null;
  }
  function under(x, y, el) {
    // text on its own fill (a tab, a label with a ground) sits on that fill
    const own = CS(el);
    // an inline span's own background-image is a mark or an underline in the text, not a ground under it
    if (own.backgroundImage && own.backgroundImage !== 'none' && own.display !== 'inline') return { kind: /url\(/.test(own.backgroundImage) ? 'picture' : 'effect', e: el };
    const ob = rgba(own.backgroundColor); if (ob.a >= 0.9) return { kind: 'solid', e: el, col: ob };
    // a layer the pointer passes through (a tab indicator, a nav pill sliding under the words: pointer-events none)
    // is not in elementsFromPoint, yet the words sit on it
    { const pv = passLayer(x, y, el); if (pv) return pv; }
    const list = document.elementsFromPoint(x, y);
    const start = list.indexOf(el);
    for (let i = start < 0 ? 0 : start + 1; i < list.length; i++) {
      const e = list[i]; if (e === el || el.contains(e)) continue;
      if (inFixed(e) && !inFixed(el)) continue;
      const c = CS(e);
      if (MEDIA.has(e.tagName)) return { kind: e.tagName === 'CANVAS' || e.tagName === 'IFRAME' ? 'effect' : 'picture', e };
      if (e.tagName.toLowerCase() === 'svg') { const r = e.getBoundingClientRect(); if (r.width > 120 && r.height > 60) return { kind: 'effect', e }; }
      if (c.backgroundImage && c.backgroundImage !== 'none' && c.display !== 'inline') return { kind: /url\(/.test(c.backgroundImage) ? 'picture' : 'effect', e };
      const b = rgba(c.backgroundColor); if (b.a >= 0.9) return { kind: 'solid', e, col: b };
    }
    const bb = rgba(CS(document.body).backgroundColor), hb = rgba(CS(document.documentElement).backgroundColor);
    return { kind: 'solid', e: null, col: bb.a >= 0.9 ? bb : hb.a >= 0.9 ? hb : { r: 255, g: 255, b: 255, a: 1 } };
  }

  function add(out, check, sev, el, msg, rects, extra) {
    out.findings.push(Object.assign({ check, sev, id: el ? idOf(el) : 0, sel: sel(el), text: label(el), msg, rects: rects.map((r) => Object.assign(R(r), r.ref ? { ref: true } : {})) }, extra || {}));
  }

  // ------------------------------------------------ checks, each element judged once, when it is first seen whole
  function checkTilt(view, first, out) {
    const bent = new Map(); // letters or words of one block turned one by one (text set on an arc)
    for (const [el, r] of view) {
      if (!first(seen.tilt, el, r)) continue;
      const t = tiltC(el); if (!tilted(t)) continue;
      let up = false; for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) if (tilted(tiltC(a))) { up = true; break; }
      if (up) continue;
      // letters of a word set one by one (aria-hidden copies of a heading count: they are what shows)
      if (r.width < 48 && r.height < 48 && ownText(el) && !el.closest('[data-ui], .ui[class*=ui-], [data-fx], [data-fx-mounted], [role="img"]')) { const b = el.closest(HEADS + ', p') || el.parentElement; if (!bent.has(b)) bent.set(b, []); bent.get(b).push(r); continue; }
      if (r.width < 48 && r.height < 48) continue; // an icon or an arrow
      const btn = el.matches(INTER) ? el : null;
      if ((btn && buttonLook(btn, true)) || (LOOK_TAGS.has(el.tagName) && buttonLook(el, false))) continue; // judged as a button
      if (el.getAnimations && el.getAnimations().some((a) => { try { return a.effect.getComputedTiming().iterations === Infinity; } catch { return false; } })) continue; // a spinner
      const quarter = !t.d3 && Math.abs(t.skew) <= 0.5 && Math.abs(Math.abs(t.ang) % 90) < 0.5;
      const how = t.d3 ? 'turned in 3D' : Math.abs(t.skew) > 0.5 ? `skewed ${t.skew.toFixed(1)}°` : `rotated ${t.ang.toFixed(1)}°`;
      add(out, 'tilt', quarter ? 'WARN' : 'FAIL', el, how, [r]);
    }
    for (const [b, rs] of bent) if (rs.length >= 3) add(out, 'tilt', 'FAIL', b, `${rs.length} letters or words of this text are turned one by one (text set on a curve or a slant)`, rs.slice(0, 12));
    // text set on a curve as an SVG textPath (a heading on an arch, a rotating badge), outside the nav and drawn mocks
    for (const [el, r] of view) {
      if (el.tagName.toLowerCase() !== 'svg' || seen.curve.has(el) || el.closest('[data-ui], .ui[class*=ui-], [data-fx], [data-fx-mounted]') || inFixed(el) || inChrome(el)) continue;
      const t = [...el.querySelectorAll('textPath')].map((x) => String(x.textContent || '').replace(/\s+/g, ' ').trim()).find((x) => x.replace(/\s/g, '').length >= 6);
      if (!t) continue;
      seen.curve.add(el);
      add(out, 'tilt', 'FAIL', el, `"${t.slice(0, 40)}" is set on a curve (an SVG textPath)`, [r]);
    }
  }
  // a heading whose lines start at different left edges and are not centred: a headline broken across columns
  function checkHeadingLines(view, first, out, vw) {
    for (const [el, r] of view) {
      if (!el.matches('h1, h2, h3') || !first(seen.hlines, el, r) || inDrawn(el) || inFixed(el)) continue;
      // a picture set in the line (the editorial hero's pills, .ly-pic) is part of the line it starts
      const pics = [...el.querySelectorAll('img, picture, svg, video, .ly-pic')].filter((m) => !(m.parentElement && m.parentElement.closest('svg, picture, .ly-pic'))).map((m) => m.getBoundingClientRect()).filter((q) => q.width >= 4 && q.height >= 4);
      const rs = [...deepLines(el), ...pics].sort((a, b) => a.top - b.top), ls = [];
      for (const q of rs) { const L = ls.find((x) => Math.abs(x.top - q.top) < 0.5 * Math.min(x.height, q.height)); if (L) { L.left = Math.min(L.left, q.left); L.right = Math.max(L.right, q.right); } else ls.push({ left: q.left, right: q.right, top: q.top, height: q.height, width: 0 }); }
      if (ls.length < 2) continue;
      for (const L of ls) L.width = L.right - L.left;
      const sp = (k) => Math.max(...ls.map(k)) - Math.min(...ls.map(k));
      if (sp((L) => L.left) > 48 && sp((L) => L.right) > 48 && sp((L) => (L.left + L.right) / 2) > 24) add(out, 'stagger', 'FAIL', el, `the ${ls.length} lines of this heading start at ${ls.map((L) => Math.round(L.left)).join(', ')}px: a headline broken across columns, read in a zigzag`, ls);
    }
  }

  function beneath(P, B, vb, vp) {
    if (P.contains(B)) return true;
    const x = (Math.max(vb.left, vp.left) + Math.min(vb.right, vp.right)) / 2, y = (Math.max(vb.top, vp.top) + Math.min(vb.bottom, vp.bottom)) / 2;
    if (x >= 0 && x < innerWidth && y >= 0 && y < innerHeight) {
      const list = document.elementsFromPoint(x, y);
      const ib = list.findIndex((e) => e === B || B.contains(e)), ip = list.indexOf(P);
      if (ib >= 0 && ip >= 0) return ip > ib;
    }
    return !!(P.compareDocumentPosition(B) & Node.DOCUMENT_POSITION_FOLLOWING);
  }
  function checkSpill(view, first, out, vw) {
    const boxes = [], panels = [];
    for (const [el, r] of view) {
      if (inFixed(el)) continue;
      const k = surface(el); if (!k) continue;
      const v = clipRect(el, r); if (v.width < 2 || v.height < 2) continue;
      const it = { el, r, v, k, area: v.width * v.height, st: stageOf(el) };
      panels.push(it);
      if (r.width >= 60 && r.height >= 40) boxes.push(it);
    }
    const hits = [];
    const secs = new Set(sectionsList());
    for (const B of boxes) {
      if (!first(seen.spill, B.el, B.r)) continue;
      if (secs.has(B.el)) continue; // sections that overlap are told under section-gaps
      if ((B.v.left < -2 || B.v.right > vw + 2) && B.v.right > 0 && B.v.left < vw && !inScroller(B.el)) {
        hits.push({ B, P: null, side: B.v.left < -2 ? 'left' : 'right', by: Math.round(Math.max(-B.v.left, B.v.right - vw)) });
      }
      for (const P of panels) {
        if (P.el === B.el || B.el.contains(P.el) || P.k === 'shadow') continue;
        // an effect's canvas laid in its host (absolute, behind the content) is the host's ground: the host is the panel
        if (P.el.tagName === 'CANVAS' && /absolute|fixed/.test(CS(P.el).position)) continue;
        if (P.st !== B.st && !(P.st && P.st.contains(B.el))) continue; // a held stage slides over what is outside it
        // a popover a drawn mock places over its own page (a note hanging past the page edge) is drawn so on purpose
        if (/absolute|fixed/.test(CS(B.el).position)) { const m = B.el.parentElement && B.el.parentElement.closest('[data-ui], .ui[class*=ui-], [role="img"]'); if (m && m.contains(P.el)) continue; }
        if (P.area < 0.3 * B.area) continue;
        const ix = Math.max(0, Math.min(B.v.right, P.v.right) - Math.max(B.v.left, P.v.left));
        const iy = Math.max(0, Math.min(B.v.bottom, P.v.bottom) - Math.max(B.v.top, P.v.top));
        if (ix < 1 || iy < 1) continue;
        // it sits on P: it starts inside P, or most of it lies on P
        const starts = B.v.top >= P.v.top - 2 && B.v.left >= P.v.left - 2 && B.v.top < P.v.bottom - 4 && B.v.left < P.v.right - 4;
        if ((!starts || ix * iy < 0.15 * B.area) && ix * iy < 0.5 * B.area) {
          // straddles: a photograph or a card laid across a card's edge, part on it and part off (a picture hung off
          // the corner of the card it belongs to); a drawn mock's own pieces and a section's ground are not told
          const card = (P.k === 'fill' || P.k === 'border') && P.r.width < vw * 0.9 && !secs.has(P.el) && !P.el.contains(B.el);
          const pic = B.k === 'media' || B.k === 'picture' || B.k === 'fill' || B.k === 'border';
          if (card && pic && ix >= 24 && iy >= 24 && B.r.width >= 120 && B.r.height >= 80 && !inDrawn(B.el) && !inDrawn(P.el) && !B.el.closest('.at-over, .at-over-l') && beneath(P.el, B.el, B.v, P.v)) {
            const outs = { top: P.v.top - B.v.top, bottom: B.v.bottom - P.v.bottom, left: P.v.left - B.v.left, right: B.v.right - P.v.right };
            const off = Object.entries(outs).filter(([, d]) => d >= 12).map(([s, d]) => `${Math.round(d)}px past its ${s}`);
            if (off.length) hits.push({ B, P, side: 'straddle', by: Math.round(Math.max(...Object.values(outs))), straddle: `lies across the edge of the card ${sel(P.el).split(' > ').slice(-2).join(' > ')}: ${Math.round(ix)}x${Math.round(iy)}px on it, ${off.join(', ')}` });
          }
          continue;
        }
        const outs = { top: P.v.top - B.v.top, bottom: B.v.bottom - P.v.bottom, left: P.v.left - B.v.left, right: B.v.right - P.v.right };
        let side = null, by = 0; for (const [s, d] of Object.entries(outs)) if (d > by) { by = d; side = s; }
        if (by < 12) continue;
        if (!beneath(P.el, B.el, B.v, P.v)) continue;
        hits.push({ B, P, side, by: Math.round(by) });
      }
    }
    for (const h of hits) {
      if (hits.some((q) => q !== h && q.P === h.P && q.B.el !== h.B.el && q.B.el.contains(h.B.el))) continue; // the outer box says it
      if (h.P && hits.some((q) => q !== h && q.P && q.B === h.B && (q.by > h.by || (q.by === h.by && hits.indexOf(q) < hits.indexOf(h))))) continue; // one panel per box
      // running off a band at the screen's edge is running off the screen: told once, as that
      if (h.P && hits.some((q) => !q.P && q.B === h.B && q.side === h.side) && ((h.side === 'right' && h.P.v.right >= vw - 2) || (h.side === 'left' && h.P.v.left <= 2))) continue;
      if (h.straddle) { if (!hits.some((q) => q !== h && q.B === h.B && !q.straddle)) add(out, 'spill', 'FAIL', h.B.el, h.straddle, [h.B.v, Object.assign({}, h.P.v, { ref: true })]); }
      else if (h.P) { add(out, 'spill', 'FAIL', h.B.el, `runs ${h.by}px past the ${h.side} edge of the panel it sits on (${sel(h.P.el)})`, [h.B.v, Object.assign({}, h.P.v, { ref: true })]); spilled.push(h.B.el); }
      else add(out, 'off-viewport', 'FAIL', h.B.el, `runs ${h.by}px off the ${h.side} side of the screen`, [h.B.v]);
    }
  }

  // the box whose fill the text sits on, when that fill shows as a box somewhere (and has no outline or shadow of its own)
  function fillOwner(el) {
    for (let a = el; a && a !== document.body && a !== document.documentElement; a = a.parentElement) {
      const c = CS(a); const bg = rgba(c.backgroundColor);
      if (c.backgroundImage && c.backgroundImage !== 'none') return null;
      if (bg.a < 0.5) continue;
      return surface(a) === 'fill' && !bordered(c) && !shadowed(c) ? a : null;
    }
    return null;
  }
  function checkCut(view, first, out, vw, vh) {
    const lost = new Map();
    try { cutLines(view, first, out, vw, vh, lost); } finally {
      for (const [box, ls] of lost) {
        edgeless.add(box);
        // a card running off its panel leaves its text floating past the panel: that is the spill, told once with it
        const sp = spilled.find((s) => s === box || s.contains(box) || box.contains(s));
        add(out, 'cut-text', 'FAIL', box, `${ls.length} line${ls.length > 1 ? 's' : ''} of its text sit where the box has no visible edge (its fill matches what is behind it there)`, [...ls.slice(0, 12), Object.assign(R(box.getBoundingClientRect()), { ref: true })], sp ? { merge: idOf(sp), lines: ls.length } : null);
      }
    }
  }
  function cutLines(view, first, out, vw, vh, lost) {
    for (const [el, r] of view) {
      if (!ownText(el) || !first(seen.cut, el, r)) continue;
      if (el.matches('input, textarea, select, option') || inMarquee(el)) continue; // a running line is told under marquee
      const c = CS(el); const fs = parseFloat(c.fontSize) || 16;
      const all = lines(el); const ls = all.filter((l) => l.bottom > 0 && l.top < vh);
      if (!ls.length) continue;
      const tolY = Math.max(2, 0.18 * fs), tolX = Math.max(2, 0.4 * fs);
      const cl = clips(el);
      let worst = null; let hidden = 0, visible = 0, hider = null;
      const note = (by, how, line, by_) => { if (!worst || by > worst.by) worst = { by: Math.round(by), how, line, by_ }; };
      for (const L of ls) {
        let gone = false;
        for (const k of cl) {
          const ix = Math.min(L.right, k.right) - Math.max(L.left, k.left), iy = Math.min(L.bottom, k.bottom) - Math.max(L.top, k.top);
          if ((k.x && ix <= 1) || (k.y && iy <= 1)) { gone = true; hider = k.a; break; }
          if (k.y && !k.sy) { const t = k.top - L.top, b = L.bottom - k.bottom; if (t > tolY) note(t, 'top', L, k.a); if (b > tolY) note(b, 'bottom', L, k.a); }
          if (k.x && !k.sx) { const lf = k.left - L.left, rt = L.right - k.right; if (lf > tolX) note(lf, 'left', L, k.a); if (rt > tolX) note(rt, 'right', L, k.a); }
        }
        if (gone) { hidden++; continue; }
        visible++;
        if (!inScroller(el)) {
          if (L.left < -1 && L.right > 0) note(-L.left, 'screen-left', L, null);
          if (L.right > vw + 1 && L.left < vw) note(L.right - vw, 'screen-right', L, null);
        }
      }
      if (!visible) continue; // hidden on purpose (a rolling label's spare copy, a closed panel)
      if (worst) {
        const where = worst.how.startsWith('screen') ? `cut ${worst.by}px by the ${worst.how === 'screen-left' ? 'left' : 'right'} edge of the screen` : `cut ${worst.by}px at the ${worst.how} by the overflow of ${sel(worst.by_)}`;
        // a drawn fragment run out through its panel's edge (a bleed) is cut there on purpose: a WARN, so the cut
        // falls between lines or under the edge's fade
        const mk = el.closest('[data-ui], .ui[class*=ui-], [role="img"]'), bleed = !!(mk && worst.by_ && worst.by_ !== mk && worst.by_.contains(mk));
        add(out, 'cut-text', bleed ? 'WARN' : 'FAIL', el, bleed ? `${where}: a fragment run out through its panel's edge` : where, [worst.line, ...(worst.by_ ? [Object.assign(R(worst.by_.getBoundingClientRect()), { ref: true })] : [])]);
        continue;
      }
      if (hidden && visible) {
        // a drawn mock cropped by its frame (a bleed: the page runs on past the panel's edge) hides whole lines on
        // purpose; a line sliced through is told above
        const mock = el.closest('[data-ui], .ui[class*=ui-], [role="img"]');
        if (!(mock && hider && hider.contains(mock) && hider !== mock)) add(out, 'cut-text', 'FAIL', el, `${hidden} of ${hidden + visible} lines hidden by the overflow of ${sel(hider)}`, [r]);
        continue;
      }
      // text running past its own box (a fill or an outline it does not fit in)
      let box = null;
      for (let a = el; a && a !== document.body; a = a.parentElement) { const k = quickKind(a); if (k && k !== 'media') { box = a; break; } }
      if (box && c.textOverflow !== 'ellipsis') { // shortened text is told as such below
        const b = box.getBoundingClientRect();
        if (b.width < vw * 0.98) {
          for (const L of ls) {
            const o = Math.max(b.top - L.top - tolY, L.bottom - b.bottom - tolY, b.left - L.left - tolX, L.right - b.right - tolX);
            if (o > 0) { add(out, 'cut-text', 'FAIL', el, `runs past the edge of its box ${sel(box)}`, [L, Object.assign(R(b), { ref: true })]); break; }
          }
        }
      }
      if (c.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth + 1) add(out, 'cut-text', 'WARN', el, 'shortened with an ellipsis', [r]);
      else if (c.webkitLineClamp && c.webkitLineClamp !== 'none' && el.scrollHeight > el.clientHeight + 2) add(out, 'cut-text', 'WARN', el, `clamped to ${c.webkitLineClamp} lines`, [r]);
      // text in a part of its box that cannot be seen: the panel behind the box ends, and the box's fill matches the page
      const owner = fillOwner(el);
      if (owner && !edgeless.has(owner)) {
        const bg = rgba(CS(owner).backgroundColor);
        for (const L of ls) {
          if (visibleAt(owner, bg, (L.left + L.right) / 2, (L.top + L.bottom) / 2) === false) { if (!lost.has(owner)) lost.set(owner, []); lost.get(owner).push(L); }
        }
      }
      // a line sitting across the edge of a panel behind it (a mock's own parts are drawn as they are)
      if (el.closest('[data-ui], .ui[class*=ui-], [role="img"]')) continue;
      for (const L of ls.slice(0, 3)) {
        const x = (L.left + L.right) / 2; if (x < 0 || x >= vw || L.top < 1 || L.bottom > vh - 1 || L.height < 8) continue;
        const a = under(x, L.top + 1, el), b = under(x, L.bottom - 1, el);
        if (a.e !== b.e && (a.kind !== b.kind || (a.col && b.col && cdist(a.col, b.col) >= 16))) {
          add(out, 'cut-text', 'WARN', el, 'sits across the edge of a panel behind it', [L]); break;
        }
      }
    }
  }

  // a band runs (nearly) edge to edge; anything narrower with a fill or an outline is a box, and what sits inside a box,
  // or inside a drawn mock (data-ui, role=img, aria-hidden), keeps to the box's own edges, not the page's
  const isBand = (r, vw) => r.left <= Math.max(12, vw * 0.02) && r.right >= vw - Math.max(12, vw * 0.02);
  function onGround(el, vw) {
    if (el.parentElement && el.parentElement.closest('[data-ui], .ui[class*=ui-], [role="img"], [aria-hidden="true"]')) return false;
    for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
      const k = surface(a);
      if (k && k !== 'media' && !isBand(a.getBoundingClientRect(), vw)) return false;
      // an effect ground or a visual panel (a map, a gradient), or a box drawn with a faint hairline, places what is
      // on it by its own edges
      if ((a.matches('[data-fx], [data-fx-mounted], .panel, .stage, .frame') || faintBox(CS(a))) && !isBand(a.getBoundingClientRect(), vw)) return false;
    }
    // a box laid over a picture or an effect that is not its ancestor (a card on a map layer) keeps to that picture
    const r = el.getBoundingClientRect();
    const x = r.left + Math.min(6, r.width / 2), y = r.top + Math.min(6, r.height / 2);
    if (x >= 0 && y >= 0 && x < innerWidth && y < innerHeight) {
      for (const e of document.elementsFromPoint(x, y)) {
        if (e === el || el.contains(e) || e.contains(el)) continue;
        const q = e.getBoundingClientRect();
        if ((e.tagName === 'CANVAS' || e.matches('[data-fx], [data-fx-mounted]') || MEDIA.has(e.tagName)) && !isBand(q, vw) && q.width * q.height > 4 * r.width * r.height) return false;
        if (rgba(CS(e).backgroundColor).a >= 0.5) break; // an opaque layer: what lies under it does not show
      }
    }
    return true;
  }
  // a box an endless animation moves (a loop, a drifting card): where it stands now is not where it is set
  let loopSet = null, loopAt = -1;
  function loopMoved(el) {
    if (loopAt !== csC) {
      loopAt = csC; loopSet = new Set();
      try { for (const an of document.getAnimations ? document.getAnimations() : []) { const t = an.effect && an.effect.target; if (!t || an.playState !== 'running') continue; const tm = an.effect.getComputedTiming(); if (tm.iterations !== Infinity) continue; const kf = JSON.stringify(an.effect.getKeyframes ? an.effect.getKeyframes() : []); if (/transform|translate|left|margin|inset|offset/.test(kf)) loopSet.add(t); } } catch (e) {}
    }
    if (!loopSet.size) return false;
    for (let a = el; a && a !== document.body; a = a.parentElement) if (loopSet.has(a)) return true;
    return false;
  }
  function gridCands(view, first, out, vw) {
    const blocks = new Map();
    for (const [el, r] of view) {
      if (inFixed(el) || loopMoved(el)) continue;
      // a table is judged by its outer box, not by its cells and headers
      const tbl = el.parentElement && el.parentElement.closest('table, [role="table"]');
      if (tbl) continue;
      if (el.matches('table, [role="table"]')) {
        if (!first(seen.grid, el, r) || r.left <= 2 || isBand(r, vw) || !onGround(el, vw) || inScroller(el) || inCentred(el, vw)) continue;
        const v = clipRect(el, r); if (v.width < 8 || v.height < 8) continue;
        out.grid.push({ id: idOf(el), sel: sel(el), text: label(el), left: Math.round(v.left * 2) / 2, kind: 'table', fs: 0, sec: secIndex(el), rect: R(v) });
        continue;
      }
      const k = surface(el);
      if (k) {
        if (!first(seen.grid, el, r)) continue;
        if (isBand(r, vw) || r.left <= 2) continue;
        if (k === 'shadow' && r.height < 24) continue;
        const pe = el.parentElement;
        if (/^inline/.test(CS(el).display) && pe && (ownText(pe) || /^inline/.test(CS(pe).display))) continue; // a mark inside running text
        if (!onGround(el, vw) || inScroller(el) || pinnedRight(el)) continue;
        if (Math.abs((r.left + r.right) / 2 - vw / 2) <= 3 && r.width < vw * 0.85) continue; // centred
        if (inCentred(el, vw)) continue; // a part of a centred block (the buttons under a centred heading)
        const v = clipRect(el, r); if (v.width < 8 || v.height < 8) continue;
        out.grid.push({ id: idOf(el), sel: sel(el), text: label(el), left: Math.round(v.left * 2) / 2, right: Math.round(v.right * 2) / 2, kind: k, fs: 0, sec: secIndex(el), rect: R(v) });
        continue;
      }
      if (!ownText(el)) continue;
      let blk = el;
      // (an inline-flex or inline-block chip is a box of its own: its words line up inside it)
      while (blk && blk !== document.body && /^(inline|contents)$/.test(CS(blk).display) && !surface(blk)) blk = blk.parentElement;
      if (!blk || blk === document.body || surface(blk)) continue;
      if (!blocks.has(blk)) blocks.set(blk, []);
      for (const L of lines(el)) blocks.get(blk).push(L);
    }
    for (const [blk, ls] of blocks) {
      const r = blk.getBoundingClientRect();
      if (!ls.length || !first(seen.grid, blk, r)) continue;
      if (/center|right|end/.test(CS(blk).textAlign)) continue;
      if (!onGround(blk, vw) || inScroller(blk) || inFixed(blk) || inCentred(blk, vw) || pinnedRight(blk)) continue;
      // a chip or tag drawn with a faint outline (or a marker before its words) lines up by its box, not its words
      const bc = CS(blk), faint = faintBox(bc);
      const mark = (() => { const p = getComputedStyle(blk, '::before'); return p.content !== 'none' && p.content !== 'normal' && (parseFloat(p.width) || 0) > 0 && /inline-flex|flex/.test(bc.display); })();
      // (a small mark set before the words, a swatch, a dot or an icon, starts the line: the words follow it)
      const tl = Math.min(...ls.map((l) => l.left));
      const lead = faint || mark ? null : [...blk.querySelectorAll('svg, img, span, i')].find((m) => { if ((m.textContent || '').trim()) return false; const q = m.getBoundingClientRect(); return q.width >= 4 && q.width <= 40 && q.height >= 4 && q.height <= 40 && q.left < tl - 2 && q.left >= r.left - 1 && shown(m, q); });
      const left = faint || mark ? r.left : lead ? Math.min(tl, lead.getBoundingClientRect().left) : tl;
      if (left <= 2) continue;
      const u = faint || mark ? R(r) : { left, top: Math.min(...ls.map((l) => l.top)), width: Math.max(...ls.map((l) => l.right)) - left, height: Math.max(...ls.map((l) => l.bottom)) - Math.min(...ls.map((l) => l.top)) };
      out.grid.push({ id: idOf(blk), sel: sel(blk), text: label(blk), left: Math.round(left * 2) / 2, kind: 'text', fs: parseFloat(CS(blk).fontSize) || 16, sec: secIndex(blk), rect: R(u) });
    }
  }

  // where a row's content starts: its words, pictures and small marks (a fill across the whole row, like a stripe, is not)
  function contentLeft(k) {
    let min = Infinity;
    const kw = k.getBoundingClientRect().width;
    const nodes = [k, ...k.querySelectorAll('*')].slice(0, 400);
    for (const e of nodes) {
      if (SKIP.has(e.tagName) || isSvgPart(e)) continue;
      const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || !shown(e, r)) continue;
      const k2 = quickKind(e);
      if (k2 && r.width >= 6 && r.height >= 6 && r.width < 0.8 * kw && (k2 === 'media' || (r.width <= 64 && r.height <= 64))) min = Math.min(min, r.left); // pictures and marks, not cell fills
      else if ((e.tagName === 'IMG' || e.tagName.toLowerCase() === 'svg') && r.width >= 6 && r.height >= 6 && r.width < 0.8 * kw) min = Math.min(min, r.left); // a small icon starts its row too
      if (ownText(e)) for (const l of lines(e)) min = Math.min(min, l.left);
    }
    return min;
  }
  function checkStagger(view, first, out, vw) {
    for (const [box, r] of view) {
      if (box.children.length < 3 || !first(seen.stagger, box, r)) continue;
      if (inScroller(box)) continue;
      // a drawn UI mock lays out its own rows: a chat's bubbles sit left and right, a diff's lines are indented
      if (inDrawn(box) || box.closest(STAGGER_DRAWN)) continue;
      // rows are separate boxes: inline runs that wrap with the text and full-width bands (sections) are not rows
      const kids = [...box.children].filter((k) => { const q = k.getBoundingClientRect(); return q.width >= 8 && q.height >= 8 && shown(k, q) && !SKIP.has(k.tagName) && !/^inline|^contents/.test(CS(k).display) && !isBand(q, vw); });
      if (kids.length < 3) continue;
      const sig = (k) => k.tagName + '.' + (k.classList[0] || '');
      const counts = new Map(); for (const k of kids) counts.set(sig(k), (counts.get(sig(k)) || 0) + 1);
      let best = null, n = 0; for (const [s, c] of counts) if (c > n) { best = s; n = c; }
      if (n < 3) continue;
      const rows = kids.filter((k) => sig(k) === best).map((k) => ({ k, q: k.getBoundingClientRect() })).sort((a, b) => a.q.top - b.q.top);
      // the page's own sections (a centred hero beside left-aligned sections) are not rows of a list
      const tops = new Set(sectionsList());
      if (rows.some(({ k }) => tops.has(k) || /^(SECTION|FOOTER|HEADER|MAIN)$/.test(k.tagName))) continue;
      let stacked = true;
      for (let i = 1; i < rows.length; i++) if (rows[i].q.top < rows[i - 1].q.top + 0.5 * Math.min(rows[i].q.height, rows[i - 1].q.height)) { stacked = false; break; }
      if (!stacked) continue; // a row or a grid, not a list
      const hs = rows.map(({ q }) => q.height);
      if (Math.max(...hs) > 3 * Math.min(...hs)) continue; // parts of different kinds (a mock's panels), not rows of one list
      if (rows.every(({ k }) => /center/.test(CS(k).textAlign))) continue;
      const mids = rows.map(({ q }) => (q.left + q.right) / 2);
      if (Math.max(...mids) - Math.min(...mids) <= 3 && rows.some(({ q }) => Math.abs(q.width - rows[0].q.width) > 6)) continue; // a centred stack
      const lefts = rows.map(({ k }) => contentLeft(k));
      if (lefts.some((v) => !isFinite(v))) continue;
      const groups = [];
      for (const v of lefts) { const g = groups.find((x) => Math.abs(x.v - v) <= 3); if (g) g.n++; else groups.push({ v, n: 1 }); }
      const spread = Math.max(...lefts) - Math.min(...lefts);
      if (groups.length < 2 || spread < 4) continue;
      const minority = Math.min(...groups.map((g) => g.n));
      const sev = spread < 6 ? 'WARN' : groups.length >= 3 || minority >= 2 ? 'FAIL' : 'WARN';
      const offs = lefts.map((v) => Math.round(v - Math.min(...lefts)));
      add(out, 'stagger', sev, box, `${rows.length} rows start at ${groups.length} different left offsets (+${offs.join(', +')}px)`, rows.map(({ q }) => q));
    }
  }

  // a grid row whose boxes hug one side and leave more than 40% of the grid empty (a split visual left at half
  // width on a tablet), and a last card stretched alone across a row that its siblings share
  function checkRows(view, first, out, vw) {
    for (const [g, r] of view) {
      if (r.width < vw * 0.5) continue;
      const c = CS(g);
      if (!/grid/.test(c.display)) continue;
      if ((c.gridTemplateColumns || '').split(/\s+/).filter((t) => /px$/.test(t)).length < 2) continue;
      if (!first(seen.rows, g, r)) continue;
      if (inFixed(g) || inScroller(g) || (g.parentElement && g.parentElement.closest('[data-ui], .ui[class*=ui-], [role="img"], [aria-hidden="true"]'))) continue;
      const cl = r.left + (parseFloat(c.paddingLeft) || 0) + (parseFloat(c.borderLeftWidth) || 0);
      const cr = r.right - (parseFloat(c.paddingRight) || 0) - (parseFloat(c.borderRightWidth) || 0);
      const cw = cr - cl; if (cw < 200) continue;
      const kids = [...g.children].map((k) => ({ k, q: k.getBoundingClientRect() }))
        .filter(({ k, q }) => q.width >= 8 && q.height >= 8 && !SKIP.has(k.tagName) && shown(k, q) && !/absolute|fixed/.test(CS(k).position));
      if (kids.length < 2) continue;
      // one row: boxes that share their height (a short copy block beside a tall picture is on the picture's row,
      // even when it starts lower)
      const rows = [];
      for (const it of kids.sort((a, b) => a.q.top - b.q.top || a.q.left - b.q.left)) {
        const row = rows.find((w) => Math.abs(w.top - it.q.top) <= 4 || Math.min(w.bottom, it.q.bottom) - Math.max(w.top, it.q.top) >= 0.5 * Math.min(w.bottom - w.top, it.q.height));
        if (row) { row.items.push(it); row.bottom = Math.max(row.bottom, it.q.bottom); } else rows.push({ top: it.q.top, bottom: it.q.bottom, items: [it] });
      }
      for (const row of rows) {
        if (!row.items.some(({ k }) => surface(k))) continue; // only rows with a card, panel or picture
        const left = Math.min(...row.items.map(({ q }) => q.left)), right = Math.max(...row.items.map(({ q }) => q.right));
        const gl = Math.max(0, left - cl), gr = Math.max(0, cr - right), empty = (gl + gr) / cw;
        if (empty <= 0.4 || Math.abs(gl - gr) <= 0.15 * cw) continue; // full enough, or centred on purpose
        const bottom = Math.max(...row.items.map(({ q }) => q.bottom));
        const k0 = row.items.find(({ k }) => surface(k)).k;
        add(out, 'row-gap', 'FAIL', k0, `fills ${Math.round((1 - empty) * 100)}% of its grid row and leaves ${Math.round(empty * 100)}% of it empty on the ${gr > gl ? 'right' : 'left'}`,
          [...row.items.map(({ q }) => q), Object.assign({ left: cl, top: row.top, width: cw, height: bottom - row.top }, { ref: true })]);
      }
      if (rows.length >= 2) {
        const last = rows[rows.length - 1], prev = rows[rows.length - 2];
        const one = last.items[0], kind = (k) => k.tagName + '.' + (k.classList[0] || '');
        const sibs = prev.items.filter(({ k }) => kind(k) === kind(one.k));
        if (last.items.length === 1 && sibs.length >= 2 && surface(one.k) && one.q.width > 1.4 * Math.max(...sibs.map(({ q }) => q.width))) {
          add(out, 'row-gap', 'FAIL', one.k, `stretched alone across the last row (${Math.round(one.q.width)}px) while the ${sibs.length} like it above are ${Math.round(Math.max(...sibs.map(({ q }) => q.width)))}px`,
            [one.q, ...sibs.map(({ q }) => Object.assign({}, R(q), { ref: true }))]);
        }
      }
    }
  }

  function collectButtons(view, out, vw, vh) {
    const looks = [];
    for (const [el, r] of view) {
      if (r.top < 0 || r.bottom > vh || r.left < -2 || r.right > vw + 2) continue;
      const real = el.matches(INTER);
      if (real) {
        if (el.parentElement && el.parentElement.closest(INTER)) continue;
        // toggles and tabs (a segmented switch, a stepper) are their own component, not a button style
        if (el.matches('[aria-pressed], [aria-selected], [role="tab"], [role="radio"], [role="switch"], [role="option"], [role="menuitemradio"]') || el.closest('[role="tablist"], [role="radiogroup"]')) continue;
        // a disclosure row (a question that opens its answer) is a row, not a button
        if ((el.matches('summary') || el.hasAttribute('aria-expanded')) && el.parentElement && r.width >= 0.6 * el.parentElement.getBoundingClientRect().width) continue;
        // the brand's link home
        const href = el.getAttribute('href');
        if (href != null && /^(#|#top|\/|\.\/|index\.html)?$/.test(href.trim()) && el.closest('header, nav, [data-nav]')) continue;
      }
      else {
        if (!LOOK_TAGS.has(el.tagName) || el.closest(INTER) || el.querySelector(INTER)) continue;
        if (el.parentElement && ownText(el.parentElement)) continue; // a highlight inside running text
        // a span or div only looks like a button inside a drawn mock (a fragment's own buttons); on the page it is a
        // label, a chip or a data bar
        if (!el.closest('[data-ui], .ui[class*=ui-], [role="img"]')) continue;
      }
      // a bar or a row: a label with its value set at the far end ("Bed ... 2 m"), not a button
      {
        const ls = deepLines(el).sort((a, b) => a.left - b.left);
        const fs = parseFloat(CS(el).fontSize) || 16;
        let gapMax = 0; for (let i = 1; i < ls.length; i++) if (Math.abs(ls[i].top - ls[i - 1].top) < ls[i].height * 0.6) gapMax = Math.max(gapMax, ls[i].left - ls[i - 1].right);
        if (gapMax > Math.max(32, 2 * fs)) continue;
      }
      if (looks.some((a) => a.contains(el))) continue;
      // a real <button> inside a drawn mock (a UI fragment) is a part of the mock: it counts on its screen, not in the
      // page's own button family
      const mock = !!(el.parentElement && el.parentElement.closest('[data-ui], .ui[class*=ui-], [role="img"], [aria-hidden="true"]'));
      const L = buttonLook(el, real && !mock); if (!L) continue;
      if (!/\p{L}/u.test(L.text)) continue; // a number (a date cell, a page number) is not a button label
      if (playCtl(el)) continue; // a film's play control is the film's own, not one of the page's button styles
      if (!real) {
        if (L.h < 30 || L.fs < 12 || L.text.length > 28) continue;
        // a button hugs its label; a selected row stretched across a list is not one
        const ls = deepLines(el); if (!ls.length) continue;
        const tw = Math.max(...ls.map((l) => l.right)) - Math.min(...ls.map((l) => l.left)); const c = CS(el);
        if (r.width > tw + (parseFloat(c.paddingLeft) || 0) + (parseFloat(c.paddingRight) || 0) + 24) continue;
      }
      looks.push(el);
      const href = real && el.getAttribute('href') != null ? (() => { try { return new URL(el.getAttribute('href'), location.href).href; } catch { return null; } })() : null;
      out.buttons.push(Object.assign({ id: idOf(el), sel: sel(el), rect: R(r), fixed: inFixed(el), href, nav: real && !!(inFixed(el) || inChrome(el)), faint: faintBox(CS(el)) }, L, { mock: mock || !real }));
      if (real && !mock) buttonExtras(el, r, out);
    }
  }

  function contrastCands(view, first, out, vw, vh) {
    for (const [el, r] of view) {
      if (!ownText(el) || !first(seen.contrast, el, r)) continue;
      const c = CS(el); const fs = parseFloat(c.fontSize) || 16; if (fs < 9) continue;
      const col = rgba(c.color); if (col.a < 0.05) continue;
      if (c.webkitTextFillColor && rgba(c.webkitTextFillColor).a < 0.05) continue; // gradient-filled type
      const ls = lines(el).filter((l) => l.top >= 0 && l.bottom <= vh && l.left >= 0 && l.right <= vw && l.width >= 4 && l.height >= 6).slice(0, 4);
      if (!ls.length) continue;
      let kind = null;
      for (const L of ls) { const u = under((L.left + L.right) / 2, (L.top + L.bottom) / 2, el); if (u.kind !== 'solid') { kind = u.kind; break; } }
      if (!kind) continue;
      const wt = parseInt(c.fontWeight, 10) || 400;
      out.contrast.push({ id: idOf(el), sel: sel(el), text: label(el), color: col, fs, large: fs >= 24 || (fs >= 18.66 && wt >= 700), kind, lines: ls.map(R) });
    }
  }

  function sectionData(out, vw, vh) {
    const S = sectionsList();
    const ext = S.map((s) => extent(s, vw));
    out.sections = S.map((s, i) => ({ i, sel: sel(s), top: ext[i] ? Math.round(ext[i].top) : null, bottom: ext[i] ? Math.round(ext[i].bottom) : null }));
    // every adjacent pair, measured now (a pinned or held section moves against the page, so the caller keeps the
    // measure taken with both edges on screen, or else the one with the seam nearest the middle of the screen)
    for (let i = 0; i + 1 < S.length; i++) {
      const A = ext[i], B = ext[i + 1]; if (!A || !B) continue;
      const gap = B.top - A.bottom;
      const on = A.bottom >= 0 && A.bottom <= vh && B.top >= 0 && B.top <= vh;
      let gA = null, gB = null;
      if (on && gap >= 6) { gA = groundAt(vw / 2, A.bottom + 2); gB = groundAt(vw / 2, B.top - 2); }
      const same = (p, q) => p === q || (/^#/.test(p || '') && /^#/.test(q || '') && cdist(rgba(p), rgba(q)) < 12);
      // at a change of ground: the space outside the band's edge against the space inside it (lopsided padding)
      let outer = null, inner = null;
      if (gA && gB && !same(gA, gB)) {
        const seam = S[i + 1].getBoundingClientRect().top, pg = hex(pageBg());
        if (seam > A.bottom + 2 && seam < B.top - 2 && same(groundAt(vw / 2, seam - 2), gA) && same(groundAt(vw / 2, seam + 2), gB)) {
          const bandB = !same(gB, pg) && same(gA, pg), bandA = !same(gA, pg) && same(gB, pg);
          if (bandB) { outer = Math.round(seam - A.bottom); inner = Math.round(B.top - seam); }
          else if (bandA) { inner = Math.round(seam - A.bottom); outer = Math.round(B.top - seam); }
        }
      }
      out.pairs.push({ i, a: sel(S[i]), b: sel(S[i + 1]), gap: Math.round(gap), top: Math.round(A.bottom), bottom: Math.round(B.top), on, off: Math.abs((A.bottom + B.top) / 2 - vh / 2), band: gA && gB ? !same(gA, gB) : false, gA, gB, outer, inner });
    }
  }

  function navInfo(vw, vh) {
    const q = [...document.querySelectorAll('header, [role="banner"], nav, [data-nav], .nav, .navbar, .site-header, .header, .topbar')];
    const cands = q.filter((e) => { const r = e.getBoundingClientRect(); return r.width > vw * 0.35 && r.height > 20 && r.top < 150 && r.bottom > 0 && r.height < vh * 0.45 && CS(e).visibility !== 'hidden'; });
    if (!cands.length) return null;
    const outer = cands.filter((e) => !cands.some((o) => o !== e && o.contains(e)));
    outer.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
    const H = outer[0]; const hr = H.getBoundingClientRect();
    const items = [...H.querySelectorAll(INTER)].filter((e) => { const r = e.getBoundingClientRect(); return shown(e, r) && r.top < hr.top + 170 && r.bottom > 0 && r.right > 0 && r.left < vw; });
    if (!items.length) return null;
    // the bar holds most of the nav's links and actions (a segmented toggle in the header is not the bar)
    const TOGGLE = '[aria-pressed], [aria-selected], [role="tab"], [role="radio"], [role="switch"], [role="option"]';
    const navItems = items.filter((i) => !i.matches(TOGGLE) && !i.closest('[role="tablist"], [role="radiogroup"]'));
    const bars = [H, ...H.querySelectorAll('*')].filter((e) => {
      if (e.matches(INTER) || e.closest(INTER)) return false;
      const r = e.getBoundingClientRect(); if (!shown(e, r)) return false;
      const k = surface(e); if (!k || k === 'media' || r.height < 32 || r.height > 180 || r.width < vw * 0.3) return false;
      const n = navItems.filter((i) => e.contains(i)).length;
      return n >= 1 && n >= navItems.length / 2;
    });
    bars.sort((a, b) => { const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect(); return rb.width * rb.height - ra.width * ra.height; });
    const bar = bars[0] || null; const br = bar ? bar.getBoundingClientRect() : null;
    const it = (e) => ({ id: idOf(e), sel: sel(e), text: label(e), rect: R(e.getBoundingClientRect()) });
    const outside = br ? items.filter((e) => { const r = e.getBoundingClientRect(); return r.left < br.left - 2 || r.right > br.right + 2 || r.top < br.top - 2 || r.bottom > br.bottom + 2; }).map(it) : [];
    const links = items.filter((e) => !buttonLook(e, true));
    const wraps = links.filter((e) => { const ls = deepLines(e); if (ls.length < 2) return false; const tops = ls.map((l) => l.top); return Math.max(...tops) - Math.min(...tops) > 0.6 * Math.min(...ls.map((l) => l.height)); }).map(it);
    // links of one list sitting on more than one row
    const byList = new Map();
    for (const e of links) { const li = e.closest('li'); const key = (li ? li.parentElement : e.parentElement); if (!byList.has(key)) byList.set(key, []); byList.get(key).push(e); }
    let rowsWrap = null;
    for (const [key, group] of byList) {
      if (group.length < 3) continue;
      const ys = []; for (const e of group) { const r = e.getBoundingClientRect(); const y = r.top + r.height / 2; if (!ys.some((v) => Math.abs(v - y) < Math.max(10, r.height * 0.5))) ys.push(y); }
      if (ys.length > 1) rowsWrap = { sel: sel(key), rows: ys.length, rect: R(key.getBoundingClientRect()) };
    }
    // where an item shows: a text link by its letters (its padding is not seen), a button or a logo by its box
    const inkRect = (e) => {
      const r = e.getBoundingClientRect(), c = CS(e);
      if (buttonLook(e, true) || rgba(c.backgroundColor).a >= 0.2 || bordered(c) || (c.boxShadow && c.boxShadow !== 'none')) return r; // its box shows
      const parts = deepLines(e).map((l) => ({ left: l.left, right: l.right }));
      for (const m of e.querySelectorAll('svg, img, picture, canvas')) { const q = m.getBoundingClientRect(); if (q.width >= 2 && shown(m, q)) parts.push({ left: q.left, right: q.right }); }
      if (!parts.length) return r;
      const l = Math.min(...parts.map((p) => p.left)), rr = Math.max(...parts.map((p) => p.right));
      return { left: l, top: r.top, width: rr - l, height: r.height };
    };
    return { sel: sel(H), id: idOf(H), fixed: inFixed(H), bar: bar ? { sel: sel(bar), rect: R(br) } : null, outside, wraps, rowsWrap, items: navItems.filter((e) => { const r = e.getBoundingClientRect(); return r.top < hr.top + 120; }).map((e) => Object.assign(it(e), { rect: R(inkRect(e)) })) };
  }

  // ------------------------------------------------ checks added in the second pass (a review, a study of fifteen sites, the
  // references check of the card kit)
  // inkBounds: where a picture draws its subject, as fractions of the picture (0..1): the loaded <img>, <video> or <canvas>
  // read at 320px on its long side. The ground is the transparent border or, on an opaque picture, the border's own flat colour (the
  // median of its outer 2px, 70% of that ring within 36 of it); what stands more than 56 off that ground (or is 80 of 255 opaque)
  // is the subject, a column or row counting from 2 such pixels. A picture with no flat border (a photograph of a scene) is its
  // whole box. null when it cannot be read (not loaded, another origin, a WebGL canvas that reads back blank)
  function inkBounds(el) {
    try {
      const nw = el.naturalWidth || el.videoWidth || el.width, nh = el.naturalHeight || el.videoHeight || el.height; if (!nw || !nh) return null;
      if (el.tagName === 'IMG' && !el.complete) return null;
      const k = Math.min(1, 320 / Math.max(nw, nh)), cw = Math.max(8, Math.round(nw * k)), ch = Math.max(8, Math.round(nh * k));
      const cv = document.createElement('canvas'); cv.width = cw; cv.height = ch;
      const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(el, 0, 0, cw, ch);
      const d = g.getImageData(0, 0, cw, ch).data, at = (xx, yy) => (yy * cw + xx) * 4;
      let any = 0; for (let q = 3; q < d.length; q += 4) if (d[q] >= 16) { any = 1; break; }
      if (!any) return null;
      const ring = []; for (let yy = 0; yy < ch; yy++) for (let xx = 0; xx < cw; xx++) if (xx < 2 || yy < 2 || xx >= cw - 2 || yy >= ch - 2) ring.push(at(xx, yy));
      const clear = ring.filter((q) => d[q + 3] < 16).length / ring.length >= 0.9;
      let med = null;
      if (!clear) {
        const ch3 = [0, 1, 2].map((c) => ring.map((q) => d[q + c]).sort((a, b) => a - b)[ring.length >> 1]); med = ch3;
        const near = ring.filter((q) => d[q + 3] >= 16 && Math.max(Math.abs(d[q] - med[0]), Math.abs(d[q + 1] - med[1]), Math.abs(d[q + 2] - med[2])) <= 36).length / ring.length;
        if (near < 0.7) return { x0: 0, y0: 0, x1: 1, y1: 1, flat: false };
      }
      const cols = new Array(cw).fill(0), rows = new Array(ch).fill(0);
      for (let yy = 0; yy < ch; yy++) for (let xx = 0; xx < cw; xx++) {
        const q = at(xx, yy); let on;
        if (clear) on = d[q + 3] >= 80;
        else on = d[q + 3] >= 16 && Math.max(Math.abs(d[q] - med[0]), Math.abs(d[q + 1] - med[1]), Math.abs(d[q + 2] - med[2])) > 56;
        if (on) { cols[xx]++; rows[yy]++; }
      }
      const first = (a) => a.findIndex((v) => v >= 2), last = (a) => { for (let q = a.length - 1; q >= 0; q--) if (a[q] >= 2) return q; return -1; };
      const x0 = first(cols), x1 = last(cols), y0 = first(rows), y1 = last(rows);
      if (x0 < 0 || y0 < 0) return null;
      return { x0: x0 / cw, x1: (x1 + 1) / cw, y0: y0 / ch, y1: (y1 + 1) / ch, flat: true };
    } catch (e) { return null; }
  }
  const DRAWN = '[data-ui], .ui[class*=ui-], [role="img"], [data-fx], [data-fx-mounted], [aria-hidden="true"]';
  const inDrawn = (el) => !!(el && el.closest && el.closest(DRAWN));
  // drawn mocks the stagger check leaves alone besides DRAWN: the ui kit's fragments and loops, a diagram, and the layout
  // kit's own windows and pieces (a chat, a diff, an inbox)
  const STAGGER_DRAWN = '.ui, [data-ui-loop], [data-m-loop], [data-diagram], [data-ly-steps], .d-win, .d-chat, .ly-piece, [class*="ui-chat"], [class*="ui-diff"]';
  // a dealt moment (moments.md): its host ([data-moment]) and the section that is or holds one; the moment's display
  // type, its scroll, pinned and enter motion belong to it (since 2.5.1 every kind deals one)
  const momentSec = (el) => {
    if (!el || !el.closest) return null;
    const m = el.closest('[data-moment][data-moment-mounted]'); if (m) return m;
    const s = sectionsList().find((x) => x.contains(el));
    return s && (s.matches('[data-moment][data-moment-mounted]') || s.querySelector('[data-moment][data-moment-mounted]')) ? s : null;
  };
  const inMoment = (el) => !!momentSec(el);
  // a film's play control (heroes.json film: a disc and its label, "Play the film"): the film's own control, only the
  // kit's marked control (.ly-play, [data-play]) in a film hero (the first section, .hero--film or holding a video or
  // a data-film control); a "Watch …" or "Play …" link elsewhere is an action like any other
  const playCtl = (el) => {
    if (!el || !el.matches('.ly-play, [data-play]') || secIndex(el) !== 0) return false;
    const h = sectionsList()[0];
    return !!(el.closest('.hero--film') || el.matches('[data-film]') || (h && h.querySelector('video, [data-film]')));
  };
  // the page's chrome: a nav, a banner, or the page's own <header> (one outside main and its sections; a section's
  // <header> is its intro, part of the page)
  const inChrome = (el, extra) => {
    if (!el || !el.closest) return false;
    if (el.closest('nav, [data-nav], [role="banner"]' + (extra ? ', ' + extra : ''))) return true;
    const h = el.closest('header'); return !!h && !(h.parentElement && h.parentElement.closest('main, section, article, [role="main"]'));
  };
  const HEADS = 'h1, h2, h3, h4, h5, h6';
  // what a section is for, by its id, class, label and heading: a price, a quote or an order is not a feature
  const EXEMPT = /quote|testimon|review|pricing|price|\bplans?\b|\border\b|\bbuy\b|checkout|faq|question|footer|contact|\bclos(e|ing)\b|cta|sign-?up|subscribe|newsletter|legal|credits?\b|\d[\d,.]*\s?(€|\$|£)|(€|\$|£)\s?\d/i;
  const PRICE = /(€|\$|£)\s?\d|\d[\d.,]*\s?(€|\$|£|EUR|USD|GBP)(?![\p{L}])/u;
  const full = (e) => String((e && (e.innerText || e.textContent)) || '').trim().replace(/\s+/g, ' ');
  const secName = (s) => { const h = s && s.querySelector('h1, h2, h3'); return s ? [s.id, typeof s.className === 'string' ? s.className : '', s.getAttribute('aria-label') || '', h ? h.textContent : ''].join(' ') : ''; };
  const sectionOf = (el) => sectionsList().find((s) => s.contains(el)) || null;
  const marquees = new WeakSet(); // running lines found by checkMarquee (their cut words are told once, there)
  const inMarquee = (el) => { for (let a = el; a && a !== document.body; a = a.parentElement) if (marquees.has(a)) return true; return false; };
  const endless = (a) => !!(a.getAnimations && a.getAnimations().some((x) => { try { return x.effect.getComputedTiming().iterations === Infinity; } catch { return false; } }));
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const told = { piece: new WeakSet(), box: new WeakSet(), btn: new WeakSet(), panel: new WeakSet() };
  Object.assign(seen, { overlap: new WeakSet(), tops: new WeakSet(), orphan: new WeakSet(), cards: new WeakSet(), frag: new WeakSet(), photo: new WeakSet(), centre: new WeakSet(), hlines: new WeakSet(), curve: new WeakSet() });
  // a side neighbour: a sibling box next to it that shares at least half its height (a column of a split or a grid)
  function sideBy(a) {
    const p = a.parentElement; if (!p) return false;
    const q = a.getBoundingClientRect();
    for (const s of p.children) {
      if (s === a || SKIP.has(s.tagName)) continue;
      const t = s.getBoundingClientRect(); if (t.width < 40 || t.height < 20 || !shown(s, t)) continue;
      if ((t.left >= q.right - 2 || t.right <= q.left + 2) && Math.min(t.bottom, q.bottom) - Math.max(t.top, q.top) >= 0.5 * Math.min(t.height, q.height)) return true;
    }
    return false;
  }
  // what paints at (x, y) between the element hit there and the text's own block: a picture, a fill, an svg or other
  // words; null when what lies over the text is transparent (a stretched link, an empty wrapper)
  function painter(top, el, x, y) {
    for (let a = top; a && a !== document.body && a !== document.documentElement && !a.contains(el); a = a.parentElement) {
      if (MEDIA.has(a.tagName) || a.tagName.toLowerCase() === 'svg') return a;
      const c = CS(a);
      if (c.backgroundImage && c.backgroundImage !== 'none') return a;
      if (rgba(c.backgroundColor).a >= 0.5) return a;
      if (ownText(a) && lines(a).some((l) => x >= l.left && x <= l.right && y >= l.top && y <= l.bottom)) return a;
    }
    return null;
  }
  // the outermost fixed (or small sticky) box an element sits in
  function barRoot(el) { let root = null; for (let a = el; a && a !== document.body && a !== document.documentElement; a = a.parentElement) { const c = CS(a); if (c.position === 'fixed' || (c.position === 'sticky' && a.getBoundingClientRect().height < innerHeight * 0.35)) root = a; } return root; }
  // one opaque (or frosted) band across the whole screen, from p up to its fixed root
  function inBand(p, root, vw) {
    for (let a = p; a; a = a.parentElement) {
      const c = CS(a), q = a.getBou