"""High-level: port of diagram-design assets/example-high-level.html (and -dark).

The helpers at the top (svg icon converter, cell patching, banner chevrons, component boxes)
are shared with high-level-vertical.py, which loads this file with importlib.
"""
import re
from xml.sax.saxutils import quoteattr

from _common import run
from ddio import Diagram, snap, text_width

OY = 80  # title band: every original y gets +80

# ---------------------------------------------------------------------------------------
# Icons. draw.io has no <svg>/<symbol>, so each icon is a path() stencil converted from the
# original 24x24 icon markup. 'stroke' icons are outlines (stroke-width 1.5 at 24px),
# 'fill' icons are solid brand marks.
# ---------------------------------------------------------------------------------------

def _circle(cx, cy, r):
    return f'M{cx - r} {cy}A{r} {r} 0 1 0 {cx + r} {cy}A{r} {r} 0 1 0 {cx - r} {cy}Z'


def _line(x1, y1, x2, y2):
    return f'M{x1} {y1}L{x2} {y2}'


ICONS = {
    'globe': ('stroke', [_circle(12, 12, 9), 'M3.6 9h16.8M3.6 15h16.8', 'M11.5 3a17 17 0 0 0 0 18M12.5 3a17 17 0 0 1 0 18']),
    'upload': ('stroke', ['M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2', 'M7 9l5 -5l5 5', 'M12 4l0 12']),
    'database': ('stroke', ['M4 6a8 3 0 1 0 16 0a8 3 0 1 0 -16 0', 'M4 6v6a8 3 0 0 0 16 0v-6', 'M4 12v6a8 3 0 0 0 16 0v-6']),
    # the original's zero-length round-cap dots become tiny circles (stencils have flat caps)
    'server': ('stroke', ['M3 7a3 3 0 0 1 3 -3h12a3 3 0 0 1 3 3v2a3 3 0 0 1 -3 3h-12a3 3 0 0 1 -3 -3',
                          'M3 15a3 3 0 0 1 3 -3h12a3 3 0 0 1 3 3v2a3 3 0 0 1 -3 3h-12a3 3 0 0 1 -3 -3l0 -2',
                          _circle(7, 8, 0.4), _circle(7, 16, 0.4)]),
    'kubernetes': ('stroke', ['M19.875 6.27a2.225 2.225 0 0 1 1.125 1.948v7.284c0 .809-.443 1.555-1.158 1.948l-6.75 3.98a2.5 2.5 0 0 1-2.184 0l-6.75-3.98a2.225 2.225 0 0 1-1.158-1.948v-7.284c0-.809.443-1.555 1.158-1.948l6.75-3.98a2.5 2.5 0 0 1 2.184 0z',
                              _circle(12, 12, 3), _line(12, 3, 12, 9), _line(12, 15, 12, 21), _line(20.2, 7.5, 14.9, 10.5),
                              _line(9.1, 13.5, 3.8, 16.5), _line(20.2, 16.5, 14.9, 13.5), _line(9.1, 10.5, 3.8, 7.5)]),
    'shield': ('stroke', ['M12 3a12 12 0 0 0 8.5 3a12 12 0 0 1-8.5 15a12 12 0 0 1-8.5-15a12 12 0 0 0 8.5-3',
                          _circle(12, 11, 0.5), _line(12, 12, 12, 14.5)]),
    'chart': ('stroke', ['M3 3v18h18', 'M7 14l3-3 2 2 5-5', 'M14 8h3v3']),
    'airflow': ('fill', ['M17.195 16.822l4.002-4.102C23.55 10.308 23.934 5.154 24 .43a.396.396 0 0 0-.246-.373.392.392 0 0 0-.437.09l-6.495 6.658-4.102-4.003C10.309.45 5.154.066.43 0H.423a.397.397 0 0 0-.277.683l6.658 6.494-4.003 4.103C.45 13.692.065 18.846 0 23.57a.398.398 0 0 0 .683.282l6.494-6.657 3.934 3.837.17.165c2.41 2.353 7.565 2.737 12.288 2.803h.006a.397.397 0 0 0 .277-.683l-6.657-6.495z']),
    'nifi': ('fill', ['M11.648 0a.093.093 0 0 0-.084.053A30.71 30.71 0 0 1 8.592 4.73c-2.09 2.728-5.145 6.466-5.145 10.364a8.201 8.201 0 0 0 8.201 8.2v-5.003c0-.106.087-.193.194-.193h2.81v-2.813c0-.106.087-.191.194-.191h5.004c0-3.9-3.056-7.636-5.145-10.364A30.712 30.712 0 0 1 11.732.053.094.094 0 0 0 11.648 0zm-1.632 3.867c.05 0 .08.034.037.112-.11.197-.218.397-.328.593-.396.702-.819 1.389-1.23 2.08-.196-.032-.39-.06-.585-.088.495-.651 1-1.296 1.48-1.959.153-.209.302-.423.454-.634a.24.24 0 0 1 .172-.104zM7.44 7.186c.221.035.444.076.666.119-.073.129-.15.256-.223.383a29.073 29.073 0 0 0-1.625 3.261c-.874 2.123-1.383 4.444-.77 6.707a8.222 8.222 0 0 0 2.217 3.74c.083.083-.02.216-.119.155a7.568 7.568 0 0 1-.93-.686A7.674 7.674 0 0 1 4.1 16.248c-.329-2.156.387-4.246 1.418-6.115a27.44 27.44 0 0 1 1.92-2.947zm7.931 8.435a.193.193 0 0 0-.191.191V18.3h2.677V15.62zm3.299 0V18.3h1.348a7.975 7.975 0 0 0 .515-2.678zm-6.303 3.004a.193.193 0 0 0-.191.193v2.485h2.678v-2.678Zm3.295.484v2.68h2.115a.562.562 0 0 0 .399-.162v-.004a.562.562 0 0 0 .16-.397V19.11zm3.674.182v1.98a7.999 7.999 0 0 0 1.217-1.98zm-6.969 2.824a.193.193 0 0 0-.191.192v1.672a7.997 7.997 0 0 0 2.678-.516v-1.348zm3.48.668V24a8.008 8.008 0 0 0 1.98-1.217z']),
    'trino': ('fill', ['M14.124 16.8529a.1615.1615 0 1 1 .1576.1614.1577.1577 0 0 1-.1576-.1614zm-5.607-.1576a.1614.1614 0 1 0 0 .3228.1614.1614 0 0 0 0-.3228zm10.1341-.6648v1.9869c-.031.5788-.524 1.0237-1.1029.9954h-.3843a5.0596 5.0596 0 0 1-1.1298 1.7178.3192.3192 0 0 0 0 .465l.2382.2191a.3036.3036 0 0 1 .0385.4304c-1.126 1.3835-2.9669 2.1521-5.0498 2.1521a6.575 6.575 0 0 1-4.8192-1.8985c-.0029-.0032-.0059-.0063-.0087-.0096a.6302.6302 0 0 1 .0548-.8896c.137-.1265.1371-.3462 0-.4727a4.944 4.944 0 0 1-1.126-1.714h-.3497c-.5797.0284-1.0737-.416-1.1068-.9954v-1.9869c.0351-.5779.5286-1.02 1.1068-.9915h.2728a5.7648 5.7648 0 0 1 2.0791-3.0936c-.4227-1.0991-1.1529-3.2551-1.226-5.0075C6.0229 4.4705 6.2189.078 7.8253.001c1.6064-.0768 1.3719 4.0275 1.0991 6.6946a32.732 32.732 0 0 0-.123 4.4503 6.994 6.994 0 0 1 2.4826-.4304 7.2414 7.2414 0 0 1 1.7371.2075c.2614-1.2682.8762-3.574 2.0292-5.1958 1.6717-2.352 3.4357-4.7808 4.6116-4.1006 1.176.6802-.3074 3.1398-1.3297 4.4272-1.0222 1.2874-2.7862 3.2089-3.3742 4.2274-.2114.3843-.4304.8032-.5956 1.1529a5.7375 5.7375 0 0 1 2.9169 3.6125h.073v-2.3058a.3075.3075 0 0 0-.1806-.2844.9148.9148 0 0 1-.5573-.8148 1.0184 1.0184 0 0 1 .9045-.9044c.5593-.0598 1.061.3452 1.1208.9044a.9187.9187 0 0 1-.5534.8148.3074.3074 0 0 0-.1691.2844v2.1522a.3113.3113 0 0 0 .1691.2805.9724.9724 0 0 1 .5648.857z']),
    'minio': ('fill', ['M13.2072.006c-.6216-.0478-1.2.1943-1.6211.582a2.15 2.15 0 0 0-.0938 3.0352l3.4082 3.5507a3.042 3.042 0 0 1-.664 4.6875l-.463.2383V7.2853a15.4198 15.4198 0 0 0-8.0174 10.4862v.0176l6.5487-3.3281v7.621L13.7794 24V13.6817l.8965-.4629a4.4432 4.4432 0 0 0 1.2207-7.0292l-3.371-3.5254a.7489.7489 0 0 1 .037-1.0547.7522.7522 0 0 1 1.0567.0371l.4668.4863-.006.0059 4.0704 4.2441a.0566.0566 0 0 0 .082 0 .06.06 0 0 0 0-.0703l-3.1406-5.1425-.1484.1425.1484-.1445C14.4945.3926 13.8287.0538 13.2072.006Zm-.9024 9.8652v2.9941l-4.1523 2.1484a13.9787 13.9787 0 0 1 2.7676-3.9277 14.1784 14.1784 0 0 1 1.3847-1.2148z']),
    'jupyter': ('fill', ['M7.157 22.201A1.784 1.799 0 0 1 5.374 24a1.784 1.799 0 0 1-1.784-1.799 1.784 1.799 0 0 1 1.784-1.799 1.784 1.799 0 0 1 1.783 1.799zM20.582 1.427a1.415 1.427 0 0 1-1.415 1.428 1.415 1.427 0 0 1-1.416-1.428A1.415 1.427 0 0 1 19.167 0a1.415 1.427 0 0 1 1.415 1.427zM4.992 3.336A1.047 1.056 0 0 1 3.946 4.39a1.047 1.056 0 0 1-1.047-1.055A1.047 1.056 0 0 1 3.946 2.28a1.047 1.056 0 0 1 1.046 1.056zm7.336 1.517c3.769 0 7.06 1.38 8.768 3.424a9.363 9.363 0 0 0-3.393-4.547 9.238 9.238 0 0 0-5.377-1.728A9.238 9.238 0 0 0 6.95 3.73a9.363 9.363 0 0 0-3.394 4.547c1.713-2.04 5.004-3.424 8.772-3.424zm.001 13.295c-3.768 0-7.06-1.381-8.768-3.425a9.363 9.363 0 0 0 3.394 4.547A9.238 9.238 0 0 0 12.33 21a9.238 9.238 0 0 0 5.377-1.729 9.363 9.363 0 0 0 3.393-4.547c-1.712 2.044-5.003 3.425-8.772 3.425z']),
    'superset': ('fill', ['M6.168 6.045C2.603 6.045 0 8.579 0 12.014c0 3.434 2.603 5.941 6.168 5.941 2.184 0 3.888-1.026 5.775-3.078 1.53 2.033 4.037 3.136 5.89 3.078 3.566 0 6.167-2.503 6.167-5.941 0-3.438-2.601-5.97-6.168-5.97-2.864 0-5.138 2.425-5.771 3.173-.76-.9-1.674-1.665-2.682-2.274-1.019-.588-2.084-.898-3.211-.898z']),
    'keycloak': ('fill', ['M12.0001.0036C5.376.0036 0 5.3796 0 12.0036c0 6.6276 5.376 12 12.0001 12 6.6275 0 12-5.3724 12-12 0-6.624-5.3725-12-12-12zm5.532 17.0496c-.612 0-3.972-3.144-5.532-5.046C10.452 13.9356 7.092 17.0796 6.48 17.0796c-1.788 0-2.052-3.564-2.052-5.076 0-1.512.264-5.076 2.052-5.076.612 0 3.972 3.144 5.5201 5.046 1.548-1.932 4.908-5.046 5.532-5.046 1.788 0 2.052 3.564 2.052 5.076 0 1.512-.264 5.076-2.052 5.076z']),
}

