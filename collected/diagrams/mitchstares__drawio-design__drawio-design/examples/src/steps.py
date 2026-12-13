"""Steps: port of diagram-design assets/example-steps.html (and -dark).

One contiguous rail of five equal stage segments, a two-digit number and guide above each stage,
an icon medallion on the rail, and a title + two-line description below. Stage 03 (Synthesize) is
focal. There are no connectors: the left-to-right rail is the order.

Structure in draw.io:
- rail segments are plain rect vertices (touching end to end); the focal segment gets 1px accent
  rules top and bottom as plain lines (a rect stroke would also draw the sides);
- each medallion is a real ellipse vertex with an opaque paper fill (the original's paper mask);
  the focal one carries a full-size accent-tint child ellipse over its paper fill. The icon, number,
  guide, title and description lines are children of the medallion, so a stage drags as one unit;
- icons are path() stencils converted from the original 24x24 Tabler markup (shared converter in
  high-level.py).
"""
import importlib.util
from pathlib import Path

from _common import run
from ddio import Diagram, snap, text_width

_spec = importlib.util.spec_from_file_location('high_level', Path(__file__).with_name('high-level.py'))
hl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hl)
svg_to_cmds, adopt = hl.svg_to_cmds, hl.adopt

OY = 80          # title band: every original y gets +80
W, H = 1280, 720 + OY

ICONS = {
    'file': ['M14 3v4a1 1 0 0 0 1 1h4', 'M17 21h-10a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2h7l5 5v11a2 2 0 0 1 -2 2'],
    'users': ['M5 7a4 4 0 1 0 8 0a4 4 0 1 0 -8 0', 'M3 21v-2a4 4 0 0 1 4 -4h4a4 4 0 0 1 4 4v2',
              'M16 3.13a4 4 0 0 1 0 7.75', 'M21 21v-2a4 4 0 0 0 -3 -3.85'],
    'search': ['M3 10a7 7 0 1 0 14 0a7 7 0 1 0 -14 0', 'M21 21l-6 -6'],
    'database': ['M4 6a8 3 0 1 0 16 0a8 3 0 1 0 -16 0', 'M4 6v6a8 3 0 0 0 16 0v-6', 'M4 12v6a8 3 0 0 0 16 0v-6'],
    'container': ['M12 3l8 4.5l0 9l-8 4.5l-8 -4.5l0 -9l8 -4.5', 'M12 12l8 -4.5M12 12l0 9M12 12l-8 -4.5M16 5.25l-8 4.5'],
}

STEPS = [
    ('frame', '01', 'Frame', ['Define the decision', 'and its success signal'], 'file', False),
    ('research', '02', 'Research', ['Gather evidence from', 'customers and operators'], 'users', False),
    ('synthesize', '03', 'Synthesize', ['Turn observations into', 'one testable direction'], 'search', True),
    ('decide', '04', 'Decide', ['Commit the scope and', 'name the trade-offs'], 'database', False),
    ('ship', '05', 'Ship', ['Release, measure, and', 'feed learning forward'], 'container', False),
]

# Layout grammar (type-steps.md section 2), original coordinates
OUTER_X, RAIL_Y, RAIL_H = 80, 240, 48
MED_CY, MED_R = 264, 36
NUMBER_Y, GUIDE_Y0, GUIDE_Y1 = 164, 184, 220      # number baseline, guide rule
TITLE_Y, DESC_Y = 360, (388, 408)                  # baselines
LEGEND_RULE_Y, LEGEND_Y = 600, 640


def child_text(d, parent, origin, cx, by, txt, size, role, color, id, bold=None, italic=False, anchor='middle'):
    """SVG-style text (anchor x, baseline y, page coords) as a child of `parent` at page `origin`."""
    mono = role in ('sublabel', 'eyebrow', 'arrow-label')
    w = snap(text_width(txt, size, mono=mono) + 8)
    x = cx - w / 2 if anchor == 'middle' else cx
    return d.text(x - origin[0], by - size - origin[1], w, size + 4, txt, role=role, color=color, size=size,
                  bold=bold, italic=italic, align='center' if anchor == 'middle' else 'left', parent=parent, id=id)


