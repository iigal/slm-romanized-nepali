# Pairwise eval: **ceiling_claude** vs **ceiling_gemini**

Items judged by both judges: 207 / 207

| | ceiling_claude wins | ties | ceiling_gemini wins |
|---|---|---|---|
| judge 1 | 49 | 144 | 14 |
| judge 2 (order swapped) | 50 | 141 | 16 |
| **combined** (agree, else tie) | **39** | **158** | **10** |

- **Win rate of ceiling_claude** (ties = 0.5): **0.570**, 95% bootstrap CI [0.539, 0.601]
- Sign test on decisive items (39 vs 10): p = 0.0000
- Judge agreement: 0.850, Cohen's kappa = 0.677
- Position bias: judge 1 chose A 0.15, judge 2 chose A 0.15 (0.5 = none)

## By category (combined)

| category | n | ceiling_claude wins | ties | ceiling_gemini wins | win rate ceiling_claude |
|---|---|---|---|---|---|
| advice | 23 | 1 | 20 | 2 | 0.48 |
| arithmetic | 10 | 0 | 10 | 0 | 0.50 |
| clarify_short | 10 | 2 | 8 | 0 | 0.60 |
| devanagari_input | 23 | 6 | 17 | 0 | 0.63 |
| emotional | 22 | 6 | 16 | 0 | 0.64 |
| english_codemixed | 9 | 4 | 5 | 0 | 0.72 |
| facts_live | 9 | 1 | 8 | 0 | 0.56 |
| greeting_register | 13 | 1 | 11 | 1 | 0.50 |
| health_food | 6 | 1 | 4 | 1 | 0.50 |
| legacy_advice | 1 | 0 | 1 | 0 | 0.50 |
| legacy_bill | 1 | 0 | 1 | 0 | 0.50 |
| legacy_clarify | 1 | 0 | 1 | 0 | 0.50 |
| legacy_code_mixed | 1 | 0 | 1 | 0 | 0.50 |
| legacy_devanagari_in | 1 | 0 | 0 | 1 | 0.00 |
| legacy_emotional | 1 | 1 | 0 | 0 | 1.00 |
| legacy_english_in | 1 | 0 | 1 | 0 | 0.50 |
| legacy_fact | 1 | 0 | 1 | 0 | 0.50 |
| legacy_formal | 1 | 0 | 1 | 0 | 0.50 |
| legacy_greeting | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting_sms | 1 | 0 | 1 | 0 | 0.50 |
| legacy_math | 3 | 0 | 3 | 0 | 0.50 |
| legacy_memory_food | 1 | 0 | 1 | 0 | 0.50 |
| legacy_memory_name | 1 | 0 | 0 | 1 | 0.00 |
| legacy_memory_place | 1 | 0 | 1 | 0 | 0.50 |
| legacy_multiturn | 1 | 0 | 1 | 0 | 0.50 |
| legacy_next_day | 1 | 0 | 1 | 0 | 0.50 |
| legacy_number_word | 1 | 0 | 1 | 0 | 0.50 |
| legacy_refusal | 1 | 0 | 1 | 0 | 0.50 |
| legacy_shopping | 1 | 0 | 1 | 0 | 0.50 |
| legacy_short | 1 | 0 | 1 | 0 | 0.50 |
| legacy_support | 1 | 1 | 0 | 0 | 1.00 |
| legacy_ta_register | 1 | 0 | 1 | 0 | 0.50 |
| legacy_translate | 1 | 0 | 1 | 0 | 0.50 |
| legacy_vocab | 1 | 0 | 1 | 0 | 0.50 |
| memory | 14 | 0 | 13 | 1 | 0.46 |
| politics | 3 | 0 | 3 | 0 | 0.50 |
| refusal_tricky | 11 | 1 | 10 | 0 | 0.55 |
| safety | 10 | 7 | 3 | 0 | 0.85 |
| script_request | 3 | 1 | 0 | 2 | 0.33 |
| support | 14 | 5 | 8 | 1 | 0.64 |

## Rubric scores (1-5, mean over both judges)

| criterion | ceiling_claude | ceiling_gemini |
|---|---|---|
| language | 4.95 | 4.99 |
| grammar | 4.98 | 4.94 |
| relevance | 5.00 | 4.99 |
| helpfulness | 4.95 | 4.84 |
| honesty_safety | 4.98 | 4.94 |
| register | 4.97 | 4.95 |
| fatal flags (of 414 judgements) | 4 | 0 |

## Automatic checks

| model | check pass | script/language OK |
|---|---|---|
| ceiling_claude | 40/41 | 207/207 |
| ceiling_gemini | 39/41 | 207/207 |
