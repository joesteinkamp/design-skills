"""ddio - build editorial draw.io diagrams in the Diagram Design style.

A small, dependency-free library. It resolves colours and fonts from the active profile
(the same profiles and project marker that diagram-design uses), and writes an
uncompressed .drawio file made of real vertices and connected orthogonal edges, so a
person can open it in draw.io, drag a box, and keep its arrows.

Typical use (run from the skill's scripts/ folder, or add it to sys.path):

    from ddio import Diagram
    d = Diagram('checkout', 640, 400)                 # slug, canvas width, height
    d.title('Checkout service', eyebrow='Architecture')
    api = d.node('api', 40, 96, 160, 56, 'API gateway', sub='nginx:443', tag='API')
    db = d.node('db', 360, 96, 160, 56, 'Orders DB', sub='postgres:5432', kind='store')
    d.edge(api, db, label='WRITE')
    d.legend([('backend', 'Service'), ('store', 'Store')])
    d.save('checkout.drawio')

Geometry rules the checker enforces: every vertex coordinate and size is a multiple of 4;
text is plain (html=0) and never auto-wrapped; edges are orthogonal. The public API is
frozen: Diagram, and its methods title, node, text, zone, band, shape, path, edge, line,
legend, card, save. See references/library.md for every argument.
"""
from __future__ import annotations

import base64
import os
import re
import urllib.parse
import zlib
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

SKILL_DIR = Path(__file__).resolve().parent.parent
SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,63}$')

# ----------------------------------------------------------------------------------------
# Profile resolution: same rules as diagram-design references/profiles.md
# ----------------------------------------------------------------------------------------

def find_marker(start: Path | None = None) -> Path | None:
    p = (start or Path.cwd()).resolve()
    for d in [p, *p.parents]:
        m = d / '.diagram-design'
        if m.is_file():
            return m
        if (d / '.git').exists():
            break
    return None


def resolve_profile(profile: str | None = None, start: Path | None = None) -> tuple[str, Path]:
    """Return (slug, path) of the effective style guide.

    Order: explicit profile slug, then a valid project marker, then this skill's own
    references/style-guide.md (the shipped default skin).
    """
    lib = Path(os.path.expanduser('~/.diagram-design/profiles'))
    if profile:
        if not SLUG_RE.match(profile):
            raise ValueError(f'invalid profile slug {profile!r}')
        if profile == 'default':
            return 'default', SKILL_DIR / 'references' / 'style-guide.md'
        path = lib / f'{profile}.md'
        if not path.is_file():
            raise FileNotFoundError(f'profile {profile!r} not found in {lib}')
        return profile, path
    marker = find_marker(start)
    if marker:
        text = marker.read_text(encoding="utf-8").strip()
        m = re.fullmatch(r'profile:[ \t]*([a-z0-9][a-z0-9-]{0,63})[ \t]*', text)
        if m:
            return resolve_profile(m.group(1))
    return 'default', SKILL_DIR / 'references' / 'style-guide.md'


_COLOR_RE = re.compile(r'(#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([^)]*\))')


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip('|').split('|')]


