#!/bin/bash
# Quick training progress check - for cron or manual use
# Uses multiple signals to verify training is progressing even if files appear stale

set -e

echo "=== Altair Training Progress Check ==="
echo "Time: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# Check process
PID=$(pgrep -f "train_altair_brain" || true)
if [ -z "$PID" ]; then
    echo "[STOPPED] No training process found"
    # Check if completed
    LATEST_CKPT=$(ls -td ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/ 2>/dev/null | head -1 || true)
    if [ -n "$LATEST_CKPT" ]; then
        STEP=$(python3 -c "import json; print(json.load(open('$LATEST_CKPT/trainer_state.json'))['global_step'])" 2>/dev/null || echo "?")
        MAX=$(python3 -c "import json; print(json.load(open('$LATEST_CKPT/trainer_state.json'))['max_steps'])" 2>/dev/null || echo "709")
        echo "Final checkpoint: step $STEP of $MAX"
    fi
    exit 0
fi

# Check process STATE - key addition for STOPPED detection
PROC_STATE=$(cat /proc/$PID/status 2>/dev/null | grep "^State:" | awk '{print $2}' || echo "?")
if [ "$PROC_STATE" = "T" ] || echo "$PROC_STATE" | grep -q "T"; then
    echo "[STOPPED] Process is suspended (state: $PROC_STATE)"
    echo "  Remediation: kill -CONT $PID to resume"
    echo ""
    ps -p $PID -o pid,%cpu,rss,stat,etime,cmd --no-headers
    exit 0
fi

echo "[RUNNING] PID: $PID (state: $PROC_STATE)"
ps -p $PID -o pid,%cpu,rss,stat,etime,cmd --no-headers

echo ""
echo "=== Progress Signals ==="

# Signal 1: Log file last step (handles carriage returns)
LOG=$(ls -t ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log 2>/dev/null | head -1 || true)
if [ -n "$LOG" ]; then
    LAST_STEP=$(grep -oE "[0-9]+/[0-9]+.*steps?" "$LOG" 2>/dev/null | tail -1 || echo "unknown")
    echo "Log file step: $LAST_STEP"
    LAST_LOSS=$(grep -oE "'loss': '[0-9.]+'" "$LOG" 2>/dev/null | tail -1 || echo "unknown")
    echo "Last log entry: $LAST_LOSS"
fi

# Signal 2: Checkpoint trainer_state.json
LATEST_CKPT=$(ls -td ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/ 2>/dev/null | head -1 || true)
if [ -n "$LATEST_CKPT" ]; then
    STEP=$(python3 -c "import json; print(json.load(open('$LATEST_CKPT/trainer_state.json'))['global_step'])" 2>/dev/null || echo "?")
    echo "Checkpoint step: $STEP (in $(basename $LATEST_CKPT | sed 's/checkpoint-//'))"
fi

# Signal 3: I/O activity
if [ -n "$PID" ]; then
    echo ""
    echo "I/O activity (run again in 60s to verify change):"
    cat /proc/$PID/io 2>/dev/null | head -2 || echo "Cannot read /proc/$PID/io"
fi

echo ""
echo "=== Interpretation ==="
# If process running and I/O active, training progressing
if [ -n "$PID" ]; then
    echo "Process is active. Check I/O values above - they should increase over next minute."
fi