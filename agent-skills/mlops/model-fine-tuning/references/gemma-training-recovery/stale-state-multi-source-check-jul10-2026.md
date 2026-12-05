# Stale State Detection: Multi-Source Cross-Check Pattern (Jul 10, 2026)

## Problem
When `--no_log_to_db` is set, `/home/llm-training/training_state.json` becomes completely stale while training continues. It retains old data from previous runs but is NOT updated during active training. This causes:
1. False negatives in progress tracking
2. Incorrect librarian alerts about "training not running"
3. Confusion about actual step count

## Detection Pattern

### Signal Contradiction (Observed Jul 10, 2026):
```
/home/llm-training/training_state.json:
  step: 599          ← STALE (last updated Jul 10 03:27)
  
checkpoint-585/trainer_state.json:
  global_step: 586    ← Resume point
  
checkpoint-600/trainer_state.json:
  global_step: 600    ← Saved checkpoint (Jul 10 11:34)
  
Log shows:
  step 603/709        ← ACTUAL CURRENT PROGRESS
  
Process (PID 9007):
  Running: YES
  CPU: 434%
  Memory: 25GB RSS
  Elapsed: 6h 38m
```

### Resolution Hierarchy (Check in Order):

1. **Process existence first** - `ps aux | grep train_altair_brain`
   - If process missing → training stopped or crashed
   - If process alive → check resources

2. **Process resources** - Use CPU/Memory as reality check
   - CPU > 200% + Memory > 20GB = Active computation
   - CPU < 5% + Memory stable = Idle/stuck

3. **Log file for step** - Timestamp-named logs show real progress
   - `grep -oE "[0-9]+/709" train-resume-*.log | tail -1`
   - Log mtime should be recent (within minutes)

4. **Checkpoint state** - `checkpoint-N/trainer_state.json`
   - Shows last **saved** checkpoint, not current step
   - May lag behind actual progress by save_steps (15)

5. **State file last** - `/home/llm-training/training_state.json`
   - Only trust if mtime is recent (< 1 hour)
   - Ignored completely when `--no_log_to_db` set

## Key Insight
When `--no_log_to_db` is set, the trainer callback that writes to `training_state.json` is DISABLED. The file retains whatever state it had when training started. To get actual progress:
1. Check process health (ps)
2. Check log file step count
3. Compare log step to checkpoint step to confirm forward progress

## Command Sequence
```bash
# Quick verification when training_state.json appears stale
PID=$(pgrep -f train_altair_brain | head -1)
if [ -n "$PID" ]; then
    # Process alive - check resources
    ps -p $PID -o pid,%cpu,rss,stat,etime
    
    # Check log for actual step
    tail -5 ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log | grep "[0-9]/709"
fi
```

## Librarian Alert Cross-Check
Always verify process status BEFORE trusting "training not running" alerts. False positives are common when `--no_log_to_db` prevents state file updates.