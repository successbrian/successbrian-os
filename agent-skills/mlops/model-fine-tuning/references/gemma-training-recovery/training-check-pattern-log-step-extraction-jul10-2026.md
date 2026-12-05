# Training Check Pattern: Log Step Extraction (Jul 10, 2026)

## Key Finding

When `--no_log_to_db` is active, `training_state.json` becomes **stale immediately** upon process start and reflects the step at invocation time, not current progress.

## Stale Alert Pattern Observed

On Jul 10, 2026, librarian alerts reported "Training process not running" but the process PID 9007 was actively running with:
- CPU: 31% (14:22:35 elapsed)
- RSS: 29GB
- Status: 'Rl' (running, lock wait)
- Log showed step 622/709 (87.7% progress)

The false positive occurred because the check relied on stale state files rather than active process verification.

## Recommended Multi-Source Verification Order

**Priority for --no_log_to_db mode:**

1. **Process existence** (`ps aux | grep train_altair_brain | grep -v grep`) - PRIMARY indicator
2. **Log step extraction** - Most reliable for actual progress
   ```bash
   grep -oE '[0-9]+/[0-9]+' train-resume-*.log | tail -1 | cut -d'/' -f1
   ```
3. **Checkpoint directory presence** - Confirms saved state
   ```bash
   ls -td checkpoint-*/ | head -1
   ```

## State File Staleness Detection

If `training_state.json` hasn't updated in >1 hour while process shows:
- High CPU (>300%)
- High RSS (>25GB)
- Multiple threads (>20)

Then the state file is stale and should be ignored in favor of log-based progress.

## Cross-Check Before Restarting

When librarian or any check reports training stopped:
1. Verify with `ps aux` first
2. Check `VmRSS` and CPU in `/proc/PID/status`
3. Only restart if ALL indicators confirm stopped

A running process with 25GB+ RSS and 20+ threads is active, regardless of state file staleness.