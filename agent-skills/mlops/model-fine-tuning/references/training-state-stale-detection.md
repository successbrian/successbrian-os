# Training State Stale Detection (Jul 10, 2026)

## Observed Pattern

Training processes using `--no_log_to_db` do NOT update `/home/llm-training/training_state.json`. This file becomes stale when:

1. A different training script (e.g., resilient_train.py) previously updated it
2. Current script is `train_altair_brain.py --no_log_to_db` 
3. Log shows progress far ahead of state file timestamp

## Detection Commands

```bash
# 1. Check process command line
ps -p <pid> -o cmd=

# 2. If command contains "--no_log_to_db", IGNORE /home/llm-training/training_state.json

# 3. Get actual progress from log
LOG_STEP=$(grep -oE "[0-9]+/709" train-resume-*.log 2>/dev/null | tail -1 | cut -d/ -f1)
echo "Log step: $LOG_STEP"

# 4. Get checkpoint trainer_state.json
ls -d checkpoint-*/trainer_state.json | tail -1 | xargs cat 2>/dev/null | python3 -c "import json,sys; print('Checkpoint step:', json.load(sys.stdin)['global_step'])"

# 5. Verify checkpoint mtimes
ls -lat checkpoint-* | head -5
```

## Jul 10 Example

- Process: `train_altair_brain.py --cpu --no_log_to_db --resume_from .../checkpoint-585`
- `training_state.json` showed step 599 (timestamp 03:27:22) — **stale/unrelated**
- Log showed step 610/709 (timestamp 11:34+) — **actual progress**
- Checkpoint-600 created at 11:34 — **confirmed working**
- Checkpoint-615 created at 17:24 — **training continuing normally**

## Key Verification

When `--no_log_to_db` is in the command line, the training_state.json file is **irrelevant**. Trust:
1. Process runtime (`ps -p <pid> -o etime=`)
2. Log file mtime and step percentages  
3. Checkpoint directory mtimes and trainer_state.json