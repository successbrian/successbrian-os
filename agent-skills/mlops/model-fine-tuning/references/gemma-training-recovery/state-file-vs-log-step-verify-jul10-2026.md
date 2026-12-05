# State File vs Log Step Verification (Jul 10, 2026 Cron Check)

## Observed Pattern

During cron check on Jul 10, 2026:
- `training_state.json` showed step 599 (stale)
- Log file showed step 615-621 (actual progress)
- Process was running for 14:22:30 elapsed time
- Latest checkpoint was checkpoint-615

## Key Insight

The `training_state.json` file tracks the step **at checkpoint load time**, NOT current progress when `--no_log_to_db` is active. The log file is the authoritative source for current step during training.

## Verification Commands Used

```bash
# State file (may be stale)
cat /home/llm-training/training_state.json
# Returns: {"step": 599, "epoch": 0.004, "loss": 1.05, "timestamp": "2026-07-10T03:27:22"}

# Log extraction (authoritative when no_log_to_db)
grep -oE '[0-9]+/709' train-resume-*.log | tail -1
# Returns: 615/709 (confirmed at step 621 in detailed check)

# Process existence check
ps aux | grep train_altair_brain | grep -v grep
# Shows: python3 /home/successbrian/.hermes/profiles/altair/scripts/train_altair_brain.py --cpu --no_log_to_db --resume_from checkpoint-585

# Latest checkpoint
python3 -c "import json; print(json.load(open('checkpoint-615/trainer_state.json'))['global_step'])"
# Returns: 615
```

## Priority Order for Progress Checks

1. **Process running?** (`ps aux | grep train_altair_brain`) - PRIMARY liveness indicator
2. **Log file step** - Shows actual completed steps when DB logging disabled
3. **Checkpoint state** - Shows last saved step (save_steps intervals)
4. **State file** - Only reliable for initial checkpoint step, stale during training

## Staleness Detection

```bash
# Check state file mtime vs process elapsed time
state_age=$(($(date +%s) - $(stat -c '%Y' /home/llm-training/training_state.json)))
elapsed=$(ps -p $PID -o etimes= | tr -d ' ')
echo "State age: $((state_age/3600))h, Process elapsed: $((elapsed/3600))h"

# If state age < process elapsed by large margin → state file is stale
```