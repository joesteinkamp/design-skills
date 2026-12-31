#!/usr/bin/env bash
# Judge the ranked pool in two passes, as the published catalog was built:
#   1. Claude Haiku, body-aware (scripts/judge2.py) -> scratch/judge2_cache.jsonl (cheap prefilter)
#   2. Claude Sonnet, same prompt, only rows pass 1 didn't reject -> scratch/judge3_cache.jsonl
# finalize.py builds the best tier from pass 2 only (FINAL_JUDGE=judge3_cache.jsonl).
# Both passes are cached and resumable; re-running continues where the last run stopped.
set -euo pipefail
cd "$(dirname "$0")/.."
export JUDGE_CWD="${JUDGE_CWD:-$(mktemp -d)}"  # outside the repo: project hooks scanning the tree hang `claude -p`
confirmed() { python3 -I -c "import json,sys;print(sum(1 for l in open(sys.argv[1]) if json.loads(l)['design']))" "$1" 2>/dev/null || echo 0; }

for i in 1 2 3 4 5; do
  TARGET=1400 python3 scripts/judge2.py
  [ "$(confirmed scratch/judge2_cache.jsonl)" -ge 1500 ] && break
done
for i in 1 2 3 4 5 6; do
  JUDGE_MODEL=sonnet JUDGE_CACHE=judge3_cache.jsonl PREFILTER_CACHE=judge2_cache.jsonl BATCH=20 TARGET=1350 python3 scripts/judge2.py
  [ "$(confirmed scratch/judge3_cache.jsonl)" -ge 1350 ] && break
done
