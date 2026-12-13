import copy
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

if __package__:
    from . import icon_tool
else:
    import icon_tool


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name) / 'set'
        shutil.copytree(Path(__file__).resolve().parent.parent / 'examples/basic', self.base)
        self.manifest = self.base / 'icons.json'
        self.data = json.loads(self.manifest.read_text())

    def check(self):
        self.manifest.write_text(json.dumps(self.data))
        return icon_tool.inspect(self.manifest)

    def generate_gallery(self):
        dest = self.base.parent / 'review.html'
        proc = subprocess.run(
            [sys.executable, str(Path(icon_tool.__file__)), 'gallery', str(self.manifest), '--out', str(dest)],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return dest.read_text(encoding='utf-8')

    def test_sample(self):
        errors, rows = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 9)

    def test_check_accepts_legacy_options_before_the_command(self):
        proc = subprocess.run([sys.executable, str(Path(icon_tool.__file__)), '--sizes', '16,24',
                               'check', str(self.manifest)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(json.loads(proc.stdout), {'ok': True, 'variants': 9, 'errors': []})

    def test_duplicate_id_alias_and_variant(self):
        self.data['icons'].append(copy.deepcopy(self.data['icons'][0]))
        self.data['icons'][1]['aliases'] = ['search']
        self.data['icons'][1]['variants'].append(copy.deepcopy(self.data['icons'][1]['variants'][0]))
        errors, _ = self.check()
        self.assertTrue(any('duplicate id or alias' in e for e in errors))
        self.assertTrue(any('duplicate variant' in e for e in errors))

    def test_missing_and_orphan(self):
        (self.base / 'search-16.svg').unlink()
        (self.base / 'unused.svg').write_text('<svg/>')
        errors, _ = self.check()
        self.assertTrue(any('search-16.svg' in e for e in errors))
        self.assertTrue(any('unregistered SVG' in e for e in errors))

    def test_concept(self):
        self.data['concepts']['find'] = 'missing'
        self.assertTrue(any('unresolved concept' in e for e in self.check()[0]))

    def test_escape_path_and_symlink(self):
        outer = self.base.parent / 'outer.svg'
        shutil.copy(self.base / 'search-16.svg', outer)
        self.data['icons'][0]['variants'][0]['file'] = '../outer.svg'
        self.assertTrue(any('stay inside' in e for e in self.check()[0]))
        (self.base / 'link.svg').symlink_to(outer)
        self.data['icons'][0]['variants'][0]['file'] = 'link.svg'
        self.assertTrue(any('stay inside' in e for e in self.check()[0]))

    def test_invalid_svgs(self):
        for svg in ['<svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 0 16"><path d="M0 0"/></svg>', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d=""/></svg>', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><script>alert(1)</script></svg>', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M0 0" fill="url(https://example.com)"/></svg>']:
            with self.subTest(svg=svg):
                (self.base / 'search-16.svg').write_text(svg)
                self.assertTrue(self.check()[0])

    def test_gallery_escapes_metadata_and_has_both_themes(self):
        self.data['icons'][0]['tags'] = ['"><script>alert(1)</script>']
        errors, rows = self.check()
        self.assertEqual(errors, [])
        output = icon_tool.gallery(rows)
        self.assertNotIn('<script>alert(1)</script>', output)
        self.assertIn('&lt;script&gt;', output)
        self.assertIn('theme light', output)
        self.assertIn('theme dark', output)
        self.assertEqual(output.count('aria-hidden="true"'), 126)

    def test_gallery_shows_every_variant_in_a_family_row_above_each_card_list(self):
        output = self.generate_gallery()
        main = ET.fromstring(re.search(r'<main>.*?</main>', output, re.S).group())
        expected = [
            (icon['id'], variant['size'], variant['style'])
            for icon in self.data['icons'] for variant in icon['variants']
        ]
        svg_ns = {'svg': 'http://www.w3.org/2000/svg'}
        metadata = ('data-search', 'data-style', 'data-master', 'data-ratio')

        for theme in ('light', 'dark'):
            with self.subTest(theme=theme):
                panel = main.find(f'./section[@class="theme {theme}"]')
                row = panel.find('./*[@class="family-row"]')
                self.assertIsNotNone(row, f'{theme} panel needs a family row')
                cards = panel.findall('./article[@class="card"]')
                self.assertLess(list(panel).index(row), list(panel).index(cards[0]))
                self.assertEqual(len(row), len(expected))
                self.assertEqual(len(cards), len(expected))
                for entry, card, (icon, master, style) in zip(row, cards, expected):
                    label = f'{icon} · {master} master · {style}'
                    self.assertTrue(all(entry.get(key) for key in metadata))
                    self.assertEqual([entry.get(key) for key in metadata], [card.get(key) for key in metadata])
                    self.assertTrue(entry.get('data-search').startswith(label))
                    self.assertEqual(entry.get('data-style'), style)
                    self.assertEqual(entry.get('data-master'), str(master))
                    icons = entry.findall('./svg:svg', svg_ns)
                    self.assertEqual(len(icons), 1)
                    self.assertEqual(icons[0].get('aria-label'), label)
                    self.assertEqual(icons[0].findtext('svg:title', namespaces=svg_ns), label)
        css = re.search(r'<style>(.*?)</style>', output, re.S).group(1)
        self.assertRegex(css, r'\.family-row\s*\{[^}]*\bdisplay:\s*flex\b')

    def test_gallery_has_a_size_scaled_squint_toggle_for_family_and_context_icons(self):
        output = self.generate_gallery()
        controls = re.search(r'<div class="controls">(.*?)</div>', output, re.S).group(1)
        self.assertRegex(
            controls,
            r'<label[^>]*>\s*<input\b(?=[^>]*\bid="squint")(?=[^>]*\btype="checkbox")[^>]*>'
            r'\s*Squint \(blur\)\s*</label>',
        )
        css = re.search(r'<style>(.*?)</style>', output, re.S).group(1)
        blur_selectors = ','.join(re.findall(r'([^{}]+)\{[^{}]*filter:\s*blur\(var\(--squint-blur\)\)', css))
        self.assertIn('.is-squint .family-row > .family-item > svg', blur_selectors)
        self.assertIn('.is-squint .context > svg', blur_selectors)
        script = re.search(r'<script>(.*?)</script>', output, re.S).group(1)
        self.assertRegex(script, r"classList\.toggle\('is-squint',\s*squint\.checked\)")
        self.assertRegex(script, r"style\.setProperty\('--squint-blur',\s*[^;\n]*\bpx\s*\*\s*[0-9.]+")

    def test_search_includes_bound_concepts(self):
        self.data['concepts']['inspect-work-status'] = 'file-check'
        errors, rows = self.check()
        self.assertEqual(errors, [])
        targets = [item for item, _, _ in rows if item['id'] == 'file-check']
        self.assertTrue(all('inspect-work-status' in item['_concepts'] for item in targets))
        self.assertIn('inspect-work-status', icon_tool.gallery(rows))

    def test_duplicate_json_keys_are_rejected(self):
        self.manifest.write_text('{"version":1,"icons":[],"concepts":{"find":"search","find":"plus"}}')
        self.assertIn('duplicate JSON key: find', icon_tool.inspect(self.manifest)[0][0])

    def test_case_insensitive_alias_and_uppercase_orphan(self):
        self.data['icons'][1]['aliases'] = ['Search']
        shutil.copy(self.base / 'search-16.svg', self.base / 'orphan.SVG')
        errors, _ = self.check()
        self.assertTrue(any('duplicate id or alias' in e for e in errors))
        self.assertTrue(any('orphan.SVG' in e for e in errors))

    def test_every_variant_is_checked_after_failure(self):
        (self.base / 'search-16.svg').write_text('<broken>')
        (self.base / 'search-24.svg').unlink()
        errors, rows = self.check()
        self.assertEqual(sum(e.startswith('search:') for e in errors), 2)
        self.assertEqual(len(rows), 7)

    def test_boolean_version_and_invalid_use_sizes(self):
        self.data['version'] = True
        self.assertTrue(self.check()[0])
        self.data['version'] = 1
        self.data['icons'][0]['variants'][0]['use_sizes'] = [False, -2]
        self.assertTrue(any('use_sizes' in e for e in self.check()[0]))

    def test_rectangular_viewbox_keeps_proportions(self):
        root = icon_tool.ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 12"><rect width="24" height="12"/></svg>')
        result = icon_tool.ET.fromstring(icon_tool.glyph(root, 16))
        self.assertEqual(float(result.get('width')), 32)
        self.assertEqual(float(result.get('height')), 16)

    def test_cli_does_not_overwrite_output(self):
        dest = self.base.parent / 'review.html'
        dest.write_text('Keep this file')
        proc = subprocess.run([sys.executable, str(Path(icon_tool.__file__)), 'gallery', str(self.manifest), '--out', str(dest)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(json.loads(proc.stdout)['ok'])
        self.assertEqual(dest.read_text(), 'Keep this file')

    def test_invalid_font_creates_no_partial_file(self):
        dest = self.base.parent / 'review.html'
        proc = subprocess.run([sys.executable, str(Path(icon_tool.__file__)), 'gallery', str(self.manifest), '--font-family', '</style>', '--out', str(dest)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(dest.exists())


class LooseSvgTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.dest = self.base / 'review.html'

    def write(self, name, content):
        path = self.base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def svg(self, name):
        return self.write(name, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
                          '<path d="M2 2 L20 20" fill="none" stroke="currentColor"/></svg>')

    def cli(self, command, *args, code=0):
        proc = subprocess.run([sys.executable, str(Path(icon_tool.__file__)), command, *map(str, args)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def render(self, *args, code=0):
        return self.cli('gallery', *args, '--out', self.dest, code=code)

    def read_gallery(self):
        return self.dest.read_text(encoding='utf-8')

    def test_gallery_sorts_svg_files_and_skips_generated_directories(self):
        self.svg('icons/z.svg')
        self.svg('icons/a.SVG')
        self.svg('icons/nested/m.svg')
        for name in ('.git', 'node_modules', 'dist', 'build', '.next', '__pycache__'):
            self.write(f'icons/{name}/bad.svg', '<svg')
        extra = self.svg('extra.svg')
        self.assertEqual(self.render(self.base / 'icons', extra), {'ok': True, 'variants': 4, 'errors': []})
        output = self.read_gallery()
        main = ET.fromstring(re.search(r'<main>.*?</main>', output, re.S).group())
        for row in main.findall('.//div[@class="family-row"]'):
            self.assertEqual([item.get('title').split(' · ')[0] for item in row], ['a', 'z', 'm', 'extra'])
        self.assertNotIn('class="group-label"', output)
        self.assertNotIn('class="family-divider"', output)
        self.assertIn('<option value="24" selected>', output)

    def test_gallery_groups_neighbors_and_baselines_before_targets(self):
        host = self.svg('icons/host.svg')
        self.svg('baseline/peer.svg')
        self.svg('more.svg')
        self.svg('icons/new.svg')
        self.assertEqual(self.render(self.base / 'icons', '--neighbors', host, self.base / 'more.svg',
                                     '--baseline', self.base / 'baseline', '--neighbors', host)['variants'], 4)
        output = self.read_gallery()
        main = ET.fromstring(re.search(r'<main>.*?</main>', output, re.S).group())
        for theme in ('light', 'dark'):
            with self.subTest(theme=theme):
                panel = main.find(f'./section[@class="theme {theme}"]')
                row = panel.find('./div[@class="family-row"]')
                self.assertEqual([element.get('class') for element in row],
                                 ['family-item'] * 3 + ['family-divider', 'family-item'])
                self.assertEqual([element.get('data-group') for element in row],
                                 ['neighbor'] * 3 + [None, 'target'])
                self.assertEqual([element.get('title').split(' · ')[0] for element in row if element.get('title')],
                                 ['host', 'more', 'peer', 'new'])
                self.assertEqual([element.text for element in panel.findall('.//span[@class="group-label"]')],
                                 ['Host', 'Host', 'Host', 'New'])

    def test_gallery_includes_and_selects_size(self):
        source = self.svg('new.svg')
        self.render(source, '--sizes', '12,20,24', '--size', '16')
        select = re.search(r'<select id="size">(.*?)</select>', self.read_gallery()).group(1)
        self.assertEqual(re.findall(r'<option value="(\d+)"', select), ['12', '16', '20', '24'])
        self.assertIn('<option value="16" selected>', select)

    def test_gallery_selects_first_size_without_24(self):
        self.render(self.svg('new.svg'), '--sizes', '20,16')
        self.assertIn('<option value="20" selected>', self.read_gallery())

    def test_gallery_rejects_mixed_manifest_files(self):
        manifest = self.write('icons.json', '{}')
        result = self.render(manifest, self.svg('new.svg'), code=1)
        self.assertIn('manifest', result['errors'][0].lower())
        self.assertIn('mix', result['errors'][0].lower())
        self.assertFalse(self.dest.exists())

    def test_gallery_reports_invalid_svg_and_empty_directory(self):
        empty = self.base / 'empty'
        empty.mkdir()
        self.assertIn('no SVG', self.render(empty, code=1)['errors'][0])
        bad = self.write('broken.svg', '<svg')
        self.assertIn('broken.svg', self.render(bad, self.svg('valid.svg'), code=1)['errors'][0])
        self.assertFalse(self.dest.exists())

    def test_gallery_leaves_existing_output_in_place(self):
        source = self.svg('new.svg')
        self.dest.write_text('Keep this file', encoding='utf-8')
        self.assertFalse(self.render(source, code=1)['ok'])
        self.assertEqual(self.read_gallery(), 'Keep this file')


    def test_audit_standalone_svg(self):
        source = self.svg('icon.SVG')
        result = self.cli('audit', source)
        self.assertEqual(result, {
            'ok': True, 'strict': False, 'use_size': None, 'skipped': [], 'errors': [], 'findings': [],
            'inspected': [{'source': str(source), 'kind': 'svg', 'group': 'target',
                           'viewBox': [0, 0, 24, 24], 'stroke_widths': [1.0],
                           'effective_stroke_px': None, 'paint_mode': 'stroke'}],
        })

    def test_audit_returns_hard_errors_and_keeps_inspecting(self):
        invalid = {
            'broken': ('<svg', 'XML'),
            'doctype': ('<!DOCTYPE svg><svg viewBox="0 0 24 24"><path/></svg>', 'DTD'),
            'missing-grid': ('<svg><circle/></svg>', 'viewBox'),
            'bad-grid': ('<svg viewBox="0 0 24 NaN"><circle/></svg>', 'viewBox'),
            'zero-grid': ('<svg viewBox="0 0 24 0"><circle/></svg>', 'viewBox'),
            'empty': ('<svg viewBox="0 0 24 24"><title>Empty</title></svg>', 'drawing'),
            'script': ('<svg viewBox="0 0 24 24"><circle/><script/></svg>', 'script'),
            'foreign': ('<svg viewBox="0 0 24 24"><circle/><foreignObject/></svg>', 'foreignObject'),
            'href': ('<svg viewBox="0 0 24 24"><circle/><use href="https://example.org/i.svg"/></svg>', 'href'),
            'xlink': ('<svg xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 24 24">'
                      '<circle/><use xlink:href="data:image/svg+xml,svg"/></svg>', 'href'),
            'style': ('<svg viewBox="0 0 24 24"><circle style="fill:url(\'http://example.org/i.svg\')"/></svg>', 'url'),
        }
        for name, (svg, _) in invalid.items():
            self.write(f'{name}.svg', svg)
        valid = self.svg('valid.svg')
        result = self.cli('audit', self.base, code=1)
        self.assertFalse(result['ok'])
        errors = {Path(error['source']).stem: error['message'] for error in result['errors']}
        self.assertEqual(set(errors), set(invalid))
        for name, (_, diagnostic) in invalid.items():
            with self.subTest(name=name):
                self.assertIn(diagnostic, errors[name])
        self.assertEqual([entry['source'] for entry in result['inspected']], [str(valid)])

    def test_audit_hardcoded_colors_are_advisory_until_strict(self):
        source = self.write('paint.svg', '<svg viewBox="0 0 24 24">'
                            '<circle fill="#123456"/><ellipse fill="currentColor"/>'
                            '<path fill="var(--icon)" stroke="none"/><rect fill="Rebeccapurple"/>'
                            '<polygon fill="rgba(0,0,0,.6)"/><polyline fill="hsl(10,40%,20%)"/>'
                            '<line fill="TRANSPARENT" stroke="inherit"/><circle fill="context-fill"/>'
                            '</svg>')
        normal = self.cli('audit', source)
        strict = self.cli('audit', source, '--strict', code=1)
        self.assertTrue(normal['ok'])
        self.assertTrue(strict['strict'])
        self.assertFalse(strict['ok'])
        self.assertEqual(normal['findings'], strict['findings'])
        self.assertEqual({(finding['code'], finding['value']) for finding in normal['findings']},
                         {('hardcoded-color', value) for value in
                          ('#123456', 'Rebeccapurple', 'rgba(0,0,0,.6)', 'hsl(10,40%,20%)')})

    def test_audit_reports_ids_without_color_findings_for_masks_and_clips(self):
        cases = [
            ('mask', 'star-off-mask', 'mask',
             '<path fill="#fff" d="M0 0h24v24H0z"/><path d="M3 3l18 18" fill="none" stroke="#000" stroke-width="4"/>'),
            ('clipPath', 'star-off-clip', 'clip-path', '<path fill="white" d="M0 0h24v24H0z"/>'),
        ]
        for tag, ident, attribute, shapes in cases:
            with self.subTest(tag=tag):
                source = self.write(f'{ident}.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
                                    f'<{tag} id="{ident}">{shapes}</{tag}>'
                                    f'<path {attribute}="url(#{ident})" fill="currentColor" d="M2 2h20v20H2z"/>'
                                    '</svg>')
                self.assertEqual(self.cli('audit', source)['findings'],
                                 [{'code': 'svg-id', 'source': str(source), 'element': tag, 'id': ident}])

    def test_audit_flags_hardcoded_colors_in_symbols_and_visible_shapes(self):
        source = self.write('symbol.svg', '<svg viewBox="0 0 24 24">'
                            '<defs><symbol id="s"><path fill="#111" d="M2 2h4v4H2z"/></symbol></defs>'
                            '<path fill="#111" d="M8 8h4v4H8z"/></svg>')
        findings = self.cli('audit', source)['findings']
        self.assertEqual([(finding['code'], finding['value']) for finding in findings],
                         [('hardcoded-color', '#111'), ('hardcoded-color', '#111')])

    def test_audit_flags_only_visible_white_paint(self):
        source = self.write('white.svg', '<svg viewBox="0 0 24 24">'
                            '<path fill="#fff"/><rect fill="#ffff"/><ellipse fill="#ffffff"/>'
                            '<path fill="#ffffffff"/><circle fill="white"/><path fill="rgb(255,255,255)"/>'
                            '<path fill="rgba(255,255,255,.5)"/><path fill="hsl(0,0%,100%)"/>'
                            '<circle fill="hsla(0,0%,100%,1)"/>'
                            '<path fill="rgba(255,255,255,0)"/><circle fill="hsla(0,0%,100%,0)"/>'
                            '<g opacity="0"><rect fill="white"/></g><path fill="#fff" fill-opacity="0"/>'
                            '<path stroke="white" stroke-opacity="0"/><rect fill="white" style="opacity:0%"/>'
                            '<g fill="white" fill-opacity="0"><path/></g>'
                            '<g fill="white"><path fill="currentColor"/></g></svg>')
        findings = self.cli('audit', source)['findings']
        self.assertCountEqual([finding['value'] for finding in findings if finding['code'] == 'opaque-white-cutout'],
                              ['#fff', '#ffff', '#ffffff', '#ffffffff', 'white', 'rgb(255,255,255)',
                               'rgba(255,255,255,.5)', 'hsl(0,0%,100%)', 'hsla(0,0%,100%,1)'])

    def test_audit_reports_duplicate_ids_across_inline_and_standalone_svgs(self):
        markup = '<svg viewBox="0 0 24 24"><defs><clipPath id="clip0"><rect/></clipPath></defs><path/></svg>'
        standalone = self.write('a.svg', markup)
        component = self.write('b.tsx', 'export function Icon() {\n  return (\n    ' + markup + '\n  )\n}\n')
        result = self.cli('audit', standalone, component)
        inline = f'{component}:3'
        self.assertEqual([entry['source'] for entry in result['inspected']], [str(standalone), inline])
        self.assertEqual([entry['kind'] for entry in result['inspected']], ['svg', 'inline'])
        duplicate = [finding for finding in result['findings'] if finding['code'] == 'duplicate-svg-id']
        self.assertEqual([(finding['id'], finding['sources']) for finding in duplicate],
                         [('clip0', [str(standalone), inline])])
        raw_ids = [finding for finding in result['findings'] if finding['code'] == 'svg-id']
        self.assertEqual([(finding['id'], finding['source']) for finding in raw_ids],
                         [('clip0', str(standalone)), ('clip0', inline)])

    def test_audit_normalizes_static_jsx_and_skips_dynamic_blocks(self):
        component = self.write('icon.tsx', '''export const dynamic = <svg width={props.size} viewBox={props.grid}>
  <path d={props.path}/>
</svg>
export const staticIcon = (
  <svg id="icon" viewBox="0 0 32 24" fill="none" stroke="currentColor"
       className="icon" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M0 0 L10 10" fillRule="evenodd" clipRule="evenodd"
          fillOpacity="1" strokeOpacity="1"/>
  </svg>
)
export const children = <svg viewBox="0 0 24 24">{props.children}</svg>
''')
        result = self.cli('audit', component, '--use-size', '16.5')
        self.assertEqual(result['use_size'], 16.5)
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['skipped'], [
            {'source': f'{component}:1', 'reason': 'dynamic JSX/template expression'},
            {'source': f'{component}:11', 'reason': 'dynamic JSX/template expression'},
        ])
        self.assertEqual(result['inspected'], [
            {'source': f'{component}:5', 'kind': 'inline', 'group': 'target', 'viewBox': [0, 0, 32, 24],
             'stroke_widths': [2.0], 'effective_stroke_px': 1.375, 'paint_mode': 'stroke'},
        ])
        self.assertEqual([(finding['code'], finding['id']) for finding in result['findings']], [('svg-id', 'icon')])

    def test_audit_walks_supported_component_files_and_bounds_svg_blocks(self):
        static = '<svg viewBox="0 0 24 24"><path/></svg>'
        dynamic = '<svg viewBox="{{ box }}"><path/></svg>'
        components = [self.write(f'src/icon.{ext}', f'<div>Text</div>\n{static}\n{static}\n{dynamic}')
                      for ext in ('jsx', 'html', 'htm', 'vue', 'svelte')]
        for name in ('.git', 'node_modules', 'dist', 'build', '.next', '__pycache__'):
            self.write(f'src/{name}/bad.svg', '<svg')
        self.write('src/ignore.js', '<svg viewBox="broken"></svg>')
        commented = self.write('src/comments.html', f'<!-- {static} -->\n{static}')
        result = self.cli('audit', self.base / 'src')
        expected = [f'{path}:{line}' for path in components for line in (2, 3)] + [f'{commented}:2']
        self.assertEqual(sorted(entry['source'] for entry in result['inspected']), sorted(expected))
        self.assertEqual(sorted(entry['source'] for entry in result['skipped']), sorted(f'{path}:4' for path in components))

    def test_audit_handles_nested_svgs_and_recovers_bounded_blocks_after_an_open_tag(self):
        source = self.write('icon.jsx', '''<svg viewBox="0 0 24 24"><svg><path/></svg></svg>
<svg viewBox="0 0 24 24">
<svg viewBox="0 0 24 24"><path/></svg>
''')
        result = self.cli('audit', source)
        self.assertEqual([entry['source'] for entry in result['inspected']], [f'{source}:1', f'{source}:3'])
        self.assertEqual(result['skipped'], [])

    def test_audit_rejects_inline_scripts_even_if_they_contain_braces(self):
        source = self.write('icon.html', '<svg viewBox="0 0 24 24"><path/>'
                            '<script>function run() { return 1; }</script></svg>')
        result = self.cli('audit', source, code=1)
        self.assertIn('script', result['errors'][0]['message'])
        self.assertEqual(result['skipped'], [])

    def test_audit_rejects_broken_static_inline_xml(self):
        for suffix in ('html', 'tsx', 'vue', 'svelte'):
            for literal in ('', '<!-- Keep {braces} here. -->', '<style>path {fill: red}</style>'):
                with self.subTest(suffix=suffix, literal=literal):
                    source = self.write(f'icon.{suffix}', f'<svg>{literal}<path d="M0 0"></svg>')
                    result = self.cli('audit', source, code=1)
                    self.assertEqual(result['skipped'], [])
                    self.assertEqual(result['errors'][0]['source'], f'{source}:1')
                    self.assertIn('broken SVG XML', result['errors'][0]['message'])

    def test_audit_skips_dynamic_inline_expressions(self):
        for suffix, attribute in (('tsx', 'strokeWidth={width}'), ('vue', ':stroke-width="width"')):
            with self.subTest(suffix=suffix):
                source = self.write(f'icon.{suffix}', f'<svg {attribute}><path d="M0 0" /></svg>')
                result = self.cli('audit', source)
                self.assertEqual(result['errors'], [])
                self.assertEqual(result['skipped'], [
                    {'source': f'{source}:1', 'reason': 'dynamic JSX/template expression'},
                ])

    def test_audit_uses_neighbors_only_for_reference_metrics(self):
        target = self.svg('target.svg')
        host = ('<svg viewBox="0 0 24 24" stroke="#000"><defs><clipPath id="clip0"><rect/></clipPath></defs>'
                '<path d="M0 0 L24 24" fill="#fff"/><use href="https://example.org/sprite.svg#glyph"/></svg>')
        neighbors = [self.write(f'neighbors/{name}.svg', host) for name in ('a', 'b')]
        for flag in ('--neighbors', '--baseline'):
            with self.subTest(flag=flag):
                result = self.cli('audit', target, '--use-size', 16, flag, *neighbors, '--strict')
                self.assertEqual(result['findings'], [])
                self.assertEqual([row['group'] for row in result['inspected']], ['neighbor', 'neighbor', 'target'])
                for row in result['inspected'][:2]:
                    self.assertAlmostEqual(row['effective_stroke_px'], 2 / 3)

    def test_audit_reports_broken_neighbor_xml(self):
        target = self.svg('target.svg')
        neighbor = self.write('bad.svg', '<svg viewBox="0 0 24 24"><path></svg>')
        result = self.cli('audit', target, '--neighbors', neighbor, code=1)
        self.assertEqual(result['findings'], [])
        self.assertEqual(result['errors'][0]['source'], str(neighbor))
        self.assertIn('broken SVG XML', result['errors'][0]['message'])

    def test_audit_compares_target_strokes_at_the_requested_size(self):
        def stroked(name, width, height, stroke):
            return self.write(name, f'<svg viewBox="0 0 {width} {height}" fill="none" '
                              f'stroke="currentColor" stroke-width="{stroke}"><path/></svg>')

        host = stroked('icons/host.svg', 24, 24, 2)
        peer = stroked('neighbors/peer.svg', 24, 24, 2)
        small = stroked('icons/small.svg', 16, 16, 1.33)
        heavy = stroked('icons/heavy.svg', 16, 16, 2)
        matched = stroked('icons/matched.svg', 24, 24, 2)
        wide = stroked('icons/wide.svg', 32, 24, 2)
        clean = self.cli('audit', small, '--use-size', 16, '--neighbors', host, peer, '--strict')
        self.assertEqual(clean['findings'], [])
        result = self.cli('audit', self.base / 'icons', '--use-size', 16, '--neighbors', host,
                          '--baseline', peer.parent, '--strict', code=1)
        by_source = {entry['source']: entry for entry in result['inspected']}
        self.assertEqual(len(by_source), len(result['inspected']))
        self.assertEqual({source for source, entry in by_source.items() if entry['group'] == 'neighbor'},
                         {str(host), str(peer)})
        self.assertEqual(by_source[str(small)]['viewBox'], [0, 0, 16, 16])
        self.assertAlmostEqual(by_source[str(small)]['effective_stroke_px'], 1.33)
        self.assertAlmostEqual(by_source[str(matched)]['effective_stroke_px'], 4 / 3)
        self.assertAlmostEqual(by_source[str(wide)]['effective_stroke_px'], 4 / 3)
        finding, = result['findings']
        self.assertEqual(finding['code'], 'stroke-weight-outlier')
        self.assertEqual(finding['source'], str(heavy))
        self.assertAlmostEqual(finding['effective_stroke_px'], 2)
        self.assertAlmostEqual(finding['reference_stroke_px'], 4 / 3)
        self.assertAlmostEqual(finding['ratio'], 1.5)

    def test_audit_uses_all_stroked_svgs_when_neighbor_strokes_are_unavailable(self):
        for name, stroke in (('a', '2'), ('b', '2'), ('c', '3')):
            self.write(f'target/{name}.svg', '<svg viewBox="0 0 24 24" fill="none"><path '
                       f'stroke="currentColor" stroke-width="{stroke}"/></svg>')
        host = self.write('host.svg', '<svg viewBox="0 0 24 24"><circle/></svg>')
        result = self.cli('audit', self.base / 'target', '--use-size', 24, '--neighbors', host)
        self.assertEqual([(finding['code'], Path(finding['source']).name) for finding in result['findings']],
                         [('stroke-weight-outlier', 'c.svg')])


if __name__ == '__main__':
    unittest.main()
