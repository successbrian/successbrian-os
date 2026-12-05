# False Positive Librarian Alerts Pattern (Jul 10, 2026)

## Observed Behavior
Librarian alert triggered at 06:55 claiming "Training process not running!" while training was actively computing.

## Process Evidence
```
PID %CPU     ELAPSED STAT   RSS
9007  409    01:29:46 Rl   26196480

STARTED: Fri Jul 10 06:05:00 2026
Log progress: 589/709 steps (83%)
Runtime: 1h 29m
```

## Resource Signature for Active CPU Training
- **CPU:** 300-400% (16 cores fully utilized)
- **RSS:** 25-26GB (model loaded into memory)
- **STAT:** R (running) or Sl (interruptible sleep)
- **Log freshness:** Shows step progress beyond resume point

## Why Stale/False Positives Occur
1. `--no_log_to_db` prevents state file updates
2. Alert checker trusts stale `training_state.json` mtime
3. No process resource verification in alert logic

## Resolution
Training confirmed active via `ps` + log inspection. No action needed - alert was false positive.