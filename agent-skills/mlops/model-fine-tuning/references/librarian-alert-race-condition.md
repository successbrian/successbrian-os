# Librarian Alert Race Condition (Jul 10, 2026)

## Pattern

When a training process starts shortly before a librarian check runs, the check may produce **false negatives** — reporting "Training process not running" when the process actually started seconds earlier.

## Observed Incident

- **06:05**: Training process started (PID 9007)
- **06:55**: Librarian check ran, alerted "Training process not running"
- **Reality**: Process was running for 50 minutes already

## Root Cause

The librarian check queries for training status and checks for process existence. If the check runs in the same minute as process start, the detection can race.

## Detection & Mitigation

### Verification Steps

```bash
# 1. Cross-check process start time vs alert time
ps -p <pid> -o lstart,etime,cmd --no-headers
stat librarian_alert.txt | grep Modify

# 2. Check log file mtime for actual progress
ls -lt train-*.log | head -1

# 3. Verify trainer_state.json exists in checkpoint (not root!)
ls -la checkpoint-*/trainer_state.json | tail -1

# 4. Cross-check step count
cat checkpoint-585/trainer_state.json | jq '.global_step'
grep "step [0-9]/709" train-resume-*.log | tail -1
```

### Alert Timestamp Alignment

When using `no_log_to_db`, timestamps are critical:

- Log file mtime: `2026-07-10 08:33` (last progress written)
- librarian_alert.txt mtime: `2026-07-10 06:55` (alert generated)
- Process start: `2026-07-10 06:05` (from ps)

If the log mtime is AFTER the alert mtime, the alert was generated before training stabilized.

### False Negative Indicators

| Alert Says | Reality Check | Actual Status |\n|------------|---------------|---------------|\n| Not running | Process found | False negative |\n| Not running | No process | Actually stopped |\n| Not running | Log mtime > alert mtime | Race condition |\n| Not running | trainer_state.json exists | Likely race condition |\n\n## Recommendation

Always cross-check alert times with process timestamps when `--no_log_to_db` is used, since there's no DB progress to verify against.