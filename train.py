"""Supervised fine-tuning of SmolLM2-360M-Instruct (or Gemma-3-270M, vocab-trimmed) for Romanized Nepali chat.

Full fine-tune (360M params; train on a GPU, serve on CPU). Loss is computed only on
assistant tokens, so the model learns to *answer*, not to imitate users.

Usage:
  python data/build_dataset.py
  python train.py --epochs 3 --out checkpoints/smollm2-nepali
"""
import argparse
import contextlib
import copy
import json
import math
import random
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup

BASE = "HuggingFaceTB/SmolLM2-360M-Instruct"


def encode(tok, messages, max_len):
    """Encode a conversation in the base model's chat format; labels are -100 except on assistant replies.

    ChatML (SmolLM2): <|im_start|>role\n ... <|im_end|>\n ; the reply and its <|im_end|> are trained.
    Gemma 3: <bos><start_of_turn>user\n ... <end_of_turn>\n<start_of_turn>model\n ... <end_of_turn>\n ;
    no system role, so a system prompt is prepended to the first user turn (as Gemma's chat template does).
    """
    if "<start_of_turn>" in tok.get_vocab():
        return _encode_gemma(tok, messages, max_len)
    ids, labels = [], []
    for m in messages:
        head = tok(f"<|im_start|>{m['role']}\n", add_special_tokens=False)["input_ids"]
        body = tok(f"{m['content']}<|im_end|>\n", add_special_tokens=False)["input_ids"]
        ids += head + body
        if m["role"] == "assistant":
            labels += [-100] * len(head) + body
        else:
            labels += [-100] * (len(head) + len(body))
    return ids[:max_len], labels[:max_len]


def _encode_gemma(tok, messages, max_len):
    ids, labels = [tok.bos_token_id], [-100]
    prefix = ""
    if messages and messages[0]["role"] == "system":
        prefix = messages[0]["content"].strip() + "\n\n"
        messages = messages[1:]
    for k, m in enumerate(messages):
        role = "model" if m["role"] == "assistant" else m["role"]
        text = (prefix if k == 0 else "") + m["content"].strip()
        head = tok(f"<start_of_turn>{role}\n", add_special_tokens=False)["input_ids"]
        body = tok(f"{text}<end_of_turn>\n", add_special_tokens=False)["input_ids"]
        ids += head + body
        labels += ([-100] * len(head) + body) if role == "model" else [-100] * (len(head) + len(body))
    return ids[:max_len], labels[:max_len]


