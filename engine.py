"""Batched inference engine: one shared model serves many users at once.

Requests from all users land in one queue. A background thread collects whatever
is waiting (up to MAX_BATCH, waiting at most BATCH_WINDOW_MS for more), runs a
single batched model.generate() with left padding, and returns each reply to
the caller that asked for it. N concurrent users then cost about one forward
pass per token, not N.
"""
import asyncio
import gc
import hashlib
import json
import os
import queue
import threading
import time
from dataclasses import dataclass, field

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer


@dataclass
class GenRequest:
    messages: list
    max_new_tokens: int
    future: asyncio.Future
    loop: asyncio.AbstractEventLoop
    enqueued: float = field(default_factory=time.time)


# ------------------------------------------------------------ int8 on CPU --
# Recipe (measured on SmolLM2-360M, see README "CPU serving"):
#   1. SmoothQuant: SmolLM2's activations have large per-channel outliers (up to ~1000x the mean
#      at down_proj inputs), which wrecks plain per-tensor activation quantisation (top-1 agreement
#      with fp32 drops to ~30%). A short calibration pass finds each input channel's max |x|, and a
#      scale s = max|x|^a / max|W|^(1-a) is moved from the activations into the weights:
#      x @ W.T == (x / s) @ (W * s).T. 1/s is folded into the op that produces x (RMSNorm weight
#      for q/k/v and gate/up; up_proj rows for down_proj, since act(gate) * up is linear in up).
#      The model is mathematically unchanged in fp32, but int8 sees far smaller outliers.
#   2. Dynamic int8: nn.Linear -> int8 weights (one scale per output channel); activations are
#      quantised on the fly per matmul (fbgemm/x86 on Intel/AMD, qnnpack on ARM).
#   3. down_proj is the most sensitive layer. fp32_down="all" keeps every down_proj in fp32
#      (most accurate); an int k keeps only the k layers with the worst outliers; 0 quantises all.
INT8_RECIPE_VERSION = 1
FALLBACK_CALIB = [  # used only when no calibration file is available
    [{"role": "user", "content": "Namaste, k chha? Aaja ko mausam kasto chha?"},
     {"role": "assistant", "content": "Namaste! Ma thik chhu, dhanyabad. Aaja ghaam lageko chha, ali garmi chha."}],
    [{"role": "user", "content": "Momo kasari banaune? Malai step by step bhannus."},
     {"role": "assistant", "content": "Pahila maida ko pitho mudnus, ani masu, pyaj, lasun ra adua milayera bhitra bharnus. Ani 15 minet baaf ma pakaunus."}],
    [{"role": "user", "content": "48 ma 27 thapda kati hunchha?"},
     {"role": "assistant", "content": "48 ma 27 thapda 75 hunchha."}],
    [{"role": "user", "content": "Can you help me with my laptop? Mero laptop slow bhayo."},
     {"role": "assistant", "content": "Huncha! Pahila restart garnus, ani nachahine apps band garnus. Disk ma thau chha ki chhaina pani herna sakinchha."}],
]


def _pick_quant_engine():
    """fbgemm/x86 kernels on Intel/AMD, qnnpack on ARM (Apple Silicon, Graviton)."""
    supported = torch.backends.quantized.supported_engines
    import platform
    prefs = ("qnnpack",) if platform.machine().lower() in ("arm64", "aarch64") else ("x86", "fbgemm", "qnnpack")
    for name in prefs:
        if name in supported:
            torch.backends.quantized.engine = name
            return name
    raise RuntimeError(f"no int8 CPU backend in this torch build ({supported})")


