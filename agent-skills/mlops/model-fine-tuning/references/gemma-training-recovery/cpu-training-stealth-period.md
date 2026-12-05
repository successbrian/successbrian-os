# CPU Training Stealth Period Reference

On CPU-only training (K11-Alpha, Ryzen 9 7840U), there's a critical stealth period where no visible progress appears but the process is actively computing.

## Timing Characteristics (K11-Alpha)

| Phase | Duration | Notes |
|-------|----------|-------|
| First checkpoint save | 10-13 minutes | Initial model load, optimizer creation |
| Subsequent steps | ~2 minutes each | Ryzen 9 with max_length=1536 |
| Step 586-709 | 110-120 minutes each | Slower in pure CPU mode |

## Detection Pattern for Hung Training

```bash
# Check process is alive and computing
ps -p PID -o pid,%cpu,etime,stat
# Expected: 300%+ CPU (multi-core), 25GB+ RSS, status 'Sl'

# Check trainer state file mtime (updates at logging_steps)
stat -c %Y training_state.json
watch -n 30 'stat -c %Y training_state.json'  # Should update

# Check log file growth
ls -lat *.log | head -3  # Should update at logging_steps
```

## Key Insight from Jul 9-10, 2026

The training logs in `/home/llm-training/logs/cpu_train_v4_202635710015742.log` show:
- Progress bar format: `587/2834` (steps processed/total examples)
- Progress reported at step 587, 588, ..., 598
- Last log mtime: Jul 10 03:20 (process likely crashed/failed)

When DB reports step 598 but no checkpoint exists beyond 585, the training crashed before the next checkpoint save.

## Cross-Check Commands

```bash
# Check all checkpoint locations
find /home/successbrian -name "checkpoint-*" -type d 2>/dev/null | sort -V

# Check all training logs
find /home/llm-training/logs -name "train*.log" -mmin -120 2>/dev/null

# Process is still running only if CPU time increases and step count advances
```