def build(skin='light'):
    d = Diagram('steps' + ('-dark' if skin == 'dark' else ''), W, H, skin=skin, profile='default')
    d.title('From question to shipped decision', eyebrow='Steps · Diagram Design')

    n = len(STEPS)
    stage_w = min(224, 4 * ((W - 2 * OUTER_X) // (4 * n)))
    start_x = (W - n * stage_w) // 2
    ry = RAIL_Y + OY

    # 1. Rail: alternating ink 0.05 / 0.09 segments, focal = accent-tint with accent top/bottom rules.
    for i, (sid, num, title, desc, ico, focal) in enumerate(STEPS):
        x = start_x + i * stage_w
        fill = 'accent-tint' if focal else ('ink@0.05' if i % 2 == 0 else 'ink@0.09')
        d.shape(f'rail-{sid}', x, ry, stage_w, RAIL_H, fill=fill, stroke='none')
        if focal:
            d.line(x, ry, x + stage_w, ry, color='accent', id=f'rail-{sid}-top', layer='nodes')
            d.line(x, ry + RAIL_H, x + stage_w, ry + RAIL_H, color='accent', id=f'rail-{sid}-bottom', layer='nodes')

    # 2. Medallions with their stage furniture as children.
    for i, (sid, num, title, desc, ico, focal) in enumerate(STEPS):
        cx = start_x + i * stage_w + stage_w // 2
        mx, my = cx - MED_R, MED_CY + OY - MED_R
        mid = d.shape(f'med-{sid}', mx, my, 2 * MED_R, 2 * MED_R, shape='ellipse', fill='paper',
                      stroke='accent' if focal else 'ink')
        o = (mx, my)
        if focal:  # accent-tint over the opaque paper mask; the parent's stroke stays visible through it
            tid = d.shape(f'med-{sid}-tint', 0, 0, 2 * MED_R, 2 * MED_R, shape='ellipse', fill='accent-tint', stroke='none')
            adopt(d, tid, mid, 0, 0)
        col = 'accent' if focal else 'ink'
        cmds = [c for p in ICONS[ico] for c in svg_to_cmds(p)]
        icid = d.path(f'ico-{sid}', cx - 12, MED_CY + OY - 12, 24, 24, cmds, fill='none', stroke=col, stroke_width=1.5)
        adopt(d, icid, mid, *o)

        # number + guide above
        child_text(d, mid, o, cx, NUMBER_Y + OY, num, 8, 'eyebrow', 'accent' if focal else 'muted',
                   id=f'num-{sid}', bold=True)
        d.line(cx, GUIDE_Y0 + OY, cx, GUIDE_Y1 + OY, color='accent' if focal else 'rule-solid',
                     id=f'guide-{sid}', layer='nodes')
        # copy block below
        child_text(d, mid, o, cx, TITLE_Y + OY, title, 12, 'node-name', 'accent' if focal else 'ink',
                   id=f'title-{sid}', bold=True)
        for j, line in enumerate(desc):
            child_text(d, mid, o, cx, DESC_Y[j] + OY, line, 9, 'sublabel', 'muted', id=f'desc-{sid}-{j}')

    # 3. Legend strip: hairline, LEGEND eyebrow, two medallion swatches and an italic note.
    ly = LEGEND_Y + OY
    d.line(40, LEGEND_RULE_Y + OY, W - 40, LEGEND_RULE_Y + OY, color='ink@0.10', width=0.8, id='legend-rule', layer='top')
    d.text(40, 620 + OY - 8, snap(text_width('LEGEND', 8, mono=True) + 4), 12, 'LEGEND', role='eyebrow', color='muted',
           size=8, bold=False, id='legend-title')
    d.shape('legend-stage', 44, ly - 8, 16, 16, shape='ellipse', fill='paper', stroke='ink', layer='top')
    d.shape('legend-focal', 140, ly - 8, 16, 16, shape='ellipse', fill='accent-tint', stroke='accent', layer='top')
    for k, (tx, txt, it) in enumerate([(68, 'Stage', False), (164, 'Focal stage', False),
                                       (284, 'Equal spacing shows order, not elapsed time.', True)]):
        tw = snap(text_width(txt, 8.5) + 8)
        d.text(tx, ly + 4 - 8.5 - 1, tw, 12, txt, role='node-name', size=8.5, bold=False, italic=it, color='muted',
               id=f'legend-t{k}')
    return d


if __name__ == '__main__':
    run(build)
