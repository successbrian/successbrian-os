#!/bin/bash
# Find active training log and show recent progress
# Usage: ./find_training_log.sh

MODEL_DIR="${HOME}/.hermes/profiles/altair/models/altair-brain-v1"
LOG_FILES=$(ls -t "${MODEL_DIR}"/*.log 2>/dev/null | grep -E "resume|train-resume" | head -1)

if [ -z "$LOG_FILES" ]; then
    echo "No resume log found, checking all train logs..."
    LOG_FILES=$(ls -t "${MODEL_DIR}"/*.log 2>/dev/null | head -1)
fi

if [ -n "$LOG_FILES" ]; then
    echo "Active log: $LOG_FILES"
    echo "--- Last 10 lines ---"
    tail -10 "$LOG_FILES" 2>/dev/null
    
    echo ""
    echo "--- Running process check ---"
    ps aux | grep train_altair_brain | grep -v grep || echo "No training process found"
    
    echo ""
    echo "--- Checkpoint status ---"
    ls -td "${MODEL_DIR}"/checkpoint-*/ 2>/dev/null | head -3
else
    echo "No training logs found in $MODEL_DIR"
fi