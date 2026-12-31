#!/usr/bin/env python3
"""Check an SVG icon registry, render a gallery, or audit SVGs in a codebase."""
import argparse
import copy
import html
import json
import math
import os
from pathlib import Path
import re
from statistics import median
import sys
import xml.etree.ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
TAGS = {'svg', 'g', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'title', 'desc'}
ATTRS = {'viewBox', 'width', 'height', 'x', 'y', 'x1', 'x2', 'y1', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'd', 'points', 'fill', 'fill-rule', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'stroke-miterlimit', 'stroke-opacity', 'opacity', 'transform', 'preserveAspectRatio'}
INK = TAGS - {'svg', 'g', 'title', 'desc'}
DEFAULT_SIZES = (12, 16, 20, 24, 32)
DEFAULT_FONT = 'system-ui, sans-serif'
MAX_DISPLAY_SIZE = 256
SVG_SUFFIXES = {'.svg'}
INLINE_SUFFIXES = {'.tsx', '.jsx', '.html', '.htm', '.vue', '.svelte'}
SKIP_DIRECTORIES = {'.git', 'node_modules', 'dist', 'build', '.next', '__pycache__'}
JSX_ATTRIBUTES = {
    'strokeWidth': 'stroke-width', 'strokeLinecap': 'stroke-linecap', 'strokeLinejoin': 'stroke-linejoin',
    'fillRule': 'fill-rule', 'clipRule': 'clip-rule', 'fillOpacity': 'fill-opacity', 'strokeOpacity': 'stroke-opacity',
}
INLINE_TAG = re.compile(
    r'''<!--.*?-->|<!\[CDATA\[.*?\]\]>|\{/\*.*?\*/\}|'''
    r'''<(?P<close>/)?(?P<tag>[A-Za-z][\w:.-]*)(?=[\s/>])(?:[^<>"']|"[^"]*"|'[^']*')*>''',
    re.S,
)
EXPRESSION = re.compile(r'\{[^{}]*\}', re.S)
INLINE_LITERAL = re.compile(
    r'<!--.*?-->|<!\[CDATA\[.*?\]\]>|<(?P<tag>style|script)\b[^>]*>.*?</(?P=tag)\s*>',
    re.I | re.S,
)
QUOTED_ATTRIBUTE = re.compile(r"\"[^\"]*\"|'[^']*'")
VUE_BINDING = re.compile(r'<[A-Za-z][^<>]*\s(?:v-[\w:-]+|[:@][\w:-]+)\s*=')
EXTERNAL_SCHEME = re.compile(r'^\s*(?:https?|data):', re.I)
EXTERNAL_URL = re.compile(r'''url\(\s*["']?\s*(?:https?|data):''', re.I)
SVG_ID_ELEMENTS = {'clipPath', 'mask', 'linearGradient', 'radialGradient'}
NON_RENDERING = SVG_ID_ELEMENTS | {'defs', 'symbol', 'pattern', 'marker'}
PAINT_PROPERTIES = {'fill', 'stroke', 'fill-opacity', 'stroke-opacity', 'stroke-width'}
PRESENTATION_PROPERTIES = PAINT_PROPERTIES | {'opacity'}
CSS_NUMBER = r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?'
HEX_COLOR = re.compile(r'#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})')
FUNCTIONAL_COLOR = re.compile(r'(rgba?|hsla?)\(([^()]*)\)')
HUE_UNIT = re.compile(r'(?:deg|grad|rad|turn)$')
WHITE = {'#fff', '#ffff', '#ffffff', '#ffffffff', 'white'}
NAMED_COLORS = set("""
    aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet
    brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan
    darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen
    darkorange darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey
    darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite
    forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew
    hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue
    lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon
    lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen
    linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen
    mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose
    moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen
    paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple
    red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue
    slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise
    violet wheat white whitesmoke yellow yellowgreen
""".split())


