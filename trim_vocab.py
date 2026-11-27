"""Trim Gemma-3-270M's 262k vocabulary to the tokens our corpus needs (Step B, low-resource serving).

Why: in Gemma-3-270M the tied embedding (262,144 x 640 = 168M params) is ~63% of the model, yet our
Romanized-Nepali corpus uses only ~13.5k distinct token ids. Dropping unused rows shrinks RAM and disk
without changing how any training text is tokenised.

What is kept (decided from TRAIN + VAL text only; eval prompts are not looked at):
  1. every token id produced when encoding data/train.jsonl and data/val.jsonl (+ chat-template pieces);
  2. BPE ancestors of those tokens (both parts of every merge that builds them), so the same merges fire;
  3. all 256 byte-fallback tokens <0x00>..<0xFF> (any unseen character still encodes losslessly);
  4. single-character tokens for printable ASCII and the Devanagari block, with and without the
     word-start marker, so unseen words split into characters rather than raw bytes;
  5. special tokens: <pad> <eos> <bos> <unk> <mask> <start_of_turn> <end_of_turn>.
Ids are renumbered in original order. Merges are kept iff both parts and the result are kept.

Check: every train/val text must encode to exactly the same token strings as with the full tokenizer
(asserted below), and decode(encode(x)) must round-trip on train/val and on synthetic unseen text.

Usage: .venv-gemma/bin/python trim_vocab.py --base checkpoints/base/gemma-3-270m-it \
           --out checkpoints/base/gemma-3-270m-it-trim
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

import torch
from tokenizers import Tokenizer
from transformers import AutoModelForCausalLM, AutoTokenizer

SPECIALS = ["<pad>", "<eos>", "<bos>", "<unk>", "<mask>", "<start_of_turn>", "<end_of_turn>"]
MARK = "▁"


def corpus_texts(paths):
    out = []
    for p in paths:
        for line in open(p, encoding="utf-8"):
            if line.strip():
                for m in json.loads(line)["messages"]:
                    out.append(m["content"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--data", nargs="+", default=["data/train.jsonl", "data/val.jsonl"])
    ap.add_argument("--round-to", type=int, default=64, help="pad vocab size to a multiple (GPU-friendly)")
    args = ap.parse_args()
    base, out = Path(args.base), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists; refusing to overwrite")

    tj = json.loads((base / "tokenizer.json").read_text(encoding="utf-8"))
    vocab = tj["model"]["vocab"]                       # token -> id (BPE vocab, 262,144)
    id2tok = {i: t for t, i in vocab.items()}
    for a in tj["added_tokens"]:
        id2tok.setdefault(a["id"], a["content"])
    full = Tokenizer.from_file(str(base / "tokenizer.json"))
    hf_full = AutoTokenizer.from_pretrained(base)

    texts = corpus_texts(args.data)
    # chat-template pieces as they appear in training (role headers, turn markers)
    texts += ["<start_of_turn>user\n", "<start_of_turn>model\n", "<end_of_turn>\n", "\n\n"]
    keep = set()
    for t in texts:
        keep.update(full.encode(t, add_special_tokens=False).ids)
    n_used = len(keep)

    keep_tok = {id2tok[i] for i in keep}
    keep_tok.update(f"<0x{b:02X}>" for b in range(256))
    chars = [chr(c) for c in range(0x20, 0x7F)] + [chr(c) for c in range(0x0900, 0x0980)] + ["\n", "\t"]
    for c in chars:
        for piece in (c, MARK + c):
            if piece in vocab:
                keep_tok.add(piece)
    keep_tok.add(MARK)
    keep_tok.update(SPECIALS)

    # BPE ancestors: for each kept token, both parts of every merge that produces it (fixpoint)
    merges = [tuple(m) if isinstance(m, list) else tuple(m.split(" ", 1)) for m in tj["model"]["merges"]]
    producers = {}
    for a, b in merges:
        producers.setdefault(a + b, []).append((a, b))
    stack = list(keep_tok)
    while stack:
        t = stack.pop()
        for a, b in producers.get(t, []):
            for p in (a, b):
                if p not in keep_tok and p in vocab:
                    keep_tok.add(p)
                    stack.append(p)

    old_ids = sorted(vocab[t] if t in vocab else next(a["id"] for a in tj["added_tokens"] if a["content"] == t)
                     for t in keep_tok)
    pad_to = -(-len(old_ids) // args.round_to) * args.round_to
    old2new = {o: n for n, o in enumerate(old_ids)}
    print(f"used by corpus: {n_used}  kept after closure: {len(old_ids)}  padded vocab: {pad_to}")

    # --- new tokenizer.json
    new_vocab = {id2tok[o]: old2new[o] for o in old_ids if id2tok[o] in vocab}
    filler = [f"<trim_pad_{k}>" for k in range(pad_to - len(old_ids))]   # padding rows, never produced
    tj["model"]["vocab"] = {**new_vocab}
    tj["model"]["merges"] = [[a, b] for a, b in merges if a in new_vocab and b in new_vocab and (a + b) in new_vocab]
    added = []
    for a in tj["added_tokens"]:
        if a["id"] in old2new:
            added.append({**a, "id": old2new[a["id"]]})
    for k, f in enumerate(filler):
        added.append({"id": len(old_ids) + k, "content": f, "single_word": False, "lstrip": False,
                      "rstrip": False, "normalized": False, "special": True})
    tj["added_tokens"] = added
    pp = tj.get("post_processor") or {}
    for spec in (pp.get("special_tokens") or {}).values():
        spec["ids"] = [old2new[i] for i in spec["ids"]]
    out.mkdir(parents=True)
    (out / "tokenizer.json").write_text(json.dumps(tj, ensure_ascii=False), encoding="utf-8")

    tc = json.loads((base / "tokenizer_config.json").read_text(encoding="utf-8"))
    tc["added_tokens_decoder"] = {str(a["id"]): {k: v for k, v in a.items() if k != "id"} for a in added}
    tc.pop("extra_special_tokens", None)
    for k in ("boi_token", "eoi_token", "image_token"):
        tc.pop(k, None)
    tc["padding_side"] = "right"
    (out / "tokenizer_config.json").write_text(json.dumps(tc, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in ("chat_template.jinja", "generation_config.json"):
        if (base / f).exists():
            shutil.copy(base / f, out / f)
    stm = {k: v for k, v in json.loads((base / "special_tokens_map.json").read_text()).items()
           if k in ("bos_token", "eos_token", "pad_token", "unk_token")}
    (out / "special_tokens_map.json").write_text(json.dumps(stm, indent=1))

    # --- verify tokenisation is unchanged on the corpus, and round-trips on unseen text
    trim = Tokenizer.from_file(str(out / "tokenizer.json"))
    bad = 0
    for t in texts:
        a = [id2tok[i] for i in full.encode(t, add_special_tokens=False).ids]
        b = trim.encode(t, add_special_tokens=False).tokens
        bad += a != b
    print(f"corpus texts with different tokenisation: {bad}/{len(texts)}")
    assert bad == 0
    unseen = ["Ẓebra ко 漢字 emoji 🙂 xyzzyqq", "क्ष त्र ज्ञ श्र ॐ ॠ", "Gemma ले कसरी काम गर्छ? zxqv 12345"]
    for t in unseen:
        assert trim.decode(trim.encode(t, add_special_tokens=False).ids) == t, t
    hf_trim = AutoTokenizer.from_pretrained(out)
    msgs = [{"role": "user", "content": "Namaste, kasto chha?"}, {"role": "assistant", "content": "Thik chha!"}]
    assert hf_trim.apply_chat_template(msgs, tokenize=False) == hf_full.apply_chat_template(msgs, tokenize=False)
    ids_trim = hf_trim.apply_chat_template(msgs, tokenize=True)
    ids_full = hf_full.apply_chat_template(msgs, tokenize=True)
    assert [old_ids[i] for i in ids_trim] == ids_full, "chat template ids differ after remap"
    print("tokenizer checks passed")

    # --- model: slice tied embedding rows, zero-init the padding rows
    model = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float32)
    emb = model.get_input_embeddings().weight.data
    new = torch.zeros(pad_to, emb.shape[1], dtype=emb.dtype)
    new[:len(old_ids)] = emb[torch.tensor(old_ids)]
    n_before = sum(p.numel() for p in model.parameters())
    model.resize_token_embeddings(pad_to, mean_resizing=False)
    model.get_input_embeddings().weight.data.copy_(new)
    model.tie_weights()
    cfg = model.config
    cfg.vocab_size = pad_to
    cfg.pad_token_id, cfg.eos_token_id, cfg.bos_token_id = (hf_trim.convert_tokens_to_ids(x) for x in ("<pad>", "<eos>", "<bos>"))
    gc = model.generation_config
    eot = hf_trim.convert_tokens_to_ids("<end_of_turn>")
    gc.pad_token_id, gc.bos_token_id, gc.eos_token_id = cfg.pad_token_id, cfg.bos_token_id, [cfg.eos_token_id, eot]
    model.save_pretrained(out)
    n_after = sum(p.numel() for p in model.parameters())
    (out / "trim_map.json").write_text(json.dumps({"base": str(base), "old_ids": old_ids, "padded_vocab": pad_to}))
    print(f"params: {n_before/1e6:.1f}M -> {n_after/1e6:.1f}M")

    # --- logits equivalence on a probe: trimmed model must give the same scores for kept tokens
    full_m = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float32).eval()
    trim_m = AutoModelForCausalLM.from_pretrained(out, torch_dtype=torch.float32).eval()
    with torch.no_grad():
        lf = full_m(torch.tensor([ids_full])).logits[0][:, torch.tensor(old_ids)]
        lt = trim_m(torch.tensor([ids_trim])).logits[0][:, :len(old_ids)]
    print(f"max |logit diff| on kept ids: {(lf - lt).abs().max().item():.2e}")
    assert torch.allclose(lf, lt, atol=1e-3)

    data_sha = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in args.data}
    (out / "TRIM_INFO.json").write_text(json.dumps({
        "base": str(base), "used_by_corpus": n_used, "kept": len(old_ids), "padded_vocab": pad_to,
        "params_before": n_before, "params_after": n_after, "data_sha256": data_sha}, indent=1))
    print("done ->", out)


if __name__ == "__main__":
    main()
