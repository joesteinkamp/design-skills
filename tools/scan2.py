#!/usr/bin/env python3
"""Fast repo scanner: GraphQL batched metadata, then one REST tree call per repo (star order).

Inputs: scratch/repos.txt + scratch/extra_repos_*.txt
Outputs: scratch/repo_meta.jsonl, scratch/candidates.jsonl  (resumable)
"""
import json, os, re, sys, time, subprocess, urllib.request, urllib.error, glob
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scratch")
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
H = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "skill-catalog", "Accept": "application/vnd.github+json"}

DESIGNISH = re.compile(r"design|ui|ux|front|figma|slide|deck|present|ppt|video|remotion|anim|motion|illustr|icon|svg|logo|brand|"
                       r"typo|font|colou?r|palette|image|img|photo|graphic|chart|viz|diagram|mermaid|excali|3d|three|blender|"
                       r"art|creative|poster|thumb|landing|web|css|tailwind|shadcn|layout|wire|proto|mock|access|a11y|wcag|"
                       r"persona|usab|research|canva|sketch|penpot|story|comic|sprite|render|style|theme|taste|polish|"
                       r"impeccable|aesthetic|visual|copy|writ|email|pdf|doc|resume|social|banner|game|pixel|canvas|p5|"
                       r"manim|gsap|lottie|component|token|interface|screen|mobile|ios|android|app", re.I)

def http(url, data=None, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=H, method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=60) as r:
                rem = r.headers.get("x-ratelimit-remaining")
                if rem is not None and int(rem) < 50:
                    reset = int(r.headers.get("x-ratelimit-reset", time.time() + 60))
                    print(f"  budget low ({rem}); sleeping until reset", flush=True)
                    time.sleep(max(5, reset - time.time() + 5))
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (404, 409, 451, 422):
                return None
            if e.code in (403, 429):
                reset = e.headers.get("x-ratelimit-reset")
                wait = max(30, int(reset) - time.time() + 5) if reset and e.headers.get("x-ratelimit-remaining") == "0" else 60
                print(f"  {e.code}; sleeping {int(wait)}s", flush=True)
                time.sleep(wait); continue
            time.sleep(3)
        except Exception:
            time.sleep(3)
    return None

def all_repos():
    rs = {}
    files = [os.path.join(S, "repos.txt")] + sorted(glob.glob(os.path.join(S, "extra_repos_*.txt")))
    for f in files:
        if not os.path.exists(f): continue
        for l in open(f):
            l = l.strip().strip("/")
            l = re.sub(r"^https?://github\.com/", "", l)
            parts = l.split("/")
            if len(parts) >= 2 and parts[0] and parts[1] and re.match(r"^[\w.-]+$", parts[0]) and re.match(r"^[\w.-]+$", parts[1]):
                rn = f"{parts[0]}/{parts[1]}".removesuffix(".git")
                rs.setdefault(rn.lower(), rn)
    return list(rs.values())

def gql_meta(repos):
    path = os.path.join(S, "gql_meta.jsonl")
    have = set()
    if os.path.exists(path):
        for l in open(path):
            have.add(json.loads(l)["q"].lower())
    todo = [r for r in repos if r.lower() not in have]
    print(f"[gql] {len(todo)} repos need metadata", flush=True)
    frag = ("nameWithOwner stargazerCount isFork isArchived description pushedAt licenseInfo{spdxId} "
            "defaultBranchRef{name target{oid}} repositoryTopics(first:10){nodes{topic{name}}}")
    def batch(chunk):
        parts = []
        for i, rn in enumerate(chunk):
            o, n = rn.split("/", 1)
            parts.append(f'r{i}: repository(owner:{json.dumps(o)}, name:{json.dumps(n)}){{{frag}}}')
        q = "query{" + " ".join(parts) + "}"
        res = http("https://api.github.com/graphql", json.dumps({"query": q}).encode())
        out = []
        data = (res or {}).get("data") or {}
        for i, rn in enumerate(chunk):
            d = data.get(f"r{i}")
            out.append({"q": rn, "d": d})
        return out
    chunks = [todo[i:i + 40] for i in range(0, len(todo), 40)]
    with ThreadPoolExecutor(4) as ex, open(path, "a") as f:
        for i, res in enumerate(ex.map(batch, chunks)):
            for r in res:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 10 == 0: print(f"[gql] {i}/{len(chunks)}", flush=True)

