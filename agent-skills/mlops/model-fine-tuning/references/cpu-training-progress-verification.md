# CPU Training Progress Verification: DB vs File Timestamps

## The Discrepancy Problem

Training status comes from two sources that can diverge:
1. **PostgreSQL `metrics` JSON** — step count, loss, elapsed_hours from DBCallback
2. **Checkpoint files on disk** — actual saved weights with modification times

## Observed Pattern (June 26, 2026)

Training run #27 showed step 385 in DB with 35 hours elapsed. File timestamps for checkpoints revealed actual pace:

```
Checkpoint 360: Jun 26 00:20
Checkpoint 375: Jun 26 06:01  
```

**15 steps took 5h 41m = ~22.7 min/step**

This was slower than the earlier observed ~6-7 min/step from train.log.

## Diagnosis Method

```bash
# 1. Check DB progress
psql -d llm_trainer -c "
SELECT id, metrics->>'step', metrics->>'elapsed_hours' 
FROM altair.training_runs WHERE id = <latest>;
"

# 2. Check actual checkpoint timestamps
ls -la ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/adapter_model.safetensors

# 3. Calculate actual step time
# Time delta / steps = seconds per step
```

## Pitfall: DB `elapsed_hours` ≠ Wall Clock Time

The `elapsed_hours` in DB metrics is cumulative time the training process spent in Python, not wall clock time. High CPU load can cause:
- Background system pressure slowing execution
- Thermal throttling on Ryzen CPUs
- Memory thrashing if max_length is too high

When steps take longer, the DB elapsed time accumulates slower than wall clock.

## Pitfall: GPU/CPU Device Mismatch Causes Silent Hangs

**Symptom:** Training runs for hours with high CPU/RAM usage but trainer_state.json doesn't update.

**Detection:** Check process file descriptors for GPU device files despite `--cpu` flag:
```bash
ls -la /proc/$(pgrep -f train_altair)/fd/ | grep -E "(kfd|renderD)"
```

If GPU files are open but script ran with `--cpu`, PyTorch may be silently hanging on device allocation. **This is common on ROCm systems** where `torch.cuda.is_available()` returns True but GPU compute fails silently.

**Remedy:** Kill the process and restart WITHOUT `--cpu` flag to use GPU, OR ensure CPU-only mode with:
```bash
CUDA_VISIBLE_DEVICES= python3 train_altair_brain.py --cpu
```

See `references/gpu-cpu-mismatch-detection.md` for full diagnosis procedure.

## Combined Verification

```python
# Query actual step progression
cur.execute("SELECT metrics->>'step', metrics->>'epoch' FROM altair.training_runs WHERE id=27")
step, epoch = cur.fetchone()

# Compare to checkpoint timestamps
# If checkpoint 375 was at 06:01 and step 385 is now at 10:30,
# we should have ~9 more steps done = step 384 in DB

# Discrepancy = potential stall or slowdown
```

## What to Do When Times Diverge

1. **Check process CPU** — `ps aux | grep train_altair` should show 400%+ CPU
2. **Check memory pressure** — `free -h` for swap usage
3. **Check GPU hang** — Radeon 780M ROCm can cause silent hangs
4. **If truly stalled** — checkpoint resume will work when restarted

## Key Rule

**Always cross-check DB progress against file timestamps when training slows or seems off.** The DB is reliable for step counts but can miss timing details under load.