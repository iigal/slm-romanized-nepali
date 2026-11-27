#!/usr/bin/env bash
# Rebuild data/train.jsonl + data/val.jsonl from the committed inputs and check they match MANIFEST.json.
#
# Inputs (committed, not regenerated): data/extra/agent_*.jsonl (LLM-agent written + reviewed; see
# RESEARCH_LOG.md for briefs and review), data/backup/generated.before_clean.jsonl (templated data as
# used up to v5), data/seed_conversations.py, and the pinned HF CSV (fetched by fetch_hf.sh).
#
# Usage: data/reproduce.sh [python]   (default: .venv/bin/python)
set -euo pipefail
cd "$(dirname "$0")"
PY=${1:-../.venv/bin/python}
./fetch_hf.sh
cp MANIFEST.json /tmp/MANIFEST.expected.$$.json 2>/dev/null || true
"$PY" gen/clean_generated.py          # backup -> data/extra/generated.jsonl + data/dpo/pairs_generated.jsonl
"$PY" build_dataset.py                # defaults are the recorded ones; see MANIFEST.json "args"
"$PY" gen/check_agents.py
if [ -f /tmp/MANIFEST.expected.$$.json ]; then
  "$PY" - /tmp/MANIFEST.expected.$$.json <<'PY'
import json, sys
exp = json.load(open(sys.argv[1])); got = json.load(open("MANIFEST.json"))
ok = exp["outputs"] == got["outputs"]
print("outputs match recorded MANIFEST.json:" , ok)
if not ok:
    for k in exp["inputs"]:
        if exp["inputs"][k] != got["inputs"].get(k): print("  input changed:", k)
    sys.exit(1)
PY
  rm -f /tmp/MANIFEST.expected.$$.json
fi
