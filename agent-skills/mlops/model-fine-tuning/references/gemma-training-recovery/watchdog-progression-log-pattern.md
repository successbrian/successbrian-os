# Watchdog Progression Log Pattern (Jul 10, 2026)

## Pattern

The training watchdog log captures periodic snapshots of training progress. Each entry shows the step at the moment of the check, revealing how training progresses between state file saves.

## Sample Output Structure

```
2026-07-10 17:52:14 [OK] Step 615/709 (87%), loss=0.3533, ~94 steps left (~0.1h)
2026-07-10 18:02:19 [OK] Step 620/709 (88%), loss=0.5989, ~89 steps left (~0.0h)
2026-07-10 18:53:09 [OK] Step 628/709 (89%), loss=0.5989, ~81 steps left (~0.0h)
```

## Key Insights

1. **State file vs Log progression gap**: Each watchdog entry shows steps that occurred AFTER the last checkpoint save. The trainer saves state at `save_steps` (every 15) but logs at `logging_steps` (every 10).

2. **Progress velocity**: Time between entries shows actual step rate on the system. For CPU training on Ryzen 9: ~2-4 minutes per step.

3. **Ground truth priority order**:
   - Process running (ps/pgrep) → PRIMARY indicator
   - Log step counter (grep from training log) → SECONDARY
   - Watchdog log snapshots → TERTIARY (confirms ongoing progress)

## Detection Pattern for Healthy Training

```bash
# Check all sources together
pgrep -f train_altair_brain && echo "RUNNING" || echo "STOPPED"

# Get step from log (most current)
grep -oE '[0-9]+/[0-9]+' train-resume-*.log | tail -1

# Check watchdog for progression velocity
tail -5 watchdog.log
```

## Interpretation Guide

- If log step increased between watchdog checks → Training healthy, progressing
- If process has high CPU (300%+) and log step increased → Not stalled
- If process alive but log step unchanged for 6+ hours → Likely stalled, investigate