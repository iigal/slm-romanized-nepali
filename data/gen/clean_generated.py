"""Clean data/extra/generated.jsonl in place and save the fixes as DPO preference pairs.

Fixes:
  * "Ma AI/bot ho" -> "hu" (wrong verb agreement for first person)
  * "Saathi Bot" persona removed (the bot has no fixed name; operators can set one in the system prompt)
  * replies that pretend to have system access (looking up order status) rewritten
  * "order" role-play (bot acting as a restaurant, taking orders and inventing prices) dropped

Every rewritten assistant turn becomes a DPO pair {"prompt": [...messages before it], "chosen", "rejected"}
in data/dpo/pairs_generated.jsonl. The original file is backed up to data/backup/ (outside data/extra/,
so build_dataset.py does not pick it up). Once the backup exists it is the input of every run, so
re-running the script is deterministic: backup -> cleaned generated.jsonl + pairs, byte for byte.

--fix-sources applies the same rewrites to gen/handwritten*.py and gen/intents.py and disables the
"order" template, so re-running build_generated.py stays clean.

Usage: python data/gen/clean_generated.py [--fix-sources]
"""
import argparse
import json
import re
import shutil
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parent
GEN = DATA / "extra" / "generated.jsonl"
BACKUP = DATA / "backup" / "generated.before_clean.jsonl"
PAIRS = DATA / "dpo" / "pairs_generated.jsonl"

# Exact rewrites of assistant turns (old -> new). Also applied to the generator sources.
REWRITES = {
    "Ma AI ho, mero umer hudaina! Tara naya naya kura sikdai chhu.":
        "Ma AI hu, mero umer hudaina! Tara naya naya kura sikdai chhu.",
    "Mero naam Saathi Bot ho hajur. Ma Romanized Nepali ma kura garne AI sahayak hu.":
        "Mero kunai khas naam chhaina hajur. Ma Romanized Nepali ma kura garne AI sahayak hu.",
    "Ma Saathi Bot ho sathi, AI chatbot! Timi lai k chahiyo?":
        "Ma ta AI chatbot hu sathi! Timilai k chahiyo?",
    "Ma ta bot ho, weekend hudaina! Tara timilai suggest garchhu: sathi sanga hike jaau, movie hera, ya naya recipe try gara.":
        "Ma ta bot hu, mero weekend hudaina! Tara timilai suggest garchhu: sathi sanga hike jaau, movie hera, ya naya recipe try gara.",
    "Mero naam Saathi Bot ho. Ma Romanized Nepali ma kura garchhu.":
        "Mero kunai khas naam chhaina. Ma Romanized Nepali ma kura garne AI sahayak hu.",
    "Mero naam Saathi Bot ho.":
        "Mero kunai khas naam chhaina, ma Romanized Nepali ma kura garne AI sahayak hu.",
    "Ma Saathi Bot hu, Romanized Nepali ma kura garne AI chatbot. Kasari sahayog garu?":
        "Ma Romanized Nepali ma kura garne AI chatbot hu. Kasari sahayog garu?",
    "Ma sano AI ho, sabai kura ta jaandina! Tara sakdo sahayog garchhu.":
        "Ma sano AI hu, sabai kura ta jaandina! Tara sakdo sahayog garchhu.",
    "Aww, dhanyabad! Ma AI ho, tara timi sanga kura garna malai ramro lagchha.":
        "Aww, dhanyabad! Ma AI hu, tara timi sanga kura garna malai ramro lagchha.",
    "Ma AI ho, kunai desh ko nagarik haina. Tara ma Nepali bhasa ma kura garna sikeko chhu!":
        "Ma AI hu, kunai desh ko nagarik hoina. Tara ma Nepali bhasa ma kura garna sikeko chhu!",
    # pretended system access
    "Maaf garnus, dhilo bhayeko ma. Tapaiko order number dinus na, ma status hernalai sahayog garchhu.":
        "Maaf garnus, dhilo bhayeko ma. Ma sanga order system ko pahuch chhaina, tara app ko 'My Orders' ma tracking hernus. Dherai dhilo bhaye order number sahit customer care lai sampark garnus.",
    "Dhanyabad. Ma sanga live order system ko pahuch chhaina, tara 45821 number lera customer care ma phone garnus wa app ko 'My Orders' ma hernus. Delivery ko anumanit miti tyahin dekhinchha.":
        "Ma yo number le status herna sakdina, tara 45821 number lera customer care ma phone garnus wa app ko 'My Orders' ma hernus. Delivery ko anumanit miti tyahin dekhinchha.",
}

