# Training Investigation: 2026-06-22 (Missing Checkpoint Diagnosis)

## Problem
Training process advancing (step 102) but no checkpoint-105 appearing despite `save_steps=15` and `save_total_limit=2`.

## Investigation Process

### 1. Verify Process is Running
```bash
ps -p 2907 -o pid,stat,etime,time
# PID STAT     ELAPSED     TIME
# 2907 Rl      02:09:56 12:28:05
# High CPU usage confirms active training
```

### 2. Check Training Progress
```sql
SELECT metrics->>'step', metrics->>'elapsed_hours', metrics->>'status' 
FROM altair.training_runs WHERE id = 21;
-- Returns: step=102, elapsed=2.28 hours, status=running
```

### 3. Check Disk Space
```bash
df -h /home/successbrian  # 823G available - not storage issue
```

### 4. Check Process File Descriptors
```bash
ls -la /proc/2907/fd/
# stdout/stderr -> pipe:[...] (not connected to terminal, piped elsewhere)
# No open files to altair-brain-v1 directory during active training
```

## Root Cause Analysis

### Key Finding: save_total_limit=2 Behavior
The configuration `save_total_limit=2` with `save_steps=15` means:
- Only 2 checkpoints are kept at any time (the 2 most recent)
- When checkpoint-105 would be created:
  - checkpoint-105 is created
  - checkpoint-75 gets DELETED (oldest)
  - Only checkpoint-90 and checkpoint-105 remain

The training was RESUMING from checkpoint-90 (old), so the new run needs to reach step 105 to trigger the first checkpoint save of this session.

### Expected Timeline
- Run #21 started Jun 22 09:46:57
- Step 102 reached by 12:17
- Step 105 expected ~30-45 min after step 102
- checkpoint-105 should appear then (deleting checkpoint-75)

## Verification Commands
```bash
# Monitor step progression
psql -d llm_trainer -c "SELECT metrics->>'step' FROM altair.training_runs WHERE id = 21;"

# Check for new checkpoint
ls -la ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*

# Check process still alive
ps -p 2907

# View training log (if redirected)
tail -f ~/.hermes/profiles/altair/logs/*.log
```

## Lesson: Multiple Evidence Sources
When investigating training progress, check:
1. Database progress (real-time step/epoch)
2. Filesystem checkpoints (actual saved state)
3. Process state (CPU/memory usage)
4. Log files (any redirection points)