_TOK = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')
_NARGS = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'S': 4, 'Q': 4, 'T': 2, 'A': 7, 'Z': 0}


def svg_to_cmds(d, k=1.0):
    """SVG path data (relative or absolute, implicit repeats, s/t/h/v) -> ddio path() commands
    (absolute M/L/C/Q/A/Z), scaled by k."""
    toks = _TOK.findall(d)
    out, i = [], 0
    x = y = sx = sy = 0.0
    cmd, prev, ctrl = None, None, None
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
        up, rel = cmd.upper(), cmd.islower()
        if up == 'Z':
            out.append(('Z',))
            x, y, prev, ctrl = sx, sy, 'Z', None
            continue
        a = [float(t) for t in toks[i:i + _NARGS[up]]]
        i += _NARGS[up]
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if up == 'M':
            x, y = a[0] + ox, a[1] + oy
            sx, sy = x, y
            out.append(('M', x * k, y * k))
            cmd = 'l' if rel else 'L'  # implicit repeats after M are line-tos
            ctrl = None
        elif up in ('L', 'H', 'V'):
            if up == 'L':
                x, y = a[0] + ox, a[1] + oy
            elif up == 'H':
                x = a[0] + (x if rel else 0)
            else:
                y = a[0] + (y if rel else 0)
            out.append(('L', x * k, y * k))
            ctrl = None
        elif up in ('C', 'S'):
            if up == 'C':
                x1, y1, x2, y2, ex, ey = a[0] + ox, a[1] + oy, a[2] + ox, a[3] + oy, a[4] + ox, a[5] + oy
            else:
                x1, y1 = (2 * x - ctrl[0], 2 * y - ctrl[1]) if ctrl and prev in 'CS' else (x, y)
                x2, y2, ex, ey = a[0] + ox, a[1] + oy, a[2] + ox, a[3] + oy
            out.append(('C', x1 * k, y1 * k, x2 * k, y2 * k, ex * k, ey * k))
            ctrl, x, y = (x2, y2), ex, ey
        elif up in ('Q', 'T'):
            if up == 'Q':
                x1, y1, ex, ey = a[0] + ox, a[1] + oy, a[2] + ox, a[3] + oy
            else:
                x1, y1 = (2 * x - ctrl[0], 2 * y - ctrl[1]) if ctrl and prev in 'QT' else (x, y)
                ex, ey = a[0] + ox, a[1] + oy
            out.append(('Q', x1 * k, y1 * k, ex * k, ey * k))
            ctrl, x, y = (x1, y1), ex, ey
        elif up == 'A':
            ex, ey = a[5] + ox, a[6] + oy
            out.append(('A', a[0] * k, a[1] * k, a[2], int(a[3]), int(a[4]), ex * k, ey * k))
            x, y, ctrl = ex, ey, None
        prev = up
    return out


