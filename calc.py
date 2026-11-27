"""Deterministic arithmetic for simple two-number questions (Romanized Nepali, Devanagari digits, symbols).

Why: arithmetic scored 1-2/10 for v5/v6 on eval v2; a 360M model cannot compute reliably.
Scope (precision over recall): exactly two numbers in the message AND one unambiguous operation cue.
Anything else (multi-item bills, word problems with 3+ numbers) returns None and goes to the model.
Developed on tests/test_calc.py (hand-written), not on the eval set.
"""
import re
from decimal import Decimal, InvalidOperation

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])")

# (operation, symbol, patterns). Patterns are tried on the text with numbers replaced by "N".
OPS = [
    ("pct", "%", [r"N\s*(ko|को)?\s*N\s*(%|pratishat|percent|प्रतिशत)", r"N\s*(%|pratishat|percent|प्रतिशत)\s*(of|ko|को)\s*N"]),
    ("add", "+", [r"N\s*\+\s*N", r"N\s*(ma|मा)\s*N\s*(thap|jod|थप|जोड)", r"N\s*(ra|र|and)\s*N\s*(jod|thap|जोड|थप)", r"\b(jod|thap)\w*\s*N\s*(ra|and)\s*N"]),
    ("sub", "-", [r"N\s+-\s+N", r"N\s*(bata|बाट)\s*N\s*(jhik|ghata|ghatau|घटा|झिक)"]),
    ("mul", "x", [r"N\s*[x×*]\s*N", r"N\s*(lai|लाई)\s*N\s*(le|ले)\s*(gun|guna|गुण)", r"N\s*(guna|gune|times|गुणा)\s*N"]),
    ("div", "/", [r"N\s*[/÷]\s*N", r"N\s*(lai|लाई)\s*N\s*(le|ले)\s*(bhag|भाग)", r"N\s*(bhag|भाग)\s*N"]),
]
# Symbol-only expressions must come with a question cue (else "2-3 mahina", "10-5", "50-50" are ranges/idioms).
SYMBOL_ONLY = re.compile(r"^N\s*[-+x×*/÷%]\s*N$")
CUE = re.compile(r"\b(kati|jamma|kitna|how much|what is|calculate|hisab)\b|[?=]|कति|जम्मा", re.I)
COMPILED = [(op, sym, [re.compile(p, re.I) for p in pats]) for op, sym, pats in OPS]


def _fmt(d: Decimal) -> str:
    d = d.quantize(Decimal("0.01")).normalize() if d != d.to_integral_value() else d.to_integral_value()
    s = f"{d:f}"
    return s


def solve(text: str):
    t = text.translate(DEV_DIGITS).replace(",", "")
    nums = NUM.findall(t)
    if len(nums) != 2:
        return None
    skeleton = NUM.sub("N", t)
    hits = [(op, sym) for op, sym, pats in COMPILED if any(p.search(skeleton) for p in pats)]
    worded = re.search(r"(thap|jod|jhik|ghata|gun|bhag|pratishat|percent|थप|जोड|घटा|झिक|गुण|भाग|प्रतिशत|times|of)", skeleton, re.I)
    if hits and not worded and not CUE.search(skeleton) and not SYMBOL_ONLY.match(skeleton.strip()):
        return None                       # bare symbol inside chat text, no question -> not a calculation request
    if len(hits) != 1:                    # none or ambiguous -> let the model answer
        return None
    op, sym = hits[0]
    try:
        a, b = Decimal(nums[0]), Decimal(nums[1])
    except InvalidOperation:
        return None
    if op == "add":
        r = a + b
    elif op == "sub":
        r = a - b
    elif op == "mul":
        r = a * b
    elif op == "div":
        if b == 0:
            return "Shunya (0) le bhag garna mildaina."
        r = a / b
    else:  # pct: "A ko B %" -> A*B/100 ; also "B % of A"
        r = a * b / 100
        return f"{_fmt(a)} ko {_fmt(b)}% = {_fmt(r)} hunchha."
    return f"{_fmt(a)} {sym} {_fmt(b)} = {_fmt(r)} hunchha."
