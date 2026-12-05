#!/bin/bash
# Training status verification script for Altair brain
# Usage: ./verify_training_checkpoint.sh [--model-dir PATH]

MODEL_DIR="${1:-$HOME/.hermes/profiles/altair/models/altair-brain-v1}"

echo "=== Altair Training Status Check ==="
echo ""

# 1. Check if process is running
echo "[1] Process Status:"
if ps aux | grep -q "[t]rain_altair_brain"; then
    ps aux | grep "[t]rain_altair_brain"
    echo "RUNNING"
else
    echo "NOT RUNNING (training process not active)"
fi
echo ""

# 2. Find latest checkpoint
echo "[2] Latest Checkpoint:"
LATEST=$(ls -td "$MODEL_DIR"/checkpoint-* 2>/dev/null | head -1)
if [ -n "$LATEST" ]; then
    echo "Path: $LATEST"
    echo "Modified: $(stat -c '%y' "$LATEST")"
    
    # Extract step info
    STEP=$(jq -r '.global_step' "$LATEST/trainer_state.json" 2>/dev/null || echo "unknown")
    MAX_STEP=$(jq -r '.max_steps' "$LATEST/trainer_state.json" 2>/dev/null || echo "unknown")
    EPOCH=$(jq -r '.epoch' "$LATEST/trainer_state.json" 2>/dev/null || echo "unknown")
    
    echo "Step: $STEP / $MAX_STEP (epoch $EPOCH)"
else
    echo "No checkpoints found"
fi
echo ""

# 3. Check trainer_state.json mtime
echo "[3] State File Timestamps:"
find "$MODEL_DIR" -name "trainer_state.json" -exec stat -c "%y %h" {} \; 2>/dev/null | sort -r
echo ""

# 4. Recent log files
echo "[4] Recent Log Activity:"
ls -lt "$MODEL_DIR"/*.log 2>/dev/null | head -5
echo ""

# 5. Quick loss trend check
echo "[5] Loss Trend (last 5 steps):"
if [ -n "$LATEST" ] && [ -f "$LATEST/trainer_state.json" ]; then
    jq -r '.log_history[-5:][] | "Step \(.step): loss=\(.loss)"' "$LATEST/trainer_state.json" 2>/dev/null
fi