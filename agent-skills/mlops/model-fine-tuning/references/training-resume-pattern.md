# Training Resume Pattern

## Problem
Training script hardcodes checkpoint path (`RESUME_FROM = f"{OUTPUT_DIR}/checkpoint-240"`) which becomes stale as training progresses.

## Solution
Update `RESUME_FROM` to point to latest checkpoint before restart. Trainer.train() correctly loads model state.

## Detection
```bash
# Check trainer state for step
cat checkpoint-300/trainer_state.json | jq '.global_step'  # => 300

# Check for new checkpoints
ls -t checkpoint-* | head -1
```

## Recovery
When training dies (exit code 137/OOM) or restarts:
1. Find latest checkpoint: `ls -t checkpoint-* | head -1`
2. Update `RESUME_FROM` in training script
3. Restart: `screen -dmS train-altair bash -c 'cd /path && python3 train_altair_brain.py >> training.log 2>&1'`

## Observed (Jun 24 2026)
- Checkpoint-300 existed but script tried checkpoint-240
- Training restarted fresh at step 0 instead of 300
- Fix: updated to checkpoint-300, training resumed correctly
- Loss at step 300: 0.86 (converging nicely)

## Checkpoint Discovery (Jul 9, 2026)
Multiple checkpoint sources exist - check all locations:
```bash
# Check PostgreSQL for highest step reached
psql llm_trainer -c "SELECT metrics->'step' FROM altair.training_runs ORDER BY created_at DESC LIMIT 5;"

# Check filesystem
find /home/successbrian/.hermes/profiles/*/models/*/ -name "checkpoint-*" -type d 2>/dev/null
find /home/llm-training/models/*/ -name "checkpoint-*" -type d 2>/dev/null

# Verify checkpoint completeness (need trainer_state.json, optimizer.pt, adapter_model.safetensors)
ls -la checkpoint-585/
```

## Pure CPU Training Mode
To avoid GPU-related crashes (SIGSEGV on ROCm/AMD 780M), use pure CPU:
```bash
CUDA_VISIBLE_DEVICES="" python3 scripts/resilient_train.py
```

This prevents GPU memory allocation entirely while still allowing CPU training to proceed.