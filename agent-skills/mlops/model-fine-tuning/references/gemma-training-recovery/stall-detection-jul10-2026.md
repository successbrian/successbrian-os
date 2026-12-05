# Stall Detection Pattern (Jul 10, 2026)

## Critical Pattern: Training Process Alive but Silent

When the training process shows high CPU (>300%) and substantial memory (25GB+) but:
- No log output for 6+ hours
- Step times growing exponentially (499s/it → 600s/it → 700s/it)
- No new checkpoints created

The training is **actively computing but severely slowed**, potentially approaching a system resource limit.

## Detection Signals

| Signal | Status | Interpretation |
|--------|--------|----------------|
| CPU | 442% | Active computation (16-core Ryzen 9) |
| RSS | 28.8 GB | Model loaded, no OOM |
| Elapsed | 10h | Training started 06:05, now 16:05 |
| Log mtime | 08:40 | 7 hours ago, but process still alive |
| Last step in log | 612/709 | Progress continued past checkpoint-600 |

## Key Insight

The training **did not crash** - it progressed from step 600 (checkpoint time 11:34) to step 612, but the exponential slowdown means each step takes 12+ minutes. The log file's "stall" is because:
1. No `\n`-terminated output since step 612
2. Progress bar uses `\r` which overwrites in place
3. Next logging step (step 615) hasn't completed yet

## Verification Pattern During Stall

```bash
# 1. Confirm process is computing, not idle
PID=$(pgrep -f train_altair_brain)
ps -p $PID -o pid,%cpu,rss,stat,etime

# Expected during stall: CPU > 300%, RSS stable, status 'Sl' (sleeping multi-thread)

# 2. Check if VRAM is the bottleneck (GPU training on CPU)
rocm-smi 2>/dev/null | grep -E "VRAM|GPU use" || echo "No GPU or rocm-smi not available"

# 3. Check disk space (checkpoint write failure)
df -h ~/.hermes/profiles/altair/models/altair-brain-v1/

# 4. Check for I/O wait (process status 'D')
ps -p $PID -o stat  # Should NOT show 'D' (uninterruptible sleep)

# 5. Listen for disk activity (training still saving)
iotop -p $PID 2>/dev/null || iostat -x 1 1
```

## Recovery Decision Tree

```
Process alive + high CPU + log stale > 4 hours?
├── Yes: Exponential slowdown → training is crawling
│   ├── Wait for next checkpoint? (risk: 12+ hours for 1 step)
│   └── Kill and restart from checkpoint-600? (lose step 601-612)
└── No: Check if actually crashed or stuck
```

## Risk Assessment (Jul 10, 2026)

- **Current step**: 612 (86.3% complete)
- **Steps remaining**: 97
- **Estimated time**: 97 steps × 12 min = ~19 hours remaining at current pace
- **Previous crash point**: Step 598 (run #46)
- **Danger zone**: Steps 598-612 showed exponential slowdown
- **Historical crash pattern**: Steps > 600 on CPU can stall due to memory pressure

## Recommendation

Monitor every 2 hours. If step time exceeds 20 minutes per step, consider:
1. Killing training gracefully (`kill -SIGTERM` for checkpoint save)
2. Resuming from checkpoint-600
3. If killing, ensure `--no_log_to_db` is used to prevent DB delays during final steps