#!/usr/bin/env python3
"""Select which SKILL.md candidates to fetch.

scan2.py appends every SKILL.md it finds to scratch/candidates_raw.jsonl. This writes scratch/candidates.jsonl:
  - repos with <=30 skills: all candidates
  - repos with 31-1000 skills: only when the skill folder name carries a design term
  - mega registries (>1000 skills, nearly all re-hosted copies): skipped unless already fetched
"""
import json, re, collections, os
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scratch")
W = re.compile(r"(^|[-_/. ])(design|designer|ui|ux|frontend|front-end|figma|slides?|deck|presentation|pptx|ppt|video|remotion|"
               r"animation|animate|motion|illustration|icons?|svg|logo|brand|branding|typography|font|fonts|color|colour|palette|"
               r"image|images|photo|graphic|graphics|chart|charts|dataviz|diagram|mermaid|excalidraw|3d|threejs|three|blender|"
               r"webgl|shader|art|creative|generative|poster|thumbnail|landing|css|tailwind|shadcn|layout|wireframe|prototype|"
               r"mockup|accessibility|a11y|wcag|persona|usability|canva|penpot|storyboard|comic|sprite|pixel|theme|taste|polish|"
               r"impeccable|aesthetic|visual|infographic|lottie|gsap|manim|p5|canvas|component|components|tokens|style|styling|"
               r"interface|screen|mockups|banner|carousel|resume|pdf|docx|brochure|email)($|[-_/. s])", re.I)

def main():
    raw = os.path.join(S, "candidates_raw.jsonl")
    rows, seen = [], set()
    for l in open(raw):
        c = json.loads(l); k = (c["repo"], c["path"])
        if k not in seen:
            seen.add(k); rows.append(c)
    cnt = collections.Counter(c["repo"] for c in rows)
    done = set()
    fp = os.path.join(S, "fetched.jsonl")
    if os.path.exists(fp):
        for l in open(fp):
            j = json.loads(l); done.add((j["repo"], j["path"]))
    out = []
    for c in rows:
        n = cnt[c["repo"]]
        base = os.path.basename(c["dir"]) or c["repo"].split("/")[1]
        if n <= 30 or (c["repo"], c["path"]) in done or (n <= 1000 and W.search(base)):
            out.append(c)
    with open(os.path.join(S, "candidates.jsonl"), "w") as f:
        for c in out: f.write(json.dumps(c) + "\n")
    print(f"selected {len(out)} of {len(rows)} candidates ({len(done)} already fetched)")

if __name__ == "__main__":
    main()
