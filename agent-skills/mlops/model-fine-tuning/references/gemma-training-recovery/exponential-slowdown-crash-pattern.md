# Exponential Step Slowdown Pattern (Jul 10, 2026)

## Critical Pattern: Steps Taking Exponentially Longer

When training step times grow exponentially (seconds → minutes → hours), the training is approaching a crash boundary. This is a **predictive failure signal**, not just a performance issue.

## Detection Pattern

### Step Time Growth
```bash
# Check step time progression in log
grep -oE "([0-9]+/[0-9]+ \[([\d:]+)<([\d:]+), ([\d.]+)s/it\]" train-resume-*.log | tail -20

# Normal progression (stable): 2.8s/it throughout
# Warning progression: 2.8s → 5.8s → 13s → 20s → 176s (growing fast)
# CRITICAL progression: 499s → 600s → 700s+ (crash imminent)
```

### Historical Precedent
- Run #46 crashed at step 598/709
- Last stable step: ~590 (step time ~20s)
- Crash precursor: steps 590-598 took 20s → 267s → 321s (exponential growth)
- Training died with no error - process vanished mid-step

### Current Status (Jul 10, 2026)
- Step 590: ~5.8s/it
- Step 597: ~267s/it  
- Step 600: ~499s/it (9+ minutes per step)
- **Risk**: Approaching crash threshold at step 598-600 range

## Recovery Strategy

### Immediate Actions
```bash
# Check if still computing (vs stalled)
PID=$(pgrep -f train_altair_brain)
ps -p $PID -o pid,%cpu,rss,stat,etime

# If CPU > 300% and RSS > 25GB: training is still running
# If CPU < 10% and RSS stable: likely stalled or crashed
```

### Prevention
```bash
# Force checkpoint save before potential crash point
# Send USR1 signal if supported by training script
kill -USR1 $PID  # If custom handler exists

# Or check disk space to ensure checkpoint can be written
df -h ~/.hermes/profiles/altair/models/altair-brain-v1/
```

### When Crash Occurs
1. Resume from last checkpoint (NOT from step reported in log)
2. Steps 586-600 may be partially lost if crash happened mid-save
3. Add `--no_log_to_db` to prevent DB connection drops during critical phase
4. Consider reducing `per_device_train_batch_size` or `gradient_accumulation_steps`

## Key Insight

The exponential slowdown is **NOT** caused by:
- Insufficient RAM (25GB available, stable)
- PostgreSQL connection (using `--no_log_to_db`)
- Disk I/O (checkpoint directory on local SSD)

Likely cause: CPU memory pressure or torch internal fragmentation under long-running CPU training.

**Recommendation**: Monitor step times every 5 steps. If step time > 10 minutes, prepare for manual checkpoint or consider terminating to resume and let training complete cleanly.