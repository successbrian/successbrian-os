# Training Progress Check: Log Step Extraction When State Files Are Stale
## From Jul 10, 2026 Session

### Situation
When `--no_log_to_db` is active and training runs on CPU with exponential slowdown:

1. Process shows high CPU (400%+) and substantial RSS (25GB+) → **actively computing**
2. `trainer_state.json` may be **stale** (not updated, exists in checkpoint dirs only)
3. Log file uses tqdm format with `\r` carriage returns → **overwrites in place**
4. No stdout flush during individual steps → log file mtime stays old

### Detection Pattern

```bash
# 1. Process running with compute intensity (PRIMARY indicator)
ps aux | grep 'train_altair_brain' | grep -v grep
# Look for: Rl status (running, multi-threaded), 300-450% CPU, 25GB+ RSS

# 2. Extract current step from log (MOST RELIABLE for --no_log_to_db)
log_step=$(grep -oE '[0-9]+/[0-9]+ \[\s*[0-9]+:[0-9]+:[0-9]+' train-resume-*.log | tail -1 | grep -oE '[0-9]+/[0-9]+' | cut -d'/' -f1)
# Example output: 624/709 → step 624

# 3. Check checkpoint trainer_state.json (may lag by save_steps interval)
# trainer_state.json now lives IN CHECKPOINT DIRS, not output dir
ls -td checkpoint-*/ 2>/dev/null | head -1 | xargs -I{} cat {}/trainer_state.json | jq '.global_step'
# Example: 615 (lagging behind log step of 624)

# 4. Verify checkpoint mtimes
stat -c '%y' checkpoint-615/trainer_state.json  # Last save time

# 5. Check watchdog for historical context
tail -5 watchdog.log
# Format: [OK] Step 624/709 (88%), loss=0.5989, ~85 steps left
```

### Key Insights from Jul 10, 2026 Check

| Source | Step Value | Meaning |
|--------|------------|---------|
| Log file (stdout) | 624 | Actual current step (extracted via grep) |
| checkpoint-615/trainer_state.json | 600 (saved), 610 (last log entry) | Saved at step 615, last logged step 610 |
| Process elapsed | ~15 hours | Training started at 06:05 |
| Log mtime | 21:17 (when step 624 logged) | Time of last progress output |

**Observation:** Log step (624) > State global_step (615) = training progressing ahead of saved checkpoint. Checkpoint save happens every 15 steps (save_steps=15).

### False Negative Prevention

When librarian reports "Training process not running" but training IS running:

```bash
# DO NOT trust librarian alone
# Cross-check with direct process inspection

pgrep -f 'train_altair_brain' && echo "PROCESS EXISTS" || echo "NO PROCESS"

# If process exists but librarian alerts, likely cause:
# - State file stale due to --no_log_to_db
# - Librarian check happens between log_steps intervals
# - Wait until next log output (every 15 steps) before deciding process is stuck
```

### Summary

For `--no_log_to_db` CPU training:
1. Process existence + CPU/RSS = training alive
2. Log step extraction = ground truth progress  
3. Checkpoint trainer_state.json = last save point (may lag)
4. Watchdog log = historical verification
5. Never act on stale state file alone — always cross-check