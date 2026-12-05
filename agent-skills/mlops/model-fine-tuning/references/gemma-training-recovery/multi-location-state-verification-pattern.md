# Multi-Location State Verification Pattern (Jul 10, 2026)

When `--no_log_to_db` is set, multiple state files exist across different locations with different update semantics. This pattern resolves apparent contradictions.

## State File Locations and Update Behavior

| Location | File | Updated By | Update Trigger |
|----------|------|------------|----------------|
| `/home/llm-training/training_state.json` | OnTrainEnd callback | Every 10 steps (logging_steps interval) |
| `checkpoint-*/trainer_state.json` | Trainer internals | On checkpoint save (save_steps=15) |
| Log file (timestamp-named) | stdout redirect | Real-time, progress bar updates |

## Observed Signal Pattern (Jul 10, 2026)

```
/home/llm-training/training_state.json:
  step: 599
  timestamp: 2026-07-10T03:27:22

checkpoint-585/trainer_state.json:
  global_step: 586
  mtime: Jul 9 21:29

Log train-resume-20260710-060501.log:
  Latest step shown: 596/709
  mtime: Jul 10 10:02

Process (PID 9007):
  Running: YES (425% CPU, 28GB RSS)
  Runtime: 4h 22m (started 06:05)
```

## Resolution Logic

1. **Use training_state.json as primary signal** when it exists - it's updated by OnTrainEnd callback regardless of `--no_log_to_db`
2. **Cross-check with log file** - timestamp-named logs show real progress from last training run
3. **Verify process resources** - if process shows 300%+ CPU and 25GB+ RSS, training is active
4. **librarian_alert.txt is stale** - check before trusting; false positives common when `--no_log_to_db` set

## Command Sequence for Verification

```bash
# 1. Check training_state.json (most reliable for --no_log_to_db)
cat /home/llm-training/training_state.json

# 2. Check process health
PID=$(pgrep -f train_altair_brain | head -1)
ps -p $PID -o pid,%cpu,rss,stat,etime

# 3. Check log for step progress
ls -t ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log | head -1 | xargs grep -oE "[0-9]+/709" | tail -1

# 4. If process alive, CPU > 20%, and log shows step > checkpoint step:
#    TRAINING IS ACTIVE - ignore stale librarian alerts
```

## Key Insight

The `/home/llm-training/training_state.json` file is written by `OnTrainEnd` callback in the training script, which fires every `logging_steps` (10 steps). This happens **regardless of `--no_log_to_db`** since it's file-based, not DB-based. The trainer_state.json in checkpoint directories is stale because checkpoints weren't saved yet (save_steps=15).

When training_state.json step (599) > resumed checkpoint step (586), training has progressed beyond the saved checkpoint.