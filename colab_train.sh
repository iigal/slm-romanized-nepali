#!/usr/bin/env bash
# Train on a Google Colab GPU with the Colab CLI, evaluate there, then download the checkpoint.
#
# One-time login (opens a browser):
#   gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory
#
# Usage:   ./colab_train.sh [GPU] [EPOCHS]          e.g. ./colab_train.sh T4 4
#          BS=8 ACCUM=2 LR=8e-5 ./colab_train.sh T4 4
# Output:  checkpoints/smollm2-nepali-colab/, colab_train.log, eval_report.md
set -euo pipefail
cd "$(dirname "$0")"

GPU="${1:-T4}"
EPOCHS="${2:-4}"
BS="${BS:-8}"; ACCUM="${ACCUM:-2}"; LR="${LR:-8e-5}"
SESSION="nepali-train"
COLAB="${COLAB:-.venv-colab/bin/colab}"
C=("$COLAB" --auth=adc)
OUT_LOCAL="${OUT_LOCAL:-checkpoints/smollm2-360m-nepali}"
LOG="colab_train.log"
PARTS="checkpoints/.parts"

[[ -f data/train.jsonl ]] || .venv/bin/python data/build_dataset.py --copies 8

# Run Python on the Colab kernel (no SSH needed). Output streams back live.
# NOTE: `colab exec` exits 0 even when the remote code raises, so each step prints an OK marker we check.
remote_py() { "${C[@]}" exec -s "$SESSION" --timeout 0; }

KEEPALIVE_PID=""
cleanup() {
  [[ -n "$KEEPALIVE_PID" ]] && kill "$KEEPALIVE_PID" 2>/dev/null || true
  echo "[local] stopping Colab session $SESSION"; "${C[@]}" stop -s "$SESSION" </dev/null || true
}
trap cleanup EXIT

echo "[local] creating $GPU session..."
"${C[@]}" new -s "$SESSION" --gpu "$GPU" </dev/null

echo "[local] installing packages (torch is preinstalled on Colab)..."
"${C[@]}" install -s "$SESSION" "transformers==4.49.0" "accelerate" </dev/null

echo "[local] uploading code + data..."
for f in train.py eval_model.py data/seed_conversations.py data/train.jsonl data/val.jsonl; do
  "${C[@]}" upload -s "$SESSION" "$f" "/content/$(basename "$f")" </dev/null
done

run_remote() {  # run_remote MARKER cmd... : stream a subprocess on the VM, print MARKER on success
  local marker="$1"; shift
  local args; args=$(printf '"%s", ' "$@")
  remote_py <<EOF
import subprocess
p = subprocess.Popen([${args}], cwd="/content", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
for line in p.stdout:
    if "warning" not in line.lower():
        print(line, end="", flush=True)
if p.wait() == 0:
    print("${marker}", flush=True)
else:
    print(f"REMOTE_FAILED exit={p.returncode}", flush=True)
EOF
}

echo "[local] training: epochs=$EPOCHS bs=$BS accum=$ACCUM lr=$LR (log -> $LOG)"
run_remote REMOTE_TRAIN_OK python -u /content/train.py --train /content/train.jsonl --val /content/val.jsonl \
  --epochs "$EPOCHS" --bs "$BS" --grad-accum "$ACCUM" --lr "$LR" --out /content/ckpt --save-fp16 ${TRAIN_EXTRA:-} 2>&1 | tee "$LOG"
grep -q "^REMOTE_TRAIN_OK" "$LOG" || { echo "[local] ERROR: training failed on Colab (see $LOG)"; exit 1; }

echo "[local] evaluating on held-out prompts (on the GPU)..."
run_remote REMOTE_EVAL_OK python /content/eval_model.py /content/ckpt --out /content/eval_report.md 2>&1 \
  | grep -E "Auto-checked|REMOTE_" || true
"${C[@]}" download -s "$SESSION" /content/eval_report.md eval_report.md </dev/null || echo "[local] WARN: could not fetch eval report"

echo "[local] packaging checkpoint into 40MB parts..."
remote_py <<'EOF' | tee "$PARTS.manifest.tmp"
import hashlib, os, shutil, subprocess
shutil.rmtree("/content/parts", ignore_errors=True); os.makedirs("/content/parts")
subprocess.run(["tar", "cf", "/content/ckpt.tar", "-C", "/content", "ckpt"], check=True)
subprocess.run(["split", "-b", "40m", "-d", "/content/ckpt.tar", "/content/parts/ckpt.tar.part"], check=True)
for f in sorted(os.listdir("/content/ckpt")):
    print("FILE", f, os.path.getsize(f"/content/ckpt/{f}"))
for f in sorted(os.listdir("/content/parts")):
    print("PART", f, hashlib.sha256(open(f"/content/parts/{f}", "rb").read()).hexdigest())
print("REMOTE_TAR_OK")
EOF
grep -q "^REMOTE_TAR_OK" "$PARTS.manifest.tmp" || { echo "[local] ERROR: packaging failed"; exit 1; }

# Free-tier sessions are reclaimed when the kernel is idle, and file downloads don't count as
# activity. Keep the kernel busy with a tiny loop while we download (the kernel runs one cell at a time,
# so this must start AFTER the packaging step, which also uses the kernel).
echo "[local] starting kernel keep-alive"
printf 'import time\nfor i in range(1080):\n    print("keepalive", i, flush=True)\n    time.sleep(10)\n' \
  | "${C[@]}" exec -s "$SESSION" --timeout 0 >/dev/null 2>&1 &
KEEPALIVE_PID=$!
sleep 5

echo "[local] downloading parts (with retries + sha256 check)..."
rm -rf "$PARTS" && mkdir -p "$PARTS"
grep "^PART " "$PARTS.manifest.tmp" | while read -r _ name sum; do
  ok=0
  for attempt in 1 2 3 4 5; do
    "${C[@]}" download -s "$SESSION" "/content/parts/$name" "$PARTS/$name" </dev/null >"$PARTS/.dl.log" 2>&1 || true
    if [[ -f "$PARTS/$name" ]] && [[ "$(shasum -a 256 "$PARTS/$name" | cut -d' ' -f1)" == "$sum" ]]; then ok=1; break; fi
    echo "[local]   retry $name (attempt $attempt failed: $(grep -v '^\s*$' "$PARTS/.dl.log" | tail -1 | cut -c1-160))"
    rm -f "$PARTS/$name"; sleep $((attempt * 10))
  done
  [[ $ok == 1 ]] || { echo "[local] ERROR: could not download $name"; exit 1; }
  echo "[local]   got $name"
done

cat "$PARTS"/ckpt.tar.part* > "$PARTS/ckpt.tar"
TMP="$(mktemp -d checkpoints/.extract.XXXX)"
tar xf "$PARTS/ckpt.tar" -C "$TMP" --strip-components=1
[[ -s "$TMP/model.safetensors" ]] || { echo "[local] ERROR: checkpoint missing model.safetensors"; exit 1; }
rm -rf "$OUT_LOCAL" && mv "$TMP" "$OUT_LOCAL"
rm -rf "$PARTS" "$PARTS.manifest.tmp"
echo "[local] done -> $OUT_LOCAL"
ls -la "$OUT_LOCAL"
