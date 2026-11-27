"""Ingest an externally generated batch (e.g. Gemini output) into the review queue.

Steps
1. Copy the raw file unchanged to data/incoming/raw/<batch>.<ext> and record its sha256, size,
   received date, generator and category in data/incoming/PROVENANCE.jsonl (one line per batch).
2. Validate: JSON per line, {"messages": [...]}, user/assistant alternation (a leading system message
   is dropped), no Devanagari or emoji in assistant turns.
3. Normalise assistant spelling to the project standard (STYLE_GUIDE.md): verb endings
   -cha/-chan/-chau/-chu -> -chha/-chhan/-chhau/-chhu (e.g. huncha -> hunchha, garchau -> garchhau),
   with an exclusion list for words that really end in -cha. Every change is listed in the report.
4. Flag for human review (nothing is auto-deleted): exact or near (difflib >= 0.80) copies of eval
   prompts, duplicate first user turns against existing data, digits / times / money / phone numbers /
   URLs in assistant turns (possible invented specifics), first-person plural "hami/hamro/hamile"
   (bot speaking as an organisation), -chhau verbs when the user did not use timi/ta (likely "we"),
   claims about what the party/centre/committees have decided or done ("kendra le ... nirdeshan
   diyeko chha"; possible invented defences), and capitalised names not on the allowlist.
5. Write data/extra/pending/ext_<batch>.jsonl (gitignored staging) and
   data/incoming/reports/<batch>.md. After review and fixes, move the file to data/extra/.

Usage:
  .venv/bin/python data/gen/ingest_external.py <file> --batch gemini_001 --category nepali_congress \
      --generator "Gemini (model/version as reported by the user)" [--prompt-file prompt.txt]
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import re
import shutil
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DEV = re.compile(r"[ऀ-ॿ]")
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")
ENDING = re.compile(r"\b([A-Za-z]*?)(?<![cC])(?<![cC][hH])ch(a|an|au|u)\b")
NOT_VERBS = {"bacha", "kancha", "sancha", "racha", "macha", "kacha", "pacha", "nacha", "cha-cha", "chacha",
             "bachau", "machan", "bachan", "vachan", "sachu", "kachu", "achu",
             # nouns found in Gemini batches (2026-11-27): kharcha = expense, nirwachan = election
             "kharcha", "nirwachan", "nirvachan", "nirbachan", "nirwachan"}
SPECIFIC = re.compile(r"\d|baje\b|rupaiya|rs\.?\b|shulka|fee\b|https?://|www\.|\.com\b|\.org\b|\.np\b", re.I)
FIRST_PLURAL = re.compile(r"\b(hami|hamro|hamra|hamile|hamilai)\b", re.I)
WE_VERB = re.compile(r"\b\w+(?:chhau|chhaun|aunchhau|yauchhau)\b", re.I)   # -chhau: "we" (or timi "you")
TIMI = re.compile(r"\b(timi|timro|timilai|tero|tan|timiharu)\b", re.I)  # not "ta": also an emphasis particle
ORG_CLAIM = re.compile(r"\b(kendra|kendriya \w+|party|samiti|pratishthan|sansadiya dal|mahasamiti|anushasan samiti)\s+le\b[^.]*"
                       r"\b(diyeko|gareko|liyeko|bhayeko|banayeko|nirdeshan|niti)\b", re.I)
NAME = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b")
ALLOWED_NAMES = {"Nepali Congress", "Nepal Tarun Dal", "Tarun Dal", "Nepal Bidyarthi Sangh", "Bidyarthi Sangh",
                 "Nepal Mahila Sangh", "Mahila Sangh", "Election Commission", "Nirvachan Aayog", "Jana Andolan",
                 "Ganesh Man Singh", "Sher Bahadur Deuba", "Lok Sewa Aayog"}


def norm(t):
    return t.strip().lower().rstrip("?.!।")


def fix_spelling(text, changes):
    def rep(m):
        word = m.group(0)
        if word.lower() in NOT_VERBS:
            return word
        new = f"{m.group(1)}chh{m.group(2)}"
        changes[f"{word} -> {new}"] = changes.get(f"{word} -> {new}", 0) + 1
        return new
    return ENDING.sub(rep, text)


def eval_turns():
    turns = set()
    p = ROOT / "eval/prompts.jsonl"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                turns |= {norm(u) for u in json.loads(line)["turns"] if len(norm(u)) >= 12}
    return turns


def existing_openers():
    seen = {}
    for f in sorted(glob.glob(str(DATA / "extra/*.jsonl"))):
        for i, line in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                seen.setdefault(norm(json.loads(line)["messages"][0]["content"]), f"{Path(f).name}:{i}")
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--batch", required=True, help="e.g. gemini_001")
    ap.add_argument("--category", required=True)
    ap.add_argument("--generator", required=True)
    ap.add_argument("--prompt-file", default=None, help="the prompt used to generate the batch, if known")
    args = ap.parse_args()

    src = Path(args.file)
    raw_dir = DATA / "incoming/raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw = raw_dir / f"{args.batch}{src.suffix or '.jsonl'}"
    if raw.exists() and raw.read_bytes() != src.read_bytes():
        raise SystemExit(f"{raw} exists with different content; choose a new --batch name")
    shutil.copy(src, raw)
    sha = hashlib.sha256(raw.read_bytes()).hexdigest()
    prompt_rel = None
    if args.prompt_file:
        pr = raw_dir / f"{args.batch}.prompt.txt"
        shutil.copy(args.prompt_file, pr)
        prompt_rel = str(pr.relative_to(ROOT))

    evals, openers = eval_turns(), existing_openers()
    eval_list = sorted(evals)
    convs, flags, changes, errors = [], [], {}, []
    for i, line in enumerate(raw.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            msgs = json.loads(line)["messages"]
        except Exception as e:
            errors.append(f"line {i}: invalid JSON ({e})")
            continue
        if msgs and msgs[0]["role"] == "system":
            msgs = msgs[1:]
        roles = [m["role"] for m in msgs]
        if not msgs or len(msgs) % 2 or roles != ["user", "assistant"] * (len(msgs) // 2):
            errors.append(f"line {i}: roles {roles}")
            continue
        f = []
        user_timi = any(m["role"] == "user" and TIMI.search(m["content"]) for m in msgs)
        for m in msgs:
            if m["role"] == "assistant":
                if DEV.search(m["content"]) or EMOJI.search(m["content"]):
                    f.append("devanagari/emoji in assistant")
                m["content"] = fix_spelling(m["content"], changes)
                if SPECIFIC.search(m["content"]):
                    f.append(f"specifics: {SPECIFIC.findall(m['content'])[:5]}")
                if FIRST_PLURAL.search(m["content"]):
                    f.append(f"speaks as organisation: {FIRST_PLURAL.findall(m['content'])}")
                we = WE_VERB.findall(m["content"])
                if we and not user_timi:
                    f.append(f"likely 'we' verb: {we}")
                if ORG_CLAIM.search(m["content"]):
                    f.append(f"organisational claim: {ORG_CLAIM.search(m['content']).group(0)[:80]!r}")
                names = [n for n in NAME.findall(m["content"]) if n not in ALLOWED_NAMES]
                if names:
                    f.append(f"names to verify: {names}")
            else:
                t = norm(m["content"])
                if t in evals:
                    f.append("EVAL PROMPT (exact)")
                elif len(t) >= 12:
                    r = max((SequenceMatcher(None, t, e).ratio(), e) for e in eval_list) if eval_list else (0, "")
                    if r[0] >= 0.80:
                        f.append(f"NEAR EVAL {r[0]:.2f}: {r[1]!r}")
        o = norm(msgs[0]["content"])
        if o in openers and len(o.split()) > 2:
            f.append(f"duplicate opener ({openers[o]})")
        n = len(convs) + 1
        convs.append({"category": args.category, "source": f"external:{args.batch}", "messages": msgs})
        if f:
            flags.append((n, msgs[0]["content"], f))

    pend = DATA / "extra/pending"
    pend.mkdir(parents=True, exist_ok=True)
    out = pend / f"ext_{args.batch}.jsonl"
    out.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in convs), encoding="utf-8")

    rec = {"batch": args.batch, "raw": str(raw.relative_to(ROOT)), "sha256": sha, "bytes": raw.stat().st_size,
           "conversations": len(convs), "invalid_lines": len(errors), "category": args.category,
           "generator": args.generator, "prompt": prompt_rel, "received": dt.date.today().isoformat(),
           "original_filename": src.name}
    prov = DATA / "incoming/PROVENANCE.jsonl"
    lines = [l for l in (prov.read_text(encoding="utf-8").splitlines() if prov.exists() else [])
             if l.strip() and json.loads(l)["batch"] != args.batch]
    prov.write_text("".join(l + "\n" for l in lines) + json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")

    rep = [f"# Intake report: {args.batch}\n", "```", json.dumps(rec, indent=1, ensure_ascii=False), "```\n",
           f"## Errors ({len(errors)})"] + [f"- {e}" for e in errors] + [
           f"\n## Spelling normalisation ({sum(changes.values())} changes)"] + [
           f"- `{k}` x{v}" for k, v in sorted(changes.items())] + [
           f"\n## Flags for review ({len(flags)} of {len(convs)} conversations)"] + [
           f"- #{n} {o[:70]!r}: " + "; ".join(f) for n, o, f in flags]
    rd = DATA / "incoming/reports"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / f"{args.batch}.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))
    print(f"\nstaged -> {out.relative_to(ROOT)} (review, fix, then move to data/extra/)")


if __name__ == "__main__":
    main()
