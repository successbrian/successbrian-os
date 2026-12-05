# Steps Ahead of Checkpoint Pattern (Jul 10, 2026)

## Observed Behavior
When training runs with `save_steps=15`, the process can be 5-15 steps ahead of the latest saved checkpoint before the next checkpoint appears.

**Jul 10 Scenario:**
- Log file shows `Step 616/709` and `Step 617/709` completed
- Latest checkpoint is `checkpoint-615` with `trainer_state.json` showing step 615
- Process actively computing (high CPU, R state in ps output)
- No checkpoint-630 exists yet (next would be at step 630)

## Detection Commands

```bash
# 1. Check actual step in redirected log (carriage returns hidden)
grep -oE "'loss': '[0-9.]+', 'step': '[0-9.]+'" train-resume-*.log | tail -1

# 2. Parse step numbers from tqdm output in log
grep -oE "[0-9]+/[0-9]+.*steps?" train-resume-*.log | tail -3

# 3. Current step in latest checkpoint
jq '.global_step' ~/.hermes/profiles/altair/models/*/checkpoint-*/trainer_state.json

# 4. Verify process is still running
ps aux | grep train_altair_brain | grep -v grep | grep -q python && echo "Running" || echo "Stopped"
```

## Interpreting the Gap

| Gap Size | Meaning | Action |
|----------|---------|--------|
| 0-2 steps ahead | Normal, within save interval | No action needed |
| 3-5 steps ahead | Training progressing normally | Monitor, no concern |
| 6-15 steps ahead | Still progressing, but watch | Check I/O activity |
| 15+ steps ahead | Stalled or about to checkpoint | Wait or check for errors |

## Key Insight

A `trainer_state.json` that hasn't updated in 30-60 minutes **does not indicate stalled training** if:
1. Process shows high CPU in `ps aux`
2. Log file shows recent step numbers (grep for `[0-9]+/[0-9]+`)
3. `/proc/$PID/io` shows changing rchar/wchar values

The step writes to stdout are buffered and the state file only flushes at checkpoint saves.