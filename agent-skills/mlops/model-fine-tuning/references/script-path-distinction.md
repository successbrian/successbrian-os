# Training Script Path Distinction (Jul 10, 2026)

## The Two-State Confusion

When monitoring training progress, distinguish between scripts that update state differently:

### Script A: resilient_train.py
- **State file**: `/home/llm-training/training_state.json` - updates every step
- Checkpoint path: `/home/llm-training/models/altair-brain-resilient/checkpoint-*`
- Command: `python3 /home/llm-training/resilient_train.py`

### Script B: train_altair_brain.py --no_log_to_db
- **NO state updates** at `/home/llm-training/training_state.json` (file is stale/unused)
- trainer_state.json lives ONLY in checkpoint directories
- Checkpoint path: `~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*`
- Command: `python3 /home/successbrian/.hermes/profiles/altair/scripts/train_altair_brain.py --cpu --no_log_to_db --resume_from .../checkpoint-585`
- Log percentages may be ahead of checkpoint saves (log shows current step, trainer_state.json lags by up to save_steps)

## Identification Pattern

```bash
# Check which script is RUNNING
ps aux | grep train_altair_brain.py | grep -v grep

# Output A: resilient script (different path, no --no_log_to_db)
python3 /home/llm-training/resilient_train.py

# Output B: --no_log_to_db script (profile path, has --no_log_to_db flag)
python3 /home/successbrian/.hermes/profiles/altair/scripts/train_altair_brain.py --cpu --no_log_to_db
```

## Progress Sources by Script Type

| Script Type | Primary Progress Source | Secondary Source | Notes |
|-------------|----------------------|------------------|-------|
| resilient_train.py | `/home/llm-training/training_state.json` | checkpoint trainer_state.json | Step matches state file (updated every step) |
| --no_log_to_db | log file + checkpoint trainer_state.json | DB | Log ahead of checkpoint by up to save_steps (15); NO training_state.json updates |

## Jul 10 Observation

`/home/llm-training/training_state.json` showed step 599 (timestamp 03:27:22) while `train_altair_brain.py --no_log_to_db` was actively running at step 608. The state file was stale from a different script execution.

**Key insight**: The `--no_log_to_db` flag means NO database/file callbacks. Trust log mtime and checkpoint trainer_state.json, NOT `/home/llm-training/training_state.json`.