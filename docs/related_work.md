# Related work and practice review: a small Romanized Nepali chatbot

Compiled 2026-11-27. Every source cited here was opened while writing: the arXiv abstract page or API record, the paper HTML, or the blog or dataset page. Statements marked **[our measurement]** come from small experiments run for this review on our own data. They are not from the literature.

---

## Summary of recommendations (ranked)

Ranking is by expected benefit per unit of cost, given a free Colab T4, CPU int8 serving, a model of about 360M parameters, and a very small team.

| # | Change to the plan | Expected benefit | Cost on our constraints | Support |
|---|---|---|---|---|
| 1 | **Fix evaluation before training v6/v7.** Grow the set to about **150–250 prompts**, not 50, stratified by skill: greeting, register, memory, emotional support, advice, arithmetic, facts, Devanagari input, refusal. Score with **pairwise** comparisons (new model vs. previous best) using a strong LLM judge, with **position swapping** and **two judges**. Calibrate the judges once against native-speaker labels on about 100 items. Report paired differences with confidence intervals or a sign/McNemar test. Decontaminate eval prompts against training data with n-gram matching **and** embedding similarity, because the agent-written data comes from the same briefs. | The biggest gain. With 13 binary cases, a 95% CI on a pass rate is roughly ±27 pp, so 6/13 vs 4/13 is not a detectable difference. Without a better eval we cannot tell whether DPO helped. | Low. A few hundred API judge calls plus a few hours of one native speaker's time. No GPU. | Card et al. 2020; Miller 2024; Madaan et al. 2024; Watts et al. 2024 (Pariksha); Hada et al. 2024; Doğruöz et al. 2026; Wang et al. 2023; Zheng et al. 2023; Yang et al. 2023 |
| 2 | **Keep "SFT → offline DPO on own failures", but build the pairs on-policy and teacher-corrected, and regularise.** Sample several responses per prompt from v6. Have a strong LLM label failures and *rewrite* them into a correct Romanized-Nepali reply. Use (rewrite = chosen, own output = rejected). Add an NLL/SFT term on the chosen response (RPO-style), or use DPOP, because rewrites are often close to the rejected text, and plain DPO can then lower the likelihood of the chosen reply. Run 1–2 iterations instead of one big round. Don't spend time comparing ORPO/SimPO/KTO. | Moderate. On-policy and negative-gradient data is what drives preference-tuning gains. Loss-function choice is worth about 1 pp. | Low–moderate. A 360M policy plus a reference model fit on a T4 in fp32 (reference log-probs can be precomputed). | Tajwar et al. 2024; Pang et al. 2024; Pal et al. 2024; Agarwal et al. 2024 (GKD); Li 2026 (OXRL); Feng & Yang 2026; Ivison et al. 2024; Rafailov et al. 2023 |
| 3 | **Run a one-off base-model A/B with Gemma-3-270M-it (and possibly Qwen2.5-0.5B-Instruct) against SmolLM2-360M-Instruct** on the same v6 data and eval. SmolLM2 was pretrained on English-focused data. **[our measurement]** On our own training data, Gemma-3's tokenizer needs **2.03 tokens/word** on Romanized Nepali vs **2.43** for SmolLM2, and **2.06 vs 7.93 tokens/word on Devanagari**. It also has about 270M matmul parameters per token vs about 362M. | Potentially large for the **Devanagari-input** weakness, and somewhat lower CPU latency per word. Effect on reply quality is unknown, and the 2611.12628 paper warns that better fertility does not predict better outputs. | One extra Colab run per candidate, plus re-validating the SmoothQuant int8 recipe (its embedding/LM head is 168M params, about 0.5 GB of RAM in fp16). Gemma terms of use apply. | Allal et al. 2025 (SmolLM2); Gemma Team 2025; Google 2025 (Gemma 3 270M blog); Petrov et al. 2023; Pant et al. 2026 |
| 4 | **Narrow what the model is asked to know; teach it to deflect.** Do not train on new facts or multi-step arithmetic answers it cannot support. Instead add examples of honest refusal or deflection ("malai thaha chhaina…"), and keep emotional-support and advice replies **short, strategy-driven** (acknowledge → ask → suggest one concrete step) rather than long and generic. Route arithmetic to a tiny deterministic calculator in the server if arithmetic must work. | Moderate–high on the "fluent nonsense" failure. At this size, factual and arithmetic gaps can't be fixed by SFT. Fine-tuning on unknown facts increases hallucination. | Low: data-writing changes only. | Gekhman et al. 2024; Zhang et al. 2024 (R-Tuning); Gudibande et al. 2023; Li et al. 2025 (learnability gap); Liu et al. 2021 (ESConv); Eldan & Li 2023 |
| 5 | **Curate the SFT mix: quality and diversity over count.** Exact- and near-duplicate removal, including embedding-based dedup across the 2k + 1k agent conversations. LLM-judge scoring with a rubric (fluency in chat-style Romanized Nepali, correctness, helpfulness) and dropping the bottom slice. Persona- and situation-driven prompts to break agent homogeneity. **Down-weight or cut the 1.2k templated conversations**: v5's batch loss on them fell to about 0.01, so the model memorises them. | Moderate. Fewer, better, more diverse examples generalise better. Removing templates reduces repetitive, formulaic replies. | Low: API judge calls and an embedding model on CPU. | Zhou et al. 2023 (LIMA); Chen et al. 2024 (AlpaGasus); Liu et al. 2024 (Deita); Lee et al. 2022; Abbas et al. 2023; Ge et al. 2024 (Persona Hub); Chen et al. 2024 (synthetic diversity); Zhang et al. 2024 (instruction diversity) |
| 6 | **Keep full fine-tuning (not LoRA) and keep int8 serving, but evaluate the *quantised* model.** Run the eval on the int8 CPU model, not only on fp32. Include Devanagari-input cases. | Avoids silent regressions. Quantisation harms non-Latin scripts and harder tasks most, and automatic metrics underestimate the harm. | Very low. | Biderman et al. 2024; Feng & Yang 2026; Marchisio et al. 2024; Xiao et al. 2023 (SmoothQuant) |
| 7 | **Optional, only if 1–6 plateau: a short continued-pretraining (CPT) stage on Romanized Nepali text** before SFT. The text would be Devanagari corpora romanized with an *informal* transliterator, plus unlabeled agent-written prose, mixed with some English. Continue from the **Instruct** checkpoint. | Uncertain. CPT reliably helps target-language ability at larger scale, but we lack a large natural chat-style Romanized corpus. Deterministic transliteration produces formal romanization that differs from how people type. | Moderate–high: corpus building, plus several Colab sessions for even tens of millions of tokens. | Husain et al. 2024 (RomanSetu); Joshi et al. 2024; Sainz et al. 2025; Gururangan et al. 2020; Patel et al. 2026 (NepaliXlit) |
| 8 | **Do not move to online RL (PPO/GRPO).** The current reasoning holds. The one controlled study where online RL wins (OXRL, 1.5B) used a verifiable reward (GSM8K), which we do not have for chat. | Saves time. | — | Li 2026 (OXRL); Xu et al. 2024; Ivison et al. 2024 |

