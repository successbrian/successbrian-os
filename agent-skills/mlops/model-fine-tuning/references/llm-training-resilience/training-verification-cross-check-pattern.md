# Training Verification Cross-Check Pattern - Jul 10, 2026

## When training_state.json Lies to You

The `/home/llm-training/training_state.json` file can be stale for multiple reasons:
- Written by a different training script than the one currently running
- Written before training started (stale alert)
- Written with `--no_log_to_db` flag which skips state updates

## Cross-Check Hierarchy for Training Progress

When state files disagree, check in this priority order:

```bash
# 1. Find the running process
ps aux | grep train_altair_brain | grep -v grep

# 2. Check process resources (alive + computing?)
ps -p PID -o pid,%cpu,rss,stat,etime

# 3. Find active log file (timestamp-named resume pattern)
ls -t ~/.hermes/profiles/altair/models/altair-brain-v1/train-resume-*.log | head -1

# 4. Extract latest step from log
grep -oE "[0-9]+/709 [0-9]+" train-resume-*.log | tail -1

# 5. Check trainer_state.json in latest checkpoint
cat ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-600/trainer_state.json | jq '.global_step'

# 6. Find latest checkpoint directory
ls -td ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-* | head -1
```

## Today's Findings (Jul 10, 2026)

- `training_state.json` shows step 599, timestamp 03:27:22
- Trainer process started 06:05:01 (5+ hours LATER)
- Log shows step 601 with 400%+ CPU usage
- Checkpoint-600 exists with trainer_state showing global_step=600
- **Conclusion**: training_state.json is stale; log + checkpoint + process are the truth

## Key Metric Combinations

| Signal | Meaning |
|--------|---------|
| CPU > 200%, RSS > 20GB, log progressing | Training is ACTIVE |
| CPU ~0%, RSS stable, no log movement | Training is STALLED or complete |
| Checkpoint advances, trainer_state mtime updates | Training is SAVING progress |
| Log progresses, trainer_state mtime stale | Normal for `--no_log_to_db` runs |

## Time-Based Discrepancy Detection

If `training_state.json` mtime < process start time, file is stale.

```bash
PROCESS_START=$(stat -c %Y /proc/$(pgrep -f train_altair_brain)/stat)
STATE_MTIME=$(stat -c %Y /home/llm-training/training_state.json)
# If STATE_MTIME < PROCESS_START, state file predates process (stale)
```

## Reporting Pattern

Report the truth, not just the file:
1. State file step AND its modification time
2. Process status (running/stopped), CPU%, elapsed time  
3. Latest checkpoint step AND its trainer_state.json step
4. Log tail with step progress
5. Discrepancy explanation when signals diverge