# Altair Brain Training Status (Jun 27, 2026)

## Current State

| Metric | Value |
|--------|-------|
| Step | **435 of 709** |
| Loss | **0.6445** |
| Epoch | **0.61** |
| Elapsed | **~61 hours** |
| Checkpoints | **2** (checkpoint-420, checkpoint-435) |

## Process Status

- **PID**: 2054
- **Started**: Wed Jun 24 23:27:19 2026
- **ELAPSED**: 2-13:00:16 (61 hours)
- **Status**: Running (RNl state — process is running, may be waiting on I/O)

## Latest Checkpoint Details

**checkpoint-435** (created Jun 27 12:09:37)
- Global step: 435
- Epoch: 0.613973
- Last logged loss: 0.6445
- Contains: adapter_model.safetensors, optimizer.pt, trainer_state.json

**checkpoint-420** (created Jun 27 03:26:39)
- Global step: 420
- Epoch: 0.606916
- Last logged loss: 0.6445

## Training Log Summary

The training log shows multiple restarts (runs #2, #5, #7, #8, #9, #20, #22, #23) with the current run (#23) running from checkpoint-240 and progressing through steps 307/709 before a PostgreSQL connection error occurred. The process continues to run, suggesting automatic recovery via checkpoint resume.

## Key Observations

1. Training is stable at ~0.56-0.86 loss range after step 300
2. Loss trending downward overall (from initial ~2.0 to ~0.64)
3. Database connection issue caused some log entries but didn't stop training
4. CPU training on Ryzen 9 8945HS taking ~10-12 minutes per step
5. Total estimated time: 60-80 hours (matches observed elapsed)

## How to Check Status

```bash
# Process status
ps aux | grep train_altair_brain

# Latest checkpoint step
cat ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/trainer_state.json | jq '.global_step, .max_steps' | head -2

# Count checkpoints
ls -d ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-* | wc -l
```