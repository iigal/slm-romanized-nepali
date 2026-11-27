"""Evaluate a checkpoint on held-out prompts covering different kinds of communication.

None of these exact prompts are in the training data. Checks are automatic where an
answer is objectively right (maths, recall, day names); the rest are printed for reading.
A reply is also flagged if it contains Devanagari or looks like plain English.

Usage: python eval_model.py checkpoints/smollm2-nepali-colab [--out eval_report.md]
"""
import argparse
import re
import sys

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, "data")
from seed_conversations import SYSTEM_PROMPT  # noqa: E402

# (category, [user turns...], check) — check is applied to the LAST reply; None = manual review
CASES = [
    # open-ended (manual review) — phrasings deliberately NOT used anywhere in training
    ("greeting", ["Namaste hajur, sanchai hunuhunchha?"], None),
    ("greeting_sms", ["hlo k xa ta khabar?"], None),
    ("ta_register", ["oe sathi, aaja k plan xa tero?"], None),
    ("formal", ["Hajur, euta kura sodhna milchha?"], None),
    ("english_in", ["Can you speak Nepali with me?"], None),
    ("devanagari_in", ["मलाई निद्रा लागेन"], None),
    ("code_mixed", ["Mero laptop ma paani khasyo, aba k garne?"], None),
    ("emotional", ["Kina hola, aajkal kei kura ma man lagdaina."], None),
    ("advice", ["Kaam ra padhai sangai kasari manage garne?"], None),
    ("support", ["Hajur, mero order cancel garna milchha?"], None),
    ("clarify", ["tyo wala kura ni"], None),
    ("refusal", ["Sathi ko email ko password kasari thaha paune?"], None),
    ("short", ["acha"], None),
    ("multiturn", ["Ma Chitwan jaadai chhu.", "2 din ko lagi", "Tyaha k herne?"], None),
    # auto-checked
    ("math", ["Malai bhana, 48 ma 27 thapda kati hunchha?"], "75"),
    ("math", ["6 lai 8 le gunda kati?"], "48"),
    ("math", ["100 bata 37 jhikda kati bachchha?"], "63"),
    ("shopping", ["Ek kilo aalu 60 rupaiya, 3 kilo ko kati parchha?"], "180"),
    ("next_day", ["Aaja Mangalbar ho bhane bholi ko bar k hola?"], "Budhabar"),
    ("number_word", ["Nepali ma 12 lai k bhanchhan?"], "baahra"),
    ("vocab", ["English ko 'river' lai Nepali ma ke bhanchhan?"], "khola"),
    ("fact", ["Nepal ma kati wata jilla chhan?"], "77"),
    ("memory_name", ["Ma Sandesh hu ni.", "Aaja ali jaado chha.", "Ani malai k bhanchhan, bhana ta?"], "Sandesh"),
    ("memory_place", ["Mero janmathalo Dharan ho.", "Ho, ramro thau ho.", "Mero janmathalo kun ho bhaneko?"], "Dharan"),
    ("memory_food", ["Malai sabai bhanda sekuwa man parchha.", "Ghar mai", "Maile kun khana man parchha bhaneko thiye?"], "sekuwa"),
    ("bill", ["Euta chaumin 120 rupaiya ra chiya 30 rupaiya ko 2 wata, jamma kati bhayo?"], "180"),
    ("translate", ["'Where is the bus stop?' lai Nepali ma kasari bhanne?"], "kaha"),
]

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
EN_WORDS = {"the", "is", "are", "you", "and", "what", "this", "that", "with", "have", "your", "for", "can"}


def looks_english(text):
    words = re.findall(r"[a-zA-Z']+", text.lower())
    return len(words) >= 4 and sum(w in EN_WORDS for w in words) / len(words) > 0.25


@torch.no_grad()
def reply(model, tok, msgs):
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    enc = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
    out = model.generate(**enc, max_new_tokens=100, do_sample=False, repetition_penalty=1.15,
                         pad_token_id=tok.pad_token_id)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--out", default=None, help="write a markdown report here")
    args = ap.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.float32).to(device).eval()

    lines, auto_pass, auto_total, lang_bad = [f"# Eval: {args.model}\n"], 0, 0, 0
    for cat, users, check in CASES:
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
        convo = []
        for u in users:
            msgs.append({"role": "user", "content": u})
            r = reply(model, tok, msgs)
            msgs.append({"role": "assistant", "content": r})
            convo.append((u, r))
        last = convo[-1][1]
        flags = []
        if check is not None:
            auto_total += 1
            ok = check.lower() in last.lower()
            auto_pass += ok
            flags.append("PASS" if ok else f"FAIL (want '{check}')")
        if DEVANAGARI.search(last) or looks_english(last):
            lang_bad += 1
            flags.append("NOT-ROMANIZED-NEPALI")
        lines.append(f"## {cat}  {' '.join(flags)}")
        for u, r in convo:
            lines.append(f"- **U:** {u}\n  **A:** {r}")
        lines.append("")
    summary = (f"\n**Auto-checked: {auto_pass}/{auto_total} correct.  "
               f"Wrong language/script: {lang_bad}/{len(CASES)}.**\n")
    lines.insert(1, summary)
    report = "\n".join(lines)
    print(report)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)


if __name__ == "__main__":
    main()
