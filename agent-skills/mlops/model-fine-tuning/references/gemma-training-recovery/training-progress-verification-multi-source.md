# Multi-Source Training Verification Pattern (Jul 10, 2026)

When the training process is actively running, **state information is distributed across multiple locations with different update frequencies**:

## State Locations & Update Patterns

| Location | Update Frequency | What It Shows |
|----------|-----------------|---------------|
| `trainer_state.json` (in checkpoint-N/) | Every `save_steps` (15 steps) | Last saved global_step |
| Log file (stdout/stderr) | Every `logging_steps` (10 steps) | Most recent step with progress |
| Process ETA/stats | Real-time | Current computation rate |
| Checkpoint directories | At save points | Saved model state |

## Verification Commands

```bash
# 1. Check process is running and alive
ps aux | grep train_altair_brain | grep -v grep

# 2. Get elapsed time to cross with progress
ps -p PID -o etime,cmd

# 3. Check last saved checkpoint state
python3 -c "import json; s=json.load(open('checkpoint-latest/trainer_state.json')); print(f'step={s[\"global_step\"]}, epoch={s[\"epoch\"]:.4f}')"

# 4. Check log for progress ahead of checkpoint
# Log shows step N but checkpoint-N may not exist yet
grep -oP "step \d+" latest_train.log | tail -5

# 5. Cross-reference all timestamps
stat trainer_state.json checkpoint-N/ latest_train.log
```

## Common Observation

- **Process at step 613** (from log file stdout)
- **Checkpoint-600 created at 11:34** (last save point)
- **No checkpoint-615 yet** (next save point - not reached)

This is **normal behavior** - the trainer saves checkpoints every `save_steps` steps. Between saves, logs show current progress but trainer_state.json remains at last checkpoint.

## Key Insight

The `trainer_state.json` in a checkpoint directory **represents the state at the moment that checkpoint was saved**, not the current training state. For real-time progress, check the log file or use a callback that writes to a separate state file.

## Example Output Interpretation

```
Process elapsed: 10:35:12 (running since 06:05)
Log mtime: 16:24 (last step 613 logged)
Checkpoint-600 mtime: 11:34 (step 600 saved)
No newer checkpoints
```

**Conclusion:** Training is active and progressing. Steps 601-613 happened since checkpoint-600 was saved. Checkpoint-615 will be created when step 615 is reached.

## Risk Detection

If ALL sources are stale (log mtime hours old, no newer checkpoints, process still running), check for:
- Exponential step slowdown (steps taking 2x+ longer each time)
- Memory exhaustion (RSS growing without bounds)
- I/O wait (process state 'D' for uninterruptible sleep)