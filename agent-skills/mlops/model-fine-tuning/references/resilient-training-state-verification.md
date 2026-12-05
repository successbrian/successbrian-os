# Resilient Training State Verification (Jul 10, 2026)

## The Two-State Problem

Training progress can be tracked in two separate locations depending on which script is running:

### 1. Primary: training_state.json (resilient_train.py)
**Path:** `/home/llm-training/training_state.json`

This is the CPU-resilient training script that bypasses PostgreSQL issues:

```json
{
  "step": 599,
  "epoch": 0.0045871559633027525,
  "loss": 1.0514376163482666,
  "timestamp": "2026-07-10T03:27:22.069525"
}
```

**Key traits:**
- Updates every step via TrainerCallback
- No PostgreSQL dependency
- Checkpoint path differs from original training script

## 2. Secondary: trainer_state.json in checkpoints
**Path:** `~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/trainer_state.json`

This is in the original training location with PostgreSQL DB callback.

## Cross-Checking Method

```bash
# 1. Check training_state.json first (resilient training)
cat /home/llm-training/training_state.json

# 2. Find latest checkpoint from resilient output
ls -d /home/llm-training/models/altair-brain-resilient/checkpoint-* 2>/dev/null | sort -V

# 3. Check if training process is actually running
python3 /home/llm-training/scripts/health_check.py

# 4. Compare state step with checkpoint step
# If training_state.json shows step 599 but checkpoint-510 has step 510,
# the difference (599 - 510 = 89 steps) is in-memory progress NOT yet checkpointed
```

## Checkpoint Save Race Condition (Critical)

The training_state.json file updates every step, but checkpoints only save every 15 steps (`save_steps=15`):

```
Steps 510-514 → state shows 511-514, but checkpoint remains at 510
Steps 515-529 → state shows 515-529, checkpoint still at 510  
Steps 530 → checkpoint-530 created, state shows 530
```

**Danger:** If training crashes between step 511 and step 529, only step 510 is recoverable from disk. The `training_state.json` shows false progress.

## Process vs State Verification (Jul 10, 2026)

CRITICAL: Always verify that reported progress has a running process behind it:

```bash
# Check process status
ps aux | grep -E "resilient_train|gemma" | grep -v grep

# If no process but training_state.json exists:
#   - Training may have crashed
#   - State may be from previous run (not saved to checkpoint)
```

Observed: `training_state.json` showed step 599 but no training process existed.
Checkpoint-510 (Jul 9 16:17) was the last saved state.
The 89-step gap (599 - 510) represents lost progress if process died.

## Recovery Path

If process is not running but state exists:

1. **Resume from last checkpoint** (NOT from training_state.step):
   ```bash
   # Find latest checkpoint
   ls /home/llm-training/models/altair-brain-resilient/checkpoint-* | sort -V | tail -1
   ```

2. **Restart training** - Callbacks will restore step/epoch from trainer_state.json
   ```bash
   python3 /home/llm-training/scripts/resilient_train.py
   ```

3. **Verify checkpoint exists before declaring progress** - A step in training_state.json without a checkpoint directory is ephemeral.