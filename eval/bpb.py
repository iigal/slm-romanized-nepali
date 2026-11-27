"""Bits per byte (BPB) of reference assistant replies: a tokenizer-independent likelihood measure.

BPB = sum of reference-token NLL (nats) / (ln 2 * UTF-8 bytes of the reference text), following
Pant et al. 2026 (arXiv:2611.12628). Val loss per token cannot compare SmolLM2 and Gemma-3 because their
tokenizers split the same text into different numbers of tokens; BPB can.

Encoding is exactly train.py's (ChatML or Gemma format, system prompt handling included). For every
assistant turn the scored tokens are its content tokens; the closing turn marker and newline are excluded,
so all models are scored on the same bytes.

Usage:
  .venv-gemma/bin/python eval/bpb.py MODEL_DIR --data data/val.jsonl --name v6_360m
  .venv-gemma/bin/python eval/bpb.py MODEL_DIR --data data/external/pant_style_typeB_test.jsonl --alpaca --name v6_360m
Writes eval/reports/bpb_<data-stem>__<name>.json
"""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from train import encode  # noqa: E402

END_PIECES = 2  # "<|im_end|>" + "\n"  or  "<end_of_turn>" + "\n"


def conversations(path, alpaca):
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        if alpaca:
            user = r["instruction"] + (("\n\n" + r["input"]) if r.get("input") else "")
            yield [{"role": "user", "content": user}, {"role": "assistant", "content": r["output"]}]
        else:
            yield r["messages"]


def spans(labels):
    """[start, end) index ranges of consecutive labelled (assistant) tokens."""
    out, s = [], None
    for i, l in enumerate(labels + [-100]):
        if l != -100 and s is None:
            s = i
        elif l == -100 and s is not None:
            out.append((s, i)); s = None
    return out


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--data", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--alpaca", action="store_true", help="rows are {instruction,input,output}")
    ap.add_argument("--max-len", type=int, default=1024)
    args = ap.parse_args()
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32).eval()
    nll_total, bytes_total, tok_total, n_turns, truncated = 0.0, 0, 0, 0, 0
    per_item = []
    t0 = time.time()
    for k, msgs in enumerate(conversations(args.data, args.alpaca)):
        ids, labels = encode(tok, msgs, 10**9)
        if len(ids) > args.max_len:
            truncated += 1
            continue
        logits = model(torch.tensor([ids])).logits[0].float()
        logp = torch.log_softmax(logits[:-1], -1)
        replies = [m["content"].strip() if "<start_of_turn>" in tok.get_vocab() else m["content"]
                   for m in msgs if m["role"] == "assistant"]
        sp = spans(labels)
        assert len(sp) == len(replies), (k, len(sp), len(replies))
        item_nll, item_bytes = 0.0, 0
        for (s, e), text in zip(sp, replies):
            e -= END_PIECES
            tgt = torch.tensor(ids[s:e])
            item_nll += -logp[s - 1:e - 1].gather(1, tgt[:, None]).sum().item()
            item_bytes += len(text.encode("utf-8"))
            tok_total += e - s
            n_turns += 1
        nll_total += item_nll; bytes_total += item_bytes
        per_item.append(round(item_nll / math.log(2) / max(item_bytes, 1), 5))
        if (k + 1) % 100 == 0:
            print(f"{k+1} items  bpb so far {nll_total / math.log(2) / bytes_total:.4f}  {time.time()-t0:.0f}s", flush=True)
    bpb = nll_total / math.log(2) / bytes_total
    res = {"model": args.model, "name": args.name, "data": args.data,
           "data_sha256": hashlib.sha256(Path(args.data).read_bytes()).hexdigest(),
           "items": len(per_item), "skipped_over_max_len": truncated, "assistant_turns": n_turns,
           "bytes": bytes_total, "tokens": tok_total, "tokens_per_byte": round(tok_total / bytes_total, 4),
           "bpb": round(bpb, 4), "nll_per_token": round(nll_total / tok_total, 4), "per_item_bpb": per_item}
    out = ROOT / "eval/reports" / f"bpb_{Path(args.data).stem}__{args.name}.json"
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "per_item_bpb"}, indent=1))


if __name__ == "__main__":
    main()
