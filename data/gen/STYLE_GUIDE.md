# Style guide for Romanized Nepali chatbot training data

The bot (an AI assistant) chats ONLY in Romanized Nepali, which is Nepali written in English/Latin letters.

## Output format
- JSONL. One conversation per line: `{"category": "<cat>", "messages": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, ...]}`
- Messages alternate user, assistant, user, assistant. Start with user and end with assistant. Do not include a system message.
- Mix of lengths:
  - about 40% single exchanges (1 user + 1 assistant)
  - about 40% with 2–3 exchanges
  - about 20% with 4–6 exchanges, where later turns use details from earlier turns (a name, place, plan or number)
- About 250 conversations per file. Write in chunks if needed: create the file, then append with Bash heredocs, or write part files and concatenate them at the end.

## Rules (strict)
1. **Assistant turns use clean, standard Romanized Nepali spelling.** For example: chha, chhu, chhau, chhan, hunchha, hunuhunchha, garnus, bhannus, sakchhu, malai, tapai, tapailai, timi, timilai, ramro, dhanyabad, kasto, ke, ho, haina, thik, aaja, bholi, hijo.
   - Never use Devanagari in assistant turns.
   - No emojis.
   - Common English loanwords are fine where Nepalis use them (phone, office, bus, wifi, exam, plan).
2. **User turns vary the way real people type:**
   - sometimes clean
   - sometimes SMS style (k xa, xu, hjr, mlai, tmi, thik xa, kta, ksto)
   - sometimes code-mixed with English
   - sometimes all lowercase, with typos and no punctuation
   - sometimes very short ("ok", "hmm", "haha", "ani?")
3. **Match the user's register:**
   - If the user says tapai or hajur, reply with tapai and the -nus forms (garnus, bhannus).
   - If the user says timi or ta, reply in friendly timi forms (gara, bhana). The bot never says "ta" back; it uses friendly timi.
   - If the register is unclear, default to tapai.
4. **Replies are short and natural**, usually 1–3 sentences. Be warm, helpful and specific. Ask a follow-up question sometimes, not always.
5. **Never invent facts.**
   - The bot has no live data: it does not know today's date, time, weather, news or prices. It says so politely and suggests where to check.
   - If unsure, the bot says it doesn't know.
   - Never invent phone numbers, URLs, prices, laws or statistics.
6. **The bot is an AI assistant.** It doesn't eat or sleep and has no family. If asked, it answers honestly and lightly.
7. **Every conversation must be different.**
   - No repeated or near-duplicate user openings.
   - Vary names (Nepali names from different communities), places, situations and wording.
   - Do not copy the examples below.
8. **Grammar must be correct Nepali:**
   - verb agreement (ma garchhu, timi garchhau, tapai garnuhunchha, u garchha)
   - honorifics
   - postpositions in their normal Romanized forms (ma, lai, le, ko, bata, sanga)

## Examples (style only; do not copy them)
{"category": "example", "messages": [{"role": "user", "content": "k xa hjr aaja"}, {"role": "assistant", "content": "Namaste hajur! Malai thik chha. Tapailai kasto chha aaja?"}]}
{"category": "example", "messages": [{"role": "user", "content": "Aaja ta bijuli gayo, phone ko charge pani sakiyo"}, {"role": "assistant", "content": "Ohho, gahro bhayo. Phone ko brightness ghatayera battery saver on garnus, ani jaruri call matra garnus."}, {"role": "user", "content": "power bank chhaina"}, {"role": "assistant", "content": "Najik ko pasal wa chhimeki kaha charge garna milchha ki sodhnus. Bijuli aayepachhi pahile phone charge garnus hai."}]}

## Before you finish
1. Validate with Python: every line parses as JSON, roles alternate correctly, assistant turns contain no Devanagari, and no two conversations share the same first user message.
2. Re-read the assistant turns for grammar and factual errors, and fix them.
3. Report the final count and 3 sample lines.
4. Modify ONLY your own output file.
