# Lock Contention Diagnosis & Clearance Verification

## Quick diagnosis
When pg_stat_activity shows many sessions waiting on Lock events:

1. Find the root blocker: session with oldest xact_start among those actively holding a lock (state != idle, wait_event_type = Lock).
2. Kill it: SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE wait_event_type = Lock ORDER BY xact_start ASC LIMIT 1;
3. Verify: SELECT COUNT(*) FROM pg_stat_activity WHERE wait_event_type = Lock; should return 0.

## Post-clearance check
After clearing locks, if the affected service (e.g. MSV enrichment) still shows 0 throughput:
- Check if workers need a service restart (lock release alone may not resume stuck workers)
- Check msv-enrichment-diagnostics state classification
- Verify service processes are actually consuming work (ps aux, not just systemd is-active)

## Common root cause: emptied WHERE clause
A WHERE id = id condition is always true (tautology) causing full table scan and indefinite lock hold. Check if a WHERE clause was accidentally deleted/emptied.
