#!/bin/bash
# Exponential step slowdown detection for CPU training
# Detects when training steps are taking progressively longer, predicting imminent crash
# Based on Jul 10, 2026 pattern: steps 587-600 took 2.9s → 267s → 499s per step

LOG_DIR=${1:-"~/.hermes/profiles/altair/models/altair-brain-v1"}
LOG_FILE=$(ls -t $LOG_DIR/train-resume-*.log 2>/dev/null | head -1)

if [ -z "$LOG_FILE" ]; then
    echo "[ERROR] No train-resume log found in $LOG_DIR"
    exit 1
fi

echo "=== Exponential Slowdown Detection ==="
echo "Log file: $LOG_FILE"
echo ""

# Extract last 10 step times (steps/it format)
STEP_TIMES=$(grep -oE "([0-9]+/[0-9]+ \[[\d:]+<[\d:]+, ([\d.]+)s/it\]" "$LOG_FILE" | tail -10)

if [ -z "$STEP_TIMES" ]; then
    echo "No step times found - training may be in early phase or not progressing"
    echo "Checking for any step progress..."
    grep -oE "'[0-9]+/[0-9]+ steps? done" "$LOG_FILE" | tail -5
    exit 0
fi

echo "Last 10 step times:"
echo "$STEP_TIMES"
echo ""

# Check if step times are growing exponentially (>2x growth indicates risk)
LAST_TIME=$(echo "$STEP_TIMES" | tail -1 | grep -oE "[\d.]+s/it" | sed 's/s\/it//')
FIRST_TIME=$(echo "$STEP_TIMES" | head -1 | grep -oE "[\d.]+s/it" | sed 's/s\/it//')

if [ -n "$LAST_TIME" ] && [ -n "$FIRST_TIME" ]; then
    RATIO=$(echo "scale=2; $LAST_TIME / $FIRST_TIME" | bc)
    
    if (( $(echo "$RATIO > 10" | bc -l) )); then
        echo "[CRITICAL] Step time grew ${RATIO}x - crash imminent"
        echo "Current step time: ${LAST_TIME}s, Initial: ${FIRST_TIME}s"
        echo "Consider intervention before next steps take 10+ minutes each"
    elif (( $(echo "$RATIO > 3" | bc -l) )); then
        echo "[WARNING] Step time growing (${RATIO}x increase) - monitor closely"
        echo "Current step time: ${LAST_TIME}s, Initial: ${FIRST_TIME}s"
    else
        echo "[OK] Step times stable (${RATIO}x ratio)"
    fi
fi

echo ""
echo "=== Process Health Check ==="
PID=$(pgrep -f train_altair_brain)
if [ -n "$PID" ]; then
    ps -p $PID -o pid,%cpu,rss,stat,etime
    if (( $(echo "$LAST_TIME > 60" | bc -l) )); then
        echo "[ALERT] Step time > 60s (${LAST_TIME}s) - approaching crash boundary"
        echo "Historical crash point: step 598, step time ~321s"
        echo "Risk level: HIGH if steps 598-601 are reached"
    fi
else
    echo "[STOPPED] No training process found"
    echo "Check trainer_state.json in latest checkpoint for recovery point"
fi

echo ""
echo "=== I/O Activity Check ==="
if [ -n "$PID" ]; then
    IOSTAT=$(cat /proc/$PID/io 2>/dev/null | head -2)
    echo "rchar/wchar (bytes read/written):"
    echo "$IOSTAT"
    echo ""
    echo "[NOTE] Run again in 60s - I/O should change if training is active"
fi

echo ""
echo "=== Recommended Action ==="
if (( $(echo "$LAST_TIME > 600" | bc -l) )); then
    echo "CRITICAL: >10 min/step - Training likely crashed or about to. Check process."
elif (( $(echo "$LAST_TIME > 300" | bc -l) )); then
    echo "WARNING: >5 min/step - Risk of crash. Prepare to resume from checkpoint if needed."
else
    echo "MONITOR: Step times acceptable. Continue training."
fi