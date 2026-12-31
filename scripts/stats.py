#!/usr/bin/env python3
"""Report catalog stats, run integrity checks, and render categories/*.md, index.html and the
generated blocks in README.md.

Exit 1 if an integrity check fails.
"""
import json, os, re, sys, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return json.load(f)

vendored, external, tail = load("catalog.json"), load("external.json"), load("index-all.json")
best = vendored + external

LABEL = {
    "ui-quality": "UI quality & frontend craft", "design-system": "Design system adherence & tokens",
    "decks-presentations": "Decks & presentations", "video-motion": "Video & motion", "illustration": "Illustration",
    "icons": "Icons", "typography": "Typography", "color": "Color", "branding-logo": "Branding & logos",
    "image-generation": "Image generation", "photo-editing": "Photo & image editing",
    "data-visualization": "Data visualization & dashboards", "diagrams": "Diagrams & whiteboards",
    "3d": "3D & WebGL", "creative-coding": "Creative coding & generative art", "game-art": "Game art & sprites",
    "accessibility": "Accessibility", "design-tools": "Design tools (Figma, Canva, Penpot…)",
    "ux-research": "UX research", "ux-writing": "UX writing & content design",
    "ux-audit-critique": "UX audit, critique & review", "handoff-spec": "Handoff & design-to-code",
    "prototyping": "Prototyping & wireframes", "mobile-design": "Mobile design", "email-design": "Email design",
    "document-design": "Documents, PDFs & print", "social-graphics": "Social graphics & ad creatives",
    "web-design": "Web & landing pages", "design-ops": "Design ops & leadership", "product-design": "Product & UX design",
    "other-design": "Other design",
}

def main():
    errs = [r for r in best + tail if not r.get("primary_category") or not r.get("source_url")]
    from finalize import PERMISSIVE, fm_ok, fm_license_of, nested_license_problem, vendored_dirs
    unconfirmed = [r for r in best if not r.get("quality") or not r.get("primary_category")]
    bad_url = [r for r in best + tail if not re.fullmatch(r"https?://[^\s${}]+", r.get("source_url") or "")]
    lic_bad = []  # vendored rows whose folder doesn't prove a permissive, attributed copy of this exact source
    for r in best:
        if not r.get("vendored"):
            continue
        d = os.path.join(ROOT, r["vendored_path"])
        src = open(os.path.join(d, "SOURCE.md")).read() if os.path.exists(os.path.join(d, "SOURCE.md")) else ""
        fml = fm_license_of(os.path.join(d, "SKILL.md"))
        if (r.get("license") not in PERMISSIVE or not os.path.exists(os.path.join(d, "LICENSE.upstream"))
                or f"- **Upstream:** {r['source_url']}\n" not in src or (fml and not fm_ok(fml)) or nested_license_problem(d)):
            lic_bad.append(r["vendored_path"])
    orphans = vendored_dirs() - {r["vendored_path"] for r in best if r.get("vendored")}
    ids = collections.Counter(r["id"] for r in best + tail)
    dup_ids = [k for k, v in ids.items() if v > 1]
    missing = [r for r in best if r.get("vendored") and not os.path.exists(os.path.join(ROOT, r["vendored_path"], "SKILL.md"))]
    by_cat = collections.Counter(r["primary_category"] for r in best)
    by_repo = collections.Counter((r.get("repo") or r.get("site") or "web") for r in best)
    vend = sum(1 for r in best if r.get("vendored"))
    reasons = collections.Counter(r.get("reason") for r in best if not r.get("vendored"))
    plat = collections.Counter(r.get("platform") for r in best)
    print(f"BEST TIER (LLM-confirmed design skills): {len(best)}")
    print(f"  vendored into vendor/: {vend}   link-only: {len(best) - vend}  reasons: {dict(reasons)}")
    print(f"  by platform: {dict(plat)}")
    print(f"  distinct sources: {len(by_repo)}; largest single-source share: {by_repo.most_common(1)[0]}")
    print("  by category:")
    for c, n in by_cat.most_common():
        print(f"    {c:22s} {n}")
    tp = collections.Counter(r.get("platform") for r in tail)
    print(f"LONG TAIL (link-only, keyword-classified; {sum(1 for r in tail if r.get('verified'))} LLM-verified): {len(tail)}  by platform: {dict(tp)}")
    print(f"ALL CATALOGUED: {len(best) + len(tail)}")
    print(f"INTEGRITY: missing category/source_url: {len(errs)}; best rows not LLM-confirmed: {len(unconfirmed)}; "
          f"duplicate ids: {len(dup_ids)}; vendored rows missing SKILL.md: {len(missing)}; non-http(s) URLs: {len(bad_url)}; "
          f"vendored folders failing licence/attribution checks: {len(lic_bad)} {lic_bad[:5]}; folders with no catalog row: {len(orphans)}")
    render_categories(by_cat)
    render_readme(by_cat)
    render_html()
    if errs or unconfirmed or dup_ids or missing or bad_url or lic_bad or orphans:
        sys.exit(1)

