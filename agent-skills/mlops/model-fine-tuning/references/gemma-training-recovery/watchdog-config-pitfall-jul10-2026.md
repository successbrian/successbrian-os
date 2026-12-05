# Watchdog Script Configuration Pitfall
## When Monitoring Script Looks for Wrong Process Name

### Problem Observed (Jul 10, 2026)
Training was actively running but `librarian_check` reported:
```
[TRAINING] Training process not running! Check crash cause and restart.
```

**Root Cause:** The `training_watchdog.py` script was configured to look for `resilient_train.py` but the actual process was `train_altair_brain.py`.

### Detection Pattern
```bash
# Check what the watchdog is actually looking for
grep 'SCRIPT_NAME' /path/to/training_watchdog.py

# Verify actual running process
ps aux | grep train_altair_brain | grep -v grep | grep python3

# Run watchdog to see its output
python3 /path/to/training_watchdog.py
```

### Fix Steps
1. Update `SCRIPT_NAME` to match actual training script
2. Ensure log path is correct (model dir vs training dir)
3. Re-run watchdog to confirm detection
4. Update any stale alerts

### Prevention
- Always verify watchdog script matches training script name
- Use consistent naming across wrapper, training script, and watchdog
- Check watchdog output before trusting alerts