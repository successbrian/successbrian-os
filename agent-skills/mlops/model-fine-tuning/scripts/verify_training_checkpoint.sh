#!/bin/bash
# verify_training_checkpoint.sh — Check training checkpoint paths before restart

set -euo pipefail

OUTPUT_DIR="${1:-$HOME/.hermes/profiles/altair/models/altair-brain-v1}"

echo "=== Training Checkpoint Verification ==="
echo ""

# 1. Check if training is currently running
if pgrep -f "train_altair_brain" > /dev/null; then
    echo "✗ Training process is already running"
    ps aux | grep train_altair_brain | grep -v grep
    exit 1
else
    echo "✓ No training process currently running"
fi

# 2. List available checkpoints
echo ""
echo "Available checkpoints:"
if ls -d "$OUTPUT_DIR"/checkpoint-* 2>/dev/null | head -5; then
    LATEST=$(ls -td "$OUTPUT_DIR"/checkpoint-* 2>/dev/null | head -1)
    echo ""
    echo "Latest checkpoint: $LATEST"
else
    echo "No checkpoints found"
    exit 0
fi

# 3. Verify trainer_state.json exists in latest checkpoint
if [[ -f "$LATEST/trainer_state.json" ]]; then
    echo "✓ trainer_state.json exists"
    STEP=$(python3 -c "import json; print(json.load(open('$LATEST/trainer_state.json'))['global_step'])" 2>/dev/null || echo "unknown")
    echo "  Step: $STEP"
else
    echo "✗ trainer_state.json missing"
fi

# 4. Check for path typos in training script
SCRIPT="$HOME/.hermes/profiles/altair/scripts/train_altair_brain.py"
if [[ -f "$SCRIPT" ]]; then
    echo ""
    echo "Checking for path typos in $SCRIPT:"
    if grep -n "altatair" "$SCRIPT" 2>/dev/null; then
        echo "✗ TYPO DETECTED: 'altatair' found in script (should be 'altair')"
        grep -n "altatair" "$SCRIPT"
    else
        echo "✓ No 'altatair' typo found"
    fi
fi

echo ""
echo "=== Verification Complete ==="