# System-Level vs User-Level Service Detection

## Problem

The `enrichment-service-monitor` script checks **system-level** `systemctl`
services, but enrichment services (especially `vera_enricher`) are ALSO
registered as **user-level** systemd services. A service can appear inactive
at the system level while running actively at the user level.

## Real-World Example (Sep 4, 2026, 14:57 CDT)

- System-level `vera_enricher.service`: inactive since Sep 3 17:56:51 CDT
  (graceful exit after 5 empty cycles, exit code SUCCESS).
- User-level `vera_enricher.service`: active since Sep 4 14:46:22 CDT
  (PID 22928, cycle 3/5, also finding 0 pending tasks).
- Both instances will exit gracefully when their 5 cycles complete.
- DB confirms 0 pending `vera_enrich`/`vera` tasks.
- Monitor correctly classified system-level vera_enricher as
  "inactive by design" and did NOT restart. No action needed.

## Commands to Check Both Levels

```bash
# System level (what the monitor checks)
systemctl is-active vera_enricher.service
systemctl status vera_enricher.service

# User level (what the monitor does NOT check)
systemctl --user is-active vera_enricher.service
systemctl --user status vera_enricher.service
journalctl --user -u vera_enricher.service --no-pager -n 10

# Also check actual processes
pgrep -f "vera_enricher"
```

## When This Matters

For `vera_enricher`: the monitor's `should_restart_service()` handles this
correctly — it checks the DB for pending tasks and skips restart when 0.

For other services (msv-worker, msv-scraper, etc.): if the monitor reports
them as inactive, verify BOTH levels before restarting. A service that
appears dead at the system level may be actively running at the user level.

## Graceful Exit Log Pattern

```
🔄 Vera Enricher v2 Cycle NNNN (batch #1)
  ℹ no_pending_vera_tasks (cycle #1 empty)
  💤 Sleeping 300s before next cycle...
... (repeats 5 cycles)
  ⏸ Queue exhausted after 5 cycles, exiting gracefully
  🏁 Vera Enricher v2 — Finished after 5 cycles, 0 total enriched
  systemd[1]: vera_enricher.service: Deactivated successfully.
```

`Restart=no` by design — expected normal operation, NOT a failure.

## A2A Cross-Verification

The A2A hub provides an independent health signal. The `vera` agent
(role: enricher) registers and sends heartbeats on the A2A hub. Even
when the system-level service is inactive, the A2A agent can show as
`active`, confirming the user-level process is running.

```bash
# Check all agents' heartbeat freshness
python3 /home/agents/workspace/ref_tags.py surface --important
```

## See Also

- `references/vera-systemctl-fallback.md` — fallback recovery when
  `systemctl restart` hangs on dead services
- `devops/enrichment-service-monitor-cron-usage` — cron one-shot mode guide
