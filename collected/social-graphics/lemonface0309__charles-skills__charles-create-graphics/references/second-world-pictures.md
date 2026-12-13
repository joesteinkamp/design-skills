# Second world: the pictures

The image model makes this look's picture.

Two pictures make the sheet's page: a travel photograph, and the page an image editor makes from it, the photograph
cut along its own lowest row of things above bare cream paper with a tiny pen person drawn on the paper. Read this
at steps 2 and 3 of [second-world.md](second-world.md). The tool is `<style>/second-world.py` (python3 with Pillow
and NumPy; `<style>` is the skill's `style/second-world/` folder).

**Contents:** Where they come from · Who makes what · What each picture must be · The briefs · Repairs · How to tell
it worked · The fallback

## Where they come from

1. **Their own travel photograph first** (generated-pictures.md, "When"): it is the photograph. Stage it (step 3),
   have the editor make the page from it, and say so when delivering.
2. **Otherwise the image model makes both,** the photograph by an image model and the page by its editor (the
   originals are their makers' own travel photographs, turned into pages by an image editor), and the line that
   delivers the piece says so. A real place may be shown; never a real person, and the drawn person is nobody.
3. **No image model, no credit, or a request refused on 3 tries:** the fallback, at the end of this page.

## Who makes what

- **The image model makes the photograph:** the place, its row of dark things across the bottom, the camera, the
  light and a phone's colour.
- **Its editor makes the page:** the photograph cut along the row's own outline, and the tiny pen person on the
  paper. Both are the editor's because the set's own pages were made that way.
- **second-world.py makes the rest:** `photo` writes the photograph's request, adding the snapshot's words and the
  frame's size; `stage` lays the photograph across the top of cream paper for the editor; `world` writes the page's
  request; `read` measures the page against the set; `erase` paints a stray word or mark back to bare paper; `fix`
  grades the photograph's darks and colour back to a phone's, and gives the paper the set's cream and fibre and the
  pen the set's warm black. The caption is live type on the sheet, never in the picture.

## What each picture must be

- **The photograph: a place seen from a viewpoint, its row of dark, uneven things whole across the bottom of the
  frame** (step 1's row), standing in view with its feet and gaps. Eye height or a raised viewpoint looking out, or
  low looking up at a landmark; a normal lens (a long one for a bridge receding); a horizon, when there is one,
  high, 0.1 to 0.2 of the sheet down. Why: the editor cuts along the row's lower outline, and a row the frame cuts
  through comes back as an invented or straight edge.
- **In the originals' light:** low warm sun or a hazy sunset glow with the sun itself out of frame or veiled (3 of
  5), or clear sunny daylight (1). Never flat grey overcast: it was caught. Where the place has near trees, their
  shade may hang into a top corner as a near-black silhouette (3 of 5); never leaves or a lit sprig added to frame
  it (caught twice).
- **An ordinary phone snapshot, never a postcard:** shade that goes near-black (the darkest 2% at L 0.09 to 0.15),
  colour as a phone records it (the most colourful 5% at chroma 0.08 to 0.12), sharp, with no grain, HDR, sun star
  or lens flare. Image models open the shadows and heat the colour anyway; `fix` grades them back (step 4).
- **In the shape `photo` asks for:** the sheet's width by T of its height, so it covers the sheet down to the cut.
- **The page: the staged photograph, cut and drawn on by an image editor** at the size `world` asks for. Above the
  cut it keeps the photograph exactly; the cut follows E; on the paper, only the person and their prop, by step
  3's rules.

## The briefs

Each asks for the plain scene in plain words, never this look's name, a poster or a layout. `photo` and `world`
write each request into `<dir>/pic/specs.json` (for GPT Image 2.6 and its editor, about $0.25 and $0.20); send it
with this session's image model. A second try goes under a new name (`--name photo2`, `--name world2`), so the
first is kept.

- **The photograph** (`photo --prompt`): "A colour travel photograph of <the place>, <the camera>, <the light>.
  <The dark row> runs across the whole bottom of the frame." `photo` adds the rest word for word, and the frame's
  size: "An ordinary phone snapshot a visitor took from where they stood, not a postcard or a stock photograph:
  natural colours as a phone records them, real light, shadows that go truly dark where the light doesn't reach, a
  clean smooth sky, everything sharp, no HDR, no film grain, no filter, no vignette, no sun star and no lens flare.
  No leaves or branches tucked into the corners to frame it. Nobody close to the camera. No text, no signs, no
  watermark, no border."
- **The page** (`world --edge "<E>" --act "<A>"`, on the staged page): it tells the editor the page is a colour
  photograph across the top and flat blank warm cream paper below, then asks for three things. The photograph's
  lower edge cut along E "like a print trimmed with small sharp scissors around that outline: one crisp clean edge
  that goes in and out with every shape along it (each bush, rock, tuft, trunk, post or pier), never a straight
  line for more than a tenth of the page's width, with no fade, no torn fibres, no white border and no shadow under
  it", everything above it kept exactly. A drawn on the paper "as a quick, sure sketch with one thin warm-black
  felt-tip pen": a tiny person in outline, the clothes the colour of the paper, solid black only where A asks for
  it, the prop's line starting exactly on the photograph's edge, no shading, fills or shadow, the drawing reaching
  down to about 78% of the page's height. And the rest of the paper left empty: no words, letters, numbers or
  signature, no border, no other marks. A says which small part is solid black, if any (step 3).

An example that worked: the photograph of a finished sheet (GPT Image 2.6, quality high). Read it for how the slots
fill, not as a template to copy word for word:

> A colour travel photograph of a row of eight tall slender cypress trees standing along the rounded top of a hill
> in the Val d'Orcia in Tuscany, taken with a normal lens from low on the slope below, looking up: the hilltop is a
> low dome, its crest highest in the middle of the frame and curving down toward both sides, and the trees stand
> along it from one side of the frame to the other, the middle ones standing highest, against the open sky; golden
> hour: the low warm sun is out of frame to the left behind the hill, the whole lower sky glowing deep gold and
> orange right down to the crest and deepening to clear blue above, warm light along the left edge of every tree,
> the rest of each tree, the crest and the slope in deep shade, almost silhouettes. The dark crest of the hill,
> thick with tufts of long grass and low bushes around the trunks' feet, runs across the whole bottom of the frame.

Its page's E named the crest's shape and heights ("highest in the middle of the page, about 58% of the way down,
just under the feet of the middle cypresses, and curves down to about 64% at the left and right edges ... in and
out around every tuft and bush"), and its A carried every trunk on below the edge as an umbrella's shaft with a
crook handle, the one long shaft held by a tiny man in a flat cap.

## Repairs

- **The cut comes back straight or level** along a ground line under the row (a hill's crest under trunks, a lawn
  under stones, a hedge). Ask again naming things at different heights along the row, and that the cut goes in and
  out around each. If it keeps coming back straight, give the editor the photograph itself:
  `world <dir>/pic/photo.png --raw` lays out the page on its own, may reframe the photograph, and can ignore the
  heights asked.
- **The row stands on a wide band of ground** (photographs often leave a quarter of their height of slope or lawn
  under it, and the editor levels the cut there). Stage it with a lower `--to` and `--focus 0`, which keeps the top
  and trims the ground off the bottom; never trim the row's feet.
- **The person comes back too big.** The editor draws people taller than the request asks, up to 1.4 times.
  Measure them at the 3x crop; over 11% of the short side, ask again with A giving their height as a smaller share
  of the page's height than the request's own.
- **The prop's line runs far across the photograph,** or the editor keeps near trees over the cut: ask again with
  the line "starting exactly on the photograph's edge".
- **Writing or a stray mark on the paper** (a word, a grey smudge under the feet):
  `erase <page> --box x0,y0,x1,y1` paints it back to bare paper with the paper's own tooth.
- **A pale sky or wall meets the paper along the cut:** `read` and `fix` can lose the edge there (one page read a
  spread of 0.034 that was 0.018). Choose a dark row (step 1); if a page keeps one, check the cut by eye at 3x.
- **The photograph reads as a postcard or a stock photograph** at phone size, after `fix`: make it again. Critics
  who called our sheets generated on 7 Dec named "a graded postcard" in one round and "pristine stock photos" in
  another.

## How to tell it worked

`read` prints no `PROBLEM` on the page you kept, or only those you name as misreadings. At phone size the
photograph stops along its own row about halfway down, bare cream paper fills the rest, and the tiny person and
what they do read at once; at 3x the person is in outline, the prop's line starts on the edge, and the paper holds
nothing else.

## The fallback

No image model, no credit, or a request refused on 3 tries: say so in one line and ask for a picture they may use.
No tool here cuts the photograph along its row or draws the person, so a travel photograph alone is not the page:
a page they made from one (a print trimmed along its row, laid on cream paper, the person drawn in pen, then
scanned) can be `world.png`, and `read`, `erase` and `fix` take it from there. Never a cut or a person made in code
and called the page. (Untested until a run uses it.)
