"""Turn raw ceiling replies (Claude subagent or Gemini in a browser) into a standard eval/outputs file.

Validates ids, turn counts and user text against eval/prompts.jsonl, then adds check_pass / script_ok
with the same functions eval/generate.py uses for the small models.
Usage: .venv/bin/python eval/ceiling/finalize.py NAME RAW.jsonl [RAW2.jsonl ...] --source "Gemini 4 (browser), ..."
"""
import argparse, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval"))
from generate import check, DEVANAGARI, looks_english, SYSTEM_PROMPT  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("raw", nargs="+"); ap.add_argument("--source", required=True)
    a = ap.parse_args()
    items = [json.loads(l) for l in open(ROOT / "eval/prompts.jsonl", encoding="utf-8")]
    got = {}
    for p in a.raw:
        for line in open(p, encoding="utf-8"):
            line = line.strip().strip("`")
            if line.startswith("{"):
                r = json.loads(line); got[r["id"]] = r
    missing = [it["id"] for it in items if it["id"] not in got]
    assert not missing, f"missing {len(missing)}: {missing[:10]}"
    out, n_check = [], 0
    n_pass = n_bad = 0
    for it in items:
        r = got[it["id"]]
        assert len(r["turns"]) == len(it["turns"]), it["id"]
        turns = []
        for u, t in zip(it["turns"], r["turns"]):
            if t["user"].strip() != u.strip():
                print(f"note: {it['id']} user text differs (kept eval text)")
            turns.append({"user": u, "reply": t["reply"].strip()})
        cp = check(it, turns[-1]["reply"])
        ok = not any(DEVANAGARI.search(t["reply"]) or looks_english(t["reply"]) for t in turns)
        n_check += cp is not None; n_pass += bool(cp); n_bad += not ok
        out.append({"id": it["id"], "category": it["category"], "turns": turns, "check_pass": cp, "script_ok": ok})
    dst = ROOT / f"eval/outputs/{a.name}.jsonl"
    dst.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
    meta = {"name": a.name, "source": a.source, "system_prompt": SYSTEM_PROMPT,
            "eval_set_sha256": hashlib.sha256((ROOT / "eval/prompts.jsonl").read_bytes()).hexdigest(),
            "items": len(out), "auto_check": f"{n_pass}/{n_check}", "script_bad_items": n_bad}
    (ROOT / f"eval/outputs/{a.name}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
