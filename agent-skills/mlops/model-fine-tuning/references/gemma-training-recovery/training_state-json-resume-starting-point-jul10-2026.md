# training_state.json Shows Resume Starting Point, Not Ongoing Progress

**Date:** Jul 10, 2026
**Observation:** When using `--no_log_to_db`, `training_state.json` reflects the step at **process start**, not real-time progress.

## Key Insight

The file `/home/llm-training/training_state.json` is written by the training script **once at startup** when resuming from a checkpoint. It does NOT update during training when `--no_log_to_db` is active.

**Example from Jul 10 check:**
- `training_state.json` shows: step 599, timestamp 03:27
- Actual log shows: step 616/709, elapsed ~11 hours
- Process started at 06:05 from checkpoint-585
- Step 599 = checkpoint 585 + logging interval showing 14 steps already completed

## Why This Happens

The training script writes `training_state.json` on startup to record the resume point for potential recovery scenarios. With `--no_log_to_db`, there's no callback to update this file during training.

## Monitoring Implication

When checking progress during `--no_log_to_db` mode:
1. **Process existence** (ps/pgrep) = PRIMARY indicator
2. **Log file step counter** (grep step/N) = GROUND TRUTH for progress  
3. **training_state.json** = IGNORE if stale (hours old while process runs)
4. **Checkpoint directories** = confirms saved state exists

## Detection Pattern

```bash
# Check if state file is stale
state_step=$(jq -r '.step' /home/llm-training/training_state.json)
state_time=$(stat -c '%y' /home/llm-training/training_state.json | cut -d' ' -f2 | cut -d':' -f1)

# Compare to process elapsed time
proc_elapsed=$(ps -p $(pgrep -f train_altair_brain) -o etimes | tail -1)

# If state_time shows hours ago but process is still running
# → state file is stale, use log for progress
```

## Related

- See `dual-state-verification-pattern-jul10-2026.md` for full triangulation
- See `cron-training-check-pattern.md` for automated staleness detection