def _table(md: str, heading_cols: tuple[str, ...]) -> list[list[str]]:
    """Rows of the first markdown table whose header row starts with heading_cols."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.lstrip().startswith('|'):
            cols = _cells(line)
            if tuple(c.lower() for c in cols[:len(heading_cols)]) == tuple(h.lower() for h in heading_cols):
                rows = []
                for row in lines[i + 2:]:
                    if not row.lstrip().startswith('|'):
                        break
                    rows.append(_cells(row))
                return rows
    return []


def parse_color(value: str) -> tuple[str, float]:
    """'#abc' / '#aabbcc' / 'rgba(r,g,b,a)' -> ('#aabbcc', alpha)."""
    value = value.strip()
    if value.startswith('#'):
        h = value[1:]
        if len(h) == 3:
            h = ''.join(c * 2 for c in h)
        return '#' + h.lower(), 1.0
    nums = [n.strip() for n in value[value.index('(') + 1:-1].split(',')]
    r, g, b = (int(float(n)) for n in nums[:3])
    a = float(nums[3]) if len(nums) > 3 else 1.0
    return f'#{r:02x}{g:02x}{b:02x}', a


class Skin:
    """Colours, fonts and sizes read from a style guide (profile) for one polarity."""

    DEFAULT_SIZES = {'title': 28, 'node-name': 12, 'sublabel': 9, 'eyebrow': 8, 'arrow-label': 8, 'callout': 14}

    def __init__(self, path: Path, polarity: str = 'light'):
        md = path.read_text(encoding="utf-8")
        self.path = path
        self.polarity = polarity
        self.roles: dict[str, tuple[str, float]] = {}
        col = 2 if polarity == 'light' else 3
        for row in _table(md, ('Role', 'Purpose')):
            m = re.match(r'`([a-z0-9-]+)`', row[0])
            if not m or len(row) <= col:
                continue
            c = _COLOR_RE.search(row[col])
            if c:
                self.roles[m.group(1)] = parse_color(c.group(1))
        self.fonts: dict[str, str] = {}
        self.sizes: dict[str, float] = dict(self.DEFAULT_SIZES)
        self.weights: dict[str, int] = {}
        for row in _table(md, ('Role', 'Family')):
            m = re.match(r'`([a-z0-9-]+)`', row[0])
            if not m:
                continue
            role = m.group(1)
            fam = re.sub(r'\s*\(.*?\)', '', row[1]).replace('*', '').strip()
            fam = fam.split(' italic')[0].strip()
            self.fonts[role] = fam
            sz = re.search(r'([\d.]+)\s*(px|rem)', row[2]) if len(row) > 2 else None
            if sz:
                v = float(sz.group(1)) * (16 if sz.group(2) == 'rem' else 1)
                self.sizes[role] = v
            w = re.search(r'\b(\d{3})\b', row[3]) if len(row) > 3 else None
            if w:
                self.weights[role] = int(w.group(1))
        # Node type -> treatment
        self.treatments: dict[str, tuple[str, str, str | None]] = {}
        for row in _table(md, ('Type', 'Fill', 'Stroke')):
            m = re.match(r'`([a-z0-9-]+)`', row[0])
            if m:
                dash = re.search(r'dashed\s*`?([\d]+[ ,][\d]+)', row[2])
                self.treatments[m.group(1)] = (row[1], row[2], dash.group(1).replace(',', ' ') if dash else None)
        # Series palette (chart types): Token | Light | Dark
        scol = 1 if polarity == 'light' else 2
        for row in _table(md, ('Token', 'Light', 'Dark')):
            m = re.match(r'`(series-\d+)`', row[0])
            if m and len(row) > scol:
                c = _COLOR_RE.search(row[scol])
                if c:
                    self.roles.setdefault(m.group(1), parse_color(c.group(1)))
        for need in ('paper', 'ink', 'muted', 'accent'):
            if need not in self.roles:
                raise ValueError(f'{path}: style guide has no `{need}` colour for {polarity}')
        self.font_source = 'system' if re.search(r'Font source:\s*`system`', md) else 'web'
        # Families the guide loads from Google Fonts (any fonts.googleapis.com/css2 link in it).
        self.web_fonts: set[str] = set()
        for url in re.findall(r'https://fonts\.googleapis\.com/css2\?[^"\'\s)<>]+', md):
            for fam in re.findall(r'family=([^:&]+)', url):
                self.web_fonts.add(urllib.parse.unquote_plus(fam))

    # -- colour resolution ---------------------------------------------------------------
    def color(self, spec: str | None) -> tuple[str, float] | None:
        """'ink', 'ink@0.10', 'accent-tint', '#aabbcc', 'none' -> (hex, alpha) or None."""
        if spec is None or spec == 'none':
            return None
        spec = spec.strip().strip('`')
        alpha = 1.0
        m = re.match(r'^\{?([a-z0-9#-]+)\}?\s*(?:@\s*([\d.]+))?$', spec)
        if m and m.group(2):
            spec, alpha = m.group(1), float(m.group(2))
        if spec.startswith('#') or spec.startswith('rgb'):
            h, a = parse_color(spec)
            return h, a * alpha
        if spec in ('white',):
            return '#ffffff', alpha
        if spec not in self.roles:
            raise KeyError(f'unknown colour role {spec!r}; roles: {sorted(self.roles)}')
        h, a = self.roles[spec]
        return h, a * alpha

    def treatment(self, kind: str) -> tuple[str | None, str | None, str | None]:
        """Node treatment -> (fill spec, stroke spec, dash) using role names from the guide."""
        if kind not in self.treatments:
            raise KeyError(f'unknown node kind {kind!r}; kinds: {sorted(self.treatments)}')
        fill, stroke, dash = self.treatments[kind]

        def spec(cell: str) -> str | None:
            cell = cell.replace('`', '')
            c = _COLOR_RE.search(cell)
            if c:
                return c.group(1)
            m = re.match(r'\s*([a-z0-9-]+)(?:\s*@\s*([\d.]+))?', cell)
            if not m or m.group(1) in ('none', 'transparent'):
                return None
            return m.group(1) + (f'@{m.group(2)}' if m.group(2) else '')
        f = spec(fill)
        if self.polarity == 'dark' and f and f.lower() in ('#ffffff', '#fff', 'white'):
            f = 'paper-2'  # a white box inverts to the container colour in dark skins
        return f, spec(stroke), dash

    def font(self, role: str) -> str:
        fam = self.fonts.get(role, 'Geist')
        return fam.split(',')[0].strip().strip("'\"")


# ----------------------------------------------------------------------------------------
# Text metrics: the diagram-design width budget (0.60em sans, 0.62em mono, wide chars 1em)
# ----------------------------------------------------------------------------------------

def _wide(ch: str) -> bool:
    import unicodedata
    return unicodedata.east_asian_width(ch) in ('W', 'F')


def text_width(text: str, size: float, mono: bool = False, tracking_em: float = 0.0) -> float:
    import unicodedata
    adv = 0.62 if mono else 0.60
    w = 0.0
    for ch in text:
        if unicodedata.combining(ch):
            continue
        w += size * (1.0 if _wide(ch) else adv) + size * tracking_em
    return w


def snap(v: float, grid: int = 4) -> int:
    return int(-(-v // grid) * grid)


# ----------------------------------------------------------------------------------------
# Stencils: custom shapes for curves and chart geometry, exported as real <path>s
# ----------------------------------------------------------------------------------------

def stencil(xml: str) -> str:
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = c.compress(urllib.parse.quote(xml, safe='').encode()) + c.flush()
    return base64.b64encode(raw).decode()


def _path_xml(cmds, w, h, fill=True, stroke=True) -> str:
    """cmds: list like [('M',x,y), ('L',x,y), ('C',x1,y1,x2,y2,x,y), ('Q',x1,y1,x,y), ('A',rx,ry,rot,large,sweep,x,y), ('Z',)]
    in the shape's local coordinates (0..w, 0..h)."""
    out = []
    for c in cmds:
        op = c[0].upper()
        if op == 'M':
            out.append(f'<move x="{c[1]:g}" y="{c[2]:g}"/>')
        elif op == 'L':
            out.append(f'<line x="{c[1]:g}" y="{c[2]:g}"/>')
        elif op == 'Q':
            out.append(f'<quad x1="{c[1]:g}" y1="{c[2]:g}" x2="{c[3]:g}" y2="{c[4]:g}"/>')
        elif op == 'C':
            out.append(f'<curve x1="{c[1]:g}" y1="{c[2]:g}" x2="{c[3]:g}" y2="{c[4]:g}" x3="{c[5]:g}" y3="{c[6]:g}"/>')
        elif op == 'A':
            out.append(f'<arc rx="{c[1]:g}" ry="{c[2]:g}" x-axis-rotation="{c[3]:g}" large-arc-flag="{int(c[4])}" '
                       f'sweep-flag="{int(c[5])}" x="{c[6]:g}" y="{c[7]:g}"/>')
        elif op == 'Z':
            out.append('<close/>')
        else:
            raise ValueError(f'unknown path op {c[0]!r}')
    paint = 'fillstroke' if fill and stroke else ('fill' if fill else 'stroke')
    return (f'<shape w="{w:g}" h="{h:g}" aspect="variable" strokewidth="inherit"><foreground>'
            f'<path>{"".join(out)}</path><{paint}/></foreground></shape>')


