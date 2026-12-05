# Stale Alerts and State File Mismatch Pattern (Jul 10, 2026)

## When training_state.json Lies

When training script runs with `--no_log_to_db` flag, the `training_state.json` file is NOT updated during training. It retains stale data from previous runs, creating a false picture of progress.

### Detection

```bash
# Check if process is actually running
ps aux | grep train_altair_brain | grep -v grep

# Check process resources - high CPU indicates active training
ps -p PID -o %cpu,rss,stat --no-headers
# Expected: 300%+ CPU, 25GB+ RSS, status 'R' (running)

# Check I/O activity - read_bytes growing indicates model work
cat /proc/PID/io | grep read_bytes

# If all show active training but training_state.json is stale, 
# the state file is outdated, not the training
```

### Session Example (Jul 10, 2026)

- `training_state.json`: step 599, timestamp 03:27:22 (from prior run)
- Process PID 9007: Running since 06:05:00, 410% CPU, 26GB RSS
- `/proc/9007/io`: read_bytes = 73GB (model actively loading/working)
- `librarian_alert.txt`: "Training process not running!" (alert sent 06:55)
- **Reality**: Training WAS running, librarian alert was stale by hours

### Key Insight

When `--no_log_to_db` is set:
1. training_state.json is NOT updated during training
2. Only stdout/stderr logs show real progress
3. Process resource monitoring (CPU, RSS, I/O) is the only reliable indicator
4. Librarian alerts must cross-check with actual process status before trust

### Verification Script

```bash
# Quick staleness check
PID=$(pgrep -f "train_altair_brain" | head -1)
if [ -n "$PID" ]; then
    echo "Process running: $PID ($(ps -p $PID -o %cpu,rss --no-headers))"
    STATE_STEP=$(jq -r '.step' /home/llm-training/training_state.json 2>/dev/null || echo "unknown")
    echo "State file step: $STATE_STEP (may be stale)"
else
    echo "No training process found - alert is accurate"
fi
```

## When Librarian Alerts Are Stale

The librarian runs periodically (every hour) and checks training status. Between runs:

1. Training may have restarted (new PID)
2. Training may have resumed with fresh flags (`--no_log_to_db`)
3. State file timestamps lag behind reality

### Fix

Add `--no_log_to_db` verification to librarian check:

```python
# In librarian_check.py or similar:
if process_running and ("no_log_to_db" in cmdline):
    # State file will be stale - use process stats instead
    if rss_mb > 20000 and cpu_pct > 100:
        status = "running (no_state_updates)"
```