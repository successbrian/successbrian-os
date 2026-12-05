#!/bin/bash
# Training progress check for cron jobs - when --no_log_to_db is set
# Checks process, log progress, and checkpoint state to determine true training status

set -euo pipefail

MODEL_DIR="${1:-/home/successbrian/.hermes/profiles/altair/models/altair-brain-v1}"
MAX_STEPS=709

check_training() {
    local status="UNKNOWN"
    local current_step=0
    local checkpoint_step=0
    local checkpoint_mtime=""
    
    # Check if process is running
    if pgrep -f 'train_altair_brain' > /dev/null 2>&1; then
        status="RUNNING"
        
        # Get current step from log (most recent progress)
        local log_step
        log_step=$(grep -oE '[0-9]+/[0-9]+' "$MODEL_DIR"/train-resume-*.log 2>/dev/null | tail -1 | cut -d'/' -f1 || echo "0")
        current_step="${log_step:-0}"
        
        # Get latest checkpoint step
        local latest_checkpoint
        latest_checkpoint=$(ls -td "$MODEL_DIR"/checkpoint-*/ 2>/dev/null | head -1 || echo "")
        if [ -n "$latest_checkpoint" ]; then
            checkpoint_step=$(basename "$latest_checkpoint" | sed 's/checkpoint-//')
            checkpoint_mtime=$(stat -c '%y' "$latest_checkpoint"trainer_state.json 2>/dev/null | cut -d'.' -f1 || echo "unknown")
        fi
    else
        status="STOPPED"
        
        # Get last completed step from trainer_state.json
        local latest_checkpoint
        latest_checkpoint=$(ls -td "$MODEL_DIR"/checkpoint-*/ 2>/dev/null | head -1 || echo "")
        if [ -n "$latest_checkpoint" ]; then
            checkpoint_step=$(basename "$latest_checkpoint" | sed 's/checkpoint-//')
            checkpoint_mtime=$(stat -c '%y' "$latest_checkpoint"trainer_state.json 2>/dev/null | cut -d'.' -f1 || echo "unknown")
        fi
    fi
    
    # Check training_state.json (may be stale when --no_log_to_db used)
    local state_step=0
    local state_mtime=""
    if [ -f "/home/llm-training/training_state.json" ]; then
        state_step=$(jq -r '.step // 0' /home/llm-training/training_state.json 2>/dev/null || echo "0")
        state_mtime=$(stat -c '%y' /home/llm-training/training_state.json 2>/dev/null | cut -d'.' -f1 || echo "unknown")
    fi
    
    echo "STATUS: $status"
    echo "CURRENT_STEP: $current_step"
    echo "STATE_FILE_STEP: $state_step"
    echo "LAST_CHECKPOINT: $checkpoint_step"
    echo "CHECKPOINT_MTIME: $checkpoint_mtime"
    echo "STATE_MTIME: $state_mtime"
    echo "PROGRESS_PCT: $((current_step * 100 / MAX_STEPS))%"
}

# Output in format suitable for parsing
check_training