# Training Progress Check — Jul 10, 2026 Pattern

## Key Insight: Stale trainer_state.json Doesn't Mean Stalled Training

When checking training progress, `trainer_state.json` modification time can lag behind actual progress:

**Scenario Observed (Jul 10, 2026):**
- Process running 6+ hours (high CPU, R state)
- `trainer_state.json` in checkpoint-600 unmodified for 1+ hour
- No newer checkpoints created yet
- **But training WAS progressing** - process actively computing

**Why this happens:**
1. Trainer writes `trainer_state.json` only at save intervals (`save_steps=15`)
2. stdout can be buffered/redirected, causing log files to appear stale
3. Process working directory may differ from script location (`pwdx` shows `/home/agents/workspace`)

## Critical Addition: STOPPED State Detection (Jul 11, 2026)

Process can appear in `ps aux` but be in STOPPED state (`T` or `Tl`), meaning suspended not running.

**Detection:**
```bash
# Check process state (look for T in STAT column)
ps aux | grep train_altair_brain | grep -v grep | awk '{print $8}'

# Verify stopped state in /proc
cat /proc/$(pgrep -f train_altair_brain)/status | grep "^State:"
# Will show: State: T (stopped)

# Resume stopped process
kill -CONT $(pgrep -f train_altair_brain)
```

## Verification Pattern

```bash
# 1. Confirm process is alive AND running (not stopped)
ps -p $(pgrep -f train_altair_brain) -o pid,stat,%cpu,etime,cmd

# 2. Check I/O activity - should change if active
PID=$(pgrep -f train_altair_brain)
cat /proc/$PID/io && sleep 60 && cat /proc/$PID/io
# rchar/wchar values should increase

# 3. Parse step from redirected log (tqdm carriage returns hidden)
grep -oE "'loss': '[0-9.]*', 'step': '[0-9.]*'|[0-9]+/[0-9]+ \[[0-9:]*<[0-9:]*," train-resume-*.log | tail -3

# 4. Compare to DB if available
psql -d llm_trainer -c "SELECT metrics->>'step' FROM altair.training_runs ORDER BY id DESC LIMIT 1;" -t

# 5. Check for ANY trainer_state.json in checkpoint dirs
find ~/.hermes/profiles/altair/models/ -name "trainer_state.json" -mmin -120
```

## Expected Behavior for Current Run

- **Checkpoint-600** saved at step 600
- **Checkpoint-615** saved at step 615
- **Steps 616-630** completed (log shows step 631)
- **Checkpoint-630** is latest saved
- **Total steps**: 709 (training ~89% complete - 79 steps remaining)

## Interpretation Guide

| Signal | Meaning | Action |
|--------|---------|--------|
| Process R state + increasing I/O | Actively training | No action needed |
| Process T or Tl state | Stopped/suspended | `kill -CONT $PID` to resume |
| No process but checkpoint exists | Completed or crashed | Check step vs max_steps |
| Log steps advancing + I/O moving | Progressing despite stale files | Monitor, not concern |
| Log stagnant + I/O flat + T state | Truly stalled | Investigate or restart |