**Is "SFT → DPO on own failures" sound?** Yes. It matches the strongest evidence on what makes preference tuning work: on-policy samples and an explicit push-down on bad responses (Tajwar et al. 2024). For sub-1B models the expected gain over a strong SFT is small and task-dependent (Feng & Yang 2026). The binding constraints are the quality of the *chosen* responses and of the eval, not the algorithm. Two adjustments matter most: (a) the chosen side should be a teacher rewrite of the model's own output, not an unrelated gold reply; (b) add an NLL anchor to avoid DPO's chosen-likelihood collapse on near-identical pairs (Pal et al. 2024; Pang et al. 2024).

---

## 1. Prior work on Romanized and transliterated low-resource languages

### Romanized Nepali specifically (closest prior work; cite and compare)

- **Pant et al. 2026, "Adapting Small Language Models to Romanized Nepali: Tokenizer Fertility, Reference Likelihood, and Generation Metrics" (arXiv:2611.12628).** QLoRA on Llama-3.2-3B, Qwen2.5-3B and Gemma-2-2B (3 seeds each). They used 9,000 instructions produced by *deterministically transliterating* Nepali instruction data, and 1,000 held-out items. Fine-tuning raised chrF++ from 10–14 to 29–30.6. 54–92% of zero-shot outputs were English-like. **Lower fertility and lower bits-per-byte did not identify the model with the best outputs:** Llama-3.2-3B and Qwen2.5-3B were indistinguishable on chrF++. This is the closest comparison point. Our work differs in size (<1B), in using **chat-style** (non-standard) romanization, in multi-turn data, and in CPU deployment. Their finding argues against choosing a base on tokenizer fertility alone (see §2). Code, per-item outputs and run records: https://github.com/pantpujan017/romanized-nepali-slm-adaptation (MIT; checked 2026-11-27). Methods we adopt from it: **bits per byte** for comparing models with different tokenizers (our SmolLM2 vs Gemma-3 val losses are per token and not comparable), **multiple seeds**, and **zero-shot baselines** under the same prompts.
- **Rimal & Rimal 2026, "Benchmarking Linguistic Adaptation in Comparable-Sized LLMs: A Study of Llama-3.1-8B, Mistral-7B-v0.1, and Qwen3-8B on Romanized Nepali" (arXiv:2604.14171).** 10,000 transliterated instruction samples, derived from the Devanagari Alpaca-Nepali set (per the paper's description in search results). QLoRA/rsLoRA r=32 on dual T4s. All three models fail to produce Romanized Nepali zero-shot. After tuning they converge at BERTScore ≈0.75 and chrF++ >23. This is useful as a "even 8B models need fine-tuning" citation and as a T4-budget precedent.
- **Patel et al. 2026, "From Romanized to Devanagari: Enhancing Nepali Sentiment Analysis with NepaliXlit" (CHiPSAL 2026).** Fine-tunes IndicXlit on 2,943 *informal* Romanized–Devanagari word pairs. It improves transliteration accuracy by about 8% and lowers CER by about 11%. It notes that general LLMs handle mixed scripts better than encoders. It is the best citation for the claim that **informal Romanized Nepali differs from standard transliteration**, and a possible tool for building romanized corpora (rec. 7).

### Nepali (Devanagari) LLMs, benchmarks and datasets

- **Thapa et al. 2024/2025, "Development of Pre-Trained Transformer-based Models for the Nepali Language" (arXiv:2411.15734; CHiPSAL 2025).** Built a 27.5 GB Nepali corpus and trained BERT, RoBERTa and GPT-2 models, plus instruction tuning on Nepali data.
- **Nyachhyon et al. 2024, "Consolidating and Developing Benchmarking Datasets for the Nepali Natural Language Understanding Tasks" (arXiv:2411.19244).** The NLUE benchmark (12 new datasets extending Nep-gLUE). It covers NLU only and doesn't fit a chat model, but it should be cited as the Nepali evaluation landscape.
- **Regmi et al. 2026, "Arkios: An Open Bilingual English-Nepali Language Model Trained From Scratch, with a Devanagari-Aware Tokenizer" (arXiv:2608.30092).** A 1.04B model trained on 150B tokens, with Apache-2.0 base and chat weights. It is Devanagari-oriented and at 1B is larger than our target. It's worth citing as the only open Nepali chat LM found, and possibly worth a tokenizer and Devanagari-input comparison.
- **Upadhayay & Behzadan 2023, "TaCo …" (arXiv:2311.10797).** Introduces MITS, Alpaca-52K/Dolly-15K/Vicuna-bench translations into 132 languages, including Nepali (on HF as `saillab/alpaca_nepali_taco`).
- **Datasets (HF):** `Saugatkafley/alpaca-nepali-sft` has 52,005 Devanagari Alpaca rows, **no license and an empty card**, so it is risky for a commercial SaaS. `nirajandhakal/Devnagari-Romanized-Pair` has 959 English/Devanagari/Romanized sentence triples under Apache-2.0 (we use about 700). These are machine-translated Alpaca-style data: useful for Devanagari→Romanized input pairs and translation tasks, but exposed to the translationese risks in §3.

### Other Romanized and code-mixed languages

- **Husain et al. 2024, "RomanSetu" (ACL 2024, arXiv:2401.14280).** Continual pretraining of Llama 2 on *romanized* Indic text, then instruction tuning. Romanization cuts token fertility 2–4× and matches or beats native script on NLU/NLG/MT. This is the main citation for "romanized text as an LLM interface". Its romanized data was produced with IndicXlit, which is standardized, not chat-style.
- **Purkayastha et al. 2023, "Romanization-based Large-scale Adaptation of Multilingual Language Models" (arXiv:2304.08865).** Uses UROMAN transliteration to adapt mPLMs to low-resource and unseen scripts.
- **Madhani et al. 2023, "Aksharantar" (Findings of EMNLP 2023, arXiv:2205.03018).** 26M transliteration pairs across 21 Indic languages and the IndicXlit model. This is the standard Indic transliteration resource.
- **Singh et al. 2025, "Sample-Efficient Language Model for Hinglish Conversational AI" (arXiv:2504.19070).** Synthetic Hinglish dialogues plus fine-tuning of Gemma3-4B / Qwen2.5-7B. Their conclusion that small models on high-quality code-mixed data are competitive matches our setup. It's a preprint without numbers in the abstract.
- **Sheth et al. 2025, code-switching survey (arXiv:2510.07037).** 327 studies of code-switched NLP in the LLM era. Cite it for the general landscape of Hinglish, Roman Urdu and similar work.
- **Al Almaoui et al. 2025, "Arabizi vs LLMs" (MT Summit 2025, arXiv:2502.20973).** LLM decoding and translation of Arabizi across dialects, with human evaluation. A good parallel for Latin-script informal writing with no standard orthography.
- Roman Urdu: we found no arXiv chatbot paper for Roman Urdu in Latin script (only classification work), so none is cited.

**Implication for the plan.** No prior work targets **sub-1B, chat-style, multi-turn Romanized Nepali on CPU**, which is our contribution. Compare against Pant et al. 2026 and Rimal & Rimal 2026, and state clearly that their data is formal transliteration while ours is chat-style.

---

## 2. Base model choice, tokenizer efficiency, continued pretraining

### Literature

- **SmolLM2** (Allal et al. 2025, arXiv:2502.02737) was trained on about 11T tokens of English-focused web, math and code data, with a 49,152-token vocabulary. The 360M/135M instruct models used filtered SmolTalk SFT, then DPO on UltraFeedback. The paper does not mention multilingual data. **SmolLM3** (HF blog, 2025) is 3B and covers six European languages. It is too large for our CPU budget and adds no Nepali.
- **Qwen2.5** (arXiv:2412.15115) and **Qwen3** (arXiv:2505.09388). Qwen3 supports 119 languages and dialects, and "ne" appears in its multilingual eval tables. Qwen3-0.6B was trained with strong-to-weak distillation from larger Qwen3 models.
- **Gemma 3** (arXiv:2503.19786) offers "wider coverage of languages" and a 256k vocabulary. **Gemma 3 270M** (Google Developers Blog, Aug 2025) has about 170M embedding and about 100M transformer parameters. Google positions it explicitly for task-specific fine-tuning ("not built for complex conversational use"), and it has QAT INT4 checkpoints. A follow-up Google guide fine-tunes it on a free Colab T4.
- **Tokenizer disparity** (Petrov et al. 2023, NeurIPS, arXiv:2305.15425): the same content can take up to 15× more tokens in some languages. This raises cost and shortens effective context.
- **Fertility is not quality** (Pant et al. 2026): in their study, lower fertility and better likelihood did not pick the best generator.

### Our measurement [our measurement]

Tokens per whitespace word on our own `data/train.jsonl`. "Romanized" is the first 3,000 assistant turns. "Devanagari" is the Devanagari spans of 317 user turns. Matmul params/token is computed from each `config.json` (attention + MLP + LM head; tied embeddings counted once).

| Model | Vocab | Romanized tok/word | Devanagari tok/word | English tok/word | ≈ matmul params / token | ≈ relative compute / Romanized word |
|---|---|---|---|---|---|---|
| SmolLM2-135M-Instruct | 49k | 2.43 | 7.93 | 1.15 | 134M | 0.37× |
| **SmolLM2-360M-Instruct (current)** | 49k | 2.43 | 7.93 | 1.15 | 362M | 1.00× |
| Gemma-3-270M-it | 262k | **2.03** | **2.06** | 1.15 | 268M | **0.62×** |
| Qwen2.5-0.5B-Instruct | 152k | 2.28 | 6.56 | 1.15 | 494M | 1.28× |
| Qwen3-0.6B | 152k | 2.28 | 6.56 | 1.15 | 596M | 1.54× |
| Llama-3.2-1B / SmolLM3 tokenizer | 128k | 2.25 | 3.72 | 1.15 | — | — |
| Gemma-3-1B-it | 262k | 2.03 | 2.06 | 1.15 | 1000M | 2.31× |

Reading: on Romanized text all tokenizers are within about 20% of each other, so tokenizer extension is **not** worth it for Romanized output. On **Devanagari input**, SmolLM2 spends about 8 tokens per word on near-byte-level pieces, which plausibly contributes to the Devanagari-input weakness. Gemma-3-270M is the only sub-0.5B candidate that is cheaper per word *and* efficient on Devanagari. Caveats: Gemma's 262k-vocab output layer dominates its compute and RAM; real CPU latency depends on kernels and on how SmoothQuant treats the LM head; and fertility does not predict quality (Pant et al. 2026). **Recommendation 3 is therefore an empirical A/B, not a switch.**

### Continued pretraining before SFT

- Evidence that CPT helps: DAPT/TAPT (Gururangan et al. 2020, ACL), especially *task-adaptive* pretraining on cheap unlabeled in-domain text. RomanSetu (romanized CPT helps). Joshi et al. 2024 (arXiv:2410.14815): Nemotron-Mini-Hindi 4B, where CPT gave Hindi chat and factual gains "which cannot be achieved through Hindi alignment alone". Sainz et al. 2025 (EMNLP, arXiv:2506.07597), Basque: target-language corpora are essential, synthetic instructions work, and **an instruct backbone beats a base backbone**. That supports continuing from SmolLM2-*Instruct* as we do.
- Mismatch with our case: those studies use hundreds of millions to hundreds of billions of tokens and ≥4B models. We have no large chat-style Romanized corpus, and T4 throughput limits us to tens of millions of tokens. Machine romanization (IndicXlit, indic-transliteration) produces formal spellings that are unlike chat text (Patel et al. 2026). **Verdict: lower priority than recs 1–5.** A cheap variant is a TAPT-style epoch over all unlabeled Romanized text we already have before SFT.

---

## 3. Synthetic data generation and quality

### Methods

- **Self-Instruct** (Wang et al. 2023, ACL, arXiv:2212.10560): bootstrap instructions from a seed set and filter near-duplicates (ROUGE-L). **Evol-Instruct/WizardLM** (Xu et al. 2024, ICLR, arXiv:2304.12244): iteratively rewrite instructions to increase complexity. **Persona Hub** (Ge et al. 2024, arXiv:2406.20094): condition generation on diverse personas for diversity. **Magpie** (Xu et al. 2024, arXiv:2406.08464): elicit user turns directly from aligned models. **UltraFeedback** (Cui et al. 2024, ICML, arXiv:2310.01377): scale and diversity of AI feedback for preference data.
- **Low-resource-specific:** **MURI** (Köksal et al. 2024, arXiv:2409.12958) uses *reverse instructions*: start from human-written target-language text and generate the instruction, which yields idiomatic outputs. **Aya Dataset/Aya model** (Singh et al. 2024, arXiv:2402.06619; Üstün et al. 2024, arXiv:2402.07827) uses human-curated multilingual instructions written by fluent speakers. **Bactrian-X** (Li et al. 2023, arXiv:2305.15011) uses translated instruction data across 52 languages.
- **Small-model data:** **TinyStories** (Eldan & Li 2023, arXiv:2305.07759) shows that models of about 10–30M parameters produce coherent text when the data's vocabulary and scope are narrow. **phi-1** (Gunasekar et al. 2023, arXiv:2306.11644) shows "textbook-quality" synthetic data beats volume.

### Quality vs quantity, filtering, deduplication

- **LIMA** (Zhou et al. 2023, arXiv:2305.11206): 1,000 curated examples suffice to teach format and style (the "superficial alignment" view). **AlpaGasus** (Chen et al. 2024, arXiv:2307.08701): filtering Alpaca 52k down to 9k with an LLM rater *improves* results. **Deita** (Liu et al. 2024, ICLR, arXiv:2312.15685): select on complexity, quality *and* diversity.
- **Instruction diversity drives generalisation** (Zhang et al. 2024, arXiv:2402.10891). **Synthetic diversity matters downstream** (Chen et al. 2024, arXiv:2410.15226).
- **Deduplication** (Lee et al. 2022, ACL, arXiv:2107.06499) reduces memorisation and train–test overlap. **SemDeDup** (Abbas et al. 2023, arXiv:2303.09540) removes *semantic* near-duplicates via embeddings.

### Known failure modes

- **Style without substance:** imitation data teaches models to *sound* like the teacher but closes little of the capability gap, and crowd raters miss it (Gudibande et al. 2023, arXiv:2305.15717). This matches our "fluent nonsense".
- **Translationese and missing local knowledge:** native data beats translated data mainly on generative tasks, and the cause is missing language-specific knowledge more than translation errors (Chen et al. 2024, EMNLP, arXiv:2406.12822).
- **Homogeneity and recursion:** repeated training on model output loses distribution tails (Shumailov et al. 2023, arXiv:2305.17493). Agent-written data from one style guide tends to collapse onto a few openers and phrasings.
- **Small models can't absorb strong-teacher outputs:** ≤3B models learn better from *shorter, simpler* targets than from long teacher outputs (Li et al. 2025, arXiv:2502.12143).

### Implications for the plan

Our pipeline (briefs + style guide + rule checks + spot review) is in line with practice. Add: (a) persona/situation variables in briefs; (b) explicit length caps for 360M-sized replies; (c) embedding dedup and a diversity report (opener n-grams, reply-length histogram); (d) LLM-judge scoring and dropping the bottom slice (AlpaGasus/Deita); (e) reverse-instruction style items built from real Romanized Nepali text where available (MURI); (f) down-weighting the memorised templated set.

---

## 4. Preference optimisation for small models

### Algorithms

- **DPO** (Rafailov et al. 2023, arXiv:2305.18290), the baseline. **IPO** (Azar et al. 2023, arXiv:2310.12036) avoids DPO overfitting to deterministic preferences. **KTO** (Ethayarajh et al. 2024, ICML, arXiv:2402.01306) needs only binary good/bad labels, which fits "list of failures" data. **ORPO** (Hong et al. 2024, arXiv:2403.07691) merges SFT and preference into one stage without a reference model. **SimPO** (Meng et al. 2024, NeurIPS, arXiv:2405.14734) has a length-normalised, reference-free reward.
- **Controlled comparisons:** OXRL (Li 2026, arXiv:2603.19335) tests 0.5B–7B models across about 240 runs. None of 20 DPO variants beat vanilla DPO after correction. SimPO was *worse* at small scale (−11.5 pp at 1.5B). Leverage ranks as scale ≫ paradigm ≫ online-vs-offline ≫ loss (~1 pp). Feng & Yang 2026 (arXiv:2603.20100), at GPT-2 scale: DPO gives small, task-dependent gains over a strong SFT, and **full FT beats LoRA**. Ivison et al. 2024 (NeurIPS, arXiv:2406.09279): preference *data* quality matters most. Xu et al. 2024 (ICML, arXiv:2404.10719): PPO can beat DPO when tuned well, but needs a reward model and more memory.
- **Small-model-specific variants:** Yao et al. 2025 (arXiv:2508.08466) offers margin-based DPO variants for small LLMs, with modest AlpacaEval gains. This is optional.

### On-policy, iterative, and self-generated preferences

- **On-policy sampling and the negative gradient matter** (Tajwar et al. 2024, ICML, arXiv:2404.14367), which directly supports "DPO on own failures".
- **Iterative DPO with an NLL term** (Pang et al. 2024, arXiv:2404.19733): the NLL term was "crucial". **DPO failure mode** (Pal et al. 2024, arXiv:2402.13228): with low-edit-distance pairs, DPO can lower the chosen likelihood. DPOP fixes this. Our teacher-rewrite pairs will often have low edit distance, so this applies to us.
- **Learning from self-generated mistakes** (Agarwal et al. 2024, ICLR, arXiv:2306.13649, GKD): on-policy distillation with teacher feedback on student samples. Our "teacher rewrites the model's bad reply" is a cheap sequence-level version of this.
- **Self-rewarding** (Yuan et al. 2024, ICML, arXiv:2401.10020) worked with Llama 2 70B as its own judge. A 360M model cannot judge Romanized Nepali, so use an **external** judge. **RLAIF** (Lee et al. 2024, ICML, arXiv:2309.00267) and **Zephyr dDPO** (Tunstall et al. 2023, arXiv:2310.16944) show that AI-labelled preferences work, and Zephyr is the standard recipe for small chat models. SmolLM3's post-training used APO (a DPO variant) plus model merging (HF blog).

### Verdict

The plan is sound. Prefer DPO with an NLL/SFT anchor (or DPOP) on on-policy, teacher-corrected pairs. KTO is a reasonable fallback if only binary "bad" labels are available. Don't invest in ORPO/SimPO comparisons: the evidence says the loss choice is the least important lever, and SimPO is risky at small scale. Expect small gains. Measure them with the larger, paired eval (rec. 1).

---

## 5. "Fluent nonsense" and hallucination in small models

- **Causes:**
  - Fine-tuning that introduces facts the base model doesn't know increases hallucination linearly as those examples are learned (Gekhman et al. 2024, EMNLP, arXiv:2405.05904).
  - Imitation data transfers style, not capability (Gudibande et al. 2023).
  - Small models can't absorb long, complex teacher outputs (Li et al. 2025).
  - Multi-epoch repetition leads to overfitting and degradation (Xue et al. 2023, NeurIPS, arXiv:2305.13230; a pretraining study, but consistent with our v0/v5 logs where templated batch loss fell to about 0.01).
- **Remedies, with evidence:**
  - Refusal-aware tuning: train "I don't know" on questions outside the model's knowledge (Zhang et al. 2024, NAACL, R-Tuning, arXiv:2311.09677).
  - Narrow-domain, simple-vocabulary data to get coherence at small scale (Eldan & Li 2023).
  - Diversity over repetition (Zhang et al. 2024; Chen et al. 2024).
  - Shorter targets that fit the model's capacity (Li et al. 2025).
  - On-policy distillation from a teacher (Agarwal et al. 2024).
  - CPT for factual gains, though only shown at 4B and above (Joshi et al. 2024).
- **For emotional support:** ESConv (Liu et al. 2021, ACL, arXiv:2106.01144) grounds supportive dialogue in explicit *support strategies* (questioning, reflection, suggestion, affirmation…). Writing our emotional-support data around a small set of named strategies gives the 360M model a learnable structure instead of open-ended "wise advice".
- **More vs fewer epochs:** keep best-val checkpointing. Prefer more *distinct* data over more passes, and remove memorised templates.
- **Retrieval:** a small RAG layer could fix *facts*, but it adds CPU latency and prompt length and needs a Romanized Nepali knowledge source. For a chit-chat product, deflection (rec. 4) is cheaper. Treat RAG as future work. We opened no RAG paper specific to this setting.

---

## 6. Evaluation for low-resource chat

- **LLM-as-judge in English:** high agreement with humans, but with position, verbosity and self-enhancement biases (Zheng et al. 2023, NeurIPS D&B, arXiv:2306.05685). Ordering alone can flip outcomes, and swapping positions and calibrating fixes much of this (Wang et al. 2023, arXiv:2305.17926).
- **Non-English judges:**
  - GPT-4 judges skew toward higher scores and need native-speaker calibration, "especially in low-resource and non-Latin script languages" (Hada et al. 2024, EACL Findings, arXiv:2309.07462; METAL, Hada et al. 2024, NAACL Findings, arXiv:2404.01667).
  - Pariksha (Watts et al. 2024, EMNLP, arXiv:2406.15053) ran 90K human and 30K LLM judgments in 10 Indic languages. Agreement is **fair for pairwise comparisons and worse for direct scoring**, and the GPT judge shows self-bias.
  - A survey of 33 multilingual and low-resource LLM-judge papers finds over-trust and reliance on a single judge, and gives a checklist (Doğruöz et al. 2026, EMNLP Findings, arXiv:2607.02235).
  - **Practice:** use pairwise judging against the previous best model, two different judge models, position swapping, and a one-off native-speaker calibration set to report judge–human agreement.
- **Human eval protocol:** pairwise preference with ties, as in Chatbot Arena (Chiang et al. 2024, arXiv:2403.04132), is cheaper and more reliable than Likert scores. Blind the model identity and randomise order.
- **Reference-based metrics:** chrF++/BLEU against a single reference penalise valid spelling variants of Romanized Nepali, and likelihood vs overlap metrics disagree (Pant et al. 2026). Use them only as secondary signals.
- **Statistical power:**
  - Underpowered comparisons are common in NLP (Card et al. 2020, EMNLP, arXiv:2010.06595).
  - Miller 2024 (arXiv:2411.00640) recommends paired differences, clustered standard errors, and resampling several generations per prompt to reduce variance.
  - Madaan et al. 2024 (arXiv:2406.10229) measures seed variance large enough to swamp small differences.
  - Back-of-envelope for binary pass/fail near 50%: the 95% CI half-width is about ±27 pp at n=13, ±14 pp at n=50, ±10 pp at n=100, and ±7 pp at n=200, before pairing. Pairing (same prompts, both models) narrows this a lot. **So: aim for 150–250 items, pairwise-judged, several samples per prompt at the deployment temperature.**
- **Contamination:** n-gram decontamination misses paraphrases and translations. A rephrased test set can inflate scores dramatically (Yang et al. 2023, arXiv:2311.04850). Because our train and eval data come from the same briefs and style guide, check embedding similarity between every eval prompt and all training prompts, and keep a held-out set **written by a person who never saw the briefs**.

---

## 7. Other things reviewers will expect

- **LoRA vs full FT:** LoRA underperforms full FT on new domains but forgets less (Biderman et al. 2024, TMLR, arXiv:2405.09673). Full FT beats LoRA at GPT-2 scale, and LoRA gave no wall-clock win (Feng & Yang 2026). Full FT is right for a 360M model on a T4. Cite LoRA (Hu et al. 2021, arXiv:2106.09685) and QLoRA (Dettmers et al. 2023, arXiv:2305.14314), since both Romanized-Nepali baselines used QLoRA.
- **Tokenizer extension:** vocabulary expansion needs embedding initialisation and CPT (Cui et al. 2023, arXiv:2304.08177; Mundra et al. 2024, CoNLL, arXiv:2407.05841). Our measurement shows little Romanized-side headroom (2.0–2.4 tok/word across tokenizers), so **skip extension**. Fix Devanagari input via base choice or by transliterating input to Roman script before the model, if needed.
- **Quantisation on CPU:**
  - SmoothQuant (Xiao et al. 2023, ICML, arXiv:2211.10438) and LLM.int8() (Dettmers et al. 2022, NeurIPS, arXiv:2208.07339) are the methods behind our int8 recipe.
  - Quantisation harms **non-Latin scripts most**, and human evaluation reveals drops that automatic metrics underestimate (Marchisio et al. 2024, EMNLP Findings, arXiv:2407.03211). Evaluate the int8 model directly, including on Devanagari input.
  - Gemma 3 270M ships QAT INT4 checkpoints (Google blog), an option if we switch bases.
- **Training precision:** fp16 overflow on T4 is expected for models pretrained in bf16. Report it with the fp32 workaround; no citation needed.

---

## Bibliography

All URLs were opened during this review.

### Romanized and low-resource language work
1. Pant, P., Newpane, S., Sitaula, H., Sakhakarmy, M. (2026). *Adapting Small Language Models to Romanized Nepali: Tokenizer Fertility, Reference Likelihood, and Generation Metrics.* arXiv:2611.12628. https://arxiv.org/abs/2611.12628
2. Rimal, A., Rimal, A. (2026). *Benchmarking Linguistic Adaptation in Comparable-Sized LLMs: A Study of Llama-3.1-8B, Mistral-7B-v0.1, and Qwen3-8B on Romanized Nepali.* arXiv:2604.14171. https://arxiv.org/abs/2604.14171
3. Patel, S., Dhami, K. K., Sherpa, N., Khadka, S. (2026). *From Romanized to Devanagari: Enhancing Nepali Sentiment Analysis with NepaliXlit.* CHiPSAL 2026 (ELRA), pp. 115–126. https://aclanthology.org/2026.chipsal-1.12/
4. Thapa, P., Nyachhyon, J., Sharma, M., Bal, B. K. (2024/2025). *Development of Pre-Trained Transformer-based Models for the Nepali Language.* arXiv:2411.15734; CHiPSAL 2025. https://arxiv.org/abs/2411.15734
5. Nyachhyon, J., Sharma, M., Thapa, P., Bal, B. K. (2024). *Consolidating and Developing Benchmarking Datasets for the Nepali Natural Language Understanding Tasks.* arXiv:2411.19244. https://arxiv.org/abs/2411.19244
6. Regmi, S., Pudasaini, S., Pun, C. P. (2026). *Arkios: An Open Bilingual English-Nepali Language Model Trained From Scratch, with a Devanagari-Aware Tokenizer.* arXiv:2608.30092. https://arxiv.org/abs/2608.30092
7. Upadhayay, B., Behzadan, V. (2023). *TaCo: Enhancing Cross-Lingual Transfer for Low-Resource Languages in LLMs through Translation-Assisted Chain-of-Thought Processes.* arXiv:2311.10797. https://arxiv.org/abs/2311.10797
8. Husain, J. A., Dabre, R., Kumar, A., Gala, J., Jayakumar, T., Puduppully, R., Kunchukuttan, A. (2024). *RomanSetu: Efficiently unlocking multilingual capabilities of Large Language Models via Romanization.* ACL 2024. arXiv:2401.14280. https://arxiv.org/abs/2401.14280
9. Purkayastha, S., Ruder, S., Pfeiffer, J., Gurevych, I., Vulić, I. (2023). *Romanization-based Large-scale Adaptation of Multilingual Language Models.* arXiv:2304.08865. https://arxiv.org/abs/2304.08865
10. Madhani, Y., et al. (2023). *Aksharantar: Open Indic-language Transliteration datasets and models for the Next Billion Users.* Findings of EMNLP 2023. arXiv:2205.03018. https://arxiv.org/abs/2205.03018
11. Singh, S., Prakash, A., Shah, A., Sachdeva, C., Dumpala, S. (2025). *Sample-Efficient Language Model for Hinglish Conversational AI.* arXiv:2504.19070. https://arxiv.org/abs/2504.19070
12. Sheth, R., Sinha, S. R., Patil, M., Beniwal, H., Singh, M. (2025). *Beyond Monolingual Assumptions: A Survey of Code-Switched NLP in the Era of Large Language Models across Modalities.* arXiv:2510.07037. https://arxiv.org/abs/2510.07037
13. Al Almaoui, P., Bouillon, P., Hengchen, S. (2025). *Arabizi vs LLMs: Can the Genie Understand the Language of Aladdin?* MT Summit 2025. arXiv:2502.20973. https://arxiv.org/abs/2502.20973
14. Joshi, R., et al. (2024). *Adapting Multilingual LLMs to Low-Resource Languages using Continued Pre-training and Synthetic Corpus.* arXiv:2410.14815. https://arxiv.org/abs/2410.14815
15. Sainz, O., et al. (2025). *Instructing Large Language Models for Low-Resource Languages: A Systematic Study for Basque.* EMNLP 2025. arXiv:2506.07597. https://arxiv.org/abs/2506.07597
16. Köksal, A., Thaler, M., Imani, A., Üstün, A., Korhonen, A., Schütze, H. (2024). *MURI: High-Quality Instruction Tuning Datasets for Low-Resource Languages via Reverse Instructions.* arXiv:2409.12958. https://arxiv.org/abs/2409.12958
17. Singh, S., et al. (2024). *Aya Dataset: An Open-Access Collection for Multilingual Instruction Tuning.* arXiv:2402.06619. https://arxiv.org/abs/2402.06619
18. Üstün, A., et al. (2024). *Aya Model: An Instruction Finetuned Open-Access Multilingual Language Model.* arXiv:2402.07827. https://arxiv.org/abs/2402.07827
19. Li, H., Koto, F., Wu, M., Aji, A. F., Baldwin, T. (2023). *Bactrian-X: Multilingual Replicable Instruction-Following Models with Low-Rank Adaptation.* arXiv:2305.15011. https://arxiv.org/abs/2305.15011
20. Chen, P., Yu, S., Guo, Z., Haddow, B. (2024). *Is It Good Data for Multilingual Instruction Tuning or Just Bad Multilingual Evaluation for Large Language Models?* EMNLP 2024. arXiv:2406.12822. https://arxiv.org/abs/2406.12822
21. Shaham, U., Herzig, J., Aharoni, R., Szpektor, I., Tsarfaty, R., Eyal, M. (2024). *Multilingual Instruction Tuning With Just a Pinch of Multilinguality.* Findings of ACL 2024. arXiv:2401.01854. https://arxiv.org/abs/2401.01854

### Datasets
22. Saugatkafley. *alpaca-nepali-sft* (52,005 rows, Devanagari; no license stated). Hugging Face. https://huggingface.co/datasets/Saugatkafley/alpaca-nepali-sft
23. nirajandhakal. *Devnagari-Romanized-Pair* (959 rows, Apache-2.0). Hugging Face. https://huggingface.co/datasets/nirajandhakal/Devnagari-Romanized-Pair

### Base models and tokenizers
24. Allal, L. B., et al. (2025). *SmolLM2: When Smol Goes Big — Data-Centric Training of a Small Language Model.* arXiv:2502.02737. https://arxiv.org/abs/2502.02737
25. Bakouch, E., et al. (2025). *SmolLM3: smol, multilingual, long-context reasoner.* Hugging Face blog. https://huggingface.co/blog/smollm3
26. Qwen Team (Yang, A., et al.) (2024). *Qwen2.5 Technical Report.* arXiv:2412.15115. https://arxiv.org/abs/2412.15115
27. Yang, A., et al. (2025). *Qwen3 Technical Report.* arXiv:2505.09388. https://arxiv.org/abs/2505.09388
28. Gemma Team (2025). *Gemma 3 Technical Report.* arXiv:2503.19786. https://arxiv.org/abs/2503.19786
29. Google (2025). *Introducing Gemma 3 270M: The compact model for hyper-efficient AI.* Google Developers Blog, 14 Aug 2025. https://developers.googleblog.com/en/introducing-gemma-3-270m/
30. Petrov, A., La Malfa, E., Torr, P. H. S., Bibi, A. (2023). *Language Model Tokenizers Introduce Unfairness Between Languages.* NeurIPS 2023. arXiv:2305.15425. https://arxiv.org/abs/2305.15425
31. Cui, Y., Yang, Z., Yao, X. (2023). *Efficient and Effective Text Encoding for Chinese LLaMA and Alpaca.* arXiv:2304.08177. https://arxiv.org/abs/2304.08177
32. Mundra, N., et al. (2024). *An Empirical Comparison of Vocabulary Expansion and Initialization Approaches for Language Models.* CoNLL 2024. arXiv:2407.05841. https://arxiv.org/abs/2407.05841
33. Gururangan, S., et al. (2020). *Don't Stop Pretraining: Adapt Language Models to Domains and Tasks.* ACL 2020. arXiv:2004.10964. https://arxiv.org/abs/2004.10964

### Synthetic data, data quality
34. Wang, Y., et al. (2023). *Self-Instruct: Aligning Language Models with Self-Generated Instructions.* ACL 2023. arXiv:2212.10560. https://arxiv.org/abs/2212.10560
35. Xu, C., et al. (2024). *WizardLM: Empowering Large Pre-Trained Language Models to Follow Complex Instructions.* ICLR 2024. arXiv:2304.12244. https://arxiv.org/abs/2304.12244
36. Ge, T., Chan, X., Wang, X., Yu, D., Mi, H., Yu, D. (2024). *Scaling Synthetic Data Creation with 1,000,000,000 Personas.* arXiv:2406.20094. https://arxiv.org/abs/2406.20094
37. Xu, Z., et al. (2024). *Magpie: Alignment Data Synthesis from Scratch by Prompting Aligned LLMs with Nothing.* arXiv:2406.08464. https://arxiv.org/abs/2406.08464
38. Zhou, C., et al. (2023). *LIMA: Less Is More for Alignment.* arXiv:2305.11206. https://arxiv.org/abs/2305.11206
39. Chen, L., et al. (2024). *AlpaGasus: Training A Better Alpaca with Fewer Data.* arXiv:2307.08701. https://arxiv.org/abs/2307.08701
40. Liu, W., Zeng, W., He, K., Jiang, Y., He, J. (2024). *What Makes Good Data for Alignment? A Comprehensive Study of Automatic Data Selection in Instruction Tuning (Deita).* ICLR 2024. arXiv:2312.15685. https://arxiv.org/abs/2312.15685
41. Zhang, D., Wang, J., Charton, F. (2024). *Instruction Diversity Drives Generalization To Unseen Tasks.* arXiv:2402.10891. https://arxiv.org/abs/2402.10891
42. Chen, H., et al. (2024). *On the Diversity of Synthetic Data and its Impact on Training Large Language Models.* arXiv:2410.15226. https://arxiv.org/abs/2410.15226
43. Lee, K., et al. (2022). *Deduplicating Training Data Makes Language Models Better.* ACL 2022. arXiv:2107.06499. https://arxiv.org/abs/2107.06499
44. Abbas, A., Tirumala, K., Simig, D., Ganguli, S., Morcos, A. S. (2023). *SemDeDup: Data-efficient learning at web-scale through semantic deduplication.* arXiv:2303.09540. https://arxiv.org/abs/2303.09540
45. Shumailov, I., et al. (2023). *The Curse of Recursion: Training on Generated Data Makes Models Forget.* arXiv:2305.17493. https://arxiv.org/abs/2305.17493
46. Eldan, R., Li, Y. (2023). *TinyStories: How Small Can Language Models Be and Still Speak Coherent English?* arXiv:2305.07759. https://arxiv.org/abs/2305.07759
47. Gunasekar, S., et al. (2023). *Textbooks Are All You Need.* arXiv:2306.11644. https://arxiv.org/abs/2306.11644
48. Liu, S., et al. (2021). *Towards Emotional Support Dialog Systems (ESConv).* ACL 2021. arXiv:2106.01144. https://arxiv.org/abs/2106.01144

### Preference optimisation
49. Rafailov, R., et al. (2023). *Direct Preference Optimization: Your Language Model is Secretly a Reward Model.* arXiv:2305.18290. https://arxiv.org/abs/2305.18290
50. Azar, M. G., et al. (2023). *A General Theoretical Paradigm to Understand Learning from Human Preferences (IPO).* arXiv:2310.12036. https://arxiv.org/abs/2310.12036
51. Ethayarajh, K., Xu, W., Muennighoff, N., Jurafsky, D., Kiela, D. (2024). *KTO: Model Alignment as Prospect Theoretic Optimization.* ICML 2024. arXiv:2402.01306. https://arxiv.org/abs/2402.01306
52. Hong, J., Lee, N., Thorne, J. (2024). *ORPO: Monolithic Preference Optimization without Reference Model.* arXiv:2403.07691. https://arxiv.org/abs/2403.07691
53. Meng, Y., Xia, M., Chen, D. (2024). *SimPO: Simple Preference Optimization with a Reference-Free Reward.* NeurIPS 2024. arXiv:2405.14734. https://arxiv.org/abs/2405.14734
54. Li, X. (2026). *Do Post-Training Algorithms Actually Differ? A Controlled Study Across Model Scales Uncovers Scale-Dependent Ranking Inversions (OXRL).* arXiv:2603.19335. https://arxiv.org/abs/2603.19335
55. Feng, Y., Yang, C. (2026). *An Empirical Study of SFT-DPO Interaction and Parameterization in Small Language Models.* arXiv:2603.20100. https://arxiv.org/abs/2603.20100
56. Yao, D., Yuan, J., Chen, R. (2025). *Enhancing Small LLM Alignment through Margin-Based Objective Modifications under Resource Constraints.* arXiv:2508.08466. https://arxiv.org/abs/2508.08466
57. Tajwar, F., et al. (2024). *Preference Fine-Tuning of LLMs Should Leverage Suboptimal, On-Policy Data.* ICML 2024. arXiv:2404.14367. https://arxiv.org/abs/2404.14367
58. Pang, R. Y., Yuan, W., Cho, K., He, H., Sukhbaatar, S., Weston, J. (2024). *Iterative Reasoning Preference Optimization.* arXiv:2404.19733. https://arxiv.org/abs/2404.19733
59. Pal, A., Karkhanis, D., Dooley, S., Roberts, M., Naidu, S., White, C. (2024). *Smaug: Fixing Failure Modes of Preference Optimisation with DPO-Positive.* arXiv:2402.13228. https://arxiv.org/abs/2402.13228
60. Ivison, H., et al. (2024). *Unpacking DPO and PPO: Disentangling Best Practices for Learning from Preference Feedback.* NeurIPS 2024. arXiv:2406.09279. https://arxiv.org/abs/2406.09279
61. Xu, S., et al. (2024). *Is DPO Superior to PPO for LLM Alignment? A Comprehensive Study.* ICML 2024. arXiv:2404.10719. https://arxiv.org/abs/2404.10719
62. Yuan, W., et al. (2024). *Self-Rewarding Language Models.* ICML 2024. arXiv:2401.10020. https://arxiv.org/abs/2401.10020
63. Lee, H., et al. (2024). *RLAIF vs. RLHF: Scaling Reinforcement Learning from Human Feedback with AI Feedback.* ICML 2024 (PMLR 235). arXiv:2309.00267. https://arxiv.org/abs/2309.00267
64. Tunstall, L., et al. (2023). *Zephyr: Direct Distillation of LM Alignment.* arXiv:2310.16944. https://arxiv.org/abs/2310.16944
65. Cui, G., et al. (2024). *UltraFeedback: Boosting Language Models with Scaled AI Feedback.* ICML 2024. arXiv:2310.01377. https://arxiv.org/abs/2310.01377
66. Lambert, N., et al. (2024). *Tulu 3: Pushing Frontiers in Open Language Model Post-Training.* arXiv:2411.15124. https://arxiv.org/abs/2411.15124
67. Agarwal, R., et al. (2024). *On-Policy Distillation of Language Models: Learning from Self-Generated Mistakes (GKD).* ICLR 2024. arXiv:2306.13649. https://arxiv.org/abs/2306.13649

### Hallucination and small-model learning
68. Gekhman, Z., et al. (2024). *Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?* EMNLP 2024. arXiv:2405.05904. https://arxiv.org/abs/2405.05904
69. Gudibande, A., et al. (2023). *The False Promise of Imitating Proprietary LLMs.* arXiv:2305.15717. https://arxiv.org/abs/2305.15717
70. Zhang, H., et al. (2024). *R-Tuning: Instructing Large Language Models to Say 'I Don't Know'.* NAACL 2024. arXiv:2311.09677. https://arxiv.org/abs/2311.09677
71. Li, Y., et al. (2025). *Small Models Struggle to Learn from Strong Reasoners.* arXiv:2502.12143. https://arxiv.org/abs/2502.12143
72. Xue, F., Fu, Y., Zhou, W., Zheng, Z., You, Y. (2023). *To Repeat or Not To Repeat: Insights from Scaling LLM under Token-Crisis.* NeurIPS 2023. arXiv:2305.13230. https://arxiv.org/abs/2305.13230

### Evaluation
73. Zheng, L., et al. (2023). *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena.* NeurIPS 2023 D&B. arXiv:2306.05685. https://arxiv.org/abs/2306.05685
74. Wang, P., et al. (2023). *Large Language Models are not Fair Evaluators.* arXiv:2305.17926. https://arxiv.org/abs/2305.17926
75. Hada, R., et al. (2024). *Are Large Language Model-based Evaluators the Solution to Scaling Up Multilingual Evaluation?* Findings of EACL 2024. arXiv:2309.07462. https://arxiv.org/abs/2309.07462
76. Hada, R., Gumma, V., Ahmed, M., Bali, K., Sitaram, S. (2024). *METAL: Towards Multilingual Meta-Evaluation.* Findings of NAACL 2024. arXiv:2404.01667. https://arxiv.org/abs/2404.01667
77. Watts, I., et al. (2024). *PARIKSHA: A Large-Scale Investigation of Human-LLM Evaluator Agreement on Multilingual and Multi-Cultural Data.* EMNLP 2024. arXiv:2406.15053. https://arxiv.org/abs/2406.15053
78. Doğruöz, A. S., Liao, X., Blaschke, V., Prange, J., Li, S., Adelani, D. I. (2026). *Challenges and Recommendations for LLM-as-a-Judge in Multilingual Settings and for Low-Resource Languages.* Findings of EMNLP 2026 (to appear). arXiv:2607.02235. https://arxiv.org/abs/2607.02235
79. Chiang, W.-L., et al. (2024). *Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference.* arXiv:2403.04132. https://arxiv.org/abs/2403.04132
80. Card, D., et al. (2020). *With Little Power Comes Great Responsibility.* EMNLP 2020. arXiv:2010.06595. https://arxiv.org/abs/2010.06595
81. Miller, E. (2024). *Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations.* arXiv:2411.00640. https://arxiv.org/abs/2411.00640
82. Madaan, L., et al. (2024). *Quantifying Variance in Evaluation Benchmarks.* arXiv:2406.10229. https://arxiv.org/abs/2406.10229
83. Yang, S., Chiang, W.-L., Zheng, L., Gonzalez, J. E., Stoica, I. (2023). *Rethinking Benchmark and Contamination for Language Models with Rephrased Samples.* arXiv:2311.04850. https://arxiv.org/abs/2311.04850

### Fine-tuning method and quantisation
84. Hu, E. J., et al. (2021). *LoRA: Low-Rank Adaptation of Large Language Models.* arXiv:2106.09685. https://arxiv.org/abs/2106.09685
85. Dettmers, T., Pagnoni, A., Holtzman, A., Zettlemoyer, L. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs.* arXiv:2305.14314. https://arxiv.org/abs/2305.14314
86. Biderman, D., et al. (2024). *LoRA Learns Less and Forgets Less.* TMLR 2024. arXiv:2405.09673. https://arxiv.org/abs/2405.09673
87. Xiao, G., et al. (2023). *SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models.* ICML 2023. arXiv:2211.10438. https://arxiv.org/abs/2211.10438
88. Dettmers, T., Lewis, M., Belkada, Y., Zettlemoyer, L. (2022). *LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale.* NeurIPS 2022. arXiv:2208.07339. https://arxiv.org/abs/2208.07339
89. Marchisio, K., et al. (2024). *How Does Quantization Affect Multilingual LLMs?* Findings of EMNLP 2024. arXiv:2407.03211. https://arxiv.org/abs/2407.03211

---

### Notes on method and limits of this review
- Tokenizer measurements: `tokenizers` 0.21.4 with each model's published `tokenizer.json` (Gemma 3 and Llama 3.2 from the `unsloth/` ungated mirrors, which ship the same tokenizer). Tokens/word = total tokens / whitespace-split words, without special tokens. The compute column is a rough count of matmul parameters per generated token from `config.json` and ignores attention-over-context cost and kernel efficiency. Real CPU latency must be benchmarked with `bench_cpu.py`.
- Several 2026 preprints (Pant et al., Rimal & Rimal, Arkios, OXRL, Feng & Yang) are recent and not peer-reviewed, so cite them as preprints. For 2604.14171, only the abstract page and search-result descriptions were read. Its dataset release link was not found.
- Not covered, because we could not verify a suitable source: a Roman-Urdu chatbot paper (Latin script) and retrieval-augmented generation for Nepali.
