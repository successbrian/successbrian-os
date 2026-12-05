# Monitoring Training with --no_log_to_db Flag

## Key Insight

When `--no_log_to_db` is passed, the training script skips database logging callbacks. This means:
- **No progress updates in PostgreSQL**
- **trainer_state.json lives ONLY in checkpoint directories** (not in main output directory during active training)
- **Primary monitoring must be filesystem-based**

## Monitoring Pattern

### 1. Check Process Status
```bash
ps aux | grep train_altair_brain | grep -v grep
```

### 2. Check Log Files for Progress
```bash
# Find the active log file (most recently modified)
ls -lt ~/.hermes/profiles/altair/models/altair-brain-v1/train-*.log

# Check tokenizing progress (early phase)
grep -E "Tokenizing.*[0-9]+/[0-9]+" train-cpu.log | tail -5

# Check training progress  
grep -E "Loading weights.*[0-9]+/[0-9]+|it/s\." train-cpu.log | tail -5
```

### 3. Check trainer_state_backup.json (Updated During Training)
```bash
# This file may be updated as training progresses
stat checkpoint-585/trainer_state_backup.json | grep Modify

# Get current step
cat checkpoint-585/trainer_state.json | jq '.global_step'
cat checkpoint-585/trainer_state.json | jq '.log_history[-1].step'  # last logged step
```

### 4. Check for New Checkpoints
```bash
# Checkpoints only created after save_steps (default 15)
ls -d checkpoint-*/ | sort -t- -k2 -n | tail -5
```

## Observed Behavior (July 2026)

- `trainer_state.json` in checkpoints shows last step at ~585
- Log files show tokenization → model loading → training phases in sequence
- No `trainer_state.json` in main output directory until training completes
- Log percentages (`0/709`) may be stale - trust filesystem timestamps and trainer_state.json

## Stale Alert Detection Pattern (Jul 10, 2026)

When `--no_log_to_db` is used, monitoring systems like librarian checks may produce **false negatives**:

1. **Librarian alert** shows "Training process not running" at 06:55
2. **Actually running**: Process started at 06:05 (same day)
3. **Root cause**: Alert system raced with process start; check ran before process stabilized

**Detection pattern**:
- Compare librarian_alert timestamps with actual process start times
- Check log file mtime vs alert time: `stat train-resume-*.log` vs `stat librarian_alert.txt`
- If process is running but alert says "not running", the alert is stale

**Key insight**: When using `--no_log_to_db`, `trainer_state.json` lives ONLY in checkpoint directories, NOT in the model root. Monitoring must check checkpoint subdirectories, not just the model root.

**False Negative vs Stale: Critical Distinction (Jul 10, 2026)**

When librarian alerts say "Training process not running", classify the situation:

| Signal | False Negative (Healthy) | Stale/Hung (Problem) |
|--------|--------------------------|----------------------|
| Process status | Running (State R) | No process or defunct |
| Log mtime | Recent (minutes ago) | Old (>1 hour) |
| Checkpoint mtime | Hours old (slow CPU saves) | No new checkpoints >2x save_steps interval |
| Step progress | Advancing in watchdog/log | Frozen at same step |
| CPU usage | High (200%+) | Idle/0% or dead |

When training is running but alerts falsely trigger:
- Trust `ps aux` and log mtime over stale alerts
- Check watchdog log for step advancement confirmation
- The alert is stale, not training hung

**Verification steps**:
```bash
# 1. Check if process is actually running
ps aux | grep train_altair_brain | grep -v grep

# 2. Find active log file (most recent)
ls -lt ~/.hermes/profiles/altair/models/altair-brain-v1/train-*.log

# 3. Check log mtime vs alert mtime
stat train-resume-*.log | grep Modify
stat librarian_alert.txt | grep Modify

# 4. Check trainer_state.json in checkpoint (not root!)
cat checkpoint-585/trainer_state.json | jq '.global_step'
```

## GPU Training Pitfalls (ROCm/AMD Radeon 780M)

### Gemma 4 12B SIGSEGV on ROCm

**Observed**: GPU training loads model in ~5 minutes but crashes with SIGSEGV during or after first step. ROCm detects and opens `/dev/kfd` and `/dev/dri/renderD128` but compute fails.

**Root cause**: Gemma 4 12B Q8 quantization has known ROCm compatibility issues. The model loads but segmentation faults occur during tensor operations.

**Workaround**: Use CPU training with `--cpu` flag. Slower but stable. GPU SIGSEGV is nondeterministic - sometimes survives model load, sometimes crashes immediately.

Estimated time difference:
- GPU: 2-3 hours (if stable)
- CPU: 8-12 hours for remaining 124 steps

### Log File Buffering Issues

The `tee` command and Python stdout buffering prevent real-time log updates. The log may show stale output while training is actively progressing.

**Verification method**: Check filesystem for checkpoint updates and trainer_state.json changes rather than relying on log percentages.

### trainer_state.json mtime Lag (Jul 10, 2026)

During active training, `trainer_state.json` is only updated when checkpoints are saved (every 15 steps). The file mtime will lag behind actual progress shown in logs.

**Pattern observed:**
- Log showed step 599/709 (84% complete)
- `trainer_state.json` still showed step 586 (saved at checkpoint-585 creation)
- Process was actively running with high CPU usage

**Detection:**
```bash
# Check trainer_state.json mtime - may be stale during active training
stat checkpoint-*/trainer_state.json | grep Modify

# Check log mtime instead for recent activity
stat train-resume-*.log | grep Modify

# Trust log progress when process is running, but verify trainer_state.json catches up
# If trainer_state.json hasn't updated in >30min while process runs, it's just lagging
```

### Trust trainer_state.json, Not Log Progress

The log may show `0/709` or stale percentages. Always verify with:
```bash
# Check actual step recorded in checkpoint
cat checkpoint-585/trainer_state.json | jq '.global_step'
cat checkpoint-585/trainer_state.json | jq '.log_history[-1].step'  # last logged step
```

If the current process has been running for > checkpoint mtime but no new checkpoint appears, training is likely stalled or hung.