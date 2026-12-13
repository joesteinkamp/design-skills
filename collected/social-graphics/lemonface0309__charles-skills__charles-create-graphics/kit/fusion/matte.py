# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = ["torch", "torchvision", "transformers<5", "timm", "kornia", "einops", "pillow", "numpy"]
# ///
"""Cut a figure out of a painting or a photograph: a soft matte, and the figure on transparency with clean edges.

    uv run <kit>/fusion/matte.py <picture> --out <dir>/pic/figure.png [--box x0,y0,x1,y1] [--matte <dir>/pic/matte.png]
                                 [--pull 6] [--choke 0] [--feather 0] [--floor 0.04]

The matte comes from BiRefNet's matting model (MIT licence; the weights download once, about 900 MB, and need about
10 GB of memory while it runs: run one at a time). `--box` is the part of the picture the model sees, as fractions:
give it the figure with a little room, so the figure is large in the model's 1024 px view. The figure keeps the
picture's full resolution.

A matte alone leaves the old background's colour in the figure's soft edge: a pale wall becomes a pale fringe on a
dark sheet. `--pull N` replaces the colour of every partly clear pixel with colour pulled outward from the figure's
solid inside, over N px (6 suits a figure 2000 px tall; 0 turns it off). `--choke` moves the edge in by that many px
first, `--feather` softens it, `--floor` clears matte values under it (specks of background the model half kept).

Check the cut on the sheet's own colour before composing: `print.mjs look` on the head, the hands and any thin part
(a jug's lip, a stem), at full size."""
import argparse
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
REV = 'eccde0a8cbdce7ac5fecfeb06340fe7b949e85d9'      # ZhengPeng7/BiRefNet-matting, pinned so every machine cuts the same edge


def birefnet(crop):
    import torch, torch.nn.functional as F
    from transformers import AutoModelForImageSegmentation
    dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
    model = AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet-matting', revision=REV, trust_remote_code=True).to(dev).eval()
    x = torch.from_numpy(np.asarray(crop)).float().div(255).permute(2, 0, 1)[None].to(dev)
    mean = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1); std = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)
    xs = F.interpolate(x, size=(1024, 1024), mode='bilinear', antialias=True, align_corners=False)
    with torch.no_grad():
        y = model((xs - mean) / std)[-1].sigmoid().float()
    return F.interpolate(y, size=(crop.height, crop.width), mode='bilinear', align_corners=False).clamp(0, 1)[0, 0].cpu().numpy()


def pull_colour(rgb, a, radius):
    """Colour for the soft edge, taken from the solid inside: a normalised blur of the solid pixels, grown outward."""
    solid = (a > 0.96).astype(np.float32)
    out = rgb.copy(); known = solid.copy()
    for r in (max(1, radius // 3), max(2, radius * 2 // 3), radius, radius * 2):
        w = Image.fromarray((known * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
        wn = np.asarray(w, np.float32) / 255
        acc = np.stack([np.asarray(Image.fromarray((out[..., c] * known).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) for c in range(3)], -1)
        fill = acc / np.maximum(wn[..., None], 1e-4)
        take = (known < 0.5) & (wn > 0.02)
        out[take] = fill[take]; known = np.maximum(known, take.astype(np.float32))
    edge = (a < 0.96)[..., None]
    return np.where(edge, out, rgb)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('picture'); ap.add_argument('--out', required=True); ap.add_argument('--matte'); ap.add_argument('--box')
    ap.add_argument('--pull', type=int, default=6); ap.add_argument('--choke', type=float, default=0); ap.add_argument('--feather', type=float, default=0)
    ap.add_argument('--floor', type=float, default=0.04)
    a = ap.parse_args()
    im = Image.open(a.picture).convert('RGB'); W, H = im.size
    box = [float(v) for v in a.box.split(',')] if a.box else [0, 0, 1, 1]
    bx = (round(box[0] * W), round(box[1] * H), round(box[2] * W), round(box[3] * H))
    crop = im.crop(bx)
    m = birefnet(crop)
    m = np.where(m < a.floor, 0, m)
    mi = Image.fromarray((m * 255).astype(np.uint8))
    if a.choke > 0: mi = mi.filter(ImageFilter.MinFilter(int(a.choke) * 2 + 1))
    if a.feather > 0: mi = mi.filter(ImageFilter.GaussianBlur(a.feather))
    m = np.asarray(mi, np.float32) / 255
    rgb = np.asarray(crop, np.float32)
    if a.pull > 0: rgb = pull_colour(rgb, m, a.pull)
    cut = Image.fromarray(np.dstack([rgb, m * 255]).astype(np.uint8), 'RGBA')
    full = Image.new('RGBA', (W, H), (0, 0, 0, 0)); full.paste(cut, (bx[0], bx[1]))
    ys, xs = np.where(np.asarray(full.getchannel('A')) > 8)
    if len(ys):
        pad = 4; trim = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(W, xs.max() + pad + 1), min(H, ys.max() + pad + 1))
        full.crop(trim).save(a.out)
        print(f'figure {a.out}: {trim[2] - trim[0]} x {trim[3] - trim[1]} px, at {trim[0]},{trim[1]} of the {W} x {H} picture; {100 * (m > 0.5).mean():.0f}% of the box is figure')
    else:
        print('PROBLEM: the matte is empty. Give --box the figure with a little room')
    if a.matte:
        fm = Image.new('L', (W, H), 0); fm.paste(mi, (bx[0], bx[1])); fm.save(a.matte); print('matte', a.matte)


if __name__ == '__main__':
    main()
