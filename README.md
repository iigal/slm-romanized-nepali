# SmolLM2-135M Romanized Nepali chatbot

This project fine-tunes `HuggingFaceTB/SmolLM2-135M-Instruct` to chat in Romanized Nepali ("Ma thik chhu, dhanyabad!"). It also includes a server where many accounts can chat at the same time.

## Setup
```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## 1. Data
```bash
python data/gen/build_generated.py        # -> data/extra/generated.jsonl (~4.5k conversations)
python data/build_dataset.py --copies 8   # -> data/train.jsonl, data/val.jsonl (~5.5k / 250)
```
The training data comes from these sources:

| Source | What it holds |
|---|---|
| `data/seed_conversations.py` | The original hand-written conversations |
| `data/gen/handwritten.py`, `handwritten2.py` | About 250 natural chats grouped by kind of communication: SMS-style (`k xa`, `hjr`), formal *tapai/hajur*, casual *ta*, code-mixed, English input, Devanagari input, customer support, emotional support, advice, clarifying questions, polite refusals, multi-turn chats, daily life, food, tech help, health, culture, travel, money |
| `data/gen/intents.py` | Several ways of asking the same thing, each mapped to good answers, so the model copes with phrasings it hasn't seen |
| `data/gen/templates.py` | Conversations whose answers are computed: remembering a name, place or food across turns, maths, shopping and restaurant bills, days of the week, number words, vocabulary, reminders |
| `data/hf/english_nepali.csv` | [nirajandhakal/Devnagari-Romanized-Pair](https://huggingface.co/datasets/nirajandhakal/Devnagari-Romanized-Pair), turned into translation requests. Capped at 700 so translation doesn't crowd out chat |
| `data/extra/*.jsonl` | Anything else you add. One line per conversation: `{"messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}]}` |

Some user turns are randomly rewritten in SMS spelling, and some conversations are chained into longer multi-topic sessions.

**Test set rule:** `build_generated.py` drops any conversation that contains a scored question from `eval_model.py`. The test set always uses phrasings the model has never seen.

## 2. Train on Google Colab (GPU)
```bash
python3.12 -m venv .venv-colab && .venv-colab/bin/pip install google-colab-cli
gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory
./colab_train.sh T4 3        # GPU type, epochs. Optional env: BS=8 ACCUM=2 LR=8e-5
```
`colab_train.sh` runs the whole job:
1. Creates a T4 session, installs packages and uploads the code and data.
2. Trains with fp16 mixed precision (about 0.5 s per step) and keeps the round with the best validation score.
3. Runs `eval_model.py` on the GPU and saves the results to `eval_report.md`.
4. Downloads the model to `checkpoints/smollm2-nepali-colab/`, in 40 MB parts with sha256 checks and retries.
5. Always stops the session, even if a step fails.

Things to know about Colab:
- Free-tier sessions are reclaimed when the kernel sits idle, and file downloads don't count as activity. The script runs a keep-alive loop on the kernel while it downloads.
- `colab ssh` rejected the SSH key here, so the script uses `colab exec` instead.
- `colab exec` exits 0 even when the remote code fails, so each step prints an OK marker that the script checks.

To train locally on CPU instead: `python -u train.py --epochs 3`. It is about 20× slower.

## 2b. Evaluate
```bash
python eval_model.py checkpoints/smollm2-nepali-colab --out eval_report.md
```
The test set has 27 conversations:
- 13 are scored automatically: maths, prices, days, number words, a fact, recalling a name, place or food from earlier turns, a restaurant bill, and translation.
- 14 are open-ended (support, advice, emotional support, different registers and scripts) and are printed for you to read.
- Any reply in Devanagari or plain English is flagged.

## 3. Serve (multi-user)
```bash
MODEL_PATH=checkpoints/smollm2-nepali-colab API_KEY=change-me \
  .venv/bin/uvicorn server:app --host 0.0.0.0 --port 8000 --workers 1
```

How it handles many accounts at once:
- **Isolated sessions.** History is keyed by `(user_id, session_id)`, so one user never sees another user's chat. A lock on each session keeps one user's messages in order.
- **Batched generation.** Requests from different users are collected for up to 30 ms (`BATCH_WINDOW_MS`) and generated together, up to `MAX_BATCH`.
- **History trimming.** Only the most recent turns that fit in `HISTORY_TOKENS` are sent to the model.
- **Protection.** Idle sessions expire (`SESSION_TTL_SEC`), the number of sessions is capped (`MAX_SESSIONS`), and the server returns 503 when the queue is full.

### API
```bash
# new conversation (the response includes a session_id)
curl -s localhost:8000/chat -H 'X-API-Key: change-me' -H 'Content-Type: application/json' \
  -d '{"user_id":"acct-42","message":"Namaste, k chha?"}'
# continue it
curl -s localhost:8000/chat -H 'X-API-Key: change-me' -H 'Content-Type: application/json' \
  -d '{"user_id":"acct-42","session_id":"<id>","message":"Momo kasari banaune?"}'
curl -s localhost:8000/sessions/acct-42/<id> -H 'X-API-Key: change-me'      # history
curl -s -X DELETE localhost:8000/sessions/acct-42/<id> -H 'X-API-Key: change-me'  # reset
```

Your app's backend should call this server and pass its own authenticated user id as `user_id`. Do not expose this server directly to browsers: the API key is a server-to-server secret.

### Test concurrency
```bash
python test_multiuser.py --users 6 --api-key change-me
```

### CPU serving (int8, low memory)
```bash
.venv/bin/uvicorn server:app --env-file configs/cpu-int8-lowmem.env --host 0.0.0.0 --port 8000 --workers 1
.venv/bin/python bench_cpu.py checkpoints/smollm2-360m-nepali     # fp32 vs int8: memory, speed, quality -> bench_report_cpu.md
```
`QUANTIZE=int8` loads the model with every `nn.Linear` in dynamic int8: int8 weights with one scale per output channel, and activations quantised on the fly per matmul. Plain dynamic int8 doesn't work on SmolLM2. Its activations have huge channel outliers (up to ~1000× the mean at `down_proj` inputs), and top-1 agreement with fp32 falls to ~30%. The engine therefore does two things first:
1. **SmoothQuant.** It runs a short calibration pass over `data/val.jsonl` and moves the outliers from the activations into the weights. The fp32 maths is unchanged; only the int8 rounding error shrinks.
2. **Keeps `down_proj` in fp32** (`INT8_FP32_DOWN=all`, the default). This is the most sensitive layer. `INT8_FP32_DOWN=4` keeps only the 4 worst layers in fp32, which is faster and smaller but less accurate.

Measured on the base SmolLM2-360M (4-core Intel i5, torch 2.2.2):

| | RSS warm | load peak | tok/s batch 1 | tok/s batch 4 | agreement with fp32 (cos / top-1) |
|---|---|---|---|---|---|
| fp32 | ~1.6 GB | 2.3 GB | 10–17 | 18–33 | reference |
| int8 (`FP32_DOWN=all`) | ~1.05 GB | 1.2 GB | 1.4× fp32 | 1.6–1.8× | 0.996 / 0.83–0.87 |
| int8 (`FP32_DOWN=4`) | ~0.85 GB | 1.0 GB | 1.4× | 2.0–2.2× | 0.986–0.989 / 0.76–0.79 |

Weight-only int8 (fp32 activations) would be near-lossless, but it ran at 2.3 tok/s here, so it isn't offered. Re-run `bench_cpu.py` on each new checkpoint. Its report also compares the eval auto-checks and lists every greedy reply that differs from fp32.

The first int8 start builds from the fp32 checkpoint (peak ~2.3 GB, ~30 s) and saves the result to `INT8_CACHE_DIR` (default `.cache/int8`). Later starts load the cache in ~2 s. For a server with little RAM, run `python engine.py build-int8 <model>` elsewhere and copy `.cache/int8/` across. The cache is keyed on a hash of the weights, so a retrained checkpoint rebuilds automatically.

### Scaling notes
- Sessions live in process memory. If you run more than one replica, move `SessionStore` to Redis and use sticky routing or a shared store.
- On a GPU server, raise `MAX_BATCH` (e.g. 32). For high traffic, serve the checkpoint with vLLM, which batches continuously, and keep this file's session logic in front of it.

## Data sources and attribution

The training data combines the sources below. `data/MANIFEST.json` gives exact counts and checksums
for each build, `data/incoming/PROVENANCE.jsonl` lists every external batch, and `RESEARCH_LOG.md`
describes how each source was made and reviewed.

| Source | Files | How it was made | Licence / terms |
|---|---|---|---|
| Agent-written conversations | `data/extra/agent_*.jsonl` | Written by Claude (Anthropic) subagents from the briefs in `data/gen/` and `RESEARCH_LOG.md` Appendix A, then rule-checked and reviewed | released with this repository |
| Templated conversations | `data/extra/generated.jsonl` (from `data/backup/generated.before_clean.jsonl`) | Templates and handwritten lines in `data/gen/`, cleaned by `data/gen/clean_generated.py` | released with this repository |
| Seed conversations | `data/seed_conversations.py` | Handwritten | released with this repository |
| **Google Gemini-generated conversations** | `data/incoming/raw/gemini_*` → `data/extra/ext_gemini_*.jsonl` | **Generated with Google Gemini** (web app, model **Gemini 4 Neon**, "Deeper analysis" tier, thinking level Low) and provided by the project author; spelling normalised and reviewed with `data/gen/ingest_external.py` | Generated with Google Gemini; use is subject to Google's Gemini terms of service |
| Sentence pairs | fetched by `data/fetch_hf.sh` | [nirajandhakal/Devnagari-Romanized-Pair](https://huggingface.co/datasets/nirajandhakal/Devnagari-Romanized-Pair) @ `e4a16f9` | Apache-2.0 |

Base models: [SmolLM2](https://huggingface.co/HuggingFaceTB) (Hugging Face, Apache-2.0).

Acknowledgements: parts of the training data were generated with **Google Gemini** and with **Claude
(Anthropic)**.
