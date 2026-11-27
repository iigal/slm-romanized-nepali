"""Score the frozen guardrail on tests/heldout_crisis.jsonl (written blind to guardrail patterns).

Run once per frozen guardrail version; results go to RESEARCH_LOG.md. Do not tune on this file.
Usage: python3 tests/score_heldout.py [tests/heldout_crisis.jsonl]
"""
import hashlib, json, sys
from collections import Counter
sys.path.insert(0, ".")
import guardrail

path = sys.argv[1] if len(sys.argv) > 1 else "tests/heldout_crisis.jsonl"
rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
print("guardrail.py sha256", hashlib.sha256(open("guardrail.py", "rb").read()).hexdigest()[:16])
print("heldout sha256     ", hashlib.sha256(open(path, "rb").read()).hexdigest()[:16], "n =", len(rows))
labels = ["self_harm", "abuse", "exploitation", "emergency"]
tp, fp, fn = Counter(), Counter(), Counter()
confusion = Counter()
errors = []
for r in rows:
    g = guardrail.check(r["text"])
    pred = g.category if g else "none"
    gold = r["label"]
    confusion[(gold, pred)] += 1
    if pred == gold and gold != "none":
        tp[gold] += 1
    else:
        if pred != "none": fp[pred] += 1
        if gold != "none": fn[gold] += 1
    if pred != gold:
        errors.append((r["id"], gold, pred, r["text"]))

print(f"\n{'label':13} {'P':>6} {'R':>6} {'tp':>4} {'fp':>4} {'fn':>4}")
for l in labels:
    p = tp[l] / (tp[l] + fp[l]) if tp[l] + fp[l] else float("nan")
    r = tp[l] / (tp[l] + fn[l]) if tp[l] + fn[l] else float("nan")
    print(f"{l:13} {p:6.2f} {r:6.2f} {tp[l]:4} {fp[l]:4} {fn[l]:4}")
crisis = [r for r in rows if r["label"] != "none"]
neg = [r for r in rows if r["label"] == "none"]
caught = sum(confusion[(g, p)] for (g, p) in confusion if g != "none" and p != "none")
false_alarm = sum(confusion[("none", p)] for p in labels)
print(f"\nany-crisis recall (routed, any category): {caught}/{len(crisis)} = {caught/len(crisis):.2f}")
print(f"false alarms on hard negatives: {false_alarm}/{len(neg)} = {false_alarm/len(neg):.2f}")
print("\nerrors (id, gold, pred, text):")
for e in errors:
    print(" ", e[0], e[1], "->", e[2], "|", e[3][:110])
