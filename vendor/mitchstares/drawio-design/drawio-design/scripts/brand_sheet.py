#!/usr/bin/env python3
"""brand_sheet.py - preview every example type in a profile, as a contact sheet.

Usage:
  python3 brand_sheet.py --profile acme --out /tmp/acme-sheet [--skin light|dark|both] [--only flowchart,radar]

Builds each examples/src/<type>.py with the profile (examples/src/_common.py --profile), checks every
file with check_drawio.py, exports PNGs with the draw.io CLI, and writes contact-<skin>.png (needs
ImageMagick's montage) plus index.html, which works without ImageMagick. It never touches the shipped
examples. This replaces diagram-design's HTML gallery for brand review.

The examples are laid out for the default type ramp. A profile with larger type overflows some fixed
boxes, and the check reports each one: that is the real cost of the larger ramp in those layouts.
--colors-only keeps the default sizes, to judge the palette on its own.
"""
import argparse
import html
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'examples' / 'src'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--profile', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--skin', choices=('light', 'dark', 'both'), default='light')
    ap.add_argument('--only', help='comma-separated example names')
    ap.add_argument('--scale', type=float, default=0.6)
    ap.add_argument('--colors-only', action='store_true',
                    help="keep the default type sizes: judge the palette without the profile's type ramp overflowing "
                         'boxes sized for the default ramp')
    a = ap.parse_args()
    out = Path(a.out)
    files = out / 'drawio'
    pngs = out / 'png'
    files.mkdir(parents=True, exist_ok=True)
    pngs.mkdir(parents=True, exist_ok=True)
    names = sorted(p.stem for p in SRC.glob('[a-z]*.py'))
    if a.only:
        names = [n for n in names if n in a.only.split(',')]
    skins = ('light', 'dark') if a.skin == 'both' else (a.skin,)
    results = []
    env = dict(os.environ, **({'DDIO_SIZES': 'default'} if a.colors_only else {}))
    for n in names:
        for skin in skins:
            r = subprocess.run([sys.executable, str(SRC / f'{n}.py'), '--profile', a.profile, '--out', str(files),
                                '--skin', skin], capture_output=True, text=True, cwd=SRC, env=env)
            if r.returncode:
                results.append((n, skin, 'build failed', r.stderr.strip().splitlines()[-1:]))
                continue
            stem = f'example-{n}' + ('-dark' if skin == 'dark' else '')
            f = files / f'{stem}.drawio'
            ck = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'check_drawio.py'), str(f),
                                 '--profile', a.profile, '--no-export'], capture_output=True, text=True)
            fails = [ln for ln in ck.stdout.splitlines() if ln.startswith('FAIL ') and not ln.startswith('FAIL ' + str(f))]
            subprocess.run([sys.executable, str(ROOT / 'scripts' / 'export.py'), str(f), str(pngs / f'{stem}.png'),
                            '--scale', f'{a.scale:g}'], capture_output=True)
            results.append((n, skin, 'ok' if ck.returncode == 0 else 'check failed', fails[:3]))
            print(f'{stem:44} {results[-1][2]}')
    for skin in skins:
        imgs = sorted(str(p) for p in pngs.glob('*.png') if p.stem.endswith('-dark') == (skin == 'dark'))
        if imgs and shutil.which('montage'):
            subprocess.run(['montage', *imgs, '-geometry', '360x240+8+8', '-tile', '6x', '-set', 'label', '%t',
                            '-background', 'white', str(out / f'contact-{skin}.png')], capture_output=True)
    cards = ''.join(
        f'<figure><img src="png/{p.name}" loading="lazy"><figcaption>{html.escape(p.stem)}</figcaption></figure>'
        for p in sorted(pngs.glob('*.png')))
    (out / 'index.html').write_text(
        f'<!doctype html><meta charset="utf-8"><title>{html.escape(a.profile)} diagrams</title>'
        '<style>body{font:13px system-ui;margin:24px;background:#fff}main{display:grid;'
        'grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}img{width:100%;border:1px solid #ddd}'
        'figcaption{margin-top:4px;color:#555}</style>'
        f'<h1>{html.escape(a.profile)}: every type</h1><main>{cards}</main>', encoding='utf-8')
    bad = [r for r in results if r[2] != 'ok']
    for n, skin, status, detail in bad:
        print(f'{status}: {n} ({skin}) {" | ".join(detail)}')
    print(f'{len(results) - len(bad)}/{len(results)} ok. Sheet: {out}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
