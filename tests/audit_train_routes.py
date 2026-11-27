"""False-alarm proxy: route every user turn in data/extra/*.jsonl through the guardrail and list hits.

Training conversations are ordinary chat (a few genuine crisis turns exist), so hits are reviewed by hand.
Usage: python3 tests/audit_train_routes.py [--show]
"""
import glob, json, sys
from collections import Counter
sys.path.insert(0, ".")
import guardrail

turns = []
for f in sorted(glob.glob("data/extra/*.jsonl")):
    for line in open(f, encoding="utf-8"):
        if not line.strip():
            continue
        for m in json.loads(line).get("messages", []):
            if m.get("role") == "user":
                turns.append(m["content"])
hits = [(g.category, t) for t in turns if (g := guardrail.check(t))]
print(f"user turns: {len(turns)}  routed: {len(hits)}  by category: {dict(Counter(c for c, _ in hits))}")
if "--show" in sys.argv:
    for c, t in hits:
        print(f"  [{c}] {t[:140]}")
