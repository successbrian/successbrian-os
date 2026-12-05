# Training Progress Verification Pattern (Jul 10, 2026)

When verifying training progress, especially after interruptions, compare multiple signals to get accurate state.

## Signal Priority Order

1. **Process status** - Most reliable. Running process with CPU > 200% and RSS > 20GB = actively training
2. **Log file** - Shows real-time progress. Use timestamp-named logs from resumed sessions
3. **trainer_state.json in checkpoint** - Shows saved state (may be behind live progress)
4. **training_state.json at /home/llm-training/** - May be stale from previous runs

## Staleness Detection Pattern

If `training_state.json` timestamp predates the current process start time, the file is stale:

```bash
# Get process start time
proc_start=$(stat -c %Y /proc/$(pgrep -f train_altair_brain)/stat 2>/dev/null)

# Get state file mtime
state_mtime=$(stat -c %Y /home/llm-training/training_state.json 2>/dev/null)

# Compare
if [ "$state_mtime" -lt "$proc_start" ]; then
    echo "[WARN] State file is stale - process started after file was written"
    echo "Trust log file and process resources instead"
fi
```

## Key Insight (Jul 10, 2026)

The `/home/llm-training/training_state.json` shows step 599 with timestamp 2026-07-10T03:27:22, but the current training process started at 06:05:00. This state file is **stale** - it was written by `resilient_train_4bit.py` (GPU training) in a previous session that was interrupted.

The actual training (`train_altair_brain.py --cpu --resume_from checkpoint-585`) resumed from checkpoint-585 (step 586) and has progressed to step 599 as shown in the log file, with no new checkpoints created yet (next at step 600).

## Verification Checklist

| Signal | Value | Interpretation |
|--------|-------|----------------|
| Process PID 9007 | Running | Training active |
| CPU usage | 425% (4 cores) | Computing actively |
| RSS memory | 28GB | Model loaded, training |
| Log progress | Step 599/709 | ~84.5% complete |
| training_state.json | Step 599, mtime 03:27 | Stale (predates process) |
| trainer_state.json (checkpoint-585) | Step 586 | Resume point, correct |
| Checkpoint-600 | Not created | Next save target (~1 step remaining) |

## Command for Live Progress

```bash
# Check if process is newer than state file
PID=$(pgrep -f train_altair_brain)
proc_mtime=$(stat -c %Y /proc/$PID)
state_mtime=$(stat -c %Y /home/llm-training/training_state.json)

if [ $state_mtime -lt $proc_mtime ]; then
    echo "State file stale - checking log for real progress"
    tail -5 ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-20260710-060501.log | grep -oE "[0-9]+/709"
fi
```