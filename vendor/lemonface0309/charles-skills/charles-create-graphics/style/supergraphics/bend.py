"""The bend: a band of flat parallel stripes that runs in from one edge of the sheet, turns once with a mitre and
runs off another (the racing stripe, the stripe round a sleeve). Writes an SVG to lay over the sheet as one flat-ink
layer.

  python3 <style>/bend.py --path "-80,1336 470,1336 1340,727" --stripe 50 \
      --colors "#f4c23e,#f29b2e,#ec6f2a,#da4a2b,#b8302f,#7c2433" --out <dir>/pic/bend.svg

--w, --h     the sheet in px (default 1240 x 1754); every coordinate is in sheet px
--path       "x,y x,y x,y": the band's centre line, its two ends OFF the sheet
--stripe     one stripe's width; --gap paper between stripes (default 0)
--colors     the stripes; the first is on the left of the direction of travel (the top one for a band running right)
--bleed      px the picture reaches past the sheet on every side (default 8): place it at -8 px, the sheet plus 16 px
             each way (class="device" in super.css), so a layer printed a hair off register never uncovers paper at an edge

It prints the band's thickness as a share of the sheet's width, the turn at each corner, and a PROBLEM when an end of
the band shows inside the sheet.
"""
import argparse
import math


def offset_polyline(pts, d):
    """Offset a polyline by d (positive = left of travel), with mitred joints."""
    out, n = [], len(pts)
    for i in range(n):
        if i in (0, n - 1):
            p, q = (pts[0], pts[1]) if i == 0 else (pts[i - 1], pts[i])
            dx, dy = q[0] - p[0], q[1] - p[1]
            l = math.hypot(dx, dy)
            out.append((pts[i][0] + dy / l * d, pts[i][1] - dx / l * d))
        else:
            ax, ay = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            bx, by = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            la, lb = math.hypot(ax, ay), math.hypot(bx, by)
            n1, n2 = (ay / la, -ax / la), (by / lb, -bx / lb)
            mx, my = n1[0] + n2[0], n1[1] + n2[1]
            lm = math.hypot(mx, my)
            mx, my = mx / lm, my / lm
            cos_half = mx * n1[0] + my * n1[1]
            out.append((pts[i][0] + mx * d / cos_half, pts[i][1] + my * d / cos_half))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--w', type=float, default=1240)
    ap.add_argument('--h', type=float, default=1754)
    ap.add_argument('--path', required=True)
    ap.add_argument('--stripe', type=float, default=50)
    ap.add_argument('--gap', type=float, default=0)
    ap.add_argument('--colors', required=True)
    ap.add_argument('--bleed', type=float, default=8)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    pts = [tuple(float(v) for v in p.split(',')) for p in a.path.split()]
    if len(pts) < 2:
        raise SystemExit('error: --path needs two points or more')
    cols = [c.strip() for c in a.colors.split(',')]
    n, pitch = len(cols), a.stripe + a.gap
    total = n * a.stripe + (n - 1) * a.gap
    b = a.bleed
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{a.w + 2 * b:g}" height="{a.h + 2 * b:g}" '
           f'viewBox="{-b:g} {-b:g} {a.w + 2 * b:g} {a.h + 2 * b:g}">']
    for i, c in enumerate(cols):
        top = total / 2 - i * pitch
        poly = offset_polyline(pts, top) + offset_polyline(pts, top - a.stripe)[::-1]
        svg.append(f'<polygon fill="{c}" points="' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in poly) + '"/>')
    svg.append('</svg>')
    open(a.out, 'w').write('\n'.join(svg) + '\n')

    turns = []
    for i in range(1, len(pts) - 1):
        a1 = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        a2 = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
        turns.append(abs(math.degrees((a2 - a1 + math.pi) % (2 * math.pi) - math.pi)))
    print(f"{a.out}: {n} stripes, the band {total:g} px thick, {100 * total / a.w:.0f}% of the sheet's width; "
          f"turns: {', '.join(f'{t:.0f} degrees' for t in turns) or 'none'}")
    if total < 0.24 * a.w:
        print(f'PROBLEM the band is under 24% of the width ({0.24 * a.w:.0f} px): at that size it reads as a trim line, not as paint on a wall.')
    if len(turns) > 1:
        print('PROBLEM the band turns more than once: one turn is a supergraphic, two are a logo.')
    for name, i in (('first', 0), ('last', len(pts) - 1)):
        cap = [offset_polyline(pts, d)[i] for d in (total / 2, 0, -total / 2)]
        if any(0 < x < a.w and 0 < y < a.h for x, y in cap):
            print(f'PROBLEM the {name} end of the band shows inside the sheet: move that point of --path off the sheet '
                  f'by half the band ({total / 2:g} px) or more, so every stripe runs off the edge.')


if __name__ == '__main__':
    main()
