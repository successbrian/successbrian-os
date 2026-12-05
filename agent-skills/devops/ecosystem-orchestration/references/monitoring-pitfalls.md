# Monitoring System Pitfalls

Common failures in Python monitoring scripts and how to avoid them.

## Datetime Timezone Mismatches

**Problem:** Saving timestamps with `datetime.now().isoformat()` then comparing with `datetime.fromisoformat()` causes:
```
TypeError: can't subtract offset-naive and offset-aware datetimes
```

**Solution:** Always strip timezone info when loading state files:
```python
last_sweep = state.get("last_sweep")
sweep_due = not last_sweep or (now - datetime.fromisoformat(last_sweep).replace(tzinfo=None)).days >= 1
```

Or use timezone-aware throughout:
```python
now = datetime.now(timezone.utc)
state["last_sweep"] = now.isoformat()
```

## Process Name Drift After Crashes

**Problem:** Recovery scripts rename processes (train_altair_brain.py → resilient_train.py). Old monitoring checks miss the actual running process.

**Solution:** Verify the actual running process, not the expected one:
```python
# Wrong - looks for old process name
training_alive = subprocess.run(["pgrep", "-f", "train_altair_brain"], ...)

# Right - checks actual running process
training_alive = subprocess.run(["pgrep", "-f", "resilient_train"], ...)
```

Always check with `ps aux | grep python3` after crash/recovery to see what's actually running.

## Timeout Too Short for Subprocess Calls

**Problem:** Critical health scripts timeout before completing, causing silent failures in cron.

**Solution:** Set generous timeouts (60s+) for scripts with database queries or subprocess calls:
```python
# Wrong - 15s not enough for DB queries
subprocess.run(["python3", "track_accomplishments.py"], timeout=15)

# Right - 60s handles DB latency
subprocess.run(["python3", "track_accomplishments.py"], timeout=60)
```

## Log Path Changes During Recovery

**Problem:** Scripts hardcode old log paths that don't match recovery locations.

**Solution:** After any recovery/restart, verify log paths:
```python
# Old (wrong)
log_path = "~/.hermes/profiles/altair/models/altair-brain-v1/train.log"

# New (correct)
log_path = "/home/llm-training/logs/resume_final.log"
```

Check `/home/llm-training/logs/` after training restarts for current file locations.