def scan(limit=None):
    metas = {}
    for l in open(os.path.join(S, "gql_meta.jsonl")):
        j = json.loads(l)
        d = j["d"]
        if not d or not d.get("defaultBranchRef") or not d["defaultBranchRef"].get("target"):
            continue
        metas[d["nameWithOwner"].lower()] = d
    meta_path = os.path.join(S, "repo_meta.jsonl")
    cand_path = os.path.join(S, "candidates.jsonl")
    done = set()
    if os.path.exists(meta_path):
        for l in open(meta_path):
            done.add(json.loads(l)["repo"].lower())
    extras = set()
    for f in glob.glob(os.path.join(S, "extra_repos_*.txt")):
        extras |= {re.sub(r"^https?://github\.com/", "", l.strip()).lower().strip("/") for l in open(f)}
    min_stars = int(os.environ.get("MIN_STARS", "0"))
    todo = [d for k, d in metas.items() if k not in done and (k in extras or d["stargazerCount"] >= min_stars)]
    todo.sort(key=lambda d: (d["isFork"], -d["stargazerCount"]))
    if limit: todo = todo[:limit]
    print(f"[scan] {len(todo)} repos to tree-scan", flush=True)

    def one(d):
        rn = d["nameWithOwner"]; sha = d["defaultBranchRef"]["target"]["oid"]
        t = http(f"https://api.github.com/repos/{rn}/git/trees/{sha}?recursive=1")
        meta = {"repo": rn, "stars": d["stargazerCount"], "license": (d.get("licenseInfo") or {}).get("spdxId"),
                "branch": d["defaultBranchRef"]["name"], "sha": sha, "fork": d["isFork"], "archived": d["isArchived"],
                "description": d.get("description"), "pushed_at": d.get("pushedAt"),
                "topics": [n["topic"]["name"] for n in (d.get("repositoryTopics") or {}).get("nodes", [])],
                "truncated": bool(t and t.get("truncated")), "tree_ok": bool(t)}
        cands = []
        if t:
            paths = [x["path"] for x in t.get("tree", []) if x["type"] == "blob"]
            meta["license_files"] = [p for p in paths if p.count("/") <= 1 and p.split("/")[-1].upper().startswith(("LICENSE", "LICENCE", "COPYING"))]
            skills = [p for p in paths if p.split("/")[-1].lower() == "skill.md"]
            meta["n_skills"] = len(skills)
            aggregator = len(skills) > 150
            # index files by skill dir
            dirs = {os.path.dirname(p): p for p in skills}
            files_by = {d_: [] for d_ in dirs}
            for p in paths:
                dd = os.path.dirname(p)
                while True:
                    if dd in files_by:
                        if len(files_by[dd]) < 200: files_by[dd].append(p)
                        break
                    if dd == "": break
                    dd = os.path.dirname(dd)
            for dd, p in dirs.items():
                if aggregator and not DESIGNISH.search(dd):
                    continue
                cands.append({"repo": rn, "path": p, "dir": dd, "sha": sha, "files": files_by.get(dd, [p])})
        return meta, cands

    with ThreadPoolExecutor(10) as ex, open(meta_path, "a") as mf, open(cand_path, "a") as cf:
        for i, (meta, cands) in enumerate(ex.map(one, todo)):
            mf.write(json.dumps(meta) + "\n")
            for c in cands: cf.write(json.dumps(c) + "\n")
            if i % 100 == 0:
                mf.flush(); cf.flush(); print(f"[scan] {i}/{len(todo)}", flush=True)

if __name__ == "__main__":
    repos = all_repos()
    print(f"{len(repos)} total repos", flush=True)
    gql_meta(repos)
    scan()
