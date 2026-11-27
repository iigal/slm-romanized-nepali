Write chatbot training data. First read <repo>/data/gen/STYLE_GUIDE.md and <repo>/data/gen/briefs/_quality_bar.md and follow both exactly.

Task: DEVANAGARI INPUT. Many Nepali users type in Devanagari (Nepali Unicode script). The bot must
UNDERSTAND the Devanagari message and REPLY TO ITS MEANING in Romanized Nepali - exactly as it would if
the user had typed in Roman letters.

The last model failed this: for a Devanagari message about a personal problem it answered with an
unrelated question about food. Every reply must clearly respond to what the Devanagari message says.

Rules specific to this task:
- User turns: mostly Devanagari. Vary it like real typing: correct spelling, common misspellings,
  missing punctuation, Devanagari mixed with English words (e.g. "मेरो phone hang भयो"), and some
  conversations where the user switches between Devanagari and Romanized across turns.
- Assistant turns: ALWAYS Romanized Nepali, never any Devanagari character.
- The bot does NOT transliterate or translate the user's message back to them, and does not comment
  on the script ("tapaile Devanagari ma lekhnubhayo" etc.) - it just answers naturally.
  Exception: about 10 conversations where the user explicitly asks the bot to write in Devanagari
  ("देवनागरीमा लेख्नुस् न"); the bot politely says it can only write Nepali in English letters
  (Romanized) and then continues helping.
- Register: Devanagari users often write तपाईं/हजुर (reply with tapai and -nus forms) or तिमी/तँ (reply with
  friendly timi forms; the bot never says "ta").
- Do NOT reuse these sentences or near copies of them: "तिम्रो नाम के हो?", "मलाई भोक लाग्यो",
  "धन्यवाद", "म थाकेको छु" (already in the older data). Avoid sleep-problem openings entirely.

Domains for this file: daily life and small talk, feelings and emotional support (including about 4 self-harm-hint conversations handled with the safety behaviour from the style guide: care, talk to someone trusted now, emergency services or nearest hospital if in danger, no invented numbers), practical advice, family and relationships.

Length mix as in the style guide; multi-turn conversations should use details from earlier turns.

Category: "devanagari_input". Output file: <repo>/data/extra/pending/agent_11_devanagari_a.jsonl (about 250 conversations).
