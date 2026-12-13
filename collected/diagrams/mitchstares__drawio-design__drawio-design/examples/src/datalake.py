"""Datalake: port of diagram-design assets/example-datalake.html (open data lake, end-to-end stack).

Coordinates are the original SVG's (viewBox 1000x488), shifted down by OY=80 for the on-canvas title.

Library gaps worked around here (ddio is frozen):
- node() centres the name in the box and has no icon slot; the original stacks tag, 24px icon, name and
  sublabel. Each box is a shape() with the name, sublabel, tag chip and icon as child cells, so the whole
  box drags as one and its connectors follow.
- path() has no parent and takes absolute M/L/Q/C/A/Z commands only. svg_path() below converts the
  original icon path data (relative commands, H/V/S/T, implicit repeats, packed numbers and arc flags)
  and child_icon() writes the stencil as a child of its box with the library's own helpers. The outline
  icons need round caps (the database dots are zero-length segments), so their stencil gets
  <linecap cap="round"/> and <linejoin join="round"/>.
- edge() labels are fixed to soft, 8px. restyle() sets SQL to accent 7px and WRITE to 7px.
- Translucent text (tag text ink@0.55, MinIO sublabel at 0.75) would be composited to an off-palette hex,
  so the cells keep the role colour and carry draw.io's textOpacity instead.
- There is no pattern fill. The 22px dot grid (r=0.9, ink@0.10 at layer opacity 0.55) is one path()
  stencil of 1,058 dots, each two half-circle arcs, filled ink@0.06 (0.10 x 0.55, rounded). It covers the
  original SVG area (1000x488 at y=OY), behind the zones.
- legend() is a fixed swatch set; the original's legend (20x12 swatches, line samples at fixed x) is built
  by hand after legend()'s rule-and-eyebrow pattern.

Not reproduced:
- The write-back connector is ink@0.30 with a muted arrowhead in the original; draw.io's edge opacity
  applies to the whole edge, so the arrowhead is ink@0.30 too.
"""
import math
import re
from _common import run
from ddio import Diagram, stencil, _path_xml

OY = 80

