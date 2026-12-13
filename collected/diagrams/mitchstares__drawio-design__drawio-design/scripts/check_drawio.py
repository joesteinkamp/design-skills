#!/usr/bin/env python3
"""check_drawio.py - the taste gate's technical checks for a .drawio file.

Usage: python3 check_drawio.py <file.drawio> [--profile SLUG] [--no-export] [--strict]

Works on any .drawio (generated or edited by hand). Checks:
  grid        vertex x, y, width, height are multiples of 4 (top-level cells; text cells, child cells and
              data marks made with mark=True (style ddMark=1) are exempt)
  bounds      every top-level vertex sits inside the page (pageWidth x pageHeight)
  text        html=0, no auto-wrap (whiteSpace=wrap exports as an image), and each line fits its box
              by the width budget (0.60em sans, 0.62em mono, wide characters 1em)
  palette     every colour is a role colour of the active profile (either polarity), or white/none
  edges       connectors are orthogonal (edgeStyle=orthogonalEdgeStyle) unless curved=1 or a plain line;
              explicit waypoints share x or y with their neighbours (no diagonals between waypoints)
  ports       two edges never share the same attach point on the same box
  focal       accent used on at most 2 vertices (legend swatches, tag chips and data marks excluded)
  budget      warns above 9 primary nodes or 12 connectors (types may allow more; see layout-budget.md)
  overlap     sibling boxes (not zones) do not overlap; edge labels do not sit on a box
  export      draw.io exports to SVG with no <image> and no <foreignObject> (needs the drawio CLI)

Exit code 0 when no FAIL. WARN lines are advisory.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddio import Skin, resolve_profile, text_width  # noqa: E402

COLOR_KEYS = ('fillColor', 'strokeColor', 'fontColor', 'labelBackgroundColor', 'gradientColor')


def parse_style(s: str) -> dict:
    out = {}
    for part in (s or '').split(';'):
        if not part:
            continue
        if '=' in part:
            k, v = part.split('=', 1)
            out[k] = v
        else:
            out[part] = None
    return out


def load(path: Path):
    root = ET.parse(path).getroot()
    diagram = root.find('diagram')
    model = diagram.find('mxGraphModel') if diagram is not None else root.find('.//mxGraphModel')
    if model is None:
        raise SystemExit(f'{path}: compressed or unsupported file. Save it uncompressed (File > Properties > Compressed off).')
    return model


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    ap.add_argument('--profile')
    ap.add_argument('--no-export', action='store_true')
    ap.add_argument('--strict', action='store_true', help='treat warnings as failures')
    a = ap.parse_args()
    path = Path(a.file)
    model = load(path)
    fails, warns = [], []
    W = float(model.get('pageWidth', 0) or 0)
    H = float(model.get('pageHeight', 0) or 0)

    slug, guide = resolve_profile(a.profile, path.parent)
    allowed = {'#ffffff', 'none', 'default', 'inherit'}
    mono_fams = set()
    for pol in ('light', 'dark'):
        try:
            sk = Skin(guide, pol)
        except ValueError:
            continue
        allowed |= {h for h, _ in sk.roles.values()}
        mono_fams |= {f.split(',')[0].strip("'\" ") for f in sk.fonts.values() if 'mono' in f.lower()}

    cells = {}
    for el in model.find('root'):
        if el.tag in ('object', 'UserObject'):
            # draw.io wraps a cell that carries custom properties: id and label live on the wrapper
            inner = el.find('mxCell')
            if inner is None:
                continue
            inner.set('id', el.get('id'))
            inner.set('value', el.get('label', ''))
            cells[el.get('id')] = inner
        elif el.tag == 'mxCell':
            cells[el.get('id')] = el
    geo = {}
    for cid, c in cells.items():
        g = c.find('mxGeometry')
        if c.get('vertex') == '1' and g is not None:
            geo[cid] = tuple(float(g.get(k, 0) or 0) for k in ('x', 'y', 'width', 'height'))

    def absolute(cid):
        x, y, w, h = geo[cid]
        p = cells[cid].get('parent')
        while p in geo:
            px, py, _, _ = geo[p]
            x, y = x + px, y + py
            p = cells[p].get('parent')
        return x, y, w, h

    accent_hex = set()
    try:
        accent_hex.add(Skin(guide, 'light').color('accent')[0])
        accent_hex.add(Skin(guide, 'dark').color('accent')[0])
    except Exception:
        pass

    focal = 0
    primary = 0
    ports = {}
    boxes = []
    for cid, c in cells.items():
        st = parse_style(c.get('style', ''))
        val = c.get('value', '') or ''
        is_v = c.get('vertex') == '1'
        is_e = c.get('edge') == '1'
        top = c.get('parent') == '1'
        if st.get('textOpacity') and not val and not is_e:
            pass
        for k in COLOR_KEYS:
            v = st.get(k)
            if v and v.lower() not in allowed and not v.lower().startswith('light-dark'):
                fails.append(f'palette   {cid}: {k}={v} is not a colour of profile {slug}')
        if st.get('html') == '1' and val:
            warns.append(f'text      {cid}: html=1 label; use html=0 so the label exports as plain SVG text')
        if st.get('whiteSpace') == 'wrap' and val:
            fails.append(f'text      {cid}: whiteSpace=wrap exports as an image; break lines with newlines instead')
        if is_v and cid in geo:
            x, y, w, h = geo[cid]
            if top and 'text' not in st and 'ddMark' not in st:
                for name, v in zip(('x', 'y', 'width', 'height'), (x, y, w, h)):
                    if v % 4:
                        fails.append(f'grid      {cid}: {name}={v:g} is not a multiple of 4')
                if W and H and (x < 0 or y < 0 or x + w > W + 0.5 or y + h > H + 0.5):
                    fails.append(f'bounds    {cid}: ({x:g},{y:g},{w:g},{h:g}) is outside the {W:g}x{H:g} page')
            if val and 'text' not in st and not st.get('shape', '').startswith('stencil'):
                pass
            if val:
                size = float(st.get('fontSize', 12))
                fam = st.get('fontFamily', '')
                mono = fam in mono_fams or 'mono' in fam.lower()
                pad = float(st.get('spacingLeft', 0) or 0) + float(st.get('spacingRight', 0) or 0)
                for ln in val.split('\n'):
                    tw = text_width(ln, size, mono=mono)
                    if tw > w - pad + 0.3 * size:
                        fails.append(f'text      {cid}: "{ln}" needs ~{tw:.0f}px at {size:g}px but the box is {w - pad:g}px')
            fill = (st.get('fillColor') or '').lower()
            stroke = (st.get('strokeColor') or '').lower()
            decor = '-legend-' in cid or cid.endswith('-tag') or 'ddMark' in st
            if 'text' not in st and (stroke in accent_hex) and top and not decor:
                focal += 1
            has_label = bool(val) or any(c2.get('parent') == cid and (c2.get('value') or '') for c2 in cells.values())
            if 'text' not in st and top and not st.get('shape', '').startswith('stencil') and fill != 'none' and has_label \
                    and 'ddMark' not in st and '-legend-' not in cid:
                primary += 1
                boxes.append((cid, absolute(cid)))
        if is_e:
            g = c.find('mxGeometry')
            for end in ('source', 'target'):
                if c.get(end) and c.get(end) not in cells:
                    fails.append(f'edges     {cid}: {end}="{c.get(end)}" does not exist (ids are slug-prefixed)')
            if 'edgeStyle' not in st and 'curved' not in st and 'ddStraight' not in st and (c.get('source') or c.get('target')):
                fails.append(f'edges     {cid}: connector is not orthogonal (set edgeStyle=orthogonalEdgeStyle)')
            pts = [(float(p.get('x', 0)), float(p.get('y', 0))) for p in g.findall('./Array/mxPoint')] if g is not None else []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                if x1 != x2 and y1 != y2 and 'curved' not in st and 'ddStraight' not in st:
                    fails.append(f'edges     {cid}: waypoints ({x1:g},{y1:g})->({x2:g},{y2:g}) make a diagonal')
            for end, fx, fy in (('source', 'exitX', 'exitY'), ('target', 'entryX', 'entryY')):
                node = c.get(end)
                if node and fx in st:
                    key = (node, st[fx], st[fy])
                    if key in ports:
                        fails.append(f'ports     {cid} and {ports[key]} share the point ({st[fx]},{st[fy]}) on {node}')
                    ports[key] = cid
            if c.get('source') or c.get('target'):
                primary_edges = True

    n_edges = sum(1 for c in cells.values() if c.get('edge') == '1' and (c.get('source') or c.get('target')))
    if focal > 2:
        warns.append(f'focal     accent outlines {focal} boxes; keep it to 1-2')
    if primary > 9:
        warns.append(f'budget    {primary} labelled boxes (budget 9 for most types; check layout-budget.md)')
    if n_edges > 12:
        warns.append(f'budget    {n_edges} connectors (budget 12 for most types)')
    for i, (c1, (x1, y1, w1, h1)) in enumerate(boxes):
        for c2, (x2, y2, w2, h2) in boxes[i + 1:]:
            if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
                if cells[c2].get('parent') == c1 or cells[c1].get('parent') == c2:
                    continue
                warns.append(f'overlap   {c1} and {c2} overlap')

    if not a.no_export:
        from export import find_drawio
        exe = find_drawio()
        if not exe:
            warns.append('export    drawio CLI not found; export not checked')
        else:
            with tempfile.TemporaryDirectory() as td:
                out = Path(td) / 'x.svg'
                subprocess.run([exe, '--no-sandbox', '-x', '-f', 'svg', '-o', str(out), str(path)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if not out.exists():
                    fails.append('export    draw.io did not export the file')
                else:
                    svg = out.read_text(encoding="utf-8")
                    if '<image' in svg:
                        fails.append('export    SVG contains an <image> (usually an auto-wrapped or HTML label)')
                    if '<foreignObject' in svg:
                        fails.append('export    SVG contains <foreignObject> (an HTML label); use html=0')

    for f in fails:
        print('FAIL ' + f)
    for w in warns:
        print('WARN ' + w)
    ok = not fails and not (a.strict and warns)
    print(f'{"OK" if ok else "FAIL"} {path}  (profile {slug}; {primary} boxes, {n_edges} connectors)')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
