#!/usr/bin/env python3
"""Fetch SKILL.md texts via batched GraphQL blob lookups.

raw.githubusercontent.com throttles bulk reads (429), so this reads blobs 40 at a time through GraphQL.
Input scratch/candidates.jsonl -> scratch/fetched.jsonl + scratch/skillmd/<hash>.md (resumable).
"""
import json, os, sys, time, hashlib, subprocess, urllib.request as ur
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scratch")
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
HDR = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "skill-catalog", "Content-Type": "application/json"}

def gql(query):
    q = json.dumps({"query": query}).encode()
    for attempt in range(6):
        try:
            with ur.urlopen(ur.Request("https://api.github.com/graphql", data=q, headers=HDR), timeout=120) as r:
                rem = int(r.headers.get("x-ratelimit-remaining", "999"))
                res = json.loads(r.read())
                if rem < 30:
                    reset = int(r.headers.get("x-ratelimit-reset", time.time() + 60))
                    print(f"  gql budget low; sleeping {int(reset - time.time())}s", flush=True)
                    time.sleep(max(5, reset - time.time() + 5))
                return res
        except Exception as e:
            code = getattr(e, "code", None)
            time.sleep(60 if code in (403, 429, 502, 503) else 5)
    return None

def main():
    cand_path = os.path.join(S, "candidates.jsonl"); out_path = os.path.join(S, "fetched.jsonl")
    md_dir = os.path.join(S, "skillmd"); os.makedirs(md_dir, exist_ok=True)
    done = set()
    if os.path.exists(out_path):
        for l in open(out_path):
            j = json.loads(l); done.add((j["repo"], j["path"]))
    cands, seen = [], set()
    for l in open(cand_path):
        c = json.loads(l); k = (c["repo"], c["path"])
        if k in done or k in seen: continue
        seen.add(k); cands.append(c)
    print(f"[gfetch] {len(cands)} to fetch", flush=True)

    def batch(chunk):
        parts = []
        for i, c in enumerate(chunk):
            o, n = c["repo"].split("/", 1)
            expr = json.dumps(c["sha"] + ":" + c["path"])
            parts.append(f'b{i}: repository(owner:{json.dumps(o)}, name:{json.dumps(n)}){{object(expression:{expr}){{... on Blob{{text}}}}}}')
        res = gql("query{" + " ".join(parts) + "}")
        out = []
        data = (res or {}).get("data") or {}
        for i, c in enumerate(chunk):
            obj = ((data.get(f"b{i}") or {}).get("object")) or {}
            t = obj.get("text")
            if t is None: continue
            b = t.encode("utf-8")
            h = hashlib.sha256(b.strip()).hexdigest()[:16]
            with open(os.path.join(md_dir, h + ".md"), "wb") as f: f.write(b[:200000])
            out.append({"repo": c["repo"], "path": c["path"], "hash": h, "size": len(b)})
        return out

    chunks = [cands[i:i + 40] for i in range(0, len(cands), 40)]
    with ThreadPoolExecutor(4) as ex, open(out_path, "a") as of:
        for i, res in enumerate(ex.map(batch, chunks)):
            for r in res: of.write(json.dumps(r) + "\n")
            of.flush()
            if i % 50 == 0: print(f"[gfetch] {i}/{len(chunks)} (+{len(res)})", flush=True)

if __name__ == "__main__":
    main()
