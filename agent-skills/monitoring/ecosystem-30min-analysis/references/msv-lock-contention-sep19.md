# MSV Enrichment Lock Contention — Sep 19 2026

## Incident: 16+ UPDATE queries on people.people lock-blocked 50-66+ min

**Detected**: Sep 19 05:22 CDT during :30 ecosystem analysis
**Status**: unresolved — Brian decision pending (priority=1)

### What happened
- 16 concurrent UPDATE queries on `people.people` all waiting for tuple-level locks
- All queries: `UPDATE people.people SET msv_result='found', status='enriched', extra_data=COALESCE(extra_data, '{}'::jsonb) || '{"msv_phones":[...], "msv_addresses":[...]}'`
- PIDs: 15853, 6906, 51275, 44147, 7921, 3337, 19283, 2417, 50302, 3694, 43885, 50952, 43060, 43560, 51025, 15359
- Duration: 50-66 minutes, still running
- One additional query (PID 17185) updating `primary_email` from `people.emails` — stuck 4h38m

### Root cause
Concurrent MSV enrichment workers (qwen2.5:7b, Ollama, etc.) writing phone/address arrays to the same people rows simultaneously. Row-level locking on bulk JSONB updates creates queue chains.

### Decision needed
Terminate stuck queries (risk: corrupting mid-enrichment JSONB) or let batch ride (risk: pipeline stalled indefinitely).

### Detection SQL
SELECT pid, now() - query_start AS duration, left(query, 80) FROM pg_stat_activity WHERE state = 'active' AND wait_event_type IS NOT NULL AND query LIKE '%people.people%';
