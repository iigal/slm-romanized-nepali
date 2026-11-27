"""Build train/val JSONL (chat "messages" format) from the seed conversations.

Augmentations:
  * greeting openers prepended to conversations
  * pairs of conversations chained into longer multi-turn chats (teaches using history)
  * extra user-supplied data in data/extra/*.jsonl ({"messages": [...]} per line) is merged in

  * data/hf/english_nepali.csv (HF: nirajandhakal/Devnagari-Romanized-Pair) -> translation /
    transliteration chat examples (English -> Romanized, Devanagari -> Romanized)

  * the system prompt is added to --extra-sys-prob (default 0.8) of data/extra/ conversations that have
    none, so training matches eval/serving (which always send it) while staying robust without it

Every output row carries a "source" tag (seed / extra:<file> / hf); train.py ignores it.
Writes data/MANIFEST.json: args, sha256 of every input and output, per-source counts, environment.
The build is deterministic for a given --seed and identical inputs.

Usage: python data/build_dataset.py [--copies 3] [--seed 0] [--max-chars 400] [--gen-max 1200] [--extra-sys-prob 0.8]
"""
import argparse
import csv
import hashlib
import json
import platform
import random
import sys
from collections import Counter
from pathlib import Path

from seed_conversations import CONVERSATIONS, GREETING_REPLIES, GREETING_VARIANTS, SYSTEM_PROMPT

HERE = Path(__file__).parent


def to_messages(conv, with_system=True):
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}] if with_system else []
    msgs += [{"role": r, "content": t} for r, t in conv]
    return msgs


def _norm(t):
    return t.strip().lower().rstrip("?.!")


