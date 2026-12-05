#!/bin/bash
# Enhanced training verification script with automatic cross-check hierarchy
# Detects and explains discrepancies between state files, logs, and process status
# Usage: ./verify_training_crosscheck.sh [profile]

PROFILE="${1:-altair}"
MODEL_DIR="/home/successbrian/.hermes/profiles/${PROFILE}/models/altair-brain-v1"
STATE_FILE="/home/llm-training/training_state.json"
MAX_STEPS=709

echo "=== Training Cross-Check Verification ($(date)) ==="
echo ""

# Check if training process is running
PID=$(pgrep -f train_altair_brain | head -1)
if [ -z "$PID" ]; then
    echo "[FAIL] No training process found"
    echo ""
    echo "State file (if exists): $(test -f $STATE_FILE && cat $STATE_FILE | head -5)"
    echo "Latest checkpoint: $(ls -td ${MODEL_DIR}/checkpoint-* 2>/dev/null | head -1 || echo 'none')"
    exit 1
fi

echo "[OK] Training process: PID $PID"
PROCESS_START_SEC=$(stat -c %Y /proc/$PID/stat 2>/dev/null || echo 0)
echo "     Started: $(date -d @$PROCESS_START_SEC 2>/dev/null || echo 'unknown')"

# Check process resources
echo ""
echo "Process Status:"
ps -p $PID -o pid,etime,%cpu,rss,stat | head -2

# Check state file staleness
echo ""
if [ -f "$STATE_FILE" ]; then
    STATE_MTIME=$(stat -c %Y "$STATE_FILE" 2>/dev/null || echo 0)
    if [ "$STATE_MTIME" -lt "$PROCESS_START_SEC" ] && [ "$STATE_MTIME" -gt 0 ]; then
        echo "[STALE] $STATE_FILE predates current process (outdated)"
    else
        echo "[FRESH] $STATE_FILE current with process"
    fi
    STATE_STEP=$(cat "$STATE_FILE" 2>/dev/null | grep -oP '"step":\s*\K[0-9]+' || echo "unknown")
    echo "         Step from state: $STATE_STEP"
else
    echo "[MISSING] $STATE_FILE does not exist"
fi

# Find active log
echo ""
LOG_FILE=$(ls -t ${MODEL_DIR}/train-resume-*.log 2>/dev/null | head -1)
if [ -n "$LOG_FILE" ]; then
    LOG_MTIME=$(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0)
    LOG_STEP=$(grep -oE "[0-9]+/${MAX_STEPS}" "$LOG_FILE" 2>/dev/null | tail -1 | grep -oE "^[0-9]+" || echo "unknown")
    echo "[OK] Active log: $(basename $LOG_FILE)"
    echo "     Latest step in log: $LOG_STEP"
    echo "     Log mtime: $(date -d @$LOG_MTIME 2>/dev/null || echo 'unknown')"
else
    echo "[MISSING] No training log found in $MODEL_DIR"
fi

# Check checkpoints
echo ""
LATEST_CP=$(ls -td ${MODEL_DIR}/checkpoint-* 2>/dev/null | head -1)
if [ -n "$LATEST_CP" ]; then
    echo "[OK] Latest checkpoint: $(basename $LATEST_CP)"
    if [ -f "${LATEST_CP}/trainer_state.json" ]; then
        CP_STEP=$(grep -oP '"global_step":\s*\K[0-9]+' "${LATEST_CP}/trainer_state.json" 2>/dev/null || echo "unknown")
        CP_MTIME=$(stat -c %Y "${LATEST_CP}/trainer_state.json" 2>/dev/null || echo 0)
        echo "     Checkpoint step: $CP_STEP"
        echo "     trainer_state.json mtime: $(date -d @$CP_MTIME 2>/dev/null || echo 'unknown')"
    fi
else
    echo "[MISSING] No checkpoints found"
fi

# Cross-check summary
echo ""
echo "=== Cross-Check Summary ==="
if [ -n "$LOG_STEP" ] && [ -n "$CP_STEP" ]; then
    if [ "$LOG_STEP" -gt "$CP_STEP" ]; then
        echo "[PROGRESSING] Log ($LOG_STEP) > Checkpoint ($CP_STEP) - training ahead of saves (normal for --no_log_to_db)"
    elif [ "$LOG_STEP" -eq "$CP_STEP" ]; then
        echo "[CONSISTENT] Log and checkpoint steps match - latest progress saved"
    else
        echo "[LAGGING] Log ($LOG_STEP) < Checkpoint ($CP_STEP) - check for stalled training"
    fi
fi

echo ""
echo "Sources of truth (priority):"
echo "1. Process CPU time + RSS (if > 100%, training active)"
echo "2. Log file step progress (most current)"
echo "3. Checkpoint trainer_state.json step (last saved)"
echo "4. State file ($STATE_FILE) - may be stale or from different script"