def _load_calib(tok, calib_path, n):
    msgs = []
    if calib_path and os.path.exists(calib_path):
        with open(calib_path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    msgs.append(json.loads(line)["messages"])
                if len(msgs) >= n:
                    break
    if not msgs:
        msgs = FALLBACK_CALIB
    return [tok.apply_chat_template(m, tokenize=False) for m in msgs]


@torch.no_grad()
def _smooth(model, texts, tok, alpha):
    """SmoothQuant scale migration (step 1 above), in place on an fp32 model."""
    layers = model.model.layers
    amax, hooks = {}, []
    for i, l in enumerate(layers):
        for key, mod in (((i, "qkv"), l.self_attn.q_proj), ((i, "gu"), l.mlp.gate_proj), ((i, "down"), l.mlp.down_proj)):
            def hook(_m, inp, _o, key=key):
                a = inp[0].detach().flatten(0, -2).abs().amax(0)
                amax[key] = torch.maximum(amax[key], a) if key in amax else a
            hooks.append(mod.register_forward_hook(hook))
    try:
        for t in texts:
            model(tok(t, return_tensors="pt", add_special_tokens=False, truncation=True, max_length=512).input_ids)
    finally:
        for h in hooks:
            h.remove()
    # Gemma 3: the MLP input norm is pre_feedforward_layernorm (post_attention_layernorm normalises the
    # attention *output*), and RMSNorm scales by (1 + weight), so the scale is folded into (1 + w).
    gemma = getattr(model.config, "model_type", "").startswith("gemma")
    for i, l in enumerate(layers):
        a, mlp = l.self_attn, l.mlp
        mlp_norm = l.pre_feedforward_layernorm if gemma else l.post_attention_layernorm
        for key, lins, norm_w, prev in (((i, "qkv"), [a.q_proj, a.k_proj, a.v_proj], l.input_layernorm.weight, None),
                                        ((i, "gu"), [mlp.gate_proj, mlp.up_proj], mlp_norm.weight, None),
                                        ((i, "down"), [mlp.down_proj], None, mlp.up_proj.weight)):
            wmax = torch.stack([lin.weight.abs().amax(0) for lin in lins]).amax(0).clamp_min(1e-5)
            s = (amax[key].clamp_min(1e-5) ** alpha / wmax ** (1 - alpha)).clamp_min(1e-5)
            for lin in lins:
                lin.weight.mul_(s)
            if norm_w is not None:
                if gemma:
                    norm_w.copy_((1 + norm_w) / s - 1)
                else:
                    norm_w.div_(s)
            else:
                prev.div_(s[:, None])


@torch.no_grad()
def _worst_down_layers(model, texts, tok, k):
    """Indices of the k layers whose down_proj inputs have the largest max/mean outlier ratio."""
    ratio, hooks = {}, []
    for i, l in enumerate(model.model.layers):
        def hook(_m, inp, _o, i=i):
            x = inp[0].detach().flatten(0, -2).abs()
            ratio[i] = max(ratio.get(i, 0.0), (x.amax(-1) / x.mean(-1).clamp_min(1e-6)).max().item())
        hooks.append(l.mlp.down_proj.register_forward_hook(hook))
    try:
        for t in texts[:8]:
            model(tok(t, return_tensors="pt", add_special_tokens=False, truncation=True, max_length=512).input_ids)
    finally:
        for h in hooks:
            h.remove()
    return set(sorted(ratio, key=ratio.get, reverse=True)[:k])


def _file_id(path):
    """Content hash, so a cache built elsewhere (or a copied checkpoint) is reused, and a retrained one is not."""
    if not path or not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def _cache_file(model_path, cache_dir, recipe):
    key = json.dumps({"weights": _file_id(os.path.join(model_path, "model.safetensors")) or os.path.abspath(model_path),
                      "torch": torch.__version__, "transformers": transformers.__version__,
                      "engine": torch.backends.quantized.engine, **recipe}, sort_keys=True)
    return os.path.join(cache_dir, f"int8-{hashlib.sha256(key.encode()).hexdigest()[:16]}.pt")


def load_int8_model(model_path, tok=None, *, smooth_alpha=0.8, fp32_down="all", quantize_lm_head=False,
                    calib_path="data/val.jsonl", calib_n=32, cache_dir=None, log=print):
    """Load a causal LM for CPU with SmoothQuant + dynamic int8 Linear layers (see recipe above).

    Building the int8 model needs the full fp32 model in memory once (peak ~2.3 GB for 360M) and
    ~30 s of calibration. With cache_dir set, the result is saved there and later loads read only the
    int8 model, so a small server never sees the fp32 peak. Measured on SmolLM2-360M (process RSS
    incl. ~190 MB for python/torch): fp32_down="all" peaks ~1.2 GB at load, ~1.0 GB warm;
    fp32_down=4 peaks ~1.0 GB, ~0.85 GB warm; plain fp32 peaks ~2.3 GB, ~1.6 GB warm.

    lm_head is tied to the input embedding in SmolLM2; left in fp32 (default) it shares that
    matrix and costs no memory. quantize_lm_head=True adds an int8 copy (~47 MB for 360M).
    """
    import torch.ao.nn.quantized.dynamic as nnqd
    from torch.ao.quantization import per_channel_dynamic_qconfig

    backend = _pick_quant_engine()
    recipe = {"v": INT8_RECIPE_VERSION, "alpha": smooth_alpha, "fp32_down": fp32_down,
              "qhead": quantize_lm_head, "calib": _file_id(calib_path),
              "calib_n": calib_n}
    cache = _cache_file(model_path, cache_dir, recipe) if cache_dir else None
    if cache and os.path.exists(cache):
        log(f"[engine] int8: loading cached model {cache}")
        # Our own file, written below; it holds whole quantised modules, so weights_only is off.
        # No mmap: it looks smaller right after loading, but once warm the int8 weights sit in RSS twice
        # (touched file pages + the unpacked copy): 360M warm RSS 1200 MB with mmap vs 975 MB without.
        return torch.load(cache, weights_only=False).eval()

    tok = tok or AutoTokenizer.from_pretrained(model_path)
    t0 = time.time()
    model = AutoModelForCausalLM.from_pretrained(model_path, torch_dtype=torch.float32, low_cpu_mem_usage=True).eval()
    texts = _load_calib(tok, calib_path, calib_n)
    if smooth_alpha:
        _smooth(model, texts, tok, smooth_alpha)
    n_layers = len(model.model.layers)
    if fp32_down == "all":
        keep_down = set(range(n_layers))
    else:
        keep_down = _worst_down_layers(model, texts, tok, int(fp32_down)) if int(fp32_down) > 0 else set()

    lm_head = model.get_output_embeddings()
    if quantize_lm_head:  # untie: the int8 head gets its own copy, the embedding stays fp32
        head = torch.nn.Linear(lm_head.in_features, lm_head.out_features, bias=False)
        head.weight = torch.nn.Parameter(lm_head.weight.detach().clone())
        head.qconfig = per_channel_dynamic_qconfig
        model.lm_head = nnqd.Linear.from_float(head)
        model.config.tie_word_embeddings = False
    for i, layer in enumerate(model.model.layers):
        for parent in (layer.self_attn, layer.mlp):
            for name, child in list(parent.named_children()):
                if type(child) is torch.nn.Linear and not (name == "down_proj" and i in keep_down):
                    child.qconfig = per_channel_dynamic_qconfig
                    setattr(parent, name, nnqd.Linear.from_float(child))
    gc.collect()
    log(f"[engine] int8: built in {time.time() - t0:.1f}s (backend={backend}, alpha={smooth_alpha}, "
        f"fp32 down_proj layers={len(keep_down)}/{n_layers}, calib={len(texts)} convs, int8 lm_head={quantize_lm_head})")
    if cache:
        os.makedirs(cache_dir, exist_ok=True)
        tmp = cache + ".tmp"
        torch.save(model, tmp)
        os.replace(tmp, cache)
        log(f"[engine] int8: cached -> {cache}")
    return model


class BatchedEngine:
    def __init__(self, model_path, max_batch=8, batch_window_ms=30, max_context_tokens=1536, threads=None,
                 quantize=None, int8_options=None):
        """quantize: None/"none" = full precision; "int8" = SmoothQuant + dynamic int8 (CPU only).
        int8_options: keyword arguments for load_int8_model (fp32_down, smooth_alpha, cache_dir, ...)."""
        if threads:
            torch.set_num_threads(threads)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tok = AutoTokenizer.from_pretrained(model_path)
        self.tok.padding_side = "left"
        self.tok.truncation_side = "left"  # over-long prompts lose the oldest text, never the newest turn
        self.quantize = (quantize or "none").lower()
        if self.quantize == "int8":
            if self.device != "cpu":
                raise ValueError("int8 dynamic quantisation runs on CPU only; unset QUANTIZE on GPU")
            self.model = load_int8_model(model_path, self.tok, **(int8_options or {}))
        elif self.quantize == "none":
            dtype = torch.float16 if self.device == "cuda" else torch.float32
            self.model = AutoModelForCausalLM.from_pretrained(
                model_path, torch_dtype=dtype, low_cpu_mem_usage=True).to(self.device).eval()
        else:
            raise ValueError(f"unknown quantize={quantize!r} (use 'none' or 'int8')")
        self.max_batch = max_batch
        self.window = batch_window_ms / 1000
        self.max_context_tokens = max_context_tokens
        self.q: "queue.Queue[GenRequest]" = queue.Queue()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True, name="gen-worker")
        self._thread.start()

    # ---- public API -------------------------------------------------------
    def count_tokens(self, messages) -> int:
        return len(self.tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True))

    async def generate(self, messages, max_new_tokens=160) -> str:
        loop = asyncio.get_running_loop()
        fut = loop.create_future()
        self.q.put(GenRequest(messages, max_new_tokens, fut, loop))
        return await fut

    def queue_depth(self) -> int:
        return self.q.qsize()

    def close(self):
        self._stop.set()

    # ---- worker -----------------------------------------------------------
    def _collect(self):
        first = self.q.get(timeout=0.5)
        batch = [first]
        deadline = time.time() + self.window
        while len(batch) < self.max_batch:
            remaining = deadline - time.time()
            if remaining <= 0:
                break
            try:
                batch.append(self.q.get(timeout=remaining))
            except queue.Empty:
                break
        return batch

    def _loop(self):
        while not self._stop.is_set():
            try:
                batch = self._collect()
            except queue.Empty:
                continue
            batch = [r for r in batch if not r.future.cancelled()]  # client went away
            if not batch:
                continue
            try:
                replies = self._run(batch)
                for r, text in zip(batch, replies):
                    r.loop.call_soon_threadsafe(_set_result, r.future, text)
            except Exception as e:  # never kill the worker; fail just this batch
                for r in batch:
                    r.loop.call_soon_threadsafe(_set_exc, r.future, e)

    @torch.no_grad()
    def _run(self, batch):
        prompts = [self.tok.apply_chat_template(r.messages, tokenize=False, add_generation_prompt=True)
                   for r in batch]
        enc = self.tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False,
                       truncation=True, max_length=self.max_context_tokens).to(self.device)
        out = self.model.generate(
            **enc,
            max_new_tokens=max(r.max_new_tokens for r in batch),
            do_sample=True, temperature=0.4, top_p=0.9, repetition_penalty=1.15,
            pad_token_id=self.tok.pad_token_id, eos_token_id=end_of_turn_ids(self.tok),
        )
        gen = out[:, enc["input_ids"].shape[1]:]
        texts = []
        for r, row in zip(batch, gen):
            texts.append(self.tok.decode(row[: r.max_new_tokens], skip_special_tokens=True).strip())
        return texts


