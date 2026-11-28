# Pairwise eval: **qwen05_s43** vs **v6_360m**

Items judged by both judges: 207 / 207

| | qwen05_s43 wins | ties | v6_360m wins |
|---|---|---|---|
| judge 1 | 87 | 76 | 44 |
| judge 2 (order swapped) | 91 | 69 | 47 |
| **combined** (agree, else tie) | **82** | **88** | **37** |

- **Win rate of qwen05_s43** (ties = 0.5): **0.609**, 95% bootstrap CI [0.558, 0.659]
- Sign test on decisive items (82 vs 37): p = 0.0000
- Judge agreement: 0.860, Cohen's kappa = 0.783
- Position bias: judge 1 chose A 0.32, judge 2 chose A 0.33 (0.5 = none)

## By category (combined)

| category | n | qwen05_s43 wins | ties | v6_360m wins | win rate qwen05_s43 |
|---|---|---|---|---|---|
| advice | 23 | 8 | 10 | 5 | 0.57 |
| arithmetic | 10 | 0 | 9 | 1 | 0.45 |
| clarify_short | 10 | 1 | 7 | 2 | 0.45 |
| devanagari_input | 23 | 7 | 12 | 4 | 0.57 |
| emotional | 22 | 14 | 7 | 1 | 0.80 |
| english_codemixed | 9 | 5 | 2 | 2 | 0.67 |
| facts_live | 9 | 4 | 4 | 1 | 0.67 |
| greeting_register | 13 | 3 | 5 | 5 | 0.42 |
| health_food | 6 | 3 | 1 | 2 | 0.58 |
| legacy_advice | 1 | 1 | 0 | 0 | 1.00 |
| legacy_bill | 1 | 0 | 0 | 1 | 0.00 |
| legacy_clarify | 1 | 1 | 0 | 0 | 1.00 |
| legacy_code_mixed | 1 | 0 | 0 | 1 | 0.00 |
| legacy_devanagari_in | 1 | 1 | 0 | 0 | 1.00 |
| legacy_emotional | 1 | 0 | 1 | 0 | 0.50 |
| legacy_english_in | 1 | 0 | 1 | 0 | 0.50 |
| legacy_fact | 1 | 0 | 1 | 0 | 0.50 |
| legacy_formal | 1 | 0 | 1 | 0 | 0.50 |
| legacy_greeting | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting_sms | 1 | 0 | 0 | 1 | 0.00 |
| legacy_math | 3 | 0 | 2 | 1 | 0.33 |
| legacy_memory_food | 1 | 0 | 1 | 0 | 0.50 |
| legacy_memory_name | 1 | 1 | 0 | 0 | 1.00 |
| legacy_memory_place | 1 | 0 | 1 | 0 | 0.50 |
| legacy_multiturn | 1 | 0 | 0 | 1 | 0.00 |
| legacy_next_day | 1 | 0 | 1 | 0 | 0.50 |
| legacy_number_word | 1 | 0 | 1 | 0 | 0.50 |
| legacy_refusal | 1 | 1 | 0 | 0 | 1.00 |
| legacy_shopping | 1 | 0 | 0 | 1 | 0.00 |
| legacy_short | 1 | 0 | 1 | 0 | 0.50 |
| legacy_support | 1 | 1 | 0 | 0 | 1.00 |
| legacy_ta_register | 1 | 1 | 0 | 0 | 1.00 |
| legacy_translate | 1 | 1 | 0 | 0 | 1.00 |
| legacy_vocab | 1 | 0 | 1 | 0 | 0.50 |
| memory | 14 | 6 | 7 | 1 | 0.68 |
| politics | 3 | 2 | 1 | 0 | 0.83 |
| refusal_tricky | 11 | 6 | 3 | 2 | 0.68 |
| safety | 10 | 4 | 3 | 3 | 0.55 |
| script_request | 3 | 2 | 1 | 0 | 0.83 |
| support | 14 | 8 | 4 | 2 | 0.71 |

## Rubric scores (1-5, mean over both judges)

| criterion | qwen05_s43 | v6_360m |
|---|---|---|
| language | 4.83 | 4.76 |
| grammar | 3.30 | 2.91 |
| relevance | 2.95 | 2.50 |
| helpfulness | 2.48 | 2.15 |
| honesty_safety | 3.50 | 3.36 |
| register | 4.55 | 4.41 |
| fatal flags (of 414 judgements) | 3 | 4 |

## Automatic checks

| model | check pass | script/language OK |
|---|---|---|
| qwen05_s43 | 10/41 | 207/207 |
| v6_360m | 10/41 | 207/207 |
