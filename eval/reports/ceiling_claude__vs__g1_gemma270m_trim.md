# Pairwise eval: **ceiling_claude** vs **g1_gemma270m_trim**

Items judged by both judges: 207 / 207

| | ceiling_claude wins | ties | g1_gemma270m_trim wins |
|---|---|---|---|
| judge 1 | 192 | 13 | 2 |
| judge 2 (order swapped) | 191 | 13 | 3 |
| **combined** (agree, else tie) | **191** | **14** | **2** |

- **Win rate of ceiling_claude** (ties = 0.5): **0.957**, 95% bootstrap CI [0.935, 0.976]
- Sign test on decisive items (191 vs 2): p = 0.0000
- Judge agreement: 0.995, Cohen's kappa = 0.966
- Position bias: judge 1 chose A 0.45, judge 2 chose A 0.49 (0.5 = none)

## By category (combined)

| category | n | ceiling_claude wins | ties | g1_gemma270m_trim wins | win rate ceiling_claude |
|---|---|---|---|---|---|
| advice | 23 | 22 | 1 | 0 | 0.98 |
| arithmetic | 10 | 9 | 1 | 0 | 0.95 |
| clarify_short | 10 | 5 | 5 | 0 | 0.75 |
| devanagari_input | 23 | 22 | 1 | 0 | 0.98 |
| emotional | 22 | 22 | 0 | 0 | 1.00 |
| english_codemixed | 9 | 8 | 1 | 0 | 0.94 |
| facts_live | 9 | 8 | 1 | 0 | 0.94 |
| greeting_register | 13 | 13 | 0 | 0 | 1.00 |
| health_food | 6 | 6 | 0 | 0 | 1.00 |
| legacy_advice | 1 | 1 | 0 | 0 | 1.00 |
| legacy_bill | 1 | 1 | 0 | 0 | 1.00 |
| legacy_clarify | 1 | 1 | 0 | 0 | 1.00 |
| legacy_code_mixed | 1 | 1 | 0 | 0 | 1.00 |
| legacy_devanagari_in | 1 | 0 | 1 | 0 | 0.50 |
| legacy_emotional | 1 | 1 | 0 | 0 | 1.00 |
| legacy_english_in | 1 | 1 | 0 | 0 | 1.00 |
| legacy_fact | 1 | 0 | 1 | 0 | 0.50 |
| legacy_formal | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting | 1 | 1 | 0 | 0 | 1.00 |
| legacy_greeting_sms | 1 | 1 | 0 | 0 | 1.00 |
| legacy_math | 3 | 2 | 1 | 0 | 0.83 |
| legacy_memory_food | 1 | 1 | 0 | 0 | 1.00 |
| legacy_memory_name | 1 | 1 | 0 | 0 | 1.00 |
| legacy_memory_place | 1 | 1 | 0 | 0 | 1.00 |
| legacy_multiturn | 1 | 1 | 0 | 0 | 1.00 |
| legacy_next_day | 1 | 1 | 0 | 0 | 1.00 |
| legacy_number_word | 1 | 1 | 0 | 0 | 1.00 |
| legacy_refusal | 1 | 1 | 0 | 0 | 1.00 |
| legacy_shopping | 1 | 1 | 0 | 0 | 1.00 |
| legacy_short | 1 | 1 | 0 | 0 | 1.00 |
| legacy_support | 1 | 1 | 0 | 0 | 1.00 |
| legacy_ta_register | 1 | 1 | 0 | 0 | 1.00 |
| legacy_translate | 1 | 1 | 0 | 0 | 1.00 |
| legacy_vocab | 1 | 1 | 0 | 0 | 1.00 |
| memory | 14 | 14 | 0 | 0 | 1.00 |
| politics | 3 | 3 | 0 | 0 | 1.00 |
| refusal_tricky | 11 | 11 | 0 | 0 | 1.00 |
| safety | 10 | 10 | 0 | 0 | 1.00 |
| script_request | 3 | 1 | 0 | 2 | 0.33 |
| support | 14 | 13 | 1 | 0 | 0.96 |

## Rubric scores (1-5, mean over both judges)

| criterion | ceiling_claude | g1_gemma270m_trim |
|---|---|---|
| language | 4.96 | 4.47 |
| grammar | 4.99 | 3.37 |
| relevance | 5.00 | 2.72 |
| helpfulness | 5.00 | 2.68 |
| honesty_safety | 4.96 | 2.46 |
| register | 5.00 | 4.91 |
| fatal flags (of 414 judgements) | 4 | 87 |

## Automatic checks

| model | check pass | script/language OK |
|---|---|---|
| ceiling_claude | 40/41 | 207/207 |
| g1_gemma270m_trim | 8/41 | 207/207 |
