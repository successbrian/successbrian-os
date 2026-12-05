#!/bin/bash
# check_training_progress.sh — Monitor Altair training progress for cron checks
# Usage: ./check_training_progress.sh [model_dir]
# Exit codes: 0=running normally, 1=not running, 2=stale state file detected

set -euo pipefail

MODEL_DIR="${1:-$HOME/.hermes/profiles/altair/models/altair-brain-v1}"
ALERT_ONLY="${ALERT_ONLY:-false}"

# Check if training process is running
PROCESS_INFO=$(pgrep -f "train_altair_brain" | head -1 || true)
if [[ -z "$PROCESS_INFO" ]]; then
    echo "❌ TRAINING NOT RUNNING"
    echo "Check for errors in $MODEL_DIR/train-*.log"
    exit 1
fi

echo "✅ Training process running (PID: $PROCESS_INFO)"

# Get process command line to identify script type
CMD=$(ps -p "$PROCESS_INFO" -o cmd= 2>/dev/null || echo "")
if [[ "$CMD" == *"--no_log_to_db"* ]]; then
    echo "📝 Script type: --no_log_to_db (training_state.json will be stale)"
    STATE_FILE_STALE=true
else
    STATE_FILE_STALE=false
fi

# Check for stale training_state.json
if [[ -f "/home/llm-training/training_state.json" ]]; then
    STATE_TS=$(stat -c %Y /home/llm-training/training_state.json 2>/dev/null || echo "0")
    NOW=$(date +%s)
    STATE_AGE=$((NOW - STATE_TS))
    LOG_FILE=$(ls -t "$MODEL_DIR"/train-resume-*.log 2>/dev/null | head -1 || true)
    
    if [[ -n "$LOG_FILE" && "$STATE_FILE_STALE" == "true" ]]; then
        LOG_TS=$(stat -c %Y "$LOG_FILE" 2>/dev/null || echo "0")
        AGE_GAP=$((LOG_TS - STATE_TS))
        if [[ $AGE_GAP -gt 3600 ]]; then
            echo "⚠️  training_state.json is stale (${STATE_AGE}s old), ${AGE_GAP}s behind log - IGNORE this file"
        fi
    fi
fi

# Find latest checkpoint
LATEST_CP=$(ls -td "$MODEL_DIR"/checkpoint-* 2>/dev/null | head -1 || true)
if [[ -z "$LATEST_CP" ]]; then
    echo "❌ No checkpoints found"
    exit 1
fi

# Extract step from trainer_state.json
if [[ -f "$LATEST_CP/trainer_state.json" ]]; then
    STEP=$(python3 -c "import json; print(json.load(open('$LATEST_CP/trainer_state.json'))['global_step'])" 2>/dev/null || echo "unknown")
    MAX=$(python3 -c "import json; print(json.load(open('$LATEST_CP/trainer_state.json'))['max_steps'])" 2>/dev/null || echo "unknown")
    EPOCH=$(python3 -c "import json; print(json.load(open('$LATEST_CP/trainer_state.json'))['epoch'])" 2>/dev/null || echo "unknown")
    echo "📊 Checkpoint progress: step $STEP / $MAX (epoch $EPOCH)"
else
    echo "⚠️ trainer_state.json missing in checkpoint"
    STEP="unknown"
fi

# Extract step from log (may be ahead)
LOG_STEP=$(grep -oE "[0-9]+/709" "$MODEL_DIR"/train-resume-*.log 2>/dev/null | tail -1 | cut -d/ -f1 || echo "0")
if [[ "$LOG_STEP" != "0" ]]; then
    echo "📋 Log progress: step $LOG_STEP / 709"
fi

# Check if log is recent (should update during active training)
LOG_FILE=$(ls -t "$MODEL_DIR"/train-resume-*.log 2>/dev/null | head -1 || true)
if [[ -n "$LOG_FILE" ]]; then
    LOG_MTIME=$(stat -c %Y "$LOG_FILE" 2>/dev/null || echo "0")
    NOW=$(date +%s)
    AGE=$((NOW - LOG_MTIME))
    if [[ $AGE -gt 3600 ]]; then
        echo "⚠️ Log file stale (${AGE}s old) - training may be hung"
    else
        echo "✅ Log file recent (${AGE}s ago)"
    fi
fi

# Cross-check librarian alert timestamps vs process start (false negative detection)
LIBRARIAN_ALERT="$MODEL_DIR/librarian_alert.txt"
if [[ -f "$LIBRARIAN_ALERT" ]]; then
    ALERT_TS=$(stat -c %Y "$LIBRARIAN_ALERT" 2>/dev/null || echo "0")
    if [[ -n "$LOG_FILE" ]]; then
        LOG_TS=$(stat -c %Y "$LOG_FILE" 2>/dev/null || echo "0")
        if [[ $LOG_TS -gt $ALERT_TS && $AGE -lt 1800 ]]; then
            echo "ℹ️ Info: Log mtime ($LOG_TS) > alert mtime ($ALERT_TS) - false negative detected, training healthy"
        fi
    fi
fi

# Alert if significantly behind
if [[ "$STEP" != "unknown" && "$LOG_STEP" != "0" && "$LOG_STEP" != "$STEP" ]]; then
    DIFF=$((LOG_STEP - STEP))
    echo "ℹ️ Note: Log ($LOG_STEP) ahead of checkpoint ($STEP) by $DIFF steps - normal during active training"
fi