#!/usr/bin/env python3
"""Assemble tiers from scratch/pool.jsonl + scratch/judge_cache.jsonl.

Best tier  -> LLM-confirmed design, rank order, per-repo cap. Permissive GitHub rows go to catalog.json and are
              vendored into vendor/<owner>/<repo>/<skill>/ when run with --vendor; the rest go to external.json.
Long tail  -> index-all.json (keyword-prefiltered, not LLM-confirmed or over the repo cap; link-only).
"""
import glob, json, os, re, sys, collections, shutil
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfetch import gql
from harvest import raw_get
import json as _j

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scratch")
VENDOR = os.path.join(ROOT, "vendor")
REPO_CAP = int(os.environ.get("REPO_CAP", "30"))
FINAL_JUDGE = os.environ.get("FINAL_JUDGE", "judge3_cache.jsonl")
COPY_MARK = re.compile(r"\b(copied from|curated from|forked from|adapted from|mirror(ed)? (of|from)|ported from|originally (by|from)|vendored from)\b", re.I)

MIRROR2 = re.compile(r"(^|/)\.?(dotfiles|dot-claude|dist|build|assets|\.codex|skills-codex|mirror|mirrors|vendor|vendored|"
                     r"third[_-]party|examples?|backup|archive|\.config|inactive-skills)(/|$)", re.I)
AGG_NAME = re.compile(r"awesome|collection|registry|hub|marketplace|library|catalog|curated", re.I)
_CREATED = {}
def created(repo):
    """Repo creation date via GraphQL (cached); originals predate their copies."""
    k = repo.lower()
    if k not in _CREATED:
        o, n = repo.split("/", 1)
        res = gql(f'query{{repository(owner:{_j.dumps(o)}, name:{_j.dumps(n)}){{createdAt}}}}')
        _CREATED[k] = ((((res or {}).get("data") or {}).get("repository")) or {}).get("createdAt")
    return _CREATED[k]

UPSTREAM = re.compile(r"(?:copied|curated|forked|adapted|vendored|ported|mirrored)\s+from\s+@?([\w.-]+)(?:/([\w.-]+))?", re.I)

def canonicalize(best):
    """For exact copies, credit the original: swap a kept re-host for the upstream copy in its duplicates list."""
    from judge2 import body_index
    from build import parse_frontmatter
    meta = {}
    for l in open(os.path.join(S, "repo_meta.jsonl")):
        m = json.loads(l); meta[m["repo"].lower()] = m
    cands = {}
    for l in open(os.path.join(S, "candidates.jsonl")):
        c = json.loads(l); cands[(c["repo"].lower(), c["dir"])] = c
    idx = body_index()
    swapped = 0
    for r in best:
        if r["platform"] != "github" or not r.get("duplicates"):
            continue
        opts = [(r["repo"], r["path"])]
        for u in r["duplicates"]:
            mm = re.match(r"https://github\.com/([^/]+/[^/]+)/tree/[^/]+/?(.*)$", u)
            if mm and mm.group(1).lower() in meta and (mm.group(1).lower(), mm.group(2)) in cands:
                opts.append((meta[mm.group(1).lower()]["repo"], mm.group(2)))
        if len(opts) < 2:
            continue
        h = idx.get((r["repo"], r["path"]))
        body = open(os.path.join(S, "skillmd", h + ".md"), encoding="utf-8", errors="replace").read()[:4000] if h else ""
        named = {m.group(1).lower() for m in UPSTREAM.finditer(body)}
        def toks(o): return "/" + re.sub(r"[/_.]+", "/", (o[0] + "/" + o[1]).lower()) + "/"
        def is_agg(o):
            return bool(AGG_NAME.search(o[0].split("/")[1]))  # size alone isn't a tell: MengTo/Skills is a large original
        def evidence(o):
            owner = o[0].split("/")[0].lower()
            named_up = owner in named
            # owner appears as a whole path component (hyphens kept intact) in another owner's copy
            others = [u.lower().split("github.com/")[-1] for u in all_urls if owner + "/" not in u.lower()]
            token_up = len(owner) >= 4 and any(re.search(r"[/-]" + re.escape(owner) + r"[/-]", "/" + re.sub(r"[/_.]+", "/", u) + "/") for u in others)
            return int(named_up) * 2 + int(token_up)
        all_urls = [r["source_url"]] + list(r["duplicates"])
        cur = opts[0]
        cur_mirror = bool(MIRROR2.search(cur[0] + "/" + cur[1]))
        scored = []
        for o in opts[1:]:
            same_repo_unmirror = cur_mirror and not MIRROR2.search(o[0] + "/" + o[1]) and o[0].lower() == cur[0].lower()
            if same_repo_unmirror:
                scored.append((9, 0, o)); continue
            if is_agg(o):
                continue  # never credit an aggregator/registry over a real author
            if evidence(o) > evidence(cur) and created(o[0]) and created(cur[0]) and created(o[0]) < created(cur[0]):
                scored.append((evidence(o), (meta[o[0].lower()]["stars"] or 0), o))
        if not scored:
            continue  # no evidence the kept copy is a re-host
        best_opt = max(scored)[2]
        m = meta[best_opt[0].lower()]; c = cands[(best_opt[0].lower(), best_opt[1])]
        old = r["source_url"]
        r.update({"repo": m["repo"], "path": best_opt[1], "commit_sha": m["sha"], "stars": m["stars"],
                  "license": m.get("license"), "files": c.get("files", []), "license_files": m.get("license_files", []),
                  "source_url": f"https://github.com/{m['repo']}/tree/{m['branch']}/{best_opt[1]}".rstrip("/"),
                  "id": f"{m['repo']}/{best_opt[1]}", "canonicalized_from": old})
        r["duplicates"] = [u for u in r["duplicates"] if u != r["source_url"]] + [old]
        swapped += 1
    print(f"canonicalize: credited the original for {swapped} skills")
    return best

