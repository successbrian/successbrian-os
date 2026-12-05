# Resumed Training Log Discovery Pattern (Jul 10, 2026)

## Problem
When training resumes from a checkpoint, the trainer creates timestamp-named log files that don't follow the expected naming convention. This makes log discovery and progress monitoring harder than it should be.

## Log File Naming Pattern
The training script creates logs with format: `train-resume-YYYYMMDD-HHMMSS.log`

```bash
# Example log files found during Jul 10 monitoring:
train-resume-20260710-060501.log   # Active log
train-final.log              # Previous run
train-fresh.log
train-gpu-fresh.log
train-overnight.log
cpu-train.log
test-train2.log
```

## Log Discovery Strategy
1. **Sort by modification time** to find active log:
   ```bash
   ls -lt *.log | grep resume | head -1
   ```

2. **Correlate log to process** - the timestamp near the process start time indicates the correct log:
   ```bash
   # Process started at 06:05, log train-resume-20260710-060501.log matches
   ps -p PID -o lstart=  # Linux: start time
   ```

3. **Verify progress in log** - look for:
   - `STARTING TRAINING` marker
   - Current step count: `83%|████████▎ | 588/709 [48:15<11:41, 5.80s/it]`
   - The `Loading weights` and `Model loaded in X.Ys` lines for initialization confirmation

## Verification During Stealth Period
During the 30-45 minute initialization window on CPU training:
- **Check process health**: `ps -p PID -o pid,%cpu,etime,stat` (expect 29-30% CPU on 16-core)
- **Check log for tokenizer/model loading**: Look for "Tokenizing" and "Loading weights" progress
- **State file location**: trainer_state.json stays in checkpoint directory, NOT in OUTPUT_DIR root
- **State file updates**: May lag significantly behind actual step count — trust the log file during stealth period

## Pitfall: Stale Librarian Alerts
The librarian may report "training not running" while training is actually active. This happens because:
1. Librarian runs on a schedule (every few hours)
2. Training process was recently restarted
3. Alert file is not updated in real-time

**Detection**: Always verify with `ps aux | grep train_altair_brain | grep -v grep` before trusting alerts.