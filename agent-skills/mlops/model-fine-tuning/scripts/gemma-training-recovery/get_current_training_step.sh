#!/bin/bash
# Quick extraction of current training step from log file
# Usage: ./get_training_step.sh [model_dir]
# Returns: step number or "unknown"

MODEL_DIR="${1:-/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1}"

# Find most recent log file
LOG_FILE=$(ls -t "$MODEL_DIR"/train-resume-*.log "$MODEL_DIR"/train-*.log 2>/dev/null | grep -v "train-cpu|train-gpu" | head -1)

if [ -z "$LOG_FILE" ] || [ ! -f "$LOG_FILE" ]; then
    echo "unknown"
    exit 0
fi

# Extract step from tqdm format: "step/709 [time<remaining]" or progress bar like "615/709"
# Look for pattern N/709 where N is a number
STEP=$(grep -oE '^[0-9]+/709|[0-9]+/709 \[' "$LOG_FILE" 2>/dev/null | tail -1 | cut -d'/' -f1)

if [ -z "$STEP" ]; then
    echo "unknown"
else
    echo "$STEP"
fi