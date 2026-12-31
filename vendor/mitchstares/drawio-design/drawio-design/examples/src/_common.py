"""Shared runner for the examples.

  python3 <type>.py                                  # writes ../example-<type>.drawio and -dark (default skin)
  python3 <type>.py --profile acme --out /tmp/acme   # the same diagram in another profile, written elsewhere
  python3 <type>.py --skin light                     # one skin only
"""
import argparse
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
OUT = Path(__file__).resolve().parents[1]


def run(build):
    ap = argparse.ArgumentParser()
    ap.add_argument('--profile', help='profile slug to preview this example in (sets DDIO_PROFILE)')
    ap.add_argument('--out', help='output folder (required with --profile, so the shipped examples stay default)')
    ap.add_argument('--skin', choices=('light', 'dark', 'both'), default='both')
    a = ap.parse_args()
    out = OUT
    if a.profile:
        if not a.out:
            ap.error('--profile needs --out, so the shipped examples are not overwritten')
        os.environ['DDIO_PROFILE'] = a.profile
    if a.out:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
    skins = ('light', 'dark') if a.skin == 'both' else (a.skin,)
    for skin in skins:
        d = build(skin)
        print(d.save(out / f'example-{d.slug}.drawio'))
