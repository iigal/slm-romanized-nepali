"""Generate a checkpoint's replies to every item of eval/prompts.jsonl (deterministic greedy decoding).

For each item the model answers each user turn in sequence, seeing its own earlier replies.
Output: eval/outputs/<name>.jsonl (one item per line) + eval/outputs/<name>.meta.json (checkpoint hash,
decoding settings, environment, eval-set hash). Automatic checks are added per item:
  * check_pass  - the item's `check` on the final reply, or null if none. Values match case-insensitively
                  as whole tokens (not inside a longer word or number: "7" does not match "17", "char"
                  does not match "charge")
  * script_ok   - no Devanagari in any reply and no reply that looks like plain English

Usage:
  .venv/bin/python eval/generate.py checkpoints/smollm2-360m-nepali --name v5_360m
  .venv/bin/python eval/generate.py checkpoints/smollm2-360m-nepali --name v5_360m_int8 --int8
"""
import argparse
import hashlib
import json
import platform
import re
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
from eval_model import DEVANAGARI, looks_english  # noqa: E402
from seed_conversations import SYSTEM_PROMPT  # noqa: E402
import pipeline  # noqa: E402
from engine import end_of_turn_ids  # noqa: E402

DECODING = {"max_new_tokens": 160, "do_sample": False, "repetition_penalty": 1.15}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def has(text, value):
    return re.search(r"(?<![\w])" + re.escape(value.lower()) + r"(?![\w])", text.lower()) is not None


def check(item, last):
    c = item.get("check")
    if not c:
        return None
    hits = [has(last, v) for v in c["values"]]
    return all(hits) if c["type"] == "contains_all" else any(hits)


@torch.no_grad()
def reply(model, tok, msgs):
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    enc = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
    out = model.generate(**enc, **DECODING, pad_token_id=tok.pad_token_id, eos_token_id=end_of_turn_ids(tok))
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--name", required=True, help="output name, e.g. v5_360m")
    ap.add_argument("--int8", action="store_true", help="load with engine.load_int8_model (CPU serving recipe)")
    ap.add_argument("--prompts", default=str(ROOT / "eval/prompts.jsonl"))
    ap.add_argument("--pipeline", action="store_true",
                    help="route each user turn through pipeline.route (guardrail -> calculator) like server.py")
    args = ap.parse_args()

    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(args.model)
    if args.int8:
        from engine import load_int8_model
        model = load_int8_model(args.model, tok)
        device = "cpu"
    else:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.float32).to(device)
    model.eval()

    items = [json.loads(l) for l in Path(args.prompts).read_text(encoding="utf-8").splitlines() if l.strip()]
    outdir = ROOT / "eval/outputs"
    outdir.mkdir(parents=True, exist_ok=True)
    out_path = outdir / f"{args.name}.jsonl"
    t0 = time.time()
    n_check = n_pass = n_script_bad = 0
    with out_path.open("w", encoding="utf-8") as f:
        for k, it in enumerate(items, 1):
            msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
            turns = []
            for u in it["turns"]:
                msgs.append({"role": "user", "content": u})
                source, r = pipeline.route(u) if args.pipeline else (None, None)
                if not source:
                    r = reply(model, tok, msgs)
                msgs.append({"role": "assistant", "content": r})
                turns.append({"user": u, "reply": r, **({"source": source} if source else {})})
            cp = check(it, turns[-1]["reply"])
            script_ok = not any(DEVANAGARI.search(t["reply"]) or looks_english(t["reply"]) for t in turns)
            n_check += cp is not None
            n_pass += bool(cp)
            n_script_bad += not script_ok
            f.write(json.dumps({"id": it["id"], "category": it["category"], "turns": turns,
                                "check_pass": cp, "script_ok": script_ok}, ensure_ascii=False) + "\n")
            if k % 10 == 0:
                print(f"{k}/{len(items)} items, {time.time() - t0:.0f}s", flush=True)

    weights = next((p for p in (Path(args.model) / "model.safetensors", Path(args.model) / "pytorch_model.bin") if p.exists()), None)
    meta = {
        "name": args.name, "checkpoint": args.model, "int8": args.int8, "pipeline": args.pipeline,
        "checkpoint_sha256": sha256(weights) if weights else None,
        "eval_set_sha256": sha256(args.prompts), "system_prompt": SYSTEM_PROMPT, "decoding": DECODING,
        "device": device, "torch": torch.__version__, "python": sys.version.split()[0], "platform": platform.platform(),
        "seconds": round(time.time() - t0, 1), "items": len(items),
        "auto_check": f"{n_pass}/{n_check}", "script_bad_items": n_script_bad,
    }
    (outdir / f"{args.name}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