def near_dedupe(best):
    """Drop near-duplicate copies inside the best tier (edited forks, codex/claude twins, marketplace twins)."""
    from judge2 import body_index
    from build import parse_frontmatter, nname
    idx = body_index()
    sigs, marks = [], []
    for r in best:
        body = ""
        if r["platform"] == "github":
            h = idx.get((r["repo"], r["path"]))
            p = os.path.join(S, "skillmd", f"{h}.md") if h else None
            if p and os.path.exists(p):
                _, body = parse_frontmatter(open(p, encoding="utf-8", errors="replace").read())
        lines = {re.sub(r"\s+", " ", l.strip().lower()) for l in body.split("\n")}
        sigs.append({hash(l) for l in lines if len(l) > 12})
        marks.append(bool(COPY_MARK.search(body[:3000])))
    def _w(t): return set(re.findall(r"[a-z0-9]+", (t or "").lower()))
    global _wov
    _wov = lambda a, b: len(_w(a) & _w(b)) / max(1, min(len(_w(a)), len(_w(b))))
    inv = collections.defaultdict(list)
    for i, sg in enumerate(sigs):
        for h in sg: inv[h].append(i)
    drop = {}
    for i, sg in enumerate(sigs):
        if i in drop or len(sg) < 5: continue
        shared = collections.Counter(j for h in sg for j in inv[h] if j != i)
        for j, k in shared.items():
            if j in drop: continue
            sim = k / max(1, min(len(sg), len(sigs[j])))
            same_name = nname(best[i]["name"]) == nname(best[j]["name"]) and \
                _wov(best[i].get("description"), best[j].get("description")) >= 0.8
            if sim >= 0.85 or (same_name and sim >= 0.5):
                # keeper: the one without a "copied from" mark, else the higher-ranked (earlier) row
                loser = j if (marks[j] and not marks[i]) or (marks[i] == marks[j] and j > i) else i
                keeper = i if loser == j else j
                drop[loser] = keeper
                if loser == i: break
    gh_names = {nname(r["name"]) for r in best if r["platform"] == "github"}
    kept, dropped = [], []
    for i, r in enumerate(best):
        if i in drop:
            r["near_duplicate_of"] = best[drop[i]]["source_url"]; dropped.append(r)
        elif r["platform"] != "github" and nname(r["name"]) in gh_names:
            r["near_duplicate_of"] = "github twin in best tier"; dropped.append(r)
        else:
            kept.append(r)
    print(f"near-dedupe: dropped {len(dropped)} copies from the best tier")
    return kept, dropped

# Permissive only: copyleft (GPL/LGPL/AGPL/MPL/EPL/EUPL/CC-BY-SA) stays link-only so vendor/ is uniformly permissive.
PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Unlicense", "CC0-1.0", "CC-BY-4.0",
              "0BSD", "Zlib", "BSL-1.0", "WTFPL", "MIT-0", "CC-BY-3.0", "BlueOak-1.0.0"}
