#!/bin/bash
# Dual-State Training Progress Verification Script
# Usage: ./verify_training_progress.sh [profile]
# Updated Jul 10, 2026: Added dual-state verification (training_state.json vs trainer_state.json)

PROFILE="${1:-altair}"
MODEL_DIR="/home/successbrian/.hermes/profiles/${PROFILE}/models/altair-brain-v1"
SCRIPT_DIR="/home/successbrian/.hermes/profiles/${PROFILE}/scripts"

echo "=== Dual-State Training Progress Verification ($(date)) ==="

# Check BOTH state sources (Jul 10, 2026 pattern)
SCRIPT_STATE=$(cat /home/llm-training/training_state.json 2>/dev/null | grep -o '"step": [0-9]*' | head -1 || echo "N/A")
TRAINER_STATE=$(grep -oE 'global_step": [0-9]+' ${MODEL_DIR}/checkpoint-*/trainer_state.json 2>/dev/null | tail -1 || echo "N/A")
echo "[SCRIPT-STATE] $SCRIPT_STATE"
echo "[TRAINER-STATE] $TRAINER_STATE"

echo "=== Process & Log Verification ($(date)) ==="

# Check if training process is running
PID=$(pgrep -f train_altair_brain | head -1)
if [ -z "$PID" ]]; then
    echo "[FAIL] No training process found"
    exit 1
fi

echo "[OK] Training process running: PID $PID"

# Check process resources
ps -p $PID -o pid,%cpu,rss,stat,etime | head -2

# Get latest log file
LOG_FILE=$(ls -t ${MODEL_DIR}/train-resume-*.log 2>/dev/null | head -1)
if [ -z "$LOG_FILE" ]; then
    echo "[FAIL] No training log found"
    exit 1
fi

echo "[OK] Active log: $(basename $LOG_FILE)"

# Get latest step from log
LATEST_STEP=$(grep -oE "[0-9]+/709" "$LOG_FILE" | tail -1 | grep -oE "^[0-9]+")
echo "[PROGRESS] Step $LATEST_STEP/709"

# Check trainer_state.json mtime
STATE_MTIME=$(stat -c "%y" ${MODEL_DIR}/checkpoint-*/trainer_state.json 2>/dev/null | sort | tail -1)
echo "[INFO] trainer_state.json last updated: $STATE_MTIME"

# Check for new checkpoints
CHECKPOINTS=$(ls -d ${MODEL_DIR}/checkpoint-* 2>/dev/null | wc -l)
echo "[INFO] Checkpoints present: $CHECKPOINTS"

# Determine if training is progressing
LOG_MTIME=$(stat -c %Y "$LOG_FILE")
STATE_SEC=$(stat -c %Y ${MODEL_DIR}/checkpoint-*/trainer_state.json 2>/dev/null | sort -n | tail -1)

if [ "$LOG_MTIME" -gt "$STATE_SEC" ]; then
    echo "[ACTIVE] Training progressing despite stale trainer_state.json (normal for --no_log_to_db)"
elif [ "$LOG_MTIME" -eq "$STATE_SEC" ]; then
    echo "[CHECK] Log and state file have same mtime - training may be paused or checkpoint just saved"
fi

echo "========================================"

# Dual-state guidance
echo ""
echo "=== Resolving Discrepancies ==="
echo "If SCRIPT-STATE < TRAINER-STATE: trainer saved checkpoint, script state stale"
echo "If SCRIPT-STATE > TRAINER-STATE: training progressed since last checkpoint save (expected)"
echo "If both differ by >15: check logs for actual step and process health"