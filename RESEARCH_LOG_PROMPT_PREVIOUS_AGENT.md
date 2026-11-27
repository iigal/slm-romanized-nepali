# Prompt for the earlier agent (paste into that session)

---

We're writing a research paper on this project (Romanized Nepali SLM chatbot,
<repo>). Please record everything you did in your
session in `RESEARCH_LOG.md` at the project root. The file already exists. It has a short
"Phase 0: Background" summary and newer dated entries after it. Replace the Phase 0 summary with a
full account, split into dated subsections. Do not edit the entries dated 2026-11-27 or later.

For each experiment or change, write down:

1. **Motivation.** The problem you were solving and what you saw that prompted it.
2. **What changed.** Files created or edited (exact paths), scripts and the exact commands, and
   hyperparameters: base model, LR, epochs, batch size, gradient accumulation, max sequence length,
   precision, scheduler, warmup, seed.
3. **Data.** How each source was built: the seed conversations, `data/gen/*` templates and
   handwritten sets, the HF dataset (name, licence, filtering), the agent-written files (the prompts
   or briefs given to the agents, how many agents, the review process, what `check_agents.py` and
   `fix_agents.py` check and fix, and counts before and after review), and the Nepali Congress
   fact list and neutrality rules with how they were enforced.
4. **Evaluation.** How `eval_model.py` works: the 13 cases, the categories, how each is checked
   automatically, and how eval prompts are kept out of training. Include the full score for each
   model (v0, v3, v4, v5) and where its report file is.
5. **Numbers.** Training and validation loss per epoch, steps, wall-clock time per step and
   in total, the GPU, and peak memory where known.
6. **Failures and dead ends.** The fp16 overflow on the T4 with 360M (how you found it and the
   symptoms), L4 being refused on the free tier, the hanging GPU eval step, Colab disconnects and
   re-authentication, and anything else you tried that didn't work and why.
7. **Serving and quantisation.** The `server.py`/`engine.py` design (batching, settings), and the
   int8 CPU work: what was tried (plain int8, mmap, weight-only, SmoothQuant plus dynamic int8), the
   latency, memory and quality numbers for each, and why the final recipe was chosen. Use
   `bench_report_cpu.md` if it's relevant.
8. **Decisions and reasons.** For example why SmolLM2, why full fine-tuning instead of LoRA, why
   Romanized only, and how the system prompt was chosen.

Rules:
- Only write numbers you can check from files, logs or reports in the repo. If a number is
  unknown, write "unknown" rather than estimating it.
- Use the same Markdown style as the existing entries: tables for numbers, and exact paths and
  commands in code formatting.
- Don't change any code or data. Only edit `RESEARCH_LOG.md`.
- At the end, list anything you think is missing for the paper (ablations worth running, baselines,
  related work to cite).