ICONS = [  # (svg x, svg y, viewBox size, paint, path data) from the original inline <svg> icons
    (72, 66, 24, 'stroke', ['M3 7a3 3 0 0 1 3 -3h12a3 3 0 0 1 3 3v2a3 3 0 0 1 -3 3h-12a3 3 0 0 1 -3 -3', 'M3 15a3 3 0 0 1 3 -3h12a3 3 0 0 1 3 3v2a3 3 0 0 1 -3 3h-12a3 3 0 0 1 -3 -3l0 -2', 'M7 8l0 .01', 'M7 16l0 .01']),
    (72, 170, 24, 'stroke', ['M4 6a8 3 0 1 0 16 0a8 3 0 1 0 -16 0', 'M4 6v6a8 3 0 0 0 16 0v-6', 'M4 12v6a8 3 0 0 0 16 0v-6']),
    (244, 66, 24, 'fill', ['M11.648 0a.093.093 0 0 0-.084.053A30.71 30.71 0 0 1 8.592 4.73c-2.09 2.728-5.145 6.466-5.145 10.364a8.201 8.201 0 0 0 8.201 8.2v-5.003c0-.106.087-.193.194-.193h2.81v-2.813c0-.106.087-.191.194-.191h5.004c0-3.9-3.056-7.636-5.145-10.364A30.712 30.712 0 0 1 11.732.053.094.094 0 0 0 11.648 0zm-1.632 3.867c.05 0 .08.034.037.112-.11.197-.218.397-.328.593-.396.702-.819 1.389-1.23 2.08-.196-.032-.39-.06-.585-.088.495-.651 1-1.296 1.48-1.959.153-.209.302-.423.454-.634a.24.24 0 0 1 .172-.104zM7.44 7.186c.221.035.444.076.666.119-.073.129-.15.256-.223.383a29.073 29.073 0 0 0-1.625 3.261c-.874 2.123-1.383 4.444-.77 6.707a8.222 8.222 0 0 0 2.217 3.74c.083.083-.02.216-.119.155a7.568 7.568 0 0 1-.93-.686A7.674 7.674 0 0 1 4.1 16.248c-.329-2.156.387-4.246 1.418-6.115a27.44 27.44 0 0 1 1.92-2.947zm7.931 8.435a.193.193 0 0 0-.191.191V18.3h2.677V15.62zm3.299 0V18.3h1.348a7.975 7.975 0 0 0 .515-2.678zm-6.303 3.004a.193.193 0 0 0-.191.193v2.485h2.678v-2.678Zm3.295.484v2.68h2.115a.562.562 0 0 0 .399-.162v-.004a.562.562 0 0 0 .16-.397V19.11zm3.674.182v1.98a7.999 7.999 0 0 0 1.217-1.98zm-6.969 2.824a.193.193 0 0 0-.191.192v1.672a7.997 7.997 0 0 0 2.678-.516v-1.348zm3.48.668V24a8.008 8.008 0 0 0 1.98-1.217z']),
    (244, 170, 24, 'fill', ['M17.195 16.822l4.002-4.102C23.55 10.308 23.934 5.154 24 .43a.396.396 0 0 0-.246-.373.392.392 0 0 0-.437.09l-6.495 6.658-4.102-4.003C10.309.45 5.154.066.43 0H.423a.397.397 0 0 0-.277.683l6.658 6.494-4.003 4.103C.45 13.692.065 18.846 0 23.57a.398.398 0 0 0 .683.282l6.494-6.657 3.934 3.837.17.165c2.41 2.353 7.565 2.737 12.288 2.803h.006a.397.397 0 0 0 .277-.683l-6.657-6.495z']),
    (460, 108, 24, 'fill', ['M13.2072.006c-.6216-.0478-1.2.1943-1.6211.582a2.15 2.15 0 0 0-.0938 3.0352l3.4082 3.5507a3.042 3.042 0 0 1-.664 4.6875l-.463.2383V7.2853a15.4198 15.4198 0 0 0-8.0174 10.4862v.0176l6.5487-3.3281v7.621L13.7794 24V13.6817l.8965-.4629a4.4432 4.4432 0 0 0 1.2207-7.0292l-3.371-3.5254a.7489.7489 0 0 1 .037-1.0547.7522.7522 0 0 1 1.0567.0371l.4668.4863-.006.0059 4.0704 4.2441a.0566.0566 0 0 0 .082 0 .06.06 0 0 0 0-.0703l-3.1406-5.1425-.1484.1425.1484-.1445C14.4945.3926 13.8287.0538 13.2072.006Zm-.9024 9.8652v2.9941l-4.1523 2.1484a13.9787 13.9787 0 0 1 2.7676-3.9277 14.1784 14.1784 0 0 1 1.3847-1.2148z']),
    (676, 66, 24, 'fill', ['M14.124 16.8529a.1615.1615 0 1 1 .1576.1614.1577.1577 0 0 1-.1576-.1614zm-5.607-.1576a.1614.1614 0 1 0 0 .3228.1614.1614 0 0 0 0-.3228zm10.1341-.6648v1.9869c-.031.5788-.524 1.0237-1.1029.9954h-.3843a5.0596 5.0596 0 0 1-1.1298 1.7178.3192.3192 0 0 0 0 .465l.2382.2191a.3036.3036 0 0 1 .0385.4304c-1.126 1.3835-2.9669 2.1521-5.0498 2.1521a6.575 6.575 0 0 1-4.8192-1.8985c-.0029-.0032-.0059-.0063-.0087-.0096a.6302.6302 0 0 1 .0548-.8896c.137-.1265.1371-.3462 0-.4727a4.944 4.944 0 0 1-1.126-1.714h-.3497c-.5797.0284-1.0737-.416-1.1068-.9954v-1.9869c.0351-.5779.5286-1.02 1.1068-.9915h.2728a5.7648 5.7648 0 0 1 2.0791-3.0936c-.4227-1.0991-1.1529-3.2551-1.226-5.0075C6.0229 4.4705 6.2189.078 7.8253.001c1.6064-.0768 1.3719 4.0275 1.0991 6.6946a32.732 32.732 0 0 0-.123 4.4503 6.994 6.994 0 0 1 2.4826-.4304 7.2414 7.2414 0 0 1 1.7371.2075c.2614-1.2682.8762-3.574 2.0292-5.1958 1.6717-2.352 3.4357-4.7808 4.6116-4.1006 1.176.6802-.3074 3.1398-1.3297 4.4272-1.0222 1.2874-2.7862 3.2089-3.3742 4.2274-.2114.3843-.4304.8032-.5956 1.1529a5.7375 5.7375 0 0 1 2.9169 3.6125h.073v-2.3058a.3075.3075 0 0 0-.1806-.2844.9148.9148 0 0 1-.5573-.8148 1.0184 1.0184 0 0 1 .9045-.9044c.5593-.0598 1.061.3452 1.1208.9044a.9187.9187 0 0 1-.5534.8148.3074.3074 0 0 0-.1691.2844v2.1522a.3113.3113 0 0 0 .1691.2805.9724.9724 0 0 1 .5648.857z']),
    (676, 170, 100, 'fill', ['M11.8,26.4c-0.1,2.2,0.9,3.4,2.3,4.5c9,7.4,18,14.8,27,22.2c2.5,2.1,2.7,3.5,1,6.2c-4.4,6.7-8.8,13.4-13.2,20.1c-1.7,2.5-3.2,2.9-5.9,1.4c-2.8-1.6-5.6-3.2-8.4-4.8c-3.2-1.8-4.8-4.6-4.8-8.3c0-11.8,0-23.6,0-35.5C9.8,30.2,10.3,28.4,11.8,26.4z', 'M87.9,73.8c0.6-2.3-0.5-3.5-1.9-4.6c-9-7.4-17.9-14.7-26.8-22.1c-2.9-2.4-3.1-3.6-1.1-6.7c4.3-6.6,8.7-13.2,13-19.8c1.7-2.6,3.3-2.9,6-1.4c2.8,1.6,5.6,3.2,8.3,4.8c3.2,1.8,4.7,4.5,4.7,8.2c0,11.9,0,23.7,0,35.6C90.2,69.9,89.6,71.9,87.9,73.8z', 'M67.1,56.8c0.6,0.4,17.3,14.1,17.5,14.3c2.4,2.2,2.2,4.1-0.6,5.8C76.8,81,57.3,92.1,54.8,93.6c-3.2,1.9-6.4,1.9-9.6,0c-4.6-2.7-9.2-5.3-13.8-8c-2.2-1.3-2.2-2.7,0-3.9C42.3,75.5,53.1,69.2,64,63C66.5,61.6,68.2,60.1,67.1,56.8z', 'M32.9,43.2c-0.6-0.4-17.3-14.1-17.5-14.3c-2.4-2.2-2.2-4.1,0.6-5.8C23.2,19,42.7,7.9,45.2,6.4c3.2-1.9,6.4-1.9,9.6,0c4.6,2.7,9.2,5.3,13.8,8c2.2,1.3,2.2,2.7,0,3.9C57.7,24.5,46.9,30.8,36,37C33.5,38.4,31.8,39.9,32.9,43.2z']),
    (872, 66, 24, 'fill', ['M6.168 6.045C2.603 6.045 0 8.579 0 12.014c0 3.434 2.603 5.941 6.168 5.941 2.184 0 3.888-1.026 5.775-3.078 1.53 2.033 4.037 3.136 5.89 3.078 3.566 0 6.167-2.503 6.167-5.941 0-3.438-2.601-5.97-6.168-5.97-2.864 0-5.138 2.425-5.771 3.173-.76-.9-1.674-1.665-2.682-2.274-1.019-.588-2.084-.898-3.211-.898z']),
    (872, 158, 24, 'fill', ['M7.157 22.201A1.784 1.799 0 0 1 5.374 24a1.784 1.799 0 0 1-1.784-1.799 1.784 1.799 0 0 1 1.784-1.799 1.784 1.799 0 0 1 1.783 1.799zM20.582 1.427a1.415 1.427 0 0 1-1.415 1.428 1.415 1.427 0 0 1-1.416-1.428A1.415 1.427 0 0 1 19.167 0a1.415 1.427 0 0 1 1.415 1.427zM4.992 3.336A1.047 1.056 0 0 1 3.946 4.39a1.047 1.056 0 0 1-1.047-1.055A1.047 1.056 0 0 1 3.946 2.28a1.047 1.056 0 0 1 1.046 1.056zm7.336 1.517c3.769 0 7.06 1.38 8.768 3.424a9.363 9.363 0 0 0-3.393-4.547 9.238 9.238 0 0 0-5.377-1.728A9.238 9.238 0 0 0 6.95 3.73a9.363 9.363 0 0 0-3.394 4.547c1.713-2.04 5.004-3.424 8.772-3.424zm.001 13.295c-3.768 0-7.06-1.381-8.768-3.425a9.363 9.363 0 0 0 3.394 4.547A9.238 9.238 0 0 0 12.33 21a9.238 9.238 0 0 0 5.377-1.729 9.363 9.363 0 0 0 3.393-4.547c-1.712 2.044-5.003 3.425-8.772 3.425z']),
    (872, 250, 24, 'fill', ['M14.25.18l.9.2.73.26.59.3.45.32.34.34.25.34.16.33.1.3.04.26.02.2-.01.13V8.5l-.05.63-.13.55-.21.46-.26.38-.3.31-.33.25-.35.19-.35.14-.33.1-.3.07-.26.04-.21.02H8.77l-.69.05-.59.14-.5.22-.41.27-.33.32-.27.35-.2.36-.15.37-.1.35-.07.32-.04.27-.02.21v3.06H3.17l-.21-.03-.28-.07-.32-.12-.35-.18-.36-.26-.36-.36-.35-.46-.32-.59-.28-.73-.21-.88-.14-1.05-.05-1.23.06-1.22.16-1.04.24-.87.32-.71.36-.57.4-.44.42-.33.42-.24.4-.16.36-.1.32-.05.24-.01h.16l.06.01h8.16v-.83H6.18l-.01-2.75-.02-.37.05-.34.11-.31.17-.28.25-.26.31-.23.38-.2.44-.18.51-.15.58-.12.64-.1.71-.06.77-.04.84-.02 1.27.05zm-6.3 1.98l-.23.33-.08.41.08.41.23.34.33.22.41.09.41-.09.33-.22.23-.34.08-.41-.08-.41-.23-.33-.33-.22-.41-.09-.41.09zm13.09 3.95l.28.06.32.12.35.18.36.27.36.35.35.47.32.59.28.73.21.88.14 1.04.05 1.23-.06 1.23-.16 1.04-.24.86-.32.71-.36.57-.4.45-.42.33-.42.24-.4.16-.36.09-.32.05-.24.02-.16-.01h-8.22v.82h5.84l.01 2.76.02.36-.05.34-.11.31-.17.29-.25.25-.31.24-.38.2-.44.17-.51.15-.58.13-.64.09-.71.07-.77.04-.84.01-1.27-.04-1.07-.14-.9-.2-.73-.25-.59-.3-.45-.33-.34-.34-.25-.34-.16-.33-.1-.3-.04-.25-.02-.2.01-.13v-5.34l.05-.64.13-.54.21-.46.26-.38.3-.32.33-.24.35-.2.35-.14.33-.1.3-.06.26-.04.21-.02.13-.01h5.84l.69-.05.59-.14.5-.21.41-.28.33-.32.27-.35.2-.36.15-.36.1-.35.07-.32.04-.28.02-.21V6.07h2.09l.14.01zm-6.47 14.25l-.23.33-.08.41.08.41.23.33.33.23.41.08.41-.08.33-.23.23-.33.08-.41-.08-.41-.23-.33-.33-.23-.41-.08-.41.08z']),
]


