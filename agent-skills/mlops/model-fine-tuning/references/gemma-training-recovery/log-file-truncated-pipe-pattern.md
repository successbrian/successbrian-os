# Log File Truncated by Pipe — Training Progress Invisible in Log File

## Observed (Jul 11, 2026)

Training process PID 9007 has been running for **22+ hours** (since Jul 10 06:01 UTC),
but `train-resume-20260710-060501.log` contains **only 41 lines** — the initialization
preamble (loading data, tokenizer, model, LoRA config). **No training progress lines.**

The **watchdog log** (`watchdog.log`) independently tracks step progression:
```
2026-07-10 23:40:28 [OK] Step 631/709 (89%), loss=0.4315
2026-07-11 01:50:31 [OK] Step 632/709 (89%), loss=0.4315
2026-07-11 02:20:32 [OK] Step 633/709 (89%), loss=0.4315
...
2026-07-11 04:40:38 [OK] Step 640/709 (90%), loss=0.366
```

The process is alive and progressing, but **the log file is not being appended to**.

## Root Cause

The training process's stdout/stderr is being redirected through a **parent process pipe**
(probably the bash wrapper or cron job) that captures the output but does **not append
it to the log file**. The redirected output goes to a buffer or separate file descriptor,
not to `train-resume-*.log`.

The shell redirection pattern:
```bash
# Likely how it was started — stdout goes to pipe, log never updates:
python3 script.py 2>&1 | ...   # pipe to another process
# vs the simpler pattern that DOES write to log:
python3 script.py > train-resume.log 2>&1 &
```

## Detection

```bash
# Check log file line count — if <50 lines for >1 hour of training, suspect pipe:
wc -l train-resume-*.log
# Output: 41 train-resume-20260710-060501.log
# Means: only init preamble, NO progress lines

# Cross-check with watchdog log (always reliable):
tail -5 watchdog.log
```

## Verification Method When Log File Is Truncated

Use three sources independently:

| Source | What to Check | Reliable? |
|--------|---------------|-----------|
| `ps aux \| grep train_altair_brain` | Process exists, CPU%, RSS | **PRIMARY** — process with 300%+ CPU, 25GB+ RSS = alive |
| `watchdog.log` | Step progression over time | **SECONDARY** — records each observed step |
| `checkpoint-N/trainer_state.json` | Last saved step | **TERTIARY** — may lag by 15+ steps |
| `train-resume-*.log` line count + grep | Step extraction | **NOT RELIABLE** — may be truncated to init lines |

## Action

- **Do NOT restart training** just because the log file shows no progress
- Use `ps aux` + watchdog log as the ground truth
- Log file being short is a **display/redirection issue**, not a training issue
- To fix future runs: ensure start command uses `>` redirection instead of pipe
