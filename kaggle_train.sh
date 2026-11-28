#!/usr/bin/env bash
# Train on a Kaggle GPU (T4) with the same train.py and settings as colab_train.sh, then download
# the checkpoint. Used when Colab's free GPU is unavailable (see RESEARCH_LOG.md, 2026-11-27).
#
# One-time setup (by the user): phone-verified Kaggle account, then EITHER
#   new-style token: Settings -> API -> Generate New Token -> copy, then
#     mkdir -p ~/.kaggle && pbpaste > ~/.kaggle/access_token && chmod 600 ~/.kaggle/access_token
#   OR legacy: Create Legacy API Key -> kaggle.json -> ~/.kaggle/kaggle.json (chmod 600)
#
# Usage:  KAGGLE_USERNAME=<user> OUT_LOCAL=checkpoints/<name> TRAIN_EXTRA=--fp32 BS=4 ACCUM=4 LR=1e-4 ./kaggle_train.sh [EPOCHS]
#         Gemma (Step B): add MODEL_SRC=google/gemma-3/transformers/gemma-3-270m-it/1 TRANSFORMERS=4.57.1
#         -> the kernel mounts the Kaggle model (licence accepted on Kaggle), runs trim_vocab.py on it, then trains.
#         (KAGGLE_USERNAME may be omitted when ~/.kaggle/kaggle.json exists)
# Output: $OUT_LOCAL/, $LOG_LOCAL (training stdout), $RUN_DIR/ (kernel source + metadata)
# Parallel runs: give each SLUG_KERNEL, RUN_DIR, LOG_LOCAL its own value; SKIP_DATA_UPLOAD=1 if data unchanged.
set -euo pipefail
cd "$(dirname "$0")"

EPOCHS="${1:-3}"
BS="${BS:-4}"; ACCUM="${ACCUM:-4}"; LR="${LR:-1e-4}"
OUT_LOCAL="${OUT_LOCAL:?set OUT_LOCAL (never reuse an existing checkpoint dir)}"
K=.venv-kaggle/bin/kaggle
[[ -e "$OUT_LOCAL" ]] && { echo "[local] ERROR: $OUT_LOCAL exists; refusing to overwrite"; exit 1; }
USER_NAME="${KAGGLE_USERNAME:-$(python3 -c 'import json,os; print(json.load(open(os.path.expanduser("~/.kaggle/kaggle.json")))["username"])' 2>/dev/null || true)}"
[[ -n "$USER_NAME" ]] || { echo "[local] ERROR: set KAGGLE_USERNAME (new-style token has no username)"; exit 1; }
DATA_SHA=$(python3 -c 'import json; print(json.load(open("data/MANIFEST.json"))["outputs"]["data/train.jsonl"][:12])')
SLUG_DATA="romanized-nepali-sft-data"
SLUG_KERNEL="${SLUG_KERNEL:-romanized-nepali-sft-train}"   # use a distinct slug per parallel run
RUN_DIR="${RUN_DIR:-kaggle_run}"; LOG_LOCAL="${LOG_LOCAL:-kaggle_train.log}"

echo "[local] packaging data (train.jsonl sha256 ${DATA_SHA}...) as private dataset $USER_NAME/$SLUG_DATA"
rm -rf "$RUN_DIR" && mkdir -p "$RUN_DIR/data" "$RUN_DIR/kernel"
cp train.py trim_vocab.py data/train.jsonl data/val.jsonl data/MANIFEST.json "$RUN_DIR/data/"
cat > "$RUN_DIR/data/dataset-metadata.json" <<EOF
{"title": "romanized-nepali-sft-data", "id": "$USER_NAME/$SLUG_DATA", "licenses": [{"name": "other"}]}
EOF
if [[ -n "${SKIP_DATA_UPLOAD:-}" ]]; then
  echo "[local] SKIP_DATA_UPLOAD set: using the dataset version already on Kaggle"
elif $K datasets status "$USER_NAME/$SLUG_DATA" >/dev/null 2>&1; then
  $K datasets version -p "$RUN_DIR/data" -m "train.jsonl ${DATA_SHA}" -r zip
else
  $K datasets create -p "$RUN_DIR/data" -r zip   # private by default
fi
echo "[local] waiting for dataset to be ready..."
for i in $(seq 1 60); do
  s=$($K datasets status "$USER_NAME/$SLUG_DATA" 2>/dev/null || true)
  [[ "$s" == *ready* ]] && break; sleep 10
done

