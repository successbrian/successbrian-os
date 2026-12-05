# Training Progress Discrepancy Investigation (Jul 8, 2026)

## Observed Symptoms

1. **Watchdog log** claimed: `Step 2607/2834 (92%)` at `21:30:08`
2. **DB showed:** `failed_crashed` at step 598
3. **Filesystem showed:** Only checkpoint-585 exists with step 585
4. **Running process (PID 8282):** Started at `22:33`, still shows `0/709` in logs after 18+ hours

## Root Cause Analysis

### The Watchdog Log Was Stale

The watchdog timestamp (21:30) was BEFORE the process started (22:33). The step 2607 entry was never actually verified.

### Process File Descriptor Mismatch

```
FD 4 -> /dev/kfd       (ROCm GPU device)
FD 8 -> /dev/dri/renderD128 (GPU render node)
```

But the process was invoked with `--cpu` flag. This indicates:
1. PyTorch detected GPU (`torch.cuda.is_available()` returns True)
2. GPU devices were opened during model loading
3. But actual training is on CPU (slow)
4. GPU access without proper ROCm compute support = potential hang

### Trainer State Timestamp Gap

```
trainer_state.json mtime: 21:01:22
Process start time:      22:33:39
Process runtime:         18+ hours
Progress in logs:        0/709 (stuck)
```

The trainer state file was LAST UPDATED before the current process started, indicating the current run hasn't written any new state.

## Performance Impact

### CPU Mode (Current)
- 12 billion parameters on CPU
- Estimated 60-80 hours for 709 steps
- Actual: ~16 min/step based on step 580/709 completed

### GPU Mode (Available)
- ROCm Radeon 780M detected
- Could complete in 2-3 hours
- But `--cpu` flag bypasses GPU entirely

## Recommendations

1. **Do NOT trust watchdog timestamps alone** - cross-check with DB and filesystem
2. **Do NOT trust log percentage progress** - check trainer_state.json mtime vs process start
3. **When high CPU usage + no file updates => process is likely hung on device mismatch**