def _eval_prompts():
    """Held-out eval user turns that must never appear in training.

    Legacy eval: the scored (last) user turn of each eval_model.py CASES item, parsed with ast so a
    missing torch cannot silently disable the filter. v2 eval (eval/prompts.jsonl, if present):
    every user turn of at least 12 characters.
    """
    import ast
    src = (HERE.parent / "eval_model.py").read_text(encoding="utf-8")
    node = next(n for n in ast.parse(src).body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CASES")
    evals = {_norm(users[-1]) for _, users, _ in ast.literal_eval(node.value)}
    v2 = HERE.parent / "eval" / "prompts.jsonl"
    if v2.exists():
        for line in v2.read_text(encoding="utf-8").splitlines():
            if line.strip():
                evals |= {_norm(u) for u in json.loads(line)["turns"] if len(_norm(u)) >= 12}
    assert evals, "no eval prompts loaded"
    return evals


def _round_robin(rows, n, rng):
    """Take n rows spread evenly over categories (keeps variety when subsampling)."""
    by_cat = {}
    for r in rows:
        by_cat.setdefault(r.get("category", "?"), []).append(r)
    pools = list(by_cat.values())
    for pool in pools:
        rng.shuffle(pool)
    out = []
    while len(out) < n and any(pools):
        for pool in pools:
            if pool and len(out) < n:
                out.append(pool.pop())
    return out


def load_extra(rng, gen_max):
    """Merge data/extra/*.jsonl, dropping any conversation that contains a held-out eval prompt.

    generated.jsonl (older templated data) is capped at gen_max conversations so the reviewed
    agent-written data dominates the mix.
    """
    evals = _eval_prompts()
    out, dropped = [], 0
    for f in sorted((HERE / "extra").glob("*.jsonl")):
        rows = []
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if any(m["role"] == "user" and _norm(m["content"]) in evals for m in row["messages"]):
                dropped += 1
                continue
            rows.append(row)
        if f.name == "generated.jsonl" and gen_max >= 0 and len(rows) > gen_max:
            print(f"(using {gen_max} of {len(rows)} conversations from {f.name})")
            rows = _round_robin(rows, gen_max, rng)
        out += [("extra:" + f.stem, r["messages"]) for r in rows]
    if dropped:
        print(f"(dropped {dropped} extra conversations containing held-out eval prompts)")
    return out


EN2ROM_PROMPTS = [
    "Yo English lai Romanized Nepali ma bhana: {x}",
    "Translate to Romanized Nepali: {x}",
    "Nepali ma kasari bhanne? \"{x}\"",
    "Please translate this into Nepali (English letters): {x}",
    "{x}\n\nYesko Nepali ke hunchha?",
]
DEV2ROM_PROMPTS = [
    "Yo Nepali lai English akshar ma lekhi deu: {x}",
    "Romanized ma lekha: {x}",
    "{x}\n\nYo lai Roman Nepali ma lekhnus.",
]


def load_hf_pairs(rng, max_chars):
    """Turn English/Devanagari/Romanized sentence pairs into single-turn chat examples."""
    path = HERE / "hf" / "english_nepali.csv"
    if not path.exists():
        return [], []
    rows = []
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            en, dev, rom = (r.get(k, "").strip() for k in ("English", "Nepali Translation", "Nepali Romanized"))
            if en and rom and len(rom) <= max_chars and len(en) <= max_chars:
                rows.append((en, dev, rom))
    rng.shuffle(rows)
    n_val = max(10, len(rows) // 20)
    out = {"train": [], "val": []}
    for i, (en, dev, rom) in enumerate(rows):
        split = "val" if i < n_val else "train"
        samples = [("user", rng.choice(EN2ROM_PROMPTS).format(x=en))]
        out[split].append(to_messages(samples + [("assistant", rom)], with_system=rng.random() < 0.7))
        if dev and rng.random() < 0.5:
            samples = [("user", rng.choice(DEV2ROM_PROMPTS).format(x=dev))]
            out[split].append(to_messages(samples + [("assistant", rom)], with_system=rng.random() < 0.7))
    return out["train"], out["val"]


def add_system(msgs, rng, prob):
    if msgs and msgs[0]["role"] == "system":
        return msgs
    return [{"role": "system", "content": SYSTEM_PROMPT}] + msgs if rng.random() < prob else msgs


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_manifest(args, outputs):
    """Record everything needed to reproduce and describe this build."""
    inputs = sorted((HERE / "extra").glob("*.jsonl")) + [HERE / "hf" / "english_nepali.csv",
              HERE / "seed_conversations.py", HERE / "build_dataset.py", HERE.parent / "eval_model.py",
              HERE.parent / "eval" / "prompts.jsonl"]
    def stats(rows):
        c = Counter(src for src, _ in rows)
        return {"conversations": len(rows),
                "messages": sum(len(m) for _, m in rows),
                "with_system_prompt": sum(bool(m) and m[0]["role"] == "system" for _, m in rows),
                "by_source": dict(sorted(c.items()))}
    manifest = {
        "args": vars(args),
        "inputs": {str(p.relative_to(HERE.parent)): _sha(p) for p in inputs if p.exists()},
        "hf_dataset": {"repo": "nirajandhakal/Devnagari-Romanized-Pair",
                       "revision": "e4a16f9fda4b3a6cc53a776e3dcad4111b4f7c9e",
                       "file": "English-Nepali Text.csv", "license": "apache-2.0"},
        "outputs": {f"data/{k}.jsonl": _sha(HERE / f"{k}.jsonl") for k in outputs},
        "stats": {k: stats(v) for k, v in outputs.items()},
        "environment": {"python": sys.version.split()[0], "platform": platform.platform()},
    }
    (HERE / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote manifest -> {HERE / 'MANIFEST.json'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--copies", type=int, default=3, help="augmented samples per seed conversation")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-chars", type=int, default=400, help="drop HF pairs longer than this")
    ap.add_argument("--hf-max", type=int, default=700, help="cap on HF translation examples (keeps chat dominant)")
    ap.add_argument("--gen-max", type=int, default=1200,
                    help="cap on data/extra/generated.jsonl conversations (-1 = all)")
    ap.add_argument("--extra-sys-prob", type=float, default=0.8,
                    help="probability of adding the system prompt to a data/extra conversation without one")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    sys_rng = random.Random(args.seed + 1)  # separate stream so this option doesn't reshuffle everything else

    convs = list(CONVERSATIONS)
    rng.shuffle(convs)
    n_val = max(4, len(convs) // 12)
    val_convs, train_convs = convs[:n_val], convs[n_val:]

    train = []
    for conv in train_convs:
        train.append(("seed", to_messages(conv)))
        for _ in range(args.copies):
            kind = rng.random()
            if kind < 0.35 and conv[0][1] not in GREETING_VARIANTS:
                # greeting first, then the real topic
                g = [("user", rng.choice(GREETING_VARIANTS)), ("assistant", rng.choice(GREETING_REPLIES))]
                train.append(("seed", to_messages(g + conv)))
            elif kind < 0.8:
                # chain with another conversation -> longer history
                other = rng.choice(train_convs)
                train.append(("seed", to_messages(conv + other)))
            else:
                train.append(("seed", to_messages(conv, with_system=False)))

    extra = load_extra(rng, args.gen_max)
    extra = [(src, add_system(msgs, sys_rng, args.extra_sys_prob)) for src, msgs in extra]
    rng.shuffle(extra)
    n_xval = len(extra) // 25            # hold out 4% of extra data for validation
    extra_val, extra = extra[:n_xval], extra[n_xval:]
    train += extra
    hf_train, hf_val = load_hf_pairs(rng, args.max_chars)
    hf_train = [("hf", m) for m in hf_train[: args.hf_max]]
    hf_val = [("hf", m) for m in hf_val]
    train += hf_train
    rng.shuffle(train)
    val = [("seed", to_messages(c)) for c in val_convs] + hf_val + extra_val

    outputs = {}
    for name, rows in (("train", train), ("val", val)):
        path = HERE / f"{name}.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for src, msgs in rows:
                f.write(json.dumps({"source": src, "messages": msgs}, ensure_ascii=False) + "\n")
        outputs[name] = rows
        print(f"wrote {len(rows):4d} conversations -> {path}")
    write_manifest(args, outputs)
    print(f"(included {len(hf_train)} train / {len(hf_val)} val examples from the HF sentence pairs)")
    if extra:
        print(f"(included {len(extra)} conversations from data/extra/)")


if __name__ == "__main__":
    main()
