"""High-level (vertical chevrons): port of diagram-design assets/example-high-level-vertical.html (and -dark).

Adds the right strip of vertical chevrons (Orchestration / Security / Observability), the Airflow bar,
and two cross-cutting bars (Identity, Monitoring). Shared helpers live in high-level.py.
"""
import importlib.util
from pathlib import Path

from _common import run
from ddio import Diagram

_spec = importlib.util.spec_from_file_location('high_level', Path(__file__).with_name('high-level.py'))
hl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hl)
OY, label, icon, component, bar, swatch, legend_text, set_style, bands = (
    hl.OY, hl.label, hl.icon, hl.component, hl.bar, hl.swatch, hl.legend_text, hl.set_style, hl.bands)

# Security colour override. The original's rust-red #b85450 (dark #d97a78) is not a role of the default
# profile, so, as in dp-integration, security maps to `accent`. The chevron keeps the light accent hex in
# both skins so the fixed #f5f5f5 label holds contrast (the dark accent #f08a59 would not).
SECURITY_CHEVRON = 'accent'


def vchevrons(d, skin, segs, names, override=None):
    """Right strip at x=972, w=28: flat top / point bottom, notch top / point bottom, notch top / flat bottom."""
    override = override or {}
    fills = bands(skin)
    n = len(names)
    for i, (y0, y1) in enumerate(segs):
        h = y1 - y0
        top = [(0, 0), (28, 0)] if i == 0 else [(0, 0), (14, 12), (28, 0)]
        bot = [(28, h - 12), (14, h), (0, h - 12)] if i < n - 1 else [(28, h), (0, h)]
        pts = top + bot
        cmds = [('M', *pts[0])] + [('L', *p) for p in pts[1:]] + [('Z',)]
        d.path(f'vchev-{i}', 972, y0 + OY, 28, h, cmds, fill=override.get(i, fills[i % 2]), layer='zones')
        # rotated -90: the box is laid out unrotated (84 x 12) and turned about its centre (986, cy)
        cy = (y0 + y1) / 2 + OY
        t = d.text(944, cy - 6, 84, 12, names[i], role='eyebrow', color=hl.BAND_LABEL if skin == 'light' else 'ink', size=7, bold=False,
                   align='center', id=f'vchev-{i}-t')
        set_style(d, t, rotation=-90)


