# Training Status Verification Procedure

## Query PostgreSQL (Primary Method)

**Check filesystem checkpoints (primary location):**

```bash
ls -d ~/.hermes/profiles/<profile>/models/<model-version>/checkpoint-* | wc -l
```

**Note:** Database progress (via `on_step_end` callback) updates every step; filesystem checkpoints save every 15 steps. DB step may be ahead of latest checkpoint directory.

**Check secondary checkpoint locations (resilient training):**

Some training scripts use `/home/llm-training/models/<model-version>/` to avoid profile-specific path issues or for CPU-resilient training that skips DB callbacks:

```bash
ls -d /home/llm-training/models/altair-brain-resilient/checkpoint-* 2>/dev/null | sort -V
```

**Verify no active training process:**

```bash
# Check for any training processes
ps aux | grep -E "train.*altair|train.*brain|resilient_train" | grep -v grep

# Check specific log file mtimes to detect hung processes
ls -lat /home/llm-training/logs/cpu_train_*.log 2>/dev/null | head -5
```

When logs show training stuck at low step counts (e.g., step 590-598) with no checkpoint creation, the process likely crashed or stalled.

See `references/training-status-check.md` for the full verification procedure.
python3 -c "import json; d=json.load(open('checkpoint-*/trainer_state.json')); print(d['global_step'])"
```

## Verify Process Status

```bash
ps -p <pid> -o pid,etime,cmd --no-headers 2>/dev/null
```

## Format Expected Output

`step X of Y, loss Z, elapsed A hours, checkpoints: N found`

- X = current step from DB or trainer_state.json
- Y = max_steps from training config (typically 709 for 1 epoch with ~2,834 examples on 1536-token seq length)
- Z = loss value (round to 6 decimal places)
- A = elapsed_hours from DB metrics
- N = count of checkpoint directories

## Database vs Filesystem Timing

Database progress (via `on_step_end` callback) updates every step; filesystem checkpoints save every 15 steps (`save_steps=15`). The DB step may be ahead of the latest checkpoint directory.