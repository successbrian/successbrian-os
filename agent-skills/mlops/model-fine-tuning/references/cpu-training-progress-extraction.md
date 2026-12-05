# CPU Training Progress Extraction

Observation: When `--no_log_to_db` is active, progress tracking requires log parsing and trainer_state.json verification.

## Log Format Patterns

Training progress appears in logs as:
```
85%|████████▍ | 606/709 [7:39:34<32:37:33, 1140.32s/it]
```

Step statistics appear as:
```
{'loss': '0.4588', 'grad_norm': '1.459', 'learning_rate': '1.219e-05', 'epoch': '0.8469'}
```

## Progress Extraction Commands

```bash
# Get last step mentioned in log (from recent train-resume-*.log)
grep -oE "[0-9]+/709" train-resume-*.log | tail -1 | cut -d/ -f1

# Get last loss value logged
grep -oE "'{loss:[^}]+'}" train-resume-*.log | tail -1

# Check log mtime for recency (should be updated during active training)
stat train-resume-$(date +%Y%m%d)*.log | grep Modify

# Check trainer_state.json mtime (lags during active training)
stat checkpoint-*/trainer_state.json | grep Modify
```

## Key Insights

1. **Log may be ahead of trainer_state.json**: If log shows step 606 but trainer_state.json shows step 600, this is normal - trainer_state.json updates only when checkpoints save (every 15 steps).

2. **Trust log mtime**: During active training, the log file mtime is the most reliable indicator of recent activity when `--no_log_to_db` is set.

3. **trainer_state.json location**: With `--no_log_to_db`, trainer_state.json lives ONLY in checkpoint directories, not in the model root.

4. **Progress discrepancy is normal**: trainer_state.json in checkpoint-600 may show step 600 while log shows 606 - the checkpoint hasn't been updated yet.

## Verification Sequence

```bash
# 1. Check process running
ps aux | grep train_altair_brain | grep -v grep

# 2. Check log progress (most recent)
grep -oE "[0-9]+/709" train-resume-*.log | tail -1

# 3. Check checkpoint progress (verified)
cat checkpoint-600/trainer_state.json | jq '.global_step'

# 4. Compare mtimes - if log mtime > checkpoint mtime but steps differ, training is active between saves
stat train-resume-*.log | grep Modify
stat checkpoint-600/trainer_state.json | grep Modify
```