# ---------------------------------------------------------------------------------------
# Cell patching (library gaps): restyle a written cell, or re-parent it so it moves with a box.
# ---------------------------------------------------------------------------------------

def _locate(d, cid):
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                return layer, i
    raise KeyError(cid)


def set_style(d, cid, **kv):
    """Add or replace style keys on a cell already written (rotation, strokeWidth, textOpacity...)."""
    layer, i = _locate(d, cid)
    m = re.search(r'style="([^"]*)"', layer[i])
    parts = [p for p in m.group(1).split(';') if p]
    st = dict(p.split('=', 1) if '=' in p else (p, None) for p in parts)
    st.update({k: str(v) for k, v in kv.items()})
    new = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in st.items())
    layer[i] = layer[i][:m.start(1)] + new + layer[i][m.end(1):]
    return cid


def adopt(d, cid, parent, px, py):
    """Make a top-level cell a child of `parent` (at page position px, py) so it drags with it."""
    layer, i = _locate(d, cid)
    cell = layer[i].replace('parent="1"', f'parent={quoteattr(parent)}', 1)

    def rel(m):
        return f'<mxGeometry x="{float(m.group(1)) - px:g}" y="{float(m.group(2)) - py:g}"'
    layer[i] = re.sub(r'<mxGeometry x="([-\d.]+)" y="([-\d.]+)"', rel, cell, count=1)
    return cid