def svg_text(path):
    root = parse_audit_svg(path.read_text(encoding='utf-8'))
    if root.tag != '{' + NS + '}svg':
        raise ValueError('root must be svg with the SVG namespace')
    parse_view_box(root.get('viewBox'))
    for node in root.iter():
        tag = _local_name(node.tag)
        if not node.tag.startswith('{' + NS + '}') or tag not in TAGS:
            raise ValueError('unsupported SVG element: ' + node.tag)
        if tag == 'path' and not node.get('d', '').strip():
            raise ValueError('path is empty')
        for key, value in node.attrib.items():
            if key not in ATTRS or re.search(r'url\s*\(|javascript:|data:|https?:', value, re.I):
                raise ValueError('unsupported SVG attribute or value: ' + key)
    _require_drawing(root)
    return root


def _collect_paths(inputs, suffixes, errors):
    paths = {}
    for path in inputs:
        if path.is_dir():
            candidates = _walk_files(path, suffixes, errors)
        elif path.is_file() and path.suffix.lower() in suffixes:
            candidates = (path,)
        else:
            errors.append(f'{path}: expected a directory or a file ending in {", ".join(sorted(suffixes))}')
            continue
        for candidate in candidates:
            try:
                paths.setdefault(candidate.resolve(), candidate)
            except (OSError, RuntimeError) as exc:
                errors.append(f'{candidate}: {exc}')
    return paths


def _walk_files(path, suffixes, errors):
    for directory, dirs, files in os.walk(path, onerror=lambda exc: errors.append(str(exc))):
        dirs[:] = sorted(name for name in dirs if name not in SKIP_DIRECTORIES)
        for name in sorted(files):
            candidate = Path(directory) / name
            if candidate.suffix.lower() in suffixes and candidate.is_file():
                yield candidate


def _grouped_paths(inputs, neighbors, suffixes, errors):
    targets = _collect_paths(inputs, suffixes, errors)
    hosts = _collect_paths(neighbors, suffixes, errors)
    return hosts.values(), [path for resolved, path in targets.items() if resolved not in hosts]


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key: " + key)
        obj[key] = value
    return obj


def inspect(manifest):
    errors, rows = [], []
    try:
        data = json.loads(manifest.read_text(encoding='utf-8'), object_pairs_hook=unique_object)
        if not isinstance(data, dict) or type(data.get('version')) is not int or data.get('version') != 1 or not isinstance(data.get('icons'), list):
            raise ValueError('expected version 1 and an icons array')
        if not isinstance(data.get('concepts', {}), dict):
            raise ValueError('concepts must be an object')
    except (OSError, ValueError) as exc:
        return [str(exc)], []
    names, ids, used = set(), set(), set()
    base = manifest.resolve().parent
    for n, item in enumerate(data['icons']):
        try:
            if not isinstance(item, dict):
                raise ValueError('icon must be an object')
            ident = item.get('id')
            if not isinstance(ident, str) or not re.fullmatch(r'[a-z][a-z0-9-]*', ident):
                raise ValueError('id must be lowercase hyphenated text')
            ids.add(ident)
            for field in ('aliases', 'tags', 'parts'):
                if not isinstance(item.get(field, []), list) or not all(isinstance(v, str) and v.strip() for v in item.get(field, [])):
                    raise ValueError(field + ' must be an array of nonempty strings')
            for name in [ident] + item.get('aliases', []):
                if name.casefold() in names:
                    errors.append('duplicate id or alias: ' + name)
                names.add(name.casefold())
            variants = item.get('variants')
            if not isinstance(variants, list) or not variants:
                raise ValueError('variants must be a nonempty array')
            seen = set()
            for variant in variants:
                try:
                    if not isinstance(variant, dict):
                        raise ValueError('variant must be an object')
                    use_sizes = variant.get('use_sizes', [])
                    if not isinstance(use_sizes, list) or any(type(v) is not int or v <= 0 for v in use_sizes):
                        raise ValueError('use_sizes must be an array of positive integers')
                    size, style, filename = variant.get('size'), variant.get('style'), variant.get('file')
                    if type(size) is not int or size <= 0 or not isinstance(style, str) or not style.strip() or not isinstance(filename, str):
                        raise ValueError('variant needs positive integer size, style, and file')
                    if (size, style) in seen:
                        errors.append('duplicate variant: ' + ident)
                    seen.add((size, style))
                    path = (base / filename).resolve()
                    if not path.is_relative_to(base) or path.suffix.lower() != '.svg':
                        raise ValueError('SVG file must stay inside the manifest directory')
                    used.add(path)
                    root = svg_text(path)
                    entry = dict(item)
                    entry['_concepts'] = [k for k, v in data.get('concepts', {}).items() if v == ident]
                    rows.append((entry, variant, root))
                except (OSError, ValueError, ET.ParseError) as exc:
                    errors.append(ident + ": " + str(exc))
        except (OSError, ValueError, ET.ParseError) as exc:
            errors.append('icon ' + str(n) + ': ' + str(exc))
    for concept, target in data.get('concepts', {}).items():
        if not concept.strip() or not isinstance(target, str) or target not in ids:
            errors.append('unresolved concept: ' + concept)
    for path in (p for p in base.rglob('*') if p.is_file() and p.suffix.lower() == '.svg'):
        if path.resolve() not in used:
            errors.append('unregistered SVG: ' + str(path.relative_to(base)))
    if not data['icons']:
        errors.append('icons array is empty')
    return errors, rows


