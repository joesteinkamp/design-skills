# /// script
# requires-python = ">=3.10"
# dependencies = ["opencv-python-headless", "numpy", "pillow"]
# ///
"""Find where a source card's picture lies on the finished poster, so the reveal can carry it across in place.

    uv run <kit>/fusion/register.py <poster.png> <card-a.png> [<card-b.png>] [--json out/lock.json]

For each card it matches the card's picture against the poster (SIFT features, a similarity fitted by RANSAC) and
prints the fit as merge.html wants it: `lock=<a|b>` and `S=s,tx,ty`, where poster = s * card + (tx, ty) with the card
measured in card widths and the poster in poster widths. With two cards it names the one that fits better.

A fit is only trusted with 20 matched points or more, no turn (under 2 degrees) and a scale between 0.2 and 5. A
card whose picture was bent, redrawn or is not in the poster (a type specimen, a made-up example of a style) fits
nothing, and the reveal then runs without a lock. A graded or lifted picture still fits: the forms are the same.

Between two trusted fits it prefers the one that keeps the crop rule (fusion.md, "The reveal"): the card's square
wholly inside the poster at 0.6 to 0.95 of its width. A card you MADE from the poster's own parts (an instrument
panel, the poster's lettering) can match more points than the picture card and still be the wrong lock; the rule
picks the picture. `--lock a|b` overrides. It warns when the lock it prints breaks the rule."""
import argparse, json, math
import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def gray(path, longest=1600):
    im = Image.open(path).convert('L')
    k = min(1.0, longest / max(im.size))
    if k < 1: im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return np.asarray(im), im.size


def fit(poster, card):
    (pg, (pw, _)), (cg, (cw, _)) = gray(poster), gray(card)
    sift = cv2.SIFT_create(nfeatures=6000)
    kp, dp = sift.detectAndCompute(pg, None); kc, dc = sift.detectAndCompute(cg, None)
    if dp is None or dc is None or len(kp) < 8 or len(kc) < 8: return None
    pairs = cv2.BFMatcher(cv2.NORM_L2).knnMatch(dc, dp, k=2)
    good = [m for m, n in (p for p in pairs if len(p) == 2) if m.distance < 0.72 * n.distance]
    if len(good) < 8: return {'inliers': 0, 'matches': len(good)}
    src = np.float32([kc[m.queryIdx].pt for m in good]); dst = np.float32([kp[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=5000, confidence=0.995)
    if M is None: return {'inliers': 0, 'matches': len(good)}
    a, b = M[0, 0], M[1, 0]
    scale, turn = math.hypot(a, b), math.degrees(math.atan2(b, a))
    return {'inliers': int(inl.sum()), 'matches': len(good), 'turn': round(turn, 2),
            's': round(scale * cw / pw, 5), 'tx': round(float(M[0, 2]) / pw, 5), 'ty': round(float(M[1, 2]) / pw, 5)}


def inside(f, aspect=4 / 3, slack=0.02):
    """The card's square lies wholly inside the poster, at 0.6 to 0.95 of its width (the crop rule)."""
    s, tx, ty = f['s'], f['tx'], f['ty']
    return 0.6 <= s <= 0.95 and tx >= -slack and ty >= -slack and tx + s <= 1 + slack and ty + s <= aspect + slack


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('poster'); ap.add_argument('cards', nargs='+'); ap.add_argument('--json')
    ap.add_argument('--lock', choices=['a', 'b'], help='take this card as the lock if its fit is trusted, whatever the other scores')
    a = ap.parse_args()
    pw, ph = Image.open(a.poster).size; aspect = ph / pw
    out, trusted = {}, []
    for key, card in zip('ab', a.cards):
        f = fit(a.poster, card); out[key] = f
        ok = bool(f and f.get('inliers', 0) >= 20 and abs(f['turn']) < 2 and 0.2 < f['s'] < 5)
        if ok: f['inside'] = inside(f, aspect); trusted.append(key)
        print(f'card {key}: ' + (f"{f['inliers']} of {f['matches']} matched points fit; the card is {f['s']:.3f} poster widths wide, at {f['tx']:.3f}, {f['ty']:.3f}; turned {f['turn']} degrees"
                                 + ('' if not ok else ('; inside the poster' if f['inside'] else '; NOT inside the poster at 0.6-0.95 of its width'))
                                 if f and f.get('inliers') else 'no fit') + ('' if ok else '  (not trusted)'))
    best = None
    if a.lock and a.lock in trusted: best = a.lock
    elif trusted: best = max(trusted, key=lambda k: (out[k]['inside'], out[k]['inliers'] / max(out[k]['matches'], 1) > 0.5, out[k]['inliers']))
    if best:
        f = out[best]; out['lock'] = best; out['S'] = [f['s'], f['tx'], f['ty']]
        print(f"lock={best} S={f['s']},{f['tx']},{f['ty']}")
        if not f['inside']:
            print('warning: the locked card breaks the crop rule (its square must lie wholly inside the poster at 0.6 to 0.95 of '
                  'its width); recrop it from inside the poster, or the reveal shows bare corners while it leaves')
    else:
        out['lock'] = None; print('no lock: neither card\'s picture was found in the poster. The reveal runs without one')
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