def end_of_turn_ids(tok):
    """Token ids that end an assistant turn: <|im_end|> (SmolLM2/ChatML) or <end_of_turn> (+<eos>) for Gemma 3."""
    v = tok.get_vocab()
    if "<|im_end|>" in v:
        return [v["<|im_end|>"]]
    return [v["<end_of_turn>"], tok.eos_token_id]


def _set_result(fut, val):
    if not fut.done():
        fut.set_result(val)


def _set_exc(fut, exc):
    if not fut.done():
        fut.set_exception(exc)


if __name__ == "__main__":
    # python engine.py build-int8 MODEL [--fp32-down all|N] [--cache-dir .cache/int8] [--calib data/val.jsonl]
    import argparse
    ap = argparse.ArgumentParser(description="Pre-build the int8 cache for a checkpoint (see load_int8_model)")
    ap.add_argument("cmd", choices=["build-int8"])
    ap.add_argument("model")
    ap.add_argument("--fp32-down", default="all")
    ap.add_argument("--alpha", type=float, default=0.8)
    ap.add_argument("--calib", default="data/val.jsonl")
    ap.add_argument("--cache-dir", default=".cache/int8")
    a = ap.parse_args()
    load_int8_model(a.model, fp32_down=a.fp32_down if a.fp32_down == "all" else int(a.fp32_down),
                    smooth_alpha=a.alpha, calib_path=a.calib, cache_dir=a.cache_dir)
