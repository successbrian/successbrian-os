# Training State Discrepancy Investigation - Jul 10, 2026

## Observed Discrepancy

```
/home/llm-training/training_state.json: step=599, epoch=0.004587, timestamp=2026-07-10T03:27:22
~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-585/trainer_state.json: global_step=586
checkpoint-599: DOES NOT EXIST
```

## Root Cause Analysis

1. **State file provenance**:
   - `/home/llm-training/training_state.json` → written by `resilient_train_4bit.py` (GPU/4-bit training script)
   - `trainer_state.json` in checkpoint dirs → written by `train_altair_brain.py` (standard training script)

2. **Timeline**:
   - `training_state.json` last modified: 2026-07-10 03:27:22
   - Current process (PID 9007) started: 2026-07-10 06:05:00
   - **State file is STALE - predates current training session**

3. **Why step 599 with no checkpoint**:
   - `resilient_train_4bit.py` writes state on every log (via ResumeCallback.on_log)
   - Training may have been interrupted before save triggered (save_steps=5 in resilient script)
   - Or training completed step 599 but crashed before checkpoint save

## Current training progress (07:56-08:10 AM session):
   - Process 9007 resumed from checkpoint-585 (global_step=586)
   - Log shows: `590/709 [1:50:07<40:52, 20.61s/it]` (83% complete, ~4 steps progressed)
   - Steps progressed since checkpoint-585: 4 (586 → 590)
   - **CRITICAL**: Log uses `\r` carriage return, causing file mtime to appear stale
   - **Verification**: Process CPU time growing (507+ min), RSS ~25GB, State: R (running)

## Verification Pattern

When state files disagree:
1. Check which script is running via `ps -eo lstart,cmd | grep train_altair`
2. Match script to its expected state file location
3. Check file modification time vs process start time
4. Primary source of truth: checkpoint `trainer_state.json` for the model being trained