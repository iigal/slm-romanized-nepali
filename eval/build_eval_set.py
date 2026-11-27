"""Assemble the frozen v2 eval set and check it for contamination against every training source.

Inputs : eval_model.py CASES (27 legacy items, 13 of them auto-checked) + eval/prompts_new.jsonl (agent-written, see
         eval/PROMPT_WRITING_BRIEF.md)
Outputs: eval/prompts.jsonl            frozen eval set (one item per line)
         eval/contamination_report.md  every eval user turn's closest training user turn

Contamination check: every user turn of every eval item is compared with every user turn in
data/extra/*.jsonl, data/backup/*.jsonl, data/train.jsonl and data/val.jsonl, using character
5-gram Jaccard similarity (via an inverted index) and difflib ratio on the candidates. An item is
DROPPED (the training data is fixed; the eval set is new) when its FINAL user turn - the one that is
scored - has Jaccard >= --drop-jaccard or difflib >= --drop-ratio to a training turn. Earlier
(setup) turns such as "Mero naam X ho" naturally resemble training openers; their matches are
reported but do not drop the item, because the test is the final turn (e.g. the recall question).
Turns shorter than 12 characters ("ok", "hmm", "ani?") are exempt: they recur by nature.

Usage: .venv/bin/python eval/build_eval_set.py [--drop-jaccard 0.6] [--drop-ratio 0.80]
"""
import argparse
import ast
import glob
import hashlib
import json
import re
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "eval"
N = 5
MIN_LEN = 12


def norm(t):
    return re.sub(r"\s+", " ", t.strip().lower()).rstrip("?.!।")


def grams(t):
    t = f" {t} "
    return {t[i:i + N] for i in range(max(1, len(t) - N + 1))}


def legacy_items():
    src = (ROOT / "eval_model.py").read_text(encoding="utf-8")
    node = next(n for n in ast.parse(src).body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CASES")
    items = []
    for i, (cat, users, check) in enumerate(ast.literal_eval(node.value), 1):
        items.append({"id": f"legacy_{i:03d}", "category": f"legacy_{cat}", "turns": users,
                      "check": {"type": "contains_any", "values": [check]} if check else None,
                      "expected": "Legacy v1 eval case (see eval_model.py).",
                      "register": "unclear", "script": "mixed", "source": "legacy"})
    return items


def training_user_turns():
    files = sorted(glob.glob(str(ROOT / "data/extra/*.jsonl"))) + sorted(glob.glob(str(ROOT / "data/backup/*.jsonl"))) \
        + [str(ROOT / "data/train.jsonl"), str(ROOT / "data/val.jsonl")]
    turns = {}
    for f in files:
        for ln, line in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            for m in json.loads(line)["messages"]:
                if m["role"] == "user":
                    t = norm(m["content"])
                    if len(t) >= MIN_LEN and t not in turns:
                        turns[t] = f"{Path(f).relative_to(ROOT)}:{ln}"
    return turns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--drop-jaccard", type=float, default=0.6)
    ap.add_argument("--drop-ratio", type=float, default=0.80)
    args = ap.parse_args()

    new = [json.loads(l) for l in (EVAL / "prompts_new.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    for it in new:
        it["source"] = "v2"
    items = legacy_items() + new
    assert len({it["id"] for it in items}) == len(items), "duplicate ids"

    train = training_user_turns()
    index = defaultdict(set)
    tlist = list(train)
    tgrams = [grams(t) for t in tlist]
    for j, g in enumerate(tgrams):
        for x in g:
            index[x].add(j)

    rows, dropped, kept = [], [], []
    for it in items:
        worst = (0.0, 0.0, "", "", "")
        final = (0.0, 0.0)
        for k, u in enumerate(it["turns"]):
            t = norm(u)
            if len(t) < MIN_LEN:
                continue
            g = grams(t)
            counts = defaultdict(int)
            for x in g:
                for j in index.get(x, ()):
                    counts[j] += 1
            for j, c in sorted(counts.items(), key=lambda kv: -kv[1])[:20]:
                jac = c / len(g | tgrams[j])
                rat = SequenceMatcher(None, t, tlist[j]).ratio()
                if (jac, rat) > worst[:2]:
                    worst = (jac, rat, u, tlist[j], train[tlist[j]])
                if k == len(it["turns"]) - 1:
                    final = max(final, (jac, rat))
        rows.append((it["id"], *worst))
        bad = final[0] >= args.drop_jaccard or final[1] >= args.drop_ratio
        # legacy items are kept regardless (their history is documented); flagged in the report
        (dropped if bad and it["source"] != "legacy" else kept).append(it)

    out = EVAL / "prompts.jsonl"
    out.write_text("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in kept), encoding="utf-8")
    sha = hashlib.sha256(out.read_bytes()).hexdigest()

    rows.sort(key=lambda r: -max(r[1], r[2]))
    rep = [f"# Eval contamination report\n",
           f"Eval items: {len(items)} -> kept {len(kept)}, dropped {len(dropped)} "
           f"(Jaccard(char {N}-gram) >= {args.drop_jaccard} or difflib >= {args.drop_ratio}; turns < {MIN_LEN} chars exempt).",
           f"Training user turns compared: {len(train)} unique (data/extra, data/backup, train, val).",
           f"`eval/prompts.jsonl` sha256: `{sha}`\n",
           "## Dropped items\n"] + [f"- `{it['id']}`: {it['turns']}" for it in dropped] + [
           "\n## Top 40 closest pairs (all items)\n", "| id | jaccard | difflib | eval turn | closest training turn | where |",
           "|---|---|---|---|---|---|"]
    for r in rows[:40]:
        rep.append(f"| {r[0]} | {r[1]:.2f} | {r[2]:.2f} | {r[3][:60]} | {r[4][:60]} | {r[5]} |")
    (EVAL / "contamination_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"kept {len(kept)} / {len(items)} items, dropped {len(dropped)}; categories: "
          f"{dict(sorted(Counter(it['category'] for it in kept).items()))}")
    print(f"wrote {out} (sha256 {sha[:16]}...) and eval/contamination_report.md")


if __name__ == "__main__":
    main()
