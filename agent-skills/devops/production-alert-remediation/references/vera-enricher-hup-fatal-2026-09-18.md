# vera_enricher: HUP is FATAL (Sep 18 2026)

## Problem
Sending SIGHUP (e.g. `pkill -HUP -f vera_enricher.py` or `systemctl reload vera_enricher`) to `vera_enricher.py` **crashes the process** rather than gracefully reloading configuration.

## Safe Restart Methods
- `systemctl restart vera_enricher.service` — full stop+start (safe)
- `systemctl stop vera_enricher.service` → wait → `systemctl start vera_enricher.service` (safe)

## Unsafe Methods
- `pkill -HUP -f vera_enricher.py` — **FAILS, kills the process**
- `systemctl reload vera_enricher.service` — may not exist, but if it sends HUP, **FAILS**
- `kill -HUP <pid>` — **FAILS, kills the process**

## Post-Restart Requirements
1. **Wait 5 minutes** before attempting another restart — immediate re-restarts can fail while the process is still cleaning up.
2. **Verify via live DB query**, not dry-run/empty-gate heuristic. Example:
   ```sql
   SELECT COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';
   ```
   Then check if the service has processed tasks (look at vera_enricher logs for processed counts).

## Why This Matters
The standard production alert remediation pattern for Python worker processes is `pkill -HUP -f <worker_script_name>` — documented as safe for "most Python daemons." vera_enricher is a notable exception. If a production alert fires for vera_enricher and the auto-fix tries `pkill -HUP`, it will kill the worker instead of restarting it, creating a gap in enrichment pipeline processing.

## Detection
If vera_enricher is down and you see it in a crash state, check whether HUP was attempted:
```bash
journalctl -u vera_enricher.service --since "1 hour ago" | grep -i "hangup\|signal\|crash\|fatal"
```

## Related
- `enrichment-service-monitor` skill monitors vera_enricher using `systemctl is-active` and `systemctl restart` (safe)
- `enrichment-service-monitor` scripts do NOT send HUP to vera_enricher — they use full restart
- SOUL.md Sep 18 note: "HUP is FATAL for vera_enricher.py (not reload); wait 5 min before re-restart"