def glyph(root, size, *, label=None):
    result = copy.deepcopy(root)
    vb = parse_view_box(root.get('viewBox'))
    result.set('width', str(size * vb[2] / vb[3]))
    result.set('height', str(size))
    if label is None:
        result.set('aria-hidden', 'true')
    else:
        result.set('role', 'img')
        result.set('aria-label', label)
        title = result.find(f'{{{NS}}}title')
        if title is None:
            title = ET.Element(f'{{{NS}}}title')
            result.insert(0, title)
        title.text = label
    return ET.tostring(result, encoding='unicode')


def gallery(rows, sizes=DEFAULT_SIZES, font_family=DEFAULT_FONT, *, initial_size=None, grouped=False):
    if not re.fullmatch(r'[A-Za-z0-9 ,_-]+', font_family):
        raise ValueError('font family must be a local font stack using letters, numbers, spaces, commas, underscores, or hyphens')
    esc = html.escape
    cards, family = [], []
    divider_added = False
    for item, variant, root in rows:
        master = variant['size']
        label = item['id'] + ' · ' + str(master) + ' master · ' + variant['style']
        search = ' '.join([label] + item.get('aliases', []) + item.get('tags', []) + item.get('parts', []) + item.get('_concepts', []))
        vb = parse_view_box(root.get('viewBox'))
        metadata = (
            f' data-search="{esc(search.lower(), quote=True)}" data-master="{master}"'
            f' data-ratio="{vb[2] / vb[3]}" data-style="{esc(variant["style"], quote=True)}"'
        )
        group_label = ''
        if grouped:
            group = item['group']
            if group == 'target' and not divider_added:
                family.append('<span class="family-divider" aria-hidden="true"></span>')
                divider_added = True
            metadata += f' data-group="{group}"'
            group_label = '<span class="group-label">' + ('Host' if group == 'neighbor' else 'New') + '</span>'
        family.append(f'<span class="family-item" title="{esc(label, quote=True)}"{metadata}>{glyph(root, master, label=label)}</span>')
        samples = ''.join('<figure>' + glyph(root, size) + '<figcaption>' + str(size) + ' px</figcaption></figure>' for size in dict.fromkeys((*sizes, 96)))
        use = ', '.join(str(n) for n in variant.get('use_sizes', [])) or 'not recorded'
        cards.append('<article class="card"' + metadata + '>' +
                     '<div class="context" style="font-family:' + esc(font_family, quote=True) + '">' + glyph(root, master) + '<span class="sample-text">Example text</span></div>' +
                     '<div class="meta">' + esc(label) + ' · <span class="display-size">' + str(master) + '</span> px display' + group_label + '</div>' +
                     '<details><summary>Inspect ' + esc(item['id']) + '</summary><div class="samples">' + samples + '</div><p>' + esc(variant['file']) + '</p><p>Intended display sizes: ' + esc(use) + '</p></details></article>')
    template = (Path(__file__).resolve().parent.parent / 'assets/gallery.html').read_text(encoding='utf-8')
    replacements = {'SIZES': ''.join(f'<option value="{n}"{" selected" if n == initial_size else ""}>{n} px</option>' for n in sizes),
                    'STYLES': ''.join('<option>' + esc(n) + '</option>' for n in sorted({v['style'] for _, v, _ in rows})),
                    'FONT': esc(font_family), 'FAMILY': ''.join(family), 'CARDS': ''.join(cards)}
    return re.sub(r'@@(SIZES|STYLES|FONT|FAMILY|CARDS)@@', lambda m: replacements[m.group(1)], template)


