# Cron Job Training Progress Verification Pattern

Used for automated cron monitoring where `--no_log_to_db` prevents real-time state updates.

## Assessment Logic

When verifying training progress in automated checks:

1. **Process Check**: Verify training is running
   ```bash
   ps aux | grep train_altair_brain | grep -v grep
   ```

2. **Checkpoint Discovery**: Find latest checkpoint directory
   ```bash
   ls -td checkpoint-*/ | head -1
   ```

3. **Trainer State Check**: Get step from trainer_state.json
   ```bash
   stat -c '%Y %y' checkpoint-*/trainer_state.json
   ```

4. **Log Progress Check**: Check log file for current step progress
   ```bash
   tail -20 train-resume-*.log | grep -oE '[0-9]+/709'
   ```

5. **Cross-Reference**: When trainer_state.json mtime is stale but process shows progress, training is in the "stealth period" between checkpoints.

## Key Finding (Jul 10, 2026)

When `--no_log_to_db` is active:
- `trainer_state.json` is only updated on checkpoint saves (every `save_steps` interval)
- Log file shows actual in-progress steps
- Process CPU/RSS indicates activity even when state file is stale

## Example Output Interpretation

```
Process: PID 9007 running since 06:05 AM
Checkpoint-600: mtime 11:34 AM (4 hours ago)
Log shows: step 611/709
```

This means training resumed from checkpoint-585 at 06:05 AM and has progressed 26 steps beyond checkpoint-600 (which was at step 600). The next checkpoint (checkpoint-615) hasn't been saved yet.