def md(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").replace("<", "&lt;")[:200]

def signal(r):
    bits = []
    if r.get("installs"): bits.append(f"{r['installs']:,} installs")
    if r.get("stars"): bits.append(f"{r['stars']:,}★")
    return ", ".join(bits)

def by_signal(rows):
    return sorted(rows, key=lambda r: -(r.get("score") or 0))

def render_categories(by_cat):
    d = os.path.join(ROOT, "categories")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".md") and f[:-3] not in by_cat: os.remove(os.path.join(d, f))
    for c in by_cat:
        v = by_signal(r for r in vendored if r["primary_category"] == c)
        x = by_signal(r for r in external if r["primary_category"] == c)
        out = [f"# {LABEL.get(c, c)}", "", f"{len(v)} vendored skills · {len(x)} link-only entries. Ranked by score (see [README](../README.md)).", ""]
        if v:
            out += ["## Vendored (in this repo)", "", "| Skill | Description | Source | Signal | License |", "|---|---|---|---|---|"]
            out += [f"| [{md(r['name'])}](<../{r['vendored_path']}/SKILL.md>) | {md(r.get('description'))} | [{md(r['repo'])}](<{r['source_url']}>) "
                    f"| {signal(r)} | {r['license']} |" for r in v] + [""]
        if x:
            out += ["## Link-only", "", "| Skill | Description | Source | Signal | Why not vendored |", "|---|---|---|---|---|"]
            out += [f"| [{md(r['name'])}](<{r['source_url']}>) | {md(r.get('description'))} | {md(r.get('repo') or r.get('site') or r.get('platform'))} "
                    f"| {signal(r)} | {r.get('reason') or ''} |" for r in x] + [""]
        with open(os.path.join(d, f"{c}.md"), "w", encoding="utf-8") as f: f.write("\n".join(out))

