#!/bin/bash
# Training progress verification script for CPU-based Gemma training
# Run this to check if training is progressing and if checkpoints are expected

RUN_ID=${1:-latest}
if [ "$RUN_ID" = "latest" ]; then
    RUN_ID=$(psql -d llm_trainer -t -A -c "SELECT id FROM altair.training_runs ORDER BY id DESC LIMIT 1;" | cut -d'|' -f1)
fi

echo "=== Training Run #$RUN_ID Status ==="
psql -d llm_trainer -c "SELECT metrics->>'step', metrics->>'status', metrics->>'elapsed_hours' FROM altair.training_runs WHERE id = $RUN_ID;"

echo ""
echo "=== Checkpoints in Output Directory ==="
ls -la ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-* 2>/dev/null || echo "No checkpoints found"

echo ""
echo "=== Process Check ==="
ps aux | grep "[t]rain_altair_brain" | head -5

echo ""
echo "=== Expected Next Checkpoint ==="
STEP=$(psql -d llm_trainer -t -A -c "SELECT (metrics->>'step')::int FROM altair.training_runs WHERE id = $RUN_ID;" | cut -d'|' -f1)
SAVE_STEPS=15
NEXT_CKPT=$((($STEP/15 + 1) * 15))
echo "Current step: $STEP, Next checkpoint: checkpoint-$NEXT_CKPT (in $(($NEXT_CKPT - $STEP)) steps)"

echo ""
echo "=== Checkpoint State (trainer_state.json) ==="
LATEST_CKPT=$(ls -td ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/ 2>/dev/null | head -1)
if [ -n "$LATEST_CKPT" ]; then
    STATE_FILE="$LATEST_CKPT/trainer_state.json"
    step=$(python3 -c "import json; print(json.load(open('$STATE_FILE'))['global_step'])" 2>/dev/null)
    max_step=$(python3 -c "import json; print(json.load(open('$STATE_FILE'))['max_steps'])" 2>/dev/null)
    loss=$(python3 -c "import json; h=json.load(open('$STATE_FILE'))['log_history']; print(h[-1]['loss'] if h else 'N/A')" 2>/dev/null)
    echo "Latest checkpoint shows: step=$step of $max_step, loss=$loss"
else
    echo "No checkpoints found - may be pre-checkpoint interval"
fi

echo ""
echo "=== Process Health Check ==="
PID=$(pgrep -f train_altair_brain_brain)
if [ -n "$PID" ]; then
    ps -p $PID -o pid,%cpu,rss,stat,etime,cmd
    echo "Process I/O activity (run again in 60s to verify change):"
    cat /proc/$PID/io 2>/dev/null | head -2 || echo "Could not read /proc/$PID/io"
    echo ""
    echo "[NOTE] If trainer_state.json hasn't updated but I/O/rchar changes, training is progressing"
else
    echo "[STOPPED] No training process found"
fi

echo ""
echo "=== I/O Activity Check ==="
if [ -n "$PID" ]; then
    echo "Check rchar/wchar in /proc/$PID/io - values should increase if training is active"
fi