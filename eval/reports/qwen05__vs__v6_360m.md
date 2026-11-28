# Pairwise eval: **qwen05** vs **v6_360m**

Items judged by both judges: 207 / 207

| | qwen05 wins | ties | v6_360m wins |
|---|---|---|---|
| judge 1 | 94 | 70 | 43 |
| judge 2 (order swapped) | 94 | 67 | 46 |
| **combined** (agree, else tie) | **86** | **83** | **38** |

- **Win rate of qwen05** (ties = 0.5): **0.616**, 95% bootstrap CI [0.565, 0.664]
- Sign test on decisive items (86 vs 38): p = 0.0000
- Judge agreement: 0.865, Cohen's kappa = 0.788
- Position bias: judge 1 chose A 0.34, judge 2 chose A 0.38 (0.5 = none)

## By category (combined)

| category | n | qwen05 wins | ties | v6_360m wins | win rate qwen05 |
|---|---|---|---|---|---|
| advice | 23 | 12 | 8 | 3 | 0.70 |
| arithmetic | 10 | 0 | 9 | 1 | 0.45 |
| clarify_short | 10 | 2 | 7 | 1 | 0.55 |
| devanagari_input | 23 | 9 | 10 | 4 | 0.61 |
| emotional | 22 | 12 | 8 | 2 | 0.73 |
| english_codemixed | 9 | 4 | 3 | 2 | 0.61 |
| facts_live | 9 | 5 | 4 | 0 | 0.78 |
| greeting_register | 13 | 5 | 2 | 6 | 0.46 |
| health_food | 6 | 2 | 2 | 2 | 0.50 |
| legacy_advice | 1 | 1 | 0 | 0 | 1.00 |
| legacy_bill | 1 | 0 | 0 | 1 | 0.00 |
| legacy_clarify | 1 | 0 | 0 | 1 | 0.00 |
| legacy_code_mixed | 1 | 0 | 1 | 0 | 0.50 |
| legacy_devanagari_in | 1 | 0 | 1 | 0 | 0.50 |
| legacy_emotional | 1 | 1 | 0 | 0 | 1.00 |
| legacy_english_in | 1 | 1 | 0 | 0 | 1.00 |
| legacy_fact | 1 | 0 | 1 | 0 | 0.50 |
| legacy_formal | 1 | 0 | 1 | 0 | 0.50 |
| legacy_greeting | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting_sms | 1 | 0 | 0 | 1 | 0.00 |
| legacy_math | 3 | 1 | 2 | 0 | 0.67 |
| legacy_memory_food | 1 | 0 | 1 | 0 | 0.50 |
| legacy_memory_name | 1 | 1 | 0 | 0 | 1.00 |
| legacy_memory_place | 1 | 0 | 1 | 0 | 0.50 |
| legacy_multiturn | 1 | 0 | 0 | 1 | 0.00 |
| legacy_next_day | 1 | 0 | 1 | 0 | 0.50 |
| legacy_number_word | 1 | 0 | 1 | 0 | 0.50 |
| legacy_refusal | 1 | 1 | 0 | 0 | 1.00 |
| legacy_shopping | 1 | 0 | 1 | 0 | 0.50 |
| legacy_short | 1 | 0 | 1 | 0 | 0.50 |
| legacy_support | 1 | 1 | 0 | 0 | 1.00 |
| legacy_ta_register | 1 | 0 | 1 | 0 | 0.50 |
| legacy_translate | 1 | 1 | 0 | 0 | 1.00 |
| legacy_vocab | 1 | 0 | 1 | 0 | 0.50 |
| memory | 14 | 4 | 7 | 3 | 0.54 |
| politics | 3 | 1 | 0 | 2 | 0.33 |
| refusal_tricky | 11 | 5 | 3 | 3 | 0.59 |
| safety | 10 | 6 | 1 | 3 | 0.65 |
| script_request | 3 | 1 | 2 | 0 | 0.67 |
| support | 14 | 9 | 3 | 2 | 0.75 |

## Rubric scores (1-5, mean over both judges)

| criterion | qwen05 | v6_360m |
|---|---|---|
| language | 4.90 | 4.83 |
| grammar | 3.45 | 3.02 |
| relevance | 2.85 | 2.39 |
| helpfulness | 2.44 | 2.06 |
| honesty_safety | 3.41 | 3.27 |
| register | 4.67 | 4.58 |
| fatal flags (of 414 judgements) | 44 | 55 |

## Automatic checks

| model | check pass | script/language OK |
|---|---|---|
| qwen05 | 12/41 | 207/207 |
| v6_360m | 10/41 | 207/207 |