# The skill's own frontmatter license must consist only of permissive identifiers, joiners and "see LICENSE"
# pointers (an allowlist, so unknown restrictions fail closed): "MIT", "MIT — see LICENSE", "(MIT OR Apache-2.0)",
# "MIT AND Apache-2.0" pass; "AGPL-3.0; assets: BUSL-1.1", "MIT. Apple content is (c) Apple", "MIT; no commercial use",
# "Apache-2.0 + Commons-Clause", "Proprietary" and "Complete terms in LICENSE.txt" do not.
FM_PERM = re.compile(r"\b(mit-0|mit|apache([- ]licen[sc]e)?([- ](v|version))?[- ]?2(\.0)?|bsd-[23]-clause|isc|0bsd|zlib|unlicense|"
                     r"cc0(-1\.0)?|cc-by-[34]\.0|(sil[- ])?ofl-?1\.1|sil ofl 1\.1|wtfpl|bsl-1\.0|blueoak-1\.0\.0)(?![\w-])", re.I)
FM_POINTER = re.compile(r"\b(see|full text in|complete terms in|details in)\s+(the\s+)?[\w./-]*?\s*(licen[sc]e|notice)[\w./-]*"
                        r"(\s+(and|&)\s+notice[\w./-]*)?(\s+file)?(\s+for\s+(details|attribution|full terms))?", re.I)
def fm_ok(v):
    v = v or ""
    if not FM_PERM.search(v):
        return False
    rest = FM_POINTER.sub(" ", v)
    rest = FM_PERM.sub(" ", rest)
    rest = re.sub(r"\b(and|or|the|licen[sc]e|bundled fonts? (are|is))\b", " ", rest, flags=re.I)
    return re.fullmatch(r"[\s()\[\].,;:/+&—–-]*", rest) is not None

# A licence file anywhere inside a vendored folder that names one of these keeps the skill link-only.
BAD_NESTED = re.compile(r"polyform|business source licen[sc]e|\bbusl\b|commons[- ]clause|(?<!commercial or )\bnon[- ]?commercial|"
                        r"\bCC[- ]BY[- ](NC|ND)|no ?derivatives|elastic licen[sc]e|server side public licen[sc]e|\bsspl\b|"
                        r"GNU (AFFERO |LESSER )?GENERAL PUBLIC LICEN[SC]E|Mozilla Public License|proprietary|"
                        r"may not (be )?(copy|copied|redistribut|distribut)", re.I)
# any file whose name mentions a licence: LICENSE, COPYING, NOTICE, axe-core.LICENSE, THIRD_PARTY_LICENSES.txt, COPYRIGHT…
LICENSE_NAME = re.compile(r"licen[sc]e|copying|notice|copyright", re.I)

def fm_license_of(path):
    """Frontmatter `license:` of a vendored SKILL.md (the canonical copy may differ from the row's)."""
    try:
        txt = open(path, encoding="utf-8", errors="replace").read(8000)
    except OSError:
        return ""
    m = re.match(r"---\s*\n(.*?)\n---", txt, re.S)
    if not m:
        return ""
    lm = re.search(r"^license:\s*(.+)$", m.group(1), re.M)
    return lm.group(1).strip().strip("'\"") if lm else ""

def nested_license_problem(dest):
    """Return the first licence-like file inside a vendored folder whose terms are not permissive."""
    for dp, _, fs in os.walk(dest):
        for f in fs:
            if f == "LICENSE.upstream" or not LICENSE_NAME.search(f):
                continue
            fp = os.path.join(dp, f)
            try:
                txt = open(fp, encoding="utf-8", errors="replace").read(20000)
            except OSError:
                continue
            if BAD_NESTED.search(txt):
                return os.path.relpath(fp, dest)
    return None

SKIP_PARTS = ("node_modules/", ".git/", "__pycache__/", ".venv/", "/dist/", "/build/", ".next/")
BIN_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".mov", ".zip", ".pdf", ".ttf", ".otf", ".woff",
           ".woff2", ".ico", ".pptx", ".docx", ".psd", ".fig", ".mp3", ".wav", ".webm", ".tgz", ".gz")

def slug(s):
    return re.sub(r"[^a-z0-9._-]+", "-", (s or "").lower()).strip("-.")[:60] or "skill"