def _loose_gallery(inputs, neighbors):
    errors, rows = [], []
    hosts, targets = _grouped_paths(inputs, neighbors, SVG_SUFFIXES, errors)
    if not (hosts or targets or errors):
        errors.append('no SVG files found')
    if neighbors and not hosts and not errors:
        errors.append('no SVG files found in the neighbors')

    for group, paths in (('neighbor', hosts), ('target', targets)):
        for path in paths:
            try:
                root = svg_text(path)
                height = parse_view_box(root.get('viewBox'))[3]
                stroked = any(node.get('stroke', 'none').strip().lower() != 'none' for node in root.iter())
                item = {'id': path.stem, 'group': group}
                variant = {'size': int(height) if height.is_integer() else height,
                           'style': 'stroke' if stroked else 'fill', 'file': str(path)}
                rows.append((item, variant, root))
            except (OSError, ValueError, ET.ParseError) as exc:
                errors.append(f'{path}: {exc}')
    return errors, rows


def _gallery_inputs(inputs, neighbors):
    manifests = [path for path in inputs if path.suffix.lower() == '.json']
    if manifests:
        if len(inputs) != 1 or neighbors:
            return ['cannot mix a JSON manifest with other inputs or neighbors'], []
        return inspect(manifests[0])
    return _loose_gallery(inputs, neighbors)


def _local_name(name):
    return name.rsplit('}', 1)[-1]


def extract_inline_svgs(source, text):
    """Yield (source with line number, SVG markup) for each bounded inline SVG."""
    starts, blocks = [], []
    for match in INLINE_TAG.finditer(text):
        if (match['tag'] or '').lower() != 'svg':
            continue
        if match['close']:
            if not starts:
                continue
            start, first_child = starts.pop()
            del blocks[first_child:]
        elif match[0].endswith('/>'):
            start = match.start()
        else:
            starts.append((match.start(), len(blocks)))
            continue
        blocks.append((start, match.end()))
    # Count nested SVGs with their enclosing block. Keep complete blocks after an unmatched opening tag.
    offset, line = 0, 1
    for start, end in blocks:
        line += text.count('\n', offset, start)
        offset = start
        yield f'{source}:{line}', text[start:end]


def parse_audit_svg(raw, inline=False):
    """Parse SVG XML and normalize static JSX attributes in inline blocks."""
    upper = raw.upper()
    if '<!DOCTYPE' in upper or '<!ENTITY' in upper:
        raise ValueError('DTD and entity declarations are not supported')
    if inline:
        # HTML and some templates allow xlink:href without a local declaration.
        wrapper = ET.fromstring('<doc xmlns:xlink="http://www.w3.org/1999/xlink">' + raw + '</doc>')
        if len(wrapper) != 1:
            raise ValueError('expected one inline SVG element')
        root = wrapper[0]
        for node in root.iter():
            for name in JSX_ATTRIBUTES.keys() & node.attrib.keys():
                value = node.attrib.pop(name)
                node.attrib.setdefault(JSX_ATTRIBUTES[name], value)
    else:
        root = ET.fromstring(raw)
    return root


def _has_template_expression(root):
    for node in root.iter():
        if any(('{{' in value or _local_name(key) in {'viewBox', 'stroke-width'}) and EXPRESSION.search(value)
               for key, value in node.attrib.items()):
            return True
        if _local_name(node.tag) != 'style' and EXPRESSION.search(node.text or ''):
            return True
        if EXPRESSION.search(node.tail or ''):
            return True
    return False


def _has_unparsed_template_expression(raw):
    # Ignore literal comments, stylesheet rules, and quoted attribute text.
    # Keep quoted template interpolations visible to the expression check.
    def strip_literals(match):
        return QUOTED_ATTRIBUTE.sub(lambda attr: attr[0] if '{{' in attr[0] else '""', match[0])

    markup = INLINE_LITERAL.sub('', raw)
    markup = INLINE_TAG.sub(strip_literals, markup)
    return bool(EXPRESSION.search(markup) or VUE_BINDING.search(markup))


