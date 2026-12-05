# PostgreSQL Crash Recovery During CPU Training

## Observed Pattern (June 26, 2026)

Training run #23 crashed at step 307 with:
```
psycopg2.OperationalError: server closed the connection unexpectedly
This probably means the server terminated abnormally before or while processing the request
```

The crash occurred in `on_step_end` callback when querying PostgreSQL.

## Recovery Mechanism

1. **AtExit Handler Triggered**: `db_log_failed("process exited unexpectedly")` fired automatically
2. **Process Restarted**: New training run #27 started immediately  
3. **Checkpoint Resume**: Script resumed from `checkpoint-300` (step 300 was saved)
4. **DB Progress Continued**: Run #27 shows step 385, epoch 0.54, 35 hours elapsed

## Key Observations

- The `RESUME_FROM = f"{OUTPUT_DIR}/checkpoint-300"` path in the script must match the last saved checkpoint
- `save_steps=15` in training args determines checkpoint frequency (every 15 optimizer steps)
- PostgreSQL crash doesn't corrupt model weights - only the DB logging connection
- The `atexit.register()` pattern catches unclean exits without additional code

## Verification Commands

```sql
-- Check latest training status
SELECT id, metrics->>'step', metrics->>'loss', metrics->>'status'
FROM altair.training_runs
ORDER BY id DESC LIMIT 5;

-- Verify checkpoint exists
ls -la ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-375/
```

## Process Monitoring

```bash
# Verify training is actually running
ps aux | grep train_altair_brain | head -3

# Check for high CPU usage (should be 400%+ on 4+ cores)
pgrep -f "train_altair" -a | xargs -I{} ps -p {} -o pid,%cpu,%mem,stat

# Decode pipe-stall progress from log
cat -v train.log | tr '\r' '\n' | grep '/N' | tail -3
```

## Prevention Notes

1. PostgreSQL crash during high CPU load is possible - treat DB logging as best-effort
2. Process monitoring via `ps` + DB progress should be combined for accurate status
3. The atexit handler ensures "failed" status even if Python dies uncleanly
4. Checkpoint resume works automatically - no manual intervention needed