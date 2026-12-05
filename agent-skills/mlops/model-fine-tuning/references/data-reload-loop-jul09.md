# Data Reload Loop Issue (Jul 9, 2026)

## Problem

When `--cpu` flag is used with `load_from_cache_file=False`, Gemma 4 12B training enters an infinite data reload loop instead of progressing.

## Observed Symptoms

| Metric | Expected | Observed |
|--------|----------|----------|
| read_bytes | ~20-50 GB (model load + training) | 285GB+ (infinite reload) |
| write_bytes | 1.5GB+ (checkpoints) | ~1MB (no writes) |
| trainer_state.json mtime | Updates every step | Stuck at checkpoint time |
| Log progression | 585→586→... | Stuck at "0/709" |

## Root Cause

1. Dataset tokenization without caching (`load_from_cache_file=False`)
2. High system load: 105+ Python processes (Firefox scraper bots) consuming CPU
3. Memory pressure: 58GB swap used, only 4.5GB available RAM
4. Process reset/timeout under resource pressure causes reload loop

## Detection Commands

```bash
# Monitor I/O - look for growing read with minimal writes
cat /proc/{pid}/io | grep -E "read_bytes|write_bytes"

# CRITICAL: If read_bytes > 200GB but write_bytes < 2MB after 30+ min, TRAINING IS STUCK

# Check if trainer state is updating
stat checkpoint-585/trainer_state.json
ps -p {pid} -o lstart=

# Check competing processes
ps aux --sort=-%cpu | head -10
free -h

# Check Firefox bot impact
ps aux | grep firefox | grep -v grep | wc -l  # Should be 0-2 during training
```

## Additional Findings (Jul 9)

### Firefox Bots Kill Training (SIGKILL exit -9)

Firefox scraper bots (4-5 instances, 6-8GB RAM each) cause SIGKILL on training processes:

- Swap usage at 58GB+ = training will be killed
- Solution: Kill Firefox bots OR use Cloud GPU

### Stale Log Detection

Log shows "0/709" but process runs 30+ minutes with growing memory = **stuck in data reload**, not training.

## Fix

1. Kill competing processes before training:
   ```bash
   pkill -f firefox  # Clear memory pressure
   swapoff /swapfile  # Disable swap during training
   ```

2. Pre-cache tokenized dataset (run once to populate cache)

3. Consider Cloud GPU (RunPod $0.50-1/hr) for reliable completion:
   - NVIDIA CUDA avoids ROCm SIGSEGV issues
   - Dedicated hardware without Firefox bots

## Reference

See `references/memory-pressure-mitigation.md` for Firefox bot mitigation.