def parse_view_box(value):
    """Return the four SVG viewBox coordinates as floats."""
    values = re.split(r'[\s,]+', (value or '').strip())
    if len(values) == 4 and all(re.fullmatch(CSS_NUMBER, n, re.I) for n in values):
        grid = [float(n) for n in values]
        if all(math.isfinite(n) for n in grid) and min(grid[2:]) > 0:
            return grid
    raise ValueError('viewBox needs four finite numbers and positive width/height')


def _require_drawing(root):
    if not any(_local_name(node.tag) in INK for node in root.iter()):
        raise ValueError('SVG has no drawing elements')


def _check_audit_safety(root):
    for node in root.iter():
        tag = _local_name(node.tag)
        if tag.lower() in {'script', 'foreignobject'}:
            raise ValueError(f'unsafe SVG element: {tag}')
        for key, value in node.attrib.items():
            if _local_name(key) in {'href', 'xlinkHref'} and EXTERNAL_SCHEME.search(value):
                raise ValueError(f'external SVG href on {tag}: {value}')
            if EXTERNAL_URL.search(value):
                raise ValueError(f'external SVG url() on {tag}')
        if tag == 'style' and EXTERNAL_URL.search(node.text or ''):
            raise ValueError('external SVG url() in style')


def _css_value(value, suffix=''):
    number = value.strip().lower()
    if suffix:
        number = number.removesuffix(suffix)
    if re.fullmatch(CSS_NUMBER, number):
        parsed = float(number)
        if math.isfinite(parsed):
            return parsed
    return None


def _color_parts(match):
    parts = re.split(r'[\s,/]+', match[2].strip())
    if match[1].startswith('hsl'):
        parts[0] = HUE_UNIT.sub('', parts[0])
    if len(parts) in (3, 4) and all(_css_value(part, '%') is not None for part in parts):
        return parts
    return []


def _is_white(value):
    if value in WHITE:
        return True
    match = FUNCTIONAL_COLOR.fullmatch(value)
    parts = _color_parts(match) if match else []
    if not parts or (len(parts) == 4 and _css_value(parts[3], '%') <= 0):
        return False
    if match[1].startswith('rgb'):
        return all(_css_value(part, '%') == (100 if part.endswith('%') else 255) for part in parts[:3])
    return parts[2].endswith('%') and _css_value(parts[2], '%') == 100


def _paint_properties(node):
    properties = {key: node.attrib[key].strip() for key in PRESENTATION_PROPERTIES & node.attrib.keys()}
    for declaration in node.get('style', '').split(';'):
        name, _, value = declaration.partition(':')
        name = name.strip().lower()
        if name in PRESENTATION_PROPERTIES:
            properties[name] = value.strip().removesuffix('!important').strip()
    return properties


def inspect_paint(root, source, findings=None):
    """Return visible stroke widths and paint mode, with optional audit findings."""
    widths, seen_white = set(), set()
    has_fill = has_stroke = False
    pending = [(root, {}, True, False)]
    while pending:
        node, inherited, visible, in_mask_or_clip = pending.pop()
        tag = _local_name(node.tag)
        in_mask_or_clip = in_mask_or_clip or tag in {'mask', 'clipPath'}
        properties = _paint_properties(node)
        visible = visible and tag not in NON_RENDERING and _css_value(properties.get('opacity', '1'), '%') != 0
        paint = inherited | {key: (node, properties[key]) for key in PAINT_PROPERTIES & properties.keys()
                             if properties[key].lower() != 'inherit'}
        if findings is not None and not in_mask_or_clip:
            for key in ('fill', 'stroke'):
                value = properties.get(key, '')
                color = value.lower()
                match = FUNCTIONAL_COLOR.fullmatch(color)
                if color in NAMED_COLORS or HEX_COLOR.fullmatch(color) or (match and _color_parts(match)):
                    findings.append({'code': 'hardcoded-color', 'source': source, 'element': tag,
                                     'attribute': key, 'value': value})
        if visible and tag in INK:
            for key, default in (('fill', 'black'), ('stroke', 'none')):
                if key == 'fill' and tag == 'line':
                    continue
                declaration, value = paint.get(key, (node, default))
                if value.lower() in {'none', 'transparent'} or _css_value(paint.get(f'{key}-opacity', (None, '1'))[1], '%') == 0:
                    continue
                if key == 'stroke':
                    width = _css_value(paint.get('stroke-width', (None, '1'))[1], 'px')
                    if width == 0:
                        continue
                    has_stroke = True
                    if width is not None and width > 0:
                        widths.add(width)
                else:
                    has_fill = True
                if findings is not None and (declaration, key) not in seen_white and _is_white(value.lower()):
                    seen_white.add((declaration, key))
                    findings.append({'code': 'opaque-white-cutout', 'source': source, 'attribute': key,
                                     'element': _local_name(declaration.tag), 'value': value})
        pending.extend((child, paint, visible, in_mask_or_clip) for child in reversed(node))
    paint_mode = 'none'
    if has_stroke:
        paint_mode = 'mixed' if has_fill else 'stroke'
    elif has_fill:
        paint_mode = 'fill'
    return sorted(widths), paint_mode


