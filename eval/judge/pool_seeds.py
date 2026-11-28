"""Pool several judged runs of the same comparison (e.g. 3 training seeds of X vs a fixed Y).

Per item, each run's combined verdict (both judges agree, else tie) scores 1 / 0.5 / 0 for X; the item score
is the mean over runs, and the 95% CI is an item-level bootstrap of that mean (seed variation is kept inside
each item's score). Usage: .venv/bin/python eval/judge/pool_seeds.py RUN1 RUN2 RUN3
"""
import json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]


def scores(run):
    d = ROOT / "eval/judgments" / run
    key = json.loads((d / "key.json").read_text())
    X, items = key["x"], key["items"]
    pref = {}
    for j in ("judge1", "judge2"):
        for f in sorted((d / j).glob("out_*.jsonl")):
            for line in f.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                p = r["preference"]
                pref.setdefault(r["item"], []).append(items[r["item"]][j][p] if p in ("A", "B") else "tie")
    return {i: (1.0 if v[0] == v[1] == X else 0.0 if v[0] == v[1] != "tie" else 0.5) for i, v in pref.items()}


def main():
    runs = sys.argv[1:]
    per = [scores(r) for r in runs]
    ids = sorted(set.intersection(*(set(p) for p in per)))
    for r, p in zip(runs, per):
        print(f"{r}: win rate {sum(p[i] for i in ids) / len(ids):.3f}")
    m = [sum(p[i] for p in per) / len(per) for i in ids]
    rng = random.Random(0)
    bs = sorted(sum(rng.choice(m) for _ in m) / len(m) for _ in range(10000))
    print(f"pooled over {len(runs)} runs, {len(ids)} items: win rate {sum(m)/len(m):.3f}, 95% CI [{bs[250]:.3f}, {bs[9750]:.3f}]")


if __name__ == "__main__":
    main()