# ---------------------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------------------

MONO_ROLES = ('sublabel', 'eyebrow', 'arrow-label')


def label(d, x, by, txt, size, role='sublabel', color='muted', anchor='middle', parent=None, origin=(0, 0),
          bold=None, id=None):
    """Text placed like SVG <text>: x is the anchor, by the baseline (page coordinates).
    With parent, the cell becomes a child of that box (origin = the box's page position)."""
    w = snap(text_width(txt, size, mono=role in MONO_ROLES) + 8)
    bx = x - w / 2 if anchor == 'middle' else (x - w if anchor == 'end' else x)
    by_top = by - size
    if parent:
        bx, by_top = bx - origin[0], by_top - origin[1]
    return d.text(bx, by_top, w, size + 4, txt, role=role, color=color, size=size, bold=bold,
                  align={'middle': 'center', 'end': 'right'}.get(anchor, 'left'), parent=parent, id=id)


def icon(d, name, x, y, size, color, parent=None, origin=(0, 0)):
    """Icon as a path() stencil at page (x, y), size 24 or 20; optionally a child of a box."""
    kind, paths = ICONS[name]
    k = size / 24
    cmds = [c for p in paths for c in svg_to_cmds(p, k)]
    cid = d.path(f'ico-{name}-{x}-{y}', x, y, size, size, cmds,
                 fill=color if kind == 'fill' else 'none', stroke=color if kind == 'stroke' else 'none',
                 stroke_width=round(1.5 * k, 2))
    if parent:
        adopt(d, cid, parent, *origin)
    return cid