def _inspect_ids(root, source, inline, ids, findings):
    found = set()
    for node in root.iter():
        ident = node.get('id')
        if ident is None:
            continue
        tag = _local_name(node.tag)
        if (inline and node is root) or tag in SVG_ID_ELEMENTS:
            findings.append({'code': 'svg-id', 'source': source, 'element': tag, 'id': ident})
        if ident not in found:
            ids.setdefault(ident, []).append(source)
            found.add(ident)


def _read_audit_inputs(path, report):
    try:
        raw = path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        report['errors'].append({'source': str(path), 'message': str(exc)})
        return
    if path.suffix.lower() in SVG_SUFFIXES:
        yield str(path), raw, False
        return
    for source, svg in extract_inline_svgs(path, raw):
        yield source, svg, True


def _audit_svg(source, raw, inline, group, report, ids):
    skipped, errors = report['skipped'], report['errors']
    findings = report['findings'] if group == 'target' else None
    try:
        root = parse_audit_svg(raw, inline=inline)
        if root.tag not in {'svg', f'{{{NS}}}svg'}:
            raise ValueError('root must be an SVG element')
        if findings is not None:
            _check_audit_safety(root)
        if inline and _has_template_expression(root):
            skipped.append({'source': source, 'reason': 'dynamic JSX/template expression'})
            return
        grid = parse_view_box(root.get('viewBox'))
        if findings is not None:
            _require_drawing(root)
    except ET.ParseError as exc:
        if inline and _has_unparsed_template_expression(raw):
            skipped.append({'source': source, 'reason': 'dynamic JSX/template expression'})
        else:
            errors.append({'source': source, 'message': f'broken SVG XML: {exc}'})
        return
    except ValueError as exc:
        errors.append({'source': source, 'message': str(exc)})
        return
    if findings is not None:
        _inspect_ids(root, source, inline, ids, findings)
    widths, paint_mode = inspect_paint(root, source, findings)
    use_size = report['use_size']
    effective = median(widths) / grid[3] * use_size if widths and use_size is not None else None
    report['inspected'].append({
        'source': source, 'kind': 'inline' if inline else 'svg', 'group': group, 'viewBox': grid,
        'stroke_widths': widths, 'effective_stroke_px': effective if effective and math.isfinite(effective) else None,
        'paint_mode': paint_mode,
    })


def _compare_audit_rows(rows, findings):
    host_strokes = [row['effective_stroke_px'] for row in rows
                    if row['group'] == 'neighbor' and row['effective_stroke_px'] is not None]
    all_strokes = [row['effective_stroke_px'] for row in rows if row['effective_stroke_px'] is not None]
    if not host_strokes and len(all_strokes) < 2:
        return
    reference = median(host_strokes or all_strokes)
    for row in rows:
        effective = row['effective_stroke_px']
        if row['group'] == 'neighbor' or effective is None:
            continue
        ratio = effective / reference
        if ratio < 0.85 or ratio > 1.15:
            findings.append({'code': 'stroke-weight-outlier', 'source': row['source'],
                             'effective_stroke_px': effective, 'reference_stroke_px': reference, 'ratio': ratio})