def svg_path(d, scale=1.0):
    """SVG path data -> absolute ddio path commands (M L Q C A Z), scaled."""
    toks = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d)
    i, cmds = 0, []
    x = y = sx = sy = 0.0
    prev_c = prev_q = None   # last cubic / quad control point (absolute) for S / T
    op = None

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v

    def flag():
        """Arc flags may be packed into the next number token ('01.5' = 0, 1, .5)."""
        nonlocal i
        t = toks[i]
        if t in ('0', '1'):
            i += 1
            return int(t)
        toks[i] = t[1:]
        return int(t[0])

    S = lambda *v: tuple(round(a * scale, 4) for a in v)
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            op = toks[i]; i += 1
        elif op in ('M', 'm'):
            op = 'L' if op == 'M' else 'l'   # implicit lineto after moveto
        rel = op.islower()
        o = op.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if o == 'Z':
            cmds.append(('Z',)); x, y = sx, sy; prev_c = prev_q = None
            op = None
            continue
        if o == 'M':
            x, y = ox + num(), oy + num(); sx, sy = x, y
            cmds.append(('M',) + S(x, y)); prev_c = prev_q = None
        elif o == 'L':
            x, y = ox + num(), oy + num()
            cmds.append(('L',) + S(x, y)); prev_c = prev_q = None
        elif o == 'H':
            x = ox + num(); cmds.append(('L',) + S(x, y)); prev_c = prev_q = None
        elif o == 'V':
            y = oy + num(); cmds.append(('L',) + S(x, y)); prev_c = prev_q = None
        elif o in ('C', 'S'):
            if o == 'C':
                x1, y1 = ox + num(), oy + num()
            else:
                x1, y1 = (2 * x - prev_c[0], 2 * y - prev_c[1]) if prev_c else (x, y)
            x2, y2 = ox + num(), oy + num()
            x, y = ox + num(), oy + num()
            cmds.append(('C',) + S(x1, y1, x2, y2, x, y)); prev_c, prev_q = (x2, y2), None
        elif o in ('Q', 'T'):
            if o == 'Q':
                x1, y1 = ox + num(), oy + num()
            else:
                x1, y1 = (2 * x - prev_q[0], 2 * y - prev_q[1]) if prev_q else (x, y)
            x, y = ox + num(), oy + num()
            cmds.append(('Q',) + S(x1, y1, x, y)); prev_q, prev_c = (x1, y1), None
        elif o == 'A':
            rx, ry, rot = num(), num(), num()
            large, sweep = flag(), flag()
            x, y = ox + num(), oy + num()
            cmds.append(('A', round(rx * scale, 4), round(ry * scale, 4), rot, large, sweep) + S(x, y))
            prev_c = prev_q = None
    return cmds


