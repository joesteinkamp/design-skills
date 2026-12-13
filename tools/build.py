#!/usr/bin/env python3
"""Build the ranked candidate pool from harvested data.

Reads scratch/{repo_meta,candidates,fetched}.jsonl + scratch/skillmd/ and catalog/sources/web_*.jsonl.
Keyword prefilter -> dedupe (originals over aggregator re-hosts) -> join marketplace signals -> score.
Writes scratch/pool.jsonl (ranked). judge.py and finalize.py take it from there.
"""
import json, os, re, sys, glob, hashlib, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classify import classify

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scratch")
SRC = os.path.join(ROOT, "catalog", "sources")

def parse_frontmatter(text):
    fm = {}
    m = re.match(r"^﻿?---\s*\n(.*?)\n---\s*\n?", text, re.S)
    body = text
    if m:
        body = text[m.end():]
        cur = None
        for line in m.group(1).split("\n"):
            mm = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
            if mm:
                cur = mm.group(1).lower()
                v = mm.group(2).strip()
                if v in ("|", ">", "|-", ">-", ">+", "|+"):
                    v = ""
                fm[cur] = v.strip("'\"")
            elif cur and line.startswith((" ", "\t")):
                fm[cur] = (fm[cur] + " " + line.strip()).strip()
    return fm, body

def norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()

def nname(s):
    s = (s or "").lower()
    s = re.sub(r"^[\w.-]+/[\w.-]+@", "", s)  # owner/repo@skill
    s = re.sub(r"\s*\(.*?\)\s*", " ", s)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def load_jsonl(p):
    out = []
    if os.path.exists(p):
        for l in open(p):
            l = l.strip()
            if l:
                try: out.append(json.loads(l))
                except Exception: pass
    return out

def parse_installs(stats):
    if not stats: return 0
    m = re.search(r"([\d,.]+)\s*([kKmM]?)\s*installs", stats)
    if not m: return 0
    v = float(m.group(1).replace(",", "")) if m.group(1).replace(",", "").replace(".", "").isdigit() else 0
    return int(v * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1))

STUB = re.compile(r"\b(has moved|is now|moved to|deprecated|no longer maintained|renamed to|now lives)\b", re.I)