def audit_paths(inputs, *, use_size=None, neighbors=(), strict=False):
    """Audit target paths and use neighbor paths as stroke references."""
    report = {'ok': True, 'strict': strict, 'use_size': use_size, 'inspected': [],
              'skipped': [], 'errors': [], 'findings': []}
    discovery_errors, ids = [], {}
    hosts, targets = _grouped_paths(inputs, neighbors, SVG_SUFFIXES | INLINE_SUFFIXES, discovery_errors)
    report['errors'].extend({'message': message} for message in discovery_errors)
    for group, paths in (('neighbor', hosts), ('target', targets)):
        for path in paths:
            for source, raw, inline in _read_audit_inputs(path, report):
                _audit_svg(source, raw, inline, group, report, ids)
    findings = report['findings']
    for ident, sources in ids.items():
        if len(sources) > 1:
            findings.append({'code': 'duplicate-svg-id', 'id': ident, 'sources': sources})
    _compare_audit_rows(report['inspected'], findings)
    report['ok'] = not report['errors'] and (not strict or not findings)
    return report


def _display_options(parser, *, subcommand=False):
    defaults = (argparse.SUPPRESS,) * 3 if subcommand else (','.join(map(str, DEFAULT_SIZES)), DEFAULT_FONT, None)
    parser.add_argument('--sizes', default=defaults[0], help='Comma-separated diagnostic display sizes')
    parser.add_argument('--font-family', default=defaults[1], help='Locally available font stack')
    parser.add_argument('--out', type=Path, default=defaults[2], help='New HTML file; existing files are not overwritten')


def _neighbor_option(parser):
    parser.add_argument('--neighbors', '--baseline', type=Path, nargs='+', action='extend', default=[],
                        help='Host files or directories')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    _display_options(parser)
    commands = parser.add_subparsers(dest='command', required=True)
    check_parser = commands.add_parser('check', help='Check a version 1 manifest')
    check_parser.add_argument('manifest', type=Path)
    _display_options(check_parser, subcommand=True)
    gallery_parser = commands.add_parser('gallery', help='Review a manifest or a set of SVG files')
    gallery_parser.add_argument('inputs', type=Path, nargs='+')
    _display_options(gallery_parser, subcommand=True)
    _neighbor_option(gallery_parser)
    gallery_parser.add_argument('--size', type=int, help='Initial display size in pixels (1 to 256)')
    audit_parser = commands.add_parser('audit', help='Audit standalone SVGs and inline SVG blocks')
    audit_parser.add_argument('inputs', type=Path, nargs='+')
    _neighbor_option(audit_parser)
    audit_parser.add_argument('--use-size', type=float, help='Compare strokes at this display size in pixels (1 to 256)')
    audit_parser.add_argument('--strict', action='store_true', help='Fail if any advisory findings are reported')
    args = parser.parse_args()
    if args.command == 'audit':
        if args.use_size is not None and not 1 <= args.use_size <= MAX_DISPLAY_SIZE:
            audit_parser.error('use size must be between 1 and 256')
        result = audit_paths(args.inputs, use_size=args.use_size, neighbors=args.neighbors, strict=args.strict)
        print(json.dumps(result, indent=2))
        return int(not result['ok'])
    try:
        sizes = tuple(dict.fromkeys(int(n) for n in args.sizes.split(',')))
        if not sizes or min(sizes) <= 0 or max(sizes) > MAX_DISPLAY_SIZE:
            raise ValueError('sizes must be between 1 and 256')
    except ValueError as exc:
        parser.error(str(exc))
    if args.command == 'check':
        errors, rows = inspect(args.manifest)
    else:
        initial_size = args.size
        if initial_size is not None:
            if not 1 <= initial_size <= MAX_DISPLAY_SIZE:
                gallery_parser.error('size must be between 1 and 256')
            if initial_size not in sizes:
                sizes = tuple(sorted((*sizes, initial_size)))
        elif args.inputs[0].suffix.lower() != '.json':
            initial_size = 24 if 24 in sizes else sizes[0]
        errors, rows = _gallery_inputs(args.inputs, args.neighbors)
    if not errors and args.command == 'gallery':
        if args.out is None:
            errors.append('gallery requires --out')
        else:
            try:
                output = gallery(rows, sizes, args.font_family, initial_size=initial_size,
                                 grouped=bool(args.neighbors))
                with args.out.open('x', encoding='utf-8') as dest:
                    dest.write(output)
            except (OSError, ValueError) as exc:
                errors.append(str(exc))
    print(json.dumps({'ok': not errors, 'variants': len(rows), 'errors': errors}, indent=2))
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
