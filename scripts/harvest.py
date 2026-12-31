#!/usr/bin/env python3
"""GitHub harvester for design-related agent skills.

Stages (each resumable, writes to scratch/):
  search   - sharded code + repo search -> scratch/repos.txt (owner/repo, one per line)
  scan     - per repo: metadata + recursive tree -> scratch/repo_meta.jsonl, scratch/candidates.jsonl
  fetch    - raw SKILL.md text for each candidate -> scratch/skillmd/<hash>.md + scratch/fetched.jsonl

Uses the `gh` CLI for auth. Never executes downloaded content.
"""
import json, os, subprocess, sys, time, hashlib, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scratch")
os.makedirs(S, exist_ok=True)

def gh_api(path, params=None, retries=6):
    args = ["gh", "api", "-X", "GET", path]
    for k, v in (params or {}).items():
        args += ["-f", f"{k}={v}"]
    for i in range(retries):
        p = subprocess.run(args, capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout)
        err = p.stderr + p.stdout
        if "rate limit" in err.lower() or "secondary" in err.lower() or "403" in err or "429" in err:
            wait = 65 if i < 3 else 120
            print(f"  rate-limited on {path}; sleeping {wait}s", file=sys.stderr, flush=True)
            time.sleep(wait)
            continue
        if "404" in err or "409" in err or "451" in err:
            return None
        if "422" in err:
            return None
        time.sleep(5)
    return None

KEYWORDS = [
    "design", "UI", "UX", "frontend", "figma", "slides", "presentation", "deck", "pptx", "powerpoint",
    "keynote", "video", "remotion", "animation", "motion", "illustration", "icon", "icons", "svg", "logo",
    "brand", "branding", "typography", "font", "color palette", "tailwind", "shadcn", "design system",
    "design tokens", "accessibility", "wcag", "a11y", "user research", "persona", "usability", "wireframe",
    "prototype", "mockup", "landing page", "css", "canvas", "generative art", "p5.js", "three.js", "3d",
    "blender", "diagram", "mermaid", "excalidraw", "infographic", "chart", "data visualization", "poster",
    "thumbnail", "image generation", "midjourney", "stable diffusion", "dall-e", "nano banana", "comfyui",
    "photo", "photoshop", "canva", "penpot", "sketch", "storybook", "component library", "microcopy",
    "ux writing", "heuristic", "critique", "visual", "aesthetic", "layout", "responsive", "mobile app design",
    "ios design", "material design", "dark mode", "theme", "style guide", "gsap", "framer", "lottie",
    "after effects", "manim", "storyboard", "comic", "pixel art", "sprite", "game art", "email template",
    "pdf design", "resume design", "brand guidelines", "moodboard", "design review", "visual regression",
    "screenshot", "handoff", "redline", "journey map", "information architecture", "html slides",
    "reveal.js", "marp", "slidev", "beautiful", "glassmorphism", "neumorphism", "brutalist", "anti-slop",
    "ai slop", "frontend-design", "web design", "dashboard design", "ui component", "design critique",
]
SIZE_SHARDS = ["size:<2000", "size:2000..5000", "size:5000..10000", "size:>10000"]

def stage_search():
    done_path = os.path.join(S, "search_done.txt")
    done = set(open(done_path).read().split("\n")) if os.path.exists(done_path) else set()
    repos_path = os.path.join(S, "repos.txt")
    repos = set(open(repos_path).read().split()) if os.path.exists(repos_path) else set()
    queries = []
    for kw in KEYWORDS:
        q = f'"{kw}"' if " " in kw else kw
        queries.append(f"{q} filename:SKILL.md")
    # broad shards on the most generic keywords
    for kw in ["design", "UI", "frontend", "visual", "slides", "video", "image"]:
        for sz in SIZE_SHARDS:
            queries.append(f"{kw} filename:SKILL.md {sz}")
    for q in queries:
        if q in done:
            continue
        new = 0
        for page in range(1, 11):
            r = gh_api("search/code", {"q": q, "per_page": 100, "page": page})
            time.sleep(6.5)  # 10 req/min code search
            if not r or not r.get("items"):
                break
            for it in r["items"]:
                rn = it["repository"]["full_name"]
                if rn not in repos:
                    repos.add(rn); new += 1
            if len(r["items"]) < 100:
                break
        with open(repos_path, "w") as f:
            f.write("\n".join(sorted(repos)))
        with open(done_path, "a") as f:
            f.write(q + "\n")
        print(f"[search] {q!r}: +{new} (total {len(repos)})", flush=True)
    # repo searches (topics / names)
    rq = ["topic:claude-skills", "topic:agent-skills", "topic:claude-skill", "topic:claude-code-skills",
          "topic:claude-code-plugin", "topic:skills design", "topic:anthropic-skills", "topic:codex-skills",
          "awesome claude skills", "awesome agent skills", "design skills claude", "claude skill design",
          "agent skills design", "frontend design skill", "ui ux skill", "slides skill claude",
          "presentation skill claude", "video skill claude", "remotion skill", "figma skill claude",
          "design system skill", "icon skill claude", "illustration skill", "skills marketplace"]
    for q in rq:
        key = "REPO:" + q
        if key in done:
            continue
        new = 0
        for page in range(1, 11):
            r = gh_api("search/repositories", {"q": q, "per_page": 100, "page": page, "sort": "stars"})
            time.sleep(2.2)
            if not r or not r.get("items"):
                break
            for it in r["items"]:
                rn = it["full_name"]
                if rn not in repos:
                    repos.add(rn); new += 1
            if len(r["items"]) < 100:
                break
        with open(repos_path, "w") as f:
            f.write("\n".join(sorted(repos)))
        with open(done_path, "a") as f:
            f.write(key + "\n")
        print(f"[search] REPO {q!r}: +{new} (total {len(repos)})", flush=True)

