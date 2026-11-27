"""CPU serving benchmark: fp32 vs int8 for a fine-tuned checkpoint.

For each variant, in its own subprocess (so memory numbers don't bleed between runs), it measures:
  - load time and peak RSS (int8: a cold build from the fp32 checkpoint, then a load from the int8 cache)
  - prefill latency for a long prompt (about HISTORY_TOKENS)
  - decode throughput at several batch sizes (fixed output length, greedy)
  - peak RSS while serving the largest batch (KV cache included)
  - quality: eval_model.py's auto-checked cases and language flags (greedy), and agreement with
    fp32 logits on held-out conversations (teacher-forced: mean cosine and top-1 match)

Variants:
  fp32       full precision (the baseline)
  int8       SmoothQuant + dynamic int8, every down_proj kept fp32   (server default, INT8_FP32_DOWN=all)
  int8-fast  SmoothQuant + dynamic int8, only the 4 worst down_proj fp32  (INT8_FP32_DOWN=4)

Usage:
  .venv/bin/python bench_cpu.py                                   # checkpoints/smollm2-360m-nepali
  .venv/bin/python bench_cpu.py --wait                            # block until the checkpoint lands, then run
  .venv/bin/python bench_cpu.py --variants fp32,int8      # skip int8-fast
Writes bench_report_cpu.md (override with --out).
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

VARIANTS = {
    "fp32": dict(quantize="none"),
    "int8": dict(quantize="int8", fp32_down="all"),
    "int8-fast": dict(quantize="int8", fp32_down=4),
}


# ------------------------------------------------------------------ child --
def child(args):
    import resource

    import torch
    import torch.nn.functional as F
    from transformers import AutoModelForCausalLM, AutoTokenizer

    import eval_model
    from engine import load_int8_model

    torch.set_num_threads(args.threads)
    spec = VARIANTS[args._child]
    out = {"variant": args._child, "threads": args.threads}

    def peak_mb():  # ru_maxrss is bytes on macOS, KB on Linux
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(r / 2**20 if sys.platform == "darwin" else r / 2**10)

    def rss_mb():
        import psutil
        return round(psutil.Process().memory_info().rss / 2**20)

    tok = AutoTokenizer.from_pretrained(args.model)
    tok.padding_side = "left"
    out["baseline_rss_mb"] = rss_mb()
    t = time.time()
    if spec["quantize"] == "int8":
        opts = dict(fp32_down=spec["fp32_down"], smooth_alpha=args.alpha, calib_path=args.calib,
                    cache_dir=args.cache_dir, log=lambda m: print(m, file=sys.stderr, flush=True))
        if args.build_only:  # cold build in this process; the measuring process then loads the cache
            load_int8_model(args.model, tok, **opts)
            out.update(build_s=round(time.time() - t, 1), build_peak_rss_mb=peak_mb())
            print("CHILD_JSON " + json.dumps(out), flush=True)
            return
        model = load_int8_model(args.model, tok, **opts)
    else:
        model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.float32,
                                                     low_cpu_mem_usage=True).eval()
    out["load_s"] = round(time.time() - t, 1)
    out["load_peak_rss_mb"] = peak_mb()
    with torch.no_grad():  # RSS only means something after the first forward has touched every weight
        model(**tok("warm up", return_tensors="pt"))
    out["warm_rss_mb"] = rss_mb()

    # prefill: one long prompt, time to first token
    with open(args.calib, encoding="utf-8") as f:
        convs = [json.loads(l)["messages"] for l in f if l.strip()]
    long_msgs, n = [], 0
    for c in convs:
        long_msgs += [m for m in c if m["role"] != "system"]
        n = len(tok.apply_chat_template(long_msgs, tokenize=True))
        if n >= args.prefill_tokens:
            break
    enc = tok(tok.apply_chat_template(long_msgs, tokenize=False, add_generation_prompt=True),
              return_tensors="pt", add_special_tokens=False)
    with torch.no_grad():
        t = time.time()
        model(**enc)
    out["prefill"] = {"tokens": enc.input_ids.shape[1], "ms": round((time.time() - t) * 1000)}

    # decode throughput at each batch size (forced length, so every variant does the same work)
    prompts = [tok.apply_chat_template([{"role": "system", "content": eval_model.SYSTEM_PROMPT},
                                        {"role": "user", "content": u}], tokenize=False, add_generation_prompt=True)
               for u in ["Namaste, k chha?", "Momo kasari banaune?", "Malai tauko dukhyo.", "Pokhara ma k herne?",
                         "Paisa kasari bachaune?", "Euta joke sunau na.", "Chiya kasari banaune?", "Bholi ko plan k ho?"]]
    out["decode"] = []
    for bs in args.batch_sizes:
        batch = tok([prompts[i % len(prompts)] for i in range(bs)], return_tensors="pt", padding=True,
                    add_special_tokens=False)
        with torch.no_grad():
            model.generate(**batch, max_new_tokens=4, min_new_tokens=4, do_sample=False, pad_token_id=tok.pad_token_id)
            t = time.time()
            model.generate(**batch, max_new_tokens=args.new_tokens, min_new_tokens=args.new_tokens, do_sample=False,
                           pad_token_id=tok.pad_token_id)
            dt = time.time() - t
        out["decode"].append({"batch": bs, "tok_s": round(bs * args.new_tokens / dt, 1),
                              "per_user_tok_s": round(args.new_tokens / dt, 1),
                              "reply_s": round(dt * args.reply_tokens / args.new_tokens, 1)})
        print(f"[{args._child}] batch {bs}: {out['decode'][-1]}", file=sys.stderr, flush=True)
    out["serving_peak_rss_mb"] = peak_mb()

    if not args.skip_quality:
        # agreement with fp32 on held-out conversations (teacher-forced)
        held = [tok(tok.apply_chat_template(c, tokenize=False), return_tensors="pt", add_special_tokens=False).input_ids
                for c in convs[-args.agree_n:]]
        ref_path = os.path.join(args.tmp, "fp32_logits.pt")
        with torch.no_grad():
            logits = [model(i).logits[0] for i in held]
        if args._child == "fp32":
            torch.save([l.half() for l in logits], ref_path)
        elif os.path.exists(ref_path):
            ref = torch.load(ref_path)
            cos = [F.cosine_similarity(l, r.float(), dim=-1).mean().item() for l, r in zip(logits, ref)]
            top1 = [(l.argmax(-1) == r.float().argmax(-1)).float().mean().item() for l, r in zip(logits, ref)]
            out["agree"] = {"cos": round(sum(cos) / len(cos), 4), "top1": round(sum(top1) / len(top1), 3)}

        # eval_model.py cases (greedy, same decoding as eval_model.py)
        passed = total = bad_lang = 0
        replies = []
        t = time.time()
        for cat, users, check in eval_model.CASES:
            msgs = [{"role": "system", "content": eval_model.SYSTEM_PROMPT}]
            for u in users:
                msgs.append({"role": "user", "content": u})
                msgs.append({"role": "assistant", "content": eval_model.reply(model, tok, msgs)})
            last = msgs[-1]["content"]
            ok = None
            if check is not None:
                total += 1
                ok = check.lower() in last.lower()
                passed += ok
            lang = bool(eval_model.DEVANAGARI.search(last) or eval_model.looks_english(last))
            bad_lang += lang
            replies.append({"cat": cat, "user": users[-1], "reply": last, "ok": ok, "bad_lang": lang})
        out["eval"] = {"passed": passed, "total": total, "bad_lang": bad_lang, "cases": len(eval_model.CASES),
                       "seconds": round(time.time() - t), "replies": replies}
    print("CHILD_JSON " + json.dumps(out), flush=True)


# ----------------------------------------------------------------- parent --
def run_child(args, variant, build_only=False):
    cmd = [sys.executable, os.path.abspath(__file__), args.model, "--_child", variant, "--tmp", args.tmp,
           "--threads", str(args.threads), "--new-tokens", str(args.new_tokens), "--reply-tokens", str(args.reply_tokens),
           "--prefill-tokens", str(args.prefill_tokens), "--batch-sizes", ",".join(map(str, args.batch_sizes)),
           "--calib", args.calib, "--cache-dir", args.cache_dir, "--alpha", str(args.alpha),
           "--agree-n", str(args.agree_n)]
    if args.skip_quality:
        cmd.append("--skip-quality")
    if build_only:
        cmd.append("--build-only")
    print(f"[bench] {variant}{' (build int8 cache)' if build_only else ''} ...", flush=True)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    lines = [l for l in p.stdout.splitlines() if l.startswith("CHILD_JSON ")]
    if p.returncode != 0 or not lines:
        raise SystemExit(f"[bench] {variant} failed (exit {p.returncode})")
    return json.loads(lines[-1][len("CHILD_JSON "):])


def report(args, res):
    L = [f"# CPU serving benchmark: `{args.model}`", "",
         f"{time.strftime('%Y-%m-%d %H:%M')} · threads={args.threads} · decode = {args.new_tokens} forced greedy tokens · "
         f"reply time assumes {args.reply_tokens} tokens", ""]
    L += ["## Memory and load", "", "| variant | load | peak RSS at load | RSS warm (after 1st forward) | peak RSS serving | int8 cold build |",
          "|---|---|---|---|---|---|"]
    for v, r in res.items():
        b = f"{r['build_s']} s, peak {r['build_peak_rss_mb']} MB" if "build_s" in r else "–"
        L.append(f"| {v} | {r['load_s']} s | {r['load_peak_rss_mb']} MB | {r['warm_rss_mb']} MB | "
                 f"{r['serving_peak_rss_mb']} MB | {b} |")
    L += ["", f"Python + torch + transformers baseline: ~{next(iter(res.values()))['baseline_rss_mb']} MB. "
          f"Serving peak = max over load, the {args.prefill_tokens}-token prefill and batch {max(args.batch_sizes)} decode "
          f"(KV cache included).", ""]
    L += ["## Speed", "", "| variant | prefill | " + " | ".join(f"batch {b}" for b in args.batch_sizes) + " |",
          "|---|---|" + "---|" * len(args.batch_sizes)]
    for v, r in res.items():
        cells = [f"{d['tok_s']} tok/s ({d['reply_s']} s/reply)" for d in r["decode"]]
        L.append(f"| {v} | {r['prefill']['ms']} ms / {r['prefill']['tokens']} tok | " + " | ".join(cells) + " |")
    if "fp32" in res:
        base = {d["batch"]: d["tok_s"] for d in res["fp32"]["decode"]}
        for v, r in res.items():
            if v != "fp32":
                L.append(f"\n{v} speed-up vs fp32: " + ", ".join(
                    f"batch {d['batch']} {d['tok_s'] / base[d['batch']]:.2f}x" for d in r["decode"]))
    if not args.skip_quality:
        L += ["", "## Quality", "", "| variant | eval auto-checks | wrong language | agreement with fp32 (cos / top-1) |",
              "|---|---|---|---|"]
        for v, r in res.items():
            e, a = r["eval"], r.get("agree")
            agree = "reference" if v == "fp32" else (f"{a['cos']} / {a['top1']}" if a else "n/a")
            L.append(f"| {v} | {e['passed']}/{e['total']} | {e['bad_lang']}/{e['cases']} | {agree} |")
        L += ["", "Teacher-forced on the last held-out conversations of the calibration file. "
              "For scale: on the base SmolLM2-360M, int8 weights with fp32 activations (no activation error) "
              "reach ~0.96 top-1, so the top-1 ceiling sits a little below 1.", ""]
        L += ["### Replies that differ from fp32", ""]
        if "fp32" in res:
            ref = {(c["cat"], c["user"]): c for c in res["fp32"]["eval"]["replies"]}
            for v, r in res.items():
                if v == "fp32":
                    continue
                diff = [c for c in r["eval"]["replies"] if c["reply"] != ref[(c["cat"], c["user"])]["reply"]]
                L.append(f"**{v}**: {len(diff)}/{len(r['eval']['replies'])} greedy replies differ from fp32.\n")
                for c in diff:
                    f = ref[(c["cat"], c["user"])]
                    mark = "" if c["ok"] is None else (" PASS" if c["ok"] else " FAIL")
                    fmark = "" if f["ok"] is None else (" PASS" if f["ok"] else " FAIL")
                    flat = lambda t: " ".join(t.split())
                    L.append(f"- *{c['cat']}* — U: {c['user']}\n  - fp32{fmark}: {flat(f['reply'])}\n"
                             f"  - {v}{mark}: {flat(c['reply'])}")
                L.append("")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", nargs="?", default="checkpoints/smollm2-360m-nepali")
    ap.add_argument("--variants", default="fp32,int8,int8-fast")
    ap.add_argument("--threads", type=int, default=os.cpu_count() // 2 or 1, help="physical cores (default cpu_count/2)")
    ap.add_argument("--batch-sizes", default="1,4,8", type=lambda s: [int(x) for x in s.split(",")])
    ap.add_argument("--new-tokens", type=int, default=48, help="forced decode length per throughput run")
    ap.add_argument("--reply-tokens", type=int, default=80, help="typical reply length, for the s/reply column")
    ap.add_argument("--prefill-tokens", type=int, default=512, help="prompt length for the prefill test")
    ap.add_argument("--agree-n", type=int, default=8, help="held-out conversations for fp32 agreement")
    ap.add_argument("--calib", default="data/val.jsonl")
    ap.add_argument("--cache-dir", default=".cache/int8")
    ap.add_argument("--alpha", type=float, default=0.8)
    ap.add_argument("--skip-quality", action="store_true")
    ap.add_argument("--wait", action="store_true", help="poll until MODEL/model.safetensors exists, then run")
    ap.add_argument("--out", default="bench_report_cpu.md")
    ap.add_argument("--_child", help=argparse.SUPPRESS)
    ap.add_argument("--tmp", help=argparse.SUPPRESS)
    ap.add_argument("--build-only", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args._child:
        return child(args)

    weights = os.path.join(args.model, "model.safetensors")
    if args.wait:
        # colab_train.sh extracts into a temp dir and mv's it into place, so existence == complete.
        while not os.path.exists(weights):
            print(f"[bench] waiting for {weights} ...", flush=True)
            time.sleep(60)
    if not os.path.exists(weights):
        raise SystemExit(f"[bench] {weights} not found (use --wait to block until it lands)")

    variants = [v.strip() for v in args.variants.split(",")]
    unknown = set(variants) - set(VARIANTS)
    if unknown:
        raise SystemExit(f"[bench] unknown variants {sorted(unknown)}; choose from {list(VARIANTS)}")
    if "fp32" in variants:  # fp32 first: it writes the reference logits the others compare against
        variants = ["fp32"] + [v for v in variants if v != "fp32"]
    res = {}
    with tempfile.TemporaryDirectory() as tmp:
        args.tmp = tmp
        for v in variants:
            build = run_child(args, v, build_only=True) if VARIANTS[v]["quantize"] == "int8" else {}
            res[v] = {**run_child(args, v), **{k: build[k] for k in ("build_s", "build_peak_rss_mb") if k in build}}
    text = report(args, res)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    with open(os.path.splitext(args.out)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(text)
    print(f"[bench] wrote {args.out}")


if __name__ == "__main__":
    main()
