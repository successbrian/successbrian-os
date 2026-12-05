#!/bin/bash
# CPU Training Stealth Period Verification
# When training runs on CPU with --no_log_to_db, traditional indicators are misleading
# This script verifies training is progressing during the "stealth period"

set -e

# Find training process
PID=$(pgrep -f "train_altair_brain" 2>/dev/null | head -1)

if [ -z "$PID" ]; then
    echo "[ALERT] No training process found"
    exit 1
fi

echo "[OK] Training process found: PID $PID"

# Get stats
CPU=$(ps -p $PID -o %cpu --no-headers 2>/dev/null | tr -d ' ')
RSS_KB=$(cat /proc/$PID/status 2>/dev/null | grep VmRSS | awk '{print $2}')
RSS_MB=$((RSS_KB / 1024))
STAT=$(ps -p $PID -o stat --no-headers 2>/dev/null | tr -d ' ')

echo "[STATS] CPU: ${CPU}%, RSS: ${RSS_MB}MB, Status: $STAT"

# Check I/O for model activity
if [ -f "/proc/$PID/io" ]; then
    READ_BYTES=$(cat /proc/$PID/io 2>/dev/null | grep read_bytes | awk '{print $2}')
    READ_GB=$((READ_BYTES / 1024 / 1024 / 1024))
    echo "[IO] Read: ${READ_GB}GB (model loading/processing)"
fi

# Check state file staleness
STATE_FILE="/home/llm-training/training_state.json"
if [ -f "$STATE_FILE" ]; then
    STATE_MTIME=$(stat -c %Y "$STATE_FILE" 2>/dev/null)
    STATE_STEP=$(jq -r '.step' "$STATE_FILE" 2>/dev/null || echo "unknown")
    echo "[STATE] File mtime: $(date -d @$STATE_MTIME '+%Y-%m-%d %H:%M:%S'), step: $STATE_STEP (may be stale)"
fi

# Check checkpoint directory for recent activity
CHECKPOINT_DIR=$(find /home/successbrian/.hermes/profiles/altair/models/altair-brain-v1/ -maxdepth 1 -name "checkpoint-*" -type d 2>/dev/null | sort -V | tail -1)
if [ -n "$CHECKPOINT_DIR" ]; then
    CK_MTIME=$(stat -c %Y "$CHECKPOINT_DIR" 2>/dev/null)
    CK_STEP=$(basename "$CHECKPOINT_DIR" | sed 's/checkpoint-//')
    echo "[CHECKPOINT] Latest: $CK_STEP (mtime: $(date -d @$CK_MTIME '+%Y-%m-%d %H:%M:%S'))"
fi

# Verification thresholds
if [ "$RSS_MB" -gt 20000 ] && [ "$(echo "$CPU > 100" | bc -l 2>/dev/null || echo "$CPU" | grep -E '^[0-9]+$' -q && [ "$CPU" -gt 100 ] || echo "0")" -eq 1 ]; then
    echo "[VERDICT] Training IS progressing (high CPU + large memory footprint)"
    exit 0
else
    echo "[VERDICT] Training may be stalled - low activity detected"
    exit 2
fi