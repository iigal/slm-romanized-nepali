"""Validate data/extra/agent_*.jsonl and data/extra/pending/agent_*.jsonl: JSON, role alternation,
no Devanagari/emoji in assistant, duplicate first-user messages (within + across files), eval-prompt
contamination (exact, and near-copies with difflib ratio >= NEAR), length mix, share of Devanagari user turns."""
import json, re, sys
from difflib import SequenceMatcher
NEAR = 0.75
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import ast
_src = (ROOT / "eval_model.py").read_text(encoding="utf-8")
_node = next(n for n in ast.parse(_src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CASES")
CASES = ast.literal_eval(_node.value)
EVALS = {u[-1].strip().lower().rstrip("?.!") for _, u, _ in CASES}
_v2 = ROOT / "eval" / "prompts.jsonl"
if _v2.exists():  # v2 eval set: every user turn of >= 12 chars
    for _l in _v2.read_text(encoding="utf-8").splitlines():
        if _l.strip():
            EVALS |= {u.strip().lower().rstrip("?.!") for u in json.loads(_l)["turns"] if len(u.strip()) >= 12}
DEV = re.compile(r"[ऀ-ॿ]")
SMS = re.compile(r"\b[a-z]*x(?:a|u|au|an|ain|ina)\b|\b(?:hjr|mlai|tmi|ksto)\b", re.I)  # SMS spellings
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")
files = sorted((ROOT / "data/extra").glob("agent_*.jsonl")) + sorted((ROOT / "data/extra/pending").glob("agent_*.jsonl"))
EVAL_LIST = sorted(EVALS)
def near_eval(t):
    t = t.strip().lower().rstrip("?.!")
    return max((SequenceMatcher(None, t, e).ratio(), e) for e in EVAL_LIST)
seen = {}
for f in files:
    n, bad, near, turns, dev_user, users = 0, [], [], Counter(), 0, 0
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        try: msgs = json.loads(line)["messages"]
        except Exception as e: bad.append((i, f"json: {e}")); continue
        n += 1
        roles = [m["role"] for m in msgs]
        if roles != ["user", "assistant"] * (len(msgs) // 2) or len(msgs) % 2: bad.append((i, "roles"))
        for m in msgs:
            if m["role"] == "assistant" and DEV.search(m["content"]): bad.append((i, "devanagari"))
            if m["role"] == "assistant" and EMOJI.search(m["content"]): bad.append((i, "emoji"))
            if m["role"] == "assistant" and SMS.search(m["content"]): bad.append((i, f"sms spelling: {SMS.search(m['content']).group()}"))
            if m["role"] == "user" and m["content"].strip().lower().rstrip("?.!") in EVALS: bad.append((i, "EVAL PROMPT"))
            elif m["role"] == "user":
                r, e = near_eval(m["content"])
                if r >= NEAR and len(m["content"].strip()) >= 10:
                    near.append((i, f"near eval {r:.2f}: {m['content']!r} ~ {e!r}"))
            if m["role"] == "user":
                users += 1; dev_user += bool(DEV.search(m["content"]))
        k = msgs[0]["content"].strip().lower()
        if k in seen and len(k.split()) > 2: bad.append((i, f"dup first msg (also {seen[k]})"))
        seen.setdefault(k, f"{f.name}:{i}")
        x = len(msgs) // 2; turns["1" if x == 1 else "2-3" if x <= 3 else "4+"] += 1
    print(f"{f.relative_to(ROOT / 'data/extra')}: {n} convs, turns {dict(turns)}, devanagari user turns {dev_user}/{users}, problems {len(bad)}, near-eval to review {len(near)}")
    for b in bad[:10]: print("   ", b)
    for b in near: print("    REVIEW", b)
