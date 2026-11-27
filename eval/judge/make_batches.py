"""Build blind pairwise judge batches for model X vs model Y.

Two judges see every item, with opposite A/B order: judge 1 gets a seeded random order per item and
judge 2 gets it swapped. This controls for position bias and lets us measure it. The mapping is
written to key.json, which judges never see.

Output: eval/judgments/<X>__vs__<Y>/
          key.json                         {item: {"judge1": {"A": X|Y, "B": ...}, "judge2": {...}}}
          judge1/batch_NN.jsonl, judge2/batch_NN.jsonl   (inputs for the judges)
          judge1/out_NN.jsonl,  judge2/out_NN.jsonl      (written by the judges)

Usage: .venv/bin/python eval/judge/make_batches.py v6_360m v5_360m [--batch-size 30] [--seed 0]
"""
import argparse
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    return {r["id"]: r for r in map(json.loads, (ROOT / f"eval/outputs/{name}.jsonl").read_text(encoding="utf-8").splitlines())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("x")
    ap.add_argument("y")
    ap.add_argument("--batch-size", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    X, Y = load(args.x), load(args.y)
    items = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "eval/prompts.jsonl").read_text(encoding="utf-8").splitlines()}
    ids = [i for i in items if i in X and i in Y]
    missing = [i for i in items if i not in ids]
    assert not missing, f"outputs missing for {missing[:5]}..."

    rng = random.Random(args.seed)
    out = ROOT / f"eval/judgments/{args.x}__vs__{args.y}"
    key = {}
    for j in ("judge1", "judge2"):
        (out / j).mkdir(parents=True, exist_ok=True)
    order = ids[:]
    rng.shuffle(order)  # mix categories inside each batch
    for i in order:
        first = rng.random() < 0.5
        a, b = (args.x, args.y) if first else (args.y, args.x)
        key[i] = {"judge1": {"A": a, "B": b}, "judge2": {"A": b, "B": a}}
    for j in ("judge1", "judge2"):
        for n in range(0, len(order), args.batch_size):
            lines = []
            for i in order[n:n + args.batch_size]:
                m = key[i][j]
                src = {args.x: X, args.y: Y}
                lines.append(json.dumps({"item": i, "category": items[i]["category"], "expected": items[i]["expected"],
                                         "A": src[m["A"]][i]["turns"], "B": src[m["B"]][i]["turns"]}, ensure_ascii=False))
            (out / j / f"batch_{n // args.batch_size:02d}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "key.json").write_text(json.dumps({"x": args.x, "y": args.y, "seed": args.seed, "items": key}, indent=1) + "\n",
                                  encoding="utf-8")
    nb = (len(order) + args.batch_size - 1) // args.batch_size
    print(f"{len(order)} items -> {nb} batches per judge in {out}")


if __name__ == "__main__":
    main()
