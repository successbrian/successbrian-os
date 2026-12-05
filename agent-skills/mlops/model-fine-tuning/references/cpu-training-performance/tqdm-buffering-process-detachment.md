# Training Process Monitoring — tqdm Buffering & Process Detachment

Lessons from Jul 4, 2026 session: restarted Gemma 4 12B training on K11-Alpha, encountered log visibility and process management issues.

## tqdm `\r` Buffering in Redirected Log Files

**Symptom:** `tail -f train.log` shows "0/709 [00:00<?, ?it/s]" forever. File mtime doesn't update. Training IS running (high CPU, growing RSS).

**Root cause:** tqdm writes progress bars with `\r` (carriage return), overwriting the same byte position in the file. No `\n` means no buffer flush and no file position advancement.

**Verification methods (in priority order):**

| Method | Command | Reliability |
|--------|---------|-------------|
| DB polling | `psql -d llm_trainer -c "SELECT metrics->>'step' FROM altair.training_runs..."` | Best (if DB is up) |
| CPU time | `ps -o time,pcpu -p PID` | Growing = active |
| Process state | `cat /proc/PID/status \| grep State` | R = running |
| Memory growth | `cat /proc/PID/status \| grep VmRSS` | Growing past base model = training |
| Wait for log flush | Wait for `logging_steps` interval | `\n` lines flush normally |
| Strace write calls | `strace -p PID -e trace=write 2>&1 \| head` | Confirms writes happening |

**Fixes tried:**
- `PYTHONUNBUFFERED=1 python3 -u` — helps line buffering but doesn't solve `\\r` position overwrite
- DB polling — most reliable for progress tracking
- **Watchdog log parsing (Jul 11)** — the `watchdog.log` script correctly reads `\r`-updated content from the same log file and is the most reliable live probe. See `references/watchdog-as-primary-live-probe-jul11.md`.

## Process Detachment from hermes terminal

**Symptom:** Process launched with `terminal(background=true)` survives but parent becomes zombie after hermes session ends.

**Root cause:** The hermes terminal tool launches a bash parent that can exit, leaving the Python child as a zombie.

**Fix:** Use a `setsid` wrapper script:

```bash
#!/bin/bash
# start_training.sh — fully detach from terminal
cd /home/successbrian/.hermes/profiles/altair
export PYTHONUNBUFFERED=1
export CUDA_VISIBLE_DEVICES=""
exec python3 -u scripts/train_altair_brain.py >> models/altair-brain-v1/train.log 2>&1
```

Launch with: `setsid /path/to/start_training.sh &`

Key: `exec python3` replaces the bash process, so there's no intermediate shell surviving. `setsid` creates a new session, fully decoupling from the terminal.

**Verification:**
```bash
pgrep -f train_altair          # Find PID
cat /proc/PID/status | grep State  # Should be R (running), not Z (zombie)
cat /proc/PID/status | grep VmRSS  # Should be growing or stable, not 0
```

## GPU Device Detection on CPU-Only Runs

The process may open `/dev/kfd` and `/dev/dri/renderD128` (AMD GPU devices) even with `CUDA_VISIBLE_DEVICES=""`. This doesn't mean GPU training is happening — PyTorch probes available devices but respects the env var. Check `/proc/PID/fd/` to see which device files are actually open.
