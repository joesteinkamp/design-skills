#!/usr/bin/env python3
"""deckkit — reusable helpers for building clean slides with python-pptx.

General-purpose: works whether you build ON a user's template (open_template) or
from scratch when they have none (blank_deck + title_bar/footer). Import this from
a small per-deck build script rather than copy-pasting primitives every time.
A brand-free worked example lives at references/examples/build_example_generic.py.

Design intent (see references/design-principles.md — these are the PRESENTED-deck defaults; a
read-alone / reference / poster deck legitimately runs denser, so flex by delivery mode):
  - terse, few-word points for a SPOKEN deck (a visual aid, not a document); a read-alone deck
    carries the fuller sentence a speaker would otherwise say
  - native diagrams (boxes + arrows) over walls of text
  - a clear title per slide; results figures always get a legend + a takeaway

The palette/fonts below are sensible DEFAULTS. When building on a template, pull
the real brand colors from it (inspect_template.py / theme) and set FONT to match;
when building from scratch, pick colors from the user's brand or pick a clean set.

Equations: NEVER rely on Unicode modifier-letter super/subscripts (ᴴ ᵀ ᵣ) — many
display fonts lack those glyphs and render tofu/overlap. Use eq_par(), which draws
real baseline-shifted ASCII in a full-coverage font, so it is crisp anywhere.
"""
# ── runtime-dependency backstop ────────────────────────────────────────────────────────────────
# Ensure the REQUIRED pip deps the moment deckkit is imported — the universal chokepoint EVERY deck
# build passes through, by ANY code agent, on any host. Step 0's `check_env.py --ensure` is a PROSE
# instruction an agent can skip; when it is skipped a missing dep otherwise surfaces here as a bare
# `ModuleNotFoundError` with no pointer to the fix. This makes the auto-install agent-independent.
# It fires ONLY when a dep is actually missing (`find_spec` is a cheap LOCATE, never a slow import),
# so it costs nothing on a warm machine; it installs into THIS interpreter with a `--user` fallback
# for externally-managed (PEP 668) envs, and never `--break-system-packages` (the user's call). Opt
# out with SLIDE_MAKER_NO_ENV_CHECK=1. Keep the list in lockstep with check_env.REQUIRED_PIP.
# (import-name, pip-name) — kept in lockstep with check_env.REQUIRED_PIP; test_env_bootstrap.py
# asserts the two are identical so they can never drift.
_RUNTIME_DEPS = [("pptx", "python-pptx"), ("pymupdf", "pymupdf"), ("PIL", "Pillow"),
                 ("matplotlib", "matplotlib"), ("numpy", "numpy")]


def _ensure_runtime_deps():
    import importlib, importlib.util, os, subprocess, sys
    if os.environ.get("SLIDE_MAKER_NO_ENV_CHECK"):
        return

    def _missing():
        out = []
        for mod, pkg in _RUNTIME_DEPS:
            try:
                if importlib.util.find_spec(mod) is None:
                    out.append(pkg)
            except Exception:
                pass                 # a probe error is not evidence of absence — never install on it
        return out

    need = _missing()
    if not need:
        return
    sys.stderr.write("[deckkit] required deps missing (%s) — installing into %s …\n"
                     % (", ".join(need), sys.executable))
    for extra in ([], ["--user"]):
        try:
            if subprocess.run([sys.executable, "-m", "pip", "install", *extra, *need],
                              timeout=900).returncode == 0:
                break
        except Exception:
            pass
    importlib.invalidate_caches()
    still = _missing()
    if still:
        raise ModuleNotFoundError(
            "deckkit needs %s and could not auto-install them. Run:  python3 %s/check_env.py "
            "--ensure   (or install by hand: %s -m pip install %s)"
            % (", ".join(still), os.path.dirname(os.path.abspath(__file__)),
               sys.executable, " ".join(still)))


_ensure_runtime_deps()

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_FILL
from pptx.oxml.ns import qn, nsdecls
from pptx.oxml import parse_xml
import math
import re
import os as _os_rg
import sys as _sys_rg

_sys_rg.path.insert(0, _os_rg.path.dirname(_os_rg.path.abspath(__file__)))
import rotgeom  # noqa: E402 — where a rotated shape PAINTS; the one definition lint_deck shares
from pil_compat import pixels  # noqa: E402 — Image.getdata() leaves in Pillow 14

# ---- default professional palette (a neutral blue scheme). NOT tied to any brand —
# when building on a template, override these with the template's real theme colours.
DEEP    = RGBColor(0x00, 0x3C, 0x66)   # deep navy — strong text / dark panels
BLUE    = RGBColor(0x00, 0x7C, 0xC2)   # accent blue — bullets, primary boxes
TEAL    = RGBColor(0x00, 0x9F, 0xBD)   # secondary accent
MAGENTA = RGBColor(0xE3, 0x00, 0x4F)   # highlight / "after" / callout rule
SLATE   = RGBColor(0x3A, 0x4A, 0x55)   # body text
MUTE    = RGBColor(0x5A, 0x64, 0x72)   # captions / secondary (clears 4.5:1 on white; code
                                       # panels use text_c, so this is safe on dark too)
TINT    = RGBColor(0xEA, 0xF3, 0xFA)   # light callout fill
LIGHT   = RGBColor(0xF4, 0xF8, 0xFB)   # lighter fill
PALE    = RGBColor(0xBF, 0xDE, 0xF0)   # pale text on dark panels
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
# secondary accents — for VARIETY so diagrams don't read monotone. The first two
# are from the template theme (brand-coherent); rotate through ACCENTS for chips.
GOLD    = RGBColor(0xC0, 0x96, 0x5C)   # theme accent5
STEEL   = RGBColor(0x6E, 0x90, 0xA6)   # theme accent3
VIOLET  = RGBColor(0x6A, 0x4C, 0x93)
GREEN   = RGBColor(0x2E, 0x8B, 0x57)
ACCENTS = [BLUE, TEAL, GOLD, STEEL, VIOLET, GREEN]   # cycle for multi-item diagrams
# colour-blind-safe categorical fallback (Okabe-Ito) — swap in for ACCENTS when accessibility is asked for
OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

# layout: keep a consistent gutter of whitespace between a figure and any adjacent
# text/callout/edge. Crowding elements together reads as amateur — give them room.
GUTTER  = 0.4   # inches
# the bottom band reserved for footer() chrome (tag + page number sit at h_in - 0.35).
# content_band()/bottom_callout() keep content out of this zone, so a bottom callout can
# never grow into the footer — the recurring "callout collided with the footer" failure.
FOOTER_BAND = 0.5   # inches, measured up from the slide's bottom edge


def contrast_ratio(c1, c2):
    """WCAG contrast ratio between two colours (RGBColor or 'RRGGBB' hex string).
    Returns a number from 1 (none) to 21 (black-on-white). Body text wants >= 4.5;
    large/bold text >= 3. Use it to sanity-check a text colour against its fill before
    you even render — e.g. a pale caption on a tint, or grey body on white.
        if contrast_ratio(MUTE, WHITE) < 4.5: ...  # too faint, darken it
    Note: this checks the *colour pair*; the render still tells you about size/overlap."""
    def lum(c):
        if isinstance(c, str):
            c = RGBColor.from_string(c)
        chans = []
        for v in (c[0], c[1], c[2]):
            s = v / 255.0
            chans.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
        return 0.2126 * chans[0] + 0.7152 * chans[1] + 0.0722 * chans[2]
    l1, l2 = sorted((lum(c1), lum(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


_BLACK = RGBColor(0x11, 0x11, 0x11)   # near-black escalation ink for the muddy mid-luminance band
_PURE_BLACK = RGBColor(0, 0, 0)       # the last resort: black or white ALWAYS clears 4.58:1, #111111 does not
                                      # (4.43:1 on #1F8A70 — a preset's accent, final review 2026-10-04)


def _legible_ink(bg, light=None, dark=None):
    """Pick the on-fill label ink over ``bg``. Prefer the house pair (WHITE vs DEEP navy) so the
    deck's dark ink stays navy everywhere it works; but if NEITHER clears the 4.5:1 body floor — a
    mid-luminance fill where navy reads too light and white too dark (the classic mid-blue funnel
    band / segmented sliver) — escalate the dark side to near-black so the label stays legible. This
    makes 'contrast-aware' an actual guarantee, not a coin-flip between two candidates that can both
    lose. Replaces the ``WHITE if contrast_ratio(WHITE,bg) >= contrast_ratio(DEEP,bg) else DEEP`` idiom."""
    light = WHITE if light is None else light
    dark = DEEP if dark is None else dark
    cw, cd = contrast_ratio(light, bg), contrast_ratio(dark, bg)
    best = light if cw >= cd else dark
    if contrast_ratio(best, bg) < 4.5:
        for alt in (_BLACK, _PURE_BLACK, WHITE):        # near-black first (the house escalation), then the poles
            if contrast_ratio(alt, bg) >= 4.5:
                return alt
        return max((best, _BLACK, _PURE_BLACK, WHITE), key=lambda c_: contrast_ratio(c_, bg))
    return best


def on(fill):
    """The label ink that stays legible ON ``fill`` — the public name for ``_legible_ink``.

    `sigs.py`'s CALL-SHAPE CONTRACTS has told authors for a long time to "keep a token per ground
    and resolve by ground (`mute_for(bg)`, `on(fill)`), never by name" — and NEITHER function
    existed. Following the contract card verbatim raised AttributeError. `check_reference_code.py`
    resolves every deckkit call taught in the skill's prose against the real module, but its scope
    is SKILL.md + references/*.md + agents/*.md, so the one file whose entire job is stating
    correct call shapes was the one file outside the checker.

        text(s, x, y, w, h, [[(label, 13, dk.on(card_fill), True, False)]])
    """
    return _legible_ink(_as_rgb(fill))


def mute_for(bg, target=3.0):
    """The muted/secondary ink for ``bg`` — the ground-resolved counterpart of ``MUTE``.

    ``MUTE`` is a single token tuned for a light canvas; on a dark register the same grey measures
    ~2-3:1 and the caption it was meant for goes quiet. This resolves a secondary ink from the
    ground instead: it starts from the legible ink for ``bg`` and blends it back toward the ground
    just far enough to read as secondary while still clearing ``target``.

    ``target`` is 3.0 (the non-text / large-text floor) by default. Pass **4.5 for body-size
    text** — a 9-10pt caption is body size, and a helper that guarantees only 3:1 for it just
    moves the failure from "unreadable" to "warned about".

        dk.text(s, x, y, w, h, [[(caption, 10, dk.mute_for(deck_bg, 4.5), False, False)]])
    """
    g = _as_rgb(bg)
    ink = _legible_ink(g)
    best = ink
    for t in (0.25, 0.32, 0.4, 0.48):
        cand = _blend(_as_rgbc(ink), _as_rgbc(g), t)
        if contrast_ratio(cand, g) < target:
            break
        best = cand
    return best


def _darken_to(color, bg, target=4.5):
    """Darken ``color`` toward near-black — KEEPING its hue — until it clears ``target`` contrast on
    ``bg``. For a same-hue label on a light tint of its own accent (a swimlane header, a tinted chip)
    where the raw accent reads too faint: the hue survives as the visual key, legibility is guaranteed."""
    c = _as_rgbc(color)
    for t in (0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
        cc = _blend(c, _BLACK, t)
        if contrast_ratio(cc, bg) >= target:
            return cc
    return _blend(c, _BLACK, 0.9)


def _ink_reaching(color, bg, target=4.5):
    """``color`` moved the LEAST distance that makes it clear ``target`` on ``bg`` — toward near-black
    on a light ground, toward white on a dark one — so an accent label keeps its hue as the key and
    stays legible. A pair that already clears ``target`` comes back unchanged (byte-identical output).
    For TEXT set in an accent: the accent's own non-text marks (a rule, a bar) keep the exact accent.
    Raises if neither pole can reach ``target`` (a ground no ink reaches 4.5:1 on cannot carry text)."""
    c, g = _as_rgbc(color), _as_rgbc(bg)
    if contrast_ratio(c, g) >= target:
        return c
    # toward the pole on the colour's OWN side of the ground (a light accent on a dark card lightens), unless that
    # pole cannot reach the target there — then the other one (white text on a mid green turns dark). Pure black, not
    # #111111: black or white always clears 4.58:1, so at 4.5 or 3.0 this never raises.
    lighter = contrast_ratio(c, _PURE_BLACK) > contrast_ratio(g, _PURE_BLACK)
    for pole in ((WHITE, _PURE_BLACK) if lighter else (_PURE_BLACK, WHITE)):
        if contrast_ratio(pole, g) >= target:
            break
    else:
        raise ValueError("no ink reaches %.1f:1 on #%s — the ground itself is too mid-toned for text"
                         % (target, g))
    lo, hi = 0.0, 1.0                                    # smallest blend that clears the target
    for _ in range(20):
        mid = (lo + hi) / 2
        if contrast_ratio(_blend(c, pole, mid), g) >= target:
            hi = mid
        else:
            lo = mid
    out = _blend(c, pole, hi)
    while contrast_ratio(out, g) < target and hi < 1.0:  # 8-bit rounding can land a hair under
        hi = min(1.0, hi + 0.01)
        out = _blend(c, pole, hi)
    return out


def _text_floor(size_pt, bold=False):
    """The WCAG 1.4.3 contrast floor for text of this size: 3.0 for large text (>=18pt, or >=14pt
    bold), 4.5 for everything else. The same rule lint_deck's TEXT CONTRAST holds at hand-off."""
    return 3.0 if (size_pt >= 18 or (size_pt >= 14 and bold)) else 4.5


def _numlabel(v):
    """A HUMAN number label for on-chart values — never scientific notation. ``f"{v:g}"`` renders
    any magnitude >= 1e6 as '4.58e+06', which is unreadable on a slide; this gives '4.58M' instead
    (k/M/B/T for big magnitudes, thousands separators for 1e4–1e6, plain ``:g`` for small numbers so
    existing labels < 1e4 are byte-identical). Non-numeric values pass through as ``str()``."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return str(v)
    if isinstance(v, bool):
        return str(v)
    a = abs(x)
    for div, suf in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if a >= div:
            return f"{x / div:.2f}".rstrip("0").rstrip(".") + suf
    if a >= 1e4:                                          # 12,000 / 540,000 — exact, with separators
        return f"{x:,.0f}" if x == int(x) else f"{x:,.2f}".rstrip("0").rstrip(".")
    return f"{x:g}"                                       # small numbers unchanged (byte-identical)


def _rgb_dist(a, b):
    """Euclidean RGB distance — a quick proxy for 'are these two fills visually distinct?'.
    (Use this, NOT contrast_ratio, for category colours: two different hues can share a
    luminance — cyan vs amber — so contrast_ratio reads ~1 while they're clearly distinct.)"""
    if isinstance(a, str): a = RGBColor.from_string(a)
    if isinstance(b, str): b = RGBColor.from_string(b)
    return sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5


def palette(n, accents=None):
    """Return ``n`` DISTINCT categorical fills for a sequence of blocks/chips/cards.

    A sequence of blocks must read as a *thought-through* set of colours, not an accident:
    each block a deliberate, well-separated hue, **adjacent blocks visibly different**, and
    **no neutral gray dropped in as a category** (gray reads as disabled/secondary, not a
    category — reserve it for genuinely de-emphasised items). Pass the deck's own palette
    (e.g. your style's ``ACCENTS``); defaults to deckkit's ``ACCENTS``. Cycles with a warning
    if ``n`` exceeds the available hues (extend ``ACCENTS`` rather than repeat a category
    colour), and warns if any two ADJACENT fills are perceptually too close — so a same-colour
    or near-duplicate pair surfaces at build time instead of in the render.

        fills = dk.palette(4, ACCENTS)          # 4 distinct, well-separated hues
        for (x,y,w,h), label, fill in zip(cells, labels, fills):
            dk.chip(s, x, y, w, h, *label, fill)
    """
    pool = list(ACCENTS if accents is None else accents)
    if not pool:
        raise ValueError("palette needs a non-empty accents list")
    if n > len(pool):
        import warnings
        warnings.warn(f"palette({n}) exceeds {len(pool)} distinct hues — colours will repeat; "
                      f"add more entries to ACCENTS rather than reuse a category colour")
    fills = [pool[i % len(pool)] for i in range(n)]
    import warnings
    for a, b in zip(fills, fills[1:]):
        if _rgb_dist(a, b) < 60:                 # ~perceptually similar / identical
            warnings.warn("palette: two adjacent category fills are nearly identical — "
                          "reorder or extend ACCENTS so neighbouring blocks contrast")
    for c in fills:
        cc = c if not isinstance(c, str) else RGBColor.from_string(c)
        if max(cc[0], cc[1], cc[2]) - min(cc[0], cc[1], cc[2]) < 30:   # near-neutral / gray
            warnings.warn("palette: a near-gray fill is used as a category colour — gray reads "
                          "as disabled/secondary, not a category; use a saturated hue (reserve "
                          "gray for genuinely de-emphasised items)")
    return fills


_SERIES_TURNS = (1 / 2, 1 / 3, 2 / 3, 1 / 6, 5 / 6, 1 / 12, 7 / 12, 5 / 12, 11 / 12, 1 / 4, 3 / 4)


def theme_series(n):
    """``n`` series colours (hex 'RRGGBB') for a chart or a categorical set inside the active visual language.

    The language's own series come first. When it designs fewer than ``n`` (ink, drafting, starlit … carry ONE), the
    rest are its own hues turned round the colour wheel — each at least 3:1 on the ground, none grey, every pair
    apart by palette()'s own bar (_rgb_dist >= 60, relaxed only when the wheel runs out). Cycling the language's
    colours instead drew every series of a chart on a one-colour language in the same hue. No language active: the
    deck's ACCENTS, cycled, as before."""
    if not THEME or not THEME.get("series"):
        pool = [str(_as_rgbc(c)) for c in ACCENTS]
        return [pool[i % len(pool)] for i in range(n)]
    import colorsys
    ground = THEME.get("ground")
    base = [str(_as_rgbc(c)) for c in THEME["series"]]
    out = base[:n]
    if len(out) >= n:
        return out
    cands = []
    for b in base:
        r, g, bl = _as_rgb(b)
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, bl / 255)
        s = max(s, 0.45)                                   # a near-grey series still turns into real hues
        for turn in _SERIES_TURNS:
            rr, gg, bb = colorsys.hls_to_rgb((h + turn) % 1.0, l, s)
            c = "%02X%02X%02X" % (round(rr * 255), round(gg * 255), round(bb * 255))
            if ground and contrast_ratio(c, ground) < 3.0:
                c = str(_ink_reaching(c, ground, 3.0))
            cands.append(c)
    for floor in (60, 40, 25):
        for c in cands:
            if len(out) >= n:
                break
            rgb = _as_rgb(c)
            if max(rgb) - min(rgb) >= 30 and all(_rgb_dist(c, o) >= floor for o in out):
                out.append(c)
        if len(out) >= n:
            break
    while len(out) < n:                                    # more categories than the wheel keeps apart
        out.append(out[len(out) % len(base)])
    return out


def palette_from_image(path, n=5, *, keep_neutrals=False):
    """Extract ``n`` representative ACCENT colours from a generated template image, as
    ``RGBColor``, most-frequent first.

    This is the bridge that makes NATIVE content "fit a generated template": derive the
    template's palette from its hero/divider image, set your ``style.py`` colours to it, and
    every native card / chip / heading / motif comes out in the same hues — so the inserted
    blocks read as part of the generated look rather than pasted on top. By default it skips
    near-white and near-black (the background/ink, not accents) and the deck's *base* colour;
    pass ``keep_neutrals=True`` to keep them. Deduplicates perceptually-close hues.

        BASE = palette_from_image("assets/template_bg.png", 6)   # the template's own colours
        ACCENTS = BASE                                           # native content now matches
    """
    from PIL import Image
    from collections import Counter
    im = Image.open(path).convert("RGB")
    im.thumbnail((220, 220))
    q = im.quantize(colors=64, method=Image.FASTOCTREE).convert("RGB")
    out = []
    for (r, g, b), _ in Counter(pixels(q)).most_common():
        mx, mn = max(r, g, b), min(r, g, b)
        if not keep_neutrals:
            if mx > 236 and mn > 226:        # near-white background
                continue
            if mx < 30:                      # near-black ink
                continue
            if mx - mn < 22:                 # washed/near-gray, not an accent
                continue
        c = RGBColor(r, g, b)
        if all(_rgb_dist(c, o) > 48 for o in out):   # keep hues visibly distinct
            out.append(c)
        if len(out) >= n:
            break
    return out

FONT    = "Calibri"       # display font — cross-platform default (ships with MS Office,
                          # renders the same on Windows PowerPoint and macOS/Keynote).
MONO    = "Consolas"      # code / filenames — Calibri's cross-platform monospace pair.
EQFONT  = "Arial"         # equations — universal glyph + Greek coverage
EAFONT  = None            # East-Asian font for CJK text (e.g. "Hiragino Sans GB" — render-loop-safe on macOS;
                          # PingFang SC / Heiti SC also measure and render correctly where installed:
                          # _font_file reads font name tables and macOS's asset store
                          # / "Microsoft YaHei" / "Noto Sans CJK SC"). When set, every run
                          # ALSO carries an <a:ea> typeface so PowerPoint/Keynote render
                          # Chinese/Japanese/Korean glyphs with THIS font (not an
                          # uncontrolled default) while Latin/numbers stay on FONT. Leave
                          # None for Latin decks. See references/multilingual.md.
LANG    = None            # the deck's language tag ("fr-FR", "ja-JP", "pt-BR" …), written on every run at save so
                          # PowerPoint spell-checks in it. None: read from the slides' own text (Chinese, Japanese,
                          # Korean, French, Spanish, Portuguese; anything else stays en-US — set LANG for it).
CSFONT  = None            # complex-script font for Arabic / Hebrew / Hindi (Devanagari) / Thai text (e.g. "Geeza Pro"):
                          # every run then carries an <a:cs> typeface, so PowerPoint and LibreOffice draw those scripts
                          # in THIS face instead of a per-machine fallback. A face that cannot draw the run's script
                          # yields to that script's face (CS_FACES). See references/multilingual.md.
DISPLAY = None            # optional DISPLAY/title font (Latin) — when set, title_bar uses it for
                          # the title so headings get their own face vs the FONT body. Falls back

# Default face for helpers whose payload is ENTIRELY digits (big_numeral, stat_row figures).
# It must be a LINING-figure face: those components render nothing but a number, so an old-style
# default guarantees the wobble every time. (v3.6.0 made this a build gate; v3.7.0 moved the
# enforcement HERE — prevention in the component — and left the lint as a WARN.)
# Georgia's italic display look is still available to any caller that passes serif="Georgia".
# Faces BELIEVED to ship old-style (text) figures. This is only a FALLBACK: whenever the font file
# can be found we MEASURE it instead, because a hand-maintained list is wrong sooner or later — this
# one shipped claiming Palatino has text figures when the installed Palatino measures as lining
# (digit top-spread 2/100pt), which would have force-substituted a deliberately chosen face and
# hard-failed a hero numeral for a defect that does not exist.
_OLDSTYLE_FIGURE_FACES = {
    # Kept: measured old-style here (Georgia, Hoefler Text) or old-style by design (Constantia,
    # Candara, Calluna). Deliberately NOT listed: Palatino / Palatino Linotype / Baskerville /
    # Book Antiqua — Palatino and Baskerville measure as LINING on this platform and Book Antiqua
    # is metric-compatible with Palatino, so listing them blocks a face that has no defect.
    "Georgia", "Constantia", "Hoefler Text", "Calluna", "Candara",
}
_FIGURE_STYLE_CACHE = {}


def _numeral_font_file(face):
    """Best-effort path to an installed font file for `face` (macOS/Linux/Windows dirs)."""
    import glob
    import os
    roots = ("/System/Library/Fonts", "/System/Library/Fonts/Supplemental", "/Library/Fonts",
             os.path.expanduser("~/Library/Fonts"), "/usr/share/fonts", "/usr/local/share/fonts",
             os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"))
    stem = face.replace(" ", "")
    for root in roots:
        for ext in ("ttf", "ttc", "otf", "TTF", "TTC", "OTF"):
            for cand in (face, stem):
                hits = glob.glob(os.path.join(root, "{}.{}".format(cand, ext)))
                if hits:
                    return hits[0]
    return None


def has_oldstyle_figures(face):
    """True when `face`'s digits sit at MIXED heights (old-style / text figures).

    Measured from the installed font when it can be located — digits in a lining face share one
    baseline and one height, so the bounding-box spread across 0-9 is ~0. Falls back to the curated
    list only for fonts this machine does not have.
    """
    if not face:
        return False
    if face in _FIGURE_STYLE_CACHE:
        return _FIGURE_STYLE_CACHE[face]
    verdict = None
    path = _numeral_font_file(face)
    if path:
        try:
            from PIL import ImageFont
            f = ImageFont.truetype(path, 100, layout_engine=ImageFont.Layout.BASIC)
            boxes = [f.getbbox(d) for d in "0123456789"]
            spread = max(max(b[1] for b in boxes) - min(b[1] for b in boxes),
                         max(b[3] for b in boxes) - min(b[3] for b in boxes))
            verdict = spread > 8          # ~8% of the em: real text figures spread 18-23
        except Exception:
            verdict = None
    if verdict is None:
        verdict = face in _OLDSTYLE_FIGURE_FACES
    _FIGURE_STYLE_CACHE[face] = verdict
    return verdict
# Fallback for a digits-only run when the deck's own display face has old-style figures. A SERIF
# with lining figures, so an editorial deck keeps its register — swapping to a grotesque would
# silently restyle four shipped presets that deliberately choose a serif display face.
NUMERAL_SERIF = "Times New Roman"


def numeral_run_face(value, preferred=None, fallback=None):
    """`numeral_face` for a run, but only when the run really is a number.

    A component's value slot takes numbers AND words — a scorecard reads "596,513" or "Excellent".
    Resolving a lining face for the word case put two typefaces inside one card, with the value in
    Times New Roman and its label in the deck's own font.
    """
    if _digit_share(str(value)) < _OLDSTYLE_NUMERAL_SHARE:
        return preferred or fallback
    return numeral_face(preferred, fallback)


def numeral_face(preferred=None, fallback=None):
    """Face for a run that is ENTIRELY digits (big_numeral, stat_row figures).

    Honours the deck's own display face when it has lining figures, so the design is not
    overridden; substitutes a lining face of the SAME register when the configured face would
    make the digits wobble. The substitution applies to an explicitly-passed face too — there is
    deliberately no opt-in, because lint_layout would reject the result anyway, and a helper that
    renders nothing but digits has no legitimate use for old-style figures.
    """
    cand = preferred or fallback or DISPLAY or FONT
    if cand and not has_oldstyle_figures(cand):
        return cand
    return NUMERAL_SERIF

# Shape-name marker for decorative background numerals (ghost_numeral / big_numeral mode='ghost').
WATERMARK_TAG = "deckkit-watermark"
# Prefix for a DELIBERATE overlap. The reason travels in the shape name, so the declaration is
# evidence carried by the artifact rather than a claim in a plan file nobody re-reads.
OVERLAP_TAG = "deckkit-overlap:"
DECOR_TAG = "deckkit-decor"      # `decorative()`: pure ornament, exempt from NON-TEXT CONTRAST
LOWRES_TAG = "deckkit-lowres"    # `low_res_intent()`: the pixels are the point, exempt from LOW_RES_IMAGE
INITIAL_TAG = "deckkit-initial"  # a raised initial (vl_native2.raise_initial): lint measures its first line apart
# Prefix for a LENGTH-ENCODED datum: `deckkit-datum:<group>:<value>`. Same idiom as the tags
# above — the fact travels in the shape name, so it survives the save and a checker can read the
# author's INTENT (the number) next to the geometry that claims to show it.
DATUM_TAG = "deckkit-datum:"
                          # to FONT. Pairing roles (display / body / mono) beats one font for the
                          # whole deck — see references/font-guidance.md ("Type pairing").
EADISPLAY = None          # optional CJK DISPLAY/title font (e.g. "Hiragino Sans GB" titles over a
                          # "Hiragino Sans GB"/"Noto Sans CJK SC" EAFONT body). Falls back to EAFONT.
# To re-theme a whole deck (e.g. to match a style example): call `deckkit.set_palette(...)`
# ONCE right after import, before building. FONT/DISPLAY/EAFONT/EADISPLAY/MONO and the ACCENTS
# cycle resolve at call time, so reassigning those globals directly also works — but the SCALAR
# colour defaults baked into component signatures (accent=MAGENTA, ink=DEEP, marker=BLUE, …) are
# bound at import and do NOT follow a bare `deckkit.MAGENTA = ...`; set_palette() rewrites those
# defaults for you, so a single call re-themes the whole component set. See set_palette below.


# ── STRUCTURAL tokens — the register's geometry, as opposed to its colour ─────────────────────
# Every one is resolved at CALL time and defaults to a no-op, so a deck that never calls
# set_geometry() renders byte-identically to before these existed.
#
# Why they are globals rather than per-call parameters: `presets.py`'s `surface` and `guard`
# strings are already a fairly complete geometry spec — "NO rounded corners, NO soft shadows"
# (brutalist), "hairline rules" (swiss/ink_wash/luxury), "THICK black rules/borders" (brutalist),
# "line-work stays THIN" (blueprint) — and NONE of it was reachable through the component library.
# A preset was 5 colours, 5 font names and 3 English sentences; the sentences were the part that
# made a brutalist deck look brutalist, and they were the part nothing implemented. That is the
# mechanism behind the house style: every register resolved to the same rounded card.
RADIUS_SCALE = 1.0        # 0 = every corner square (brutalist · swiss · ink_wash · blueprint);
                          # 1 = today; >1 = softer (memphis · midcentury "rounded organic shapes")
RULE_W_SCALE = 1.0        # multiplies rule / divider / border weights. brutalist "THICK black
                          # rules"; blueprint + swiss + editorial + luxury "hairline"
GROUND = None             # the deck's background colour; add_slide() paints it. None = paint
                          # nothing (unchanged behaviour). Set via set_ground()/presets.apply().

# The active visual language's colour ROLES, read at call time by every component (spec §5.1). Empty for an ordinary
# deck: _th() then returns the call site's old literal, so an ordinary deck draws byte-for-byte what it drew before.
THEME = {}
_THEME_KEYS = {"ground", "ink", "mute", "card", "card_ink", "rule", "axis", "track", "on_accent", "highlight",
               "series", "dark", "skin", "floor"}


def set_theme(theme):
    """Replace the active theme (None or {} clears it). Only the known role keys are accepted."""
    global THEME
    theme = dict(theme or {})
    unknown = set(theme) - _THEME_KEYS
    if unknown:
        raise ValueError("set_theme(): unknown role(s) {} — known: {}".format(sorted(unknown), sorted(_THEME_KEYS)))
    sk = theme.get("skin")
    if sk is not None:
        import vl_contract as _ct
        bad_v = {r: v for r, v in sk.items() if r not in _ct.SKIN_VOCAB or v not in _ct.SKIN_VOCAB[r]}
        if bad_v:
            raise ValueError("set_theme(): skin value(s) outside the vocabulary: {}".format(bad_v))
    THEME = theme          # designed_charts reads it when a chart is drawn (designed_charts.theme_defaults)


def _on_surface(color, fill, target=4.5):
    """Text colour on a surface a component drew. An ordinary deck: unchanged. With a visual language: kept when it
    reads on that surface, else moved the least distance that does (hue kept) — a dark card never carries dark text,
    a green delta stays green (the 2026-10-15 language matrix: card inks on cards were the readable-text failures)."""
    if not THEME:
        return color
    c = _as_rgbc(color)
    return c if contrast_ratio(c, fill) >= target else _ink_reaching(c, fill, target)


def _th(role, legacy):
    """The theme's colour for `role` when a visual language set one, else this call site's `legacy` colour."""
    v = THEME.get(role)
    return _as_rgbc(v if v else legacy)


SKIN_TAG = "deckkit-skin:"   # names the shapes a skin value drew: `deckkit-skin:<role>:<value>` (tests and lint read it)


def _skin(role):
    """The active language's skin value for `role` ('card' | 'rule' | 'marker' | 'number'); the default without one."""
    import vl_contract as _ct
    return (THEME.get("skin") or {}).get(role) or _ct.SKIN_DEFAULT[role]


def _tag_new(slide, n0, role, value):
    """Name every shape added since `n0` by the skin. A primitive's own deckkit-* name (an overlap declaration, a
    decoration tag) keeps its prefix — the lint reads the tag before the first colon — and gains the skin record at
    the end."""
    tag = "{}{}:{}".format(SKIN_TAG, role, value)
    for sh in list(slide.shapes)[n0:]:
        nm = str(sh.name)
        sh.name = (nm + " " + tag) if nm.startswith("deckkit-") else tag


def _fl(pt):
    """A component's type size, never below the active language's floor (spec §5.2). An ordinary deck: unchanged."""
    f = THEME.get("floor")
    return max(pt, f) if f else pt


def _skin_card(slide, x, y, w, h, *, fill, legacy, emphasis=False):
    """A component's container in the language's CARD skin. `legacy()` draws the call site's own box: an ordinary
    deck and a 'filled' language get exactly that. Returns the colour text inside sits on, so the caller picks its
    ink against what the skin really left there (an outlined card leaves the ground, not the fill). `emphasis` marks a
    container whose fill IS the message (an org chart's root, a funnel band): line-only skins draw it in that colour."""
    import native_art as na
    v = _skin("card")
    ground = _th("ground", WHITE)
    fill_c = _as_rgbc(fill) if fill is not None else None
    if v == "filled":
        legacy()
        return fill_c if fill_c is not None else ground
    n0 = len(slide.shapes)
    card = _th("card", WHITE)
    rule = _th("rule", RGBColor(0xD9, 0xDD, 0xE4))
    accent = fill_c if (emphasis and fill_c is not None) else None
    # a data-coloured container (a funnel band, an org root) keeps a light tint of its colour under the line work: its
    # AREA is the data, and line-only it shrank to two hairlines (measured on ink's funnel, 2026-10-15); at an 82%
    # wash a thin band all but vanished on the approval sheet, so 62%
    wash = _blend(accent, ground, 0.62) if accent is not None else None
    if v == "outlined":
        box(slide, x, y, w, h, fill=wash, line=accent or _on_surface(rule, ground, 3.0),
            line_w=(1.8 if accent else 1.2) * RULE_W_SCALE, round=True, r=0.06)
        surf = wash if wash is not None else ground
    elif v == "hairline":
        if wash is not None:
            box(slide, x, y, w, h, fill=wash)
        c = accent or _on_surface(rule, ground, 3.0)
        connector(slide, (x, y), (x + w, y), color=c, width=(1.6 if accent else 0.75), arrow=False)
        connector(slide, (x, y + h), (x + w, y + h), color=c, width=0.75, arrow=False)
        surf = wash if wash is not None else ground
    elif v == "window":
        f = accent or card
        if accent is not None:                  # a data-coloured container (a funnel band, an org root): the panel and
            box(slide, x, y, w, h, fill=f, line=_on_surface(rule, ground, 1.5), line_w=0.75,   # its keyline, no
                round=True, r=0.12)                                                                # UI drop edge
        else:
            na.ui_window(slide, x, y, w, h, fill=str(f), line=str(_on_surface(rule, ground, 1.5)),
                         drop=str(_blend(ground, _th("ink", DEEP), 0.10)), r=0.12)
            # the drop edge falls under whatever sits below the card
            overlap_intent(list(slide.shapes)[n0], "a window's drop edge falls under whatever sits below it")
        surf = f
    elif v == "sign":
        f = accent or card
        na.sign_panel(slide, x, y, w, h, fill=str(f), keyline=str(_on_surface(rule, f, 3.0)), r=0.10)
        surf = f
    elif v == "chalk":
        na.chalk_box(slide, x, y, w, h, str(accent or _th("ink", WHITE)), seed=int(x * 7 + y * 13) % 97)
        surf = ground
    else:                                                   # paper
        f = accent or card
        na.paper_card(slide, x, y, w, h, fill=str(f), r=0.10)
        surf = f
    _tag_new(slide, n0, "card", v)
    return surf


def skin_card(slide, x, y, w, h, *, fill=None, emphasis=False):
    """A card in the active visual language's skin (paper, chalk, sign, window, hairline …) — for the cells
    `bento()` returns and any container you draw yourself. An ordinary deck draws `box(..., fill=fill)`. Returns the
    colour the card leaves under its text: pick ink with `dk.on(surface)`."""
    return _skin_card(slide, x, y, w, h, fill=fill, emphasis=emphasis,
                      legacy=lambda: box(slide, x, y, w, h, fill=fill))


def _skin_rule(slide, p0, p1, *, color, width, legacy, arrow=False):
    """A component's rule / connector / divider in the language's RULE skin. `legacy()` draws the call site's own
    line (a thin box, a connector, an hrule): an ordinary deck and a 'solid' language get exactly that. `arrow` keeps
    a directional line directional (step_list's connectors are the process order)."""
    import native_art as na
    v = _skin("rule")
    if v == "solid":
        legacy()
        return
    n0 = len(slide.shapes)
    if v == "hairline":
        connector(slide, p0, p1, color=color, width=max(0.5, width * 0.5), arrow=arrow)
    elif v == "dashed":
        connector(slide, p0, p1, color=color, width=max(0.75, width), arrow=arrow, style="dashed")
    elif arrow:                                             # chalk, with its head
        na.chalk_arrow(slide, p0[0], p0[1], p1[0], p1[1], str(_as_rgbc(color)), seed=int(p0[0] * 11 + p0[1] * 5) % 97)
    else:                                                   # chalk
        na.chalk_path(slide, [p0, p1], str(_as_rgbc(color)), w=max(1.4, width * 1.4),
                      seed=int(p0[0] * 11 + p0[1] * 5) % 97)
    _tag_new(slide, n0, "rule", v)


def _skin_marker(slide, cx, cy, d, label, *, fill, ink, size, face=None, legacy, active=True):
    """A component's marker (a step's numbered disc, an event dot) in the language's MARKER skin. `legacy()` draws
    the call site's own disc. `label` None = a bare marker. `active` = the emphasised step / event: every value draws
    it in a different FORM from the rest, not only another hue (the legacy disc is solid for it, a ring for the rest).
    The label's ink is chosen against what it sits on."""
    import native_art as na
    v = _skin("marker")
    if v == "disc-number":
        legacy()
        return
    n0 = len(slide.shapes)
    ground = _th("ground", WHITE)
    f = _as_rgbc(fill)
    ring_c = _on_surface(f, ground, 3.0)
    def _label(x, y, w, h, color, sz=size):
        text(slide, x, y, w, h, [[(str(label), sz, color, True, False, face)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    if v == "dot":
        if label is None:                                   # active: a full dot; the rest: a small one
            r = d * (0.42 if active else 0.24)
            box(slide, cx - r, cy - r, 2 * r, 2 * r, fill=f, round=True, r=r)
        else:                                               # the numeral itself, larger; the active one underlined
            _label(cx - d, cy - d / 2, d * 2, d, _on_surface(f, ground), sz=size * 1.3)
            if active:
                box(slide, cx - d * 0.35, cy + d * 0.52, d * 0.7, 0.035, fill=ring_c)
    elif v in ("circled", "roundel") and not active:        # the rest: a ring, the numeral in its colour
        box(slide, cx - d / 2, cy - d / 2, d, d, fill=None, line=ring_c, line_w=1.4, round=True, r=d / 2)
        if label is not None:
            _label(cx - d / 2, cy - d / 2, d, d, _on_surface(f, ground))
    elif v == "roundel":
        na.roundel(slide, cx, cy, d, str(label) if label is not None else "", fill=str(f),
                   ink=str(_legible_ink(f)), size=size, face=face or FONT)
    elif v == "circled":                                    # active: the filled disc
        box(slide, cx - d / 2, cy - d / 2, d, d, fill=f, round=True, r=d / 2)
        if label is not None:
            _label(cx - d / 2, cy - d / 2, d, d, _legible_ink(f))
    else:                                                   # badge: filled when active, outlined otherwise
        bw = d if label is None else max(d, _natural_width_in([(str(label), True)], size, face) + 0.18)
        box(slide, cx - bw / 2, cy - d * 0.4, bw, d * 0.8, fill=f if active else None,
            line=None if active else ring_c, line_w=1.4, round=True, r=0.06)
        if label is not None:
            _label(cx - bw / 2, cy - d * 0.4, bw, d * 0.8, _legible_ink(f) if active else _on_surface(f, ground))
    _tag_new(slide, n0, "marker", v)


def _skin_number_face(value, face):
    """The face for a numeral in the language's NUMBER skin: 'body' keeps the caller's `face`; 'display' / 'mono' take
    the deck's display / mono face, always with lining figures. A run that is not digits (一二三, 'Q3 plan') keeps
    `face` — a Latin numeral face has no CJK glyphs."""
    v = _skin("number")
    if v == "body":
        return face
    pref = DISPLAY if v == "display" else MONO
    if _digit_share(str(value)) < _OLDSTYLE_NUMERAL_SHARE:
        return face
    return numeral_face(pref, fallback=face)


def set_geometry(*, radius=None, rule_w=None):
    """Set the deck's STRUCTURAL tokens once, after import and before building.

    The twin of :func:`set_palette`, for the half of a register that is not colour. Call it with a
    preset's own structural intent:

        set_geometry(radius=0, rule_w=2.2)      # brutalist: hard edges, thick rules
        set_geometry(radius=0, rule_w=0.6)      # swiss / ink_wash: hard edges, hairlines
        set_geometry(radius=1.6)                # midcentury: rounded organic shapes

    Deliberately NOT implemented the way set_palette is. set_palette rewrites frozen signature
    defaults keyed on the identity of the old constant, which works for RGBColor objects and would
    be catastrophic for floats and bools — `id(0.1)` and `id(True)` are shared across the whole
    interpreter, so remapping by identity would rewrite unrelated parameters. These resolve at call
    time instead, the pattern `columns()` already uses for GUTTER.
    """
    global RADIUS_SCALE, RULE_W_SCALE
    if radius is not None:
        if not (0 <= float(radius) <= 4):
            raise ValueError("set_geometry(radius=%r): expected 0..4 (0 = square, 1 = default). "
                             "It is a SCALE on each component's own radius, not an inch value."
                             % (radius,))
        RADIUS_SCALE = float(radius)
    if rule_w is not None:
        if not (0.2 <= float(rule_w) <= 6):
            raise ValueError("set_geometry(rule_w=%r): expected 0.2..6 (1 = default). A weight of "
                             "0 would delete every rule rather than thin it." % (rule_w,))
        RULE_W_SCALE = float(rule_w)
    return {"radius": RADIUS_SCALE, "rule_w": RULE_W_SCALE}

def set_palette(*, deep=None, blue=None, teal=None, magenta=None, slate=None, mute=None,
                tint=None,
                mono=None, font=None, display=None, eadisplay=None, eafont=None, accents=None):
    """Re-theme the whole deck in ONE call, right after import and before building. Reassigns the
    palette/font globals AND rewrites every component's colour keyword-default that still points at
    an OLD constant — so ``accent=``/``ink=``/``marker=`` defaults pick up the new hue instead of
    silently keeping the built-in navy/blue/magenta. Each component keeps its OWN default ROLE
    (e.g. scorecard's blue accent vs title_bar's rule) — only the *value* behind that role is
    remapped. Colours accept an ``RGBColor`` or an ``'RRGGBB'`` hex string; fonts are names.

        deckkit.set_palette(deep='0B1F3A', blue='2563EB', magenta='F97316', mono='Menlo')

    Idempotent-safe; call once. Font-only re-theming can still use bare global reassignment."""
    global DEEP, BLUE, TEAL, MAGENTA, SLATE, MUTE, TINT, ACCENTS, MONO, FONT, DISPLAY, EADISPLAY, EAFONT
    remap = {}   # id(old_constant) -> new value, for rewriting frozen signature defaults

    def _c(old, new):
        if new is None:
            return old
        c = _as_rgbc(new)
        nv = RGBColor(c[0], c[1], c[2])     # a FRESH object per role: a preset that passed one accent to three
        remap[id(old)] = nv                 # roles made them one object, and the next remap collapsed them
        return nv
    DEEP = _c(DEEP, deep); BLUE = _c(BLUE, blue); TEAL = _c(TEAL, teal)
    MAGENTA = _c(MAGENTA, magenta); SLATE = _c(SLATE, slate); MUTE = _c(MUTE, mute)
    # TINT is the PANEL fill — what `callout()` and `table()` fill with. It was the one
    # palette global `set_palette` could not reach, so every register drew deckkit's pale
    # blue: on the eight dark registers, a light-blue card on a near-black page.
    TINT = _c(TINT, tint)
    if mono is not None: MONO = mono
    if font is not None: FONT = font
    if display is not None: DISPLAY = display
    if eadisplay is not None: EADISPLAY = eadisplay
    if eafont is not None: EAFONT = eafont
    if accents is not None:
        ACCENTS = [_as_rgbc(c) for c in accents]
    elif remap:
        ACCENTS = [remap.get(id(c), c) for c in ACCENTS]   # keep the cycle in sync with the new hues
    if remap:
        import types as _types
        for _obj in list(globals().values()):
            if isinstance(_obj, _types.FunctionType):
                kw = _obj.__kwdefaults__
                if kw:
                    for k, v in list(kw.items()):
                        if id(v) in remap:
                            kw[k] = remap[id(v)]
                if _obj.__defaults__:
                    _obj.__defaults__ = tuple(remap.get(id(v), v) for v in _obj.__defaults__)


def _state_snapshot():
    """deckkit's module STATE: its upper-case globals AND the keyword/positional defaults `set_palette` rewrites
    in place. Restoring only the globals left 38 function defaults on the previous palette (smoke's examples ran
    in each other's look)."""
    import types as _types
    g = {k: v for k, v in globals().items() if k.isupper() and not k.startswith("_")}
    fn = {n: (dict(f.__kwdefaults__) if f.__kwdefaults__ else None, f.__defaults__)
          for n, f in globals().items() if isinstance(f, _types.FunctionType)}
    return g, fn


def _state_restore(snap):
    g, fn = snap
    globals().update(g)
    for n, (kw, d) in fn.items():
        f = globals().get(n)
        if f is not None and hasattr(f, "__defaults__"):
            f.__kwdefaults__ = dict(kw) if kw else kw
            f.__defaults__ = d


# ====================================================================== text
# CT_TextCharacterProperties orders its children, and <a:ea> sits after <a:latin> but BEFORE all of
# these. Appending to the end is only safe when none of them is present — on a deck we built that is
# always true, on a FOREIGN deck (an opened template, a redesign fix-pass) a hyperlinked run makes it
# false, and PowerPoint rejects an out-of-order rPr rather than ignoring it. retrofit_ea() runs on
# exactly those foreign decks, so the position is computed instead of assumed.
_EA_FOLLOWERS = ('a:cs', 'a:sym', 'a:hlinkClick', 'a:hlinkMouseOver', 'a:rtl', 'a:extLst')


def _ea_face(el):
    ea = el.find(qn('a:ea')) if el is not None else None
    return ea.get('typeface') if ea is not None else None


def _inherited_ea(r_el):
    """The East-Asian typeface this `<a:r>` will actually render with, or None.

    OOXML resolves a run's EA face by inheritance, and CJK_NO_EA used to test only the first step
    of that chain — `run.rPr/a:ea` — so a run that inherits a perfectly good face was reported as a
    CRITICAL. Measured: on a deck whose paragraphs carry the face in `a:pPr/a:defRPr` and whose
    shapes carry it in `a:lstStyle`, all such runs flagged, and `strict=True` would have refused to
    save a deck that renders correctly. That is not a stylistic quibble on the template branch — a
    supplied CJK template is exactly where the face lives one level up.

    It also matters for retrofit_ea(): stamping the deck's own EAFONT onto a run that inherits the
    TEMPLATE's CJK face would silently retypeset someone else's deck while clearing a lint line.
    Both callers ask this one question, so the fix and the finding cannot disagree.

    Deliberately LOCAL — run → paragraph `defRPr` → the shape's `lstStyle` for that paragraph's
    level. It does NOT cross into the layout, master or theme, which live in other parts: a
    theme-level `minorFont/ea` still reads as missing here. That is a known remaining
    over-report, and the honest one to leave: resolving placeholder inheritance means walking the
    layout/master chain per shape, and under-reporting a genuinely absent EA font costs a silently
    wrong render, while over-reporting costs one `retrofit_ea(prs)` call.
    """
    face = _ea_face(r_el.find(qn('a:rPr')))
    if face:
        return face
    para = r_el.getparent()                      # <a:p>
    if para is None:
        return None
    pPr = para.find(qn('a:pPr'))
    lvl = 0
    if pPr is not None:
        face = _ea_face(pPr.find(qn('a:defRPr')))
        if face:
            return face
        try:
            lvl = int(pPr.get('lvl') or 0)
        except (TypeError, ValueError):
            lvl = 0
    body = para.getparent()                      # <p:txBody> / <a:txBody>
    lst = body.find(qn('a:lstStyle')) if body is not None else None
    if lst is not None:
        lp = lst.find(qn('a:lvl%dpPr' % (lvl + 1)))
        face = _ea_face(lp.find(qn('a:defRPr')) if lp is not None else None)
        if face:
            return face
    return None


def _stamp_ea(r_el, typeface):
    """Give ONE `<a:r>` (or `<a:fld>`) a real `<a:ea typeface=…>`, in its schema position.

    Returns True if it set a face, False if the run already carried a real one — a deliberate
    per-run choice, a cover set in EADISPLAY, a quotation in a second family — which is never
    overwritten.

    🔴 The guard tests the resolved FACE, not the presence of the element, and that distinction is
    load-bearing: `<a:ea typeface=""/>` is how OOXML spells "no East-Asian font" (it is literally
    what the stock Office theme's fontScheme carries, and templates copy it down). A presence guard
    made the two halves of this feature disagree — `_inherited_ea` correctly read the empty string
    as NO face, so `CJK_NO_EA` fired and `retrofit_ea` decided the run needed fixing, then this
    function returned False and stamped nothing. `lint_layout(strict=True)` then raised AFTER the
    documented remedy had run, on the foreign deck the remedy exists for, with no second lever.

    XML-level rather than python-pptx-level because retrofit_ea() has to reach runs inside groups
    and table cells, where there is no `_Run` proxy to hand to the paragraph API.
    """
    rPr = r_el.find(qn('a:rPr'))
    if rPr is None:
        rPr = r_el.makeelement(qn('a:rPr'), {})
        r_el.insert(0, rPr)                  # <a:r> is (rPr?, t) — rPr is always first
    return _set_ea(rPr, typeface)


def _set_ea(rPr, typeface):
    """`_stamp_ea`'s body, on a CT_TextCharacterProperties directly.

    Separate because a chart's font lives in `c:txPr/…/a:defRPr` — the same element type, reached
    without any run — and one implementation of "where does <a:ea> go" is the whole point.
    """
    existing = rPr.find(qn('a:ea'))
    if existing is not None:
        if existing.get('typeface'):
            return False
        existing.set('typeface', typeface)   # an empty slot IS the fault; fill it in place
        return True
    ea = rPr.makeelement(qn('a:ea'), {'typeface': typeface})
    latin = rPr.find(qn('a:latin'))
    if latin is not None:
        latin.addnext(ea)
        return True
    for tag in _EA_FOLLOWERS:
        nxt = rPr.find(qn(tag))
        if nxt is not None:
            nxt.addprevious(ea)
            return True
    rPr.append(ea)
    return True


# East-Asian faces per SCRIPT and register, per platform — one table for deckkit, visual_languages and the lint
# advice. A Chinese face has no Hangul (Hiragino Sans GB: none in its cmap), so a Korean run under the deck's Han
# EAFONT fell back to whatever the renderer found. The "win" faces are Microsoft's documented defaults (unverified
# here: no Windows renderer on the build machine).
EA_FACES = {
    "han": {"serif": {"mac": "Songti SC", "win": "SimSun"}, "sans": {"mac": "Hiragino Sans GB", "win": "Microsoft YaHei"}},
    "kana": {"serif": {"mac": "Hiragino Mincho ProN", "win": "Yu Mincho"}, "sans": {"mac": "Hiragino Sans", "win": "Yu Gothic"}},
    "hangul": {"serif": {"mac": "AppleMyungjo", "win": "Batang"}, "sans": {"mac": "Apple SD Gothic Neo", "win": "Malgun Gothic"}},
}
EA_LINUX = {"han": "Noto Sans CJK SC", "kana": "Noto Sans CJK JP", "hangul": "Noto Sans CJK KR"}


def script_of(text):
    """'hangul' / 'kana' / 'han' for the CJK script a string carries (Hangul or kana win over Han), else None."""
    t = text or ""
    if any("가" <= ch <= "힯" or "ᄀ" <= ch <= "ᇿ" for ch in t):
        return "hangul"
    if any("぀" <= ch <= "ヿ" for ch in t):
        return "kana"
    if any("一" <= ch <= "鿿" for ch in t):
        return "han"
    return None


# Complex-script faces per script and platform. The "win" faces are Microsoft's documented defaults (unverified here).
CS_FACES = {"arab": {"mac": "Geeza Pro", "win": "Arial"}, "hebr": {"mac": "Arial Hebrew", "win": "Arial"},
            "deva": {"mac": "Kohinoor Devanagari", "win": "Nirmala UI"},
            "thai": {"mac": "Thonburi", "win": "Leelawadee UI"}}
CS_LINUX = {"arab": "Noto Sans Arabic", "hebr": "Noto Sans Hebrew", "deva": "Noto Sans Devanagari",
            "thai": "Noto Sans Thai"}
_CS_RANGES = (("arab", "\u0600", "\u06ff"), ("arab", "\u0750", "\u077f"), ("arab", "\ufb50", "\ufdff"),
              ("arab", "\ufe70", "\ufeff"), ("hebr", "\u0590", "\u05ff"), ("deva", "\u0900", "\u097f"),
              ("thai", "\u0e00", "\u0e7f"))
_CS_NAMES = {"arab": "Arabic", "hebr": "Hebrew", "deva": "Devanagari", "thai": "Thai"}


def cs_script_of(text):
    """'arab' / 'hebr' / 'deva' / 'thai' — the complex script most of `text`'s characters are in, else None."""
    n = {}
    for c in text or "":
        for scr, a, b in _CS_RANGES:
            if a <= c <= b:
                n[scr] = n.get(scr, 0) + 1
                break
    return max(n, key=n.get) if n else None


def _is_rtl(text):
    """True when a paragraph reads right to left: more Arabic/Hebrew letters than Latin ones."""
    rtl = sum(1 for c in text or "" if "\u0590" <= c <= "\u08ff" or "\ufb1d" <= c <= "\ufeff")
    lat = sum(1 for c in text or "" if c.isalpha() and c < "\u0250")
    return rtl >= 2 and rtl > lat


def _cs_face_for(scr, serif=False):
    plat = "mac" if _sys_rg.platform == "darwin" else ("win" if _sys_rg.platform.startswith("win") else "linux")
    return CS_LINUX[scr] if plat == "linux" else CS_FACES[scr][plat]


def _cs_for_text(face, text):
    """The complex-script face to set on a run: `face`, unless it is installed here and cannot draw the run's
    script — then that script's face for this platform."""
    scr = cs_script_of(text)
    if not face or scr is None:
        return face
    chars = "".join(c for c in text if cs_script_of(c) == scr)
    if _face_covers(face, chars) is not False:
        return face
    alt = _cs_face_for(scr)
    return alt if _face_covers(alt, chars) is not False else face


def _apply_cs(run, typeface):
    """Set the run's `<a:cs>` typeface, in its schema position (after latin/ea, before sym/hlink/rtl/extLst)."""
    rPr = run._r.get_or_add_rPr()
    cs = rPr.find(qn("a:cs"))
    if cs is None:
        cs = rPr.makeelement(qn("a:cs"), {})
        nxt = next((rPr.find(qn(t)) for t in ("a:sym", "a:hlinkClick", "a:hlinkMouseOver", "a:rtl", "a:extLst")
                    if rPr.find(qn(t)) is not None), None)
        if nxt is not None:
            nxt.addprevious(cs)
        else:
            rPr.append(cs)
    cs.set("typeface", typeface)


def _inherited_cs(r_el):
    """The complex-script typeface this `<a:r>` renders with: its own, its paragraph's, its shape's level style."""
    def face(rpr):
        cs = rpr.find(qn("a:cs")) if rpr is not None else None
        return (cs.get("typeface") or None) if cs is not None else None
    f = face(r_el.find(qn("a:rPr")))
    para = r_el.getparent()
    if f or para is None:
        return f
    pPr = para.find(qn("a:pPr"))
    f = face(pPr.find(qn("a:defRPr")) if pPr is not None else None)
    if f:
        return f
    lvl = int(pPr.get("lvl") or 0) if pPr is not None else 0
    body = para.getparent()
    lst = body.find(qn("a:lstStyle")) if body is not None else None
    lp = lst.find(qn("a:lvl%dpPr" % (lvl + 1))) if lst is not None else None
    return face(lp.find(qn("a:defRPr")) if lp is not None else None)


def _deck_rtl(prs):
    """Give every paragraph that reads right to left (Arabic, Hebrew) its direction at save: `rtl="1"`, and right
    alignment where it was left (the default). MEASURED 2026-12-04: an Arabic deck saved every paragraph left to
    right — left-aligned, its sentence-final full stop drawn at the START of the line. A left-to-right deck is not
    touched; the layout itself (marker side aside — bullet() mirrors its own) is not mirrored."""
    for sl in prs.slides:
        for para in sl.shapes._spTree.iter(qn("a:p")):
            if not _is_rtl("".join(t.text or "" for t in para.iter(qn("a:t")))):
                continue
            pPr = para.find(qn("a:pPr"))
            if pPr is None:
                pPr = para.makeelement(qn("a:pPr"), {})
                para.insert(0, pPr)
            pPr.set("rtl", "1")
            if pPr.get("algn") in (None, "l"):
                pPr.set("algn", "r")


_CMAP_CACHE = {}


def _face_covers(face, text):
    """True/False: the INSTALLED file of `face` has a glyph for every non-space character of `text`; None when
    the face is not installed here (nothing to read — never guess)."""
    if not face or _font_substituted(face):
        return None
    res = _font_face(face)
    if not res:
        return None
    key = tuple(res)
    if key not in _CMAP_CACHE:
        try:
            from fontTools.ttLib import TTFont
            _CMAP_CACHE[key] = set(TTFont(res[0], fontNumber=res[1] or 0, lazy=True).getBestCmap() or {})
        except Exception:
            _CMAP_CACHE[key] = None
    cmap = _CMAP_CACHE[key]
    if cmap is None:
        return None
    return all(ord(c) in cmap for c in text if not c.isspace())


def _serif_face(face):
    f = str(face or "").lower()
    return any(k in f for k in ("song", "ming", "mincho", "myungjo", "batang", "serif", "simsun", "kai", "fangsong"))


def _ea_for_text(face, text):
    """The EA face to set on a run of `text`: `face`, unless it is installed here and CANNOT draw the run's CJK
    (Hangul under a Chinese face) — then that script's face of the same register for this platform."""
    if not face or not _has_cjk(text or ""):
        return face
    cjk = "".join(c for c in text if _has_cjk(c))
    if _face_covers(face, cjk) is not False:
        return face
    scr = script_of(cjk)
    if scr is None:
        return face
    plat = "mac" if _sys_rg.platform == "darwin" else ("win" if _sys_rg.platform.startswith("win") else "linux")
    alt = EA_LINUX[scr] if plat == "linux" else EA_FACES[scr]["serif" if _serif_face(face) else "sans"][plat]
    return alt if _face_covers(alt, cjk) is not False else face


def _apply_ea(run, typeface):
    """Set the East-Asian (<a:ea>) typeface so PowerPoint/Keynote render CJK glyphs with
    the chosen font (Latin chars keep the <a:latin> font). python-pptx only writes
    <a:latin>, so we add <a:ea> directly, in the correct schema position (after latin)."""
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is not None:
        ea.set('typeface', typeface)         # set_font is the AUTHOR speaking — it does overwrite
    else:
        _stamp_ea(run._r, typeface)


def _cjk_runs_missing_ea(spTree):
    """Every `<a:r>`/`<a:fld>` under a shape tree whose CJK text resolves no EA face.

    `<a:fld>` is in because a field carries its own `rPr` and its own rendered text — a supplied
    template's Chinese date or footer field is CJK the author never typed, and it renders in the
    fallback like any other run. `_stamp_ea` works on it unchanged: its `rPr` is the same
    CT_TextCharacterProperties and is equally the first child.
    """
    for el in spTree.iter(qn('a:r'), qn('a:fld')):
        t = el.find(qn('a:t'))
        if t is None or not _has_cjk(t.text or ''):
            continue
        if _inherited_ea(el):
            continue                              # already renders with a controlled face
        yield el


def _chart_ea_parts(slide):
    """The `c:txPr/a:defRPr` of every chart on a slide — where chart text gets its font.

    A chart's categories and axis labels are `c:pt/c:v` strings in a SEPARATE part, with no runs of
    their own; they inherit from the chart-space text properties. So `.iter('a:r')` over the slide
    finds nothing and stamps nothing, and neither lint sees a graphicFrame's text either — a
    foreign deck's 一月/二月/三月 axis would keep an uncontrolled EA font with every gate reporting
    clean. deckkit's own `native_chart()` already stamps exactly this slot at build time; this is
    the same fix on the path retrofit_ea exists for.

    Two things this got wrong first time round, both on FOREIGN charts — the only ones it is for,
    since a deckkit-built chart already carries a chartSpace `c:txPr`:

    · The insert position. CT_ChartSpace is a SEQUENCE and `c:txPr` is 10th of 14, BEFORE
      `c:externalData`; appending put it last and the chart part stopped validating. That is the
      same failure `_EA_FOLLOWERS` exists to prevent for `a:rPr` one screen up — the guard was
      written for runs and then not applied here. `get_or_add_txPr()` is used instead of hand-rolled
      XML precisely so the successor list is python-pptx's and not mine.
    · The CJK guard. Every other branch of the retrofit only touches runs whose text is CJK; this
      one ran on any chart at all, so an all-Latin deck came back "stamped 1 run(s)" with its chart
      part rewritten for nothing. A chart's text is in `c:v` cells, so that is where to look.
    """
    for sh in slide.shapes:
        if not getattr(sh, "has_chart", False):
            continue
        try:
            cs = sh.chart._chartSpace
        except Exception:
            continue
        if not any(_has_cjk(v.text or '') for v in cs.iter(qn('c:v'))):
            continue                   # a Latin chart is not this function's business
        txPr = cs.find(qn('c:txPr'))
        if txPr is None:
            try:
                txPr = cs.get_or_add_txPr()      # python-pptx owns the CT_ChartSpace child order
            except Exception:
                continue                          # cannot place it safely -> leave the part alone
        para = txPr.find(qn('a:p'))
        if para is None:
            para = txPr.makeelement(qn('a:p'), {})
            txPr.append(para)
        pPr = para.find(qn('a:pPr'))
        if pPr is None:
            pPr = para.makeelement(qn('a:pPr'), {})
            para.insert(0, pPr)
        d = pPr.find(qn('a:defRPr'))
        if d is None:
            d = pPr.makeelement(qn('a:defRPr'), {})
            pPr.append(d)
        yield d


def _layout_cjk_without_ea(prs):
    """CJK runs sitting on LAYOUTS and MASTERS with no EA face — counted, never silently ignored.

    A non-placeholder CJK shape on a layout is composited onto every slide that uses it, and it is
    invisible to all three gates: `CJK_NO_EA` walks `slide.shapes`, lint_deck's render-time backstop
    walks the same, and this function's default is not to touch other parts. Saying "layouts are
    template chrome, leave them alone" made that sound harmless. It is not harmless — it is the one
    case where a supplied template really does contribute its own CJK text — so the omission is
    reported rather than assumed away, and `layouts=True` is the lever.
    """
    out = []
    for master in prs.slide_masters:
        for part in [master] + list(master.slide_layouts):
            out.extend(_cjk_runs_missing_ea(part.shapes._spTree))
    return out


def retrofit_ea(prs, face=None, *, layouts=False, verbose=True):
    """Give every CJK run in an ALREADY-BUILT deck the `<a:ea>` font slot it is missing.

    This is the remedy for `lint_layout`'s `CJK_NO_EA` CRITICAL, and it exists because the advice
    that CRITICAL used to give — "set deckkit.EAFONT before building" — is not something you can do
    at the moment you read it. `lint_layout` runs at the END of a build script, so by then the runs
    are already made. Two causes, and they want different follow-ups:

      · the runs went through `set_font()` but `EAFONT` was never set. Setting it at the top of the
        script makes the NEXT build clean; this call fixes the one in your hand.
      · the runs never went through `set_font()` at all — a REDESIGN / surgical fix-pass editing a
        deck this skill did not author, or raw `python-pptx` in the build script. `EAFONT` will not
        help next time either, because nothing reads it on that path; keep calling this.

    (`open_template()` is NOT a source: it drops every slide, and python-pptx clones layout
    placeholders empty, so no template-owned run ever lands on a slide. What a template really
    contributes is LAYOUT chrome — see `layouts=` below.)

        dk.retrofit_ea(prs, "Hiragino Sans GB")   # or set dk.EAFONT first and pass nothing
        dk.lint_layout(prs, strict=True)
        prs.save(out)

    `face` defaults to `EAFONT` (then `EADISPLAY`). If neither is set this RAISES rather than
    quietly doing nothing — a silent no-op here would leave the deck broken while making the lint
    line disappear, which is worse than the fault. `references/multilingual.md` has the per-OS
    pairing table (macOS "Hiragino Sans GB" · Windows "Microsoft YaHei" · Linux "Noto Sans CJK SC").

    Reaches every `<a:r>` and `<a:fld>` under each slide's shape tree — so GROUPS, TABLE CELLS and
    date/footer FIELDS are covered, none of which `CJK_NO_EA` can see (it walks `slide.shapes` and
    tests `has_text_frame`, and that is False for a group, a table and a graphic frame) — plus each
    CHART's `c:txPr/a:defRPr`, which lives in another part entirely and is where a chart's category
    and axis text gets its font. Fixing more than the gate reports is deliberate; those runs render
    with an uncontrolled fallback just the same.

    `layouts=True` extends the same pass to slide LAYOUTS and MASTERS. It is off by default because
    rewriting a supplied template's masters is a bigger act than clearing a lint line — but the
    default is LOUD, not silent: a deck with unfixed CJK on its layouts says so and names the count,
    because that text composites onto every slide using the layout and no gate anywhere sees it.

    Skips any run that already resolves an EA face — its own, or one inherited from the paragraph
    or the shape's list style (`_inherited_ea`, the same question the CRITICAL asks). On a supplied
    CJK template the face usually lives one level up, and overwriting it at run level would
    retypeset someone else's deck as a side effect of clearing a lint line. An `<a:ea typeface=""/>`
    is NOT such a face — that is OOXML's way of writing "none" — and is filled in.

    Returns the number of runs stamped.
    """
    face = face or EAFONT or EADISPLAY
    if not face:
        raise ValueError(
            "retrofit_ea() needs an East-Asian typeface and none is set. Pass one, or set "
            "deckkit.EAFONT first — e.g. 'Hiragino Sans GB' (macOS), 'Microsoft YaHei' (Windows), "
            "'Noto Sans CJK SC' (Linux); see references/multilingual.md. Defaulting to a face "
            "here would pick one that may not exist on the presenting machine, and returning 0 "
            "would silence CJK_NO_EA without fixing a single run.")
    n = 0
    for slide in prs.slides:
        for el in _cjk_runs_missing_ea(slide.shapes._spTree):
            _t = el.find(qn('a:t'))
            if _stamp_ea(el, _ea_for_text(face, _t.text if _t is not None else "")):
                n += 1
        for defrpr in _chart_ea_parts(slide):
            if _set_ea(defrpr, face):
                n += 1
    stranded = _layout_cjk_without_ea(prs)
    if layouts:
        for el in stranded:
            if _stamp_ea(el, face):
                n += 1
        stranded = []
    if verbose:
        print("[deckkit] retrofit_ea: stamped <a:ea typeface='{}'> on {} run(s)".format(face, n))
    if stranded:
        print("[deckkit] retrofit_ea: {} CJK run(s) on LAYOUTS/MASTERS still have no EA font "
              "(e.g. {!r}). That text composites onto every slide using the layout and NO gate "
              "sees it — CJK_NO_EA and lint_deck both walk slide shapes only. Pass layouts=True "
              "to fix them too, or set the face in the template."
              .format(len(stranded),
                      (stranded[0].find(qn('a:t')).text or '')[:12]))
    return n

def set_font(run, size, color, bold=False, italic=False, font=None, ea=None):
    run.font.name = font or FONT          # resolve FONT at call time so re-theming works
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    rgb = _as_rgb(color)                  # RGBColor, 'RRGGBB' or (r, g, b)
    if not isinstance(rgb, RGBColor):
        raise ValueError("text colour {!r}: pass an RGBColor, 'RRGGBB' hex or an (r, g, b) tuple of 0-255 "
                         "ints".format(color))
    run.font.color.rgb = rgb
    eaf = ea or EAFONT                     # also tag CJK font when set (mixed CN/EN stays correct)
    if eaf:
        _apply_ea(run, _ea_for_text(eaf, getattr(run, "text", "")))   # a face that cannot draw the script yields
    if CSFONT:
        _apply_cs(run, _cs_for_text(CSFONT, getattr(run, "text", "")))


CJK_LS = 1.12             # default line_spacing (OOXML spcPct — a multiple of SINGLE spacing,
                          # which renders at ≈1.2× font size) for CJK-bearing paragraphs when the
                          # caller doesn't force one. 1.12 × 1.2 ≈ **1.34× font size** — inside the
                          # professional CJK slide band (≈1.3–1.45× font size; mixed EN/Chinese ≈1.35×).
                          # ⚠ UNITS: python-pptx line_spacing floats are spcPct, NOT em-multiples —
                          # "1.35 line height" in design terms is line_spacing ≈ 1.12, not 1.35.
                          # Latin-only paragraphs keep 1.0 (single). Pass an explicit line_spacing
                          # to override either way (tuned layouts are untouched).

_CJK_ORD = ((0x1100, 0x11FF),   # Hangul Jamo (NFD-decomposed Korean)
            (0x2E80, 0x9FFF),   # radicals · kana · CJK punctuation · Han
            (0xAC00, 0xD7AF),   # Hangul syllables
            (0xF900, 0xFAFF),   # CJK compatibility ideographs
            (0xFF00, 0xFFEF),   # full-width forms + half-width katakana
            (0x20000, 0x3134F)) # supplementary ideographic planes (e.g. 𠮷)


def _has_cjk(s):
    """True if the string contains any CJK-context glyph (the leading/EA-font classifier)."""
    return any(a <= ord(ch) <= b for ch in s for a, b in _CJK_ORD)


CJK_SPACING = None        # 盘古之白 convention: None (default) | 'spaced' (insert ONE ASCII space at
                          # every CJK↔Latin boundary — 全年 ARR 增长 51%) | 'unspaced' (strip such
                          # boundary spaces). None on a CJK deck (EAFONT set) means 'unspaced' for
                          # every Chinese-led paragraph: the renderer already opens ~0.27 em at each
                          # CJK↔Latin boundary (measured 2026-12-08 in LibreOffice at 48pt: 36 px
                          # unspaced vs 68 px with a typed space — the typed space doubles it, past
                          # the 1/8–1/4 em W3C clreq discusses). Set 'spaced' only when the user asks
                          # for typed spaces. text() applies it per paragraph (runs AND the seams
                          # between adjacent runs — the accent-coloured number lockup is its own
                          # run) and table() per cell; MONO / EQ_MATHFONT runs and URL/path/code
                          # strings are exempt. See references/multilingual.md.

# ---- shared CJK↔Latin boundary classes — the ONE source of truth for the 盘古之白 convention.
# lint_deck.py imports BOTH constants for its _SPACED/_UNSPACED counters, so the normalizer and
# the render lint can never drift. NOTE: the CJK class deliberately starts at U+3040 — CJK
# punctuation (U+3000–303F) and full-width forms (U+FF00–FFEF) are EXCLUDED, so pangu() never
# inserts a space next to full-width punctuation (they take no flanking spaces).
PANGU_CJK_CLASS = "\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af\uf900-\ufaff"
PANGU_LATIN_CLASS = "A-Za-z0-9%"

_PANGU_INS_A = re.compile(f"([{PANGU_CJK_CLASS}])([{PANGU_LATIN_CLASS}])")
_PANGU_INS_B = re.compile(f"([{PANGU_LATIN_CLASS}])([{PANGU_CJK_CLASS}])")
_PANGU_DEL_A = re.compile(f"([{PANGU_CJK_CLASS}]) +([{PANGU_LATIN_CLASS}])")
_PANGU_DEL_B = re.compile(f"([{PANGU_LATIN_CLASS}]) +([{PANGU_CJK_CLASS}])")
# operator symmetry: only when whitespace ALREADY exists on both sides of = ≈ → + × ÷ ± and the
# two space characters differ (the classic full-width-one-side bug) — never insert new spaces.
_PANGU_OP = re.compile("([ 　])([=≈→+×÷±])([ 　])")
# never touch URLs / paths / code-looking strings (the exemption is per string, conservative)
_PANGU_EXEMPT = re.compile(r"://|www\.|`|[\w\)\]]\/[\w\(\[]|\\[A-Za-z]")
# a bare CJK↔Latin boundary (either direction) — used to judge the SEAM between adjacent runs
_PANGU_SEAM = re.compile(f"[{PANGU_CJK_CLASS}][{PANGU_LATIN_CLASS}]"
                         f"|[{PANGU_LATIN_CLASS}][{PANGU_CJK_CLASS}]")


def pangu(s, mode=None):
    """Normalize CJK↔Latin boundary spacing (盘古之白) in one string, per the deck convention.

    ``pangu(s, mode=None)`` — ``mode`` = ``'spaced'`` | ``'unspaced'`` | ``None`` (falls back to
    the module global ``CJK_SPACING``; both ``None`` → the string is returned untouched).
    'spaced' inserts ONE ASCII space at each bare CJK↔Latin boundary (Latin class
    ``[A-Za-z0-9%]`` — the same class the render lint counts); 'unspaced' strips such spaces.
    Either mode also SYMMETRIZES an operator's existing flanking spaces (``= ≈ → + × ÷ ±``):
    when a full-width space (U+3000) sits on one side and an ASCII space on the other, both
    become the convention's space ('spaced' → ASCII, 'unspaced' → full-width, which reads well
    between CJK terms) — spaces are never *inserted* around operators. Full-width punctuation
    never gains flanking spaces (excluded from the boundary class by construction), and
    URL/path/code-looking strings are returned untouched. Idempotent: pangu(pangu(s)) == pangu(s).
    """
    mode = mode or CJK_SPACING
    if not mode or not s or _PANGU_EXEMPT.search(s):
        return s
    if mode not in ("spaced", "unspaced"):
        raise ValueError("pangu(): mode must be 'spaced', 'unspaced', or None")
    op_sp = " " if mode == "spaced" else "　"
    s = _PANGU_OP.sub(lambda m: (m.group(0) if m.group(1) == m.group(3)
                                 else op_sp + m.group(2) + op_sp), s)
    if mode == "spaced":
        s = _PANGU_INS_A.sub(r"\1 \2", s)
        s = _PANGU_INS_B.sub(r"\1 \2", s)
    else:
        s = _PANGU_DEL_A.sub(r"\1\2", s)
        s = _PANGU_DEL_B.sub(r"\1\2", s)
    return s


# ---- half-width punctuation inside a Chinese clause → full-width (always on, not opt-in).
# Measured 2026-11-19 on two bench decks: "Hailo-10H, 40 TOPS (INT4), 自带 8 GB 内存" and
# "17.6% 降到 13.4%; 第六根柱" — a half-width , ; : ! ? touching a CJK character is the commonest
# machine tell in a Chinese deck, and the opt-in CJK_SPACING was never set by any run. Only the
# unambiguous case is changed: the mark FOLLOWS a CJK character or CJK punctuation (spaces between
# them are dropped). After a Latin letter or digit it is left half-width on purpose: a full-width
# mark there makes the renderer's CJK/Latin auto-spacer open a gap before it ("11.7% ；" — seen on
# the bench render), the defect preflight_check's Latin→full-width check fails a deck for. Reword
# so a Chinese word precedes the mark instead. Commas between Latin words, decimals, ratios (16:9),
# a sentence-final "." and URL/path/code strings are left as written. Chinese only: a string with
# kana or hangul is Japanese / Korean (Korean uses half-width marks; Japanese 、。), and text() /
# table() apply it only on a deck with an East-Asian face set (EAFONT) — an English deck that
# quotes one Chinese name ("Visited 北京, then Shanghai") keeps its comma.
_CJK_CTX = PANGU_CJK_CLASS + "\u3000-\u303f\uff00-\uffef"
_HW_FW = {",": "\uff0c", ";": "\uff1b", ":": "\uff1a", "!": "\uff01", "?": "\uff1f"}
_CJKP_L = re.compile("([%s]) *([,;:!?]) *" % _CJK_CTX)
_HAN = re.compile("[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
# narrower than _PANGU_EXEMPT: units and ratios ("Gb/s", "I/O", "1/2") are ordinary text here
_CJKP_EXEMPT = re.compile(r"://|www\.|`|[A-Za-z]:\\|\\[A-Za-z]|(?:^|\s)/[\w.-]+/")
_KANA_HANGUL = re.compile("[\u3040-\u30ff\u31f0-\u31ff\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]")


def cjk_punct(s):
    """Half-width , ; : ! ? that follow a Chinese character → their full-width forms (，；：！？).

    Idempotent. Returned untouched: a string with no Han character, one with kana or hangul
    (Japanese / Korean), and a URL/path/code-looking one."""
    if not s or _CJKP_EXEMPT.search(s) or not _HAN.search(s) or _KANA_HANGUL.search(s):
        return s
    return _CJKP_L.sub(lambda m: m.group(1) + _HW_FW[m.group(2)], s)


def _cjk_punct_para(para):
    """`cjk_punct` over one text() paragraph: each run, and the seam where a run ending on CJK is
    followed by a run that starts with a half-width mark. MONO / math runs are exempt."""
    joined = "".join(str(r[0]) for r in para)
    if not _HAN.search(joined) or _KANA_HANGUL.search(joined):    # the PARAGRAPH's language decides
        return para
    out = [list(r) for r in para]
    live = [not _pangu_exempt_run(r[5] if len(r) > 5 else None) for r in out]
    for r, ok in zip(out, live):
        if ok:
            r[0] = cjk_punct(r[0])
    for k in range(len(out) - 1):
        a, b = out[k], out[k + 1]
        if not (live[k] and live[k + 1]) or not a[0].strip() or not b[0].strip():
            continue
        sa, sb = a[0].rstrip(" "), b[0].lstrip(" ")
        if sb[0] in _HW_FW and re.match("[%s]" % _CJK_CTX, sa[-1]) and not _CJKP_EXEMPT.search(b[0]):
            a[0], b[0] = sa, _HW_FW[sb[0]] + sb[1:].lstrip(" ")   # CJK | ", 同比" → CJK | "，同比"
    if all(tuple(o) == tuple(r) for o, r in zip(out, para)):
        return para
    rebuilt = [tuple(r) for r in out]
    for i, orig in enumerate(para):                   # a mark()ed run keeps its highlight
        hl = getattr(orig, "highlight", None)
        if hl is not None:
            rebuilt[i] = _Marked(rebuilt[i])
            rebuilt[i].highlight = hl
    return rebuilt


def _pangu_exempt_run(font_name):
    """Runs typeset in the code/math faces keep their spacing verbatim."""
    return font_name is not None and font_name in (MONO, EQ_MATHFONT)


def _spacing_mode(text=None):
    """The CJK↔Latin spacing that applies: the explicit CJK_SPACING, else 'unspaced' on a CJK deck
    for a Chinese-led string (more Han than Latin letters, no kana/hangul) — an English line that
    quotes a Chinese name keeps its spaces."""
    if CJK_SPACING:
        return CJK_SPACING
    if not EAFONT or text is None:
        return None
    han = len(_HAN.findall(text))
    if not han or _KANA_HANGUL.search(text) or len(re.findall("[A-Za-z]", text)) > han:
        return None
    return "unspaced"


def _pangu_para(para, mode=None):
    """Apply the CJK_SPACING convention to ONE text() paragraph: each run's string AND each
    seam between adjacent (non-exempt) runs — the accent-coloured number lockup ('速度' + '3倍'
    as two runs) is the dominant bilingual pattern, and a per-run pass alone would miss its
    boundary. The seam space is appended to / stripped from the LEFT run's tail."""
    mode = mode or CJK_SPACING
    out = [list(r) for r in para]
    for r in out:
        if not _pangu_exempt_run(r[5] if len(r) > 5 else None):
            r[0] = pangu(r[0], mode)
    ins = _PANGU_SEAM
    for k, (a, b) in enumerate(zip(out, out[1:])):
        if (_pangu_exempt_run(a[5] if len(a) > 5 else None)
                or _pangu_exempt_run(b[5] if len(b) > 5 else None) or not a[0] or not b[0]):
            continue
        if mode == "spaced":
            if ins.fullmatch(a[0][-1] + b[0][0]):
                if (getattr(para[k], "highlight", None) is not None
                        and getattr(para[k + 1], "highlight", None) is None):
                    b[0] = " " + b[0]                 # keep the space off the highlighter block
                else:
                    a[0] += " "
        else:
            while a[0].endswith(" ") and a[0].rstrip(" ") and b[0] \
                    and ins.fullmatch(a[0].rstrip(" ")[-1] + b[0][0]):
                a[0] = a[0][:-1]
            while b[0].startswith(" ") and a[0] and b[0].lstrip(" ") \
                    and ins.fullmatch(a[0][-1] + b[0].lstrip(" ")[0]):
                b[0] = b[0][1:]
    rebuilt = [tuple(r) for r in out]
    # a `mark()`ed run must survive the rebuild — losing it would silently drop the highlight
    for i, orig in enumerate(para):
        hl = getattr(orig, "highlight", None)
        if hl is not None:
            rebuilt[i] = _Marked(rebuilt[i])
            rebuilt[i].highlight = hl
    return rebuilt


class _Marked(tuple):
    """A run tuple that also carries a highlighter colour. Unpacks exactly like the run it wraps,
    so every reader of run tuples keeps working; only `text()` looks for `.highlight`."""
    highlight = None


# rPr children that must come AFTER <a:highlight> (CT_TextCharacterProperties sequence)
_HL_SUCCESSORS = ("uLnTx", "uLn", "uFillTx", "uFill", "latin", "ea", "cs", "sym",
                  "hlinkClick", "hlinkMouseOver", "rtl", "extLst")


def _set_highlight(run, color):
    """Write <a:highlight> on a python-pptx run, in schema order."""
    rPr = run._r.get_or_add_rPr()
    for old in rPr.findall(qn("a:highlight")):
        rPr.remove(old)
    h = rPr.makeelement(qn("a:highlight"), {})
    h.append(h.makeelement(qn("a:srgbClr"), {"val": str(_as_rgb(color))}))
    nxt = next((ch for ch in rPr if isinstance(ch.tag, str)
                and ch.tag.rsplit("}", 1)[-1] in _HL_SUCCESSORS), None)
    if nxt is not None:
        nxt.addprevious(h)
    else:
        rPr.append(h)
    return run


def mark(run, color):
    """A run set on a HIGHLIGHTER block — the editorial move of putting one or two words of a
    headline on colour. Native `<a:highlight>`: it follows the glyphs through every wrap, in any
    script, and stays editable. Use it INSIDE a text() paragraph in place of the plain run:

        dk.text(s, x, y, w, h, [[("BUILD THE SMALLEST ", 54, dk.DEEP, True, False),
                                 dk.mark(("OBJECT", 54, dk.DEEP, True, False), "D4FF3A"),
                                 (" THAT ASKS A QUESTION", 54, dk.DEEP, True, False)]])

    CJK works the same; give the run its East-Asian face in the SEVENTH slot (or set `dk.EAFONT`),
    or `lint_layout` reports CJK_NO_EA: `dk.mark(("最小", 54, dk.DEEP, True, False, None, "PingFang SC"), "D4FF3A")`.
    Colours: 'RRGGBB' / '#RRGGBB' hex, an RGBColor, or an (r, g, b) tuple.

    A separate shape behind the word has to be positioned by guesswork and drifts off it when the
    line wraps (measured 2026-10-03: a guessed block covered half of "NEED ROOM").

    RAISES ValueError when the ink fails WCAG on the highlight (4.5:1, or 3:1 for text >= 18pt or
    bold >= 14pt) — pick the ink with `dk.on(color)`. The render gate also reads the highlight as
    the run's backing, so a pair written by hand is caught there."""
    if not isinstance(run, tuple) or len(run) < 5:
        raise TypeError("mark(): pass a run tuple (text, size, color, bold, italic[, font[, ea]])")
    txt, size, ink, bold = run[0], run[1], run[2], run[3]
    if size is not None and (isinstance(size, bool) or not isinstance(size, (int, float))):
        raise TypeError("mark(): {!r} size must be a number of points, got {!r}".format(
            str(txt)[:24], size))
    if size is None:
        raise TypeError("mark(): {!r} has no explicit size — a highlight's contrast floor depends "
                        "on it (4.5:1, or 3:1 from 18pt); pass the size in the run".format(str(txt)[:24]))
    if ink is None:
        raise TypeError("mark(): {!r} has no explicit colour — its contrast against the highlight "
                        "cannot be checked; pass the ink in the run (dk.on(color))".format(str(txt)[:24]))
    hl = _as_rgb(color)
    need = 3.0 if (size >= 18 or (bold and size >= 14)) else 4.5
    ratio = contrast_ratio(_as_rgb(ink), hl)
    if ratio < need:
        raise ValueError("mark(): {!r} ink on its highlight is {:.2f}:1, under {}:1 — use "
                         "dk.on({!r}) for the ink".format(str(txt)[:24], ratio, need, str(hl)))
    out = _Marked(run)
    out.highlight = hl
    return out


TEXT_INSET_LR = 4 / 72.0     # text() sets 2pt left + 2pt right insets: the width its words actually get is w - this


def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space_after=6, line_spacing=None, wrap=True):
    """runs = list of paragraphs; each paragraph = list of run tuples
    (txt, size, color, bold, italic[, font]).

    line_spacing=None (default) resolves PER PARAGRAPH: Latin-only → 1.0, CJK-bearing →
    ``CJK_LS`` (renders ≈1.34× font size) — the script-aware leading a bilingual deck needs
    (CJK glyphs fill the em-box, so single spacing reads denser than the same setting in
    Latin). Pass a number to force one value for every paragraph, exactly as before.

    wrap=True (default) word-wraps to the box width. Pass **wrap=False for a single HERO
    NUMERAL / integral number / one-word display** that must stay on ONE line — a big "2026"
    or "€15亿" must never break into "202"/"6". With wrap off the run overflows the box
    instead of wrapping (size the box wide enough, or let a ghost bleed off-canvas); the
    build-time lint still flags a real off-canvas overflow.

    Vertical centring: to centre text inside a filled box/card, pass anchor=MSO_ANCHOR.MIDDLE
    AND give this textbox the SAME (x, y, w, h) as the box. A y-offset (e.g. y+0.07) combined
    with the box's full height pushes the centre below the box's true middle — text then reads
    "a bit low". Want top padding? Use margin_top, not a y-offset with unchanged height.

    RAISES ValueError when w or h is <= 0. A derived box that collapses is always a bug (the
    text overflows a box with no interior and no geometry check can see it, because there is
    nothing to overlap), so it fails at the call site where the arithmetic lives rather than in
    the render. Reserve the fixed elements first and derive the rest from what is left."""
    if w <= 0 or h <= 0:
        # A derived box can collapse to zero or NEGATIVE size when the arithmetic that sized
        # it is wrong — `h = card_h - 1.42` with card_h = 1.30 gives -0.12. python-pptx accepts
        # that silently, the run then overflows a box with no interior, and every geometry
        # check stays green because there is nothing to overlap. Measured: it shipped a tier
        # card whose body text spilled straight through the rule below it, and the defect
        # survived to the render loop. Fail at the call instead: the traceback names the
        # slide function, which is where the bad arithmetic lives.
        raise ValueError(
            f"text(): non-positive box {w:.3f}x{h:.3f}in at ({x:.2f}, {y:.2f}) — the size was "
            f"derived from arithmetic that came out <= 0. Reserve the fixed elements first, "
            f"then derive this box from what is LEFT (see SKILL.md 'never hand-pick a y')."
        )
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = bool(wrap)
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(2)
    for i, para in enumerate(runs):
        if EAFONT:                          # a CJK deck: half-width , ; : ! ? in a Chinese clause → full-width
            para = _cjk_punct_para(para)
        _sm = _spacing_mode("".join(str(r[0]) for r in para))
        if _sm:                             # 盘古之白: explicit CJK_SPACING, or 'unspaced' on a CJK deck
            para = _pangu_para(para, _sm)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        if line_spacing is not None:
            p.line_spacing = line_spacing
        else:
            p.line_spacing = CJK_LS if any(_has_cjk(t) for (t, *_rest) in para) else 1.0
        for _run in para:
            (txt, size, color, bold, italic, *rest) = _run
            r = p.add_run(); r.text = txt
            # rest = [latin_face, ea_face] — the SEVENTH slot is the East-Asian face, and it
            # exists because the sixth one cannot do that job. A run tuple's font goes to
            # <a:latin>, and CJK glyphs render from <a:ea>, so on a Chinese deck a display face
            # named in slot 6 reached only the Latin characters. Measured by pixels: swapping
            # EAFONT changed 25,570 px of a rendered CJK title while swapping the run tuple's
            # font changed none of the CJK glyphs at all. Omitting it (the default) keeps the
            # old behaviour exactly — set_font falls back to EAFONT — so every existing call
            # is unaffected.
            set_font(r, size, color, bold, italic,
                     rest[0] if rest else None,
                     ea=rest[1] if len(rest) > 1 else None)
            if getattr(_run, "highlight", None) is not None:
                _set_highlight(r, _run.highlight)     # a `mark()`ed run
    return tb


# ===================================================================== shapes
_INK_CACHE = {}
def _png_dominant_ink(path):
    """The representative INK colour of an icon PNG = alpha-weighted mean of its opaque pixels.
    For a monochrome glyph this IS the glyph colour; for a duotone it's close enough to decide
    contrast. Returns an RGBColor, or None if the file can't be read. Lets icon_tile guarantee
    glyph↔tile contrast automatically, without the caller having to declare the ink."""
    if path in _INK_CACHE:
        return _INK_CACHE[path]
    ink = None
    try:
        from PIL import Image
        im = Image.open(path).convert("RGBA")
        im.thumbnail((64, 64))
        rs = gs = bs = ws = 0.0
        for r, g, b, a in pixels(im):
            if a > 40:
                w = a / 255.0
                rs += r * w; gs += g * w; bs += b * w; ws += w
        if ws > 0:
            ink = RGBColor(int(rs / ws), int(gs / ws), int(bs / ws))
    except Exception:
        ink = None
    _INK_CACHE[path] = ink
    return ink


def _looks_color(v):
    """True if v is a single colour spec — 'RRGGBB' / RGBColor / an (r,g,b) int triple.
    RGBColor subclasses tuple, so this is how we tell a colour from a (pos, colour, alpha) stop."""
    if isinstance(v, str):
        return True
    if isinstance(v, RGBColor):
        return True
    return isinstance(v, (tuple, list)) and len(v) == 3 and all(isinstance(z, int) for z in v)


def _norm_stops(grad):
    """Accept EITHER a two-colour shorthand `(c0, c1)` OR a full stop-list
    `[(pos, colour[, alpha]), ...]` and return normalised `[(pos, colour, alpha), ...]`.
    The shorthand is detected robustly: a 2-element sequence whose BOTH elements look like
    colours. (RGBColor subclasses tuple, so a naive `isinstance(grad[0], tuple)` misfires and
    treats `(RGBColor, RGBColor)` as a raw stop-list — the bug this guards against.)"""
    if grad is None:
        return None
    if len(grad) == 2 and _looks_color(grad[0]) and _looks_color(grad[1]):
        return [(0.0, grad[0], 1.0), (1.0, grad[1], 1.0)]
    out = []
    for st in grad:
        if len(st) == 2:
            out.append((st[0], st[1], 1.0))      # (pos, colour) → alpha 1.0
        else:
            out.append((st[0], st[1], st[2]))
    return out


def _grad_fill(shape, stops, angle=90.0, radial=False):
    """Apply a gradient fill WITH PER-STOP ALPHA to a shape (python-pptx solid fills can't do
    this). `stops` = a two-colour shorthand `(c0, c1)` OR a list of (pos 0..1, colour as
    'RRGGBB'/RGBColor, alpha 0..1). `angle` is the linear direction in degrees (0=→, 90=↓);
    `radial=True` makes a centre-out radial (for glows). This is the enabler for glass cards,
    soft glows, and graduated photo scrims."""
    stops = _norm_stops(stops)
    sp = shape._element.spPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill", "a:grpFill"):
        e = sp.find(qn(tag))
        if e is not None:
            sp.remove(e)
    gs = "".join(
        f'<a:gs pos="{int(round(max(0.0,min(1.0,p))*100000))}">'
        f'<a:srgbClr val="{_hex(c)}"><a:alpha val="{int(round(max(0.0,min(1.0,a))*100000))}"/></a:srgbClr></a:gs>'
        for (p, c, a) in stops)
    direction = ('<a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>'
                 if radial else f'<a:lin ang="{int(round((angle % 360) * 60000))}" scaled="1"/>')
    el = parse_xml(f'<a:gradFill {nsdecls("a")}><a:gsLst>{gs}</a:gsLst>{direction}</a:gradFill>')
    geom = sp.find(qn("a:prstGeom"))
    if geom is None:
        geom = sp.find(qn("a:custGeom"))
    ln = sp.find(qn("a:ln"))
    if geom is not None:
        geom.addnext(el)
    elif ln is not None:
        ln.addprevious(el)
    else:
        sp.append(el)
    return shape



def _flat(shape):
    """Remove the inherited theme <p:style> from a generated shape.

    python-pptx stamps every autoshape / connector / freeform with
    `<p:style><a:effectRef idx="2">`, which resolves to the theme's soft drop shadow. Setting
    `shadow.inherit = False` writes an empty `<a:effectLst/>` into spPr — PowerPoint honours that,
    **LibreOffice does not**, and LibreOffice is what the render loop and the visual critic look at.
    Measured under a plain box: a ~10px grey gradient (185,185,185) -> white below every edge.

    The result was a soft shadow under every card, chip, callout, tile, node and island in every
    deck this skill has produced — the single artifact that most separates "2010 SmartArt" from
    "flat editorial". Shadows are still available, but only when a caller ASKS: `offset_shadow()`
    draws a deliberate hard shadow, and `elevation=` writes a real `<a:outerShdw>`.
    """
    try:
        el = shape._element.find(qn("p:style"))
        if el is not None:
            el.getparent().remove(el)
    except Exception:
        pass
    return shape

def disc(slide, x, y, d, h=None, fill=None, line=None, line_w=1.0,
         grad=None, grad_angle=90.0, grad_radial=False):
    """A CIRCLE — or an ellipse when `h` differs from `d`. Same fill/line grammar as :func:`box`.

    🔴 THIS EXISTS BECAUSE `box(round=True)` CANNOT DRAW ONE, AT ANY RADIUS. Measured, on a real
    deck whose signature motif was a two-state ring: `box(round=True)` renders a rounded
    rectangle, `r=d/2` renders a rounded rectangle, and the deck shipped three rendered
    iterations with a green SQUARE where its device was supposed to be — with no error, no lint
    finding, and nothing in the library to reach for instead. deckkit uses `MSO_SHAPE.OVAL`
    seventeen times internally (icon tiles, badges, `concentric_rings`, node discs) and exposed
    it nowhere, so every author who wanted a circle found the rounded-rectangle switch and
    believed it.

    Geometry follows `box`: `(x, y)` is the TOP-LEFT of the bounding square, not the centre, so a
    disc drops into a `columns()`/`rows()` rect the same way every other primitive does. Pass
    `h=` for an ellipse.

        dk.disc(s, x, y, 2.2, line=GREEN, line_w=7)          # a ring
        dk.disc(s, x, y, 0.3, fill=GREEN)                    # a dot
        dk.disc(s, x, y, 1.4, fill=PANEL, line=HAIR)         # a filled disc with an edge

    Like `box` it is `_flat()`ed, so it carries no inherited theme shadow — the second half of
    the same trap: a shape added with `slide.shapes.add_shape` outside deckkit keeps the theme
    `<p:style>` and LibreOffice draws a soft drop shadow under it (`INHERITED_EFFECT`), whose
    only cure was the private `_flat`.

    Returns the shape, so `tag_motif` / `alt_text` / `bleed_intent` compose with it.
    """
    if d <= 0 or (h is not None and h <= 0):
        raise ValueError("disc: diameter must be positive, got d=%r h=%r" % (d, h))
    s = _flat(slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y),
                                     Inches(d), Inches(h if h is not None else d)))
    if grad is not None:
        _grad_fill(s, grad, angle=grad_angle, radial=grad_radial)
    elif fill is not None:
        s.fill.solid()
        s.fill.fore_color.rgb = fill if isinstance(fill, RGBColor) else RGBColor.from_string(str(fill).lstrip("#"))
    else:
        s.fill.background()
    if line is not None:
        s.line.color.rgb = line if isinstance(line, RGBColor) else RGBColor.from_string(str(line).lstrip("#"))
        s.line.width = Pt(line_w)
    else:
        s.line.fill.background()
    return s


def adopt(shape):
    """Make a shape added OUTSIDE deckkit behave like one added through it. Returns the shape.

    🔴 WHY IT IS PUBLIC. python-pptx's `add_shape` leaves the theme `<p:style>` on the shape and
    LibreOffice draws a soft drop shadow under it — `lint_layout` reports `INHERITED_EFFECT`, and
    the only cure was `_flat`, a PRIVATE function an author has to read the source to find.
    Measured on a real build: the author hit the finding, went looking, and called the underscore
    name in a deck script. Every primitive deckkit lacks arrives this way, so the escape hatch is
    part of the contract rather than an implementation detail.

        from pptx.enum.shapes import MSO_SHAPE
        sh = dk.adopt(slide.shapes.add_shape(MSO_SHAPE.CHEVRON, ...))

    Prefer a real helper where one exists — `disc` for a circle, `box` for a rectangle. This is for
    the shapes the library genuinely does not have.
    """
    return _flat(shape)


def box(slide, x, y, w, h, fill=None, line=None, line_w=1.0, round=False, corners="all", r=None,
        grad=None, grad_angle=90.0, grad_radial=False):
    """A rectangle. `round=True` rounds all four corners (radius = 8% of the shorter side,
    or `r` inches if given). For a colored HEADER BAND sitting on top of a rounded card,
    use `corners='top'` and pass `r=<the card's corner radius in inches>` so the band's
    curve MATCHES the card — a square band over a rounded card (corners poking out) is the
    tell to avoid. `corners='bottom'` rounds the bottom two. (A thin accent strip can
    instead be inset by the radius so its square ends fall on the card's straight edge.)

    `grad` gives a GRADIENT fill with per-stop alpha instead of a solid `fill`: a list of
    (pos 0..1, colour, alpha 0..1); `grad_angle` sets linear direction (deg), `grad_radial=True`
    a centre-out radial. Powers glass/glow/scrim — usually via the `glass_card`/`glow`/
    `scrim_overlay` helpers rather than called directly."""
    # RADIUS_SCALE, resolved at CALL time (the `columns()`/GUTTER pattern, not set_palette's
    # id()-keyed default remap — that mechanism cannot carry floats, whose identity is shared).
    # At 0 every rounded component squares off, which is the only way to reach three registers the
    # library ships prose for and could not draw: brutalist "NO rounded corners", swiss "no rounded
    # cards", east-asian "No rounded 'SaaS cards'". 55 components pass round=True through here, so
    # this one line is the whole switch — before it, honouring those guards meant abandoning the
    # component library and hand-rolling with box(), which is a plausible CAUSE of the measured
    # 3-of-59 form-component usage rather than a coincidence with it.
    if RADIUS_SCALE <= 0:
        round, r, corners = False, None, "all"
    if not (round or r is not None or corners != "all"):
        t = MSO_SHAPE.RECTANGLE
    elif corners in ("top", "bottom"):
        t = MSO_SHAPE.ROUND_2_SAME_RECTANGLE   # rounds the two top corners (rotate for bottom)
    else:
        t = MSO_SHAPE.ROUNDED_RECTANGLE
    s = _flat(slide.shapes.add_shape(t, Inches(x), Inches(y), Inches(w), Inches(h)))
    if grad is not None: _grad_fill(s, grad, angle=grad_angle, radial=grad_radial)
    elif fill is None: s.fill.background()
    else: s.fill.solid(); s.fill.fore_color.rgb = _as_rgb(fill)
    if line is None: s.line.fill.background()
    # RULE_W_SCALE, resolved at CALL time like RADIUS_SCALE below. It used to be read by `hrule`
    # and NOTHING else — 1 of 181 public functions — so a register's border weight reached its
    # horizontal dividers and no card, node, tile or table rule anywhere. Measured: the same
    # content in brutalist (rule_w 3.0), bauhaus (2.6) and swiss (0.6) produced byte-identical
    # 1.4pt outlines. "THICK black rules/borders" is half of what makes brutalist look brutalist,
    # and it was the half the library could not draw. No-op at the 1.0 default, so a deck that
    # never calls set_geometry is unchanged.
    else: s.line.color.rgb = _as_rgb(line); s.line.width = Pt(line_w * RULE_W_SCALE)
    s.shadow.inherit = False
    if t != MSO_SHAPE.RECTANGLE:
        adj = ((r / min(w, h)) if r is not None else 0.08) * RADIUS_SCALE
        adj = max(0.0, min(0.5, adj))
        try: s.adjustments[0] = adj
        except Exception: pass
        if corners == "bottom":
            s.rotation = 180
    return s


def glow(slide, cx, cy, w, h, color, alpha=0.5):
    """A soft radial colour GLOW (centre-out) for depth/atmosphere on a DARK slide — place 1-2
    off-centre behind glass cards so a flat black slide gets dimensional lighting. Invisible on
    light decks; don't use there. (cx,cy) is the glow centre in inches."""
    o = _flat(slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h)))
    o.line.fill.background(); o.shadow.inherit = False
    _grad_fill(o, [(0.0, color, alpha), (1.0, color, 0.0)], radial=True)
    return o


def scrim_overlay(slide, x, y, w, h, *, stops=((0.0, 0.0), (1.0, 0.75)), color="000000", angle=90.0):
    """A GRADUATED alpha scrim over a photo so overlaid text stays legible WHERE THE TEXT IS,
    while the image stays bright elsewhere — far better than a flat dark overlay. `stops` =
    (position, alpha) pairs; aim the gradient toward the text via `angle` (90 = darker at bottom,
    270 = darker at top). Size the rect to the text's zone, not always the whole slide."""
    return box(slide, x, y, w, h, grad=[(p, color, a) for (p, a) in stops], grad_angle=angle)


def glass_card(slide, x, y, w, h, tint, *, accent=None, r=0.14, rim=1.0):
    """A frosted-glass card (UI glassmorphism) rebuilt natively in three layers: (1) a low-alpha
    `tint` gradient body, (2) a white diagonal sheen, (3) a 1px white rim. It only reads as glass
    on a DARK / glowing / photographic background — pair with `glow()` on a dark base. Optional
    `accent` adds a colored top header band. Returns the body shape (place content on top)."""
    body = box(slide, x, y, w, h, round=True, r=r,
               grad=[(0.0, tint, 0.46), (1.0, tint, 0.20)], grad_angle=120)
    body.line.color.rgb = WHITE; body.line.width = Pt(rim)
    sheen = box(slide, x, y, w, h, round=True, r=r,
                grad=[(0.0, "FFFFFF", 0.20), (0.45, "FFFFFF", 0.05), (1.0, "FFFFFF", 0.0)], grad_angle=120)
    sheen.line.fill.background()
    if accent is not None:
        box(slide, x, y, w, 0.58, corners="top", r=r,
            grad=[(0.0, accent, 0.95), (1.0, accent, 0.70)], grad_angle=0)
    return body


_GLASS_ALPHAS = (0.20, 0.28, 0.36, 0.45, 0.55, 0.65, 0.75, 0.85)


class _Glass(tuple):
    """frosted_panel's ``(x, y, w, h, ink)`` — it unpacks to five, and carries the wash it used
    as ``.alpha`` (a ladder that climbed to 0.85 is a white card, not glass: say so)."""
    alpha = None


def frosted_panel(slide, backdrop, x, y, w, h, *, tint="FFFFFF", alpha=None, blur=0.18, r=0.16,
                  rim=True):
    """REAL frosted glass over a photo: the blurred crop of exactly the part of `backdrop` (a
    picture placed by `picture()`) that lies under the panel, a translucent `tint` wash and a thin
    rim. Returns ``(x, y, w, h, ink)`` — the content rect (inset 0.18in) and the ink to set on it,
    chosen against the panel's own pixels: it clears 4.5:1 against both the dark (10th percentile)
    and light (90th percentile) ends of the glass, or this RAISES and tells you to raise `alpha`.
    `blur` is the blur radius as a fraction of the panel's shorter side; `alpha` is the tint's share.
    `alpha=None` (default) uses the LIGHTEST wash that lets an ink clear 4.5:1 — a real mid-tone
    photo region refused a fixed 30% wash (measured 2026-10-03: glass from luminance 111 to 140,
    best ink 3.76:1), so a fixed default would refuse the commonest case. Pass a number to fix it;
    a number that cannot work is refused, never quietly raised.

        W, H = prs.slide_width / 914400, prs.slide_height / 914400   # this deck's canvas
        bd = dk.picture(s, "field.jpg", 0, 0, W, H, fit="cover", alt="…")
        g = dk.frosted_panel(s, bd, W * 0.55, H * 0.16, W * 0.39, H * 0.35)
        x, y, w, h, ink = g                     # g.alpha = the wash it used
        dk.text(s, x, y, w, h, [[("The claim", 26, ink, True, False)]],
                anchor=dk.MSO_ANCHOR.MIDDLE)

    Page chrome (`footer`, `title_bar`) assumes a light ground and has no ink of its own: over a
    full-bleed photo, put it on the glass or on a panel too — the render gate reports TEXT NOT
    VISIBLE otherwise (measured by an agent following these docs, 2026-10-03).

    `glass_card` is the vector fake for dark UI grounds; this one is for photography. A blurred
    crop of the WRONG region reads as a grey slab with illegible text (measured 2026-10-03), so the
    region is computed from the backdrop's placement and crop. It refuses a rotated or shape-masked
    backdrop and a panel not wholly over the IMAGE (a `fit="contain"` letterbox is not image) —
    in each case the blurred region would not be what the viewer sees behind the glass."""
    import io as _io
    from PIL import Image, ImageFilter
    if not hasattr(backdrop, "image"):
        raise TypeError("frosted_panel(): the backdrop must be a PICTURE placed by picture() — the "
                        "glass is a blur of its pixels; got a {}".format(type(backdrop).__name__))
    if _shape_rot(backdrop):
        raise ValueError("frosted_panel(): the backdrop is rotated — place it unrotated")
    spPr = backdrop._element.spPr
    g = spPr.find(qn("a:prstGeom"))
    if spPr.find(qn("a:custGeom")) is not None or (g is not None and g.get("prst") not in ("rect", "roundRect")):
        raise ValueError("frosted_panel(): the backdrop is masked to a shape — glass needs a "
                         "rectangular image behind it")
    if not (w > 0 and h > 0):
        raise ValueError("frosted_panel(): non-positive panel {}x{}".format(w, h))
    if alpha is not None and not 0.0 <= alpha <= 1.0:
        raise ValueError("frosted_panel(): alpha must be within [0, 1]")
    im = Image.open(_io.BytesIO(backdrop.image.blob)).convert("RGB")
    iw, ih = im.size
    cl, cr = backdrop.crop_left or 0.0, backdrop.crop_right or 0.0
    ct, cb = backdrop.crop_top or 0.0, backdrop.crop_bottom or 0.0
    bx, by = backdrop.left / 914400.0, backdrop.top / 914400.0
    bw, bh = backdrop.width / 914400.0, backdrop.height / 914400.0
    sides = [n for n, c in (("left", x < bx - 1e-6), ("top", y < by - 1e-6),
                            ("right", x + w > bx + bw + 1e-6), ("bottom", y + h > by + bh + 1e-6)) if c]
    if sides:
        raise ValueError("frosted_panel(): the panel runs outside the image on the {} — keep it "
                         "wholly over the picture".format(", ".join(sides)))
    vx0, vy0 = cl * iw, ct * ih                                  # the visible source window (px)
    vw, vh = (1.0 - cl - cr) * iw, (1.0 - ct - cb) * ih
    sx0, sy0 = vx0 + (x - bx) / bw * vw, vy0 + (y - by) / bh * vh
    sx1, sy1 = vx0 + (x + w - bx) / bw * vw, vy0 + (y + h - by) / bh * vh
    crop = im.crop((int(sx0), int(sy0), max(int(round(sx1)), int(sx0) + 1),
                    max(int(round(sy1)), int(sy0) + 1)))
    frosted = crop.filter(ImageFilter.GaussianBlur(max(1.0, blur * min(crop.size))))
    # the glass the reader sees: blur blended with the tint at `alpha`; judge the ink on its ENDS
    t_rgb = tuple(_as_rgb(tint))

    def _judge(a_):
        comp = Image.blend(frosted, Image.new("RGB", frosted.size, t_rgb), a_).convert("L")
        lum = sorted(pixels(comp))
        lo_, hi_ = lum[int(0.10 * (len(lum) - 1))], lum[int(0.90 * (len(lum) - 1))]
        ends = (RGBColor(lo_, lo_, lo_), RGBColor(hi_, hi_, hi_))
        ink_ = max((WHITE, _BLACK), key=lambda c: min(contrast_ratio(c, e) for e in ends))
        return ink_, min(contrast_ratio(ink_, e) for e in ends), lo_, hi_

    for a_ in ((alpha,) if alpha is not None else _GLASS_ALPHAS):
        best, worst, lo, hi = _judge(a_)
        if worst >= 4.5:
            alpha = a_
            break
    else:
        raise ValueError("frosted_panel(): no ink clears 4.5:1 on this glass (best {:.2f}:1 — it "
                         "runs from luminance {} to {}{}); raise alpha= or move the panel onto a "
                         "calmer region (image_fx.quiet_region)".format(
                             worst, lo, hi, "" if alpha is not None else
                             ", even at the heaviest automatic wash"))
    probe = frosted.convert("RGBA")
    if max(probe.size) > 64:
        probe = probe.resize((64, 64), Image.NEAREST)          # sampled as ASSET NOT USABLE does
    probe_px = list(pixels(probe))
    if _flat_bucket(probe_px, len(probe_px)):
        # A blur of a calm region can come out ONE colour — then it is a plate, not a picture,
        # and ASSET NOT USABLE (rightly) says so. Draw it as the box it is; it looks identical.
        mr, mg, mb = (sum(c[i] for c in probe_px) // len(probe_px) for i in range(3))
        box(slide, x, y, w, h, fill=RGBColor(mr, mg, mb), round=True, r=r)
    else:
        buf = _io.BytesIO()
        frosted.save(buf, format="PNG")
        buf.seek(0)
        plate = slide.shapes.add_picture(buf, Inches(x), Inches(y), Inches(w), Inches(h))
        _round_pic_geom(plate, r, w, h)
        alt_text(plate, "")                                      # decorative: the photo has the alt
    wash = box(slide, x, y, w, h, round=True, r=r, grad=[(0.0, tint, alpha), (1.0, tint, alpha)])
    if rim:
        wash.line.color.rgb = WHITE
        wash.line.width = Pt(0.75)
    else:
        wash.line.fill.background()
    if alpha >= 0.65:
        print("frosted_panel: the wash climbed to {:.2f} — at that opacity the panel reads as a "
              "tinted card, not glass; a calmer region of the photo (image_fx.quiet_region) keeps "
              "the frost".format(alpha), file=_sys_rg.stderr)
    pad = 0.18
    out = _Glass((x + pad, y + pad, w - 2 * pad, h - 2 * pad, best))
    out.alpha = alpha
    return out


def offset_shadow(slide, x, y, w, h, fill, *, dx=0.06, dy=0.06, shadow=None,
                  line=None, line_w=2.0, round=True, r=0.1):
    """A HARD offset 'sticker' / letterpress shadow (riso / print look): a crisp solid shadow
    copy behind the shape, offset by (dx,dy) — NOT a soft blur. Returns the top shape so you can
    place text on it. Use for bold/editorial/retro-print decks; skip in minimal/scientific ones."""
    sh = shadow if shadow is not None else RGBColor(0x1B, 0x1B, 0x1B)
    box(slide, x + dx, y + dy, w, h, fill=sh, round=round, r=r)
    return box(slide, x, y, w, h, fill=fill, line=line, line_w=line_w, round=round, r=r)


_GOOD = RGBColor(0x1F, 0x9D, 0x55)    # positive delta (green) — bright, for glass/dark tiles
_BAD = RGBColor(0xE0, 0x3A, 0x2E)     # negative delta (red)   — bright, for glass/dark tiles
_GOOD_D = RGBColor(0x15, 0x80, 0x3D)  # darker green (5.0:1 on white) — for the light tile
_BAD_D = RGBColor(0xC4, 0x2E, 0x22)   # darker red  (5.6:1 on white)  — for the light tile

def scorecard(slide, x, y, w, h, label, value, *, delta=None, caption=None, good_up=True,
              ink=DEEP, accent=BLUE, glass_tint=None, size=None):
    """A KPI scorecard tile: small-caps label · oversized value · colored ▲/▼ delta · tiny
    caption — the 'current state in numbers' building block. `value`/`label` may be numbers or
    strings (coerced). The value AUTO-FITS the tile width (it never wraps into the delta chip in a
    tight 4-up band — that was a real collision); pass `size` to force a point size. `delta` is a
    string ('+3.2pp' / '-18%'); an unsigned value reads as an increase, so **a sign is required to
    mark a decrease**. Its colour is auto-set GREEN/RED by direction vs `good_up` (a falling cost
    with good_up=False is green), and DARKENED on the light tile so it clears the 4.5:1 body floor.
    `glass_tint` makes it a glass tile (use on dark decks). Lay out 3-6 with columns()."""
    if glass_tint is not None:
        glass_card(slide, x, y, w, h, glass_tint); lab_c, val_c, cap_c = WHITE, WHITE, RGBColor(0xCF, 0xD7, 0xE6)
        good_c, bad_c = _GOOD, _BAD                                        # bright reads on the dark tint
    else:
        box(slide, x, y, w, h, fill=_th("card", WHITE), line=_th("rule", RGBColor(0xE3, 0xE8, 0xEE)), line_w=1.0, round=True, r=0.1)
        box(slide, x, y, 0.1, h, fill=accent, round=True, r=0.05)          # accent spine
        lab_c, val_c, cap_c = MUTE, ink, MUTE
        good_c, bad_c = _GOOD_D, _BAD_D                                    # darker so it clears 4.5:1 on white
        if THEME:                                  # a language's card: every text reads on IT, not on white
            _tile = _th("card", WHITE)
            lab_c, val_c, cap_c, good_c, bad_c = (_on_surface(c, _tile) for c in (lab_c, val_c, cap_c, good_c, bad_c))
    px = x + 0.28
    text(slide, px, y + 0.22, w - 0.5, 0.3, [[(str(label).upper(), 11, lab_c, True, False)]], space_after=0)
    # value auto-fits: fit_text_size handles multi-word values, and a WIDTH check via _natural_width_in
    # shrinks a wide single-token number (fit_text_size sees a 1-token value as 1 line at any width).
    vsz = size if size is not None else fit_text_size([(str(value), True)], w - 0.5, 0.8, 33, min_size=16)
    nat = _natural_width_in([(str(value), True)], vsz, None)
    if nat > (w - 0.5):
        vsz = max(16, vsz * (w - 0.5) / nat)
    delta_h = 0.30 if delta else 0.0
    # caption height is MEASURED, not assumed (the recurring "caption runs past the card
    # bottom" bug): wrap-count the real text at its size, and adapt until it fits.
    cap_size = 10.5
    cap_h = (measure_text([(str(caption), False)], w - 0.5, cap_size, pad=0.12)
             if caption else 0.0)
    # shrink the value (down to 14pt) so label + value + delta + caption ALL fit the card height —
    # a short 4-up tile can't hold a 33pt value AND a delta AND a caption without them colliding.
    while vsz > 14 and (0.5 + vsz / 72.0 * 1.2 + 0.08 + delta_h + cap_h) > (h - 0.10):
        vsz -= 1.0
    # still tight? shrink the caption itself (floor 8.5pt) before letting anything escape the card
    while caption and cap_size > 8.5 and (0.5 + vsz / 72.0 * 1.2 + 0.08 + delta_h + cap_h) > (h - 0.10):
        cap_size -= 0.5
        cap_h = measure_text([(str(caption), False)], w - 0.5, cap_size, pad=0.12)
    if caption and (0.5 + vsz / 72.0 * 1.2 + 0.08 + delta_h + cap_h) > (h - 0.02):
        print("[deckkit] scorecard: caption doesn't fit the tile even at 8.5pt — shorten the "
              "caption or grow the card (h)")
    # the value is a FIGURE: resolve a lining face rather than inheriting a body font whose
    # digits sit at mixed heights (a Georgia body face made this tile fail its own build gate)
    tbv = text(slide, px, y + 0.5, w - 0.5, 0.8,
               [[(str(value), vsz, val_c, True, False,
                  numeral_run_face(value, fallback=FONT))]], space_after=0)
    tbv.text_frame.word_wrap = False                                      # never char-break the number
    cy = max(y + 1.32, y + 0.5 + vsz / 72.0 * 1.2 + 0.08)                 # airy floor when there's room
    if cy + delta_h + cap_h > y + h - 0.04:                              # ...compressed only when tight
        cy = max(y + 0.5 + vsz / 72.0 * 1.2 + 0.08, y + h - 0.10 - delta_h - cap_h)
    if delta:
        d = str(delta).strip()
        up = not d.startswith(("-", "▼"))            # unsigned / '+' = increase; sign required for a decrease
        dc = good_c if (up == good_up) else bad_c
        text(slide, px, cy, w - 0.5, 0.28, [[(("▲ " if up else "▼ ") + d.lstrip("+-▲▼ "), 12, dc, True, False)]], space_after=0)
        cy += delta_h
    if caption:
        text(slide, px, cy, w - 0.5, cap_h, [[(caption, cap_size, cap_c, False, False)]], space_after=0)


def leaderboard(slide, x, y, w, rows, *, row_h=0.5, gap=0.1, ink=DEEP):
    """Ranked / part-to-whole list keyed to a chart: each row = a colored left swatch (matching a
    chart wedge/series) + name + right-aligned value (+ optional sub). Pass the SAME colour list
    you built the chart with so legend and chart stay in sync. rows = [(color, name, value[, sub])]."""
    cy = y
    for row in rows:
        color = row[0]; name = str(row[1]); value = str(row[2]) if len(row) > 2 else ""
        sub = str(row[3]) if len(row) > 3 else None
        box(slide, x, cy, 0.12, row_h, fill=color, round=True, r=0.04)
        if sub:                                              # name + sub both stay INSIDE this row
            text(slide, x + 0.28, cy + 0.02, w - 2.0, row_h * 0.58, [[(name, 13, ink, True, False)]],
                 anchor=MSO_ANCHOR.BOTTOM, space_after=0)
            text(slide, x + 0.28, cy + row_h * 0.56, w - 2.0, row_h * 0.42, [[(sub, _fl(9), MUTE, False, False)]], space_after=0)
        else:
            text(slide, x + 0.28, cy, w - 2.0, row_h, [[(name, 13, ink, True, False)]],
                 anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        text(slide, x + w - 1.9, cy, 1.9, row_h, [[(value, 14, ink, True, False)]],
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        cy += row_h + gap
        hrule(slide, x, cy - gap / 2, w, color=_th("rule", RGBColor(0xE6, 0xE9, 0xEE)), weight=0.01)
    return cy


def takeaway_rail(slide, x, y, w, label, hero, body, *, accent=MAGENTA, ink=DEEP, body_c=SLATE):
    """The narrative 'so-what' rail beside a chart (the ~35% right column): small caps accent
    label → one restated hero stat → a 2-3 line interpretation. Pair with a chart in the left
    ~65% (content_band). Every designed chart should carry one of these."""
    # Every band is MEASURED — the label and hero can each wrap, and the body box was a fixed
    # 2.0in. See measure_takeaway_rail for both defects. Returns the bottom y, so a caller can
    # place under the rail or hand it to vstack.
    lab_h = max(0.30, _measure_lines([(label.upper(), True)], 11, w - TEXT_INSET_LR) * 11 / 72.0 * _LINT_LINE_H)
    hero_h = max(0.90, _measure_lines([(hero, True)], 34, w - TEXT_INSET_LR) * 34 / 72.0 * _LINT_LINE_H)
    body_h = measure_text([(body, False)], w, 14, line_h_factor=_LINT_LINE_H * 1.2)
    text(slide, x, y, w, lab_h, [[(label.upper(), 11, accent, True, False)]], space_after=0)
    text(slide, x, y + lab_h + 0.04, w, hero_h, [[(hero, 34, ink, True, False)]], space_after=0)
    text(slide, x, y + lab_h + 0.04 + hero_h + 0.06, w, body_h,
         [[(body, 14, body_c, False, False)]], space_after=0, line_spacing=1.2)
    return round(y + lab_h + 0.04 + hero_h + 0.06 + body_h + 0.03, 4)


# ============================================ layout patterns (editorial / diagram / wayfinding)
# Line pitch of a CJK title as rendered, × em, when no East-Asian face is named: LibreOffice then picks
# its own CJK fallback, measured at ~1.38 (macOS, from the rendered pixels) and ~1.45 (Noto Sans CJK on
# Linux). Placing a rule at the Latin 1.2 struck a 2-line CJK title through on two real runs; the higher
# of the two keeps it clear on both platforms (a hair more gap on macOS, never a strike).
_CJK_LINE_H = 1.45


def _title_line_h(title, size_pt, base):
    """Inches per line for a title the caller places a rule under. Latin text keeps `base` (so every
    existing Latin title is byte-identical). A title carrying CJK uses at least _CJK_LINE_H, raised —
    never lowered — by a named East-Asian face's own ascent + descent. A face's metrics alone are NOT
    trusted downward: Hiragino Sans GB reads ~1.0 × em from its metrics yet renders at the same pitch
    as the fallback (measured from the pixels), and the rule struck its second line."""
    if not _has_cjk(title):
        return size_pt / 72.0 * base
    factor = _CJK_LINE_H
    face = EADISPLAY or EAFONT
    if face:
        try:
            asc, desc = _pil_font(face, size_pt, True).getmetrics()
            factor = max(factor, (asc + desc) / float(max(1, int(round(size_pt * _MEAS_PREC)))))
        except Exception:                                                # noqa: BLE001
            pass
    return size_pt / 72.0 * max(base, factor)


def editorial_header(slide, eyebrow, title, *, x=0.6, y=0.55, w=None, accent=MAGENTA, ink=DEEP,
                     serif=None, size=28, rule_w=1.2, rule=True):
    """Editorial header lockup: a caps eyebrow, a large title, and a short accent hairline beneath.
    The premium/showcase alternative to title_bar. The title uses the **DISPLAY** face by default
    (falls back to FONT), and EADISPLAY for CJK; pass `serif=` to override per call."""
    if w is None:
        sw, _ = _slide_size(slide); w = sw - 2 * x
    disp = serif if serif is not None else (DISPLAY or FONT)
    text(slide, x, y, w, 0.3, [[(eyebrow.upper(), 12, accent, True, False)]], space_after=0)
    # line_spacing pinned to 1.0: the rule position below is single-spacing math, and a
    # one-line display headline needs no body leading (the CJK default would push the
    # glyphs down onto the rule — LibreOffice adds the extra leading ABOVE the line).
    # MEASURE the wrapped title so the hairline sits below the LAST line — a hardcoded
    # one-line rule y strikes a 2-line title through.
    nlines = measure_lines([(title, True)], size, w, font=disp)
    lh = _title_line_h(title, size, 1.18)
    tb = text(slide, x, y + 0.34, w, max(0.8, nlines * lh), [[(title, size, ink, True, False, disp)]],
              space_after=0, line_spacing=1.0)
    if EADISPLAY:
        for p in tb.text_frame.paragraphs:
            for r in p.runs:
                _apply_ea(r, EADISPLAY)
    rule_y = y + 0.34 + max(lh, nlines * lh)          # floor = one-line render (byte-identical)
    if rule:
        box(slide, x + 0.02, rule_y, rule_w, 0.05, fill=accent)
    return rule_y + 0.18


def big_numeral(slide, x, y, n, *, mode="marker", color=MAGENTA, size=None, w=None,
                italic=True, serif=None):
    """An oversized index figure as wayfinding/rhythm. mode='marker' (solid accent, ~44pt) for a
    numbered item; 'ghost' (very large, near-bg) as a watermark behind a title. The box is sized
    GENEROUSLY WIDE so a short token like '01' / '04' never wraps to two stacked glyphs (the bug
    seen in the Swiss deck — LibreOffice ignores word-wrap=off, so we prevent it by width)."""
    s = size or (44 if mode == "marker" else 132)
    c = color if mode == "marker" else RGBColor(0xE8, 0xE8, 0xE8)
    if w is None:
        sw, _ = _slide_size(slide)
        w = min(len(str(n)) * s / 72.0 * 1.0 + 0.5, sw - x - 0.1)   # wide enough to stay one line, but on-canvas
    tb = text(slide, x, y, w, s / 72.0 * 1.35,
              [[(str(n), s, c, True, italic,
                 numeral_face(serif, fallback=DISPLAY or FONT or NUMERAL_SERIF))]],
              space_after=0)
    tb.text_frame.word_wrap = False
    if mode != "marker":
        tb.name = WATERMARK_TAG        # near-bg decoration, not a figure anyone reads
    return tb


def stat_row(slide, x, y, w, items, *, ink=DEEP, accent=MAGENTA, serif=None, dividers=True,
             fig_size=34, label_c=MUTE, divider_c=None):
    """Editorial big-number row: items = [(figure, unit, label), ...] in 2-4 equal columns with
    optional vertical hairline dividers. For 2-4 standout numbers with no trend to plot.
    BY CONSTRUCTION: a figure never wraps mid-number (an over-wide one scales down, floor 15pt),
    and BOTH the figure's height and the caption's height are MEASURED — returns the real bottom y.

    🔴 The figure block used to be a hardcoded 0.7in box with the caption pinned at y+0.66, while
    `fig_size` was a parameter. MEASURED: a 44pt figure is 0.684in of ink, so the caption's TOP sat
    inside the figure's last line — `TEXT COLLISION` on every column, at render time only, for any
    `fig_size` above about 43. Identical in Chinese and Latin, so it was never a CJK issue. Both
    numbers now come from `measure_text` at the size actually used, floored at the old constants so
    every deck at fig_size <= 40 lands byte-identically where it did before.

    `divider_c` colours the hairlines (default #DDDDDD). The old hardcoded value is 1.13:1 on a
    cream ground and fails WCAG 1.4.11 there, which left `dividers=False` as the only way out.
    """
    # the caption holds the detail floor (14pt on a 13.33in slide): 12pt on the 10in canvas, 14pt on 13.33in
    cap_pt = max(12.0, round(14.0 * _slide_size(slide)[0] / 13.333 * 2) / 2)
    if not items:
        return y
    n = len(items); gap = 0.4; cw = (w - (n - 1) * gap) / n
    bottom = y + 1.1
    for i, item in enumerate(items):
        fig, unit, label = item if len(item) == 3 else (item[0], "", item[1])  # unit is optional
        cx = x + i * (cw + gap)
        fsz = fig_size
        mruns = [(str(fig), True)] + ([(" " + str(unit), True)] if unit else [])
        _nface = numeral_run_face(fig, _skin_number_face(fig, serif) or serif, fallback=FONT)   # only when the figure IS a number
        nat = _natural_width_in(mruns, fsz, _nface)
        if nat > cw:                              # the "-0.9 million" mid-number split bug
            fsz = max(15.0, fig_size * cw / nat * 0.98)
        runs = [(str(fig), fsz, ink, True, False, _nface)]
        if unit:
            runs.append((" " + str(unit), fsz * 0.42, accent, True, False, _nface))
        # 🔴 Measured from the SAME model the linter reads — `_ink_rect`, not `measure_text`.
        # `measure_text` defaults to line_h_factor 1.12 while the renderer lays out at 1.2, so it
        # under-reports a big figure by ~7% (0.622in reported vs 0.667in of ink at 40pt) and the
        # caption still landed inside the figure at 52pt after a first fix that used it. Two
        # geometry models disagreeing by a constant is exactly what this helper exists to prevent,
        # so the box is placed generously, the real ink is read back, and the box is then trimmed.
        tb = text(slide, cx, y, cw, max(0.7, fsz / 72.0 * 2.0), [runs], space_after=0)
        tb.text_frame.word_wrap = False
        _r = _ink_rect(tb, _bbox_in(tb))
        fig_h = _r[0][3] if _r else measure_text(mruns, cw, fsz, font=_nface, pad=0.0)
        box_h = max(0.7, fig_h + 0.02)
        cap_y = max(0.66, fig_h + 0.02)
        tb.height = Inches(box_h)
        cap_h = max(0.4, measure_text([(str(label), False)], cw, cap_pt, pad=0.04))
        text(slide, cx, y + cap_y, cw, cap_h, [[(str(label), cap_pt, label_c, False, False)]], space_after=0)
        bottom = max(bottom, y + cap_y + cap_h + 0.04)
        if dividers and i > 0:
            dcol = divider_c if divider_c is not None else _th("rule", RGBColor(0xDD, 0xDD, 0xDD))
            _skin_rule(slide, (cx - gap / 2, y + 0.06), (cx - gap / 2, y + 0.06 + max(0.9, cap_y + 0.24)), color=dcol,
                       width=1.0, legacy=lambda cx=cx, cap_y=cap_y, dcol=dcol: box(
                           slide, cx - gap / 2, y + 0.06, 0.014, max(0.9, cap_y + 0.24), fill=dcol))
    return bottom
def _set_baseline(run, pct):
    """Raise (or lower, if negative) a run by `pct` percent of its font size via the OOXML baseline
    shift — used to vertically centre a small run beside a much larger one WITHOUT splitting them
    into separate boxes (so natural, equal spacing around the operator is preserved)."""
    run._r.get_or_add_rPr().set("baseline", str(int(round(pct * 1000))))


def change_stat(slide, x, y, w, h, before, after, *, accent=MAGENTA, ink=DEEP, before_size=16,
                after_size=26, arrow="→", font=None, align=None):
    """A 'before → after' change stat with the AFTER value emphasized large. It is **one text box**
    — so the spaces around the arrow are natural and EQUAL on both sides, and it packs into a narrow
    column like a normal line — and the small `before + arrow` run is **baseline-shifted UP** to
    vertically centre on the big AFTER value (mixing sizes in a line otherwise baseline-aligns them,
    sinking the small prefix/arrow below the big number). Returns the textbox."""
    al = align if align is not None else PP_ALIGN.LEFT
    tb = text(slide, x, y, w, h,
              [[(f"{before} {arrow} ", before_size, ink, False, False,
                 numeral_run_face(before, font, fallback=FONT)),
                (str(after), after_size, accent, True, False,
                 numeral_run_face(after, font, fallback=FONT))]],
              align=al, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    pct = max(0.0, 0.36 * (after_size - before_size) / max(1, before_size) * 100)  # centre small on big
    runs = tb.text_frame.paragraphs[0].runs
    if runs:
        _set_baseline(runs[0], pct)
    return tb


def quadrant(slide, x, y, w, h, *, x_labels=("", ""), y_labels=("", ""), gap=0.35, axis_c=MUTE):
    """A 2×2 matrix whose AXES carry meaning (e.g. frequency × severity). Draws edge axis captions
    and returns the four cell rects (TL, TR, BL, BR) to fill with cards/scorecards. Use only when
    items truly classify on two independent dimensions; else use a plain grid. Leave ≈1.4in of left
    margin (place at x≈1.5) when using `y_labels`, so they sit in the margin without clipping."""
    cw = (w - gap) / 2; ch = (h - gap) / 2
    if x_labels[0] or x_labels[1]:
        text(slide, x, y - 0.32, cw, 0.28, [[(x_labels[0].upper(), 10.5, axis_c, True, False)]], space_after=0)
        text(slide, x + cw + gap, y - 0.32, cw, 0.28, [[(x_labels[1].upper(), 10.5, axis_c, True, False)]], space_after=0)
    if y_labels[0] or y_labels[1]:
        lx = max(0.05, x - 1.35); lw = max(0.5, x - lx - 0.1)
        text(slide, lx, y + ch * 0.42, lw, 0.3, [[(y_labels[0].upper(), 10.5, axis_c, True, False)]], align=PP_ALIGN.RIGHT, space_after=0)
        text(slide, lx, y + ch + gap + ch * 0.42, lw, 0.3, [[(y_labels[1].upper(), 10.5, axis_c, True, False)]], align=PP_ALIGN.RIGHT, space_after=0)
    return [(x, y, cw, ch), (x + cw + gap, y, cw, ch), (x, y + ch + gap, cw, ch), (x + cw + gap, y + ch + gap, cw, ch)]


def _connector(slide, x0, y0, x1, y1, color, w=1.5, dash=False):
    c = _flat(slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y0), Inches(x1), Inches(y1)))
    c.line.color.rgb = color; c.line.width = Pt(w); c.shadow.inherit = False
    if dash:
        ln = c.line._get_or_add_ln()
        ln.append(parse_xml(f'<a:prstDash {nsdecls("a")} val="dash"/>'))
    return c


def hub_spoke(slide, cx, cy, radius, center, spokes, *, hub=(1.7, 1.0), node=(1.8, 0.78),
              accent=BLUE, ink=DEEP, fill=None):
    """Radial 'one core, many peers' diagram: a hub at (cx,cy) with N spoke cards evenly angled on
    a circle of `radius`, connectors drawn behind. `center`='label', spokes=['a','b',...] or
    [(title,sub)]. Use for a platform+modules / metric+drivers; not for sequences (use a pipeline)."""
    n = len(spokes); pts = []
    # build-time collision guard (fail loud like timeline/vstack, don't silently overlap): a spoke
    # card clears the hub iff it separates on EITHER axis, so the min radius for spoke i is
    # min(A/|cosθ|, B/|sinθ|); the layout needs the MAX of that over all spokes.
    gap = 0.08
    A = (hub[0] + node[0]) / 2 + gap
    B = (hub[1] + node[1]) / 2 + gap
    need = 0.0
    for i in range(n):
        ang = math.radians(-90 + i * 360.0 / n)
        ca, sa = abs(math.cos(ang)), abs(math.sin(ang))
        need = max(need, min(A / ca if ca > 1e-6 else float("inf"),
                             B / sa if sa > 1e-6 else float("inf")))
    if radius < need - 1e-6:
        raise ValueError(f"hub_spoke(): radius {radius:.2f}in is too small — the hub and spoke cards "
                         f"overlap; need radius >= {need:.2f}in (or shrink hub=/node=).")
    if n > 1:
        arc = 2 * radius * math.sin(math.pi / n)
        if arc < node[0] + gap - 1e-6:
            raise ValueError(f"hub_spoke(): {n} spokes on radius {radius:.2f}in land {arc:.2f}in apart "
                             f"but each card is {node[0]:.2f}in wide — adjacent cards overlap; widen "
                             f"radius, reduce spokes, or shrink node=.")
    for i in range(n):
        ang = math.radians(-90 + i * 360.0 / n)
        pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
    for (sx, sy) in pts:                       # connectors first (behind the nodes)
        _connector(slide, cx, cy, sx, sy, RGBColor(0xC8, 0xCE, 0xDA), w=1.4, dash=True)
    for (sx, sy), sp in zip(pts, spokes):
        title, sub = (sp if isinstance(sp, (tuple, list)) else (sp, ""))
        chip(slide, sx - node[0] / 2, sy - node[1] / 2, node[0], node[1], title, sub,
             fill if fill is not None else WHITE, tcolor=ink)
    chip(slide, cx - hub[0] / 2, cy - hub[1] / 2, hub[0], hub[1], center, "", accent)
    return pts


def spaced_centers(x, w, n, *, label_w=2.0, total_w=10.0, margin=0.05):
    """Center x's for n evenly-spaced markers across [x, x+w], **inset at the ends** so a
    `label_w`-wide caption CENTERED on each end marker still fits the canvas [margin, total_w-margin].
    Returns (centers, axis_x0, axis_w). Use for ANY row of markers carrying centered captions —
    a timeline, tick row, numbered steps, a stat row under dots. The end inset is what keeps each
    caption **co-centered with its marker**: the failure to avoid is clamping a caption to the margin
    *independently* of its marker, which desyncs them near a slide edge (the classic "first/last label
    sits off to the side of its dot" bug). With this, place each caption at `center - label_w/2` and it
    is guaranteed to land on-canvas AND centered under the marker — no per-caption clamp needed."""
    if n <= 1:
        return ([x + w / 2.0], x, w)
    pad = max(0.0, label_w / 2.0 - (x - margin), label_w / 2.0 - ((total_w - margin) - (x + w)))
    pad = min(pad, w / 2.0 - 0.3)
    x0 = x + pad
    aw = w - 2 * pad
    step = aw / (n - 1)
    return ([x0 + i * step for i in range(n)], x0, aw)


def mark_datum(shape, value, *, group="bars"):
    """Record that this shape's LENGTH encodes `value`, so a checker can verify the claim.

    Use it on a bar you drew yourself. `bar_scale()` below does it for you and is the better
    route, because it also computes the geometry that this tag then re-checks.
    """
    # 🔴 COMPOSES — see `_compose_tag`. Assigning outright erased a motif tag on the same shape
    # (and the reverse order produced `deckkit-motif-loud:bars:12.0`, a name that parses as a
    # motif whose "reason" is the lost datum record). A motif page drawn AS bars uses both.
    _payload = "%s:%s" % (str(group).replace(":", "-")[:40], repr(float(value)))
    _compose_tag(shape, flag="+datum", reason=_payload)
    return shape


def bar_scale(span, values, *, group="bars"):
    """The ONE value→LENGTH mapper for bars — zero-based by construction, sign-aware, and it
    tags what it draws.

    `axis_scale()` above is its sibling and answers a different question. That one maps a value to
    a POSITION on a track (dot strips, dumbbells, value-spaced timelines), where any `lo` is
    legitimate: a dot at 47 sits between 40 and 50 and reads correctly. This one maps a value to a
    LENGTH, where a non-zero baseline is not a scaling choice but a false statement — two bars of
    1.5 and 2.1 drawn from a baseline of 1.4 look like 1 : 7. There is no `lo` parameter here, and
    that absence is the point.

    Two things it removes from the caller, both of which have gone wrong in real builds:
      · the hand-rolled `w = v * SCALE`, where SCALE is derived once and then quietly reused for a
        second group of bars that is not on the same scale;
      · the sign. `max(abs(v))` reads naturally and picks the largest POSITIVE value when the
        negatives are smaller, which sizes the chart wrongly and puts the zero line in the wrong
        place. Here the extent covers `[min(0, min(values)), max(0, max(values))]`, so zero is
        always on the axis and negatives always draw on the far side of it.

        sc = dk.bar_scale(4.0, [67.98, 17.61, 17.08, -2.68], group="gdp")
        for i, v in enumerate(vals):
            sc.bar(s, X0, y0 + i * 0.5, 0.32, v, fill=INK)      # x, y, thickness, value

    `sc.zero` is the distance from the span's start to the zero line; `sc.length(v)` is the bare
    magnitude in inches. `bar()` takes the span's START (not the zero line) as `x`/`y` and draws
    horizontally by default, `vertical=True` for columns growing upward from the baseline.

    Every bar it draws carries `DATUM_TAG`, so `lint_layout` can confirm that the drawn geometry
    is still proportional to the numbers — which catches a truncated baseline, a second scale
    leaking into one group, and a magnitude drawn where a signed value belongs. A bar you draw
    without this helper is simply unchecked; tag it with `mark_datum()` to opt it in.
    """
    vals = [float(v) for v in values]
    lo, hi = min(0.0, min(vals)) if vals else 0.0, max(0.0, max(vals)) if vals else 0.0
    rng = (hi - lo) or 1.0
    k = float(span) / rng

    class _Scale(object):
        __slots__ = ("k", "zero", "span", "group")

        def __init__(self):
            self.k, self.span, self.group = k, float(span), group
            self.zero = (0.0 - lo) * k          # offset of the zero line inside the span

        def length(self, v):
            return abs(float(v)) * self.k

        def bar(self, slide, x, y, thickness, value, *, vertical=False, **kw):
            v = float(value)
            ext = self.length(v)
            if vertical:
                # y is the span's BOTTOM edge; the axis runs upward, so zero sits `zero` above it
                zy = y - self.zero
                top = zy - ext if v >= 0 else zy
                shp = box(slide, x, top, thickness, ext, **kw)
            else:
                zx = x + self.zero
                left = zx if v >= 0 else zx - ext
                shp = box(slide, left, y, ext, thickness, **kw)
            return mark_datum(shp, v, group=self.group)

    return _Scale()


def axis_scale(x, w, lo, hi):
    """The ONE value→x mapper for every horizontal VALUE axis (dumbbell rows, dot strips,
    value-spaced timelines). ``axis_scale(x, w, lo, hi)`` returns ``(X, draw_axis)``:

        X, draw_axis = dk.axis_scale(x0, span_w, lo, hi)
        draw_axis(slide, ay)                      # the muted axis track, centred on ay
        cx = X(v)                                 # value v mapped linearly onto [x, x+w]

    ``X(v) = x + (v - lo) / (hi - lo) * w``; a degenerate ``hi == lo`` uses span 1.0 instead of
    dividing by zero (``dumbbell_board``'s historic behaviour, which this replaces inline).
    ``draw_axis(slide, y, *, color=None, weight=0.024)`` draws the track as a thin bar centred
    on ``y`` (default colour: the same muted gray ``timeline`` uses). Components SHARE this
    mapper instead of re-deriving ``(v - lo) / span`` inline, so value geometry can never drift
    between forms — ``dumbbell_board``, ``dot_strip`` and ``timeline(spacing='value')`` all call
    it, and any new value-mapped form must too."""
    span = float(hi - lo) or 1.0
    def X(v):
        return x + (float(v) - lo) / span * w
    def draw_axis(slide, y, *, color=None, weight=0.024):
        box(slide, x, y - weight / 2.0, w, weight,
            fill=color if color is not None else _th("axis", RGBColor(0x9A, 0xA0, 0xAE)))
    return X, draw_axis


def mid(*vals):
    """Midpoint of the given coordinates — e.g. centre a connector endpoint on a block:
    `connector(s, (ax, mid(by, by+bh)), ...)`, or a hub between two block centres."""
    return sum(vals) / len(vals)


def span_center(boxes, size):
    """Top-left coord that centres a shape of length `size` on the COMBINED SPAN of `boxes`
    (each box = (start, length) on the SAME axis). The one rule for a **converge / fan-out / hub**
    node: a many→one, one→many, or hub-and-spoke node must sit on the geometric centre of the nodes
    it links — never eyeballed to one member's level. Compute it:
        hub_y = span_center([(y_top,h_top), (y_bot,h_bot), ...], hub_h)   # then place the hub at hub_y
    so the hub's centre = (topmost member's top + bottommost member's bottom) / 2. Anchor every
    connector at each member's centre via `mid(y, y+h)`. (Mirrors `spaced_centers` for the across-axis
    case — both exist so diagram nodes are placed by computation, not by eye.)"""
    starts = [b[0] for b in boxes]
    ends = [b[0] + b[1] for b in boxes]
    return (min(starts) + max(ends)) / 2.0 - size / 2.0


def timeline(slide, x, y, w, events, *, orientation="h", highlight=None, accent=MAGENTA,
             ink=DEEP, axis_c=None, h=1.4, polarity="below",
             spacing="even", label_w=2.0):
    """Native timeline. events = [(when, title[, caption]), ...]. orientation='h' (axis L→R, 3-6
    evenly-weighted events) or 'v' (top→bottom spine, when each event needs 2+ lines). One node is
    recolored `accent` via `highlight` index. For chronology/roadmaps/evolution — not comparisons.
    End nodes are inset (via `spaced_centers`) so the first/last captions stay centered on their dots.

    Horizontal-only kwargs (defaults reproduce the classic geometry exactly):
      ``polarity`` = 'below' (all captions under the axis — the classic) | **'alternate'**
        (captions whipsaw above/below: even indices below, odd above — doubles the same-side
        step, so ~2× the events fit at the same width; budget ~2.7in tall, returns ay+1.35).
      ``spacing`` = 'even' (equal steps via ``spaced_centers``) | **'value'** (each dot at its
        TRUE position on the date/value axis via ``axis_scale`` — uneven gaps become visible
        information; requires a NUMERIC ``when`` per event, e.g. 1979, 2024.5).
      ``label_w`` = the centered caption-box width (default 2.0in; captions use +0.2).
    **Never silent overlap:** after computing centers, if any SAME-SIDE adjacent pair sits
    closer than ``label_w`` the call raises ``ValueError`` with the measured min step (the
    ``vstack`` errors-at-build-time precedent) — switch to ``polarity='alternate'``, widen
    ``w``, cut events, lower ``label_w``, or use ``dot_strip`` (whose label engine nudges
    with leader ticks and cannot collide)."""
    axis_c = axis_c if axis_c is not None else _th("axis", RGBColor(0x9A, 0xA0, 0xAE))
    n = len(events)
    if orientation == "h":
        if polarity not in ("below", "alternate"):
            raise ValueError("timeline(): polarity must be 'below' or 'alternate'")
        if spacing not in ("even", "value"):
            raise ValueError("timeline(): spacing must be 'even' or 'value'")
        ay = y + (1.35 if polarity == "alternate" else 0.2)
        sw, _sh = _slide_size(slide)
        def _lx(cx, lw):                                  # keep a centered label box on-canvas
            return max(0.05, min(cx - lw / 2, sw - lw - 0.05))
        if spacing == "value":
            whens = [ev[0] for ev in events]
            if not all(isinstance(t, (int, float)) and not isinstance(t, bool) for t in whens):
                raise ValueError("timeline(spacing='value') needs a NUMERIC `when` per event "
                                 "(e.g. 1979, 2024.5) — got " + repr(whens))
            # end-inset by the same rule spaced_centers uses, so end captions stay co-centered
            pad = max(0.0, label_w / 2.0 - (x - 0.05),
                      label_w / 2.0 - ((sw - 0.05) - (x + w)))
            pad = min(pad, w / 2.0 - 0.3)
            ax0, axw = x + pad, w - 2 * pad
            X, _draw = axis_scale(ax0, axw, min(whens), max(whens))
            centers = [X(t) for t in whens]
        else:
            centers, ax0, axw = spaced_centers(x, w, n, label_w=label_w, total_w=sw)
        # never silent overlap: same-side adjacent captions must clear label_w (fail loudly)
        if n > 1:
            groups = ([centers[0::2], centers[1::2]] if polarity == "alternate" else [centers])
            steps = [b - a for g in groups for a, b in zip(sorted(g), sorted(g)[1:])]
            min_step = min(steps) if steps else None
            if min_step is not None and min_step < label_w - 1e-9:
                raise ValueError(
                    f"timeline(): adjacent same-side captions land {min_step:.2f}in apart but each "
                    f"caption box is {label_w:.2f}in wide — they would overlap. "
                    + ("Use polarity='alternate' (doubles the same-side step), widen w, cut events, "
                       "or lower label_w." if polarity == "below" else
                       "Widen w, cut events, lower label_w, or switch to dot_strip() — its label "
                       "engine nudges labels with leader ticks and cannot collide."))
        _skin_rule(slide, (ax0, ay), (ax0 + axw, ay), color=axis_c, width=1.7,
                   legacy=lambda: box(slide, ax0, ay - 0.012, axw, 0.024, fill=axis_c))
        for i, ev in enumerate(events):
            ex = centers[i] if n > 1 else (x + w / 2)
            when, title = ev[0], ev[1]; cap = ev[2] if len(ev) > 2 else ""
            em = (highlight is None or i == highlight)
            dc = accent if em else axis_c            # DOT/graphic colour — may de-emphasise to grey
            tc = accent if em else MUTE              # DATE TEXT colour — floors at MUTE (6:1) so a
            _skin_marker(slide, ex, ay, 0.18, None, fill=dc, ink=dc, size=10, active=em,   # dimmed date stays legible
                         legacy=lambda ex=ex, dc=dc: box(slide, ex - 0.09, ay - 0.09, 0.18, 0.18, fill=dc, round=True, r=0.09))
            wf = _skin_number_face(when, None); wrun = (str(when), 13, tc, True, False) + ((wf,) if wf else ())
            above = (polarity == "alternate" and i % 2 == 1)
            if above:                                     # mirrored stack: when nearest the dot
                text(slide, _lx(ex, label_w), ay - 0.48, label_w, 0.3, [[wrun]], align=PP_ALIGN.CENTER, space_after=0)
                text(slide, _lx(ex, label_w), ay - 0.80, label_w, 0.3, [[(title, 12, ink, True, False)]], align=PP_ALIGN.CENTER, space_after=0)
                if cap:
                    text(slide, _lx(ex, label_w + 0.2), ay - 1.30, label_w + 0.2, 0.5, [[(cap, 10.5, MUTE, False, False)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM, space_after=0)
            else:
                text(slide, _lx(ex, label_w), ay + 0.18, label_w, 0.3, [[wrun]], align=PP_ALIGN.CENTER, space_after=0)
                text(slide, _lx(ex, label_w), ay + 0.5, label_w, 0.3, [[(title, 12, ink, True, False)]], align=PP_ALIGN.CENTER, space_after=0)
                if cap:
                    text(slide, _lx(ex, label_w + 0.2), ay + 0.78, label_w + 0.2, 0.5, [[(cap, 10.5, MUTE, False, False)]], align=PP_ALIGN.CENTER, space_after=0)
    else:
        ax = x + 0.12
        _skin_rule(slide, (ax, y), (ax, y + h), color=axis_c, width=1.7,
                   legacy=lambda: box(slide, ax - 0.012, y, 0.024, h, fill=axis_c))
        step = h / max(1, n)
        for i, ev in enumerate(events):
            ey = y + i * step + 0.1
            when, title = ev[0], ev[1]; cap = ev[2] if len(ev) > 2 else ""
            em = (highlight is None or i == highlight)
            dc = accent if em else axis_c; tc = accent if em else MUTE   # dot may grey; date text floors at MUTE
            _skin_marker(slide, ax, ey, 0.18, None, fill=dc, ink=dc, size=10, active=em,
                         legacy=lambda ey=ey, dc=dc: box(slide, ax - 0.09, ey - 0.09, 0.18, 0.18, fill=dc, round=True, r=0.09))
            wf = _skin_number_face(when, None)
            text(slide, ax + 0.35, ey - 0.16, w - 0.5, 0.3, [[(str(when) + "  ", 13, tc, True, False) + ((wf,) if wf else ()), (title, 13, ink, True, False)]], space_after=0)
            if cap:
                text(slide, ax + 0.35, ey + 0.16, w - 0.5, 0.4, [[(cap, 10.5, MUTE, False, False)]], space_after=0)
    if orientation == "h" and polarity == "alternate":
        return y + 2.7                                    # ay + 1.35 (the below-side extent)
    return y + (h if orientation == "v" else 1.4)


def dot_strip(slide, x, y, w, points, lo, hi, *, label_w=None, stagger="auto",
              accent=MAGENTA, ink=DEEP, axis_c=None,
              highlight=None, unit="", size=11, dot_r=0.07, font=None):
    """N labelled points on ONE shared value axis — "where everyone sits on one scale"
    (benchmark scores, cost/latency positions, maturity ratings) with **anti-collision labels
    by construction**. The editable native form for a labelled 1-D dot plot: reach for it
    before ``native_bubble`` (no per-point text) or a hand-rolled row of dots.

    ``dot_strip(slide, x, y, w, points, lo, hi, *, label_w=None, stagger='auto',
    accent=MAGENTA, ink=DEEP, axis_c=<muted gray>, highlight=None, unit='', size=11,
    dot_r=0.07, font=None)`` — ``points = [(label, value), ...]``; ``lo``/``hi`` fix the axis
    (pad ~10%); ``highlight`` = index of the ONE emphasised point (its dot + value keep
    ``accent``, the rest mute to ``axis_c``/ink); ``unit`` suffixes every value. Value→x runs
    through the shared ``axis_scale`` mapper. Returns the bottom y (budget ~1.0in tall).

    LABEL ENGINE (deterministic, collision-impossible for ARBITRARY value distributions):
    each point carries one line "label value" whose width is **measured from real glyph ink**
    (``label_w`` overrides the measurement with a fixed width — rarely needed). ``stagger=``
      'auto'      — one row above the axis when every neighbour clears; else alternate
                    above/below in value order; a dense CLUSTER that defeats alternation too
                    is NUDGED along x to the measured minimum separation (0.08in) with a thin
                    leader tick joining each nudged label to its dot;
      'none'      — force the single row (still nudges rather than collides);
      'alternate' — force the whipsaw (ditto).
    End labels are CLAMPED on-canvas (the ``spaced_centers`` end-inset guarantee, applied to
    measured widths), and if the labels physically cannot fit on the canvas at all the call
    raises ``ValueError`` — fail loudly, never silent overlap."""
    axis_c = axis_c if axis_c is not None else _th("axis", RGBColor(0x9A, 0xA0, 0xAE))
    if stagger not in ("auto", "none", "alternate"):
        raise ValueError("dot_strip(): stagger must be 'auto', 'none', or 'alternate'")
    if not points:
        raise ValueError("dot_strip() needs at least one (label, value) point")
    sw, _sh = _slide_size(slide)
    ay = y + 0.5
    X, draw_axis = axis_scale(x, w, lo, hi)
    draw_axis(slide, ay, color=axis_c)
    fmt = _numlabel
    meta = []                                             # value-sorted layout records
    for i in sorted(range(len(points)), key=lambda k: float(points[k][1])):
        label, v = str(points[i][0]), points[i][1]
        val = fmt(v) + ((" " + unit) if unit else "")
        mruns = ([(label + "  ", False)] if label else []) + [(val, True)]
        wi = (label_w if label_w is not None else _natural_width_in(mruns, size, font)) + 0.06
        meta.append({"i": i, "cx": X(v), "w": wi, "label": label, "val": val})
    GAP, LO, HI = 0.08, 0.05, sw - 0.05

    def _clears(items):
        return all(b["cx"] - a["cx"] >= (a["w"] + b["w"]) / 2 + GAP
                   for a, b in zip(items, items[1:]))

    def _solve(items):
        """1-D anti-collision sweep: desired centre = the dot's x; a forward pass enforces the
        measured min separation, a backward pass pulls the row back on-canvas. Deterministic;
        raises only when the row genuinely cannot fit between the canvas margins."""
        if sum(it["w"] for it in items) + GAP * (len(items) - 1) > (HI - LO) + 1e-9:
            raise ValueError(f"dot_strip(): {len(items)} labels need "
                             f"{sum(it['w'] for it in items) + GAP * (len(items) - 1):.1f}in on one "
                             f"side but only {HI - LO:.1f}in of canvas exists — cut points, shorten "
                             f"labels, or lower size")
        pos = []
        for k, it in enumerate(items):
            p = max(it["cx"], LO + it["w"] / 2)
            if pos:
                p = max(p, pos[-1] + (items[k - 1]["w"] + it["w"]) / 2 + GAP)
            pos.append(p)
        if pos[-1] > HI - items[-1]["w"] / 2:             # pull back inside the right margin
            pos[-1] = HI - items[-1]["w"] / 2
            for k in range(len(pos) - 2, -1, -1):
                pos[k] = min(pos[k], pos[k + 1] - (items[k]["w"] + items[k + 1]["w"]) / 2 - GAP)
        return pos

    if stagger == "none" or (stagger == "auto" and _clears(meta)):
        rows_ = [meta, []]
    else:
        rows_ = [meta[0::2], meta[1::2]]
    for items, row_y, is_above in ((rows_[0], ay - 0.46, True), (rows_[1], ay + 0.18, False)):
        if not items:
            continue
        for it, px in zip(items, _solve(items)):
            em = (highlight is None or it["i"] == highlight)
            dc = accent if em else axis_c
            box(slide, it["cx"] - dot_r, ay - dot_r, 2 * dot_r, 2 * dot_r, fill=dc, round=True, r=dot_r)
            if abs(px - it["cx"]) > 0.04:                 # nudged → leader tick from dot to label
                connector(slide, (it["cx"], ay + (-dot_r if is_above else dot_r)),
                          (px, ay + (-0.20 if is_above else 0.20)),
                          color=axis_c, width=1.0, arrow=False)
            runs = ([(it["label"] + "  ", size, ink, False, False, font)] if it["label"] else [])
            runs.append((it["val"], size, (accent if em else ink), True, False, font))
            text(slide, px - it["w"] / 2 - 0.02, row_y, it["w"] + 0.04, 0.28, [runs],
                 align=PP_ALIGN.CENTER, space_after=0)
    return y + 1.0


def image_tab(slide, x, y, text_str, *, color=DEEP, tcolor=WHITE, size=10.5):
    """A small solid corner label-tab that belongs to a photo (EXTERIOR / BEFORE / 第一). Place at
    the image's corner so the label reads as part of it, not floating beside it."""
    wpt = 0.16 + 0.085 * len(text_str)
    box(slide, x, y, wpt, 0.32, fill=color)
    text(slide, x, y, wpt, 0.32, [[(text_str.upper(), size, tcolor, True, False)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)


def before_after(slide, x, y, w, h, img_a, img_b, label_a="BEFORE", label_b="AFTER", *,
                 accent=MAGENTA, gap=0.7):
    """Two equal image cards with corner label-tabs and a connecting accent arrow — for old↔new /
    v1↔v2 / renovation comparisons (exactly two)."""
    cw = (w - gap) / 2
    picture(slide, img_a, x, y, cw, h, fit="cover"); image_tab(slide, x + 0.12, y + 0.12, label_a, color=accent)
    picture(slide, img_b, x + cw + gap, y, cw, h, fit="cover"); image_tab(slide, x + cw + gap + 0.12, y + 0.12, label_b, color=accent)
    arrow(slide, x + cw + 0.08, y + h / 2 - 0.13, gap - 0.16, 0.26, color=accent)


def photo_triptych(slide, imgs, *, x=0.0, y=1.1, w=None, h=4.4, scrim=False):
    """Three full-height image columns as one hero band (zero gutter). For one subject with several
    strong views / a 'scale & grandeur' message. Optional bottom scrim for an overlaid caption."""
    if w is None:
        sw, _ = _slide_size(slide); w = sw - 2 * x if x else sw
    cw = w / 3
    for i, im in enumerate(imgs[:3]):
        picture(slide, im, x + i * cw, y, cw, h, fit="cover")
    if scrim:
        scrim_overlay(slide, x, y + h - 1.4, w, 1.4, stops=((0.0, 0.0), (1.0, 0.7)), angle=90)


def corner_frame(slide, *, corners=("tl", "br"), color=MAGENTA, length=0.9, weight=0.04, inset=0.5):
    """Decorative L-corner brackets to frame a sparse closing/quote slide so it reads as composed,
    not unfinished. Use on one slide, not throughout."""
    sw, sh = _slide_size(slide)
    for c in corners:
        if c == "tl":   px, py, hx, vy = inset, inset, inset, inset
        elif c == "tr": px, py, hx, vy = sw - inset, inset, sw - inset - length, inset
        elif c == "bl": px, py, hx, vy = inset, sh - inset, inset, sh - inset - length
        else:           px, py, hx, vy = sw - inset, sh - inset, sw - inset - length, sh - inset - length
        box(slide, hx, py - weight / 2, length, weight, fill=color)   # horizontal arm
        box(slide, px - weight / 2, vy, weight, length, fill=color)   # vertical arm


def accent_one(items, featured_idx, accent, neutral=RGBColor(0xC2, 0xC6, 0xD2)):
    """One-accent discipline as a list: return a colour per item with ONLY `featured_idx` in the
    accent and every other item on `neutral`. Pass to chips/cards/series so the eye goes to the
    one thing that matters (the Swiss/data decks' restraint). Featured=None → all neutral."""
    return [accent if (featured_idx is not None and i == featured_idx) else neutral for i in range(len(items))]


# ================================== publication templates · editorial chrome · self-demo · texture
def _set_spc(shape, pts):
    """Letter-spacing (tracking) in points on every run of a textbox — for tracked caps eyebrows."""
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            r._r.get_or_add_rPr().set("spc", str(int(pts * 100)))
    return shape


def part_eyebrow(slide, x, y, text_str, *, w=6.0, color=MUTE, font=None, size=11, track=1.5):
    """A small TRACKED caps eyebrow in the chrome (usually mono) font — the editorial/technical
    'part label'. Route every kicker/eyebrow through one chrome font for a quiet signature.
    ``font`` resolves to the CURRENT module ``MONO`` at call time, so reassigning ``deckkit.MONO``
    re-themes it (a def-time default would freeze the import-time value → Consolas tofu).
    The default ``w`` is CLAMPED to the actual canvas so the box never extends off a narrow
    (portrait/story) deck — on the standard 16:9 canvas the clamp never engages."""
    font = font or MONO
    sw, _sh = _slide_size(slide)
    w = min(w, max(0.5, sw - x - 0.05))
    tb = text(slide, x, y, w, 0.3, [[(text_str.upper(), size, color, True, False, font)]], space_after=0)
    return _set_spc(tb, track)


def page_marker(slide, page, total=None, *, font=None, color=MUTE, size=9):
    """A tiny mono page marker at bottom-right ('03 / 14') — chrome, not content. ``font`` resolves
    to the current ``MONO`` at call time (reassigning ``deckkit.MONO`` re-themes it)."""
    font = font or MONO
    sw, sh = _slide_size(slide)
    label = f"{int(page):02d} / {int(total):02d}" if total else f"{int(page):02d}"
    text(slide, sw - 1.6, sh - 0.42, 1.2, 0.3, [[(label, size, color, True, False, font)]],
         align=PP_ALIGN.RIGHT, space_after=0)


# ---- navigation: a long deck has to be NAVIGABLE live, not just readable in order ------------
# A defense, a committee meeting or a board readout is answered from its APPENDIX, and until these
# existed this library could not make a deck jump: `grep hlinkClick` found the string only in an
# XML-ordering comment. So a prepared backup slide could only be reached by arrowing past every
# slide between here and there, in front of the room — which is why people stop preparing them.
_LINK_SCHEMES = ("http://", "https://", "mailto:", "doi:")


def _serialize_part(root):
    """An edited theme element back to the bytes python-pptx will write into the .pptx."""
    from lxml import etree
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def set_link_color(obj, color):
    """Give the DECK its own hyperlink colour, instead of the renderer's default blue-and-underline.

    🔴 MEASURED, on a rendered reference list. A linked run carries an explicit `<a:solidFill>` —
    and LibreOffice (and PowerPoint) still paint it in the THEME's `<a:hlink>` colour, so a
    references page came out with two visual treatments: the entries that happened to have a DOI in
    bright blue, the ones that did not in the deck's ink. The run's own fill cannot win that fight;
    the theme is where a link's colour lives, so that is what this sets.

    Deck-wide by design and by necessity (there is one theme): call it once, beside `set_palette`.
    `obj` is a Presentation or any slide from it.

        dk.set_link_color(prs, dk.DEEP)     # links in the deck's ink, not in Word-blue
    """
    rgb = _as_rgb(color)
    pkg = getattr(getattr(obj, "part", None), "package", None) or getattr(obj, "part", None)
    if pkg is None:
        raise ValueError("set_link_color(): pass the Presentation or one of its slides")
    n = 0
    for part in pkg.iter_parts():
        if "theme" not in str(getattr(part, "partname", "")):
            continue
        # python-pptx keeps a theme as an opaque `Part` (bytes), not a parsed element — so this
        # parses, edits and writes the blob back rather than mutating a live tree.
        try:
            root = parse_xml(part.blob)
        except Exception:
            continue
        hit = 0
        for tag in ("a:hlink", "a:folHlink"):
            for el in root.findall(".//" + qn("a:clrScheme") + "/" + qn(tag)):
                for child in list(el):
                    el.remove(child)
                el.append(parse_xml('<a:srgbClr %s val="%02X%02X%02X"/>'
                                    % (nsdecls("a"), rgb[0], rgb[1], rgb[2])))
                hit += 1
        if hit:
            part._blob = _serialize_part(root)
            n += hit
    if not n:
        raise ValueError("set_link_color(): this deck has no theme colour scheme to set — it was "
                         "not built from a template that carries one")
    return n


def link(obj, target):
    """Make a SHAPE jump to another slide, or a shape/run open a URL. Returns `obj`.

    `target` is a slide object (an in-deck jump, written as a real PowerPoint slide action) or a
    string URL. A run can carry a URL but not a slide jump — PowerPoint has no run-level jump — and
    asking for one says so rather than silently doing nothing.

    🔴 The URL is checked against a scheme allowlist. A link target can arrive from the material the
    deck was built from, which is untrusted input, and `javascript:` / `file:` / `data:` in a
    delivered deck is someone else's machine, not a citation.
    """
    if isinstance(target, str):
        url = target.strip()
        if not any(url.lower().startswith(s) for s in _LINK_SCHEMES):
            raise ValueError("link(): %r is not an allowed link target — use %s. A deck's links "
                             "come from its material, and that material is untrusted."
                             % (url[:40], ", ".join(_LINK_SCHEMES)))
        if hasattr(obj, "hyperlink") and not hasattr(obj, "click_action"):
            obj.hyperlink.address = url                 # a text run
        else:
            obj.click_action.hyperlink.address = url
        return obj
    try:
        obj.click_action.target_slide = target
    except AttributeError:
        raise ValueError("link(): a slide JUMP has to hang off a shape, not a text run — pass the "
                         "shape (a chip, a row, a box), or link the run to a URL instead")
    return obj


def agenda(slide, x, y, w, items, *, active=None, targets=None, numeral_style="pad2", accent=None,
           ink=None, muted=None, row_h=0.52, gap=0.1, rule=True, font=None, chrome=None):
    """The deck's MAP: a numbered contents page, optionally a live jump table.

    `items` = ["Where we were", "What changed", …]. `active` accents one row, so the same helper is
    the section-progress page a long deck repeats between parts. `targets` = the slides each row
    jumps to (`link`), which is what makes an agenda usable while presenting rather than decorative.

    Returns the bottom y, like every other stacked form here.
    """
    accent = _as_rgb(accent) if accent is not None else MAGENTA
    ink = _as_rgb(ink) if ink is not None else DEEP
    page = GROUND if GROUND is not None else WHITE      # GROUND is None until set_ground()
    muted = _as_rgb(muted) if muted is not None else _on_surface(_blend(ink, page, 0.45), page)   # dimmed, still read
    face = font or FONT
    chrome_face = chrome or MONO
    if targets is not None and len(targets) != len(items):
        raise ValueError("agenda(): %d items but %d targets — one target per row, or none at all; "
                         "a half-wired contents page is the one that fails live"
                         % (len(items), len(targets)))
    cur = y
    for i, item in enumerate(items):
        on = (active is not None and i == active)
        num = ("%02d" % (i + 1)) if numeral_style == "pad2" else (
            cjk_numeral(i + 1) if numeral_style == "cjk" else str(i + 1))
        row = box(slide, x, cur, w, row_h, fill=None, line=None)
        text(slide, x, cur + 0.04, 0.6, row_h - 0.08,
             [[(num, 11, accent if on else muted, True, False, _skin_number_face(num, chrome_face))]], space_after=0)
        text(slide, x + 0.72, cur + 0.02, w - 0.82, row_h - 0.04,
             [[(str(item), 16 if on else 15, ink if on else muted, on, False, face)]], space_after=0)
        if on and rule:
            _skin_rule(slide, (x, cur + row_h - 0.01), (x + min(w, 1.2), cur + row_h - 0.01), color=accent, width=1.6,
                       legacy=lambda cur=cur: hrule(slide, x, cur + row_h - 0.02, min(w, 1.2), color=accent, weight=0.022))
        if targets is not None:
            link(row, targets[i])
        cur += row_h + gap
    return cur - gap


def _chip_caption_width(caption, size_pt, face):
    """One unwrapped line's width, with CJK glyphs credited to their OWN metrics.

    `_natural_width_in` measures the whole string in one face. A chip's caption is chrome, so that
    face is MONO — a Latin face — and 返回目录 measured 0.50in there, the same as "Back": four
    full-width glyphs priced as four narrow ones. The rule that fixes it needs no installed font,
    because it is typographic rather than empirical: a CJK glyph is full-width, i.e. exactly 1em.
    This is the same failure `_measuring_face` documents for body text (Chinese measured with Latin
    metrics reads ~54% of its true width), at the one place a fixed-size chip cannot absorb it.
    """
    cjk = sum(1 for ch in caption if _has_cjk(ch))
    rest = "".join(ch for ch in caption if not _has_cjk(ch))
    return _natural_width_in([(rest, False)], size_pt, face) + cjk * size_pt / 72.0


def back_link(slide, target, *, label="Back", x=None, y=None, w=None, h=0.34, size=10, accent=None,
              ink=None, font=None):
    """A small linked chip that returns to `target` — the other half of a jump.

    A backup slide you can reach and cannot leave is worse than one you never jumped to: the room
    watches you arrow backwards. Defaults to the bottom-left corner, inside the margin.

    🔴 The width is MEASURED from the label, never assumed. Built with a fixed 1.25in pill, "Back to
    agenda" wrapped to a second line that hung straight through the chip's own bottom edge — the
    library's own rule (measure or anchor, never hand-pick a size) applied to itself. The
    measurement is SCRIPT-AWARE (`_chip_caption_width`): a CJK glyph is full-width, so 返回目录
    measured exactly like "Back" until it was credited at 1em per character.

    A label too long for its chip — or for the canvas — RAISES rather than being clamped: the
    caption is set unwrapped, so a clamped chip runs its text off the slide instead of saying so.
    """
    accent = _as_rgb(accent) if accent is not None else MAGENTA
    ink = _as_rgb(ink) if ink is not None else DEEP
    _sw, _sh = _slide_size(slide)
    face = font or MONO
    caption = "\u2190 " + str(label)
    pad = max(0.18, h * 0.5)                          # the rounded ends eat the corners
    natural = _chip_caption_width(caption, size, face)
    if _font_substituted(face):
        # 🔴 Measured in a STAND-IN, so the number is not the renderer's. On this machine, with the
        # shipped MONO ('Consolas', absent from macOS): deckkit measured 3.10in and LibreOffice
        # rendered 3.58in — 15% wider — and the label wrapped through the chip's own bottom edge.
        # The same caption in a face that DOES resolve measured 2.53 against 2.50 rendered, i.e. 1%.
        # So the slack is the substitution's, not the formula's, and check_fonts_resolve reports the
        # underlying condition at the gate.
        natural *= 1.20
    room = _sw - 2 * GUTTER
    if w is None:
        w = min(room, natural + 2 * pad)
    if natural + 2 * pad > w + 1e-6:
        raise ValueError("back_link(): %r needs %.2fin at %gpt and the chip is %.2fin — the caption "
                         "is set unwrapped, so it would run out through the chip and off the slide. "
                         "Shorten the label (a back link is a chip, not a sentence)%s."
                         % (label, natural + 2 * pad, size, w,
                            "" if w < room - 1e-6 else " — %.2fin is the whole canvas" % room))
    x = GUTTER if x is None else x
    y = (_sh - GUTTER - h) if y is None else y
    page = GROUND if GROUND is not None else WHITE
    chip_shape = box(slide, x, y, w, h, fill=None, line=_blend(ink, page, 0.6), line_w=0.8,
                     round=True, r=h / 2)
    text(slide, x, y + 0.04, w, h - 0.08,
         [[(caption, size, accent, False, False, face)]],
         align=PP_ALIGN.CENTER, space_after=0, wrap=False)
    return link(chip_shape, target)


def cover(slide, title, *, issue_label=None, subtitle=None, mode_caption=None, x=0.7, y=None,
          accent=MAGENTA, ink=DEEP, bg=None, display=None, chrome=None, caption_c=None, rule=True):
    """A publication-style COVER (issue label + big display title + accent rule + subtitle + a
    date/mode caption) designed to be mirrored by colophon() as a bookend. Stronger than a plain
    title slide for editorial/report/zine decks. A long title is auto-fit and MEASURED so the
    accent rule + subtitle flow below its real bottom (never bisecting a 2-3-line title). On a
    DARK cover (a light ``ink``), the bottom caption auto-switches to a legible muted grey; pass
    ``caption_c`` to force it. ``chrome`` resolves to the current ``MONO`` at call time."""
    chrome = chrome or MONO
    sw, sh = _slide_size(slide)
    if bg is not None:
        box(slide, 0, 0, sw, sh, fill=bg)
    yy = (sh / 2 - 1.1) if y is None else y
    if issue_label:
        part_eyebrow(slide, x + 0.02, yy - 0.5, issue_label, color=accent, font=chrome)
    tw = sw - 2 * x
    tsz = fit_text_size([(title, True)], tw, 1.4, 46, font=display, min_size=30)   # cap runaway titles
    n = measure_lines([(title, True)], tsz, tw, font=display)
    lh = tsz / 72.0 * 1.2
    text(slide, x, yy, tw, max(1.4, n * lh), [[(title, tsz, ink, True, False, display)]],
         space_after=2, line_spacing=1.0)
    rule_y = max(yy + 1.5, yy + n * lh + 0.14)          # floor keeps 1-2 line covers byte-identical
    if rule:
        box(slide, x + 0.02, rule_y, 1.4, 0.06, fill=accent)
    if subtitle:
        text(slide, x, rule_y + 0.20, tw, 0.5, [[(subtitle, 16, ink, False, False)]], space_after=0)
    if mode_caption:
        mc = caption_c if caption_c is not None else (
            RGBColor(0x8A, 0x93, 0xA6) if contrast_ratio(ink, WHITE) < 3.0 else MUTE)
        part_eyebrow(slide, x + 0.02, sh - 0.7, mode_caption, color=mc, font=chrome)


def colophon(slide, tagline, *, credits=None, tooling=None, x=0.7, accent=MAGENTA, ink=DEEP,
             bg=None, display=None, chrome=None, credits_label="credits", tooling_label="made with",
             tooling_c=None):
    """A closing COLOPHON mirroring the cover: a payoff tagline + small mono credits/tooling. A
    stronger close than 'Thanks'; the credits slot doubles as a research deck's sources note.
    `credits`/`tooling` may be a string or a list (joined with ' · '). A wrapped tagline is
    MEASURED so the rule + credits flow below it. Pass ``credits_label``/``tooling_label`` to
    translate the chrome captions on a non-English deck (推荐/团队/制作). On a dark closing (light
    ``ink``) the tooling line auto-switches to a legible muted grey; ``tooling_c`` forces it."""
    chrome = chrome or MONO
    if isinstance(credits, (list, tuple)):
        credits = " · ".join(map(str, credits))
    if isinstance(tooling, (list, tuple)):
        tooling = " · ".join(map(str, tooling))
    sw, sh = _slide_size(slide)
    if bg is not None:
        box(slide, 0, 0, sw, sh, fill=bg)
    yy = sh / 2 - 0.9
    tw = sw - 2 * x
    n = measure_lines([(tagline, True)], 40, tw, font=display)
    lh = 40 / 72.0 * 1.2
    text(slide, x, yy, tw, max(1.4, n * lh), [[(tagline, 40, ink, True, False, display)]],
         space_after=2, line_spacing=1.0)
    rule_y = max(yy + 1.4, yy + n * lh + 0.12)          # floor keeps the one-line close byte-identical
    box(slide, x + 0.02, rule_y, 1.4, 0.06, fill=accent)
    cy = rule_y + 0.32
    tc = tooling_c if tooling_c is not None else (
        RGBColor(0x8A, 0x93, 0xA6) if contrast_ratio(ink, WHITE) < 3.0 else MUTE)
    if credits:
        part_eyebrow(slide, x + 0.02, cy, credits_label, color=accent, font=chrome)
        text(slide, x, cy + 0.28, tw, 0.6, [[(credits, 12, ink, False, False, chrome)]], space_after=0)
        cy += 0.92
    if tooling:
        part_eyebrow(slide, x + 0.02, cy, tooling_label, color=accent, font=chrome)
        text(slide, x, cy + 0.28, tw, 0.4, [[(tooling, 11, tc, False, False, chrome)]], space_after=0)


def sources_page(slide, sources, *, title="Sources", cols=2, x=0.7, y=1.4, accent=MAGENTA, ink=DEEP, chrome=None, rule=True):
    """Render references as mono numbered columns under an accent header — a research deck's
    colophon / a credible 'where this came from' close. ``chrome`` resolves to the current
    ``MONO`` at call time. ``rule=False`` suppresses the accent hairline under the title."""
    chrome = chrome or MONO
    sw, sh = _slide_size(slide)
    part_eyebrow(slide, x, 0.6, title, color=accent, font=chrome, size=13)
    if rule:
        box(slide, x, 1.02, 1.2, 0.05, fill=accent)
    w = (sw - 2 * x - 0.4 * (cols - 1)) / cols
    per = (len(sources) + cols - 1) // cols
    for ci in range(cols):
        cx = x + ci * (w + 0.4); cy = y
        for i in range(ci * per, min((ci + 1) * per, len(sources))):
            text(slide, cx, cy, w, 0.5, [[(f"{i+1:02d}  ", 9, accent, True, False, chrome),
                                          (sources[i], 9, ink, False, False, chrome)]], space_after=0, line_spacing=1.1)
            cy += 0.46


SOURCE_TAG = "deckkit-source"


def source_note(slide, sources, *, as_of=None, label="Source", x=None, y=None, w=None,
                size=8.5, ink=None, font=None, sep="  ·  ", align=None):
    """The PROVENANCE LINE for one slide — where THIS slide's numbers came from, on the slide.

    `sources_page` is a colophon: it defends the deck. This defends the SLIDE, which is the unit
    that actually travels -- screenshotted into a chat, pasted into a memo, shown out of order.
    A chart whose source lives 14 pages away is unsourced at the moment anyone doubts it, and
    "where's this from?" from the floor is the question that ends a briefing badly.

    DEFAULT ON for the `briefing` density register and for any slide carrying numbers a reader
    could act on; skip it on concept/section slides that assert nothing. `sources` is a string or
    a list (joined with `sep`); `as_of` appends the data date -- pass it whenever a number moves
    with time, since a stale figure with no date reads as a current one.

    Sits in the bottom band and automatically lifts clear of anything already there (a `footer`
    tag, a caption), so it can be called last without geometry bookkeeping. Returns the y used.

    Set `label=""` for a bare line, or `label="来源"` on a Chinese deck.

    On a PRESENTED deck keep it to ONE line — the source and its date. Method notes, caveats and
    "this page does not estimate X" go in the speaker notes (the lint counts notes as provenance)
    or on the sources page; a two-line grey footer on every page is clutter the room cannot read.
    """
    size = _fl(size)                                # never below the active language's type floor
    sw, sh = _slide_size(slide)
    fnt = font or FONT
    ink_c = ink if ink is not None else MUTE
    if isinstance(sources, str):
        sources = [sources]
    body = sep.join(str(s).strip() for s in sources if str(s).strip())
    if not body:
        raise ValueError("source_note(): no source text — an empty provenance line is worse than "
                         "none, it looks sourced")
    if as_of:
        body = f"{body}{sep}as of {as_of}" if label else f"{body}{sep}{as_of}"
    runs = ([(f"{label}: ", size, ink_c, True, False, fnt)] if label else []) + \
           [(body, size, ink_c, False, False, fnt)]
    lx = 0.62 if x is None else x
    lw = (sw - lx - 0.55) if w is None else w
    h = max(0.24, size / 54.0 + 0.10)
    if y is None:
        yy = sh - 0.30 - h
        for _ in range(4):                       # lift clear of the footer / caption band
            clash = False
            for sh_ in slide.shapes:
                if not getattr(sh_, "has_text_frame", False) or not sh_.text_frame.text.strip():
                    continue
                top = sh_.top / 914400.0
                bot = top + sh_.height / 914400.0
                if bot > yy - 0.02 and top < yy + h + 0.02:
                    clash = True
                    break
            if not clash:
                break
            yy -= h + 0.06
    else:
        yy = y
    tb = text(slide, lx, yy, lw, h, [runs], space_after=0,
              align=align if align is not None else PP_ALIGN.LEFT)
    # Tag it with its measured line count: on a PRESENTED deck the lint asks for ONE line (source + date) and
    # sends method notes and caveats to the speaker notes, which it already counts as provenance.
    try:
        nl = measure_lines([(r[0], r[3]) for r in runs], size, lw, font=fnt)
        tb.name = "%s:%d" % (SOURCE_TAG, nl)
    except Exception:
        pass
    return yy


def venn(slide, x, y, w, h, sets, *, zones=None, accents=None, ink=None, mute=None,
         label_size=13, zone_size=10.5, font=None, alpha=0.30, overlap=0.62, outline=True):
    """OVERLAP between 2 or 3 groups — what is shared, what is only one group's.

    `sets` = 2 or 3 set names. `zones` labels the regions, keyed by the 1-based indices of the sets
    that region belongs to: `{"1": "只有旧系统", "12": "两边都要", "123": "全部满足"}`. Any key may
    be omitted. The classic use is the *sweet spot*: the small centre region is the argument.

    **The circles are equal and schematic — area encodes NOTHING.** That is deliberate, not a
    shortcut: area-proportional Venns are impossible to draw exactly for most 3-set data, so a
    scaled-looking one would assert magnitudes it cannot honour. If you have counts, put them in the
    `zones` text, where they read as labels rather than as areas. If the sizes ARE the story, a Venn
    is the wrong form — use `segmented_bar` or `stat_row`.

    Zone label positions are **derived**, not tuned: for each region the label lands on the point
    furthest inside it (max distance to every circle edge), so a label can never drift into a
    neighbouring region when `overlap` changes. `overlap` (0.3–0.9) sets how far the circles sit
    from the shared centre — lower overlaps more. `alpha` is the fill translucency, which is what
    makes an intersection read as an intersection.

    Returns {"centers": [(cx, cy, r), ...], "zones": {key: (x, y)}} in inches.
    """
    import math
    acc = list(accents or ACCENTS)
    ink_c = ink if ink is not None else DEEP
    mute_c = mute if mute is not None else MUTE
    fnt = font or FONT
    n = len(sets)
    if n not in (2, 3):
        raise ValueError(f"venn(): {n} sets. A Venn reads at 2 or 3; at 4+ the regions stop being "
                         f"visually findable — use eval_matrix (options x criteria) or heat_matrix")
    if not (0.3 <= overlap <= 0.9):
        raise ValueError(f"venn(): overlap={overlap} is outside 0.3–0.9; below that the circles "
                         f"separate and there is no intersection, above it they nearly coincide")

    # unit layout: circles of r=1 whose centres sit `d` from the shared origin
    d = overlap
    if n == 2:
        cen = [(-d, 0.0), (d, 0.0)]
    else:
        cen = [(math.cos(math.radians(a)) * d * 1.1547, math.sin(math.radians(a)) * d * 1.1547)
               for a in (90, 210, 330)]
    x0 = min(c[0] for c in cen) - 1.0
    x1 = max(c[0] for c in cen) + 1.0
    y0 = min(c[1] for c in cen) - 1.0
    y1 = max(c[1] for c in cen) + 1.0
    # reserve room for the OUTER set labels, then fit the figure in what is left
    pad_t = 0.30 if n == 3 else 0.0
    pad_b = 0.30
    fw, fh = w, h - pad_t - pad_b
    if fw <= 0.4 or fh <= 0.4:
        raise ValueError(f"venn(): {w:.2f}x{h:.2f}in leaves no room for the diagram plus its labels")
    k = min(fw / (x1 - x0), fh / (y1 - y0))
    r = k
    ox = x + (w - (x1 - x0) * k) / 2.0 - x0 * k
    oy = y + pad_t + (fh - (y1 - y0) * k) / 2.0 + y1 * k      # flip: unit +y is UP, slide +y is DOWN
    C = [(ox + cx * k, oy - cy * k, r) for cx, cy in cen]

    for i, (cx, cy, rr) in enumerate(C):
        col = acc[i % len(acc)]
        o = _flat(slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - rr), Inches(cy - rr),
                                         Inches(2 * rr), Inches(2 * rr)))
        _grad_fill(o, [(0.0, col, alpha), (1.0, col, alpha)])
        rv = _skin("rule")
        if outline and rv == "chalk":                   # the language's rule skin draws the outline
            o.line.fill.background()
            _n0 = len(slide.shapes)
            import native_art as _na
            _na.chalk_ellipse(slide, cx, cy, rr, rr, str(_as_rgbc(col)))
            _tag_new(slide, _n0, "rule", rv)
            overlap_intent(o, "a chalk outline is traced round this circle")
        elif outline:
            o.line.color.rgb = _as_rgb(col)
            o.line.width = Pt(0.75 if rv == "hairline" else 1.25)
            if rv == "dashed":
                from pptx.enum.dml import MSO_LINE_DASH_STYLE
                o.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            if rv != "solid":
                o.name = "{}rule:{}".format(SKIN_TAG, rv)
        else:
            o.line.fill.background()

    # zone anchors: the point furthest inside each region (max distance to EVERY circle edge)
    best = {}
    steps = 130
    for gi in range(steps + 1):
        for gj in range(steps + 1):
            px = x0 + (x1 - x0) * gi / steps
            py = y0 + (y1 - y0) * gj / steps
            dist = [math.hypot(px - cx, py - cy) for cx, cy in cen]
            key = "".join(str(i + 1) for i, dd in enumerate(dist) if dd <= 1.0)
            if not key:
                continue
            score = min(abs(dd - 1.0) for dd in dist)
            if score > best.get(key, (-1.0, 0, 0))[0]:
                best[key] = (score, px, py)
    anchors = {kk: (ox + pv[1] * k, oy - pv[2] * k) for kk, pv in best.items()}
    # Each region's usable BOX, not just its centre. A pair region is a thin lens: a text box sized
    # by a constant overflows it sideways into the neighbouring regions, which is how a Venn label
    # ends up sitting on top of the centre label. So walk out from the anchor along +/-x and +/-y
    # while still inside the same region, and let THAT be the box.
    def _region(px, py):
        dd = [math.hypot(px - cx, py - cy) for cx, cy in cen]
        return "".join(str(i + 1) for i, v in enumerate(dd) if v <= 1.0)

    extent = {}
    for kk, (_sc, px, py) in best.items():
        step = (x1 - x0) / steps
        half = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            reach = 0.0
            while reach < 2.2:
                if _region(px + dx * (reach + step), py + dy * (reach + step)) != kk:
                    break
                reach += step
            half.append(reach)
        hx = min(half[0], half[1])
        hy = min(half[2], half[3])
        # The independent reaches describe a CROSS, not a rectangle: a pair region is a lens, and the
        # corners of hx-by-hy poke out through its curved sides. Shrink jointly until all four
        # corners (and the edge midpoints, which a concave boundary can cut) are genuinely inside.
        for _ in range(24):
            pts = [(px + sx * hx, py + sy * hy) for sx in (-1, 1) for sy in (-1, 1)] + \
                  [(px + sx * hx, py) for sx in (-1, 1)] + [(px, py + sy * hy) for sy in (-1, 1)]
            if all(_region(qx, qy) == kk for qx, qy in pts):
                break
            hx *= 0.9
            hy *= 0.9
        extent[kk] = (hx * 2 * k * 0.94, hy * 2 * k * 0.94)

    for i, name in enumerate(sets):
        cx, cy, rr = C[i]
        # the set NAME goes outside its own circle, on the side facing away from the others
        vx = cx - sum(c[0] for c in C) / n
        vy = cy - sum(c[1] for c in C) / n
        m = math.hypot(vx, vy) or 1.0
        lx = cx + vx / m * (rr + 0.16)
        ly = cy + vy / m * (rr + 0.16)
        bw = min(1.9, max(0.9, w / 2.6))
        al = PP_ALIGN.CENTER
        if abs(vx) > abs(vy):
            al = PP_ALIGN.LEFT if vx > 0 else PP_ALIGN.RIGHT
            lx = lx - (0 if vx > 0 else bw)
            ly = ly - 0.14
        else:
            lx = lx - bw / 2
            ly = ly - (0.30 if vy > 0 else 0.0)
        # the region handed in is a promise: clamp the outer label inside it rather than letting a
        # bottom-left set label walk off the canvas (which the render lint catches as OVERFLOW)
        lx = min(max(lx, x), x + w - bw)
        ly = min(max(ly, y), y + h - 0.28)
        text(slide, lx, ly, bw, 0.28, [[(str(name), label_size, ink_c, True, False, fnt)]],
             align=al, anchor=MSO_ANCHOR.MIDDLE, space_after=0)

    for kk, lab in (zones or {}).items():
        key = "".join(sorted(str(kk)))
        if key not in anchors:
            raise ValueError(f"venn(): zone {kk!r} is not a region of a {n}-set diagram "
                             f"(regions here: {', '.join(sorted(anchors))})")
        ax_, ay_ = anchors[key]
        ew, eh = extent[key]
        # no floors here: a floor would let the box exceed the region again, which is the whole bug
        zw = min(ew, r * 1.7)
        zh = min(eh, 1.05)
        sz = fit_text_size([(str(lab), len(key) > 1)], zw, zh, zone_size, font=fnt, min_size=_fl(7.5))
        # fit_text_size returns the FLOOR when nothing fits, so re-measure AT the size actually used
        _lh = max(_LINT_LINE_H, 1.2 * CJK_LS) if _has_cjk(str(lab)) else _LINT_LINE_H
        need = _measure_lines([(str(lab), len(key) > 1)], sz, zw - TEXT_INSET_LR, font=fnt) * (sz / 72.0 * _lh)
        if need > zh + 0.004:
            raise ValueError(
                f"venn(): zone {kk!r} label {str(lab)[:24]!r} cannot fit its region "
                f"({zw:.2f}x{zh:.2f}in available) even at {_fl(7.5):g}pt. A Venn region is a lens, not a "
                f"card — shorten it to a word or two, lower `overlap` to widen the lenses, or move "
                f"the explanation to a takeaway_rail beside the diagram.")
        text(slide, ax_ - zw / 2, ay_ - zh / 2, zw, zh,
             [[(str(lab), sz, (ink_c if len(key) > 1 else mute_c), len(key) > 1, False, fnt)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0, line_spacing=1.0)
    return {"centers": C, "zones": anchors}


def specimen_card(slide, x, y, w, h, specimen, label, *, accent=MAGENTA, ink=DEEP, featured=False, serif=None):
    """A rule-on-top SPEC CARD with a giant specimen (a glyph 'Aa', a monogram, a number) as the
    hero — for comparing fonts / brands / metrics. The featured card's rule + specimen recolor to
    the accent. A lighter, more Swiss alternative to a boxed icon-card."""
    rc = accent if featured else RGBColor(0xDD, 0xDD, 0xDD)
    sc = accent if featured else ink
    box(slide, x, y, w, 0.06, fill=rc)                                  # top rule
    text(slide, x, y + 0.14, w, 0.3, [[(label.upper(), 11, MUTE, True, False)]], space_after=0)
    text(slide, x, y + 0.5, w, max(0.3, h - 0.6), [[(specimen, 64, sc, True, False, serif)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)


def wireframe_grid(slide, x, y, w, h, cells, *, cols=4, rows=3, highlight=None, line=None, ink=DEEP, accent=MAGENTA):
    """A SELF-DEMONSTRATING annotated wireframe — labeled outline cells over a cols×rows grid, for
    decks ABOUT layout/design/systems (show the scaffolding). cells = [(label, c0, cspan, r0, rspan)];
    `highlight` recolors one cell. Pair with spec_list() for the 'derived = base × n' math."""
    if cols < 1 or rows < 1:
        raise ValueError("wireframe_grid needs cols >= 1 and rows >= 1")
    ln = line or RGBColor(0xCC, 0xCC, 0xCC)
    cw = w / cols; ch = h / rows
    for i in range(cols + 1): box(slide, x + i * cw - 0.005, y, 0.01, h, fill=ln)
    for j in range(rows + 1): box(slide, x, y + j * ch - 0.005, w, 0.01, fill=ln)
    for k, (label, c0, cspan, r0, rspan) in enumerate(cells):
        cx = x + c0 * cw; cy = y + r0 * ch
        em = (highlight == k)
        box(slide, cx + 0.04, cy + 0.04, cspan * cw - 0.08, rspan * ch - 0.08,
            fill=None, line=accent if em else ink, line_w=2 if em else 1)
        text(slide, cx + 0.12, cy + 0.1, cspan * cw - 0.24, 0.3,
             [[(label.upper(), 10, accent if em else ink, True, False, MONO)]], space_after=0)


def spec_list(slide, x, y, lines, *, font=None, color=DEEP, size=12, gap=0.32):
    """Monospace 'derived = base × n' spec lines — pairs with wireframe_grid for a systems deck.
    ``font`` resolves to the current ``MONO`` at call time (reassigning ``deckkit.MONO`` re-themes it)."""
    font = font or MONO
    cy = y
    for ln in lines:
        text(slide, x, cy, 6.0, 0.3, [[(ln, size, color, False, False, font)]], space_after=0); cy += gap
    return cy


def photo_backdrop(slide, path, *, alt, panel="quiet", width=0.46, alpha=1.0, fill=None,
                   pad=0.34, credit=None, band=0.42):
    """A photo FULL-BLEED with the content on a near-opaque panel over the image's CALMEST region.

    THE FORM. A sourced photograph carrying a page, with the words on a solid block rather than
    floating on the picture. It is one of the three placements `image-generation.md` names for a
    content image (full-bleed background · side panel · inline figure), it was the only one with no
    component, and every part of it existed while the composition did not: `picture(fit="cover")`,
    `slide_background`, `scrim_overlay`, `photo_card`, `bottom_callout`. Hand-rolled, the same three
    things go wrong each time — the panel lands where the picture is busiest, the ink is chosen by
    eye against a photograph rather than against the panel, and the panel is made translucent enough
    to look elegant and too translucent to read.

    WHERE THE PANEL GOES IS MEASURED, not picked. `image_fx.quiet_region()` scores the image by
    local luminance variance and returns its calmest rectangle; the panel is snapped to the clean
    architectural shape nearest that region — a left band, a right band, or a lower band — so the
    words sit over the least informative part of the photograph and the subject stays visible.
    `panel="left"|"right"|"bottom"` overrides it, `panel="none"` returns the full safe rect for a
    page whose text sits directly on the picture (then YOU own the contrast).

    🔴 THE ALPHA FLOOR IS THE RULE, NOT A DEFAULT. SKILL.md's render self-check says a scrim only
    DIMS a bright line — it does not remove it — so text over image linework needs a near-opaque
    panel (alpha >= 0.88). Passing less raises here rather than shipping a page whose title has a
    balustrade running through it; for a deliberate gradient wash, `scrim_overlay` is the component
    that means that, and it says so in its own name.

    Returns `(x, y, w, h, ink)` — the content rect INSIDE the panel, and the ink colour resolved
    against the panel's own fill (`on()`), never against the photograph.

    `alt` is required: a photograph is informative content, and a missing alt-text is a BLOCKING
    accessibility finding at hand-off, so the component will not let a deck acquire one.
    `credit="Photographer / CC BY-SA"` places the attribution line an attribution-required licence
    needs ON THE SLIDE, which is what `check_image_provenance` looks for.

    🔴 WHEN NOT TO USE THE PANEL AT ALL. This puts an opaque block over the calmest part of the
    picture — which is right when the photograph is busy everywhere and the words have nowhere to
    stand, and wrong when that calm part is the best thing in the frame. A wide clean sky covered
    by a panel throws the sky away and keeps the clutter. There, `panel="none"` is the stronger
    page: it returns the safe rect and an ink chosen from the image's own measured luminance, and
    the words sit ON the photograph. Look at the render and decide; the measurement can tell you
    WHERE the picture is calmest and cannot tell you whether it is calm enough to write on.
    """
    if not str(alt or "").strip():
        raise ValueError(
            "photo_backdrop(): `alt` is required. A full-bleed photograph is informative content, "
            "and MISSING ALT-TEXT is a blocking accessibility finding at hand-off — pass one "
            "sentence describing what the photograph shows.")
    if panel not in ("quiet", "left", "right", "top", "bottom", "none"):
        raise ValueError("photo_backdrop(): panel must be quiet / left / right / top / bottom / "
                         "none, got {!r}".format(panel))
    if panel != "none" and alpha < 0.88:
        raise ValueError(
            "photo_backdrop(): alpha={:.2f} is under the 0.88 floor. A scrim only DIMS the image's "
            "linework, it does not remove it, so a title over a photograph needs a near-opaque "
            "panel (SKILL.md render self-check, 'Text over an image'). For a deliberate gradient "
            "wash use `scrim_overlay()`, which is the component that means that.".format(alpha))

    W, H = _slide_size(slide)
    pic = picture(slide, path, 0, 0, W, H, fit="cover")
    alt_text(pic, alt)

    lum = None
    if panel in ("quiet", "none"):
        try:
            import image_fx
            fx, fy, fw, fh, lum = image_fx.quiet_region(path)
            if panel == "quiet":
                cx, cy = fx + fw / 2.0, fy + fh / 2.0
                # Snap the measured region to a clean architectural shape: a raw grid rectangle is
                # an awkward block, a band is a composition. A WIDE calm region becomes the band on
                # its own side — top or bottom — and a TALL one becomes the side band. An earlier
                # version had no top band at all, so a picture that was calm across the sky pushed
                # the words onto a side, which is the opposite of what the measurement said.
                if fw >= 0.62 and fh <= 0.55:
                    panel = "bottom" if cy > 0.5 else "top"
                else:
                    panel = "left" if cx < 0.5 else "right"
        except Exception as exc:                       # unreadable image, no Pillow, odd mode
            print("[deckkit] photo_backdrop: could not measure the image's calm region ({}: {}) — "
                  "falling back to a left band. That is a guess, not a measurement."
                  .format(exc.__class__.__name__, exc))
            if panel == "quiet":
                panel = "left"

    if panel == "none":
        # No panel, so the ink cannot come from one: it comes from the image's own measured
        # luminance, which is the whole reason `quiet_region` returns it.
        x, y, w, h = content_band(slide)
        bright = (lum if lum is not None else 255) > 150
        return (x, y, w, h, RGBColor(0x14, 0x14, 0x14) if bright else RGBColor(0xF5, 0xF5, 0xF5))

    pw = max(2.0, W * float(width))
    # A side band has to hold a COLUMN of text. On a narrow canvas it cannot: at width=0.46 a
    # portrait 9:16 page leaves 1.9in of usable measure, which is a caption, not a page. Fall back
    # to the horizontal band on the calm side and say so, rather than returning a rect the caller
    # will discover is too thin only when the text wraps to one word a line.
    if panel in ("left", "right") and (pw - 2 * pad) < 2.6:
        panel = "bottom"
        print("[deckkit] photo_backdrop: a {:.1f}in side band would leave {:.1f}in of measure on "
              "this canvas — using the lower band instead, which is the shape that holds a column "
              "here.".format(pw, pw - 2 * pad))
    if panel == "left":
        px, py, pw_, ph = 0.0, 0.0, pw, H
    elif panel == "right":
        px, py, pw_, ph = W - pw, 0.0, pw, H
    elif panel == "top":
        bh = max(1.2, H * float(band))
        px, py, pw_, ph = 0.0, 0.0, W, bh
    else:                                              # bottom band
        bh = max(1.2, H * float(band))
        px, py, pw_, ph = 0.0, H - bh, W, bh

    ground = fill if fill is not None else (GROUND if GROUND is not None else WHITE)
    if alpha >= 1.0:
        box(slide, px, py, pw_, ph, fill=ground, line=None)
    else:
        # A FLAT gradient is how a solid fill carries alpha here: both stops the same colour, both
        # at the requested opacity. `pic_alpha` sets a PICTURE's opacity and cannot tint a shape,
        # and a second overlay rectangle would double the ink the contrast checks measure.
        box(slide, px, py, pw_, ph, grad=[(0.0, ground, alpha), (1.0, ground, alpha)], line=None)
    ink = on(ground)

    if credit:
        # INSIDE the panel, in the panel's own ink. The first version put it on the photograph and
        # picked its colour from the CALM region's luminance — so a credit sitting on the dark
        # buildings at the foot of a bright-sky picture was set in dark ink and vanished. The panel
        # is the one surface on this page whose contrast is known.
        # Aligned to the panel's SHAPE: a side band reads down its left edge, a horizontal band
        # reads across, so the credit tucks into the inner corner rather than stranding itself at
        # the foot of a tall band with nothing beside it.
        _al = PP_ALIGN.RIGHT if panel in ("top", "bottom") else PP_ALIGN.LEFT
        text(slide, px + pad, py + ph - pad - 0.24, max(1.2, pw_ - 2 * pad), 0.24,
             [[(str(credit), 8.5, ink, False, False)]], align=_al)

    foot = (0.34 if credit else 0.0)      # the credit lives inside the panel, so it reserves space
    return (px + pad, py + pad, pw_ - 2 * pad, ph - 2 * pad - foot, ink)


def photo_card(slide, x, y, w, h, *, role="info", accent=MAGENTA, r=0.1, alpha=0.92):
    """A translucent tinted card to hold text ON a photo (keeps the image visible behind). `role`:
    'info' (light), 'primary' (dark), 'accent' (accent tint). Returns the text colour to use on it."""
    fc, tc = {"info": ("FFFFFF", DEEP), "primary": ("141414", WHITE),
              "accent": (_hex(accent), WHITE)}.get(role, ("FFFFFF", DEEP))
    box(slide, x, y, w, h, round=True, r=r, grad=[(0.0, fc, alpha), (1.0, fc, alpha)])
    return tc


MOTIF_TAG = "deckkit-motif"
# The deck's signature device, TAGGED so it has a machine-readable existence. Before this, a motif
# lived only in prose: the design plan named one, gave it a meaning, budgeted it at <=3 loud
# appearances and promised `carried_by` slides where it does structural work — and NOTHING could
# tell whether a built deck's motif appeared 3 times, 11 times, or never. Measured on a real build:
# the register signature was drawn by hand, drawn WRONG (offset in x but not y, so it rendered as
# three interlocking circles rather than concentric rings), and shipped to 12 pages before a human
# looked at a PNG. Two things follow from the tag and cannot be had without it:
#   · the loud-motif budget becomes countable;
#   · TEXT_OVER_MOTIF can ask "is this text crossing the deck's device?", which TEXT_OVERLAP
#     structurally cannot — it measures text against TEXT, and a motif is geometry.
# `LOUD` marks a hero appearance (the cover figure); `QUIET` marks the chrome-level register
# signature that is MEANT to repeat on every page, so the budget must not count it.
MOTIF_LOUD = MOTIF_TAG + "-loud"
MOTIF_QUIET = MOTIF_TAG + "-quiet"

CHROME_TITLE = "deckkit-chrome-title"
# Resolved once: qn() is a dict lookup plus string formatting, and _chrome_bottom calls it per
# shape per slide on every build.
_QN_CNVPR, _QN_OFF, _QN_EXT = qn("p:cNvPr"), qn("a:off"), qn("a:ext")
# The title chrome, tagged for the same reason the motif is: so a measurement can ask "where does
# the title actually END on THIS slide?" instead of assuming. `content_band()` is the caller — see
# the note there for the 0.09in overlap this replaced.


def _tag_chrome(shape):
    """Mark a shape as title chrome so `content_band()` can measure where the title ends."""
    try:
        shape.name = CHROME_TITLE
    except Exception:
        pass
    return shape


_GEN_RE = re.compile(r"(?:^deckkit-gen\.|\+gen\.)([a-z0-9][a-z0-9-]*)")
_VL_RE = re.compile(r"(?:^deckkit-vl\.|\+vl\.)([a-z0-9][a-z0-9-]*)")


def _compose_tag(shape, tier=None, flag=None, reason=None, gen=None, vl=None):
    """Write a declaration into the shape NAME without erasing the ones already there.

    🔴 THREE functions record a decision in `shape.name` — `tag_motif`, `bleed_intent`,
    `overlap_intent` — and each of them used to assign it outright, so whichever ran LAST won and
    the others vanished. An erased declaration reads exactly like one that was never made, so
    nothing reported it. Measured on a delivered deck whose whole design is a hand-drawn motif:
    its surface kit called `tag_motif` and then `overlap_intent` on every piece of furniture, and
    the saved file contained ZERO tagged motif shapes — MOTIF_BUDGET counted none,
    TEXT_OVER_MOTIF and MOTIF_UNEXPLAINED saw none, and the `icon_family: none — motif-dominant`
    waiver could not be checked against the file it made a claim about.

    The name is parsed back to a SET of declarations and re-rendered, so call ORDER cannot matter —
    which is the point: an author has no reason to know that it would.

        deckkit-motif-loud+bleed+overlap:<why>     a loud motif that bleeds and is ridden by type
        deckkit-bleed:<why>                        a bleed and nothing else
        deckkit-bleed+overlap:<why>                both declarations, no motif
        deckkit-motif-quiet+overlap+gen.hero       a generated series picture (slot 'hero'), a FLAG:
                                                   it never takes the one reason slot
        deckkit-vl.collage                         composed by a visual language (visual_languages)
    """
    cur = str(getattr(shape, "name", "") or "")
    head, _, why = cur.partition(":")
    have_tier = have_bleed = have_overlap = None
    if head.startswith(MOTIF_TAG):
        have_tier = MOTIF_LOUD if "-loud" in head.split("+", 1)[0] else MOTIF_QUIET
    if head.startswith(BLEED_TAG) or "+bleed" in head:
        have_bleed = True
    if head.startswith(OVERLAP_TAG.rstrip(":")) or "+overlap" in head:
        have_overlap = True
    have_datum = head.startswith(DATUM_TAG.rstrip(":")) or "+datum" in head
    have_decor = head.startswith(DECOR_TAG) or "+decor" in head
    have_lowres = head.startswith(LOWRES_TAG) or "+lowres" in head
    have_initial = head.startswith(INITIAL_TAG) or "+initial" in head
    m = _GEN_RE.search(head)
    have_gen = m.group(1) if m else None
    mv = _VL_RE.search(head)
    have_vl = mv.group(1) if mv else None
    if not head.startswith("deckkit-"):
        why = ""
    if tier:
        have_tier = tier
    if flag == "+bleed":
        have_bleed = True
    elif flag == "+overlap":
        have_overlap = True
    elif flag == "+datum":
        have_datum = True
    elif flag == "+decor":
        have_decor = True
    elif flag == "+lowres":
        have_lowres = True
    elif flag == "+initial":
        have_initial = True
    if reason is not None:
        why = reason
    if gen:
        have_gen = gen
    if vl:
        have_vl = vl
    on = (("+bleed", have_bleed), ("+overlap", have_overlap), ("+datum", have_datum),
          ("+decor", have_decor), ("+lowres", have_lowres), ("+initial", have_initial))
    if have_tier:
        base, flags = have_tier, [f for f, v in on if v]
    elif have_bleed:
        base, flags = BLEED_TAG, [f for f, v in on if v and f != "+bleed"]
    elif have_overlap:
        base, flags = OVERLAP_TAG.rstrip(":"), [f for f, v in on if v and f != "+overlap"]
    elif have_datum:
        base, flags = DATUM_TAG.rstrip(":"), [f for f, v in on if v and f in ("+decor", "+lowres", "+initial")]
    elif have_decor:
        base, flags = DECOR_TAG, [f for f, v in on if v and f in ("+lowres", "+initial")]
    elif have_lowres:
        base, flags = LOWRES_TAG, (["+initial"] if have_initial else [])
    elif have_initial:
        base, flags = INITIAL_TAG, []
    else:
        base, flags = "", []
    if have_gen:
        if base:
            flags = flags + ["+gen." + have_gen]
        else:
            base = "deckkit-gen." + have_gen
    if have_vl:
        if base:
            flags = flags + ["+vl." + have_vl]
        else:
            base = "deckkit-vl." + have_vl
    shape.name = base + "".join(flags) + ((":" + str(why)) if why else "")
    return shape


def vl_name(shape):
    """The visual language a shape was composed by (`visual_languages`), or None."""
    head = str(getattr(shape, "name", "") or "").split(":", 1)[0]
    m = _VL_RE.search(head)
    return m.group(1) if m else None


def generated_slot(shape):
    """The image-series slot a picture was placed for (`image_series.slot_picture`), or None."""
    head = str(getattr(shape, "name", "") or "").split(":", 1)[0]
    m = _GEN_RE.search(head)
    return m.group(1) if m else None


def tag_motif(shape, loud=False):
    """Mark a shape as part of the deck's signature device. Returns the shape.

    Reach for this on any motif you draw by hand — `register_mark()` does it for you. An untagged
    motif is invisible to the budget count and to TEXT_OVER_MOTIF, which is the state every deck
    was in before the tag existed. COMPOSES with `bleed_intent` / `overlap_intent` in any order
    (see `_compose_tag`).
    """
    try:
        return _compose_tag(shape, tier=(MOTIF_LOUD if loud else MOTIF_QUIET))
    except Exception:
        return shape


def _is_motif(sh, loud=None):
    n = getattr(sh, "name", "") or ""
    n = n.split(":", 1)[0]                       # drop a declaration's reason ("…+bleed:<why>")
    if not n.startswith(MOTIF_TAG):
        return False
    if n.startswith(MOTIF_LEGEND):
        # The KEY that explains the device is not the device. Caught by its own test: the legend
        # tag starts with MOTIF_TAG, so it counted as motif GEOMETRY — which would have let a
        # legend trip TEXT_OVER_MOTIF against the caption beside it, and would have made the thing
        # that satisfies the stranger test look like another appearance of the motif.
        return False
    if loud is None:
        return True
    # `in`, not `endswith`: a motif that also declares a deliberate bleed carries "+bleed" after
    # its tier, and a tier test that could not see past that would drop the shape out of the <=3
    # budget — which is the count the whole tagging scheme exists to make possible.
    return ("-loud" in n) if loud else ("-quiet" in n)


# The quiet register vocabulary. The first five are GRAPHIC-NEUTRAL (rules, ticks, grids) and every
# deck that reached for them produced the same corner — which is the sameness the direction gate
# exists to prevent. The six after them are drawn from SUBJECT WORLDS instead: a stamp, a stitched
# seam, a signal trace, contour lines, a scale bar, hand hatching. A register borrowed from the
# subject's own objects carries meaning before it carries taste (bespoke-registers.md).
_REGISTER_KINDS = ("arcs", "rule", "ticks", "ordinal", "grid",
                   "seal", "stitch", "trace", "contour", "caliper", "hatch")


def register_mark(slide, kind="arcs", *, corner="tr", color=None, size=1.55, weight=0.9,
                  rings=3, count=5, text="", font=None, inset=0.30, loud=False):
    """The QUIET register signature — the chrome-level cue that carries a deck's style onto every
    ordinary interior page. Correct by construction, and TAGGED.

    This exists because a bespoke register is mandatory at the direction gate while deckkit had no
    primitive to draw one, so every deck hand-rolls its signature in raw boxes and lines. Measured
    on a real build, that hand-rolled helper was eight lines long, offset each ring in x but not in
    y, and therefore drew THREE INTERLOCKING CIRCLES — a Venn diagram — in the corner of twelve
    pages. Nothing caught it: no lint knows what a motif is supposed to look like, and a human only
    saw it because they opened a PNG. The failure was not carelessness; it was that "draw three
    concentric arcs" is arithmetic nobody should be re-deriving per deck.

    `kind`:
      ``arcs``    concentric rings sharing ONE centre (`rings` of them). The centre is computed,
                  never offset per ring — the bug above is unrepresentable here.
      ``rule``    a thin edge rule inset from the page edge — the quietest possible signature.
      ``ticks``   `count` evenly-spaced short ticks along the edge (a scale, a gallery, a ruler).
      ``ordinal`` a small numeral/character set in the corner (a section index, a page cue).
      ``grid``    a small square field of hairlines (graph/plate register).

    `corner` is one of tl / tr / bl / br, or a literal (x, y) in inches for full control.
    `loud=True` marks this a HERO appearance and puts it in the <=3 budget; the default is the
    quiet register signature, which the motif budget deliberately does NOT count because the skill
    permits it on every page.

    Returns the list of shapes it drew, all tagged.
    """
    if kind not in _REGISTER_KINDS:
        # Raise rather than fall back: a wrong name that silently draws something else is exactly
        # how a deck ends up with a register nobody chose (see backdrop_motif's own note).
        raise ValueError("register_mark(kind={!r}): unknown mark. One of: {}."
                         .format(kind, " · ".join(_REGISTER_KINDS)))
    sw, sh_h = _slide_size(slide)
    c = color if color is not None else RGBColor(0xD8, 0xD0, 0xBF)
    out = []

    if isinstance(corner, (tuple, list)):
        ax, ay = float(corner[0]), float(corner[1])
        right = ax > sw / 2.0
        low = ay > sh_h / 2.0
    else:
        if corner not in ("tl", "tr", "bl", "br"):
            raise ValueError("register_mark(corner={!r}): one of tl · tr · bl · br, or (x, y)."
                             .format(corner))
        right, low = corner[1] == "r", corner[0] == "b"
        ax = (sw - inset - size) if right else inset
        ay = (sh_h - inset - size) if low else inset

    if kind == "arcs":
        # ONE centre for every ring — that is the whole point of the helper.
        cx, cy = ax + size / 2.0, ay + size / 2.0
        for i in range(max(1, rings)):
            r = (size / 2.0) * (1.0 - i * (0.30 if rings > 1 else 0.0))
            out.append(box(slide, cx - r, cy - r, r * 2, r * 2, fill=None, line=c,
                           line_w=weight, round=True, r=r))
    elif kind == "rule":
        y = ay if not low else ay + size
        out.append(box(slide, inset, y, sw - 2 * inset, max(0.008, weight / 72.0), fill=c))
    elif kind == "ticks":
        span = sw - 2 * inset
        for i in range(max(2, count)):
            x = inset + span * (i / float(max(1, count - 1)))
            out.append(box(slide, x, ay, max(0.008, weight / 72.0), size * 0.34, fill=c))
    elif kind == "ordinal":
        t = str(text or "")
        if not t:
            raise ValueError("register_mark(kind='ordinal') needs `text` — the numeral or "
                             "character the corner carries.")
        tb = slide.shapes.add_textbox(Inches(ax), Inches(ay), Inches(size), Inches(size * 0.5))
        tb.text_frame.word_wrap = False
        p0 = tb.text_frame.paragraphs[0]
        r0 = p0.add_run(); r0.text = t
        set_font(r0, 13, c, bold=True, font=font or FONT)
        p0.alignment = PP_ALIGN.RIGHT if right else PP_ALIGN.LEFT
        out.append(tb)
    elif kind == "grid":
        step = size / 4.0
        for i in range(5):
            out.append(box(slide, ax + i * step, ay, max(0.006, weight / 96.0), size, fill=c))
            out.append(box(slide, ax, ay + i * step, size, max(0.006, weight / 96.0), fill=c))
    elif kind == "seal":
        # A stamp: the mark a document, a permit, a certificate carries. Reads as authority.
        out.append(box(slide, ax, ay, size * 0.72, size * 0.72, fill=None, line=c,
                       line_w=weight, round=True, r=size * 0.10))
        inner = size * 0.26
        out.append(box(slide, ax + (size * 0.72 - inner) / 2, ay + (size * 0.72 - inner) / 2,
                       inner, inner, fill=c))
    elif kind == "stitch":
        # Perforation / seam-stitch along the edge — a made object's join, not a screen grid.
        span, pitch = sw - 2 * inset, 0.19
        k = int(span / pitch)
        for i in range(k):
            out.append(box(slide, inset + i * pitch, ay, pitch * 0.42,
                           max(0.008, weight / 96.0), fill=c))
    elif kind == "trace":
        # A signal trace: bars of alternating height along a baseline. For anything MEASURED —
        # instruments, monitoring, telemetry, sound.
        wsteps = (0.30, 0.72, 0.18, 0.95, 0.42, 0.62, 0.24)
        bw = size / float(len(wsteps) * 1.6)
        for i, hfrac in enumerate(wsteps):
            bh = size * 0.52 * hfrac
            out.append(box(slide, ax + i * bw * 1.6, ay + size * 0.52 - bh,
                           max(0.01, bw * 0.9), bh, fill=c))
    elif kind == "contour":
        # Isolines: nested rounded rects. Terrain, gradients, fields, anything with level sets.
        for i in range(max(2, min(rings + 1, 5))):
            f = i / float(max(2, min(rings + 1, 5)))
            iw, ih = size * (0.34 + 0.62 * f), size * (0.22 + 0.5 * f)
            out.append(box(slide, ax + (size - iw) / 2, ay + (size * 0.72 - ih) / 2, iw, ih,
                           fill=None, line=c, line_w=weight * 0.8, round=True, r=min(iw, ih) / 2))
    elif kind == "caliper":
        # A scale bar with end serifs — the mark of anything MEASURED to size: maps, microscopy,
        # engineering drawings, product dimensions.
        t = max(0.008, weight / 96.0)
        out.append(box(slide, ax, ay + size * 0.34, size * 0.86, t, fill=c))
        for dx in (0.0, size * 0.86 - t):
            out.append(box(slide, ax + dx, ay + size * 0.34 - size * 0.12, t, size * 0.24, fill=c))
        out.append(box(slide, ax + size * 0.43, ay + size * 0.34 - size * 0.07, t, size * 0.14,
                       fill=c))
    else:                                                   # hatch
        # Woven / drawn shading — a hand register, the counterpart to `grid`'s machine one.
        t = max(0.006, weight / 96.0)
        for i in range(6):
            hb = box(slide, ax + i * (size / 5.5), ay, t, size * 0.8, fill=c)
            try:
                hb.rotation = 24.0
            except Exception:
                pass
            out.append(hb)

    for shp in out:
        tag_motif(shp, loud=loud)
    return out


MOTIF_LEGEND = MOTIF_TAG + "-legend"
BLEED_TAG = "deckkit-bleed"
BLEED_MAX_IN = 2.5        # how far a DECLARED bleed may hang past the trim (measured 2026-12-08: the gallery's
                          # and the bench's deliberate bleeds reach 1.9in at most; a cropped world reached 54in)


def bleed_intent(shape, reason):
    """Declare that this shape LEAVES THE CANVAS on purpose. Returns the shape.

    `OFF_CANVAS` is a CRITICAL that refuses to save, and it is right to be: a card or a headline
    off the page is the commonest way a build ships something nobody can read. But a signature
    device that runs off the edge is ordinary design — a ray fan from an origin outside the frame,
    a weave that continues past the trim, an orbit whose centre is off-page — and the ONLY way to
    ship one was `lint_layout(strict=False)`, which switches the check off for the whole deck.
    That is the same "invent a risk or abandon all gating" trap the design gate's restraint carve
    was written to remove: measured here, three of `motif_page`'s eight kinds could not be saved by
    the standard build path at all.

    So this is the narrow, recorded escape — per shape, with a reason, readable from the saved file
    by both linters. An UNdeclared shape off the canvas still fails, which is the whole point: the
    check keeps catching the accident and stops refusing the composition.

    The declaration rides in the shape NAME (the idiom `overlap_intent`, the motif tags and the
    watermark tag all use, because a name survives the save), and it COMPOSES with a motif tag
    rather than overwriting it — a motif that bleeds must stay countable as a motif."""
    try:
        _compose_tag(shape, flag="+bleed", reason=" ".join(str(reason).strip().split())[:120])
    except Exception:
        pass
    return shape


def _max_font_pt(sh):
    """The largest explicit run size (pt) in a text shape, or None when no run states one.
    HEADLINE_CROWDED asked for this by name for months while it did not exist (`… in dir()` was always
    False), so the 'headline' was the TALLEST top-third block: a six-line reference entry at 11pt beat
    a 13pt heading and every row gap on the page was judged as a headline gap (test build, 2026-11-27)."""
    sizes = [int(v) / 100.0 for v in re.findall(r'<a:rPr[^>]*\ssz="(\d+)"', sh._element.xml)] if _is_text(sh) else []
    return max(sizes) if sizes else None


def _declared_bleed(sh):
    n = str(getattr(sh, "name", "") or "")
    return n.startswith(BLEED_TAG) or "+bleed" in n.split(":", 1)[0]


def _declared_initial(sh):
    """A text box whose first paragraph opens on a raised initial (an enlarged first letter in its own line)."""
    head = str(getattr(sh, "name", "") or "").split(":", 1)[0]
    return head.startswith(INITIAL_TAG) or "+initial" in head


def motif_legend(slide, label, *, x=None, y=None, w=4.4, color=None, ink=None, size=9.5,
                 font=None, glyph="rule", glyph_c=None):
    """The STRANGER TEST, drawn — a small key that says what the device MEANS, at first appearance.

    The skill requires a motif to be legible to someone who has never seen the deck: label it, key
    it, or make it figurative. That requirement lived entirely in prose, so it was satisfiable by
    intending to satisfy it. A legend is a shape; a shape can be counted. `_motif_faults` reports
    MOTIF_UNEXPLAINED when a deck carries a LOUD motif and no legend anywhere, and the tag on this
    text is how it knows one exists.

    `glyph` draws a tiny sample of the device beside the words (`rule` · `dot` · `arc` · `none`),
    because "CROSSING = the bet" next to nothing is a caption, while the same words next to a
    2-pixel sample of the actual mark is a key.

    Deliberately NOT tagged as the motif itself: a legend must not spend the <=3 loud budget, and
    it must not trip TEXT_OVER_MOTIF against the device it is explaining."""
    if glyph not in ("rule", "dot", "arc", "none"):
        raise ValueError("motif_legend(glyph={!r}): one of rule · dot · arc · none.".format(glyph))
    sw, sh_h = _slide_size(slide)
    x = 0.7 if x is None else x
    c = ink if ink is not None else MUTE
    g = glyph_c if glyph_c is not None else (color if color is not None else MAGENTA)
    gw = {"rule": 0.46, "dot": 0.26, "arc": 0.32, "none": 0.0}[glyph]
    # MEASURE, then place, then draw — in that order. Sized to the TEXT, not to a guess: the first
    # render of this helper clipped every legend at two lines ("…narrowing to an opening — focus,
    # filt"), which is the one failure a key cannot survive, because a truncated explanation still
    # looks explained.
    body = max(0.8, w - gw)
    h = max(0.3, measure_text([(str(label), False)], body, size))
    if y is None:
        # Against the deck's OWN safe band, never a hand-picked coordinate — the rule the rest of
        # the kit follows, and one this helper broke twice: a fixed y put a two-line key inside the
        # reserved footer band, and a fixed MARGIN only moved the same guess.
        try:
            _bx, _by, _bw, _bh = content_band(slide)
            y = (_by + _bh) - h
            # 🔴 `bottom_callout` anchors to the SAME line, so two helpers left on their defaults
            #    collide — measured: a deck put a legend and a callout on one slide and the build
            #    died on TEXT_OVERLAP, with nothing naming the cause. Step over anything already
            #    sitting in that strip rather than drawing into it.
            for _o in slide.shapes:
                try:
                    if not getattr(_o, "has_text_frame", False) or not _o.text_frame.text.strip():
                        continue
                    _ob = _bbox_in(_o)
                    if _ob and _ob[1] < y + h and _ob[1] + _ob[3] > y:
                        y = min(y, _ob[1] - h - 0.12)
                except Exception:
                    continue
            y = max(_by, y)
        except Exception:
            y = sh_h - 0.62 - h
    if glyph == "rule":
        box(slide, x, y + 0.085, 0.34, 0.022, fill=g)
    elif glyph == "dot":
        box(slide, x, y + 0.03, 0.14, 0.14, fill=g, round=True, r=0.07)
    elif glyph == "arc":
        box(slide, x, y - 0.01, 0.2, 0.2, fill=None, line=g, line_w=1.4, round=True, r=0.1)
    tb = text(slide, x + gw, y - 0.02, body, h,
              [[(str(label), size, c, False, False, font or FONT)]], space_after=0)
    try:
        tb.name = MOTIF_LEGEND
    except Exception:
        pass
    return tb


# The LOUD tier. `register_mark` fixed the QUIET signature — the chrome cue that carries a style
# onto ordinary pages — and the loud half was left hand-rolled: `motif_generates.page` asks every
# deck for "the slide whose GEOMETRY is the motif", and every deck built that geometry from raw
# boxes, which is the exact situation that produced a Venn diagram where three concentric arcs were
# meant (see register_mark). These are the generative geometries that recur across subjects; the
# MATERIAL is yours to swap (bespoke-registers.md: keep the method, swap the material).
_MOTIF_PAGE_KINDS = {
    "seam":     "two registers meeting at a hinge — a crossing from one state to another",
    "conduit":  "a spine crossing the page with tap-offs — accumulation along a line",
    "strata":   "stacked layers of unequal weight — depth, hierarchy, sedimented history",
    "radial":   "rays from one origin — dispersion, reach, broadcast, divergence",
    "lattice":  "interwoven members — coupling, network, mutual dependence",
    "orbit":    "concentric paths with a rider — cycles, iteration, return",
    "aperture": "frames narrowing to an opening — focus, filtering, a funnel",
    "terrace":  "ascending steps — progression, escalation, staged advance",
}


def _clip_segment(p, q, W, H):
    """Liang–Barsky: the part of segment p→q inside [0,W]×[0,H], or None."""
    (x0, y0), (x1, y1) = p, q
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, x0), (dx, W - x0), (-dy, y0), (dy, H - y0)):
        if pk == 0:
            if qk < 0:
                return None
            continue
        t = qk / pk
        if pk < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def _clip_polyline(pts, W, H):
    """The polyline cut to the page, as a list of runs (a curve that leaves and re-enters is two runs)."""
    runs, cur = [], []
    for p, q in zip(pts, pts[1:]):
        seg = _clip_segment(p, q, W, H)
        if seg is None:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
            continue
        a, b = seg
        if cur and abs(cur[-1][0] - a[0]) < 1e-9 and abs(cur[-1][1] - a[1]) < 1e-9:
            cur.append(b)
        else:
            if len(cur) > 1:
                runs.append(cur)
            cur = [a, b]
    if len(cur) > 1:
        runs.append(cur)
    return runs


def _clipped_member(slide, a, b, lw, fill):
    """A straight member (ray, lattice strut) from a to b, CLIPPED to the page, drawn as the rotated bar
    `_device_segments` reads; None when it misses the page. A device whose origin sits off the canvas keeps
    its geometry, but only the part on the page is drawn, so the file does not open in PowerPoint as a
    drawing several times the page's size (user, 2026-12-08)."""
    sw, sh_h = _slide_size(slide)
    seg = _clip_segment(a, b, sw, sh_h)
    if seg is None:
        return None
    (x1, y1), (x2, y2) = seg
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 0.05:
        return None
    mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    bar = box(slide, mx - L / 2.0, my - lw / 2.0, L, lw, fill=fill)
    try:
        bar.rotation = math.degrees(math.atan2(y2 - y1, x2 - x1))
    except Exception:
        pass
    return bar


def _clipped_ring(slide, cx, cy, r, color, width_pt):
    """A circle of radius r about (cx, cy), CLIPPED to the page, as an open outline (None if it misses)."""
    sw, sh_h = _slide_size(slide)
    pts = [(cx + r * math.cos(2 * math.pi * k / 240.0), cy + r * math.sin(2 * math.pi * k / 240.0))
           for k in range(241)]
    runs = _clip_polyline(pts, sw, sh_h)
    if not runs:
        return None
    E = lambda v: int(Inches(v))                                   # noqa: E731
    fb = slide.shapes.build_freeform(E(runs[0][0][0]), E(runs[0][0][1]), scale=1.0)
    for k, run in enumerate(runs):
        if k:
            fb.move_to(E(run[0][0]), E(run[0][1]))
        fb.add_line_segments([(E(x), E(y)) for x, y in run[1:]], close=False)
    shp = _flat(fb.convert_to_shape(0, 0))
    shp.fill.background()
    shp.line.color.rgb = color
    shp.line.width = Pt(width_pt)
    return shp


def _device_segments(shapes):
    """Rotated members as SEGMENTS (centre ± half-length along the rotation), plus thin unrotated
    bars as their own rect. Grounds are excluded: text on a painted colour field is fine."""
    segs, rects = [], []
    for sh in shapes:
        try:
            l, t = sh.left / 914400.0, sh.top / 914400.0
            w, h = sh.width / 914400.0, sh.height / 914400.0
            rot = float(getattr(sh, "rotation", 0.0) or 0.0)
        except Exception:
            continue
        if abs(rot) > 0.01:
            cx, cy = l + w / 2.0, t + h / 2.0
            rad = math.radians(rot)
            dx, dy = (w / 2.0) * math.cos(rad), (w / 2.0) * math.sin(rad)
            segs.append(((cx - dx, cy - dy), (cx + dx, cy + dy)))
        elif min(w, h) < 0.5:                       # a rule / bar: a device, not a field
            rects.append((l, t, w, h))
    return segs, rects


def _legend_anchor(slide, shapes, sw, sh_h, *, box_w=4.4, box_h=0.5, ink_w=None):
    """The quietest spot of the safe band for a key, MEASURED against the device.

    The four corners are tried first, in the old order, so a page that already had a clear corner
    is unchanged. When EVERY corner touches the device, positions along the two rows are tried too,
    scored with the key's real ink width (`ink_w`) rather than a fixed 4.4in box: on a 16:9 `radial`
    fan all four corners touch a ray, the least-bad one put the key on a ray, and the render showed
    the lowest ray striking through the key's words (measured 2026-10-03, caught by the tilted-rule
    check once CI's wider fallback face made the crossing long enough to count)."""
    segs, rects = _device_segments(shapes)
    try:
        bx, by, bw, bh = content_band(slide)
    except Exception:
        bx, by, bw, bh = 0.5, 1.0, sw - 1.0, sh_h - 1.6
    cands = [bx + 0.2, max(bx + 0.2, bx + bw - box_w - 0.2)]
    # Bottom row first (y=None lets motif_legend measure its own height against the safe band);
    # the top row is the escape when the device owns the bottom of the page.
    ys = [(by + bh - box_h, None), (by + 0.1, by + 0.1)]
    best, best_score = (cands[0], None), None
    kw = ink_w if ink_w else box_w
    # the slide-along positions keep the key's FRAME (>= 2.2in, motif_legend's floor) on the band
    x_hi = max(bx + 0.2, bx + bw - max(kw, 2.2) - 0.2)
    slide_xs = [bx + 0.2 + (x_hi - bx - 0.2) * i / 8.0 for i in range(1, 9)]
    trials = [(y, y_out, x, box_w) for y, y_out in ys for x in cands] + \
             [(y, y_out, x, kw) for y, y_out in ys for x in slide_xs]
    for y, y_out, x, w_ in trials:
        r = (x, y, w_, box_h)
        # exact clipping, not sampling: a narrow key box can slip between samples on a steep ray
        score = sum(1 for a, b in segs if rotgeom.seg_in_rect(a, b, r) > 0.0)
        for q in rects:
            if not (q[0] > r[0] + r[2] or q[0] + q[2] < r[0]
                    or q[1] > r[1] + r[3] or q[1] + q[3] < r[1]):
                score += 1
        if best_score is None or score < best_score:
            best, best_score = (x, y_out), score
        if best_score == 0 and (y, x) == (ys[0][0], cands[0]):
            return best                              # bottom-left keeps the tie-break
    return best


def motif_page(slide, kind, *, color=None, second=None, accent=None, faint=False, weight=2.4,
               at=0.5, orient="v", count=5, legend=None, legend_at=None, full_bleed=True,
               inset=0.0):
    """Build the ONE page whose geometry IS the deck's motif. Correct by construction, and TAGGED.

    Every shape it draws is tagged LOUD, so the page spends exactly one of the <=3 budgeted loud
    appearances and `MOTIF_BUDGET` can see it. Pass `legend="<what the device MEANS>"` on the
    device's FIRST appearance and the key is drawn with it — the STRANGER TEST satisfied where the
    device is, not in a note nobody reads.

    kinds (each is a GENERATIVE relation, not an ornament — pick the one whose relation is your
    content's relation, then swap the material):
      ``aperture``  frames narrowing to an opening — focus, filtering, a funnel
      ``conduit``   a spine crossing the page with tap-offs — accumulation along a line
      ``lattice``   interwoven members — coupling, network, mutual dependence
      ``orbit``     concentric paths with a rider — cycles, iteration, return
      ``radial``    rays from one origin — dispersion, reach, broadcast, divergence
      ``seam``      two registers meeting at a hinge — a crossing from one state to another
      ``strata``    stacked layers of unequal weight — depth, hierarchy, sedimented history
      ``terrace``   ascending steps — progression, escalation, staged advance

    `faint=True` drops the device to a ground the page's own content can sit on; the default is a
    hero strength, because this page is the one where the idea is allowed to be the subject.
    `at` positions the seam/spine (0-1 of the canvas), `orient` is 'v' or 'h' where that means
    something, `count` is how many members (taps, rays, layers, steps).

    Returns the list of shapes drawn (the legend, when asked for, is NOT in it — a key is not part
    of the device's budget)."""
    if kind not in _MOTIF_PAGE_KINDS:
        # Raise rather than fall back to a default: a wrong name that silently draws a different
        # device is how a deck ends up with a signature nobody chose.
        raise ValueError("motif_page(kind={!r}): unknown device. One of: {}."
                         .format(kind, " · ".join(sorted(_MOTIF_PAGE_KINDS))))
    if orient not in ("v", "h"):
        raise ValueError("motif_page(orient={!r}): 'v' or 'h'.".format(orient))
    sw, sh_h = _slide_size(slide)
    x0, y0 = (0.0, 0.0) if full_bleed else (inset, inset)
    W, H = (sw, sh_h) if full_bleed else (sw - 2 * inset, sh_h - 2 * inset)
    base = color if color is not None else DEEP
    two = second if second is not None else BLUE
    acc = accent if accent is not None else MAGENTA
    if faint:
        base, two, acc = (_blend(base, WHITE, 0.86), _blend(two, WHITE, 0.86),
                          _blend(acc, WHITE, 0.72))
    lw = max(0.012, weight / 72.0)
    n = max(2, int(count))
    out = []
    # Shapes this device runs OFF the page on purpose (radial's origin, lattice's weave, orbit's
    # off-canvas centre). Declared per shape with a reason so OFF_CANVAS keeps catching the
    # accidental case — see bleed_intent().
    bleeders = []
    # Paint order, recorded: (rect, fill) for every SOLID shape drawn. A legend laid on a device
    # that painted its own ground has to take its ink from what is under it — the first render put
    # a navy key on the navy half of a `seam` and it was effectively invisible. Last painted wins,
    # exactly as the renderer resolves it.
    grounds = []

    def _solid(x, y, w_, h_, fill, **kw):
        shp = box(slide, x, y, w_, h_, fill=fill, **kw)
        grounds.append(((x, y, w_, h_), fill))
        return shp

    if kind == "seam":
        if orient == "v":
            cut = x0 + W * at
            out.append(_solid(x0, y0, cut - x0, H, base))
            out.append(_solid(cut, y0, x0 + W - cut, H, two))
            out.append(box(slide, cut - lw / 2, y0, lw, H, fill=acc))
            out.append(box(slide, cut - 0.13, y0 + H / 2 - 0.13, 0.26, 0.26, fill=acc,
                           round=True, r=0.13))
        else:
            cut = y0 + H * at
            out.append(_solid(x0, y0, W, cut - y0, base))
            out.append(_solid(x0, cut, W, y0 + H - cut, two))
            out.append(box(slide, x0, cut - lw / 2, W, lw, fill=acc))
            out.append(box(slide, x0 + W / 2 - 0.13, cut - 0.13, 0.26, 0.26, fill=acc,
                           round=True, r=0.13))
    elif kind == "conduit":
        spine = y0 + H * at
        out.append(box(slide, x0, spine - lw / 2, W, lw, fill=base))
        span = W * 0.82
        for i in range(n):
            cx = x0 + W * 0.09 + span * (i / float(n - 1))
            up = i % 2 == 0
            drop = H * (0.20 + 0.06 * (i % 3))
            ty = spine - drop if up else spine
            out.append(box(slide, cx - lw / 3, ty, max(0.008, lw * 0.66), drop, fill=two))
            ny = (ty - 0.11) if up else (ty + drop - 0.11)
            out.append(box(slide, cx - 0.11, ny, 0.22, 0.22,
                           fill=acc if i == n // 2 else two, round=True, r=0.11))
    elif kind == "strata":
        # Unequal weights, so the stack reads as sediment rather than a chart's gridlines.
        weights = [0.32, 0.18, 0.24, 0.11, 0.15, 0.09, 0.13, 0.07]
        ws = weights[:n]
        ws = [w / sum(ws) for w in ws]
        y = y0
        hot = max(range(n), key=lambda i: ws[i]) if n > 1 else 0
        for i, w in enumerate(ws):
            h = H * w
            out.append(_solid(x0, y, W, h,
                              acc if i == hot else _blend(base, WHITE, 0.10 + 0.11 * i)))
            y += h
    elif kind == "radial":
        # An origin OFF the canvas: rays that all meet inside it read as starburst clip-art.
        #
        # 🔴 A shape ROTATES ABOUT ITS OWN CENTRE, not about the point you place its left edge on.
        # The first version put the frame's left edge at the origin and rotated — so every ray
        # pivoted around its own midpoint and swung AWAY from the origin. On 16:9 that still looked
        # like a fan and hid the error; on a 9:16 story canvas the whole device swung off the page
        # and the slide rendered EMPTY, with every lint clean. So the frame is positioned from the
        # ray's MIDPOINT, which is the only placement that makes `rotation` mean what it looks like.
        ox, oy = x0 - W * 0.05, y0 + H * 1.02
        reach = math.hypot(W, H) * 1.3
        for i in range(n + 2):
            ang = -78.0 + (70.0 * (i / float(n + 1)))
            rad = math.radians(ang)
            sh_r = _clipped_member(slide, (ox, oy), (ox + reach * math.cos(rad), oy + reach * math.sin(rad)),
                                   lw, acc if i == (n + 2) // 2 else base)
            if sh_r is None:
                continue
            out.append(sh_r)
            bleeders.append(sh_r)
    elif kind == "lattice":
        step = max(0.55, W / float(n * 2))
        k = int((W + H) / step) + 2
        for i in range(k):
            for ang in (45.0, -45.0):
                mcx, mcy, half = x0 - H + i * step + H * 0.75, y0 + H / 2, H * 0.75
                dx_, dy_ = half * math.cos(math.radians(ang)), half * math.sin(math.radians(ang))
                m = _clipped_member(slide, (mcx - dx_, mcy - dy_), (mcx + dx_, mcy + dy_), lw * 0.8,
                                    _blend(base, WHITE, 0.35))
                if m is None:
                    continue
                out.append(m)
                bleeders.append(m)
        for i in range(n):
            cx = x0 + W * (0.12 + 0.76 * (i / float(max(1, n - 1))))
            out.append(box(slide, cx - 0.09, y0 + H * 0.5 - 0.09, 0.18, 0.18,
                           fill=acc if i == n // 2 else base, round=True, r=0.09))
    elif kind == "orbit":
        cx, cy = x0 + W * 1.02, y0 + H * 0.5
        for i in range(max(2, min(n, 5))):
            r = (W * 0.34) * (1.0 + 0.42 * i)
            ring = _clipped_ring(slide, cx, cy, r, base if i else acc, weight * (1.4 if i == 0 else 0.8))
            if ring is None:
                continue
            out.append(ring)
            bleeders.append(ring)
        rr = (W * 0.34) * 1.42
        out.append(box(slide, cx - rr - 0.13, cy - H * 0.30, 0.26, 0.26, fill=acc,
                       round=True, r=0.13))
    elif kind == "aperture":
        for i in range(n):
            f = i / float(n)
            iw, ih = W * (1.0 - 0.62 * f), H * (1.0 - 0.62 * f)
            out.append(box(slide, x0 + (W - iw) / 2, y0 + (H - ih) / 2, iw, ih, fill=None,
                           line=acc if i == n - 1 else _blend(base, WHITE, 0.25 + 0.12 * i),
                           line_w=weight * (1.0 + 0.5 * f)))
    else:                                                       # terrace
        step_w = W / float(n)
        for i in range(n):
            h = H * (0.22 + 0.72 * ((i + 1) / float(n)))
            out.append(_solid(x0 + i * step_w, y0 + H - h, step_w, h,
                              acc if i == n - 1 else _blend(base, WHITE, 0.55 - 0.07 * i)))

    for shp in out:
        tag_motif(shp, loud=True)
    # After tagging, so the declaration COMPOSES with the motif tag instead of replacing it.
    _why = {"radial": "the ray fan's origin sits outside the frame — rays that all meet inside it "
                      "read as starburst clip-art",
            "lattice": "the weave continues past the trim; members that stop at the edge read as a "
                       "drawn box, not a fabric",
            "orbit": "the orbital centre is off-page — that is what makes these read as arcs of a "
                     "much larger circle rather than as rings"}.get(kind, "")
    for shp in bleeders:
        bleed_intent(shp, _why or "this device is drawn to run off the canvas")
    if legend:
        # `ly=None` on purpose: motif_legend measures the key and places it against the deck's own
        # safe band. Passing a coordinate here is what kept the two-line key inside the reserved
        # footer band even after motif_legend learned to place itself — the caller's guess simply
        # overrode the measurement.
        #
        # WHERE it goes is measured too, against the device's own ink. Bottom-left was a guess that
        # happened to work on 16:9 and failed the moment the canvas changed shape: on a 9:16 story
        # page a `radial` ray runs straight through the key (RULE_THROUGH_TEXT, correctly). So the
        # four corners of the safe band are scored against the DEVICE geometry — rotated members
        # reconstructed as real segments, since a shape rotates about its own centre and its frame
        # says nothing about where the drawn line is — and the quietest corner wins, with
        # bottom-left keeping its tie-break.
        # the key's real ink: glyph + gap (~0.45in) + its words at motif_legend's 9.5pt, in the
        # deck face — measured the same way the gate measures it, substituted face included
        _kw = 0.45 + _natural_width_in([(str(legend), False)], 9.5, FONT)
        lx, ly = legend_at if legend_at else _legend_anchor(slide, out, sw, sh_h, ink_w=_kw)
        probe_y = ly if ly is not None else sh_h - 0.55
        ink, lw_avail = None, sw - lx - 0.6
        for (rx, ry, rw, rh), fill in reversed(grounds):
            if rx - 0.01 <= lx <= rx + rw + 0.01 and ry - 0.01 <= probe_y <= ry + rh + 0.01:
                ink = _legible_ink(fill)
                # A key that runs off its own colour field reads as two half-legends and trips
                # ESCAPES_CARD — measured on the scaffold's `seam`, where the default 4.4in width
                # crossed the seam into the other register. Fit it to the field it sits on.
                lw_avail = min(lw_avail, (rx + rw) - lx - 0.25)
                break
        if lw_avail < 2.2:
            lw_avail = sw - lx - 0.6                  # too narrow to be a key: let it span instead
        motif_legend(slide, legend, x=lx, y=ly, w=max(2.2, min(4.4, lw_avail)), color=acc, ink=ink,
                     glyph="rule")
    return out


def backdrop_motif(slide, *, kind="grid", color=None, spacing=0.6, accent_disc=None,
                   disc_at=None, disc_r=0.7):
    """A FAINT full-bleed texture + optional accent disc, to bookend a deck on its cover and closer
    as one object. Keep it faint (≈#EEE) so it never fights body content.

    `kind='grid'` (default) = evenly-weighted rules at `spacing`. `kind='graph'` = graph paper:
    the same rules with every 5th one drawn heavier, so the surface reads as squared paper rather
    than a screen grid. `kind='rule'` = horizontal rules only (a ledger/manuscript ground)."""
    if kind not in ("grid", "graph", "rule"):
        # Raise rather than default to 'grid'. `kind` sat in the signature unread while the
        # docstring advertised "grid / graph-paper", so a deck that asked for graph paper got a
        # screen grid and nothing said so. A wrong name is now louder than a wrong texture.
        raise ValueError("backdrop_motif(kind={!r}): unknown motif. One of: grid · graph · rule."
                         .format(kind))
    sw, sh = _slide_size(slide)
    c = color or RGBColor(0xEE, 0xEE, 0xEE)
    major = _blend(c, DEEP, 0.28)                   # graph paper's every-5th rule, a touch darker
    if kind != "rule":
        for i in range(int(sw / spacing) + 1):
            hv = kind == "graph" and i % 5 == 0
            box(slide, i * spacing - 0.004, 0, 0.014 if hv else 0.008, sh, fill=major if hv else c)
    for j in range(int(sh / spacing) + 1):
        hv = kind == "graph" and j % 5 == 0
        box(slide, 0, j * spacing - 0.004, sw, 0.014 if hv else 0.008, fill=major if hv else c)
    if accent_disc is not None:
        cx, cy = disc_at or (sw - 1.6, 1.4)
        o = _flat(slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - disc_r), Inches(cy - disc_r), Inches(2 * disc_r), Inches(2 * disc_r)))
        o.fill.solid(); o.fill.fore_color.rgb = accent_disc; o.line.fill.background(); o.shadow.inherit = False


_ARROW_SHAPE = {"right": MSO_SHAPE.RIGHT_ARROW, "left": MSO_SHAPE.LEFT_ARROW,
                "up": MSO_SHAPE.UP_ARROW, "down": MSO_SHAPE.DOWN_ARROW}

def arrow(slide, x, y, w, h, color=BLUE, direction="right"):
    """A solid block arrow. **Point it in the direction the flow actually moves.**
    `direction` is "right" (default), "left", "up", or "down". For a vertical flow —
    e.g. two stacked boxes (problem on top, solution below) — use "down" (or "up"), NOT a
    sideways arrow: a left/right arrow between vertically-stacked blocks reads as wrong.
    For an up/down arrow give it a tall, narrow box (small w, larger h); for left/right a
    wide, short box. The arrow fills the (w, h) box you pass."""
    shape = _ARROW_SHAPE.get(direction.lower(), MSO_SHAPE.RIGHT_ARROW)
    a = _flat(slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)))
    a.fill.solid(); a.fill.fore_color.rgb = color
    a.line.fill.background(); a.shadow.inherit = False
    try: a.adjustments[0] = 0.55; a.adjustments[1] = 0.55
    except Exception: pass
    return a


def arrow_label(slide, x, y, w, h, label, color=BLUE, size=9, lab_c=None, box_w=1.3, bold=True,
                direction="right"):
    """An arrow with its label snug against it — so connector labels (a verb, a transform
    name, a step — e.g. 'encode', 'train', 'merge', 'step 2') stay tight to the arrow rather
    than drifting. **Pass `direction` to match the flow** (right/left/up/down, same as
    `arrow`): for a horizontal arrow the label sits centred just above it; for a **vertical**
    (up/down) arrow it sits centred just to the **right** of it (placing it above a vertical
    arrow would read as belonging to the box above). `box_w` is the (transparent) label-box
    width; shrink it when the arrow sits in a narrow gap. Returns the arrow."""
    lab_c = lab_c or color
    th = size / 72.0 * 1.3
    if direction.lower() in ("up", "down"):
        text(slide, x + w + 0.06, y + h / 2.0 - th / 2.0, box_w, th + 0.04,
             [[(label, size, lab_c, bold, False)]], align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    else:
        text(slide, x + w / 2.0 - box_w / 2.0, y - th - 0.04, box_w, th + 0.04,
             [[(label, size, lab_c, bold, False)]], align=PP_ALIGN.CENTER, space_after=0)
    return arrow(slide, x, y, w, h, color=color, direction=direction)


# ====================================================================== images
def _round_pic_geom(pic, radius_in, w_in, h_in):
    """Give a placed picture rounded corners (so an image matches a rounded card/frame around it).
    `radius_in` is the corner radius in inches, applied to the picture's ACTUAL placed size."""
    ss = max(0.01, min(w_in, h_in))
    adj = int(max(0.0, min(0.5, radius_in / ss)) * 100000)
    g = pic._element.spPr.find(qn('a:prstGeom'))
    if g is None:
        return
    g.set('prst', 'roundRect')
    av = g.find(qn('a:avLst'))
    if av is None:
        av = g.makeelement(qn('a:avLst'), {}); g.append(av)
    for gd in list(av):
        av.remove(gd)
    av.append(av.makeelement(qn('a:gd'), {'name': 'adj', 'fmla': f'val {adj}'}))


PIC_SHAPES = ("ellipse", "arch", "snip", "notch", "blob")
_A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def _pic_geom(pic, shape, w_in, h_in, seed=0):
    """Clip a picture to `shape`. prstGeom where OOXML has one (ellipse, arch, snip); custGeom for
    the two it lacks (notch: a rect with a concave quarter-circle bite at the top-right; blob: a
    smooth closed outline, varied by `seed`). Verified 2026-10-03: LibreOffice clips pictures to
    both kinds, so the mask reaches the render, not just the XML."""
    import random
    spPr = pic._element.spPr
    old = spPr.find(qn("a:prstGeom"))
    if old is None:
        old = spPr.find(qn("a:custGeom"))
    if shape in ("ellipse", "arch", "snip"):
        prst, adj = {"ellipse": ("ellipse", {}),
                     "arch": ("round2SameRect", {"adj1": 50000, "adj2": 0}),
                     "snip": ("snip2DiagRect", {"adj1": 0, "adj2": 16667})}[shape]
        g = spPr.makeelement(qn("a:prstGeom"), {"prst": prst})
        av = g.makeelement(qn("a:avLst"), {})
        g.append(av)
        for k, v in adj.items():
            av.append(av.makeelement(qn("a:gd"), {"name": k, "fmla": "val {}".format(v)}))
    else:
        W, H = int(Inches(w_in)), int(Inches(h_in))
        if shape == "notch":
            n = int(0.24 * min(W, H))
            path = ('<a:path w="{W}" h="{H}"><a:moveTo><a:pt x="0" y="0"/></a:moveTo>'
                    '<a:lnTo><a:pt x="{x0}" y="0"/></a:lnTo>'
                    '<a:arcTo wR="{n}" hR="{n}" stAng="10800000" swAng="-5400000"/>'
                    '<a:lnTo><a:pt x="{W}" y="{H}"/></a:lnTo><a:lnTo><a:pt x="0" y="{H}"/></a:lnTo>'
                    '<a:close/></a:path>').format(W=W, H=H, n=n, x0=W - n)
        else:                                               # blob
            rnd = random.Random(seed)
            N = 8
            pts = []
            for i in range(N):
                a = 2 * math.pi * i / N
                rho = 1.0 - 0.14 * rnd.random()
                pts.append((W / 2 + W / 2 * rho * math.cos(a), H / 2 + H / 2 * rho * math.sin(a)))

            def cl(v, hi):                                  # keep every point inside the frame
                return int(min(max(v, 0), hi))
            segs = []
            for i in range(N):
                p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
                c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
                c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
                segs.append('<a:cubicBezTo><a:pt x="{}" y="{}"/><a:pt x="{}" y="{}"/>'
                            '<a:pt x="{}" y="{}"/></a:cubicBezTo>'.format(
                                cl(c1[0], W), cl(c1[1], H), cl(c2[0], W), cl(c2[1], H),
                                cl(p2[0], W), cl(p2[1], H)))
            path = ('<a:path w="{W}" h="{H}"><a:moveTo><a:pt x="{x}" y="{y}"/></a:moveTo>{s}'
                    '<a:close/></a:path>').format(W=W, H=H, x=cl(pts[0][0], W),
                                                  y=cl(pts[0][1], H), s="".join(segs))
        g = parse_xml(
            '<a:custGeom xmlns:a="{ns}"><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            '<a:rect l="0" t="0" r="r" b="b"/><a:pathLst>{p}</a:pathLst></a:custGeom>'.format(
                ns=_A_NS, p=path))
    if old is not None:
        old.addprevious(g)
        spPr.remove(old)
    else:
        xfrm = spPr.find(qn("a:xfrm"))
        if xfrm is not None:
            xfrm.addnext(g)
        else:
            spPr.insert(0, g)


PICTURE_MAX_PPI = 300   # pixels per SHOWN inch kept in the file: ~2x a 1080p projector, past print
SVG_ICONS = True        # embed icons.icon_png()'s vector beside its PNG (svgBlip); False = PNG only


def _attach_svg(pic, png_path):
    """Give a picture placed from an icon_png() raster its vector twin as an `asvg:svgBlip` — the
    PNG stays as the fallback. python-pptx cannot add SVG (issue #1112), so the part, relationship
    and extension are written here. No sibling vector (any non-icon image) = untouched."""
    from icons import svg_sibling
    from pptx.opc.package import Part
    svg_path = svg_sibling(png_path)
    if not (SVG_ICONS and _os_rg.path.exists(svg_path)
            and _os_rg.path.getmtime(svg_path) >= _os_rg.path.getmtime(png_path) - 1):
        return
    with open(svg_path, "rb") as fh:
        blob = fh.read()
    slide_part = pic.part
    part = Part(slide_part.package.next_partname("/ppt/media/image%d.svg"), "image/svg+xml",
                slide_part.package, blob)
    rid = slide_part.relate_to(part, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    pic._element.blipFill.blip.append(parse_xml(
        '<a:extLst %s><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}"><asvg:svgBlip '
        'xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="%s"/>'
        '</a:ext></a:extLst>' % (nsdecls("a", "r"), rid)))


def _cap_ppi(path, in_per_px, max_ppi):
    """A photo far denser than it is shown (a 6000 px camera JPEG in a 4 in frame) is resampled to
    `max_ppi` at its shown size into a temp file; anything else comes back as `path` untouched.
    JPEG/PNG only (a GIF keeps its frames); the ICC profile is kept so colours do not shift."""
    if not max_ppi:
        return path
    import tempfile
    from PIL import Image
    with Image.open(path) as im:
        ppi = 1.0 / in_per_px
        if im.format not in ("JPEG", "PNG") or ppi <= 1.25 * max_ppi or im.width * im.height <= 1e6:
            return path                  # icons and small figures weigh nothing: left as they are
        k = max_ppi / ppi
        size = (max(1, round(im.width * k)), max(1, round(im.height * k)))
        out = im.resize(size, Image.LANCZOS)
        icc = im.info.get("icc_profile")
        fd, tmp = tempfile.mkstemp(suffix=".jpg" if im.format == "JPEG" else ".png",
                                   prefix="pic_capped_")
        _os_rg.close(fd)
        kw = {"icc_profile": icc} if icc else {}
        if im.format == "JPEG":
            out.save(tmp, "JPEG", quality=90, subsampling=0 if im.mode == "L" else 2, **kw)
        else:
            out.save(tmp, "PNG", optimize=True, **kw)
    return tmp


def picture(slide, path, x, y, w, h, fit="contain", alt=None, round=False, r=None, *,
            shape=None, rotation=0.0, focus=(0.5, 0.5), seed=0, max_ppi=PICTURE_MAX_PPI):
    """Place an image in a frame without distorting it.

    `fit="contain"` shows the whole image inside the frame, letterboxed by whitespace.
    Use it for source figures, charts, screenshots, and anything whose edges/labels matter.
    `fit="cover"` fills the frame and crops evenly from the long dimension. Use it for
    decorative plates, photo panels, and generated atmosphere where edge crop is acceptable.

    `round=True` (or `r=<inches>`) gives the image ROUNDED corners — match this to the deck's
    cards/panels so a square photo doesn't sit among rounded blocks (a consistency tell). For an
    image inside a rounded frame, use a radius ≈ the frame's radius minus the border so the curves
    stay concentric. Default radius is 8% of the image's shorter side.

    `shape=` masks / clips the image to an editorial form: "ellipse" (a circle in a square frame),
    "arch" (rounded top), "snip" (two chamfered corners), "notch" (a concave bite at the
    top-right — room for a badge or arrow chip), "blob" (an organic outline; `seed=` varies it).
    Use `fit="cover"` with a shape — the frame is filled and the crop keeps the image's aspect;
    `focus=(fx, fy)` (0..1) aims the crop window (0 = keep the left/top edge), so a face is not
    cut off. `shape` and `round`/`r` are mutually exclusive. `rotation=` tilts the picture
    clockwise in degrees (a pinned print, a tilted polaroid); both gates measure it where it paints.

    Pass `alt` for informative images; pass `alt=""` for decorative plates. A JPEG/PNG denser than
    `max_ppi` pixels per shown inch (default 300) goes into the file resampled to that density —
    camera photos otherwise make a deck tens of MB; `max_ppi=None` keeps the original. Returns the
    picture shape. Requires Pillow for reliable aspect-ratio reads, matching the rest of
    deckkit's image/equation helpers.
    """
    import os
    from PIL import Image
    if not os.path.exists(path):
        raise FileNotFoundError(f"picture(): image not found: {path} — generate it first, or fix the path")
    with Image.open(path) as im:
        iw, ih = im.size
    if iw <= 0 or ih <= 0:
        raise ValueError(f"cannot read image dimensions for {path}")

    if shape is not None and shape not in PIC_SHAPES:
        raise ValueError("picture(): shape must be one of {} (got {!r})".format(PIC_SHAPES, shape))
    if shape is not None and (round or r is not None):
        raise ValueError("picture(): pass shape= OR round=/r=, not both")
    try:
        fx, fy = (float(v) for v in focus)
    except (TypeError, ValueError):
        raise ValueError("picture(): focus must be a pair (fx, fy) of numbers 0..1, e.g. (0.5, 0.0) "
                         "keeps the top edge; got {!r}".format(focus)) from None
    if not (0.0 <= fx <= 1.0 and 0.0 <= fy <= 1.0):
        raise ValueError("picture(): focus must be within (0..1, 0..1), got {!r}".format(focus))

    img_ar = iw / ih
    frame_ar = w / h
    fit = fit.lower()
    if fit in ("contain", "cover"):
        in_per_px = min(w / iw, h / ih) if fit == "contain" else max(w / iw, h / ih)
        src, path = path, _cap_ppi(path, in_per_px, max_ppi)
    if fit == "contain":
        if frame_ar > img_ar:
            ph = h
            pw = h * img_ar
            px = x + (w - pw) / 2
            py = y
        else:
            pw = w
            ph = w / img_ar
            px = x
            py = y + (h - ph) / 2
        pic = slide.shapes.add_picture(path, Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
    elif fit == "cover":
        pic = slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
        if img_ar > frame_ar:                 # the crop window is aimed by `focus` (0.5 = centred)
            crop = 1.0 - frame_ar / img_ar
            pic.crop_left, pic.crop_right = crop * fx, crop * (1.0 - fx)
        elif img_ar < frame_ar:
            crop = 1.0 - img_ar / frame_ar
            pic.crop_top, pic.crop_bottom = crop * fy, crop * (1.0 - fy)
    else:
        raise ValueError("fit must be 'contain' or 'cover'")
    if path != src:                           # the resampled copy now lives in the package
        os.remove(path)
    _attach_svg(pic, src)

    if round or r is not None:
        pwp, php = (pw, ph) if fit == "contain" else (w, h)
        _round_pic_geom(pic, r if r is not None else 0.08 * min(pwp, php), pwp, php)
    if shape is not None:
        pwp, php = (pw, ph) if fit == "contain" else (w, h)
        _pic_geom(pic, shape, pwp, php, seed=seed)
    if rotation:
        pic.rotation = float(rotation)
    if alt is not None:
        alt_text(pic, alt)
    return pic


def choropleth(slide, x, y, w, h, data, mapname="europe", *, title=None, accent=None, accent2=None,
               scale="seq", vmin=None, vmax=None, unit=None, source=None, legend=True, dark=False,
               no_data=None, img_path=None):
    """A value-shaded MAP — the right form for a value PER GEOGRAPHIC REGION (per country / per
    province), where a `dot_strip` or bar loses the spatial story. Renders a real base map
    (``mapname`` = 'europe' | 'world' | 'china') from public-domain geometry via ``scripts/maps.py``,
    colours each region by ``data`` on a light→``accent`` ramp, and draws a NATIVE title + gradient
    legend (so titles/units render in any language, CJK included, unlike text baked into the raster).

    ``data`` = ``{region: value}``. Keys: ISO-3166 alpha-2/alpha-3 or the English name for
    europe/world (``{"DE": 3.1, "FR": 7.3}``); the province name or adcode for china
    (``{"广东省": 100, "北京市": 95}``). Regions with no datum take the neutral ``no_data`` fill;
    unmatched keys AND non-finite/None values are reported and drawn as no-data (a blank region means
    NO DATA, not zero — check the printed notice and fix any typo/ISO before shipping).

    **Shade a RATE / share / per-capita / index — not a raw COUNT** (a total just re-draws population/
    area; big regions always go dark). ``scale='seq'`` (default, one-directional magnitude) or ``'div'``
    (signed / around a reference — the ramp is zero-centred so the neutral colour == 0, unless you pass
    explicit symmetric ``vmin``/``vmax``; ``accent2`` sets the opposite pole). ``vmin``/``vmax`` fix the
    range; ``unit`` labels the legend; ``source`` adds a caption. Requires matplotlib (already a deck
    dependency); geometry is fetched once and cached like icons. Returns the bottom y.
    See references/data-viz.md (choropleth + the counts-not-rates anti-pattern) and form-selection.md."""
    import os
    import tempfile
    import maps as _maps
    import math as _math
    acc = BLUE if accent is None else accent
    acc_hex = (acc if isinstance(acc, str) else str(acc)).lstrip("#").upper()   # bare 'RRGGBB'
    vals = [v for v in data.values() if isinstance(v, (int, float)) and _math.isfinite(v)]
    lo = vmin if vmin is not None else (min(vals) if vals else 0.0)
    hi = vmax if vmax is not None else (max(vals) if vals else 1.0)
    if scale == "div" and vmin is None and vmax is None:      # zero-centre so neutral == 0 (matches map)
        m = max(abs(lo), abs(hi), 1e-9); lo, hi = -m, m
    if hi <= lo:
        hi = lo + 1.0
    nd = no_data if no_data is not None else ("2A2E38" if dark else "E7E9F0")
    ink = WHITE if dark else DEEP
    # 1) render the language-agnostic map (geometry only — title/legend are native, below)
    tmp = img_path or tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
    _maps.choropleth_png(tmp, data, mapname, accent="#" + acc_hex, accent2=accent2, scale=scale,
                         vmin=lo, vmax=hi, no_data="#" + str(nd).lstrip("#"),
                         title=None, legend=False, dark=dark)
    ty = y
    if title:
        text(slide, x, ty, w, 0.4, [[(title, 16, ink, True, False, DISPLAY or FONT)]], space_after=0)
        ty += 0.52
    leg_h = (0.62 if unit else 0.5) if legend else (0.24 if source else 0.0)
    map_bottom = y + h - leg_h
    # too short to fit a map AND a legend → drop the legend rather than overlap it silently
    if legend and (map_bottom - ty) < 0.6:
        legend = False; leg_h = 0.24 if source else 0.0; map_bottom = y + h - leg_h
    picture(slide, tmp, x, ty, w, max(0.4, map_bottom - ty), fit="contain")
    if img_path is None:
        try:
            os.remove(tmp)                 # python-pptx already embedded the bytes
        except OSError:
            pass
    # 2) native gradient legend (CJK-safe) — matches the map ramp: light→accent (seq) or pole↔pole (div)
    if legend:
        lw, lh = min(2.4, w * 0.42), 0.16
        lx = x
        lyy = y + h - leg_h + (0.22 if unit else 0.06)
        if scale == "div":
            neg, pos = _maps._div_poles("#" + acc_hex, accent2)
            stops = [(0.0, neg.lstrip("#"), 1.0), (0.5, "F5F5F7", 1.0), (1.0, pos.lstrip("#"), 1.0)]
        else:
            _r, _g, _b = (int(acc_hex[i:i + 2], 16) for i in (0, 2, 4))
            light = "%02X%02X%02X" % tuple(int(c + 0.88 * (255 - c)) for c in (_r, _g, _b))
            stops = [(0.0, light, 1.0), (1.0, acc_hex, 1.0)]
        box(slide, lx, lyy, lw, lh, grad=stops, grad_angle=0.0, round=True, r=0.03)  # box() disables shadow

        def _f(v):
            return f"{v:.0f}" if (abs(v) >= 10 or float(v).is_integer()) else f"{v:.1f}"
        text(slide, lx, lyy + lh + 0.02, lw, 0.2, [[(_f(lo), 9.5, MUTE, False, False, FONT)]], space_after=0)
        if scale == "div":                                    # mid (0) tick so the neutral point is labelled
            text(slide, lx, lyy + lh + 0.02, lw, 0.2, [[(_f((lo + hi) / 2), 9.5, MUTE, False, False, FONT)]],
                 align=PP_ALIGN.CENTER, space_after=0)
        text(slide, lx, lyy + lh + 0.02, lw, 0.2, [[(_f(hi), 9.5, MUTE, False, False, FONT)]],
             align=PP_ALIGN.RIGHT, space_after=0)
        if unit:
            text(slide, lx, lyy - 0.24, w - lx, 0.22, [[(unit, 9.5, MUTE, False, False, FONT)]], space_after=0)
    if source:
        text(slide, x, y + h - 0.20, w, 0.2, [[(source, 8.5, MUTE, False, False, FONT)]],
             align=(PP_ALIGN.RIGHT if legend else PP_ALIGN.LEFT), space_after=0)
    return y + h


def icon(slide, png, x, y, size, *, alt=None, disc=None, disc_pad=None):
    """Place a square icon PNG (use `scripts/icons.py`'s `icon_png()` to fetch+recolor+rasterize
    an open-licensed SVG first). `size` is the icon's edge in inches — keep it small and consistent
    (≈0.32–0.5 in; an icon should read at ~heading size, never bigger than the title).

    `disc=<hex>` draws a soft rounded **tinted tile** behind the icon (a common, tidy treatment —
    an accent-tinted square with the icon centred); `disc_pad` is the inset of the icon inside the
    tile. Pass `alt` for a screen-reader label (icons are decorative-ish, but if it carries meaning
    give it alt text AND a visible text label — never rely on the icon alone). Returns the picture
    shape. The icon must sit in ONE consistent family/size/colour across the deck (see icons.md)."""
    if disc:
        if isinstance(disc, str):
            disc = disc.lstrip("#")
        pad = disc_pad if disc_pad is not None else 0.22 * size   # icon ≈56% of the tile
        box(slide, x, y, size, size, fill=disc, round=True, r=0.11 * size)
        return picture(slide, png, x + pad, y + pad, size - 2 * pad,
                       size - 2 * pad, fit="contain", alt=alt)
    return picture(slide, png, x, y, size, size, fit="contain", alt=alt)


def icon_card(slide, x, y, w, h, png, title, body="", *, fill=None, line=None,
              icon_size=0.42, accent=BLUE, ink=DEEP, body_c=SLATE, disc=None, pad=0.26):
    """A card with the **icon in the UPPER-LEFT corner**, then a title and optional body below —
    the clean "feature card" pattern. Use a row of these (built from one `columns(n)` grid) to label
    categories/features/sections; keep the SAME icon family, size, and colour across every card so
    they read as a system (CRAP Repetition).

    `png` is a placed icon PNG (recolour it to `accent` via icons.py first); `disc=<hex>` puts the
    icon in a tinted tile. `fill`/`line` style the card (defaults to a hairline-bordered light card).
    Title sits at ~heading size, body smaller — never let the icon exceed the title. Returns the
    card's bottom y."""
    box(slide, x, y, w, h, fill=fill if fill is not None else WHITE,
        line=line if line is not None else RGBColor(0xE3, 0xE8, 0xEE), line_w=1.0, round=True)
    icon(slide, png, x + pad, y + pad, icon_size, disc=disc)
    ty = y + pad + icon_size + 0.16
    text(slide, x + pad, ty, w - 2 * pad, 0.34,
         [[(title, 15, ink, True, False, DISPLAY or FONT)]], space_after=0)
    if body:
        text(slide, x + pad, ty + 0.34, w - 2 * pad, h - (ty + 0.34 - y) - pad * 0.5,
             [[(body, 12, body_c, False, False)]], space_after=0, line_spacing=1.02)
    return y + h


def icon_tile(slide, x, y, size, png, *, shape="circle", fill=None, grad=None, grad_angle=120.0,
              ring=None, ring_w=1.6, glass=False, sheen=False, pad=None, alt=None, glyph=None):
    """Place an icon inside a STYLED TILE — the versatile alternative to a bare monochrome drop.
    The same recolored icon reads very differently by container, so vary the treatment to fit the
    deck instead of always using a flat glyph (see references/icons.md "treatments"):

      shape : "circle" (disc), "squircle" (rounded square), or "square".
      fill  : a solid tile colour (hex/RGBColor). Omit for no fill (pair with `ring`/`glass`).
      grad  : a two-stop gradient tile — `(c0, c1)` or a full `[(pos,colour,alpha),…]` list —
              overriding `fill`. Gives depth a flat fill lacks (the glassy header-disc look);
              `grad_angle` is the linear direction in degrees (0=→, 90=↓).
      ring  : an accent OUTLINE colour → a badge (icon inside a thin coloured ring).
      glass : True → a frosted translucent tile (low-alpha tint of `fill` + white rim) for
              dark / glowing / photographic backgrounds (pair with `glow()`).
      sheen : True → a soft top highlight (the glassy edge in modern decks).
      glyph : the icon's INK colour (what you passed to `icon_png(..., color=)`). Pass it and the
              tile is GUARANTEED to clear WCAG non-text 3:1 against the glyph — the tile is auto-
              nudged away from the glyph's luminance only as far as needed (prints a one-line notice
              if it adjusts). ALWAYS pass it: a dark glyph on a dark tile (or a same-hue pair, e.g.
              a teal glyph on an aqua tile) is invisible, and this is the one place that's caught by
              construction rather than only at render (`references/icons.md` "contrast").

    `size` is the tile edge in inches; the icon is inset by `pad` (default ≈26% so the glyph sits
    at ~50-55% of the tile — the tidy proportion). For a ROW of icons keep size/shape/treatment
    IDENTICAL across siblings (CRAP Repetition); colour-code per category by varying only the hue
    (its tile + its label), as polished decks do. Returns the icon picture shape."""
    if isinstance(grad, str):
        grad = None
    sh_kind = {"circle": MSO_SHAPE.OVAL, "squircle": MSO_SHAPE.ROUNDED_RECTANGLE,
               "square": MSO_SHAPE.RECTANGLE}.get(shape, MSO_SHAPE.OVAL)
    t = _flat(slide.shapes.add_shape(sh_kind, Inches(x), Inches(y), Inches(size), Inches(size)))
    # CONTRAST GUARD — when the caller declares the glyph's ink colour, guarantee the tile it sits
    # ON clears the WCAG non-text 3:1 bar, auto-nudging the tile away from the glyph's luminance
    # (toward white for a dark glyph, toward near-black for a light one) only as far as needed. This
    # makes a low-contrast icon-on-tile impossible by construction, not just flagged after the fact.
    if glyph is None and not glass:
        glyph = _png_dominant_ink(png)   # auto-read the icon's ink so the guard always runs
    if glyph is not None and not glass:
        g = _as_rgbc(glyph)
        to_end = WHITE if contrast_ratio(g, WHITE) >= contrast_ratio(g, _BLACK) else _BLACK
        def _guard(cols):
            cols = [_as_rgbc(c) for c in cols]
            if all(contrast_ratio(g, c) >= 3.0 for c in cols):
                return cols, False
            for tt in (0.25, 0.5, 0.75, 1.0):
                adj = [_blend(c, to_end, tt) for c in cols]
                if all(contrast_ratio(g, c) >= 3.0 for c in adj):
                    return adj, True
            return [_blend(c, to_end, 1.0) for c in cols], True
        if grad is not None:
            stops = _norm_stops(grad)
            cols, fixed = _guard([s[1] for s in stops])
            grad = [(stops[i][0], cols[i], stops[i][2]) for i in range(len(stops))]
        elif fill is not None:
            cols, fixed = _guard([fill]); fill = cols[0]
        else:
            fixed = False
        if fixed:
            print(f"[deckkit] icon_tile: tile nudged for glyph contrast (glyph #{_hex(g)} needed ≥3:1)")
    if glass:
        tint = _as_rgb(fill) if fill is not None else WHITE
        _grad_fill(t, [(0.0, tint, 0.20), (1.0, tint, 0.06)], angle=grad_angle)
    elif grad is not None:
        _grad_fill(t, grad, angle=grad_angle)
    elif fill is not None:
        t.fill.solid(); t.fill.fore_color.rgb = _as_rgb(fill)
    else:
        t.fill.background()
    if ring is not None:
        t.line.color.rgb = _as_rgb(ring); t.line.width = Pt(ring_w)
    elif glass:
        t.line.color.rgb = WHITE; t.line.width = Pt(1.0)
    else:
        t.line.fill.background()
    t.shadow.inherit = False
    if shape == "squircle":
        try: t.adjustments[0] = 0.24
        except Exception: pass
    if sheen:
        # a faint white highlight across the top — sells the glassy edge
        hh = size * 0.5
        sh = _flat(slide.shapes.add_shape(
            MSO_SHAPE.OVAL if shape == "circle" else MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x + size * 0.12), Inches(y + size * 0.06), Inches(size * 0.76), Inches(hh)))
        _grad_fill(sh, [(0.0, WHITE, 0.40), (1.0, WHITE, 0.0)], angle=90.0)
        sh.line.fill.background(); sh.shadow.inherit = False
    pad = pad if pad is not None else 0.26 * size
    return picture(slide, png, x + pad, y + pad, size - 2 * pad, size - 2 * pad,
                   fit="contain", alt=alt)


def icon_badge(slide, x, y, size, png, *, ring=MAGENTA, ring_w=1.8, fill=None, alt=None):
    """An icon inside a thin accent RING — a light, outlined treatment that reads as a badge
    (good on a light deck where a solid tile would feel heavy). Thin wrapper over `icon_tile`."""
    return icon_tile(slide, x, y, size, png, shape="circle", fill=fill, ring=ring,
                     ring_w=ring_w, alt=alt)


def icon_ghost(slide, png, x, y, size, *, alt=""):
    """An OVERSIZED, FAINT icon used as a watermark behind a card's content (the ghost-glyph
    treatment that adds texture without clutter). Place it FIRST, then draw text/blocks on top.
    Recolor the PNG to a very light tint (icons.py `color=<pale hue>`) so it never competes with
    the text — this helper only sizes/places it big; the faintness comes from the recolor. Pass a
    big `size` (it may bleed past the card edge for effect). Decorative → `alt=""` by default."""
    return picture(slide, png, x, y, size, size, fit="contain", alt=alt)


def cjk_numeral(n, style="formal"):
    """CJK numeral string for n (1–99) — for East-Asian section markers (壹·贰·叁 …).
    style='formal' (壹贰叁肆伍陆柒捌玖拾, 大写) or 'simple' (一二三…). Use as a numeral marker on an
    ink/traditional CJK deck instead of Latin "01/02" (see references/east-asian-aesthetic.md)."""
    d = "〇一二三四五六七八九" if style == "simple" else "〇壹贰叁肆伍陆柒捌玖"
    ten = "十" if style == "simple" else "拾"
    n = int(n)
    if n < 0 or n > 99:
        return str(n)
    if n < 10:
        return d[n]
    if n < 20:
        return ten + (d[n - 10] if n > 10 else "")
    return d[n // 10] + ten + (d[n % 10] if n % 10 else "")


def seal(slide, x, y, size, char, *, fill=None, tcolor=None, shape="square",
         rounded=True, border=True):
    """A red SEAL / chop stamp with a 1–2 char CJK mark — the signature East-Asian accent
    (印章). Filled vermilion square with a light char by default (阴文); on a warm-paper ink
    deck it's the single spot of red. `shape="circle"` for a round seal; `border=True` adds the
    classic thin inner rule. Pass `fill` to override the seal colour, `tcolor` the char colour.
    Keep it SMALL (≈0.45–0.8 in) and use ONE per slide — it's a signature, not a sticker.
    Set deckkit.EADISPLAY (e.g. 'KaiTi') so the mark renders in a brush face, not tofu."""
    f = fill if fill is not None else RGBColor(0xA5, 0x2A, 0x2A)
    tc = tcolor if tcolor is not None else RGBColor(0xF5, 0xF1, 0xE8)
    if shape == "circle":
        sh = _flat(slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size)))
        sh.fill.solid(); sh.fill.fore_color.rgb = f; sh.line.fill.background()
    else:
        box(slide, x, y, size, size, fill=f, round=rounded, r=0.1 * size)
    if border:
        inset = 0.1 * size
        if shape == "circle":
            b = _flat(slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + inset), Inches(y + inset),
                                       Inches(size - 2 * inset), Inches(size - 2 * inset)))
            b.fill.background(); b.line.color.rgb = tc; b.line.width = Pt(1.0)
        else:
            box(slide, x + inset, y + inset, size - 2 * inset, size - 2 * inset,
                fill=None, line=tc, line_w=1.0, round=rounded, r=0.08 * size)
    fs = max(10, int(size * 72 * (0.42 if len(char) > 1 else 0.5)))
    fam = EADISPLAY or EAFONT or DISPLAY or FONT
    text(slide, x, y, size, size, [[(char, fs, tc, True, False, fam)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0, line_spacing=0.9)
    return x + size


def make_gif(frames, out_path, *, fps=12, loop=0, max_px=None, optimize=True):
    """GENERATE an optimised, looping animated GIF from frames — the build-step that FEEDS `gif()`
    (embed) and `gif_poster()` (review). Use it for a COMPUTED result whose *motion is the point*:
    a simulation, a k-space fill, a denoising / training trajectory, a chart that builds up, a rotating
    model. Compute the frames in the deck's asset step (like the static figures), stitch them here,
    then place with `gif()`.

    `frames` = a list where each frame is a `PIL.Image`, a NumPy array (`HxW` grey or `HxWx3/4`;
    float arrays are read as 0..1, uint8 as 0..255), or a path to a frame PNG. `fps` sets speed
    (per-frame duration = 1000/fps ms). `loop=0` loops forever. `max_px` caps the LONGER side
    (downscale) — the #1 lever on file size — and `optimize` + palette quantisation shrink it further.

    Keep it SMALL so it stays well under `gif()`'s `max_mb` and doesn't bloat the .pptx: a few-second
    loop at ~10–15 fps with the longest side ~720–960px is plenty for a slide. **The GIF encode is a
    second or two for a short clip; the real cost is COMPUTING / rendering your frames** (a matplotlib
    animation, a sim) — so a GIF slide is only as time-consuming as the animation you draw, and fits the
    same compute-it-in-the-asset-step rhythm as the static figures. Returns `out_path`.
    """
    import os
    from PIL import Image
    def _to_img(fr):
        if isinstance(fr, Image.Image):
            return fr.convert("RGB")
        if isinstance(fr, (str, os.PathLike)):
            with Image.open(fr) as im:
                return im.convert("RGB")
        # NumPy array (or anything array-like Pillow accepts)
        try:
            import numpy as _np
            a = _np.asarray(fr)
            if a.dtype.kind == "f":
                a = (_np.clip(a, 0.0, 1.0) * 255.0).round().astype("uint8")
            elif a.dtype != _np.uint8:
                a = a.astype("uint8")
            if a.ndim == 2:
                return Image.fromarray(a, "L").convert("RGB")
            if a.ndim == 3 and a.shape[2] == 4:
                return Image.fromarray(a, "RGBA").convert("RGB")
            return Image.fromarray(a, "RGB")
        except Exception as exc:
            raise TypeError(f"make_gif(): unsupported frame type {type(fr)} ({exc})")
    imgs = [_to_img(f) for f in frames]
    if not imgs:
        raise ValueError("make_gif(): no frames given")
    if max_px:
        w, h = imgs[0].size
        s = max_px / float(max(w, h))
        if s < 1.0:
            size = (max(1, round(w * s)), max(1, round(h * s)))
            imgs = [im.resize(size, Image.LANCZOS) for im in imgs]
    # quantise to a shared palette (from the most-varied frame) to keep colours stable + the file small
    pal_src = max(imgs, key=lambda im: len(im.getcolors(maxcolors=1 << 24) or [0]))
    pal = pal_src.convert("P", palette=Image.ADAPTIVE, colors=256)
    pframes = [im.quantize(palette=pal, dither=Image.FLOYDSTEINBERG) for im in imgs]
    out_path = str(out_path)
    pframes[0].save(out_path, save_all=True, append_images=pframes[1:],
                    duration=max(20, int(round(1000.0 / max(1, fps)))), loop=loop,
                    optimize=optimize, disposal=2)
    return out_path


def gif_poster(path, out_png=None, frame="first"):
    """Extract ONE representative frame of an animated GIF to a PNG — for the render/critic
    (which see only a static image) and as a check on what the deck shows when NOT in slideshow.

    Why this matters: a `.gif` placed on a slide loops only in **slideshow**. In the editor,
    in a PDF/print export, in the LibreOffice render, and to the static critic, the GIF shows
    its **first frame**. A cine / 4D / training-run GIF often starts on a blank, black, or
    "loading" frame — so the slide looks broken everywhere except live playback. Use this to
    SEE that frame and verify it reads:

      `frame="first"` (default) — frame 0, i.e. exactly what the static views show. View it; if
        it's blank/unrepresentative, get a source GIF that *starts* on a meaningful frame (there
        is no separate poster-frame for GIFs in pptx — the first frame IS the poster).
      `frame="auto"` — the frame with the most visual content (highest pixel variance), i.e. a
        good representative still to hand the critic for a legibility judgement.
      `frame="middle"` or an int index — a specific frame.

    Returns the output PNG path (defaults to `<gif>.<frame>.png`). Pillow-based; raises if the
    file isn't a readable (animated) image.
    """
    import os
    from PIL import Image, ImageSequence
    if not os.path.exists(path):
        raise FileNotFoundError(f"gif_poster(): file not found: {path}")
    frames = []
    with Image.open(path) as im:
        for fr in ImageSequence.Iterator(im):
            frames.append(fr.convert("RGB").copy())
    if not frames:
        raise ValueError(f"gif_poster(): no frames read from {path}")
    if frame == "first":
        idx = 0
    elif frame == "middle":
        idx = len(frames) // 2
    elif frame == "auto":
        # most visual content = largest per-channel variance (skips blank/loading frames)
        def score(fr):
            stat = fr.resize((64, 64))
            px = list(pixels(stat))
            n = len(px)
            mean = [sum(c) / n for c in zip(*px)]
            return sum((c - mean[i]) ** 2 for p in px for i, c in enumerate(p))
        idx = max(range(len(frames)), key=lambda i: score(frames[i]))
    else:
        idx = int(frame)
    idx = max(0, min(idx, len(frames) - 1))
    if out_png is None:
        base, _ = os.path.splitext(path)
        out_png = f"{base}.{frame if isinstance(frame, str) else 'f%d' % idx}.png"
    frames[idx].save(out_png)
    return out_png


def gif(slide, path, x, y, w, h, *, fit="contain", alt=None, max_mb=8.0, warn=True):
    """Place an **animated GIF** as live content — it stays animated and loops in PowerPoint /
    Keynote slideshow. Use for any result whose *motion is the point*: a cine / 4D / time-resolved
    sequence, a segmentation-over-time, an optimisation/training trajectory, a rotating 3D model,
    a UI/interaction loop, a physics sim.

    This is a thin, GIF-aware wrapper over `picture()`: it places the GIF **whole and undistorted**
    (`fit="contain"` — preserves the real aspect, never stretches a square cine clip to 16:9; the
    original file bytes are embedded so EVERY frame survives), sets alt-text, and adds two checks
    that catch the real failure modes:
      • **size/perf** — warns if the file exceeds `max_mb` (a heavy cine GIF bloats the .pptx and
        can stutter live; palette-optimise / downsample fps or dimensions if so);
      • **animation** — warns if the file is a *single-frame* GIF (then it's just a still — use
        `picture()`), and reports the frame count.
    It does NOT rasterise the GIF (that would freeze it). Pair with `gif_poster()` to verify the
    first frame (what the render / a PDF export shows) is representative, and label it with a deck-
    font caption + a one-line "what to watch" like any figure. Returns the picture shape.
    """
    import os
    from PIL import Image, ImageSequence
    if not os.path.exists(path):
        raise FileNotFoundError(f"gif(): file not found: {path} — fix the path or generate it first")
    n_frames = 1
    try:
        with Image.open(path) as im:
            n_frames = getattr(im, "n_frames", 1)
    except Exception:
        pass
    if warn:
        mb = os.path.getsize(path) / 1e6
        if mb > max_mb:
            print(f"gif(): WARNING {os.path.basename(path)} is {mb:.1f} MB (> {max_mb} MB) — "
                  f"palette-optimise or downsample fps/size so the .pptx stays light and plays smoothly.")
        if n_frames <= 1:
            print(f"gif(): WARNING {os.path.basename(path)} has 1 frame — it's a still, not an "
                  f"animation; use picture() instead.")
    if fit == "cover":
        # cover crops each frame's edges — rarely right for a scientific GIF; allow but flag.
        if warn:
            print("gif(): note fit='cover' crops the GIF's edges every frame — use 'contain' unless "
                  "the GIF is edge-tolerant texture.")
    return picture(slide, path, x, y, w, h, fit=fit, alt=alt)


def columns(n=2, *, slide=None, w_in=None, h_in=None, top=1.15, bottom=0.55, margin=None, gap=None,
            weights=None):
    """Return ``n`` equal-width content-column rects ``(x, y, w, h)`` with **symmetric**
    outer margins and equal gutters between columns — or, with ``weights=``, a **measured
    asymmetric split** with the same symmetric margins.

    Use this for any split slide — text+figure, two-up, three-up, image+caption — so the
    left and right regions (and the white margins flanking them) come out the SAME width.
    The most common lopsided-slide tell is a left panel and right panel of different
    widths, or a wider white margin on one side than the other; that happens when x/w are
    eyeballed per panel. Deriving every panel from one grid makes the layout balanced by
    construction:

        L, R = dk.columns(2, slide=s)         # two equal halves, equal flanking margins
        dk.bullet(s, *L[:3], items)           # text in the left half
        dk.picture(s, fig, *R, fit="contain") # figure in the right half (same width)

    **Pass ``slide=`` so the grid matches the deck's REAL size** — the width/height are then
    read from the presentation, so it stays symmetric on a 16:9, a widescreen 13.333×7.5, or
    a poster. Only the no-arg call falls back to the standard 10×5.625 deck; if you call it
    without ``slide=`` on a differently-sized deck, pass the same ``w_in``/``h_in`` you gave
    ``blank_deck`` (otherwise the right margin will be wrong — the very lopsidedness this
    helper exists to prevent).

    ``weights=`` (keyword-only, one positive number per column, ``len == n``) divides the
    usable span **proportionally** instead of equally — the constructive form of two rules
    that otherwise live only as prose: *"an intentional asymmetric split still keeps equal
    outer margins"* and the fix for *"don't strand a narrow element in a too-wide panel"*
    (give the narrow timeline/list a genuinely narrower column). Reach for it as a
    **remedy** when the plan states a split/rail ratio, not as decoration::

        rail, main = dk.columns(2, slide=s, weights=(1, 2))     # a 1/3–2/3 split (rail + main)
        L, R      = dk.columns(2, slide=s, weights=(1, 1.618))  # a golden split

    Margin/gap/slide-size logic is untouched, so equal outer margins are inherited by
    construction; a mis-sized ``weights`` tuple raises ``ValueError`` (like ``n < 1``).
    Default ``weights=None`` keeps today's equal split exactly.

    ``margin`` (outer left == outer right) and ``gap`` (between columns) default to
    ``GUTTER``. ``top``/``bottom`` reserve room for the title bar and footer. Returns a
    list of ``(x, y, w, h)`` tuples in inches, left to right.
    """
    if slide is not None:
        prs = slide.part.package.presentation_part.presentation
        if w_in is None:
            w_in = prs.slide_width / 914400
        if h_in is None:
            h_in = prs.slide_height / 914400
    w_in = 10.0 if w_in is None else w_in
    h_in = 5.625 if h_in is None else h_in
    margin = GUTTER if margin is None else margin
    gap = GUTTER if gap is None else gap
    if n < 1:
        raise ValueError("columns(n) needs n >= 1")
    if weights is not None:
        weights = list(weights)
        if len(weights) != n:
            raise ValueError(f"columns(weights=) needs exactly n={n} weights, got {len(weights)}")
        if any(wt <= 0 for wt in weights):
            raise ValueError("columns(weights=) needs every weight > 0")
    usable = w_in - 2 * margin - (n - 1) * gap
    if usable <= 0:
        raise ValueError("margins/gap leave no room for columns; reduce margin or gap")
    y = top
    h = h_in - top - bottom
    if weights is None:
        cw = usable / n
        return [(margin + i * (cw + gap), y, cw, h) for i in range(n)]
    tot = float(sum(weights))
    out, cx = [], margin
    for wt in weights:
        cw = usable * wt / tot
        out.append((cx, y, cw, h))
        cx += cw + gap
    return out


def rows(n=2, *, slide=None, w_in=None, h_in=None, x=None, y=None, w=None, top=1.15, bottom=0.55, gap=None,
         weights=None):
    """Return ``n`` equal-**height** row rects ``(x, y, w, h)`` stacked top-to-bottom with
    equal gaps — the vertical counterpart of :func:`columns`.

    ``weights=`` (keyword-only, one positive number per row, ``len == n``) divides the
    stack's usable height **proportionally** — e.g. ``rows(2, slide=s, weights=(2, 1))``
    for a tall figure band over a short caption band — with gaps and the top/bottom
    reserves unchanged, exactly like :func:`columns`; a mis-sized tuple raises
    ``ValueError``. Default ``weights=None`` keeps the equal split.

    Use it for a **vertical stack** of boxes (problem→solution, before→after, a list of
    cards) so the gaps — and any ``arrow(..., direction="down")`` connectors you drop between
    them — are **equal by construction** rather than eyeballed. Pass ``x``/``w`` to confine the
    stack to one column (e.g. the left half from ``columns``); they default to a full-width
    band inset by ``GUTTER`` (derived from the deck's real width when ``slide=`` is given)::

        L, R = dk.columns(2, slide=s)
        top_box, bot_box = dk.rows(2, slide=s, x=L[0], w=L[2], top=1.5, bottom=1.3)
        dk.chip(s, *top_box, "abandon", "used once", STEEL)
        gap_mid = bot_box[1] - (top_box[1] + top_box[3])          # the equal gap between rows
        dk.arrow(s, top_box[0] + top_box[2] / 2 - 0.11, top_box[1] + top_box[3] + (gap_mid - 0.3) / 2,
                 0.22, 0.3, direction="down")                     # centred in that gap
        dk.chip(s, *bot_box, "reuse", "flies again", ORANGE)

    Pass ``slide=`` so it matches the deck's real size. Returns ``(x, y, w, h)`` tuples,
    top to bottom.
    """
    if slide is not None:
        prs = slide.part.package.presentation_part.presentation
        if w_in is None:
            w_in = prs.slide_width / 914400
        if h_in is None:
            h_in = prs.slide_height / 914400
    w_in = 10.0 if w_in is None else w_in
    h_in = 5.625 if h_in is None else h_in
    gap = GUTTER if gap is None else gap
    x = GUTTER if x is None else x
    w = (w_in - 2 * GUTTER) if w is None else w
    y = top
    if n < 1:
        raise ValueError("rows(n) needs n >= 1")
    if weights is not None:
        weights = list(weights)
        if len(weights) != n:
            raise ValueError(f"rows(weights=) needs exactly n={n} weights, got {len(weights)}")
        if any(wt <= 0 for wt in weights):
            raise ValueError("rows(weights=) needs every weight > 0")
    usable = h_in - top - bottom - (n - 1) * gap
    if usable <= 0:
        raise ValueError("top/bottom/gap leave no room for rows; reduce them")
    if weights is None:
        rh = usable / n
        return [(x, y + i * (rh + gap), w, rh) for i in range(n)]
    tot = float(sum(weights))
    out, cy = [], y
    for wt in weights:
        rh = usable * wt / tot
        out.append((x, cy, w, rh))
        cy += rh + gap
    return out


CHROME_GAP = 0.05      # breathing room between the title chrome and the first content block
TITLE_BAND_DEFAULT = 1.15   # the fallback top when a slide carries no measurable title chrome


def _chrome_bottom(slide):
    """The bottom edge (inches) of this slide's TITLE chrome, or None if it has none.

    Only shapes :func:`title_bar` tagged are measured. Measuring "whatever is near the top"
    instead would be wrong on exactly the decks that matter: a `register_mark(corner="tr")` is
    chrome-height geometry in the title zone but is NOT a title, and letting it set the band top
    would push every page's content down by however large the register mark happens to be.

    Reads the XML directly rather than iterating ``slide.shapes``. That is not premature: this
    runs once per `content_band()` call, i.e. at least once per slide on every build, and
    python-pptx builds a proxy object for every shape on the slide just to expose ``.name`` —
    measured at 886us per call against 43us here, on the same slide, for the same answer. On a
    14-page build that was +8% wall-clock for a lookup of one attribute.

    A shape with no explicit ``<a:xfrm>`` (a placeholder inheriting its geometry from the layout)
    is skipped. `title_bar` always places its own chrome explicitly, so this cannot miss a title
    it tagged; a supplied template's placeholder title is not tagged and was never measured here.
    """
    best = None
    for sp in slide.shapes._spTree:
        nv = sp.find(".//" + _QN_CNVPR)
        if nv is None or nv.get("name") != CHROME_TITLE:
            continue
        off, ext = sp.find(".//" + _QN_OFF), sp.find(".//" + _QN_EXT)
        if off is None or ext is None:
            continue
        b = (int(off.get("y")) + int(ext.get("cy"))) / 914400.0
        if best is None or b > best:
            best = b
    return best


def chrome_band(slide, *, gap=CHROME_GAP, footer_gap=0.15):
    """The safe content rect ``(x, y, w, h)`` below whatever chrome is ALREADY on this slide.

    🔴 Call it immediately after drawing the chrome and before any content — at that moment
    every shape on the slide IS chrome, which is what makes the measurement exact.

    :func:`content_band` measures the chrome `title_bar` tagged, so it only knows deckkit's own
    title. This one knows nothing and measures anyway, which is what a deck with its OWN title
    treatment needs — a multi-section `style.py`, or `archetypes.py`, which builds preview slides
    for direction modules whose title geometry is unknown by construction. Those had no honest
    option but a hand-picked number: `archetypes.py` opened its content at y=1.55 for every
    direction, and a direction with a taller title, a larger kicker or a two-line title collides
    with it — on the preview slide the user approves the whole deck from.

    What it deliberately ignores, because none of it constrains where content starts:
      · anything with no explicit geometry (a placeholder inheriting from the layout);
      · a full-bleed ground — a background box is not a ceiling to sit under;
      · the deck's motif (`register_mark` / `tag_motif`) — a corner device is chrome-height
        geometry that is emphatically NOT a title, and letting it set the top would push every
        page's content down by however large the mark happens to be;
      · anything starting in the lower half — the footer is chrome too, and measuring it would
        collapse the band to nothing.
    """
    w_in, h_in = _slide_size(slide)
    lower = h_in * 0.45
    best = None
    for sh in slide.shapes:
        if _is_motif(sh):
            continue
        try:
            t, hh = sh.top, sh.height
            ww = sh.width
        except Exception:
            continue
        if t is None or hh is None or ww is None:
            continue
        t, hh, ww = t / 914400.0, hh / 914400.0, ww / 914400.0
        if t >= lower:                       # footer and other bottom chrome
            continue
        if hh >= h_in * 0.6 or (ww >= w_in * 0.98 and hh >= h_in * 0.35):
            continue                         # a full-bleed ground, not a ceiling
        b = t + hh
        if best is None or b > best:
            best = b
    top = TITLE_BAND_DEFAULT if best is None else round(best + gap, 4)
    bottom_y = h_in - FOOTER_BAND - footer_gap
    return (GUTTER, top, w_in - 2 * GUTTER, bottom_y - top)


def content_band(slide, *, top=None, footer_gap=0.15):
    """The one authoritative SAFE content rect ``(x, y, w, h)`` — below the title bar and
    **above the footer band** — read from the deck's REAL size.

    Use it instead of hand-picking 'somewhere above the footer' y-coordinates (the magic
    numbers like 4.3 / 5.05 that drift and let auto-growing blocks collide with the footer).
    The bottom edge is ``h_in - FOOTER_BAND - footer_gap``, so anything placed within the
    returned rect clears ``footer()``. Pair with :func:`vstack` / :func:`bottom_callout`.

    The TOP edge is MEASURED from the slide's own title chrome. It used to be the constant
    1.15, which is `title_bar()`'s bottom (1.100) plus a 0.05 gap — but only for a title with
    NO kicker. Add a kicker and the same call returns 1.15 for chrome that ends at 1.240, so the
    first block lands 0.09in INSIDE the title rule. That was shipping in this skill's own worked
    example, in the helper SKILL.md offers as the cure for hand-picked y-coordinates: the safe
    helper was unsafe against the deck's own default chrome. Measuring reproduces 1.15 exactly
    in the case the constant was tuned for, and is correct in the case it was not.

    Pass ``top=`` explicitly when the deck has its OWN title treatment (a custom `style.py`), or
    to override; a slide with no tagged chrome yet falls back to ``TITLE_BAND_DEFAULT``.
    """
    w_in, h_in = _slide_size(slide)
    if top is None:
        cb = _chrome_bottom(slide)
        top = TITLE_BAND_DEFAULT if cb is None else round(cb + CHROME_GAP, 4)
    y = top
    bottom_y = h_in - FOOTER_BAND - footer_gap
    return (GUTTER, y, w_in - 2 * GUTTER, bottom_y - y)


def vstack(slide, x, y, w, blocks, *, gap=GUTTER, bottom=None, anchor="top"):
    """Measured vertical packer — **equal gaps and no overlap, guaranteed by construction**.

    Unlike :func:`rows` (which returns equal *fixed*-height cells), ``vstack`` respects each
    block's CONTENT-driven height, so a callout/bullet-list/chip that auto-grows can't overflow
    its cell and collide with the block below (the recurring "raised callout overlapped the
    bullets above it" failure).

    ``blocks`` = list of ``(height_in, draw)`` where ``draw(x, y, w)`` renders the block at that
    top-left and width. Measure each height first with :func:`measure_callout` /
    :func:`measure_bullets` / :func:`measure_text` (or a figure's known aspect).

    With ``bottom`` given (e.g. from ``content_band``): raises a located error if the blocks
    can't fit (so a collision surfaces at BUILD time, not at render); ``anchor='center'`` centres
    the stack in the band and ``anchor='justify'`` spreads equal gaps to fill it — both kill the
    "too much dead-white on the bottom" tell. Returns the placed ``(x, y, w, h)`` rects.
    """
    n = len(blocks)
    if n == 0:
        return []
    heights = [h for h, _ in blocks]
    content = sum(heights)
    total = content + gap * (n - 1)
    if bottom is not None:
        avail = bottom - y
        if total > avail + 1e-6:
            raise ValueError(
                f"vstack overflow: blocks need {total:.2f}in but the band is only {avail:.2f}in "
                f"— shorten text, drop a block, or raise the top. (Surfaced at build time on purpose.)")
        if anchor == "center":
            y += (avail - total) / 2
        elif anchor == "justify" and n > 1:
            gap = (avail - content) / (n - 1)
    cy = y
    rects = []
    for h, draw in blocks:
        draw(x, cy, w)
        rects.append((x, cy, w, h))
        cy += h + gap
    return rects


# ================================================================= components
def _is_wide(o):
    """True for CJK / full-width code points — their glyph advance is ≈ one em."""
    return (0x1100 <= o <= 0x115F or 0x2E80 <= o <= 0xA4CF or 0xAC00 <= o <= 0xD7A3
            or 0xF900 <= o <= 0xFAFF or 0xFE30 <= o <= 0xFE4F or 0xFF00 <= o <= 0xFF60
            or 0xFFE0 <= o <= 0xFFE6 or 0x20000 <= o <= 0x3FFFD)


def _is_hangul(o):
    """Hangul syllables and jamo. Korean wraps at SPACES (LibreOffice renders, 2026-10-04: "옥상에서도 /
    채소가 자란다") — so a Hangul run is measured as a WORD, not as a row of ideographs; a word wider than
    the whole line breaks between syllables ("인공지능기반의 / 료영상재구성")."""
    return (0xAC00 <= o <= 0xD7A3 or 0x1100 <= o <= 0x11FF or 0x3130 <= o <= 0x318F
            or 0xA960 <= o <= 0xA97F or 0xD7B0 <= o <= 0xD7FF)


def _disp_len(s):
    """Display width in 'Latin-char' units: CJK / full-width glyphs count as 2. Used only by
    the heuristic FALLBACK in `_measure_lines`; the primary path measures real glyph
    advances. Counting wide glyphs as 2 keeps that fallback safe for CJK text."""
    return sum(2 if _is_wide(ord(ch)) else 1 for ch in s)


# Chars-per-line estimates over-count narrow glyphs (ASCII digits/spaces/dashes, CJK
# punctuation), so an item one char over the wrap threshold gets a phantom extra line. This
# slack absorbs that bias. It is now only used by the heuristic FALLBACK below — the primary
# path (`_measure_lines`) measures real glyph advances and needs no slack.
_WRAP_SLACK = 2

# ---- accurate text measurement (real glyph metrics, with a heuristic fallback) ----
_MEAS_PREC = 4                 # load fonts at size*PREC px for sub-point precision
_PIL_FONT_CACHE = {}


def _norm_family(name):
    return "".join(ch for ch in str(name or "").lower() if ch.isalnum())


def _extra_font_files():
    """Font files the OS renders from but matplotlib never scans.

    macOS downloads some system faces on demand into `/System/Library/AssetsV2/…/AssetData/` —
    PingFang, the default Chinese face on every modern Mac, among them. CoreText renders them;
    matplotlib's scan never looks there, so a deck set in PingFang SC was measured in DejaVu Sans,
    which has no CJK glyphs at all: 24 CJK characters at 60% of their true width, measured.
    """
    import glob as _glob
    out = []
    for pat in ("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/*",):
        out.extend(f for f in _glob.glob(pat) if f.lower().endswith((".ttf", ".otf", ".ttc", ".otc")))
    return out


_NAME_INDEX = None
_NAME_INDEX_SOURCE = None          # "cache" | "built" — which path the index came from, for tests


def _font_index_cache_path():
    """Where the name-table index is kept between processes — the same host-agnostic location the
    icon cache uses (override with SLIDE_MAKER_CACHE), so every runtime on the machine shares it."""
    import os as _os
    import sys as _sys
    env = _os.environ.get("SLIDE_MAKER_CACHE")
    if env:
        base = env
    elif _sys.platform == "win32":
        base = _os.path.join(_os.environ.get("LOCALAPPDATA") or _os.path.expanduser(r"~\AppData\Local"),
                             "slide-maker")
    elif _sys.platform == "darwin":
        base = _os.path.join(_os.path.expanduser("~/Library/Caches"), "slide-maker")
    else:
        base = _os.path.join(_os.environ.get("XDG_CACHE_HOME") or _os.path.expanduser("~/.cache"),
                             "slide-maker")
    return _os.path.join(base, "fonts", "name-index-v1.json")


def _name_table_index():
    """{normalised family: [(path, face_index, style)]} read from every font file's NAME TABLE.

    🔴 matplotlib indexes ONE name per file — face 0 of a collection, under whatever FreeType
    reports for it — so a family a file registers anywhere else is invisible to name lookup.
    Measured on macOS: `STHeiti Light.ttc` registers "Heiti TC" (face 0) and "Heiti SC" (face 1)
    and is indexed as "STHeiti"; five shipped presets set ea="Heiti SC", so every CJK line in them
    was measured in a stand-in at 60% of its width. Every family record (nameIDs 1 and 16, every
    platform and language) is read, so localised names resolve too.

    Built only when a name MISSES in matplotlib, and kept on disk between processes: building it
    costs 0.5s for ~675 files, and one missing face is enough to trigger it — deckkit's own default
    MONO, Consolas, is absent from macOS — so without the cache every build paid it (measured on the
    example build: 0.75s -> 1.3s). The cache is keyed on every candidate file's path, size and
    mtime, so installing or removing a font rebuilds it; an unreadable, stale or unwritable cache is
    never an error, only a rebuild in memory.
    """
    global _NAME_INDEX, _NAME_INDEX_SOURCE
    if _NAME_INDEX is not None:
        return _NAME_INDEX
    import hashlib as _hashlib
    import json as _json
    import os as _os
    idx = {}
    try:
        from matplotlib import font_manager as _fm
        from fontTools.ttLib import TTCollection, TTFont
        files = {f.fname for f in _fm.fontManager.ttflist} | set(_extra_font_files())
    except Exception:
        _NAME_INDEX, _NAME_INDEX_SOURCE = idx, "built"
        return idx

    stamp = []
    for path in sorted(str(f) for f in files):
        try:
            st = _os.stat(path)
            stamp.append("%s|%d|%d" % (path, st.st_size, st.st_mtime_ns))
        except OSError:
            stamp.append("%s|-" % path)
    sig = _hashlib.sha1("\n".join(stamp).encode("utf-8", "surrogatepass")).hexdigest()
    cache = _font_index_cache_path()
    try:
        with open(cache, encoding="utf-8") as fh:
            data = _json.load(fh)
        if data.get("sig") == sig:
            _NAME_INDEX = {k: [tuple(h) for h in v] for k, v in data["index"].items()}
            _NAME_INDEX_SOURCE = "cache"
            return _NAME_INDEX
    except Exception:
        pass

    def english(names, nid):
        for r in names:
            if r.nameID == nid and ((r.platformID == 3 and r.langID == 0x409)
                                    or (r.platformID == 1 and r.langID == 0)):
                try:
                    return r.toUnicode()
                except Exception:
                    continue
        return ""

    for path in sorted(str(f) for f in files):
        try:
            faces = (TTCollection(path, lazy=True).fonts if path.lower().endswith((".ttc", ".otc"))
                     else [TTFont(path, lazy=True)])
        except Exception:
            continue
        for i, font in enumerate(faces):
            try:
                names = font["name"].names
            except Exception:
                continue
            style = (english(names, 17) or english(names, 2)).strip().lower()
            fams = set()
            for r in names:
                if r.nameID in (1, 16):
                    try:
                        fams.add(_norm_family(r.toUnicode()))
                    except Exception:
                        pass
            for fam in fams - {""}:
                idx.setdefault(fam, []).append((path, i, style))
    _NAME_INDEX, _NAME_INDEX_SOURCE = idx, "built"
    try:                                  # atomic: a reader never sees half a file
        _os.makedirs(_os.path.dirname(cache), exist_ok=True)
        tmp = "%s.%d.tmp" % (cache, _os.getpid())
        with open(tmp, "w", encoding="utf-8") as fh:
            _json.dump({"sig": sig, "index": idx}, fh)
        _os.replace(tmp, cache)
    except Exception:
        pass
    return idx


# ---- which FACE of a family to measure: read from the font's own metadata --------------------
# Style NAMES are not a weight scale. A rule keyed on "Regular"/"Bold"/"Semibold" measured Hoefler
# Text in its Ornaments face, Phosphate in Inline, Xingkai's regular in Bold, and missed that Marker
# Felt's bold is called "Wide". The OS/2 table carries what the OS itself matches on — a weight
# class, a width class, the bold/italic flags — so the choice is made from those, by the CSS
# weight-matching order. Checked against the faces LibreOffice embeds for the same runs, on 48
# macOS families whose faces are not simply Regular + Bold: this rule agrees on 67 of 78
# comparable runs, the style-name rule on 49. The runs it still differs on are LibreOffice's own
# choices, e.g. it sets REGULAR Futura and Yu Gothic text in their Bold faces.
_FACE_META_CACHE = {}
_WEIGHT_WORDS = (("extralight", 200), ("ultralight", 200), ("hairline", 100), ("thin", 100),
                 ("semibold", 600), ("demibold", 600), ("extrabold", 800), ("ultrabold", 800),
                 ("light", 300), ("book", 400), ("roman", 400), ("regular", 400), ("normal", 400),
                 ("text", 400), ("medium", 500), ("bold", 700), ("heavy", 900), ("black", 900))
_REGULAR_NAMES = ("regular", "roman", "book", "text", "normal", "plain")
_DECORATIVE = ("ornament", "inline", "outline", "shadow", "swash", "dingbat")


def _weight_from_name(*names):
    import re as _re
    s = _re.sub(r"[^a-z0-9]", "", " ".join(n or "" for n in names).lower())
    m = _re.search(r"w([0-9])$", s)                   # Japanese grades: Hiragino W3, W6 …
    if m:
        return max(100, int(m.group(1)) * 100)
    return next((w for tok, w in _WEIGHT_WORDS if tok in s), 400)


def _face_meta(path):
    """Per-face metadata of one font file (cached by path): families, names, OS/2 weight + width,
    and the bold / italic flags (OS/2 fsSelection, head.macStyle)."""
    path = str(path)
    if path in _FACE_META_CACHE:
        return _FACE_META_CACHE[path]
    out = []
    try:
        from fontTools.ttLib import TTCollection, TTFont
        faces = (TTCollection(path, lazy=True).fonts if path.lower().endswith((".ttc", ".otc"))
                 else [TTFont(path, lazy=True)])
        for i, f in enumerate(faces):
            try:
                n = f["name"]
                os2 = f["OS/2"] if "OS/2" in f else None
                fs = os2.fsSelection if os2 is not None else 0
                mac = f["head"].macStyle if "head" in f else 0
                style = n.getDebugName(17) or n.getDebugName(2) or ""
                fams = set()
                for r in n.names:
                    if r.nameID in (1, 16):
                        try:
                            fams.add(_norm_family(r.toUnicode()))
                        except Exception:
                            pass
                out.append({"i": i, "families": fams - {""}, "style": style,
                            "full": n.getDebugName(4) or "", "ps": n.getDebugName(6) or "",
                            "weight": os2.usWeightClass if os2 is not None else 0,
                            "width": os2.usWidthClass if os2 is not None else 5,
                            "bold_flag": bool(fs & 0x20 or mac & 1),
                            "italic": bool(fs & 1 or mac & 2 or "italic" in style.lower()
                                           or "oblique" in style.lower())})
            except Exception:
                continue
    except Exception:
        out = []
    _FACE_META_CACHE[path] = out
    return out


def _choose_face(faces, bold):
    """The face a renderer draws for regular (bold=False) or bold text, among one family's faces.

    Regular: upright, normal width, not bold-flagged (Heiti TC's Medium is weight 400 AND flagged
    bold — it is the family's bold), nearest weight 400 in CSS order (400, 500, lighter, heavier),
    never a decorative face while a plain one exists. Bold: the nearest weight to 700 among faces
    HEAVIER than that regular — heavier first, as CSS does; the bold flag only breaks ties, because
    Charter's 700 "Bold" carries no bold flag while its 900 "Black" does, and the renderer draws
    Bold. No heavier face -> the regular face, which is what a renderer synthesises bold from.
    Where every face declares the same OS/2 weight (Lantinghei declares 400 for ExtraLight, DemiBold
    and Heavy alike) the weight is read from the style name instead.
    """
    up = [f for f in faces if not f["italic"]] or list(faces)
    if not up:
        return None
    ew = _effective_weight(up)
    deco = lambda f: any(t in (f["style"] + f["full"] + f["ps"]).lower() for t in _DECORATIVE)
    named = lambda f: next((k for k, nm in enumerate(_REGULAR_NAMES)
                            if nm == f["style"].strip().lower()), len(_REGULAR_NAMES))

    def css(w, target):
        if w == target:
            return (0, 0)
        if target == 400:
            return (1, 0) if w == 500 else (2, 400 - w) if w < 400 else (3, w - 500)
        return (1, w - target) if w > target else (2, target - w)

    normal = [f for f in up if f["width"] == 5] or up
    pool = [f for f in normal if not f["bold_flag"]] or normal
    reg = min(pool, key=lambda f: (deco(f), css(ew(f), 400), named(f), f["i"]))
    if not bold:
        return reg
    heavier = [f for f in up if ew(f) > ew(reg) and not deco(f)]
    if not heavier:
        return reg
    pool = [f for f in heavier if f["width"] == 5] or heavier
    return min(pool, key=lambda f: (css(ew(f), 700), not f["bold_flag"], f["i"]))


def _effective_weight(up):
    """The weight `_choose_face` ranks the upright faces `up` of one family by: the OS/2 weight class, or — where every
    face declares the same one (Lantinghei declares 400 for ExtraLight, DemiBold and Heavy alike) — the style name's."""
    by_os2 = {f["weight"] for f in up}
    by_name = {_weight_from_name(f["style"], f["full"], f["ps"]) for f in up}
    if len(by_os2) == 1 and len(by_name) > 1:
        return lambda f: _weight_from_name(f["style"], f["full"], f["ps"])
    return lambda f: f["weight"] or _weight_from_name(f["style"], f["full"], f["ps"])


# ---- where LibreOffice draws a DIFFERENT face: a regular run of a family with nothing under Medium ----------------
# Read from the PDFs LibreOffice 26.2 (macOS) writes for b=0/1, i=0/1 runs of every installed family it resolves (311;
# 51 have no face styled Regular). Its rule (vcl PhysicalFontFace::IsBetterMatch, on the weight CoreText reports) scores a
# face's weight against the request in vcl's weight CLASSES — CoreText reports OS/2 500 as 0.23 and 600 as 0.3, both
# SEMIBOLD to vcl — and gives a REGULAR request nothing at all for a face of SEMIBOLD or heavier; a tie goes to the face
# that sorts LAST (by width, weight class, then style name). So a family with no face under Medium is drawn, for a
# regular run, in its HEAVIEST normal-width face: Futura in Futura-Bold, YuGothic, YuKyokasho and YuKyokasho Yoko in
# Bold, YuMincho and YuMincho +36p Kana in Extrabold; Klee's Medium and Demibold are one class, and Medium sorts later.
# PowerPoint and Keynote draw those runs in the Medium — CoreText's own match for the family (NSFontManager and a
# CTFontDescriptor both return Futura-Medium, YuGo-Medium, YuMin-Medium), which is `_choose_face`'s — so such a run is
# MEASURED IN BOTH, the wider per string (`_choose_faces`): measured in the Medium, airmail's Futura section titles
# (fonts="mac") planned for two lines set three, below their box, on all five canvases.
# A face STYLED Regular (Roman, Book …) is CoreText's normal weight whatever its OS/2 class: Cochin, Snell Roundhand,
# Lucida Grande and Yuppy declare 500 and LibreOffice drew each in that face, never in its Bold — so it stays the regular.
# Elsewhere LibreOffice drew `_choose_face`'s face (301 of 311 regular runs, 303 of 311 bold ones) or one CoreText
# weighs differently from the font's own OS/2 table (Hiragino Sans W3 for W4, Avenir Heavy for Black, Bodoni 72
# Oldstyle's Book emboldened for its Bold) — which no metadata here predicts; see the commit for the measurements.
# The 0.23 is CoreText's, and only macOS was measured: a platform that weighs a 500 face as vcl's MEDIUM would have
# LibreOffice draw the Medium there, and the second face then only reads a run wider than it renders, never narrower.
_LO_CLASS = ((150, 1), (250, 2), (350, 3), (450, 5), (650, 7), (750, 8), (850, 9))   # vcl FontWeight per CSS weight


def _lo_weight_class(w):
    """vcl's FontWeight class (1..10) for a CSS weight: CoreText's weight trait for the class (100 -0.8, 200 -0.6,
    300 -0.4, 400 0, 500 0.23, 600 0.3, 700 0.4, 800 0.56, 900 0.62) mapped as vcl maps it (5 + t*5/0.68 above 0,
    5 + 5t below) — 500 and 600 are both 7 (SEMIBOLD)."""
    return next((c for lim, c in _LO_CLASS if w < lim), 10)


def _regular_styled(style):
    """True for a style NAMED as its family's regular: Regular, Roman, Book … — or, in an italic, nothing but the slant
    ("Italic", "Book Oblique"; Cochin's "Italic" declares OS/2 500 and is CoreText's normal weight, as its Regular is)."""
    import re as _re
    s = _re.sub(r"\b(italic|oblique|inclined|slanted)\b", " ", str(style or "").lower())
    s = " ".join(s.split())
    return s == "" or s in _REGULAR_NAMES


def _lo_face(faces, bold):
    """The face LibreOffice DRAWS for a run of the family `faces` where it is not `_choose_face`'s, else None: for a
    REGULAR run of a family none of whose normal-width upright faces is under Medium or styled as a regular, the one
    vcl ranks last — the heaviest by weight class, then by style name (see the note above). Applied to an italic pool
    (display_type) it is the same rule over the italic faces."""
    if bold:
        return None
    up = [f for f in faces if not f["italic"]] or list(faces)
    pool = [f for f in up if f["width"] == 5] or up
    if len(pool) < 2:
        return None
    ew = _effective_weight(up)
    if any(ew(f) < 450 or _regular_styled(f["style"]) for f in pool):
        return None
    return max(pool, key=lambda f: (_lo_weight_class(ew(f)), f["style"]))


def _choose_faces(faces, bold):
    """Every face a renderer draws a run of this family in: `_choose_face`'s (PowerPoint, Keynote — and LibreOffice,
    almost always) first, then LibreOffice's where it differs (`_lo_face`). A run is measured in each and the WIDER
    reading is taken, per string — Futura Medium's "C" is wider than its Bold's, so neither face is wider everywhere."""
    nat = _choose_face(faces, bold)
    lo = _lo_face(faces, bold)
    return [f for f in (nat, lo if lo is not nat else None) if f is not None]


def _name_lookups(name, bold=False):
    """[(path, face_index), ...] for a family found only through the name tables (`_choose_faces`), or [].

    Chooses across EVERY file that registers the family — Heiti SC's Light and Medium live in two
    different .ttc files."""
    fam = _norm_family(name)
    paths = sorted({p for p, _i, _st in _name_table_index().get(fam, ())})
    cands = [dict(f, path=p) for p in paths for f in _face_meta(p) if fam in f["families"]]
    return [(f["path"], f["i"]) for f in _choose_faces(cands, bold)] if cands else []


def _name_lookup(name, bold=False):
    """(path, face_index) for a family found only through the name tables, or None (the first of `_name_lookups`)."""
    got = _name_lookups(name, bold)
    return got[0] if got else None


_FONT_FACE_CACHE = {}


def _font_faces(name, bold=False):
    """[(path, face_index), ...]: the faces that draw `name` at this weight — the ONE resolution measuring uses. The
    first is the face a run is drawn with here (`_font_face`); a second is the face LibreOffice draws instead, where
    it differs (`_choose_faces`), and a measure takes the wider of them.

    matplotlib first; the family's faces are then chosen across EVERY file matplotlib associates with that family,
    because a family's weights can sit in different files (Heiti TC's Light and Medium; Hoefler Text's Regular and its
    Ornaments), and choosing inside the one file matplotlib happened to return measured Hoefler Text in Ornaments. On a
    miss, the font files' own name tables (`_name_lookups`); only then matplotlib's default face — a STAND-IN, which
    `_font_substituted` reports as such. [] only when nothing loads.
    """
    key = (name, bold)
    if key in _FONT_FACE_CACHE:
        return _FONT_FACE_CACHE[key]
    res = []
    try:
        from matplotlib import font_manager as _fm
        props = _fm.FontProperties(family=name, weight=("bold" if bold else "normal"))
        try:
            path = _fm.findfont(props, fallback_to_default=False)
        except Exception:
            path = None
        if path:
            fam = _norm_family(name)
            files = {str(path)} | {str(e.fname) for e in _fm.fontManager.ttflist
                                   if _norm_family(e.name) == fam}
            cands = [dict(f, path=fp) for fp in sorted(files) for f in _face_meta(fp)
                     if fam and fam in f["families"]]
            res = ([(f["path"], f["i"]) for f in _choose_faces(cands, bold)] if cands
                   else [(str(path), _face_index(path, bold, name))])
        else:
            res = _name_lookups(name, bold) if name else []
            if not res:
                stand_in = _fm.findfont(props)
                res = [(stand_in, _face_index(stand_in, bold, None))]
    except Exception:
        res = []
    _FONT_FACE_CACHE[key] = res
    return res


def _font_face(name, bold=False):
    """(path, face_index) a run of `name` at this weight is DRAWN with here (wordmarks, ink boxes) — the first of
    `_font_faces`; None only when nothing loads. A width is measured in all of `_font_faces`."""
    got = _font_faces(name, bold)
    return got[0] if got else None


def _font_file(name, bold=False):
    """Resolve a font family name to a file path (see `_font_face`). None only if nothing loads."""
    res = _font_face(name, bold)
    return res[0] if res else None


_FONT_SUB_CACHE = {}
def _font_substituted(name):
    """True when `name` is NOT actually installed and measurement silently falls back to a
    metric-INcompatible face (matplotlib → DejaVu, which is wider than Calibri/Arial). Wrap
    counts measured under substitution can be ~1 line off, so the linter must not assert a
    CRITICAL on near-threshold geometry from a fabricated extra line."""
    if name not in _FONT_SUB_CACHE:
        try:
            from matplotlib import font_manager as _fm
            _fm.findfont(_fm.FontProperties(family=name), fallback_to_default=False)
            _FONT_SUB_CACHE[name] = False
        except Exception:
            _FONT_SUB_CACHE[name] = _name_lookup(name) is None
    return _FONT_SUB_CACHE[name]


def font_health():
    """Which of the module's DECLARED faces are not installed on this machine.

    Returns [(attr, face), ...] — empty when every declared face is present.

    This matters more than it looks. The shipped defaults are FONT='Calibri' and MONO='Consolas',
    chosen for Office portability; NEITHER ships with macOS, which is the primary platform for the
    agents this skill runs inside. So a default macOS build measures every string in a
    metric-incompatible substitute, and `_measure_lines` — which every fit/wrap/overflow guard is
    built on — carries about a line of slack on all of it. Measured consequence: an install command
    that fit its panel by 10% on paper still broke across three lines in the render, and copied as
    a repo path that 404s.

    The defaults are deliberately NOT changed here: FONT drives the look of every deck ever built
    from this library, and silently re-theming them would be a worse bug than the one being fixed.
    Instead the condition is made loud (lint_layout names it) and one call fixes it per deck.
    """
    out = []
    for attr in ("FONT", "MONO", "DISPLAY", "EAFONT", "EADISPLAY", "EQ_MATHFONT"):
        face = globals().get(attr)
        if isinstance(face, str) and face and _font_substituted(face):
            out.append((attr, face))
    return out


# Installed, metric-sane stand-ins per platform. Same register as the declared default: a
# neo-grotesque body face and a fixed-advance mono, so switching changes measurement fidelity
# rather than the deck's visual register.
_PLATFORM_FONTS = {
    "darwin": {"FONT": "Helvetica Neue", "MONO": "Menlo"},
    "linux":  {"FONT": "DejaVu Sans",    "MONO": "DejaVu Sans Mono"},
    "win32":  {"FONT": "Calibri",        "MONO": "Consolas"},
}


def use_platform_fonts(*, verbose=True):
    """Point FONT/MONO at faces this machine actually has, and say what moved.

    Call it once near the top of a build script when `font_health()` is non-empty. Only the
    Latin body and mono faces are touched — CJK faces stay the caller's decision, because
    `EAFONT` carries the deck's script register and there is no safe generic substitute.
    """
    import sys as _sys
    key = ("darwin" if _sys.platform == "darwin"
           else "win32" if _sys.platform.startswith("win") else "linux")
    changed = []
    for attr, face in _PLATFORM_FONTS[key].items():
        cur = globals().get(attr)
        if cur != face and not _font_substituted(face):
            globals()[attr] = face
            changed.append(f"{attr}: {cur} -> {face}")
    if verbose and changed:
        print("[deckkit] use_platform_fonts(" + key + "): " + " · ".join(changed))
    return changed


_FACE_IDX_CACHE = {}


def _face_index(path, bold, family=None):
    """Which face inside a font COLLECTION (.ttc/.otc) to measure with.

    macOS ships whole families as one .ttc — matplotlib resolves "Helvetica Neue" bold and
    regular to the SAME file, and ``ImageFont.truetype(path, size)`` with no ``index=`` always
    loads face 0, the Regular. Every bold run in such a family was therefore measured at
    REGULAR width: ~3.9% narrow for Helvetica Neue (face 0 = 3871.9pt vs face 1 = 4022.9pt on
    the same string). Under-measuring is the dangerous direction — a measure-then-place guard
    silently passes and the renderer wraps the line anyway, which is how a caption sized for
    one line landed a second line on top of a footer. Families with separate files per weight
    (Arial.ttf / Arial Bold.ttf) were never affected, which is why this hid for so long.

    🔴 A collection can also hold several FAMILIES — `PingFang.ttc` is HK, MO, TC, SC × six weights
    (PingFang SC Regular is face 3, not 0) and `STHeiti Light.ttc` is Heiti TC then Heiti SC — so
    the choice is made among the requested family's own faces, from their metadata
    (`_choose_face`). A file whose faces do not name that family is chosen among as a whole.
    """
    if not path or not str(path).lower().endswith((".ttc", ".otc")):
        return 0
    fam = _norm_family(family)
    key = (str(path), bold, fam)
    if key in _FACE_IDX_CACHE:
        return _FACE_IDX_CACHE[key]
    faces = _face_meta(path)
    mine = [f for f in faces if fam and fam in f["families"]] or faces
    pick = _choose_face(mine, bold) if mine else None
    idx = pick["i"] if pick else 0
    _FACE_IDX_CACHE[key] = idx
    return idx


def _pil_font(name, size_pt, bold=False):
    """A cached Pillow font for `name` at `size_pt` (loaded at size*PREC px).

    Picks the right FACE inside a collection — see :func:`_face_index`. Where LibreOffice draws the run in another
    face than PowerPoint does (`_font_faces`: a regular Futura run is Futura-Bold there, Futura-Medium here), its
    getlength() is the WIDER of the faces' readings of the string; drawing, bboxes and its name are the first face's."""
    key = (name, bold, round(size_pt, 2))
    f = _PIL_FONT_CACHE.get(key)
    if f is None:
        from PIL import ImageFont
        faces = _font_faces(name, bold) or [(None, 0)]
        px = max(1, int(round(size_pt * _MEAS_PREC)))

        def load(path, idx):
            # BASIC, always: RAQM (used whenever libraqm loads — Pillow 13's Linux wheels) shapes differently from the
            # macOS wheels every width here was tuned on, and raised `raqm_layout() failed` on CI (tests/test_font_layout_engine.py).
            try:
                return ImageFont.truetype(path, px, index=idx, layout_engine=ImageFont.Layout.BASIC)
            except Exception:
                return ImageFont.truetype(path, px, layout_engine=ImageFont.Layout.BASIC)
        f = load(*faces[0])
        if len(faces) > 1:
            others, own = [load(*pi) for pi in faces[1:]], f.getlength

            def widest(text, *a, **kw):
                return max([own(text, *a, **kw)] + [o.getlength(text, *a, **kw) for o in others])
            f.getlength = widest
        _PIL_FONT_CACHE[key] = f
    return f


def _lines_heuristic(text, size_pt, avail_in):
    """Chars-per-line line-count estimate — the fallback when measurement isn't available."""
    cpl = max(6, int(avail_in * 136.0 / size_pt))
    eff = max(1, _disp_len(text) - _WRAP_SLACK)
    return max(1, -(-eff // cpl))


# Where a Latin token wider than the whole line can break: after these marks (URLs, identifiers, compounds).
_OVERWIDE_SPLIT = re.compile(r"[^/._\-?&=]*[/._\-?&=]?")
# CJK line ends as LibreOffice sets them under the deck default hangingPunct="1" (probed 2026-10-03: six
# ideographs + one mark in a box six ideographs wide): these marks HANG past the measure, one line ...
_CJK_HANG = "，。、；：！？．"
# ... but only when the DECK declares hanging punctuation: with hangingPunct="0", or absent everywhere in the
# inheritance chain, LibreOffice does not hang (final review, 2026-10-04). python-pptx's default template
# declares "1". lint_layout() sets this from the deck it lints; visual_languages.use() from the deck it builds.
HANG_PUNCT = True
# ... but only ONE: a closing bracket never starts a line, and neither does a second mark — the ideograph
# before it (and a hung mark) moves down WITH it ("一二三四五 / 六）", "/ 六。」", "/ 六！？")
_CJK_CLOSE = "）」』》】〉〕"
# ... and an opening bracket never ENDS a line: it moves down to the text it opens ("意度很高 / （详见附")
_CJK_OPEN = "（「『《【〈〔"

# ── CJK LINE ENDS, as LibreOffice sets them: the ONE rule set every line model breaks by ─────────────────────────────
# This measure (_measure_lines — the height every box is planned at), the layout's line model
# (visual_languages._break_lines) and the delivery lint's (lint_deck._wrap_para) each carried a copy of these rules, and
# the copies disagreed with each other and with the render: the lint refused a hang on any line with Latin in it and
# split a Latin word before a mark ("Claud / e。"); this measure refused every hang in mixed text (ink's 16:9 quote page
# planned three lines for the two it renders) and left a mark after a Latin word on a line of its own (two lines
# counted, three rendered). Now the rules live here, and the other two import them. Measured on renders (2026-10-22/23:
# ~7,000 boxes — Songti SC, PingFang SC, Hiragino Sans GB, Hiragino Mincho ProN, Hiragino Sans, Apple SD Gothic Neo with
# Arial, Times New Roman and Georgia; 12-60pt; measures of 1-11 em; hangingPunct on and off; lines read from the PDF):
#   * ONE of these marks hangs past a full line — the half-width ones too, after an ideograph ("螺丝刀握在,") — in every
#     measure down to one ideograph ("螺。"), with Latin anywhere else on the line ("AB螺丝刀，"), but never right after
#     Latin text ("握在 / A。", "螺丝刀握 / GPT，在来访": a space after a word is Latin too), never a second one, and not
#     before a character that may not start a line ("始 / 。 / 」");
CJK_HANG_MARKS = frozenset(_CJK_HANG + ",.;:!?")
#   * none of these starts a line — the break moves back to the last place it may fall, taking the WHOLE word or
#     character before it down ("螺丝刀握 / WikiGPT-5，在来访", "螺丝刀握 / 在”来访者") …
CJK_NO_LINE_START = CJK_HANG_MARKS | frozenset(_CJK_CLOSE + "〗｝］”’～々)]}")
#   * … and none of these ends one: an opening quote or bracket goes down with what it opens, even with a space after
#     it ("螺丝刀握 / (在来访)", "螺丝刀握 / （ 在来访者", "{" and "[" as well);
CJK_NO_LINE_END = frozenset(_CJK_OPEN + "〖｛［“‘([{")
#   * an ellipsis pair never splits, and a break moved back passes it, before the character it follows ("在来 / 访……",
#     "西修 / 好……」"); where the line simply ends before one, it starts the next ("在来访者 / ……"). The em-dash pair
#     does split ("在来访— / —"). After an ideograph each of these is a unit of its own (cjk_units); after a Latin
#     word, where LibreOffice breaks by its Western rules, an ellipsis rides the word ("螺丝刀 / GPT……在") and the
#     dashes go together, the break before them ("螺丝刀GPT / ——在来访");
CJK_PAIRED = frozenset("…‥")
_CJK_OWN_UNIT = frozenset("…‥—")
#   * a SPACE: when the space itself is what overflows, the line breaks there, whatever follows ("螺丝刀握 / ，在来访",
#     "螺丝刀握在（ / 握在来"); when it fits, a mark after it hangs where it may ("螺丝刀握 ，"), a closing bracket after an
#     ideograph and a space starts the next line ("螺丝刀握 / 」在来访"), and after a Latin word and a space the word
#     goes down with the mark ("螺丝刀握 / GPT，在来访");
#   * with nowhere on the line to move the break back to, it falls at the measure ("螺丝刀握 / 「Claude / 」在来访").
# A Latin word inside CJK is one unit. LibreOffice also breaks one after "-" or "/" before a letter ("Wiki- / GPT，",
# "A/ / B，"), which these rules do not: they move the whole word down (one line more, never fewer).
#
# THE SPACES AT A BREAK, in every script (renders 2026-10-23: 4,029 boxes — Songti SC, PingFang SC, Hiragino Sans GB,
# Hiragino Mincho ProN, Apple SD Gothic Neo with Times New Roman, Arial, Georgia; 24-40pt; hangingPunct on and off; lines
# read back from the PDF with the spaces kept). All three line models dropped a separator at a break, and LibreOffice
# does not:
#   * a run of spaces keeps on the line the ones that fit and ONE more (that one takes no room); the rest START THE NEXT
#     line ("修好带走␣ / ␣␣能用了", "Bring it␣ / ␣home", "고쳐서␣ / ␣ / 가져간") …
#   * … but after a mark that HANGS past the measure none stays: the whole run starts the next line ("修好带走、 /
#     ␣1,250␣ / 能用了今", where "1,250 能" fits without it; after ","  "，" "。" "！" alike);
#   * spaces at the start of a line take their room there, and the autospace too where the script changes after them
#     (they keep the script of the text before them: "、␣" then "1,250" is a change, display_type.AUTOSPACE_EM) — a
#     paragraph's own leading spaces as well (" Bring it / home");
#   * and they are a line of their own when what follows does not fit after them: the first unit, the first part of a
#     word wider than the line, or what may not be parted from it ("修好、 / ␣ / report", "/ ␣ / （能 / 用）",
#     " / Donaudamp / …"); spaces a paragraph ends in, carried so, are a last line of spaces ("修好带、 / ␣").
# With hangingPunct="0" no mark hangs, and the first rule alone applies ("修 / 好、␣ / ␣能"). cjk_break carries them
# (its `carry` and `lead`); each model brings the room they take.


_CJK_CHAR = re.compile("[%s]" % "".join("%s-%s" % (re.escape(chr(a)), re.escape(chr(b))) for a, b in _CJK_ORD))
_BY_CHAR, _UNITS = {}, {}                          # memoised per text: the flows measure the same lines again and again


def cjk_by_char(text):
    """True when `text` breaks between characters — Chinese or Japanese. Korean wraps at spaces, like Latin
    (LibreOffice renders "옥상에서도 / 채소가 자란다"), and so does text with no CJK at all."""
    got = _BY_CHAR.get(text)
    if got is None:
        got = bool(_CJK_CHAR.search(text)) and not any(map(_is_hangul, map(ord, text)))
        if len(_BY_CHAR) > 50000:
            _BY_CHAR.clear()
        _BY_CHAR[text] = got
    return got


def cjk_units(text):
    """The (separator, unit) pairs a line of `text` may break between — the units all three line models break by.
    Chinese and Japanese: each CJK character is a unit (and each … ‥ —, see CJK_PAIRED); a run of anything else — a
    Latin word, a figure, "WikiGPT-5" — is ONE unit, even inside Chinese ("…进展report v2" never breaks "re / port");
    a run of spaces is the separator before the next unit, and the spaces the text ends in are the separator of a last,
    EMPTY unit. Korean, and text with no CJK, break at spaces only: one unit per word, one space before each (str.split;
    an empty unit — from two spaces running, or the spaces the text ends in — never starts a line). In order, the
    separators and units spell `text`. A tuple."""
    got = _UNITS.get(text)
    if got is None:
        got = tuple(_cjk_units(text))
        if len(_UNITS) > 50000:
            _UNITS.clear()
        _UNITS[text] = got
    return got


def _cjk_units(text):
    if not cjk_by_char(text):
        return [(" " if i else "", u) for i, u in enumerate(text.split(" "))]
    is_cjk = _CJK_CHAR.match
    out, cur, sep, dash = [], "", "", False             # dash: `cur` is a run of em dashes after a Latin word
    for ch in text:
        if ch == " ":
            if cur:
                out.append((sep, cur)); cur, sep = "", ""
            sep += " "; dash = False
        elif ch in CJK_PAIRED and cur and not dash:
            cur += ch                                   # after Latin an ellipsis rides the word ("螺丝刀 / GPT……在")
        elif ch == "—" and cur:                         # after Latin the dashes go together, the break before them
            if not dash:                                # ("螺丝刀GPT / ——在来访"; after an ideograph "在来访— / —")
                out.append((sep, cur)); cur, sep, dash = "", "", True
            cur += ch
        elif ch in _CJK_OWN_UNIT or is_cjk(ch):
            if cur:
                out.append((sep, cur)); cur, sep = "", ""
            out.append((sep, ch)); sep = ""; dash = False
        else:
            if dash:
                out.append((sep, cur)); cur, sep, dash = "", "", False
            cur += ch
    if cur:
        out.append((sep, cur))
    elif sep and out:
        out.append((sep, ""))                           # the spaces it ends in (see THE SPACES AT A BREAK)
    return out or [("", "")]


def cjk_split_overwide(units, span_width, limit, breaks=None, latin=True):
    """`units` with every word wider than the whole line `limit` cut where LibreOffice breaks it, after moving it to a
    line of its own (as it does: "물건 / 을 / 고장 / 난", rendered 2026-10-23 — "을 고" would have fitted): a Korean word
    between its syllables, a run of closing marks staying with the syllable before it ("인공지능기반의 / 료영상재구성",
    rendered 2026-10-04); and with `latin`, a Latin token after / . _ - ? & = where it can, mid-word where it must (40
    rendered cases, 2026-10-04: "99.9%" 40pt in 1.2in, an identifier, a URL — counted as ONE line, they rendered 2-3).
    `span_width(k, i, j)`: the width a model gives units[k]'s unit[i:j]. `breaks`: a set that receives the index (in the
    returned list) of each cut word's first part — cjk_break starts a line there. Other units are returned as they
    are."""
    out = []
    for k, (sep, u) in enumerate(units):
        parts = None
        if len(u) > 1 and span_width(k, 0, len(u)) > limit:
            if any(_is_hangul(ord(c)) for c in u):
                parts, buf = [], ""
                for c in u:
                    if _is_hangul(ord(c)):
                        if buf:
                            parts.append(buf); buf = ""
                        parts.append(c)
                    elif buf or not parts or c not in CJK_NO_LINE_START:
                        buf += c
                    else:
                        parts[-1] += c                 # a closing mark rides the syllable before it
                if buf:
                    parts.append(buf)
            elif latin and not _has_cjk(u):
                parts, i = [], 0
                for seg in _OVERWIDE_SPLIT.findall(u):
                    if seg:
                        parts += [seg] if span_width(k, i, i + len(seg)) <= limit else list(seg)
                        i += len(seg)
        if parts and len(parts) > 1:
            if breaks is not None:
                breaks.add(len(out))
            out += [(sep if i == 0 else "", p) for i, p in enumerate(parts)]
        else:
            out.append((sep, u))
    return out


_SCRIPT_CLASS = {}


def _script_class(ch):
    """display_type.script_class — the script LibreOffice gives a character — memoised: the line models ask it of the
    same characters again and again."""
    try:
        return _SCRIPT_CLASS[ch]
    except KeyError:
        import display_type as dt                  # lazily: display_type imports deckkit
        c = _SCRIPT_CLASS[ch] = dt.script_class(ch)
        return c


_CHANGES = {}


def cjk_script_changes(units):
    """count(a, b): how many times the script changes between East-Asian and other text within the line made of
    units[a:b] — where LibreOffice sets its AUTOSPACE (display_type.AUTOSPACE_EM, measured 0.24 em; a space or a mark
    of no script takes the script before it). A line model that adds widths unit by unit adds this too: without it a
    mixed line read up to an em short ("读取 CSV、" fitted a line it overflows in the render, "读取 / CSV、清洗").
    count.carried(a): 1 when spaces carried to the start of a line before units[a] (cjk_break's `carry`) meet a change
    there — they keep the script of the text before them, units[a:] starts in another — else 0."""
    key = tuple(units)
    got = _CHANGES.get(key)
    if got is None:
        got = _script_changes(key)
        if len(_CHANGES) > 20000:
            _CHANGES.clear()
        _CHANGES[key] = got
    return got


def _script_changes(units):
    n = len(units)
    first, inner, chg = [None] * n, [0] * (n + 1), [0] * (n + 1)
    prev = None
    for i, (_sep, u) in enumerate(units):
        cls = [c for c in map(_script_class, u) if c]
        if cls:
            first[i] = cls[0]
            chg[i + 1] = int(prev is not None and cls[0] != prev)
            inner[i + 1] = sum(1 for x, y in zip(cls, cls[1:]) if x != y)
            prev = cls[-1]
    nxt = [n] * (n + 1)                            # nxt[a]: the first unit at or after a that has a script
    for i in range(n - 1, -1, -1):
        nxt[i] = i if first[i] else nxt[i + 1]
    for i in range(n):                             # prefix sums
        inner[i + 1] += inner[i]
        chg[i + 1] += chg[i]
    def count(a, b):
        if b <= a:
            return 0
        c = inner[b] - inner[a] + chg[b] - chg[a + 1]
        k = nxt[a]                                 # its change is against a script from an earlier line
        if a < k < b:
            c -= chg[k + 1] - chg[k]
        return c

    def carried(a):
        k = nxt[a] if 0 <= a < n else n            # the first unit from a on that has a script, against the one before
        return chg[k + 1] - chg[k] if k < n else 0
    count.carried = carried
    return count


def cjk_latin_end(line):
    """True when `line` does not end in East-Asian text — its last character that has a script is Latin (a letter, a
    digit, "87%", "v2)"; a space or a mark of no script takes the script before it, display_type.script_class), or
    none has one: no mark hangs after it ("握在 / A。", "来访 / 5。"); after an ideograph one hangs even when the line
    starts in Latin ("AB螺丝刀，")."""
    for ch in reversed(line):
        c = _script_class(ch)
        if c:
            return c != "a"
    return True


def cjk_may_break(before, sep, unit, moved=False):
    """True when LibreOffice may break between the text `before` and `unit` (`sep`: the spaces between them, or "")
    INSIDE a line — not where the space itself overflows (cjk_break settles that first). `moved`: the break is being
    moved back from a later point it may not take — it passes an ellipsis too (see CJK_PAIRED)."""
    if before[-1:] in CJK_NO_LINE_END:
        return False
    c = unit[:1]
    if c in CJK_PAIRED and (moved or (not sep and before[-1:] == c)):
        return False
    return c not in CJK_NO_LINE_START or (bool(sep) and not cjk_latin_end(before))


def cjk_break(units, width, limit, space=None, hang=None, rules=True, breaks=(), carry=None, lead=0):
    """Greedy line breaks by LibreOffice's CJK line rules (above) — the one breaker deckkit's measure, the layout's line
    model and the delivery lint's share; each brings its own widths.

    `units`: cjk_units' (separator, unit) pairs. `width(a, b)`: the width of ONE line made of units[a:b] (units[a]'s
    separator dropped). `space(a, b, n=None)`: that line's width WITH the separator before units[b] — or its first n
    spaces — as LibreOffice draws it: whether a space overflows, and how many of a run fit (None: a space never
    overflows). `hang`: the deck's hangingPunct (None: HANG_PUNCT). `rules=False`: a plain greedy break at every
    separator (Korean, Latin — cjk_by_char). `breaks`: unit indices a line must start at (a hard break).

    The spaces at a break go where LibreOffice puts them (THE SPACES AT A BREAK, above): the ones a run cannot keep on
    its line — all of them after a hung mark — start the next. `carry(a, n)`: the room n spaces carried to the start of
    a line take there, before units[a] — their width and the autospace where the script changes after them
    (cjk_script_changes' count.carried). `lead`: the spaces the text starts with, in front of units[0] (a caller that
    strips them names how many): carried into line 1 the same way. A model that brings no `carry` cannot place such
    spaces and is refused (TypeError) the first time a break carries any — never a silent line short.

    Returns the lines as unit ranges [(a, b), ...] — one at least; a line of spaces alone is an EMPTY range (a, a)
    (before units[a], or after the last unit at a == len(units))."""
    n = len(units)
    if n == 0:
        return [(0, 0)]
    hang = HANG_PUNCT if hang is None else hang

    def text(a, b):
        return "".join((units[i][0] if i > a else "") + units[i][1] for i in range(a, b))

    def room(a, k):
        if carry is None:
            raise TypeError("cjk_break: %d space(s) start the line at unit %d (%r) — LibreOffice carries the spaces a "
                            "break cannot keep to the next line, where they take room; pass carry(a, n), the room n "
                            "spaces take at the start of a line before units[a]" % (k, a, text(0, n)[:40]))
        return carry(a, k)

    lines = []
    state = {"start": 0, "hung": -1, "k": 0, "cw": 0.0}   # hung: the mark hung past the measure; k: spaces carried

    def begin(s, k):
        """A line starting at units[s] with k spaces carried in front of it — a line of their own when what follows
        does not fit after them (the first unit, or the first part of a word wider than the line)."""
        if k and s < n and (s in breaks or width(s, s + 1) + room(s, k) > limit):
            lines.append((s, s))
            k = 0
        state.update(start=s, hung=-1, k=k, cw=room(s, k) if k else 0.0)

    def carried(b):
        """How many spaces of the run in front of units[b] (b == n: the spaces the text ends in) the break before it
        sends to the next line: the run is units[b]'s separator and those of the empty units right before it."""
        start, cw = state["start"], state["cw"]
        e = b
        while e - 1 > start and not units[e - 1][1]:
            e -= 1
        seps = [units[m][0] for m in range(e, min(b + 1, n))]
        total = sum(len(s_) for s_ in seps)
        if not total:
            return 0
        if state["hung"] >= 0 and state["hung"] == e - 1:
            return total                               # after a hung mark no space stays
        if space is None:
            return 0
        fit = 0                                        # the spaces of the run that fit, in order
        for m in range(e, min(b + 1, n)):
            for q in range(1, len(units[m][0]) + 1):
                if space(start, m, q) + cw > limit:
                    return total - min(fit + 1, total)  # … and one more stays, taking no room
                fit += 1
        return 0

    def cut(b):
        """The line ends before units[b]; the next starts there, with what the run in front of it carries."""
        k = carried(b)
        lines.append((state["start"], b))
        begin(b, k)

    begin(0, lead)
    i = 1
    while i < n:
        start, cw = state["start"], state["cw"]
        sep, u = units[i]
        if i in breaks and i > start:
            cut(i)
        elif not u or width(start, i + 1) + cw <= limit:  # (an empty unit — spaces only — never starts a line)
            pass
        elif sep and space is not None and space(start, i) + cw > limit:
            cut(i)                                     # the space itself overflows: the line breaks there
        elif not rules:
            cut(i)
        else:
            before = text(start, i)
            nxt = units[i + 1] if i + 1 < n else None
            if (hang and u in CJK_HANG_MARKS and state["hung"] != i - 1 and not cjk_latin_end(before)
                    and not (nxt and not nxt[0] and nxt[1][:1] in CJK_NO_LINE_START)):
                state["hung"] = i                      # one mark hangs past a full line
            elif not cjk_may_break(before, sep, u):
                j = i - 1                              # the break goes before units[j] — moved back past every unit
                while j > start and not cjk_may_break(text(start, j), units[j][0], units[j][1], moved=True):
                    j -= 1                             # that may not start a line or follows one that may not end one
                if j == start and state["k"]:          # … or after the spaces the line starts with ("/ ␣ / （能")
                    lines.append((start, start))
                    begin(start, 0)
                    i = start + 1
                    continue
                if j == start:                         # nowhere on the line to move it: it breaks at the measure,
                    j = i                              # taking down only what hangs past it
                    if j - 1 > start and state["hung"] == j - 1:
                        j -= 1
                cut(j)
                i = j + 1                              # what went down is set again on its own line: it may not fit
                continue                               # there either ("又 / 「 / 1,250", not "「 1,250" past it)
            else:
                cut(i)
        i += 1
    tail = carried(n) if not units[-1][1] else 0      # the spaces the text ends in: a line of their own when carried
    lines.append((state["start"], n))
    if tail:
        lines.append((n, n))
    return lines


def deck_hangs_punct(prs):
    """True when `prs` declares hanging punctuation (hangingPunct="1") at level 1 of its default text style or
    a master's text styles, and nothing there says "0". Absent everywhere = no hanging, as LibreOffice renders."""
    vals = []
    try:
        roots = [prs.part._element.find(qn("p:defaultTextStyle"))]
        for m in prs.slide_masters:
            tx = m._element.find(qn("p:txStyles"))
            if tx is not None:
                roots += [tx.find(qn(t)) for t in ("p:titleStyle", "p:bodyStyle", "p:otherStyle")]
        for r in roots:
            lv = r.find(qn("a:lvl1pPr")) if r is not None else None
            if lv is not None and lv.get("hangingPunct") is not None:
                vals.append(lv.get("hangingPunct"))
    except Exception:
        return False
    return "0" not in vals and "1" in vals


def _as_runs(runs):
    """`runs` as [(text, bold), ...]: a plain string is one regular run, a single (text, bold) pair one run.
    A string was iterated character by character and died on an unpacking error that named nothing
    (measured: the first call any of us made with a string, twice). Anything else malformed says what it needs."""
    if isinstance(runs, str):
        return [(runs, False)]
    if isinstance(runs, tuple) and len(runs) == 2 and isinstance(runs[0], str) and not isinstance(runs[1], str):
        return [runs]
    out = list(runs)
    for r in out:
        if not (isinstance(r, (tuple, list)) and len(r) == 2 and isinstance(r[0], str)):
            raise TypeError("runs must be a string or a list of (text, bold) pairs, e.g. [(\"Bring it broken\", "
                            "True)] — a text() run (text, size, colour, bold, italic) is not one; got {!r}".format(r))
    return out


def _measure_lines(runs, size_pt, avail_in, font=None, latin=None, figures=None):
    """How many lines styled text wraps to — MEASURED, not estimated.

    `runs` = [(text, bold), ...] set at `size_pt` within `avail_in` inches of usable width.
    Narrow runs are measured with the REAL Latin font's glyph advances (Pillow, the bold
    parts measured bold); CJK / full-width glyphs (and Hangul syllables) are one em (= size_pt)
    by definition. The lines then break by the SHARED line rules (cjk_units / cjk_break — the
    layout's and the delivery lint's line models break by the same ones): Latin words — and Korean
    words that fit a line — stay whole and break at spaces; Chinese and Japanese break between
    characters and whole Latin words, with LibreOffice's line ends (one closing mark hangs past a full
    line, a mark that may not start a line takes the word or character before it down, an opening
    bracket never ends a line — CJK_HANG_MARKS and the rules above it). A paragraph's LEADING spaces take
    room on its first line, as LibreOffice draws them (" Bring it / home" where "Bring it home" fits — only a
    wrapped line's spaces vanish), and a line of their own when the first word does not fit after them.
    Because it uses the same font metrics the renderer does, the count matches the rendered layout far
    more closely than a chars-per-line guess. Falls back to `_lines_heuristic` if Pillow or the font
    can't be loaded — so a build never breaks over measurement. Lazy-imports Pillow/matplotlib.

    `font` is the ONE face the text is read in — for a CJK run, its East-Asian face. LibreOffice does not draw
    a CJK run in one face: each character goes in the face of its SCRIPT (display_type.script_class), a Latin
    word or a figure in the run's Latin face (<a:latin>), and the figures of an old-style face in the lining face
    Kit.runs cuts them out into (display_type.figure_runs). Read in Songti SC, whose figures are narrow,
    "1,250,000" at 84pt fitted a 4in line it breaks in ("1,250,0 / 00", rendered 2026-10-23) and 22 field heights
    were planned a line short. So a caller that knows them names them: `latin`, the face the run's Latin text is
    drawn in, and `figures`, the lining face of its figure sequences. The count is then the LARGEST of the run
    read as drawn (each character in its script's face, the figures in theirs) and as each lint reads it — in the
    ONE face it reads a paragraph in: deckkit's lint its first run's (`font` for a run that carries CJK), the
    delivery lint the face most characters name, in the box's outer width (`_face_readings`) — never under either
    lint, never under the render. Hiragino's figures are wider than the Latin face draws them: one line rendered,
    two read by deckkit's lint, two counted (the floor 794a43f / 89e1f3f keep)."""
    fontname = font or FONT
    runs = _as_runs(runs)
    flat = "".join(t for t, _ in runs)
    if not flat:
        return 1
    avail = max(1.0, avail_in * 72.0)                       # usable width, in points
    latin = latin if latin and latin != fontname else None
    figures = figures if figures and any(c.isdigit() for c in flat) else None
    try:
        fonts = {(nm, b): _pil_font(nm, size_pt, b) for nm in dict.fromkeys((fontname, latin, figures)) if nm
                 for b in (False, True)}
        fonts[(fontname, False)].getlength("x")             # probe — raises if unusable
    except Exception:
        return _lines_heuristic(flat, size_pt, avail_in)
    if not flat.lstrip(" "):
        return 1
    bolds = [b for t, b in runs for _ch in t]               # each character's weight
    return max(_count_lines(flat, bolds, faces, fonts, size_pt, avail + slack)
               for faces, slack in _face_readings(flat, fontname, latin, figures))


def _face_readings(flat, font, latin, figures):
    """The ways `flat` is read, as [(faces, slack)]: `faces` names every character's face, `slack` (pt) the room a
    reading has beyond the caller's measure (see `_measure_lines`). In `font`, as given; and, when `latin` or `figures`
    is given:
      * as DRAWN — each character in its script's face, a weak one (a space, a mark of no script) taking the script
        before it, at the start of the first that has one (display_type.script_runs); a figure sequence
        (display_type.FIGURE_RUN, cut from the whole text as Kit.runs cuts it) in `figures`;
      * as deckkit's lint reads it — the paragraph in its FIRST run's face (lint_layout: `_measuring_face`): `font`
        when that run carries CJK, else its Latin face (`figures` when it is a figure cut out of the text);
      * as the delivery lint reads it — every character but the CJK ones in the face most characters name (every
        run's <a:latin>: `figures` when they are most of the text, else `latin`), wrapped in the box's OUTER width
        (lint_deck._est_lines(t["w"])): `slack` TEXT_INSET_LR, for the caller's measure is its box less text()'s
        insets, or narrower (read at the measure itself, 269 of 510 field heights the change moved planned a line
        the lint does not read, rendered 2026-10-23).
    A reading is dropped where another puts every character measured in a face (a CJK character is one em in any) in
    the same faces with no more room."""
    n = len(flat)
    out = [((font,) * n, 0.0)]
    if not latin and not figures:
        return out
    import display_type as dt                               # lazily: display_type imports deckkit
    lat = latin or font
    fig = [False] * n
    if figures:
        for m in dt.FIGURE_RUN.finditer(flat):
            fig[m.start():m.end()] = [True] * (m.end() - m.start())
    cls = [_script_class(c) for c in flat]
    cur = next((c for c in cls if c), "l")
    drawn = []
    for i, c in enumerate(cls):
        cur = c or cur
        drawn.append(font if cur == "a" else (figures if fig[i] else lat))
    cands = [(tuple(drawn), 0.0)]
    first = next((p_ for p_ in dt.FIGURE_RUN.split(flat) if p_), flat) if figures else flat
    if not _has_cjk(first):
        cands.append((((figures if fig[0] else lat),) * n, 0.0))
    nfig = sum(fig)
    cands.append((((figures if nfig > n - nfig else lat),) * n, TEXT_INSET_LR * 72.0))
    measured = [i for i, ch in enumerate(flat) if not (_is_wide(ord(ch)) or _is_hangul(ord(ch)))]
    seen = {tuple(font for _i in measured): 0.0}
    for faces, slack in cands:
        key = tuple(faces[i] for i in measured)
        if key not in seen or seen[key] > slack:
            seen[key] = slack
            out.append((faces, slack))
    return out


def _count_lines(flat, bolds, faces, fonts, size_pt, avail):
    """`_measure_lines` for ONE reading: every character of `flat` in the face `faces` names, at the weight `bolds`
    gives it; `fonts`: (face, bold) -> its loaded Pillow font; `avail` in points."""
    em = float(size_pt)
    keys = list(zip(faces, bolds))
    one = keys[0] if len(set(keys)) == 1 else None          # one face, one weight throughout (the common case)

    def getlen(s, key):
        return fonts[key].getlength(s) / _MEAS_PREC

    def tw(s, at):
        """The width (pt) of `s`, which starts at character `at` of `flat`: a CJK / full-width glyph or a Hangul
        syllable one em, a run of anything else measured in its face, each weight in its own."""
        if not s:
            return 0.0
        if one is not None and max(s) < "\u1100":           # nothing wide, one face and weight: one measurement
            return getlen(s, one)
        w, seg, k0 = 0.0, "", None
        for k_, ch in enumerate(s):
            kk = keys[at + k_]
            if _is_wide(ord(ch)) or _is_hangul(ord(ch)):
                if seg:
                    w += getlen(seg, k0); seg = ""
                w += em
                continue
            if seg and kk != k0:
                w += getlen(seg, k0); seg = ""
            seg += ch; k0 = kk
        return w + (getlen(seg, k0) if seg else 0.0)

    body = flat.lstrip(" ")
    q = lead = len(flat) - len(body)                        # a paragraph's leading spaces: carried into line 1, where
    base, at = cjk_units(body), []                          # they take room (" Bring it / home"), a line of their own
    for sep, u in base:                                     # when its first word does not fit after them
        q += len(sep); at.append(q); q += len(u)            # (" / Bring / it / hom / e", " / 1:250 / 门口"; cjk_break)
    bw = [tw(u, a_) for (_s, u), a_ in zip(base, at)]
    breaks = set()
    # a word wider than the WHOLE line breaks — Korean between syllables (one em a syllable is a deliberate
    # over-estimate of SD Gothic's 0.865 em, rendered 2026-10-04), Latin at its punctuation or mid-word — on a line of
    # its own (cjk_split_overwide)
    units = cjk_split_overwide(base, lambda k, i, j: bw[k] if (i, j) == (0, len(base[k][1])) else
                               tw(base[k][1][i:j], at[k] + i), avail, breaks)
    if len(units) == len(base):
        uw, ua = bw, at
        sw = [tw(sep, a_ - len(sep)) if sep else 0.0 for (sep, _u), a_ in zip(base, at)]
    else:
        uw, sw, ua, q = [], [], [], lead
        for sep, u in units:
            sw.append(tw(sep, q) if sep else 0.0); q += len(sep)
            ua.append(q); uw.append(tw(u, q)); q += len(u)
    pre = [0.0]                                             # pre[i]: everything before units[i], separators too
    for a_, b_ in zip(sw, uw):
        pre.append(pre[-1] + a_ + b_)
    if _has_cjk(body):                                      # LibreOffice's autospace at every change of script
        import display_type as dt                           # (lazily: display_type imports deckkit)
        changes, auto = cjk_script_changes(units), dt.AUTOSPACE_EM * em
        width = lambda a, b: pre[b] - pre[a] - sw[a] + auto * changes(a, b)
        turn = lambda a: auto * changes.carried(a)
    else:
        width = lambda a, b: pre[b] - pre[a] - sw[a]
        turn = lambda a: 0.0

    def space(a, b, n_=None):                               # the line and the separator before units[b] (n_ spaces)
        sep = units[b][0]
        return width(a, b) + (sw[b] if n_ is None or n_ >= len(sep) else tw(sep[:n_], ua[b] - len(sep)))

    def carry(a, n_):                                       # n_ spaces carried to the start of a line, before units[a]
        return tw(flat[ua[a] - n_:ua[a]], ua[a] - n_) + turn(a)
    lines = cjk_break(units, width, avail + 1e-9, space, rules=cjk_by_char(body), breaks=breaks, carry=carry, lead=lead)
    # a unit wider than the whole line even so (a glyph wider than the column) takes as many lines as it is wide:
    # an under-count is the direction that hides a real overflow (LibreOffice renders, 2026-10-04: "99.9%" 40pt in
    # 1.2in, an identifier, a URL — all counted 1 line, rendered 2-3). A wrap-OFF box stays one line: that caller
    # does not measure lines (lint_layout passes the box's own wrap; a box that sets word_wrap=False is never measured)
    extra = sum(int(-(-w_ // avail)) - 1 for w_ in uw if w_ > avail)
    return max(1, len(lines) + extra)


# ---- public "measure before you place" helpers (so a build knows a block's true height
#      at a given width BEFORE choosing its y — measure-then-place, not place-and-pray) ----
def measure_lines(runs, size_pt, avail_in, font=None, latin=None, figures=None):
    """Public wrapper: how many lines ``runs`` = [(text, bold), ...] wrap to at ``size_pt``
    within ``avail_in`` inches. Same metric the renderer/`bullet`/`callout` use. For a CJK run
    measured in its East-Asian ``font``, name the faces its Latin text and figures are drawn in
    (``latin``, ``figures`` — see `_measure_lines`)."""
    drawn = {k_: v_ for k_, v_ in (("latin", latin), ("figures", figures)) if v_}
    return _measure_lines(runs, size_pt, avail_in, font=font, **drawn)


def measure_callout(label, body, w):
    """Height (inches) :func:`callout` will draw for this ``label``+``body`` at width ``w``.
    Measure it BEFORE placing so the box can be positioned to clear the footer / the block
    below — the single source of truth for the callout height formula."""
    nlines = _measure_lines([(label + "  ", True), (body, False)], 12.5, w - 0.44 - TEXT_INSET_LR)
    return 0.30 + 0.245 * nlines   # 0.30 = top+bottom padding: snug to the text but not cramped


def _stacked_text_h(lines, w, *, pad=0.0, line_h_factor=1.12):
    """Minimum inner height for a stack of ``(text, size_pt, bold, font)`` lines at width ``w``.

    The shared arithmetic behind `measure_chip` / `measure_modbox` / `measure_node`, so the three
    cannot drift apart or from the components that enforce them.
    """
    total = 0.0
    for txt, size, bold, font in lines:
        if not txt:
            continue
        # `w` is the text() frame; the words are set in it minus its 2pt insets (TEXT_INSET_LR) — measured at the
        # frame, a word between the two widths counted one line short and the node was built too small
        n = max(1, _measure_lines([(txt, bool(bold))], size, max(0.05, w - TEXT_INSET_LR), font=font))
        total += size / 72.0 * line_h_factor * n
    return total + pad


def measure_chip(title, sub="", w=1.9, *, title_size=14, sub_size=10.5):
    """Minimum height (inches) a :func:`chip` needs for this text at width ``w``.

    `chip` enforces it (``h = max(h, measure_chip(...))``), the same way `callout` enforces
    `measure_callout` — so the formula lives in ONE place and a chip cannot be built too small
    for its own label. Call it first when a row of chips must share one height:
    ``ch = max(measure_chip(t, s, cw) for t, s in stages)``.
    """
    lines = [(title, title_size, True, None)]
    lines += [(ln, sub_size, False, None) for ln in (sub.split("\n") if sub else [])]
    return round(_stacked_text_h(lines, w - 0.26, pad=0.16, line_h_factor=0.98 * 1.12), 4)


def measure_modbox(role, fname, w):
    """Minimum height (inches) a :func:`modbox` needs: the role block (16pt, one line per ``\\n``)
    plus the mono filename strip it pins to the bottom edge. Enforced by `modbox`.

    ``fname`` is measured, not assumed to be one line: it is set in MONO, which is markedly wider
    than the body face, so a long module path wraps in a narrow box and the strip needs the room.
    """
    role_h = _stacked_text_h([(ln, 16, True, None) for ln in role.split("\n")],
                             w - 0.1, line_h_factor=0.92 * 1.12)
    fname_h = max(0.30, _measure_lines([(fname, False)], 9.5, w - 0.1 - TEXT_INSET_LR, font=MONO)
                  * 9.5 / 72.0 * _LINT_LINE_H)
    return round(0.12 + max(0.55, role_h) + fname_h + 0.04, 4)


def measure_node(label, sub="", w=1.6, *, label_size=13, sub_size=9.5):
    """Minimum height (inches) a :func:`node` needs for its label (+ optional mono ``sub``).

    Enforced by `node`, which is why it matters more than it looks: a node smaller than 0.5 in²
    is not treated as a card by the ESCAPES_CARD check (that threshold exists to exclude accent
    rails, icon tiles and badges), so a label on a 1.2 x 0.35in node escaped its box by 0.55in
    above AND below with every gate reporting clean. A component that knows its own text can
    simply refuse to be too small, which beats detecting the mistake afterwards.
    """
    lines = [(label, label_size, True, None)]
    if sub:
        lines.append((sub, sub_size, False, MONO))
    return round(_stacked_text_h(lines, w - 0.12, pad=0.10), 4)


def measure_table(rows, *, row_h=0.34):
    """Height (inches) :func:`table` will occupy for ``rows`` — the same ``row_h * nrow`` the
    component uses, so a table can go into a `vstack` or be cleared by a block below.

    There is deliberately no ``header`` argument, though `table` takes one: row 0 IS the header,
    so it is already counted in ``rows`` and the flag cannot change the height. Accepting it for
    call-site symmetry would be a parameter that silently does nothing, which is the trap
    `check_param_reach.py` exists to catch.

    A cell long enough to WRAP grows its row beyond ``row_h`` — python-pptx does that at render
    time and it cannot be measured here, so keep cells terse and check the PNG (the same caveat
    `table` documents).
    """
    return round(row_h * len(rows), 4)


def measure_takeaway_rail(label, hero, body, w):
    """Height (inches) a :func:`takeaway_rail` occupies: label + hero + the MEASURED body.

    The rail had no ``h`` parameter and no return value, and reserved a hard-coded 2.0in for the
    body. Measured: a 2.1in body overflowed that box by 0.10in, putting its ink at y=5.45 —
    inside the footer band, which starts at 5.12 — while `lint_layout` reported clean. Nothing
    downstream could even ask where the rail ended. `takeaway_rail` now sizes its body from this
    and returns its bottom y.

    🔴 The factor is ``_LINT_LINE_H * 1.2``, not ``1.2``. Those are two multipliers, not one: the
    ink model uses ``_LINT_LINE_H`` (=1.2) as the base line height and the rail's `text()` call
    multiplies it again by ``line_spacing=1.2``. Passing only the spacing under-measured the body
    by exactly 1.20x — the first version of this helper returned 4.57in for a rail whose ink
    really ended at 5.45in, i.e. it "fixed" the constant and kept the bug. Measured, per line at
    14pt: spacing 1.0 -> 1.2000 x pt/72, 1.08 -> 1.2960, 1.2 -> 1.4400, 1.4 -> 1.6800.

    The trailing 0.03 is the text frame's own top inset. Measured as a CONSTANT 0.028in across
    2-, 4- and 8-line bodies, i.e. an offset and not a scaling error — carried so the returned
    bottom is never under the real ink bottom, which is the whole contract.

    🔴 `label` and `hero` are MEASURED, not assumed to be one line. An earlier version folded them
    into a 1.30in constant, which `check_param_reach.py` caught as "accepted and never read" —
    correctly, because it was a bug and not a no-op: a 34pt hero wrapping to 4 lines overflowed
    its 0.9in box by 1.394in and its ink ran to y=4.03, straight through a body that starts at
    y+1.30. For a one-line label and hero the arithmetic below is 0.30 + 0.04 + 0.90 + 0.06 =
    1.30 exactly, so the common case is unchanged byte for byte.
    """
    lab_h = max(0.30, _measure_lines([(label.upper(), True)], 11, w - TEXT_INSET_LR) * 11 / 72.0 * _LINT_LINE_H)
    hero_h = max(0.90, _measure_lines([(hero, True)], 34, w - TEXT_INSET_LR) * 34 / 72.0 * _LINT_LINE_H)
    body_h = measure_text([(body, False)], w, 14, line_h_factor=_LINT_LINE_H * 1.2)
    return round(lab_h + 0.04 + hero_h + 0.06 + body_h + 0.03, 4)


def measure_timeline(events, *, orientation="h", h=1.4, polarity="below"):
    """Height (inches) a :func:`timeline` occupies — mirrors the extent `timeline` returns, so a
    caller can reserve the space BEFORE placing (which is what `vstack` needs) instead of only
    learning it afterwards."""
    if orientation == "v":
        return round(float(h), 4)
    return 2.7 if polarity == "alternate" else 1.4     # alternate is ay+1.35 either side of the axis


def measure_bullets(items, w, size=17, gap=0.26):
    """Height (inches) :func:`bullet` will occupy for ``items`` at width ``w`` (no trailing
    gap), using the same per-item line measurement — so a build can place the next block
    below the list (or hand the list to :func:`vstack`) without overlap."""
    line_h = size / 72.0 * 1.12
    total = 0.0
    for i, (lead, rest) in enumerate(items):
        nlines = _measure_lines([(lead, True), (rest, False)], size, w - 0.22 - TEXT_INSET_LR)
        total += line_h * nlines
        if i < len(items) - 1:
            total += gap
    return total


def measure_text(runs, w, size, *, line_h_factor=1.12, pad=0.0, font=None,
                 line_spacing=None, latin=None, figures=None):
    """Height (inches) a plain :func:`text` block of ``runs`` = [(text, bold), ...] needs at
    ``size`` within width ``w``. ``pad`` adds top+bottom slack. CJK-aware: when the runs carry
    CJK, the per-line factor rises to ``1.2 × CJK_LS`` (the pitch text()'s script-aware default
    actually renders), so measure-then-place callers reserve enough height.

    🔴 ``font`` is the face the text will actually be PLACED in — pass it whenever that is not
    the deck default, above all for ``MONO``. Without it this measures in ``FONT`` and a
    monospace line comes back far too short: measured here, the same command string is 4.04in
    in Helvetica and 5.44in in Courier — **26% narrow**, enough to report a 9.2in line as
    fitting an 8.25in box. Nothing downstream can catch that, because the box is then built to
    the wrong size and every later check agrees with the box. ``fit_text_size`` has always
    taken ``font``; this signature was the asymmetry.

    🔴 ``line_spacing`` is the THIRD member of that family, and the quietest. :func:`text` takes
    a ``line_spacing`` the caller may set to anything; this function assumed ``line_h_factor``
    and nothing tied the two together — so ``h = measure_text(...)`` placed into
    ``text(..., line_spacing=1.16)`` reserves the height of 1.12 and renders 1.16, about 4%
    short. Measured on a real deck: a divider derived from that return was drawn straight
    through the last line of the block above it, and BOTH linters called the page clean,
    because the geometry they check is computed from the same short number. Pass the SAME value
    to both — ``measure_text(runs, w, size, line_spacing=1.16)`` beside
    ``text(..., line_spacing=1.16)`` — and the pair cannot drift. The CJK floor still applies:
    a CJK-bearing block never measures below the pitch its script-aware default renders.

    🔴 A CJK run measured in its East-Asian ``font`` draws its Latin words and figures in ANOTHER face — name it
    (``latin``, and ``figures`` for the lining face an old-style face's figures are cut out into): see
    `_measure_lines`."""
    # text() sets the words in the box MINUS its 2pt left/right insets; measured at the full width, a title exactly
    # as wide as its box came back one line and rendered two (2026-10-04)
    runs = _as_runs(runs)
    # latin= / figures= go on only when named: a stand-in with the old signature (smoke_deckkit's spy) still works
    drawn = {k_: v_ for k_, v_ in (("latin", latin), ("figures", figures)) if v_}
    nlines = _measure_lines(runs, size, max(0.05, w - TEXT_INSET_LR), font=font, **drawn)
    # `line_spacing` is an OOXML spcPct MULTIPLIER on the face's natural line height, not the
    # em-per-line itself — so it COMPOSES with `line_h_factor`, it does not replace it. Getting
    # this wrong is optimistic in the direction the whole module forbids: replacing gave 1.16
    # where the truth is 1.12 x 1.16 = 1.30, an 11% under-reservation that still looked like a
    # fix because it happened to be bigger than the default. deckkit's own `callout` shows the
    # correct shape — it passes `line_h_factor=_LINT_LINE_H * 1.2` beside `line_spacing=1.2`.
    factor = line_h_factor if line_spacing is None else line_h_factor * float(line_spacing)
    if any(_has_cjk(t) for (t, *_r) in runs):
        # The CJK floor takes the LARGER of what was asked for and text()'s own CJK default,
        # because the realistic drift is measuring tight and then placing at the default.
        cjk_pct = CJK_LS if line_spacing is None else max(float(line_spacing), CJK_LS)
        factor = max(factor, 1.2 * cjk_pct)
    return nlines * (size / 72.0 * factor) + pad


def bullet(slide, x, y, w, items, size=17, gap=0.26, marker=BLUE, lead_c=DEEP, body_c=SLATE):
    """Square-marker bullets. items = list of (lead, rest); keep both terse.
    Returns the bottom y, so a caller can place the next element (e.g. a callout)
    below the list without overlapping it.

    EVEN RHYTHM depends on every item occupying the SAME line count. Each marker is placed
    by advancing the cursor `line_h * nlines + gap`, where `nlines` is now MEASURED from the
    real font's glyph advances (`_measure_lines` — Latin runs via Pillow, the bold lead
    measured bold, CJK as one em), so it matches what the renderer actually lays out. This
    removes the old heuristic's two failure modes near the wrap boundary — undershoot
    (next bullet OVERLAPS the wrapped text) and overshoot (a PHANTOM blank line is reserved,
    so the gap before the next bullet looks uneven). If Pillow/the font can't load, it falls
    back to the chars-per-line heuristic. STILL TRUE regardless: an item that genuinely wraps
    to 2 lines takes more vertical space than its 1-line peers, so for an even-looking list
    keep items to a CONSISTENT line count (ideally each comfortably on one line). As always,
    verify the PNG. (At the default size=17 this matches the prior behaviour.)"""
    cy = y
    line_h = size / 72.0 * 1.12              # line height in inches, scaled to font size
    for lead, rest in items:
        rtl = _is_rtl(str(lead) + str(rest))              # Arabic / Hebrew: the marker leads from the right
        box(slide, x + w - 0.09 if rtl else x, cy + 0.07, 0.09, 0.09, fill=marker)
        text(slide, x if rtl else x + 0.22, cy - 0.02, w - 0.22, 0.6,
             [[(lead, size, lead_c, True, False), (rest, size, body_c, False, False)]],
             space_after=0, line_spacing=1.02)
        # MEASURED line count (real glyph metrics; bold lead measured bold) so the marker
        # advance matches the renderer's layout — no phantom or missing lines.
        nlines = _measure_lines([(lead, True), (rest, False)], size, w - 0.22 - TEXT_INSET_LR)
        cy += line_h * nlines + gap
    return cy


def callout(slide, x, y, w, h, label, body, label_c=MAGENTA, fill=TINT, body_c=DEEP):
    # auto-grow height so the body never spills outside the box. Height comes from
    # measure_callout (MEASURED glyph metrics, label measured bold) — the ONE place the
    # formula lives, so a build can call measure_callout()/bottom_callout() and get the
    # identical height it will render.
    h = max(h, measure_callout(label, body, w))
    box(slide, x, y, w, h, fill=fill, round=True)
    rad = 0.08 * min(w, h)                                   # inset the accent bar so its square
    box(slide, x, y + rad, 0.07, h - 2 * rad, fill=label_c)  # ends fall on the card's straight edge
    # text box spans the card's full height so MSO_ANCHOR.MIDDLE centres on the card's true
    # centre (y + h/2). A y-offset here with the same height would push the text below centre.
    text(slide, x + 0.24, y, w - 0.44, h,
         [[(label + "  ", 11, label_c if fill is None else _ink_reaching(label_c, fill, _text_floor(11, True)), True, False),
           (body, 12.5, body_c, False, False)]],
         anchor=MSO_ANCHOR.MIDDLE, space_after=0, line_spacing=1.08)
    return y + h   # bottom edge, so callers can keep a margin below


def bottom_callout(slide, x, w, label, body, *, footer_gap=0.15, **kw):
    """A footer-SAFE bottom callout — **never collides with the footer**, whatever the body
    length. It MEASURES its own height (:func:`measure_callout`), anchors its BOTTOM just above
    the footer band, and grows UPWARD. Returns its TOP y, so the caller keeps content above it.

    This replaces the failure-prone pattern of hand-picking a low ``y`` and passing it to
    :func:`callout` (which grows DOWN into the footer when the text wraps). Use this for every
    bottom takeaway / WHY / NOTE bar::

        top = dk.bottom_callout(s, 0.6, W-1.2, "TAKEAWAY", "...")
        # ...place the slide's content within [title, top].
    """
    _, h_in = _slide_size(slide)
    ch = measure_callout(label, body, w)
    y = h_in - FOOTER_BAND - footer_gap - ch
    callout(slide, x, y, w, ch, label, body, **kw)
    return y


def chip(slide, x, y, w, h, title, sub, fill, tcolor=None):
    """A labelled box for pipeline stages. `sub` may contain '\\n' for line breaks.
    If `tcolor` is None the text colour is auto-picked (white or dark ink) for the better
    contrast against `fill` — so a chip on a light accent (gold/teal) gets dark text
    instead of unreadable white. Pass `tcolor` explicitly to override."""
    if tcolor is None:
        tcolor = _legible_ink(fill)
    h = max(h, measure_chip(title, sub, w))     # never smaller than its own text — see measure_chip
    box(slide, x, y, w, h, fill=fill, round=True)
    runs = [[(title, 14, tcolor, True, False)]]
    if sub:
        for line in sub.split("\n"):
            runs.append([(line, 10.5, tcolor, False, False)])
    # generous side padding so text never crowds the rounded edge
    text(slide, x + 0.13, y, w - 0.26, h, runs, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, space_after=1, line_spacing=0.98)


def repeat_row(slide, x, y, w, h, n, label_fmt="{i}", *, sub="", show=2, fill=BLUE,
               gap=0.3, ellipsis="…", badge=True, caption=None, caption_c=None,
               tcolor=None):
    """Show N identical-except-index parallel units as a **pattern**, NOT N duplicate cards.

    The anti-pattern this prevents: rendering many units that are identical except for an index as
    N full blocks (e.g. 8 "unit k / <same caption>" cards) — repeating the same content N× adds zero
    information, eats the whole canvas, and buries the actual message. Instead this draws ``show``
    representative chips (``label_fmt.format(i=1..show)``), an **ellipsis** cell, the **Nth** chip,
    and a ``× N`` badge — and states the shared detail common to every unit **once** (``caption``,
    defaulting to ``sub``) centered under the row.

    Domain-agnostic — use whenever units differ only by an index and N is large: parallel
    model/compute units (attention heads, stacked layers), service replicas / nodes / microservices,
    an M-model ensemble, N regional teams running one playbook, repeated pipeline stages, any long
    set of same-shaped items. ``label_fmt`` uses ``{i}`` for the index, e.g. ``"head {i}"`` →
    "head 1", "head 2", or ``"replica {i}"`` / ``"L{i}"``. When N is small (``n <= show + 2``) it
    just draws all N chips (no ellipsis/badge) — showing every one is fine there. Build the *flow*
    the units feed into (how they combine/aggregate) below the returned y; that structure, not the
    enumeration of clones, is the slide's real content.

    Returns the **bottom y** of the group (row + shared caption) in inches — anchor the next
    element (a down-arrow, the combine/aggregate block) there.
    """
    badge_w = 0.66 if (badge and n > show + 2) else 0.0
    if n <= show + 2:                                   # small N → just show them all
        labels = [label_fmt.format(i=i) for i in range(1, n + 1)]
        cells = [("chip", lbl) for lbl in labels]
    else:
        cells = [("chip", label_fmt.format(i=i)) for i in range(1, show + 1)]
        cells.append(("ellipsis", ellipsis))
        cells.append(("chip", label_fmt.format(i=n)))
    avail = w - (badge_w + gap if badge_w else 0.0)
    ncell = len(cells)
    cw = (avail - gap * (ncell - 1)) / ncell
    for k, (kind, val) in enumerate(cells):
        cx = x + k * (cw + gap)
        if kind == "chip":
            chip(slide, cx, y, cw, h, val, "", fill, tcolor=tcolor)
        else:                                            # ellipsis — a glyph, no box
            text(slide, cx, y, cw, h, [[(val, 26, MUTE, True, False)]],
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    if badge_w:                                          # the "× N" count badge at the right
        bh = min(h, 0.5)
        by = y + (h - bh) / 2
        bx = x + avail + gap
        box(slide, bx, by, badge_w, bh, fill=fill, round=True)
        bc = _legible_ink(fill)
        text(slide, bx, by, badge_w, bh, [[("× %d" % n, 16, bc, True, False)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    cap = caption if caption is not None else sub
    bottom = y + h
    if cap:                                              # shared detail — stated ONCE
        text(slide, x, bottom + 0.1, w, 0.34, [[(cap, 12.5, caption_c or MUTE, False, False)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP, space_after=0)
        bottom += 0.44
    return bottom


def modbox(slide, x, y, w, h, role, fname, fill, tcolor=None, check=False):
    """Module box for a code/architecture diagram: big role word + mono filename.
    `tcolor=None` auto-picks white/dark ink for contrast against `fill` (see chip)."""
    if tcolor is None:
        tcolor = _legible_ink(fill)
    h = max(h, measure_modbox(role, fname, w))          # see measure_modbox
    box(slide, x, y, w, h, fill=fill, round=True)
    role_runs = [[(line, 16, tcolor, True, False)] for line in role.split("\n")]
    text(slide, x + 0.05, y + 0.12, w - 0.1, 0.55, role_runs, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, space_after=0, line_spacing=0.92)
    text(slide, x + 0.05, y + h - 0.32, w - 0.1, 0.3, [[(fname, 9.5, tcolor, False, False, MONO)]],
         align=PP_ALIGN.CENTER, space_after=0)
    if check:
        box(slide, x + w - 0.34, y - 0.12, 0.24, 0.24, fill=TEAL)
        text(slide, x + w - 0.34, y - 0.16, 0.24, 0.28, [[("✓", 12, WHITE, True, False)]],
             align=PP_ALIGN.CENTER, space_after=0)


# ============================================================= equations
def equation_png(latex_lines, out_path, color="FFFFFF", fontsize=28, dpi=300, mathfont="cm"):
    """Render LaTeX-style math lines to a transparent PNG (proper italics, \\odot,
    real subscripts/superscripts, fractions, Greek...) for a genuinely FORMAL look —
    this is the PREFERRED way to put equations on a slide. The ASCII eq_par() below is
    only a quick fallback; baseline-shifted ASCII never looks as good as real typeset
    math, so reach for equation_png whenever the audience will read the formula.

    Pass mathtext strings, e.g. r"\\hat{x} = \\mathrm{arg\\,min}_{x}\\,\\|Ax-y\\|_2^2 +
    \\lambda R(x)". Returns (w_px, h_px); place with add_picture, then scale to a target
    HEIGHT in inches (height = target_h; width = target_h * w_px/h_px) so glyph size is
    consistent across slides. Lazy-imports matplotlib.

    `mathfont` picks the math typeface (matplotlib mathtext.fontset):
      'cm'        — Computer Modern, the classic LaTeX look (default; formal & elegant)
      'stixsans' / 'dejavusans' — upright SANS math, to sit better next to a sans deck
      'stix'      — Times-like serif math
    Pick 'cm' for a formal/classical feel (academic, defense, any serif deck); a sans set to match a crisp corporate deck.
    `color` is an RRGGBB hex string (a leading '#' is tolerated; e.g. '202A37' for dark
    text on a light deck, 'FFFFFF' for light text on a dark panel).

    mathtext quirks (it is NOT full LaTeX — some control words differ, and older matplotlib
    is stricter, so prefer the safe forms below and you won't hit version differences):
      • use \\leq \\geq \\neq \\times (NOT \\le \\ge \\ne — these reliably raise ParseException);
      • write upright text as \\mathrm{...} (don't rely on \\text{}); use \\, \\; \\ for
        spacing inside it (e.g. \\mathrm{arg\\,min});
      • \\| gives the norm bars; \\hat \\mathcal \\Psi \\lambda \\epsilon \\Delta all work;
      • keep prose annotations OUT of the math (render them as a separate deck-font label),
        so the PNG stays pure math and font-independent."""
    import os
    import tempfile
    if not os.environ.get("MPLCONFIGDIR"):
        default = os.path.join(os.path.expanduser("~"), ".matplotlib")
        if not (os.path.isdir(default) and os.access(default, os.W_OK)):
            path = os.path.join(tempfile.gettempdir(), "slide-maker-matplotlib")
            os.makedirs(path, exist_ok=True)
            os.environ["MPLCONFIGDIR"] = path
    import matplotlib; matplotlib.use("Agg")
    matplotlib.rcParams["mathtext.fontset"] = mathfont   # math typeface (see docstring)
    import matplotlib.pyplot as plt
    from PIL import Image
    n = len(latex_lines)
    fig = plt.figure(figsize=(8, 0.66 * n + 0.15)); fig.patch.set_alpha(0)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    col = "#" + color.lstrip("#")   # tolerate a leading '#' (a natural mistake)
    for i, ln in enumerate(latex_lines):
        m = ln if ln.strip().startswith("$") else f"${ln}$"   # math mode
        ax.text(0.01, 1 - (i + 0.5) / n, m, color=col, fontsize=fontsize, va="center")
    fig.savefig(out_path, dpi=dpi, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    return Image.open(out_path).size


def hrule(slide, x, y, w, color=MUTE, weight=0.012):
    """A thin horizontal rule — for real table lines / separators.

    `weight` is scaled by ``RULE_W_SCALE`` (see :func:`set_geometry`), so one call switches a deck
    between brutalist "THICK black rules" and swiss / ink-wash / editorial "hairline". At the
    default 1.0 the rendered weight is unchanged.
    """
    return box(slide, x, y, w, weight * RULE_W_SCALE, fill=color)


# ================================================================= native (editable) charts
def series_from_csv(path, x_col, y_cols, *, delimiter=None, encoding="utf-8"):
    """Read a CSV/TSV into ``(categories, series)`` ready to hand straight to :func:`native_chart` /
    :func:`native_dual_axis` — so a deck built from a spreadsheet doesn't re-parse columns by hand
    every run. stdlib ``csv`` only (no pandas dependency).

    ``x_col`` = the category column (its header NAME or a 0-based index). ``y_cols`` = a list of value
    columns (names or indices). Returns ``(categories: [str, ...], series: [(name, [float, ...]), ...])``.
    Non-numeric / blank cells become ``0.0`` (thousands commas, %, and a leading currency symbol are
    stripped first). ``delimiter`` is auto-sniffed (``, \\t ;``) when not given. Example::

        cats, series = dk.series_from_csv("q3.csv", "month", ["new", "returning"])
        dk.native_chart(s, 0.6, 1.4, 8, 3.4, cats, series, kind="column", highlight=0)
    """
    import csv, os
    if not os.path.exists(path):
        raise FileNotFoundError(f"series_from_csv(): file not found: {path}")
    with open(path, newline="", encoding=encoding) as fh:
        sample = fh.read(4096); fh.seek(0)
        if delimiter is None:
            try: delimiter = csv.Sniffer().sniff(sample, delimiters=",\t;").delimiter
            except Exception: delimiter = "\t" if "\t" in sample.splitlines()[0] else ","
        rows = list(csv.reader(fh, delimiter=delimiter))
    rows = [r for r in rows if any(c.strip() for c in r)]          # drop blank lines
    if len(rows) < 2:
        raise ValueError(f"series_from_csv(): need a header + at least one data row in {path}")
    header = [h.strip() for h in rows[0]]
    def _idx(col):
        if isinstance(col, int): return col
        try: return header.index(col)
        except ValueError:
            raise ValueError(f"series_from_csv(): column {col!r} not in header {header}")
    xi = _idx(x_col); yis = [_idx(c) for c in y_cols]
    def _num(v):
        s = (v or "").strip().lstrip("$€£¥").replace(",", "").rstrip("%").strip()
        try: return float(s)
        except ValueError: return 0.0
    cats = [ (r[xi].strip() if xi < len(r) else "") for r in rows[1:] ]
    series = [ (header[yi] if yi < len(header) else f"col{yi}",
                [ _num(r[yi] if yi < len(r) else "") for r in rows[1:] ]) for yi in yis ]
    return cats, series


def native_chart(slide, x, y, w, h, categories, series, *, kind="line_markers",
                 palette=None, dark=None, font=None, highlight=None, legend=True,
                 value_fmt=None, smooth=True, zero_base=True, emphasize=None):
    """An **EDITABLE native PowerPoint chart** (a real chart object: click to edit data/labels in
    PowerPoint, and **any non-Latin labels — CJK · Cyrillic · Greek · …** — render via PowerPoint's own
    fonts, **no tofu**, unlike the rasterised designed_charts recipes). Prefer this whenever editability
    or non-Latin labels matter. Pass ``font=`` your deck's text font for the script (e.g. your EAFONT
    for CJK; a Cyrillic/Greek deck's FONT already covers those).

    `series` = [(name, [v, v, ...]), ...]; `categories` = the x labels. Themed to the deck (palette,
    dark). `kind`: 'line' | 'line_markers' | 'column' | 'bar' — plus the **composition** kinds for a
    total AND its component mix (e.g. revenue mix across quarters): 'column_stacked' |
    'column_stacked_100' (share of 100%) | 'bar_stacked' | 'bar_stacked_100' | 'area' | 'area_stacked' |
    'area_stacked_100'. On a stacked kind each series gets its OWN palette colour — omit `highlight`
    (which greys the rest) so the mix reads; use '…_100' when the SHARE matters more than the total
    (but keep the total visible elsewhere — a 100%-stack can hide a collapsing total). Stacked/area
    kinds assume **NON-NEGATIVE, same-sign parts of ONE whole** (a negative segment crosses zero and
    the height stops meaning the total — a printed notice fires) and read cleanly to **~4–5 series**
    (more reuse palette colours and blur — group the tail into 'Other'). `highlight` = index of the
    one series to keep in the accent (others dropped to grey) — for CLUSTERED charts, not stacked. For
    a two-scale 'A↑ vs B↓' chart use `native_dual_axis` instead.

    **`zero_base=True` (default) forces a ZERO value-axis baseline for column/bar charts** so bar
    LENGTH encodes the value itself, not ``value − auto_min``. Without it PowerPoint auto-crops the
    axis on clustered-high data (scores 85/88/92, revenue 210/220/230) and a bar reading ~3× taller
    is only 1.09× larger — the classic 'cropped-axis drama' that MISREPRESENTS magnitude. It fires
    only for column/bar with all-non-negative data; line/line_markers keep auto-scale (a trend line
    legitimately wants a cropped axis). Pass ``zero_base=False`` only for a *deliberate* zoomed
    magnitude axis, and say why.

    **`emphasize=<category index>`** foregrounds ONE bar in a SINGLE-series column/bar chart (that
    bar keeps the accent, the rest drop to grey) — the per-category form of the single-highlight
    rule, since `highlight` selects a whole SERIES and so can't pick one bar on a one-series chart."""
    dark = THEME.get("dark", False) if dark is None else dark   # the active language decides
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    KIND = {"line": XL_CHART_TYPE.LINE, "line_markers": XL_CHART_TYPE.LINE_MARKERS,
            "column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED,
            # composition-over-time / part-to-whole (a total AND its component mix):
            "column_stacked": XL_CHART_TYPE.COLUMN_STACKED,
            "column_stacked_100": XL_CHART_TYPE.COLUMN_STACKED_100,
            "bar_stacked": XL_CHART_TYPE.BAR_STACKED,
            "bar_stacked_100": XL_CHART_TYPE.BAR_STACKED_100,
            "area": XL_CHART_TYPE.AREA, "area_stacked": XL_CHART_TYPE.AREA_STACKED,
            "area_stacked_100": XL_CHART_TYPE.AREA_STACKED_100}
    cd = CategoryChartData()
    cd.categories = [str(c) for c in categories]
    for name, vals in series:
        cd.add_series(str(name), tuple(vals))
    # a STACKED/area chart's height encodes the TOTAL — negative segments cross zero and the stack no
    # longer reads as a sum, so the total is misrepresented. Warn (don't block): signed data wants a
    # clustered or diverging form.
    if kind.startswith(("column_stacked", "bar_stacked", "area")) and any(
            isinstance(v, (int, float)) and v < 0 for _, vals in series for v in vals):
        print("[deckkit] native_chart: a STACKED/area chart with NEGATIVE values misrepresents the total "
              "(segments cross zero) — use a clustered ('column'/'bar') or a diverging form for signed data.")
    gf = slide.shapes.add_chart(KIND.get(kind, XL_CHART_TYPE.LINE_MARKERS),
                                Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    _theme_chart(ch, series, palette=palette, dark=dark, font=font, highlight=highlight,
                 legend=legend, value_fmt=value_fmt, smooth=smooth, kind=kind,
                 categories=categories)
    # honest magnitude: a column/bar's LENGTH must encode value, so pin the axis to 0 (a non-zero
    # auto-min makes a bar encode value−min — the 'cropped-axis drama' that misreads magnitude).
    if zero_base and kind in ("column", "bar", "column_stacked", "bar_stacked"):
        try:
            allv = [float(v) for _, vals in series for v in vals]
            if allv and min(allv) >= 0:
                ch.value_axis.minimum_scale = 0
        except Exception:
            pass
    # single-highlight for a ONE-series bar/column chart: colour points per-category so one bar pops
    if emphasize is not None and kind in ("column", "bar") and len(series) == 1:
        pal = [_as_rgb(c) for c in (palette or (theme_series(1) if THEME else ACCENTS))]
        muted = _th("axis", RGBColor(0x8A, 0x93, 0xA6) if dark else RGBColor(0xB8, 0xBE, 0xCC))
        try:
            pts = ch.series[0].points
            for i, pt in enumerate(pts):
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb = pal[0] if i == emphasize else muted
        except Exception:
            pass
    return ch


def _theme_chart(ch, series, *, palette, dark, font, highlight, legend, value_fmt, smooth, kind,
                 categories=None):
    from pptx.enum.chart import XL_LEGEND_POSITION
    ink = _th("ink", RGBColor(0xEA, 0xF2, 0xFF) if dark else RGBColor(0x22, 0x2A, 0x37))
    grid = _th("rule", RGBColor(0x2A, 0x35, 0x55) if dark else RGBColor(0xE7, 0xE9, 0xF0))
    muted = _th("axis", RGBColor(0x8A, 0x93, 0xA6) if dark else RGBColor(0xB8, 0xBE, 0xCC))
    # a visual language's series (padded apart when it designs fewer than the chart has), not its text accents
    pal = [_as_rgb(c) for c in (palette or (theme_series(max(1, len(series))) if THEME else ACCENTS))]
    fname = font or EAFONT or FONT          # the deck's script font → non-Latin labels render (no tofu)
    # Lining figures inside the chart. lint_deck's OLDSTYLE_FIGURES warn is structurally blind here
    # (a chart is a GraphicFrame — has_text_frame is False), so this is the "prevented at the source"
    # half of that rule, and it has to live in the component. Resolve the numeric slots and the word
    # slots SEPARATELY: the value axis and the data labels are always numbers, the category axis only
    # sometimes (years/quarters yes, month names no), and the legend/series names never. A deck on a
    # serif display face therefore keeps its register on the words and stops bobbing on the digits.
    nfname = numeral_face(_skin_number_face("0", font) or font, fallback=fname)
    cfname = numeral_run_face("".join(str(c) for c in (categories or [])), font, fallback=fname)
    try:
        ch.font.name = fname; ch.font.size = Pt(11); ch.font.color.rgb = ink
    except Exception:
        pass
    ch.has_title = False
    multi = len(series) > 1
    ch.has_legend = bool(legend and multi)
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False
        ch.legend.font.color.rgb = ink; ch.legend.font.name = fname
    for ax, axface in ((ch.category_axis, cfname), (ch.value_axis, nfname)):
        try:
            ax.tick_labels.font.color.rgb = ink; ax.tick_labels.font.name = axface; ax.tick_labels.font.size = Pt(10)
            ax.format.line.color.rgb = grid
        except Exception:
            pass
    try:                                    # data labels, when a caller turned them on, are numbers
        for plot in ch.plots:
            if plot.has_data_labels:
                plot.data_labels.font.name = nfname
    except Exception:
        pass
    try:
        ch.value_axis.major_gridlines.format.line.color.rgb = grid
        _rv = _skin("rule")                       # the language's rule skin: a hairline (chalk cannot be drawn in
        ch.value_axis.major_gridlines.format.line.width = Pt(0.25 if _rv in ("hairline", "chalk") else 0.5)
        if _rv == "dashed":                       # chart XML) or a dash
            from pptx.enum.dml import MSO_LINE_DASH_STYLE
            ch.value_axis.major_gridlines.format.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        ch.category_axis.has_major_gridlines = False
    except Exception:
        pass
    if value_fmt:
        if "{" in str(value_fmt):
            raise ValueError(
                "native_chart(value_fmt={!r}): that is the PYTHON format dialect. This parameter is "
                "written straight into the chart's EXCEL number-format code ('0.0%', '#,##0', "
                "'0.0\"x\"'), so PowerPoint would print it raw onto the slide. The Python "
                "'{{:...}}' dialect belongs to iso_bars/designed_charts, not here.".format(value_fmt))
        try:
            ch.value_axis.tick_labels.number_format = value_fmt
            ch.value_axis.tick_labels.number_format_is_linked = False
        except Exception:
            pass
    for i, ser in enumerate(ch.series):
        col = pal[i % len(pal)]
        if highlight is not None:
            col = pal[0] if i == highlight else muted
        try:
            ser.format.line.color.rgb = col; ser.format.line.width = Pt(2.5); ser.smooth = smooth
        except Exception:
            pass
        try:
            ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = col
            ser.marker.format.line.color.rgb = col
        except Exception:
            pass
        if kind and (kind.startswith("column") or kind.startswith("bar") or kind.startswith("area")):
            try:
                ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
            except Exception:
                pass
    # python-pptx writes font names into <a:latin> only, but PowerPoint renders CJK glyphs
    # (category/series labels like 一月/营收) from the <a:ea> slot — without this, a Chinese
    # deck's chart labels fall back to the theme's uncontrolled EA default font.
    try:
        for defrpr in ch._chartSpace.iter(qn('a:defRPr')):
            if defrpr.find(qn('a:ea')) is None:
                ea = defrpr.makeelement(qn('a:ea'), {'typeface': fname})
                latin = defrpr.find(qn('a:latin'))
                if latin is not None:
                    latin.addnext(ea)
                else:
                    defrpr.insert(0, ea)
    except Exception:
        pass
    return ch


def native_dual_axis(slide, x, y, w, h, categories, left, right, *, left_name="A", right_name="B",
                     palette=None, dark=False, font=None):
    """An **editable** two-scale line chart (real PowerPoint combo chart): `left` values on the left
    axis, `right` values on a SECONDARY right axis — the 'A↑ vs B↓' story (e.g. share % vs cost index).
    Click-to-edit and **any-language-safe**: non-Latin labels (CJK · Cyrillic · Greek · …) render via
    PowerPoint's fonts, no tofu (pass ``font=`` your deck's text font). The editable, non-rasterised
    replacement for ``designed_charts.dual_axis`` — especially for non-Latin labels."""
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    cd = CategoryChartData(); cd.categories = [str(c) for c in categories]
    cd.add_series(str(left_name), tuple(left)); cd.add_series(str(right_name), tuple(right))
    gf = slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    _theme_chart(ch, [(left_name, 1), (right_name, 1)], palette=palette, dark=dark, font=font,
                 highlight=None, legend=True, value_fmt=None, smooth=True, kind="line_markers")
    _chart_to_secondary(ch, dark=dark, font=font)
    return ch


def _chart_to_secondary(ch, *, dark, font):
    """Move the LAST series of a 2-series chart onto a SECONDARY right-hand value axis, drawn as a
    line (builds the combo-chart OOXML python-pptx has no public API for). Works whether the primary
    plot is a line or a bar chart — so it powers both dual-axis and Pareto (bars + cumulative line)."""
    ink = "EAF2FF" if dark else "222A37"
    fname = font or EAFONT or FONT
    pa = ch._chartSpace.xpath('.//c:plotArea')[0]
    prim = (pa.xpath('./c:lineChart') or pa.xpath('./c:barChart'))[0]
    axids = [int(e.get('val')) for e in prim.xpath('./c:axId')]
    cat2, val2 = max(axids) + 111, max(axids) + 222
    ser1 = prim.xpath('./c:ser')[-1]; prim.remove(ser1)
    txpr = (f'<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="1000">'
            f'<a:solidFill><a:srgbClr val="{ink}"/></a:solidFill><a:latin typeface="{fname}"/>'
            f'</a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr>')
    lc2 = parse_xml(f'<c:lineChart {nsdecls("c")}><c:grouping val="standard"/><c:varyColors val="0"/>'
                    f'<c:marker val="1"/><c:axId val="{cat2}"/><c:axId val="{val2}"/></c:lineChart>')
    lc2.insert(2, ser1); prim.addnext(lc2)
    pa.append(parse_xml(f'<c:valAx {nsdecls("c", "a")}><c:axId val="{val2}"/><c:scaling>'
                        f'<c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="r"/>'
                        f'{txpr}<c:crossAx val="{cat2}"/><c:crosses val="max"/></c:valAx>'))
    pa.append(parse_xml(f'<c:catAx {nsdecls("c")}><c:axId val="{cat2}"/><c:scaling>'
                        f'<c:orientation val="minMax"/></c:scaling><c:delete val="1"/><c:axPos val="b"/>'
                        f'<c:crossAx val="{val2}"/></c:catAx>'))


def native_donut(slide, x, y, w, h, segments, center_value="", center_label="", *,
                 palette=None, dark=False, font=None):
    """Editable part-to-whole **DOUGHNUT** + an optional headline KPI in the hole (native chart;
    click-to-edit; any-language-safe). segments = [(label, value), ...]. Editable replacement for
    designed_charts.donut_kpi. (The KPI is a separate native textbox — nudge it onto the hole if needed.)"""
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    if not segments:
        raise ValueError("native_donut needs at least one segment")
    cd = CategoryChartData(); cd.categories = [str(s[0]) for s in segments]
    cd.add_series("", tuple(s[1] for s in segments))
    gf = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ink = RGBColor(0xEA, 0xF2, 0xFF) if dark else RGBColor(0x22, 0x2A, 0x37)
    mute = RGBColor(0x8A, 0x93, 0xA6) if dark else RGBColor(0x9A, 0xA0, 0xAE)
    fname = font or EAFONT or FONT
    pal = [_as_rgb(c) for c in (palette or ACCENTS)]
    ch.has_title = False
    try:
        ch.font.name = fname; ch.font.color.rgb = ink; ch.font.size = Pt(11)
        ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False; ch.legend.font.color.rgb = ink; ch.legend.font.name = fname
    except Exception:
        pass
    for i, pt in enumerate(ch.series[0].points):
        try:
            pt.format.fill.solid(); pt.format.fill.fore_color.rgb = pal[i % len(pal)]
        except Exception:
            pass
    if center_value or center_label:
        runs = []
        if center_value:
            runs.append([(str(center_value), 28, ink, True, False, fname)])
        if center_label:
            runs.append([(str(center_label), 12, mute, False, False, fname)])
        text(slide, x + w * 0.18, y + h * 0.32, w * 0.64, h * 0.30, runs,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    return ch


def native_pareto(slide, x, y, w, h, items, *, palette=None, dark=False, font=None,
                  count_name="Count", cum_name="Cumulative %"):
    """Editable **Pareto**: ranked columns + a cumulative-% line on a secondary axis (native combo
    chart; click-to-edit; any-language-safe). items = [(label, value), ...] (sorted desc by you).
    `count_name`/`cum_name` are the legend series names — CJK decks pass e.g. 数量 / 累计 %.
    Editable replacement for designed_charts.pareto."""
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    if not items:
        raise ValueError("native_pareto needs at least one item")
    vals = [float(v) for _, v in items]
    tot = sum(vals) or 1.0
    cum, run = [], 0.0
    for v in vals:
        run += v; cum.append(round(100.0 * run / tot, 1))
    cd = CategoryChartData(); cd.categories = [str(k) for k, _ in items]
    cd.add_series(count_name, tuple(vals)); cd.add_series(cum_name, tuple(cum))
    gf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    pal = [_as_rgb(c) for c in (palette or ACCENTS)]
    _theme_chart(ch, [(count_name, 1), (cum_name, 1)], palette=pal, dark=dark, font=font,
                 highlight=0, legend=True, value_fmt=None, smooth=False, kind="column")
    _chart_to_secondary(ch, dark=dark, font=font)
    # count bars sit on the primary axis — pin it to 0 so bar length reads as count, not count−min
    if all(v >= 0 for v in vals):
        try:
            ch.value_axis.minimum_scale = 0
        except Exception:
            pass
    return ch


def native_bubble(slide, x, y, w, h, points, *, palette=None, dark=False, font=None,
                  xlabel="", ylabel=""):
    """Editable **bubble** chart — x vs y with a third (size) dimension (native; click-to-edit;
    any-language-safe). points = [(x, y, size[, label]), ...]. Editable cousin of designed_charts.bubble_trend."""
    from pptx.chart.data import BubbleChartData
    from pptx.enum.chart import XL_CHART_TYPE
    if not points:
        raise ValueError("native_bubble needs at least one point")
    bcd = BubbleChartData()
    ser = bcd.add_series("")
    for p in points:
        ser.add_data_point(float(p[0]), float(p[1]), float(p[2]))
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BUBBLE, Inches(x), Inches(y), Inches(w), Inches(h), bcd)
    ch = gf.chart
    ink = RGBColor(0xEA, 0xF2, 0xFF) if dark else RGBColor(0x22, 0x2A, 0x37)
    grid = RGBColor(0x2A, 0x35, 0x55) if dark else RGBColor(0xE7, 0xE9, 0xF0)
    fname = font or EAFONT or FONT
    pal = [_as_rgb(c) for c in (palette or ACCENTS)]
    ch.has_title = False; ch.has_legend = False
    try:
        ch.font.name = fname; ch.font.color.rgb = ink; ch.font.size = Pt(11)
        ch.series[0].format.fill.solid(); ch.series[0].format.fill.fore_color.rgb = pal[0]
    except Exception:
        pass
    for ax in (ch.category_axis, ch.value_axis):
        try:
            ax.tick_labels.font.color.rgb = ink; ax.tick_labels.font.name = numeral_face(font, fallback=fname)
            ax.format.line.color.rgb = grid
            ax.major_gridlines.format.line.color.rgb = grid; ax.major_gridlines.format.line.width = Pt(0.5)
        except Exception:
            pass
    # `xlabel`/`ylabel` were accepted, documented, and discarded — a scatter with no axis titles is
    # unreadable ("bubble size = what? x = what?"), and the caller who passed them had no way to
    # know they had been dropped. Written as real axis titles in the deck's own font.
    for ax, lab in ((ch.category_axis, xlabel), (ch.value_axis, ylabel)):
        try:
            if lab:
                ax.has_title = True
                ax.axis_title.text_frame.text = lab
                f = ax.axis_title.text_frame.paragraphs[0].runs[0].font
                f.size = Pt(10); f.bold = False; f.name = fname; f.color.rgb = ink
        except Exception:
            pass
    return ch


# ================================================================= tables & code
def _hex(c):
    return c if isinstance(c, str) else str(c)   # RGBColor.__str__ -> 'RRGGBB'

def _as_rgb(c):
    """Accept a colour as an RGBColor, a hex string ('RRGGBB' or '#RRGGBB'), or an (r, g, b) tuple
    of whole numbers 0-255 — one convention everywhere, tolerant of a leading '#'.

    A plain tuple used to pass through unchanged, and a caller that wrote it into XML produced
    `val="(212, 255, 58)"` — a corrupt file, silently (measured 2026-10-03 through `mark()`). And a
    word like "yellow" died as `invalid literal for int() with base 16: 'ye'`, which names nothing
    the caller wrote. Both now come back as an RGBColor or a message that says what a colour is."""
    if isinstance(c, RGBColor) or c is None:
        return c
    if isinstance(c, str):
        s = c.strip().lstrip("#")
        if len(s) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in s):
            raise ValueError("colour {!r} is not 'RRGGBB' hex — pass e.g. 'D4FF3A' or '#D4FF3A', an "
                             "RGBColor, or an (r, g, b) tuple".format(c))
        return RGBColor.from_string(s.upper())
    if (isinstance(c, (tuple, list)) and len(c) == 3
            and all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 255 for v in c)):
        return RGBColor(*c)
    return c

def _clear_table_style(tbl):
    """Strip PowerPoint's default banded-blue table theme so WE control every fill and
    rule (the default theme looks nothing like the deck). Sets the built-in 'No Style,
    No Grid' style and turns off first-row/banding emphasis."""
    NO_STYLE = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
    el = tbl._tbl
    tblPr = el.find(qn('a:tblPr'))
    if tblPr is None:
        tblPr = el.makeelement(qn('a:tblPr'), {}); el.insert(0, tblPr)
    tblPr.set('firstRow', '0'); tblPr.set('bandRow', '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is None:
        sid = tblPr.makeelement(qn('a:tableStyleId'), {}); tblPr.append(sid)
    sid.text = NO_STYLE

_FILLISH = {qn('a:noFill'), qn('a:solidFill'), qn('a:gradFill'), qn('a:blipFill'),
            qn('a:pattFill'), qn('a:grpFill'), qn('a:cell3D'), qn('a:headers')}

def _cell_rules(cell, top=None, bottom=None, dash=None):
    """Add booktabs horizontal rules to a table cell. top/bottom = (color, weight_pt) or
    None. Inserts <a:lnT>/<a:lnB> in the correct schema position (before the fill). `dash` = a preset
    dash ('dash') for a visual language whose rule skin is dashed."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        for old in tcPr.findall(qn(tag)):
            tcPr.remove(old)
    anchor = next((ch for ch in tcPr if ch.tag in _FILLISH), None)
    def make(tag, spec):
        color, w = spec
        ln = tcPr.makeelement(qn(tag), {'w': str(int(w * 12700)), 'cap': 'flat',
                                        'cmpd': 'sng', 'algn': 'ctr'})
        sf = ln.makeelement(qn('a:solidFill'), {})
        sf.append(ln.makeelement(qn('a:srgbClr'), {'val': _hex(color)}))
        ln.append(sf)
        if dash:                                               # after the fill: the schema's order
            ln.append(ln.makeelement(qn('a:prstDash'), {'val': dash}))
        return ln
    for tag, spec in (('a:lnT', top), ('a:lnB', bottom)):   # lnT before lnB (schema order)
        if spec is None:
            continue
        ln = make(tag, spec)
        (anchor.addprevious(ln) if anchor is not None else tcPr.append(ln))


def table(slide, x, y, w, rows, col_w=None, header=True, highlight=None,
          numeric_cols=None, size=13, row_h=0.34, head_c=DEEP, body_c=SLATE,
          rule_c=MUTE, hi_fill=TINT, hi_c=MAGENTA, font=None):
    """A clean booktabs-style data table — for a dense comparison a chart can't carry
    (many methods × many metrics). `rows` = list of rows of cell strings; row 0 is the
    header when header=True.

    Foreground the comparison the AUTHORS make (see step 1): pass `highlight=<i>` (0-based
    over the BODY rows) to bold + tint the proposed method's row, so the eye lands on the
    one row that matters — a results table exists to make ONE comparison obvious, not to be
    read cell by cell. `numeric_cols` = column indices to right-align (numbers read better
    right-aligned). `col_w` = column widths in inches (defaults to an equal split of `w`).

    Styled with NO PowerPoint theme — no banded blue, no gridlines: just a top rule, a rule
    under the header, and a bottom rule, so it reads like a paper table. Returns the bottom
    y so the caller keeps a GUTTER below it.

    NOTE: on a *presented* slide keep cells terse and highlight one row — it's a slide, not a
    spreadsheet. A **read-alone reference / appendix** table can legitimately be denser (more rows,
    smaller `row_h`, per-column rules) since the reader studies it without a narrator. A cell long
    enough to wrap past `row_h` will grow the row, so verify the render. For a *trend*, prefer a chart
    (`equation_png`/matplotlib or a dedicated figure-making workflow, if available);
    a table is for exact values."""
    ncol = max(len(r) for r in rows)
    nrow = len(rows)
    if col_w is None:
        # content-aware default: size each column to its widest cell (so a text label column isn't
        # starved into widows while numeric columns waste space), then normalise to span w.
        pad = 0.24                                     # cell L+R margins + a little breathing room
        natw = []
        for j in range(ncol):
            mx = 0.0
            for i in range(nrow):
                txt = rows[i][j] if j < len(rows[i]) else ""
                mx = max(mx, _natural_width_in([(txt, header and i == 0)], size, font))
            natw.append(max(mx, 0.4) + pad)
        tot_w = sum(natw) or w
        col_w = [nw * w / tot_w for nw in natw]
    h = row_h * nrow
    tbl = slide.shapes.add_table(nrow, ncol, Inches(x), Inches(y), Inches(w), Inches(h)).table
    _clear_table_style(tbl)
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    numeric = set(numeric_cols or [])
    hi_row = (highlight + (1 if header else 0)) if highlight is not None else None
    for i in range(nrow):
        tbl.rows[i].height = Inches(row_h)
        is_head = header and i == 0
        is_hi = (i == hi_row)
        for j in range(ncol):
            cell = tbl.cell(i, j)
            raw = rows[i][j] if j < len(rows[i]) else ""
            # table cells count toward lint's 盘古之白 tally, so the opt-in CJK_SPACING
            # normalizer covers them too (pangu() is a no-op when the flag is unset)
            cell.text = pangu(cjk_punct(raw) if EAFONT else raw, _spacing_mode(str(raw)))
            cell.margin_left = cell.margin_right = Pt(7)
            cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if is_hi:
                cell.fill.solid(); cell.fill.fore_color.rgb = hi_fill
            else:
                cell.fill.background()
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if j in numeric else PP_ALIGN.LEFT
            col = head_c if is_head else (hi_c if is_hi else body_c)
            # A results table is mostly digits, and lint_deck's OLDSTYLE_FIGURES warn cannot see
            # into a table (has_text_frame is False on a GraphicFrame), so the guard has to be here.
            # Per CELL, not per table: "0.9153" gets a lining face while the "method" column keeps
            # the deck's own font, so a serif deck stays a serif deck and only the numbers stop bobbing.
            cfont = numeral_run_face(raw, _skin_number_face(raw, font) or font, fallback=font or FONT)
            for r in p.runs:
                set_font(r, size, col, bold=is_head or is_hi, font=cfont)
    # booktabs rules: \toprule, \midrule (under header), \bottomrule — nothing else
    spec = {}
    for j in range(ncol):
        spec.setdefault((0, j), {})['top'] = (head_c, 1.4)
        if header and nrow > 1:
            spec.setdefault((0, j), {})['bottom'] = (rule_c, 0.8)
        spec.setdefault((nrow - 1, j), {})['bottom'] = (head_c, 1.4)
    rv = _skin("rule")
    wk = 0.5 if rv in ("hairline", "chalk") else 1.0       # chalk cannot be drawn in a table border: a hairline
    dash = "dash" if rv == "dashed" else None
    _wk = lambda t: (t[0], t[1] * wk) if t else t
    for (i, j), s in spec.items():
        _cell_rules(tbl.cell(i, j), top=_wk(s.get('top')), bottom=_wk(s.get('bottom')), dash=dash)
    return y + h


def code_block(slide, x, y, w, code, size=12, lang=None, highlight_lines=None,
               panel=DEEP, text_c=PALE, hi_c=WHITE, hi_fill=None, line_numbers=False,
               pad=0.16, line_h=None):
    """A monospace code panel — preserved indentation, optional per-line highlighting.
    `code` = a string with real newlines (or a list of lines); leading/trailing blank
    lines are trimmed. Renders on a dark rounded panel by default (for a LIGHT deck pass
    panel=LIGHT or a tint + text_c=DEEP). `highlight_lines` = 1-based line numbers to
    emphasise (brighter, bold; pass hi_fill=<color> for a highlight band too).

    Keep snippets SHORT — a slide shows the 5 lines that carry the idea, not a file; elide
    the rest with '# ...'. Uses MONO so indentation and columns line up. Returns bottom y."""
    lines = code.split("\n") if isinstance(code, str) else list(code)
    lines = [ln.expandtabs(4) for ln in lines]   # tabs -> spaces so indentation is real
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        lines = [""]
    hl = set(highlight_lines or [])
    line_h = line_h or size / 72.0 * 1.42
    gutter_w = (size / 72.0 * 0.62 * (len(str(len(lines))) + 1)) if line_numbers else 0.0
    h = pad * 2 + line_h * len(lines)
    box(slide, x, y, w, h, fill=panel, round=True)
    if hi_fill is not None:
        for k in hl:
            if 1 <= k <= len(lines):
                box(slide, x + 0.05, y + pad + (k - 1) * line_h - line_h * 0.06,
                    w - 0.10, line_h, fill=hi_fill)
    runs = [[(ln if ln.strip() else " ", size, (hi_c if k in hl else text_c),
              k in hl, False, MONO)]
            for k, ln in enumerate(lines, start=1)]
    tb = text(slide, x + pad + gutter_w, y + pad, w - 2 * pad - gutter_w, h, runs,
              space_after=0, line_spacing=1.0)
    tb.text_frame.word_wrap = False   # a long line clips instead of wrapping (which would
    #                                   break indentation and the height estimate) — the
    #                                   docstring's "keep snippets short" is the real fix.
    # ...but a clip is INVISIBLE to every gate: word_wrap=False means the height model stays
    # right, the box stays on canvas, and lint_layout sees a well-behaved shape while the end of
    # the line simply is not on the slide. That is the same silent class as a mis-measured mono
    # width, so measure it here — in MONO, the face it is actually set in — and say so.
    _avail = w - 2 * pad - gutter_w
    _over = []
    for _k, _ln in enumerate(lines, start=1):
        if not _ln.strip():
            continue
        if _measure_lines([(_ln, _k in hl)], size, _avail - TEXT_INSET_LR, font=MONO) > 1:
            _over.append(_k)
    if _over:
        _shown = ", ".join(str(k) for k in _over[:4]) + ("…" if len(_over) > 4 else "")
        print("[deckkit] code_block: line(s) {} exceed {:.2f}in at {}pt and will CLIP "
              "(word_wrap is off so indentation survives) — shorten the line, lower `size`, "
              "widen `w`, or elide with '# ...'".format(_shown, _avail, size))
    if line_numbers:
        nruns = [[(str(k), size, text_c, False, False, MONO)] for k in range(1, len(lines) + 1)]
        text(slide, x + pad - 0.02, y + pad, gutter_w, h, nruns,
             align=PP_ALIGN.RIGHT, space_after=0, line_spacing=1.0)
    if lang:
        text(slide, x + w - 1.3, y + 0.06, 1.2, 0.22,
             [[(lang, 9, text_c, False, False, MONO)]], align=PP_ALIGN.RIGHT, space_after=0)
    return y + h


# ----- lightweight ASCII equation fallback (editable text; use when matplotlib
#       isn't available or the equation is trivial) -----
N   = lambda t: (t, 'n')      # normal run
SUP = lambda t: (t, 'sup')    # superscript run
SUB = lambda t: (t, 'sub')    # subscript run

def eq_par(tf, tokens, base, color, first=False, italic=False, font=None):
    """One equation line inside a text frame. tokens = list of N()/SUP()/SUB().
    Uses real baseline shifts + ASCII letters, so it renders crisply in any font.
    `font` resolves to EQFONT at call time (so reassigning deckkit.EQFONT re-themes math).
    Example:  eq_par(tf, [N('A'),SUP('H'),N(' y = '),N('D'),SUB('r'),SUP('T')], 14, WHITE)"""
    font = font or EQFONT          # resolve at call time so re-theming EQFONT takes effect
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(2); p.space_before = Pt(0); p.line_spacing = 1.12
    p.alignment = PP_ALIGN.LEFT
    for txt, kind in tokens:
        r = p.add_run(); r.text = txt
        size = base if kind == 'n' else base * 0.62
        set_font(r, size, color, italic=italic, font=font)
        if kind in ('sup', 'sub'):
            r._r.get_or_add_rPr().set('baseline', '30000' if kind == 'sup' else '-22000')
    return p


# ============================================================ editable native math
# A LaTeX-subset → real TEXT RUNS renderer: italic variables, upright operators, true
# sub/superscripts, math symbols, in a math font. The result is CLICK-EDITABLE native
# text that renders identically in PowerPoint / Keynote / LibreOffice / PDF — unlike
# equation_png (a flat raster). Use this for LINEAR formulas (sums, norms, sub/superscripts,
# Greek, operators); 2-D math (fractions, matrices, stacked limits) raises — use
# equation_png there. See SKILL §4 "Equations".
_EQ_GREEK = {'alpha':'α','beta':'β','gamma':'γ','delta':'δ','epsilon':'ε','varepsilon':'ε',
'zeta':'ζ','eta':'η','theta':'θ','vartheta':'ϑ','iota':'ι','kappa':'κ','lambda':'λ','mu':'μ',
'nu':'ν','xi':'ξ','pi':'π','rho':'ρ','sigma':'σ','tau':'τ','upsilon':'υ','phi':'φ','varphi':'φ',
'chi':'χ','psi':'ψ','omega':'ω','Gamma':'Γ','Delta':'Δ','Theta':'Θ','Lambda':'Λ','Xi':'Ξ',
'Pi':'Π','Sigma':'Σ','Upsilon':'Υ','Phi':'Φ','Psi':'Ψ','Omega':'Ω'}
_EQ_SYM = {'sum':'Σ','prod':'Π','int':'∫','oint':'∮','partial':'∂','nabla':'∇','infty':'∞',
'cdot':'·','times':'×','div':'÷','pm':'±','mp':'∓','ast':'∗','star':'⋆','circ':'∘','bullet':'∙',
'leq':'≤','le':'≤','geq':'≥','ge':'≥','neq':'≠','ne':'≠','approx':'≈','sim':'∼','simeq':'≃',
'equiv':'≡','cong':'≅','propto':'∝','ll':'≪','gg':'≫','in':'∈','notin':'∉','subset':'⊂',
'subseteq':'⊆','supset':'⊃','cup':'∪','cap':'∩','forall':'∀','exists':'∃','rightarrow':'→',
'to':'→','Rightarrow':'⇒','leftarrow':'←','Leftarrow':'⇐','leftrightarrow':'↔','mapsto':'↦',
'odot':'⊙','oplus':'⊕','otimes':'⊗','langle':'⟨','rangle':'⟩','ldots':'…','cdots':'⋯','dots':'…',
'top':'⊤','perp':'⊥','angle':'∠','prime':'′','hbar':'ℏ','ell':'ℓ','Re':'ℜ','Im':'ℑ'}
_EQ_MCAL = {'A':'𝒜','B':'ℬ','C':'𝒞','D':'𝒟','E':'ℰ','F':'ℱ','G':'𝒢','H':'ℋ','I':'ℐ','J':'𝒥',
'K':'𝒦','L':'ℒ','M':'ℳ','N':'𝒩','O':'𝒪','P':'𝒫','Q':'𝒬','R':'ℛ','S':'𝒮','T':'𝒯','U':'𝒰',
'V':'𝒱','W':'𝒲','X':'𝒳','Y':'𝒴','Z':'𝒵'}
_EQ_BB = {'R':'ℝ','N':'ℕ','Z':'ℤ','Q':'ℚ','C':'ℂ','E':'𝔼','P':'ℙ'}
_EQ_ACC = {'hat':'̂','widehat':'̂','tilde':'̃','widetilde':'̃','bar':'̄',
'vec':'⃗','dot':'̇','ddot':'̈','check':'̌','breve':'̆','acute':'́',
'grave':'̀'}
_EQ_2D = {'frac','dfrac','tfrac','sqrt','begin','overline','underline','binom','matrix','pmatrix',
'bmatrix','vmatrix','overbrace','underbrace','substack'}
# log-like operator names render as UPRIGHT roman text (correct LaTeX) — spelling their letters is right
_EQ_OPNAMES = {'min','max','arg','sup','inf','lim','limsup','liminf','log','ln','lg','exp','sin','cos',
'tan','cot','sec','csc','sinh','cosh','tanh','arcsin','arccos','arctan','det','dim','ker','deg','gcd',
'hom','Pr','mod','bmod'}

def _eq_read_group(s, i):
    depth = 0; j = i
    while j < len(s):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: return s[i+1:j], j+1
        j += 1
    return s[i+1:], len(s)

def _eq_resolve(s):
    """Resolve a LaTeX chunk (no top-level _/^) → list of (display_char, italic_bool)."""
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            j = i+1; name = ''
            while j < len(s) and s[j].isalpha(): name += s[j]; j += 1
            if name == '':                                   # escaped symbol: \|  \{  \}  \%
                sym = s[j] if j < len(s) else ''
                out.append(('‖' if sym == '|' else sym, False)); i = j+1; continue
            if name in _EQ_ACC:                              # accents: \hat{x} → x̂
                if j < len(s) and s[j] == '{': inner, j = _eq_read_group(s, j)
                else: inner = s[j] if j < len(s) else ''; j += 1
                u = _eq_resolve(inner)
                if u: u[0] = (u[0][0] + _EQ_ACC[name], u[0][1])
                out.extend(u); i = j; continue
            if name in ('mathcal','mathbf','mathrm','mathbb','mathit','text','operatorname','boldsymbol'):
                if j < len(s) and s[j] == '{': inner, j = _eq_read_group(s, j)
                else: inner = s[j] if j < len(s) else ''; j += 1
                if name == 'mathcal':
                    for ch in inner: out.append((_EQ_MCAL.get(ch, ch), ch not in _EQ_MCAL))
                elif name == 'mathbb':
                    for ch in inner: out.append((_EQ_BB.get(ch, ch), ch not in _EQ_BB))
                elif name in ('mathrm','text','operatorname'):
                    for ch in inner: out.append((ch, False))
                else:
                    for ch in inner: out.append((ch, ch.isalpha()))
                i = j; continue
            if name in _EQ_2D:
                raise NotImplementedError(f"\\{name} needs 2-D layout — use equation_png for this formula")
            if name in _EQ_GREEK: out.append((_EQ_GREEK[name], False)); i = j; continue
            if name in _EQ_SYM:   out.append((_EQ_SYM[name], False)); i = j; continue
            if name in ('left','right','displaystyle','textstyle','limits','nolimits','bigl','bigr','Bigl','Bigr'):
                i = j; continue
            if name in ('quad','qquad'): out.append(('  ', False)); i = j; continue
            if name in _EQ_OPNAMES:                           # log-like operator (\min \arg \log …) → upright roman
                for ch in name: out.append((ch, False))
                i = j; continue
            # any OTHER unknown command (\mathscr \overrightarrow \stackrel \models …) is unsupported by
            # the LINEAR parser — FAIL LOUD rather than spell its letters as garbage; the caller switches
            # that one formula to equation_png.
            raise NotImplementedError(f"\\{name} not supported by native math — use equation_png for this formula")
        if c in '{}': i += 1; continue
        if c == '|': out.append(('‖', False)); i += 1; continue
        if c == ' ': out.append((' ', False)); i += 1; continue
        out.append((c, c.isalpha())); i += 1
    return out

def latex_to_runs(latex):
    """LaTeX-subset string → list of (text, kind) tokens; kind ∈ n/i/sub/sup/isub/isup.
    Raises NotImplementedError on 2-D constructs (\\frac, matrices, …)."""
    s = latex.strip()
    for a, b in (('\\,',' '),('\\;',' '),('\\:',' '),('\\!',''),('~',' '),('\\ ',' ')):
        s = s.replace(a, b)
    out = []; i = 0
    def push(units, lvl):
        for ch, ital in units:
            kind = ('isup' if ital else 'sup') if lvl > 0 else \
                   ('isub' if ital else 'sub') if lvl < 0 else ('i' if ital else 'n')
            out.append((ch, kind))
    while i < len(s):
        c = s[i]
        if c in '_^':
            lvl = 1 if c == '^' else -1; j = i+1
            if j < len(s) and s[j] == '{':
                inner, j = _eq_read_group(s, j); push(_eq_resolve(inner), lvl)
            elif j < len(s) and s[j] == '\\':
                k = j+1
                while k < len(s) and s[k].isalpha(): k += 1
                push(_eq_resolve(s[j:k]), lvl); j = k
            else:
                push(_eq_resolve(s[j:j+1]) if j < len(s) else [], lvl); j = j+1
            i = j; continue
        if c == '\\':
            j = i+1
            while j < len(s) and s[j].isalpha(): j += 1
            if j == i+1 and j < len(s):            # escaped NON-alpha symbol (\| \{ \% …) — consume the symbol char
                j += 1
            if j < len(s) and s[j] == '{': _, j = _eq_read_group(s, j)
            push(_eq_resolve(s[i:j]), 0); i = j; continue
        push(_eq_resolve(c), 0); i += 1
    return [(t, k) for t, k in out if t != '']   # drop any spurious empty runs (lone '\\', escaped delimiters)

FORMULA_MAX_PT = 44             # a formula never goes past title size (lint_layout FORMULA_OVERSIZE)
EQ_MATHFONT = "STIX Two Math"   # math font with ℒ Σ ‖ … ; 'Cambria Math' is the Office-portable alt

def equation_native(slide, x, y, w, h, latex, *, size=20, color=DEEP, font=None,
                    align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE):
    """EDITABLE native math — the PREFERRED way to put a formula the user may edit on a slide.
    Renders a LaTeX-subset (or a pre-tokenised list) as real, click-editable PowerPoint TEXT
    RUNS (italic variables · upright operators · true sub/superscripts · math glyphs) in a math
    `font`, so it renders identically in PowerPoint / Keynote / LibreOffice / PDF AND stays
    editable — unlike `equation_png` (a flat raster). For LINEAR formulas; 2-D math (fractions,
    stacked limits) raises NotImplementedError → use `equation_omml` (editable in PowerPoint), or
    `equation_png` for matrices.

    `latex` e.g. r"\\mathcal{L} = \\sum_i \\|A x_i - y_i\\|_2^2 + \\lambda R(x_i)" (or a list of
    (text, kind) tokens). `font` defaults to a math font (`EQ_MATHFONT` = 'STIX Two Math'; set it
    to 'Cambria Math' for Office portability — flag the dependency at hand-off). `size` is the
    base point size; keep it ≈ the deck's body size, consistent across slides. Returns the textbox."""
    toks = latex if isinstance(latex, list) else latex_to_runs(latex)
    fnt = font or EQ_MATHFONT
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = "Equation native · {:.0f}pt".format(size)       # read by lint_layout's FORMULA_OVERSIZE
    tf = tb.text_frame; tf.word_wrap = True
    try: tf.vertical_anchor = anchor
    except Exception: pass
    for m in ('left','right','top','bottom'):
        setattr(tf, 'margin_' + m, Inches(0.02))
    p = tf.paragraphs[0]; p.alignment = align
    for txt, k in toks:
        r = p.add_run(); r.text = txt
        sz = size * (0.62 if k in ('sub','sup','isub','isup') else 1.0)
        set_font(r, sz, color, italic=(k in ('i','isub','isup')), font=fnt)
        if k in ('sup','isup'): r._r.get_or_add_rPr().set('baseline', '30000')
        if k in ('sub','isub'): r._r.get_or_add_rPr().set('baseline', '-22000')
    return tb


# ================================================================ editable 2-D math (OMML)
# PowerPoint stores a typed equation as OMML inside `mc:AlternateContent`: the Choice (a14:m) is
# the live, editable equation; the Fallback is a picture for any app that does not read a14. On
# LibreOffice 26.2 that fallback IS what renders (measured 2026-11-27: the PDF shows the PNG, no
# math text), and PowerPoint for Mac draws the Choice as real Cambria Math (fraction bar, radical,
# superscript all laid out). So one object is editable where the user edits and pixel-identical to
# equation_png wherever the deck is rendered or checked.
_OM_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
_OM_NARY = {'sum': '∑', 'prod': '∏', 'coprod': '∐', 'int': '∫', 'iint': '∬', 'iiint': '∭',
            'oint': '∮', 'bigcup': '⋃', 'bigcap': '⋂'}
_OM_REL = set('=<>') | {'≤', '≥', '≠', '≈', '∼', '≃', '≡', '≅', '∝', '→', '⇒', '↦', '∈'}
_OM_DELIM = {'(': '(', ')': ')', '[': '[', ']': ']', '|': '|', '.': '', '\\|': '‖', '\\{': '{',
             '\\}': '}', '\\langle': '⟨', '\\rangle': '⟩', '\\lfloor': '⌊', '\\rfloor': '⌋',
             '\\lceil': '⌈', '\\rceil': '⌉'}


def _om_esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class _OmmlParser:
    """LaTeX subset → OMML element strings. Covers what equation_png's mathtext covers (fractions,
    roots, scripts, big operators with limits, accents, \\left…\\right, fonts); an unknown command
    raises NotImplementedError instead of being spelled out as letters."""

    def __init__(self, s, rpr, raw=False):
        if not raw:                      # raw: a slice of an already-normalised string (offsets kept)
            for a, b in (('\\,', ' '), ('\\;', ' '), ('\\:', ' '), ('\\!', ''), ('~', ' '),
                         ('\\ ', ' ')):
                s = s.replace(a, b)
            s = s.strip().strip('$')
        self.s, self.i, self.rpr = s, 0, rpr

    def run(self, text, sty=None):
        if not text:
            return ''
        mrpr = f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else ''
        return f'<m:r>{mrpr}{self.rpr}<m:t xml:space="preserve">{_om_esc(text)}</m:t></m:r>'

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ''

    def cmd(self):                       # at '\\': read the control word (or one escaped symbol)
        j = self.i + 1
        while j < len(self.s) and self.s[j].isalpha():
            j += 1
        if j == self.i + 1 and j < len(self.s):
            j += 1
        name, self.i = self.s[self.i + 1:j], j
        return name

    def group_text(self):                # raw text of the next {…} (or the next single char)
        while self.peek() == ' ':
            self.i += 1
        if self.peek() == '{':
            inner, self.i = _eq_read_group(self.s, self.i)
            return inner
        c = self.peek(); self.i += 1
        return c

    def arg(self):                       # the next atom as OMML (a group, a command, or one char)
        while self.peek() == ' ':
            self.i += 1
        if self.peek() == '{':
            return _OmmlParser(self.group_text(), self.rpr).parse()
        return ''.join(self.atom() or [])

    def delim(self):
        while self.peek() == ' ':
            self.i += 1
        if self.peek() == '\\':
            tok = '\\' + self.cmd()
        else:
            tok = self.peek(); self.i += 1
        if tok not in _OM_DELIM:
            raise NotImplementedError(f"delimiter {tok!r} not supported in OMML — use equation_png")
        return _OM_DELIM[tok]

    def atom(self):
        """Parse one atom; returns a list of OMML strings (an atom may be several runs)."""
        c = self.peek()
        if c == '{':
            return [self.arg()]
        if c in '}':
            self.i += 1; return []
        if c == ' ':
            self.i += 1; return []
        if c == '|':
            self.i += 1; return [self.run('|', 'p')]
        if c != '\\':
            self.i += 1
            if c.isalpha():
                return [self.run(c)]
            return [self.run(c, 'p')]
        start = self.i
        name = self.cmd()
        if name in ('frac', 'dfrac', 'tfrac'):
            num, den = self.arg(), self.arg()
            return [f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>']
        if name == 'binom':
            top, bot = self.arg(), self.arg()
            return [f'<m:d><m:e><m:f><m:fPr><m:type m:val="noBar"/></m:fPr><m:num>{top}</m:num>'
                    f'<m:den>{bot}</m:den></m:f></m:e></m:d>']
        if name == 'sqrt':
            deg = ''
            if self.peek() == '[':
                j = self.s.index(']', self.i)
                deg = _OmmlParser(self.s[self.i + 1:j], self.rpr).parse(); self.i = j + 1
            body = self.arg()
            pr = '' if deg else '<m:radPr><m:degHide m:val="1"/></m:radPr>'
            return [f'<m:rad>{pr}<m:deg>{deg}</m:deg><m:e>{body}</m:e></m:rad>']
        if name in _EQ_ACC:
            body = self.arg()
            return [f'<m:acc><m:accPr><m:chr m:val="{_EQ_ACC[name]}"/></m:accPr><m:e>{body}</m:e></m:acc>']
        if name in ('overline', 'underline'):
            pos = 'top' if name == 'overline' else 'bot'
            return [f'<m:bar><m:barPr><m:pos m:val="{pos}"/></m:barPr><m:e>{self.arg()}</m:e></m:bar>']
        if name == 'left':
            beg = self.delim()
            depth, j = 0, self.i
            while j < len(self.s):              # the matching \right at this nesting level
                if self.s.startswith('\\left', j):
                    depth += 1
                elif self.s.startswith('\\right', j):
                    if depth == 0:
                        break
                    depth -= 1
                j += 1
            else:
                raise NotImplementedError("\\left without \\right")
            body = _OmmlParser(self.s[self.i:j], self.rpr).parse()
            self.i = j + len('\\right')
            end = self.delim()
            return [f'<m:d><m:dPr><m:begChr m:val="{_om_esc(beg)}"/><m:endChr m:val="{_om_esc(end)}"/>'
                    f'</m:dPr><m:e>{body}</m:e></m:d>']
        if name in _OM_NARY:
            return [('NARY', _OM_NARY[name])]
        if name in ('mathrm', 'text', 'operatorname', 'mathbf', 'mathit', 'boldsymbol', 'mathcal',
                    'mathbb'):
            inner = self.group_text()
            if name == 'mathcal':
                return [self.run(''.join(_EQ_MCAL.get(ch, ch) for ch in inner), 'p')]
            if name == 'mathbb':
                return [self.run(''.join(_EQ_BB.get(ch, ch) for ch in inner), 'p')]
            sty = {'mathbf': 'b', 'boldsymbol': 'bi', 'mathit': 'i'}.get(name, 'p')
            return [self.run(inner.replace('\\', ''), sty)]
        if name in _EQ_OPNAMES:          # \\arg\\min: PowerPoint would set it "argmin" — thin space
            prev = re.search(r"\\([A-Za-z]+)\s*$", self.s[:start])
            return [self.run(('\u2009' if prev and prev.group(1) in _EQ_OPNAMES else '') + name, 'p')]
        if name in _EQ_GREEK:
            return [self.run(_EQ_GREEK[name], 'p' if name[0].isupper() else None)]
        if name in _EQ_SYM:
            return [self.run(_EQ_SYM[name], 'p')]
        if name in ('quad', 'qquad'):
            return [self.run(' ' * (1 if name == 'quad' else 2), 'p')]
        if name in ('displaystyle', 'textstyle', 'limits', 'nolimits', 'bigl', 'bigr', 'Bigl', 'Bigr',
                    'big', 'Big'):
            return []
        if len(name) == 1 and not name.isalpha():   # \| \{ \} \% \# \_
            return [self.run('‖' if name == '|' else name, 'p')]
        raise NotImplementedError(f"\\{name} not supported by equation_omml — use equation_png")

    def script(self):
        """Read any _ / ^ following a base; returns (sub, sup) OMML or None."""
        sub = sup = None
        while self.peek() in ('_', '^'):
            c = self.peek(); self.i += 1
            if c == '_':
                sub = self.arg()
            else:
                sup = self.arg()
        return sub, sup

    def parse(self, stop_rel=False):
        """Parse to the end — or, for a big operator's operand (`stop_rel`), up to the first
        top-level relation (=, ≤, →, …), which LaTeX leaves implicit and OMML needs explicit."""
        out = []
        while self.i < len(self.s):
            save = self.i
            items = [''] if self.peek() in '_^' else self.atom()   # a script with no base
            if not items:
                continue
            *head, base = items
            if stop_rel and not head and isinstance(base, str) and base.startswith('<m:r>') and \
                    any(f'>{_om_esc(r)}</m:t>' in base for r in _OM_REL):
                self.i = save
                break
            out.extend(head)
            sub, sup = self.script()
            if isinstance(base, tuple):                    # big operator: limits, then its operand
                operand = _OmmlParser(self.s[self.i:], self.rpr, raw=True)
                body = operand.parse(stop_rel=True)
                self.i += operand.i
                out.append(self._nary(base[1], sub, sup, body))
            else:
                out.append(self._wrap(base, sub, sup))
        return ''.join(out)

    @staticmethod
    def _wrap(base, sub, sup):
        if sub is None and sup is None:
            return base
        if sub is not None and sup is not None:
            return f'<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>'
        if sup is not None:
            return f'<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>'
        return f'<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>'

    @staticmethod
    def _nary(ch, sub, sup, body):
        pr = f'<m:chr m:val="{ch}"/>'
        if sub is None:
            pr += '<m:subHide m:val="1"/>'
        if sup is None:
            pr += '<m:supHide m:val="1"/>'
        return (f'<m:nary><m:naryPr>{pr}</m:naryPr><m:sub>{sub or ""}</m:sub><m:sup>{sup or ""}</m:sup>'
                f'<m:e>{body}</m:e></m:nary>')


def latex_to_omml(latex, *, size=28, color=DEEP, font="Cambria Math"):
    """LaTeX subset → one `<m:oMath>` string (OMML), runs styled for DrawingML (size in pt, colour).
    Raises NotImplementedError on what it cannot lay out (matrices, unknown commands)."""
    rpr = (f'<a:rPr lang="en-US" sz="{int(round(size * 100))}" b="0" i="0"><a:solidFill><a:srgbClr '
           f'val="{_hex(_as_rgb(color))}"/></a:solidFill><a:latin typeface="{font}"/>'
           f'<a:cs typeface="{font}"/></a:rPr>')
    if any(k in latex for k in ('\\begin', '\\matrix', '\\substack', '\\over ', '&')):
        raise NotImplementedError("matrices/arrays are not supported by equation_omml or equation_png")
    return f'<m:oMath>{_OmmlParser(latex, rpr).parse()}</m:oMath>'


_SERIF_HINTS = ("times", "georgia", "garamond", "palatino", "cambria", "baskerville", "bodoni", "didot", "caslon",
                "minion", "book antiqua", "constantia", "hoefler", "charter", "iowan", "merriweather", "playfair",
                "lora", "crimson", "songti", "stsong", "simsun", "mincho", "宋", "明朝")


def _math_register(face=None):
    """'cm' (serif math) when the deck's body face is a serif, else 'stixsans' — so a formula's fallback
    picture matches the type around it. Measured 2026-11-27: Computer Modern formulas beside Trebuchet step
    text on one slide read as two different hands ('公式字体还存在不统一')."""
    f = str(face or FONT or "").lower()
    serif = any(h in f for h in _SERIF_HINTS) or ("serif" in f and "sans" not in f)
    return "cm" if serif else "stixsans"


def equation_omml(slide, x, y, latex, *, size=28, color=DEEP, h=None, mathfont=None,
                  png_path=None, font="Cambria Math"):
    """EDITABLE 2-D math — fractions, roots, big operators with limits, \\left…\\right — as a real
    PowerPoint equation (OMML) that the user can click and edit, with an `equation_png` picture as
    its fallback. Use it wherever you would have used `equation_png` for a 2-D formula; 1-D math
    stays `equation_native`.

    Where it renders: PowerPoint draws the live equation in `font` (Cambria Math, ships with
    Office); LibreOffice — so the render loop, every pixel gate and the PDF — shows the fallback
    PNG, identical to what `equation_png` gives. The two faces differ slightly (Computer Modern vs
    Cambria Math at the same point size); the box is sized from the PNG.

    One face per slide: when a slide carries a formula, set EVERY formula on it this way (steps, substitutions,
    results) rather than mixing typed "F = G = mg" text with equation objects. `mathfont=None` picks serif or
    sans math to match the deck's body face (`_math_register`); pass 'cm' / 'stixsans' to override.

    `latex` is one formula string (a list = one line each, stacked). `size` is the point size of
    both renderings; `h` (inches) instead scales the formula to that height. `color` any colour
    form. `png_path` keeps the fallback PNG at that path (default: a temp file). Returns the group
    shape (it is what the geometry gates see; its alt text is the LaTeX source).
    Raises NotImplementedError for matrices/unknown commands — use `equation_png` for those."""
    import os
    import tempfile
    lines = [latex] if isinstance(latex, str) else list(latex)
    mathfont = mathfont or _math_register()
    omml = [latex_to_omml(ln, size=size, color=color, font=font) for ln in lines]   # raises first
    if png_path is None:
        fd, png_path = tempfile.mkstemp(suffix=".png", prefix="eq_omml_"); os.close(fd)
    dpi = 300
    # OMML lays a fraction out display-style; mathtext's \\frac is text-style (about half the
    # height), so the fallback uses \\dfrac or the two renderings disagree on the box they fill
    shown = [re.sub(r"\\frac(?![a-zA-Z])", r"\\dfrac", ln) for ln in lines]
    equation_png(shown, png_path, color=_hex(_as_rgb(color)), fontsize=size, dpi=dpi,
                 mathfont=mathfont)
    from PIL import Image
    im = Image.open(png_path)            # equation_png keeps its 8in-wide canvas: crop to the ink
    box = im.getchannel("A").getbbox()
    if box is None:
        raise ValueError(f"equation_omml: the fallback render of {lines!r} came out empty")
    pad = int(0.04 * dpi)
    im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width),
             min(box[3] + pad, im.height))).save(png_path)
    w_px, h_px = Image.open(png_path).size
    w_in, h_in = w_px / dpi, h_px / dpi
    if h:
        k = h / h_in
        w_in, h_in = w_in * k, h
        omml = [latex_to_omml(ln, size=size * k, color=color, font=font) for ln in lines]
    pic = slide.shapes.add_picture(png_path, Inches(x), Inches(y), Inches(w_in), Inches(h_in))
    rid = pic._element.blipFill.blip.rEmbed
    pic._element.getparent().remove(pic._element)
    X, Y, W, H = (int(Inches(v)) for v in (x, y, w_in, h_in))
    eff_pt = size * (h / (h_px / dpi) if h else 1.0)          # the type size the formula is actually set at
    nid = slide.shapes._next_shape_id
    alt = _om_esc(" ; ".join(lines)).replace('"', "&quot;")
    paras = ''.join(f'<a:p><a:pPr algn="l"/><a14:m><m:oMathPara><m:oMathParaPr><m:jc m:val="left"/>'
                    f'</m:oMathParaPr>{o}</m:oMathPara></a14:m></a:p>' for o in omml)
    xfrm = f'<a:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="{H}"/></a:xfrm>'
    body = '<a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/>'
    xml = (
        f'<p:grpSp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        f'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        f'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        f'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        f'xmlns:a14="http://schemas.microsoft.com/office/drawing/2010/main" xmlns:m="{_OM_NS}">'
        f'<p:nvGrpSpPr><p:cNvPr id="{nid}" name="Equation {nid} · {eff_pt:.0f}pt" descr="{alt}"/><p:cNvGrpSpPr/><p:nvPr/>'
        f'</p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="{H}"/>'
        f'<a:chOff x="{X}" y="{Y}"/><a:chExt cx="{W}" cy="{H}"/></a:xfrm></p:grpSpPr>'
        f'<mc:AlternateContent><mc:Choice Requires="a14">'
        f'<p:sp><p:nvSpPr><p:cNvPr id="{nid + 1}" name="Equation text {nid}" descr="{alt}"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{xfrm}<a:prstGeom prst="rect"><a:avLst/>'
        f'</a:prstGeom><a:noFill/></p:spPr><p:txBody>{body}{paras}</p:txBody></p:sp></mc:Choice>'
        f'<mc:Fallback><p:sp><p:nvSpPr><p:cNvPr id="{nid + 2}" name="Equation image {nid}" '
        f'descr="{alt}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{xfrm}<a:prstGeom '
        f'prst="rect"><a:avLst/></a:prstGeom><a:blipFill><a:blip r:embed="{rid}"/><a:stretch>'
        f'<a:fillRect/></a:stretch></a:blipFill></p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p>'
        f'<a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp></mc:Fallback></mc:AlternateContent>'
        f'</p:grpSp>')
    el = parse_xml(xml)                  # python-pptx's parser: the group gets its shape class
    slide.shapes._spTree.append(el)
    return next(s for s in slide.shapes if s._element is el)


# ================================================================ template reuse
_TEMPLATE_CT = b"presentationml.template.main+xml"
_DECK_CT = b"presentationml.presentation.main+xml"


def open_presentation(path):
    """`Presentation(path)`, but a real .potx opens instead of raising.

    Institutions distribute their template as a .potx — that is what a university or a company
    hands you — and python-pptx refuses it outright: `ValueError: file '...' is not a PowerPoint
    file, content type is '...presentationml.template.main+xml'`. The difference is ONE string in
    [Content_Types].xml; the parts, masters, layouts and theme are identical. Every entry point
    into a supplied template (`inspect_template.py`, `extract_deck.py`, `open_template`,
    `render_deck.py`) died on the same raw library traceback, and the string "potx" appeared
    nowhere in the skill — no FAQ row, no shim, no mention — so the first command of the template
    branch failed with an error that reads like a corrupt file rather than an unsupported wrapper.

    Rewrites the content type into a temp copy and opens that; the caller's file is never touched.
    """
    try:
        return Presentation(path)
    except ValueError as exc:
        if "template.main" not in str(exc):
            raise
    import os as _os
    import tempfile as _tf
    import zipfile as _zf
    tmp = _tf.NamedTemporaryFile(suffix=".pptx", delete=False)
    tmp.close()
    with _zf.ZipFile(path) as zin, _zf.ZipFile(tmp.name, "w", _zf.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                data = data.replace(_TEMPLATE_CT, _DECK_CT)
            zout.writestr(item, data)
    try:
        return Presentation(tmp.name)
    finally:
        try:
            _os.unlink(tmp.name)
        except OSError:
            pass


def open_template(path):
    """Open the user's deck and delete its slides while KEEPING masters/layouts.
    A template's branding (header band, logos, footer) lives on the layouts, so new
    slides added afterwards inherit all of it automatically. Dropping the slide
    relationships also prunes the old slides' heavy media (e.g. GIFs) on save.

    Accepts a .potx as well as a .pptx — see :func:`open_presentation`."""
    set_theme(None)   # a template starts a new deck: the last deck's visual language must not follow it
    prs = open_presentation(path)
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        prs.part.drop_rel(sldId.get(qn('r:id')))
        sldIdLst.remove(sldId)
    save = prs.save

    def _save(file):
        _deck_lang(prs)
        _deck_rtl(prs)
        return save(file)
    prs.save = _save      # the slides' language tag and direction; the template keeps its own theme
    return prs


def drop_placeholders(slide, keep_idx):
    """Remove inherited placeholders whose idx is not in keep_idx (set)."""
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx not in keep_idx:
            ph._element.getparent().remove(ph._element)


def content_slide(prs, layout_idx, title_txt, size=23, footer="", date="",
                  title_color=WHITE, body_idx=1):
    """Add a content slide on the template's 'Title and Content with Logo' layout.
    Sets a WHITE title on the band, removes the empty body placeholder, fills the
    footer/date placeholders. Returns the slide for you to draw on.

    NOTE: layout_idx and placeholder types are template-specific — confirm them by
    inspecting the template once (inspect_template.py) and save them to the template's
    profile.md in the active template registry — resolve its root with scripts/registry.py
    (~/.claude/ or ~/.codex/slide-templates/<name>/, else host-neutral
    ~/.slide-maker/slide-templates/<name>/); do not hardcode a two-host list here."""
    s = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    tf = s.shapes.title.text_frame; tf.text = title_txt
    for r in tf.paragraphs[0].runs:
        set_font(r, size, title_color, bold=True)
    # remove the empty body content placeholder so it doesn't show a prompt
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx == body_idx:
            ph._element.getparent().remove(ph._element)
    # fill footer (type 15) and date (type 16) placeholders if present
    for ph in list(s.placeholders):
        t = ph.placeholder_format.type
        if t == 15 and footer:
            ph.text = footer
            for r in ph.text_frame.paragraphs[0].runs: set_font(r, 9, MUTE)
        elif t == 16 and date:
            ph.text = date
            for r in ph.text_frame.paragraphs[0].runs: set_font(r, 9, MUTE)
    return s


# ===================================== no-template branch (build chrome yourself)
def blank_deck(w_in=10.0, h_in=5.625):
    """A fresh 16:9 deck when the user has NO template to match. Use add_slide() +
    title_bar()/footer() to give it simple, consistent branding you define from
    their brand colors (set the palette constants above) or a clean default."""
    set_theme(None)   # a new deck starts with no visual language; vl.use() sets one (an earlier deck's must not leak)
    prs = Presentation()
    prs.slide_width = Inches(w_in); prs.slide_height = Inches(h_in)
    save = prs.save

    def _save(file):
        _deck_theme(prs)
        _deck_lang(prs)
        _deck_rtl(prs)
        return save(file)
    prs.save = _save      # a build script's plain `prs.save(OUT)` writes the deck's own theme and language first
    return prs


# Words that mark a Latin-script language — only ones the other three rarely use as words.
_LANG_WORDS = {
    "en-US": "the and of is with that this are from will our we you".split(),
    "fr-FR": "le les des est une du dans avec sur nous vous aux au pas ce cette et".split(),
    "es-ES": "el los las y una del con por al es como su sus muy".split(),
    "pt-BR": "os um uma da dos das com em não na ao à é e".split(),
}
_LANG_WORDS["de-DE"] = "der die das und ist nicht mit für auf eine wir sie zu den dem auch".split()
_SCRIPT_LANG = (("ru-RU", "\u0400", "\u04ff"), ("ar-SA", "\u0600", "\u06ff"), ("he-IL", "\u0590", "\u05ff"),
                ("hi-IN", "\u0900", "\u097f"), ("th-TH", "\u0e00", "\u0e7f"), ("el-GR", "\u0370", "\u03ff"))
_VI = set("ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ")
_TRAD = set("這們個來為與國說時會對發現從經過還開關")
_SIMP = set("这们个来为与国说时会对发现从经过还开关")


def _detect_lang(text):
    """The language tag a deck's text reads as, or None when it is not clearly one of those we know."""
    kana = sum(1 for c in text if "\u3040" <= c <= "\u30ff")
    hangul = sum(1 for c in text if "\uac00" <= c <= "\ud7af")
    han = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    words = re.findall(r"[^\W\d_\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]+", text.lower())
    if (kana + hangul + han) / 2 >= len(words):         # East-Asian text is the deck, not a quoted name
        if hangul >= 10 and hangul >= kana:
            return "ko-KR"
        if kana >= 5:
            return "ja-JP"
        if han >= 20:
            return "zh-TW" if sum(c in _TRAD for c in text) > sum(c in _SIMP for c in text) else "zh-CN"
        return None
    latin = sum(1 for c in text if c.isalpha() and (c < "\u0250" or "\u1e00" <= c <= "\u1eff"))
    by = {tag: sum(1 for c in text if a <= c <= b) for tag, a, b in _SCRIPT_LANG}
    tag = max(by, key=by.get)
    if by[tag] >= 10 and by[tag] >= latin:
        low = text.lower()
        if tag == "ru-RU" and any(c in low for c in "іїєґ"):
            return "uk-UA"
        if tag == "ar-SA" and any(c in text for c in "ٹڈڑںےھ"):
            return "ur-PK"
        if tag == "ar-SA" and any(c in text for c in "پچژگ"):
            return "fa-IR"
        return tag
    if sum(1 for c in text.lower() if c in _VI) >= 5:
        return "vi-VN"
    votes = sorted(((sum(w in set(v) for w in words), k) for k, v in _LANG_WORDS.items()), reverse=True)
    (n1, best), (n2, _) = votes[0], votes[1]
    return best if n1 >= 5 and n1 >= 2 * n2 else None


def _deck_lang(prs):
    """Tag the deck with its language at save, so PowerPoint proofs it in that language.

    MEASURED (2026-12-04): every run inherited `en-US` from python-pptx's stock master, layouts and
    presentation defaults, on French, Spanish, Japanese and Korean decks alike — so PowerPoint
    spell-checked a French deck as English. The tag is `LANG`, else what the slides' text reads as.
    An English deck (or one whose language is not recognised) is left byte-identical. Every run and
    paragraph end on the slides that names no language gets this one (an explicit tag, e.g. a code
    line's, stays); the master, layouts, presentation defaults and charts trade their `en-US` for it.
    A French deck also gets the non-breaking space French puts before ; : ! ? » and after «, so the
    mark never starts a line."""
    texts = [t.text or "" for sl in prs.slides for t in sl.shapes._spTree.iter(qn("a:t"))]
    lang = LANG or _detect_lang(" ".join(texts))
    if not lang or lang == "en-US":
        return None
    for part in prs.part.package.iter_parts():
        el = getattr(part, "_element", None)
        if el is None:
            continue
        slide = str(part.partname).startswith("/ppt/slides/slide")
        if slide:
            for r in el.iter(qn("a:r"), qn("a:fld")):
                rPr = r.find(qn("a:rPr"))
                if rPr is None:
                    rPr = r.makeelement(qn("a:rPr"), {})
                    r.insert(0, rPr)
                if not rPr.get("lang"):
                    rPr.set("lang", lang)
                if lang.startswith("fr"):
                    lat = rPr.find(qn("a:latin"))
                    t = r.find(qn("a:t"))
                    if t is not None and t.text and not _pangu_exempt_run(lat.get("typeface") if lat is not None
                                                                          else None):
                        t.text = re.sub(r" ([;:!?\u00bb])", "\u00a0\\1", t.text).replace("\u00ab ", "\u00ab\u00a0")
            for e in el.iter(qn("a:endParaRPr")):
                if not e.get("lang"):
                    e.set("lang", lang)
        elif re.match(r"/ppt/(presentation\.xml|slideMasters/|slideLayouts/|charts/)", str(part.partname)):
            for e in el.iter():
                if e.get("lang") == "en-US":
                    e.set("lang", lang)
    return lang


_STOCK_SLD = (9144000, 6858000)       # python-pptx's built-in master: 4:3, 10 x 7.5 in
_DECK_THEME_NAME = "slide-maker deck"


def _deck_theme(prs):
    """Write the look the slides already have into the parts PowerPoint uses for anything NEW.

    MEASURED (2026-12-01): a from-scratch deck shipped on python-pptx's stock Office theme — Calibri,
    Office-blue accent1, a 4:3 master whose body placeholder ends 6.7 in down a 5.625 in page — while
    every slide carried hard RGB and per-run faces. So in PowerPoint "New Slide" came out Calibri on
    Office blue with the body running off the page, an inserted chart or shape took the Office
    palette, and Design > Variants recoloured nothing. The user hand-edits the deck after delivery;
    that is where it showed.

    This reads the built slides and writes: the theme colours (dk1/lt1 = ink/ground, dk2/lt2,
    accent1-6 = the deck's saturated colours by use), the heading and body faces (East Asian too),
    the master's title/body sizes and title alignment, and — once, on the stock master — the master
    and layout geometry stretched from 4:3 to this canvas. The slides themselves are not touched, and
    a slide that inherits the master background keeps its colour: the theme's ground is then the
    colour those slides show now, so the render does not change.
    """
    from collections import Counter
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from lxml import etree
    master = prs.slide_masters[0]
    tpart = master.part.part_related_by(RT.THEME)
    theme = parse_xml(tpart.blob)
    cs = theme.find(".//" + qn("a:clrScheme"))
    mroot = master._element

    def _slot_hex(name):
        el = cs.find(qn("a:" + name))
        c = el[0] if el is not None and len(el) else None
        if c is None:
            return None
        return (c.get("val") if c.tag == qn("a:srgbClr") else c.get("lastClr"))

    def _master_bg():                                   # the colour an inheriting slide shows now
        bg = mroot.find(qn("p:cSld") + "/" + qn("p:bg"))
        if bg is None:
            return "FFFFFF"
        c = bg.find(".//" + qn("a:srgbClr"))
        if c is not None:
            return c.get("val")
        sc = bg.find(".//" + qn("a:schemeClr"))
        if sc is None:
            return "FFFFFF"
        cm = mroot.find(qn("p:clrMap"))
        slot = cm.get(sc.get("val"), sc.get("val")) if cm is not None else sc.get("val")
        return _slot_hex(slot) or "FFFFFF"

    W, H = int(prs.slide_width), int(prs.slide_height)
    first = theme.get("name") != _DECK_THEME_NAME
    if first:                                           # stock 4:3 master/layouts -> this canvas, once
        sx, sy = W / _STOCK_SLD[0], H / _STOCK_SLD[1]
        for part_el in [mroot] + [l._element for l in master.slide_layouts]:
            for xf in part_el.iter(qn("a:xfrm")):
                for tag, kx, ky in (("a:off", "x", "y"), ("a:ext", "cx", "cy")):
                    e = xf.find(qn(tag))
                    if e is not None:
                        e.set(kx, str(int(round(int(e.get(kx)) * sx))))
                        e.set(ky, str(int(round(int(e.get(ky)) * sy))))
            if part_el is not mroot:                    # layouts inherit the master's (measured) sizes
                for e in part_el.iter(qn("a:defRPr")):
                    e.attrib.pop("sz", None)
    inherited = _master_bg()

    faces, eas, inks, sizes = Counter(), Counter(), Counter(), Counter()
    css = {}                                            # complex script -> Counter of faces
    head_faces, head_eas, head_algn, head_sz, head_bold = Counter(), Counter(), Counter(), [], 0
    grounds, colour_w, n_inherit = Counter(), Counter(), 0
    area_all = float(W) * H
    for slide in prs.slides:
        root = slide._element
        bg = root.find(qn("p:cSld") + "/" + qn("p:bg"))
        if bg is None:
            # an opaque full-canvas rectangle at the bottom of the stack hides the master background
            sp0 = next((k for k in root.find(qn("p:cSld") + "/" + qn("p:spTree"))
                        if k.tag in (qn("p:sp"), qn("p:pic"), qn("p:grpSp"), qn("p:graphicFrame"),
                                     qn("p:cxnSp"))), None)
            off = sp0.find(qn("p:spPr") + "/" + qn("a:xfrm") + "/" + qn("a:off")) if sp0 is not None else None
            ext = sp0.find(qn("p:spPr") + "/" + qn("a:xfrm") + "/" + qn("a:ext")) if sp0 is not None else None
            f = sp0.find(qn("p:spPr") + "/" + qn("a:solidFill") + "/" + qn("a:srgbClr")) if sp0 is not None else None
            geom = sp0.find(qn("p:spPr") + "/" + qn("a:prstGeom")) if sp0 is not None else None
            if (f is not None and len(f) == 0 and off is not None and ext is not None
                    and geom is not None and geom.get("prst") == "rect"
                    and int(off.get("x")) <= 0 and int(off.get("y")) <= 0
                    and int(off.get("x")) + int(ext.get("cx")) >= W and int(off.get("y")) + int(ext.get("cy")) >= H):
                grounds[f.get("val")] += 1
            else:
                n_inherit += 1
        else:
            c = bg.find(".//" + qn("a:srgbClr"))
            blip = bg.find(".//" + qn("a:blip"))
            if c is not None:
                grounds[c.get("val")] += 1
            elif blip is not None:                      # a texture/photo ground: its mean colour
                try:
                    import io
                    from PIL import Image
                    im = Image.open(io.BytesIO(slide.part.related_part(blip.get(qn("r:embed"))).blob))
                    px = im.convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0))
                    grounds["%02X%02X%02X" % px] += 1
                except Exception:               # noqa: BLE001 — an unreadable image leaves the ground unvoted
                    pass
        best = None
        for r in root.iter(qn("a:r")):
            if any(sp.find(qn("p:nvSpPr") + "/" + qn("p:cNvPr")).get("name") == A11Y_TITLE_TAG
                   for sp in r.iterancestors(qn("p:sp"))):
                continue
            t = "".join(x.text or "" for x in r.iter(qn("a:t"))).strip()
            rpr = r.find(qn("a:rPr"))
            if not t or rpr is None:
                continue
            n, lat, ea = len(t), rpr.find(qn("a:latin")), rpr.find(qn("a:ea"))
            fill = rpr.find(qn("a:solidFill") + "/" + qn("a:srgbClr"))
            if lat is not None and not lat.get("typeface", "+").startswith("+"):
                faces[lat.get("typeface")] += n
            cjk = _has_cjk(t)
            if cjk and ea is not None and not ea.get("typeface", "+").startswith("+"):
                eas[ea.get("typeface")] += n
            csf, scr = rpr.find(qn("a:cs")), cs_script_of(t)
            if scr and csf is not None and not csf.get("typeface", "+").startswith("+"):
                css.setdefault(scr, Counter())[csf.get("typeface")] += n
            if fill is not None:
                inks[fill.get("val")] += n
                colour_w[fill.get("val")] += n
            if rpr.get("sz"):
                sz = int(rpr.get("sz"))
                sizes[sz] += n
                if best is None or sz > best[0]:
                    ppr = r.getparent().find(qn("a:pPr"))
                    best = (sz, lat, ea if cjk else None, (ppr.get("algn") if ppr is not None else None) or "l",
                            rpr.get("b") in ("1", "true"))
        if best is not None:
            head_sz.append(best[0]); head_algn[best[3]] += 1; head_bold += best[4]
            if best[1] is not None and not best[1].get("typeface", "+").startswith("+"):
                head_faces[best[1].get("typeface")] += 1
            if best[2] is not None and not best[2].get("typeface", "+").startswith("+"):
                head_eas[best[2].get("typeface")] += 1
        for sp in root.iter(qn("p:sp")):
            f = sp.find(qn("p:spPr") + "/" + qn("a:solidFill") + "/" + qn("a:srgbClr"))
            ext = sp.find(qn("p:spPr") + "/" + qn("a:xfrm") + "/" + qn("a:ext"))
            if f is None or ext is None:
                continue
            a = int(ext.get("cx")) * int(ext.get("cy"))
            if a < 0.95 * area_all:                     # a full-canvas backdrop is a ground, not an accent
                colour_w[f.get("val")] += a / 914400.0 ** 2 * 40     # ~40 characters' weight per in²

    if not sizes and not grounds:                       # nothing built yet: geometry only
        theme.set("name", _DECK_THEME_NAME)
        tpart._blob = _serialize_part(theme)
        return

    def top(cnt):
        return sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if cnt else None

    def rgb(h):
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    def mix(a, b, t):
        return "%02X%02X%02X" % tuple(int(round(x + (y - x) * t)) for x, y in zip(rgb(a), rgb(b)))

    ground = inherited if n_inherit else (top(grounds) or inherited)
    ink = next((h for h, _ in sorted(inks.items(), key=lambda kv: (-kv[1], kv[0]))
                if contrast_ratio(h, ground) >= 4.5), None)
    dark = contrast_ratio(ground, "000000") < contrast_ratio(ground, "FFFFFF")
    ink = ink or ("F2F2F2" if dark else "111111")

    import colorsys
    accents, neutrals = [], []
    for h, _w in sorted(colour_w.items(), key=lambda kv: (-kv[1], kv[0])):
        if h in (ground, ink):
            continue
        _hh, s, v = colorsys.rgb_to_hsv(*[x / 255.0 for x in rgb(h)])
        pool = accents if (s >= 0.25 and v >= 0.25) else neutrals
        if all(max(abs(x - y) for x, y in zip(rgb(h), rgb(k))) > 24 for k in accents + neutrals):
            pool.append(h)
    accents = (accents + neutrals + [mix(ink, ground, t) for t in (0.35, 0.55, 0.75, 0.2, 0.45, 0.65)])[:6]

    bg1, tx1 = ground, ink
    bg2, tx2 = mix(ground, ink, 0.08), mix(ink, ground, 0.3)
    slots = ({"dk1": bg1, "lt1": tx1, "dk2": bg2, "lt2": tx2} if dark
             else {"dk1": tx1, "lt1": bg1, "dk2": tx2, "lt2": bg2})
    slots.update({"accent%d" % (i + 1): a for i, a in enumerate(accents)})
    cs.set("name", _DECK_THEME_NAME)
    for name, hx in slots.items():
        el = cs.find(qn("a:" + name))
        for ch in list(el):
            el.remove(ch)
        etree.SubElement(el, qn("a:srgbClr")).set("val", hx)

    fs = theme.find(".//" + qn("a:fontScheme"))
    fs.set("name", _DECK_THEME_NAME)
    body_face, body_ea = top(faces), top(eas)
    for tag, face, ea in (("a:majorFont", top(head_faces) or body_face, top(head_eas) or body_ea),
                          ("a:minorFont", body_face, body_ea)):
        fe = fs.find(qn(tag))
        if face:
            fe.find(qn("a:latin")).set("typeface", face)
        if ea:
            fe.find(qn("a:ea")).set("typeface", ea)
            for sf in fe.findall(qn("a:font")):
                if sf.get("script") in ("Hans", "Hant", "Jpan", "Hang"):
                    sf.set("typeface", ea)
        if css:
            fe.find(qn("a:cs")).set("typeface", top(max(css.values(), key=lambda c: sum(c.values()))))
            for sf in fe.findall(qn("a:font")):
                scr = {"Arab": "arab", "Hebr": "hebr", "Deva": "deva", "Thai": "thai"}.get(sf.get("script"))
                if scr in css:
                    sf.set("typeface", top(css[scr]))
    theme.set("name", _DECK_THEME_NAME)
    tpart._blob = _serialize_part(theme)

    cm = mroot.find(qn("p:clrMap"))
    for k, v in ((("bg1", "dk1"), ("tx1", "lt1"), ("bg2", "dk2"), ("tx2", "lt2")) if dark
                 else (("bg1", "lt1"), ("tx1", "dk1"), ("bg2", "lt2"), ("tx2", "dk2"))):
        cm.set(k, v)
    bg = mroot.find(qn("p:cSld") + "/" + qn("p:bg"))
    if bg is None or bg.find(qn("p:bgPr")) is None:     # a background painted on the master stays
        if bg is not None:
            bg.getparent().remove(bg)
        mroot.find(qn("p:cSld")).insert(0, parse_xml(
            '<p:bg %s><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>' % nsdecls("p", "a")))

    tx = mroot.find(qn("p:txStyles"))
    body_sz = top(sizes)
    title_sz = sorted(head_sz)[len(head_sz) // 2] if head_sz else None
    if title_sz and body_sz:            # a display numeral is no title: keep it 1.25-3x the body
        title_sz = int(round(min(max(title_sz, body_sz * 1.25), body_sz * 3) / 100.0)) * 100
    t1 = tx.find(qn("p:titleStyle") + "/" + qn("a:lvl1pPr"))
    t1.set("algn", top(head_algn) or "l")
    if title_sz:
        t1.find(qn("a:defRPr")).set("sz", str(title_sz))
    t1.find(qn("a:defRPr")).set("b", "1" if head_bold * 2 > len(head_sz) else "0")
    if body_sz:
        for i in range(1, 10):
            lv = tx.find(qn("p:bodyStyle") + "/" + qn("a:lvl%dpPr" % i))
            if lv is not None and lv.find(qn("a:defRPr")) is not None:
                f = 1.0 if i == 1 else (0.9 if i == 2 else 0.8)
                lv.find(qn("a:defRPr")).set("sz", str(int(round(body_sz * f / 100.0)) * 100))


def slide_background(slide, color):
    """Paint the slide's REAL background (`<p:bg>`) instead of laying a full-canvas rectangle.

    Every deck this skill builds opens its pages with `box(s, 0, 0, W, H, fill=…)`. That works,
    and the lint has always excluded it from ink coverage (shapes covering ≥95% of the canvas are
    tagged `bg`), so the density numbers were never wrong. What it costs is in the file the USER
    edits: a full-canvas rectangle is a selectable object, so click-dragging anywhere on an empty
    part of the slide grabs the backdrop and moves it, and Select-All picks it up with everything
    else. `<p:bg>` is not in the shape tree at all — it cannot be selected, moved or deleted by
    accident, which is what a background is supposed to be.

    🔴 It is placed as the FIRST child of `<p:cSld>` because CT_CommonSlideData orders `bg?`
    before `spTree` — appending would produce a schema-invalid part, the one defect class where
    PowerPoint refuses to open the file (`OOXML_SHAPE` is the net under that).

    🔴 And `lint_deck._backing_fill` was taught to read it in the same change. That resolver
    looked for the topmost solid SHAPE under a run and documented "Slide bg unknown -> None", so
    moving the backdrop out of the shape tree would have made the colour behind ordinary text
    unknowable — silently switching off every contrast check on the deck (62 call sites resolve a
    backing fill). A background that no longer participates in contrast checking is a worse deck
    than a selectable rectangle.

    Returns the slide, so it composes: `slide_background(add_slide(prs), PAPER)`.
    """
    from pptx.oxml.ns import nsdecls as _nsdecls
    hexv = _hex(_as_rgb(color)).upper()           # RGBColor or 'RRGGBB'/'#RRGGBB', one convention
    cSld = slide._element.find(qn("p:cSld"))
    for old in cSld.findall(qn("p:bg")):          # idempotent: repaint rather than stack
        cSld.remove(old)
    cSld.insert(0, parse_xml(
        '<p:bg %s><p:bgPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill>'
        '<a:effectLst/></p:bgPr></p:bg>' % (_nsdecls("p", "a"), hexv)))
    return slide


def set_ground(color):
    """Set the deck's GROUND — the colour every later ``add_slide()`` paints itself.

    The third structural token, beside ``set_palette`` (colour) and ``set_geometry`` (form).
    ``presets.apply()`` could not carry a register's background because it runs ONCE, before any
    slide exists, and ``slide_background()`` needs a slide. So every preset returned a ``bg`` that
    nothing applied: 8 of the 18 registers are dark, and a caller who did exactly what
    ``apply()``'s docstring said got the register's LIGHT ink on a white canvas. Measured on
    ``dark_tech``: #E8EDF5 body text at 1.18:1, caught only by the render-time lint — one
    build -> render -> diagnose round trip for a fact known before the first slide was added.

    ``None`` (the default) paints nothing, so a deck that never calls this is unchanged, and a
    deck that wants a per-slide ground still calls ``slide_background()`` directly — this only
    supplies the default.
    """
    global GROUND
    GROUND = None if color is None else _as_rgb(color)
    return GROUND


def add_slide(prs):
    """Add a truly blank slide (layout 6) to draw on from scratch.

    Paints the deck's ``GROUND`` (see ``set_ground`` / ``presets.apply``) when one is set, so a
    dark register is dark from the first slide rather than from wherever the author remembered.
    """
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if GROUND is not None:
        slide_background(s, GROUND)
    return s


def _slide_size(slide):
    """Return the slide's real width/height in inches."""
    prs = slide.part.package.presentation_part.presentation
    return prs.slide_width / 914400, prs.slide_height / 914400


def title_bar(slide, title, kicker="", accent=BLUE, title_c=DEEP, w_in=None):
    """Lightweight slide chrome for the no-template branch: optional kicker, title,
    and a short accent rule. Pair with footer(). Returns the content-top y (just below the
    accent rule) so a caller can flow the body beneath a title that wrapped to 2 lines.

    By default this reads the actual deck width from ``slide`` so it works on
    widescreen templates, custom ``blank_deck(w_in, h_in)`` sizes, and posters.
    Pass ``w_in`` only when deliberately overriding that geometry. The kicker and the accent
    rule share the ONE ``accent`` hue (default BLUE, the primary accent) — pass ``accent=MAGENTA``
    for a deliberate callout. A long (assertion-style) title is auto-fit to a ≤2-line budget and
    the rule is MEASURED to sit below the LAST line, so it never strikes a wrapped title through."""
    if w_in is None:
        w_in, _ = _slide_size(slide)
    tw = w_in - 1.1
    if kicker:
        kb = text(slide, 0.55, 0.30, tw, 0.3, [[(kicker.upper(), 11, accent, True, False)]],
                  space_after=0)
        _tag_chrome(kb)
        ty = 0.54
    else:
        ty = 0.40
    disp = DISPLAY or FONT
    # auto-fit into a ≤2-line budget (floor 18pt) so a sentence-length title can't run the body off
    # the fixed content band, then measure the real line count to place the rule below the last line.
    tsz = fit_text_size([(title, True)], tw, 26 / 72.0 * _LINT_LINE_H * 2 + 0.02, 26,
                        font=disp, min_size=18)
    nlines = measure_lines([(title, True)], tsz, tw, font=disp)
    lh = _title_line_h(title, tsz, _LINT_LINE_H)
    tb = text(slide, 0.55, ty, tw, max(0.7, nlines * lh),
              [[(title, tsz, title_c, True, False, disp)]], space_after=0)  # title gets the DISPLAY face
    if EADISPLAY:                                    # ...and a distinct CJK display face if set
        for p in tb.text_frame.paragraphs:
            for r in p.runs:
                _apply_ea(r, EADISPLAY)
    _tag_chrome(tb)
    rule_y = max(ty + 0.62, ty + nlines * lh + 0.06)   # floor keeps the one-line render byte-identical
    _tag_chrome(box(slide, 0.57, rule_y, 1.1, 0.045, fill=accent))
    return rule_y + 0.20


def footer(slide, tag="", page=None, w_in=None, h_in=None):
    """Footer tag (left) + optional page number (right) for the no-template branch.

    Defaults to the actual deck size, so custom-sized decks don't end up with a
    page number stranded at the old 10x5.625 coordinate."""
    if w_in is None or h_in is None:
        sw, sh = _slide_size(slide)
        w_in = sw if w_in is None else w_in
        h_in = sh if h_in is None else h_in
    if tag:
        text(slide, 0.55, h_in - 0.35, 6.0, 0.3, [[(tag, 8, MUTE, False, False)]], space_after=0)
    if page is not None:
        text(slide, w_in - 1.0, h_in - 0.35, 0.6, 0.3,
             [[(str(page), 9, MUTE, True, False)]], align=PP_ALIGN.RIGHT, space_after=0)


HEADLINES = ("header", "hero", "lower_third", "rail", "none")


def headline(slide, kind, title, *, kicker="", accent=BLUE, ink=None, image=None, alt=None,
             size=None, rail_w=0.30, vertical=None, scrim="000000"):
    """WHERE the page's headline sits — the chassis — drawn, and the body rect left for the content.

        header       the kicker + title + rule of `title_bar()`; body = `content_band()`
        hero         the headline IS the visual: a statement-sized title (54-96pt, ≤2 lines) set
                     across the top of the page; body = the band under it
        lower_third  cinematic: `image=` drawn full-bleed (cover) with a graduated scrim, the title
                     anchored bottom-left in white; body = the stage above the title
        rail         the title runs down a left rail (`rail_w` of the width; `vertical=True` sets a
                     CJK title in vertical columns); body = the area right of the rail
        none         no visible title — the number or the picture speaks; the title goes to
                     `a11y_title()` for the outline and screen readers; body = the whole safe area

    Returns the body rect `(x, y, w, h)` — pass it to `skeleton(slide, kind, band=...)`.

    Why: every `skeleton()` divides the band UNDER the title bar, so a deck built only from them
    varies below the title and nowhere else. Measured on the gallery decks: ~11-13 of every 14
    interior pages put the same kicker + title in the same top-left spot — the PowerPoint
    default, however good the content under it. A designer moves the headline itself: makes it
    the picture, drops it into the photograph, turns it down the side, or leaves it out. Plan
    which pages do (`plan_rhythm.py` proposes a `headlines:` line) and keep `header` as the
    deck's home base; the gate measures the planned pages on the built file.
    """
    if kind not in HEADLINES:
        raise ValueError("headline(): unknown kind {!r} — one of: {}".format(kind, ", ".join(HEADLINES)))
    title = " ".join(str(title or "").split())
    if not title:
        raise ValueError("headline(): the title is empty")
    W, H = _slide_size(slide)
    ink_c = ink if ink is not None else DEEP
    disp = DISPLAY or FONT
    # measure a CJK title in the face it renders in (and lint measures it in): the Latin display
    # face under-counts its lines, and the body under a wrapped title collides with it
    mf = (EADISPLAY or EAFONT or disp) if _has_cjk(title) else disp
    bottom = H - FOOTER_BAND - 0.15

    def _ea(tb):
        if EADISPLAY:
            for p in tb.text_frame.paragraphs:
                for r in p.runs:
                    _apply_ea(r, EADISPLAY)

    if kind == "header":
        title_bar(slide, title, kicker, accent=accent, title_c=ink_c)
        return content_band(slide)

    if kind == "none":
        a11y_title(slide, title)
        top = 0.45
        return (GUTTER, top, W - 2 * GUTTER, bottom - top)

    if kind == "hero":
        tw = W - 2 * 0.55
        ty = 0.40
        if kicker:
            _tag_chrome(text(slide, 0.55, 0.30, tw, 0.3, [[(kicker.upper(), 11, accent, True, False)]],
                             space_after=0))
            ty = 0.62
        box_h = max(1.2, (H - ty) * 0.42)
        sz = size or fit_text_size([(title, True)], tw - TEXT_INSET_LR, box_h, 96, font=mf, min_size=54)
        nl = measure_lines([(title, True)], sz, tw - TEXT_INSET_LR, font=mf)
        th = nl * _title_line_h(title, sz, _LINT_LINE_H)
        tb = text(slide, 0.55, ty, tw, th, [[(title, sz, ink_c, True, False, disp)]], space_after=0)
        _ea(tb)
        _tag_chrome(tb)
        return content_band(slide, top=round(ty + th + 0.25, 4))   # the group gap under the title's MEASURED end

    if kind == "lower_third":
        if image is not None:
            picture(slide, image, 0, 0, W, H, fit="cover", alt=alt or title)
            scrim_overlay(slide, 0, H * 0.45, W, H * 0.55, color=scrim,
                          stops=((0.0, 0.0), (1.0, 0.72)), angle=90.0)
        tw = W * 0.62
        sz = size or fit_text_size([(title, True)], tw - TEXT_INSET_LR, 1.6, 54, font=mf, min_size=30)
        nl = measure_lines([(title, True)], sz, tw - TEXT_INSET_LR, font=mf)
        th = nl * _title_line_h(title, sz, _LINT_LINE_H)
        ty = bottom - th - 0.10
        c = WHITE if image is not None else ink_c
        if kicker:
            text(slide, 0.62, ty - 0.36, tw, 0.3, [[(kicker.upper(), 11, c if image is not None else accent,
                                                     True, False)]], space_after=0)
        tb = text(slide, 0.62, ty, tw, th, [[(title, sz, c, True, False, disp)]], space_after=0)
        _ea(tb)
        top = 0.45
        return (GUTTER, top, W - 2 * GUTTER, max(0.5, ty - (0.45 if kicker else 0.2) - top))

    # rail
    if not 0.15 <= rail_w <= 0.45:
        raise ValueError("headline('rail'): rail_w must be 0.15-0.45 of the width, not {}".format(rail_w))
    rw = W * rail_w
    rx, ry, rh = 0.55, 0.45, bottom - 0.45
    vert = _has_cjk(title) if vertical is None else bool(vertical)
    if kicker and not vert:
        text(slide, rx, ry, rw - 0.8, 0.3, [[(kicker.upper(), 11, accent, True, False)]], space_after=0)
        ry += 0.36
        rh -= 0.36
    if vert:
        vertical_title(slide, rx, ry, rw - 0.8, rh, title, color=ink_c, size=size)
    else:
        sz = size or fit_text_size([(title, True)], rw - 0.8 - TEXT_INSET_LR, rh * 0.7, 54, font=mf, min_size=28)
        tb = text(slide, rx, ry, rw - 0.8, rh * 0.7, [[(title, sz, ink_c, True, False, disp)]], space_after=0)
        _ea(tb)
    box(slide, rw - 0.1, 0.45, 0.02, bottom - 0.45, fill=accent)
    bx = rw + 0.25
    return (bx, 0.45, W - bx - GUTTER, bottom - 0.45)


def vertical_title(slide, x, y, w, h, title, *, color=None, size=None, font=None):
    """A CJK title set in VERTICAL columns (top to bottom, columns right to left) — `bodyPr vert="eaVert"`.

    The East-Asian display gesture a horizontal deck rarely makes: a spine of large characters down
    a rail or the edge of a photograph. Latin text has no vertical form — pass a CJK title (Latin
    words inside it turn on their side, as in print). `size` defaults to the largest that fits the
    column height. Renders in PowerPoint, Keynote and LibreOffice alike, and `lint_deck` measures
    it as vertical text."""
    t = " ".join(str(title or "").split())
    if not _has_cjk(t):
        raise ValueError("vertical_title(): {!r} has no CJK — vertical setting is for CJK titles; use a "
                         "rail headline set horizontally instead".format(t[:40]))
    n = max(1, len(t))
    sz = size or max(28.0, min(96.0, h * 72.0 / (n * 1.08), w * 72.0 * 0.9))
    face = font or EADISPLAY or EAFONT or DISPLAY or FONT
    tb = text(slide, x, y, w, h, [[(t, sz, color if color is not None else DEEP, True, False, face)]],
              space_after=0, line_spacing=1.0)
    tb.text_frame._txBody.bodyPr.set("vert", "eaVert")
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            _apply_ea(r, face)
    return tb


def display_type(slide, x, y, text_str, *, size, color=None, font=None, bleed=None, align=None):
    """Type AS IMAGE: one line of oversized display type (120-400pt), allowed to run off the canvas.

    A word or a number set so large it becomes the page's shape — cropped by the trim, behind or
    beside the content. Different from `big_numeral` (a figure with its label) and `ghost_numeral`
    (a faint watermark): this is foreground ink at full strength, the poster move.

    The box is sized to the MEASURED line, so lint sees the real extent. If that extent leaves the
    canvas, `bleed="<why>"` is required and is recorded with `bleed_intent` — an undeclared overrun
    is still the OFF_CANVAS accident it always was. Keep what must be read (the claim, the number's
    meaning) fully on the page; only the display word may be cropped. Returns the shape."""
    t = str(text_str or "").strip()
    if not t or "\n" in t:
        raise ValueError("display_type(): one non-empty line of text, please")
    if size < 72:
        raise ValueError("display_type(): {}pt is body type — display type starts at 72pt; use text()".format(size))
    W, H = _slide_size(slide)
    face = font or DISPLAY or FONT
    mface = (EADISPLAY or EAFONT or face) if _has_cjk(t) else face
    tw = _natural_width_in([(t, True)], size, mface) + 0.3
    th = size / 72.0 * 1.15
    tb = text(slide, x, y, tw, th, [[(t, size, color if color is not None else DEEP, True, False, face)]],
              space_after=0, line_spacing=0.9, wrap=False, align=align if align is not None else PP_ALIGN.LEFT)
    if _has_cjk(t):
        for p in tb.text_frame.paragraphs:
            for r in p.runs:
                _apply_ea(r, EADISPLAY or EAFONT or face)
    off = x < -0.01 or y < -0.01 or x + tw > W + 0.01 or y + th > H + 0.01
    if off:
        if not bleed or not str(bleed).strip():
            raise ValueError("display_type(): {!r} at {:.0f}pt runs off the canvas ({:.2f}..{:.2f} x "
                             "{:.2f}..{:.2f} in on a {:.2f}x{:.2f} page) — pass bleed=\"<why the crop is the "
                             "design>\", or move/shrink it".format(t[:30], size, x, x + tw, y, y + th, W, H))
        bleed_intent(tb, bleed)
    return tb


def wordmark(text, out_path, *, font=None, color=None, size=180, rule=False, monogram=False, pad=0.12):
    """Render a clean typographic WORDMARK — the entity's name set in the deck's DISPLAY face —
    to a TRANSPARENT PNG, and return `out_path`. This is the SANCTIONED stand-in when a real
    logo can't be found (see references/image-generation.md): type done *well*, NOT an
    illustration or an AI-imagined mark. Build it in the asset step, then place it exactly like
    a real logo — `logo(slide, out_path, ...)` treats it as chrome and holds its aspect ratio.

    `font` picks the face (defaults to the deck's DISPLAY, then FONT); `color` is the ink
    (RGBColor or 'RRGGBB'/'#RRGGBB' hex, default DEEP). `size` is the cap size in px — the PNG is
    cropped tight to the glyphs, so this only sets rasterisation crispness; `logo()`'s `h`
    controls the on-slide height. `rule=True` adds a thin baseline rule under the name (a
    restrained divider, not a box). `monogram=True` prefixes a simple square block holding the
    first letter (pass `monogram="disc"` for a circle) — a minimal lockup, still just type.
    `pad` is transparent margin as a fraction of `size`. Keep it restrained: a wordmark, not a
    logo redraw."""
    from PIL import Image, ImageDraw, ImageFont
    ink = _as_rgb(color) if color is not None else DEEP
    ink_rgba = tuple(int(v) for v in ink) + (255,)
    # CJK-aware: a Chinese/Japanese/Korean entity name must take an EA-capable face, or PIL
    # resolves a Latin face with no CJK cmap and the deck's logo stand-in ships as tofu chrome.
    # 🔴 `_font_file` falls back to a stand-in rather than returning None, so "is fp None?" never
    # fired and an unresolvable EA face went straight to a Latin stand-in — tofu. Ask whether the
    # NAMED face resolves, which is the question the fallback was written to ask.
    if _has_cjk(str(text)):
        chosen = font or EADISPLAY or EAFONT
        fp = _font_file(chosen) if chosen and not _font_substituted(chosen) else None
        if fp is None:                           # no usable EA face chosen — pick a CJK-capable one
            for cand in ("Hiragino Sans GB", "PingFang SC", "Microsoft YaHei",
                         "Noto Sans CJK SC", "SimHei"):
                if not _font_substituted(cand):
                    chosen, fp = cand, _font_file(cand)
                    break
        if fp is None:
            chosen = DISPLAY or FONT
            fp = _font_file(chosen) or _font_file(FONT)
    else:
        chosen = font or DISPLAY or FONT
        fp = _font_file(chosen) or _font_file(FONT)
    try:
        face = _font_face(chosen) if chosen else None
        if not face or face[0] != fp:                # fp came from a fallback — choose inside it
            face = (fp, _face_index(fp, False, chosen))
        f = ImageFont.truetype(face[0], int(size), index=face[1], layout_engine=ImageFont.Layout.BASIC)
    except Exception:
        f = ImageFont.load_default()
    s = str(text)

    pad_px = max(1, int(round(size * pad)))
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tb = probe.textbbox((0, 0), s, font=f)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]

    mono_side = int(round(th * 1.30)) if monogram else 0
    mono_gap = int(round(size * 0.16)) if monogram else 0
    rule_gap = max(2, int(round(size * 0.12))) if rule else 0
    rule_h = max(1, int(round(size * 0.035))) if rule else 0

    band_h = max(th, mono_side)
    W = pad_px * 2 + mono_side + mono_gap + tw
    H = pad_px * 2 + band_h + rule_gap + rule_h
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    x = pad_px
    top = pad_px
    if monogram:
        my = top + (band_h - mono_side) // 2
        rect = [x, my, x + mono_side, my + mono_side]
        if str(monogram).lower() == "disc":
            dr.ellipse(rect, fill=ink_rgba)
        else:
            try:
                dr.rounded_rectangle(rect, radius=max(2, int(round(mono_side * 0.16))), fill=ink_rgba)
            except (AttributeError, TypeError):
                dr.rectangle(rect, fill=ink_rgba)
        ch = (s.strip()[:1] or "•").upper()
        cf = ImageFont.truetype(fp, max(1, int(mono_side * 0.60)), layout_engine=ImageFont.Layout.BASIC) if fp else f
        cb = dr.textbbox((0, 0), ch, font=cf)
        dr.text((x + (mono_side - (cb[2] - cb[0])) / 2 - cb[0],
                 my + (mono_side - (cb[3] - cb[1])) / 2 - cb[1]), ch, font=cf, fill=(255, 255, 255, 255))
        x += mono_side + mono_gap

    ty = top + (band_h - th) // 2
    dr.text((x - tb[0], ty - tb[1]), s, font=f, fill=ink_rgba)
    if rule:
        ry = top + band_h + rule_gap
        dr.rectangle([x, ry, x + tw, ry + rule_h], fill=ink_rgba)

    out_path = str(out_path)
    img.save(out_path)
    return out_path


def logo(slide, path, *, corner="tr", h=0.42, margin=0.3, w_in=None, h_in=None, alt=None):
    """Place a brand / institution / product logo as PERSISTENT chrome — the SAME mark in the
    SAME spot on every slide. For a deck that is *about* a company, institution, or product,
    the entity's real logo belongs on every content slide (top-right by convention) so the
    audience always knows whose deck this is and the brand stays present; in the no-template /
    generated branch there are no layouts to carry it, so call this once per slide (after the
    background, before content) — and on the hero/cover too. It's chrome, not content: keep `h`
    small (~0.35-0.5 in) so it never competes with the title, and keep `corner`/`margin`
    identical across slides so it doesn't jump. The logo holds its aspect ratio (a wide wordmark
    and a square mark both sit right). `corner` is "tr" (default), "tl", "br", or "bl".

    Use the REAL logo (see references/image-generation.md's real-asset hierarchy). Fallback
    order when it's missing: a real logo image -> a designed **wordmark** (call `wordmark()` to
    set the entity name in the deck's DISPLAY face as a transparent PNG, then pass that PNG here
    — the sanctioned stand-in) -> if even the wordmark doesn't fit, ask the user for the asset —
    never ship "logo here" placeholder text (a meta-annotation blocker). NEVER an
    AI-imagined or recolored look-alike. On a busy/dark background, give the logo a small scrim
    or light plate behind it so it stays legible. Returns the picture shape."""
    from PIL import Image
    sw, sh = _slide_size(slide)
    w_in = sw if w_in is None else w_in
    h_in = sh if h_in is None else h_in
    with Image.open(path) as im:
        iw, ih = im.size
    w = h * (iw / ih) if ih else h
    top = "t" in corner.lower()
    left = "l" in corner.lower()
    x = margin if left else (w_in - margin - w)
    y = margin if top else (h_in - margin - h)
    return picture(slide, path, x, y, w, h, fit="contain", alt=("" if alt is None else alt))


# ===================================================================== notes
def org_tree(slide, x, y, w, h, root, *, accent=None, node_h=0.42, gap_y=0.42,
             label_size=11, font=None, line_c=None):
    """A tidy HIERARCHY tree (org chart / taxonomy / decision ownership) — parent drop,
    horizontal bus, even child drops.

    root — ("label", [child, ...]) nested tuples; a leaf is ("label", []) or just "label".
    Layout is the classic two-pass tidy-tree: post-order assigns each leaf the next slot and
    each parent the CENTROID of its children (the part that stops being hand-placeable at
    depth 3); then the slot grid scales to fit w. Raises when depth/width can't fit legibly.
    """
    def norm(n):
        if isinstance(n, str):
            return (n, [])
        return (str(n[0]), [norm(c) for c in (n[1] if len(n) > 1 else [])])
    root = norm(root)

    slots = {"next": 0}
    pos = {}                                             # id(node) -> (slot_x, depth)
    def layout(node, depth):
        label, kids = node
        if not kids:
            sx = slots["next"]; slots["next"] += 1
        else:
            xs = [layout(k, depth + 1) for k in kids]
            sx = sum(xs) / len(xs)
        pos[id(node)] = (sx, depth)
        return sx
    layout(root, 0)
    n_slots = max(slots["next"], 1)
    depth_max = max(d for _, d in pos.values())
    node_w = min(1.9, (w - 0.2 * (n_slots - 1)) / n_slots)
    if node_w < 0.85:
        raise ValueError(f"org_tree(): {n_slots} leaves need node width {node_w:.2f}in (<0.85) — "
                         f"split the tree or go wider")
    if (depth_max + 1) * (node_h + gap_y) - gap_y > h + 0.01:
        raise ValueError(f"org_tree(): depth {depth_max + 1} needs "
                         f"{(depth_max + 1) * (node_h + gap_y) - gap_y:.1f}in (> {h:.1f}) — "
                         f"shrink node_h/gap_y or split")
    acc = accent if accent is not None else BLUE
    lc = _as_rgb(line_c) if line_c is not None else _as_rgb(MUTE)
    pitch = (w - node_w) / max(n_slots - 1, 1)
    def draw(node):
        label, kids = node
        sx, depth = pos[id(node)]
        nx = x + sx * pitch
        ny = y + depth * (node_h + gap_y)
        nfill = acc if depth == 0 else _th("card", WHITE)
        surf = _skin_card(slide, nx, ny, node_w, node_h, fill=nfill, emphasis=(depth == 0),
                          legacy=lambda: box(slide, nx, ny, node_w, node_h, fill=nfill,
                                             line=(None if depth == 0 else acc), line_w=1.1, round=True, r=0.08))
        # the label reads on what the card skin leaves under it (an outlined or hairline root leaves the ground)
        if depth == 0 and _skin("card") == "filled":
            lab_c = _as_rgb(_legible_ink(_as_rgbc(acc)))
        elif depth == 0:
            lab_c = _as_rgb(_legible_ink(surf) if surf == _as_rgbc(acc) else _on_surface(_th("ink", DEEP), surf))
        else:
            lab_c = _as_rgb(_on_surface(DEEP, surf))
        text(slide, nx, ny, node_w, node_h,
             [[(label, _fl(label_size if depth == 0 else label_size - 1), lab_c, depth == 0, False, font or FONT)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        if kids:
            busy = ny + node_h + gap_y / 2
            cx_ = nx + node_w / 2
            _skin_rule(slide, (cx_, ny + node_h), (cx_, ny + node_h + gap_y / 2), color=lc, width=1.15,
                       legacy=lambda: box(slide, nx + node_w / 2 - 0.008, ny + node_h, 0.016, gap_y / 2, fill=lc))
            kxs = [x + pos[id(k)][0] * pitch + node_w / 2 for k in kids]
            _skin_rule(slide, (min(kxs), busy), (max(kxs), busy), color=lc, width=1.15,
                       legacy=lambda: box(slide, min(kxs) - 0.008, busy - 0.008, max(kxs) - min(kxs) + 0.016, 0.016,
                                          fill=lc))
            for k, kx in zip(kids, kxs):
                _skin_rule(slide, (kx, busy), (kx, busy + gap_y / 2), color=lc, width=1.15,
                           legacy=lambda kx=kx: box(slide, kx - 0.008, busy, 0.016, gap_y / 2, fill=lc))
                draw(k)
    draw(root)
    return y + (depth_max + 1) * (node_h + gap_y) - gap_y


def annotated_figure(slide, x, y, w, h, img, callouts, *, rail="right", rail_w=2.5,
                     accent=None, label_size=10.5, font=None, inset=None, alt=None):
    """A real figure with NUMBERED markers + a numbered caption rail — the guided walkthrough.

    callouts — [(fx, fy, "caption"), ...] with fx/fy FRACTIONAL (0-1) positions on the image.
    The skill's own philosophy leans hardest on real figures ("use the source's own figures,
    WHOLE"), yet marker placement + caption routing was re-derived by hand per deck and failed
    invisibly until render. One call: place the figure, drop numbered discs at the named spots,
    and list the same numbers in a caption rail beside it (rail="right"|"bottom").

    inset — optional (fx, fy, frac) magnified detail: crops the SAME image around that point
    (via Picture.crop_*, no image processing) into a corner panel with a hairline link.
    Returns the figure's placed rect (px, py, pw, ph).
    """
    if not callouts:
        raise ValueError("annotated_figure(): no callouts — use picture() for a plain figure")
    if len(callouts) > 8:
        raise ValueError("annotated_figure(): %d callouts — past ~8 the figure reads as a diagram "
                         "of markers; split the walkthrough" % len(callouts))
    acc = _as_rgb(accent) if accent is not None else _as_rgb(MAGENTA)
    if rail == "right":
        fw, fh = w - rail_w - 0.25, h
        rx0, ry0, rw0 = x + fw + 0.25, y, rail_w
    else:
        rail_h = min(0.42 * h, 0.30 + 0.34 * len(callouts))
        fw, fh = w, h - rail_h - 0.15
    