def stage_scan(extra_file=None):
    repos = set(open(os.path.join(S, "repos.txt")).read().split())
    if extra_file and os.path.exists(extra_file):
        repos |= set(l.strip() for l in open(extra_file) if l.strip() and "/" in l)
    meta_path = os.path.join(S, "repo_meta.jsonl")
    cand_path = os.path.join(S, "candidates.jsonl")
    seen = set()
    if os.path.exists(meta_path):
        for l in open(meta_path):
            seen.add(json.loads(l)["repo"].lower())
    todo = [r for r in sorted(repos) if r.lower() not in seen]
    print(f"[scan] {len(todo)} repos to scan", flush=True)

    def one(rn):
        m = gh_api(f"repos/{rn}")
        if not m:
            return {"repo": rn, "error": "missing"}, []
        sha_obj = gh_api(f"repos/{rn}/commits/{m['default_branch']}")
        sha = sha_obj["sha"] if sha_obj else m["default_branch"]
        t = gh_api(f"repos/{rn}/git/trees/{sha}", {"recursive": "1"})
        meta = {"repo": m["full_name"], "stars": m.get("stargazers_count", 0),
                "license": (m.get("license") or {}).get("spdx_id"), "branch": m["default_branch"],
                "sha": sha, "fork": m.get("fork"), "archived": m.get("archived"),
                "description": m.get("description"), "pushed_at": m.get("pushed_at"),
                "topics": m.get("topics", []), "truncated": bool(t and t.get("truncated"))}
        cands = []
        if t:
            paths = [x["path"] for x in t.get("tree", []) if x["type"] == "blob"]
            meta["license_files"] = [p for p in paths if p.split("/")[-1].upper().startswith(("LICENSE", "LICENCE", "COPYING"))]
            for p in paths:
                if p.split("/")[-1] == "SKILL.md" or p.split("/")[-1].lower() == "skill.md":
                    d = os.path.dirname(p)
                    files = [q for q in paths if d == "" or q.startswith(d + "/")]
                    cands.append({"repo": m["full_name"], "path": p, "dir": d, "sha": sha,
                                  "nfiles": len(files), "files": files[:200]})
        return meta, cands

    with ThreadPoolExecutor(6) as ex, open(meta_path, "a") as mf, open(cand_path, "a") as cf:
        for i, (meta, cands) in enumerate(ex.map(one, todo)):
            mf.write(json.dumps(meta) + "\n")
            for c in cands:
                cf.write(json.dumps(c) + "\n")
            if i % 50 == 0:
                mf.flush(); cf.flush()
                print(f"[scan] {i}/{len(todo)}", flush=True)

def raw_get(repo, sha, path):
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{urllib.parse.quote(path)}"
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "skill-catalog"}), timeout=30) as r:
                return r.read()
        except Exception as e:
            if "404" in str(e):
                return None
            time.sleep(2)
    return None

def stage_fetch():
    cand_path = os.path.join(S, "candidates.jsonl")
    out_path = os.path.join(S, "fetched.jsonl")
    md_dir = os.path.join(S, "skillmd"); os.makedirs(md_dir, exist_ok=True)
    done = set()
    if os.path.exists(out_path):
        for l in open(out_path):
            j = json.loads(l); done.add((j["repo"], j["path"]))
    cands = []
    seen = set()
    for l in open(cand_path):
        c = json.loads(l)
        k = (c["repo"], c["path"])
        if k in done or k in seen:
            continue
        seen.add(k); cands.append(c)
    print(f"[fetch] {len(cands)} SKILL.md to fetch", flush=True)

    def one(c):
        b = raw_get(c["repo"], c["sha"], c["path"])
        if b is None:
            return None
        h = hashlib.sha256(b.strip()).hexdigest()[:16]
        with open(os.path.join(md_dir, h + ".md"), "wb") as f:
            f.write(b[:200000])
        return {"repo": c["repo"], "path": c["path"], "hash": h, "size": len(b)}

    with ThreadPoolExecutor(16) as ex, open(out_path, "a") as of:
        for i, r in enumerate(ex.map(one, cands)):
            if r:
                of.write(json.dumps(r) + "\n")
            if i % 500 == 0:
                of.flush(); print(f"[fetch] {i}/{len(cands)}", flush=True)

if __name__ == "__main__":
    st = sys.argv[1]
    if st == "search": stage_search()
    elif st == "scan": stage_scan(sys.argv[2] if len(sys.argv) > 2 else None)
    elif st == "fetch": stage_fetch()
    elif st == "all":
        stage_search(); stage_scan(); stage_fetch()