def restyle(d, cid, **kv):
    """Library gap: patch style keys on a cell already written."""
    for layer in d.layers.values():
        for i, cell in enumerate(layer):
            if cell.startswith(f'<mxCell id="{cid}"'):
                m = re.search(r'style="([^"]*)"', cell)
                parts = dict(p.split('=', 1) if '=' in p else (p, None) for p in m.group(1).split(';') if p)
                parts.update(kv)
                new = ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in parts.items())
                layer[i] = cell[:m.start(1)] + new + cell[m.end(1):]
                return cid
    raise KeyError(cid)


def child_icon(d, parent, id, x, y, vb, paint, paths, color):
    """A 24x24 icon stencil as a child of its box. vb is the original viewBox size (24 or 100)."""
    cmds = [c for p in paths for c in svg_path(p, 24 / vb)]
    xml = _path_xml(cmds, 24, 24, paint == 'fill', paint == 'stroke')
    if paint == 'stroke':
        xml = xml.replace('<foreground>', '<foreground><linecap cap="round"/><linejoin join="round"/>')
    st = {'shape': f'stencil({stencil(xml)})'}
    d._paint(st, 'fillColor', color if paint == 'fill' else None)
    d._paint(st, 'strokeColor', color if paint == 'stroke' else None)
    st['strokeWidth'] = '1.5'
    return d._vertex(d._id(id), '', st, x, y, 24, 24, parent=parent)


