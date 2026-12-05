# DB Connection Crash Pattern (Jun 27, 2026)

## Incident
Training crashed at step ~307 with psycopg2.OperationalError during DB progress logging callback. The training process continued running but DB updates stopped.

## Error Trace
```
psycopg2.OperationalError: server closed the connection unexpectedly
	This probably means the server terminated abnormally
	before or while processing the request.

[DB] Training run #23 marked failed: process exited unexpectedly
```

## Detection Pattern
When DB stops updating but process is still alive:

```bash
# Check if process running
ps aux | grep train_altair_brain | grep -v grep

# Verify actual progress via checkpoint (bypass DB)
ls -td models/altair-brain-v1/checkpoint-*/ | head -1
jq '.global_step, .log_history[-1].loss' models/altair-brain-v1/checkpoint-*/trainer_state.json
```

## Resolution Steps
1. Check latest checkpoint `trainer_state.json` for true step count
2. Verify DB entry is stale with `SELECT * FROM altair.training_runs ORDER BY id DESC LIMIT 1`
3. If checkpoint step > DB step, DB connection was lost mid-training
4. Process continues training - DB will sync on next successful callback or resume

## DB Query Pattern
```sql
SELECT id, notes, metrics FROM altair.training_runs ORDER BY id DESC LIMIT 3;
-- Check step vs DB recorded metrics
-- Status shows "running" even if DB stopped updating
```

## Prevention
- Add connection retry logic in DB callback
- Verify DB connectivity before training start
- Monitor both DB AND filesystem for progress verification