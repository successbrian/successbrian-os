# Sep 17 Monitor Run: Orphaned Vera Process Finding

## Context
During the Sep 17 2026 cron-delivered enrichment service monitor run, `vera_enricher.service` was `inactive (dead)` per systemd but a process was still running with different CLI flags.

## Facts

| | Systemd ExecStart | Running Process (PID 45639) |
|---|---|---|
| Max Queries | 10 | 4 |
| Sleep | 60s | 300s |
| PPID | (systemd) | 1 (orphan) |
| Status | inactive (dead) | Running |

## Why It Matters
1. **Two instances, different flags** — resource competition without visibility
2. **No auto-recovery** — if the standalone process crashes, systemd won't restart it (service reports inactive, Restart=no)
3. **Monitoring blind spot** — service monitor only checks `systemctl is-active`, not process-level drift

## Detection After Any Idle-By-Design Determination
```bash
# 1. Find any running instance
ps aux | grep vera_enricher.py | grep -v grep

# 2. Get systemd ExecStart flags
systemctl cat vera_enricher.service 2>/dev/null | grep ExecStart

# 3. Compare — if flags differ, config drift exists
```

## Resolution If Found
1. `sudo kill <PID>`
2. `pgrep -f vera_enricher.py` (verify none remain)
3. `sudo systemctl reset-failed vera_enricher.service`
4. Let systemd manage the service going forward

## Full Diagnostic
See `references/config-drift-standalone-process-sep17-2026.md` for complete analysis.

## Cross-Reference
- `enrichment-service-monitor` skill (user-owned, not curator-managed — update requires `hermes curator adopt`)
- `enrichment-service-monitor-verification-sep17-2026.md` — verification run notes updated to include this finding
