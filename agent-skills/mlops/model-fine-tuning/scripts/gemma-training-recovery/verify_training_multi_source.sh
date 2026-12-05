#!/bin/bash
# Multi-source training verification script
# Checks process, checkpoint state, and log file for comprehensive status

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL_DIR="${MODEL_DIR:-/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1}"

echo "========================================="
echo "   MULTI-SOURCE TRAINING VERIFICATION"
echo "========================================="

# 1. Process check
echo -e "\n[1] Process Status:"
PID=$(pgrep -f "train_altair_brain" | head -1)
if [ -n "$PID" ]; then
    ps -p "$PID" -o pid,%cpu,rss,stat,etime,cmd --no-headers 2>/dev/null || echo "  Process $PID not fully queryable"
else
    echo "  No training process found"
    exit 0
fi

# 2. Last checkpoint state
echo -e "\n[2] Last Checkpoint State:"
LATEST_CP=$(ls -td "$MODEL_DIR"/checkpoint-*/ 2>/dev/null | head -1)
if [ -n "$LATEST_CP" ]; then
    STATE_FILE="$LATEST_CP/trainer_state.json"
    if [ -f "$STATE_FILE" ]; then
        STEP=$(python3 -c "import json; print(json.load(open('$STATE_FILE'))['global_step'])" 2>/dev/null || echo "unknown")
        EPOCH=$(python3 -c "import json; print(f\"{json.load(open('$STATE_FILE'))['epoch']:.4f}\")" 2>/dev/null || echo "unknown")
        echo "  Checkpoint: $(basename $LATEST_CP)"
        echo "  Saved step: $STEP"
        echo "  Saved epoch: $EPOCH"
        echo "  Mtime: $(stat -c %y "$LATEST_CP" | cut -d. -f1)"
    fi
else
    echo "  No checkpoints found"
fi

# 3. Log file progress
echo -e "\n[3] Log File Progress:"
LOG_FILE=$(ls -t "$MODEL_DIR"/train-resume-*.log "$MODEL_DIR"/train-*.log 2>/dev/null | grep -v "train-cpu\|train-gpu" | head -1)
if [ -f "$LOG_FILE" ]; then
    LAST_STEP=$(grep -oP "step \K[0-9]+" "$LOG_FILE" 2>/dev/null | tail -1 || echo "unknown")
    LOG_MTIME=$(stat -c %y "$LOG_FILE" 2>/dev/null | cut -d. -f1 || echo "unknown")
    echo "  Log: $(basename $LOG_FILE)"
    echo "  Last step logged: $LAST_STEP"
    echo "  Log mtime: $LOG_MTIME"
else
    echo "  No log file found"
fi

# 4. Comparison summary
echo -e "\n[4] Status Summary:"
if [ -n "$PID" ] && [ "$STEP" != "$LAST_STEP" ] 2>/dev/null; then
    echo "  ✓ Training in progress (log ahead of checkpoint save)"
    echo "  ✓ Steps $STEP to $LAST_STEP completed since last checkpoint"
elif [ -n "$PID" ] && [ "$STEP" = "$LAST_STEP" ] 2>/dev/null; then
    echo "  ✓ Training in progress (at checkpoint synchronization point)"
else
    echo "  ! Check process details above"
fi

echo -e "\n========================================="