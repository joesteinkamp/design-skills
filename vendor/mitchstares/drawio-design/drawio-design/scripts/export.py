#!/usr/bin/env python3
"""export.py - export a .drawio diagram with the draw.io desktop CLI.

Usage:
  python3 export.py <file.drawio> <out.png|out.svg|out.pdf> [--scale 2] [--page 0] [--transparent]

The format comes from the output extension. Use scale 1 for the render-and-look preview
(judge it at real size) and write previews to a temporary folder, not beside the source.
Export is manual: never produce export files the user did not ask for.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

# Standard install locations, tried when draw.io is not on PATH.
_KNOWN = [
    Path(os.environ.get('ProgramFiles', r'C:\Program Files')) / 'draw.io' / 'draw.io.exe',
    Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs' / 'draw.io' / 'draw.io.exe',
    Path('/Applications/draw.io.app/Contents/MacOS/draw.io'),
    Path.home() / 'Applications' / 'draw.io.app' / 'Contents' / 'MacOS' / 'draw.io',
]


def find_drawio() -> str | None:
    """The draw.io desktop executable: $DRAWIO, then PATH (drawio, draw.io), then standard install locations."""
    env = os.environ.get('DRAWIO')
    if env and Path(env).is_file():
        return env
    exe = shutil.which('drawio') or shutil.which('draw.io')
    if exe:
        return exe
    return next((str(p) for p in _KNOWN if p.is_file()), None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--scale', type=float, default=2)
    ap.add_argument('--page', type=int, default=1, help='page number, from 1')
    ap.add_argument('--transparent', action='store_true')
    a = ap.parse_args()
    exe = find_drawio()
    if not exe:
        print('drawio CLI not found. Install draw.io desktop, or set DRAWIO to the path of its executable.',
              file=sys.stderr)
        return 2
    fmt = Path(a.out).suffix.lstrip('.').lower()
    if fmt not in ('png', 'svg', 'pdf', 'jpg'):
        print(f'unsupported format {fmt}', file=sys.stderr)
        return 2
    cmd = [exe, '--no-sandbox', '-x', '-f', fmt, '-p', str(a.page), '-o', a.out]
    if fmt in ('png', 'jpg'):
        cmd += ['-s', f'{a.scale:g}']
    if fmt == 'png' and a.transparent:
        cmd += ['-t']
    if fmt == 'pdf':
        cmd += ['--crop']
    cmd.append(a.src)
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not Path(a.out).exists():
        print('export failed', file=sys.stderr)
        return 1
    print(a.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