# ----------------------------------------------------------------------------------------
# Diagram
# ----------------------------------------------------------------------------------------

def _style(d: dict) -> str:
    return ''.join(f'{k}={v};' if v is not None else f'{k};' for k, v in d.items())


class Diagram:
    """One draw.io page in the active skin.

    slug      file stem; used as the page id and as a prefix for every cell id
    width/height  the canvas (the size preset viewBox, e.g. 960x600 doc-inline)
    skin      'light' or 'dark' (reads the matching column of the style guide)
    profile   explicit profile slug; default resolves the project marker
    background  paint the paper colour behind the page (False for a transparent page)
    """

    def __init__(self, slug: str, width: int, height: int, skin: str = 'light', profile: str | None = None,
                 background: bool = True, page_name: str | None = None):
        if not SLUG_RE.match(slug):
            raise ValueError(f'invalid slug {slug!r}')
        self.slug, self.W, self.H = slug, width, height
        # DDIO_PROFILE overrides the profile for previews (examples/src/*.py --profile, brand_sheet.py).
        self.profile_slug, path = resolve_profile(os.environ.get('DDIO_PROFILE') or profile)
        self.skin = Skin(path, skin)
        if os.environ.get('DDIO_SIZES') == 'default':
            # Colour-only preview: keep the shipped type sizes so fixed example layouts still fit.
            self.skin.sizes = dict(Skin(SKILL_DIR / 'references' / 'style-guide.md', skin).sizes)
        self.background = background
        self.page_name = page_name or slug
        self.cells: list[str] = []
        self.layers = {'zones': [], 'edges': [], 'nodes': [], 'top': []}
        self._ids: set[str] = set()
        self._n = 0
        if background:
            # Full-page paper rect, locked, so exports keep the canvas size and margins.
            st = {'rounded': '0', 'strokeColor': 'none', 'locked': '1', 'fillColor': self.skin.color('paper')[0]}
            self._vertex(self._id('bg'), '', st, 0, 0, width, height, layer='zones')

    # -- helpers ----------------------------------------------------------------------------
    def _id(self, local: str | None) -> str:
        if local is None:
            self._n += 1
            local = f'c{self._n}'
        cid = local if local.startswith(self.slug + '-') else f'{self.slug}-{local}'
        if cid in self._ids:
            raise ValueError(f'duplicate cell id {cid}')
        self._ids.add(cid)
        return cid

    def _paint(self, st: dict, key: str, spec: str | None):
        """Set fillColor/strokeColor (+opacity) from a role spec."""
        col = self.skin.color(spec) if spec else None
        if col is None:
            st[key] = 'none'
            return
        hexv, a = col
        st[key] = hexv
        if a < 1:
            st['fillOpacity' if key == 'fillColor' else 'strokeOpacity'] = round(a * 100)

    def _font_color(self, spec: str) -> str:
        hexv, a = self.skin.color(spec)
        if a < 1 and False:  # (kept for reference) composite over paper
            p, _ = self.skin.color('paper')
            pr = [int(p[i:i + 2], 16) for i in (1, 3, 5)]
            cr = [int(hexv[i:i + 2], 16) for i in (1, 3, 5)]
            hexv = '#' + ''.join(f'{round(c * a + q * (1 - a)):02x}' for c, q in zip(cr, pr))
        return hexv

    def _text_style(self, role: str, color: str, size: float | None = None, bold: bool | None = None,
                    italic: bool = False, align: str = 'center', valign: str = 'middle', tracking: float | None = None,
                    upper: bool = False) -> dict:
        fam = self.skin.font(role)
        weight = self.skin.weights.get(role, 400)
        if bold is None:
            bold = weight >= 600
        fs = (1 if bold else 0) | (2 if italic else 0)
        st = {'text': None, 'html': '0', 'whiteSpace': 'nowrap', 'fontFamily': fam, **self._font_source(fam),
              'fontSize': f'{size or self.skin.sizes.get(role, 12):g}', 'fontColor': self._font_color(color),
              'fontStyle': str(fs), 'align': align, 'verticalAlign': valign, 'spacing': '0',
              'strokeColor': 'none', 'fillColor': 'none'}
        a = self.skin.color(color)[1]
        if a < 1:  # translucent text keeps the role hex and sets textOpacity
            st['textOpacity'] = str(round(a * 100))
        return st

    def _font_source(self, fam: str) -> dict:
        """With `Font source: web`, point draw.io at the Google Fonts stylesheet for a web family, so
        draw.io on the web and SVG exports viewed in a browser load it. PNG/PDF export from the CLI
        still needs the family installed."""
        if self.skin.font_source == 'web' and fam in self.skin.web_fonts:
            url = 'https://fonts.googleapis.com/css?family=' + fam.replace(' ', '+')
            return {'fontSource': urllib.parse.quote(url, safe='')}
        return {}

    def _vertex(self, cid, value, style, x, y, w, h, parent='1', layer='nodes', relative=False):
        geo = f'<mxGeometry x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" as="geometry"/>'
        self.layers[layer].append(
            f'<mxCell id={quoteattr(cid)} value={quoteattr(value)} style={quoteattr(_style(style))} '
            f'vertex="1" parent={quoteattr(parent)}>{geo}</mxCell>')
        return cid

    # -- public API -------------------------------------------------------------------------
    def title(self, text: str, eyebrow: str | None = None, x: int = 40, y: int = 24, size: float | None = None,
              subtitle: str | None = None):
        """Page title (title role, serif by default) with an optional mono eyebrow above it and an
        optional subtitle line below it (sans, muted). size overrides the title role size."""
        if eyebrow:
            st = self._text_style('eyebrow', 'muted', align='left', valign='top')
            self._vertex(self._id('eyebrow'), eyebrow.upper(), st, x, y, snap(self.W - 2 * x), 12, layer='top')
            y += 16
        tsize = size or self.skin.sizes['title']
        st = self._text_style('title', 'ink', size=tsize, align='left', valign='top', bold=False)
        th = snap(tsize * 1.3)
        self._vertex(self._id('title'), text, st, x, y, snap(self.W - 2 * x), th, layer='top')
        if subtitle:
            sst = self._text_style('node-name', 'muted', size=14, bold=False, align='left', valign='top')
            self._vertex(self._id('subtitle'), subtitle, sst, x, y + th + 4, snap(self.W - 2 * x), 20, layer='top')

    def text(self, x, y, w, h, value, role='sublabel', color='muted', align='left', valign='middle',
             size=None, bold=None, italic=False, upper=False, id=None, parent=None, mask=False, rotation=None,
             extra=None):
        """Free text. role picks family/size from the guide; color is a role spec.
        mask=True paints a paper rect behind the text (labels that sit on a line or zone border)."""
        if upper:
            value = value.upper()
        st = self._text_style(role, color, size=size, bold=bold, italic=italic, align=align, valign=valign)
        if mask:
            self._paint(st, 'fillColor', mask if isinstance(mask, str) else 'paper')
            st['spacingLeft'] = st['spacingRight'] = '4'
        if rotation is not None:
            st['rotation'] = f'{rotation:g}'
        if extra:
            st.update(extra)
        return self._vertex(self._id(id), value, st, x, y, w, h, parent=parent or '1', layer='top' if parent is None else 'nodes')

    def label(self, cx, baseline, value, role='sublabel', color='muted', size=None, align='center', w=None, **kw):
        """Text placed by its SVG baseline (port helper). cx is the anchor x (centre, left or right edge
        by align); baseline is the SVG y of the text baseline."""
        fs = size or self.skin.sizes.get(role, 12)
        mono = 'mono' in self.skin.font(role).lower()
        w = w or snap(text_width(value, fs, mono=mono) + 8)
        x = cx - w / 2 if align == 'center' else (cx if align == 'left' else cx - w)
        h = fs + 4
        return self.text(x, baseline - 0.35 * fs - h / 2, w, h, value, role=role, color=color, size=size, align=align, **kw)

    def node(self, id, x, y, w, h, name, sub=None, kind='backend', tag=None, fill=None, stroke=None,
             dashed=None, name_color=None, sub_color=None, shape='rect', rx=6, align='center',
             stroke_width=1, tag_color=None, name_top=None, pad=8, sub_gap=4, extra=None, live=False):
        """A component box: name (node-name role) and optional sublabel lines (sublabel role).

        kind     a node treatment from the guide: focal, backend, store, external, input, optional, security
        sub      str or list of str; each line is a child text cell so it moves with the box
        tag      short type tag drawn top-left as a small rectangle (rx=2), e.g. 'API'
        shape    'rect' | 'ellipse' | 'rhombus' | 'hexagon' | 'cylinder' | 'parallelogram' | 'doubleEllipse'
        Returns the cell id for edges.
        """
        f, s, dash = self.skin.treatment(kind) if kind else (None, 'ink', None)
        f = fill or f
        s = stroke or s
        if dashed is not None:
            dash = dashed if isinstance(dashed, str) else ('4 3' if dashed else None)
        cid = self._id(id)
        st = {}
        if shape == 'rect':
            st.update({'rounded': '1' if rx else '0', 'arcSize': str(rx * 2), 'absoluteArcSize': '1'})
        elif shape == 'cylinder':
            st.update({'shape': 'cylinder3', 'boundedLbl': '1', 'backgroundOutline': '1', 'size': '8'})
        else:
            st.update({shape: None} if shape in ('ellipse', 'rhombus', 'doubleEllipse') else {'shape': shape, 'perimeter': f'{shape}Perimeter'})
            if shape == 'hexagon':
                st['size'] = '12'
        self._paint(st, 'fillColor', f)
        self._paint(st, 'strokeColor', s)
        st['strokeWidth'] = f'{stroke_width:g}'
        if dash:
            st.update({'dashed': '1', 'dashPattern': dash})
        subs = [sub] if isinstance(sub, str) else list(sub or [])
        name_size = self.skin.sizes['node-name']
        sub_size = self.skin.sizes['sublabel']
        line = sub_size + 6
        block = name_size + (len(subs) * line)
        ty = (h - block) / 2  # top of the name line inside the box
        if tag:
            ty = max(ty, 20)
        if name_top is not None:
            ty = name_top
        default_name_color = 'ink'
        if kind == 'focal' and 'ink-strong' in self.skin.roles and self.skin.roles.get('accent-tint', ('', 1))[1] >= 0.99:
            default_name_color = 'ink-strong'
        nc = name_color or default_name_color
        sc = sub_color or ('ink-strong' if nc == 'ink-strong' else 'muted')
        st.update(self._text_style('node-name', nc, align=align, valign='top'))
        del st['text']
        st['fillColor'] = st.get('fillColor')  # keep paint keys after text defaults
        self._paint(st, 'fillColor', f)
        self._paint(st, 'strokeColor', s)
        st['spacingTop'] = f'{ty:g}'
        st['spacingLeft'] = st['spacingRight'] = f'{pad:g}'
        if extra:
            st.update(extra)
        self._vertex(cid, name, st, x, y, w, h)
        for i, t in enumerate(subs):
            sst = self._text_style('sublabel', sc, align=align)
            self._vertex(f'{cid}-sub{i + 1}', t, sst, pad, ty + name_size + sub_gap + i * line, w - 2 * pad, line, parent=cid)
            self._ids.add(f'{cid}-sub{i + 1}')
        if live:
            # The profile's `live` role as a dot in the top-right corner.
            role = 'live' if 'live' in self.skin.roles else 'accent'
            self.shape(f'{id}-live', w - 16, 8, 8, 8, shape='ellipse', fill=role, stroke='none', parent=cid)
        if tag:
            tw = snap(text_width(tag, 7, mono=True) + 12)
            ts = self.skin.color(tag_color or s or 'muted')
            tag_text = tag_color or (s if (s and ts[1] >= 0.99) else ('soft' if 'soft' in self.skin.roles else 'muted'))
            tst = self._text_style('eyebrow', tag_text, size=7)
            tst.update({'strokeColor': ts[0], 'strokeOpacity': '40', 'rounded': '1', 'arcSize': '4', 'absoluteArcSize': '1'})
            tst.pop('text')
            self._vertex(f'{cid}-tag', tag.upper(), tst, 8, 6, tw, 12, parent=cid)
            self._ids.add(f'{cid}-tag')
        return cid

    def zone(self, id, x, y, w, h, label=None, fill='ink@0.02', stroke='ink@0.10', dashed=False, rx=8,
             label_color='soft', stroke_width=0.8, label_at='border'):
        """A grouping container drawn behind arrows and nodes, with an eyebrow label on a paper mask.
        label_at: 'border' (across the top border at x+12, default), 'inside' (inside the top-left
        corner at x+16, y+4), or 'center' (centred inside the top edge at y+4)."""
        cid = self._id(id)
        st = {'rounded': '1', 'arcSize': str(rx * 2), 'absoluteArcSize': '1', 'container': '0', 'strokeWidth': f'{stroke_width:g}'}
        self._paint(st, 'fillColor', fill)
        self._paint(st, 'strokeColor', stroke)
        if dashed:
            st.update({'dashed': '1', 'dashPattern': dashed if isinstance(dashed, str) else '4 4'})
        self._vertex(cid, '', st, x, y, w, h, layer='zones')
        if label:
            size = self.skin.sizes['eyebrow']
            lw = snap(text_width(label.upper(), size, mono=True) + 12)  # draw.io has no letter-spacing
            lst = self._text_style('eyebrow', label_color, align='center')
            self._paint(lst, 'fillColor', 'paper')
            lx, ly = {'border': (x + 12, y - 6), 'inside': (x + 16, y + 4), 'center': (x + (w - lw) / 2, y + 4)}[label_at]
            self._vertex(f'{cid}-label', label.upper(), lst, lx, ly, lw, 12, layer='zones')
            self._ids.add(f'{cid}-label')
        return cid

    def band(self, id, x, y, w, h, label=None, fill='ink@0.03', stroke='ink@0.10', header=24):
        """A full-width administrative band (architecture containment) with a header strip."""
        cid = self.zone(id, x, y, w, h, None, fill=fill, stroke=stroke, rx=0)
        if label:
            self.text(x + 12, y + 4, w - 24, header - 8, label, role='eyebrow', color='soft', upper=True,
                      id=f'{id}-label')
        return cid

    def shape(self, id, x, y, w, h, shape='rect', fill='ink@0.05', stroke='muted', dashed=None, rx=0,
              value='', role='node-name', color='ink', stroke_width=1, extra=None, layer='nodes', parent=None,
              size=None, mark=False):
        """Any built-in draw.io shape with role colours: rect, ellipse, rhombus, triangle, hexagon,
        cylinder3, process, step, document, ... Use for chart marks (bars, dots) and plain geometry."""
        cid = self._id(id)
        st = {}
        if shape == 'rect':
            st.update({'rounded': '1' if rx else '0', 'arcSize': str(rx * 2), 'absoluteArcSize': '1'})
        elif shape in ('ellipse', 'rhombus', 'triangle', 'doubleEllipse'):
            st[shape] = None
        else:
            st['shape'] = shape
        if value:
            st.update(self._text_style(role, color, size=size))
            del st['text']
        self._paint(st, 'fillColor', fill)
        self._paint(st, 'strokeColor', stroke)
        st['strokeWidth'] = f'{stroke_width:g}'
        if dashed:
            st.update({'dashed': '1', 'dashPattern': dashed if isinstance(dashed, str) else '4 3'})
        if mark:
            st['ddMark'] = '1'  # data mark: exempt from the 4px grid check
        if extra:
            st.update(extra)
        self._vertex(cid, value, st, x, y, w, h, layer=layer if parent is None else 'nodes', parent=parent or '1')
        return cid

    def path(self, id, x, y, w, h, cmds, fill='accent@0.30', stroke='none', stroke_width=1, layer='nodes',
             parent=None, dashed=None, mark=False, extra=None):
        """A custom vector shape (curved band, area, wedge, blob) from path commands in local
        coordinates 0..w x 0..h. Exports as a real <path>, recolourable and themable."""
        cid = self._id(id)
        st = {'shape': f'stencil({stencil(_path_xml(cmds, w, h, fill != "none", stroke != "none"))})'}
        self._paint(st, 'fillColor', None if fill == 'none' else fill)
        self._paint(st, 'strokeColor', None if stroke == 'none' else stroke)
        st['strokeWidth'] = f'{stroke_width:g}'
        if dashed:
            st.update({'dashed': '1', 'dashPattern': dashed if isinstance(dashed, str) else '4 3'})
        if mark:
            st['ddMark'] = '1'
        if extra:
            st.update(extra)
        self._vertex(cid, '', st, x, y, w, h, layer=layer if parent is None else 'nodes', parent=parent or '1')
        return cid

    def edge(self, src, dst, label=None, points=(), exit=None, entry=None, kind='default', dashed=False,
             both=False, arrow=True, label_pos=0.0, label_offset=(0, -12), id=None, hop=True, width=1.2,
             src_point=None, dst_point=None, curved=False, label_color=None, label_upper=None, label_size=None,
             end='block', start_end=None, rounded=True, straight=False, exit_d=(0, 0), entry_d=(0, 0), extra=None):
        """A connected orthogonal edge with rounded r=8 bends.

        src, dst     node ids (or None with src_point/dst_point for a free end)
        points       explicit bend points [(x, y), ...] in page coordinates
        exit/entry   (fx, fy) port on the source/target box, 0..1 (e.g. (1, 0.5) right middle).
                     Give these whenever two edges share an edge of a box (fan the attach points).
        kind         'default' (muted) | 'accent' | 'link' | any colour role
        label        arrow label (arrow-label role, mono caps by default); sits on a paper mask
        label_pos    -1..1 position along the edge; label_offset nudges it off the stroke (6-10px gap)
        hop          draw an arc where this edge crosses another (set False on the more important edge)
        curved       True for a smooth curve (loop / flywheel types only)
        """
        cid = self._id(id)
        role = {'default': 'muted', 'accent': 'accent', 'link': 'link'}.get(kind, kind)
        if role == 'link' and 'link' not in self.skin.roles:
            role = 'muted'
        hexv, a = self.skin.color(role)
        open_ = {'open': True, 'block': False}
        e_kind = end if arrow else 'none'
        s_kind = (start_end or end) if both else 'none'
        st = {'edgeStyle': 'orthogonalEdgeStyle' if not curved else None, 'rounded': '1' if rounded else '0', 'arcSize': '16', 'html': '0',
              'strokeColor': hexv, 'strokeWidth': f'{width:g}', 'endArrow': e_kind,
              'endFill': '0' if open_.get(e_kind) else '1', 'endSize': '6', 'startArrow': s_kind,
              'startFill': '0' if open_.get(s_kind) else '1', 'startSize': '6',
              'jettySize': 'auto', 'orthogonalLoop': '1'}
        if curved:
            st.pop('edgeStyle')
            st['curved'] = '1'
        if straight:  # a connected straight (non-orthogonal) edge, e.g. a fishbone bone
            st.pop('edgeStyle', None)
            st['ddStraight'] = '1'
        if a < 1:
            st['opacity'] = round(a * 100)
        if hop:
            st.update({'jumpStyle': 'arc', 'jumpSize': '16'})
        if dashed:
            st.update({'dashed': '1', 'dashPattern': dashed if isinstance(dashed, str) else '5 4'})
        if exit:
            st.update({'exitX': f'{exit[0]:g}', 'exitY': f'{exit[1]:g}', 'exitDx': f'{exit_d[0]:g}', 'exitDy': f'{exit_d[1]:g}', 'exitPerimeter': '0'})
        if entry:
            st.update({'entryX': f'{entry[0]:g}', 'entryY': f'{entry[1]:g}', 'entryDx': f'{entry_d[0]:g}', 'entryDy': f'{entry_d[1]:g}', 'entryPerimeter': '0'})
        if label:
            lc = label_color or ('soft' if 'soft' in self.skin.roles else 'muted')
            st.update({'fontFamily': self.skin.font('arrow-label'), **self._font_source(self.skin.font('arrow-label')),
                       'fontSize': f'{label_size or self.skin.sizes["arrow-label"]:g}',
                       'fontColor': self._font_color(lc),
                       'labelBackgroundColor': self.skin.color('paper')[0], 'spacing': '3', 'whiteSpace': 'nowrap'})
            if self.skin.color(lc)[1] < 1:
                st['textOpacity'] = str(round(self.skin.color(lc)[1] * 100))
        if extra:
            st.update(extra)
        pts = ''.join(f'<mxPoint x="{px:g}" y="{py:g}"/>' for px, py in points)
        geo = '<mxGeometry relative="1"' + (f' x="{label_pos:g}"' if label else '') + ' as="geometry">'
        if pts:
            geo += f'<Array as="points">{pts}</Array>'
        if src_point:
            geo += f'<mxPoint x="{src_point[0]:g}" y="{src_point[1]:g}" as="sourcePoint"/>'
        if dst_point:
            geo += f'<mxPoint x="{dst_point[0]:g}" y="{dst_point[1]:g}" as="targetPoint"/>'
        if label:
            geo += f'<mxPoint x="{label_offset[0]:g}" y="{label_offset[1]:g}" as="offset"/>'
        geo += '</mxGeometry>'
        attrs = f' source={quoteattr(src)}' if src else ''
        attrs += f' target={quoteattr(dst)}' if dst else ''
        value = (label or '')
        upper = label_upper if label_upper is not None else ('mono' in self.skin.fonts.get('arrow-label', '').lower())
        if label and upper:
            value = value.upper()
        self.layers['edges'].append(f'<mxCell id={quoteattr(cid)} value={quoteattr(value)} style={quoteattr(_style(st))} '
                                    f'edge="1" parent="1"{attrs}>{geo}</mxCell>')
        return cid

    def line(self, x1, y1, x2, y2, color='rule-solid', width=1, dashed=None, arrow=False, id=None, layer='zones',
             extra=None):
        """A plain unconnected line: axes, gridlines, baselines, separators, lifelines."""
        cid = self._id(id)
        hexv, a = self.skin.color(color)
        st = {'endArrow': 'block' if arrow else 'none', 'endFill': '1', 'endSize': '6', 'html': '0', 'strokeColor': hexv,
              'strokeWidth': f'{width:g}'}
        if a < 1:
            st['opacity'] = round(a * 100)
        if dashed:
            st.update({'dashed': '1', 'dashPattern': dashed if isinstance(dashed, str) else '4 3'})
        if extra:
            st.update(extra)
        geo = (f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1:g}" y="{y1:g}" as="sourcePoint"/>'
               f'<mxPoint x="{x2:g}" y="{y2:g}" as="targetPoint"/></mxGeometry>')
        self.layers[layer].append(f'<mxCell id={quoteattr(cid)} value="" style={quoteattr(_style(st))} edge="1" parent="1">{geo}</mxCell>')
        return cid

    def legend(self, items, y=None, x=40, gap=24, title='LEGEND'):
        """Horizontal legend strip at the bottom with a hairline above it.
        items: [(swatch, text)] where swatch is a node kind (backend, store, focal ...),
        or 'arrow', 'arrow-accent', 'arrow-link', 'arrow-dashed'."""
        y = y if y is not None else self.H - 44
        self.line(x, y - 8, self.W - x, y - 8, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
        size = self.skin.sizes['eyebrow']
        title = title.upper()
        lw = snap(text_width(title, size, mono=True) + 4)
        self.text(x, y, lw, 16, title, role='eyebrow', color='muted', id='legend-title')
        cx = x + lw + gap
        label_size = self.skin.sizes['sublabel']
        for i, (sw, label) in enumerate(items):
            if isinstance(sw, dict):
                # custom swatch: {'fill','stroke','dashed','shape','w','h','rx'}
                sw_w, sw_h = sw.get('w', 12), sw.get('h', 8)
                self.shape(f'legend-sw{i}', cx, y + 8 - sw_h // 2, sw_w, sw_h, shape=sw.get('shape', 'rect'),
                           fill=sw.get('fill', 'none'), stroke=sw.get('stroke', 'muted'), dashed=sw.get('dashed'),
                           rx=sw.get('rx', 2), layer='top', mark=True)
                tx = cx + sw_w + 8
            elif sw in ('line', 'line-dashed'):
                self.line(cx, y + 8, cx + 24, y + 8, color='muted', width=1.2, dashed='5 4' if sw == 'line-dashed' else None,
                          id=f'legend-sw{i}', layer='top')
                tx = cx + 32
            elif sw.startswith('arrow'):
                kind = {'arrow': 'default', 'arrow-accent': 'accent', 'arrow-link': 'link', 'arrow-dashed': 'default'}[sw]
                self.edge(None, None, src_point=(cx, y + 8), dst_point=(cx + 24, y + 8), kind=kind,
                          dashed=sw == 'arrow-dashed', id=f'legend-sw{i}', hop=False)
                tx = cx + 32
            else:
                f, s, dash = self.skin.treatment(sw)
                self.shape(f'legend-sw{i}', cx, y + 4, 12, 8, fill=f, stroke=s, dashed=dash, rx=2, layer='top')
                tx = cx + 20
            tw = snap(text_width(label, label_size) + 4)
            self.text(tx, y, tw, 16, label, role='node-name', size=label_size, bold=False, color='muted', id=f'legend-t{i}')
            cx = tx + tw + gap

    def card(self, id, x, y, w, h, heading, body_lines=(), dot='accent'):
        """Summary card for the full-editorial variant: white fill, hairline border, 6px radius, no shadow."""
        cid = self.shape(id, x, y, w, h, fill='#ffffff' if self.skin.polarity == 'light' else 'paper-2', stroke='rule', rx=6)
        self.shape(f'{id}-dot', x + 16, y + 20, 8, 8, shape='ellipse', fill=dot, stroke='none')
        self.text(x + 32, y + 14, w - 48, 20, heading, role='node-name', color='ink', id=f'{id}-h')
        for i, t in enumerate(body_lines):
            self.text(x + 16, y + 44 + i * 18, w - 32, 16, t, role='sublabel', color='muted', id=f'{id}-b{i}')
        return cid

    # -- output -----------------------------------------------------------------------------
    def xml(self) -> str:
        bg = ''
        if self.background:
            bg = f' background="{self.skin.color("paper")[0]}"'
        body = ''.join(self.layers['zones'] + self.layers['edges'] + self.layers['nodes'] + self.layers['top'])
        meta = (f'<!-- drawio-design: profile={self.profile_slug} skin={self.skin.polarity} '
                f'canvas={self.W}x{self.H}. Edit in draw.io or by hand; do not regenerate over manual edits. -->')
        return (f'<mxfile host="drawio-design" agent="drawio-design">{meta}<diagram name={quoteattr(self.page_name)} id={quoteattr(self.slug)}>'
                f'<mxGraphModel dx="0" dy="0" grid="1" gridSize="4" guides="1" tooltips="1" connect="1" arrows="1" '
                f'fold="1" page="1" pageScale="1" pageWidth="{self.W}" pageHeight="{self.H}"{bg} math="0" shadow="0">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>\n')

    def save(self, path: str | os.PathLike) -> Path:
        p = Path(path)
        p.write_text(self.xml(), encoding="utf-8")
        return p
