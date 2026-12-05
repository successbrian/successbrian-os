# Observed Steps-Ahead Pattern (Jul 10, 2026)

## Scenario: 4 Steps Ahead (620 vs 615)

**Observed:**
- Log file: `Step 620/709` reached
- Latest checkpoint: `checkpoint-615` (trainer_state.json shows step 615)
- Process: Alive 6+ hours, CPU 400%+, RSS 29GB
- Log mtime: Recent (updated 18 min ago despite state file lagging 1+ hour)

## Key Detection Commands

```bash
# Parse step from redirected log (handles tqdm carriage returns)
grep -oE "[0-9]+/[0-9]+" train-resume-*.log | tail -1
# Output: 620/709

# Check I/O to confirm activity (rchar/wchar should increase)
PID=$(pgrep -f train_altair_brain)
cat /proc/$PID/io && sleep 60 && cat /proc/$PID/io

# Extract step from trainer_state.json in checkpoint
jq '.global_step' ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/trainer_state.json
```

## Interpretation

When log shows step N and latest checkpoint is N-5 (or less), training is actively progressing. The trainer writes `trainer_state.json` only at save intervals (`save_steps=15`), so the process can be several steps ahead of saved state. **No intervention needed** unless I/O stalls.