def load(path, tok, max_len):
    rows = [json.loads(l)["messages"] for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    out = [encode(tok, r, max_len) for r in rows]
    return [x for x in out if any(l != -100 for l in x[1])]


def batches(data, bs, pad_id, shuffle, rng):
    idx = list(range(len(data)))
    if shuffle:
        rng.shuffle(idx)
    for i in range(0, len(idx), bs):
        chunk = [data[j] for j in idx[i:i + bs]]
        L = max(len(c[0]) for c in chunk)
        ids = torch.full((len(chunk), L), pad_id)
        lab = torch.full((len(chunk), L), -100)
        att = torch.zeros((len(chunk), L), dtype=torch.long)
        for k, (a, b) in enumerate(chunk):
            ids[k, :len(a)] = torch.tensor(a)
            lab[k, :len(b)] = torch.tensor(b)
            att[k, :len(a)] = 1
        yield ids, att, lab


@torch.no_grad()
def evaluate(model, data, bs, pad_id):
    model.eval()
    tot, n = 0.0, 0
    for ids, att, lab in batches(data, bs, pad_id, False, None):
        d = model.device
        out = model(input_ids=ids.to(d), attention_mask=att.to(d), labels=lab.to(d))
        k = (lab[:, 1:] != -100).sum().item()
        tot += out.loss.item() * k
        n += k
    model.train()
    return tot / max(n, 1)


@torch.no_grad()
def sample(model, tok, prompt_msgs):
    model.eval()
    text = tok.apply_chat_template(prompt_msgs, tokenize=False, add_generation_prompt=True)
    enc = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)  # template has <bos>
    out = model.generate(**enc, max_new_tokens=80, do_sample=False, repetition_penalty=1.2,
                         pad_token_id=tok.pad_token_id)
    model.train()
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--train", default="data/train.jsonl")
    ap.add_argument("--val", default="data/val.jsonl")
    ap.add_argument("--out", default="checkpoints/smollm2-nepali")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--bs", type=int, default=8)
    ap.add_argument("--grad-accum", type=int, default=2)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--save-fp16", action="store_true", help="store weights in fp16 (half the size)")
    ap.add_argument("--fp32", action="store_true", help="disable mixed precision (use if fp16 overflows on T4)")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    rng = random.Random(args.seed)
    device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")

    tok = AutoTokenizer.from_pretrained(args.base)
    model = AutoModelForCausalLM.from_pretrained(args.base, torch_dtype=torch.float32).to(device)
    model.train()

    train = load(args.train, tok, args.max_len)
    val = load(args.val, tok, args.max_len)
    steps = math.ceil(len(train) / args.bs / args.grad_accum) * args.epochs
    print(f"device={device} train={len(train)} val={len(val)} optimizer_steps={steps}")

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    sched = get_cosine_schedule_with_warmup(opt, max(1, steps // 10), steps)
    probe = [{"role": "user", "content": "Namaste, kasto chha?"}]

    # bf16 autocast on GPUs that support it (L4/A100/H100); plain fp32 elsewhere (T4, CPU)
    # Mixed precision: bf16 on GPUs with native support (L4/A100/H100), fp16 + loss scaling on T4.
    use_bf16 = device == "cuda" and not args.fp32 and torch.cuda.get_device_capability()[0] >= 8
    use_fp16 = device == "cuda" and not args.fp32 and not use_bf16
    if use_bf16 or use_fp16:
        dt = torch.bfloat16 if use_bf16 else torch.float16
        amp = lambda: torch.autocast("cuda", dtype=dt)  # noqa: E731
    else:
        amp = contextlib.nullcontext
    scaler = torch.cuda.amp.GradScaler(enabled=use_fp16)
    if device == "cuda":
        print(f"gpu={torch.cuda.get_device_name(0)} bf16={use_bf16} fp16={use_fp16}")

    def save(tag):
        Path(args.out).mkdir(parents=True, exist_ok=True)
        m = model
        if args.save_fp16:  # half-precision copy for a smaller file; training weights stay fp32
            m = copy.deepcopy(model).half()
        m.save_pretrained(args.out)
        tok.save_pretrained(args.out)
        print(f"saved ({tag}) -> {args.out}", flush=True)

    print(f"val loss before: {evaluate(model, val, args.bs, tok.pad_token_id):.3f}", flush=True)
    best = float("inf")
    step, t0, skipped = 0, time.time(), 0
    for ep in range(args.epochs):
        for i, (ids, att, lab) in enumerate(batches(train, args.bs, tok.pad_token_id, True, rng)):
            with amp():
                loss = model(input_ids=ids.to(device), attention_mask=att.to(device), labels=lab.to(device)).loss
            scaler.scale(loss / args.grad_accum).backward()
            if (i + 1) % args.grad_accum == 0:
                scaler.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                prev_scale = scaler.get_scale() if use_fp16 else 1.0
                scaler.step(opt); scaler.update(); sched.step(); opt.zero_grad()
                step += 1
                if use_fp16 and scaler.get_scale() < prev_scale:
                    skipped += 1  # fp16 overflow -> optimizer step was skipped
                if step % 10 == 0:
                    extra = f" scale {scaler.get_scale():.0f} skipped {skipped}" if use_fp16 else ""
                    print(f"ep {ep} step {step}/{steps} loss {loss.item():.3f} lr {sched.get_last_lr()[0]:.2e} "
                          f"{time.time() - t0:.0f}s{extra}", flush=True)
                if use_fp16 and scaler.get_scale() < 1e-3:
                    raise SystemExit("ABORT: fp16 loss scale collapsed (grads keep overflowing); rerun with --fp32")
        vl = evaluate(model, val, args.bs, tok.pad_token_id)
        print(f"== epoch {ep} val loss {vl:.3f} | sample: {sample(model, tok, probe)!r}", flush=True)
        if vl < best:   # keep only the best epoch (small data overfits fast)
            best = vl
            save(f"epoch {ep}, val {vl:.3f}")
    print(f"done. best val loss {best:.3f}")


if __name__ == "__main__":
    main()
