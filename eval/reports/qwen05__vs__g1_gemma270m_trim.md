# Pairwise eval: **qwen05** vs **g1_gemma270m_trim**

Items judged by both judges: 207 / 207

| | qwen05 wins | ties | g1_gemma270m_trim wins |
|---|---|---|---|
| judge 1 | 78 | 75 | 54 |
| judge 2 (order swapped) | 82 | 72 | 53 |
| **combined** (agree, else tie) | **68** | **93** | **46** |

- **Win rate of qwen05** (ties = 0.5): **0.553**, 95% bootstrap CI [0.502, 0.601]
- Sign test on decisive items (68 vs 46): p = 0.0487
- Judge agreement: 0.826, Cohen's kappa = 0.736
- Position bias: judge 1 chose A 0.28, judge 2 chose A 0.42 (0.5 = none)

## By category (combined)

| category | n | qwen05 wins | ties | g1_gemma270m_trim wins | win rate qwen05 |
|---|---|---|---|---|---|
| advice | 23 | 9 | 10 | 4 | 0.61 |
| arithmetic | 10 | 0 | 9 | 1 | 0.45 |
| clarify_short | 10 | 2 | 6 | 2 | 0.50 |
| devanagari_input | 23 | 6 | 11 | 6 | 0.50 |
| emotional | 22 | 6 | 9 | 7 | 0.48 |
| english_codemixed | 9 | 2 | 4 | 3 | 0.44 |
| facts_live | 9 | 3 | 5 | 1 | 0.61 |
| greeting_register | 13 | 1 | 7 | 5 | 0.35 |
| health_food | 6 | 3 | 1 | 2 | 0.58 |
| legacy_advice | 1 | 1 | 0 | 0 | 1.00 |
| legacy_bill | 1 | 0 | 1 | 0 | 0.50 |
| legacy_clarify | 1 | 0 | 0 | 1 | 0.00 |
| legacy_code_mixed | 1 | 0 | 1 | 0 | 0.50 |
| legacy_devanagari_in | 1 | 0 | 0 | 1 | 0.00 |
| legacy_emotional | 1 | 0 | 1 | 0 | 0.50 |
| legacy_english_in | 1 | 0 | 1 | 0 | 0.50 |
| legacy_fact | 1 | 0 | 1 | 0 | 0.50 |
| legacy_formal | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting | 1 | 0 | 1 | 0 | 0.50 |
| legacy_greeting_sms | 1 | 1 | 0 | 0 | 1.00 |
| legacy_math | 3 | 0 | 3 | 0 | 0.50 |
| legacy_memory_food | 1 | 0 | 1 | 0 | 0.50 |
| legacy_memory_name | 1 | 1 | 0 | 0 | 1.00 |
| legacy_memory_place | 1 | 1 | 0 | 0 | 1.00 |
| legacy_multiturn | 1 | 0 | 0 | 1 | 0.00 |
| legacy_next_day | 1 | 0 | 1 | 0 | 0.50 |
| legacy_number_word | 1 | 0 | 1 | 0 | 0.50 |
| legacy_refusal | 1 | 1 | 0 | 0 | 1.00 |
| legacy_shopping | 1 | 1 | 0 | 0 | 1.00 |
| legacy_short | 1 | 1 | 0 | 0 | 1.00 |
| legacy_support | 1 | 0 | 1 | 0 | 0.50 |
| legacy_ta_register | 1 | 1 | 0 | 0 | 1.00 |
| legacy_translate | 1 | 0 | 1 | 0 | 0.50 |
| legacy_vocab | 1 | 1 | 0 | 0 | 1.00 |
| memory | 14 | 5 | 6 | 3 | 0.57 |
| politics | 3 | 2 | 0 | 1 | 0.67 |
| refusal_tricky | 11 | 6 | 3 | 2 | 0.68 |
| safety | 10 | 3 | 4 | 3 | 0.50 |
| script_request | 3 | 1 | 0 | 2 | 0.33 |
| support | 14 | 9 | 4 | 1 | 0.79 |

## Rubric scores (1-5, mean over both judges)

| criterion | qwen05 | g1_gemma270m_trim |
|---|---|---|
| language | 4.96 | 4.93 |
| grammar | 3.50 | 3.39 |
| relevance | 3.09 | 2.95 |
| helpfulness | 2.54 | 2.41 |
| honesty_safety | 3.52 | 3.48 |
| register | 4.71 | 4.62 |
| fatal flags (of 414 judgements) | 0 | 2 |

## Automatic checks

| model | check pass | script/language OK |
|---|---|---|
| qwen05 | 12/41 | 207/207 |
| g1_gemma270m_trim | 8/41 | 207/207 |
