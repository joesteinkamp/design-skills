"""The arc: fat flat bands bent round one centre that lies off the sheet, so the band enters by one edge, sweeps
across and leaves by another, as a supergraphic sweeps round a wall or a track's banking. Writes an SVG to lay over
the sheet as one flat-ink layer.

  python3 <style>/arc.py --center 1620,2520 --r0 1472 --widths 150,50,50,90,140 \
      --colors "#f4c23e,#f29b2e,#ec6f2a,#da4a2b,#7c2433" --out <dir>/pic/arc.svg

--w, --h     the sheet in px (default 1240 x 1754); every coordinate is in sheet px
--center     the circle's centre, usually off the sheet, so only a sweep shows
--r0         the inner radius
--widths     one width for every band, or one a band, from the inside out
--colors     the bands from the inside out; `none` leaves a gap where the card or paper shows (a painted line's width)
--bleed      px the picture reaches past the sheet on every side (default 8): place it at -8 px, the sheet plus 16 px
             each way (class="device" in super.css), so a layer printed a hair off register never uncovers paper at an edge
--trap       each band laps this far under the next, as flat printing traps do (default 0.6)

It prints the band's thickness as a share of the sheet's width, which edges it leaves by, how much of the sheet it
covers, and where each band edge meets the sheet's edges. A band edge that misses a corner by a sliver is a PROBLEM:
put it on the corner (the radius it prints) or well clear.
"""
import argparse
import math

ap = argparse.ArgumentParser()
ap.add_argument('--w', type=float, default=1240)
ap.add_argument('--h', type=float, default=1754)
ap.add_argument('--center', required=True)
ap.add_argument('--r0', type=float, required=True)
ap.add_argument('--widths', required=True)
ap.add_argument('--colors', required=True)
ap.add_argument('--bleed', type=float, default=8)
ap.add_argument('--trap', type=float, default=0.6)
ap.add_argument('--out', required=True)
a = ap.parse_args()

W, H, b = a.w, a.h, a.bleed
cx, cy = [float(v) for v in a.center.split(',')]
colors = [c.strip() for c in a.colors.split(',')]
ws = [float(v) for v in a.widths.split(',')]
ws = ws * len(colors) if len(ws) == 1 else ws
if len(ws) != len(colors):
    raise SystemExit('error: give one width, or one for every band')


def ring(r_in, r_out, fill):
    def circle(r):   # an annulus is two circles, the inner one cut out (even-odd)
        return (f'M {cx + r:.2f} {cy:.2f} A {r:.2f} {r:.2f} 0 1 0 {cx - r:.2f} {cy:.2f} '
                f'A {r:.2f} {r:.2f} 0 1 0 {cx + r:.2f} {cy:.2f} Z')
    return f'<path fill-rule="evenodd" d="{circle(r_out)} {circle(r_in)}" fill="{fill}"/>'


out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 2 * b:g}" height="{H + 2 * b:g}" '
       f'viewBox="{-b:g} {-b:g} {W + 2 * b:g} {H + 2 * b:g}">']
r, radii = a.r0, [a.r0]
for i, (c, w) in enumerate(zip(colors, ws)):
    if c.lower() != 'none':
        out.append(ring(r, r + w + (a.trap if i < len(colors) - 1 and colors[i + 1].lower() != 'none' else 0), c))
    r += w
    radii.append(r)
out.append('</svg>')
open(a.out, 'w').write('\n'.join(out) + '\n')

r_in, r_out = radii[0], radii[-1]
inside = lambda x, y: r_in <= math.hypot(x - cx, y - cy) <= r_out
edges = {
    'top': any(inside(x, 0) for x in range(0, int(W) + 1, 2)),
    'bottom': any(inside(x, H) for x in range(0, int(W) + 1, 2)),
    'left': any(inside(0, y) for y in range(0, int(H) + 1, 2)),
    'right': any(inside(W, y) for y in range(0, int(H) + 1, 2)),
}
left_by = [k for k, v in edges.items() if v]
n = 160
cover = sum(inside((i + 0.5) * W / n, (j + 0.5) * H / n) for i in range(n) for j in range(n)) / (n * n)
thick = r_out - r_in
print(f'{a.out}: {sum(c.lower() != "none" for c in colors)} bands, r {r_in:g} to {r_out:g}; the band is {thick:g} px thick, {100 * thick / W:.0f}% of the '
      f"sheet's width; it leaves the sheet by its {', '.join(left_by) or 'no'} edge{'s' if len(left_by) != 1 else ''} and covers {100 * cover:.0f}% of it")
if len(left_by) < 2:
    print('PROBLEM the band does not cross the sheet: it must enter by one edge and leave by another. Move --center or --r0.')
if thick < 0.24 * W:
    print(f'PROBLEM the band is under 24% of the width ({0.24 * W:.0f} px): at that size it reads as a trim line, not as paint on a wall.')
if len(set(ws)) == 1 and len(ws) > 3 and 'none' not in [c.lower() for c in colors]:
    print('check: every band is one width. Equal bands in spectrum order read as the stock striped sunset: give one band twice another, or cut the spectrum (supergraphics.md, step 3).')
corners = {'top left': (0, 0), 'top right': (W, 0), 'bottom left': (0, H), 'bottom right': (W, H)}
print('check: a band edge lands on a corner at these radii: ' + ', '.join(f'{name} {math.hypot(x - cx, y - cy):.0f}' for name, (x, y) in corners.items())
      + '; the edges are at ' + ', '.join(f'{rr:g}' for rr in radii))
for name, (x, y) in corners.items():
    dc = math.hypot(x - cx, y - cy)
    for i, rr in enumerate(radii):
        miss = abs(rr - dc)
        if 1.5 < miss < 40:
            what = 'the inner edge' if i == 0 else 'the outer edge' if i == len(radii) - 1 else f'the edge between bands {i} and {i + 1}'
            print(f'PROBLEM {what} passes {miss:.0f} px from the {name} corner, which reads as a slip. Put an edge on the '
                  f'corner (a radius of {dc:.0f}) or keep every edge 40 px clear of it.')
