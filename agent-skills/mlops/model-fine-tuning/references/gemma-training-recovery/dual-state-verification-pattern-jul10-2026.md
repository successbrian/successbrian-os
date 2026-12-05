# Dual-State Verification Pattern (Jul 10, 2026)

## Observation

When checking Altair brain training progress, two state files showed different values:

| Source | Step | Timestamp |
|--------|------|-----------|
| `/home/llm-training/training_state.json` | 599 | 2026-07-10T03:27:22 |
| `checkpoint-600/trainer_state.json` | 600 | 2026-07-10T11:34:57 |

## Understanding the Split

The trainer writes `trainer_state.json` **only when checkpoints are saved** (every `save_steps` interval). The training script writes `/home/llm-training/training_state.json` **at each logging step**.

When resuming from checkpoint-585 and training with `--no_log_to_db`:
- `trainer_state.json` loads from checkpoint-585 (step 586), then updates only at next checkpoint write
- `training_state.json` continues writing independently at each step

## Expected Behavior

- training_state.json step may be **ahead of** checkpoint step (steps since last checkpoint save)
- training_state.json step may be **behind** checkpoint step (trainer saved new checkpoint, script hasn't updated yet)
- Both should be reasonably close (within `save_steps` interval, typically 15 steps)

## Verification Command

```bash
# Quick dual-check
echo "Script state: $(jq .step /home/llm-training/training_state.json 2>/dev/null || echo 'N/A')"
echo "Trainer state: $(grep -oE 'global_step\": [0-9]+' ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/trainer_state.json 2>/dev/null | tail -1)"
```

## Discrepancy Resolution

If discrepancy > `save_steps`:
1. Check process is still running (`ps aux | grep train_altair_brain`)
2. Check log for actual step progress (`tail -5 train-resume-*.log | grep -E '[0-9]+/709'`)
3. Lower value may be stale; higher value is closer to truth