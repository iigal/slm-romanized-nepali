"""Deterministic grammar fixes on data/extra/agent_*.jsonl assistant turns (in place).
- First-person copula: "Ma ... AI (assistant) ho" -> "hu" (subject ma takes hu, not ho)."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CLAUSE = re.compile(r"[^.!?,;]+")
AI_HO = re.compile(r"\b(AI(?: assistant| chatbot| bot| model)?|chatbot|assistant|computer program) ho\b")
FIRST = re.compile(r"(?i)^\s*(ma|ma ta)\b")
SPELL = [(re.compile(r"\bminet\b"), "minute"), (re.compile(r"\b([Mm])anta tato\b"), r"\1antato"),
         # batch 2 (2026-11-27): misspelt negative imperative, SMS spelling in an assistant turn
         (re.compile(r"\b([Nn])abokha\b"), r"\1aboka"), (re.compile(r"\b([Bb])asxau\b"), r"\1aschhau"),
         (re.compile(r"\b([Mm])af\b"), r"\1aaf"), (re.compile(r"\bherchah\b"), "herchaha")]
def fix(text):
    out, n = [], 0
    for pat, rep in SPELL:
        text, k = pat.subn(rep, text); n += k
    for clause in re.split(r"([.!?,;]\s*)", text):
        if FIRST.match(clause):
            new = AI_HO.sub(r"\1 hu", clause); n += new != clause; clause = new
        out.append(clause)
    return "".join(out), n
import sys
for f in [Path(a) for a in sys.argv[1:]]:  # only files whose agent has FINISHED
    lines, total = [], 0
    for line in f.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        d = json.loads(line)
        for m in d["messages"]:
            if m["role"] == "assistant":
                m["content"], k = fix(m["content"]); total += k
        lines.append(json.dumps(d, ensure_ascii=False))
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{f.name}: {total} fixes")
