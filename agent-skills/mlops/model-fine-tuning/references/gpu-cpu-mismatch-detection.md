# GPU/CPU Device Mismatch Detection

## Symptom: Silent Hangs During Training

Training process runs for hours with high CPU/RAM usage but:
- `trainer_state.json` shows no progress
- Checkpoint files don't update
- Log output is stale/buffered
- DB shows stale step counts

## Detection Method

Check process file descriptors for GPU device access despite CPU flag:

```bash
# Get training PID
PID=$(pgrep -f train_altair_brain.py)

# Check for GPU device files
ls -la /proc/$PID/fd/ | grep -E "(kfd|renderD)"

# If GPU files are open but --cpu was used, there's a mismatch
```

## Root Cause

On ROCm systems, `torch.cuda.is_available()` may return True even when GPU compute is unstable. The PyTorch trainer:
1. Opens GPU device files during model loading
2. Falls back to CPU for computation (silent)
3. But the GPU file descriptors remain open
4. This can cause hangs or extreme slowdown

## Verification Steps

1. **Check device detection at runtime:**
```bash
python3 -c "import torch; print('CUDA:', torch.cuda.is_available(), 'ROCm:', torch.version.hip is not None)"
```

2. **Cross-check DB vs filesystem:**
```bash
# DB step
psql -d llm_trainer -c "SELECT metrics->>'step' FROM altair.training_runs ORDER BY id DESC LIMIT 1;"

# File timestamp
stat ~/.hermes/profiles/altair/models/<model>/checkpoint-*/trainer_state.json
```

3. **If DB step < filesystem mtime < process runtime → process is hung**

## Remedies

### Option A: Force Pure CPU Mode
```bash
# Disable GPU entirely for this session
CUDA_VISIBLE_DEVICES= python3 train_altair_brain.py --cpu --no_log_to_db
```

### Option B: Switch to GPU
```bash
# Remove --cpu flag to use GPU (if ROCm stable)
python3 train_altair_brain.py --gpu --resume_from <checkpoint>
```

### Option C: Kill and Restart
```bash
# If truly stuck, kill and restart
kill $PID
# Then restart with proper device mode
```

## Performance Comparison (Gemma 4 12B, 2,834 examples, 2.67M tokens)

| Device | Est. Time | Notes |
|--------|-----------|-------|
| CPU (40 cores) | 60-80 hours | Proven stable, crash-proof |
| GPU (ROCm 780M) | 2-3 hours | Fast but can SIGSEGV crash |

**When in doubt, CPU is the safe path.**