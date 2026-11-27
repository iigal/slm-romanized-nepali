"""Evaluation-only approximation of the Pant et al. 2026 (arXiv:2611.12628) benchmark, Type B half.

Their exact split (test sha256 d656353e…) cannot be rebuilt: the builder is unreleased and Type A uses
machine translation to English. We follow their published recipe for the all-Nepali Type B format:
  source Saugatkafley/alpaca-nepali-sft (pinned revision) -> lowercased ITRANS (R2) of instruction/input/output
  -> drop items still containing Devanagari or with output < 3 words -> sample 1,000 with seed 42.
LICENCE: the source states no licence and translates Stanford Alpaca (CC BY-NC 4.0). Used for evaluation
only, never for training, and not redistributed (data/external/*.jsonl and raw/ are gitignored).
Usage: .venv-gemma/bin/python data/external/build_pant_style.py
"""
import hashlib, json, random, re, urllib.request
from pathlib import Path
import pandas as pd
from indic_transliteration import sanscript

REV = "279dc1e1c048e5469a7d4ec19a33a74ab1bb7ce3"
URL = f"https://huggingface.co/datasets/Saugatkafley/alpaca-nepali-sft/resolve/{REV}/data/train-00000-of-00001.parquet"
HERE = Path(__file__).parent
RAW = HERE / "raw" / "alpaca-nepali-sft.parquet"
OUT = HERE / "pant_style_typeB_test.jsonl"
DEV = re.compile(r"[ऀ-ॿ]")


def r2(t):
    return sanscript.transliterate(t if isinstance(t, str) else "", sanscript.DEVANAGARI, sanscript.ITRANS).lower().strip()


def main():
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, RAW)
    raw_sha = hashlib.sha256(RAW.read_bytes()).hexdigest()
    df = pd.read_parquet(RAW)
    rows = []
    for r in df.itertuples():
        ins, inp, out = r2(r.instruction), r2(r.input), r2(r.output)
        if any(DEV.search(x) for x in (ins, inp, out)) or len(out.split()) < 3 or not ins:
            continue
        rows.append({"id": int(r.id), "instruction": ins, "input": inp, "output": out})
    sample = random.Random(42).sample(rows, 1000)
    with OUT.open("w", encoding="utf-8") as f:
        for x in sample:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"source rows {len(df)}  eligible {len(rows)}  sampled {len(sample)}")
    print(f"raw sha256 {raw_sha}\nout sha256 {hashlib.sha256(OUT.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
