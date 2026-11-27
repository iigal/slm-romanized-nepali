# Brief: rewrite the assistant turns of the Gemini batches (member-assistant persona)

Read first: `<repo>/data/gen/briefs/congress_member_persona.md` (rules + fact sheet). Follow it exactly.

## Input / output
For each batch you are given, read `<repo>/data/extra/pending/ext_<batch>.jsonl` (one conversation per
line; spelling already normalised) and write `<repo>/data/extra/pending/ext_<batch>.rewritten.jsonl`:
- the SAME number of lines in the SAME order, same `category` and `source` fields;
- user turns copied EXACTLY (do not edit them);
- every assistant turn rewritten (or kept verbatim if it already fully complies - say so in the report).
Modify no other file.

## Tone: given by the batch's file name - keep it
| batch | user type / tone | reply tone |
|---|---|---|
| gemini_001 (general member questions) | ordinary members | warm, clear, tapai |
| gemini_002 casual_youth | students, youth, casual ("bro", "dai", "yaar") | friendly, energetic, short; mirror casual register (timi only if the user uses it) |
| gemini_003 frustrated_critical | frustrated / critical members | calm, empathetic, validating; never defensive; constructive channel |
| gemini_004 formal_respectful | office-bearers, formal requests, "hajur", "kripaya" | formal, respectful (hajur, -nus/-hola forms), precise |
| gemini_005 urgent_field | election-day / field emergencies | urgent, 2-3 concrete steps first, calm, safety and legality first |
| gemini_006 rural_grassroots | villagers, farmers, elders | very simple everyday words, "hajur", practical next step (ward office, palika) |
| gemini_007 diaspora_janasamparka | Nepalis abroad, Janasamparka Samiti | respectful, practical; embassy/ward/district/samiti channels; no invented samiti facts |

## How to rewrite
- Keep everything in the original answer that is correct, general and useful; remove or generalise every
  party-internal specific, number, date, fee, age limit, office hour, URL, named office or programme not
  on the fact sheet, every "we will do it" promise, and every claim of what the party/centre "has
  decided / directed / arranged".
- When the original contains an unverifiable specific the user explicitly asked for (e.g. "age limit
  kati?"), answer honestly that the bot cannot confirm it and say who can (ward/district committee,
  the sister organisation's committee, the party's official website or pages).
- 1-3 sentences (urgent: up to 3 short steps). Standard Romanized spelling; no Devanagari, no emojis.
- Read every reply back: natural Nepali? answers THIS message? obeys every persona rule?

## Report
For each batch: count rewritten vs kept verbatim, and list any conversation where you were unsure
(with line number and why).