def render_readme(by_cat):
    """Refresh the blocks between <!-- name:start --> and <!-- name:end --> in README.md; the prose is hand-written."""
    v = collections.Counter(r["primary_category"] for r in vendored)
    x = collections.Counter(r["primary_category"] for r in external)
    lic = collections.Counter(r["license"] for r in vendored)
    blocks = {
        "summary": [f"**{len(best):,} curated design agent skills**, sorted into {len(by_cat)} categories:", "",
                    f"- **{len(vendored):,} vendored skills** from {len({r['repo'] for r in vendored})} public GitHub repos, in `vendor/`. "
                    "Each is pinned to a commit and keeps its source repo's license.",
                    f"- **{len(external):,} link-only entries** that made the cut but aren't vendored, mostly because they have no license or one that isn't permissive.",
                    f"- **{len(tail):,} more discovered skills** in `index-all.json` (links only, matched by keyword, mostly unreviewed)."],
        "categories": ["| Category | Vendored | Link-only |", "|---|---|---|"]
                      + [f"| [{LABEL.get(c, c)}](categories/{c}.md) | {v[c]} | {x[c]} |" for c, _ in by_cat.most_common()]
                      + [f"| **Total** | **{len(vendored):,}** | **{len(external):,}** |"],
        "licenses": [", ".join(f"{k} ({n})" for k, n in lic.most_common()) + "."],
    }
    p = os.path.join(ROOT, "README.md")
    with open(p, encoding="utf-8") as f: text = f.read()
    for name, lines in blocks.items():
        text, n = re.subn(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", lambda m: m[1] + "\n".join(lines) + "\n" + m[2], text, flags=re.S)
        if n != 1: sys.exit(f"README.md: expected one {name} block, found {n}")
    with open(p, "w", encoding="utf-8") as f: f.write(text)

def render_html():
    data = [{"n": r["name"], "d": (r.get("description") or "")[:300 if r["tier"] == "best" else 110], "u": r["source_url"], "c": r["primary_category"],
             "s": r.get("repo") or r.get("site") or r.get("platform") or "", "i": r.get("installs") or 0, "st": r.get("stars") or 0,
             "v": r.get("vendored_path") or "", "t": r["tier"][0]} for r in best + tail]
    labels = json.dumps(LABEL)
    page = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Design Skills Collection</title><style>
:root{color-scheme:light dark;--bg:#fbfbfa;--fg:#1c1c1a;--mut:#6b6b66;--line:#e4e3df;--acc:#3b5bdb;--chip:#efeee9}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#ecebe6;--mut:#9d9c96;--line:#2c2c2a;--acc:#91a7ff;--chip:#232321}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--fg)}
header{padding:32px 24px 16px;max-width:1200px;margin:auto}h1{font-size:28px;margin:0 0 4px;letter-spacing:-.01em}
p.sub{color:var(--mut);margin:0}.bar{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:1}
.bar .in{max-width:1200px;margin:auto;padding:12px 24px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}
input,select{font:inherit;padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);min-height:40px}
input{flex:1;min-width:220px}input:focus-visible,select:focus-visible,a:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
main{max-width:1200px;margin:auto;padding:8px 24px 64px}.count{color:var(--mut);font-size:13px}
.row{padding:14px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:1fr auto;gap:4px 16px}
.row a.n{color:var(--fg);font-weight:600;text-decoration:none}.row a.n:hover{color:var(--acc);text-decoration:underline}
.d{grid-column:1/-1;color:var(--mut);font-size:14px}.meta{font-size:12px;color:var(--mut);text-align:right;white-space:nowrap}
.chip{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 8px;font-size:12px;margin-right:6px;color:var(--fg)}
.lt{opacity:.8}</style></head><body>
<header><h1>Design Skills Collection</h1><p class="sub" id="sub"></p></header>
<div class="bar"><div class="in"><label for="q" class="count">Search</label><input id="q" type="search" placeholder="Search name, description, source…">
<label for="cat" class="count">Category</label><select id="cat"><option value="">All categories</option></select>
<label for="tier" class="count">Tier</label><select id="tier"><option value="b">Best tier</option><option value="">Best + long tail</option></select>
<span class="count" id="count" aria-live="polite"></span></div></div><main id="list"></main>
<script>
const D=__DATA__, L=__LABELS__;
const cats=[...new Set(D.map(r=>r.c))].sort((a,b)=>(L[a]||a).localeCompare(L[b]||b));
const sel=document.getElementById('cat');cats.forEach(c=>{const o=document.createElement('option');o.value=c;o.textContent=L[c]||c;sel.append(o)});
document.getElementById('sub').textContent=`${D.filter(r=>r.t==='b').length} curated design skills + ${D.filter(r=>r.t==='l').length} long-tail entries, collected 2026-12-12.`;
const safe=u=>/^https?:\\/\\//i.test(u)?u:'#';
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function draw(){const q=document.getElementById('q').value.toLowerCase(),c=sel.value,t=document.getElementById('tier').value;
 const rs=D.filter(r=>(!t||r.t===t)&&(!c||r.c===c)&&(!q||(r.n+' '+r.d+' '+r.s).toLowerCase().includes(q)));
 document.getElementById('count').textContent=rs.length+' skills';
 document.getElementById('list').innerHTML=rs.slice(0,600).map(r=>`<div class="row ${r.t==='l'?'lt':''}"><div><a class="n" href="${esc(safe(r.u))}" target="_blank" rel="noopener">${esc(r.n)}</a> <span class="chip">${esc(L[r.c]||r.c)}</span>${r.v?`<a class="chip" href="${esc(r.v)}/SKILL.md">in repo</a>`:''}</div><div class="meta">${esc(r.s)}${r.i?' · '+r.i.toLocaleString()+' installs':''}${r.st?' · '+r.st.toLocaleString()+'★':''}</div><div class="d">${esc(r.d)}</div></div>`).join('')+(rs.length>600?'<p class="count">Showing first 600 — refine the search.</p>':'');}
['q','cat','tier'].forEach(id=>document.getElementById(id).addEventListener('input',draw));draw();
</script></body></html>"""
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # no "</script" or "<!--" can end the script early
    page = page.replace("__LABELS__", labels).replace("__DATA__", blob)
    open(os.path.join(ROOT, "index.html"), "w").write(page)

if __name__ == "__main__":
    main()
