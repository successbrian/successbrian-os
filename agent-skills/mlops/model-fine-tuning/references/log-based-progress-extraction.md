## Log-Based Progress Verification Pattern (Jul 10, 2026)

When **both** state files are stale (predating current session), extract actual progress from the active log file.

### Scenario Observed (Jul 10, 2026)
- `training_state.json` showed step 599 (timestamp 03:27:22, before process started)
- `checkpoint-600/trainer_state.json` showed step 600 (saved at checkpoint time)
- **Log file showed step 606/709** (true in-memory progress)

### Primary Verification Command
```bash
# Extract actual step progress from the log file
grep -oE "[0-9]+/709" train-resume-*.log | tail -1
```

### Why This Works
- Log file shows in-memory progress as training runs
- `trainer_state.json` only updates at checkpoint saves (every 15 steps)
- State files are written by previous/crash-recovered processes
- Process elapsed time confirms active training is ongoing

### Triangulation Pattern
```bash
# 1. Confirm process is running
ps aux | grep train_altair_brain | grep -v grep

# 2. Get process elapsed time
ps -p $(pgrep -f train_altair_brain) -o etime --no-headers

# 3. Extract step from log
grep -oE "[0-9]+/709" train-resume-*.log | tail -1

# 4. Check for newest checkpoint (may lag behind log)
ls -td checkpoint-*/ | head -1

# 5. Verify state file is NOT the source of truth (may be stale)
stat training_state.json trainer_state.json | grep Modify
```

### Key Insight
When `--no_log_to_db` is active and both state files are stale, **trust the log file** for current step progress. The trainer writes to the log continuously even when checkpoint-saving is delayed or state files haven't been updated.