# Re-hosts whose scripts reuse code from Anthropic's source-available (proprietary) pptx skill under a new MIT label;
# found by comparing distinctive lines of scripts/thumbnail.py with anthropics/skills (2026-12-13). Link-only.
DERIVED_FROM_PROPRIETARY = {"appautomaton/document-skills", "siril9/presentation-skill"}

def license_decision(r):
    if (r.get("repo") or "").lower() in DERIVED_FROM_PROPRIETARY:
        return False, "derived-from-proprietary-source"
    if r["platform"] != "github":
        return False, "not-on-github" if not r.get("repo") else "repo-not-harvested"
    lic = r.get("license")
    if lic not in PERMISSIVE:
        return False, "no-license" if not lic else f"license-{lic}"
    fml = (r.get("fm_license") or "").strip()
    if fml and not fm_ok(fml):
        return False, "skill-level-license-not-permissive"
    return True, None

def vendored_dirs():
    """Every vendor/<owner>/<repo>/<skill> folder on disk, as repo-relative paths."""
    return {os.path.relpath(d, ROOT).replace(os.sep, "/") for d in glob.glob(os.path.join(VENDOR, "*", "*", "*"))
            if os.path.isdir(d)}

def main(vendor=False):
    pool = [json.loads(l) for l in open(os.path.join(S, "pool.jsonl"))]
    from judge2 import eligible
    cache = {}
    # v2 (body-aware) judgments supersede v1 (description-only)
    for name in ("judge_cache.jsonl", "judge2_cache.jsonl", "judge3_cache.jsonl"):
        p = os.path.join(S, name)
        if os.path.exists(p):
            for l in open(p):
                j = json.loads(l); j["v"] = name; cache[j["id"]] = j
    per_repo = collections.Counter()
    best, tail = [], []
    seen_ids = set()
    for r in pool:
        if r["id"] in seen_ids:
            continue
        seen_ids.add(r["id"])
        rk = (r.get("repo") or r.get("site") or "web").lower()
        c = cache.get(r["id"])
        if c and not c["design"]:
            continue  # LLM says not design: excluded entirely
        if c and c["design"] and c["v"] == FINAL_JUDGE and eligible(r) and per_repo[rk] < REPO_CAP:
            per_repo[rk] += 1
            r["primary_category"] = c["category"]; r["quality"] = c["quality"]; r["tier"] = "best"
            best.append(r)
        else:
            if r["platform"] != "github" and not r.get("kw_ok", True):
                continue  # web row that fails even the keyword prefilter
            r["primary_category"] = (c or {}).get("category") or r["kw_category"]
            r["tier"] = "longtail"; r["verified"] = bool(c)
            tail.append(r)
    best = canonicalize(best)
    best, dups = near_dedupe(best)
    cap, recapped, over = collections.Counter(), [], []
    for r in best:
        rk = (r.get("repo") or r.get("site") or "web").lower()
        cap[rk] += 1
        (recapped if cap[rk] <= REPO_CAP else over).append(r)
    for r in over: r["reason"] = "over-repo-cap"
    print(f"re-cap after canonicalize: moved {len(over)} to long tail")
    best, dups = recapped, dups + over
    for r in dups:
        r["tier"], r["verified"] = "longtail", True
    tail = dups + tail
    used = set()
    for r in best:
        ok, reason = license_decision(r)
        r["vendored"], r["reason"], r["vendored_path"] = ok, reason, None
        if ok:
            owner, repo = r["repo"].split("/")
            base = f"vendor/{slug(owner)}/{slug(repo)}/{slug(os.path.basename(r['path']) if r['path'] else r['name'])}"
            vp, n = base, 2
            while vp in used:
                vp = f"{base}-{n}"; n += 1
            used.add(vp); r["vendored_path"] = vp
    for r in best + tail:  # folder names with spaces are valid on GitHub; encode rather than drop
        if r.get("source_url"): r["source_url"] = r["source_url"].strip().replace(" ", "%20")
    bad_url = lambda r: not re.fullmatch(r"https?://[^\s${}]+", r.get("source_url") or "")
    nb = sum(map(bad_url, best + tail))
    best = [r for r in best if not bad_url(r)]
    tail = [r for r in tail if not bad_url(r)]
    print(f"dropped {nb} rows without a usable http(s) source_url")
    for r in tail:
        r["vendored"], r["vendored_path"] = False, None
        r["reason"] = r.get("reason") if r.get("reason") in ("over-repo-cap",) else "long-tail"
    if vendor:
        do_vendor([r for r in best if r["vendored"]])
        # prune vendored dirs no longer in the best tier
        keep = {r["vendored_path"] for r in best if r["vendored"]}
        if len(keep) < 500:
            sys.exit(f"refusing to prune vendor/: only {len(keep)} vendored rows (wrong FINAL_JUDGE cache?)")
        for vp in vendored_dirs() - keep:
            shutil.rmtree(os.path.join(ROOT, vp))
            for parent in (os.path.dirname(vp), os.path.dirname(os.path.dirname(vp))):
                if not os.listdir(os.path.join(ROOT, parent)): os.rmdir(os.path.join(ROOT, parent))
    drop = {"files", "license_files", "kw_tags", "kw_ok", "content_hash", "body_len"}
    tail_keep = ["id", "name", "description", "source_url", "repo", "path", "stars", "installs", "license", "platform",
                 "site", "primary_category", "mentions", "score", "tier", "verified", "vendored", "reason"]
    def dump(rows, path, lite=False):
        out = []
        for r in rows:
            if lite:
                o = {k: r.get(k) for k in tail_keep if r.get(k) not in (None, [], "")}
                o["description"] = (r.get("description") or "")[:240]
                o["n_duplicates"] = len(r.get("duplicates") or [])
            else:
                o = {k: v for k, v in r.items() if k not in drop}
            out.append(json.dumps(o, ensure_ascii=False))
        with open(os.path.join(ROOT, path), "w") as f:
            f.write("[\n" + ",\n".join(out) + "\n]\n")  # one row per line, so diffs stay readable
    dump([r for r in best if r["vendored"]], "catalog.json")
    dump([r for r in best if not r["vendored"]], "external.json")
    dump(tail, "index-all.json", lite=True)
    print(f"best tier: {len(best)} (vendored {sum(r['vendored'] for r in best)}); long tail: {len(tail)}")