# Phase-band palette (type-scoped). band-2 / band-3 are not roles of the default profile, so the
# port uses the nearest role colours of either polarity, which the palette gate accepts:
# band-1 #2d3142 = ink (light), band-2 #3d4460 ~ paper-2 (dark) #393e53, band-3 #4a5270 ~ muted (light) #4f5d75.
# Chevron bands from profile roles: dark bands with paper text in both skins.
BAND_1, BAND_2, BAND_3, BAND_LABEL = 'ink', 'muted', 'paper-2', 'paper'


def bands(skin):
    return (BAND_1, BAND_2) if skin == 'light' else (BAND_3, 'rule-solid')


def chevrons(d, skin, edges, names, eff_w, override=None):
    """Horizontal phase banner at y=4..32 (+OY). edges = x boundaries, names = labels."""
    override = override or {}
    fills = bands(skin)
    n = len(names)
    for i, nm in enumerate(names):
        x0, x1 = edges[i], edges[i + 1]
        w = x1 - x0
        if i == 0:
            pts = [(0, 0), (w - 12, 0), (w, 14), (w - 12, 28), (0, 28)]
        elif i < n - 1:
            pts = [(0, 0), (w - 12, 0), (w, 14), (w - 12, 28), (0, 28), (12, 14)]
        else:
            pts = [(0, 0), (w, 0), (w, 28), (0, 28), (12, 14)]
        cmds = [('M', *pts[0])] + [('L', *p) for p in pts[1:]] + [('Z',)]
        d.path(f'chev-{i}', x0, 4 + OY, w, 28, cmds, fill=override.get(i, fills[i % 2]), layer='zones')
        label(d, (x0 + x1) / 2, 21 + OY, nm, 7, role='eyebrow', color=BAND_LABEL if skin == 'light' else 'ink', bold=False, id=f'chev-{i}-t')


def component(d, cid, x, y, w, h, name, sub, tag, ico, skin, stroke=None, focal=False,
              name_dy=42, ico_xy=None, rx=6, sub_dy=None):
    """A source or cluster component: role badge top-left, icon, centred name and mono subtitle.
    The box is a real vertex; badge, icon and text are children that move with it."""
    light = skin == 'light'
    if focal:
        nid = d.node(cid, x, y, w, h, '', kind='focal', tag=tag, fill='accent@0.08' if light else 'accent@0.12',
                     stroke='accent', rx=rx)
        set_style(d, nid, strokeWidth=1.2)
    else:
        nid = d.node(cid, x, y, w, h, '', kind=None, tag=tag, fill='#ffffff' if light else 'ink@0.06',
                     stroke=(stroke or 'ink@0.25') if light else 'ink@0.20', rx=rx)
    nc = 'accent' if focal else 'ink'
    cx = x + w / 2
    label(d, cx, y + name_dy, name, 12 if focal else 11, role='node-name', color=nc, parent=nid, origin=(x, y))
    if sub_dy is None:
        sub_dy = 14 if focal else 12
    sid = label(d, cx, y + name_dy + sub_dy, sub, 8, color='accent' if focal else 'muted',
                parent=nid, origin=(x, y))
    if focal:
        set_style(d, sid, textOpacity=75)  # original: accent subtitle at opacity 0.75
    ix, iy = ico_xy
    icon(d, ico, ix, iy, 24, 'accent' if focal else 'ink', parent=nid, origin=(x, y))
    return nid


def bar(d, cid, x, y, w, h, fill, stroke, rx=4):
    """Orchestration / cross-cutting strip: a vertex with an empty label (text added as children)."""
    nid = d.node(cid, x, y, w, h, '', kind=None, fill=fill, stroke=stroke, rx=rx)
    set_style(d, nid, strokeWidth=0.8)
    return nid