def main():
    meta = {m["repo"].lower(): m for m in load_jsonl(os.path.join(S, "repo_meta.jsonl"))}
    cands = {(c["repo"], c["path"]): c for c in load_jsonl(os.path.join(S, "candidates.jsonl"))}

    # web signals, indexed by (repo, skill-name)
    web_rows = []
    for p in sorted(glob.glob(os.path.join(SRC, "web_*.jsonl"))):
        web_rows += load_jsonl(p)
    sig = collections.defaultdict(lambda: {"installs": 0, "sites": set(), "found_via": set(), "desc": None})
    for w in web_rows:
        gr = (w.get("github_repo") or "").lower().strip("/")
        nm = nname(w.get("name"))
        url = w.get("url") or ""
        m = re.match(r"https?://skills\.sh/([^/]+)/([^/]+)/([^/?#]+)", url)
        if m:
            gr = gr or f"{m.group(1)}/{m.group(2)}".lower(); nm = nname(m.group(3))
        if w.get("github_path"):
            nm2 = nname(os.path.basename(w["github_path"].rstrip("/")))
            if nm2: nm = nm2
        if not gr or not nm:
            continue
        k = (gr, nm)
        s = sig[k]
        s["installs"] = max(s["installs"], parse_installs(w.get("stats")))
        s["sites"].add(w.get("site") or w.get("platform") or "web")
        if w.get("found_via"): s["found_via"].add(w["found_via"])
        if w.get("description") and not s["desc"]: s["desc"] = w["description"]

    rows = []
    for f in load_jsonl(os.path.join(S, "fetched.jsonl")):
        c = cands.get((f["repo"], f["path"])); m = meta.get(f["repo"].lower())
        if not c or not m: continue
        p = os.path.join(S, "skillmd", f["hash"] + ".md")
        if not os.path.exists(p): continue
        text = open(p, encoding="utf-8", errors="replace").read()
        fm, body = parse_frontmatter(text)
        name = fm.get("name") or (os.path.basename(c["dir"]) if c["dir"] else m["repo"].split("/")[1])
        desc = fm.get("description") or ""
        if not desc:
            for para in body.split("\n\n"):
                t = para.strip()
                if t and not t.startswith("#"):
                    desc = t[:400]; break
        if len(body.strip()) < 300 or STUB.search(desc[:200]):
            continue
        cat, tags = classify(name, desc, c["dir"], body)
        if not cat: continue
        dirname = os.path.basename(c["dir"]) if c["dir"] else m["repo"].split("/")[1]
        s = sig.get((m["repo"].lower(), nname(dirname))) or sig.get((m["repo"].lower(), nname(name)))
        rows.append({
            "name": re.sub(r"^[\w.-]+/[\w.-]+@", "", name)[:120], "description": desc[:1000],
            "source_url": f"https://github.com/{m['repo']}/tree/{m['branch']}/{c['dir']}".rstrip("/"),
            "repo": m["repo"], "path": c["dir"], "commit_sha": m["sha"], "stars": m["stars"],
            "license": m.get("license"), "fm_license": fm.get("license"), "fork": m.get("fork"),
            "repo_skills": m.get("n_skills", 0), "kw_category": cat, "kw_tags": tags,
            "platform": "github", "installs": s["installs"] if s else 0,
            "mentions": sorted(s["sites"]) if s else [], "found_via": sorted(s["found_via"])[:5] if s else ["github-code-search"],
            "body_len": len(body), "content_hash": hashlib.sha256(norm(body).encode()).hexdigest()[:16],
            "files": c.get("files", []), "license_files": m.get("license_files", []),
        })

    # dedupe: originals (small repos, non-forks) beat aggregator re-hosts
    rows.sort(key=lambda r: (r["repo_skills"] > 150, bool(r["fork"]), -r["installs"], -(r["stars"] or 0)))
    keys, uniq = {}, []
    for r in rows:
        ks = ["h:" + r["content_hash"], "n:" + nname(r["name"]) + "|" + norm(r["description"])[:160]]
        if len(r["description"]) > 60: ks.append("d:" + norm(r["description"]))
        keeper = next((keys[k] for k in ks if k in keys), None)
        if keeper:
            keeper["duplicates"].append(r["source_url"])
            keeper["installs"] = max(keeper["installs"], r["installs"])
            keeper["mentions"] = sorted(set(keeper["mentions"]) | set(r["mentions"]))
            continue
        r["duplicates"] = []
        for k in ks: keys[k] = r
        uniq.append(r)

    # web-only rows: skill not matched to a harvested GitHub row
    harvested = {(r["repo"].lower(), nname(os.path.basename(r["path"]) if r["path"] else r["name"])) for r in uniq} | \
                {(r["repo"].lower(), nname(r["name"])) for r in uniq}
    web, seen = [], set()
    for w in web_rows:
        url = (w.get("url") or "").strip(); name = (w.get("name") or "").strip()
        if not url or not name: continue
        gr = (w.get("github_repo") or "").lower().strip("/")
        mm = re.match(r"https?://skills\.sh/([^/]+)/([^/]+)/([^/?#]+)", url)
        nm = nname(mm.group(3)) if mm else nname(name)
        if mm: gr = gr or f"{mm.group(1)}/{mm.group(2)}".lower()
        if gr and (gr, nm) in harvested: continue
        key = (gr or w.get("site") or w.get("platform"), nm)
        if key in seen: continue
        seen.add(key)
        cat, tags = classify(name, w.get("description") or "", w.get("github_path") or "", "")
        s = sig.get((gr, nm)) if gr else None
        web.append({"name": name[:120], "description": (w.get("description") or (s or {}).get("desc") or "")[:1000],
                    "source_url": url, "repo": w.get("github_repo") or None, "path": w.get("github_path"),
                    "commit_sha": None, "stars": None, "license": None, "kw_category": cat or "other-design", "kw_tags": tags,
                    "platform": w.get("platform") or "web", "site": w.get("site"), "author": w.get("author"),
                    "stats": w.get("stats"), "installs": max(parse_installs(w.get("stats")), (s or {}).get("installs", 0)),
                    "mentions": sorted((s or {}).get("sites", set()) or {w.get("site") or w.get("platform") or "web"}),
                    "found_via": [w.get("found_via")] if w.get("found_via") else [], "body_len": 0,
                    "content_hash": None, "duplicates": [], "kw_ok": bool(cat)})

    def score(r):
        return (2.0 * math.log10(r["installs"] + 1) + 1.0 * math.log10((r["stars"] or 0) + 1)
                + 1.5 * len(r["mentions"]) + 0.5 * min(math.log10(r["body_len"] + 1), 4.5)
                + 0.3 * min(len(r["duplicates"]), 10) - (1.5 if r.get("repo_skills", 0) > 150 else 0))
    pool = uniq + web
    for r in pool:
        r["score"] = round(score(r), 3)
        r["id"] = f"{r['repo']}/{r['path']}" if r["platform"] == "github" else r["source_url"]
    pool.sort(key=lambda r: -r["score"])
    with open(os.path.join(S, "pool.jsonl"), "w") as f:
        for r in pool: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"github design-prefiltered: {len(rows)} -> unique {len(uniq)}; web-only: {len(web)}; pool {len(pool)}")

if __name__ == "__main__":
    main()