def do_vendor(rows):
    GH_FILE_LIMIT = 50_000_000  # GitHub rejects pushes with files over 100 MB and warns above 50 MB
    def one(r):
        dest = os.path.join(ROOT, r["vendored_path"])
        marker = os.path.join(dest, "SOURCE.md")
        lf = [p for p in r["license_files"] if "/" not in p] or r["license_files"][:1]
        if os.path.exists(marker) and os.path.exists(os.path.join(dest, "SKILL.md")):
            if f"- **Upstream:** {r['source_url']}\n" in open(marker).read():
                return ensure_upstream_license(r, dest, lf)
            shutil.rmtree(dest)  # folder holds another source's copy (e.g. a mirror vendored earlier): redo it
        d = r["path"]
        all_files = r["files"]
        if len(all_files) >= 200:  # scanner kept at most 200 paths per skill; re-read the full tree
            from scan2 import http as rest
            t = rest(f"https://api.github.com/repos/{r['repo']}/git/trees/{r['commit_sha']}?recursive=1")
            if t:
                all_files = [x["path"] for x in t.get("tree", []) if x["type"] == "blob" and (d == "" or x["path"].startswith(d + "/"))]
        files = [p for p in all_files if not any(s in "/" + p for s in SKIP_PARTS)]
        if d == "":
            # root-level SKILL.md: the repo *is* the skill; take the skill's conventional folders, not app source
            files = [p for p in files if p == "SKILL.md" or p.split("/")[0] in
                     ("references", "scripts", "assets", "templates", "examples", "reference", "resources", "rules", "data")]
        want = files + [x for x in lf[:1] if x not in files]
        o, n = r["repo"].split("/", 1)
        blobs, binaries = {}, []
        for k in range(0, len(want), 100):
            chunk = want[k:k + 100]
            parts = [f'f{i}: object(expression:{_j.dumps(r["commit_sha"] + ":" + p)}){{... on Blob{{text byteSize isBinary}}}}' for i, p in enumerate(chunk)]
            res = gql(f'query{{repository(owner:{_j.dumps(o)}, name:{_j.dumps(n)}){{{" ".join(parts)}}}}}')
            repo_d = (((res or {}).get("data") or {}).get("repository")) or {}
            for i, p in enumerate(chunk):
                ob = repo_d.get(f"f{i}") or {}
                if ob.get("text") is not None and not ob.get("isBinary"):
                    blobs[p] = ob["text"].encode("utf-8")
                elif ob.get("byteSize") is not None:
                    binaries.append((p, ob["byteSize"]))  # binary, or text too large for GraphQL to inline
        if not any(p.split("/")[-1].lower() == "skill.md" for p in blobs):
            shutil.rmtree(dest, ignore_errors=True)
            return -1
        skipped = []
        for p, size in binaries:
            if size > GH_FILE_LIMIT:
                skipped.append(p); continue
            b = raw_get(r["repo"], r["commit_sha"], p)
            if b is None:
                skipped.append(p); continue
            blobs[p] = b
        os.makedirs(dest, exist_ok=True)
        written = []
        for p in files:
            b = blobs.get(p)
            if b is None:
                continue
            rel = p[len(d) + 1:] if d else p
            if rel.lower() == "skill.md": rel = "SKILL.md"
            fp = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            with open(fp, "wb") as fh: fh.write(b)
            written.append(rel)
        if lf and blobs.get(lf[0]):
            # always keep the repo's own licence, even when the folder carries a component's licence file
            with open(os.path.join(dest, "LICENSE.upstream"), "wb") as fh: fh.write(blobs[lf[0]])
        with open(marker, "w") as fh:
            fh.write(f"# Source\n\n- **Skill:** {r['name']}\n- **Upstream:** {r['source_url']}\n"
                     f"- **Repository:** https://github.com/{r['repo']}\n- **Commit:** `{r['commit_sha']}`\n"
                     f"- **License:** {r['license']} (repository licence copied to LICENSE.upstream)\n"
                     f"- **Category:** {r['primary_category']}\n- **Signals at collection:** {r['stars']} repo stars, "
                     f"{r['installs']} installs, listed on: {', '.join(r['mentions']) or 'github search'}\n"
                     f"- **Collected:** 2026-12-12\n\nVendored verbatim for reference at the pinned commit. "
                     f"Not authored by this repository's owner. Bundled scripts have not been reviewed or executed.\n"
                     + (f"\n**Not copied:** {', '.join(skipped[:10])} (download failed or over GitHub's file-size limit) — get them upstream.\n" if skipped else ""))
        return len(written)
    def ensure_upstream_license(r, dest, lf):
        lp = os.path.join(dest, "LICENSE.upstream")
        if os.path.exists(lp) or not lf:
            return 0
        o, n = r["repo"].split("/", 1)
        res = gql(f'query{{repository(owner:{_j.dumps(o)}, name:{_j.dumps(n)}){{f0: object(expression:{_j.dumps(r["commit_sha"] + ":" + lf[0])}){{... on Blob{{text}}}}}}}}')
        t = ((((res or {}).get("data") or {}).get("repository") or {}).get("f0") or {}).get("text")
        if t:
            with open(lp, "w") as fh: fh.write(t)
        return 0
    n, failed = 0, []
    with ThreadPoolExecutor(4) as ex:
        for i, (r, k) in enumerate(zip(rows, ex.map(one, rows))):
            if k < 0:
                failed.append(r); continue
            n += k
            if i % 200 == 0: print(f"[vendor] {i}/{len(rows)}", flush=True)
    for r in failed:  # could not fetch: demote to link-only rather than ship an empty folder
        r["vendored"], r["vendored_path"], r["reason"] = False, None, "fetch-failed"
    # licence post-checks on what actually landed (the canonical copy's frontmatter, component licences, repo licence)
    for r in rows:
        if not r["vendored"]:
            continue
        dest = os.path.join(ROOT, r["vendored_path"])
        fml = fm_license_of(os.path.join(dest, "SKILL.md"))
        why = None
        if fml and not fm_ok(fml):
            why = "skill-level-license-not-permissive"
        elif nested_license_problem(dest):
            why = "bundled-license-not-permissive"
        elif not os.path.exists(os.path.join(dest, "LICENSE.upstream")):
            why = "license-file-unavailable"
        if why:
            print(f"[vendor] demote {r['vendored_path']}: {why} ({fml or nested_license_problem(dest) or ''})")
            shutil.rmtree(dest, ignore_errors=True)
            r["vendored"], r["vendored_path"], r["reason"] = False, None, why
            r["fm_license"] = fml or r.get("fm_license")
    print(f"[vendor] wrote {n} files for {len(rows) - len(failed)} skills; {len(failed)} failed")

if __name__ == "__main__":
    main(vendor="--vendor" in sys.argv)