def swatch(d, sid, x, y, fill, stroke, dashed=None, width=1):
    s = d.shape(sid, x, y, 20, 12, fill=fill, stroke=stroke, dashed=dashed, rx=3, stroke_width=width, layer='top')
    return s


def legend_text(d, x, by, txt):
    return label(d, x, by, txt, 8.5, role='node-name', color='muted', anchor='start', bold=False)


# ---------------------------------------------------------------------------------------
# The horizontal example
# ---------------------------------------------------------------------------------------

def build(skin='light'):
    light = skin == 'light'
    d = Diagram('high-level' + ('' if light else '-dark'), 1000, 540 + OY, skin=skin, profile='default')
    d.title('High-level architecture · End-to-end stack', eyebrow='Architecture · Diagram Design', x=4)

    # phase banner: effective_w = 1000 (no vertical chevrons), 5 x 200
    chevrons(d, skin, [0, 200, 400, 600, 800, 1000],
             ['DATA SOURCES', 'INGESTION', 'STORAGE', 'TRANSFORMATION & ANALYSIS', 'VISUALIZATION'], 1000)

    # structural zones
    d.zone('sources', 4, 40 + OY, 152, 336, fill='ink@0.02' if light else 'ink@0.03',
           stroke='ink@0.20' if light else 'ink@0.22', dashed='6 3', rx=6)
    label(d, 80, 52 + OY, 'SOURCES', 7, role='eyebrow', color='muted', bold=False, id='sources-t')
    k8s = d.zone('cluster', 164, 40 + OY, 832, 336, fill='ink@0.02' if light else 'ink@0.03', stroke='ink@0.18', rx=8)
    set_style(d, k8s, strokeWidth=1.2)

    # identity bar (cross-cutting, neutral in this example)
    idb = bar(d, 'identity', 4, 388 + OY, 992, 40, 'ink@0.05' if light else 'ink@0.06',
              'ink@0.20' if light else 'ink@0.18', rx=6)
    o = (4, 388 + OY)
    icon(d, 'shield', 16, 398 + OY, 20, 'muted', parent=idb, origin=o)
    label(d, 500, 410 + OY, 'Identity Manager', 10, role='node-name', color='ink', parent=idb, origin=o)
    label(d, 500, 422 + OY, '(Active Directory)', 8, parent=idb, origin=o)

    # sources (w=132 h=64 at x=12)
    src = {}
    for key, y, name, sub, ico in [('web', 60, 'WEB', 'Census · Survey · Admin', 'globe'),
                                   ('ftp', 140, 'FTP', 'Census · Business', 'upload'),
                                   ('db', 220, 'DB Connection', 'CDC · SQL · API', 'database'),
                                   ('legacy', 304, 'Legacy System', 'Trade data', 'server')]:
        src[key] = component(d, key, 12, y + OY, 132, 64, name, sub, 'EXT', ico, skin, stroke='ink@0.22',
                             ico_xy=(66, y + 6 + OY))

    # orchestration bar
    af = bar(d, 'airflow', 176, 52 + OY, 808, 44, 'ink@0.05' if light else 'ink@0.06', 'ink@0.18')
    o = (176, 52 + OY)
    icon(d, 'airflow', 950, 58 + OY, 24, 'muted', parent=af, origin=o)
    label(d, 564, 71 + OY, 'Orchestration / Workflow Automation', 10, role='node-name', color='ink', parent=af, origin=o)
    label(d, 564, 84 + OY, '(Apache Airflow)', 8, parent=af, origin=o)

    # cluster components
    nifi = component(d, 'nifi', 176, 112 + OY, 152, 80, 'Apache NiFi', 'Collect · route · transform', 'COLL', 'nifi',
                     skin, ico_xy=(240, 118 + OY))
    trino = component(d, 'trino', 372, 104 + OY, 160, 72, 'Trino', 'SQL · data virtualization', 'VIRT', 'trino',
                      skin, ico_xy=(440, 110 + OY))
    minio = component(d, 'minio', 372, 208 + OY, 160, 80, 'MinIO / S3', 'Object store · S3-API', 'STORE', 'minio',
                      skin, focal=True, name_dy=44, ico_xy=(440, 214 + OY), rx=8,
                      sub_dy=16)  # original: name 252, subtitle 268
    model = component(d, 'model', 600, 144 + OY, 164, 80, 'Data Modeling', 'Notebook · Python · R', 'ANLZ', 'jupyter',
                      skin, ico_xy=(670, 150 + OY))
    dash = component(d, 'dash', 820, 144 + OY, 152, 80, 'Dashboards', 'Superset · reports', 'DASH', 'superset',
                     skin, ico_xy=(884, 150 + OY))

    # Kubernetes label, bottom-left of the boundary (children of the cluster zone)
    icon(d, 'kubernetes', 180, 348 + OY, 20, 'muted', parent=k8s, origin=(164, 40 + OY))
    label(d, 204, 362 + OY, 'Kubernetes', 8, role='node-name', color='muted', anchor='start', bold=False,
          parent=k8s, origin=(164, 40 + OY))

    # connectors (ports and bends taken from the original path coordinates)
    sec = dict(width=1)
    d.edge(src['web'], nifi, exit=(116 / 132, 1), entry=(0, 0.25), points=[(128, 132 + OY)], **sec)
    d.edge(src['ftp'], nifi, exit=(1, 0.5), entry=(0, 0.75), **sec)
    d.edge(src['db'], nifi, exit=(1, 0.5), entry=(28 / 152, 1), points=[(204, 252 + OY)], **sec)
    d.edge(src['legacy'], nifi, exit=(1, 0.5), entry=(52 / 152, 1), points=[(228, 336 + OY)], **sec)
    for tgt, (tx, tw), cx in [(trino, (372, 160), 452), (model, (600, 164), 682), (dash, (820, 152), 896)]:
        e = d.edge(af, tgt, exit=((cx - 176) / 808, 1), entry=((cx - tx) / tw, 0), dashed='4 3', width=1, hop=False)
        set_style(d, e, endSize=5)  # arrow-sm
    d.edge(nifi, trino, exit=(1, 0.35), entry=(0, 0.5), **sec)
    d.edge(nifi, minio, exit=(1, 0.65), entry=(0, 0.5), points=[(352, 164 + OY), (352, 248 + OY)], kind='accent',
           hop=False)
    d.edge(trino, minio, exit=(0.45, 1), entry=(0.45, 0), **sec)
    d.edge(minio, trino, exit=(0.55, 0), entry=(0.55, 1), kind='ink@0.30' if light else 'ink@0.25', dashed='4 3',
           width=1)
    d.edge(trino, model, exit=(1, 0.5), entry=(0, 0.3), points=[(564, 140 + OY), (564, 168 + OY)], **sec)
    d.edge(minio, model, exit=(1, 0.5), entry=(0, 0.7), points=[(564, 248 + OY), (564, 200 + OY)], kind='accent',
           hop=False)
    d.edge(model, dash, exit=(1, 0.5), entry=(0, 0.5), **sec)

    # legend (hand-built at the original positions; the line samples carry no arrowheads)
    ly = 440 + OY
    d.line(40, ly, 960, ly, color='ink@0.10' if light else 'ink@0.18', width=0.8, id='legend-rule', layer='top')
    label(d, 40, 456 + OY, 'LEGEND', 8, role='eyebrow', color='muted', anchor='start', bold=False, id='legend-title')
    sy = 464 + OY
    swatch(d, 'leg-ext', 40, sy, 'none', 'ink@0.30', dashed='4 3')
    legend_text(d, 68, 474 + OY, 'External source · outside cluster')
    swatch(d, 'leg-k8s', 252, sy, 'ink@0.04' if light else 'ink@0.06', 'ink@0.25' if light else 'ink@0.20')
    legend_text(d, 280, 474 + OY, 'Kubernetes boundary')
    swatch(d, 'leg-focal', 436, sy, 'accent@0.10' if light else 'accent@0.14', 'accent', width=1.2)
    legend_text(d, 464, 474 + OY, 'Focal component (MinIO)')
    d.line(648, 466 + OY, 668, 466 + OY, color='accent', width=1.2, id='leg-primary', layer='top')
    legend_text(d, 676, 471 + OY, 'Primary data path')
    d.line(808, 466 + OY, 828, 466 + OY, color='ink@0.35', width=1, dashed='4 3', id='leg-trigger', layer='top')
    legend_text(d, 836, 471 + OY, 'Orchestration trigger')
    return d


if __name__ == '__main__':
    run(build)
