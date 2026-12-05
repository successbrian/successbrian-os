#!/bin/bash
# Verify training status across all known locations
# Usage: ./scripts/verify_training_status.sh

set -euo pipefail

echo "=== Altair Training Status Check ==="

# 1. Check running processes
echo -e "\n[1] Process Status:"
if ps aux | grep -E "train_altair_brain|resilient_train|cpu_train" | grep -v grep; then
    echo "  Status: RUNNING"
else
    echo "  Status: NOT RUNNING"
fi

# 2. Check all checkpoint locations
echo -e "\n[2] Checkpoint Locations:"
for loc in \
    "~/.hermes/profiles/altair/models/altair-brain-v1" \
    "/home/llm-training/models/altair-brain-resilient" \
    "/home/llm-training/models/altair-brain-resilient.bak"; do
    if [ -d "$loc" ]; then
        latest=$(ls -d "$loc"/checkpoint-* 2>/dev/null | sort -V | tail -1 || echo "none")
        if [ "$latest" != "none" ] && [ -f "$latest/trainer_state.json" ]; then
            step=$(cat "$latest/trainer_state.json" | sed 's/^[0-9]*|//' | jq -r '.global_step // .step // "unknown"' 2>/dev/null || echo "parse_error")
            echo "  $loc: checkpoint=$latest, step=$step"
        else
            echo "  $loc: no checkpoints"
        fi
    else
        echo "  $loc: directory not found"
    fi
done

# 3. Check training_state.json
echo -e "\n[3] State Files:"
for f in \
    "/home/llm-training/training_state.json" \
    "~/.hermes/profiles/altatair-brain-v1/training_state.json" 2>/dev/null; do
    if [ -f "$f" ]; then
        step=$(cat "$f" | sed 's/^[0-9]*|//' | jq -r '.step // "unknown"' 2>/dev/null || echo "parse_error")
        mtime=$(stat -c %y "$f" 2>/dev/null | cut -d. -f1 || echo "unknown")
        echo "  $f: step=$step, updated=$mtime"
    fi
done

# 4. Check watchdog log
echo -e "\n[4] Watchdog Log (last 3 entries):"
if [ -f "~/.hermes/profiles/altair/models/altair-brain-v1/watchdog.log" ]; then
    tail -3 ~/.hermes/profiles/altair/models/altair-brain-v1/watchdog.log 2>/dev/null || echo "  No watchdog entries"
fi

# 5. Check librarian alerts
echo -e "\n[5] Librarian Alerts (last check):"
if [ -f "~/.hermes/profiles/altair/models/altair-brain-v1/librarian_state.json" ]; then
    jq -r '.alerts_sent[-1].alerts[] // "none"' ~/.hermes/profiles/altair/models/altair-brain-v1/librarian_state.json 2>/dev/null | head -5 || echo "  No librarian alerts"
fi

echo -e "\n=== Summary ==="
echo "If process is NOT RUNNING and checkpoints exist at step < 709:"
echo "  Training was interrupted - resume from latest checkpoint dir"