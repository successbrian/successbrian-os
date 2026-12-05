# Multi-Source Training Progress Check Pattern
## From Jul 10, 2026 Session

### The Pattern
When training process is running but state files appear stale:

```bash
# 1. Verify process exists (PRIMARY indicator)
ps aux | grep 'train_altair_brain' | grep -v grep | grep -q python3 && echo "RUNNING" || echo "STOPPED"

# 2. Get step from log file (most reliable when stdout redirected)
# Log uses tqdm format with \r carriage returns - grep extracts step
log_step=$(grep -oE '[0-9]+/[0-9]+' train-resume-*.log | tail -1 | cut -d'/' -f1)

# 3. Check checkpoint directories for latest saved state
ls -1d checkpoint-*/ | sort -V | tail -1  # Shows latest checkpoint

# 4. Read trainer_state.json from latest checkpoint
# Note: This may lag behind log step by save_steps interval
jq '.global_step' checkpoint-615/trainer_state.json

# 5. Cross-check elapsed time
ps -o etimes,cmd -p $(pgrep -f 'train_altair_brain')
```

### Verification Example (Jul 10, 2026)
```
$ ps aux | grep train_altair_brain | grep -v grep
success+  9007  443 30.4 43729588 28807148 ?   Rl   06:05 3126:00 python3 train_altair_brain.py...

$ grep -oE '[0-9]+/[0-9]+' train-resume-*.log | tail -1
615/709

$ ls checkpoint-*/ | sort -V | tail -2
checkpoint-600
checkpoint-615

$ jq '.global_step' checkpoint-615/trainer_state.json  
615

$ ps -o etimes -p 9007
ELAPSED
11:46:07
```

### Key Insight
When `--no_log_to_db` is active, `training_state.json` becomes stale. The log file's step counter is ground truth. Checkpoint trainer_state.json lags behind by save_steps (15). Process elapsed time confirms actual runtime.

### Common Mistakes to Avoid
1. **Don't trust state files alone** - they may be stale
2. **Don't assume no newer checkpoints** - check hidden directories
3. **Log file mtime can be hours old** while training progresses (tqdm uses \r)
4. **Process CPU might balloon** (400%+) but I/O stalls indicate slowing progress