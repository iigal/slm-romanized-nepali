"""Write data/extra/generated.jsonl from handwritten + template conversations.

Usage: python data/gen/build_generated.py [--seed 0] [--hand-copies 3] [--chain-prob 0.15]
"""
import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from handwritten import all_conversations  # noqa: E402
from handwritten2 import all_more  # noqa: E402
from seed_conversations import SYSTEM_PROMPT  # noqa: E402
from templates import GREETS_A, GREETS_U, generate, smsify  # noqa: E402
from intents import INTENTS  # noqa: E402

sys.path.insert(0, str(HERE.parent.parent))
from eval_model import CASES  # noqa: E402

# Never train on the exact held-out eval prompts (keeps eval_model.py honest).
EVAL_PROMPTS = {users[-1].strip().lower().rstrip("?.!") for _, users, _ in CASES}  # the scored question


def is_eval_prompt(text):
    return text.strip().lower().rstrip("?.!") in EVAL_PROMPTS


def intent_samples(rng, per_intent):
    out = []
    for name, it in INTENTS.items():
        phrasings = [u for u in it["u"] if not is_eval_prompt(u)]
        for _ in range(per_intent):
            u = rng.choice(phrasings)
            if rng.random() < 0.3:
                u = smsify(u, rng)
            turns = [u, rng.choice(it["a"])]
            if rng.random() < 0.2:
                turns = [rng.choice(GREETS_U), rng.choice(GREETS_A)] + turns
            out.append(("intent_" + name, turns))
    return out


def to_msgs(turns, rng):
    assert len(turns) % 2 == 0, turns
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}] if rng.random() < 0.8 else []
    for i, t in enumerate(turns):
        msgs.append({"role": "user" if i % 2 == 0 else "assistant", "content": t})
    return msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--hand-copies", type=int, default=4)
    ap.add_argument("--chain-prob", type=float, default=0.15)
    ap.add_argument("--per-intent", type=int, default=25)
    args = ap.parse_args()
    rng = random.Random(args.seed)

    convs = []
    for cat, turns in list(all_conversations()) + list(all_more()):
        convs.append((cat, turns))
        for _ in range(args.hand_copies - 1):  # extra copies with SMS-style user typing
            convs.append((cat, [smsify(t, rng) if i % 2 == 0 and rng.random() < 0.5 else t for i, t in enumerate(turns)]))
    convs += generate(rng)
    convs += intent_samples(rng, args.per_intent)

    # drop any conversation whose user turn is verbatim an eval prompt
    before = len(convs)
    convs = [(c, t) for c, t in convs if not any(is_eval_prompt(u) for u in t[0::2])]
    print(f"dropped {before - len(convs)} conversations that contained held-out eval prompts")

    # chain some short conversations into longer sessions (2-3 topics)
    out = []
    for cat, turns in convs:
        if rng.random() < args.chain_prob:
            extra = rng.choice(convs)[1]
            out.append(("chained", turns + extra))
        else:
            out.append((cat, turns))
    rng.shuffle(out)

    dest = HERE.parent / "extra" / "generated.jsonl"
    dest.parent.mkdir(exist_ok=True)
    with dest.open("w", encoding="utf-8") as f:
        for cat, turns in out:
            f.write(json.dumps({"category": cat, "messages": to_msgs(turns, rng)}, ensure_ascii=False) + "\n")
    print(f"wrote {len(out)} conversations -> {dest}")
    for cat, n in sorted(Counter(c for c, _ in out).items(), key=lambda x: -x[1]):
        print(f"  {cat:16s} {n}")


if __name__ == "__main__":
    main()
