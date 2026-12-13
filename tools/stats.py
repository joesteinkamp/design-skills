#!/usr/bin/env python3
"""Report catalog stats, run integrity checks, and render catalog/README.md + catalog/index.html.

Exit 1 if an integrity check fails.
"""
import json, os, re, sys, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, "catalog")
best = [json.loads(l) for l in open(os.path.join(CAT, "skills.jsonl"))]
tail = [json.loads(l) for l in open(os.path.join(CAT, "longtail.jsonl"))] if os.path.exists(os.path.join(CAT, "longtail.jsonl")) else []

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
    from finalize import PERMISSIVE, fm_ok, fm_license_of, nested_license_problem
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
    on_disk = {f"collected/{c}/{x}" for c in os.listdir(os.path.join(ROOT, "collected"))
               if os.path.isdir(os.path.join(ROOT, "collected", c)) for x in os.listdir(os.path.join(ROOT, "collected", c))}
    orphans = on_disk - {r["vendored_path"] for r in best if r.get("vendored")}
    ids = collections.Counter(r["id"] for r in best + tail)
    dup_ids = [k for k, v in ids.items() if v > 1]
    missing = [r for r in best if r.get("vendored") and not os.path.exists(os.path.join(ROOT, r["vendored_path"], "SKILL.md"))]
    by_cat = collections.Counter(r["primary_category"] for r in best)
    by_repo = collections.Counter((r.get("repo") or r.get("site") or "web") for r in best)
    vend = sum(1 for r in best if r.get("vendored"))
    reasons = collections.Counter(r.get("reason") for r in best if not r.get("vendored"))
    plat = collections.Counter(r.get("platform") for r in best)
    print(f"BEST TIER (LLM-confirmed design skills): {len(best)}")
    print(f"  vendored into collected/: {vend}   link-only: {len(best) - vend}  reasons: {dict(reasons)}")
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
    render_md(by_cat, vend)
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

def render_md(by_cat, vend):
    by = collections.defaultdict(list)
    for r in best: by[r["primary_category"]].append(r)
    tcat = collections.Counter(r["primary_category"] for r in tail)
    out = ["# Collected design skills", "",
           f"**{len(best)} curated design skills** (best tier) plus **{len(tail)} long-tail entries**, collected 2026-12-12 "
           "from GitHub code search, skill marketplaces (skills.sh, claude-plugins.dev, claudemarketplaces.com), curated awesome-lists, "
           "blogs, X and LinkedIn.", "",
           f"- **Best tier** — ranked by marketplace installs, repo stars, and how many independent sources list it; each confirmed as "
           f"design work and categorized by an LLM pass; at most 30 per source repo. {vend} permissively licensed GitHub skills "
           "(MIT, Apache-2.0, BSD, ISC, CC0, CC-BY…) are vendored into [`collected/<category>/`](../collected) with a `SOURCE.md` "
           "(upstream URL, pinned commit, license) and the repository's licence as `LICENSE.upstream`. Each vendored skill remains under "
           "its upstream licence. The rest are link-only: no licence, a copyleft or restrictive licence, a skill- or asset-level "
           "licence that narrows the repo's, or not on GitHub.",
           "- **Long tail** — [`longtail.jsonl`](longtail.jsonl): everything else that passed the design keyword filter. Link-only, not "
           "individually verified.", "",
           "Browse: open [`index.html`](index.html) (searchable). Data: [`skills.jsonl`](skills.jsonl). Rebuild: see [`../tools/README.md`](../tools/README.md).", "",
           "## Categories (best tier)", "", "| Category | Best tier | Long tail |", "|---|---|---|"]
    for c in sorted(by, key=lambda c: -len(by[c])):
        out.append(f"| [{LABEL.get(c, c)}](#{c}) | {len(by[c])} | {tcat.get(c, 0)} |")
    for c in sorted(by, key=lambda c: -len(by[c])):
        out += ["", f'<a id="{c}"></a>', f"## {LABEL.get(c, c)}", "", "| Skill | What it does | Source | Signal | In repo |", "|---|---|---|---|---|"]
        for r in by[c]:
            src = r.get("repo") or r.get("site") or r.get("platform")
            inrepo = f"[yes](../{r['vendored_path']})" if r.get("vendored") else (r.get("reason") or "link")
            out.append(f"| [{md(r['name'])}]({r['source_url']}) | {md(r.get('description'))} | {md(src)} | {signal(r)} | {inrepo} |")
    open(os.path.join(CAT, "README.md"), "w").write("\n".join(out) + "\n")

def render_html():
    data = [{"n": r["name"], "d": (r.get("description") or "")[:300 if r["tier"] == "best" else 110], "u": r["source_url"], "c": r["primary_category"],
             "s": r.get("repo") or r.get("site") or r.get("platform") or "", "i": r.get("installs") or 0, "st": r.get("stars") or 0,
             "v": r.get("vendored_path") or "", "t": r["tier"][0]} for r in best + tail]
    labels = json.dumps(LABEL)
    page = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Design skills catalog</title><style>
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
<header><h1>Design skills catalog</h1><p class="sub" id="sub"></p></header>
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
 document.getElementById('list').innerHTML=rs.slice(0,600).map(r=>`<div class="row ${r.t==='l'?'lt':''}"><div><a class="n" href="${esc(safe(r.u))}" target="_blank" rel="noopener">${esc(r.n)}</a> <span class="chip">${esc(L[r.c]||r.c)}</span>${r.v?'<span class="chip">in repo</span>':''}</div><div class="meta">${esc(r.s)}${r.i?' · '+r.i.toLocaleString()+' installs':''}${r.st?' · '+r.st.toLocaleString()+'★':''}</div><div class="d">${esc(r.d)}</div></div>`).join('')+(rs.length>600?'<p class="count">Showing first 600 — refine the search.</p>':'');}
['q','cat','tier'].forEach(id=>document.getElementById(id).addEventListener('input',draw));draw();
</script></body></html>"""
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # no "</script" or "<!--" can end the script early
    page = page.replace("__LABELS__", labels).replace("__DATA__", blob)
    open(os.path.join(CAT, "index.html"), "w").write(page)

if __name__ == "__main__":
    main()
