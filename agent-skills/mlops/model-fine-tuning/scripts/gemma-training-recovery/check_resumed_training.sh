#!/bin/bash
# check_resumed_training.sh - Find and verify resumed training logs

set -e

MODEL_DIR="${1:-/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1}"
SCRIPT_PATH="${2:-/home/successbrian/.hermes/profiles/altair/scripts/train_altair_brain.py}"

echo "=== Resumed Training Log Check ==="
echo "Model dir: $MODEL_DIR"
echo ""

# Find timestamp log
TIMESTAMP_LOG=$(ls -t "${MODEL_DIR}"/train-resume-*.log 2>/dev/null | head -1)
if [ -z "$TIMESTAMP_LOG" ]; then
    echo "No resumed training logs found in $MODEL_DIR"
    echo "Checking for standard training logs in /home/llm-training/logs/..."
    ls -lt /home/llm-training/logs/cpu_train*.log 2>/dev/null | head -3
    exit 0
fi

echo "Latest resumed log: $TIMESTAMP_LOG"
LOG_MTIME=$(stat -c %Y "$TIMESTAMP_LOG")
LOG_AGE=$(( ($(date +%s) - LOG_MTIME) / 60 ))
echo "Log age: ${LOG_AGE} minutes"
echo ""

# Find running training process
TRAIN_PID=$(pgrep -f "train_altair_brain.py" 2>/dev/null | head -1)
if [ -z "$TRAIN_PID" ]; then
    echo "No training process found running"
    exit 0
fi

echo "Training PID: $TRAIN_PID"
echo "Process elapsed: $(ps -p $TRAIN_PID -o etime --no-headers 2>/dev/null || echo 'N/A')"
echo "CPU%: $(ps -p $TRAIN_PID -o %cpu --no-headers 2>/dev/null || echo 'N/A')"
echo ""

# Check if log is from this process
PROC_MTIME=$(stat -c %Y /proc/$TRAIN_PID 2>/dev/null | head -1 || echo "N/A")
echo "Process started (proc mtime): $PROC_MTIME"
echo "Log mtime: $(date -d "@$LOG_MTIME" 2>/dev/null || echo $LOG_MTIME)"
echo ""

# Check last lines of log
echo "=== Last 15 lines of log ==="
tail -15 "$TIMESTAMP_LOG" 2>/dev/null | grep -E "(step|loss|STARTING|%)" | tail -10 || echo "(no step/loss info)"

# Check for stealth period
if grep -q "STARTING TRAINING" "$TIMESTAMP_LOG" 2>/dev/null; then
    if ! grep -q "'loss':" "$TIMESTAMP_LOG" 2>/dev/null; then
        echo ""
        echo "[ALERT] Training in stealth period - no loss metrics yet. Wait for logging_steps interval."
    fi
fi

# Show checkpoints
echo ""
echo "=== Checkpoints ==="
ls -td "${MODEL_DIR}"/checkpoint-*/ 2>/dev/null | head -5 || echo "No checkpoints found"