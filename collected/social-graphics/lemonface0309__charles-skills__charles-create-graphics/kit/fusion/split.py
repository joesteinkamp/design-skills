"""Split one cut-out into the parts that pass BEHIND the type and the parts that stand IN FRONT of it, for a weave.

    python3 -I <kit>/fusion/split.py <cut.png> --spec <spec.json> --out <dir>/pic/<name> [--lift <lift.png>] [--paper "#EFE6D2"]

<cut.png> is the subject on transparency (`print.mjs plate --mode cut`, or matte.py). The page then stacks, bottom to
top: <name>-back.png, the type, <name>-front.png. One copy of the type, and every seam between a front and a back part
falls where the spec's polygons put it: draw them so each seam crosses bare sheet or runs along a stem, never
through a petal or a face.

spec.json, all in fractions of the picture (read them off `print.mjs grid`):
  {"back":  [[[x, y], [x, y], ...], ...],     polygons: everything inside one goes BEHIND the type; the rest stays in front
   "erase": [[x, y, w, h], ...],              boxes cleared altogether (a plate number, a stray scrap)
   "holes": [[x, y], ...]}                    seeds on enclosed paper the cut filled in (the gap inside a loop of stem):
                                              the pale region round each seed is cleared. Pass --lift with these:
                                              the paper is only pale on the lifted plate

Writes <name>-front.png and <name>-back.png (RGBA, the same size as the cut, so both take the same position on the
page) and <name>-matte.png. With --lift (the same plate from `plate --mode lift`, for a light sheet where the plate
is multiplied into the paper) it also writes <name>-front-lift.png and <name>-back-lift.png (white outside their
part) and <name>-front-knock.png and <name>-back-knock.png: each part's filled outline in the paper colour, 2 px
inside its edge, to lay under the lifted part so the type under it does not show through.

Why split the picture, not the type: two copies of a glyph with one clipped by hand leave a seam on the letter and
double its ink where they overlap; splitting the plate keeps the type whole and puts every seam on the sheet."""
import argparse, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cut'); ap.add_argument('--spec', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--lift'); ap.add_argument('--paper', default='#EFE6D2')
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    cut = Image.open(a.cut).convert('RGBA'); W, H = cut.size
    al = cut.getchannel('A'); d = ImageDraw.Draw(al)
    for x, y, w, h in spec.get('erase', []): d.rectangle([x * W, y * H, (x + w) * W, (y + h) * H], fill=0)
    if spec.get('holes'):
        src = Image.open(a.lift).convert('RGB').resize((W, H)) if a.lift else cut.convert('RGB')
        near = Image.fromarray(((np.asarray(src).min(axis=2) > 236) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
        for x, y in spec['holes']:
            if near.getpixel((int(x * W), int(y * H))) == 0: print(f'PROBLEM: the seed {x},{y} is not on pale paper; move it'); continue
            m = near.copy(); ImageDraw.floodfill(m, (int(x * W), int(y * H)), 128)
            hole = Image.fromarray(((np.asarray(m) == 128) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
            al = Image.fromarray(np.where(np.asarray(hole) > 0, 0, np.asarray(al)).astype(np.uint8))
    back = Image.new('L', (W, H), 0); bd = ImageDraw.Draw(back)
    for poly in spec.get('back', []): bd.polygon([(x * W, y * H) for x, y in poly], fill=255)
    back = back.filter(ImageFilter.GaussianBlur(0.8))                       # a seam one soft pixel wide, never a stair
    A = np.asarray(al, np.float32) / 255; B = np.asarray(back, np.float32) / 255
    rgb = np.asarray(cut.convert('RGB'))
    def part(mask, name):
        Image.fromarray(np.dstack([rgb, (A * mask * 255).astype(np.uint8)]), 'RGBA').save(f'{a.out}-{name}.png')
        return 100 * float((A * mask > 0.5).sum()) / max(1.0, float((A > 0.5).sum()))
    f, b = part(1 - B, 'front'), part(B, 'back')
    al.save(f'{a.out}-matte.png')
    print(f'wrote {a.out}-front.png ({f:.0f}% of the subject) and {a.out}-back.png ({b:.0f}%), {W} x {H}')
    if f < 15 or b < 15: print('PROBLEM: one side of the weave is under 15% of the subject: at phone size it reads as the picture simply lying over (or under) the type')
    if a.lift:
        lift = np.asarray(Image.open(a.lift).convert('RGB').resize((W, H), Image.LANCZOS), np.float32)
        soft = np.asarray(al.filter(ImageFilter.MaxFilter(7)), np.float32) / 255       # keep the plate's own soft edge
        pc = tuple(int(a.paper[i:i + 2], 16) for i in (1, 3, 5))
        for mask, name in ((1 - B, 'front'), (B, 'back')):
            m = (soft * mask)[..., None]
            Image.fromarray((lift * m + 255 * (1 - m)).astype(np.uint8)).save(f'{a.out}-{name}-lift.png')
            ka = Image.fromarray((A * mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
            k = Image.new('RGBA', (W, H), pc + (0,)); k.putalpha(ka); k.save(f'{a.out}-{name}-knock.png')
        print(f'wrote the lifted parts and their knock-outs in {a.paper}')


if __name__ == '__main__':
    main()
