# Vera Enricher Idle-Restart Cycle — Sep 20 2026

**Confirmed recurrence of the Sep 19 pattern** ("3 crashes in 10 min").

## Timeline (Sep 20 00:50–01:05 CDT)

| Time | Event |
|------|-------|
| 00:50:01 | vera_enricher restarted (was inactive) — 3 processes after restart |
| 00:55:01 | vera_enricher restarted again (was inactive/dead) — 3 processes after restart |
| 01:00:00 | vera_enricher restarted again (was inactive/dead) — 3 processes after restart |
| 01:05:05 | Stable — monitor `--once` run: 0 restarts needed, all 57 services active |

## Pattern Match

Same signature as Sep 19: three consecutive 5-minute-cycle restarts within ~10 minutes, then stabilization. Recovery timing: stable by the 4th cycle (~5 min after last restart).

## Context

- Monitor completed each cycle in ~5s, no timeouts
- No pending `vera_enrich` tasks at any cycle (01:00 query: 0 pending via `idx_vera_enrich_claim_opt`)
- Despite 0 pending tasks, service was dead at each 5-min check — suggests the service exits but systemd fails to keep it running (possibly `Restart=always` misconfiguration or process crash between checks)
- Resolution was automatic via the enrichment-service-monitor 5-minute timer — no manual intervention needed

## See Also

- `references/vera-idle-restart-cycle-2026-09-19.md` — Sep 19 same-pattern documentation
- `references/vera-idle-restart-cycle-2026-09-18.md` — Sep 18 earlier cycle evidence
- `skill:enrichment-health-patterns` — Idle-by-design determination, crash-loop vs queue exhaustion diagnostic tree
