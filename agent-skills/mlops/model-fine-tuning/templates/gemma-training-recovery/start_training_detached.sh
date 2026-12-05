#!/bin/bash
# Wrapper to fully detach training from terminal session.
# Prevents zombie processes when the launching terminal dies.
#
# Usage: setsid ./start_training.sh &
#
# The 'exec' is critical — it replaces the bash process with python,
# so only one process needs monitoring/killing.

cd "$(dirname "$0")/.." || exit 1

export PYTHONUNBUFFERED=1
export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-}"

exec python3 -u scripts/train_model.py \
    --data /tmp/training_data.jsonl \
    --model "HuggingFace/model-name" \
    --output ~/model-output \
    --epochs 1 \
    "$@" \
    >> logs/train.log 2>&1
