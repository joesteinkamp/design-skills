# The fusion tools

What a poster of two looks needs and the print kit beside this folder does not do: cut a figure out, bring two
sources into one tone, split a picture round its type, set 19th-century display letters, and show the two sources
becoming the poster. [references/fusion.md](../../references/fusion.md) says when to use each; this page says how.

`<kit>` is the folder above this one. Python tools run with `python3 -I` and need Pillow and NumPy; `matte.py` and
`register.py` run with `uv run`, which fetches what they need.

| Tool | What it does |
| --- | --- |
| `matte.py` | A figure out of a painting or a photograph, on transparency, with the old background pulled out of its soft edge |
| `tone.py probe` | A picture's darkest, middle and lightest tone, its chroma and the hue it leans to |
| `tone.py grade` | A picture graded into the sheet's inks that keeps part of its own colour |
| `tone.py match` | One picture's tone and temperature moved toward another's |
| `tone.py value` | Whether the hero stands off its field on a render, as two numbers |
| `split.py` | One cut-out split into the parts that pass behind the type and the parts in front of it |
| `display-type.js` | `<shaded-type>`: live display letters with a drawn shade, an inline and a second ink |
| `fonts.mjs` | 27 open-licence faces the lent looks need (display, space age, instruments, sports), fetched into the piece's folder with their licences |
| `moment.mjs` | Any page that can show itself at time t, rendered into a clip (WebM and MP4, with alpha when asked) |
| `merge.html` | The reveal: two source cards close on each other and stand up as the poster |
| `register.py` | Where a source card's picture lies on the finished poster, so the reveal can carry it across in one piece |

## Commands

```bash
# a figure, cut out (one at a time: the model takes about 10 GB while it runs)
uv run <kit>/fusion/matte.py pic/painting.jpg --out pic/figure.png --box 0.30,0.05,0.95,0.90 --pull 6

# read both sources before choosing the sheet's black and its light ink
python3 -I <kit>/fusion/tone.py probe pic/painting.jpg
python3 -I <kit>/fusion/tone.py probe pic/photograph.jpg

# the lent picture, in the sheet's inks, keeping a quarter of its own colour (ramp: shadow;mid;light in OKLCH)
python3 -I <kit>/fusion/tone.py grade pic/photograph.jpg --out pic/photograph-graded.jpg \
        --ramp "0.14 0.02 60;0.55 0.05 75;0.93 0.03 90" --keep 0.25
# or moved toward the other source's tone
python3 -I <kit>/fusion/tone.py match pic/photograph.jpg --to pic/painting.jpg --out pic/photograph-matched.jpg --amount 0.7

# after rendering: does the hero stand off its field? (boxes are fractions of the render)
python3 -I <kit>/fusion/tone.py value out/piece.png --hero 0.35,0.10,0.45,0.50 --field 0.05,0.05,0.25,0.30

# a weave: the parts of the plate behind the type, and the parts in front
python3 -I <kit>/fusion/split.py work/peony-cut.png --spec tools/peony.json --out pic/peony [--lift work/peony-lift.png --paper "#EFE6D2"]

# faces for the lent look
node <kit>/fusion/fonts.mjs list
node <kit>/fusion/fonts.mjs . abril-fatface stint-condensed          # prints the @font-face rules to paste

# the reveal: card A and card B become the poster, clear outside the cards
uv run <kit>/fusion/register.py out/piece.png cards/a.png cards/b.png          # prints lock=b S=0.80,0.17,0.04 (or "no lock")
node <kit>/fusion/moment.mjs <kit>/fusion/merge.html --out out/merge --w 1000 --h 640 --dur 2.4 --alpha \
     --set a=$PWD/cards/a.png --set b=$PWD/cards/b.png --set poster=$PWD/out/piece.png \
     --set A=110,170,360 --set B=530,170,360 --set P=275,16,450,600 --set lock=b --set S=0.80,0.17,0.04
```

The stage is `--w` by `--h` CSS px (rendered at `--scale` 2). `A` and `B` are the two cards' slots (left, top, side)
and `P` the poster's box (left, top, width, height), all in stage px: lay them out for where the clip will sit.
`--set only=a`, `only=ab` and `only=poster` draw the stills that sit before and after the clip with the same geometry.
Size the card files at twice their slot and the poster at twice its box before rendering, so nothing is scaled by
more than a half in one step.

The move's defaults are the ones the motion judges passed: `move=0.35` (the rectangle and the poster's travel on one
curve, `ease=0.3,0.1,0.2,1`), `seam=0.2` (both cards gone while the move is still fast), `shutter=0.35`, and a locked
card wiped from its inner edge (`lockfx=wipe`; `fade` read as a double exposure). Two checks after every render:
frame 0 is the two-card still to the pixel, and `register.py`'s `s` for the locked card is between 0.6 and 0.95 with
the card wholly inside the poster (crop that card from inside the poster's own crop of its source; at `s` = slot /
poster width, 0.8 for 360 and 450, the picture slides into place without changing size). A card wider than the poster
leaves bare corners in the rectangle as it goes. Save the card and poster files in sRGB with no colour profile
(a museum scan often carries one): the browser converts a tagged file and an image library pastes it raw, so frame 0
and the still stop matching (by 28 levels on one plate), and an edit that ignores PNG profiles jumps at the cut.

## A page of your own for `moment.mjs`

Any HTML page works when it defines `window.seek(t)` (draw the frame for t seconds) and, if it loads pictures,
`window.ready` (a promise). Build the frame from t alone, never from a running animation or a timer, so frame 31
is the same picture every time it is rendered. `--set key=value` reaches the page as its query string.

```html
<script>
  window.ready = Promise.all([...document.images].map((im) => im.decode()));
  window.seek = (t) => { document.body.style.setProperty('--p', Math.min(1, t / 0.5)); };
</script>
```

`moment.mjs` prints the largest change between neighbouring frames and the frame the picture comes to rest on. A
move's own frames lead that list; a lone spike after it is a jump, so open those two frames at full size.

## What each tool is not

- `matte.py` cuts; it does not relight. A figure lit from the left stays lit from the left on the new sheet.
- `tone.py match` moves tone and temperature. It cannot make a photograph belong inside a painting's room, and
  fusion.md says not to try.
- `merge.html` is the reveal for any two cards and a poster. A fusion whose hinge can be seen moving (rain that
  falls, a curve that draws on) can have a page of its own; keep it to one move.
- `register.py` finds a picture that was scaled and moved. A picture that was bent, redrawn or cut into parts fits
  nothing; the reveal then runs without a lock, which still works.