def build(skin='light'):
    light = skin == 'light'
    d = Diagram('high-level-vertical' + ('' if light else '-dark'), 1000, 600 + OY, skin=skin, profile='default')
    d.title('High-level architecture · Vertical Orchestration + Security',
            eyebrow='Architecture · Diagram Design · Parametric', x=4)

    # horizontal banner: effective_w = 964 (28px strip + 8px margin), widths [192,192,192,192,196]
    hl.chevrons(d, skin, [0, 192, 384, 576, 768, 964],
                ['DATA SOURCES', 'INGESTION', 'STORAGE', 'TRANSFORM', 'VISUALIZATION'], 964)
    # right strip: 3 verticals, 2 crosscuts -> strip 40..472, heights [144,144,144]
    vchevrons(d, skin, [(40, 184), (184, 328), (328, 472)], ['ORCHESTRATION', 'SECURITY', 'OBSERVABILITY'],
              override={1: SECURITY_CHEVRON})

    # structural zones
    d.zone('sources', 4, 40 + OY, 184, 336, fill='ink@0.02' if light else 'ink@0.03',
           stroke='ink@0.20' if light else 'ink@0.22', dashed='6 3', rx=6)
    label(d, 96, 52 + OY, 'SOURCES', 7, role='eyebrow', color='muted', bold=False, id='sources-t')
    k8s = d.zone('cluster', 196, 40 + OY, 768, 336, fill='ink@0.02' if light else 'ink@0.03', stroke='ink@0.18', rx=8)
    set_style(d, k8s, strokeWidth=1.2)

    # cross-cutting bar 1: Identity (security colour -> accent)
    idb = bar(d, 'identity', 4, 388 + OY, 960, 40, 'accent@0.06' if light else 'accent@0.10',
              'accent@0.35' if light else 'accent@0.45', rx=6)
    o = (4, 388 + OY)
    icon(d, 'keycloak', 16, 398 + OY, 20, 'accent', parent=idb, origin=o)
    label(d, 484, 410 + OY, 'Identity Manager', 10, role='node-name', color='accent', parent=idb, origin=o)
    label(d, 484, 422 + OY, '(Keycloak · LDAP · OIDC)', 8, parent=idb, origin=o)
    # cross-cutting bar 2: Monitoring (neutral)
    mon = bar(d, 'monitoring', 4, 432 + OY, 960, 40, 'ink@0.05' if light else 'ink@0.06',
              'ink@0.20' if light else 'ink@0.18', rx=6)
    o = (4, 432 + OY)
    icon(d, 'chart', 16, 442 + OY, 20, 'muted', parent=mon, origin=o)
    label(d, 484, 454 + OY, 'Monitoring & Observability', 10, role='node-name', color='ink', parent=mon, origin=o)
    label(d, 484, 466 + OY, '(Prometheus · Grafana · Loki)', 8, parent=mon, origin=o)

    # sources (w=176 h=64 at x=8)
    src = {}
    for key, y, name, sub, ico in [('pg', 60, 'PostgreSQL', 'CDC · SQL · API', 'database'),
                                   ('sftp', 140, 'SFTP drop', 'Batch · landing', 'upload'),
                                   ('web', 220, 'Web forms', 'Survey · admin', 'globe'),
                                   ('legacy', 300, 'Legacy system', 'Trade · mainframe', 'server')]:
        src[key] = component(d, key, 8, y + OY, 176, 64, name, sub, 'EXT', ico, skin, stroke='ink@0.22',
                             ico_xy=(62, y + 6 + OY))

    # orchestration bar (12px inside the cluster)
    af = bar(d, 'airflow', 208, 52 + OY, 744, 44, 'ink@0.05' if light else 'ink@0.06', 'ink@0.18')
    o = (208, 52 + OY)
    icon(d, 'airflow', 914, 58 + OY, 24, 'muted', parent=af, origin=o)
    label(d, 580, 71 + OY, 'Orchestration / Workflow Automation', 10, role='node-name', color='ink', parent=af, origin=o)
    label(d, 580, 84 + OY, '(Apache Airflow)', 8, parent=af, origin=o)

    # cluster nodes: w=152 h=80, centred on their chevron (Superset 788, 2px left of cx=866 for the 4px grid)
    common = dict(name_dy=46)
    nifi = component(d, 'nifi', 212, 120 + OY, 152, 80, 'Apache NiFi', 'Collect · route · transform', 'COLL', 'nifi',
                     skin, ico_xy=(332, 126 + OY), **common)
    trino = component(d, 'trino', 404, 120 + OY, 152, 80, 'Trino', 'SQL · data virtualization', 'VIRT', 'trino',
                      skin, ico_xy=(524, 126 + OY), **common)
    minio = component(d, 'minio', 404, 216 + OY, 152, 80, 'MinIO / S3', 'Object store · S3-API', 'STORE', 'minio',
                      skin, focal=True, ico_xy=(524, 222 + OY), rx=8, **common)
    nb = component(d, 'notebooks', 596, 120 + OY, 152, 80, 'Notebooks', 'Jupyter · Python · R', 'ANLZ', 'jupyter',
                   skin, ico_xy=(716, 126 + OY), **common)
    sup = component(d, 'superset', 788, 120 + OY, 152, 80, 'Superset', 'Dashboards · reports', 'DASH', 'superset',
                    skin, ico_xy=(908, 126 + OY), **common)

    # Kubernetes label (children of the cluster zone)
    icon(d, 'kubernetes', 212, 348 + OY, 20, 'muted', parent=k8s, origin=(196, 40 + OY))
    label(d, 236, 362 + OY, 'Kubernetes', 8, role='node-name', color='muted', anchor='start', bold=False,
          parent=k8s, origin=(196, 40 + OY))

    # connectors (ports and bends from the original path coordinates)
    sec = dict(width=1)
    d.edge(src['pg'], nifi, exit=(160 / 176, 1), entry=(0, 0.15), points=[(168, 132 + OY)], **sec)
    d.edge(src['sftp'], nifi, exit=(1, 0.5), entry=(0, 0.65), **sec)
    d.edge(src['web'], nifi, exit=(1, 0.5), entry=(24 / 152, 1), points=[(236, 252 + OY)], **sec)
    d.edge(src['legacy'], nifi, exit=(1, 0.5), entry=(48 / 152, 1), points=[(260, 332 + OY)], **sec)
    for tgt, cx in [(nifi, 288), (trino, 480), (nb, 672)]:   # trigger drops at each node's cx
        e = d.edge(af, tgt, exit=((cx - 208) / 744, 1), entry=(0.5, 0), dashed='4 3', width=1, hop=False)
        set_style(d, e, endSize=5)  # arrow-sm
    d.edge(nifi, trino, exit=(1, 0.35), entry=(0, 0.35), **sec)
    d.edge(nifi, minio, exit=(1, 0.7), entry=(0, 0.5), points=[(388, 176 + OY), (388, 256 + OY)], kind='accent',
           hop=False)
    d.edge(trino, minio, exit=(0.5, 1), entry=(0.5, 0), kind='ink@0.30', dashed='4 3', width=1)   # query read-back
    d.edge(minio, nb, exit=(1, 0.5), entry=(0, 0.5), points=[(580, 256 + OY), (580, 160 + OY)], kind='accent',
           hop=False)
    d.edge(nb, sup, exit=(1, 0.5), entry=(0, 0.5), **sec)

    # legend (pushed down to clear the second crosscut)
    d.line(40, 496 + OY, 952, 496 + OY, color='ink@0.10' if light else 'ink@0.18', width=0.8, id='legend-rule',
           layer='top')
    label(d, 40, 512 + OY, 'LEGEND', 8, role='eyebrow', color='muted', anchor='start', bold=False, id='legend-title')
    sy = 520 + OY
    swatch(d, 'leg-ext', 40, sy, 'none', 'ink@0.30', dashed='4 3')
    legend_text(d, 68, 530 + OY, 'External · outside cluster')
    swatch(d, 'leg-k8s', 232, sy, 'ink@0.04' if light else 'ink@0.06', 'ink@0.25' if light else 'ink@0.20')
    legend_text(d, 260, 530 + OY, 'Kubernetes boundary')
    swatch(d, 'leg-focal', 404, sy, 'accent@0.10' if light else 'accent@0.14', 'accent', width=1.2)
    legend_text(d, 432, 530 + OY, 'Focal (storage hub)')
    ly = 522 + OY
    d.line(552, ly, 572, ly, color='accent', width=1.2, arrow=True, id='leg-primary', layer='top')
    legend_text(d, 580, 527 + OY, 'Primary path')
    t = d.line(680, ly, 700, ly, color='muted', width=1, dashed='4 3', arrow=True, id='leg-trigger', layer='top')
    set_style(d, t, endSize=5)
    legend_text(d, 708, 527 + OY, 'Orchestration trigger')
    d.line(836, ly, 856, ly, color='ink@0.30', width=1, dashed='4 3', arrow=True, id='leg-query', layer='top')
    legend_text(d, 864, 527 + OY, 'Query read-back')
    return d


if __name__ == '__main__':
    run(build)
