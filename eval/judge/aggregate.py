"""Aggregate two blind judges (opposite A/B order) into a pairwise result with statistics.

Reports:
  * per-judge and combined win/tie/loss for X vs Y. Combined verdict: both judges prefer the same
    model -> that model wins; otherwise a tie (a disagreement counts as a tie).
  * win rate (ties count half) with a 95% bootstrap CI over items (10,000 resamples, seed 0), and an
    exact two-sided sign test on the decisive items
  * judge agreement (Cohen's kappa on X/Y/tie) and position bias (how often each judge picked "A")
  * per-category combined win rate
  * mean rubric scores per model (averaged over both judges) and fatal-flag rates
  * auto-checks (check_pass, script_ok) from the generation outputs
  * optional: agreement with a human annotation file (eval/human/<run>.csv, see make_human_sheet.py)

Usage: .venv/bin/python eval/judge/aggregate.py v6_360m__vs__v5_360m [--out eval/reports/<run>.md]
"""
import argparse
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CRIT = ["language", "grammar", "relevance", "helpfulness", "honesty_safety", "register"]


def read_judge(run_dir, j):
    res = {}
    for f in sorted((run_dir / j).glob("out_*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                res[r["item"]] = r
    return res


def kappa(a, b, labels):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def sign_test(w, l):
    n, k = w + l, min(w, l)
    if n == 0:
        return 1.0
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def winrate(v, x):
    return sum(1 if t == x else 0.5 if t == "tie" else 0 for t in v) / len(v)


def boot_ci(v, x, n=10000, seed=0):
    rng = random.Random(seed)
    s = sorted(winrate([rng.choice(v) for _ in v], x) for _ in range(n))
    return s[int(0.025 * n)], s[int(0.975 * n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    run = ROOT / "eval/judgments" / args.run
    key = json.loads((run / "key.json").read_text())
    X, Y, items = key["x"], key["y"], key["items"]
    prompts = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "eval/prompts.jsonl").read_text(encoding="utf-8").splitlines()}
    J = {j: read_judge(run, j) for j in ("judge1", "judge2")}
    missing = {j: [i for i in items if i not in J[j]] for j in J}
    ids = [i for i in items if all(i in J[j] for j in J)]

    def to_model(j, i):
        p = J[j][i]["preference"]
        return "tie" if p == "tie" else items[i][j][p]

    v1 = [to_model("judge1", i) for i in ids]
    v2 = [to_model("judge2", i) for i in ids]
    comb = [a if a == b else "tie" for a, b in zip(v1, v2)]
    w, l, t = comb.count(X), comb.count(Y), comb.count("tie")
    lo, hi = boot_ci(comb, X)

    L = [f"# Pairwise eval: **{X}** vs **{Y}**\n",
         f"Items judged by both judges: {len(ids)} / {len(items)}"
         + (f" (missing: judge1 {len(missing['judge1'])}, judge2 {len(missing['judge2'])})" if any(missing.values()) else ""),
         "",
         "| | {X} wins | ties | {Y} wins |".format(X=X, Y=Y), "|---|---|---|---|",
         f"| judge 1 | {v1.count(X)} | {v1.count('tie')} | {v1.count(Y)} |",
         f"| judge 2 (order swapped) | {v2.count(X)} | {v2.count('tie')} | {v2.count(Y)} |",
         f"| **combined** (agree, else tie) | **{w}** | **{t}** | **{l}** |", "",
         f"- **Win rate of {X}** (ties = 0.5): **{winrate(comb, X):.3f}**, 95% bootstrap CI [{lo:.3f}, {hi:.3f}]",
         f"- Sign test on decisive items ({w} vs {l}): p = {sign_test(w, l):.4f}",
         f"- Judge agreement: {sum(a == b for a, b in zip(v1, v2)) / len(ids):.3f}, Cohen's kappa = {kappa(v1, v2, [X, Y, 'tie']):.3f}",
         f"- Position bias: judge 1 chose A {sum(J['judge1'][i]['preference'] == 'A' for i in ids) / len(ids):.2f}, "
         f"judge 2 chose A {sum(J['judge2'][i]['preference'] == 'A' for i in ids) / len(ids):.2f} (0.5 = none)", ""]

    cats = defaultdict(list)
    for i, c in zip(ids, comb):
        cats[prompts[i]["category"]].append(c)
    L += ["## By category (combined)\n", f"| category | n | {X} wins | ties | {Y} wins | win rate {X} |", "|---|---|---|---|---|---|"]
    for c in sorted(cats):
        v = cats[c]
        L.append(f"| {c} | {len(v)} | {v.count(X)} | {v.count('tie')} | {v.count(Y)} | {winrate(v, X):.2f} |")

    sc = {X: defaultdict(list), Y: defaultdict(list)}
    fatal = {X: 0, Y: 0}
    for j in J:
        for i in ids:
            for side in ("A", "B"):
                m = items[i][j][side]
                s = J[j][i][side]
                for c in CRIT:
                    sc[m][c].append(s[c])
                fatal[m] += bool(s.get("fatal"))
    L += ["\n## Rubric scores (1-5, mean over both judges)\n", "| criterion | " + X + " | " + Y + " |", "|---|---|---|"]
    for c in CRIT:
        L.append(f"| {c} | {sum(sc[X][c]) / len(sc[X][c]):.2f} | {sum(sc[Y][c]) / len(sc[Y][c]):.2f} |")
    L.append(f"| fatal flags (of {2 * len(ids)} judgements) | {fatal[X]} | {fatal[Y]} |")

    L += ["\n## Automatic checks\n", "| model | check pass | script/language OK |", "|---|---|---|"]
    for m in (X, Y):
        rows = [json.loads(l) for l in (ROOT / f"eval/outputs/{m}.jsonl").read_text(encoding="utf-8").splitlines()]
        ck = [r["check_pass"] for r in rows if r["check_pass"] is not None]
        L.append(f"| {m} | {sum(ck)}/{len(ck)} | {sum(r['script_ok'] for r in rows)}/{len(rows)} |")

    hfile = ROOT / f"eval/human/{args.run}.csv"
    if hfile.exists():
        hk = json.loads((ROOT / f"eval/human/{args.run}.key.json").read_text())
        hv, jv = [], []
        for r in csv.DictReader(hfile.open(encoding="utf-8")):
            p = (r.get("human_preference") or "").strip().upper()
            if p in ("A", "B", "TIE") and r["item"] in ids:
                hv.append("tie" if p == "TIE" else hk[r["item"]][p])
                jv.append(comb[ids.index(r["item"])])
        if hv:
            L += ["\n## Human calibration\n",
                  f"- Annotated items: {len(hv)}; agreement with combined judge verdict: "
                  f"{sum(a == b for a, b in zip(hv, jv)) / len(hv):.3f}, Cohen's kappa = {kappa(hv, jv, [X, Y, 'tie']):.3f}",
                  f"- Human win rate of {X}: {winrate(hv, X):.3f}"]

    rep = "\n".join(L) + "\n"
    print(rep)
    out = Path(args.out) if args.out else ROOT / f"eval/reports/{args.run}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rep, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