def chip(d, parent, id, w, label, stroke, color, opacity):
    """Type tag chip at (8, 6) in its box: rx=2, 0.8 stroke, 7px mono caps."""
    st = d._text_style('eyebrow', color, size=7)
    st.pop('text')
    d._paint(st, 'strokeColor', stroke)
    st.update({'strokeWidth': '0.8', 'rounded': '1', 'arcSize': '4', 'absoluteArcSize': '1', 'textOpacity': str(opacity)})
    return d._vertex(d._id(id), label, st, 8, 6, w, 12, parent=parent)


def build(skin='light'):
    dark = skin == 'dark'
    d = Diagram('datalake' + ('-dark' if dark else ''), 1000, 488 + OY, skin=skin, profile='default')
    d.title('Open data lake · End-to-end stack', eyebrow='Architecture · Diagram Design', x=4)
    dots = []
    for i in range(46):
        for j in range(23):
            cx, cy = 1 + 22 * i, 1 + 22 * j
            dots += [('M', cx - 0.9, cy), ('A', 0.9, 0.9, 0, 0, 1, cx + 0.9, cy),
                     ('A', 0.9, 0.9, 0, 0, 1, cx - 0.9, cy), ('Z',)]
    d.path('dots', 0, OY, 1000, 488, dots, fill='ink@0.06', stroke='none', layer='zones')
    box_fill, box_stroke = ('ink@0.06', 'ink@0.20') if dark else ('#ffffff', 'ink@0.25')
    tag_stroke, tag_op = ('ink@0.25', 45) if dark else ('ink@0.30', 55)

    # Zones: tinted columns, label centred inside the top edge (baseline 44, 7px), no mask.
    zfill = 'ink@0.03' if dark else 'ink@0.02'
    zones = [('sources', 4, 160, 200, 'SOURCES', False), ('ingest', 176, 160, 200, 'INGEST', False),
             ('lake', 380, 184, 160, 'DATA LAKE', True), ('query', 600, 168, 200, 'QUERY', False),
             ('consume', 804, 164, 280, 'CONSUME', False)]
    for zid, zx, zw, zh, label, focal in zones:
        if focal:
            d.zone(zid, zx, 32 + OY, zw, zh, fill='accent@0.06' if dark else 'accent@0.04',
                   stroke='accent@0.22' if dark else 'accent@0.20')
        else:
            d.zone(zid, zx, 32 + OY, zw, zh, fill=zfill, stroke='ink@0.10')
        d.text(zx, 36 + OY, zw, 10, label, role='eyebrow', size=7, color='accent' if focal else 'muted',
               align='center', id=f'{zid}-label')

    icons = {(ix, iy): (vb, paint, paths) for ix, iy, vb, paint, paths in ICONS}

    def box(nid, x, y, w, name, sub, tag, tw):
        cid = d.shape(nid, x, y + OY, w, 56, fill=box_fill, stroke=box_stroke, rx=6)
        chip(d, cid, f'{nid}-tag', tw, tag, tag_stroke, 'ink', tag_op)
        ix, iy = next(k for k in icons if x <= k[0] < x + w and y <= k[1] < y + 56)
        vb, paint, paths = icons[(ix, iy)]
        child_icon(d, cid, f'{nid}-icon', ix - x, iy - y, vb, paint, paths, 'ink')
        d.text(0, 31, w, 14, name, role='node-name', size=11, color='ink', align='center', parent=cid, id=f'{nid}-name')
        d.text(0, 45, w, 12, sub, role='sublabel', size=8, color='muted', align='center', parent=cid, id=f'{nid}-sub')
        return cid

    app = box('app', 16, 60, 136, 'App servers', 'Events · logs', 'EXT', 26)
    db = box('db', 16, 164, 136, 'Databases', 'CDC · exports', 'EXT', 26)
    nifi = box('nifi', 188, 60, 136, 'Apache NiFi', 'Route · transform', 'FLOW', 28)
    air = box('airflow', 188, 164, 136, 'Airflow', 'DAG scheduling', 'ORCH', 28)
    trino = box('trino', 616, 60, 144, 'Trino', 'SQL · any format', 'QUERY', 36)
    star = box('starrocks', 616, 164, 144, 'StarRocks', 'MPP · hot layer', 'OLAP', 28)
    sup = box('superset', 816, 60, 136, 'Superset', 'Dashboards', 'BI', 18)
    jup = box('jupyter', 816, 152, 136, 'JupyterLab', 'Exploration', 'NB', 22)
    py = box('python', 816, 244, 136, 'Python', 'Batch · ML', 'PROC', 32)

    # MinIO, the focal store: 160x80, rx 8, accent 1.2
    minio = d.shape('minio', 392, 100 + OY, 160, 80, fill='accent@0.10' if dark else 'accent@0.08', stroke='accent',
                    rx=8, stroke_width=1.2)
    chip(d, minio, 'minio-tag', 36, 'STORE', 'accent@0.50', 'accent', 80)
    vb, paint, paths = icons[(460, 108)]
    child_icon(d, minio, 'minio-icon', 68, 8, vb, paint, paths, 'accent')
    d.text(0, 36, 160, 16, 'MinIO', role='node-name', size=12, color='accent', align='center', parent=minio, id='minio-name')
    sub = d.text(0, 56, 160, 12, 'Object store · S3-API', role='sublabel', size=8, color='accent', align='center',
                 parent=minio, id='minio-sub')
    restyle(d, sub, textOpacity='75')

    # Connectors: the original's exact ports and bend points (y + OY).
    def e(src, dst, sy, sh, ey, eh, pts=(), ex=1, en=0, **kw):
        """Right side of src at y=sy -> left side of dst at y=ey (box tops sh / eh, original coordinates)."""
        return d.edge(src, dst, exit=ex if isinstance(ex, tuple) else (1, round((sy - sh[0]) / sh[1], 4)),
                      entry=en if isinstance(en, tuple) else (0, round((ey - eh[0]) / eh[1], 4)),
                      points=[(px, py_ + OY) for px, py_ in pts], **kw)

    m = dict(kind='default', width=1, hop=False)
    e(app, nifi, 88, (60, 56), 88, (60, 56), **m)
    e(db, air, 192, (164, 56), 192, (164, 56), **m)
    e(nifi, minio, 80, (60, 56), 120, (100, 80), [(358, 80), (358, 120)], **m)
    e(air, minio, 200, (164, 56), 160, (100, 80), [(358, 200), (358, 160)], **m)
    # 552..584 = 32, 584 vertical 128->88 = 40, 584..616 = 32: label at the vertical's midpoint (584,108),
    # text centred at x=600 (16 right of the line), as the original's SQL mask rect.
    sql = e(minio, trino, 128, (100, 80), 88, (60, 56), [(584, 128), (584, 88)], kind='accent', width=1.2, hop=False,
            label='SQL', label_pos=0, label_offset=(16, 0))
    restyle(d, sql, fontSize='7', fontColor=d._font_color('accent'))
    e(minio, star, 152, (100, 80), 188, (164, 56), [(584, 152), (584, 188)], **m)
    e(trino, sup, 88, (60, 56), 88, (60, 56), **m)
    e(trino, jup, 0, 0, 0, 0, [(688, 140), (884, 140)], ex=(0.5, 1), en=(0.5, 0), **m)
    e(star, jup, 180, (164, 56), 180, (152, 56), **m)
    e(star, py, 0, 0, 0, 0, [(688, 240), (884, 240)], ex=(0.5, 1), en=(0.5, 0), **m)
    # Write-back: Python bottom -> gutter y=320 -> MinIO bottom. WRITE centred at (678, 320):
    # route 884,300 -> 884,320 (20) -> 472,320 (412) -> 472,180 (140); 226 of 572 along.
    wb = e(py, minio, 0, 0, 0, 0, [(884, 320), (472, 320)], ex=(0.5, 1), en=(0.5, 1), kind='ink@0.30', width=1,
           dashed='4 3', hop=False, label='WRITE', label_pos=round(2 * 226 / 572 - 1, 3), label_offset=(0, 0))
    restyle(d, wb, fontSize='7')

    # Legend: hairline + LEGEND eyebrow, then the original's swatches at fixed x.
    d.line(40, 432 + OY, 960, 432 + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, 439 + OY, 80, 12, 'LEGEND', role='eyebrow', color='muted', id='legend-title')
    plain = ('ink@0.08', 'ink@0.25') if dark else ('#ffffff', 'ink@0.30')
    swatches = [(40, ('accent@0.12' if dark else 'accent@0.10', 'accent', 1.2), 'MinIO data lake (focal)'),
                (220, plain + (1,), 'Ingest · query tools'),
                (400, plain + (1,), 'BI · notebooks · pipelines')]
    for k, (sx, (f, s, w), label) in enumerate(swatches):
        d.shape(f'legend-sw{k}', sx, 460 + OY, 20, 12, fill=f, stroke=s, rx=3, stroke_width=w, layer='top')
        d.text(sx + 28, 460 + OY, 160, 14, label, role='node-name', size=8.5, bold=False, color='muted', id=f'legend-t{k}')
    d.line(648, 462 + OY, 668, 462 + OY, color='ink@0.30', width=1, dashed='4 3', id='legend-sw3', layer='top')
    d.text(676, 456 + OY, 140, 14, 'Write-back path (batch)', role='node-name', size=8.5, bold=False, color='muted',
           id='legend-t3')
    d.line(820, 462 + OY, 840, 462 + OY, color='accent', width=1.2, id='legend-sw4', layer='top')
    d.text(848, 456 + OY, 120, 14, 'Primary query path', role='node-name', size=8.5, bold=False, color='muted',
           id='legend-t4')
    return d


if __name__ == '__main__':
    run(build)
