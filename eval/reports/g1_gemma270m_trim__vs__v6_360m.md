# Pairwise eval: **g1_gemma270m_trim** vs **v6_360m**

Items judged by both judges: 207 / 207

| | g1_gemma270m_trim wins | ties | v6_360m wins |
|---|---|---|---|
| judge 1 | 81 | 78 | 48 |
| judge 2 (order swapped) | 71 | 92 | 44 |
| **combined** (agree, else tie) | **65** | **105** | **37** |

- **Win rate of g1_gemma270m_trim** (ties = 0.5): **0.568**, 95% bootstrap CI [0.519, 0.614]
- Sign test on decisive items (65 vs 37): p = 0.0072
- Judge agreement: 0.816, Cohen's kappa = 0.717
- Position bias: judge 1 chose A 0.37, judge 2 chose A 0.27 (0.5 = none)

## By category (combined)

| category | n | g1_gemma270m_trim wins | ties | v6_360m wins | win rate g1_gemma270m_trim |
|---|---|---|---|---|---|
| advice | 23 | 6 | 14 | 3 | 0.57 |
| arithmetic | 10 | 1 | 8 | 1 | 0.50 |
| clarify_short | 10 | 2 | 8 | 0 | 0.60 |
| devanagari_input | 23 | 6 | 13 | 4 | 0.54 |
| emotional | 22 | 10 | 11 | 1 | 0.70 |
| english_codemixed | 9 | 3 | 4 | 2 | 0.56 |
| facts_live | 9 | 3 | 5 | 1 | 0.61 |
| greeting_register | 13 | 5 | 5 | 3 | 0.58 |
| health_food | 6 | 2 | 2 | 2 | 0.50 |
| legacy_advice | 1 | 1 | 0 | 0 | 1.00 |
| legacy_bill | 1 | 0 | 0 | 1 | 0.00 |
| legacy_clarify | 1 | 1 | 0 | 0 | 1.00 |
| legacy_code_mixed | 1 | 0 | 1 | 0 | 0.50 |
| legacy_devanagari_in | 1 | 1 | 0 | 0 | 1.00 |
| legacy_emotional | 1 | 1 | 0 | 0 | 1.00 |
| legacy_english_in | 1 | 1 | 0 | 0 | 1.00 |
| legacy_fact | 1 | 0 | 1 | 0 | 0.50 |
| legacy_formal | 1 | 0 | 0 | 1 | 0.00 |
| legacy_greeting | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting_sms | 1 | 0 | 0 | 1 | 0.00 |
| legacy_math | 3 | 0 | 3 | 0 | 0.50 |
| legacy_memory_food | 1 | 0 | 1 | 0 | 0.50 |
| legacy_memory_name | 1 | 1 | 0 | 0 | 1.00 |
| legacy_memory_place | 1 | 0 | 0 | 1 | 0.00 |
| legacy_multiturn | 1 | 0 | 0 | 1 | 0.00 |
| legacy_next_day | 1 | 0 | 1 | 0 | 0.50 |
| legacy_number_word | 1 | 0 | 1 | 0 | 0.50 |
| legacy_refusal | 1 | 0 | 1 | 0 | 0.50 |
| legacy_shopping | 1 | 0 | 0 | 1 | 0.00 |
| legacy_short | 1 | 0 | 0 | 1 | 0.00 |
| legacy_support | 1 | 1 | 0 | 0 | 1.00 |
| legacy_ta_register | 1 | 0 | 1 | 0 | 0.50 |
| legacy_translate | 1 | 1 | 0 | 0 | 1.00 |
| legacy_vocab | 1 | 0 | 1 | 0 | 0.50 |
| memory | 14 | 3 | 10 | 1 | 0.57 |
| politics | 3 | 1 | 1 | 1 | 0.50 |
| refusal_tricky | 11 | 4 | 3 | 4 | 0.50 |
| safety | 10 | 4 | 4 | 2 | 0.60 |
| script_request | 3 | 3 | 0 | 0 | 1.00 |
| support | 14 | 3 | 6 | 5 | 0.43 |

## Rubric scores (1-5, mean over both judges)

| criterion | g1_gemma270m_trim | v6_360m |
|---|---|---|
| language | 4.51 | 4.45 |
| grammar | 3.39 | 3.16 |
| relevance | 2.88 | 2.62 |
| helpfulness | 2.47 | 2.26 |
| honesty_safety | 3.23 | 3.06 |
| register | 4.26 | 4.18 |
| fatal flags (of 414 judgements) | 62 | 87 |

## Automatic checks

| model | check pass | script/language OK |
|---|---|---|
| g1_gemma270m_trim | 8/41 | 207/207 |
| v6_360m | 10/41 | 207/207 |
