#!/bin/bash
# Detect exponential step slowdown during CPU training
# Checks if step times are accelerating dangerously (approaching crash boundary)

CKPT_DIR="${1:-$HOME/.hermes/profiles/altair/models/altair-brain-v1}"
LOG=$(ls -t "$CKPT_DIR/train-resume-*.log" 2>/dev/null | head -1)

if [ -z "$LOG" ]; then
    echo "No training log found"
    exit 1
fi

echo "=== Exponential Slowdown Detection ==="
echo "Log: $LOG"
echo ""

# Extract step times from log (look for time estimates)
echo "Recent step times (scanning log):"
grep -oE "([0-9]+/[0-9]+ \[[0-9]+:[0-9]+:[0-9]+<[0-9]+:[0-9]+:[0-9]+\,[ ]*[0-9.]+s/it\)" "$LOG" 2>/dev/null | tail -10

# Check if times are accelerating
echo ""
echo "Checking for acceleration pattern..."
grep -oE "[0-9.]+s/it" "$LOG" 2>/dev/null | tail -10 | while read t; do
    s="${t%s}"
    if [ "$(echo "$s > 1000" | bc -l 2>/dev/null || echo 0)" = "1" ]; then
        echo "WARNING: Step time $t detected - may be approaching crash boundary"
    fi
done

# Check process state
PID=$(pgrep -f "train_altair_brain" || true)
if [ -n "$PID" ]; then
    echo ""
    echo "Process state:"
    ps -p $PID -o stat,%cpu,rss,etime --no-headers
    if [ "$(cat /proc/$PID/stat 2>/dev/null | awk '{print $3}')" = "R" ]; then
        echo "Process is actively RUNNING (R state)"
    fi
fi