cat > "$RUN_DIR/kernel/job.py" <<EOF
import glob, os, subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==${TRANSFORMERS:-4.49.0}", "accelerate"], check=True)
src = os.path.dirname(glob.glob("/kaggle/input/**/train.py", recursive=True)[0])
print("data dir:", src, flush=True)
base = []
if "${MODEL_SRC:-}":
    cfgs = [c for c in glob.glob("/kaggle/input/**/config.json", recursive=True) if "gemma" in c.lower()]
    mdir = os.path.dirname(cfgs[0]); print("base model dir:", mdir, flush=True)
    os.chdir(src)  # trim_vocab.py reads data/train.jsonl paths relative to cwd -> pass explicit paths
    r = subprocess.run([sys.executable, "-u", f"{src}/trim_vocab.py", "--base", mdir, "--out", "/kaggle/working/base_trim",
                        "--data", f"{src}/train.jsonl", f"{src}/val.jsonl"])
    if r.returncode: print(f"REMOTE_FAILED trim exit={r.returncode}", flush=True); sys.exit(r.returncode)
    os.chdir("/kaggle/working")
    base = ["--base", "/kaggle/working/base_trim"]
cmd = [sys.executable, "-u", f"{src}/train.py", "--train", f"{src}/train.jsonl", "--val", f"{src}/val.jsonl",
       "--epochs", "$EPOCHS", "--bs", "$BS", "--grad-accum", "$ACCUM", "--lr", "$LR",
       "--out", "/kaggle/working/ckpt", "--save-fp16"] + base + "${TRAIN_EXTRA:-}".split()
print("cmd:", " ".join(cmd), flush=True)
rc = subprocess.run(cmd).returncode
print("REMOTE_TRAIN_OK" if rc == 0 else f"REMOTE_FAILED exit={rc}", flush=True)
import shutil
if base and rc == 0:  # keep trim provenance with the checkpoint; drop the untuned trimmed base from outputs
    for f in ("TRIM_INFO.json", "trim_map.json"):
        shutil.copy(f"/kaggle/working/base_trim/{f}", f"/kaggle/working/ckpt/{f}")
shutil.rmtree("/kaggle/working/base_trim", ignore_errors=True)
sys.exit(rc)
EOF
cat > "$RUN_DIR/kernel/kernel-metadata.json" <<EOF
{"id": "$USER_NAME/$SLUG_KERNEL", "title": "$SLUG_KERNEL", "code_file": "job.py", "language": "python",
 "kernel_type": "script", "is_private": true, "enable_gpu": true, "enable_internet": true,
 "dataset_sources": ["$USER_NAME/$SLUG_DATA"], "competition_sources": [], "kernel_sources": [],
 "model_sources": [$( [[ -n "${MODEL_SRC:-}" ]] && echo "\"$MODEL_SRC\"" )]}
EOF

echo "[local] pushing kernel (GPU T4, epochs=$EPOCHS bs=$BS accum=$ACCUM lr=$LR extra='${TRAIN_EXTRA:-}')"
$K kernels push -p "$RUN_DIR/kernel" --accelerator NvidiaTeslaT4
echo "[local] polling status every 60 s..."
while true; do
  st=$($K kernels status "$USER_NAME/$SLUG_KERNEL" 2>&1 || true)
  echo "$(date '+%T') $st"
  # match only Kaggle kernel states; a local network/DNS error (e.g. "ConnectionError") just retries
  case "$st" in *KernelWorkerStatus.COMPLETE*|*'"complete"'*) break ;;
    *KernelWorkerStatus.ERROR*|*KernelWorkerStatus.CANCEL*|*'"error"'*|*'"cancel'*) echo "[local] ERROR: kernel ended: $st"; break ;; esac
  sleep 60
done

echo "[local] downloading outputs..."
rm -rf "$RUN_DIR/out" && mkdir -p "$RUN_DIR/out"
$K kernels output "$USER_NAME/$SLUG_KERNEL" -p "$RUN_DIR/out"
cp "$RUN_DIR"/out/*.log "$LOG_LOCAL" 2>/dev/null || true
grep -q "REMOTE_TRAIN_OK" "$RUN_DIR"/out/*.log 2>/dev/null || { echo "[local] ERROR: training did not finish OK (see $RUN_DIR/out)"; exit 1; }
[[ -s "$RUN_DIR/out/ckpt/model.safetensors" ]] || { echo "[local] ERROR: checkpoint missing"; exit 1; }
mkdir -p "$(dirname "$OUT_LOCAL")" && mv "$RUN_DIR/out/ckpt" "$OUT_LOCAL"
echo "[local] done -> $OUT_LOCAL"; ls -la "$OUT_LOCAL"
