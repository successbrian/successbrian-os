#!/bin/bash
# Fully detached training launcher — survives terminal session death
# Usage: setsid ./start_training.sh &
#
# Customize: TRAIN_SCRIPT, LOG_FILE, MODEL_DIR

TRAIN_SCRIPT="scripts/train_altair_brain.py"
LOG_FILE="models/altair-brain-v1/train.log"

cd /home/successbrian/.hermes/profiles/altair
export PYTHONUNBUFFERED=1
export CUDA_VISIBLE_DEVICES=""

echo "[$(date)] Starting training: $TRAIN_SCRIPT" >> "$LOG_FILE"

# exec replaces bash with python — no intermediate shell survives
exec python3 -u "$TRAIN_SCRIPT" >> "$LOG_FILE" 2>&1
