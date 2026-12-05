# GPU Training Progress Monitoring (No-DB Mode)

When training runs with `--gpu --no_log_to_db`, progress must be monitored via filesystem only.

## Detection Pattern

```bash
# Training is running with GPU and no DB logging
ps aux | grep "train_altair_brain" | grep -v grep

# Check log file mtime vs process start time
stat <log_file>
ps -p <pid> -o lstart,etime,cmd --no-headers

# If log mtime < process runtime, process is stuck or buffering output
```

## Filesystem-Only Progress Check

1. **Log file mtime** shows last write to log
2. **Checkpoint mtime** shows last saved progress
3. **Process elapsed time** shows actual runtime

If process has been running for >10 minutes but log shows no new content after model loading, the process may be:
- Buffering output (stdout not flushed)
- Stuck on GPU/CUDA initialization issues
- Actually training but silent due to `report_to="none"`

## Key Insight from Jul 8, 2026 Session

Training started with `--gpu --no_log_to_db`:
- Process showed in ps output within 1 minute of checking
- Log file modified within 2 minutes (model loading completed)
- No checkpoints created yet (still in early steps)
- This indicates fresh run, not hung process

## Differentiation

| Symptom | Fresh Run | Hung Process |
|---------|-----------|--------------|
| Process started recently (<30 min) | ✅ | ❌ |
| Log shows model loading completed | ✅ | May show loading or be stuck there |
| Checkpoint mtime < process runtime | ✅ (early steps) | ❌ (should have advanced) |
| High CPU/GPU usage sustained | ❌ (CPU would spike then drop) | ✅ |
| No new log output for hours | ❌ | ✅ |

## Recovery Action

If truly hung:
```bash
# Kill the process
kill <pid>

# Restart with CPU (stable) or GPU (fast but crash-risk)
python3 train_altair_brain.py --gpu --no_log_to_db  # retry GPU
# OR
python3 train_altair_brain.py --cpu --no_log_to_db   # safe CPU fallback
```