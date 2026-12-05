# False Negative Monitoring Bug (Jul 11, 2026)

## Issue

The `librarian_check.py` monitoring script produces **false negative alerts** claiming "Training process not running!" when training is actually active.

## Root Cause

Monitoring pattern mismatch:
- **librarian_check.py checks:** `pgrep -f "python3.*resilient_train"`
- **Actual training script:** `python3 /home/successbrian/.hermes/profiles/altair/scripts/train_altair_brain.py`

The pattern `resilient_train` does NOT match `train_altair_brain`, causing alerts to trigger despite active training.

## Detection Pattern

```bash
# Check what monitoring script is looking for
grep "pgrep.*train" ~/.hermes/profiles/altair/scripts/librarian_check.py

# Check what's actually running
ps aux | grep train_altair_brain | grep -v grep | awk '{print $11}'

# If patterns don't match, alert is unreliable
```

## Fix

Update monitoring in `librarian_check.py`:
```python
# OLD (broken)
training_alive = subprocess.run(
    ["pgrep", "-f", "python3.*resilient_train"],
    ...
)

# NEW (correct)  
training_alive = subprocess.run(
    ["pgrep", "-f", "train_altair_brain"],
    ...
)
```

## Key Lesson

Always verify monitoring patterns match actual script names. A process in `ps aux` output doesn't mean the monitoring system sees it correctly.