# Training Progress Check Pattern for Cron (Jul 10, 2026)

## Observed During Check

Task: Check Altair brain training progress via automated cron job

### Key Discovery

When `--no_log_to_db` is active, the `/home/llm-training/training_state.json` file becomes STALE and does NOT reflect current progress. The trainer only updates checkpoints (every 15 steps), not the state JSON file.

### Multi-Source Verification Required

| Source | Value | Meaning |
|--------|-------|---------|
| `training_state.json` | step 599, timestamp 03:27 | **STALE** - loaded from checkpoint-585, not updated during no_log_to_db |
| `train-resume-*.log` | step 614/709 | **ACTUAL** - process stdout shows real progress |
| `checkpoint-600/` | exists, step 600 | **SAFE** - last saved checkpoint |
| `ps aux` | PID 9007 running, 443% CPU, 29.7% RAM | **ACTIVE** - definitely computing |

### Detection Pattern

```bash
# 1. Check if process running
pgrep -f 'train_altair_brain' && echo "RUNNING" || echo "STOPPED"

# 2. Get actual step from log (most reliable)
grep -oE '[0-9]+/[0-9]+' train-resume-*.log | tail -1 | cut -d'/' -f1

# 3. Check state file staleness
stat -c '%y' /home/llm-training/training_state.json
# If hours old while process runs → stale

# 4. Verify with checkpoint
ls -td checkpoint-*/ | head -1
basename checkpoint-600/ | sed 's/checkpoint-//'
```

### Verification Sequence

1. **Process alive?** → If no, check last checkpoint
2. **Log shows progress?** → If yes, training is active
3. **State file fresh?** → Compare mtime to process start
4. **Steps advancing?** → If state < log + save_steps, state is stale

### Recommendation

For `--no_log_to_db` cron checks, prioritize:
1. Process existence (ps/pgrep)
2. Log file step counter
3. Checkpoint directory presence

The `training_state.json` is only reliable when DB logging is enabled.