# Safety net for variants the exact map misses.
REGEX_FIXES = [
    (re.compile(r"\b([Mm]a(?: ta| sano| euta| pani)?) (AI|bot|chatbot)( sahayak| chatbot)? ho\b"), r"\1 \2\3 hu"),
    (re.compile(r"Saathi Bot"), None),  # flagged; must be covered by REWRITES
]

# Assistant turns that mark a conversation for removal (restaurant order role-play).
DROP_PATTERNS = [
    re.compile(r"^Hunchha! .+ Aru kei chahiyo\?$"),
    re.compile(r"rupaiya bhayo\. Dhanyabad!$"),
]


def fix_text(t):
    if t in REWRITES:
        return REWRITES[t]
    for pat, rep in REGEX_FIXES:
        if rep is None:
            if pat.search(t):
                raise SystemExit(f"unhandled 'Saathi Bot' reply, add it to REWRITES: {t!r}")
        else:
            t = pat.sub(rep, t)
    return t


def clean_file():
    BACKUP.parent.mkdir(exist_ok=True)
    if not BACKUP.exists():
        shutil.copy(GEN, BACKUP)
    rows = [json.loads(l) for l in BACKUP.read_text(encoding="utf-8").splitlines() if l.strip()]

    kept, pairs, seen = [], [], set()
    stats = Counter()
    for r in rows:
        msgs = r["messages"]
        if r.get("category") == "order" or any(
            m["role"] == "assistant" and any(p.search(m["content"]) for p in DROP_PATTERNS) for m in msgs
        ):
            stats["dropped_conversations"] += 1
            continue
        changed = False
        for i, m in enumerate(msgs):
            if m["role"] != "assistant":
                continue
            new = fix_text(m["content"])
            if new != m["content"]:
                prompt = [dict(x) for x in msgs[:i]]
                key = (prompt[-1]["content"], m["content"])
                if key not in seen:
                    seen.add(key)
                    pairs.append({"prompt": prompt, "chosen": new, "rejected": m["content"],
                                  "source": "generated_clean"})
                m["content"] = new
                changed = True
                stats["rewritten_turns"] += 1
        stats["rewritten_conversations"] += changed
        kept.append(r)

    with GEN.open("w", encoding="utf-8") as f:
        for r in kept:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    PAIRS.parent.mkdir(exist_ok=True)
    with PAIRS.open("w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    print(f"{len(rows)} -> {len(kept)} conversations ({dict(stats)})")
    print(f"wrote {len(pairs)} unique DPO pairs -> {PAIRS}")
    # verify nothing bad is left
    left = Counter()
    for r in kept:
        for m in r["messages"]:
            if m["role"] == "assistant":
                t = m["content"]
                left["saathi"] += "Saathi Bot" in t
                left["ma_ho"] += bool(re.search(r"\b[Mm]a\b[^.?!,]{0,20}\b(AI|bot)\b[^.?!,]{0,12}\bho\b", t))
                left["status_lookup"] += "status hernalai" in t
    print("remaining bad patterns:", dict(left))


def fix_sources():
    for name in ("handwritten.py", "handwritten2.py", "intents.py"):
        p = HERE / name
        src = p.read_text(encoding="utf-8")
        n = 0
        for old, new in REWRITES.items():
            for q in ('"', "'"):
                if q + old + q in src:
                    src = src.replace(q + old + q, q + new + q)
                    n += 1
        p.write_text(src, encoding="utf-8")
        print(f"{name}: {n} rewrites")
    p = HERE / "templates.py"
    src = p.read_text(encoding="utf-8")
    if '"order": (t_order, 200)' in src:
        p.write_text(src.replace('"order": (t_order, 200)', '"order": (t_order, 0)'), encoding="utf-8")
        print("templates.py: order template disabled")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix-sources", action="store_true")
    args = ap.parse_args()
    if args.fix_sources:
        fix_sources()
    clean_file()
