# Trainer State mtime Discrepancy (Jul 10, 2026)

## Observed Pattern

During CPU training of Gemma 4 12B with LoRA, when training is in late stages and progress slows:

1. **Log shows step 609** (85% complete)
2. **trainer_state.json in checkpoint-600 still shows step 600**
3. **Checkpoint directory mtime is 3+ hours older than log mtime**

## Root Cause

When `save_steps=15` (save every 15 steps):
- trainer_state.json only updates when checkpoint is created
- If step time degrades to ~20 min/step (from 3s), the 15-step save interval takes 3+ hours
- Log continues to show progress, but checkpoint files lag behind

## Detection

```bash
# Check step gap between log and checkpoint
LOG_STEP=$(grep -oE "[0-9]+/709" train-resume-*.log | tail -1 | cut -d/ -f1)
CKPT_STEP=$(python3 -c "import json; print(json.load(open('checkpoint-600/trainer_state.json'))['global_step'])")
echo "Log: $LOG_STEP, Checkpoint: $CKPT_STEP"

# If process is running but CKPT_STEP < LOG_STEP, it's just lagging saves
# If CKPT_STEP = LOG_STEP and process has been running for hours, training is stalled

# Check mtime gap
stat checkpoint-600/trainer_state.json | grep Modify
stat train-resume-20260710-060501.log | grep Modify
```

## Key Insight

**This is normal behavior when step time degrades** - trainer_state.json will eventually catch up once the next checkpoint saves. The lag indicates:
1. Training is still active (process running, high CPU)
2. Step time has degraded significantly  
3. Next checkpoint is still pending

## When to Worry

If the mtime gap grows beyond expected (step_time × save_steps) without checkpoint creation, investigate:
- Training may be hung
- Check process file descriptors for I/O blockage
- Verify no OOM or swap thrashing