#!/usr/bin/env bash
# Retry colab_train.sh until Colab grants the GPU. Only failures BEFORE training starts
# (e.g. "503 Service Unavailable" when creating the session) are retried; once training has
# started, the result (success or failure) is final.
#
# Usage: OUT_LOCAL=... TRAIN_EXTRA=... BS=.. ACCUM=.. LR=.. ./colab_retry.sh [GPU] [EPOCHS] [MAX_TRIES] [WAIT_SEC]
set -uo pipefail
cd "$(dirname "$0")"
GPU="${1:-T4}"; EPOCHS="${2:-3}"; MAX="${3:-24}"; WAIT="${4:-1800}"
RLOG="colab_retry.log"
for i in $(seq 1 "$MAX"); do
  echo "$(date '+%F %T') attempt $i/$MAX: ./colab_train.sh $GPU $EPOCHS" | tee -a "$RLOG"
  ./colab_train.sh "$GPU" "$EPOCHS" > colab_run.out 2>&1; rc=$?
  if grep -q "^\[local\] training:" colab_run.out; then
    echo "$(date '+%F %T') training started on attempt $i; final exit code $rc (see colab_run.out)" | tee -a "$RLOG"
    exit $rc
  fi
  echo "$(date '+%F %T') attempt $i failed before training (exit $rc): $(grep -o -m1 -E 'Service Unavailable|TooManyAssignments|[A-Za-z]+Error[^│]{0,80}' colab_run.out)" | tee -a "$RLOG"
  [[ $i -lt $MAX ]] && sleep "$WAIT"
done
echo "$(date '+%F %T') gave up after $MAX attempts" | tee -a "$RLOG"; exit 1
