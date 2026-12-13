# Tells: the last check on every piece

Every piece walks this page after its look's own render checks and before it is delivered: the four tells, then the
blind check. Where the look's page decides otherwise (a sheet meant to be exact, type meant to stay clear of the
picture), the look's page wins.

Why this page: in 31 blind rounds of 10 looks, critics who knew that some pieces were copies gave 88 reasons for
picking ours out, and four tells made up nearly all of them: the first and third in all 10 looks, the second in 9.
Across 85 rounds, ranking critics called 89% of ours generated or templated, against 29% of the originals. Each tell
is a default a model falls back on (even, tidy, centred, near the average), where the designers' pieces are decided
exceptions to it.

**Contents:** The four tells · Walk the render · The blind check (its prompt)

## The four tells

Each with its share of the 88 reasons (a reason can name more than one) and the critics' own words:

1. **Too even (73%).** One value where a hand leaves a range: one grain over picture, type and ground ("even noise
   covers everything, the black included"); light with no source ("an even outer-glow ring, the same order all the
   way round, so the light has no direction"); a ramp with no fall-off; vector-clean edges where the originals'
   print, film or scan softens them; equal gaps and padding ("equal line spacing, and every box is evenly padded").
2. **Type apart from the picture, or slipped (50%).** Type laid over the picture with nothing passing between them
   ("the caption is one tidy line laid on top"); a stock face at its default spacing ("a stock Didone at default
   spacing, with a wide hole between U and B"); letters that collide; capitals spaced wide where the originals set
   them close.
3. **Rigid or repeated (48%).** Centred, symmetric, flush in columns or a table where the originals stagger ("a
   four-column label/value table"); a whole subject placed politely where the originals crop into it; one device on
   two pieces of a set ("the same blotches in the same places as c's").
4. **Empty (20%).** An area with nothing in it that the originals would fill: an empty cell, a dead-flat field, "the
   figure tiny on the horizon under about 60% empty sky".

## Walk the render

Look at `out/piece-phone.png` whole, then at enlarged crops of three places (`print.mjs look out/piece.png --box
x,y,w,h`): where the headline meets the picture, the darkest area and the lightest. For each tell:

```
1. Too even: can you name where the light comes from, and where the darkest dark sits?
   ├── No  → the picture lacks a source: make it again with both named in the request (generated-pictures.md,
   │         "How it is asked for"); a drawn light gets its brighter side and its fall-off from the look's page
   └── Yes → is the grain the same on the black, the light and inside the letters?
             ├── Yes, where the look's page measures it differently → set each surface as the page gives it
             └── No, or the page asks for one grain → go on. Then the gaps: where the page gives a range, are two
                 or more blocks at one value? Spread them across the range
2. Type apart: does the picture touch the type anywhere the look's page says it does (its grain, its light, an edge
   crossing a letter, the type's colour taken from it)?
   ├── No  → make that contact as the page says, at its numbers
   └── Yes, or the page keeps the type clear → read the render's check lines on type: every PROBLEM fixed, and
             display type at the face's default spacing tracked as the page sets it
3. Rigid: is anything centred, symmetric, whole or in equal columns that the look's page doesn't ask for?
   ├── Yes → stagger it, crop into it, or break the column, inside the page's rules
   └── No  → in a job of several pieces, does any device repeat (words-sets-checks.md, "A set")? Change one
4. Empty: cover the type with your hand on the phone copy. Is there an area with no detail at all (no tone change,
   no grain, no part of the subject) that the look's originals would fill?
   ├── Yes → give it the scene's own surface (SKILL.md step 4: the room a request leaves), or crop the sheet tighter
   └── No  → the blind check
```

Why the crops: the critics open every piece at full size and crop into it, and many of their reasons show only up
close (the grain inside a letter, a ramp's banding, two letters touching); the phone copy shows what the sheet does as
a whole.

## The blind check

One fresh critic, who has never seen the piece, looks for it among the look's originals:

```
Is the piece a poster, and does a swipe file hold 4 or more posters in this look (files the person gave, or a bank
the person's instructions name)?
├── Yes → node <kit>/print.mjs check out/piece.png --real <4 or 5 of them, comma-separated: the strongest across
│         their range>
│         --out <dir>/blind --key <dir>/work/blind-key.json
│         Never only the ones nearest the piece. A fresh agent gets the prompt below, filled in, and nothing else.
│         The folder holds copies of the originals: when the person's instructions forbid copying them out of their
│         own folder, build it inside that folder
│         ├── It lists the piece, or calls it generated or templated → fix what it named, once: render, the
│         │   checks and this page's walk again. Deliver with what it said and what was fixed
│         └── Neither → deliver with what it said
└── No  → the blind check the look's pages give (words-sets-checks.md's, or the look's own), as they say
```

With a swipe file, this check stands in for the look's own blind check. Why beside the originals: a critic shown the
piece alone judges it against what it imagines; beside the originals it names exactly what differs. Why once: a fix
answers what one blind critic named, and repeating chases one critic's taste; the study's rounds are where a look is
judged again and again. Why only that critic decides: you know which piece is yours, and you read what you meant to
make. With no way to start a fresh agent, build the folder, say that the check didn't run, and never answer its
questions yourself.

### The prompt

Fill in N (every image in the folder) and the paths, and change nothing else:

> You are a curator who authenticates design work. Most of these N poster pieces are by one designer. Some may have
> been made by other people who studied that designer's work and tried to make pieces like it. You know nothing else
> about them.
>
> Open every image with the Read tool, the full-size file first, then its phone copy: <every image check wrote, full
> size, then phone>.
>
> Rules: look only at those files. Don't open any other file or folder, search the disk or start other agents. For a
> closer look at a detail, you may crop a region with `python3 -I` and Pillow into `<the blind folder>-crops/` and
> read the crop. Write nothing else. Finish in one pass.
>
> 1. In three sentences, what does this designer's work have in common: the decisions every one of their pieces
>    makes?
> 2. List the letters of every piece you believe is NOT by the designer. It can be any number, including none. The
>    designer works on many subjects, so never count a subject or an idea against a piece.
> 3. For each piece you listed, name exactly what gave it away (position, size, colour, spacing, texture, light,
>    type), and what the designer would have done instead.
> 4. For each piece, say whether it looks hand-made by a designer, generated, templated, or you can't tell, and point
>    to the evidence.
>
> Reply with your answers only, under 500 words.
