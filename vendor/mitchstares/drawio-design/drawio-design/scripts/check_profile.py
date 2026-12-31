#!/usr/bin/env python3
"""check_profile.py - check a style guide / profile before drawing with it.

Usage:
  python3 check_profile.py                       # the profile the project marker selects, else the default
  python3 check_profile.py --profile acme        # ~/.diagram-design/profiles/acme.md
  python3 check_profile.py --file path/to/style-guide.md

Three checks:
  structure  the tables ddio reads exist (Semantic roles with light and dark columns, Typography,
             Node type -> treatment); required roles parse in both skins; node treatments name
             colours by role (a hex there cannot switch to the dark skin; white is allowed and
             becomes paper-2 in dark)
  contrast   WCAG 2.x ratios against the contrast contract in style-guide.md, ported from
             diagram-design's verify-contrast.py: text roles 4.5:1 and mark roles 3:1 against
             paper in each skin (translucent values composited over paper first); ink-strong
             against the focal fill it labels
  fonts      every font family in the Typography table is installed (fc-list, or the font registry on Windows), because draw.io and
             its CLI export draw installed fonts only

Exit 0 when there is no FAIL. WARN lines are advisory.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddio import Skin, _table, parse_color, resolve_profile  # noqa: E402

THRESHOLDS = {'text': 4.5, 'non-text': 3.0}
ROLE_USES = {
    'paper': ('background',), 'paper-2': ('decorative',), 'ink': ('text', 'non-text'), 'ink-strong': ('text',),
    'muted': ('text', 'non-text'), 'soft': ('text',), 'rule': ('decorative',), 'rule-solid': ('decorative',),
    'accent': ('text', 'non-text'), 'accent-tint': ('decorative',), 'link': ('text', 'non-text'),
}
REQUIRED = ('paper', 'ink', 'muted', 'accent')
KINDS = ('focal', 'backend', 'store', 'external', 'input', 'optional', 'security')


def lum(rgb):
    def ch(v):
        f = v / 255
        return f / 12.92 if f <= 0.04045 else ((f + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def rgb(hexv):
    return tuple(int(hexv[i:i + 2], 16) for i in (1, 3, 5))


def comp(c, a, bg):
    return tuple(c[i] * a + bg[i] * (1 - a) for i in range(3))


def windows_font_names() -> str:
    """Installed font names on Windows, from the machine and per-user font registry keys (lower case)."""
    import winreg
    names = []
    key = r'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts'
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hive, key) as k:
                i = 0
                while True:
                    try:
                        names.append(winreg.EnumValue(k, i)[0])
                    except OSError:
                        break
                    i += 1
        except OSError:
            pass
    return '\n'.join(names).lower()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--profile')
    ap.add_argument('--file')
    a = ap.parse_args()
    if a.file:
        slug, path = Path(a.file).stem, Path(a.file)
    else:
        slug, path = resolve_profile(a.profile)
    md = path.read_text(encoding="utf-8")
    fails, warns, info = [], [], []

    # -- structure ------------------------------------------------------------------------
    roles_rows = _table(md, ('Role', 'Purpose'))
    if not roles_rows:
        fails.append('structure  no `### Semantic roles` table (| Role | Purpose | light | dark |)')
    if not _table(md, ('Role', 'Family')):
        fails.append('structure  no `## Typography` table (| Role | Family | Size | Weight | ... |)')
    treat = _table(md, ('Type', 'Fill', 'Stroke'))
    if not treat:
        fails.append('structure  no `## Node type -> treatment` table (| Type | Fill | Stroke |)')
    skins = {}
    for pol in ('light', 'dark'):
        try:
            skins[pol] = Skin(path, pol)
        except Exception as e:  # noqa: BLE001
            fails.append(f'structure  {pol}: {e}')
    for row in treat:
        m = re.match(r'`([a-z0-9-]+)`', row[0])
        if not m:
            continue
        for col, cell in (('fill', row[1]), ('stroke', row[2])):
            hexes = [h for h in re.findall(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([^)]*\)', cell)
                     if h.lower() not in ('#ffffff', '#fff')]
            first = re.sub(r'`', '', cell).strip().split()[0] if cell.strip() else ''
            if hexes and (first.startswith('#') or first.startswith('rgb')):
                fails.append(f'structure  treatment `{m.group(1)}` {col} is a colour value ({hexes[0]}); '
                             f'name a role (accent, paper-2, rule, ...) so the dark skin can switch it')
    found_kinds = {re.match(r'`([a-z0-9-]+)`', r[0]).group(1) for r in treat if re.match(r'`([a-z0-9-]+)`', r[0])}
    for k in KINDS:
        if treat and k not in found_kinds:
            warns.append(f'structure  treatment `{k}` is missing; node(kind="{k}") will fail')

    # -- contrast -------------------------------------------------------------------------
    for pol, sk in skins.items():
        paper = sk.roles.get('paper')
        if not paper:
            continue
        if paper[1] < 1:
            fails.append(f'contrast   {pol}: paper must be opaque')
            continue
        P = rgb(paper[0])
        for role, (hexv, alpha) in sk.roles.items():
            uses = ROLE_USES.get(role)
            if uses is None:
                if not role.startswith('series-'):
                    info.append(f'contrast   {pol}: role `{role}` is not classified; not measured')
                continue
            if 'background' in uses or uses == ('decorative',):
                continue
            c = comp(rgb(hexv), alpha, P)
            bg, bgname = P, 'paper'
            if role == 'ink-strong':
                tint = sk.roles.get('accent-tint')
                acc = sk.roles.get('accent')
                if tint and tint[1] >= 0.99:
                    bg, bgname = rgb(tint[0]), 'accent-tint'
                elif acc:
                    bg, bgname = comp(rgb(acc[0]), 0.85, P), 'accent @ 0.85'
            r = ratio(c, bg)
            need = max(THRESHOLDS[u] for u in uses if u in THRESHOLDS)
            line = f'contrast   {pol}: `{role}` {r:.2f}:1 on {bgname} (needs {need}:1 for {"/".join(uses)})'
            (fails if r + 1e-9 < need else info).append(line)
        for s in [k for k in sk.roles if k.startswith('series-')]:
            hexv, alpha = sk.roles[s]
            r = ratio(rgb(hexv), P)
            if r < 3.0:
                warns.append(f'contrast   {pol}: `{s}` {r:.2f}:1 on paper; below 3:1 for a stroke or data point')

    # -- fonts ----------------------------------------------------------------------------
    fams = sorted({sk.font(r) for sk in skins.values() for r in sk.fonts})
    installed = None
    if shutil.which('fc-list'):
        installed = subprocess.run(['fc-list', ':', 'family'], capture_output=True, text=True).stdout.lower()
    elif sys.platform == 'win32':
        installed = windows_font_names()
    if installed is not None:
        for f in fams:
            if f.lower() not in installed:
                web = any(f in s for sk in skins.values() for s in sk.web_fonts)
                hint = ' (a web font: SVG exports load it in browsers, PNG/PDF export needs it installed)' if web else ''
                warns.append(f'fonts      "{f}" is not installed; draw.io and its export will substitute{hint}')
    else:
        warns.append('fonts      no fc-list and not Windows; font installation not checked')

    for f in fails:
        print('FAIL ' + f)
    for w in warns:
        print('WARN ' + w)
    for i in info:
        print('     ' + i)
    print(f'{"OK" if not fails else "FAIL"} profile {slug} ({path})')
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
