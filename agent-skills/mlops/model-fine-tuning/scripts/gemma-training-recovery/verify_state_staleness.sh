#!/bin/bash
# verify_state_staleness.sh - Detect stale training_state.json vs live process
# When --no_log_to_db is set, state files can be stale - check process and logs instead

set -e

STATE_FILE="/home/llm-training/training_state.json"
MODEL_DIR="$HOME/.hermes/profiles/altair/models/altair-brain-v1"

# Find training process
PID=$(pgrep -f "train_altair_brain" | head -1)

if [ -z "$PID" ]; then
    echo "No training process found"
    exit 0
fi

# Get process start time (epoch seconds)
PROC_MTIME=$(stat -c %Y /proc/$PID 2>/dev/null || echo "0")

# Get state file mtime
if [ -f "$STATE_FILE" ]; then
    STATE_MTIME=$(stat -c %Y "$STATE_FILE" 2>/dev/null || echo "0")
else
    STATE_MTIME=0
fi

# Compare timestamps
if [ "$STATE_MTIME" -gt 0 ] && [ "$STATE_MTIME" -lt "$PROC_MTIME" ]; then
    echo "[WARN] State file is STALE - written before process started"
    echo "  State file step: $(jq -r '.step' "$STATE_FILE" 2>/dev/null || echo 'unknown')"
    echo "  State file modified: $(date -d "@$STATE_MTIME" '+%Y-%m-%d %H:%M:%S')"
    echo "  Process started: $(date -d "@$PROC_MTIME" '+%Y-%m-%d %H:%M:%S')"
fi

# Show process resources
CPU=$(ps -p $PID -o %cpu --no-headers 2>/dev/null | tr -d ' ')
RSS=$(ps -p $PID -o rss --no-headers 2>/dev/null | awk '{printf "%.0f", $1/1024}')

echo "Process $PID: ${CPU}% CPU, ${RSS}MB RSS"

# Show log progress if exists
LOGS=$(ls -t "$MODEL_DIR/train-resume-"*.log 2>/dev/null | head -1)
if [ -n "$LOGS" ]; then
    LATEST_STEP=$(grep -oE "[0-9]+/709" "$LOGS" | tail -1)
    LOG_MTIME=$(stat -c %Y "$LOGS")
    echo "Log progress: $LATEST_STEP (modified: $(date -d "@$LOG_MTIME" '+%H:%M:%S'))"
fi

# Determine status
if [ "${CPU%.*}" -gt 20 ] && [ "$RSS" -gt 20000 ]; then
    echo "STATUS: TRAINING ACTIVE (high CPU and memory)"
elif [ "$STATE_MTIME" -gt 0 ] && [ "$STATE_MTIME" -ge "$PROC_MTIME" ]; then
    echo "STATUS: TRAINING ACTIVE (state file current)"
else
    echo "STATUS: UNKNOWN - check manually"
fi