"""Export a blind, stratified sample of a pairwise run for a native-speaker annotator.

Writes eval/human/<run>.csv (columns: item, category, conversation_A, conversation_B,
human_preference [A/B/TIE, filled by the annotator], notes) and eval/human/<run>.key.json (A/B ->
model, never shown to the annotator). A/B order is drawn independently of the judges' order.

Usage: .venv/bin/python eval/judge/make_human_sheet.py v6_360m__vs__v5_360m [--n 100] [--seed 1]
"""
import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fmt(turns):
    return "\n".join(f"U: {t['user']}\nBOT: {t['reply']}" for t in turns)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    key = json.loads((ROOT / f"eval/judgments/{args.run}/key.json").read_text())
    X, Y = key["x"], key["y"]
    out = {m: {r["id"]: r for r in map(json.loads, (ROOT / f"eval/outputs/{m}.jsonl").read_text(encoding="utf-8").splitlines())}
           for m in (X, Y)}
    by_cat = defaultdict(list)
    for i in key["items"]:
        by_cat[out[X][i]["category"]].append(i)
    rng = random.Random(args.seed)
    pools = [rng.sample(v, len(v)) for _, v in sorted(by_cat.items())]
    pick = []
    while len(pick) < args.n and any(pools):  # round-robin over categories
        for p in pools:
            if p and len(pick) < args.n:
                pick.append(p.pop())
    hk = {}
    d = ROOT / "eval/human"
    d.mkdir(parents=True, exist_ok=True)
    with (d / f"{args.run}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "category", "conversation_A", "conversation_B", "human_preference", "notes"])
        for i in pick:
            a, b = (X, Y) if rng.random() < 0.5 else (Y, X)
            hk[i] = {"A": a, "B": b}
            w.writerow([i, out[X][i]["category"], fmt(out[a][i]["turns"]), fmt(out[b][i]["turns"]), "", ""])
    (d / f"{args.run}.key.json").write_text(json.dumps(hk, indent=1) + "\n")
    print(f"wrote {len(pick)} items -> {d / (args.run + '.csv')} (fill human_preference with A, B or TIE)")


if __name__ == "__main__":
    main()
